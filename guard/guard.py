#!/usr/bin/env python3
"""A Claude Code PreToolUse hook: the method's seatbelts.

Refuses, with exit 2 and the reason shown to Claude:
- a git command that skips or moves the hooks: commit -n or --no-verify,
  merge --no-verify, core.hooksPath on the command line or set with config;
- a write to the results ledger other than by a runner: an edit of its
  files, a shell command that names them, ledger.py record or commit-runs
  typed by hand, and the runners' token (RUNNER_TOKEN) set by hand;
- a git command that stages, restores or checks out a path the guard
  protects, the ledger's folder or the game library (git_write_refusal);
- anything that reaches the upstream author: a push to his repository, a
  pull request, issue or comment there (gh or the GitHub tools), and a gh
  pr create that does not name the fork;
- a write into the game library (method.toml [games] paths): we never patch
  or alter game code, so nothing there is edited, moved, removed or
  overwritten; reading and copying out are fine;
- a commit made through the GitHub tools, which skips the commit-msg hook;
- while 86Box records, any command but the runner's own wait (RECORDING);
- a sub-agent or a workflow while 86Box records, a workflow without its caps
  declared and checked, a sub-agent without its unit, stop and return lines
  or a fourth to one unit, and a sub-agent's commit, push or runner.
A person who needs the escape types the command in their own shell.

Sub-agents and workflows (the owner's word of 3 Dec 2026, in the session:
"Workflows and sub-agents are allowed, as long as proper harnesses, rules and
watchdogs are in place to ensure sub-agents do not get stuck looping or
burning excessive tokens"; the caps the agent's choices, CONTEXT.md
"Efficiency"). An Agent (or Task) or Workflow call is refused while the
recording mark holds (its commands run on this host: L6; two sub-agent hits
of 6 Nov 2026 beside a recording). A Workflow's script (given, or read from
its scriptPath; a saved workflow by name is refused) holds a CAPS line,
agents at most 10, output tokens at most 500,000, rounds at most 3, and
workflow_preamble.js whole, whose capped() checks both before every agent
from budget.spent() at the script's start; outside the preamble it has no
agent call, no nested workflow call and no while, do or for(;;) loop (read as
text: a comment naming one is refused too). The tokens cap is checked before
each agent starts, so agents already running may pass it by what they spend.
An Agent's prompt carries "Unit: NAME", "Stop when: ..." and "Return: ..."
lines, and at most 3 go to one unit in a session, counted in the top folder's
.claude/agent_units.json (by session_id and unit; a refused call is not
counted, one the person then declines is). A command sent by a sub-agent (the
hook's call carries an agent_id) is refused when it commits, pushes or writes
history with git, runs gh, runs a runner (calbatch.py, plan_run.py,
sweep.py, sndreg, regress.sh, bset.sh, and the names the local file's [guard]
subagent_runners adds), or runs an emulator that records. Every other rule reads a
sub-agent's calls as the session's. tests/test_guard_agents.py is the test.
lessons_read (4 Dec 2026, sub-agents) = "terms: sub-agent, workflow, agent, token, cap, watchdog, guard; lessons: L6, L36, L45, L46, L49, L43, L24, L44, L47; 4 Dec 2026"

A Monitor's command is a shell line as a Bash command is, and every rule
above reads it (the owner's decision of 3 Dec 2026, item 5: "The guard reads
Monitor's commands under every rule, with a plant for each"). Until then
only the recording rule read it, and the rest passed a Monitor unread.
tests/test_guard_monitor.py is the test: one plant per rule.
lessons_read (3 Dec 2026, item 5) = "terms: guard, monitor, hook, session, launcher, plant; lessons: L37, L10, L48, L49, L24; 3 Dec 2026"

While 86Box records (the owner's decision of 11 Nov 2026 on the 09:45Z report,
item 5: "While 86Box records, the session's command guard refuses any command
but the runner's own wait; Edit and Write of text stay open. The runner sets
the mark and clears it. A mark with no 86Box alive is reported as stale and
does not hold the session. Its plant: a command issued during a recording is
refused"; two L6 hits in two days, each found by reading the log afterwards).
The mark is the bench's runs/recording.flag, which the runners set and clear
(calbatch.py, plan_run.py: their PID first), found from this file's place as
the bench's pre-commit finds it. While it is set and an emulator that records
is alive (a process whose executable is 86Box, or DOSBox-X, the referee, whose
takes calbatch.py records as well: the agent's choice), a Bash or Monitor
command is refused unless the line is the runner's own wait and nothing else
(is_wait: `python3 runs/calbatch.py PLAN.tsv --wait [first] [--log LOG]`, or
plan_run.py the same, a cd before it allowed; no redirect, variable or
substitution). Edit, Write and Read are not commands and stay open. A mark
with no emulator alive does not hold the session. tests/test_guard_recording.py
is the test.

The mark's states, said once (the owner's decision of 14 Dec 2026, item 5: "The
guard says what is so, and says it once": three states, each named for what it
is; "an emulator" by the runners' own list; a state announced when it begins or
changes, not on every command; the session-start recall carries it on its own
line; a plant for each). Until then every command beside a mark with no
emulator printed "stale", its holder alive or not, and the hung plan b4efd0be's
27 h read as stale on every call. mark_state reads:
- recording: the holder alive and an emulator alive (methodlib.EMULATORS, the
  list boxcheck reads too: 86Box, DOSBox-X): the session is held. The holder
  alive and no emulator for less than a take's limit (between takes, a take's
  set-up) is recording too, the session not held (the agent's reading: the
  decision's three states, and the hold as the 11 Nov decision set it);
- hung: the holder alive and no emulator for longer than a take's limit (the
  bench's thresholds.toml take_limit_s), counted from the last time the guard
  saw one under this mark, else from the mark's own time: not held, said as
  HUNG with what to do;
- stale: the holder gone: not held (an emulator still alive is named);
- none: no mark; said once when a mark announced before is gone.
What was last announced, per mark, and when an emulator was last seen are kept
in the top folder's .claude/guard_state.json (UCDD_GUARD_STATE for the tests).
A refusal says its reason every time; an announcement is said once.
`guard.py --state` prints the line for the session-start recall.
tests/test_guard_states.py is the test, a plant for each state.
lessons_read (14 Dec 2026, item 5) = "terms: deadline, wait, runner, hang, watchdog, guard, emulator, timeout; lessons: L6, L4, L2, L9, L38, L1, L3, L36, L37, L41, L15, L22, L39, L45, L46, L55, L25, L27, L29, L31, L24, L26, L44, L52, L23; 14 Dec 2026"
lessons_read (11 Nov 2026, item 5) = "terms: guard, recording, flag, runner, plan, wait, lessons, hook; lessons: L6, L11, L2, L9, L38, L1, L3, L21, L33, L36, L5, L37, L10, L39, L45, L46, L48, L25, L31, L24, L44; 11 Nov 2026"

A shell line is read command by command (bash_refusal), with the shell's own
line structure first made plain (shell_text: an unquoted newline is a command
break, a backslash-newline is joined, comments and here-document bodies are
taken out, so a second line and an apostrophe in a body no longer hide a
command). The line's own variables (NAME=VALUE alone, export NAME=VALUE and
the like) are read into the words of the commands after them, then the
guard's environment, the program's name among them (G=git; $G add -A); PWD
and OLDPWD follow the line's cd. cd, pushd, popd and env -C are followed; where
the guard cannot follow (cd -, popd, a folder still unknown, after eval or
source) the folder is UNKNOWN. A command substitution ($( ), <( ), >( )) is
a command of its own, and the word it stood in is unknown. Shell keywords
(if, then, do, '{' ...) and launchers (env, nohup ...) are taken off before
the program. Code given to a shell with -c or to eval is read as a line of
its own, with the line's variables and again with only the command's own (a
child shell sees only what is exported). The rules other than git's read
each word as the shell will pass it.

Git writes (the owner's decision of 6 Nov 2026 on question 67 (7): "the guard
treats a git command that stages, restores or checks out a guard-protected
path as a write to it"). A git command is read from its words, the folder it
runs in (the hook's cwd, a cd earlier on the same line, env -C, -C) and its
work tree's top (git rev-parse; --work-tree or GIT_WORK_TREE when given).
What it reaches: its pathspecs (git's ':/', ':!' and ':(...)' magic read; a
pattern read as the folder its fixed part names, ':(icase)' as its root),
and for a whole-tree form the whole work tree (add -A, -u, -p with no path;
commit -a; a branch checkout or switch; checkout -f; reset with no path,
with a commit alone (--soft too) or with --hard; stash) or the folder it
runs in (clean). The commands that write the work tree from commits (merge,
rebase, cherry-pick, revert, pull, am, apply) reach the whole of it. With a
git dir (--git-dir, GIT_DIR) the repository it names is reached as well:
its index takes the paths. Dry runs and the read-only commands (log, show,
diff, status, cat-file, ls-files, blame ...) reach nothing. A command that
reaches a protected path is refused; so in the top folder, which holds the
ledger and the libraries, no whole-tree form passes and files are named.
Where the words cannot say, the reading is wide, never narrow (this reading,
the bare reset and reset --soft, and the commands that write from commits:
the agent's choice, confirmed by the owner 6 Nov 2026 (68.1), applied): a word
that may be a branch or a path reaches the whole tree unless it is a path that
exists; an exclusion frees only a path it names literally (':!*.md' frees
nothing); a writing command whose folder, git dir or a path is not known
before the line runs (a variable the line does not set, a substitution, a
backquote, UNKNOWN, a git dir not named .git) is refused; a GIT_WORK_TREE or
GIT_DIR the line sets is read with it and without it (git sees it only when
it is exported, which the guard does not follow). The index, the .gitignore
and what is changed are not read (the runs file is changed between plans
nearly always). A redirect into the ledger's files on a git command line is
refused as the other shell commands' are. Not read: git aliases and shell
aliases, a pathspec file's contents (refused as wide), launchers other than
LAUNCHERS (sudo, xargs, find -exec, timeout ...), the code of a substitution
inside double quotes or of a backquote (the word itself is unknown), git
init or clone into a library, commit --amend over a runs file commit, a push
from a folder the guard cannot read (judged by the remote's name alone), a
program named by a variable the line does not set ($EDITOR), and a launcher
named by one.

The runners' token (the same decision: "`ledger.py commit-runs` refuses to
run unless invoked by calbatch (a token calbatch sets), so a hand invocation
fails"): the runners set RUNNER_TOKEN for their own commit-runs call. A shell
command that sets it (before a command, through env, export or declare, or
in code given to a shell or an interpreter) and ledger.py commit-runs typed
by hand are refused; ledger.py itself refuses a token that does not name its
parent runner. Built, not run (6 Nov 2026; revised the same day on the
review: pattern exclusions, the line's variables, unknown folders and paths,
sh -c and eval, the git dir's repository; and again with the agent's choices
confirmed by the owner 6 Nov 2026 (68.1) applied: a program named by a variable
the line sets).

lessons_read = "terms: guard, git, ledger, token, runner, commit, hook, shell, variable; lessons: L38, L1, L9, L20, L40, L33, L10, L21, L22, L39, L31, L32, L24, L36, L23; 6 Nov 2026"
"""

