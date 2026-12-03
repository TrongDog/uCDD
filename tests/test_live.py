#!/usr/bin/env python3
"""The session-start recall's first line says whether the guard refused its token line in this session
(the owner's decision of 3 Dec 2026, item 3).

    python3 METHOD/tests/test_live.py
    UCDD_RECALL_UNDER_TEST=OLD/hooks/session-recall.sh python3 METHOD/tests/test_live.py   the known-bad

Each case gives the recall the SessionStart hook's JSON on stdin (its cwd), with HOME a folder of the
test's own, so only the settings the case writes are read:
1. the plant: a session started elsewhere (a folder with no .claude, a user settings file with no
   PreToolUse hook): the recall's first line reads "hooks not live";
2. a session started in a folder whose .claude/settings.json names this package's guard for Bash: the
   first line reads "hooks: live" and names that file;
3. a folder whose settings name a Bash hook that refuses nothing (`true`): "hooks not live";
4. live.py --quiet-if-live (the user-level hook) prints nothing in case 2's folder and the not-live line
   in case 1's;
5. a session started in case 2's folder (CLAUDE_PROJECT_DIR) whose shell has moved to a subfolder with no
   settings (the JSON's cwd, as at a compaction after a cd): "hooks: live". Its known-bad is live.py
   before 3 Dec 2026's second change (the JSON's cwd read as the start folder): it read "not live".
The known-bad (lesson L4): the recall before this change (its HEAD copy) fails 1, 2 and 3 (its first
line is the recall's header, or nothing outside the top folder); 4 does not use the recall.

decides = "the owner's decision of 3 Dec 2026, item 3: \"The session-start recall says, as its first line, whether the guard refused its own token line in this session. With its plant: a session started elsewhere reads 'hooks not live'.\""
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
RECALL = Path(os.environ.get('UCDD_RECALL_UNDER_TEST') or PACKAGE / 'hooks' / 'session-recall.sh')
LIVE = PACKAGE / 'hooks' / 'live.py'
GUARD = PACKAGE / 'guard' / 'guard.py'
TOKEN = 'UCDD_LEDGER_' + 'RUNNER'


class Live(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='live-')
        root = Path(self.tmp.name)
        self.home, self.elsewhere, self.top, self.loose = (root / n for n in ('home', 'elsewhere', 'top',
                                                                               'loose'))
        for folder in (self.home / '.claude', self.elsewhere, self.top / '.claude', self.loose / '.claude'):
            folder.mkdir(parents=True)
        (self.home / '.claude' / 'settings.json').write_text(json.dumps({'hooks': {'SessionStart': [
            {'hooks': [{'type': 'command', 'command': f'python3 {LIVE} --quiet-if-live'}]}]}}))
        self.write_settings(self.top, f'python3 {GUARD}')
        self.write_settings(self.loose, 'true')
        self.env = {k: v for k, v in os.environ.items() if k not in (TOKEN, 'CLAUDE_PROJECT_DIR')}
        self.env.update(HOME=str(self.home), UCDD_RECORDING_FLAG=str(root / 'no.flag'))

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def write_settings(folder, command):
        (folder / '.claude' / 'settings.json').write_text(json.dumps({'hooks': {'PreToolUse': [
            {'matcher': 'Bash|Monitor|Write', 'hooks': [{'type': 'command', 'command': command}]}]}}))

    def run_hook(self, program, folder, project=None):
        call = json.dumps({'hook_event_name': 'SessionStart', 'source': 'startup', 'cwd': str(folder)})
        env = dict(self.env, CLAUDE_PROJECT_DIR=str(project)) if project else self.env
        done = subprocess.run(program, input=call, capture_output=True, text=True, cwd=folder, env=env)
        return done.stdout

    def first_line(self, folder):
        return (self.run_hook(['bash', str(RECALL)], folder).splitlines() or [''])[0]

    def test_1_elsewhere_reads_not_live(self):
        self.assertIn('hooks not live', self.first_line(self.elsewhere))

    def test_2_top_folder_reads_live(self):
        line = self.first_line(self.top)
        self.assertTrue(line.startswith('hooks: live'), line)
        self.assertIn(str(self.top / '.claude' / 'settings.json'), line)

    def test_3_hook_that_refuses_nothing(self):
        self.assertIn('hooks not live', self.first_line(self.loose))

    def test_4_quiet_if_live(self):
        quiet = [sys.executable, str(LIVE), '--quiet-if-live']
        self.assertEqual(self.run_hook(quiet, self.top), '')
        self.assertIn('hooks not live', self.run_hook(quiet, self.elsewhere))

    def test_5_started_in_top_shell_moved(self):
        moved = self.top / 'sub'
        moved.mkdir()
        line = (self.run_hook([sys.executable, str(LIVE)], moved, project=self.top).splitlines() or [''])[0]
        self.assertTrue(line.startswith('hooks: live'), line)


if __name__ == '__main__':
    unittest.main()
