#!/usr/bin/env python3
"""Install the local companion adapter, preserving existing Codex hooks."""
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
from datetime import datetime

WRAPPER = '''#!/usr/bin/env python3
import json, os, runpy
from pathlib import Path
root = Path(__file__).resolve().parent
try:
    config = json.loads((root / "connection.json").read_text())
    os.environ["YIERBUBU_AI_TOKEN"] = config["token"]
    os.environ["YIERBUBU_AI_PORT"] = str(config["port"])
    runpy.run_path(str(root / "pet_hook.py"), run_name="__main__")
except (OSError, ValueError, KeyError):
    pass
'''
EVENTS = ('UserPromptSubmit', 'PreModelRequest', 'PostModelRequest', 'PreToolUse',
          'PostToolUse', 'PermissionRequest', 'Stop', 'Interrupt')

def install(home, codex_home, interpreter):
    root = home / 'Library/Application Support/YIERBUBU Codex'
    config_path = root / 'connection.json'
    hooks_path = codex_home / 'hooks.json'
    hooks = json.loads(hooks_path.read_text()) if hooks_path.exists() else {}
    if not isinstance(hooks, dict) or not isinstance(hooks.get('hooks', {}), dict):
        raise ValueError('现有 hooks.json 格式无效；未覆盖，请先修复。')
    groups = hooks.setdefault('hooks', {})
    for event in EVENTS:
        if not isinstance(groups.get(event, []), list):
            raise ValueError('现有 Hook 事件格式无效；未覆盖。')
    config = json.loads(config_path.read_text()) if config_path.exists() else {
        'token': secrets.token_hex(32), 'port': 47831}
    if not isinstance(config.get('token'), str) or not 32 <= len(config['token'].encode()) <= 256:
        raise ValueError('现有联动密钥无效；未覆盖。')
    if type(config.get('port')) is not int or not 1024 <= config['port'] <= 65535:
        raise ValueError('现有联动端口无效；未覆盖。')
    wrapper = root / 'hook.py'
    for path in (str(interpreter), str(wrapper)):
        if any(char in path for char in ('"', '$', '`', '\n', '\r', '%', '!')):
            raise ValueError('路径包含不支持的命令展开字符。')
    command = '"{}" "{}"'.format(interpreter, wrapper)
    for event in EVENTS:
        entries = groups.setdefault(event, [])
        if not any(any(h.get('command') == command for h in entry.get('hooks', [])) for entry in entries):
            entries.append({'hooks': [{'type': 'command', 'command': command, 'timeout': 1}]})
    root.mkdir(parents=True, exist_ok=True); root.chmod(0o700)
    backup = root / 'backups' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True, mode=0o700)
    for path in (hooks_path, config_path, wrapper, root / 'pet_hook.py'):
        if path.exists(): shutil.copy2(path, backup / path.name)
    config['diagnostics'] = False
    config['ignoreSessions'] = []
    def write(path, content):
        temporary = path.with_name(path.name + '.tmp')
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w') as stream: stream.write(content)
        temporary.chmod(0o600); temporary.replace(path)
    write(config_path, json.dumps(config, ensure_ascii=False, indent=2) + '\n')
    write(root / 'pet_hook.py', Path(__file__).with_name('pet_hook.py').read_text())
    write(wrapper, WRAPPER)
    codex_home.mkdir(parents=True, exist_ok=True)
    write(hooks_path, json.dumps(hooks, ensure_ascii=False, indent=2) + '\n')
    print('配置完成。已有文件已备份到：', backup)
    print('请在 Codex 的 Hooks 界面审阅并信任脚本，然后重启桌宠并开启“联动 Codex”。')

if __name__ == '__main__':
    if sys.platform != 'darwin': sys.exit('此安装脚本仅用于 macOS。')
    try:
        install(Path.home(), Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))), Path(sys.executable).resolve())
    except (OSError, ValueError, TypeError, AttributeError) as error:
        sys.exit(str(error))