from pathlib import Path
import json
import os
import re
import shlex
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
import methodlib  # noqa: E402

DECISION_67 = "the owner's decision of 6 Nov 2026 on question 67 (7)"
# The runners' token: tools/ledger.py's RUNNER_TOKEN, the same name (tests/test_commit_token.py
# checks that the two agree).
RUNNER_TOKEN = 'UCDD_LEDGER_RUNNER'

WHY = 'Refused by the method guard: {what}. {advice}'
PUSH_HOOK = ('Pushes go through the pre-push hook, which reads every commit about to leave against '
             'the [[banned]] list. If the hook is wrong, say so and fix the hook; a word that is someone '
             'or something else is the owner\'s to approve in method.local.toml.')
HOOKS = ('Commits go through the commit-msg hook. If the hook is wrong, say so and fix '
         'the hook, or ask the owner to make the commit in his own shell.')
LEDGER = ('Only the runners write the ledger, after a run is judged. Read it with '
          'ledger.py show, spot or audit.')
GIT_LEDGER = (f'A git command that stages, restores or checks out a path the guard protects is a '
              f'write to it ({DECISION_67}). The runners commit the runs file (ledger.py '
              "commit-runs, at a plan's end) and plan.py --save commits a saved plan (ledger.py "
              'commit-plan TAG, when that commit was refused). In the top folder name the files you '
              'stage, restore or commit (git add FILE, git restore --staged FILE, git commit -m MSG '
              '-- FILE): a whole-tree form (-a, -A, ., stash, a reset with no path, a branch '
              'checkout) reaches the ledger too. the owner can run it in his own shell.')
# advice text is formatted with fork=: no braces in it
GIT_UNREAD = ('A git command that stages, restores or checks out is read before it runs '
              f'({DECISION_67}); where its folder, its git dir or a path is not known until then (a '
              'variable the line does not set, a command substitution, a backquote, cd - or popd, '
              'a cd after eval or source, a git dir not named .git) it may reach the ledger or a '
              'game library, so it is refused. Name the folder and the files in the command '
              'itself, or set the variable earlier on the same line.')
TOKEN = (f'The runners (calbatch.py, plan_run.py, sndreg) set {RUNNER_TOKEN} for their own '
         "commit-runs call at a plan's end; a hand commit of the runs file fails "
         f'({DECISION_67}: "`ledger.py commit-runs` refuses to run unless invoked by calbatch (a '
         'token calbatch sets), so a hand invocation fails"). the owner can commit it in his own shell.')
UPSTREAM = ('Nothing from this fork goes to the upstream author (the owner, 20 Oct 2026). '
            'Pull requests, if any, go to {fork} only.')
GAMES = ('We never patch or alter game code (the owner, 20 Oct 2026): every game runs as it was '
         'sold. Copy what you need to study out of the library; the fix belongs in the driver.')
GITHUB_FILES = ('Commits go through git on the bench, where the commit-msg hook checks them; the '
                'GitHub tools would skip it.')
# Commands that change the files they are given, and those that change only
# their last argument.
# While 86Box records (the docstring). UCDD_RECORDING_FLAG names another mark (the tests), as for the
# bench's pre-commit, which finds the bench's from its own place (<bench>/runs/src/method/bench/hooks).
RECORDING_FLAG = Path(os.environ.get('UCDD_RECORDING_FLAG') or
                      Path(__file__).resolve().parents[3] / 'recording.flag')
RECORDERS = methodlib.EMULATOR_EXE                      # an executable's file name, from its start: the runners' list
# The mark's states (the owner's decision of 14 Dec 2026, item 5): what was last announced, per mark, and when an
# emulator was last seen under it. UCDD_GUARD_STATE names another file (the tests); the top folder's .claude beside
# agent_units.json otherwise.
GUARD_STATE = Path(os.environ.get('UCDD_GUARD_STATE') or
                   Path(__file__).resolve().parents[5] / '.claude' / 'guard_state.json')


def take_limit():
    """A take's limit: UCDD_TAKE_LIMIT (the tests), else the bench's thresholds.toml [bounds] take_limit_s beside the
    mark (runs/rec), else 1050 s, its value when this was written."""
    given = os.environ.get('UCDD_TAKE_LIMIT')
    if given:
        return float(given)
    try:
        with open(RECORDING_FLAG.parent / 'rec' / 'thresholds.toml', 'rb') as f:
            import tomllib
            return float(tomllib.load(f)['bounds']['take_limit_s'])
    except (OSError, KeyError, ValueError):
        return 1050.0
WAITERS = {'calbatch.py', 'plan_run.py'}               # the runners whose --wait is their own wait
COMMAND_TOOLS = {'Bash', 'Monitor'}
RECORDING = ("Nothing else runs on the host while an emulator records (L6; the owner's decision of 11 Nov 2026 on "
             "the 09:45Z report, item 5): the one command that passes is the runner's own wait, alone on its "
             "line, a cd before it allowed: python3 runs/calbatch.py PLAN.tsv --wait [first] (plan_run.py the "
             "same). Edit and Write of text stay open. The runner clears the mark at the plan's end.")
