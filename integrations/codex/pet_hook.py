#!/usr/bin/env python3
"""Codex observer: whitelist lifecycle metadata, send to loopback, never decide approvals."""
import argparse
import json
import os
import socket
import sys
import time

STATES = {
    "UserPromptSubmit": "thinking",
    "PreModelRequest": "thinking",
    "PreToolUse": "working",
    "PostToolUse": "thinking",
    "PermissionRequest": "waiting",
    "Stop": "stopped",
    "Interrupt": "idle",
}


def normalize(payload, now=None):
    if not isinstance(payload, dict):
        return None
    state = STATES.get(payload.get("hook_event_name"))
    if payload.get("hook_event_name") == "PostModelRequest" and payload.get("status") == "failed":
        state = "error"
    # Subagent events share the parent session; do not let them stop its animation.
    if payload.get("agent_id"):
        return None
    session = payload.get("session_id")
    turn = payload.get("turn_id")
    if not state or not isinstance(session, str) or not isinstance(turn, str):
        return None
    if not 0 < len(session) <= 128 or not 0 < len(turn) <= 128:
        return None
    # A Stop hook can be followed by continuation from another hook. It is not
    # evidence that tests passed or even that the agent turn completed successfully.
    return {"version": 1, "source": "codex", "sessionId": session,
            "turnId": turn, "state": state,
            "timestamp": int(time.time() * 1000) if now is None else now}


def send(event):
    token = os.environ.get("YIERBUBU_AI_TOKEN", "")
    port = int(os.environ.get("YIERBUBU_AI_PORT", "47831"))
    if not 32 <= len(token) <= 256 or not 1024 <= port <= 65535:
        return False
    packet = json.dumps({"token": token, "event": event}).encode("utf-8")
    if len(packet) > 4096:
        return False
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(0.2)
        sock.connect(("127.0.0.1", port))
        sock.send(packet)
        return sock.recv(16) == b"ok"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", choices=["thinking", "working", "waiting", "stopped", "success", "error", "idle"])
    parser.add_argument("--session", default="manual-demo")
    parser.add_argument("--turn", default="demo-1")
    args = parser.parse_args()
    try:
        if args.demo:
            event = {"version": 1, "source": "codex", "sessionId": args.session,
                     "turnId": args.turn, "state": args.demo, "timestamp": int(time.time() * 1000)}
        else:
            # Bound memory; do not retain, log, or forward prompt/tool/transcript data.
            raw = sys.stdin.buffer.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                return 0
            payload = json.loads(raw)
            # Stop requires JSON output. An empty object makes no control decision.
            if isinstance(payload, dict) and payload.get("hook_event_name") == "Stop":
                print("{}")
            event = normalize(payload)
        accepted = event is not None and send(event)
        if args.demo:
            print("桌宠已接收" if accepted else "未收到确认：检查联动开关、端口和 token", file=sys.stderr)
            return 0 if accepted else 1
    except (OSError, ValueError, TypeError):
        if args.demo:
            print("桌宠连接失败", file=sys.stderr)
            return 1
    # Silence and exit 0 are intentional: this observer cannot block or approve work.
    return 0


if __name__ == "__main__":
    sys.exit(main())
