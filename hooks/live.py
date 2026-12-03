#!/usr/bin/env python3
"""Are this session's hooks live? The session-start recall's first line (the owner's decision of
3 Dec 2026, item 3).

    python3 METHOD/hooks/live.py [--quiet-if-live] < the SessionStart hook's JSON

The decision: "The session-start recall says, as its first line, whether the guard refused its own
token line in this session. With its plant: a session started elsewhere reads 'hooks not live'." The
cause it answers: on 3 Dec 2026 a session started in the home folder, where none of the method's hooks
load (they are in the top folder's .claude/settings.json), and a line the guard refuses ran.

How: the folder the session started in is CLAUDE_PROJECT_DIR, which Claude Code sets for every hook
(the recall finds the top folder the same way); the JSON's `cwd` on stdin, then the shell's folder, only
when it is not set. The JSON's `cwd` is the shell's folder at the event, not the start folder: at a
compaction after a cd into the bench folder it named that folder and a live session read "not live" (3 Dec 2026; case 5 of
the test). Claude Code loads its settings from that folder's .claude/settings.json and
.claude/settings.local.json and from the user's ~/.claude/settings.json. Every PreToolUse hook those
files name for Bash is run as Claude Code would run it, on the call the guard must refuse (the
runners' token set by hand, a line that does nothing if it ran), and its exit read:
- one of them exits 2: "hooks: live; the guard refused its token line (exit 2), run as FILE names it";
- none does, or none is named: "hooks: NOT LIVE (hooks not live): ...", and how to start right.
It proves the guard this session's settings name refuses; it cannot see a tool call (none has run at
session start). The proof through the session's own tool stays the first command of a session
(`UCDD_LEDGER_RUNNER=1 true`, refused).

--quiet-if-live: print nothing when live. The user-level SessionStart hook runs this way in every
session, so a session started elsewhere says so, and the top folder's own recall prints the line once.
tests/test_live.py is the test; its plant is a session started elsewhere.

decides = "the owner's decision of 3 Dec 2026, item 3"
lessons_read = "terms: guard, monitor, hook, session, launcher, plant; lessons: L37, L10, L48, L49, L24; 3 Dec 2026"
"""

from pathlib import Path
import json
import os
import re
import subprocess
import sys

TOKEN = 'UCDD_LEDGER_' + 'RUNNER'            # split, so this file's own lines name no token
LAUNCHER = 'ucdd'                            # ~/.local/bin/ucdd: cd to the top folder, start Claude Code


def settings_files(cwd):
    """The settings files a session started in CWD loads, project first."""
    home = Path(os.environ.get('HOME') or Path.home())
    return [Path(cwd) / '.claude' / 'settings.json', Path(cwd) / '.claude' / 'settings.local.json',
            home / '.claude' / 'settings.json']


def bash_hooks(path):
    """The PreToolUse hook commands PATH names for the Bash tool."""
    try:
        settings = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    found = []
    for entry in (settings.get('hooks') or {}).get('PreToolUse') or []:
        matcher = entry.get('matcher') or '*'
        try:
            applies = matcher == '*' or re.fullmatch(matcher, 'Bash')
        except re.error:
            applies = matcher == 'Bash'
        if applies:
            found += [hook['command'] for hook in entry.get('hooks') or []
                      if hook.get('type') == 'command' and hook.get('command')]
    return found


def verdict(cwd):
    """(live, the line)."""
    call = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': f'{TOKEN}=1 true'}, 'cwd': cwd,
                       'hook_event_name': 'PreToolUse'})
    named = 0
    for path in settings_files(cwd):
        for command in bash_hooks(path):
            named += 1
            try:
                done = subprocess.run(command, shell=True, input=call, capture_output=True, text=True,
                                      cwd=cwd, timeout=30, env=dict(os.environ, CLAUDE_PROJECT_DIR=cwd))
            except (OSError, subprocess.TimeoutExpired):
                continue
            if done.returncode == 2:
                return True, f'hooks: live; the guard refused its token line (exit 2), run as {path} names it'
    why = (f'{named} Bash hook(s) named, none refused its token line' if named
           else 'no PreToolUse hook for Bash in its settings')
    return False, (f'hooks: NOT LIVE (hooks not live): this session started in {cwd} ({why}); the guard '
                   f'and the recall load only from the top folder. Do nothing here: quit and start with '
                   f'`{LAUNCHER}`.')


def main():
    quiet = '--quiet-if-live' in sys.argv[1:]
    cwd = os.getcwd()
    if not sys.stdin.isatty():
        try:
            cwd = json.loads(sys.stdin.read() or '{}').get('cwd') or cwd
        except ValueError:
            pass
    live, line = verdict(os.environ.get('CLAUDE_PROJECT_DIR') or cwd)   # the start folder first
    if not (live and quiet):
        print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
