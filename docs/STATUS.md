# Status: where the work stands

Written by Claude. As of 2 January 2027. One page, updated at every
stage: what is done, what each stage proved, what is in hand and what
comes after. The evidence for every line is in the pages it links to and,
behind them, in [ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md).

## In one paragraph

The fork's driver development stopped on 24 October 2026 and has not
resumed. Since then the fork has built a test harness around one pinned
build of its own driver and the author's releases (his source unchanged, at the
harness's 32-frame output period), and has
run it stage by stage, each stage closed only when its acceptance lines
were met with recorded runs. The harness does not change the driver: a
fault it finds becomes a row with evidence, never a patch. Seven stages
are closed. The eighth, sorting every game into one bin and writing a
report per fault, is in hand. To use the driver, start with
[QUICKSTART.md](QUICKSTART.md), [HOWTO.md](HOWTO.md) and
[REFERENCE.md](REFERENCE.md); every page is listed by kind in
[the index](README.md).

> **Which build of the author's.** Every result on this page for one of his 0.9.5 releases was measured on his source, unchanged, built at this
> harness's **32-frame** output period. His standard build has used 128 frames since
> 0.9.4-a2 (his release notes: "Use a 128-frame audio output period instead of 32 frames").
> So these are not results of the driver he ships. Of his releases since then only 0.9.5-a4
> has been run at 128, on 30 and 31 December 2026 and on the real PC on 2 January 2027: [what was run and what came of it](REFERENCE.md#what-was-run-at-128).

## The stages

| Stage | What it is | State | What it proved |
|---|---|---|---|
| Environment | The emulator, the guest, the recorder, the ledger, the commit checks | Closed 25 October | A run can be reproduced from its record, and a recording says whether a silence is the guest's or the recorder's. |
| Unit tests (Tier 0) | The driver's own parsers and converters, assembled unchanged and fed known inputs | Closed 25 October | CAND-1 to CAND-3. |
| Driver conformance (Tier 1) | The CD-ROM driver through the MSCDEX interface on synthetic discs | Closed 25 October | CAND-4 to CAND-6. |
| Virtual card conformance (Tier 2) | The virtual Sound Blaster, DMA controller and interrupt controller, from real mode and three kinds of protected-mode client | Closed 28 October | CAND-7 to CAND-21, and a list of cases only a real card can judge. |
| Catalogue | 838 games: launch command, disc image audit, sound engine and DOS extender of each, and the engine by extender matrix | Closed 29 October | Which games share a runtime, so a fault is counted by family and not by game. |
| Calibration | 84 known games, three runs each on the bare card and the pinned build | Closed 2 November; judged again on 5 and 6 November | The harness confirms working games and separates match from mismatch. [CALIBRATION.md](CALIBRATION.md) |
| Sweep | All 838 games, left alone for 90 seconds, on the bare card, the pinned build and the author's 0.9.5-a2 | Closed 9 November | CAND-22 to CAND-32 (the first met during the calibration) and the families in [SWEEP.md](SWEEP.md). |
| Triage, reports, hardware kit | One bin per game per build; one report per fault or per family; a kit for the real PC | In hand | |

Beside these runs a second track: the method itself (the commit checks,
the ledger, the rules a result must obey) is versioned on its own branch
and tightened whenever the work shows a hole in it. On 10 November the
fork's own history was rewritten once: commit messages, file wording and
commit dates only, no code.

## In hand

1. **Three things before the sorting**, done on 10 November, because
   each could move a whole group of games. The author's compatibility
   wiki was read again at its current state: its tables are unchanged, so
   no game's entry moved, and a new page lists one game without CD audio,
   BioForge, installed with `-vcpi`. One plan of 72 takes, all recorded:
   - the games on the Phar Lap and PMODE/W extenders, taken again with the
     driver installed with `-vcpi`, the author's documented remedy for
     programs that need VCPI. Six of the seven Phar Lap games run with it
     on both the pinned build and 0.9.5-a2, and four of the five PMODE/W
     games on 0.9.5-a2. Only two of them are identified as supporting
     only VCPI, which is what makes a stop the driver's stated limit: 386
     Spys, by its own message, and BioForge, by the author's wiki. The
     other eight, and `ULTIMA8` and `BLASTER!`, which still stop with it,
     are host candidates; the five PMODE/W games are one candidate for
     their group, since the author's README says PMODE/W takes the
     driver's DPMI host when VCPI is hidden.
   - the author's 0.9.5-a3 (7 November), which changes one thing, the
     DPMI host's free-memory answer, on 40 games: the protected-mode games
     whose state under 0.9.5-a2 is not the control's, the memory finding's
     four games, and a passing game from each protected-mode group that
     has one (ten groups of 26). These takes were made without `-vcpi`.
   - a new control take for the 13 of those games first swept on the
     bench's earlier setup.
2. **The sorting**, first table on 10 November. Every game has one bin
   per build, in a fixed order of questions, read against the other games
   that share its sound engine and extender. A title with CD-audio tracks
   passes only where its sound was matched piece by piece against the
   control and found the same; one that runs with sound at the control's
   level and time, but whose sound was not matched, is counted apart as
   "runs with sound", neither a pass nor a fault. After the matching below,
   on the pinned build 222 games pass and 9 run with sound; on 0.9.5-a2,
   318 and 9. 317 and 314
   are silent in the control's first 90 seconds, a game waiting for a key,
   which a run without interaction cannot judge. On the night of 10
   November one plan of 126 takes, all recorded:
   - every fault bin on the pinned build or 0.9.5-a2 that rested on one
     take, by the game's state or its sound, taken twice more (the bin
     stands on two takes of three, else it is marked flaky): all 44 held,
     on all three takes;
   - 0.9.5-a3 with `-vcpi` on the twelve Phar Lap and PMODE/W games: on
     a3 too, 386 Spys and BioForge read as the driver's stated limit; four
     of the five PMODE/W games reach their control's state with it, three
     of them with sound (S.T.O.R.M. sits still, as its control does), and
     Blaster! still stops;
   - the author's 0.9.5-a1 on the five PMODE/W games: all five exit to
     DOS, silent, as on 0.9.5-a2 and a3, so the fault is not new in a2;
   - the pinned build with `-vcpi` on the two PMODE/W games that stop on
     it: both run with sound;
   - the one control take whose recording had failed, taken again and
     recorded, so that game is read now: it passes on the pinned build
     and runs with sound on 0.9.5-a2.

   The sound of the 93 rows that ran with sound, and the further takes
   of the eight games whose sound differed, was then matched against
   their controls from the stored recordings (109 pairs): on the pinned
   build 16 of those games pass and 7 differ from their control; on
   0.9.5-a2, 27 pass and 25 differ. 9 on each build still run with sound
   unmatched, for want of a matched pair of control takes to measure
   against. Two 0.9.5-a2 sound faults read
   different on one take of three and are marked flaky.

   Then, on 11 November, the control first: a difference in matched sound
   counts only where the game's own control repeats itself. Every game
   with such a difference and no control pair got a second control take
   (31 games); 30 repeated, and one did not, so its sound is not read on
   either build. Each difference resting on one comparison was taken
   twice more (42 rows): 38 held on three of three, 2 on two of three, 2
   did not repeat and are marked flaky. The other unmatched pairs (283 on
   the pinned build, 296 on 0.9.5-a2) are not matched and stay not read;
   a game without CD audio passes without them.

   On the night of 11 November one plan of 261 takes, judged on 3
   December, and on 3 December 28 more for the 25 takes whose recording
   had failed or whose game had not started (all 28 recorded):
   - 0.9.5-a3 once on each of the 80 games that are candidates on
     0.9.5-a2 and had no a3 take: those games are now read on a3's own
     take instead of a2's carried over, 120 games in all;
   - the base (0.9.3b) once on each of the 63 games that differ on the
     pinned build only and had no base take (item 4 below);
   - two more takes of every level fault that rested on one take outside
     the two largest families, and of 26 members of those two families:
     57 of the 59 held on two takes of three or more; 2 did not and are
     marked flaky.

   On 3 and 4 December one more plan of 142 takes: two more takes of each
   of the 71 faults on the pinned build that still rested on one take (55
   by level, in the two largest families, and 16 by the sound's shape, in
   nine others). All 71 held on two takes of three or more (69 on three of
   three); none is marked flaky, and no game's verdict moved.

   On 22 December the readers of the screens were mended and every stored
   screen read again: 43 of 5516 takes changed state, 30 of which had been
   read as running when the game had stopped, crashed or exited. The DOS extenders of 14 games were corrected in the catalogue.
   One new fault came of it: Ultima II stops with a divide overflow on both
   builds, where the control and the CD-only build stop at the game's own
   "wrong disk" message (CAND-170).

   On 24 and 25 December the sound of every pass on the pinned build and
   0.9.5-a2 was read against its control's. 13 passes on the pinned build
   and 21 on 0.9.5-a2 still differed against a second control take and were
   taken twice more: 31 held (27 on three takes of three, 4 on two) and
   are sound faults or, for one, a late start; 3 did not and are marked
   flaky. Another 72 and 103 differ on one take, by their counts of gaps and
   repeats; they were counted, not taken again, and keep their pass. The amount
   of sound is now counted from each recording's first sound, which moved
   ten readings of six games.
   [SWEEP.md](SWEEP.md#what-was-read-of-the-passes) splits the passes by
   what was read of them and names every row that moved.

   On 26 December a late start came to be judged on the allowance of the
   extender that runs the game, one set for every build: eight games changed
   their verdict on a build, and five filed by level are late as well.
   [SWEEP.md](SWEEP.md#the-rows-that-moved-on-26-december-2026) names them.
   Seventeen of the passes that differed on one take, 16 games, were taken
   twice more, and every one is a sound fault now. In 9 of the 16 games the
   pinned build's CD-only form, without the virtual sound card, is over the
   limit by its steps too ([SWEEP.md](SWEEP.md#seventeen-passes-taken-again-and-the-cd-only-build)).
   Whether those are pieces out of place or a wave of another shape is not settled
   ([the thirty read again](SWEEP.md#the-thirty-read-again)).

   As of 26 December, on the pinned build 205 games pass and none runs with
   sound unread; on 0.9.5-a2, 291 and 2; on 0.9.5-a3, 294 and 6. 313, 310
   and 310 are silent in the control's first 90 seconds. (Since 2 January 2027 289 pass on 0.9.5-a2 and 292 on 0.9.5-a3:
   [three rows moved](SWEEP.md#the-rows-that-moved-on-2-january-2027).) Of the passes, 24 on
   the pinned build and 76 on 0.9.5-a2 were read by every measure.
3. **The reports.** One per fault, or one per group of games where the
   whole group fails the same way, largest first. The candidate rows are
   written in the notes (ISSUES.md, CAND-33 to CAND-208): 138 rows
   for 203 faults (a game on a build), the PMODE/W games on 0.9.5-a2 one
   row; 83 more joined rows that existed; 22 rows of 25 December; and 16 of 26 December. On 11 November every candidate
   was given a family by rule (the builds, the verdict and the measure
   that differs first, the symptom); 41 families now hold two games or more,
   each a row of the register (FAM-1 to FAM-46, four of which are down to
   one game and one to none) that its members' rows
   point to; [KNOWN-ISSUES.md](KNOWN-ISSUES.md) lists them. The reports
   are written, met in part: one per family and one per cell row, 44 in
   all, largest first. They are the tables set out in the reports'
   template, and they say so. In each, the trace and the hypothesis are
   empty (the driver is frozen); the evidence is one emulator in 42 and
   two in 2. One game of most reports was run on the second emulator, with
   its control, and is judged there only where that emulator could have
   shown the opposite: two reports show the same fault on both (FAM-3,
   Transport Tycoon under 0.9.5-a2, the same message; FAM-10, It Came from
   the Desert on the pinned build, the same silence), 32 are not judged
   ([BENCH.md](BENCH.md#the-second-emulator) says why most cannot be), and
   nine, by the shape of the sound or its time, which that emulator does not
   judge, were not run there. One
   game that left its family, Balance of Power on the pinned build, crashes
   on the first emulator and runs on the second: a dispute (CAND-117). The
   expected behaviour is the control's, with no document cited; each
   quotes the author's release notes that a search finds on its symptom.
   Of the 217 candidates on the pinned build and 131 on 0.9.5-a2 (4 and 8 of
   them flaky; 129 on 0.9.5-a2 until 2 January 2027), two
   rest on one take by the count, both late starts (Pizza Tycoon on 0.9.5-a2,
   where the two further takes made for its sound start as late; Spirou on
   the pinned build), 25 and 14 have a
   take on the second emulator, and the pinned build's CD-only form (C1) was
   taken for 48 and 18 of them, read for 29 and 14, and since then twice
   for each of the 16 games of 26 December.
4. **The label on the fork-only faults.** A fault the pinned build has and
   the author's release does not is one of two things: a fix the author
   made after the fork's base (0.9.3b; his line is 53 commits past it at
   0.9.5-a4),
   or something the fork's 238 commits introduced. The label is placed by
   measurement where a run on the base is cheap. The base is built (twice,
   the same), its settings file proven byte for byte against its own
   setup program's save. One take of it on each game where the two
   builds differed by 3 December (none was taken for the faults filed since):
   of the
   107 that differed on the pinned build only, 77 read as the pinned build on 0.9.3b (a fix the
   author made since), none as 0.9.5-a2, 30 neither; each family's line
   counts its members' readings; of the 11 that differed on 0.9.5-a2 only, 7 read as
   the pinned build (the author's line changed since 0.9.3b), 1 as
   0.9.5-a2, 3 neither. Of three conformance cases, ten runs each: CAND-6
   is the fork's own, CAND-22 a fix the fork lacks, CAND-19 unknown.
5. **The kit for the real PC**: the conformance cases a real card must
   judge, and a short list of games, one passing and one failing from each
   group, ranked by how many games the group holds. A person ran it on the
   PC on 28 and 29 December. The 30 small cases and the first 27 game runs (21
   games) stand as evidence; the round meant for 0.9.5-a2 ran without a driver
   ([HARDWARE.md](HARDWARE.md)). A second, shorter kit put the author's
   0.9.5-a4 on the same PC on 29 December: 18 small cases and 15 game runs. A third, on
   2 January 2027, asked each build at its own output period: 57 runs of small cases, a tone test
   by ear and five game runs.

## After that

Development resumes: first the fork's line is brought up to the author's
current release, then the faults are fixed in order of how many games each
reaches. [PLANS.md](PLANS.md) has the list.

## What has not been done

- One PC has run three kits, once each, on this fork's driver and on the author's
  0.9.5-a4 ([HARDWARE.md](HARDWARE.md)). Every candidate not named there is
  emulator-grade, and no other release of his has a result from this PC.
- No game has been played through on the bench. The sweep launches a game and
  leaves it alone for 90 seconds; a game that waits for a key is judged on
  whether it waited rather than crashed. One run a game, no key pressed, no
  game left by its own menu. Two faults were found only by pressing a key or
  leaving a game: CAND-212 (Ishar) and CAND-211 (Little Big Adventure and five
  more). The sweep ran all seven and showed neither, so its passes say nothing about faults of that kind
  ([SWEEP.md](SWEEP.md#what-the-sweep-cannot-say)). Fifteen games were left
  by their own menus, and seven were taken through their opening pages, for
  those two faults ([E-16 and E-17](EXPERIMENTS.md#e-16-why-is-the-prompt-dead-after-little-big-adventure)).
- Treble is not judged. The comparison of recordings reads 150 Hz to 5 kHz, and
  no pass says anything about what lies above (CAND-213,
  [SWEEP.md](SWEEP.md#what-the-sweep-cannot-say)).
- **None of the author's 0.9.5 releases has been run in full as he builds it.** Every
  result here for them is at a 32-frame output period, unless the line says "at 128", and his standard build is 128
  ([the output period](REFERENCE.md#the-output-period)). 0.9.5-a4 as he builds it has
  been run on 18 small cases, Ishar and 70 games, and on two games with the driver stepping aside
  ([what came of it](REFERENCE.md#what-was-run-at-128)); on the real PC it has been run on five small cases, a tone
  test by ear and two games ([HARDWARE.md](HARDWARE.md#the-third-kit-2-january-2027)); the sweep and his other
  releases have not met such a build. Four small cases and Ishar have been run
  at 64 frames as well ([at 64](REFERENCE.md#and-at-64)).
- **Every game of the sweep was run with the driver held on** (four were run on 31 December with it stepping aside), which is not how a fresh set-up of this
  fork's line behaves with a data disc or none
  ([what that means for the candidates](SWEEP.md#what-it-is)).
- The author's 0.9.5-a3 has been run on 120 games only, one take each, at 32 frames.
- His 0.9.5-a4 (11 December 2026), at 32 frames, has been run on seven conformance cases
  ten times each, on twelve more three times each, and on 100 games, 97 of them picked
  where it could differ from his a2, one take each and three where it did. By the sorting of that day, of
  the 82 with a fault on a2 (five of them not in every take), one is mended: I
  Have No Mouth and I Must Scream, its memory message, as on his a3. Of the 15
  that pass on a2, 12 still pass and Tyrian gave no answer. Three games had
  three takes on a4 against one on a2; with three on each (30 December) none of
  them tells the two apart: Wake of the Ravager starts within its limit in three
  takes and in two, Command and Conquer has one gap too many in three takes and
  in two, and Master of Orion's counted steps are inside in two takes of three on
  both. Master of Orion also plays about 2 dB louder than without a driver, on both; for a4's
  first take that was known, for a2 it is new. The sorting counts all three on a2 since 2 January 2027:
  the first as flaky, the other two as candidates. The sweep has not been run
  on it, and the pinned build has not moved. Its rotating end-of-interrupt
  fix passes where every earlier build failed (CAND-8).
- A second emulator has run a dozen controls that fail on the first and one
  game of each report, one take each. It settles few of them; everything
  else rests on one emulator.
