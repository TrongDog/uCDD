#!/usr/bin/env python3
"""The guard's watchdogs for sub-agents and workflows (the owner's word of 3 Dec 2026, in the session).

    python3 METHOD/tests/test_guard_agents.py
    UCDD_GUARD_UNDER_TEST=OLD/guard/guard.py python3 METHOD/tests/test_guard_agents.py   the known-bad

Each call goes to the guard as Claude Code sends it (its JSON on stdin), with a recording mark and an
agent count of the test's own (UCDD_RECORDING_FLAG, UCDD_AGENT_COUNT); 86Box is a copy of bash named
86Box, as in test_guard_recording.py. One plant per failure mode:
1. recording (the mark set, 86Box alive): a well-formed Agent and a well-formed Workflow are refused;
   with no mark both pass.
2. a Workflow: the well-formed script passes, given and by scriptPath; refused: no CAPS line, agents
   over 10, tokens over 500,000, rounds over 3, the preamble missing, a bare agent() call, a nested
   workflow() call, a while loop, a for(;;) loop, a saved workflow by name, an unreadable scriptPath.
3. an Agent: refused without its Unit, Stop when or Return line; three to one unit pass and the fourth
   is refused; another unit, and the same unit in another session, pass.
4. a sub-agent's command (the call carries an agent_id): git commit, git -C DIR push, git tag, gh, and
   calbatch.py starting a plan, and 86Box run directly are refused; git log --grep commit, ls and a read of a file pass; the
   session's own git commit is not refused by this rule.
The known-bad (lesson L4): the guard before this change (its HEAD copy beside the live lib) fails 1, 2,
3 and 4, every plant passing with exit 0.

decides = "silent: the owner's word of 3 Dec 2026, in the session: \"Workflows and sub-agents are allowed, as long as proper harnesses, rules and watchdogs are in place to ensure sub-agents do not get stuck looping or burning excessive tokens (like what happened when the system ran out of disk space)\"; the caps the agent's choices (CONTEXT.md, Efficiency)"
lessons_read = "terms: sub-agent, workflow, agent, token, cap, watchdog, guard; lessons: L6, L36, L45, L46, L49, L43, L24, L44, L47; 4 Dec 2026"
"""

from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parent.parent
GUARD = Path(os.environ.get('UCDD_GUARD_UNDER_TEST') or PACKAGE / 'guard' / 'guard.py')
PREAMBLE = (PACKAGE / 'guard' / 'workflow_preamble.js').read_text()
META = "export const meta = { name: 'x', description: 'x' }\n"
CAPS = 'const CAPS = { agents: 4, tokens: 200_000, rounds: 3 }\n'
BODY = ("const out = await parallel(['a', 'b'].map(k => () => capped('read ' + k, { label: k })))\n"
        'for (let round = 0; round < CAPS.rounds; round++) { await capped(\'round\') }\n'
        'return { out, dropped: DROPPED }\n')
GOOD = META + CAPS + PREAMBLE + BODY
AGENT = 'Count the files.\nUnit: u1\nStop when: the count is known.\nReturn: the count.\n'


def bad_scripts():
    """(what, script) for each Workflow plant."""
    return [('no CAPS', META + PREAMBLE + BODY),
            ('agents 11', GOOD.replace('agents: 4', 'agents: 11')),
            ('tokens 500001', GOOD.replace('200_000', '500001')),
            ('rounds 4', GOOD.replace('rounds: 3', 'rounds: 4')),
            ('no preamble', META + CAPS + BODY),
            ('bare agent', GOOD + "await agent('x')\n"),
            ('nested workflow', GOOD + "await workflow('other')\n"),
            ('while', GOOD + 'while (true) { await capped(\'x\') }\n'),
            ('for(;;)', GOOD + 'for (;;) { await capped(\'x\') }\n')]