# What each state says, once, when it begins or changes (the owner's decision of 14 Dec 2026, item 5)
SAID = {
    'recording': 'recording: the mark ({mark}) names its runner, PID {holder}, alive; {emulators}. {held}',
    'hung': ('HUNG: the mark ({mark}) names its runner, PID {holder}, alive, but no emulator has run for {quiet:.0f} s, '
             'past a take\'s limit of {limit:.0f} s: the plan is hung. The session is not held. End the runner by its '
             'PID, clear the mark as the runner clears it, and read the plan\'s log.'),
    'stale': ('stale: the mark ({mark}) names a runner, PID {holder}, that is gone{orphans}. The session is not held. '
              'Clear the mark as the runner clears it (its PID first); the guard does not remove it.'),
    'none': 'none: no mark, nothing holds the session.',
}
# Sub-agents and workflows (the docstring's "Sub-agents and workflows"). Advice text is formatted with fork=:
# no braces in it (the preamble is in its own file for that reason).
AGENT_TOOLS = {'Agent', 'Task'}                         # Task: the Agent tool's older name
WORKFLOW_TOOLS = {'Workflow'}
CAPS_MOST = {'agents': 10, 'tokens': 500_000, 'rounds': 3}
UNIT_MOST = 3                                           # single sub-agents per unit, per session
PREAMBLE_FILE = Path(__file__).resolve().parent / 'workflow_preamble.js'
CAPS_LINE = re.compile(r'^const CAPS = \{ *agents: *(\d+), *tokens: *([\d_]+), *rounds: *(\d+) *\}\s*$', re.M)
AGENT_CALL = re.compile(r'\bagent\s*\(')
OPEN_LOOP = re.compile(r'\bwhile\s*\(|\bfor\s*\(\s*;\s*;|\bdo\s*\{')
NESTED = re.compile(r'\bworkflow\s*\(')
UNIT_LINES = (re.compile(r'^Unit: *(\S.*?)\s*$', re.M), re.compile(r'^Stop when: *\S', re.M),
              re.compile(r'^Return: *\S', re.M))
AGENT_COUNT = Path(os.environ.get('UCDD_AGENT_COUNT') or
                   Path(__file__).resolve().parents[5] / '.claude' / 'agent_units.json')
# the bench's runners; the local file's [guard] subagent_runners adds the bench's own names the method's text may not hold
SUB_RUNNERS = ({'calbatch.py', 'plan_run.py', 'sweep.py', 'sndreg', 'regress.sh', 'bset.sh'} |
               set(methodlib.CONFIG.get('guard', {}).get('subagent_runners', [])))
SUB_GIT = {'commit', 'push', 'tag', 'merge', 'rebase', 'reset', 'cherry-pick', 'revert', 'am', 'pull', 'stash'}
OWNERS_WORD = ("the owner's word of 3 Dec 2026: \"Workflows and sub-agents are allowed, as long as proper "
               'harnesses, rules and watchdogs are in place to ensure sub-agents do not get stuck looping or '
               'burning excessive tokens\"')
AGENTS_RECORDING = (f'No sub-agent or workflow while 86Box records (L6; {OWNERS_WORD}): its commands run on '
                    'this host. Wait for the plan to end.')
WORKFLOW_CAPS = (f'A workflow declares its caps and checks them before every agent ({OWNERS_WORD}). The '
                 'script holds, after its meta, the line const CAPS = (agents: N, tokens: T, rounds: R) written '
                 'with braces, N at most 10, T at most 500000, R at most 3, then the text of '
                 'METHOD/guard/workflow_preamble.js whole; every agent goes through capped(prompt, opts), the '
                 'one agent call is the preamble\'s, no nested workflow call, and no while, do or for(;;) '
                 'loop: a loop of rounds is for (let round = 0; round < CAPS.rounds; round++). A saved '
                 'workflow by name is refused (its script is not read here): pass the script.')
AGENT_FORM = (f'A sub-agent has a narrow scope, a stop condition and a bounded return ({OWNERS_WORD}): its '
              'prompt carries three lines of their own, "Unit: NAME", "Stop when: ..." and "Return: ..." '
              '(counts and paths; bodies to the scratchpad), and at most 3 sub-agents go to one unit.')
SUBAGENT_WRITES = (f'A sub-agent never records, starts a plan, commits or pushes ({OWNERS_WORD}; CONTEXT.md, '
                   'Efficiency): it returns its result to the session, which does those.')

CHANGES_ARGS = {'rm', 'mv', 'truncate', 'touch', 'chmod', 'chown', 'tee', 'patch', 'shred', 'ln'}
CHANGES_LAST = {'cp', 'install', 'rsync', 'xxd'}
EDITS_IN_PLACE = {'sed', 'perl', 'ruby'}
# git commit's short options that take a value: the rest of the cluster is
# that value, so an "n" after one of them is not --no-verify.
COMMIT_VALUE_OPTIONS = set('mFCctSu')
GH_WRITES = {'create', 'comment', 'edit', 'close', 'reopen', 'merge', 'review', 'ready',
             'lock', 'unlock', 'delete', 'transfer', 'pin', 'develop'}
READ_PREFIXES = ('get_', 'list_', 'search_')
OWNER = methodlib.CONFIG['upstream']['owner'].lower()
FORK = methodlib.CONFIG['upstream']['fork']

PUNCTUATION = ';&|()'
# A here-document's operator and its delimiter word (<<WORD, <<-WORD, <<'WORD', << "WORD", <<\WORD)
HEREDOC = re.compile(r"<<(-?)[ \t]*\\?(['\"]?)([A-Za-z_][\w.-]*)\2")
# A shell variable in a word, $NAME or ${NAME}; any other $ form ($1, ${X:-y}) stays as written.
VARIABLE = re.compile(r'\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})')
NAME = re.compile(r'[A-Za-z_]\w*\Z')
# What stands in a word for a command substitution, and the folder after a cd the guard cannot
# follow: neither is known before the line runs (unread() says so of any word holding a $ or a `).
SUBSTITUTED = '${...}'
UNKNOWN = SUBSTITUTED
# Shell keywords that can stand before a command's program.
RESERVED = {'!', '{', '}', 'if', 'then', 'else', 'elif', 'fi', 'do', 'done', 'while', 'until'}
# Launchers that run the command after them: taken off with their options before the program is
# read, each with its options that take a value (env's NAME=VALUE words count as assignments, env
# -C moves the folder, env -S's string is the command).
LAUNCHERS = {'env': {'-u', '--unset', '-C', '--chdir', '-S', '--split-string'},
             'command': set(), 'builtin': set(), 'exec': {'-a'}, 'nohup': set(), 'setsid': set(),
             'time': {'-o', '--output', '-f', '--format'}}
# Builtins that set a variable, and the shells and interpreters whose code can (with python*).
ASSIGNERS = {'export', 'declare', 'typeset', 'local', 'readonly'}
SHELLS = {'sh', 'bash', 'dash', 'zsh', 'ksh'}
INTERPRETERS = SHELLS | {'perl', 'ruby', 'node'}
SHELL_VALUES = {'-o', '+o', '-O', '+O', '--rcfile', '--init-file'}     # bash -o pipefail -c ...

