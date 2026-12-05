import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'integrations/codex/pet_hook.py'
spec = importlib.util.spec_from_file_location('pet_hook', SCRIPT)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class HookTests(unittest.TestCase):
    def payload(self, name):
        return {'hook_event_name': name, 'session_id': 'session', 'turn_id': 'turn',
                'prompt': 'secret', 'tool_input': {'command': 'secret'},
                'transcript_path': '/private/transcript'}

    def test_mappings_and_privacy(self):
        for name, state in hook.STATES.items():
            event = hook.normalize(self.payload(name), 123)
            self.assertEqual(event['state'], state)
            self.assertEqual(set(event), {'version', 'source', 'sessionId', 'turnId', 'state', 'timestamp'})
            self.assertNotIn('secret', json.dumps(event))
        event = self.payload('PostModelRequest')
        event['status'] = 'failed'
        self.assertEqual(hook.normalize(event)['state'], 'error')
        event['status'] = 'completed'
        self.assertIsNone(hook.normalize(event))

    def test_invalid_missing_and_subagent_events(self):
        for payload in (None, [], {}, {'hook_event_name': 'unknown'}, self.payload('SessionStart')):
            self.assertIsNone(hook.normalize(payload))
        payload = self.payload('PreModelRequest')
        payload['agent_id'] = 'child'
        self.assertIsNone(hook.normalize(payload))
        payload = self.payload('UserPromptSubmit')
        payload.pop('turn_id')
        self.assertIsNone(hook.normalize(payload))

    def test_fail_open_and_stop_output(self):
        env = {**os.environ, 'YIERBUBU_AI_TOKEN': ''}
        for payload in ('broken', json.dumps(self.payload('PermissionRequest')),
                        json.dumps(self.payload('Stop'))):
            result = subprocess.run([sys.executable, str(SCRIPT)], input=payload,
                text=True, capture_output=True, env=env, timeout=2)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stderr, '')
            self.assertEqual(result.stdout.strip(), '{}' if 'Stop' in payload else '')

    def test_loopback_wire_and_ack(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(('127.0.0.1', 0))
            server.settimeout(1)
            captured = []
            def receive():
                data, peer = server.recvfrom(4096)
                captured.append(json.loads(data))
                server.sendto(b'ok', peer)
            worker = threading.Thread(target=receive)
            worker.start()
            with patch.dict(os.environ, {'YIERBUBU_AI_TOKEN': 't' * 32,
                                         'YIERBUBU_AI_PORT': str(server.getsockname()[1])}):
                self.assertTrue(hook.send(hook.normalize(self.payload('PreToolUse'), 123)))
            worker.join()
            self.assertEqual(captured[0]['event']['state'], 'working')
            self.assertNotIn('secret', json.dumps(captured))

    def test_unavailable_bridge_is_bounded(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(('127.0.0.1', 0))
            env = {**os.environ, 'YIERBUBU_AI_TOKEN': 't' * 32,
                   'YIERBUBU_AI_PORT': str(server.getsockname()[1])}
            result = subprocess.run([sys.executable, str(SCRIPT)],
                input=json.dumps(self.payload('UserPromptSubmit')), text=True,
                capture_output=True, env=env, timeout=2)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, '', ''))

if __name__ == '__main__':
    unittest.main()
