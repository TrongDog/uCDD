#!/usr/bin/env python3
"""The guard says what is so, and says it once (the owner's decision of 14 Dec 2026, item 5).

    python3 METHOD/tests/test_guard_states.py
    UCDD_GUARD_UNDER_TEST=OLD/guard/guard.py python3 METHOD/tests/test_guard_states.py   the known-bad

The mark is a flag of the test's own (UCDD_RECORDING_FLAG), the state file one of its own (UCDD_GUARD_STATE), a
take's limit 60 s (UCDD_TAKE_LIMIT). An emulator is a copy of bash named as the runners' list names it (86Box,
dosbox-x), waiting on its builtin read, so /proc/PID/exe ends in that name as the real one's does (L9). Each call
goes to the guard as Claude Code sends it (its JSON on stdin):
S1 recording, held      the holder alive (this test's PID), 86Box alive: `echo hi` refused twice (a refusal says
                        its reason each time), naming "86Box PID"; an Agent call refused; then DOSBox-X alone
                        instead: refused, naming "DOSBox-X PID" (the runners' list, not 86Box alone)
S2 recording, not held  the holder alive, no emulator, the mark new: `echo hi` passes, said "recording: ...
                        between takes" once; the second call says nothing
S3 hung                 the holder alive, no emulator, the mark written 120 s ago (past the 60 s limit): the first
                        call passes and says "HUNG"; the second says nothing; --state says "recording mark: HUNG"
S4 stale                the holder gone: the first call says "stale" and "gone", the second nothing
S5 changes              recording between takes, then the holder gone (stale said once), then the mark cleared
                        ("none" said once), then nothing; --state says "recording mark: none"
S6 DOSBox-X by its loader  the holder alive and a fake dosbox-x started through the dynamic loader, as the referee
                        starts (VERSIONS: Debian's ld-linux-x86-64.so.2 runs dosbox-x): refused, naming "DOSBox-X PID"
The known-bad (lesson L4): the guard before this change (its HEAD copy beside the live lib): S1's DOSBox-X said as
86Box, S2 and S4 said again on the second call, S3 said as stale, S5's --state not known; and the guard at 11e044b (by /proc/PID/exe alone) fails S6: it read the
loader's name and never saw the referee.

decides = "the owner's decision of 14 Dec 2026, item 5: \"three states, each named for what it is: recording (holder alive, an emulator alive: the session is held); stale (holder gone: not held); hung (holder alive, no emulator for longer than a take's limit: not held, and said plainly as hung); 'an emulator' means either one the runners use, by the same list the runners use; a state is announced when it begins or changes, not on every command; the session-start recall carries the state on its own line. With a plant for each state.\""
lessons_read = "terms: deadline, wait, runner, hang, watchdog, guard, emulator, timeout; lessons: L6, L4, L2, L9, L38, L1, L3, L36, L37, L41, L15, L22, L39, L45, L46, L55, L25, L27, L29, L31, L24, L26, L44, L52, L23; 14 Dec 2026"
"""

from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

PACKAGE = Path(__file__).resolve().parent.parent
GUARD = Path(os.environ.get('UCDD_GUARD_UNDER_TEST') or PACKAGE / 'guard' / 'guard.py')
AGENT = {'description': 'x', 'prompt': 'Unit: x\nStop when: x\nReturn: x'}