# git subcommands that stage, restore or check out the paths they reach: {name: (short options
# that take a value, short options whose value is only the rest of their cluster, long options
# that take a value)}. How each one's words are read is git_reach's.
PATH_WRITES = {
    'add': ('', '', {'--chmod', '--pathspec-from-file'}),
    'stage': ('', '', {'--chmod', '--pathspec-from-file'}),
    'rm': ('', '', {'--pathspec-from-file'}),
    'mv': ('', '', set()),
    'restore': ('s', '', {'--source', '--conflict', '--pathspec-from-file'}),
    'checkout': ('bB', '', {'--orphan', '--conflict', '--pathspec-from-file'}),
    'switch': ('cC', '', {'--create', '--force-create', '--orphan', '--conflict'}),
    'reset': ('', '', {'--pathspec-from-file'}),
    'stash': ('m', '', {'--message', '--pathspec-from-file'}),
    'clean': ('e', '', {'--exclude'}),
    'commit': ('mFCct', 'Su', {'--message', '--file', '--reuse-message', '--reedit-message',
                               '--fixup', '--squash', '--template', '--author', '--date',
                               '--cleanup', '--trailer', '--pathspec-from-file'}),
    'update-index': ('', '', {'--cacheinfo', '--chmod'}),
    'checkout-index': ('', '', {'--prefix', '--stage'}),
}
# git subcommands that write the work tree from commits, whatever paths they name
TREE_WRITES = {'merge', 'rebase', 'cherry-pick', 'revert', 'pull', 'am', 'apply'}
APPLY_READS = {'--check', '--stat', '--numstat', '--summary'}     # git apply that writes nothing
WHOLE, HERE = object(), object()     # a command reaches the whole work tree, the folder it runs in


def read_bodies(line, at, bodies):
    """The here-document bodies that start at AT, one per (word, dash) in BODIES, each ending at a
    line that is its word (its leading tabs taken off with <<-): (where LINE goes on after them,
    their texts)."""
    texts = []
    for word, dash in bodies:
        lines = []
        while at < len(line):
            end = line.find('\n', at)
            end = len(line) if end < 0 else end
            text, at = line[at:end], end + 1
            if (text.lstrip('\t') if dash else text) == word:
                break
            lines.append(text)
        texts.append('\n'.join(lines))
    return min(at, len(line)), texts


def quoted(text):
    """TEXT as one single-quoted shell word."""
    return "'" + text.replace("'", "'\\''") + "'"


def shell_text(line):
    """LINE as shlex should read it: each unquoted newline a ';' (the shell's own command break,
    which shlex reads as a space), a backslash-newline joined, comments taken out, and each
    here-document's body made one word after its operator, '<<WORD' and its lines (a body is the
    command's input, not commands, and an apostrophe in one would leave shlex a quote it cannot
    close; the git rules skip the word, the token and ledger rules read it). Quotes are followed
    as the shell does; a here-document inside double quotes ("$(cat <<'EOF' ...)") stays as it
    is."""
    out, quote, start, bodies, index = [], None, True, [], 0
    while index < len(line):
        char = line[index]
        if quote == "'":
            quote = None if char == "'" else quote
        elif char == '\\' and index + 1 < len(line):
            if line[index + 1] != '\n':
                out.append(line[index:index + 2])
            index, start = index + 2, False
            continue
        elif quote == '"':
            quote = None if char == '"' else quote
        elif char in '\'"':
            quote = char
        elif char == '#' and start:
            end = line.find('\n', index)
            index = len(line) if end < 0 else end
            continue
        elif char == '<' and line.startswith('<<<', index):
            out.append('<<<')                           # a here-string: no body
            index, start = index + 3, False
            continue
        elif char == '<' and HEREDOC.match(line, index):
            found = HEREDOC.match(line, index)
            bodies.append((found.group(3), bool(found.group(1)), len(out)))
            out.append(found.group(0))
            index, start = found.end(), False
            continue
        elif char == '\n':
            index, texts = read_bodies(line, index + 1, [(word, dash) for word, dash, _ in bodies])
            for (word, _, position), text in zip(bodies, texts):
                out[position] += ' ' + quoted(f'<<{word}\n{text}')
            out.append(' ; ')
            bodies, start = [], True
            continue
        out.append(char)
        start = quote is None and char in ' \t;&|()'
        index += 1
    return ''.join(out)


def commands(line):
    """The words of each simple command in a shell line (shell_text's). A command substitution
    ($( ), and <( ) and >( )) is a command of its own, yielded when it closes, and leaves
    SUBSTITUTED in the word it stood in: its output is not known before the line runs. (One
    inside double quotes stays in its word as written, its $ with it.)"""
    lexer = shlex.shlex(shell_text(line), posix=True, punctuation_chars=PUNCTUATION)
    lexer.whitespace_split = True
    lexer.commenters = ''           # shell_text took the comments out; a # inside a word is the word's
    words, opened = [], []      # opened: per open parenthesis, the words a substitution interrupted, or None
    for token in lexer:
        if not token or not all(char in PUNCTUATION for char in token):
            words.append(token)
            continue
        for char in token:
            if char == '(' and words and words[-1].endswith(('$', '<', '>')):
                opened.append(words[:-1] + [words[-1][:-1] + SUBSTITUTED])
                words = []
                continue
            if words:
                yield words
            words = []
            if char == '(':
                opened.append(None)
            elif char == ')' and opened:
                words = opened.pop() or []
    if words:
        yield words


def unread(word):
    """Whether a word still holds a $ or a ` once its variables are read: what it names is not
    known before the line runs."""
    return '$' in word or '`' in word


def expand(word, names):
    """WORD with its $NAME and ${NAME} read from NAMES (the line's own variables), else from the
    guard's environment, and a leading ~; a variable neither holds stays as written (unread)."""
    def value(match):
        name = match.group(1) or match.group(2)
        found = names.get(name, os.environ.get(name))
        return match.group(0) if found is None else found
    return os.path.expanduser(VARIABLE.sub(value, word))


def program_words(words):
    """A simple command's leading NAME=VALUE words, its shell keywords (RESERVED) and its
    launchers (LAUNCHERS, with their options and those options' values) taken off: ({name: value}
    of the assignments, the words from its program on, the folder env -C runs it in or None).
    env -S's string is split into the words it runs."""
    assigned, chdir, words = {}, None, list(words)
    while words:
        word = words.pop(0)
        name, given, value = word.partition('=')
        if word in RESERVED:
            continue
        if given and NAME.match(name):
            assigned[name] = value
            continue
        values = LAUNCHERS.get(word.split('/')[-1])
        if values is None:
            words.insert(0, word)
            break
        while words and words[0].startswith('-'):
            option = words.pop(0)
            if option == '--':
                break
            key, given, value = option.partition('=')
            if not option.startswith('--') and option[:2] in values and len(option) > 2:
                key, value = option[:2], option[2:]          # -CDIR: the value attached
            elif key in values and not given:
                value = words.pop(0) if words else ''
            if key in ('-C', '--chdir'):
                chdir = value
            elif key in ('-S', '--split-string'):
                words = shlex.split(value) + words
    return assigned, words, chdir


def moved(cwd, command, args, names):
    """Where cd, pushd, popd or env -C leaves the commands after it: its operand ($NAME read from
    the line's variables NAMES, then the guard's environment; ~) against the folder before.
    UNKNOWN where the guard cannot follow it: popd, cd - and pushd's stack forms (the folder they
    go to is the shell's, not the line's), an operand still unread, a relative operand from an
    unknown folder. Unchanged for a folder that does not exist (the cd fails: with ';' the next
    command runs where the shell was, with '&&' not at all)."""
    operands = [word for word in args if word == '-' or not word.startswith(('-', '+'))]
    stack = (command == 'popd' or command == 'pushd' and not operands
             or any(word.startswith('+') for word in args))
    if stack or '-' in operands:
        return UNKNOWN
    target = expand(operands[0] if operands else '~', names)
    if unread(target) or (cwd == UNKNOWN and not Path(target).is_absolute()):
        return UNKNOWN
    path = Path(cwd or os.getcwd()) / target
    return str(path) if path.is_dir() else cwd


def upstream_remote(name, cwd):
    if OWNER in name.lower():
        return True
    try:
        url = subprocess.run(['git', 'remote', 'get-url', name], cwd=cwd or None,
                             capture_output=True, text=True).stdout
    except OSError:
        return False            # no such folder (UNKNOWN, a -C that does not exist): git fails there too
    return OWNER in url.lower()


