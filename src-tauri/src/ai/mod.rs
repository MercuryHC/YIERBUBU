mod core;
pub mod setup;
use self::core::{AiEvent, Snapshot, StateManager};
use serde::{Deserialize, Serialize};
use std::{net::UdpSocket, sync::{Arc, Mutex, atomic::{AtomicBool, AtomicU64, Ordering}}, thread, time::{Duration, SystemTime, UNIX_EPOCH}};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Envelope { token: String, event: AiEvent }
struct Runtime {
    stop: Arc<AtomicBool>,
    worker: Option<thread::JoinHandle<()>>,
    manager: Arc<Mutex<StateManager>>,
    last_event_at: Arc<AtomicU64>,
    #[cfg(test)]
    port: u16,
}
impl Drop for Runtime {
    fn drop(&mut self) {
        self.stop.store(true, Ordering::Relaxed);
        if let Some(worker) = self.worker.take() { let _ = worker.join(); }
    }
}
#[derive(Default)]
pub struct Bridge { runtime: Mutex<Option<Runtime>>, error: Mutex<Option<String>> }
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BridgeStatus { listening: bool, error: Option<String>, snapshot: Snapshot, last_event_at: u64 }
fn now_ms() -> u64 { SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_millis() as u64 }

#[derive(Deserialize)]
struct SavedConnection { token: String, port: u16 }

fn validate_connection(token: String, port: u16) -> Result<(String, u16), String> {
    if token.len() < 32 || token.len() > 256 {
        return Err("AI 联动密钥需为 32–256 字节".into());
    }
    if port < 1024 { return Err("AI 端口需为 1024–65535".into()); }
    Ok((token, port))
}

fn connection_settings() -> Result<(String, u16), String> {
    // Explicit environment configuration takes precedence over saved desktop settings.
    if let Ok(token) = std::env::var("YIERBUBU_AI_TOKEN") {
        let port = std::env::var("YIERBUBU_AI_PORT").unwrap_or_else(|_| "47831".into())
            .parse::<u16>().map_err(|_| "AI 端口需为 1024–65535")?;
        return validate_connection(token, port);
    }
    let path = setup::connection_dir()?.join("connection.json");
    let file = std::fs::File::open(path).map_err(|_| "请先点击一键配置联动")?;
    let metadata = file.metadata().map_err(|_| "无法读取联动配置")?;
    if !metadata.is_file() || metadata.len() > 16384 { return Err("联动配置文件无效".into()); }
    #[cfg(target_os = "macos")]
    {
        use std::os::unix::fs::MetadataExt;
        if metadata.mode() & 0o077 != 0 || metadata.uid() != unsafe { libc::geteuid() } {
            return Err("联动配置需归当前用户所有，且仅当前用户可读写（0600）".into());
        }
    }
    let config: SavedConnection = serde_json::from_reader(file).map_err(|_| "联动配置格式无效")?;
    validate_connection(config.token, config.port)
}

