# How the harness tests μCDD

Written by Claude, directed and tested by one person; every claim below is
checkable in the ledger and the rows it refers to. As of 11 November 2026; the limits of
the checks as of 31 December.
This page says how a result is produced and what it is allowed to mean, so
that a reader can judge a finding without taking anyone's word for it.

## The thing under test

μCDD plays CD audio by standing between a DOS game and the sound card. The
game pokes a Sound Blaster through a handful of I/O ports: reset, version,
"play this buffer at this rate", "tell me when you have finished it". μCDD
traps each poke, acts the part of the card, mixes the game's samples with
the CD audio it streams from the image, and drives the real card itself.
Protected-mode games would bypass the traps through VCPI, so μCDD hides
VCPI and serves DPMI from a host of its own, running the game at ring 3.

The harness asks two questions of every piece of that: does it do what the
documents say a real card, a real DMA controller, a real interrupt
controller, a real DPMI host does; and does a game that works on the bare
card work the same under μCDD.

## The configurations, and why there is always a control

No case and no game is judged on one run of one build. Each runs in
several configurations, and the comparison between them is what carries
meaning:

- **C0, the control**: the emulator's own sound card and CD-ROM driver, no
  μCDD. If a test cannot pass here, the test is wrong, not the driver. If
  a game fails here, nothing is said about the driver from that game.
- **C2, the pin**: the fork's full driver, audio and DPMI host, at one
  pinned commit. The thing under test.