def git_refusal(args, cwd, names=None):
    while args and args[0].startswith('-'):
        option = args.pop(0)
        value = option.split('=', 1)[1] if '=' in option else (
            args.pop(0) if option in ('-c', '-C', '--git-dir', '--work-tree') and args else '')
        if option.startswith('-c') and value.lower().startswith('core.hookspath'):
            return 'core.hooksPath set on the command line', HOOKS
        if option == '-C':
            cwd = str(Path(cwd or os.getcwd()) / expand(value, names or {}))
    if not args:
        return None
    command, rest = args[0], args[1:]
    reading = {'--get', '--get-all', '--get-regexp', '-l', '--list', 'get', 'list'}
    if (command == 'config' and any(word.lower() == 'core.hookspath' for word in rest)
            and not reading & set(rest)):
        return 'a change to core.hooksPath', HOOKS
    if command in ('commit', 'merge', 'pull', 'cherry-pick', 'revert', 'am') and '--no-verify' in rest:
        return f'git {command} --no-verify', HOOKS
    if command == 'commit':
        for word in rest:
            if word == '--':
                break
            if word.startswith('-') and not word.startswith('--'):
                for char in word[1:]:
                    if char == 'n':
                        return 'git commit -n (--no-verify)', HOOKS
                    if char in COMMIT_VALUE_OPTIONS:
                        break
    if command == 'push':
        # a push that skips the pre-push hook skips the [[banned]] list (the owner, 10 Nov 2026;
        # tightening r3.10: nothing personal goes to GitHub); push has no -n for it (-n is --dry-run)
        if '--no-verify' in rest:
            return 'git push --no-verify', PUSH_HOOK
        targets = [word for word in rest if not word.startswith('-')]
        if targets and upstream_remote(targets[0], cwd):
            return f'a push to {targets[0]}, the upstream repository', UPSTREAM
    return None


def git_place(args, cwd, env, names):
    """git's global options read, with the line's variables (NAMES) and the command's environment
    (ENV: its GIT_WORK_TREE and GIT_DIR): (the folder the command runs in, its work tree's top
    when the command sets it, else None, the repository a git dir names, else None, the
    subcommand or None, the subcommand's words). --work-tree or GIT_WORK_TREE sets the top; a git
    dir alone makes it the folder git runs in, as git's own rule has it. The repository a git dir
    names is the folder holding it when it is named .git, else UNKNOWN (a bare one's or a
    worktree's: the guard does not read where their files are)."""
    base = Path(cwd or os.getcwd())
    work_tree, git_dir = env.get('GIT_WORK_TREE'), env.get('GIT_DIR')
    args = list(args)
    while args and args[0].startswith('-'):
        name, given, value = args.pop(0).partition('=')
        if name in ('-C', '-c', '--git-dir', '--work-tree', '--namespace') and not given:
            value = args.pop(0) if args else ''
        if name == '-C':
            base = base / expand(value, names)
        elif name == '--work-tree':
            work_tree = value
        elif name == '--git-dir':
            git_dir = value
    if not args:
        return base, None, None, None, []
    top = repository = None
    if git_dir:
        found = (base / expand(git_dir, names)).resolve()
        repository = found.parent if found.name == '.git' else Path(UNKNOWN)
        top = base.resolve()
    if work_tree:
        top = (base / expand(work_tree, names)).resolve()
    return base, top, repository, args[0], args[1:]