impl Bridge {
    pub fn configure(&self, enabled: bool) -> Result<(), String> {
        let mut runtime = self.runtime.lock().unwrap();
        if !enabled { *runtime = None; *self.error.lock().unwrap() = None; return Ok(()); }
        if runtime.is_some() { return Ok(()); }
        let started = Self::start();
        match started {
            Ok(next) => { *runtime = Some(next); *self.error.lock().unwrap() = None; Ok(()) },
            Err(error) => { *self.error.lock().unwrap() = Some(error.clone()); Err(error) }
        }
    }
    fn start() -> Result<Runtime, String> {
        let (token, port) = connection_settings()?;
        Self::listen(token, port)
    }
    fn listen(token: String, port: u16) -> Result<Runtime, String> {
        let socket = UdpSocket::bind((std::net::Ipv4Addr::LOCALHOST, port))
            .map_err(|_| "无法监听 AI 端口，请检查端口占用".to_string())?;
        socket.set_read_timeout(Some(Duration::from_millis(100))).map_err(|e| e.to_string())?;
        #[cfg(test)]
        let port = socket.local_addr().unwrap().port();
        let stop = Arc::new(AtomicBool::new(false));
        let manager = Arc::new(Mutex::new(StateManager::default()));
        let last_event_at = Arc::new(AtomicU64::new(0));
        let worker_last_event = last_event_at.clone();
        let worker_stop = stop.clone();
        let worker_manager = manager.clone();
        let worker = thread::Builder::new().name("ai-event-bridge".into()).spawn(move || {
            let mut bytes = [0u8; 4097];
            while !worker_stop.load(Ordering::Relaxed) {
                let Ok((length, peer)) = socket.recv_from(&mut bytes) else { continue; };
                if !peer.ip().is_loopback() || length > 4096 { continue; }
                let Ok(envelope) = serde_json::from_slice::<Envelope>(&bytes[..length]) else { continue; };
                if envelope.token != token { continue; }
                if worker_manager.lock().unwrap().accept(envelope.event, now_ms()) {
                    worker_last_event.store(now_ms(), Ordering::Relaxed);
                    let _ = socket.send_to(b"ok", peer);
                }
            }
        }).map_err(|e| e.to_string())?;
        Ok(Runtime { stop, worker: Some(worker), manager, last_event_at, #[cfg(test)] port })
    }
    fn status(&self) -> BridgeStatus {
        let runtime = self.runtime.lock().unwrap();
        BridgeStatus {
            last_event_at: runtime.as_ref().map(|r| r.last_event_at.load(Ordering::Relaxed)).unwrap_or(0),
            listening: runtime.is_some(), error: self.error.lock().unwrap().clone(),
            snapshot: runtime.as_ref().map(|r| r.manager.lock().unwrap().snapshot(now_ms())).unwrap_or_default(),
        }
    }
}
#[tauri::command]
pub fn get_ai_status(bridge: tauri::State<'_, Bridge>) -> BridgeStatus { bridge.status() }

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn saved_connection_validation() {
        let saved: SavedConnection = serde_json::from_str(
            &serde_json::json!({"token": "x".repeat(32), "port": 47831,
                "diagnostics": false}).to_string()).unwrap();
        assert!(validate_connection(saved.token, saved.port).is_ok());
        assert!(validate_connection("short".into(), 47831).is_err());
        assert!(validate_connection("x".repeat(257), 47831).is_err());
        assert!(validate_connection("x".repeat(32), 80).is_err());
    }
    #[test]
    fn authenticated_udp_validation_and_shutdown() {
        let runtime = Bridge::listen("x".repeat(32), 0).unwrap();
        let port = runtime.port;
        let client = UdpSocket::bind("127.0.0.1:0").unwrap();
        client.connect((std::net::Ipv4Addr::LOCALHOST, port)).unwrap();
        client.set_read_timeout(Some(Duration::from_millis(200))).unwrap();
        let event = serde_json::json!({"version": 1, "source": "codex", "sessionId": "test",
            "turnId": "1", "state": "working", "timestamp": now_ms()});
        let mut reply = [0; 16];
        for packet in [b"invalid".to_vec(), vec![b'x'; 4097],
            serde_json::to_vec(&serde_json::json!({"token": "wrong", "event": event})).unwrap()] {
            client.send(&packet).unwrap();
            assert!(client.recv(&mut reply).is_err());
            assert_eq!(runtime.manager.lock().unwrap().snapshot(now_ms()).active_sessions, 0);
        }
        client.send(&serde_json::to_vec(&serde_json::json!({"token": "x".repeat(32), "event": event})).unwrap()).unwrap();
        assert_eq!(client.recv(&mut reply).unwrap(), 2);
        assert_eq!(runtime.manager.lock().unwrap().snapshot(now_ms()).state, core::AiState::Working);
        drop(runtime);
        assert!(UdpSocket::bind((std::net::Ipv4Addr::LOCALHOST, port)).is_ok());
    }
    #[test]
    fn disabled_has_no_listener_or_sessions() {
        let bridge = Bridge::default();
        bridge.configure(false).unwrap();
        assert!(!bridge.status().listening);
        assert_eq!(bridge.status().snapshot.active_sessions, 0);
    }
}