class States(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='guard-states-')
        self.root = Path(self.tmp.name)
        self.flag = self.root / 'recording.flag'
        self.env = dict(os.environ, UCDD_RECORDING_FLAG=str(self.flag), UCDD_GUARD_STATE=str(self.root / 'state.json'),
                        UCDD_TAKE_LIMIT='60', UCDD_METHOD_LOCAL=str(self.root / 'none.toml'),
                        UCDD_AGENT_COUNT=str(self.root / 'agent_units.json'))
        self.boxes = []

    def tearDown(self):
        for box in self.boxes:
            box.kill()
            box.wait()
            box.stdin.close()
        self.tmp.cleanup()

    def emulator(self, name):
        fake = self.root / name
        shutil.copy(os.path.realpath(shutil.which('bash')), fake)
        fake.chmod(0o755)
        box = subprocess.Popen([str(fake), '-c', 'read -t 120'], stdin=subprocess.PIPE)
        self.boxes.append(box)
        time.sleep(0.2)
        return box

    def mark(self, holder, age=0):
        self.flag.write_text(f'{holder} abcd1234_a7r.tsv\n')
        then = time.time() - age
        os.utime(self.flag, (then, then))

    def dead_pid(self):
        dead = subprocess.Popen(['true'])
        dead.wait()
        return dead.pid

    def guard(self, tool='Bash', given=None):
        """(exit code, the announcement or '', stderr)."""
        call = {'tool_name': tool, 'tool_input': given or {'command': 'echo hi'}, 'cwd': str(self.root),
                'session_id': 'test-states'}
        done = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(call), capture_output=True, text=True,
                              env=self.env)
        out = done.stdout.strip()
        said = json.loads(out).get('systemMessage', '') if out.startswith('{') else ''
        return done.returncode, said, done.stderr

    def state_line(self):
        done = subprocess.run([sys.executable, str(GUARD), '--state'], input='{}', capture_output=True, text=True,
                              env=self.env)
        return done.stdout.strip()

    def test_s1_recording_held(self):
        self.mark(os.getpid())
        box = self.emulator('86Box')
        first, second = self.guard(), self.guard()
        agent = self.guard('Agent', AGENT)
        box.kill()
        box.wait()
        self.emulator('dosbox-x')
        dbx = self.guard()
        self.assertEqual([(c, 'recording:' in e and '86Box PID' in e) for c, _, e in (first, second)],
                         [(2, True), (2, True)])
        self.assertEqual(agent[0], 2)
        self.assertEqual((dbx[0], 'DOSBox-X PID' in dbx[2]), (2, True))

    def test_s6_dosbox_x_through_its_loader(self):
        loader = Path('/lib64/ld-linux-x86-64.so.2')
        if not loader.exists():
            self.skipTest('no /lib64/ld-linux-x86-64.so.2 on this machine')
        self.mark(os.getpid())
        fake = self.root / 'dosbox-x'
        shutil.copy(os.path.realpath(shutil.which('bash')), fake)
        fake.chmod(0o755)
        box = subprocess.Popen([str(loader), '--library-path', '/nowhere', str(fake), '-c', 'read -t 120'],
                               stdin=subprocess.PIPE)
        self.boxes.append(box)
        time.sleep(0.2)
        code, _, err = self.guard()
        self.assertEqual((code, 'DOSBox-X PID' in err), (2, True), err)

    def test_s2_recording_not_held(self):
        self.mark(os.getpid())
        first, second = self.guard(), self.guard()
        self.assertEqual((first[0], 'recording mark: recording:' in first[1], 'between takes' in first[1]),
                         (0, True, True))
        self.assertEqual((second[0], second[1]), (0, ''))

    def test_s3_hung(self):
        self.mark(os.getpid(), age=120)
        first, second = self.guard(), self.guard()
        self.assertEqual((first[0], first[1].startswith('recording mark: HUNG')), (0, True))
        self.assertEqual((second[0], second[1]), (0, ''))
        self.assertTrue(self.state_line().startswith('recording mark: HUNG'), self.state_line())

    def test_s4_stale(self):
        self.mark(self.dead_pid())
        first, second = self.guard(), self.guard()
        self.assertEqual((first[0], 'stale' in first[1], 'gone' in first[1]), (0, True, True))
        self.assertEqual((second[0], second[1]), (0, ''))

    def test_s5_changes(self):
        self.mark(os.getpid())
        said = [self.guard()[1]]
        self.mark(self.dead_pid())
        said += [self.guard()[1], self.guard()[1]]
        self.flag.unlink()
        said += [self.guard()[1], self.guard()[1]]
        self.assertEqual([('recording:' in s, 'stale' in s, 'none' in s) for s in said],
                         [(True, False, False), (False, True, False), (False, False, False),
                          (False, False, True), (False, False, False)])
        self.assertEqual(self.state_line(), 'recording mark: none: no mark, nothing holds the session.')


if __name__ == '__main__':
    unittest.main(verbosity=1)