def work_tree_top(base):
    """The top of the work tree that holds BASE (git rev-parse), or None outside one. A caller's
    git settings never steer it."""
    env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
    try:
        found = subprocess.run(['git', '-C', str(base), 'rev-parse', '--show-toplevel'],
                               capture_output=True, text=True, env=env, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    line = found.stdout.strip()
    return Path(line).resolve() if found.returncode == 0 and line else None


def split_options(words, values='', attached='', long_values=()):
    """A git subcommand's words: (its options, its operands before '--', its operands after '--'
    or None when it has none). A short option in VALUES takes the rest of its cluster or else the
    next word; one in ATTACHED only the rest of its cluster (commit -S, -u); a long option in
    LONG_VALUES its '=' part or else the next word."""
    options, operands, after = set(), [], None
    words = iter(words)
    for word in words:
        if after is not None:
            after.append(word)
        elif word == '--':
            after = []
        elif word.startswith('--'):
            name = word.split('=', 1)[0]
            options.add(name)
            if name in long_values and '=' not in word:
                next(words, None)
        elif word.startswith('-') and word != '-':
            for position, char in enumerate(word[1:], 1):
                options.add('-' + char)
                if char in values or char in attached:
                    if char in values and position == len(word) - 1:
                        next(words, None)
                    break
        else:
            operands.append(word)
    return options, operands, after


def git_reach(command, rest, is_path):
    """What a git subcommand stages, restores or checks out: a list of its pathspecs and WHOLE
    (the whole work tree) or HERE (the folder it runs in); empty for a command that writes no
    tracked path (log, show, diff, status, cat-file ...) or only says what it would do (a dry
    run). IS_PATH(word) says whether an operand that may be a branch or a commit names a path."""
    if command in TREE_WRITES:
        reads = command == 'apply' and APPLY_READS & set(rest) and '--apply' not in rest
        return [] if reads else [WHOLE]
    if command not in PATH_WRITES:
        return []
    if command == 'stash':
        sub = rest[0] if rest and not rest[0].startswith('-') else 'push'
        if sub in ('list', 'show', 'create', 'store', 'drop', 'clear'):
            return []
        if sub != 'push':
            return [WHOLE]              # pop, apply, save, branch: the work tree to a stash or from one
        rest = rest[1:] if rest[:1] == ['push'] else rest
    options, operands, after = split_options(rest, *PATH_WRITES[command])
    paths = operands + (after or [])
    if '--pathspec-from-file' in options:
        return [WHOLE]                  # paths in a file the guard does not read
    if (command in ('add', 'stage', 'rm', 'mv', 'clean') and options & {'-n', '--dry-run'}
            or command == 'commit' and '--dry-run' in options):
        return []
    if command in ('add', 'stage'):
        whole = {'-A', '--all', '-u', '--update', '--no-ignore-removal', '-p', '--patch',
                 '-i', '--interactive', '-e', '--edit'}
        return paths or ([WHOLE] if options & whole else [])
    if command == 'commit':
        return paths + ([WHOLE] if options & {'-a', '--all', '-p', '--patch', '--interactive'} else [])
    if command in ('rm', 'mv', 'restore'):
        return paths                    # with no path git does nothing
    if command == 'clean':
        return paths or [HERE]
    if command == 'stash':
        return paths or [WHOLE]
    if command == 'switch':
        return [WHOLE] if operands or '--orphan' in options else []
    if command in ('update-index', 'checkout-index'):
        whole = {'--stdin', '--index-info', '--cacheinfo', '--again', '-g', '-a', '--all'}
        return paths + ([WHOLE] if options & whole else [])
    if command == 'checkout':
        forced = bool(options & {'-f', '--force', '-m', '--merge'})
        if after is not None:           # [<tree-ish>] -- <paths>
            return after or ([WHOLE] if operands or forced else [])
        if not operands:                # -b NAME alone keeps the tree; -f alone throws changes away
            return [WHOLE] if forced else []
        if options & {'-b', '-B', '--orphan'}:
            return [WHOLE]              # a start point: the tree becomes it
        return operands + ([] if is_path(operands[0]) else [WHOLE])
    # reset
    if options & {'--hard', '--merge', '--keep'}:
        return [WHOLE]
    if after is not None:               # [<commit>] -- <paths>
        return after or [WHOLE]
    if not operands or is_path(operands[0]):
        return operands or [WHOLE]      # no path: the whole index from HEAD
    # <commit> <paths>: those paths. <commit> alone moves HEAD, with --soft too: what HEAD had
    # then reads as staged against it (over a commit-runs commit, the runs file): refused with the
    # bare reset, the agent's choice, confirmed by the owner 6 Nov 2026 (68.1).
    return operands[1:] or [WHOLE]


def is_path(word, base, names):
    """Whether an operand that may be a branch or a commit names a path: a path's marks (., /, ~,
    git's ':' magic) or a file or folder there. A deleted file reads as a branch, which reaches
    the whole work tree: wide, never narrow."""
    word = expand(word, names)
    return word.startswith(('.', '/', '~', ':')) or os.path.lexists(base / word)


def pathspec(spec, base, top, names):
    """Where a pathspec reaches, resolved, whether it excludes and whether it is a pattern: its
    variables read (NAMES); git's magic read (':/' and ':(top)' from the work tree's top, ':!',
    ':^' and ':(exclude)' an exclusion, ':(literal)' no pattern, ':(icase)' a pattern with no
    fixed part, since any letter of it may match its other case); a pattern cut back to the
    folder its fixed part names, all it can reach."""
    spec = expand(spec, names)
    root, exclude, literal, icase = base, False, False, False
    if spec.startswith(':('):
        magic, _, spec = spec[2:].partition(')')
        words = {word.strip().split(':')[0] for word in magic.split(',')}
        exclude, literal, icase = 'exclude' in words, 'literal' in words, 'icase' in words
        root = (top or base) if 'top' in words else base
    elif spec.startswith(':'):
        index = 1
        while index < len(spec) and spec[index] in '/!^':
            exclude = exclude or spec[index] in '!^'
            root = (top or base) if spec[index] == '/' else root
            index += 1
        spec = spec[index + 1:] if spec[index:index + 1] == ':' else spec[index:]
    cuts = [] if literal else [spec.index(char) for char in '*?[' if char in spec]
    cuts = [0] if icase else cuts
    if cuts:
        spec = spec[:min(cuts)].rpartition('/')[0]
    path = Path(spec) if spec else Path('.')
    return (path if path.is_absolute() else Path(root) / path).resolve(), exclude, bool(cuts)


def overlaps(one, other):
    """Whether two resolved paths are one, or one holds the other."""
    return one == other or one.is_relative_to(other) or other.is_relative_to(one)


def protected_paths():
    """What the guard's write rules protect, each with its advice: the ledger's folder (the edit
    rule's) and the game libraries (library_paths)."""
    return ([(methodlib.ledger_dir().resolve(), GIT_LEDGER)]
            + [(library, GAMES) for library in library_paths()])


def git_write_refusal(args, cwd, env, names):
    """A git command that stages, restores or checks out a path the guard protects, refused as a
    write to it (DECISION_67: "the guard treats a git command that stages, restores or checks out
    a guard-protected path as a write to it"): what the command reaches (git_reach, read against
    the folder it runs in, its work tree's top and a git dir's repository) against the ledger's
    folder and the libraries. A writing command whose folder, git dir or a path is not known
    before the line runs is refused (wide); an exclusion frees only a path it names literally.
    The read-only commands naming them pass."""
    base, top, repository, command, rest = git_place(args, cwd, env, names)
    if command is None:
        return None
    reach = git_reach(command, rest, lambda word: is_path(word, base, names))
    if not reach:
        return None
    places = [str(base), str(top or ''), str(repository or '')]
    unsure = [word for word in places + [expand(spec, names) for spec in reach if isinstance(spec, str)]
              if unread(word)]
    if unsure:
        return f'git {command} with {unsure[0]!r}, a folder or path not known before the line runs', GIT_UNREAD
    top = top or work_tree_top(base)
    roots, freed, excluding = [], [], False
    for spec in reach:
        if spec is WHOLE:
            roots += [top] if top else []           # outside a work tree git itself refuses
        elif spec is HERE:
            roots.append(base.resolve())
        else:
            path, exclude, pattern = pathspec(spec, base, top, names)
            if not exclude:
                roots.append(path)
            else:
                excluding = True
                if not pattern:
                    freed.append(path)              # a literal exclusion frees what it names
    if excluding and not roots:
        roots.append(top or base.resolve())          # exclusions alone: everything else
    if repository and top and repository != top:     # a git dir's index takes the paths as well
        roots += [repository / root.relative_to(top) for root in roots if root.is_relative_to(top)]
    for protected, advice in protected_paths():
        if any(overlaps(root, protected) for root in roots) and not any(
                protected == path or protected.is_relative_to(path) for path in freed):
            return f'git {command} reaching {protected}, a path the guard protects', advice
    return None


def git_writes(args, cwd, assigned, names):
    """git_write_refusal read with the command's own environment (ASSIGNED), and again with a
    GIT_WORK_TREE or GIT_DIR the line set before it: git sees one only when it is exported
    (export, declare -x, set -a), which the guard does not follow, so both readings count."""
    line = {name: names[name] for name in ('GIT_WORK_TREE', 'GIT_DIR') if name in names}
    readings = [assigned] + ([dict(line, **assigned)] if line else [])
    return next(filter(None, (git_write_refusal(args, cwd, env, names) for env in readings)), None)


def gh_refusal(args):
    named_fork = any(FORK.lower() == word.lower() for word in args)
    upstream = any(OWNER in word.lower() for word in args)
    if args[:2] == ['pr', 'create'] and not named_fork:
        return 'gh pr create without --repo ' + FORK + ' (in a fork gh may pick the upstream)', UPSTREAM
    if upstream and len(args) > 1 and args[0] in ('pr', 'issue', 'release', 'repo') and args[1] in GH_WRITES:
        return f'gh {args[0]} {args[1]} on the upstream repository', UPSTREAM
    if upstream and args[:1] == ['api'] and any(
            word in ('-f', '-F', '--field', '--raw-field', '--input') or
            (word in ('-X', '--method') and index + 1 < len(args) and args[index + 1].upper() != 'GET')
            for index, word in enumerate(args)):
        return 'a gh api write to the upstream repository', UPSTREAM
    return None


def library_paths():
    given = os.environ.get('UCDD_GAMES')
    paths = given.split(os.pathsep) if given else methodlib.CONFIG.get('games', {}).get('paths', [])
    return [Path(path).expanduser().resolve() for path in paths if path]


def in_library(word, libraries):
    word = word.split('=', 1)[1] if word.startswith('of=') else word
    if not word or word.startswith('-'):
        return False
    path = Path(word).expanduser()
    if not path.is_absolute():
        return False
    path = path.resolve()
    return any(path == library or path.is_relative_to(library) for library in libraries)


def redirects(words):
    """The files a simple command's redirections write."""
    targets = []
    for index, word in enumerate(words):
        if word in ('>', '>>', '>|', '&>') and index + 1 < len(words):
            targets.append(words[index + 1])
        elif word.startswith('>') and len(word) > 1:
            targets.append(word.lstrip('>|&'))
    return targets


def library_refusal(words, libraries):
    program, args = words[0].split('/')[-1], words[1:]
    targets = redirects(words)
    operands = [word for word in args if not word.startswith('-')]
    if program in CHANGES_ARGS:
        targets += operands
    elif program in CHANGES_LAST and operands and (program != 'xxd' or '-r' in args):
        targets.append(operands[-1])
    elif program in EDITS_IN_PLACE and any(word.startswith('-i') or word == '--in-place' for word in args):
        targets += operands
    elif program == 'dd':
        targets += [word for word in args if word.startswith('of=')]
    found = [target for target in targets if in_library(target, libraries)]
    return (f'a write into the game library ({found[0]})', GAMES) if found else None


def names_ledger(words):
    ledger = methodlib.ledger_dir()
    marks = (str(ledger), 'runs.jsonl', f'{ledger.name}/plans')
    return any(mark in word for word in words for mark in marks)


def hand_commit_runs(words):
    """ledger.py commit-runs typed by hand (the runners call it as their own child, not through
    a shell the guard sees)."""
    return any(word.endswith('ledger.py') and words[index + 1:index + 2] == ['commit-runs']
               for index, word in enumerate(words))


def token_refusal(assigned, words):
    """The runners' token set by hand: before a command or through env (ASSIGNED), through
    export, declare and the like, or in code given to a shell or an interpreter."""
    program = words[0].split('/')[-1] if words else ''
    by_hand = (RUNNER_TOKEN in assigned
               or program in ASSIGNERS and any(word.split('=', 1)[0] == RUNNER_TOKEN for word in words[1:])
               or (program in INTERPRETERS or program.startswith('python'))
               and any(RUNNER_TOKEN in word for word in words[1:]))
    return (f'{RUNNER_TOKEN} set by hand', TOKEN) if by_hand else None


def shell_code(program, args):
    """The code a shell runs with -c (its first word after the options) or eval runs (its words
    joined), or None."""
    if program == 'eval':
        return ' '.join(args)
    if program not in SHELLS:
        return None
    given, args = False, list(args)
    while args:
        word = args.pop(0)
        if word in SHELL_VALUES:
            args = args[1:]
        elif word == '--':
            return (args[0] if args else None) if given else None
        elif word.startswith(('-', '+')) and word not in ('-', '+'):
            given = given or word.startswith('-') and not word.startswith('--') and 'c' in word
        else:
            return word if given else None
    return None


def shell_code_refusal(program, args, cwd, assigned, names):
    """Code given to a shell with -c or to eval, read as a line of its own: with the line's
    variables (the outer shell expands a double-quoted one) and again with the command's own
    alone (a child shell sees only what is exported, and single quotes keep the outer shell out),
    so both readings count. Code shlex cannot read is skipped: the shell cannot read it either."""
    code = shell_code(program, args)
    if code is None:
        return None
    try:
        return bash_refusal(code, cwd, names) or bash_refusal(code, cwd, assigned)
    except ValueError:
        return None


def command_refusal(words, cwd, assigned, names):
    """One simple command's refusal or None, read from its program on: ASSIGNED its own NAME=VALUE
    words, NAMES the line's variables before it. The rules other than git's read each word as the
    shell will pass it (SEEN)."""
    program = words[0].split('/')[-1]
    found = shell_code_refusal(program, words[1:], cwd, assigned, names)
    if found:
        return found
    seen = [expand(word, names) for word in words]
    if program == 'git':
        args = [word for word in words[1:] if not word.startswith('<<')]    # here-documents: input, not operands
        found = (git_refusal(list(args), cwd, names) or git_writes(args, cwd, assigned, names)
                 or (('a git command redirected into the ledger files', LEDGER)
                     if names_ledger(redirects(seen)) else None))
    elif program == 'gh':
        found = gh_refusal(words[1:])
    elif any(word.endswith('ledger.py') for word in seen) and 'record' in seen:
        found = 'ledger.py record typed by hand', LEDGER
    elif hand_commit_runs(seen):
        found = 'ledger.py commit-runs typed by hand', TOKEN
    elif names_ledger(seen) and not any(word.endswith(('ledger.py', 'plan.py')) for word in seen):
        found = 'a shell command on the ledger files', LEDGER
    else:
        found = None
    libraries = library_paths()
    if not found and libraries:
        found = library_refusal(seen, libraries)
    return found


def bash_refusal(line, cwd, names=None):
    """A shell line's refusal or None, its simple commands read in order: the line's own variables
    (NAME=VALUE alone, export NAME=VALUE and the like) carried to the commands after them; cd,
    pushd and popd followed, PWD and OLDPWD with them (UNKNOWN where the guard cannot follow, and
    after eval or source, whose code may move the shell); a program named by a variable read as
    its value; NAMES the variables a caller's line set before it (shell_code_refusal)."""
    names = {'PWD': cwd or os.getcwd(), 'OLDPWD': UNKNOWN, **(names or {})}
    for words in commands(line):
        assigned, words, chdir = program_words(words)
        if words and '$' in words[0]:
            # the program from a variable (G=git; $G add -A): read as the shell will run it, its
            # value split into words; one still unread stays as written (not read)
            program = expand(words[0], names)
            if not unread(program):
                try:
                    words = shlex.split(program) + words[1:]
                except ValueError:
                    words = program.split() + words[1:]
        place = moved(cwd, 'cd', [chdir], names) if chdir is not None else cwd
        found = token_refusal(assigned, words)
        if words and not found:
            found = command_refusal(words, place, assigned, names)
        if found:
            return found
        if not words:                                   # NAME=VALUE alone: shell variables
            for name, value in assigned.items():
                names[name] = expand(value, names)
        elif words[0] in ASSIGNERS:                     # export NAME=VALUE and the like
            for name, given, value in (word.partition('=') for word in words[1:]):
                if given and NAME.match(name):
                    names[name] = expand(value, names)
        elif words[0] in ('cd', 'pushd', 'popd'):
            to = moved(cwd, words[0], words[1:], names)
            if to != cwd:
                names.update(OLDPWD=names.get('PWD', UNKNOWN), PWD=to)
            cwd = to
        elif words[0] in ('eval', 'source', '.'):       # code run in this shell may move it
            cwd = UNKNOWN
    return None


def recorders():
    """(PID, name) of every process that is an emulator the runners record with (methodlib.EMULATORS), as
    methodlib.process_emulator reads it: /proc/PID/exe, or the program a dynamic loader runs (the referee, DOSBox-X,
    starts as Debian's loader: before 14 Dec 2026 the guard read the loader's name and never saw it). Never pgrep -f
    (L9). A process this one may not read (another user's) is not seen."""
    found = []
    for entry in os.listdir('/proc'):
        if entry.isdigit():
            name = methodlib.process_emulator(entry)
            if name:
                found.append((int(entry), name))
    return found


def read_state():
    try:
        return json.loads(GUARD_STATE.read_text())
    except (OSError, ValueError):
        return {}


def write_state(state):
    """The state file, through PATH.part and a rename (the owner's rule of 8 Nov 2026); a failure is not a refusal."""
    try:
        GUARD_STATE.parent.mkdir(parents=True, exist_ok=True)
        part = GUARD_STATE.with_name(GUARD_STATE.name + '.part')
        part.write_text(json.dumps(state, indent=1, sort_keys=True) + '\n')
        os.replace(part, GUARD_STATE)
    except OSError:
        pass


def mark_state(now=None):
    """The mark's state (the owner's decision of 14 Dec 2026, item 5), and the state file brought up to date:
    {'state': recording | hung | stale | none, 'held': bool, 'key': what an announcement is kept by, 'text': what is
    so}. recording: the mark's holder alive and an emulator alive, the session held; the holder alive and no emulator
    for less than a take's limit (between takes, or a take's set-up) is recording too, not held. hung: the holder
    alive and no emulator for longer than a take's limit, counted from the last time this guard saw one under this
    mark, else from the mark's own time (the runner writes it as it starts). stale: the holder gone (an emulator
    still alive is named). none: no mark."""
    now = time.time() if now is None else now
    state = read_state()
    kept = json.dumps(state, sort_keys=True)            # written back only when it changed
    try:
        line = RECORDING_FLAG.read_text().splitlines()[0]
        since = RECORDING_FLAG.stat().st_mtime
    except (OSError, IndexError):
        return {'state': 'none', 'held': False, 'key': 'none', 'text': SAID['none'], 'store': state, 'kept': kept}
    words = line.split()
    try:
        os.kill(int(words[0]), 0)
        holder = True
    except PermissionError:
        holder = True
    except (OSError, IndexError, ValueError):
        holder = False
    found = recorders()
    if state.get('mark') != line:
        state = {'mark': line, 'announced': state.get('announced')}
    if found:
        state['seen'] = now
    names = ', '.join(f'{name} PID {pid}' for pid, name in found)
    fill = {'mark': line, 'holder': words[0] if words else '?', 'limit': take_limit()}
    if not holder:
        kind = 'stale'
        fill['orphans'] = f'; still alive: {names}' if found else ''
    elif found:
        kind = 'recording'
        fill.update(emulators=f'{names} alive', held='The session is held: only the runner\'s own wait runs.')
    else:
        fill['quiet'] = now - max(state.get('seen', 0), since)
        kind = 'hung' if fill['quiet'] > fill['limit'] else 'recording'
        fill.update(emulators=f'no emulator for {fill["quiet"]:.0f} s (a take\'s limit {fill["limit"]:.0f} s): '
                              'between takes', held='The session is not held.')
    return {'state': kind, 'held': kind == 'recording' and bool(found), 'key': f'{kind} {line}',
            'text': SAID[kind].format(**fill), 'store': state, 'kept': kept}


def keep(found, state):
    """The state file written when STATE differs from what was read (FOUND's 'kept')."""
    if json.dumps(state, sort_keys=True) != found.get('kept'):
        write_state(state)


def announce(found):
    """The state's text when it has not been announced under this key (it began or changed), else None; the key
    kept as announced. A refusal says its reason every time: it is not an announcement."""
    state = found['store']
    if state.get('announced') == found['key'] or (found['key'] == 'none' and not state.get('announced')):
        keep(found, state)
        return None
    state['announced'] = found['key']
    keep(found, {} if found['key'] == 'none' else state)
    return 'recording mark: ' + found['text']


def is_wait(line):
    """Whether a shell line is the runner's own wait and nothing else: each simple command a cd or
    `python3 <path>/calbatch.py|plan_run.py PLAN.tsv --wait [first|end] [--log LOG]`, one of the
    second at least, and no redirect, variable, backquote or substitution in any word."""
    try:
        found = list(commands(line))
    except ValueError:
        return False
    waits = 0
    for words in found:
        if any(char in word for word in words for char in '<>$`'):
            return False
        if words[0] == 'cd' and len(words) <= 2:
            continue
        if (len(words) >= 4 and re.fullmatch(r'python(3(\.\d+)?)?', os.path.basename(words[0]))
                and os.path.basename(words[1]) in WAITERS and words[2].endswith('.tsv')
                and words[3] == '--wait'
                and all(word in ('first', 'end', '--log') or word.endswith('.log') for word in words[4:])):
            waits += 1
            continue
        return False
    return waits > 0


def recording_refusal(line, found):
    """While the session is held (an emulator records): the refusal of any command but the wait."""
    if not found['held'] or is_wait(line):
        return None
    return f'a command while an emulator records ({found["text"]})', RECORDING


def workflow_refusal(given):
    """A Workflow call without its caps declared and checked (WORKFLOW_CAPS), else None."""
    script = given.get('script')
    if not script and given.get('scriptPath'):
        try:
            script = Path(given['scriptPath']).read_text()
        except OSError:
            return f'a workflow whose script {given["scriptPath"]} cannot be read', WORKFLOW_CAPS
    if not script:
        return f'the saved workflow {given.get("name")!r} (its script is not read here)', WORKFLOW_CAPS
    preamble = PREAMBLE_FILE.read_text().strip()
    found = CAPS_LINE.search(script)
    if not found:
        return 'a workflow with no CAPS line', WORKFLOW_CAPS
    caps = dict(zip(('agents', 'tokens', 'rounds'), (int(x.replace('_', '')) for x in found.groups())))
    over = [f'{k} {v} (most {CAPS_MOST[k]})' for k, v in caps.items() if v > CAPS_MOST[k]]
    if over:
        return f'a workflow whose caps are over the most: {", ".join(over)}', WORKFLOW_CAPS
    if preamble not in script:
        return 'a workflow without the preamble that checks its caps', WORKFLOW_CAPS
    rest = script.replace(preamble, '', 1)
    if AGENT_CALL.search(rest):
        return 'a workflow with an agent call outside capped()', WORKFLOW_CAPS
    if NESTED.search(rest):
        return 'a workflow with a nested workflow call', WORKFLOW_CAPS
    if OPEN_LOOP.search(rest):
        return 'a workflow with a while, do or for(;;) loop', WORKFLOW_CAPS
    return None


def agent_refusal(call):
    """A sub-agent without its Unit, Stop when and Return lines, or a fourth to one unit in this session,
    else None; a passed call is counted in AGENT_COUNT (through PATH.part and a rename)."""
    prompt = str(call.get('tool_input', {}).get('prompt', ''))
    found = [rule.search(prompt) for rule in UNIT_LINES]
    if not all(found):
        missing = [name for name, hit in zip(('Unit', 'Stop when', 'Return'), found) if not hit]
        return f'a sub-agent whose prompt has no {", ".join(missing)} line', AGENT_FORM
    unit, session = found[0].group(1), str(call.get('session_id', ''))
    try:
        counts = json.loads(AGENT_COUNT.read_text())
    except (OSError, ValueError):
        counts = {}
    key = f'{session} {unit}'
    if counts.get(key, 0) >= UNIT_MOST:
        return f'a fourth sub-agent to the unit {unit!r} in this session', AGENT_FORM
    counts[key] = counts.get(key, 0) + 1
    try:
        AGENT_COUNT.parent.mkdir(parents=True, exist_ok=True)
        part = AGENT_COUNT.with_name(AGENT_COUNT.name + '.part')
        part.write_text(json.dumps(counts, indent=1, sort_keys=True) + '\n')
        os.replace(part, AGENT_COUNT)
    except OSError:
        return f'a sub-agent the guard cannot count ({AGENT_COUNT})', AGENT_FORM
    return None


def subagent_refusal(line):
    """For a command a sub-agent sends: a commit, push or other history write, or a runner that records or
    starts a plan, else None."""
    try:
        found = list(commands(line))
    except ValueError:
        return 'a sub-agent\'s command the guard cannot read', SUBAGENT_WRITES
    for words in found:
        _, words, _ = program_words(words)
        if not words:
            continue
        program = os.path.basename(words[0])
        if program == 'git':
            verb, rest = None, words[1:]
            while rest:                     # git's own options, then its subcommand
                word = rest.pop(0)
                if word in ('-C', '-c', '--git-dir', '--work-tree', '--namespace'):
                    rest = rest[1:]
                elif not word.startswith('-'):
                    verb = word
                    break
            if verb in SUB_GIT:
                return f'git {verb} by a sub-agent', SUBAGENT_WRITES
        if program == 'gh':
            return 'gh by a sub-agent', SUBAGENT_WRITES
        if RECORDERS.match(program):
            return f'an emulator by a sub-agent ({program})', SUBAGENT_WRITES
        if any(os.path.basename(w) in SUB_RUNNERS for w in words[:3]):
            return f'a runner by a sub-agent ({" ".join(words[:3])})', SUBAGENT_WRITES
    return None


def refusal(call, found_state=None):
    tool, given = call.get('tool_name', ''), call.get('tool_input', {})
    found_state = found_state or {'held': False}
    if tool in AGENT_TOOLS | WORKFLOW_TOOLS:
        if found_state['held']:
            return f'a {tool} call while an emulator records ({found_state["text"]})', AGENTS_RECORDING
        return workflow_refusal(given) if tool in WORKFLOW_TOOLS else agent_refusal(call)
    if tool in COMMAND_TOOLS and call.get('agent_id'):
        found = subagent_refusal(given.get('command') or '')
        if found:
            return found
    if tool in COMMAND_TOOLS:
        found = recording_refusal(given.get('command') or '', found_state)
        if found:
            return found
    if tool in COMMAND_TOOLS:       # Bash and Monitor: the same shell line, the same rules
        try:
            return bash_refusal(given.get('command', ''), call.get('cwd'))
        except ValueError:
            return None
    if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        path = given.get('file_path') or given.get('notebook_path') or ''
        if path and Path(path).resolve().is_relative_to(methodlib.ledger_dir().resolve()):
            return f'an edit of {path}', LEDGER
        if path and in_library(path, library_paths()):
            return f'an edit in the game library ({path})', GAMES
    name = tool.split('__')[-1]
    if tool.startswith('mcp__github__') and name in ('create_or_update_file', 'push_files', 'delete_file'):
        return f'{name} through the GitHub tools', GITHUB_FILES
    if tool.startswith('mcp__github__') and not (name.startswith(READ_PREFIXES) or name.endswith('_read')):
        if OWNER in str(given.get('owner', '')).lower() or OWNER in str(given.get('repo', '')).lower():
            return f'{name} on the upstream repository', UPSTREAM
    return None


def main():
    if sys.argv[1:] == ['--state']:  # the session-start recall's line (14 Dec 2026, item 5): what is so, always
        found = mark_state()
        announce(found)
        print('recording mark: %s' % found['text'])
        return 0
    call = json.load(sys.stdin)
    state = mark_state()
    found = refusal(call, state)
    if state['held']:
        state['store']['announced'] = state['key']        # the refusal said it; not again when the hold lifts
        keep(state, state['store'])
    if not found:
        notice = announce(state)
        if notice:          # said once, to the person (systemMessage) and to the session (additionalContext)
            print(json.dumps({'systemMessage': notice, 'hookSpecificOutput': {
                'hookEventName': 'PreToolUse', 'additionalContext': notice}}))
        return 0
    what, advice = found
    print(WHY.format(what=what, advice=advice.format(fork=FORK)), file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
