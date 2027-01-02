# Plans: what happens next, and the ideas after that

Written by Claude. As of 11 November 2026; the author's line in part 2 as
of 22 December 2026, and what the real PC changed and the output
periods as of 2 January 2027. Three lists, in the order
they will happen. The first is work in hand. The second is decided in
outline and waits for the first. The third is ideas: nothing in it is a
commitment, and each item says what would have to be measured before it
became one.

No change to the driver is being made while the harness runs. That is
why every fault on the other pages has a hypothesis and none has a fix.

## 1. Now: finish the harness's last stage

1. Three runs that can each move a whole group of games: the Phar Lap and
   PMODE/W games with the driver installed with `-vcpi`; the author's
   0.9.5-a3 on the protected-mode games that do not pass; the author's
   compatibility wiki read again as it stands now.
2. Every game sorted into one bin per build, then read against the games
   that share its sound engine and DOS extender.
3. One report per fault, or per group that fails the same way, largest
   group first, each with the document that decides the expected
   behaviour and the smallest case that shows the difference.
4. Each fault that only the fork has labelled as one of two things: a fix
   the author made after the fork's base, or something the fork
   introduced.
5. The kit for the real PC, and then the real PC: the conformance cases
   only a real card can judge, and a short list of games chosen to cover
   every group with the least listening. Run on 28 and 29 December, on this
   fork's driver and then on the author's 0.9.5-a4 at 32 frames, and on 2 January 2027 with
   each at its own output period ([HARDWARE.md](HARDWARE.md)).

[STATUS.md](STATUS.md) tracks this list.

## 2. When development resumes

In this order, because each step changes what the next one would find.

