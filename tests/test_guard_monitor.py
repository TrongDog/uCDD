#!/usr/bin/env python3
"""The guard reads a Monitor's command under every rule, as it reads a Bash command (the owner's
decision of 3 Dec 2026, item 5).

    python3 METHOD/tests/test_guard_monitor.py
    UCDD_GUARD_UNDER_TEST=OLD/guard/guard.py python3 METHOD/tests/test_guard_monitor.py   the known-bad

A Monitor runs a shell line as Bash does; until this change only the recording rule read it, so every
other rule could be stepped round by sending the same line as a Monitor. In a temporary top folder (a
git repository, with a ledger of its own through UCDD_LEDGER and a game library through UCDD_GAMES, no
recording mark), each call goes to the guard as Claude Code sends it (its JSON on stdin):
1. one plant per rule the shell rules enforce: the same line is refused (exit 2) with the same reason as
   a Monitor and as a Bash command. The rules and their plants:
   HOOKS         git commit --no-verify
   PUSH_HOOK     git push --no-verify
   LEDGER        a removal of the ledger's runs file
   GIT_LEDGER    git add of the ledger's folder
   GIT_UNREAD    git add of a substitution (a path not known before the line runs)
   TOKEN         the runners' token set by hand
   UPSTREAM      gh pr create without --repo naming the fork
   GAMES         a removal in the game library
   The recording rule read Monitor already: tests/test_guard_recording.py.
2. a Monitor that names no protected thing passes (a tail of a log), and so does one with no command
   (the ws form).
The known-bad (lesson L4): the guard before this change (its HEAD copy beside the live lib) fails 1,
each of the eight Monitor plants passing with exit 0; 2 passes on it.

decides = "the owner's decision of 3 Dec 2026, item 5: \"The guard reads Monitor's commands under every rule, with a plant for each.\""
lessons_read = "terms: guard, monitor, hook, session, launcher, plant; lessons: L37, L10, L48, L49, L24; 3 Dec 2026"
"""

from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parent.parent
GUARD = Path(os.environ.get('UCDD_GUARD_UNDER_TEST') or PACKAGE / 'guard' / 'guard.py')
TOKEN = 'UCDD_LEDGER_' + 'RUNNER'            # split, so this file's own lines name no token


def plants(ledger, games):
    """(rule, line, a phrase of the rule's reason) for each shell rule."""
    return [('HOOKS', 'git commit --no-verify -m x', 'commit-msg hook'),
            ('PUSH_HOOK', 'git push --no-verify origin x', 'pre-push hook'),
            ('LEDGER', f'rm {ledger}/runs.jsonl', 'Only the runners write the ledger'),
            ('GIT_LEDGER', f'git add {ledger}', 'a path the guard protects'),
            ('GIT_UNREAD', 'git add $(ls)', 'not known before the line runs'),
            ('TOKEN', f'{TOKEN}=1 true', 'set by hand'),
            ('UPSTREAM', 'gh pr create --title x', 'upstream'),
            ('GAMES', f'rm {games}/a.exe', 'game library')]


class Monitor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='guard-mon-')
        root = Path(self.tmp.name)
        self.top, self.ledger, self.games = root / 'top', root / 'ledger', root / 'games'
        for folder in (self.top, self.ledger, self.games):
            folder.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.top)], check=True)
        self.env = dict(os.environ, UCDD_LEDGER=str(self.ledger), UCDD_GAMES=str(self.games),
                        UCDD_RECORDING_FLAG=str(root / 'no.flag'),
                        UCDD_METHOD_LOCAL=str(root / 'none.toml'))
        self.env.pop(TOKEN, None)

    def tearDown(self):
        self.tmp.cleanup()

    def guard(self, tool, given):
        call = {'tool_name': tool, 'tool_input': given, 'cwd': str(self.top)}
        done = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(call), capture_output=True,
                              text=True, env=self.env)
        return done.returncode, done.stderr

    def test_1_every_rule_reads_monitor(self):
        wrong = []
        for rule, line, phrase in plants(self.ledger, self.games):
            for tool in ('Bash', 'Monitor'):
                code, err = self.guard(tool, {'command': line, 'description': 'x', 'timeout_ms': 1000})
                if code != 2 or phrase not in err:
                    wrong.append((rule, tool, code, err[:100]))
        self.assertEqual(wrong, [])

    def test_2_plain_monitor_passes(self):
        code, err = self.guard('Monitor', {'command': f'tail -f {self.top}/x.log', 'description': 'x',
                                           'timeout_ms': 1000})
        self.assertEqual((code, err), (0, ''))
        code, err = self.guard('Monitor', {'ws': {'url': 'wss://example.invalid/x'}, 'description': 'x',
                                           'timeout_ms': 1000})
        self.assertEqual((code, err), (0, ''))


if __name__ == '__main__':
    unittest.main()
