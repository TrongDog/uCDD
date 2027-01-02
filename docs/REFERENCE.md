# Reference

Written by Claude. As of 10 November 2026. Tables to look things up in.
Nothing here explains; for the why, see
[ARCHITECTURE.md](ARCHITECTURE.md) and [METHOD.md](METHOD.md).

Unless a row says otherwise, the driver facts are those of the
`count-position` line, read from its source and its README.

## Commands

From the driver's own help text (`UCDD /?`).

| Command | What it does |
|---|---|
| `UCDD -install [-units n] [-ems] [-vcpi]` | Install the driver. Once per boot, before the CD redirector. |
| `UCDD -mount image [-drive d]` | Put an image in a μCDD drive: the first empty one, or drive `d`. |
| `UCDD -unmount [image] [-drive d]` | Take the image out: of the first mounted drive, or drive `d`. |
| `UCDD -status [-reset]` | Print the sound interrupt counts; `-reset` starts them from 0. |
| `UCDD /?` | Print the help. |
| `UCDDSET` | Open the setup menu. `UCDDSET /?` prints its help. |

| Option | Meaning |
|---|---|
| `-units n` | Number of drives, 1 to 4. |
| `-ems` | Keep the CD audio queue in EMS, not in XMS. |
| `-vcpi` | Keep VCPI visible. The sound of VCPI programs then bypasses the driver. |
| `-drive d` | A μCDD drive letter. |
| `image` | An ISO, CUE, BIN or MDM file. An MDM file lists up to 10 discs. |

`-status`, `-ems` and `-vcpi` exist only in a build made with
`--resident-audio`. `-status` is not in the source on the `fixes` branch.

Messages: `The uCDD driver is installed.`, `The uCDD driver is already
installed.`, `The image is mounted.`, `No uCDD drive is available.`,
`All uCDD drives are in use.`, `No image is mounted on the selected
drive.`

## Build options

`python scripts/build.py [options]`. The full text, with the size limits,
is [../BUILDING.md](../BUILDING.md).

| Option | Effect |
|---|---|
| (none) | A CD-ROM driver only: no audio, no DPMI host. |
| `--resident-audio` | The full driver: CD audio, virtual sound card, DPMI host. |
| `--audio-period-frames N` | Output period of 32, 64, 128 or 256 frames. Default 32. Larger costs less CPU and adds delay. |
| `--no-refill-hint` | Test build: ignore the display retrace hint for deferred CD refills. |
| `--virtual-ess` | Include the virtual ESS AudioDrive (virtual model 4). Left out by default: the Sound Blasters take its room in the segment. The harness's pinned build leaves it out. |
| `--verify-mix` | Test build: check every fast mixer path against the general loop. |
| `--profile-host`, `--profile-driver` | Test builds: cycle and event counters, written to `build/profile`. Need a Pentium. |
| `--no-flat-sink`, `--no-inject-register`, `--no-split-word-io` | Build without one of three fixes, for comparison with 0.9.3. |
| `--disk-irq-direct` | No effect: the disk IRQ handling is always built. Kept so that older build commands still work. |

The build stops when `UCDD.EXE` reaches 65536 bytes or `UCDDHOST.BIN`
65535.

<a id="builds"></a>
## Builds

The builds the harness runs. A commit id is stated here and nowhere else
on these pages.

| Name on the pages | What | Source | Build line |
|---|---|---|---|
| The control (C0) | No μCDD: the emulated Sound Blaster 16 and CD-ROM drive, OAKCDROM and MSCDEX | none | none |
| The pin (C2) | This fork's full driver | `count-position` at `546b389` | `--resident-audio --audio-period-frames 32 --no-refill-hint` |
| The CD-only build (C1) | This fork's driver with no audio and no DPMI host | the same commit | no options |
| a1 | The author's 0.9.5-a1, his source at 32 frames | `main` at `c5531c8` | `--resident-audio --audio-period-frames 32` |
| a2 | The author's 0.9.5-a2, his source at 32 frames | `main` at `245759c` | the same |
| a3 | The author's 0.9.5-a3, his source at 32 frames | `main` at `6c2f3e3` | the same |
| a4 | The author's 0.9.5-a4, his source at 32 frames | `main` at `3a72480` | the same |
| a4 at 128 | The author's 0.9.5-a4 as he builds it | `main` at `3a72480` | `--resident-audio` |
| The pin at 128 | This fork's full driver at the author's period, for comparison only | `count-position` at `546b389` | `--resident-audio --audio-period-frames 128 --no-refill-hint` |
| The base | The author's 0.9.3b, the release this fork started from; 32 frames is his own default there | `main` at `90ad361` | the same |

### The output period

The driver sends its finished sound to the card in blocks of a fixed length,
the output period. This harness builds every driver at **32 frames**
([D-19](DECISIONS.md)). The author's own standard build does not:

