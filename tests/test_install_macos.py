import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('installer', Path(__file__).resolve().parents[1] / 'integrations/codex/install_macos.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)

class InstallTests(unittest.TestCase):
    def test_preserves_hooks_token_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory); codex = home / '.codex'; codex.mkdir()
            path = codex / 'hooks.json'
            original = {'hooks': {'Stop': [{'hooks': [{'type': 'command', 'command': 'existing-hook'}]}]}, 'other': True}
            path.write_text(json.dumps(original))
            installer.install(home, codex, Path('/usr/bin/python3'))
            config = home / 'Library/Application Support/YIERBUBU Codex/connection.json'
            first = json.loads(config.read_text()); saved = json.loads(path.read_text())
            installer.install(home, codex, Path('/usr/bin/python3'))
            self.assertEqual(saved, json.loads(path.read_text()))
            self.assertEqual(first['token'], json.loads(config.read_text())['token'])
            self.assertEqual(saved['hooks']['Stop'][0], original['hooks']['Stop'][0])
            self.assertTrue(saved['other'])
            self.assertEqual(len(saved['hooks']), 8)
            self.assertTrue(list(config.parent.glob('backups/*/hooks.json')))
            if installer.os.name != 'nt': self.assertEqual(config.stat().st_mode & 0o777, 0o600)

    def test_invalid_existing_hooks_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory); codex = home / '.codex'; codex.mkdir()
            path = codex / 'hooks.json'; path.write_text('{broken')
            with self.assertRaises(ValueError): installer.install(home, codex, Path('/usr/bin/python3'))
            self.assertEqual(path.read_text(), '{broken')
