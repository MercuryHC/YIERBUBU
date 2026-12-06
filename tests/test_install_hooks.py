import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT / 'integrations/codex/install_hooks.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
ADAPTER = (ROOT / 'integrations/codex/pet_hook.py').read_text(encoding='utf-8')

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'support with spaces'
        self.codex = Path(self.temp.name) / 'codex'
        self.codex.mkdir()
        self.hooks = self.codex / 'hooks.json'

    def install(self, env=None):
        return installer.install(self.root, self.codex, Path(sys.executable).resolve(), ADAPTER, env or {})

    def test_preserves_other_hooks_and_is_idempotent(self):
        original = {'unknown': 42, 'hooks': {'Stop': [{'matcher': 'x', 'hooks': [{'type': 'command', 'command': 'other-hook'}]}]}}
        self.hooks.write_text(json.dumps(original))
        result = self.install()
        config = (self.root / 'connection.json').read_bytes()
        data = json.loads(self.hooks.read_text(encoding='utf-8'))
        self.assertEqual(data['unknown'], 42)
        self.assertEqual(data['hooks']['Stop'][0], original['hooks']['Stop'][0])
        self.assertEqual(json.loads((Path(result['backupPath']) / 'hooks.json').read_text(encoding='utf-8')), original)
        for event in installer.EVENTS:
            commands = [h['command'] for entry in data['hooks'][event] for h in entry['hooks']]
            self.assertEqual(commands.count(json.loads(config)['managedHookCommand']), 1)
        second = self.install()
        self.assertFalse(second['changed'])
        self.assertIsNone(second['backupPath'])
        self.assertEqual((self.root / 'connection.json').read_bytes(), config)

    def test_migrates_exact_old_wrapper_and_keeps_shared_group(self):
        self.root.mkdir()
        self.hooks.write_text(json.dumps({'hooks': {'Stop': [{'matcher':'x', 'hooks': [
            {'type':'command','command':f'"old-python" "{self.root / "hook.py"}"'},
            {'type':'command','command':'unrelated'}]}]}}))
        self.install()
        groups = json.loads(self.hooks.read_text(encoding='utf-8'))['hooks']['Stop']
        self.assertEqual(groups[0], {'matcher':'x','hooks':[{'type':'command','command':'unrelated'}]})
        self.assertEqual(len(groups), 2)

    def test_invalid_config_is_never_overwritten(self):
        for content in ['{broken', '[]', '{"hooks":{"Stop":{}}}', '{"hooks":{"Stop":[{"hooks":[null]}]}}']:
            self.hooks.write_text(content)
            with self.assertRaises(ValueError): self.install()
            self.assertEqual(self.hooks.read_text(encoding='utf-8'), content)
            self.assertFalse(self.root.exists())

    def test_environment_conflict_does_not_modify_files(self):
        self.install()
        before = self.hooks.read_bytes()
        with self.assertRaises(ValueError): self.install({'YIERBUBU_AI_TOKEN':'different' * 8})
        self.assertEqual(self.hooks.read_bytes(), before)

    def test_reuses_existing_secret_port_and_extra_fields(self):
        self.root.mkdir()
        config = {'token':'x'*32,'port':47888,'custom':'keep'}
        (self.root / 'connection.json').write_text(json.dumps(config))
        self.install()
        saved = json.loads((self.root / 'connection.json').read_text(encoding='utf-8'))
        for key in config: self.assertEqual(saved[key], config[key])
        if os.name != 'nt': self.assertEqual((self.root / 'connection.json').stat().st_mode & 0o777, 0o600)

    def test_failed_commit_rolls_back_and_keeps_backup(self):
        self.hooks.write_text('{"hooks":{}}')
        original = self.hooks.read_bytes()
        real = installer.atomic_write
        def fail_hooks(path, data):
            if path == self.hooks: raise OSError('simulated failure')
            return real(path, data)
        with patch.object(installer, 'atomic_write', fail_hooks):
            with self.assertRaises(OSError): self.install()
        self.assertEqual(self.hooks.read_bytes(), original)
        self.assertFalse((self.root / 'connection.json').exists())
        self.assertTrue(list((self.root / 'backups').glob('*/hooks.json')))

    def test_changed_by_other_editor_is_preserved(self):
        self.hooks.write_text('{}')
        real = installer.atomic_write
        def edit_between(path, data):
            result = real(path, data)
            if path.name == 'hook.py': self.hooks.write_text('{"other":"new"}')
            return result
        with patch.object(installer, 'atomic_write', edit_between):
            with self.assertRaises(ValueError): self.install()
        self.assertEqual(json.loads(self.hooks.read_text(encoding='utf-8')), {'other':'new'})

    def test_installed_wrapper_sends_existing_protocol(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(('127.0.0.1', 0)); server.settimeout(3)
            self.install({'YIERBUBU_AI_TOKEN':'t'*32,'YIERBUBU_AI_PORT':str(server.getsockname()[1])})
            captured=[]
            def receive():
                data, peer = server.recvfrom(4096); captured.append(json.loads(data)); server.sendto(b'ok', peer)
            worker = threading.Thread(target=receive); worker.start()
            result = subprocess.run([sys.executable, str(self.root / 'hook.py')], input=json.dumps({
                'hook_event_name':'Stop','session_id':'test','turn_id':'turn','prompt':'private text'}),
                text=True,capture_output=True,timeout=3)
            worker.join()
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), '{}')
            self.assertEqual(captured[0]['event']['state'], 'stopped')
            self.assertNotIn('private text', json.dumps(captured))

    @unittest.skipIf(os.name == 'nt', 'Unix permissions/symlink behavior')
    def test_reject_symlink_and_repair_permissions(self):
        self.install()
        config = self.root / 'connection.json'; config.chmod(0o644)
        self.assertTrue(self.install()['changed'])
        self.assertEqual(config.stat().st_mode & 0o777, 0o600)
        target = self.codex / 'real.json'; target.write_text('{}')
        self.hooks.unlink(); self.hooks.symlink_to(target)
        with self.assertRaises(ValueError): self.install()
        self.assertEqual(target.read_text(encoding='utf-8'), '{}')

if __name__ == '__main__': unittest.main()