1. **Bring the fork's line up to the author's current release.** The
   fork's base is 0.9.3b. The author's line is 53 commits past it at
   0.9.5-a4 and the fork has 238 commits of its own. This one step is
   expected to clear the nine conformance faults the author has fixed,
   the game sound that is 6 dB low on the fork's build (CAND-32, which is
   a change of his the fork lacks), and possibly the launcher helper's
   fault (CAND-22). Three of the fork's features (disk controller IRQs,
   stepping aside, fast DMA) now exist upstream in the author's own form,
   so the fork's versions of those are compared with his and the
   duplicate dropped. The PC says what may come in with his release: unsigned
   odd-length blocks refused (CAND-13), more time lost at 8 kHz (CAND-18) and
   Ishar's crash (CAND-212), whose cause on that PC was found in the emulator on 2 January 2027. Each is checked in this step. What the merge should
   mend: the dead prompt after a game (CAND-211), by the step 0.9.4 added
   that hands held interrupts on when a program ends; the check is the six games
   of [E-16](EXPERIMENTS.md#e-16-why-is-the-prompt-dead-after-little-big-adventure).
   Whether something in the fork makes that fault more frequent is looked at
   there too. His standard build uses a 128-frame output period and this fork's
   32 ([the output period](REFERENCE.md#the-output-period)),
   so the fork's own fixes are checked at both.
   When the fork's line sits on his release, the whole library is run on that release
   built as he builds it. Until then nothing says how the library plays on the driver he ships.
   The choice of a period for the merged driver is made in this step too. What is measured so far
   ([at 128](REFERENCE.md#what-was-run-at-128), [at 64](REFERENCE.md#and-at-64)), in the emulator but for the last rows, and none of it a recommendation:

   | | 32 frames | 64 | 128 |
   |---|---|---|---|
   | Interrupts a second at 44.1 kHz | 1378 | 689 | 345 |
   | Lost in two seconds of direct output at 8 kHz: the fork's line, 0.9.5-a4 | 16 ms, 53 ms | 92, 102 | 132, 127 |
   | The same with a CD track | 58, 100 | 152, 191 | 191, 191 |
   | Lost with the timer stopped under a CD track, protected mode | 64, 54 to 56 | 65 to 67, 75 to 77 | 65 to 68, 88 to 89 |
   | The same, real mode | the fork's line fails, 2 to 4 | fails, 6 to 7 | fails, 27 to 28 |
   | Ishar on 0.9.5-a4, much upper memory free | crashes, or at least never reaches its menu | 8 runs of 8 reach it | 4 of 4; by hand 6 of 7 |
   | The same, laid out as the real PC (looks) | crashes, 3 of 3 | not run | crashes, 7 of 7 |
   | Alien Trilogy, Command and Conquer, Ultima II on 0.9.5-a4 | fail, three takes of three | not run | right, three of three (Ultima II: no crash, no sound compared) |
   | The real PC: direct output at 8 kHz, lost | the fork's line none, 0.9.5-a4 50 | not run | 0.9.5-a4 90 |
   | The same with a CD track | 24 to 27, 105 | not run | 119 to 121 |
   | The timer stopped, protected mode | 73 to 79, 174 | not run | 104 to 113 |
   | The same, real mode | none, 6 | not run | 23 to 26 |
   | Ishar on 0.9.5-a4, on the real PC | crashes, 1 run | not run | **stops with an error too**, 1 run |

   The PC's rows are with fast DMA off, and 0.9.5-a4's figures at 32 frames are one run each ([HARDWARE.md](HARDWARE.md#the-third-kit-2-january-2027)); the fork's line has not been
   run there at 128. Where the emulator and the PC disagree the PC decides.

   **What the merged driver has to pass on the real PC, at the period chosen for it:**
   - *Time lost at 8 kHz:* within 2 percent in each case, against the same PC without a driver
     ([the limit and its reason](FINDINGS.md#cand-18)).
   - *Ishar:* reaches its language menu. The cause of the PC's crash has a name
     ([E-17](EXPERIMENTS.md#e-17-why-does-ishar-crash-on-095-a4)): the host's block at the top of low memory. Where the merged
     driver answers a cause that has a name, three runs of three; for a crash without one, five of five. A crash there stops the merge until it is
     explained. The older crash at 32 frames is not explained, so if that period is chosen its runs count as well.
   - *Where the driver's own blocks lie,* in the emulator laid out as that PC and on the PC itself. The author's placing comes in with his
     release, and the merge is not finished while a game crashes by it. Two things have to hold at once:
     nothing of the driver's lies between the end of the memory DOS gives a program and the end of memory the PC reports
     (INT 12h); and the free low memory is one piece, so that the gap his 0.9.5-a1 closed does not come back.
     How is proposed in this step, with figures. Keeping the block low and closing the gap serves a program that finds the end
     of memory in any way, and is preferred where it can be done. Keeping it at the top and lowering the PC's own figure serves only a program that
     asks INT 12h or DOS. Nothing is built for it yet.

   **The kit that asks it,** for that one and every later one. Its list is settled when the merged driver
   runs in the emulator, and it takes at most 40 minutes or six restarts:
   - the start without a driver runs every case that can run without one: direct output, and the timer at 8 kHz in real
     mode and from DOS/4GW (the third kit lacked those two);
   - each start prints the PC's memory blocks with their addresses, and what screen chip it holds, where no new program is needed for it;
   - no question about the PC's own parts is left for the day of the run: each is settled before the kit is built, and the message with the kit
     names the PC's own menu line;
   - no test by ear. If the treble (CAND-213) is asked of the PC again, it is by a recording, the tone with two plain tones beside it and the
     recorder left where it stands, or by ear with several rounds and the build not named. The card's own filter is measured before one is designed.

   **Before the library is run on his release, a count of steps has to earn its use.** The old count
   ([the thirty read again](SWEEP.md#the-thirty-read-again)) judges until then. The proof, fixed now:
   - the takes are the thirty's own with cuts and repeats planted in them, as on 31 December 2026, all of them;
   - a take is judged by steps only if the count finds eight or more of every ten cuts, and of every ten repeats, planted in it, and the
     take then fails; any other take is "not judged" by steps and never counts as a pass;
   - the control's own takes, and Lethal Weapon's pair with a driver, never fail by it;
   - it goes into use only if it judges at least 15 of the 30 takes so. If not, the old count judges and each result says so.

   Then the whole harness is run again on the result:
   that is what it was built for.
2. **Bisect what the fork introduced.** CD audio dropping out during disc
   reads (CAND-6), short single-cycle blocks playing flat (CAND-19), and
   whichever of the sweep's fork-only faults (CAND-30, CAND-31, and the
   forty games that differ on the fork alone for other reasons) survive
   step 1.
3. **The faults that are in every version**, ranked by how many games
   each reaches in the sweep, not by how interesting they are. The ten
   conformance faults present in both ([KNOWN-ISSUES.md](KNOWN-ISSUES.md); one of them, CAND-18, is inside the limit on the fork's build in the cases that could be judged)
   and the sweep's both-build candidates. Each fix is proposed with its
   test case, and the test has to fail before the fix and pass after.
4. The virtual ESS's compatibility-mode stereo channel order, per the
   ES1868 data sheet.
5. The virtual SB16's rate step, 178.09 Hz, set to the 177.80 Hz measured on
   the real CT2291 (CAND-210). The table itself is already the card's.
6. A DPMI host that absorbs a client's HLT instead of faulting it, if the
   sorting finds a game that idles that way.
7. The ESS half-rate mode, which needs a mixer change first.

## 3. Ideas, not commitments

Each came out of something the sweep measured. None is designed. Each
names what would have to be found out first.

- **Changing discs without a hotkey.** Thirty-three games in the library
  come on more than one disc, and one of them (Gabriel Knight 2, five
  discs) fails at a disc read. *First:* a survey of how each multi-disc
  game asks for the next disc, to see whether the driver could tell.
- **A loader helper for "Packed file is corrupt".** Three of the
  library's launchers call LOADFIX, which the real PC's DOS does not
  carry. *First:* a member for the class (CAND-28 has none yet) and the
  load address measured.
- **A limiter in place of the fixed 6 dB of headroom.** Disc music and
  game sound are each halved so that their sum cannot clip (CAND-27).
  A limiter would keep full level when only one is playing. *First:* a
  listening comparison on the real card, since the author's doubling of
  game samples while no disc plays already answers half of it.
- **More in `UCDD -status`.** The sweep's hardest cases to read are the
  ones where a game simply exits. A last-error line for the DPMI host and
  the CD-ROM driver would turn a screenshot into a diagnosis. *First:*
  the list of exits from the sorting, to see what would have helped.
- **The DPMI host's start-up cost.** A DOS/4GW game's first sound comes
  about 2 s later under the driver than without it, and the fork's build
  is 0.86 s slower than the author's. *First:* find where the time goes;
  it may be the extender's own probing, not the host.
- **Reading ahead on the disc image.** A CD-audio game's first sound
  comes about a second later under the driver, and it moves with the
  disk's cluster size (CAND-23). *First:* the same measurement on the
  real PC's real disk.

Not planned: a mode that keeps the driver's sound for programs that need
VCPI (the author's design excludes it, for a reason); compressed audio
tracks; any tuning of the card's interrupt timing before the real card
has been measured.
