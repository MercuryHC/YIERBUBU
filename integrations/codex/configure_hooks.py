#!/usr/bin/env python3
"""Print a hooks.json fragment with absolute paths; never overwrite user configuration."""
import json
from pathlib import Path
import sys

script = Path(__file__).with_name('pet_hook.py').resolve()
# JSON handles Windows backslashes. Paths containing shell expansions are refused.
for path in (str(script), sys.executable):
    if any(char in path for char in ('"', '$', '`', '\n', '\r', '%', '!')):
        raise SystemExit('Move the integration to a path without shell expansion characters.')
command = '"{}" "{}"'.format(sys.executable, script)
events = ('UserPromptSubmit', 'PreModelRequest', 'PostModelRequest', 'PreToolUse',
          'PostToolUse', 'PermissionRequest', 'Stop', 'Interrupt')
print(json.dumps({'hooks': {event: [{'hooks': [{'type': 'command', 'command': command,
    'timeout': 1}]}] for event in events}}, ensure_ascii=False, indent=2))
