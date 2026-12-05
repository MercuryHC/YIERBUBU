//! Provider-independent state reduction. No UI, transport, prompts or credentials.
use serde::{Deserialize, Serialize};
use std::collections::HashMap;

#[derive(Clone, Copy, Debug, Default, Deserialize, Serialize, PartialEq, Eq)]
#[serde(rename_all = "camelCase")]
pub enum AiState {
    #[default]
    Idle,
    Thinking,
    Working,
    Waiting,
    Stopped,
    Success,
    Error,
}
impl AiState {
    fn priority(self) -> u8 {
        match self {
            Self::Waiting => 6, Self::Working => 5, Self::Thinking => 4,
            Self::Error => 3, Self::Success => 2, Self::Stopped => 1, Self::Idle => 0,
        }
    }
    fn active(self) -> bool { matches!(self, Self::Thinking | Self::Working | Self::Waiting) }
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct AiEvent {
    pub version: u8,
    pub source: String,
    pub session_id: String,
    pub turn_id: String,
    pub state: AiState,
    pub timestamp: u64,
}
#[derive(Clone, Debug, Default, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Snapshot {
    pub state: AiState,
    pub active_sessions: usize,
}
struct Session { event: AiEvent, received_at: u64 }
#[derive(Default)]
pub struct StateManager { sessions: HashMap<String, Session> }
const ACTIVE_TTL: u64 = 15 * 60 * 1000;
const TERMINAL_TTL: u64 = 4000;
const HISTORY_TTL: u64 = 30 * 60 * 1000;

impl StateManager {
    pub fn accept(&mut self, event: AiEvent, now: u64) -> bool {
        if event.version != 1 || event.source != "codex" || event.session_id.is_empty()
            || event.session_id.len() > 128 || event.turn_id.is_empty() || event.turn_id.len() > 128
            || event.timestamp.abs_diff(now) > 30_000 { return false; }
        self.sessions.retain(|_, s| now.saturating_sub(s.received_at) < HISTORY_TTL);
        if let Some(previous) = self.sessions.get(&event.session_id) {
            if event.timestamp < previous.event.timestamp { return false; }
            // Replays must not renew the activity lease or terminal notification.
            if event.timestamp == previous.event.timestamp && event.state == previous.event.state { return false; }
            // Stop following a failed model attempt must not erase the error.
            if event.turn_id == previous.event.turn_id && previous.event.state == AiState::Error
                && event.state == AiState::Stopped { return false; }
            // A different turn may only take over at its start (thinking).
            if event.turn_id != previous.event.turn_id && event.state != AiState::Thinking { return false; }
            if event.turn_id == previous.event.turn_id && !previous.event.state.active()
                && event.state.active()
                && (event.state != AiState::Thinking || matches!(previous.event.state, AiState::Success | AiState::Idle)) { return false; }
        } else if self.sessions.len() >= 64 { return false; }
        self.sessions.insert(event.session_id.clone(), Session { event, received_at: now });
        true
    }
    pub fn snapshot(&self, now: u64) -> Snapshot {
        let mut result = Snapshot::default();
        for session in self.sessions.values() {
            let state = session.event.state;
            let ttl = if state.active() { ACTIVE_TTL } else { TERMINAL_TTL };
            if now.saturating_sub(session.received_at) >= ttl { continue; }
            if state.active() { result.active_sessions += 1; }
            if state.priority() > result.state.priority() { result.state = state; }
        }
        result
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn event(session: &str, turn: &str, state: AiState, timestamp: u64) -> AiEvent {
        AiEvent { version: 1, source: "codex".into(), session_id: session.into(), turn_id: turn.into(), state, timestamp }
    }
    #[test]
    fn concurrent_sessions_and_expiry() {
        let mut manager = StateManager::default();
        assert!(manager.accept(event("a", "1", AiState::Working, 100), 100));
        assert!(manager.accept(event("b", "1", AiState::Waiting, 101), 101));
        assert_eq!(manager.snapshot(102).state, AiState::Waiting);
        assert!(manager.accept(event("b", "1", AiState::Stopped, 103), 103));
        assert_eq!(manager.snapshot(104).state, AiState::Working);
        assert_eq!(manager.snapshot(ACTIVE_TTL + 104).state, AiState::Idle);
    }
    #[test]
    fn rejects_replays_old_turns_and_late_events() {
        let mut manager = StateManager::default();
        assert!(manager.accept(event("a", "1", AiState::Thinking, 100), 100));
        assert!(!manager.accept(event("a", "1", AiState::Thinking, 100), 101));
        assert!(manager.accept(event("a", "2", AiState::Thinking, 102), 102));
        assert!(!manager.accept(event("a", "1", AiState::Stopped, 103), 103));
        assert!(manager.accept(event("a", "2", AiState::Stopped, 104), 104));
        assert!(!manager.accept(event("a", "2", AiState::Working, 105), 105));
        assert_eq!(manager.snapshot(4104).state, AiState::Idle);
        assert!(!manager.accept(event("z", "1", AiState::Working, 1), 40_000));
    }
    #[test]
    fn model_error_survives_stop_and_can_retry() {
        let mut manager = StateManager::default();
        assert!(manager.accept(event("a", "1", AiState::Error, 100), 100));
        assert!(!manager.accept(event("a", "1", AiState::Stopped, 101), 101));
        assert_eq!(manager.snapshot(102).state, AiState::Error);
        assert_eq!(manager.snapshot(4100).state, AiState::Idle);
        assert!(manager.accept(event("a", "1", AiState::Thinking, 103), 103));
        assert_eq!(manager.snapshot(104).state, AiState::Thinking);
    }
    #[test]
    fn validates_and_bounds_sessions() {
        let mut manager = StateManager::default();
        let mut invalid = event("a", "1", AiState::Thinking, 100);
        invalid.version = 2;
        assert!(!manager.accept(invalid, 100));
        for n in 0..64 { assert!(manager.accept(event(&n.to_string(), "1", AiState::Thinking, 100), 100)); }
        assert!(!manager.accept(event("overflow", "1", AiState::Thinking, 100), 100));
    }
}
