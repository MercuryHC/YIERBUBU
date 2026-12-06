#!/usr/bin/env python3
"""Install the existing observer from the desktop app; never change Codex trust."""
import copy
import json
import os
from pathlib import Path
import secrets
import shlex
import sys
import tempfile
from datetime import datetime

EVENTS = ('UserPromptSubmit', 'PreModelRequest', 'PostModelRequest', 'PreToolUse',
          'PostToolUse', 'PermissionRequest', 'Stop', 'Interrupt')
WRAPPER = '''#!/usr/bin/env python3
import json, os, runpy
from pathlib import Path
try:
    root = Path(__file__).resolve().parent
    config = json.loads((root / "connection.json").read_text(encoding="utf-8"))
    os.environ["YIERBUBU_AI_TOKEN"] = config["token"]
    os.environ["YIERBUBU_AI_PORT"] = str(config["port"])
    runpy.run_path(str(root / "pet_hook.py"), run_name="__main__")
except (OSError, ValueError, KeyError):
    pass
'''


def read(path, limit=1024 * 1024):
    if path.is_symlink():
        raise ValueError('配置文件是符号链接，请先改为普通文件；未覆盖。')
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError('配置文件过大或不是普通文件；未覆盖。')
    return path.read_bytes()


def atomic_write(path, data):
    fd, temporary = tempfile.mkstemp(prefix='.' + path.name + '-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def command_for(interpreter, wrapper, windows=False):
    if windows:
        # Codex's command hook is a shell command, not an argv array.
        if any(c in str(p) for p in (interpreter, wrapper) for c in '"%!?\r\n'):
            raise ValueError('安装路径包含不支持的命令字符。')
        return '"{}" "{}"'.format(interpreter, wrapper)
    return shlex.quote(str(interpreter)) + ' ' + shlex.quote(str(wrapper))


def owned(command, wrapper, previous):
    if not isinstance(command, str):
        return False
    if command == previous:
        return True
    # Migrate only the exact private wrapper path used by prior desktop setup.
    try:
        argv = shlex.split(command, posix=os.name != 'nt')
        return len(argv) == 2 and argv[1].strip('"') == str(wrapper)
    except ValueError:
        return False


def install(root, codex_home, interpreter, adapter, environment=None):
    environment = os.environ if environment is None else environment
    hooks_path, config_path = codex_home / 'hooks.json', root / 'connection.json'
    before_hooks, before_config = read(hooks_path), read(config_path, 16384)
    try:
        hooks = json.loads(before_hooks.decode('utf-8-sig')) if before_hooks is not None else {}
        config = json.loads(before_config.decode('utf-8')) if before_config is not None else {}
    except (UnicodeError, ValueError):
        raise ValueError('现有 JSON 配置格式无效；未覆盖，请先修复。')
    if not isinstance(hooks, dict) or not isinstance(hooks.get('hooks', {}), dict) or not isinstance(config, dict):
        raise ValueError('现有配置格式无效；未覆盖。')
    groups = hooks.setdefault('hooks', {})
    for event in EVENTS:
        entries = groups.get(event, [])
        if not isinstance(entries, list) or any(not isinstance(e, dict) or not isinstance(e.get('hooks'), list)
                or any(not isinstance(h, dict) for h in e['hooks']) for e in entries):
            raise ValueError('现有 Hook 条目格式无效；未覆盖。')
    if before_config is None:
        config = {'token': environment.get('YIERBUBU_AI_TOKEN') or secrets.token_hex(32),
                  'port': int(environment.get('YIERBUBU_AI_PORT', '47831'))}
    token, port = config.get('token'), config.get('port')
    if not isinstance(token, str) or not 32 <= len(token.encode()) <= 256 or type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError('已有联动密钥或端口无效；未覆盖。')
    if environment.get('YIERBUBU_AI_TOKEN') and (environment['YIERBUBU_AI_TOKEN'] != token
            or int(environment.get('YIERBUBU_AI_PORT', '47831')) != port):
        raise ValueError('当前启动环境与已保存的联动配置不同，请清除旧环境变量后重新打开桌宠。')
    wrapper = root / 'hook.py'
    command = command_for(interpreter, wrapper, os.name == 'nt')
    previous = config.get('managedHookCommand')
    for event in EVENTS:
        kept = []
        for entry in groups.get(event, []):
            remaining = [h for h in entry['hooks'] if not owned(h.get('command'), wrapper, previous)]
            if remaining or not entry['hooks']:
                updated = copy.deepcopy(entry); updated['hooks'] = remaining; kept.append(updated)
        kept.append({'hooks': [{'type': 'command', 'command': command, 'timeout': 1}]})
        groups[event] = kept
    config['managedHookCommand'] = command
    proposed = {config_path: (json.dumps(config, ensure_ascii=False, indent=2) + '\n').encode(),
                root / 'pet_hook.py': adapter.encode(), wrapper: WRAPPER.encode(),
                hooks_path: (json.dumps(hooks, ensure_ascii=False, indent=2) + '\n').encode()}
    originals = {p: read(p) for p in proposed}
    changed = [p for p, content in proposed.items() if originals[p] != content
               or (os.name != 'nt' and p.exists() and p.stat().st_mode & 0o077)]
    if not changed:
        return {'changed': False, 'backupPath': None, 'hooksPath': str(hooks_path)}
    if root.is_symlink() or codex_home.is_symlink():
        raise ValueError('配置目录是符号链接，请使用普通目录；未覆盖。')
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name != 'nt': root.chmod(0o700)
    codex_home.mkdir(parents=True, exist_ok=True)
    backup = root / 'backups' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True, mode=0o700)
    for p in changed:
        if originals[p] is not None: atomic_write(backup / p.name, originals[p])
    written = []
    try:
        for p in changed:
            # Do not clobber another editor's changes since validation/backup.
            if read(p) != originals[p]: raise ValueError('配置刚被其他程序修改，请重试。')
            atomic_write(p, proposed[p]); written.append(p)
    except Exception:
        for p in reversed(written):
            if originals[p] is None: p.unlink()
            else: atomic_write(p, originals[p])
        raise
    return {'changed': True, 'backupPath': str(backup), 'hooksPath': str(hooks_path)}


def main():
    sys.stdin.reconfigure(encoding='utf-8', errors='strict')
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        payload = json.loads(sys.stdin.read(1024 * 1024))
        result = install(Path(payload['root']), Path(payload['codexHome']), Path(sys.executable).resolve(), payload['adapter'])
        print(json.dumps(result, ensure_ascii=False))
    except Exception as error:
        # Do not echo file contents, tokens or environment variables into the UI/logs.
        detail = str(error) if isinstance(error, ValueError) and not isinstance(error, json.JSONDecodeError) else '无法写入联动配置，请检查目录权限或磁盘空间。'
        print(json.dumps({'error': detail}, ensure_ascii=False))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