- **The author's release**: his own source, unchanged, built with
  `python scripts/build.py --resident-audio --audio-period-frames 32`. The 32 is
  this harness's: his standard build uses 128 since 0.9.4-a2 (his release notes:
  "Use a 128-frame audio output period instead of 32 frames"), and from
  30 December 2026 a statement about a release of his rests on his own build line
  ([the output period](REFERENCE.md#the-output-period)). 0.9.5-a1 for the conformance tests, then 0.9.5-a2
  (released 29 October) for those again and for the sweep. It says
  whether a fault on the pin is the driver's or only the fork's.
- **C1, the CD-only build**: the fork's driver with no audio and no DPMI
  host. It separates a CD-ROM data-path fault from the rest. The
  calibration measured that this build plays no CD audio at all (it
  refuses the command), so a C1 failure on sound alone says nothing about
  the data path.

A game that fails the same way on the control is the game's own fault. A
game that works on the control and on C1 and fails on C2 is a candidate.

## The tiers of test

- **Tier 0, unit.** Small programs that assemble the driver's own modules
  unchanged (the CUE and MDM parsers, the resampler, the ADPCM decoders, the
  de-emphasis filter) and feed them known inputs.
- **Tier 1, driver conformance.** A DOS program that talks to the driver
  the way games do, through the MSCDEX interface, on synthetic discs the
  harness generates itself: data tracks of known content, audio tracks of
  known tones, pre-emphasis flags, pregaps, multi-disc lists, and the
  rejected shapes. Seventeen cases: reads, seeks, track and disc info, play,
  stop, resume, eject, lock, prefetch, reads under play.
- **Tier 2, virtual card conformance.** Three clients, a real-mode program,
  a raw 16-bit DPMI client, and the same tests bound under DOS/4GW and
  PMODE/W, each doing exactly one thing a game does to a Sound Blaster: the
  DSP command families at every rate and format, the mixer, the 8237's
  modes and edge cases, the 8259's EOI forms and priorities, the timer
  stopped, interrupts held off, a child program spawned, buffers above
  1 MB. About 170 rows.
- **Tier 3, the sweep.** Every game in the library, launched and left alone
  for 90 seconds, screenshots every two seconds, the sound recorded, on the
  control, the pin and the author's release. Each driver recording is
  compared with the control's of the same game: its run state, whether it
  has sound and when it starts, at what level, and how much later; for part
  of the library the sound is also matched piece by piece, so far to
  compare like with like and not as a verdict.
  [SWEEP.md](SWEEP.md) has the procedure and what it showed.
- **Tier 4, hardware.** A kit the person carries to a real Pentium MMX 233
  with a Sound Blaster 16 CT2291 or an ESS ES1868F. Only a human running it
  produces a confirmed result; the emulator produces candidates.

## Rules that every result obeys

**Controls first.** A test program is validated on the bare card before it
judges μCDD. A test program's own bug attributed to the driver is the worst
outcome the harness can produce, so each new check is also run against a
planted fault (a known-bad build or a known-bad recording) and must fail
there before it is trusted.

**Ten of ten.** A Tier 0 to 2 case passes only at ten runs out of ten.
Nine of ten is a failure with the count. Timing faults are the subject, so
flakiness is signal, not noise; a case that passes some runs and fails
others becomes a candidate with its rate.

**The document decides.** Every row names the key of the document that
decides its expected result: Creative's Sound Blaster programming guide,
the 8237 and 8259 data sheets, the DPMI 0.9 specification, the MSCDEX
interface, μCDD's own README for what it promises to accept. A row with no
deciding document says `silent` and carries the terms it searched the
library with and how many hits they had, so "no document says" is a
recorded search, not a memory. Firmware disassemblies of the real DSP are
read-only behaviour references, cited by command number and observed
effect, never copied.

**The ledger.** Every run that can produce evidence is recorded by the
runner, not by hand: the plan it belongs to, the build's hashes, the
emulator and its version, whether the dynamic recompiler was off (a run
with it on is a comparison, never evidence), the capture and its hash.

**Evidence grades.** Each claim carries one: data sheet, emulator,
hardware, reading, or none. The order of trust is the specification, then
the real hardware, then two emulators in agreement, then one emulator,
then reading the source. A disagreement between emulators is written up as
a dispute, never resolved by picking the convenient one.

**The instrument is suspect first.** When a result surprises, the harness
looks at its own pictures and records before it looks at the driver.
Several of the campaign's largest findings were instrument faults: MS-DOS
7.1's boot-logo hook holding interrupts off for 8 ms every 110 ms (looked
exactly like a driver dropout until bisected to a line in MSDOS.SYS); the
host recorder inserting a 20 ms buffer under load (looks exactly like a
dropout until the closing beep is seen to have moved); a 1.5 % pitch
tolerance that hid a real 1 % error until calibrated from the bare card's
own spread (0.5 %); the emulated card holding its last output value when a
game stops, which a level meter reads as loud sound and a start detector
reads as sound that never ended (it produced a "30 dB quieter" finding and
a 4.7 s "late start", both withdrawn, and every sound measure now reads
the signal with its DC level removed). Each got a rule, a planted fault
that proves the rule, and a line in the notes with the data.

**Nothing is "probably fine".** A value is measured or it is UNKNOWN.
Results are superseded, never deleted. A retake of a failed plan needs a
written reason. No thresholds are tuned inside a test to make it pass;
every threshold lives in one file with the calibration run that set it.

**By rule, not by list.** A group of games is defined by a measurement
that any game can be put to ("the pin differs from the control where the
author's build does not"), never by naming its members. Games named in
advance as members of a family have turned out not to be, once measured.

**A correction keeps the old text.** When a row or a rule is found wrong,
the old wording stays beside the new with the date, so a reader can see
what was once believed and why it changed.

## What a pass does not say

A case passes when everything it compares comes out as it should. What it does
not compare, it says nothing about. These limits were found on 30 December 2026,
when each check was made to fail once on purpose:

| The case or check | What its pass does not say |
|---|---|
| Timer stop (TIMERSTOP, all three programs) | The program's own count of interrupts compares a number with itself and cannot fail. Only the sound check decides the case |
| Direct output (DAC) | "All bytes sent" cannot fail either. The count of bytes the card refused can, and the sound check judges the pitch |
| Sound Blaster Pro stereo | The sound check writes down which side a tone comes from and never fails on it. A pass says nothing about left and right |
| The cases that want a command refused | Any refusal passes, whatever its reason |
| The sound check, for gaps | A silence that began before the window opens is not counted |
| Four disc sheet cases (pre-emphasis, copy, four channels, serial copy) | The sheet is accepted. That the flag reaches the player is not checked |
| The list of ten discs | Three of the ten paths are compared |
| The ladder of rates (TCROUND) | Mended the same day. It allowed two interrupts either way, and only one and two are due at 5,000 and 8,000 Hz, so a card that gave none there would have passed. It now allows one either way, and never none |
| The comparison's count of steps (a piece of the sound found a little earlier or later than it is due) | Tried on planted faults, 10 or 30 of them: steps of more than 60 ms are counted at about their number. A piece lost counts from 40 ms, a piece played again only from 60, and counting stops when the steps add up to about two seconds. **Ten true steps are inside the allowance and pass, and so do thirty repeats of 60 ms.** And a failure on steps alone need not be steps: where the notes are in their places but the wave has another shape, over music that repeats itself, it counts steps where no piece is displaced. Thirty results of the sweep rest on it alone, and the register says so beside each. A second count was tried beside it, below |

**A second count of steps, 31 December 2026: tried, and not in use.** It also asks pieces of
400 ms. A step counts only when the long pieces on its two sides lie as far apart as the short
ones say, and two places explain them clearly better than one. The control's own pairs give it an
allowance of 1 back and 2 on, where the first count's is 15 and 25.

- *Where the wave is the control's own* it does what it should. In a second take of the
  control, of three games, ten cuts of 60 or 120 ms and ten repeats of 120 ms are all counted, and
  fail. A shift, a slow drift, a sway and another tone count none.
- *A take with 331 short steps and nothing out of place* counts none, which the first count could not do. Two
  more, with 440 and 111, count none either; whether anything is out of place in those is not known.
- *Where the wave differs it misses most true steps.* The same ten cuts and repeats were put
  into one take of each of the thirty results. Of ten cuts of 60 ms it finds two in the middle case, and in
  10 of the 24 results that are inside its allowance, ten such cuts still pass.

So a count inside its allowance does not show that there is no step. Every result, stored or new,
is still judged by the first count. Known besides: a piece overwritten by the one before it, with
nothing shifted afterwards, is missed below about a quarter of a second; cuts of 40 ms and less are not
counted; and where a long piece fits nowhere the count cannot judge, and says at how many places.
What it reads in the thirty is in [the sweep](SWEEP.md#the-thirty-read-again).

Some checks have never been seen to fail, because each would need a broken set-up
of its own: DOS short of memory, a missing data disc, a refused CD command in two
protected-mode programs, a refused transfer set-up, and three of the sound check's
complaints (a recording too short, no such rate, a later beep).

## Two builds, three lists

The harness pins one commit of the fork's line and runs every case against
it; that is the pin, and it never moves inside a gate. Because the fork's
line sits on an older base than the author's releases, a failure on the
pin can be a fault the author has since fixed. So every candidate's case is
also run, ten times, on the author's current release, at the pin's own output
period so that the two compare like for like, and since 30 December 2026 as he
builds it. A candidate that fails there too is open upstream. A
candidate that passes there is one of two things: the fork's line lacking
an upstream fix (the author's release note is cited), or a fault the fork's
own work introduced (no note names it; the fork bisects its own commits).
The three lists are kept apart because the action on each is different.

## Classification of a game

Each build of the driver gets its own answer for each game. In order,
stopping at the first match:

1. A harness error (missing boot marker, a recording the recorder itself
   filled, the emulator died) is taken again, never binned.
2. An image the driver's README says it does not support is expected.
3. A game whose control fails has no control: it is the game's fault only
   when the build stops the same way with the same message; otherwise it
   is listed and not judged.
4. A game that is still and silent on the control, and in the same state
   under the build, cannot be judged without pressing a key. That is the
   limit of this test, not a fault of the game or the driver.
5. A documented limitation (extenders that need VCPI, auto-init ADPCM,
   sub-Pentium CPUs) is expected, with its evidence.
6. A build whose state, sound, level and timing are the control's, within
   the limits in force, passes. For a game with CD-audio tracks, "sound"
   includes its matched sound, read as the same, different or not read
   against the control's; a game whose matched sound cannot be read is
   counted apart as running with sound, neither a pass nor a fault. A
   difference counts only where the game's own control repeats itself.
   Each answer is a named bin ([REFERENCE.md](REFERENCE.md#bins)).
7. Anything else is a candidate, sub-typed by what differs first: the
   DPMI host, the CD-ROM path, CD audio, game sound, level, start-up time.
   A result the second emulator disagrees on is a dispute, but only where
   that emulator could have shown the opposite: the game's control reads
   the same there, and another game of the same DOS extender (the games
   without one counting as one family) runs there under the same build.
8. A game none of these settles, because something blocks the reading, is
   unclassified, with the blocker named.

Every game that does not pass is then read against the other games that
share its sound engine and DOS extender: a group where every game fails
the same way is one bug and one report, not twenty; a game that fails
alone in a group that passes points away from the runtime and at the
game. Since 11 November the candidates are also grouped across cells into
families by rule: the builds a fault shows on, its bin and the measure
that differs first, and its symptom ([KNOWN-ISSUES.md](KNOWN-ISSUES.md)).
Where the work stands: [STATUS.md](STATUS.md).

## What the harness does not do

It does not modify μCDD. A fault it finds is a row with evidence and a
hypothesis in a field of its own, never a patch; the fork's own development
is frozen while the harness runs, so that the thing under test stays
still. It does not press keys in games, so a game that waits for one is
judged on whether it waited rather than crashed. It does not listen: it
measures.

## What is kept out of the repository

Game files, disc images, boot disks, firmware and recordings never enter
it; the repository holds hashes, scripts, synthetic test discs the harness
generates itself, and measurements.