- His build line is `python scripts/build.py --resident-audio`
  ([../BUILDING.md](../BUILDING.md)). The script's default was 32 frames up to
  0.9.4 and is **128** from 0.9.4-a2 on (his commit `63d0fd7`, 19 October 2026).
- His release notes for 0.9.4-a2: "Use a 128-frame audio output period instead of 32 frames". "Sound no longer crackles or stops while a mouse driver holds the mouse
  interrupt for several milliseconds. The resident driver uses about 1.5 KB
  more conventional memory."

So a1, a2, a3 and a4 in the table above, and 0.9.4-a3 and -a4 where a page
names them, are **his source at the harness's period**: a like-for-like
comparison with the pin, not the driver he ships. Every result these pages
give for one of those releases is of that kind unless the line says "at 128".
Since 30 December 2026 a statement about a release of his rests on his own
build line. 0.9.3b to 0.9.4 were 32 as he built them, so what is said of those
stands.

#### What was run at 128

On 30 December 2026, in the emulator, 0.9.5-a4 was run as he builds it, on the
cases below, and on 31 December on two games with the driver stepping aside
([Doom and Blake Stone: Planet Strike](FEATURES.md#the-machine), two runs each). Nothing else of his has been run at 128: not the sweep, not
0.9.5-a1 to a3, not 0.9.4-a3 and -a4. On the real PC it was run on
2 January 2027: five small cases, a tone test by ear and two games
([HARDWARE.md](HARDWARE.md#the-third-kit-2-january-2027)).

| What | Runs | a4 at 32 | a4 at 128 |
|---|---|---|---|
| Ishar, keys pressed through its opening | 4 at 128, 8 at 32 | None of the 7 whose end is known reaches the menu | 4 of 4 reach it |
| 18 small cases | 3 each | 10 fail, 8 pass | The same 10 and the same 8 |
| Time lost feeding the card at 8 kHz for two seconds, no CD track | 3 | 53 ms | 127 ms |
| The same with a CD track | 3 | 100 to 101 ms | 191 to 192 ms |
| Time lost with the timer stopped, protected mode | 3 | 54 to 56 ms | 88 to 89 ms |
| 70 games, one of each family that fails on 0.9.5-a2 and those of the PC's two kits | 1 each, and on 31 December two more at each period for the ten that moved | | 56 the same; the other 14 are below |

What became of the ten that moved, on three takes at each period:

| Game | At 32 | At 128 |
|---|---|---|
| Alien Trilogy | First sound 10.3 s after the control's, limit 9.9: too late in 3 of 3 | 5.8 to 5.9 s: in time in 3 of 3 |
| Command and Conquer | 3 gaps where 2 are allowed, 3 of 3 | 2 gaps, 3 of 3 |
| Ultima II | Stops with a divide error, 3 of 3 | Goes on as the control does to its own "WRONG DISK" and stands there, silent, 3 of 3 |
| Jurassic Park | Fails 3 of 3, on counted steps alone | Passes 2 of 3; the third fails on steps alone |
| Ambush at Sorinor | Fails 3 of 3, on steps alone | Passes 2 of 3; the third fails on steps alone |
| X-COM: UFO Defense | Fails 2 of 3, on steps alone | Passes 2 of 3; the third fails on steps alone |
| Lollypop | The sound is not the control's: match 0.86 to 0.87 in 3 of 3 | Match 0.95 to 0.96, inside; one take of the three fails on speed, 3 percent slow, and the one whose level was read is 1.5 dB low |
| Primal Rage | Match 0.86 to 0.89: fails 3 of 3 | 0.85 to 0.94: fails 3 of 3 |
| Star Wars: Dark Forces | 3 percent slow: fails 3 of 3 | 3 to 4 percent slow: fails 3 of 3 |
| Sword of Aragon | Speed right in two, 4 percent fast in one | Right in one, 7 percent slow in one, 7 percent fast in one |

So the period settles the first three, mends Lollypop's match, and makes no
difference to Primal Rage and Dark Forces. Sword of Aragon's speed varies from
take to take at both. For the three on counted steps nothing is settled: the count is raised by a
wave of another shape too, and [the second count](METHOD.md#what-a-pass-does-not-say) tried on
them finds Jurassic Park and Ambush at Sorinor inside its allowance in every take at both periods, and X-COM over
it in one take of three at 32 and in two of three at 128.

Three games had no take on a4 at 32 and have had one since. Mega Man X answers the
same at both (10 gaps where 2 are allowed). Quest for Glory III fails at 32 on
steps alone and passes at 128. Chasm passes at 32, its first sound 6.0 s after the
control's, and is too late at 128: 15.4 s, limit 9.9. That time is where the
recording first sounds unbroken for 0.35 s. Its opening is a run of short bursts,
and the same rule read on the 22 kHz copy that another check uses finds such a
stretch 7 s sooner: 8.2 s late, which is inside. The verdict rests on the first of
the two, because its limit was measured that way, and it hangs on one short quiet. Baron Baldric waits
for a key on every build and says nothing.

- **First sounds come a little sooner at 128.** In the 24 games that start a second
  or more late at 32, the delay is 13 percent shorter in the middle.

By families, on the first take of each and as the sorting stood that day: 56 families of candidates fail on 0.9.5-a2. Every game taken still
fails at 128 in 48 of them (106 of their 129 games). One more, Lollypop, fails by
its level only. One is split (12 games: Lemmings 2 fails, two others pass). Five
pass (9 games), of which two passed on 0.9.5-a4 at 32 as well, and one cannot be
judged.

**The pin at 128**, once on nine of the ten games that moved and on Screamer 2: Alien Trilogy
and Ultima II come out better there too, Lollypop fails by the same other measure,
Sword of Aragon reads 7 percent fast, and the other six answer as at 32. Ambush at
Sorinor was not taken.

One take a game says little by itself: of the ten games with three takes at
each period, five both passed and failed at one of the periods or at both
(Lollypop's first take, which differs by its level only, counted as a pass of the sound).

#### And at 64

On 31 December 2026, in the emulator, four of the small cases and Ishar were run
with both lines built at a 64-frame period. Milliseconds lost in each case: how far
the PC's own clock fell behind the processor's count.

| Case | The pin at 32 | at 64 | at 128 | 0.9.5-a4 at 32 | at 64 | at 128 |
|---|---|---|---|---|---|---|
| Direct output at 8 kHz | 16 to 17 | 92 to 93 | 132 | 53 | 102 | 127 |
| The same with a CD track | 58 to 59 | 152 to 153 | 191 | 100 to 101 | 191 to 192 | 191 to 192 |
| The timer stopped, protected mode | 64 | 65 to 67 | 65 to 68 | 54 to 56 | 75 to 77 | 88 to 89 |
| The timer stopped, real mode | fails at all three: a silence of 0.3 s about 1.7 s after the stop | | | 2 to 4 | 6 to 7 | 27 to 28 |

No verdict differs between the three periods. The pin's first case at 32 also has 20 older
passes on record, by a looser check than today's; the 20 runs since all fail.

| Ishar, keys pressed through its opening | At 32 | At 64 | At 128 |
|---|---|---|---|
| 0.9.5-a4 reaches the language menu | None of the 7 whose end is known | 8 of 8 | 4 of 4 |
| The pin reaches it | 8 of 8 | 4 of 4 | 4 of 4 |

That is the emulator as it always was. On the real PC 0.9.5-a4 stopped with an error before the menu
at 32 frames and at 128, one run each, and so it does in the emulator once its memory is laid out as that PC's, at
both periods, in runs by hand ([E-17](EXPERIMENTS.md#e-17-why-does-ishar-crash-on-095-a4)).

No other game has been run at 64, and nothing on a real PC. Which period is best
is not decided.

Each build is made twice and must give the same files; the hashes of the
files a run used are in the run's record. Builds compare byte for byte
only when made with the same NASM.

The pin is 238 commits past 0.9.3b. The author's line is 53 commits past
it at 0.9.5-a4.

## Settings

`UCDDSET` writes `UCDD.CFG` beside the programs (38 bytes at the pin, file
version 4) and sets `BLASTER` for the virtual card at install, keeping
other `BLASTER` fields such as `P330`. If the file is missing or from an
older version, the menu opens at install.

| Setting | Values at the pin |
|---|---|
| Virtual Sound Blaster port | 220h, 240h, 260h, 280h |
| Virtual Sound Blaster IRQ | 5, 7 |
| Low DMA channel | 1, 3 |
| High DMA channel | 5, 6, 7 |
| Virtual WSS codec port | 530h, 604h, E80h, F40h |
| Virtual WSS codec IRQ | 7, 9, 10, 11 |
| Mixer levels (CD, game, master) | 0 to 100 |

The harness's standard is a virtual SB16 at `A220 I5 D1 H5`, the real PC's
own setting.

<a id="hotkeys"></a>
## Hotkeys

Defaults, from the README on `count-position`. The keys still reach the
game.

| Action | Keys |
|---|---|
| Select disc 1 to 10 | Ctrl+Alt+1 to Ctrl+Alt+0 (or F1 to F10) |
| Next, previous disc | Ctrl+Alt+PgDn, Ctrl+Alt+PgUp |
| Eject | Ctrl+Alt+E |
| CD audio volume up, down | Ctrl+Alt+Keypad +, Ctrl+Alt+Keypad - |

## Images

From the README on `count-position`.

| Format | Accepted |
|---|---|
| `.ISO` | 2048-byte data sectors. |
| `.CUE` with `.BIN` | One BINARY file, tracks in order, INDEX 01 on each track. INDEX 00 and PREGAP accepted. Data track MODE1/2048, MODE1/2352, or MODE2/2352 with Form 1 sectors. |
| `.BIN` alone | MODE1/2352 data, no audio. |
| `.MDM` | A list of up to ten images, one path a line. |

Names are DOS 8.3, on a local hard disk, under 2 GiB. `FLAGS PRE` applies
CD de-emphasis; `DCP`, `4CH` and `SCMS` are accepted. Not supported: other
MODE2 forms, compressed audio, a CUE sheet with more than one file.

<a id="bins"></a>
## Bins: the verdict a game gets on each build

One bin per game per build, the first that applies.
[METHOD.md](METHOD.md) has the order and the reasons.

| Bin | Meaning |
|---|---|
| `PASS` | The build behaves as the control does, by every measure that could be read. For a game with CD-audio tracks: its sound was also compared with the control's, piece by piece, and is the same. [SWEEP.md](SWEEP.md#what-was-read-of-the-passes) says what was read of the passes. |
| `RUNS_WITH_SOUND` | A game with CD-audio tracks that runs with sound at the control's level and time, but whose sound could not be read: not compared, or no control pair to read it against. Neither a pass nor a fault. |
| `NO_AUDIO_IN_WINDOW` | Silent on the control for the 90 seconds, and in the same state under the build. Cannot be judged without pressing a key. |
| `NO_CONTROL` | The control itself does not run. Nothing is said about the driver. |
| `GAME_FAULT` | The control and the build stop the same way with the same message. |
| `EXPECTED_VCPI` | The program supports only VCPI, shown by its own message, the author's page or its extender's documentation, and it runs with `-vcpi`. The driver's documented limit. |
| `EXPECTED_IMAGE` | The disc image is of a kind the driver says it does not support. |
| `CANDIDATE_UCDD_HOST` | Runs on the control; stops, hangs or crashes under the build. A protected-mode game. |
| `CANDIDATE_UCDD_CDROM` | A disc game that also fails on the CD-only build. |
| `CANDIDATE_UCDD_AUDIO` | Runs; the disc's music is missing or differs from the control's. |
| `CANDIDATE_UCDD_SFX` | Runs; the game's own sound is missing or differs. |
| `CANDIDATE_UCDD_LEVEL` | Runs; the sound is the same sound at a different level than expected. |
| `CANDIDATE_UCDD_HOSTLOAD` | Runs; its first sound comes later than the allowance for its DOS extender. |
| `FLAKY_...` | The same, seen on fewer than two takes of three. Kept with its counts. |
| `HARNESS_ERROR` | The take failed on the bench's side. Never final: it is taken again. |
| `UNCLASSIFIED` | Not enough evidence, with a written blocker. |

## Labels: which line moved

For a fault only one of the two drivers has. Set by running the base
(0.9.3b) on the same game.

| Label | Meaning |
|---|---|
| `LACKS-FIX` | Only the pin fails, and the base fails the same way: the author fixed it after 0.9.3b. |
| `FORK-REGRESSION` | Only the pin fails, and the base passes: the fork introduced it. |
| `UPSTREAM-REGRESSION` | Only the author's build fails, and the base passes: his line changed after 0.9.3b. |
| `FORK-FIX` | Only the author's build fails, and the base fails the same way: a change of the fork's made the pin pass. |
| `UNKNOWN` | The base reads as neither, or has not been run. |

## Glossary

| Term | Meaning |
|---|---|
| The bench | The emulated PC and its tools, on a private machine. [BENCH.md](BENCH.md). |
| Take | One recorded run of one game on one build: 90 seconds from launch, a screenshot every two seconds, the sound captured. |
| Plan | A saved list of takes, run as one. Its id (eight hex digits) is quoted in the rows. |
| Ledger | The append-only record of every take, with the hashes of what it used and produced. |
| Row | One entry in the register, [ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md): a claim with its evidence. |
| Candidate | A fault found by the harness or on the real PC, not yet fixed. Numbered `CAND-n`. [HARDWARE.md](HARDWARE.md) says which the real PC has shown. |
| Cell | The games that share a sound engine and a DOS extender. |
| Family | Candidates that share builds, bin and symptom, across cells. |
| Grade | How well a row is supported: one take, or three that agree. |
| Wave | The reading of whether a build's sound is the control's sound: same, differs, or not read. A difference counts only where the game's own control, taken twice, repeats itself. |
| DOS extender | The layer a protected-mode DOS game runs on (DOS/4GW, PMODE/W, Phar Lap and others). |
| VCPI, DPMI | Two interfaces a DOS extender can use to reach protected mode. The driver hides the first and serves the second itself. |
| CD audio (Red Book) | The disc's own audio tracks, as a CD player plays them. |