class Agents(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='guard-agents-')
        self.root = Path(self.tmp.name)
        self.flag = self.root / 'recording.flag'
        self.env = dict(os.environ, UCDD_RECORDING_FLAG=str(self.flag),
                        UCDD_AGENT_COUNT=str(self.root / 'agent_units.json'),
                        UCDD_METHOD_LOCAL=str(self.root / 'none.toml'))
        self.box = None

    def tearDown(self):
        if self.box:
            self.box.kill()
            self.box.wait()
            self.box.stdin.close()
        self.tmp.cleanup()

    def guard(self, tool, given, **more):
        call = dict({'tool_name': tool, 'tool_input': given, 'cwd': str(self.root), 'session_id': 's1'}, **more)
        done = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(call), capture_output=True,
                              text=True, env=self.env)
        return done.returncode, done.stderr

    def test_1_recording(self):
        self.flag.write_text(f'{os.getpid()} abcd1234_a7x.tsv\n')
        fake = self.root / '86Box'
        shutil.copy(os.path.realpath(shutil.which('bash')), fake)
        fake.chmod(0o755)
        self.box = subprocess.Popen([str(fake), '-c', 'read -t 120'], stdin=subprocess.PIPE)
        got = [self.guard('Agent', {'prompt': AGENT, 'description': 'x'})[0],
               self.guard('Workflow', {'script': GOOD})[0]]
        self.box.kill()
        self.box.wait()
        self.flag.unlink()
        got += [self.guard('Agent', {'prompt': AGENT, 'description': 'x'})[0],
                self.guard('Workflow', {'script': GOOD})[0]]
        self.assertEqual(got, [2, 2, 0, 0])

    def test_2_workflow(self):
        wrong = []
        path = self.root / 'wf.js'
        path.write_text(GOOD)
        for given in ({'script': GOOD}, {'scriptPath': str(path)}):
            code, err = self.guard('Workflow', given)
            if code != 0:
                wrong.append(('passed?', list(given), code, err[:120]))
        plants = [(what, {'script': s}) for what, s in bad_scripts()]
        plants += [('by name', {'name': 'saved'}), ('unreadable', {'scriptPath': str(self.root / 'none.js')})]
        for what, given in plants:
            code, err = self.guard('Workflow', given)
            if code != 2 or 'caps' not in err:
                wrong.append(('refused?', what, code, err[:120]))
        self.assertEqual(wrong, [])

    def test_3_agent(self):
        wrong = []
        for line in ('Unit: u1', 'Stop when: the count is known.', 'Return: the count.'):
            code, err = self.guard('Agent', {'prompt': AGENT.replace(line + '\n', ''), 'description': 'x'})
            if code != 2 or 'Unit: NAME' not in err:
                wrong.append(('refused?', 'without ' + line, code, err[:120]))
        codes = [self.guard('Agent', {'prompt': AGENT, 'description': 'x'})[0] for _ in range(4)]
        codes.append(self.guard('Agent', {'prompt': AGENT.replace('u1', 'u2'), 'description': 'x'})[0])
        codes.append(self.guard('Agent', {'prompt': AGENT, 'description': 'x'}, session_id='s2')[0])
        codes.append(self.guard('Task', {'prompt': AGENT, 'description': 'x'})[0])
        if codes != [0, 0, 0, 2, 0, 0, 2]:
            wrong.append(('counts', codes))
        self.assertEqual(wrong, [])

    def test_4_subagent_commands(self):
        wrong = []
        sub = {'agent_id': 'a1', 'agent_type': 'general-purpose'}
        for line in ('git commit -m x', f'git -C {self.root} push origin main', 'git tag v1', 'gh pr list',
                     'python3 runs/calbatch.py runs/abcd1234_x.tsv', '/opt/86Box/86Box -P x'):
            code, err = self.guard('Bash', {'command': line}, **sub)
            if code != 2 or 'sub-agent' not in err:
                wrong.append(('refused?', line, code, err[:120]))
        for line in ('git log --grep commit -1', 'ls', f'cat {self.root}/x.txt'):
            code, err = self.guard('Bash', {'command': line}, **sub)
            if code != 0:
                wrong.append(('passed?', line, code, err[:120]))
        code, err = self.guard('Bash', {'command': 'git commit -m x'})
        if 'sub-agent' in err:
            wrong.append(('the session refused as a sub-agent', code, err[:120]))
        self.assertEqual(wrong, [])


if __name__ == '__main__':
    unittest.main(verbosity=1)
