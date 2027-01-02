# Hardware: what the real PC showed

Written by Claude. As of 2 January 2027. Three kits, each run once on one real
PC on three days, beside what the emulator had said. The rows behind it are in
[ISSUES.md on `notes`](https://github.com/TrongDog/uCDD/blob/notes/ISSUES.md).

## What was run, and what it is worth

A Pentium MMX 233 (430HX, 64 MB) with a Sound Blaster 16, model CT2291 (its
DSP says 4.13), MS-DOS 7.1 and JemmEx, on 28 and 29 December 2026. The
first hardware kit ran:

- **30 small test cases**, 12 without the driver and 18 with the pinned
  build ([REFERENCE.md](REFERENCE.md#builds) says which build that is);
- **10 games without the driver** and **17 with the pinned build**, listened
  to by one person.

A third round, meant for the author's 0.9.5-a2, ran without any driver and
without a disc, so 0.9.5-a2 has no hardware answer.

The second kit, on the evening of 29 December, ran the author's **0.9.5-a4**,
his source unchanged but **built at this harness's 32-frame output period**. His
standard build uses 128 since 0.9.4-a2 (his release notes: "Use a 128-frame audio output period instead of 32 frames"), and that build ran on
this PC with [the third kit](#the-third-kit-2-january-2027) ([the output period](REFERENCE.md#the-output-period)). It ran 18 of the small cases, 12 games, and Little
Big Adventure three times. Then the pinned build again, for that game and one
more. It checked before each round that the driver was loaded. Its answers are
under [The author's 0.9.5-a4](#the-authors-095-a4).

The third kit, on 2 January 2027, has [its own section](#the-third-kit-2-january-2027).

**The screen card changed between the kits.** With the first kit the PC held an S3 Trio64V+ and loaded
S3VBE20. Since the second it holds an STB Nitro 3D/GX (S3 ViRGE/GX, 4 MB, BIOS 1.3) and loads
SciTech UniVBE 6.70. The day is read from the PC's start-up files, which came back with each kit. The emulator has that
card. With its own BIOS and UniVBE the emulated PC gives 0.9.5-a4's part in low memory the size the real one printed, once its
upper memory is cut to the real one's 85,312 bytes and its low memory ends where the real one's does, at 634 KB.

One PC, one run each, but where a number is given. The small cases judge themselves by interrupts,
addresses and times; nothing recorded the sound. The games were judged by
eye and ear.

Three words are used for the answers, here and in the register:

| Word | What it means |
|---|---|
| **Confirmed** | The fault was seen with the driver in, and not without it wherever a run without it exists. |
| **Not seen** | It was played with the driver in, and the fault was not seen or heard. One run; it clears nothing. |
| **Not judged** | It fails without the driver too, no driver was in, or the answer could have come about without the fault. |

## Confirmed

| Row | What the PC did with the pinned build | The PC without the driver |
|---|---|---|
| [CAND-9](FINDINGS.md) | An 8-bit block that crosses a 64 KB page is refused: no interrupt, nothing played | An interrupt for every block |
| [CAND-14](FINDINGS.md) | 16-bit sound on an 8-bit DMA channel is refused: the mixer keeps its old channel, no interrupt in four formats | All four formats give their 15 interrupts |
| [CAND-17](FINDINGS.md#cand-17) | After a DMA master clear in mid-block the interrupt comes at once: 0.28 ms, where 91.2 ms was due | 92.3 ms, where 92.4 ms was due |
| [CAND-18](FINDINGS.md#cand-18) | Direct output at 8 kHz during a CD track: 23 ms lost between the start of its 2.0 s of sound and the CD's stop, about 1.1 percent if all of it fell in the sound. The emulator lost 58 ms and played 2.4 to 3.0 percent slow | Not run with a CD. Without one no time is lost, with the pinned build or with no driver; the emulator lost 17 ms there with the driver. [The third kit](#the-third-kit-2-january-2027) ran it three times with the chipset's fast DMA off and on |
| CAND-209, new | The special mask mode of the PC's interrupt controller is taken and dropped: an interrupt that should come through waits | It comes through |
| FAM-6, Transport Tycoon | Its title line, then DOS again; once with a memory message | Not run: its disc needs the driver |
| FAM-7, Mega Man X | The intro film is silent; the menu has sound | Not run |
| FAM-12, Quarantine | Stays on the first picture of its intro film | Not run: its disc needs the driver |
| FAM-14, Quest for Glory III | "Unable to initialize your audio hardware"; the music plays | Not run. *Hypothesis*: at this PC's speed the game's own wait may be too short for any card |

Transport Tycoon fails here as it does on the second emulator, not as it
does on the first, where it stands still.

## The author's 0.9.5-a4

This was a 32-frame build of it, not his standard one of 128 (above). What the PC
says of his standard build is under [The third kit](#the-third-kit-2-january-2027).

**All 18 small cases answered the same on the PC as on the emulator** with
this build, by the programs' own checks. For four of them (the block across a
page, special mask mode run twice, the seven sample rates) the
emulator's side is one trial run of the kit with its recompiler on: a
comparison, not a ledger result. Four others pass their own check and still
fail in the ledger, by the sound the emulator records and the PC does not:
direct output at 8 kHz plays low, and the 4-bit ADPCM tone plays at the
manual's rate instead of the card's. Beside the pinned build:

| Case | 0.9.5-a4 at 32 frames, on the PC | Pinned build on the PC |
|---|---|---|
| Odd 16-bit stereo blocks, with and without CD music (CAND-13) | **fail**: unsigned blocks are refused | pass |
| A block across a 64 KB page (CAND-9) | pass | **fail** |
| 16-bit sound on the 8-bit channel (CAND-14) | pass | **fail** |
| Special mask mode, run twice (CAND-209) | **fail** | **fail** |
| DMA master clear in mid-block (CAND-17) | **fail**: 0.71 ms, where 92.2 ms was due | **fail** |
| The other eleven | pass | pass |

**Special mask mode.** These pages used to say, by reading, that his build
passes that command on to the controller and so may hold the fix. It does pass
it on, and the case fails all the same. What would mend it is not known.

**Time lost at 8 kHz (CAND-18).** The cases pass their own check; the
processor's clock against the PC's timer shows what they lose. Milliseconds
over the whole case, of which about 2 seconds are sound:

| Case | No driver, the PC | Pinned build, the PC | 0.9.5-a4 at 32 frames, the PC | the same, the emulator |
|---|---|---|---|---|
| Direct output | none | none | 49.8 | 53.0 to 53.4 |
| The same with CD music | not run | 23.5 | 105.2 | 100.0 to 101.3 |
| The timer alone at 8 kHz, CD music, no direct output | not run | 0.1 | 6.4 | 2.9 to 3.1 |
| The same from protected mode | not run | 73.3 | 174.0 | 55.2 to 56.1 |

One run each on the PC, three on the emulator. The cases with CD music were
never run on the PC without a driver, so how much of the last row is the
memory manager's and the DOS extender's own cost is not known.

At the author's own 128 frames, in the emulator only, 0.9.5-a4 loses 127, 191, 27 and
88 ms on these four, and the pinned build 132, 191, under 1 and 65 to 68 when built
at 128 too. The PC's own figures at 128 are [below](#the-third-kit-2-january-2027).

**The games.** What the harness had found on the author's builds, asked of the
PC:

| Game | On the emulator | On the PC | |
|---|---|---|---|
| Transport Tycoon (CAND-35) | Gives up with an error | The same | **confirmed**; not run without the driver, its disc needs it |
| Death Rally (CAND-33) | Gives up | "Stack Overflow!", then DOS | **confirmed**; it plays without the driver |
| Wing Commander: Armada (FAM-37) | Gives up at its memory check | The same | **confirmed**; it plays without the driver |
| Star Command (CAND-72), X-Men (CAND-70) | The sound drops out | No drop heard | not seen |
| Jurassic Park (FAM-16) | Scraps of sound repeat | A figure of the intro's percussion repeats; it was taken for the music's own. No run without the driver to compare | not seen |
| X-COM (CAND-161) | Scraps of sound repeat | None heard | not seen |
| Ambush at Sorinor (CAND-202) | Small jumps in the music | None heard | not seen |
| Pac-in-Time (CAND-179) | About a sixth slow | Not slow by ear | not seen |
| XCar (CAND-100) | Silent for 40 s after its opening film; 20 s without the driver | About 9 s | not seen |
| Contraption Zack (CAND-120) | First sound after 22 s; 2 s without the driver. The row's own fault, a level 1.3 dB low, is not one an ear can judge | Under 1 s | the late start not seen; the level has no answer |
| Ishar (CAND-59) | Silent, sound card and PC speaker both | Some sound from the PC speaker, then a crash; whether the card sounded is not known | not seen as far as it got; the crash is new |

### Ishar's crash

In its opening pictures, after a key, the memory manager stopped the PC with an
exception. This is now CAND-212. The harness then drove the game with
the same keys, on the emulator (the 0.9.5 releases built at 32 frames):

| Build | What happened |
|---|---|
| No driver | On to its language menu, 3 of 3 |
| The pinned build | the same, 4 of 4 |
| The author's 0.9.3b, the fork's base | the same, 4 of 4 |
| 0.9.5-a1 | crashed, 2 of 3; the third was still at its title at the last picture |
| 0.9.5-a2 | crashed, 3 of 3 |
| 0.9.5-a3 | crashed, 2 of 3; the third stood still at its title |
| 0.9.5-a4 | crashed, 4 of 4 |

No run on a 0.9.5 release reached the menu. So the crash came into the author's
line after 0.9.3b, by 0.9.5-a1 at the latest; the nine releases between were not
tried. The sweep could not see it: it presses no key, so whether other games
crash the same way is not known. These are comparisons, not ledger results.

**What was found on 30 December.** Recorded runs, and the search through the releases
between, name the version where it turns, 0.9.4-a4, at 32 frames. The cause is not
known. The one proposed, a screen signal of about 64 microseconds missed while the
driver works, failed its test: by it a second game, Ishar 2, should crash too, and
it did not. At 32 frames 0.9.5-a4 never reached the menu in the seven recorded
runs whose end is known; an eighth was stopped too early to say. The lab note is
[E-17](EXPERIMENTS.md#e-17-why-does-ishar-crash-on-095-a4).

**As its author builds it, at 128 frames, 0.9.5-a4 reached the menu 4 times of 4** in
the emulator the same day. **On the PC the same build stopped with an error before
the menu** ([the third kit](#the-third-kit-2-january-2027), one run). So the crash is not bound to
32 frames. One run against four does not exclude chance: a crash in one run of three would still give four
clean runs one time in five.

## The prompt after a game

On the PC two games, Command and Conquer and Little Big Adventure, ran and
sounded well, and **the PC then froze at the DOS prompt after they were left**.
The sweep never leaves a game, so it could not see this. The register had one
older line like it, Hexen's freeze after exit.
This one is now CAND-211.

The harness then left both games by their own menus and typed at the prompt:

| Game | Build | The prompt |
|---|---|---|
| Little Big Adventure | the pinned build | dead, 3 of 3 |
| | the pinned build, CD part only | alive, 3 of 3 |
| | the author's 0.9.5-a4 at 32 frames | alive, 3 of 3 |
| | the author's 0.9.3b, the fork's base | alive, 3 of 3 |
| | no driver | alive, 3 of 3 |
| Command and Conquer | the pinned build | alive, 3 of 3 |
| | the pinned build, at the PC's CPU speed | alive, 3 of 3 |

In those runs, on 29 December, the last key was tapped. They were comparisons,
not ledger results, and what was read from them, that the fork introduced the
fault, was wrong.

**The cause, 30 December.** With the last key held down through the game's end,
the release this fork started from, 0.9.3b, is dead 3 of 3 as well; the
author's 0.9.4 and 0.9.5-a4 live. **Command and Conquer dies on the emulator
too**, 2 of 3 with the pinned build, and so do Raptor, Shadow Warrior, Duke
Nukem 3D and Rise of the Triad, in some of their runs. The driver has taken the
key's interrupt and not yet passed it on when the game ends (by reading its
source, and by its state at each end), and then nobody reads the keyboard again. Hexen, left the same way, lives 3 of 3: its older freeze is not
reproduced. The lab note is
[E-16](EXPERIMENTS.md#e-16-why-is-the-prompt-dead-after-little-big-adventure).

The second kit asked the PC again. With 0.9.5-a4 the prompt lived, 3 of 3.
With the pinned build it was dead the first time and alive the next two, so
2 of 4 with the first kit's: on the PC the fault comes and goes. That is what
the cause predicts: it needs a key to arrive in the game's last moments. The game has not been run on this PC without a
driver. The third kit left the game twice more on each build, and the prompt lived
every time ([below](#the-third-kit-2-january-2027)).

## The third kit, 2 January 2027

It asked for what the first two left open: **each build at its own output
period**, this fork's pinned build at 32 frames and the author's 0.9.5-a4 as he
builds it, at 128, each with the chipset's fast DMA off and then on; then no
driver. The driver was held on ("always on") but for one run. Where a number of
runs is not given it is one.

**Time lost at 8 kHz (CAND-18).** Milliseconds over the whole case, of which
about 2 seconds are sound; three runs each. What is too much is 2 percent, the limit the comparison of recordings has for
speed: by it the pinned build is within wherever it can be judged, and 0.9.5-a4 is over in direct output
([each case's word](FINDINGS.md#cand-18)):

| Case | No driver | Pinned build, 32 frames; fast DMA off, on | 0.9.5-a4, 128 frames; fast DMA off, on | 0.9.5-a4 at 128, the emulator |
|---|---|---|---|---|
| Direct output | none | none; none | 90; 90 | 127 |
| The same with CD music | not run | 26 to 27; 5 to 7 | 119 to 121; 105 to 106 | 191 |
| The timer alone at 8 kHz, CD music, no direct output | not run | none; none | 23 to 26; 18 to 19 | 27 to 28 |
| The same from protected mode | not run | 73 to 79; 59 to 60 | 104 to 113; 89 to 90 | 88 to 89 |

- **The author's own build loses 4.5 percent of direct output without any CD
  music.** The sound comes out longer by that much; by arithmetic that is about
  three quarters of a semitone flat. The pitch itself was not recorded.
- **It loses one sample's time at each of the driver's output interrupts,** by
  arithmetic: 719 to 723 timer ticks in the six runs, where 720 interrupts fall in the
  sound. Every sample is sent, later. The longest gap between two samples in a run was 283 to
  297 microseconds, more than two samples' time (250); on the pinned build it is 176 to 184.
  The gaps were not recorded one by one. Both the longer period and the build have a part in it: 0.9.5-a4 at 32
  frames lost 50 ms on this PC in the second kit.
- **Fast DMA helps where CD music plays** and changes nothing in direct output
  without it. It takes away most of the pinned build's loss in direct output with music, and a
  fifth of its loss in the protected-mode case.
- **The card's busy flag, a measurement of the card.** Before each byte of direct output the program waits until the
  card says it is ready. Over 32,030 bytes the card itself said "busy" about 254,500 times, 0.9.5-a4's virtual card 4,575 times and the
  pinned build's never. Creative's guide says to wait for the flag and not how long it lasts. On 19 October this same card's
  flag was timed: while the card is idle it is set in 46 percent of reads, in runs of about 6 microseconds every 14, and
  after a command byte it stays set for 26. The card loses no time by it here. No fault is filed for it.
- The cases with CD music have still no run on the PC without a driver.

**The rest:**

| Row | Asked | The PC | |
|---|---|---|---|
| CAND-212 | Ishar on 0.9.5-a4 as its author builds it | A JemmEx error before the language menu. The emulator reached the menu with this same build, 4 of 4 | **confirmed**: the crash is not bound to 32 frames |
| CAND-213 | A 2 kHz tone at 8,000 Hz: one tone, or a second, higher one with it? By ear, one round on each | No driver: one tone. Pinned build: two. 0.9.5-a4: two | not judged (why is below) |
| CAND-211 | Little Big Adventure left with Enter held down, and with a short press | The prompt lived, 2 of 2 on each build. In all, the pinned build is dead 2 of 6 on this PC, 0.9.5-a4 none of 5 | not seen |
| CAND-209 | Special mask mode with CD music that plays | **fail** on both builds, as without music | **confirmed** |
| CAND-9 | A block across a 64 KB page, no driver, no JemmEx | Plays, an interrupt for each block, and the address wraps to the start of the page, 3 of 3 | The PC's DMA controller does what its data sheet says |
| STEPASIDE | The pinned build with "always on" off and no disc | It steps aside: no output interrupt at all, and direct output loses nothing | as the emulator showed it |

**Ishar's two crashes on the PC look like the same one.** The memory manager prints where it
stopped. On 29 December (0.9.5-a4 at 32 frames) and on 2 January (at 128) the address is
the same, 9B2D:AEA7, and so are the stack and most registers (EBP's upper half, DS, FS, GS and the control registers differ). By arithmetic that address is in the screen's own memory:
the processor was running the picture as if it were a program. The stack pointer stood 13 bytes above the start of its segment, in low memory that is free until the
driver is loaded. Eleven crashes in the emulator, at 32 frames, stopped at eight other addresses.

**The same day the emulator showed what is very likely this crash, once it was laid out as this PC** (looks by hand, not ledger results), and its cause has a name:
9B2D is where 0.9.5-a4 puts its own code when upper memory is short, and the game writes its sound tables over it
([E-17](EXPERIMENTS.md#e-17-why-does-ishar-crash-on-095-a4)). The table's bytes at the driver's entry, run as code,
load the value this PC printed in EBX. The emulator stops at another address in the same segment, so the two are not alike in everything. The stack pointer is no
place anyone chose: it is the same number under three different layouts, where it falls in the driver, in the CD
redirector or in the game. (Until later that day this page said it lay most likely in the driver's own part, and that a stack might have run down.)
Nothing here is cleared: a fault this PC showed is cleared on this PC alone.

**What the tone test is worth.** Each round hid two examples among the sounds,
one clean and one with a weak second tone. In all three rounds the answers were the same by place: the first sound one tone,
the second two, the third one. The test was second in both rounds with a driver and first in
the round without. So an ear that heard nothing could have given the same table, and the
screens had named the build. It settles nothing: the question needs several rounds, with the
test in every place and the build not named. (The first version of this section, earlier on
2 January, said "confirmed".)

## Not seen

With the pinned build. What was not seen with 0.9.5-a4 is in
[its own section](#the-authors-095-a4), and CAND-13 answers differently there.

| Row or family | Game or case | What was heard |
|---|---|---|
| FAM-7 | Chasm: The Rift | Sound after 15 s (below, "Late starts") |
| FAM-5 (FAM-9 until 2 January 2027) | Command and Conquer | No gaps |
| FAM-27 | The Incredible Machine 2 | No stutter |
| FAM-30 | Creature Shock | It has sound, once its own setup has named the card; the harness runs it with the setup it came with. A crackle grows during the intro, which no row had. The second kit heard it again, with Sound Blaster music and with General MIDI, so the MIDI is not its cause. With Sound Blaster music the menu that follows was badly distorted as well; with General MIDI it was clean. That is new, heard once. No run without the driver exists: open |
| FAM-32 | Little Big Adventure | No gaps |
| FAM-33 | Quake Mission Pack 1 | No drag. The harness's three takes ran 3, 4 and 15 percent slow |
| FAM-34 | Historyline 1914-1918 | No repeats. Some sounds of the intro are cut short |
| CAND-199 | Lethal Weapon | The same with and without the driver |
| CAND-207 | Police Quest 3 | The same with and without the driver |
| CAND-6 | A 1000 Hz tone from the disc during reads | No drop-out |
| CAND-13 | 16-bit stereo blocks of an odd length | The interrupts are right; which side the sound is on was not listened for |
| CAND-22 | SETMUL, a speed helper | The fault's own message was not seen. The helper did return an error with the driver in, which is what the fault leaves; no log without the driver was kept to compare |

## Not judged

These fail on this PC with no driver loaded, so they say nothing about it:

| Game | What it does without the driver |
|---|---|
| It Came from the Desert (FAM-10) | Black screen, frozen |
| Pizza Tycoon (FAM-36) | Garbled or absent sound |
| Balance of Power (CAND-117) | "Incorrect DOS version" and garbage |
| SimLife (CAND-25) | A page fault at the start, the emulator's own, to the same address |
| Lemmings 2 | Halts at its memory manager's text |

It Came from the Desert and Lemmings 2 were then run on the emulator without
the driver, as a Pentium MMX 233. Both start and run on there: the emulated
CPU's speed alone does not make them fail. Why they fail on the PC is not
known. That run is a comparison only; the host could not keep that speed, so
its sound was not judged.

Five more behave oddly with no driver loaded, and are not the driver's
either: Contraption Zack (the title's samples are cut off), Ambush at Sorinor
(the intro runs too fast), Lethal Weapon (the keyboard is dead), X-COM
(freezes when set to General MIDI) and Ishar (much of its sound comes from the
PC speaker).

## The emulator against the card

This part is the first kit's; the second kit's 18 cases agreed in all 18.

**27 of the 30 small cases answered the same on the PC as on the emulator.**
The three that differ all ran without the driver:

| Case | The PC | The emulator |
|---|---|---|
| 16-bit stereo blocks of an odd length | An interrupt for each block. No document says what such a block must do | None |
| Special mask mode of the interrupt controller | Works as the data sheet says | Not there; the second emulator has it and passes |
| The rate of each time constant | A table of its own ([below](#the-rate-table)) | The manual's formula, for all 256 |

All 30, each cell the PC first and then the emulator:

| Case | Without the driver | Pinned build |
|---|---|---|
| Odd 16-bit stereo blocks | pass, **fail** | pass, pass |
| The same with CD music | not run | pass, pass |
| A block across a 64 KB page | fail, fail (JemmEx, below) | fail, fail |
| Special mask mode | pass, **fail** | fail, fail |
| The same again; its CD music never played (below) | not run | fail, fail |
| DMA master clear in mid-block | pass, pass | fail, fail |
| Direct output at 8 kHz | pass, pass | pass, pass |
| The same with CD music | not run | pass, pass |
| 16-bit sound on the 8-bit channel | pass, pass | fail, fail |
| 16-bit sound at 44.1 kHz | pass, pass | pass, pass |
| 4-bit ADPCM | pass, pass | pass, pass |
| The same with CD music | not run | pass, pass |
| Seven sample rates | pass, pass | pass, pass |
| The rate of each time constant | **the two tables differ** | not run |
| Protected mode, two extenders | pass, pass, twice | pass, pass, twice |
| CD music during reads | not run | pass, pass |
| Timer stopped and restarted, CD music | not run | pass, pass |
| The same from protected mode | not run | pass, pass |

A pass here is the program's own check, not the sound's: on the emulator the
recording fails some of these cases, and nothing recorded the PC. Direct
output with CD music is one: its own check passes on both, and the time it
loses is under "Confirmed". The timer case from protected mode, with CD
music, passes its own check too, but lost 73 ms over 10 s on the PC, 63 of
them around its 2.0 s at 8 kHz; the emulator lost 64, 53 of them there. The same case from real
mode lost none.

**The block across a page.** A DMA controller must wrap to the start of the
page. On the PC and on the emulator the case read back an address that no
block of its size can reach. On the emulators the cause is JemmEx, the
memory manager: with it in the boot the case fails (3 runs of 3), and in the
same boot without it both emulators wrap as the data sheet says and play the
block whole (10 of 10 on each, 30 December 2026). These pages used to say that
the emulator gets the wrap wrong, and that was the person's ruling of 26
October; it is withdrawn. The PC, run without JemmEx on 2 January 2027, wraps as
the data sheet says too, 3 of 3.

**Special mask mode.** The first emulator does not have it, so it cannot check
the test program. The second has it, and without the driver the case passes
there 10 of 10, as on the PC, and 10 of 10 with CD music. *Corrected 30
December:* these pages said the PC had failed the case with CD music too. The
test program ignored the word that asks for the music, so both kits ran the
plain case twice. The fault stands on the plain case; with music that
plays it was run on 2 January 2027, and fails on both builds as well.

## The rate table

A game sets the sample rate with a one-byte "time constant". A program timed
all 256 on the card, by the PC's own timer, without the driver.

- **The card does not play the rate its manual's formula gives.** It looks
  each constant up in a table of its own and plays a multiple of one fixed
  step. The table is the one in the card's firmware, 256 constants of 256.
- **The step is 177.80 Hz.** It came out between 177.798 and 177.800 for every
  constant from 00h to EBh. From EAh up the card stays at 45338.9 Hz.
- **The emulator plays the formula instead,** so its bare card is up to 5
  percent faster than the real one for constants up to EBh (1.3 percent at
  11 kHz), and far more above it. A game's speed with the driver in is compared with that card; the register has it as 86TCRATE.
- **The driver's virtual card uses the same table with a step of 178.09 Hz,**
  0.16 percent higher, on every rate (read from its source). It is recorded as a measured difference
  (CAND-210).

| The formula's rate | Constant | The card plays | The driver's card plays |
|---|---|---|---|
| 5000 Hz | 38h | 4978.4 Hz | 4986.4 Hz |
| 8000 Hz | 83h | 8001.0 Hz | 8013.9 Hz |
| 10989 Hz | A5h | 10845.8 Hz | 10863.3 Hz |
| 15873 Hz | C1h | 15824.1 Hz | 15849.7 Hz |
| 21739 Hz | D2h | 21691.5 Hz | 21726.6 Hz |
| 31250 Hz | E0h | 31115.0 Hz | 31165.2 Hz |
| 43478 Hz | E9h | 43383.1 Hz | 43453.2 Hz |

The card's column was measured on the PC. The driver's is its own step times
the same table; on the emulator its seven tones measured 0.14 to 0.16 percent
above the card's column, in ten runs of ten.

The harness judges these pitches by the card's table since 29 December,
within 0.5 percent. No earlier verdict moved (77 recordings judged both ways),
and a tone planted at twice the rate fails.

## Late starts

The harness found games whose first sound comes much later with the driver
in. Two of them were played on the PC with the pinned build:

| Game | The harness, pinned build | The PC, pinned build |
|---|---|---|
| Chasm: The Rift | 60 to 70 s later than without the driver, in four takes | Sound after 15 s |
| Mega Man X | 66 s later, in three takes | Silent through the intro film; sound in the menu after a key at 54 s |

Chasm's late start was not seen on the PC, nor was Contraption Zack's, played
there with 0.9.5-a4; nor was XCar's long silence after its film. Mega Man X's
silence was. Pizza
Tycoon, which starts late on 0.9.5-a2 in the harness, starts after 7 s on the
PC both without the driver and with the pinned build. The emulated machine is a
Pentium 133 with an emulated disk, the PC a Pentium MMX 233 with its own.
Which of these makes Chasm's difference was not tested.

## What the driver counted

After the games of the pinned build, over the last 5.3 minutes, the driver's
own counters read 446,236 output periods, 108 of them refilled late and 584 a
whole period late: 0.16 percent together. Which game was running is not in
the file.

For Creature Shock, in the second kit, it is: 2 refilled late and 14 a whole
period late, of 281,607, with Sound Blaster music, and 2 and 134, of 251,839,
with General MIDI. *Hypothesis*: those are its crackle. Against it: the run that
sounded worse has a tenth of the other's, and the counters do not say when in a
run they fell.

## What is next

No fourth kit is built. The next one comes with the merged driver, and what it must hold is in
[the plan](PLANS.md#2-when-development-resumes). Still to be asked besides: each build at the other's output
period, a CD track in direct output without the driver (which needs a real drive that DOS can
see), Creature Shock and Little Big Adventure without the driver, Hexen's
freeze after exit, and the cases still open under
[Held for hardware](KNOWN-ISSUES.md#held-for-hardware).
