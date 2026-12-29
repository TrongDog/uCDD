# Hardware: what the real PC showed

Written by Claude. As of 29 December 2026. One kit, run once on one real PC
over two days, beside what the emulator had said. The rows behind it are in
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
without a disc. No release of the author's has a hardware answer yet.

One PC, one run each. The small cases judge themselves by interrupts,
addresses and times; nothing recorded the sound. The games were judged by
eye and ear.

Three words are used for the answers, here and in the register:

| Word | What it means |
|---|---|
| **Confirmed** | The fault was seen with the driver in, and not without it wherever a run without it exists. |
| **Not seen** | It was played with the driver in, and the fault was not seen or heard. One run; it clears nothing. |
| **Not judged** | It fails without the driver too, or no driver was in. |

## Confirmed

| Row | What the PC did with the pinned build | The PC without the driver |
|---|---|---|
| [CAND-9](FINDINGS.md) | An 8-bit block that crosses a 64 KB page is refused: no interrupt, nothing played | An interrupt for every block |
| [CAND-14](FINDINGS.md) | 16-bit sound on an 8-bit DMA channel is refused: the mixer keeps its old channel, no interrupt in four formats | All four formats give their 15 interrupts |
| [CAND-17](FINDINGS.md#cand-17) | After a DMA master clear in mid-block the interrupt comes at once: 0.28 ms, where 91.2 ms was due | 92.3 ms, where 92.4 ms was due |
| [CAND-18](FINDINGS.md#cand-18) | Direct output at 8 kHz during a CD track: 23 ms lost between the start of its 2.0 s of sound and the CD's stop, about 1.1 percent if all of it fell in the sound. The emulator lost 58 ms and played 2.4 to 3.0 percent slow | Not run with a CD. Without one no time is lost, driver or not; the emulator lost 17 ms there with the driver |
| CAND-209, new | The special mask mode of the PC's interrupt controller is taken and dropped: an interrupt that should come through waits | It comes through |
| FAM-6, Transport Tycoon | Its title line, then DOS again; once with a memory message | Not run: its disc needs the driver |
| FAM-7, Mega Man X | The intro film is silent; the menu has sound | Not run |
| FAM-12, Quarantine | Stays on the first picture of its intro film | Not run: its disc needs the driver |
| FAM-14, Quest for Glory III | "Unable to initialize your audio hardware"; the music plays | Not run. *Hypothesis*: at this PC's speed the game's own wait may be too short for any card |

Transport Tycoon fails here as it does on the second emulator, not as it
does on the first, where it stands still.

## The prompt after a game

On the PC two games, Command and Conquer and Little Big Adventure, ran and
sounded well, and **the PC then froze at the DOS prompt after they were left**.
The sweep never leaves a game, so it could not see this. The register had one
older line like it, Hexen's freeze after exit, which has not been tried again.
This one is now CAND-211.

The harness then left both games by their own menus and typed at the prompt:

| Game | Build | The prompt |
|---|---|---|
| Little Big Adventure | the pinned build | dead, 3 of 3 |
| | the pinned build, CD part only | alive, 3 of 3 |
| | the author's 0.9.5-a4 | alive, 3 of 3 |
| | the author's 0.9.3b, the fork's base | alive, 3 of 3 |
| | no driver | alive, 3 of 3 |
| Command and Conquer | the pinned build | alive, 3 of 3 |
| | the pinned build, at the PC's CPU speed | alive, 3 of 3 |

So one of the two is reproduced: after Little Big Adventure the pinned build
leaves a prompt that takes no key. Neither 0.9.5-a4 nor the release this fork
started from does, so the fork's own work introduced it. *Hypothesis*: the
cause is in the virtual sound card or the DPMI host, the two parts the CD-only
build leaves out. Command and Conquer's freeze was seen on the PC only. These
are comparisons, not ledger results: each run was driven by a script.

## Not seen

| Row or family | Game or case | What was heard |
|---|---|---|
| FAM-7 | Chasm: The Rift | Sound after 15 s (below, "Late starts") |
| FAM-9 | Command and Conquer | No gaps |
| FAM-27 | The Incredible Machine 2 | No stutter |
| FAM-30 | Creature Shock | It has sound, once its own setup has named the card; the harness runs it with the setup it came with. A crackle grows during the intro, which no row had: open |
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

**27 of the 30 small cases answered the same on the PC as on the emulator.**
The three that differ all ran without the driver:

| Case | The PC | The emulator |
|---|---|---|
| 16-bit stereo blocks of an odd length | An interrupt for each block. No document says what such a block must do | None |
| Special mask mode of the interrupt controller | Works as the data sheet says | Not there |
| The rate of each time constant | A table of its own ([below](#the-rate-table)) | The manual's formula, for all 256 |

All 30, each cell the PC first and then the emulator:

| Case | Without the driver | Pinned build |
|---|---|---|
| Odd 16-bit stereo blocks | pass, **fail** | pass, pass |
| The same with CD music | not run | pass, pass |
| A block across a 64 KB page | fail, fail (JemmEx, below) | fail, fail |
| Special mask mode | pass, **fail** | fail, fail |
| The same with CD music | not run | fail, fail |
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
block whole (3 of 3 on each). These pages used to say that the emulator gets
the wrap wrong; it does not. The PC has not been run without JemmEx.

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

Chasm's late start was not seen on the PC; Mega Man X's silence was. Pizza
Tycoon, which starts late on 0.9.5-a2 in the harness, starts after 7 s on the
PC both without the driver and with the pinned build. The emulated machine is a
Pentium 133 with an emulated disk, the PC a Pentium MMX 233 with its own.
Which of these makes Chasm's difference was not tested.

## What the driver counted

After the games of the pinned build, over the last 5.3 minutes, the driver's
own counters read 446,236 output periods, 108 of them refilled late and 584 a
whole period late: 0.16 percent together. Which game was running is not in
the file.

## What is next

A second kit, on the author's 0.9.5-a4 from his unchanged source, runs the 18
small cases again and the third round's games with the driver in, but for
SimLife, Pizza Tycoon and Lemmings 2, which fail on this PC without it. It
leaves Little Big Adventure three times and types at the prompt. A last part,
if there is time, does that on the pinned build too, and plays Creature Shock's
intro twice. The kit loads each driver from its own folder and leaves the PC's
own installation alone.
