# Known issues

A plain list of every fault the test harness has found in the driver, and
whether each is in this fork, in the upstream project, or both. Written by
Claude from the rows in [ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md), which hold the
evidence. Status as of 2 January 2027.

**How to read it.** Each row but those of the third, fourth and fifth tables is one fault,
reproduced in an emulator: ten
runs out of ten for the conformance tests; for the game sweep, two takes
of three or better up to CAND-32, and from CAND-33 each row says how many
takes it rests on. Which of them a real PC has shown, and which it has
not, is on [HARDWARE.md](HARDWARE.md).

- **Fault**: what the driver does wrong, in one line.
- **In this fork**: whether the fault is present in this fork's driver at
  the commit the harness tests.
- **In upstream**: whether the same case shows the fault in the upstream
  project's most recent release the harness has run in full. That is
  0.9.5-a2. The author released 0.9.5-a3 on 7 November 2026 (two commits
  past a2: a margin in the DPMI host's free-memory answer, and the version
  number); it has been run on 120 selected games, and where a row below
  differs on a3 the row says so. The author released 0.9.5-a4 on 11
  December 2026 (three changes, two of them taken from this fork). Nineteen
  conformance cases (seven ten times each, twelve three times each) and 100
  games have been run on it in the emulator, and 18 small cases and 13 games
  on a real PC ([HARDWARE.md](HARDWARE.md#the-authors-095-a4)), where it has also been run as its
  author builds it ([on 2 January 2027](HARDWARE.md#the-third-kit-2-january-2027)); the sweep has
  not. Where a row below differs
  on a4 the row says so.
  **Every one of these was built at this harness's 32-frame output period. The
  author's standard build uses 128 since 0.9.4-a2** (his release notes:
  "Use a 128-frame audio output period instead of 32 frames"),
  so "In upstream" speaks of his source, not of the driver he ships. On 30
  December 2026 his 0.9.5-a4 was run at 128 on 18 small cases (four of them at 8 kHz),
  Ishar and 70 games: no small case changed its verdict, and where a game's or
  a case's answer changed the row says so
  ([what was run at 128](REFERENCE.md#what-was-run-at-128)). The next day the ten games
  whose answer had moved had three takes at each period, and four small cases and Ishar were run at 64
  ([at 64](REFERENCE.md#and-at-64)).
  "Fixed" means the case passes there; "Never present" means upstream
  never had it.
- **More**: a link to the fault's entry in [FINDINGS.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md), which says
  which test found it, what the driver should do, which document or data
  sheet says so, and what the working hypothesis is where there is one.

The third and fourth tables came from the real PC, and the fifth from listening. The first, second, sixth
and seventh are the conformance tests' findings (the driver driven by test programs).
The eighth is the game sweep's.

## In this fork and in upstream

The driver has these faults in both, but for one: the time lost at 8 kHz is over the
limit in upstream only, in the cases that could be judged. They are properties of the driver's
design rather than of the fork's changes.

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| After Eject, the device status never reports the door open | Present | Present; the eject itself is refused while CD audio is attached | [CAND-4](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-4) |
| OCW2 Set Priority is dropped; after a rotating EOI neither pending request is served | Present | Fixed in 0.9.5-a4 (the rotating EOI A0h in real mode, the form this case sends); on 0.9.5-a2 Set Priority passed and the rotating EOI was lost | [CAND-8](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-8) |
| A full 64 KB 8-bit auto-init buffer is refused | Present | Present | [CAND-10B](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-10b) |
| A DMA channel moved at a block end is not followed; the old buffer keeps sounding | Present | Present in 2 runs of 10 | [CAND-11](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-11) |
| A 16-bit stereo auto-init block of an odd sample count is refused | Present | Present; the block plays but no interrupt follows the exit command | [CAND-12](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-12) |
| Odd-count 16-bit stereo single-cycle blocks swap channels every other block | Present | Present; the unsigned case is refused outright | [CAND-13](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-13) |
| SB Pro stereo: the first data byte after the silent byte goes left; two data sheets say right | Present | Present | [CAND-15](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-15) |
| After an 8237 master clear and re-setup, the block interrupt comes at once, not after the block's remainder | Present | Present | [CAND-17](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-17) |
| Direct DAC at 8 kHz plays 1 to 3 % slow under the port trap | Within the limit of 2 % on the real PC, where time is lost only while a CD track plays, at most 1.4 %, and at most 0.4 % with the chipset's fast DMA on; the pitch was not recorded. The limit is the comparison's own for speed ([why](FINDINGS.md#cand-18)) | **Over the limit.** On the real PC 0.9.5-a4 loses 50 ms without a CD track and 105 ms with one, where the pinned build loses none and 24 to 27 ([HARDWARE.md](HARDWARE.md#the-authors-095-a4)); the pitch was not recorded. Those are at 32 frames, one run each. With a track it is over by inference: the PC has no such run without a driver. As its author builds it, at 128, it loses 90 ms there without a CD track (4.5 %) and 119 to 121 with one. At 128, in the emulator, both lose more: 0.9.5-a4 127 ms without a CD track and 191 with one, this fork 132 and 191. At 64: 0.9.5-a4 102 and 191, this fork 92 and 152 | [CAND-18](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-18) |
| While the DMA channel is masked, the virtual transfer runs on and the interrupt arrives early | Present | Present | [CAND-20](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-20) |

## In this fork only, fixed in upstream

The fork's driver has these; upstream has since fixed them. They are the
fork's backlog: the plan is to bring the fixes in when development resumes.

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| A CUE sheet with INDEX 02 or higher is refused | Present | Fixed | [CAND-1](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| A CUE sheet with a UTF-8 byte order mark is refused | Present | Fixed | [CAND-2](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| An audio-only CUE sheet is refused, alone or in an MDM list | Present | Fixed | [CAND-5](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| A 16-bit OUT to port 20h is dropped whole, so the 21h mask byte never lands | Present | Fixed | [CAND-7](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| An 8-bit block past the end of its 64 KB DMA page is refused | Present | Fixed | [CAND-9](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| A 16-bit auto-init buffer over 32 KB is refused | Present | Fixed | [CAND-10A](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| Mixer register 81h is ignored; 16-bit samples cannot use the 8-bit channel | Present | Fixed | [CAND-14](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| CD audio stalls for 307 ms when a real-mode game stops the timer | Present | Fixed | [CAND-16](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |
| An auto-init transfer from a buffer above 1 MB gives no sound | Present | Fixed | [CAND-21](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#fixed-upstream) |

## In this fork, found on the real PC

Found on 28 December 2026 on a real PC with a real Sound Blaster 16. The
author's 0.9.5-a4 was run there the day after. The first rests on seven runs of
one small case (one without the driver, three with each build). The second is the card's own
rates, timed on that PC, against the driver's, read from its source and heard
at seven rates in the emulator. The third was seen on the PC in two of Little Big
Adventure's six runs, and in the emulator in some runs: three of three at first, fewer since.

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| The interrupt controller's special mask mode is dropped, so an interrupt that should come through waits | Present | Present: 0.9.5-a4 fails the same case on the same PC, with CD music too. *By reading* its source, it passes the command to the controller; that alone does not mend it | CAND-209, [HARDWARE.md](HARDWARE.md#confirmed) |
| The virtual Sound Blaster 16 plays every rate 0.16 percent above the real card's | Present | Another difference: at the one constant measured 0.9.5-a4 plays the manual's rate, 1.3 percent above the card's (in the emulator) | CAND-210, [HARDWARE.md](HARDWARE.md#the-rate-table) |
| After some protected-mode games are left, the DOS prompt takes no key: Little Big Adventure and Command and Conquer on the PC; Raptor, Shadow Warrior, Duke Nukem 3D and Rise of the Triad in the emulator | Present, in some runs | In 0.9.3b and 0.9.3d. Mended in 0.9.4; 0.9.5-a4 does not have it | CAND-211, [E-16](EXPERIMENTS.md#e-16-why-is-the-prompt-dead-after-little-big-adventure) |

## Seen in upstream only, found on the real PC

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| Ishar crashes in its opening pictures, after a key. Two crashes: on a PC with little upper memory free the driver's own code lies where the game writes its sound tables (found 2 January 2027); at 32 frames there is an older one beside it, not explained | Not seen in the emulator, at 32, 64 or 128 frames, nor at 32 on an emulated PC laid out as the real one. Never run with this game on the real PC | **Present in 0.9.5-a4 as its author builds it (128 frames) on the real PC, in the one run there**; and on an emulated PC with the real one's memory layout, 7 runs of 7 (by hand, not in the ledger). With more upper memory free that build reached the menu in the emulator in 10 runs of 11 (four of them in the ledger), and one built at 64 frames in 8 of 8. At a 32-frame output period: present in 0.9.5-a1 to a4 in the emulator, and in 0.9.5-a4 on the PC, in some runs; not in 0.9.3b; once in the five runs that count in 0.9.4-a3, every run in 0.9.4-a4 | CAND-212, [E-17](EXPERIMENTS.md#e-17-why-does-ishar-crash-on-095-a4) |

## In both, found by listening

On 30 December 2026 the owner compared 30 pairs of ten-second recordings, each
with and without a driver, and did not know which was which. The cause below
rests on reading and on a look at those recordings, not on a run made to test
it. On 2 January 2027 the real card was asked by ear, with one tone; that test
could not tell hearing from guessing ([HARDWARE.md](HARDWARE.md#the-third-kit-2-january-2027)), and the card has not been measured.

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| Sound a game plays at a low rate (11 kHz, say) is brighter than on the card | Present, in the emulator. Each sample is held until the next, and no filter follows. A 2 kHz tone played at 8,000 Hz leaves a second tone at 6 kHz only 10 dB under it, where the emulated card leaves one 51 dB under. | Present in 0.9.5-a4, and weaker: the second tone is 21 to 22 dB under the first. A sound started by an older command (below A0h) goes through the Sound Blaster Pro's 3.2 kHz filter there, on a virtual Sound Blaster 16 too, so it also loses treble of its own. His release notes for 0.9.1c say: "Honor SB Pro PCM volume and output-filter settings for cleaner legacy sound effects." Sounds started by the Sound Blaster 16's own commands get straight lines between the samples; this has not been measured with a tone | CAND-213 |

## In this fork only, introduced by the fork

The fork's own work created these; upstream never had them. To be found and
fixed by bisecting the fork's commits when development resumes. CAND-211 was
listed here until 30 December: it is in the fork's base as well.

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| CD audio drops out for up to a third of a second during disc reads under play | Present | Never present | [CAND-6](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#introduced-by-the-fork) |
| 256-byte 8-bit single-cycle blocks play 1.9 % low with sidebands while CD audio plays | Present | Never present | [CAND-19](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#introduced-by-the-fork) |

## Undetermined

| Fault | In this fork | In upstream | More |
|---|---|---|---|
| 2.6-bit ADPCM decodes differently from DOSBox-X | Present | *By reading* only: not testable without changing its source; the real card decides | [CAND-3](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#undetermined) |

## Found by the game sweep

Found by running 838 games on the control, this fork and upstream's
0.9.5-a2. These are measured differences from a machine with no driver,
not all of them faults: two are the driver working as designed and are
listed so that nobody is surprised by them.

| What | In this fork | In upstream | More |
|---|---|---|---|
| A launcher helper (SETMUL) stops with a protection fault under the DPMI host; 81 launchers call it | Present | Not present | [CAND-22](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-22) |
| A CD-audio game's first sound comes later than without the driver | Present, a median 1.3 s | Present, a median 0.9 s | [CAND-23, CAND-24](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-23) |
| A program sees about twice the memory under the driver; a few games fail on one side only | Present | Present | [CAND-25](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-25) |
| I Have No Mouth and I Must Scream stops with a memory message | Present | Present in a2; fixed in a3 (the game runs there, one take) and in 0.9.5-a4 (three takes of three, the sound as without a driver) | [CAND-26](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-26) |
| The disc's music is 6.0 dB quieter than through the card's own CD input (headroom, by design) | Present | Present | [CAND-27](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-27) |
| "Packed file is corrupt" under the driver only | A class with no member yet | A class with no member yet | [CAND-28](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-28) |
| Gabriel Knight 2 (a five-disc set) stops at a disc read error | Present | Present | [CAND-29](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-29) |
| Ultimate Domain plays no sound | Present | Not present | [CAND-30](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-30) |
| Gabriel Knight 1 falls silent at its menu | Present | Not present | [CAND-31](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-31) |
| Game samples are 6.0 dB quieter than on the bare card; 67 games | Present | Fixed: level with the bare card on 0.9.5-a2. *By reading* its source, the author doubles them while no disc plays | [CAND-32](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md#cand-32) |

## Filed by the sorting, 10 November 2026, and grouped into families

The sorting gave every game one verdict per build and filed a row for each candidate that had none: **CAND-33 to CAND-170**, 138 rows, CAND-171 to CAND-192 on 25 December and CAND-193 to CAND-208 on 26 December, in the register ([ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md)), each with its builds, its takes and its control. On 11 November every candidate was given a family by rule: the builds it shows on, its verdict and the measure that differs first, and its symptom (a level's sign and size class; which limits of the matched sound failed; a stop's state and last message). One line per family of two games or more; a candidate in no such family stands as its own row. The rule, the size classes and the split test are on the bench's families page; each family is a row of the register (FAM-n), and each member's row points to it.

**"Steps back and jumps" need not be skips.** The count is raised by a wave of another shape too, over music
that repeats itself. A second count tried on 31 December 2026 did not settle which it is for the thirty results that
rest on steps alone ([the thirty read again](SWEEP.md#the-thirty-read-again)).

| Family | Games | Fault | Builds | Rows |
|---|---|---|---|---|
| FAM-1 | 81 | LEVEL level, under the control, class 2 of 3 (-8.31 to -3.92 dB) | pin only | CAND-32, CAND-34, CAND-45, CAND-48, CAND-50, CAND-64, CAND-87, CAND-88, CAND-90, CAND-91, CAND-92, CAND-103, CAND-107, CAND-125, CAND-141, CAND-154, CAND-155, CAND-156, CAND-159 |
| FAM-2 | 21 | LEVEL level, under the control, class 3 of 3 (-3.71 to -0.57 dB) | pin only | CAND-34, CAND-46, CAND-47, CAND-49, CAND-52, CAND-54, CAND-55, CAND-57, CAND-89, CAND-93, CAND-94, CAND-108, CAND-113, CAND-115, CAND-134, CAND-149, CAND-150, CAND-151, CAND-167, CAND-168 |
| FAM-3 | 12 | HOST state, EXITED; last message: C:\> | a2 only | CAND-33, CAND-35, CAND-37, CAND-40, CAND-41, CAND-164 |
| FAM-38 | 12 | SFX wave, steps back and jumps | a2 only | CAND-34, CAND-36, CAND-161, CAND-162, CAND-171, CAND-180, CAND-195, CAND-197, CAND-198, CAND-201, CAND-202, CAND-205 |
| FAM-7 | 10 | HOSTLOAD time, late | pin only | CAND-23, CAND-78, CAND-171, CAND-180, CAND-193 |
| FAM-5 | 7 | AUDIO wave, gaps | both; Command and Conquer is here since 2 January 2027: 3 gaps where 2 are allowed, in two takes of three on a2 and three of three on 0.9.5-a4 at 32 frames; as its author builds 0.9.5-a4 (128) none of three takes has a gap too many | CAND-38, CAND-39, CAND-66, CAND-72 |
| FAM-36 | 7 | SFX wave, steps back and jumps | pin only | CAND-104, CAND-160, CAND-199, CAND-200, CAND-203, CAND-206, CAND-207 |
| FAM-4 | 6 | LEVEL level, under the control, class 3 of 3 (-3.71 to -0.57 dB) | a2 only | CAND-45, CAND-83, CAND-84, CAND-120, CAND-125, CAND-155 |
| FAM-17 | 6 | HOSTLOAD time, late | a2 only; on 0.9.5-a4 all six still start late | CAND-24, CAND-79, CAND-90, CAND-101, CAND-160 |
| FAM-6 | 6 | HOST state, HANG; last message: none read | pin only | CAND-31, CAND-33, CAND-35, CAND-124, CAND-131 |
| FAM-8 | 5 | AUDIO wave, gaps | a2 only | CAND-68, CAND-70, CAND-152, CAND-165 |
| FAM-9 | 4 | AUDIO wave, gaps | pin only | CAND-140, CAND-147 |
| FAM-10 | 5 | SFX sound, silent where the control sounds | pin only | CAND-62, CAND-110, CAND-116, CAND-142, CAND-143 |
| FAM-12 | 5 | HOST state, HANG; last message: none read | both | CAND-76, CAND-77, CAND-133, CAND-153, CAND-163 |
| FAM-11 | 4 | LEVEL level, over the control, class 2 of 3 (4.70 to 9.16 dB) | a2 only | CAND-49, CAND-56, CAND-144, CAND-151 |
| FAM-13 | 4 | LEVEL level, under the control, class 2 of 3 (-8.31 to -3.92 dB) | both | CAND-51, CAND-80, CAND-85, CAND-158 |
| FAM-21 | 4 | LEVEL level, over the control, class 1 of 3 (0.08 to 2.99 dB) | a2 only | CAND-105, CAND-113, CAND-119, CAND-206 |
| FAM-14 | 3 | SFX state, HANG; last message: none read | pin only | CAND-60, CAND-111, CAND-121 |
| FAM-16 | 3 | AUDIO wave, steps back and jumps | a2 only | CAND-67, CAND-157 |
| FAM-18 | 3 | LEVEL level, over the control, class 3 of 3 (11.85 to 13.87 dB) | a2 only | CAND-53, CAND-54, CAND-55 |
| FAM-24 | 3 | FLAKY_HOSTLOAD time, late | a2 only; Wake of the Ravager is here since 2 January 2027: late in one take of three, and in none of three on 0.9.5-a4 | CAND-24, CAND-122, CAND-194 |
| FAM-37 | 3 | HOST state, EXITED; last message: C:\> | both | CAND-25, CAND-26, CAND-109 |
| FAM-39 | 3 | SFX wave, match | a2 only | CAND-183, CAND-186, CAND-188 |
| FAM-40 | 3 | SFX wave, match | pin only | CAND-59, CAND-174, CAND-176 |
| FAM-15 | 2 | AUDIO wave, cover | a2 only | CAND-100, CAND-129 |
| FAM-22 | 2 | SFX sound, silent where the control sounds | a2 only | CAND-59, CAND-126 |
| FAM-23 | 2 | FLAKY_AUDIO wave, gaps | a2 only | CAND-42 |
| FAM-27 | 2 | AUDIO wave, steps back and jumps | both | CAND-43, CAND-106 |
| FAM-28 | 2 | HOSTLOAD time, late | both | CAND-23, CAND-24, CAND-97 |
| FAM-29 | 2 | LEVEL level, under the control, class 3 of 3 (-3.71 to -0.57 dB) | both | CAND-86, CAND-136 |
| FAM-30 | 2 | AUDIO sound, silent where the control sounds | pin only | CAND-99, CAND-128 |
| FAM-32 | 2 | AUDIO wave, gaps, steps back and jumps | pin only | CAND-68, CAND-157 |
| FAM-33 | 2 | AUDIO wave, speed slow | pin only | CAND-73, CAND-139 |
| FAM-34 | 2 | AUDIO wave, steps back and jumps | pin only | - |
| FAM-35 | 2 | LEVEL level, over the control, class 1 of 3 (0.08 to 2.99 dB) | pin only | CAND-53, CAND-81 |
| FAM-41 | 2 | SFX wave, cover, gaps | a2 only | CAND-94, CAND-192 |
| FAM-42 | 2 | SFX wave, gaps | a2 only | CAND-173, CAND-181 |
| FAM-43 | 2 | SFX wave, gaps, match | a2 only | CAND-182, CAND-190 |
| FAM-44 | 2 | SFX wave, speed slow, steps back and jumps | a2 only | CAND-104, CAND-179 |
| FAM-45 | 2 | SFX wave, speed fast | pin only | CAND-183, CAND-185 |
| FAM-46 | 2 | FLAKY_HOSTLOAD time, late | pin only | CAND-65, CAND-79 |

FAM-19, FAM-20, FAM-25, FAM-26 and FAM-31 are not in the table: on 22 December the DOS
extenders of 14 games were corrected and some stored screens read again,
and on 23 December the extenders of 15 more were named (X-32, Borland's and
one of Blue Sphere's own). FAM-19 and FAM-25 were left with one game each
(CAND-127 and CAND-148 stand as their own rows) and FAM-20 with none.
On 24 December two faults of the reader that sorts the matched sound were
corrected: a speed exactly on its limit had been read as over it, and the
words "fast" and "slow" had changed places. FAM-31 was left with one game
(CAND-146), Screamer 2 and Screamer Rally moved to FAM-26, FAM-38 is new,
and no verdict moved.
Later that day the amount of sound came to be counted from each recording's
first sound, so that a late start no longer reads as missing sound: FAM-26
was left with one game, Screamer Rally (CAND-98), and three games moved to
the late starts, FAM-17 and FAM-28. On 25 December the games that had
passed without their sound being compared were read against second control
takes: 23 of them (30 counted per build) are now sound faults. They fill
FAM-39 to FAM-45, add one game each to FAM-36 and FAM-38, or stand alone.
Three more are marked flaky. On 26 December every late start came to be
judged on the allowance of the extender that runs the game: FAM-7, FAM-17 and
FAM-38 grew, FAM-28 and FAM-36 shrank, FAM-46 is new. Later that day 17
passes were taken twice more and all became sound faults: FAM-36 has 7 games
now and FAM-38 12, and Epic, Leather Goddesses of Phobos 2 and Treasures of the
Savage Frontier stand alone. SWEEP.md names every row that moved: on
[24 and 25 December](SWEEP.md#the-rows-that-moved-on-24-and-25-december-2026),
on [26 December](SWEEP.md#the-rows-that-moved-on-26-december-2026), and the
[17 taken again](SWEEP.md#seventeen-passes-taken-again-and-the-cd-only-build).
On [2 January 2027](SWEEP.md#the-rows-that-moved-on-2-january-2027) three results of 0.9.5-a2's moved: FAM-5 and FAM-24
grew by one game, FAM-9 and FAM-17 shrank by one, and FAM-21 has one more.

## Stated limits of the driver, seen in the sweep

Not faults. The author's README says a program that supports only VCPI
needs `UCDD -install -vcpi` and loses its sound through the driver. Two
of the library's games are identified as such programs and run with
`-vcpi`: 386 Spys (its own message refuses virtual 8086 mode under
another program) and BioForge (named on the author's wiki). The other
Phar Lap and PMODE/W games that stop under upstream's a2 are not in this
list: nine run with `-vcpi` without being identified as needing only
VCPI (Stargunner, a PMODE/W game, the ninth, 22 December), and two still
stop with it. They are host candidates, five of the six PMODE/W games one
candidate for their group and Stargunner a row of its own (CAND-41), since
the README says PMODE/W takes the driver's DPMI host when VCPI is hidden.

## Held for hardware

Cases whose judge is the real card. Most were judged on 28 December 2026
([HARDWARE.md](HARDWARE.md)).
Still open: which side an odd 16-bit stereo block sounds on; the 48 kHz 16-bit stereo case; the 2.6-bit ADPCM decoder
(CAND-3); and CAND-15's next-transfer question, which needs an SB Pro 2. The
8237 page wrap on an 8-bit block was answered on 2 January 2027: the PC's DMA controller wraps, as its data sheet says.

## Not driver faults

Found by the harness and recorded so that they are not mistaken for the
driver's: MS-DOS 7.1's boot-logo timer hook holding interrupts off for up
to 8 ms every two ticks (`Logo=0` stops it); MS-DOS 7.1 rewriting the BIOS
tick count on a date call; an interpreting emulator at 233 MHz unable to
keep real time for a spinning game on the test host; the emulated sound
card holding a DC level when a game stops, which reads as loud sound until
it is filtered out; 89 games that do not run on the emulated machine even
with no driver loaded. [FINDINGS.md](FINDINGS.md) has the full list.
