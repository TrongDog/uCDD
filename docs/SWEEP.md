# The sweep: 838 games on three builds

Written by Claude from the sweep's records and tables on the bench and the
rows in [ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md).
As of 11 November 2026. The sweep is finished, and so is the first table
that gives every game one bin per build (10 November; the bins are named
in [REFERENCE.md](REFERENCE.md#bins)). What follows is what the sweep
measured; each game's verdict is its bin. Everything here is
emulator-grade. What is later carries its own date.

## What it is

Every game in an 838-game DOS library is copied to the emulated machine,
launched by its own launcher, and left alone for 90 seconds. Nothing is
pressed. The screen is photographed every two seconds and the sound card's
output is recorded from the launch beep to the end. The same game is run
this way on three builds:

- **the control**: the emulator's own Sound Blaster 16 and CD-ROM drive,
  no μCDD;
- **the pin**: the fork's driver at the pinned commit, the full build
  with audio and the DPMI host;
- **a2**: the author's 0.9.5-a2, his source unchanged, built with
  `python scripts/build.py --resident-audio --audio-period-frames 32`.

> **Which build of the author's.** Everything this page says of a2, a3 and a4 was measured on his source, unchanged, built at this
> harness's **32-frame** output period. His standard build has used 128 frames since
> 0.9.4-a2 (his release notes: "Use a 128-frame audio output period instead of 32 frames").
> So these are not results of the driver he ships. Of his releases since then only 0.9.5-a4
> has been run at 128, on 30 and 31 December 2026 and on the real PC on 2 January 2027: [what was run and what came of it](REFERENCE.md#what-was-run-at-128).

> **Every game was run with the driver held on.** Both lines can step aside: with the setting "always on" off,
> a physical card that can be the virtual one, and no mounted disc with CD audio, the driver stops its
> output, lets go of the card's ports and leaves the game to the card. The sweep held "always on" on, so that
> the driver was under test in every game. By reading, not by a run, 153 of the 217 candidates on the pin and 77
> of the 131 on a2 sit in games where it would have stepped aside. That mends none of them: they are there
> for anyone who turns the setting on or plays with a music disc mounted. A set-up made fresh, by reading
> the source: the pin steps aside, the author's releases stay in ("always on" is on until it is changed), and
> fast DMA is off in both. Four games have been run with "always on" off, two on each line (0.9.5-a4 at 128 frames)
> ([the driver steps aside](FEATURES.md#the-machine)).

A fourth, the fork's **CD-only** build (no audio, no DPMI host), is run
on a game that does not pass, to separate the CD-ROM data path from the
rest.

The library: 838 games, 368 of them on a disc image (196 plain ISO, 145
CUE with one BIN, 26 multi-disc lists, 1 unread), 152 with CD-audio
tracks. Four games were left out, because they cannot start on this DOS at
all. `HEROMM`, `MM2` and `WCACAD` are started through LOADFIX, a DOS program
that the PC's DOS does not carry. `THEXDER` stops at DOS's own message
"Packed file is corrupt", without the driver as with the pinned build. The sweep ran from 2 to 7 November in seventeen batches, one
recording at a time, and was closed on 9 November after its candidates'
re-runs were judged.

## How a game is judged

A build is never judged on its own. Each recording under the driver is
compared with the same game's recording on the control.

- **State.** From the screens: running, exited to DOS, crashed (an
  exception or DOS's "Abort, Retry, Fail?" on the screen), rebooted, or
  still and silent to the end of the run. A still, silent screen is
  usually a game waiting for a key; it counts against a build only when
  the control does something else.
- **Sound or silence, and when it starts.** Whether the recording holds
  sound in the window, and the moment its first sound comes.
- **Level.** The driver's recording against the control's: on the pieces
  the two share where they were matched, otherwise over the window. The
  expected difference depends on what the sound is: the disc's music is
  6.0 dB down under the driver on both builds (CAND-27), so that is allowed
  for; game samples are expected level with the control.
- **Time.** How much later the first sound comes than on the control. For a
  game without a disc the allowance is set per DOS extender, because the
  driver's DPMI host costs a protected-mode game time at start-up that a
  real-mode game never pays; for a disc game, by whether the disc holds CD
  music or data alone.
- **The signal.** Every measure reads the recording with its DC level
  removed. The emulator's card holds its last output value when a game
  stops playing, which a level meter reads as loud sound; one early
  finding ("30 dB quieter") was that artefact and was withdrawn.
- **Matched sound: the shape of the sound.** For 173 games (346 pairs)
  the driver's recording was cut into pieces and each piece looked for in
  the control's, to find the same sound for the baselines and the level.
  Since 10 November it is also a verdict for a game with CD-audio tracks:
  such a game passes only where its matched sound reads the same as the
  control's ([REFERENCE.md](REFERENCE.md#bins)). 109 more pairs were
  matched that day from the stored recordings, and every game whose
  difference had no control pair to be read against was given a second
  control take (31 games), since a difference only counts where the game's
  own control repeats itself. The other pairs whose recordings hold sound
  were matched in December; a game without CD audio had passed without
  them. [What was read of the passes](#what-was-read-of-the-passes) says
  what came of it.

A recording in which the recorder itself ran dry for more than a small
share of the window is thrown out and the game taken again: the
recorder's own log says when it happened, and that silence is the host's,
not the game's. A candidate is confirmed by two more takes and stands only
if two of the three agree.

## What the three builds showed

These are the sweep's families, each defined by a rule and listed in a
table on the bench; a game can be in more than one. The counts are games.

| Family | Games | What it means |
|---|---|---|
| Pin only | 107 | The pin differs from the control where a2 does not: by level in 98 rows, by sound or state in the rest. Faults in the fork's older line, each either a fix the author has made since or something the fork introduced. |
| Game sound 6 dB low on the pin | 67 | CAND-32, most of the pin-only level rows (67 games by the rule in force, the sweep's results/sweep/cand32_ac.csv; the row's first count, 54, was under the rule before 8 November). Seen across the sound engines that play samples (in 5 of 5 DMX games read, 16 of 26 Miles, 15 of 26 HMI SOS); FM, PC-speaker and MIDI music does not pass through that path and reads unchanged. |
| a2 only | 11 | a2 differs from the control where the pin does not. |
| a2 past the control | 6 | a2 runs or plays where neither the control nor the pin does. |
| Control fails | 89 | The control itself exits (66), crashes (16), sits silent where a driver build plays (6) or reboots (2). With no control there is no verdict; these are listed, not judged. |
| Late first sound | 19 pairs of 503 | A game and build whose first sound is later than its extender's allowance, with the sound still inside the window. |

**The cost of the DPMI host at start-up.** Among games that carry no CD
audio, a real-mode game's first sound comes 0.2 to 0.3 s later under
either build than on the control (the medians of 23 and 22 pairs). A
DOS/4GW game's comes 2.3 s later on the pin and 1.6 s on a2 (29 and 27
pairs). Across every DOS/4GW pair in the sweep the pin is 0.86 s slower
than a2 (medians of 2.65 s over 139 pairs and 1.79 s over 146). That gap
between the two builds is named and not yet explained.

**The CD-only build** was run on 52 candidate games, three takes each.
Twenty-nine behave there as on the control, which clears the CD-ROM data
path for them and leaves the audio side or the DPMI host. Four differ
there too (AMOK, FX Fighter, Gabriel Knight 2, SEAL Team), which points at
the data path or at something the two builds share. Eighteen are level
rows, on which a build that never touches the sound card has no verdict,
and one could not be read (no sound to align on).

**The second emulator** (DOSBox-X) is the referee for a control that
fails where a driver build passes: if the control fails there too, the
failure is the game's or the boot's; if not, it is a dispute between the
emulators and goes on the emulator list. Twelve games were put to it, and
none is a dispute. By what the takes show (read again on 23 December 2026):

| What the control does on the second emulator | Games |
|---|---|
| Fails there too with the same event shown: the same message of the game's own, or the same picture | 4 |
| Fails there too, differently: a crash on the first, silence without a crash on the second | 3 |
| Not judged: the memory manager finds no EMS page frame there and the game says so (1), the referee's own run did not stand (3), or it ends alike on both with nothing to show it the same event (1) | 5 |

**Confirmation.** A candidate from the first take was taken twice more
and stands only where the takes agree. Counted per game and measure, 62
of the 67 differences put to three takes held on the pin, and 22 of 32 on
a2. The ones that did not hold are kept with their counts, not dropped.

## What was read of the passes

As of 2 January 2027. A game passes when no measure that was read
differs. Not every measure could be read for every pass, so a pass says
only as much as this:

| Of the games that pass | The pinned build | 0.9.5-a2 at 32 frames |
|---|---|---|
| All | 205 | 289 |
| **State and sound**, with level and time both read | 39 | 114 |
| with level or time read | 25 | 35 |
| with neither read | 141 | 140 |
| **The shape of the sound**: the same as the control's | 129 | 181 |
| differs on one take, not taken again | 72 | 103 |
| not read | 4 | 5 |
| **Every measure** read, and none differs | 24 | 76 |
| **State and sound alone**, nothing else read | 4 | 3 |

"The shape of the sound" is the comparison piece by piece described
above. It has been made for every pass on these two builds whose recordings
hold sound. Where the sound differed, or a count was over what is allowed
without knowing the control's own, the control was taken a second time and
the pass read against it. "Not read" are eight passes whose control does not
repeat itself, and one with no sound in the window.

**"Differs on one take"** are passes over the limit on one recording: 72 on
the pinned build and 103 on 0.9.5-a2, 122 games in all. Every one is
over it by its count of gaps, steps back or jumps; in each the pieces, the
length and the speed agree with the control's. They were counted and not
taken again, and they keep their pass. Seventeen others like them were taken
again on 26 December, and none kept it
([below](#seventeen-passes-taken-again-and-the-cd-only-build)). Of the
passes, by sound engine:

| Sound engine | The pinned build | 0.9.5-a2 at 32 frames |
|---|---|---|
| The game's own code | 27 of 61 | 35 of 76 |
| None named | 15 of 47 | 20 of 49 |
| Sierra's SCI | 10 of 23 | 16 of 33 |
| Miles | 3 of 16 | 7 of 37 |
| Creative's drivers | 6 of 10 | 5 of 11 |
| Other engines | 5 of 16 | 6 of 19 |
| HMI SOS | 0 of 9 | 8 of 31 |
| Not known | 4 of 13 | 2 of 13 |
| DigPak and MidPak | 2 of 8 | 3 of 11 |
| DMX | 0 of 0 | 1 of 3 |
| Apogee's | 0 of 2 | 0 of 5 |
| LucasArts' | 0 of 0 | 0 of 1 |

0.9.5-a3 is left out: 292 games pass there, most of them by 0.9.5-a2's
reading, and they were not compared for this.

### What "the same" says, and what it does not

"The same" says that the pieces of the build's sound are found in the
control's, that the build plays about as much sound, at the same speed, and
that no large number of gaps, steps back or jumps was counted.

The comparison was tried on two games with faults put into the recording:

| Fault put in | `HIST1914`, with its own control pair | `CREATURE`, without one |
|---|---|---|
| Six gaps | Caught, just: 3 counted, 2 allowed | Missed |
| Played slower | Caught | Caught |
| Another game's sound | Caught, by the amount of sound alone | Caught, by the amount of sound alone |

So "the same" does not exclude a short repeat, nor a gap where the game
is quiet. And another sound that fills the window as fully would read "the
same": the pieces are short (40 ms), and 97 in 100 of the other game's were
found in the control's.

## How much later a game starts to sound

As of 25 December 2026, in seconds after the control's first sound,
whether or not a limit allows it: 340 games on the pinned build, 337 on
0.9.5-a2 and 43 on 0.9.5-a3, one take each. The sound of each opens as its
control's does, but for 30 and 7 games on the first two builds, whose first
sounds were timed without being compared. Another 49, 64 and 25 do not open
alike, or could not be shown to, and are left out. Where the sounds were
compared, silence that the recorder itself put in is taken off; the
register's rows give the seconds as recorded, which for Screamer 2 and
Screamer Rally is 3 to 5 s less. The catalogue lists `CHASMTHE` under real
mode; the program its starter runs holds Borland's extender.

| DOS extender | Build | Games | Middle | Nine in ten within | Latest |
|---|---|---|---|---|---|
| Real mode, no extender | pinned | 179 | 0.1 s | 1.5 s | 61.8 s, `CHASMTHE` |
| Real mode, no extender | 0.9.5-a2 | 178 | 0.2 s | 1.0 s | 9.2 s, `CHASMTHE` |
| Real mode, no extender | 0.9.5-a3 | 10 | 0.7 s | 3.8 s | 3.8 s, `BLOOD` |
| DOS/4GW | pinned | 115 | 2.9 s | 13.2 s | 65.9 s, `MEGAMANX` |
| DOS/4GW | 0.9.5-a2 | 115 | 1.9 s | 8.0 s | 23.6 s, `COMCONRA` |
| DOS/4GW | 0.9.5-a3 | 24 | 3.5 s | 12.8 s | 23.6 s, `COMCONRA` |
| Not known | pinned | 37 | 0.1 s | 0.9 s | 2.7 s, `FUTUREDI` |
| Not known | 0.9.5-a2 | 34 | 0.2 s | 0.3 s | 1.8 s, `GOB2` |
| Not known | 0.9.5-a3 | 5 | 0.3 s | - | 1.9 s, `GOB2` |
| Borland's | pinned | 1 | 1.2 s | - | 1.2 s, `JAZZJACK` |
| Borland's | 0.9.5-a2 | 5 | 3.8 s | - | 9.1 s, `FRONTIER` |
| Borland's | 0.9.5-a3 | 2 | 2.4 s | - | 4.0 s, `SSF2T` |
| DOS/32A | pinned | 3 | 0.6 s | - | 9.2 s, `ESDAGGER` |
| DOS/32A | 0.9.5-a2 | 3 | 0.8 s | - | 5.8 s, `ESDAGGER` |
| PMODE/W | pinned | 3 | 0.8 s | - | 1.1 s, `STARGUNN` |
| PMODE/W | 0.9.5-a2 | 1 | 1.4 s | - | 1.4 s, `STARGUNN` |
| PMODE/W | 0.9.5-a3 | 1 | 1.4 s | - | 1.4 s, `STARGUNN` |
| Origin's own | pinned | 1 | 12.8 s | - | 12.8 s, `WC4POF` |
| Origin's own | 0.9.5-a2 | 1 | 15.1 s | - | 15.1 s, `WC4POF` |
| Origin's own | 0.9.5-a3 | 1 | 14.9 s | - | 14.9 s, `WC4POF` |

Five seconds or more, in seconds. A star marks the ones the sorting files as
a late start, a plus the ones it files under another fault that differs
first and that are late as well. `FADETOBL`, late on the pinned build and
filed by its level, and `RAVAGER` and `CAPTLSM`, below, are not all here:
their sound does not open as the control's does, or stays under five
seconds.

- **The pinned build, 37 games:** `MEGAMANX` 65.9*, `CHASMTHE` 61.8*, `SCRMRAL` 32.1, `FIROKLAW` 24.4*, `SCREAMR2` 23.3*, `CARMAGED` 21.7*, `TERMVEL` 18.6+, `PRIV2SE` 16.4+, `ALIENTRI` 16.2*, `PRIMALRA` 15.9+, `ADVTIN` 15.4*, `SYNDWARS` 14.6*, `SCREAMER` 14.0*, `SWIV3D` 13.2*, `WC4POF` 12.8+, `REDRAM` 11.9*, `SPIROU` 11.4*, `THESMURF` 11.2*, `EXTREMEA` 10.9+, `FRANKOTH` 10.7, `TINTININ` 10.2, `WALTDISN` 10.0, `ESDAGGER` 9.2, `COMCONRA` 9.0, `RARKANI3` 8.9, `LSL7DOS` 8.8, `WACKYWHE` 8.7, `LEGENDS` 7.7, `BUBBBRI` 7.2, `LUCKYLUK` 6.8, `MASSDEST` 6.7, `DARKLIGH` 6.3, `PIZZATYC` 5.6, `NOVASTOR` 5.4, `BCRACERS` 5.3, `HEXENBEY` 5.1, `SHADOWWA` 5.1.
- **0.9.5-a2, 23 games:** `COMCONRA` 23.6*, `SCREAMR2` 19.2*, `CAPTLSM` 18.9*, `PIZZATYC` 17.6*, `WC4POF` 15.1*, `SHADOWWA` 12.8*, `BUBBBRI` 12.5*, `RARKANI3` 12.1*, `SCREAMER` 12.0*, `ALIENTRI` 10.2*, `ADVTIN` 9.5, `CHASMTHE` 9.2, `FRONTIER` 9.1, `BCRACERS` 8.6, `XCOMUF` 8.0, `LEGENDS` 7.7, `TYRIAN` 7.0, `LSL7DOS` 6.6, `WACKYWHE` 6.1, `AMOK` 6.1, `ESDAGGER` 5.8, `XCOMTE` 5.6, `PROJECTP` 5.5.
- **0.9.5-a3, 9 games:** `COMCONRA` 23.6+, `SCREAMR2` 18.8, `WC4POF` 14.9*, `SHADOWWA` 12.8*, `BUBBBRI` 12.5*, `RARKANI3` 12.0+, `ALIENTRI` 10.3+, `BCRACERS` 8.6, `XCOMUF` 8.0.

The builds were not all read on the same games, so the middle values do not
compare one build with another. 0.9.5-a3 above all was run on a chosen few.

## The rows that moved on 24 and 25 December 2026

Two things moved them. On 24 December the amount of sound came to be
counted from the first sound of each recording, where it had been counted
from the launch: a late start had read as missing sound. On 25 December the
passes above were read against second control takes, and each one that still
differed, of the 48 first found, was taken twice more.

| Moved | The pinned build | 0.9.5-a2 at 32 frames | 0.9.5-a3 at 32 frames |
|---|---|---|---|
| From a sound fault to a pass | `BCRACERS`, `RARKANI3` | `BCRACERS` | `BCRACERS`, `WC4POF` |
| From "runs with sound" to a pass | `XCAREXPE` | - | - |
| From a sound fault to a late start | `SCREAMR2` | `RARKANI3`, `SCREAMR2` | - |
| From a pass to a late start | - | `PIZZATYC` | - |
| From a pass to a sound fault (two or three takes of three) | `ADVTIN`, `BARONBAL`, `DUMAST1`, `FLY1984`, `GALACTIX`, `GREATESC`, `ISHAR1`, `KQ2`, `METLTECE`, `STARCON2`, `THESMURF`, `WIZBALL` | `ADVTIN`, `BARONBAL`, `DUKE3D`, `DUMAST1`, `FRONTIER`, `GALACTIX`, `GREATESC`, `HERETICS`, `MACH3`, `MAGCAND1`, `PACIN-T`, `SIMCITY2`, `SMRAILTD`, `STARCON2`, `TINCM1`, `TNFSSE`, `TRAFFICD`, `WIZBALL` | `BARONBAL`, `DUMAST1`, `FRONTIER`, `GALACTIX`, `GREATESC`, `HERETICS`, `MACH3`, `MAGCAND1`, `PACIN-T`, `SIMCITY2`, `SMRAILTD`, `STARCON2`, `TINCM1`, `TNFSSE`, `TRAFFICD`, `WIZBALL` |
| From a pass to flaky (one take of three) | `SIDALS` | `SQ1`, `SWORDOFA` | `SQ1`, `SWORDOFA` |

On 0.9.5-a3 the last two lines are 0.9.5-a2's readings carried over; those
games have no take of their own there. What a listener would hear of any of
these differences is not known.

## The rows that moved on 26 December 2026

A late start has an allowance, which depends on the DOS extender: a
protected-mode program starts later under the driver. Until 25 December some
games were held to the allowance of the program their launcher starts, or of
their disc's kind, instead of the extender of the program that runs the game.
Now one set of allowances serves every build, in seconds after the control's
first sound:

| Allowance | The pinned build | 0.9.5-a2 and 0.9.5-a3 at 32 frames |
|---|---|---|
| Disc with CD audio, protected mode | 10.55 | 9.91 |
| Disc with CD audio, real mode | 5.67 | 3.77 |
| Any other game, protected mode | 10.79 | 10.00 |
| Any other game, real mode | 3.40 | 3.20 |

| Moved | The pinned build | 0.9.5-a2 at 32 frames | 0.9.5-a3 at 32 frames |
|---|---|---|---|
| From a sound fault to a late start (the sound fault stands beside it) | `ADVTIN`, `THESMURF` | - | - |
| From a pass to a late start | `SPIROU` | `RAVAGER` | `WC4POF`, `RAVAGER` |
| From a pass to flaky (late on one take of two) | `CAPTLSM` | - | - |
| From flaky by level to a late start | - | `BUBBBRI` | - |
| From a late start to a pass (its sound, compared the same day, is the control's) | - | `CHASMTHE` | - |
| Filed by level as before, now late as well | `FADETOBL`, `PRIMALRA`, `PRIV2SE`, `TERMVEL`, `WC4POF` | - | - |

`SPIROU` and `RAVAGER` rest on one take each. `RAVAGER` on 0.9.5-a3 is
0.9.5-a2's reading carried over. The register's rows give each game's seconds.

### Seventeen passes taken again, and the CD-only build

Later that day 17 of the passes that differ on one take were taken twice
more. They were not drawn at random: for nearly every sound engine on each
build, the pass with the most steps left over its control's own once the steps
that fall on repeating music are taken off, or the game that the hardware kit
asks about (`LETHALWE`, `PQ3`, `AMBSORI` and `LEMM2`). All 17 are over the limit again, 15
on three takes of three, `DOOM` and `LETHALWE` on two, and all are sound faults
now. Sixteen are over it by steps back and jumps, `LEATHERG` by gaps too, and
`TREASSAV` by gaps alone (5 on each take, where 2 are allowed). Of all the pairs
taken again since November, those first over the limit by steps alone or by
steps and gaps held every time, 32 of 32; those over it by gaps alone, 19 of
21. How many of the passes still counted on one take would hold is not known.

Each of the 16 games was also run twice under the CD-only build: the pinned
build's source without the virtual sound card and without the DPMI host, so the
game plays on the card itself. Steps back and jumps together, on each take:

| Game | Under the driver | Build | CD-only build | The control against itself |
|---|---|---|---|---|
| `EPIC` | 350, 314, 484 | pinned | 480, 494 | 48 |
| `EPIC` | 439, 477, 423 | 0.9.5-a2 | 480, 494 | 48 |
| `GHOSTBU2` | 173, 184, 176 | 0.9.5-a2 | 192, 177 | 24 |
| `IRONASSA` | 719, 165, 697 | 0.9.5-a2 | 801, 794 | 59 |
| `LEATHERG` | 75, 86, 105 | 0.9.5-a2 | 50, 69 | 0 |
| `LEMM2` | 111, 107, 114 | 0.9.5-a2 | 48, 103 | 0 |
| `LETHALWE` | 331, 18, 109 | pinned | 297, 288 | 0 |
| `PPERSIA2` | 264, 254, 288 | pinned | 84, 84 | 38 |
| `PQ3` | 297, 309, 301 | pinned | 267, 226 | 20 |
| `VINYLGOD` | 440, 354, 315 | 0.9.5-a2 | 344, 344 | 0 |
| `AMBSORI` | 168, 181, 57 | 0.9.5-a2 | 2, 5 | 2 |
| `DOOM` | 42, 31, 36 | 0.9.5-a2 | 20, 6 | 0 |
| `DRAGONLO` | 339, 374, 351 | pinned | 76, 53 | 66 |
| `MASTORI` | 424, 394, 393 | pinned | 90, 85 | 67 |
| `SQ6` | 194, 199, 186 | 0.9.5-a2 | 51, 42 | 16 |
| `THESMURF` | 235, 241, 236 | 0.9.5-a2 | 27, 16 | 17 |
| `TREASSAV` (gaps) | 59, 51, 64 | pinned | 26, 28 | 26 |

In nine games (`EPIC` to `VINYLGOD`) both CD-only takes are over the limit by
their steps; `PPERSIA2` only just, with a third of the pinned build's. In the
other seven both are within it; for `DOOM` that settles little, its first take
being close to those of 0.9.5-a2. Neither `LEATHERG`'s gaps nor `TREASSAV`'s are
there on the CD-only build.

What this shows is about the pinned build's source, since 0.9.5-a2 has no
CD-only build of its own. For `EPIC`, `LETHALWE`, `PQ3` and in part `PPERSIA2`,
which fail on the pinned build, the steps do not need the virtual sound card.
For `DRAGONLO`, `MASTORI` and `TREASSAV`, which fail there too, the fault is
gone without the card and the host, and which of the two makes it is not
separated. For the games that fail on 0.9.5-a2 alone it does not say where
that build's steps come from. `GHOSTBU2` and `LEMM2` pass on the full pinned
build, on one take each, and step on its CD-only form: taking the virtual
sound card out can bring steps too. What a listener would hear of any of it
is not known.

**Read again 31 December 2026.** By the count that also asks longer pieces, every CD-only take of
these 16 games is inside the allowance. So what is called steps above may be a wave of another shape and no
piece out of place. It is not shown: that count misses steps where the wave differs
([the thirty read again](#the-thirty-read-again)).

### The thirty read again

31 December 2026. Thirty results, 12 on the pinned build and 18 on 0.9.5-a2, count as
faults by steps alone. Their stored recordings were read again with
[the second count](METHOD.md#what-a-pass-does-not-say), which also asks pieces of 400 ms and allows
1 step back and 2 on more than the control's own takes show. **No result was moved by it, and it does not
settle them.**

| | The pinned build | 0.9.5-a2 at 32 frames |
|---|---|---|
| Inside the allowance in every take | 9 of 12 | 15 of 18 |
| of these, ten cuts or ten repeats put into one of its takes make the verdict fail | 6 | 6 |
| of these, ten of at least one kind still pass | 3 | 9 |
| Over it in at least one take | 3: `SPIREXC` (1 of 6), `TINCM2` (2 of 5), `PPERSIA2` (2 of 3) | 3: `TINCM2` (3 of 3), `HEXENBEY` (2 of 3), `SPIREXC` (1 of 3) |

In twelve of the thirty this speaks against ten true steps in the take that was tried; fewer could hide, since
the count finds only two or three of ten in the middle case. For twelve it says little. What is certain for all of them is what was known: the sound's wave
is not the control's.

In the takes over the allowance the counted steps mostly go to a fixed place and come home again. Seen in
every such take of `TINCM2` (0.26 to 0.30 s off on the pinned build, 0.4 to 0.7 on 0.9.5-a2) and
`HEXENBEY` (0.5 to 0.6 s). Both discs hold music tracks, so the music and the game's own sounds may
start at another time from each other than without the driver; that is a reading, not proven. In `SPIREXC` most
are the music's own repeat. In `HEXENBEY` the sound also falls 4.4 s behind in the first half minute and
stays there; that is in its row, and only one second of it, in one take, is a counted step.

The passes that differ by steps on one take ([above](#what-was-read-of-the-passes)) were read the same way: 68
on the pinned build and 92 on 0.9.5-a2, five of the 68 by their gaps as well (the other 4 and 11 of the table differ by
gaps alone). Over the allowance: `WULTIMA2` on the pinned build, `PPERSIA2` and `QG3E` on 0.9.5-a2. The other 157
are inside it, 125 with no counted step; nothing was planted in them, so that too shows little.

Of 1,908 stored pairs of recordings 1,636 were read; the other 272 show no short step. Four more passes on 0.9.5-a2,
one take each, are over the new allowance where the first count let them through: `TERMVEL`,
`LSL7DOS`, `MK` and `ODDWORLD`. None has a second control take, and none is moved.

## The rows that moved on 2 January 2027

Three games on 0.9.5-a2 had been taken twice more on 30 December, and the sorting did not read
those takes until now. No new take was made, and the rule for a verdict, two takes of three, is as it was. The sorting reads
these takes although the sweep's own take was a pass, which it does for no other plan. Nothing moved on the pinned build.

| Game | Before | Now, by three takes |
|---|---|---|
| `RAVAGER` | a late start, on one take | flaky: late in one take of three |
| `COMCON` | a pass, on one take | a sound fault: 3 gaps where 2 are allowed, in two takes of three |
| `MASTORI` | a pass, on one take, its level not read | a fault of level: 2.4 and 2.2 dB over the control in the two takes that read it |

0.9.5-a3 carries the three, as it carries every reading of a2's it has no take for. That these three were taken again
was no draw: they were the ones where 0.9.5-a4 and a2 seemed to differ. So they say nothing of how
many more passes on one take would move.

## Two groups that fail whole under a2

Read by DOS extender, two groups stand out:

- **Phar Lap, 7 games** (386 Spys, BioForge, Crusader: No Regret,
  Crusader: No Remorse, Transport Tycoon, Transport Tycoon Deluxe, Ultima
  VIII). None runs under either driver build. Under a2 all seven are back
  at the DOS prompt. Under the pin four stop at a memory manager exception
  06, two sit still and one exits. The control runs five of them with
  sound.
- **PMODE/W, 5 games** (Blaster!, Death Rally, Rayman, Rayman Forever,
  S.T.O.R.M.). All five are back at the DOS prompt under a2. Two of them
  run under the pin.

The author's README says that some extenders choose VCPI when it is
there, that the driver hides VCPI while it provides DPMI, and that a
program which supports only VCPI needs the driver installed with `-vcpi`,
at the cost of its sound bypassing the driver. On 7 November his wiki
added BioForge as such a game. Each game was taken again with `-vcpi` on
10 November, one take each: six of the Phar Lap games run with it under
a2 and under the pin, and four of the PMODE/W games under a2. That alone
does not make the stop the driver's stated limit; the program has to be
identified as supporting only VCPI. Two are: 386 Spys, whose own message
refuses to run in virtual 8086 mode under another program, and BioForge,
named by the author's wiki. The other ten are host candidates: eight
that run with `-vcpi` and say so on their rows, and Ultima VIII and
Blaster!, which still stop with it. For PMODE/W the author's README says
the extender takes the driver's DPMI host when VCPI is hidden, and
Rayman is on his compatibility list as working; all five stopping under
a2 is one candidate for the group on that build. On 22 December
2026 Stargunner was found to be a sixth PMODE/W game: it too is back at
the prompt under a2, and it runs with `-vcpi`.

## What the sweep cannot say

- Whether any of it is so on a real card. Emulator timing is not hardware
  timing; a real Pentium with a real Sound Blaster decides.
- What happens after the first 90 seconds, after a key is pressed, or when a
  game is left. This is a limit with a price that has been measured. The sweep
  is one run of each game, 90 seconds long, with no key pressed, and no game is
  ever left by its own menu. Two faults have been found since that only a key
  or an exit brings out: the DOS prompt that takes no key after Little Big
  Adventure and five other games are left (CAND-211), and Ishar's crash after a key in its opening
  (CAND-212). The sweep ran all seven games and showed neither fault. How
  many more games have such a fault is not known, and a pass here does not
  say that a game has none.
- Anything about a game whose control fails on this bench.
- In a game whose sound was matched, a short repeat, a gap in a quiet
  place, or another sound that fills the window as fully would not show
  ([what "the same" says](#what-the-same-says-and-what-it-does-not)); in one
  whose sound was not, no dropout, wrong pitch or wrong music would.
- Anything about treble. The comparison reads 150 Hz to 5 kHz. A game whose
  sound is too bright above that passes here: CAND-213, found by ear on
  30 December 2026, is one such fault.
- Why. The sweep finds that a build differs and by how much; the cause is
  a hypothesis in the fault's row until the driver is read or changed,
  and the driver is not being changed while the harness runs.
