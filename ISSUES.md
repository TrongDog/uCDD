# State of this fork

**Written by Claude, directed and tested by one person.** This file is the
working record: every row is a claim with its evidence, in the order it was
written. It is long. For the readable views see, on `fixes`:
[README](https://github.com/TrongDog/uCDD/blob/fixes/README.md),
[docs/METHOD.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/METHOD.md)
(how a result is produced),
[docs/KNOWN-ISSUES.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/KNOWN-ISSUES.md)
(the table of faults and which version has each),
[docs/FINDINGS.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/FINDINGS.md)
(each fault in a paragraph),
[docs/FEATURES.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/FEATURES.md),
[docs/CALIBRATION.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/CALIBRATION.md)
and [docs/BENCH.md](https://github.com/TrongDog/uCDD/blob/fixes/docs/BENCH.md).

Contents: How things were tested; Changes; The output period; Slow CPUs;
Not solved; Limits, by design; The author's releases (UPA6); The count and
the block interrupt (F8, F2, PHYSPRO, DMAMASK, DYNAREC, HSPEED, ESSRATE);
the candidate rows CAND-1 to CAND-21; the bench rows; The feature
branches; Performance; Fixed after the reviews.

Mantra rule 10 (20 Oct 2026): fix by family, not by game. A fault seen in
one game is tested across every game sharing its sound engine and driver
version (branch `sound-engine-library`, docs/sound-engines: inventory and
census) before it is called that game's own; the shared cause is fixed
once and the fix checked across the family before it ships. Mortal Kombat
Trilogy's slow sounds were 22 games' fault, cleared by one host fix
(stray-eoi, below).

Branch names below that are no longer on the fork (they were folded into
`fixes` or into `vcpi-children`, the current line) live on as tags:
`archive/<name>` points at the commit the branch had (19 Oct 2026).

The fork's own history was rewritten on 10 Nov 2026 (the owner's decision): commit messages,
file wording and commit dates only (personal details out, dates in UTC), no code; at every
rewritten commit src/ and scripts/build.py are identical to the old commit's. Commit ids from
before that date differ; the upstream author's branch, main, keeps its ids.

## How things were tested

**Real hardware:** Pentium MMX 233, ECS P5HX-A (430HX), 64 MB, ESS ES1868
at A220 D1, on IRQ 5 for the early tests and IRQ 7 since, S3 Trio64V+,
Voodoo 1, Promise Ultra133 TX2, MS-DOS 7.1, JemmEx, SHSUCDX. The early
tests were made on 0.9.3a, and the combined build was run again after the
rebase on 0.9.3b. The builds from the IRQ 7 fix on ran there with a set of
scripts (HWLOG) that time memory, disk, Doom and Quake with and without
the driver, and dump the profile builds' counters; those are the figures
under "Performance".

**Emulators:**

- FreeDOS with JemmEx 5.86 and SHSUCDX 3.09 in QEMU (SB16 and CS4231A, protected-mode games, memory snapshots, an AHCI controller for the disk IRQ scan) and in DOSBox-X (SB16, SB Pro, ES688, recorded audio). Test programs play known signals and run the detection code of real game drivers; the recorded output is checked for gaps and steps.
- 86Box 6.0 (ASUS P/I-P55T2P4, Pentium MMX 233, 64 MB; also an Am386DX-40 with 8 MB and a 486DX2-66 with 16 MB for the slow-CPU figures), MS-DOS 7.1, JEMMEX 5.86, MSCDEX 2.25, an ES1688 standing in for the ES1868 and set by UNISOUND, also Sound Blaster Pro v2, Sound Blaster 2.0 and Sound Blaster 16. A raw DPMI test client exercises the host services (0204h/0205h, 0200h, reflection, 0300h, nested exec); a recording build of the driver counts deliveries, acknowledges and EOIs. Doom, Heretic, Duke Nukem 3D, Wolfenstein 3D and Witchaven run with the output recorded and the spectrogram checked. Protected-mode games cannot be tested in DOSBox-X: the host uses the debug registers, which that emulator does not act on.

## Changes

Each change was made on a branch of its own and folded into `fixes`. The
branches are gone; their names stay as the names of the changes.

| Change | State |
| --- | --- |
| `disc-header-tolerance` | Tested on hardware |
| `flat-pointer-reflection` | Tested on hardware |
| `cd-refill-large-periods` | Tested on hardware |
| `ess-native-output` | Tested on hardware, ES1868 only. The half-rate alignment fix on top is tested in an emulator only. The 44.1 kHz clock trim was not applied on hardware until the ESS identification fix below |
| `cli-patterns` | Tested on hardware, benefit only partly confirmed |
| `disk-irq-direct` | In every tested build, not tested alone. Replaced by `disk-irq-detect` |
| `disk-irq-detect` | Emulators only. The scan ran first in UCDDSET and then moved into `UCDD -install`, where the driver learns the machine's controllers itself and UCDDSET keeps the Disk row and the IRQ set by hand. QEMU with an AHCI controller on IRQ 11: the install prints "Disk controller IRQs go to DOS directly: 11 14 15" and the driver and host masks read 11 14 15; `UCDDPCI=OFF` gives 14 15. DOSBox-X with and without a PCI bus prints nothing, and a manual IRQ 9 gives 9 14 15. The UCDDSET Disk row shows "PCI on IRQ 11" and warns about the virtual WSS on IRQ 11. The freeze it prevents needs a PCI controller that uses its IRQ in DOS, so that part needs real hardware |
| `split-word-io` | In every tested build, not tested alone |
| `single-cycle-start` | Four fixes for single-cycle playback. Emulators only |
| `cue-far-buffer` | Emulators only: 111 CUE sheets against the old parser, and a mixed-mode image mounted, read and played under FreeDOS. Part of `fixes` because the driver segment is full without it |
| `wss-stop-vector` | The WSS and ESS stop put the old IRQ handler back on the wrong vector: `sb_irq` was read after `lds` had moved DS, so vector (garbage + 8) was hooked and the IRQ vector left pointing into the program. Under MS-DOS 7.1 with the card on IRQ 7 that vector was 08h, and the machine stopped taking interrupts after the UCDDSET Test. Seen on the real PC, traced and fixed in 86Box, which freezes the same way; the fixed build passes there at IRQ 5 and 7. Not yet run on the real PC |
| `setup-audit` | A review of UCDDSET after `wss-stop-vector`. Fixed, in the shared sound code: the SB Pro start counted loop turns for its priming timeout (now each turn reads a port); `pro_stop` reset the DSP with the IRQ live (masked first now); the real-mode handler took any IRQ 7 as the card's on the SB Pro and SB 2.0 models (the in-service bit is checked now); the WSS codec start unmasked the IRQ before clearing a codec interrupt left from before. In UCDDSET: INT 23h and 24h handlers (Ctrl+Break with BREAK=ON ended the program with vectors hooked); a bounded copy of a kept BLASTER field (a field of 9 or more characters late in the value overran the 96-byte buffer); mode 7 and B000h on MDA and Hercules, blink off on CGA, and the previous text mode and 43/50 lines put back on exit; the tick waits read as elapsed the reset at midnight; `speaker_test` freed segment 0 when its allocation had failed; a CPU check before 386 instructions; the detection's 8237 programming with interrupts off. Checked in 86Box: the Test twice at IRQ 5 and 7, once as SB Pro and SB 2.0; Hercules and CGA; an empty environment; a 100-character BLASTER field at install. QEMU: Doom under the host at IRQ 7 and 5 unchanged. Not tested: the priming timeout on a GHz CPU, Ctrl+Break itself. The in-service check it added clobbered the stack segment at IRQ 7; fixed later, see "Fixed after the reviews" |
| Review of UCDD.EXE | Five independent readings of the driver, the port trap and card emulation, the mixer and CD streaming, the host IRQ path and the DPMI services. The fixes are listed under "Fixed after the reviews". Emulators only |
| Specification pass | The code read against the documents in the reference library (the `references` release and the `reference-library` branch) and the hot paths costed with the i386 clock counts. Emulators only |
| EMM386 dropped | JEMMEX was already required. The host refuses to start when the VCPI server has filled the page table entries it uses ("The internal DPMI host did not start"); JEMMEX 5.86 reports the same first free entry (444h) with and without option `SB`, so the refusal was not seen in any emulator and stands as a guard |
| INT 1Ch/23h/24h reflection | 86Box, raw DPMI client: a 16-bit client's INT 1Ch handler gets 18 ticks a second (0 before), 15 to 18 with CD audio playing; the vector under the stub reads as the original and the IVT is back after exit; a 32-bit client's INT 24h handler runs for an open on an empty A: with the client's selectors and no DOS prompt, and its fail, retry and abort answers are honoured; a child without a handler freezes the parent's counter and a child with one counts on its own; Ctrl+C reaches a protected-mode INT 23h handler, and its carry ends the program |
| DOS-side termination | 86Box: an INT 24h abort and an INT 23h termination, at depth 0 and from a child under a parent, leave the IVT (08h-0Fh, 70h-77h, 1Ch, 22h-24h), DOS free memory and VCPI free pages as before the client, and the next client starts. Before, the host stayed busy until reboot |
| IRQ 7 wash | See "Fixed after the reviews". 86Box: 0 washed Doom runs of 15 at 7/7 on the fixed build against 3 of 10 before; Duke Nukem 3D, Heretic, Wolfenstein 3D, Witchaven and the DPMI client unchanged |
| Data-flow pass | After the IRQ 7 stack fault, a mechanical pass over every entry point and join label (register, segment, stack and flag state on each incoming path) across the driver's interrupt and trap side, its DOS side, the host's mode switches and stubs, and the host's protected-mode services. Five defects, listed under "Fixed after the reviews"; everything else traced came back sound. 86Box on the fixed head: Doom 7/7 three runs and one with a real-mode serial mouse driver, no wash; timedemo unchanged; Heretic and Wolf3D as before; verify-mix 0 bad; 16-bit and 32-bit INT 1Ch clients at 18 ticks a second; a new client after an INT 24h abort; a client polling INT 16h for 30 s with keys arriving leaves the keyboard working and nothing in service at the controller. That last harness did not reproduce the swallowed EOI on the build before the fix either, so the register-only reflection fix stands on reading, not on a reproduced failure. The join labels and entry points the pass visited carry a comment naming the register, segment, stack and flag state on each incoming path, so the next change there starts from the list instead of rederiving it |
| Performance pass | Measured first, then changed: port traps answered in protected mode, the common mixer chains as single loops, a 16 KB refill budget. Each checked bit-identical with the `--verify-mix` build; the figures are under "Performance". 86Box on the Pentium, 386 and 486 templates, then the real PC |
| ESS identification | The ES1868 was never recognised, so its clock trim never ran: the mixer index was rewritten before each identification read, which restarts the chip's answer, and the first byte was then lost to a port read. Found from the real PC's cycle counts; confirmed on the chip with a probe program and the fixed build |
| `step-aside` | The driver stops its output, untraps the ports and puts the host to sleep while no mounted image is bound for CD audio and the physical card can stand in for the virtual one; it engages again at the next mount of a disc with audio. Decided only from the control entry (mount, MDM mount, eject) and at the end of the install. 86Box: 120 transitions (audio CUE, data ISO, MDM with the audio disc second) leave the IVT, PIC masks, trapped-port table, DMA and mixer state byte-identical to the fresh install when aside and to the engaged build when a disc is bound; aside, Doom's timedemo equals the boot without the driver on the Pentium (1558 both) and on the 386 (within 0.2 percent, against 20 percent slower engaged); every pairing rule checked both ways; a version 2 UCDD.CFG installs. Two defects found and fixed in the round: a list with the audio disc second stayed aside, and the stop's vector restore was taken by the driver's own INT 21h hook. Not run: hotkeys mid-game on a list, UCDDPLAY's physical-disc mode, the dialog's save of a version 2 file. Not yet on the real PC |
| `virtual-ess` | A virtual ESS AudioDrive (virtual model 4): the ESS commands and extension registers in front of the SB Pro parser, 16-bit data over the 8-bit channel, demand-mode DMA accepted, the IRQ on the 8-bit status for every format, the ESS mixer twins (14h, 32h, 36h, 38h) as the SB Pro pairs, and the physical chip's own E7h and mixer 40h answers; UCDDSET offers it only with a physical ESS and the pairing lets the driver step aside with one. 86Box: regression on nine card pairings byte-identical; verify-mix 0 bad on the ESS cases; Warcraft II's ESFM driver enters ESFM native mode (register 105h bit 7, then the native register map) with the virtual ESS and finds no card with a virtual SB Pro. With the ESS mixer twins routed, the ESFM level follows the driver's mixer 36h writes (the remaining 8 dB above the bare chip is the driver's own FM level, the same offset OPL music has). The Miles ESS digital drivers do not start on 86Box's ES1688 even without the driver; on DOSBox-X the Miles 3.5 one (AUDIODRV.DIG) runs on a bare ESS688 and ESS1688, so its run on the virtual ESS waits for the real PC. Real PC (ES1868F): Descent 2 plays on the virtual ESS at the half and the full rate, its crackle gone with the polled DMA count at the played position (42 clicks a second on the old recording, 0 to 1 now). At the half rate a 22097 Hz stream (Descent 2's A1h=DCh) wobbled; see fast-resample. The Miles ESS digital driver still fails its F2h interrupt test (the limit below) |
| `odd-long-block` | A block longer than the DMA buffer skips the whole-frame check (Descent 2's HMI ESS driver). 86Box regression: SBT16 and SADUMP on six pairings, verify-mix, Doom, Duke, Heretic, Wolf3D, Witchaven unchanged |
| `ess-position` | The virtual ESS reports a polled DMA count one output period behind the mix (Descent 2 crackle). 86Box: SBT16 and SADUMP on seven pairings unchanged, verify-mix 0 bad on the virtual ESS with and without CD audio |
| `virtual-timing` | An auto-initialised transfer's polled DMA count follows the output clock, as a real card's counter does, instead of the mix's whole periods; never past the mix. 86Box: SBT16 on seven pairings unchanged, verify-mix 0 bad on eight runs, Doom, Duke, Heretic, Wolf3D, Witchaven, Theme Hospital (SB16.DIG), Warcraft II as before, Descent 2 clean on ESS and SB16. Tomb Raider (whose CD audio support brought in the mix-based count, 9f3b5bd) with its CD mounted (data track and 60 s of track 2) sounds the same second by second, about 30 detector events a second on both builds; whether those are its sound or an older fault needs a bare-card run |
| `mem-holes` | A sweep of conventional, upper and XMS memory in four layouts (normal, the CD-ROM driver low, uCDD loaded low, a virtual SB16) found two holes the driver left: 3 KB in conventional memory below COMMAND.COM, where the CD half buffer was allocated before moving up between two buffers that stayed, and 19 KB in upper memory, where the install code sat below the host's blocks and the buffers and was freed at the end. Fixed: the CPU-only buffers move up lowest first, stopping at the first that does not fit; the host's blocks and the moved buffers take upper memory last fit, so the install code's space joins the free memory; the host allocates its gateway before its stack, so the stack can take the slack the page-aligned gateway frees. 86Box: no hole between the driver's blocks in any layout; the largest free conventional block grows by 2.3 KB (normal, loaded low), 6 KB (SB16) and 28 KB with the CD-ROM driver low (MSCDEX now fits in upper memory); upper memory used by the driver drops 3-4 KB (the gateway's alignment slack). XMS: allocations unchanged, no new fragmentation. Regression unchanged (the F2H script's pair and no-acknowledge counts vary at 128 frames on every build, the trap limit) |
| `sb16-mpu` | The physical SB16's MPU-401 interrupts on the card's own line, mixer 82h bit 2, and every acknowledge byte raises one (Creative's guide: "An interrupt is generated when the interface is set to UART mode"). The driver's handler sent every interrupt without bit 1 to the vector it found at install, on most machines the BIOS default, which masks an IRQ it does not know: the output stopped until something unmasked it. Seen on the real PC as Settlers II's menu freezing about once a second with General MIDI (Miles MPU401.MDI) and Descent's setup crashing in its General MIDI test. Fixed: the handler reads 82h once; bit 1 plays the output, bit 2 raises the virtual SB16's line (82h bit 2 there follows the card's, as on the real card; the SB Pro and SB 2.0 have no MPU-401 on their line) and the interrupt ends in the driver, bit 0 alone (a stray 8-bit request) is acknowledged. While the MPU-401 may hold the line high, an output interrupt that comes meanwhile raises no edge, so the timer tick and the port trap look for one pending at the card and missing at the controller and run the output for it. A block end now adds its bit to 82h while another source holds the virtual line. The verify build's loop counters became bytes (MIXVERI4) to keep it inside its segment. 86Box (SB16 at 220h, IRQ 5, MPU-401 330h, a tone through the virtual SB16 while a polled loop resets the MPU-401 and enters UART mode once a tick): the old build delivered no block interrupt and the output stuck; the fixed build plays all 54 blocks, the program's handler gets 91 MPU-401 interrupts (92 on the bare card) and no stall. Regression: SBT16 identical on seven pairings, verify-mix 0 bad in nine cases, E2TEST as before, Doom 1642 realtics (1639), Descent 2 0.9 and 1.1 clicks a second at 128 and 32 frames, Theme Hospital on both drivers and Warcraft II with the same sound, the ESS scripts as before within the trap's one-period jitter. Not yet on the real PC |
| `sb-gauntlet` | The virtual SB16, SB Pro and SB 2.0 read against Creative's two documents (the Hardware Programming Guide and the Developer Kit's Hardware Programming Reference), the DSP firmware itself (S95Sedan's disassembly of the CT1741 4.05 and the CT1341 3.02, CT1741_DSP on GitHub) and DOSBox-X and 86Box. First part (9c64dfd): the ports by model (the cards before the SB16 ignore bit 0 of the DSP's ports; the status bits read 2Ah before the SB16 and 7Fh on it), reset as a 1 then a 0, the last reply read again, each model's commands with their argument counts (another model's command takes none and does nothing), 41h-47h as 40h before the SB16, the high-speed lockout of the SB Pro and SB 2.0, the CT1345 and CT1745 mixers with their read-back rules. Second part: the input commands (24h, 2Ch, 98h, 99h, the SB Pro's A0h and A8h, the SB16's Bxh and Cxh with bit 3) record silence in the game's format, as the bare cards in 86Box record from their silent inputs; ADPCM (16h, 17h, 1Fh 2-bit; 74h-77h, 7Dh, 7Fh 4-bit and 2.6-bit) is decoded by the firmware's own engine (audio/sb_adpcm.asm), fetching the reference byte and each block's first byte when the firmware does; an acknowledge that leaves no source drops a request the virtual controller has not yet given to the CPU; 45h and 47h continue an auto-init that DAh or D9h was to end (DOSBox-X). The virtual ESS (model 4) became a build option (`--virtual-ess`) so that the Sound Blasters have its room in the segment; without it a configuration for model 4 presents the SB Pro. 86Box: SBPROBE matches the bare cards except where 86Box and DOSBox-X disagree; SBT16's cases as before; the legacy and input cases give the bare SB Pro's and SB 2.0's interrupt counts and silence bytes; SBADPCM's interrupt and DMA counts match the bare cards, and its decoded waveform the firmware model (correlation 0.96-0.999); verify-mix 0 bad in six cases; MPUTONE 54 blocks and 91 MPU-401 interrupts; Doom 1655 realtics over the ESS and 1649 over the SB16; Theme Hospital, Descent 2 and Warcraft II with sound as before; Theme Hospital over the physical SB16 at 32 and 128 frames with sound throughout; Warcraft II on the virtual SB Pro (SBPRO.DIG, SBPRO2.MDI) with sound. The ESS build: the ESS scripts as before within the trap's jitter, Descent 2, Theme Hospital and Warcraft II as before. Not yet on the real PC |
| `sb-gauntlet` (firmware pass) | The SB16's and SB Pro's DSPs as their firmware runs them, under the guide (vsb-spec.md 0: Creative's documents, then the firmware, then the emulators). A command byte is decoded as the firmware decodes it (sb_decode): an undocumented member of a group runs as a documented command, and the undocumented commands take the firmware's argument counts and replies. A single-cycle command during auto-init starts at the end of the current block, as the guide says and both firmwares do (the emulators restart at once); the virtual SB Pro also chains one behind a running single-cycle block, as the 3.02 does. A reset is the firmware's cold start (10000 Hz, 48h length 07FFh, speaker off, on the SB16 only its flag, the E2h sequence from its start), or after high-speed or UART mode its warm start, which keeps them. 45h and 47h no longer undo DAh and D9h; 30h-33h drop the next byte; the SB Pro's 08h-0Fh and the SB16's 0Bh and 0Ch halt the DSP until a reset; the SB16 clamps 41h below 4864 Hz to 4986 and from 45312 Hz to 45412, and time constants from EAh to 45412 Hz; time constants down to 00h are taken. A reply waits behind one not yet read. Not followed (vsb-spec.md 13): the 3.02 drops most commands while a transfer runs, against the guide; the 4.05 loses a carry in its rate sum for 1652 rates and has a wrong entry (C8h) in its time-constant table. The ESS build presents only the virtual ESS and leaves the Sound Blasters' DSP code out (62.5 KB); a word written to 2x4h now reaches its mixer. 86Box: SBPROBE matches the firmware in every command case on the SB16 and SB Pro; SBQUEUE gives four interrupts (184/185/183/89 ms) where the bare cards give three, and two on the SB Pro behind a single-cycle block; SBT16's cases as before on every pairing, the ESS build's too; the legacy, input and ADPCM cases as on the bare cards; verify-mix 0 bad in six cases; MPUTONE 54 blocks, 91 MPU-401 interrupts; E2TEST as before; Doom 1654 realtics over the ESS and 1650 over the SB16; Theme Hospital over the SB16 at 128 and 32 frames and over the ESS, Descent 2 and Warcraft II (the virtual ESS and the virtual SB Pro) with sound as before; the ESS scripts within the trap's jitter. Not yet on the real PC: kit SBKIT for the CT2291 |
| `sb-gauntlet` (CT2291 pass) | The first measurements on the owner's CT2291 (SBKIT, the bare card; vsb-spec.md 13 and 14). The card carries a DSP 4.13, and the virtual SB16 now presents one: E1h 04h 0Dh, F4h A4h 6Fh, 43h sets the rate as 41h does, DCh takes one argument (the 4.13's tables, which add those two to the 4.05's; the other handlers, the ADPCM decoders and the RAM F9h reads are the 4.05's). The rate is the DSP's rate register, as the firmware keeps it: 41h-43h round 23 x rate / 4096 (with the 4.13's carry, so 22900 Hz plays right), 40h looks the time constant up in the 4.13's table, which rounds down and has 64h at C8h; both play the register's step, 4096/23 Hz, so 41h 22050 and time constant D3h both play 22083 Hz, as the card plays them alike (the formula gave D3h 22222 Hz, 1 percent fast). E2h with the 8-bit channel masked: the SB16 holds the byte for the DMA and takes no command until the channel is unmasked or a reset, with nothing at 22Ah, as the card and the 4.13's code do (the SB Pro, SB 2.0 and ESS answer at 22Ah as before). The CT1745 reads back as the card does: only each register's own bits, 00h for the registers it lacks below 80h, 80h's bits 7:4 as 1, 82h's as 8 (86Box's rule from DSP 4.11, and the card). Confirmed by the card as they were: the queue of a single-cycle command during auto-init (four interrupts), the mixer's reset levels, the MPU-401's interrupts (92 for 92). Open: 23h (direct input) reads FFh on the card, 80h here. 86Box: SBPROBE against the CT2291's report differs only at 23h and at 2x5h idle (whichever register was selected last); the 4.13's expectations in every command case; E2TEST's masked case gives no reply; the standard regression as before (SBT16's cases, verify-mix 0 bad in six, SBQUEUE's counts, MPUTONE, Doom 1654 and 1651 realtics, Theme Hospital, Descent 2 and Warcraft II with sound). Not yet on the real PC through uCDD: kit SBKIT2 |
| `mem-upper` | The virtual ESS's DAC ring (2.3 KB, only the CPU touches it) moves to upper memory after the host frees its loading buffer, as the CD half buffer already does; with no room it stays low as before. 86Box with the CD-ROM driver loaded low (upper memory free): the ring goes up and the largest free conventional block grows by 11.4 KB (the ring, and a 9 KB hole it used to strand below MSCDEX and the mouse driver); Theme Hospital (AUDIODRV.DIG) and Caesar II (ADRV688.DIG) play with it there. With upper memory full (the CD-ROM driver loaded high) nothing changes. Regression unchanged |
| `ess-espcm` | ESPCM 64h-67h on the virtual ESS play as silence at the chip's packing (19 samples in 10 or 8 bytes) with the block's interrupt, so a game no longer waits for ever. No document gives ESPCM's decoding; 86Box's tables are, by its own comment, part guesswork, and would take 2.5 KB the segment does not have, so only the packing is taken from it (docs/vess-spec.md 7.4). 6Ah/6Bh (every ESS sheet's third kind; 86Box plays 6Ch/6Dh instead) wait for the chip's timing (the ESPCM script). 86Box: 64h and 66h complete with one interrupt, 64 bytes' worth earlier than 86Box's chip, its known end-of-play interrupt; regression unchanged. The verify build is 47 bytes under the segment limit |
| `ess-adpcm` | The virtual ESS plays ADPCM (74h/75h 4-bit, 76h/77h 2.6-bit, 7Ah/7Bh 2-bit, the odd codes with the reference byte): the decoder sits in the model's DAC stage, one sample a sample clock, a byte from the FIFO when its codes are used up. Creative's ADPCM, which the ESS sheet names; its decoding is in no document we have, so the emulators decide: DOSBox-X's and 86Box's tables, reduced to one rule and checked entry by entry (docs/vess-spec.md 7.3). The verify build's loop counters are packed 24 a source (signature MIXVERI3) to keep it within the segment. 86Box: an ESSRUN script (ADPCM) plays one block of each kind; the 4-bit and 2.6-bit blocks match the chip's own decoding sample for sample (86Box's chip has no 7Ah/7Bh), at the right length and pitch, one interrupt each, at 32 and 128 frames. Regression unchanged (SBT16 on seven pairings, verify-mix 0 bad in nine cases, E2TEST, Doom 1639, Descent 2 1.1 clicks a second at both, Theme Hospital on both drivers, Warcraft II). The README's ADPCM advice now applies to the virtual Sound Blasters only. Not yet on the real PC |
| `host-gauntlet` | The DPMI host, its use of VCPI, XMS, EMS and JemmEx, the CD-ROM driver and the virtual 8259A and 8237A read against DPMI 0.9 and 1.0, VCPI, MSCDEX 2.1 and the data sheets (docs/host-cdrom-spec.md). Fixed: 0202h hands out a default handler instead of 0000:0; exceptions 0-5 and 7 with no handler are reflected as interrupts; a client's INT n to an IRQ's vector runs as a software interrupt; both virtual PICs decode OCW2 and OCW3 by their bits, and the host takes ICW1; an image with no audio answers the audio IOCTLs as an idle drive; demand and block DMA modes are taken as single. A deviation from DPMI that a game requires (D-7, kept by the owner under rule 1's game exception): a reflected INT 16h comes back with the client's virtual IF on, as DOS/4GW's own INT 16h does; Mortal Kombat Trilogy needs it. 0400h reports the processor the host runs on (it said 80386 on every CPU; X-Men Children of the Atom stopped with its fatal error 7 and then page-faulted in its own cleanup), and INT 2Fh AX=168Ah is answered in protected mode instead of being reflected. 000Dh is supported, with LDT entries 0-15 kept for it (the client's initial selectors moved to entries 16-20). The "MS-DOS" vendor extension is answered to 16-bit clients (D-11): Borland's RTM requires it. A client that stays resident from real mode is kept (D-12), and an exception inside a client's exception handler is delivered (D-13). READ LONG raw on 2352-byte images (M-3). An IOCTL request with the length byte 0 is accepted (M-10, Lollypop). The physical SB Pro and SB 2.0 starts wait for D1h. The ESS build starts its virtual mixer at the sheet's reset levels over a non-ESS card (it was silent). 86Box: DPMIG's five checks, CDPLAY Q on a data-only image, Mortal Kombat Trilogy to the fight with CD music, the standard regression. QEMU, for DOS/4GW's own behaviour. Not yet on the real PC |
| `ess-gauntlet` | The clean virtual ESS read section by section against docs/vess-spec.md and the ESS sheets (section 20 there). Fixed: B8h bit 2 cleared while auto-initialised DMA runs stops it after the current block; A4h/A5h reload at every counter overflow; A1h (and the clock trim) written mid-stream changes the rate at once, with the DAC clock and the mixer's position rebased; B1h/B2h bits 3:2 writable selects on the models whose sheets say so; 2x6h reads the activity, power and MIDI bits (bit 7 the physical chip's own); 2x7h trapped (untrapped, a program's power-down request reached the physical chip), stored, bit 5 to the physical FM reset, FFh on the Creative models; 2xFh reads 00h; FDh shows as powered down in 2x6h; the E2h byte resets with the card. 86Box: the ESS test scripts against the reference model as before, plus a new QUIRKS script (the mid-stream changes match the model within the trap's latency); regression unchanged (SBT16 on seven pairings, verify-mix 0 bad in nine cases, E2TEST as the SB16 now also with the channel masked, Doom 1639, Descent 2 0.9 and 1.0 clicks a second at 128 and 32 frames, Theme Hospital on both drivers, Warcraft II). Recorded, not fixed: ESPCM/ADPCM play nothing and raise no interrupt, SB MIDI is not sent out, no reconstruction filter, 2xEh bit 6 with a reply waiting (open) |
| `ess-clean` | The virtual ESS rewritten from the ESS data sheets (docs/vess-spec.md) in its own module, src/audio/ess/card.asm: virtual model 4 no longer passes through the Sound Blaster parser. Its own command table with commands by model (ES1868, 1869, 1878, 1887, 1888; the model is the physical chip's, from mixer 40h); the extension registers with the measured ES1868F reset values and the B1h/B2h decode rules; compatibility mode with the 64-byte firmware FIFO, 8-bit stereo right channel first (the real cards' known swapped stereo), 16-bit and the ESS time constants; the mixer with a register map per model, SB Pro/extended twins, SB Pro master emulation through the 60h/62h counters (Tables 19, 20) and the Table 21 level law; 2x4h and 2x6h readable; E2h answered as the ES1868F does. At install the card takes the physical chip's voice, FM, mic and record levels, and its master counters only from an identified ES1868 or later (otherwise through Table 20 from 32h); CD starts at 0 dB. Old ESS code removed from trap.asm. 86Box: the ESS test scripts (ESSRUN, written from the same specification and run by a Python model for the expected reports) match the model on registers, commands, mixer, the register, mixer and command sweeps and the stereo test; timing differs by the known trap limit (an interrupt up to one output period late for a program that does not touch a port). Regression: SBT16 identical on seven pairings, SADUMP the same but for the driver's addresses, verify-mix 0 bad in nine cases, E2TEST as the hardware on the virtual ESS and SB16, Doom 1640 realtics (1639), Descent 2 on the virtual ESS 1.1 and 1.0 clicks a second at 128 and 32 frames, Theme Hospital with AUDIODRV.DIG and SB16.DIG, Warcraft II with sound. Levels follow Table 21: voice at 15 is +1.5 dB (Descent 2 and the Warcraft II intro 1.5 dB louder than before), Warcraft II's CD music about 12 dB louder (CD at 0 dB). Found on the way: copying the master counters from 86Box's ES1688, which has none, put the virtual master 40 dB down. Not yet on the real PC |
| `reference-check-2` | The virtual ESS against the ES1868 data sheet after `ess-registers` (report in the development notes). Fixed: no SB Pro 3.2 kHz output filter on the virtual ESS (the ES1868 ignores the SB Pro filter bits and filters at the rate); D0h and D4h pause and continue the model's DMA with the FIFO playing out; the SB Pro mixer registers and their extended twins are one register, read with bits 0 and 4 set through the SB Pro address, 0Ch bit 0 reads 1; D5h answers 1; B2h bit 6 gates the DMA. Found in testing: after an ESS start the next command byte was taken as a second B8h value (D0h stopped the stream, Miles' C0h B8h read lost its reply). 86Box: ESSMIX matches the data sheet line by line, ESSAUTO P pauses and continues, ESSAUTO G gets no interrupts, a 5.5 kHz tone in SB Pro mode 10.5 dB louder (the filter gone). Regression: SBT16 identical on seven pairings, SADUMP the same but for the driver's addresses, verify-mix 0 bad in nine cases, E2TEST as the hardware, Doom 1652 realtics, Descent 2 on the virtual ESS 1.0 and 1.1 clicks a second at 128 and 32 frames, Theme Hospital on SB16.DIG and AUDIODRV.DIG and Warcraft II with sound as before. Open: the fill rate for B9h demand transfers (ESSSTAT's B9h blocks, for the real PC) |
| `miles-ess` | The Miles ESS digital driver: F2h interrupts one after the other (a held F2h raised at the next trapped access or output interrupt), and the DPMI host's delivery through the guest vector passed on to the game's handler when the card and the game share the IRQ. 86Box: Theme Hospital with AUDIODRV.DIG plays with sound on the virtual ESS (silent, then frozen, before). Regression: SBT16 identical on seven pairings, SADUMP the same but for the driver's addresses, verify-mix 0 bad in nine cases, E2TEST as the hardware, Doom 1652 realtics (1654), Descent 2 on the virtual ESS 1.1 and 0.9 clicks a second at 128 and 32 frames (0.9 and 1.1), Theme Hospital on SB16.DIG and Warcraft II as before. docs/miles-ess.md |
| `ess-irq-bits` | B1h/B2h report the virtual IRQ and DMA in bits 3:2. 86Box: SBT16 on five pairings unchanged, Descent 2 and Doom on the virtual ESS as before |
| `fast-dma` | Type F ISA DMA on the output channel through the PIIX's MBDMA0 register, behind a UCDDSET switch, set at every output start and restored at every stop; the bridge (8086h:7000h, 122Eh or 7110h) found at install. Real PC (ECS P5HX-A, PIIX3, ES1868, by the standalone tool before the driver option): tone unchanged by ear at 22.05 and 44.1 kHz; memory copy loss with the stream running 9.0 to 0.7 percent at the half rate, 18.0 to 1.5 at the full rate; Doom timedemo 1788 to 1613 realtics, full Quake 19.8 to 22.0 fps with CD music; the PIIX3 keeps bit 3 of the register, so the write preserves bits 6:3. Cards known to accept the timing: ES1868. The driver option on the real PC (combined-test 66aeb11, Type F on, virtual ESS into the ES1868): Doom timedemo 1519 to 1522 realtics at 32, 64, 128 and 256 frames, at the half and the full rate. On the original PIIX (122Eh) bit 3 is DMC, which selects the ISA slot's DREQ and DACK# over the motherboard pair; the write sets it there (86Box writes 89h, but does not model DMC, so the failure it prevents is not reproducible in emulation) |
| `platform-dma` | UCDDSET's "Use Type F DMA" becomes "Enable platform fast DMA" (docs/platform-dma.md). The install's PCI scan looks the ISA bridge up in a platform table (src/platform.asm), or finds an EISA machine by its ROM signature, and the driver sets that chipset's documented fast timing on the output channel while the output runs, putting the old value back when it stops: Intel PIIX, PIIX3, PIIX4 Type F by MBDMA (as `fast-dma`); Intel 82378 SIO and EISA Type A by the extended mode register 40Bh/4D6h; ALi M1523, M1533, M1543, M1535 (the M1535 by inference, no register map), OPTi Viper-M and FireStar Type F by the same register; VIA VT82C586, 596, 686, VT8231 and the AMD-756 by config 45h; SiS 5597/5598/5582 by config 71h, only while the BIOS has 70h bit 7 on. 386 and 486 ISA chipsets have a global DMA clock only, and the AMD-766/768 no ISA DMA: none. UCDDSET names the platform and greys the box where nothing is known. The old scan called the PCI BIOS even with UCDDPCI=OFF; this one does not. 86Box, one board per method (P/I-P54TP4XE, P/I-P55T2P4, AN430TX, Batman, M560, CUV4X-LS, SP97-XV, a 386 and a 486): each named right; 76h 04/89/04 (PIIX), 04/81/04 (PIIX3, PIIX4); VIA 45h 80/82/80; SiS refused with 70h bit 7 clear; the tone the same on every board; on the M560 an SB16 on DMA 5 the same with the switch on and off. 86Box keeps no DMA timing and its ISA path does not read 40Bh/4D6h, so the DCEM boards show detection and no harm, not the write. Disagreement written down (platform-dma.md 8): 86Box since September 2026 reads bits 3:2 of 40Bh/4D6h as Intel's transfer size on ALi and OPTi, where their sheets call the bits reserved or not implemented; the driver follows the sheets. Not yet on the real PC |
| `irq-counters` | The virtual Sound Blaster interrupt counted where each step happens, in the release build, and `UCDD -status [-reset]` to print the counts: raised, taken, ended by the game's EOI, block ends while unacknowledged, raised again, EOIs taken as stray (in the driver and the host), spurious IRQ 7, the output periods. 86Box: SBT16's 12 and 88 interrupts counted exactly (raised, taken and ended each), `-reset` back to 0, wrong options give the usage. The sound check (per-family recordings against runs without the driver on the SB16, SB Pro and SB 2.0) on this build: see the entry below. Not yet on the PC |
| UCDDSET layout | The main screen redone to a mockup agreed with the fork's owner: the box one row taller, Options and Detected columns, tick boxes that grey themselves with a help line saying why, the chipset named. Tested in 86Box and accepted by the fork's owner |
| Program button | Added to UCDDSET for the jumperless Sound Blaster 16 boards, then dropped: UNISOUND sets those boards through the same registers and the README already requires the card set before install |

## The output period decides which games have sound

The mixer reads game data up to two output periods ahead, so the driver
refuses an auto-initialize block that lasts less than two periods. The game
gets no sound and no interrupt; the DSP command stream is parsed on.

| `--audio-period-frames` | Shortest block accepted | Examples that fall below it |
| --- | --- | --- |
| 32 (default) | 1.5 ms | none known |
| 64 | 2.9 ms | none known |
| 128 | 5.8 ms | 256-frame blocks above 44.1 kHz |
| 256 | 11.6 ms | DMX on a virtual SB Pro (Doom, Heretic, Hexen: 128 stereo frames at 11.1 kHz is 11.5 ms). Any 256-frame block at 22.2 kHz or faster. From its source, the Apogee Sound System uses 256-frame blocks, so its 44 kHz setting should fall below this too (not tested) |

A larger period costs less CPU time on every card, and on the ES1868 it is
what makes Sound Blaster Pro output work at all. The combined build was
tested at 256. Measured in an emulator: Doom with a virtual SB Pro is silent
at 256 and has sound at 128.

## Slow CPUs

Measured in QEMU with an instruction-counted clock, SB16, unmodified
0.9.3b; the mixer and refill changes of the performance pass came later
and their 386 and 486 figures are under "Performance". Every instruction takes the same time there, so a real 386, where a
multiply is slow, does worse than these figures. "CPU taken" is the share of
a counting loop's passes lost over five seconds.

| Speed | Period | CPU taken, nothing playing | CPU taken, CD audio playing |
| --- | --- | --- | --- |
| 128 ns per instruction (7.8 MIPS, a fast 386) | 32 | 18.5 % | 32.8 % |
| | 64 | 6.0 % | 26.5 % |
| | 128 | 6.1 % | 22.7 % |
| | 256 | 3.7 % | 21.0 % |
| 256 ns per instruction (3.9 MIPS, a 386SX) | 256 | 6.0 % | 81.2 % |

At 256 ns per instruction a Sound Blaster detection sequence (reset,
version, one-byte block) does not finish with the driver loaded. This is the
same on unmodified 0.9.3b and is not investigated. With a 32-frame period
the measurement itself did not finish at that speed.

At 128 ns per instruction and a 32-frame period, the port trap lasts longer
than one output period. The last fix in `single-cycle-start` is for that
case.

The mixer speedups of the specification pass (unity gains, inlined
interpolation, doubleword moves) are not measured in these figures. They
are bit-identical: the `--verify-mix` build gives 0 bad samples and 0 bad
state on SB Pro and SB 2.0, with and without a game stream, at default and
changed volumes.

## Not solved

- Shellshock: DOS/4GW's divide error in its PIT clock (it reads 3 ms
  back). Measured 19 Oct: 1.2 million single steps in about 70 s, and
  every timer interrupt that reached the game 1 to 5 ms late arrived while
  its virtual interrupt flag was off. The cost of stepping interrupts-off
  regions (D-8) is the cause; open.
- Battle Race 95 stops before "press any key": it polls the 16-bit DMA
  count with interrupts off until two reads agree, and under the host the
  reads are too slow for the moving virtual count (spec section 10).
  DMACNT.COM measures the real card's count to copy; open.
- Mortal Kombat Trilogy's sounds 2.3x long (F14 on `sound-engine-library`),
  found 19 Oct (hardware: the owner's recording x2.22; 86Box x2.38). Cause:
  DOS/4GW passes IRQ 5 down to the Miles driver's real-mode handler with an
  INT to the hardware vector. The host's reflection (dos.asm .hardware)
  marked the next EOI stray for every hardware vector, on the belief that
  it had queued the IRQ and sent its EOI. For the virtual Sound Blaster
  interrupt it had not: the handler's EOI was swallowed, the virtual
  interrupt stayed in service, and the card replayed its buffer halves
  until another EOI ended it two to five blocks later (traced: 58% of
  block ends overran, 0 of the game's protected-mode EOIs reached the
  driver). Fixed on `stray-eoi`: stray only when the host held that IRQ in
  service (dpmi_pic_reflect's carry). 86Box: overruns 0, every block
  acknowledged within one period, the sounds x1.00 against a run without
  uCDD (runs on 86Box's own CD drive). Not yet on the PC. Open beside it:
  CD music in MKT's logos shows a ~80 ms repeat then 20 ms catch-up steps
  around the restarts, in D7 too; to be looked at.
  A family fault, not MKT's (86Box, 28 games traced without and with the
  fix): Theme Hospital, Dungeon Keeper, Redguard, Little Big Adventure 2,
  Motor Mash, Time Commando, X-Men: Children of the Atom, GTA, Bust-A-Move
  2, System Shock and Jagged Alliance had 15-77% of their blocks overrun,
  and Heroes II, Oddworld, Test Drive Off-Road, Star Command Revolution,
  Warcraft, Albion, Caesar II, The Settlers II and X-COM (DigPak) had their
  EOIs swallowed without audible harm; with the fix all 0% (Motor Mash 1%).
  Two kept overruns: Fade to Black (F15, open) and Duke Nukem 3D (F16),
  which was not the driver: the copy traced had Duke's own config on IRQ
  7 with the cards on 5, and it fails the same way without the driver.
- Space (20 Oct, every irq-counters build with NASM 3.02): the DPMI host is
  65267 of the 65535 bytes build.py allows (268 free); the driver 63495 of
  65536 (about 2 KB free), the verify-mix build 65031 (505 free), the
  virtual ESS build 64563 (973 free). The next host fix or host
  diagnostic has to find room first (rings, trims) or move code out.
- Inca II's "not enough extended memory" is its Phar Lap 286 extender
  above 16 MB of free DPMI memory; not ours.
- Super Street Fighter II Turbo: dropped (the owner, 18 Oct). Its 32RTM
  loader writes CR0 and then needs DOS translation for 32-bit programs, a
  host feature of its own for one game; runs without the driver.
  Shellshock: DOS/4GW divide error in its own timer
  code when the timer interrupt arrives late (a latency question). Mass
  Destruction: fixed on `cdrom-bit10` (M-5, status bit 10 as OAKCDROM
  sets it).
  docs/host-cdrom-spec.md section 10.
- Star Command Revolution: its intro stopped at the first frame under the
  driver. The game (DOS/4GW) runs RAD's Smacker player through
  COMMAND.COM; the player is CauseWay, which takes VCPI first, and a
  program started by a DPMI program still saw VCPI, so it drove the card
  behind the traps. Fixed on `vcpi-children` (D-16): children see no VCPI
  either and become children of the host. 86Box: logo, intro and main
  menu as without the driver. Not yet on the PC.
- Chasm: The Rift runs on `locked-stack` (D-15): RTM, a 16-bit client, was
  given 32-bit stack segments for the locked stack; its LEAVE then loaded
  ESP from an EBP with a stale upper half (a stack fault on the real PC,
  a general protection fault in 86Box). With 16-bit stacks the game enters
  its level in 86Box. Not yet on the PC.
  MSCDEX 2.25 listed nothing on its CD-i Bridge disc under the driver
  until `cdrom-bit10` (M-5, device status bit 10); with the disc listed it ends
  in "Memory allocation error" as Beta 0.9.3b did (memory not given back,
  not a broken chain, as checked on 18 Oct without bit 10). Runs without
  the driver. docs/host-cdrom-spec.md section 9. The real PC uses SHSUCDX,
  which lists the disc.
- Mortal Kombat Trilogy's CD music paused for 0.3-0.5 s every 5.5 s
  during the logos (the owner's recording from the real PC, 19 Oct; 86Box
  the same). Fixed on `cd-restart` (M-12): the host's CD refill waited for
  the game's end of interrupt on the virtual Sound Blaster, which looked
  unsent for about 3 s after each sound. Corrected 20 Oct: the game sent
  it; the host swallowed it as a stray EOI (the stray-eoi entry above).
  The fix stands: a drive's audio does not wait for a game's EOI. The same
  branch makes PLAY AUDIO return after a short fill (M-11). 86Box only so
  far.
- Hexen: the machine sometimes freezes after the game exits. The launcher
  log shows the game returned and the image was unmounted first. A test
  client that makes Hexen's CD calls, followed by a second protected-mode
  program, does not reproduce it in QEMU. Not reproduced in 86Box either
  (`host-gauntlet` 7817537, the SB16 physical and virtual, the shortened
  disc with three audio tracks): ten passes in one boot, five ending with
  the demo's timed exit and five quit through the game's menu with
  LaunchBox for DOS run and closed after each unmount.
  Seen again on the PC with the pin, 28 and 29 Dec 2026 (AKIT runs 16 and 21): Command and Conquer and Little Big
  Adventure, each froze at the DOS prompt after the game was left. Both launchers' logs end with "launcher finished", so
  the game and the unmount had returned. Eight other games' launchers finished with the pin in and no
  freeze was told of. Without uCDD neither was tried on the PC.
  On the bench since 29 Dec 2026: CAND-211, its cause found 30 Dec 2026; Command and Conquer dies there too with the key
  held. This entry's own game, Hexen, was left with its key held 3 times on the bench with the pin and lived each time.
- Mortal Kombat Trilogy hangs at the Battle screen, at a CD track change.
  Understood on `host-gauntlet` (docs/host-cdrom-spec.md, D-7 and section
  7): the game leaves interrupts off and relies on its keyboard poll to turn
  them on, which DOS/4GW's own INT 16h does and the host's reflection did
  not. Fixed there for INT 16h alone, a deviation from DPMI the game
  requires; the game reaches the fight with CD music in 86Box. Not yet run
  on the real PC.
- The Need for Speed SE hangs while it loads a race. It also hangs with the
  data-only driver, so this is probably not the audio host.
- Descent II: crackle in the intro audio with every build tested on
  hardware. The filter fix in `single-cycle-start` removes a click of this
  kind in an emulator; whether it is the same fault is not known. With the
  game set to ESS under the virtual ESS the crackle is understood and fixed
  (`ess-position`, under "Limits" above); with the Sound Blaster 16 setting
  86Box shows none, so the hardware report there is still open.
- The Miles ESS digital driver (AUDIODRV.DIG; Theme Hospital, Dungeon
  Keeper, Heroes 2 and 13 more in the libraries) under the virtual ESS.
  Three faults in turn, all in 86Box:
  - `miles-irq` (earlier): the F2h interrupt was not delivered while the
    game sat in a real-mode call; fixed in the trap exit.
  - `miles-ess`, F2h: the F2h interrupts came at once instead of one after
    the other; fixed with the hold above.
  - `miles-ess`, delivery: with the card's IRQ and the game's the same
    (7 and 7), the DPMI host delivered the virtual interrupt by running the
    guest vector in real mode. That vector is the driver's own handler,
    which found no physical interrupt and returned as from a spurious IRQ
    7, so the game's handler never ran and its playback waited for ever
    (the intro froze on its first frame). Fixed: `audio_irq` passes such an
    entry to the game's handler (`audio_irq_reflected`, the delivered mark
    1 from the host, 2 from the driver's own paths).
  Theme Hospital with AUDIODRV.DIG (IRQ and DMA -1) now plays its intro
  with sound on the virtual ESS. The full account, the driver's sequence
  and how it was traced: docs/miles-ess.md. Not yet on the real PC.
- HMI's 16-bit ESS modes (E01Bh, E01Ch) are silent on 86Box's bare ES1688
  too, so they are untested; their register sequence is the 8-bit one
  with another format byte (B7h F4h, BCh).
- Witchaven's Smacker intro (SMACKPLY.EXE) freezes on its first frame with
  the audio driver installed, silent, at 7/7 and at 5/5, on every build
  tested in 86Box; it plays without μCDD. The game itself, started without
  the intro, runs. Not investigated.
- A protected-mode handler for INT 1Ch misses the ticks that arrive while
  the CD refill runs inside DOS, about 8 percent with CD audio playing: the
  stub chains to the BIOS vector then, since the client cannot run. A game
  that times itself on INT 1Ch runs that much slower while CD audio plays.
- Doom's timedemo runs about one percent slower since the IRQ 7 fix in
  86Box (1650 against 1635 realtics), also at 5/5 and 7/5. The EOI round
  trips into the driver did not rise, so the cause is not known. Left as is.
- A 512-frame output period is not usable.
- A flat pointer passed to a reflected real-mode service no longer corrupts
  memory, but the service still cannot return data to the client.
- Sierra's AUDBLAST.DRV waits 2048 loop passes for its test interrupt. That
  is too short for any card on a fast CPU, so King's Quest V still needs
  the wait patched, with or without this driver.

## Limits, by design

- The virtual WSS codec raises its interrupts through the DPMI host only. A
  real-mode game on the virtual WSS codec waits for an interrupt that never
  comes. Delivering it in real mode needs the slave PIC in the real-mode
  virtual PIC, which emulates one master input today.
- The 8237 emulation accepts the single and auto-initialize modes that
  Sound Blaster drivers program (49h, 59h, 45h, 55h). Demand and block modes
  set the fault byte.
- The virtual PIC keeps fixed priorities: the rotate and set-priority
  commands are accepted without effect, and the poll command reads the
  request register. ICW1 from a protected-mode program still faults it.
- The virtual mixer is a CT1745 on every model, and a DSP reset leaves the
  speaker on. Both are leniencies that games have relied on.
- A single-cycle command during an auto-initialize stream starts at once
  from the buffer start; the DSP would finish the block first. No game is
  known to use that stop method.
- DPMI host: a real-mode callback cannot be entered while another is active
  in the same client (status 14); software INT 08h to 0Fh and 70h to 77h
  from protected mode raise a general protection fault; LDT selectors must
  have RPL 3; the host image is mapped user-writable at linear E0000000h;
  a critical error raised inside the CD refill's own DOS call would end
  whichever PSP is current.
- With the virtual Sound Blaster on IRQ 7, a spurious IRQ 7 that arrives
  while a client is in a real-mode call still reaches its handler. The
  driver's trap hides the physical bit from the stubs.
- With no UMBs, the host's gateway and stack sit just above the installer
  image, which leaves a hole of about 19 KB after the driver stays resident.
  The driver's image would have to shrink before the host starts.
- The activation code shares its 9.5 KB with the DOS swap area and the unit
  table, which overwrite it after start; only the JemmEx backend's init,
  under 1 KB, stays resident as one-shot code. BUILDING.md has the sizes.
- The real-mode bridge only knows the IRQs it was told about: vectors a
  client points into UMB blocks are found at cleanup only when the UMB link
  is on.
- The `--verify-mix` build never counts the CD-only mix on a physical
  SB16 (0 calls while the output runs): that store path bypasses the
  harness. The ESS and SB Pro physical paths are covered.
- The clock trim is applied on the ES1868 and ES1878 only (mixer 40h
  identification 18h then 68h or 78h, and BAh bit 6 following writes;
  both data sheets in the reference library document the sequence and the
  bit, the ES1878's with the ADC offset adjust in the low bits, which
  the trim write leaves at zero).
  The ES1869's manual gives BAh as the left ADC offset adjust register
  and documents no clock trim, so its 69h code is refused on purpose; the
  ES688, ES1688, ES1887 and ES1888 document no trim either. All of them
  run the interpolating path.
- Descent 2 with HMI's "ESS 488/688" digital driver hung black and silent
  under the virtual ESS (real PC, then 86Box): the driver programs an ESS
  transfer count of 61441 bytes, odd, over a 4 KB buffer of 8-bit stereo
  and polls the DMA position, and the start path refused the block for
  not being whole frames before it looked at whether the block was longer
  than the buffer, which only means polling. Fixed: a block longer than
  the buffer skips the frame check. 86Box: the intro plays 122 s of audio
  matching the bare chip; SETUP's 8-bit test plays. Not yet on the real
  PC with the fix.
- Descent 2 on "ESS 488/688" then crackled about 40 times a second (real
  PC, recorded at the speakers with both cards ESS, full rate, Type F off
  and on; 86Box 36.7/s at 128 frames, 38.2/s at 256, mostly three output
  periods apart; the bare ES1688 1.4/s, the detector's floor on that
  audio). HMI's driver rewrites its buffer right up to the DMA count it
  polls, and the count ran one output period ahead of what was safe.
  Fixed (`ess-position`): the virtual ESS's polled count of an
  auto-initialised transfer is reported one period behind the mix.
  Replaced on `virtual-timing` by a count that follows the output clock
  (the frame being heard) for every model, never past the mix: Descent 2
  on the virtual ESS 0.9/s at 128 frames and 1.2/s at 256, 8-bit mono
  0.7/s, the SB16 setting 1.3/s as before. 86Box:
  1.0/s at 128 frames and 1.1/s at 256; one period ahead instead gives
  117/s. Only the virtual ESS's count read changes; the SB models and the
  interrupt timing do not. Why exactly one period is the safe margin is
  not understood from the code (`game_mix_frame` should already equal
  the read position). The Sound Blaster 16 setting of the same game is
  clean on 86Box with and without the change. Not yet on the real PC.
- The virtual ESS's B1h and B2h. The ES1868 data sheet makes bits 3:0
  read-only, decoding the IRQ (2/9 0000, 5 0101, 7 1010, 10 1111) and the
  DMA channel (0 0101, 1 1010, 3 1111). The ES1868F reads 1Ah after
  UNISOUND at IRQ 7 and DMA 1, keeps bits 3:0 through writes of 5Ah, DAh
  and 50h, and does not take bit 7 in B1h (DAh reads back 5Ah) while B2h
  does (ESSSTAT, 15 Oct 2026). The first fix (`ess-irq-bits`) put a two-bit
  code in bits 3:2 only, over a 50h base, and let games write bits 3:0.
  Fixed (`ess-registers`): bits 3:0 carry the data sheet's code and ignore
  writes, B1h bit 7 is dropped, and the reset value is 10h plus the code,
  as the chip reads. AUDIODRV.DIG reads them when its DIG.INI leaves IRQ
  or DMA at -1; ADRV688.DIG keeps bits 3:0 in its read-modify-write.
- The Miles ESS digital driver (AUDIODRV.DIG) tests the card with F2h:
  two F2h a few microseconds apart, then a spin with no port access until
  its interrupt count reads exactly 1, then F2h and a spin for 2, then F2h
  and a spin for 3. On the ES1868F each F2h raises its own interrupt
  11.7 to 14.2 us after the command, one after the other (F2TEST, 15 Oct
  2026). The virtual card raised each inside its own trap, the count went
  from none to two, and the driver found no card. Fixed (`miles-ess`): an
  F2h within 8 trapped accesses of the last one raised is held and raised
  at the next trapped access or output interrupt. Details, and the second
  fault this uncovered, in docs/miles-ess.md. The next step of the same
  test, the E2h DMA identification, matches the hardware: E2TEST (four
  arguments after a reset, one byte each by single-mode write DMA on
  channel 1) reads 40h 30h F3h 98h with the 8237 TC bit, and 40h through
  22Ah with the channel masked, on 86Box's SB16 and ES1688 and on the
  virtual SB16, SB Pro and ESS alike.
- The virtual ESS AudioDrive plays only: B8h with its direction bit
  (recording) is refused, and the ESPCM and ADPCM start commands, and the
  16-bit compatibility-mode commands 11h, 15h and 1Dh, are the SB Pro
  parser's refusals. Port 2xCh is the FIFO status since `ess-registers`
  (docs/ess-fifo.md). Of the mixer's ESS registers, the SB Pro registers
  and their extended-access twins (14h, 32h, 36h, 38h, 3Eh) act; the
  serial-mode and input registers (42h to 4Eh) are stored only. Its FM side is
  whatever sits at 388h, which the driver never traps: the real ESFM on a
  physical ESS, and that is why UCDDSET offers the model with one only.
- While the driver has stepped aside (no disc bound for CD audio, cards
  matching, the "always on" box clear in UCDDSET) there is no
  virtual card: a game set to the virtual WSS codec finds nothing, a game
  that needs a DPMI host finds none unless it brings its own, and the state
  changes only at a mount or an eject from the command line or UCDDPLAY.
  An MDM list counts as an audio disc when any member has audio tracks. A
  mount while a game runs does not switch, and a stepped-aside driver that
  fails to engage at a mount (the card did not start) sets bit 7 of the
  fault byte and leaves CD audio silent until the next mount.

## The author's releases

### UPA6: the author's Beta 0.9.4-a6 merged into our line (24 Oct 2026)

- What: the author's releases 0.9.3c to 0.9.4-a6 (19 commits after
  0.9.3b, our base) merged into count-position on the branch merge-a6.
  The fork's main carries his releases only (fast-forwarded to a6 on 24
  Oct).
- Rule for this merge (the owner, 24 Oct 2026): his fixes take precedence
  over ours. Where both sides fixed the same behaviour, his version is
  kept and ours removed; where ours does something his does not (the DSP
  4.13 identity and the command tables by model, the count position D1,
  the 512-frame ring, the interrupt counters, the virtual ESS, F14), ours
  is kept and fitted to his code. Where his behaviour disagrees with the
  documents or the CT2291's measurements, his is kept and the disagreement
  is written below as a row for later (mantra rule 7).
- Citation: the documents are silent on which implementation to keep;
  the owner's rule decides. Each behaviour's own citation stays with its row.
- Family: none: the whole driver, every engine.
- Baseline: count-position 32fb265; the author's a6 8252786.
- Trial merge (24 Oct): 36 files conflict, about 130 places, about 4,500
  lines in the markers; trap.asm 40 places, 1,558 lines.
- Room: the DPMI host at 32 frames is 65,251 bytes on count-position and
  62,417 on a6 (0.9.3b: 59,361); both sides' additions together come to
  about 68,300, over the 65,535 limit. Taking his version where both fixed
  the same thing gives some back; if it still does not fit, start-up code
  moves out of the resident segment as he moved the driver's command
  parser in a1 (the owner, 24 Oct).
- Testing: held (the owner, 24 Oct). The merge is built, not run.
- Room (built): the host could not stay in one 64 KB image (66,480 bytes
  merged: gateway 7,968, install code 3,323, protected 55,184). The install
  code (.scratch) now comes before the protected part, so it still runs in
  real mode below 64 KB while the protected part, which runs from XMS with
  32-bit offsets, ends above it; the driver reads the image in two parts
  (audio/resident_host_init.asm) and XMS is sized for the install code's
  tail copied with it. This is the start-up code moved out of the way, as
  the author moved the driver's command parser in a1 (the owner, 24 Oct).
- Built (24 Oct) [build]: --resident-audio at 32 frames (--no-refill-hint)
  and at 128, the plain build, and --virtual-ess all assemble with no
  warnings but the section-crossing notes the tree always had. UCDDHOST.BIN
  66,480 bytes, UCDD.EXE 65,080 (131,568 with the host). Not run anywhere
  (testing held).
- Lost for now, each to be put back on the author's code:
  - mix_run's fast loops and mix_verify (the 386 work; --verify-mix gone);
  - the ESS half-rate output (model 5 plays at full rate meanwhile);
  - our ADPCM engine (sb_adpcm.asm): auto-init ADPCM (1Fh, 7Dh, 7Fh) is
    unsupported, as in his;
  - the virtual ESS build's mixer hooks (it assembles; its sound is not
    checked);
  - the stray-EOI marks where his host now hands the EOI to the real-mode
    handler (F14's design): F14's known-bad games (Mortal Kombat Trilogy,
    Theme Hospital) must pass the sound check before any kit.
- F2 at 32 frames [read]: his ring is RING_PERIODS periods (3 by default),
  96 frames at 32, and his mix_catch_up mixes RING_PERIODS-1 periods ahead.
  output_clock reads within the ring, so a period interrupt late by more
  than about two periods (1.5 ms at 32 frames) aliases the clock again, as
  before 546b389; a larger ring would also mix the game's stream further
  ahead (F18). His default of 128 frames gives 384 frames (8.7 ms). For
  testing at 32: --audio-ring-periods up to 4 (build.py), up to 8 in
  layout.inc. The fix, for later: a ring size apart from the write-ahead.
- The driver's block for the host (24 Oct, found after the merge commit
  b3eb042) [read]: both sides had grown it from CDF3, the author to his
  CDF4 (his JemmEx fields at +20 and +22) and the fork to CDF8 (the disk
  IRQ mask at +20, then the stray EOI byte, the delivered byte, the fast
  ports and the model). The merge took his sb_patch.asm, so the driver sent
  his CDF4 and the host read our CDF4 field from it: the disk mask from his
  JemmEx field, and none of our later fields. Now CDF9: his CDF4 as it is,
  then our fields 4 bytes on; the host reads CDF9, and his CDF4 and older
  as he does (host/resident.asm, host/v86.asm, audio/sb_patch.asm).
- sb_patch.asm (24 Oct, found while isolating the step-aside branch)
  [read]: the merge took the author's file whole, and with it went three of
  ours besides the patch design his remix replaces: the delivered mark in
  sb_real_irq (our virtual PIC ends the game's interrupt only once it is
  delivered: without it the virtual interrupt stayed in service after a
  delivery through audio_irq's jump), the CLD in sb_patch (the remix runs
  from the port trap with the game's direction flag), and the step-aside
  check in sb_dos_vector. All three are back.
- Before any kit: regression list a at 32 frames, the sound check (with
  F14's games, Hexen, Descent), the CD mounts (an audio-only sheet, INDEX 02,
  a byte-order mark), UCDD.CFG from each older version (our 4 at 38 bytes,
  his 4 at 42, version 2 at 36), and the step-aside (dpmi_dormant moved to
  byte 10).
- The merge table, each place both sides changed (his = the author's a6,
  ours = count-position):

| Place | His (a6) | Ours (count-position) | Kept |
|---|---|---|---|
| host_emm.asm | trap list for EMM386 adds 08h, D0h | file removed with EMM386 support (600a528, 12 Oct) | ours: EMM386 support stays out (a design decision, not a fix; EMM386 cannot trap the 8237) |
| layout.inc, the ring | three periods, missed periods mixed (a6) | 512 frames, one period mixed ahead (546b389, F2) | his (same fault) |
| ports.inc | 08h, 0Ah-0Fh | 08h, 0Ah-0Ch, 0Dh-0Fh | his (the same ports) |
| sb_state.inc | record and remix state | single-cycle hold state | both |
| host_jemm.asm host_io_irq | the priority check while a client runs | delivery during a client's real-mode call | both (different paths) |
| mixer.asm, the game's FM level | fm_update with the FM fader (a6) | fm_update by card model (archive findings 19) | his (same behaviour) |
| mounted.asm, the play request's first fill | four times the request limit (a1) | CD_PLAY_FIRST (d5e08ba) | his (same behaviour) |
| mdm.asm | the mouse vector kept | the list's audio flag (step-aside) | both |
| config_file.asm | the FM fader's bound | the two option boxes' bounds | both |
| setup/screen.asm | box 22 rows | box 24 rows (Options, Detected) | ours (our rows; his layout has no conflict with it) |
| config.asm, UCDD.CFG | version 4: eleven keys, the FM level in the pad byte (42 bytes) | version 4: the disk IRQ in the pad byte, step-aside, fast DMA (38 bytes) | both, as version 5 (45 bytes): his record, then our three bytes; UCDDSET converts each older file by its size (setup/config_file.asm) |
| config.asm, the DSP version default | 4.05 | 4.13 (the CT2291), ESS 3.01 | ours (UCDDSET sets it by model in both) |
| guest_config.asm, the game volume | the PCM fader through sb_pcm_update | guest_scale at install | his, called after the virtual mixer reset |
| guest_config.asm, the EMM386 port list | translated | removed | ours (EMM386 stays out) |
| resident_init.asm, the ring's memory | two rings in one block, ring_place | one ring, a power of two, a block twice the size when it crosses a page | his, with our ESS half-size ring and the SB Pro's byte past the ring |
| resident_init.asm, the first fill | mix_fill | two silent halves and ring_fill | his; our counters' start tick kept |
| build.py | --audio-ring-periods, the default period 128 | our build options (32 frames by default) | both; his default period (128); testing still passes --audio-period-frames 32 |
| setup/blaster.asm, the BLASTER field bound | the field dropped with BP | the field dropped with field_start (audit 7) | his (same fix) |
| host/monitor.asm, the real-mode register copy | byte copy; TF and NT cleared | dword copy; TF cleared | ours' copy (the count is in dwords on our side), his flag mask |
| cue.asm, the start | QUOTE_ERROR | the CUE text in its own block (CUE_FAR) | both |
| cue.asm, a UTF-8 byte order mark | skipped (a1) | refused | his, on both text paths |
| pro_output.asm, the SB Pro priming wait | two BIOS ticks | 65535 port reads (audit 1) | his (same fix) |
| pro_output.asm, mono output | ES set to the ring | 1Ch auto-init on DSP 2.00 and later (archive findings 21) | both |
| setup.asm, Ctrl+Break | ignored (break_ignore) | a handler that keeps control | his; our INT 24h handler kept |
| setup.asm, messages | reworded | the mono tone and the 386 messages | both (his wording) |
| README.md, RELEASE-NOTES.md | his text | the fork's notes | both; the fork's notes say the merge is in |
| helper.asm, unmount by CUE name | his (a1) | ours | his (same fix) |
| helper.asm, the help text | short | long, with -status | his short text with our -status line; our status labels kept |
| helper.asm, arguments | a buffer in the second segment | the DOS save area | his |
| background.asm, the timer refill | a shared cd_refill_run, a read budget per tick, the wait for a whole DSP command, entry from the audio IRQ | 4 reads a pass; the MPU-401 line check | his; our line check kept on the tick |
| background.asm, the deferred refill | held while the virtual interrupt is in service | held only until the host delivers it (fca4b02, F14) | ours (his has the old check; ours is a fix his lacks), with his DSP wait |
| sb16.asm, the period handler | mix_catch_up from the DMA position | one slot after the playing one; late counters | his; our late counters kept (now against the period before the clock's), the virtual ESS FIFO service and profile marks kept |
| sb16.asm, ring_offset and ring_place | his ring arithmetic | the ESS half-rate ring | his, with the half rate added |
| sb16.asm, the output EOI | specific EOI | non-specific; the polled path (sb16_line_check) | his EOI, our polled path |
| sb16.asm, an interrupt not the card's | chained as an interrupt, ended if still in service | to the game's handler when the host reflected it | both: ours first, then his |
| mix.asm, the whole mixer | the sample fetch (sb_dma_sample: formats, memory above 1 MB, page wrap), interpolation at low rates, his fast paths, the record segment | our fast paths (mix_run, mix_verify), the ESS half rate, ADPCM by the firmware in the mixer, the virtual ESS's 16-bit data | his whole. Lost for now, to restore on his mixer: mix_run's 386 fast paths (--verify-mix removed with them), the ESS half-rate output, the virtual ESS build's mixer hooks |
| standby.asm, re-engaging | (none) | two silent halves and ring_fill | his mix_fill |
| sb_patch.asm, a block restarted or moved at its end | sb_remix over the record segment (a4) | the next half patched (sb_patch_base) | his; our hold of a stream's first interrupt (sb_single_hold) kept before virtual_irq_tick |
| irq.asm, virtual_irq_tick | the silence command's interrupt (80h) | the virtual MPU-401 refresh, the virtual ESS's own time | both |
| irq.asm, the end of a single-cycle block | ADPCM byte units | .controller_stop (the 8237's position and count), 91h and the warm flag, ADPCM by the firmware | ours with his ADPCM units; our ADPCM close dropped (his ADPCM) |
| irq.asm, virtual_pic_write | ICW words to the controller, special mask, set priority, the host's specific EOI, the host's EOI ownership (0.9.3c) | ICWs counted off, poll and read select, EOI forms with level and rotation bits, the stray EOI (F14), the delivered mark, the counters | his decode and host calls; ours for the forms his lacks (poll, level and rotation bits), the stray EOI, the delivered mark and the counters |
| host/interrupts.asm, the interrupt flag | interrupts-off regions run at full speed, marked with NT (a1) | more PUSHF/CLI patterns, a hashed site table, an armed region run once | his whole (the same area; ours tuned the stepping his replaces) |
| host/pic.asm, the client's controller commands | special mask, rotation and set priority, priority-ordered EOIs | ICW1 counted off, poll and read select, EOI forms with level and rotation bits, the plain-EOI forward | his decode with ours' forms his lacks and our plain forward |
| host/pic.asm and the chain to a real vector | the real handler owns the EOI (dpmi_real_eoi) | the host's EOI already sent, the handler's marked stray (F14) | his; our 0300h path (dpmi_pic_real_int) brought to his ownership model |
| host/dos.asm, a reflected hardware vector | the real handler owns the EOI | the handler's EOI marked stray when the host held the IRQ (17fe0e4, F14) | his |
| host/dos.asm, INT 2Fh in protected mode | 168Ah through dpmi_vendor_query (both client sizes); INT 33h 0Ch | 1686h answered 0; 168Ah for 16-bit clients | his 168Ah, our 1686h and INT 20h; INT 31h 0A00h stays on ours (dpmi_vendor_entry) |
| host/dos.asm, 32-bit DOS calls | the path and short-buffer calls translated; 51h/62h, 09h | (none) | his |
| host/dpmi.asm, INT 67h DE00h | VCPI kept for the host's own query (nested clients) | VCPI shown while stepped aside (dpmi_dormant) | both |
| host/dpmi.asm, the state block the driver shares | bytes 4-9: the real EOI owed, its priority, the pending entry, the refill flag | byte 4: dpmi_dormant | his layout; dpmi_dormant moved to byte 10 (audio/standby.asm writes it there) |
| host/dpmi.asm, a nested client's exit and start | the stack blocks freed; the parent's descriptors, callbacks and vectors inherited | the nested PIC restored; exception-chained cleared; the parents' callback slots kept off limits | his inheritance and frees, our PIC restore and exception flag; our callback slot rule dropped (his children share the parent's callbacks) |
| host/dpmi.asm, the client's SS | 1Fh | DPMI_CLIENT_SS (97h: LDT 0-15 kept for 000Dh, D-11/D-12) | ours, after his bridge update |
| host/dpmi.asm, 0400h's processor type | dpmi_cpu, detected at start | dpmi_cpu_type | his |
| host/dpmi.asm, the armed region | his inline check | dpmi_irq_waiting, a region run once before stepping | his; dpmi_irq_waiting kept for our STI-shadow skip (9e992c5) |
| host/locked.asm, the locked stacks | LDT 6 and 7, 32 KB (eight levels, a4), 16-bit for 16-bit clients | LDT 21 and 22 (0-15 kept for 000Dh), 16 KB, 16-bit for 16-bit clients (D-15) | our slots, his size |
| host/locked.asm, deliveries | hardware and software forms (the interrupted registers kept for hardware) | the delivered mark; INT 1Ch, 23h, 24h keeping the virtual IF; the bridge's carry | his forms; our reflected deliveries as his software form; our delivered mark and carry kept |
| host/resident.asm, the driver's CDF block | CDF4 read as CDF3 | CDF4 to CDF8 (disk IRQ mask, stray EOI, delivered mark, fast ports, virtual model) | ours (the driver sends CDF8) |
| host/resident.asm, the retrace refill window | ends at 384 frames; the client-level check gone | ends one period past 128; an almost empty queue does not wait | his |
| host/resident.asm, wide port access | split into bytes, as the ISA bus does (a3) | word accesses other than the mixer's refused | his |
| host/resident.asm, the cheapest virtual card ports | to the driver | answered in the host (CDF7, 1012c98) | ours |
| driver.asm, request and IOCTL lengths | ignored, as drives do (a2, a3) | length 0 accepted for IOCTL and headers | his (same fix) |
| driver.asm, IOCTL input | the location code no longer sent to the audio driver (a1) | the CHANGED state kept until the redirector rereads the disc | both |
| driver.asm, eject | an MDM set keeps the set and ejects the current disc (a1) | eject allowed while the driver's own audio is bound | both |
| driver.asm, READ LONG | Red Book addresses (a1) | Red Book addresses with field checks; raw mode on whole-sector images (M-3); CHANGED seen | his addresses; our raw mode and CHANGED |
| driver.asm, the ISO header | a larger volume clamped; nonstandard root record names (a2) | the same two (2b2ee60, the clamp) | his (same fixes) |
| host/bridge.asm, real-mode software interrupts to protected mode | INT 1Ch (0.9.4: the BIOS timer callback) | INT 1Ch, 23h and 24h (DPMI 0.9 2.4.2; INT 23h's carry back to DOS) | his for INT 1Ch; ours for INT 23h and 24h; the entry dispatch sends each to its path |
| host/bridge.asm, the IRQ stubs | a chained IRQ passed once; IRQ 0 and 1 handed to the real chain when owned | disk controller IRQs straight to real mode; a spurious IRQ 7 or 15 dropped | both |
| trap.asm, output_clock | the clock on a ring of any period count | count pairs in one JemmEx call (IRQCOST), the power-of-two ring | his arithmetic, our count pairs |
| trap.asm, the trap entry | its own stack when a game's is short (a6); the port and value kept for the refill's DSP wait | profile marks, the F2h service, the MPU-401 line check | both |
| trap.asm, a word read of the mixer ports | .wide_read (a2) | the virtual ESS's word port | both |
| trap.asm, DSP reset | the silence and pending-DMA states cleared | the firmware's cold and warm start (SBG) | both |
| trap.asm and sb_mixer.asm, mixer writes | inline, 81h selecting the 16-bit DMA channel, the FM pair to fm_update | the CT1745 by model (sb_mixer.asm), 80h-82h read only | ours by model, with his 81h write added (the CT2291's 81h is writable, F12) |
| trap.asm, the 8237 mode register | demand mode as single (0.9.4) | demand and block as single, cascade refused (8237A data sheet) | ours (the same result for demand mode) |
| trap.asm, master clear and all-mask | his, through dma_output_channel (a3) | ours, through dma_ring_controller | his; our command register (port 08h) and our unmask follow-ups (the identify release, the WSS input) kept |
| trap.asm, the DSP command decode | a chain of compares with his additions | the table by model from the firmware (4.13, 3.02, 2.01) | ours, with his additions in it: 00h ignored, 45h and 47h (his handlers), single-cycle ADPCM taken before the table to his start |
| trap.asm, ADPCM | single-cycle: converted to PCM in his mixer (a3); auto-init not played | single-cycle and auto-init by the firmware's engine (sb_adpcm.asm) | his; sb_adpcm.asm removed; 1Fh, 7Dh, 7Fh now unsupported, as in his |
| trap.asm, the legacy start | ADPCM played mono | input and output, stereo by the mixer switch and A8h (SBG) | ours with his ADPCM mono |
| trap.asm, the SB16 mode byte | reserved bits ignored (Team F1) | reserved bits refused | his |
| trap.asm and irq.asm, 80h silence | a deadline in output periods (a2) | an end frame from the output clock | his deadline, raised through our virtual_dsp_raise; our silence state removed (the SB Pro status bit reads his) |
| trap.asm, a start on a masked channel | waits for the unmask and replays (0.9.4, F5's case) | refused (F5 open) | his, in our handler form |
| trap.asm, block and buffer sizes | short blocks of one period, buffers to 64 KB (a3) | 512 bytes to 32 KB; a block longer than its buffer need not be whole frames (HMI's ESS driver) | his sizes, our rule for a block longer than its buffer |
| trap.asm, an 8-bit block past its 64 KB page | wraps to the page start, as the address counter does (a6) | refused | his |
| trap.asm, a DMA buffer above 1 MB | every format, single-cycle and auto-init (a2) | 8-bit mono single-cycle only | his |
| trap.asm, the transfer's source address | pending_source_segment and offset (page wrap, memory above 1 MB) | from the block's address; our ADPCM engine's first fetch | his |
| trap.asm, the 3.2 kHz filter between blocks | cleared at each start | kept when a block follows a filtered one (archive findings 4, the click) | ours |
| trap.asm, DMA status and other controller reads | TC cleared on read, the request bit for a waiting start; 0Bh, 0Dh, 0Fh read from the controller | the ring's channel hidden, the TC from the emulation | his, with our ring hiding |
| trap.asm, the mixer index port read | the index on every model (Hexen, a2) | FFh on the SB16, the index on the SB Pro | his (the SB 2.0 still FFh) |
| trap.asm, the DSP write status | one read in eight busy (a3) | busy in reset, high speed and while a string reply waits; the other bits by model | both: ours' conditions, then his one read in eight (F13 still open: the card's pattern differs) |
| trap.asm, the mixer data read | mixer_read | virtual_mixer_read by model | ours |
| trap.asm, the trap's exit | the waiting start replayed | the queued single-cycle command started (the guide's queue) | both |
| trap.asm, data | his ADPCM tables, the trap's own 512-byte stack | our DSP state | both |
- Evidence state (24 Oct 2026): built, not run; no emulator claim and no ledger entry; prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

## The count and the block interrupt

### F8: the count short of the boundary at an auto-init block interrupt (23 Oct 2026)

- Symptom: the CT2291's 8237 count sits on the block's boundary at every
  block interrupt; through uCDD it was about 7Dh short (hardware: HWKIT,
  19 Oct, D7 and D9 at 128 frames; F8 on `sound-engine-library`). In 86Box
  at 32 frames (irq-batch, regression r32ib) every auto-init case of SBT16
  reads the count short of the boundary in each of its first eight block
  interrupts, by 8 to 122 units, about one to two output periods; every
  single-cycle case reads it on the boundary.
- Citation: vsb-spec 7.8 (one position, the card's fetch point: the count
  moves sample by sample, never passes what uCDD has taken, never moves back
  within a lap, and the block interrupt comes when that position crosses a
  block's end); 8237A.txt:253-256; SBG:1590; ct2291.md.
- Family: none: the virtual card's count and its auto-init block interrupt,
  under every engine. Surveyed: DMX (mixes one block ahead of the count,
  F18), HMI (writes up to the count), LucasArts' iMUSE (F2), Miles
  (auto-init half-buffer interrupts), others (MIDAS, DSMI).
- Baseline: irq-batch at 32 frames (r32ib) and the bare cards of the same
  regression.
- Reproducer: rsum's count at the block interrupt (ucdd-bench 00ce121):
  fails r32ib and r32d9 in every auto-init case; passes the bare cards in
  all 40 cases of both runs (L4).
- Cause [read]: for auto-init the block interrupt follows the mix
  (virtual_irq_tick through game_elapsed, which returns game_mix_frame, what
  uCDD has taken), while the count follows the output clock (trap.asm
  .dma_read: the smaller of the clock and the mix). Two positions one to two
  periods apart: at the interrupt the count is that far short.
- Hypothesis: one position for auto-init, the output clock plus one period,
  never past the mix and never back within the transfer. game_elapsed
  returns it, so the count, the block interrupt, the current block of DAh
  and D9h, and the pause snapshot all use it; virtual_irq_tick takes the
  clock its caller has just read. Single-cycle stays as it is: its count
  already sits on the boundary at the interrupt (the transfer is finished in
  the virtual card's state when the interrupt is raised), and its interrupt
  must come once the mix has taken the block's end, or a game that restarts
  from its handler misses sb_patch's window (one period, the write-ahead)
  and the chain gets a gap [read].
- Expected: the count at each auto-init interrupt on the boundary or up to
  about a period past; auto-init interrupts about one period later than
  now; the count nearer what is taken (DMX's margin, F18); DAh ends the
  block the position is in, and when the mix has already taken past that
  block's end, up to one period of the next block plays.
- Plan: 7ed5820d (151 runs: 29 probes, 122 recordings, about 220 min).
  Blocked: F2TEST (no verdict against a run without uCDD yet) and DMACNT's
  verdict (the CT2291's numbers).
- Result (09ddd5c, built as the hypothesis says) [86Box]: regression list a
  at 32 frames, r32cp against r32ib: every auto-init case now reads the
  count on the boundary or up to one period past it at each of its first
  eight block interrupts (S0 2-12 units, a period being 16; S5 6-28 of 64;
  L7 7-8 of 8); single-cycle on the boundary as before; everything else as
  irq-batch, including the open interrupt-count shortfall in S5, L2, L3 and
  L5 (86Box at 32-frame rates). Sound check on the SB16 at 32 frames (cp32):
  as irq-batch, eight pass; Jill (F17, on time 0.44: D9 read 0.44, D7 0.42,
  irq-batch 0.01) and Dark Forces (speed 1.05, 84 steps back; irq-batch 78)
  fail as before, so D1 does not touch Dark Forces' fault. Driver 16 bytes
  smaller.
- Not run, and why: of plan 7ed5820d, the family survey's 60 game runs
  (their runner and judge are not rebuilt; REBUILD.md), the sound check on
  the virtual SB Pro and SB 2.0 (no references yet), Kyrandia (parked),
  SBQUEUE, E2TEST, SADUMP and ADPCM (not rebuilt). The commit cites what ran.
- Seen in passing, not D1's: after a DSP reset ends a high-speed transfer
  the bare card's count stops mid-block (L3 0073h, L4 0222h) and the
  virtual card's reads the full count (07FFh, 0FFFh), on irq-batch too; the
  mask case is DMAMASK below.
- Hardware: not yet (the PC runs irq-batch; a kit after the deeper ring or
  with it).
- Evidence state (24 Oct 2026): the emulator claim predates the ledger; re-prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

### F2, the ring: a late period interrupt aliases the output clock (24 Oct 2026)

- Symptom: F2 (on `sound-engine-library`): the polled count stepped back
  in six games. Hexen's trace [trace, 20 Oct]: the count climbs and falls
  back two output periods every fourth read, with no block interrupt
  between, cycling inside a two-period window.
- Cause [read]: output_clock takes the period from [periods] and the
  position within it from the DMA count, and the ring holds two periods. A
  period interrupt more than one period late leaves the card two or more
  periods past [periods]; the half the DMA is in then names the wrong
  period, and the clock reads two periods back. The handler's resync then
  sets [periods] two periods short: the next mix frames lie two periods
  behind, so the game's stream is mixed again from there (heard as a
  repeat), and the count's position (F8, since 09ddd5c) is held until the
  mix passes it again.
- Citation: vsb-spec 7.8 (the count never moves back within a lap); the
  physical ring's size is the driver's own choice, about which the
  documents say nothing; the 8237 auto-initialises over any length.
- Family: none: the output clock, under every engine.
- Baseline: count-position 09ddd5c at 32 frames (r32cp, cp32).
- Reproducer: none in 86Box. CLIGAP's holds (2 and 4 ms, 400 each) against
  idle steps in one boot: 86Box's own rate moves 5% between two idle steps,
  more than the effect, and a 4 ms hold gives a whole-period late only about
  half the time (runs gapd1a, gapd1b). On the PC, PLKIT B4 (period-late, 32
  frames, the CT2291) lost about 66 periods against the ticks over forty 4 ms
  holds: either this alias or the card stopping unacknowledged (M3). The
  fix stands on reading in 86Box; the next kit repeats B4 on it: the alias
  predicts no periods lost, M3 the same loss as before.
- Hypothesis: a ring of 512 frames (16 periods at 32 frames, 8 at 64, 4 at
  128, 2 at 256 as today); output_clock takes the position modulo the whole
  ring, so a late interrupt is read right up to 15 periods (10.9 ms) at 32
  frames; the handler refills the slot after the one playing. Mixing stays
  one period ahead: no added latency. Two periods a build can keep the old
  form (the same arithmetic at two).
- Paths to check (L2): output_clock's 15 callers (the meaning unchanged:
  an absolute frame); the slot pick at .acknowledged (joined from the SB16,
  SB Pro, WSS and ESS paths); the SB Pro's, SB 2.0's, WSS's and ESS's DMA
  set-up (all already written as the whole ring and one period); the
  install and audio_engage, which mixed two silent periods into a
  two-period ring (the rest of a larger ring now gets them copied on).
- Result (546b389) [86Box]: a reproducer turned up after this row was
  written. UCDD -STATUS around CLIGAP holds: idle, the ring counts 75.8 and
  75.4 periods a BIOS tick against the nominal 75.69, where D1 counted 69.3
  and 72.7 (4-8% short and unsteady); 2 and 4 ms holds now each count once
  as a whole-period late (558 and 586 in 400 holds, D1 193 and 303). So in
  86Box the two-period ring lost periods to aliasing unseen, and that, not
  86Box, made uCDD's virtual card about 5% slow there since 22 Oct (the
  bench's note blamed the emulator: corrected, L1). Regression r32rg against
  r32cp: every SBT16 case now within the bare cards' interrupt count, rates
  within about 1.5% of the bare card; the count at the interrupt as D1.
  Sound check rg32: as D1 (Hexen's on-time drops to about 0.6 in some runs
  of both builds: an audiocmp weakness, below).
- Merged away (24 Oct, UPA6): the author's three-period ring replaces this
  one; at 32 frames the alias returns for interrupts over about two periods
  late (UPA6).
- Not fixed by the ring (24 Oct, found reading the author's Beta 0.9.4-a6,
  which mixes the missed periods two periods ahead) [read]: the sound
  during a hold. The handler still mixes one slot ahead, so during a hold
  of a whole period or more the card plays slots not refilled this lap:
  sound from one ring ago (11.6 ms at 32 frames), as the two-period ring
  did. The ring fixed the clock and the count, not this. Covering a hold
  needs sound mixed before it starts (write-ahead, which is latency), and
  mixing the game's stream further ahead takes its samples earlier than a
  card fetches them (F18). Open; it belongs with the period comparison.
- Not run: the physical SB Pro, SB 2.0, WSS and ESS paths (reading only:
  their DMA is set as the whole ring and one period). See PHYSPRO.
- Hardware: the kit repeats PLKIT's B4 (forty 4 ms holds): the alias
  predicts no periods lost against the ticks, M3 (the card stopping
  unacknowledged) the same loss as on period-late.
- Evidence state (24 Oct 2026): the emulator claim predates the ledger; re-prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

### PHYSPRO: uCDD over a physical SB Pro gives no virtual interrupts in 86Box (found 24 Oct 2026, open)

- Symptom [86Box]: with 86Box's Sound Blaster Pro v2 as the physical card
  (IRQ 5, DMA 1) and the virtual SB Pro on IRQ 7, SBT16 through uCDD gets a
  few interrupts and stops (1Ch at 22050 Hz: D7 17 in 777 ms, D9 6, D1 5,
  the ring 1, all at 32 frames), then none in the next three cases; at 128
  and 256 frames none at all (D7 at 128 too, the build the PC ran for days
  on the SB16). Install reports no error.
- Not known: whether it is the bench's set-up (the physical and the
  virtual card both on DMA 1) or the driver's SB Pro output path. The PC
  has the SB16, so no hardware result says either way.
- Rule: every Creative card must work as the physical card (CONTEXT.md hard
  rules). Next: the same with the virtual card on another DMA channel and
  on the SB16 model, then the pro_output path read against the SB Pro's
  documents.

### Seen in passing (24 Oct 2026, not yet rows)

- After a DSP reset ends a high-speed transfer the bare card's count stops
  mid-block (SBT16 L3 0073h, L4 0222h) and the virtual card's reads the
  full count (07FFh, 0FFFh), on irq-batch, D1 and the ring.
- The sound check's on-time for Hexen is bimodal on this bench: 0.99-1.00
  or 0.60-0.61 on D1 and on the ring alike. audiocmp's strong matches
  (r > 0.85) lock onto a repetition of the same sound about 0.43 s away, just
  past its 0.4 s tolerance (bench runs rg32, rg32c, cp32b; the wave pieces
  themselves unchanged). An instrument fault, for the bench.

### DMAMASK: a masked channel does not stall the virtual transfer (found 23 Oct 2026, open)

- Symptom [86Box]: SBT16 C6 00 22050 M masks the 8-bit channel for 100 ms
  after the second block interrupt. On the bare card the transfer stalls
  and the third interrupt comes 137 to 142 ms after the second, on the
  boundary. Through uCDD it comes mid-block and at no fixed time: 111.7 ms
  after the first with the count at 029Ah (irq-batch, r32ib-001), 172.3 ms
  with 05F7h (D9, r32d9-001). The regression's M check asks only whether the
  transfer resumes, so it passed.
- Citation: the 8237 services no request on a masked channel (8237A data
  sheet, the mask register), so the DSP's transfer waits; vsb-spec says
  nothing of a mask during a transfer yet.
- Family: none (the virtual 8237).
- Cause: not found. A guess [read]: the stream's position is worked out
  from the output frame (mix.asm, game_elapsed), and nothing re-bases it at
  the unmask as .resume does after D4h.
- Next: its own change loop after F8; rsum's M case to judge the third
  interrupt's time and count.
- Now CAND-20 (28 Oct 2026, Project A): T2.EXE DMAMASK reproduces it on
  the pinned C2 (plan 3b9b90c9 `fail: 10`; C0 d34e05da `pass: 10`) and on
  a1 (f8c012c0 `fail: 10`): the count runs on while masked and the
  interrupt comes at the unmask. This row's text stays as it was (rule 7).

### DYNAREC: the sound check fails with 86Box's recompiler off (found 24 Oct 2026, open)

- Symptom [86Box]: count-position (546b389, build_32_t2), the SB16 sound
  check (plan cdee6f75, 10 games), 3 runs with the recompiler off
  (t3soff1-3) and 3 with it on (t3son1-3), the same binaries. On time:

  | game | off 1, 2, 3 | on 1, 2, 3 | control |
  |---|---|---|---|
  | MKTRIL | 0.31 0.31 0.32 FAIL x3 | 1.00 1.00 1.00 PASS x3 | 1.00 |
  | THEMHOSP | 1.00 1.00 1.00 PASS x3 | 1.00 1.00 1.00 PASS x3 | 1.00 |
  | DESCENT | 0.34 F, 0.62 P, 0.66 P | 0.67 P, 0.51 F, 0.76 P | 0.82 |
  | HEXENBEY | 0.54 0.78 0.73 FAIL x3 | 1.00 1.00 1.00 PASS x3 | 1.00 |
  | DUKE3D | 0.18 0.27 0.23 FAIL x3 (speed 1.18-1.24) | 0.98 0.97 0.97 PASS x3 | 0.99 |
  | XCOMUF | 0.64 F, 0.68 P, 0.67 P | 0.67 0.65 0.83 PASS x3 | 0.85 |
  | GK1 | 0.25 0.20 0.32 FAIL x3 (speed 1.28-1.36) | 0.90 0.90 0.94 PASS x3 | 0.82 |
  | JILLJUNG | 0.04 0.16 0.35 FAIL x3 | 0.14 0.03 0.43 FAIL x3 | 0.98 |
  | SWDFORC | 0.06 0.09 0.21 FAIL x3 (speed 1.08-1.11) | 0.61 0.63 0.65 FAIL x3 (speed 1.05) | 1.00 |
  | SSTRDUST | 0.07 0.05 0.06 FAIL x3 (speed 1.47-1.54) | 1.00 1.00 1.00 PASS x3 | 1.00 |

  Verdicts disagree on 6 games (MKTRIL, HEXENBEY, DUKE3D, GK1, SSTRDUST,
  XCOMUF in one run); SWDFORC fails in both sets with on time apart
  (0.06-0.21 off, 0.61-0.65 on); JILLJUNG fails in both with overlapping
  numbers; DESCENT is mixed in both.
- Measured [86Box]: 86Box's own speed readout in the screenshots at 20, 50
  and 80 s. Recompiler on: 100% in every shot read. Off: GK1 59-79%,
  SSTRDUST 62-73% after its first shot, SWDFORC 75-90%, MKTRIL 87-100%,
  JILLJUNG 83-101%, XCOMUF 90-101%, HEXENBEY 95-102%, THEMHOSP 91-104%,
  DESCENT 100%; DUKE3D not read (its window crops wrong). With the
  recompiler off the interpreter does not hold a Pentium MMX 233 at real
  time on this host in several games, and the recording is in host time.
  This does not account for every row: MKTRIL reads 87-100% and plays at
  0.31.
- Not measured: the control (the bare card, no uCDD) with the recompiler
  off. The stored references and controls (sndref/sb16) predate the rule
  and do not record the recompiler, so the off set compares uCDD with the
  recompiler off against a bare card that was most likely recorded with it
  on. Until a recompiler-off
  control is recorded, the difference is "the recompiler", nothing more
  (tightening r3, T3).
- Measured since (25 Oct 2026, the owner's answer to T3) [86Box]: the old
  references and controls were recorded with the recompiler on (all 20
  runs' 86box.cfg: `cpu_use_dynarec = 1`; kept as comparisons in
  sndref/sb16_dynarec_on). New ones recorded with it off, a reference and
  three controls per game (sndref/sb16; all 40 runs `cpu_use_dynarec =
  0`). The new reference against the old, on time: THEMHOSP 1.00,
  HEXENBEY 1.00, DESCENT 0.80, JILLJUNG 0.71 agree; MKTRIL 0.21 and DUKE3D
  0.59 (speed 0.84, 0.82), XCOMUF 0.44, SWDFORC 0.25 and SSTRDUST 0.11 (the
  moment 18.6 and 19.8 s apart) and GK1 0.00 do not. With the recompiler
  off the bare card plays 6 of the 10 moments differently, so the off set
  above was judged against references of the other mode.
- T3's recordings judged again against the new references (sndreg's rules
  on the mean of three controls; an analysis, not in the ledger): off 15
  PASS, 6 FAIL, 9 WEAK (above: 7 PASS, 23 FAIL); on, now against the other
  mode, 7 PASS, 14 FAIL, 9 WEAK (above: 23 PASS, 7 FAIL). The reference's
  mode decides most of the table. Still failing with the recompiler off:
  MKTRIL 2 of 3 (on time 0.37 and 0.41, speed 0.92 and 0.94; its controls
  0.80-0.94), XCOMUF 2 of 3 (0.57 and 0.59 against a line at 0.68; uCDD's
  runs sit about 4 s early in both modes, the controls at 0), DUKE3D 1
  (0.76 against 0.79), SWDFORC 1 (0.52 at its line; its own third control
  reads 0.44). Open: the next sound check through the runners against
  these references decides.
- WEAK with the recompiler off (the controls' mean on time below 0.6):
  GK1 0.00 (its 14:28 window is a quiet passage in the reference and all
  three controls alike, loudness about 30-340 against about 1000 from 33 s
  on, too quiet for audiocmp to match: the window wants moving for this
  mode), JILLJUNG 0.37 (0.76, 0.05, 0.30), SSTRDUST 0.46 (0.33, 0.60,
  0.44). Nothing is judged against them.
- L4 with the recompiler off: D7 (vcpich build_32) FAILS THEMHOSP (speed
  3.15, on time 0.01) and PASSES MKTRIL in 3 runs of 3 (on time 0.74,
  0.69, 0.73, speed 0.98-1.00), where on 22 Oct with the recompiler on it
  failed MKT at speed 2.38. count-position, with F14 fixed, fails MKTRIL 2
  of 3 in the same mode. MKTRIL does not separate the known-bad from the
  fixed build with the recompiler off; THEMHOSP does. Until that is
  explained, MKTRIL is not a trusted check in this mode (L4); the cause
  (F14 not showing in MKT's moment under the interpreter, or the check
  missing it) is not known.
- List a in the same runs (t3aoff1-3, t3aon1-3): 50 counters, none apart
  beyond the run-to-run spread; one verdict differs, 004 virtual SB 2.0 L2
  (130 interrupts in all six runs) DIFF in off 1 and 2, because the bare
  card read 139 there and 138 elsewhere (rsum's 6% edge; the T2 finding).
- Pictures: runs/sr_cdee6f75-NNN_sb16_GAME_off1..3 and _on1..3 (audiocmp/
  map_wave.png, map_band.png, mix.png; shot_*.png).
- Rule: evidence runs stay recompiler-off whatever this row finds
  (the bench's CLAUDE.md). Consequence: the sound check cannot judge uCDD with
  the recompiler off until the references and controls are re-recorded
  with it off, or the bench runs the guest at real time.
- The bare card's own jitter (the owner, 25 Oct 2026): 86Box's bare SB 2.0
  gives 137 to 139 interrupts in SBT16 L2 from run to run, recompiler on
  or off, so one bare-card run against rsum's 6% decides a verdict by its
  jitter (HSPEED). Controls are taken as the mean of three runs: the sound
  check's references since 25 Oct (sndreg: three controls, judged on their
  mean); list a's bare-card rows by the mean of three runs where three
  exist (HANDOFF, T3).

### HSPEED: the virtual SB 2.0's high-speed single-cycle 91h at E9h gives 6% fewer interrupts (candidate, found 24 Oct 2026, open)

- Symptom [86Box]: SBT16-legacy case L2 (`SBT16 91 00 44100`: 91h, 8-bit
  high-speed single-cycle, time constant E9h), count-position 546b389 at 32
  frames, plan 45bc14ec. Virtual SB 2.0 (row 004): 130 interrupts in all
  six T3 runs (off 130 130 130, on 131 131 130). 86Box's bare SB 2.0 (row
  006): off 139 139 138, on 138 138 138; mean of the three off runs 138.7.
  130 is 6.3% short of the mean: FAIL by rsum's 6%, which stays (the owner,
  25 Oct 2026). The virtual SB Pro in the same case: 130 131 131 / 131 130
  130 against the bare Pro's 138 138 138 / 137 138 138 (5.3%, inside the
  tolerance; T2's repeat had it at 130 against 139). The auto-init form at
  the same rate (L3, 90h): virtual 135-136 against 138-139 (about 2%).
- Reference: the CT2291 (sound-engine-library docs/sound-engines/ct2291.md,
  measured 19 Oct 2026 [hw]). Rate: E9h plays at 43383 Hz, 0.2% under
  1000000/(256-E9h) = 43478 Hz, which 86Box's bare card plays exactly; so
  the real card would give about 0.2% fewer interrupts than the bare card
  here, not 6%. Block end: 91h with 64 bytes at E9h reaches the handler in
  1.52 ms on the card and 3.55 ms on the virtual card (D7, 128 frames).
- Already in the notes (findings.md, sound-engine-library): F7 (the virtual
  card plays E9h as 44100, 1.6% fast) and F11 (short transfers end at the
  virtual card's next output period, not within a sample). Neither has a
  row here or a fix.
- Citation: SBG:1345-1351 (high-speed single-cycle: the DSP takes no
  commands during the transfer and leaves high-speed mode at its end) and
  SBG:1714 (the 8-bit mono high-speed single-cycle steps). The documents
  say nothing of how soon the block ends after its last byte: silent; the
  CT2291's measurements decide (mantra rule 1).
- Hypothesis (not tested): each single-cycle block ends at the next 32-frame
  output period (F11) and the restart waits for another, about 1.4 ms lost
  per block, which at L2's block length is the 6%; the auto-init form loses
  only the first.
- Evidence: emulator (plan 45bc14ec, rows 004 and 006; T3 runs t3aoff1-3,
  dynarec off). Hardware: UNCONFIRMED at 32 frames (the 19 Oct numbers are
  D7 at 128 frames). Next: the same case on the CT2291 through the pinned
  build; F11's own row.

### ESSRATE: an untrimmed ESS's output rate is 44194 Hz in the README and 44192 Hz in the code (found 25 Oct 2026, open)

- Found [reading], 25 Oct 2026, while writing Project A's Tier 0
  resampler cases (A1), at the pinned build count-position 546b389:
  README.md, ESS AudioDrive paragraph ("other ESS chips run at the rate
  their data sheets give, 44194 Hz"; RELEASE-NOTES, fork section: "every
  ESS ran at 44194 Hz") against src/audio/wss_output.asm, `ESS_RATE equ
  44192`, which sets output_rate, cd_step and cd_step_remainder for the ESS
  path.
- Which is the chip's: not settled here. The ESS data sheets in the library
  (ES1888 and the others under Sound Cards/ESS AudioDrive) give the rate
  formula; they are to be read when the ESS is unparked.
- Effect: the resampler's step is set against 44192; if the chip takes
  44194 samples a second, the disc audio plays 45 ppm fast (0.0045 %, the
  pitch high), far below any audible or 0.5 % pitch threshold. The README
  and the code should still say one number.
- Hypothesis (labelled, not tested): the same clock rounded two ways.
- Not tested: the ESS is parked (the owner, 25 Oct 2026, Project A question
  7: it stays parked); the resampler's pitch is NOT-UNIT-TESTABLE (A1), and
  A3's pitch case (t2x-13) covers the SB Pro and SB 2.0 only.
- Evidence: reading. Hardware: UNCONFIRMED. Under Project A's freeze: a
  row, never a fix.

### CAND-1 Tier 0, T0-CUE-I02: a CUE sheet with INDEX 02 or higher is refused (found 25 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; C1 hash UCDD.EXE f8d8ec5e; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_CDROM, FAIL 10/10 (Tier 0; the template's 3/3 is the sweep's).
Cell: none (Tier 0: cue.asm's prepare_image included unchanged, no game), scope not applicable until A4's image audit counts the library's sheets with INDEX 02.
Affected: not known (A4). Controls: C0, C1 not applicable (Tier 0 runs the module, not the driver).
Observed: T0.TXT `FAIL I02 +carry got 00000001 want 00000000` (prepare_image returns carry: the sheet is refused) in all ten runs (bdae96f1-161 to -170, folders t0c-161 to t0c-170); plan bdae96f1. Expected: the sheet mounts and index 2 is ignored for positioning (README Images, the specification uCDD implements, as the owner read it, 25 Oct 2026, Project A question 6).
Trace: by reading, src/cue.asm:360-361 at the pinned SHA (`cmp ax, 1` / `ja cue_bad`): any INDEX number above 1 refuses the whole sheet. Minimal reproduction: `T0CUE.COM I02` (matrix T0-CUE-I02; bench dos/src/t0/t0cue.asm).
Hypothesis (labelled, not tested): the fix exists and is the author's: Beta 0.9.4-a1 (his a8b57d4, 19 Oct 2026; RELEASE-NOTES "CUE files with a UTF-8 byte-order mark or with INDEX 02 and higher now mount"), on merge-a6 src/cue.asm:385-390 ("Check and ignore an index after INDEX 01"), built, not run; by the merging rule his version is the one kept. Evidence: emulator (plan bdae96f1), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: src/cue.asm unchanged; no release note names INDEX 02)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T0-CUE-I02-A1 (T0CUEA1.COM, the Tier 0 program assembled against a1's src/cue.asm), plan ec2be24b `pass: 10` (T0.TXT `PASS I02` in every run). Label (rule 7: the old, CANDIDATE_UCDD_CDROM against the pinned build): the fork line lacks the upstream fix: the author's 0.9.4-a1 note (RELEASE-NOTES.md:124 at c5531c8, quoted in the Hypothesis); moved to B's backlog. Evidence: emulator (plans bdae96f1, ec2be24b), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T0-CUE-I02-A2 `pass: 10` (0f027f1c-001 to 010), harness retakes not counted. The same result and the same lines as a1.

### CAND-2 Tier 0, T0-CUE-BOM: a CUE sheet that starts with a UTF-8 byte order mark is refused (found 25 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; C1 hash UCDD.EXE f8d8ec5e; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_CDROM, FAIL 10/10 (Tier 0; the template's 3/3 is the sweep's).
Cell: none (Tier 0: cue.asm's prepare_image included unchanged, no game), scope not applicable until A4's image audit counts the library's sheets with a byte order mark.
Affected: not known (A4). Controls: C0, C1 not applicable (Tier 0 runs the module, not the driver).
Observed: T0.TXT `FAIL BOM +carry got 00000001 want 00000000` (refused) in all ten runs (bdae96f1-181 to -190, folders t0c-181 to t0c-190); plan bdae96f1; the same sheet without the mark (T0-CUE-M1R) mounts in every run. Expected: the sheet mounts (README Images, as the owner read it, 25 Oct 2026, Project A question 6).
Trace: by reading, src/cue.asm:162-197 at the pinned SHA: the first token of each line is matched against the keywords; with EF BB BF before FILE it matches none and the parser takes `jmp cue_bad` (line 197). Minimal reproduction: `T0CUE.COM BOM` (matrix T0-CUE-BOM).
Hypothesis (labelled, not tested): the fix exists and is the author's: Beta 0.9.4-a1 (his a8b57d4, 19 Oct 2026), on merge-a6 src/cue.asm:79-85 (the far form, the driver's mount helper, helper.asm) and 103-109 (the near form, UCDDPLAY), skipping the three bytes before the first line; built, not run; by the merging rule his version is kept. Evidence: emulator (plan bdae96f1), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: src/cue.asm unchanged; no release note names a byte order mark)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T0-CUE-BOM-A1 (T0CUEA1.COM), plan 1d11fa3d `pass: 10` (T0.TXT `PASS BOM` in every run). Label (rule 7: the old, CANDIDATE_UCDD_CDROM against the pinned build): the fork line lacks the upstream fix: the author's 0.9.4-a1 note (RELEASE-NOTES.md:124 at c5531c8, "CUE files with a UTF-8 byte-order mark or with INDEX 02 and higher now mount"); moved to B's backlog. Evidence: emulator (plans bdae96f1, 1d11fa3d), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T0-CUE-BOM-A2 `pass: 10` (0f027f1c-011 to 020), harness retakes not counted. The same result and the same lines as a1.

### CAND-3 Tier 0, T0-ADPCM-3: the virtual Sound Blaster's 2.6-bit ADPCM decodes differently from DOSBox-X (found 25 Oct 2026, open; a1 NOT-UNIT-TESTABLE, its line reading-grade, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; C1 hash UCDD.EXE f8d8ec5e; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 (Tier 0; the template's 3/3 is the sweep's).
Cell: none (Tier 0: audio/sb_adpcm.asm included unchanged, no game), scope not applicable; which games use 2.6-bit ADPCM is A4's engine census to say.
Affected: not known (A4). Controls: C0, C1 not applicable (Tier 0 runs the module, not the driver).
Observed: T0.TXT `FAIL 3 code 3 (byte 1) got 144 want 148; 1475 of 1920 differ` in all ten runs (bdae96f1-281 to -290, folders t0c-281 to t0c-290); plan bdae96f1. The 4-bit and 2-bit cases match DOSBox-X in every code (1280 and 2560; T0-ADPCM-4 and -2 pass). Checked outside the emulator: a Python transcription of both decoders over the same block gives the same counts and the same first difference (bench dos/src/t0/adpcm_model.py). Expected: DOSBox-X's decoder (EMUSRC: src/hardware/sblaster.cpp at f6b476e9, decode_ADPCM_3_sample and the DSP_DMA_3 split), A1's reference, graded emulator (the owner, 25 Oct 2026, question 6).
Trace: by reading, two differences. (1) The third code of a byte: DOSBox-X takes `(b & 3) << 1`, the sign from bit 1 and a magnitude of 0 or 2; sb_adpcm.asm (.two_six with the count at 1) takes the sign from bit 1 and a magnitude of 0 or 1 (`and al, 1`). (2) The largest step: DOSBox-X's fifth row moves 5, 15, 25, 35 (a step of 10); sb_adpcm.asm doubles the step up to 16 (8, 24, 40, 56). The first difference is (1): byte 1 (6Dh) from the reference 128 gives 131 and 138 in both, then 148 in DOSBox-X (magnitude 2 at step 4) and 144 in uCDD (magnitude 1). Minimal reproduction: `T0ADPCM.COM 3` (matrix T0-ADPCM-3; bench dos/src/t0/t0adpcm.asm).
Hypothesis (labelled, not tested): sb_adpcm.asm follows the CT1741 4.05 firmware's 2.6-bit decoder as read from S95Sedan's disassembly (its header); DOSBox-X's tables are an emulator's reconstruction. The fork's own order (vsb-spec.md 0: Creative's documents, then the firmware, then the emulators) ranks the firmware above DOSBox-X; A1 takes DOSBox-X because it forbids the firmware as the reference. Which the card does is the CT2291's to say: AKIT plays one 2.6-bit block (the owner, 25 Oct 2026). Also by reading: the author's decoder, which replaced sb_adpcm.asm on merge-a6 (UPA6, the trap.asm ADPCM line; built, not run), takes three bits a code and the fifth row 5, 15, 25, 35 (merge-a6 src/audio/mix.asm adpcm_decode; trap.asm adpcm_params, adpcm_map3): DOSBox-X's decoding. T0ADPCM cannot run there (it includes sb_adpcm.asm, which merge-a6 no longer has); the card decides between the two decoders. Evidence: emulator (plan bdae96f1), dynarec off; the decoder comparison, reading. Hardware: UNCONFIRMED.
0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk touches ADPCM; his decoder, src/audio/mix.asm adpcm_decode at a1 988 with sb_adpcm_sample at 958, lies past a1's last mix.asm hunk, 670-679; the fork's sb_adpcm.asm is not in his tree). No a1 plan (27 Oct 2026): T0ADPCM assembles the fork's src/audio/sb_adpcm.asm, which a1 does not have (its decoder is inside its mixer, mix.asm adpcm_decode); a Tier 0 case on a1 needs a new harness, so this line stays reading-grade until the owner decides (STATE, Project A question 28).
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-ADPCM4-A2 `fail: 10` (0f027f1c-211 to 220); T2X-ADPCM4-M-A2 `fail: 10` (0f027f1c-221 to 230), harness retakes not counted. The same result and the same lines as a1.
a1, NOT-UNIT-TESTABLE (the owner, 28 Oct 2026, question 28: ADPCM4 plain and mixed on a1 first; if the oracle does not see the symptom, one attempt to %include a1's mixer unmodified; a needed patch makes it NOT-UNIT-TESTABLE for a1 and this line stays reading-grade with the reason; no special harness). (1) T2X-ADPCM4-A1, plan e93f4049 `fail: 10`, and T2X-ADPCM4-M-A1, plan 09fa8a69 `fail: 10`: T2.TXT PASS in all twenty (one interrupt, 25 ticks after 75h), no gap, quiet after the block; the 4-bit tone at 1999.9 Hz (by hand, pitchcal's peak, 09fa8a69-001, -005, -010 and e93f4049-001; tonecheck: SNR 89 to 91 dB plain) against the pin's 1977.1 Hz: a1 plays A5h at the formula's 10989 Hz, not through the DSP 4.13's table (VSB:292-304), B's list item of 27 Oct, not this row. The oracle does not see CAND-3's symptom: a 4-bit block cannot show the 2.6-bit decoder (predicted in the rows before the run, method 1ad6c87). (2) The one attempt: a1's src/audio/mix.asm %included unmodified (nasm 2.16.03, a1's src on the include path, a frame calling adpcm_decode): 17 symbols undefined, from the driver's other modules and the build (game_offset, game_segment, game_active, game_step, mix_period, cd_position, PERIOD_FRAMES, OUTPUT_SHIFT and nine more), and the decoder's state and tables (adpcm_bits, adpcm_map, adpcm_params, adpcm_map3) are in src/audio/trap.asm (2306-2329), set by its 74h-7Fh path (2030-2032), not in the mixer. A unit test needs that state split from trap.asm (a patch) or stubs for the rest of the driver (a special harness): NOT-UNIT-TESTABLE for a1. This line stays reading-grade: by reading, a1's 2.6-bit table's fifth row is 5, 15, 25, 35 (trap.asm:2329), DOSBox-X's, not the pin's doubled step. Evidence: emulator (plans e93f4049, 09fa8a69: a1's 4-bit decoder and its rate); the 2.6-bit decoding, reading.

### CAND-4 Tier 1, T1-EJECT and T1-C1-EJECT: after Eject Disk the device status never says the door is open (found 25 Oct 2026, open; upstream candidate: fails on a1 too, 27 Oct; pin and a1 sections, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; C1 hash UCDD.EXE f8d8ec5e; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_CDROM, FAIL 10/10 under C2 and 10/10 under C1 (Tier 1; the template's 3/3 is the sweep's).
Cell: none (Tier 1: T1.EXE through INT 2Fh on a synthetic disc, no game), scope not applicable; which games watch the door bit is not known.
Affected: not known. Controls: C0 no reference: OAKCDROM with MSCDEX 2.25 on 86Box's own ATAPI drive answers device status 0796h throughout, its lock and door bits never moving (development run t1dev-c0, not recorded; HANDOFF 25 Oct), so 86Box's drive cannot show what a period driver reports for a real tray. C1: the same failure (T1-C1-EJECT).
Structure (the owner, 28 Oct 2026, question 28): one row, two observed sections, pin and a1, under one expectation and citation; the upstream report is written from the a1 section; a Hypothesis per build where the mechanism differs. The a1 section is the row's former 0.9.5-a1 line, its text unchanged.
Observed, pin: T1.TXT `FAIL EJECT device status after Lock 0710, after Unlock 0712, after Eject 0C02; then a read 8102)` in all ten C2 runs (ccb39d17-141 to -150, folders t1a-141 to t1a-150) and `FAIL EJECT device status after Lock 0400, after Unlock 0402, after Eject 0C02; then a read 8102)` in all ten C1 runs (ccb39d17-351 to -360, folders t1a-351 to t1a-360); plan ccb39d17. Lock and unlock answer as asked (bit 1); after the eject bit 11 (RBIL: no disk in drive) is set and bit 0 (door open) is not; the read after it fails with 8102h (not ready), as it should. C1's word lacks 0310h because the CD-only build has no audio (driver.asm:321-323). Expected: bit 0 set from the eject until a disc is put in: MSCDEX:820-823 ("The door will report as being open until the user has inserted a disk into the drive unit and closed the door. The status bit for door open can be monitored to determine when a disk has been reinserted."), MSCDEX:557-558 (bit 0, door open); RBIL: INTERRUP.G:677-690 (table 01450, bit 0 door open, bit 11 no disk in drive).
Trace: by reading, at the pinned SHA: src/driver.asm:305-323 (IOCTL input 6) builds the word from 0400h (M-5), the lock flag (bit 1), an empty unit (bit 11), raw reading (bit 2) and audio (0310h); bit 0 is set nowhere and the unit keeps no door state. src/driver.asm:420-438 (IOCTL output 0) calls eject_unit (1370-1396), which closes the image and clears the unit. Also by reading, not tested by this row: an Eject while the door is locked is refused (420-421, request_error), where MSCDEX:820 has the driver unlock the drive and eject. merge-a6's device status has the same shape (src/driver.asm:332-350, no bit 0): no fix exists on another branch. Minimal reproduction: `T1.EXE EJECT` on T1A (matrix T1-EJECT; T1-C1-EJECT under C1).
Hypothesis, pin (labelled, not tested): a door-open flag set by an eject and cleared at the next mount, reported as bit 0, would answer the document. What a period driver reports for a real tray is the hardware's to say; 86Box's drive cannot. Evidence: emulator (plan ccb39d17), dynarec off. Hardware: UNCONFIRMED.
Observed, a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: its one device-status change, src/driver.asm:324 `mov eax, 400h`, sets bit 10, XA, RELEASE-NOTES.md:7; bit 0, the door, stays unset)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T1-EJECT-A1, plan 61d9fe95 `fail: 10`, a different failure: T1.TXT `FAIL EJECT request 0C status 810C` in all ten (folders t1ejecta1x-001 to -010): an IOCTL output request answered with an error, general failure (0Ch), before any device status. By reading (a1 src/driver.asm:395-423): Lock and Unlock take `.lock` and answer done; Eject is refused with `request_error` while the unit is locked or while its CD audio entry is attached (`cmp dword [si+AUDIO_ENTRY], 0` / `jne request_error`, 411-412), and the bench's C2 is the resident-audio build, whose entry is attached. So on a1 the eject itself is refused, where the pinned build takes it and leaves bit 0 (door open) clear. Label (rule 7: the old, CANDIDATE_UCDD_CDROM against the pinned build): upstream candidate (MSCDEX:808-896: Eject Disk is a request the driver carries out). Evidence: emulator (plans ccb39d17, 61d9fe95), dynarec off; the refusal's cause by reading. T1.EXE's waits still spin (the owner, 27 Oct 2026: converted to HLT before its next run); these a1 runs used it as it stood, as the pin's plan did, so the comparison holds and the conversion is still due.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T1-EJECT-A2 `fail: 10` (0f027f1c-021 to 030), harness retakes not counted. The same result and the same lines as a1.
Hypothesis, a1 (labelled, not tested; by reading): the mechanism differs from the pin's. a1's IOCTL output (src/driver.asm:395-423 at c5531c8) refuses Eject with `request_error` while the unit is locked or its CD audio entry is attached (411-412), and the resident-audio build attaches it, so the eject never happens; MSCDEX:820 has the driver unlock and eject. Its device status (driver.asm:324) still sets no bit 0, so once the eject is taken the pin's failure would follow (not run: a1 never gets that far). The upstream report: both, the refusal first.
Run again on the Logo=0 bench (the owner, 26 Oct 2026; the notes' IOSYS08): T1-EJECT and T1-C1-EJECT, ccb39d17-141 to -150 and -351 to -360, 11:47Z, `fail` 10/10 each with the same lines (`device status after Lock 0400, after Unlock 0402, after Eject 0C02; then a read 8102`; C1: 0710, 0712, 0C02) (corrected 28 Oct 2026, rule 7: the old text above has C2 and C1 swapped; the ledger's notes, ccb39d17-141 (C2) `after Lock 0710, after Unlock 0712` and ccb39d17-351 (C1) `after Lock 0400, after Unlock 0402`, agree with Observed, pin): the logo hook's IRQ 0 holds were not its cause; the row stands.

### CAND-5 Tier 1, T1-AONLY and T1-MDM: a CUE sheet with only audio tracks is refused at the mount, alone or in an MDM list (found 25 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; C1 hash UCDD.EXE f8d8ec5e; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_CDROM, FAIL 10/10 in both cases (Tier 1; the template's 3/3 is the sweep's).
Cell: none (Tier 1, no game), scope not applicable; how many of the library's sheets have no data track is A4's image audit to count (the author names Edna and Defender of the Crown, below).
Affected: not known (A4). Controls: C0 not run on T1C. C1: not in the data-path subset.
Observed: T1-AONLY: M.TXT `The image cannot be opened or is not valid.` and T1.TXT `FAIL AONLY no disc: status 8102` in all ten runs (ccb39d17-471 to -480, folders of the same names; plan 0cf7cb43's first captures are now runs/0cf7cb43-NNN.first), so no beep and no capture to judge. T1-MDM: M.TXT `The disc list cannot be mounted. Check its images and XMS memory.` (one message of two lines, helper.asm:783-784) and `FAIL MDM no disc: status 8102` in all ten (ccb39d17-161 to -170, folders t1a-161 to t1a-170); plan ccb39d17. Tier 0's T0-CUE-AONLY passes (cue.asm's prepare_image accepts the same kind of sheet; plan bdae96f1), so the refusal is the driver's mount. A list of T1D and T1A mounts and switches with Ctrl+Alt+2 on the same build (development run t1dev-mdmkeys, not recorded: `PASS MDM (disc 1 T1D; Ctrl+Alt+2: media changed FF, volume T1A)`); T1E.MDM differs from that list by T1C alone. Expected: the disc mounts as a drive holding an audio CD would: Audio Disk Info gives tracks 1 to 3 (MSCDEX:651-660) and PLAY AUDIO plays track 1 (MSCDEX:1030); T1C's case as Project A sets it (gate A2, T1C "audio only, three tracks").
Trace: by reading, at the pinned SHA: src/driver.asm:1155-1158 (mount_image): track 1's control byte, bit 5 masked, must be 40h (a data track), else .reject; after it, 1222-1249 read sector 16 for an ISO 9660 primary volume descriptor ('CD001') and reject without one. An audio first track fails the first test. Minimal reproduction: `UCDD -mount T1C.CUE` (matrix T1-AONLY); `UCDD -mount T1E.MDM` (T1-MDM).
Hypothesis (labelled, not tested): the fix exists and is the author's: Beta 0.9.4-a3 (his beea8ab, 20 Oct 2026, the code; fedc465, 21 Oct, the release note "Mount CUE sheets that have only audio tracks. This fixes Edna and Defender of the Crown."), on merge-a6 src/driver.asm:1270-1285 (mount_image takes an audio first track on a 2352-byte image, candidate_audio: "An audio CD has no data track. Data reads fail as on a drive."); built, not run; by the merging rule his version is kept. Whether an MDM list holding an audio-only disc then mounts is not read. Evidence: emulator (plan ccb39d17), dynarec off; the MDM attribution, a development run. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: src/cue.asm unchanged; his fix is 0.9.4-a3, in the Hypothesis)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T1-AONLY-A1, plan 2e7057dc `pass: 10` (track 1 played, 1000.0 Hz in 4 of 4 windows, no gap of 20 ms), and T1-MDM-A1, plan 5b4ca263 `pass: 10` (disc 1 T1D; Ctrl+Alt+2: media changed, volume T1A): the MDM list holding an audio-only disc mounts on a1, which answers the Hypothesis's open point. Label (rule 7: the old, CANDIDATE_UCDD_CDROM against the pinned build): the fork line lacks the upstream fix: the author's 0.9.4-a3 note (RELEASE-NOTES.md:87 at c5531c8, quoted in the Hypothesis); moved to B's backlog. Evidence: emulator (plans ccb39d17, 2e7057dc, 5b4ca263), dynarec off. T1.EXE's waits still spin (the owner, 27 Oct 2026: converted to HLT before its next run); these a1 runs used it as it stood, as the pin's plan did, so the comparison holds and the conversion is still due.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T1-AONLY-A2 `pass: 10` (0f027f1c-081 to 090); T1-MDM-A2 `pass: 10` (0f027f1c-031 to 040), harness retakes not counted. The same result and the same lines as a1.
Run again on the Logo=0 bench (the owner, 26 Oct 2026; the notes' IOSYS08): T1-AONLY (ccb39d17-471 to -480 and 0cf7cb43-081 to -090) and T1-MDM (ccb39d17-161 to -170), `fail` 10/10 each, `no disc: status 8102`: not the logo hook's; the row stands.

### CAND-6 Tier 1, T1-LOAD: CD audio drops out for up to a third of a second while data is read during play (found 25 Oct 2026; FORK-REGRESSION, measured on the base 10 Nov 2026 (item 6), B's backlog, 28 Oct (rule 7: was "the fork line lacks the upstream fix, B's backlog, 27 Oct"; no note of the author's names it, so a1 is read as never having had it; bisected over the fork's own commits when B unfreezes))

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_AUDIO. Rate: 5 of 10 in the ledger (plan 0cf7cb43 run again on tonecheck's gap check, 25 Oct 2026: T1-LOAD FAIL with every run recorded, the owner's answer to STATE question 9); 16 of 20 before (plan ccb39d17 and 0cf7cb43's first captures, counted with development scripts while the ledger said pass: the directive's tone measure, 90 % of 1 s windows, cannot see a gap shorter than a window); 21 of 30 in all. Timing-dependent, not deterministic.
Cell: none (Tier 1, no game), scope not applicable; every game that reads its disc while its CD music plays is exposed (A4's census can say which).
Affected: not known. Controls: C0 (T1-C0-LOAD, the owner's three runs before this row is binned; plan 0c71550f, dynarec off) refuses the load: OAKCDROM and MSCDEX 2.25 on 86Box's own ATAPI drive, disc T1B, answer the first Read Long during play with 830Ch (error, busy, done, 0Ch general failure), 3 of 3 (`FAIL LOAD request at sector 24 status 830C`), as MSCDEX:319-322 says a driver should; T1.EXE then stops the play, so C0 never plays while reading and cannot say whether 86Box itself would drop the audio under those reads. C0 does not fail the same way, so by the decision procedure the bin stays CANDIDATE_UCDD_AUDIO, not the emulator's. C1 not applicable (no audio).
Observed: in the ledger (0cf7cb43-071 to -080, judged 25 Oct 21:30Z), tonecheck's gap check fails 072 (30, 35 and 21 ms at +1.08, +1.40 and +1.53 s after PLAY), 074 (26 ms, +1.08 s), 075 (87 and 162 ms, +0.69 and +1.38 s), 076 (79 and 240 ms, +0.91 and +1.09 s) and 078 (211 ms, +1.27 s), every edge "ringing (the guest)", the closing beep -0.000 s and the tone 9/9 windows in all ten; 071, 073, 077, 079 and 080 have no gap. Before it, in T1-LOAD's captures (ccb39d17-461 to -470, and 0cf7cb43-071 to -080's first captures, now folders runs/0cf7cb43-071.first to -080.first), runs of exact digital zero inside the play: 1 to 3 per run, 21 to 332 ms each, 21 to 642 ms in a run (0cf7cb43-073: 309, 118 and 215 ms), in 16 of the 20 runs, all between 1.06 and 2.01 s after the opening beep (the play starts 0.49 s after it), none later in the 10 s play. They are the guest's, not the recorder's: the closing beep (tonecheck's capture check) lands within 10 ms of where the ticks put it in every 0cf7cb43 run with gaps; each gap's edges show the resampler's decaying ringing before it and its pre-ringing into the tone after it (0cf7cb43-073 at 13.809 s: `-43 34 -25 17 -10 4 -1 0 0 -1 1 -1`, then `... 0 0 4 -9 16 -24 33 -43`), where the recorder's breaks fall to zero on a straight ramp (ccb39d17-410, 0cf7cb43-001 and -018; the bench's CLAUDE.md, known emulator differences). T1.EXE's line passes in all 20 (CHECK.TXT read 4 times in 1-sector requests during play, CRC32 A3A46D5C each). The same build, disc and track without reads (T1-PLAY2, 21 captures) has no gap with the guest's edges; its two gaps are the recorder's (0cf7cb43-001, 459 ms, and -010, 19 ms, each on a straight ramp, the closing beep +0.020 s). Expected: the play continues: MSCDEX:1040-1042 (a play runs "until the requested sectors have been exhausted or until play is interrupted with a AUDIO STOP request"). The reads themselves, by the document, are refused: MSCDEX:319-322, "Device drivers should fail all requests to the physical device that require head movement when the device is playing and return the request with this bit and the error bit set and an error code", which C0 does. uCDD serves them instead (HOSTCD M-7, "Reads during play succeed with busy set ... friendlier than busy+error", citing MSC:322-325, the sentence about requests that would not interrupt play), and its play drops out while it does: by either reading the play must not stop. Corrected 25 Oct: this field first quoted 322-324 alone for the reads (lesson L30); the disagreement is written beside M-7 (host-cdrom-spec.md) and is the owner's (STATE question 10).
Trace: none taken (the freeze). By reading the notes only: a play starts with a short queue (HOSTCD M-11: the request reads 16 KB, up to 64 KB while it plays, about 0.37 s; the background refill does the rest), and the CD refill runs inside DOS (ISSUES.md, the INT 1Ch row near line 264). Minimal reproduction: `T1.EXE LOAD` on T1A (matrix T1-LOAD); tonecheck's gap check (bench 3c20bb8, thresholds.toml [gaps]) names each gap, its size and its edge in the ledger note. The 16 of 20 before it were counted with development scripts on sound.wav.
Run again clean (26 Oct 2026 08:07Z, the same plan 0cf7cb43, runs 071 to 080, superseding the 25 Oct entries, which are kept): the first runs had a stray DOSBox-X of this session's beside them (the top folder's context/docs/ledger_annotations.md); with nothing else on the box LOAD gives pass 2, fail 8, every failure a gap of the guest's shape (ringing, 22 to 463 ms, e.g. `+0.70 s 463 ms ringing (the guest)`), no HARNESS_ERROR. The stray process was not the cause; the case stays not deterministic (5/10 then, 2/10 now).
Hypothesis (labelled, not tested): following MSCDEX:319-322 as C0 does (fail a read during play, busy and error set) would take away the reads that starve the play; that is M-7's change, the owner's to decide. The mechanism: the foreground's 1-sector reads go through the driver into DOS one after another, and the refill, which needs DOS, gets in too seldom while the queue is still at its starting depth; it drains, and once the refill has filled the queue the reads no longer starve it (no gap after 2 s). 86Box's disk timing is not the PC's (L18): whether and how long the PC drops out is AKIT's to say, with a read during play by ear. Evidence: emulator, dynarec off: the ledger, plan 0cf7cb43 run again (5 of 10 FAIL by tonecheck's gap check); development scripts on plan ccb39d17 and 0cf7cb43's first captures (16 of 20). Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none claimed (reading, a1 c5531c8 against a6 8252786: the nearest, RELEASE-NOTES.md:12, 'Fill the CD-Audio queue from the audio interrupt only when the timer stops or the queue is almost empty', src/audio/background.asm cd_timer_refill at a1 9-135, changes when the queue is refilled, not the reads during play; whether it moves this row is the harness's to say)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T1-LOAD-A1, plan 38dea235 `pass: 10` (CHECK.TXT read 4 times in 1-sector requests during play, CRC32 A3A46D5C each; the 1000 Hz in 9 of 9 windows, no gap of 20 ms or more). Label (rule 7: the old, CANDIDATE_UCDD_AUDIO against the pinned build): the fork line lacks the upstream fix. No note of the author's names reads during play; the changes between the pinned 0.9.3b and a1 that touch the CD queue or its reads are 0.9.4-a1 "Start CD-Audio tracks faster" (RELEASE-NOTES.md:119 at c5531c8), 0.9.4-a5's six-sector reads from raw images (RELEASE-NOTES.md:60 at c5531c8) and 0.9.5-a1's refill rule (RELEASE-NOTES.md:12 at c5531c8); which one moves this row is not read. Moved to B's backlog; the Hypothesis's M-7 question stays the owner's. Evidence: emulator (plans 0cf7cb43, 38dea235), dynarec off. T1.EXE's waits still spin (the owner, 27 Oct 2026: converted to HLT before its next run); these a1 runs used it as it stood, as the pin's plan did, so the comparison holds and the conversion is still due.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T1-LOAD-A2 `pass: 10` (0f027f1c-091 to 100), harness retakes not counted. The same result and the same lines as a1.
Label (item 6), measured: FORK-REGRESSION by the owner's rule (the decision of 10 Nov 2026 on the 11:15Z report, item 6: LACKS-FIX where the base reads as the pin reads, FORK-REGRESSION where it reads as the control and a2 read, otherwise UNKNOWN with its reading named). The base, upstream's 0.9.3b (the pin's merge base; the bench's fixtures/base/MANIFEST.txt, UCDD.EXE f3058ba7; its UCDD.CFG layout proven byte for byte, run cfgsave-base), plan c593f936, recompiler off: T1-LOAD-BASE `pass: 10` (c593f936-011 to 020; "PASS LOAD (CHECK.TXT read 4 times in 1-sector requests during play, CRC32 A3A46D5C each; the sound is tonecheck's)"), as a2 (`pass: 10`) and C0 read; the pin fails 9 of 10. Evidence: emulator, one emulator.
Run again on the Logo=0 bench (the owner, 26 Oct 2026; the notes' IOSYS08): 0cf7cb43-071 to -080, 26 Oct 12:08Z, pass 1, fail 9, every failure a gap of the guest's shape (ringing), 33 to 136 ms, at +0.64 to +1.39 s after PLAY (four runs the same 45 ms at +1.39 s), no HARNESS_ERROR. The IO.SYS logo hook was not its cause; the row stands, not deterministic (5/10, 2/10, 1/10 passing over three sets). The gaps are shorter than the Logo=1 set's (22 to 463 ms): noted, not judged.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: T1-LOAD's 1000 Hz tone was heard with the pin and no drop-out was told of (B12, one run, by ear; the program's own check passed). The bench's gaps are 20 to 330 ms in five to nine runs of ten, so one run without one clears nothing.

### CAND-7 Tier 2, T2X-PICWORD: a 16-bit OUT to port 20h is dropped whole under the driver's trap, so the mask byte it carries for 21h never lands (found 26 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX (the virtual card's interrupt path), FAIL 10/10 under C2, one identical line (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; which games write the 8259 with a 16-bit OUT is not known (A4's census can grep for it).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-PICWORD, plan c04ab538: 86Box's own 8259 takes the word OUT as two bytes and the interrupt comes); C1 not applicable (no virtual card, no trap).
Observed: T2.TXT `FAIL PICWORD a word OUT to 20h: 21h reads B8h (B8h written); F2h while masked: 0 interrupt(s), IRR 20h; unmasked by a word OUT: 21h reads B8h (98h written), then 0 interrupt(s)` in all ten C2 runs (plan 350f51fb, runs 071 to 080, folders t2c2-071 to t2c2-080). The first word OUT (OCW3 0Ah, then B8h for 21h), before the card raised its line, took effect; the second (OCW3 0Bh, then 98h), with F2h's request waiting, did not: 21h still reads B8h and the card's interrupt never comes. The same steps as two byte OUTs pass under C2 (development run t2dev-c2w, a scratch build T2BYTE.EXE, not recorded). Expected: a 16-bit OUT writes its low byte to the port and its high byte to the port above: "any two consecutive 8-bit ports can be treated as a 16-bit port" (I386:8218-8219); at 20h that is an OCW3 (or OCW2) and an OCW1, the mask (8259:565-587). The C0 behaviour.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): not applicable: no capture; the verdict is T2.EXE's own reading of the 8259.
Trace: by reading, at the pinned SHA: src/audio/trap.asm:321 sends every access wider than a byte (`test cl, 18h`) to `.wide` (428-440), which takes only a word OUT to the card's base+4 (the mixer index and data); every other wide access goes to `.unsupported` (444-451), which sets [fault] and drops it, both bytes. The PIC branch (383-386, `virtual_pic_write`) is reached only by byte writes. That the first word OUT landed suggests 20h and 21h are trapped only while the virtual line is in use; when the trap is set was not traced. The same drop on the Sound Blaster's own ports is HOSTCD Q-1 (open, "rare"); this row is that mechanism on the 8259's ports. Minimal reproduction: `T2.EXE PICWORD` under C2 (matrix T2X-PICWORD).
Hypothesis (labelled, not tested): `.wide` splitting a word OUT to 20h or 21h (and A0h, A1h) into two byte writes through `virtual_pic_write`, low byte first, as the CPU does (I386:8218-8221), would answer the document; Q-1's other ports the same way. Evidence: emulator (plans c04ab538 and 350f51fb), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk in src/audio/trap.asm touches its wide accesses)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-PICWORD-A1, plan 899ba757 `pass: 10` (21h reads B8h, then 98h, as written; the masked F2h's interrupt comes once unmasked). Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): the fork line lacks the upstream fix: the author's 0.9.4-a3 note (RELEASE-NOTES.md:81 at c5531c8): "Trap the DMA master clear and mask-all ports, and split word writes to the PIC and wide Sound Blaster port access into bytes." The old line read a1 against a6 only; the fix is a3's. Moved to B's backlog. Evidence: emulator (plans c04ab538, 350f51fb, 899ba757), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-PICWORD-A2 `pass: 10` (0f027f1c-041 to 050), harness retakes not counted. The same result and the same lines as a1.
Also T2X-PICWORD-M (28 Oct 2026; plan 362fdb0b `fail: 10`, T2.TXT the same line as T2X-PICWORD's in every run, `unmasked by a word OUT: 21h reads B8h (98h written), then 0 interrupt(s)`): with T1A's track 2 playing around the case (T2.EXE's PIC MIX: TICK MIX, PIC, AFT, OFF) the same drop; the CD's 1 kHz on through it without a gap (tonecheck PASS in all ten). C0 PASS 10/10 (T2C0-PICWORD-M, plan b087dfd8). The plant for the shared MIX checks is T2L4-PICSEOI-M (da2961a4 `fail: 1`, the CD at 440 Hz).

### CAND-8 Tier 2, T2X-PICROT: OCW2 Set Priority is dropped and the rotating EOI loses its rotation, so the card's interrupt never comes before a waiting timer tick (found 26 Oct 2026, open; upstream candidate: fails on a1 too, 27 Oct; pin and a1 sections, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX (the virtual card's interrupt path), FAIL 10/10 under C2, one identical line (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; which games set the 8259's priorities is not known (A4's census can grep for OCW2 C0h-C7h and A0h, E0h-E7h).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-PICROT, plan 708fb84f: 86Box's own 8259 gives the timer, then the card, then the timer); C1 not applicable (no virtual card).
Structure (the owner, 28 Oct 2026, question 28): one row, two observed sections, pin and a1, under one expectation and citation; the upstream report is written from the a1 section; a Hypothesis per build where the mechanism differs. The a1 section is the row's former 0.9.5-a1 line, its text unchanged.
Observed, pin: T2.TXT `FAIL PICROT both requests waiting: first the timer (the BIOS's order, IR0 highest: the timer); after OCW2 Set Priority with the card's line highest, the timer (the card); after its rotating EOI A0h, the timer (the timer: the card's line now lowest)` in all ten C2 runs (plan fd562273, folders t2c2r-001 to -010): with both requests waiting and interrupts then on, the timer is served first whatever the priority. Expected: "if IR5 is programmed as the bottom priority device, then IR6 will have the highest one" (8259:686-687; Set Priority, OCW2 R=1 SL=1, 689-691): with C4h written the card's IR5 is highest and comes first; after its EOI A0h (rotate on non-specific EOI, 673-677) it is the lowest (621-626). The C0 behaviour.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): not applicable: no capture; the verdict is T2.EXE's own reading of the 8259.
Trace: by reading, at the pinned SHA: src/audio/irq.asm `virtual_pic_write` takes OCW2 by bits 6:5 (469-483): 01 (20h-3Fh, A0h-BFh) is made a plain non-specific EOI, `mov al, 20h` (479), so A0h's rotation is dropped; 11 is the specific EOI; anything else, Set Priority C0h-C7h among them (bits 10), goes to `.done` (483) and is neither emulated nor passed to the physical controller, though the comment above (471-475) says the physical controller keeps it. The virtual line's interrupt is the driver's own delivery, not the physical chip's, so the physical priorities would not order it anyway. HOSTCD P5, P6 ("kept by the physical controller, not emulated ... harmless") is contradicted by the code and by this row. Minimal reproduction: `T2.EXE PICROT` under C2 (matrix T2X-PICROT).
Hypothesis, pin (labelled, not tested): a virtual priority (the bottom level, set by C0h-C7h, moved by A0h and E0h-E7h) consulted where the driver chooses between delivering the virtual line and letting a waiting physical one through would answer the document; how the delivery is ordered against the physical timer was not traced. Evidence: emulator (plans 708fb84f and fd562273), dynarec off. Hardware: UNCONFIRMED.
Observed, a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk in src/audio/irq.asm touches OCW2's priority or rotation forms)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-PICROT-A1, plan 8f20b2fa `fail: 10`, narrower: T2.TXT `FAIL PICROT both requests waiting: first the timer (the BIOS's order, IR0 highest: the timer); after OCW2 Set Priority with the card's line highest, the card (the card); after its rotating EOI A0h, the neither (a request missing) (the timer: the card's line now lowest)` in all ten. On a1 Set Priority is served as asked; after the rotating EOI, with both requests waiting, neither is served within the wait. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate, for the rotating EOI (8259:673-691); the Set Priority half passes on a1, and no note of the author's names OCW2 (not read further). Evidence: emulator (plans fd562273, 8f20b2fa), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-PICROT-A2 `fail: 10` (0f027f1c-051 to 060), harness retakes not counted. The same result and the same lines as a1.
Hypothesis, a1 (labelled, not tested; by reading): the mechanism differs from the pin's. a1's `virtual_pic_write` (src/audio/irq.asm:407-447 at c5531c8) passes Set Priority, C0h-C7h, to the physical controller (430-433), which is why that step passes; the rotating EOI A0h matches none of its forms (20h, C0h-C7h, 60h-67h) and goes to `.unsupported` (442-447): a fault is set and the EOI is neither emulated nor passed on, so the card's line stays in service and neither request is served, where the pin turns A0h into a plain EOI (pin irq.asm:479). The upstream report: A0h (and E0h-E7h, rotate on specific EOI, by the same reading) taken as an end of interrupt with its rotation (8259:673-677).
Also T2X-PICROT-M (28 Oct 2026; plan a6cda8bd `fail: 10`, T2.TXT the same line as T2X-PICROT's in every run): with T1A's track 2 playing around the case the same failure; the CD's 1 kHz on through it without a gap (tonecheck PASS in all ten). C0 PASS 10/10 (T2C0-PICROT-M, plan 5b4682e3).
0.9.5-a4 (22 Dec 2026, the owner's decision of that day, item 9): the author's 0.9.5-a4 built unchanged (3a72480, the bench's fixtures/a4), plan c462fe9c, recompiler off: T2X-PICROT-A4 `pass: 10`: fixed there. His note (RELEASE-NOTES.md, Changes in 0.9.5-a4): "Accept the rotating EOI commands (A0h, and E0h to E7h) on the virtual interrupt controller, in real mode and in the DPMI host. The interrupt level that ends becomes the lowest priority level." The case sends A0h from real mode only; E0h to E7h and the DPMI host's side are not tested. The pinned build is unchanged and still fails.

### CAND-9 Tier 2, T2X-SC8PAGE1: an 8-bit block that runs past the end of its 64 KB DMA page is refused, so it never plays and its interrupt never comes (found 26 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, one identical line (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; the author found it in a game (below), so the census can look for games that place a DMA buffer near a page's end.
Affected: The Big Red Adventure by the author's note (its intro's missing sound and the stop at the Kremlin picture); others not known. Controls: C0 PASS 10/10 (T2C0-SC8PAGE1, plan 5fb0d861: 86Box's own card raises the interrupt for every crossing block, 4 at 11025 Hz, 8 at 22050); C1 not applicable (no virtual card).
Observed: T2.TXT `FAIL SC8PAGE1 P0 4096 bytes at 11025 Hz: 0 blocks, 0 interrupts, a block's interrupt never came, the address after it F800h ...; P1 4096 bytes at 22050 Hz: 0 blocks, 0 interrupts, a block's interrupt never came, the address after it F800h` in all ten C2 runs (plan 49b66842, folders t2c2p-001 to -010): a 14h block of 4096 bytes programmed at F800h in its page; the virtual channel's address never moves. Expected: "The transfer begins here. The DSP will generate an interrupt after transferring the programmed number of bytes" (SBG:1590-1591; single-cycle mode, 1280-1282; the 14h command, 3271-3278; VSB:319-324), the block taken as the card takes it; the 8237's address wraps within the page (8237:331-338, SBG:1285-1294: SC8PAGE2's, judged on the CT2291 in AKIT). The C0 behaviour for the interrupt.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): not applicable: no capture; the verdict is the guest's own count (0 blocks, 0 interrupts).
Trace: by reading, at the pinned SHA: src/audio/trap.asm, at the DSP command that starts a block, adds the block's length to the channel's 16-bit address (1564-1580) and, for an 8-bit channel, refuses the command when the sum passes 65536: `cmp eax, 65536` / `ja .command_unsupported` (1582-1583, to 453), so the 14h is dropped: nothing plays and no interrupt is raised. Minimal reproduction: `T2.EXE SC8PAGE1` under C2 (matrix T2X-SC8PAGE1).
Hypothesis (labelled, not tested): the author's Beta 0.9.4-a6 (fork main 8252786, RELEASE-NOTES.md:6): "Play 8-bit sound blocks that run past the end of a 64 KiB DMA page. The DMA address wraps to the start of the same page, as on the hardware. This fixes the missing sound and the stop at the Kremlin picture in the intro of The Big Red Adventure." The pinned line predates it; merge-a6 carries his sample fetch with the page wrap (ISSUES.md UPA6, mix.asm sb_dma_sample: his), built, not run. Under the merging rule his fix is taken, not rewritten; T2X-SC8PAGE1 and SC8PAGE2 are its checks once merge-a6 is the build under test. Evidence: emulator (plans 5fb0d861 and 49b66842), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk touches the page, src/audio/mix.asm sb_dma_sample at a1 785 untouched; his fix is 0.9.4-a6, in the Hypothesis)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-SC8PAGE1-A1, plan 1f8ca693 `pass: 10` (P0 and P1: 4 and 8 blocks, an interrupt each, the address after them 0800h, wrapped within the page). Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): the fork line lacks the upstream fix: the author's 0.9.4-a6 note (RELEASE-NOTES.md:48 at c5531c8, quoted in the Hypothesis); moved to B's backlog. Evidence: emulator (plans 5fb0d861, 49b66842, 1f8ca693), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-SC8PAGE1-A2 `pass: 10` (0f027f1c-061 to 070), harness retakes not counted. The same result and the same lines as a1.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed: without uCDD the card plays every block (A02: 4 of 4 and 8 of 8, an interrupt each); the pin refuses them (B02: 0 blocks, the address still F800h). The address the PC read after the block is JemmEx's doing on both emulators (86DMAPAGE, 29 Dec 2026); the PC was not run without JemmEx.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen, by the program's own check: his build plays every block and each gives its interrupt, and the address after it is 0800h, wrapped inside the page, with JemmEx in the boot (K02: 4 of 4 and 8 of 8). His fix, named in the Hypothesis above, does on the PC what it does on the bench. One run.

### CAND-10 Tier 2, T2X-AI8 (A2, A3) and T2X-S16AI (SS44, SU44, SS48, SU48): auto-init DMA buffers over 32 KB refused, 8-bit or 16-bit, whatever the rate, so a 64 KB double buffer never plays, nor 0.2 s of 16-bit stereo at 44100 or 48000 Hz (found 26 Oct 2026, open; the size, not the rate, 27 Oct; split on a1, 27 Oct; split into CAND-10A and CAND-10B, 28 Oct, below)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, one identical line for these steps (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; the author found it in games (below).
Affected: The Incredible Machine 2 and Alien Terminator by the author's note; others not known. Controls: C0 PASS 10/10 (T2C0-AI8, plan ed15c007: 86Box's own card plays the 64 KB buffer, two 32 KB blocks, stops at DAh one block later, and starts again at 1Ch); C1 not applicable.
Observed: T2.TXT `A2: 0 interrupts before DAh, one more after it no, none after that no; A3: 0 interrupts before DAh, ...` and tonecheck `A2+0.1-1.1 s 2000 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL; ... A3+0.1-1.1 s 2000 Hz: 0/1 windows ... FAIL` in all ten C2 runs (plan 0add08f0, folders t2c2a-001 to -010): the 64 KB buffer (DMA count FFFFh, mode 59h) with 48h 7FFFh and 1Ch gives no sound and no interrupt, and the 1Ch after it (A3) has nothing to start; A0 (2 KB) and A1 (8 KB) pass. Expected: "The application allocates a stationary DMA buffer which must not straddle a 64 KB physical page boundary. The DSP block transfer size is then set to half of the DMA buffer size" (SBG:1308-1311), the 8237 count up to FFFFh (65536 bytes); an interrupt each block (1303-1306). The C0 behaviour.
Also T2X-S16AI (26 Oct 2026; plan d085604b, folders s16c2-001 to -010, FAIL 10/10, one identical T2.TXT line): the same cap on the 16-bit channel. B6h stereo at 44100 and 48000 Hz over buffers of 0.2 s, 35280 and 38400 bytes (channel 5, mode 59h, word counts 44E7h and 4AFFh), gives no sound and no interrupt: T2.TXT `SS44: 0, no, no, 82h FFh then FFh; SU44: 0, no, no, 82h FFh then FFh; ... SS48: 0, no, no, 82h FFh then FFh; SU48: 0, no, no, 82h FFh then FFh` and tonecheck `SS44+0.1-1.1 s L 2002 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL` and the same for SU44, SS48 and SU48 (SU44's interval then holds MS48's tone, started early). The eight steps whose buffers are 17640 to 19200 bytes pass: stereo at 22050 Hz, mono at every rate, 48000 Hz at 1892.2 Hz as due (the DSP 4.13's 45412 Hz, VSB:290-304). `.validate_dma` takes the 16-bit channel's word count as bytes (1454, 1476-1478) before the same 32768 test (1504-1505). Control: C0 PASS 10/10 (T2C0-S16AI, plan e5406064). Expected: a buffer "in contiguous memory without straddling a 64KB physical page boundary" (SBG:2112-2113) and a Bxh length of up to FFFFh samples (SBG:3864); an interrupt each block (SBG:2164-2165).
Split (the owner, 27 Oct 2026). 44.1 kHz (SS44, SU44: 16-bit stereo at 44100 Hz, buffers of 35280 bytes): inside the SB16's documented range, SBG:1424 (DSP 4.xx, Stereo/Normal, 16-bit signed, 5000 to 44100 Hz) and SBG:3577 (41h: 5000 to 45 000 Hz inclusive): a plain candidate, as above. 48 kHz (SS48, SU48: 16-bit stereo at 48000 Hz, 38400 bytes): above the guide's ceiling in both places, so no Creative document says the card plays it; the expectation rests on uCDD's own line, the pinned tree's RELEASE-NOTES.md:144 (546b389): "Accept Sound Blaster output rates up to 48000 Hz.", the driver's claim, not a reference (method.toml [references] has no key for it). That half is not called a fault until the CT2291 plays 48 kHz 16-bit stereo on AKIT (STATE's AKIT list): whether it plays a 0.2 s auto-init buffer at 48000 Hz, at what rate, an interrupt a block. The mechanism is the same 32 KB cap in both halves (MS48 and MU48, 19200 bytes, play: 1892.2 Hz on the DSP 4.13's rate register, VSB:290-304).
The size, not the rate (the owner, 27 Oct 2026; T2X-S16AIH, plan b77d8093 `pass: 10`, C0 6956436c `pass: 10`, planted 4f46ea7f `fail: 1`): S16AI's SS44, the same format at the same 44100 Hz, with a 0.1 s buffer (17640 bytes, blocks of 8820) plays on the pinned C2: `SS44: 30, yes, yes` and the tone at 2002.9 Hz in all ten. With the 0.2 s buffer (35280 bytes, blocks of 17640) it is refused. Both block sizes are under 32 KB; what differs is the buffer, as the trace reads (the DMA count + 1 against 32768), so the row names the buffer, not the block. The guide's limit is 64 KB a block (SBG:1285-1289: "may be of different sizes (but not more than 64 KB each)"; the auto-init buffer, its block half of it, must not straddle a 64 KB page, SBG:1309-1311); the author lifted the cap himself in 0.9.4-a3 (RELEASE-NOTES.md:37 on 8252786: "DMA buffers up to 64 KB"). The 48 kHz half folds in: the same cap (38400 bytes refused; MS48 and MU48, 19200 bytes, play), and 48000 Hz itself is taken (mono, at 45412 Hz on the DSP 4.13's register); the AKIT entry stays, for what the CT2291 does at 48 kHz (the guide is silent above 44100 Hz: SBG:1424, 3577).
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): guest. Plan 0add08f0: exact zeros on every channel, 20 runs of 823 to 5731 ms in 10 captures; plan d085604b: 70 runs of 772 to 2488 ms, and the right channel alone exact zero for 100 ms or more in all 10 (the recorder zeroes every channel). None on a straight fade or ending on the buffer edge (edge(): stall in none), none one buffer long (896 samples, the recorder's every stall so far), the closing beep in place, and T2.EXE's own count says 0 interrupts for each refused step.
Also T2X-AI8-M (27 Oct 2026; plan dcad8722, FAIL 10/10, the same checks in every run): with T1A's track 2 playing the same refusal: A2 and A3 `0 interrupts before DAh` and the 2 kHz absent in its band (the card's level under the silence level), the CD's 1 kHz on through the whole span without a drop. C0 PASS 10/10 (T2C0-AI8-M, plan d7c3511f). Stall or guest: not applicable (the absence is read by level, not by a silence's shape).
Also T2X-S16AI-M (27 Oct 2026; plan 0c2e4f08, FAIL 10/10, the same checks in every run): with T1A's track 2 playing (twice, the track being shorter than the twelve steps) the same refusal: SS44, SU44, SS48 and SU48 `0, no, no` in T2.TXT, the tone absent in its band on the left (about -87 dBFS) in SS44, SS48 and SU48; the CD's 1 kHz on through both plays without a drop. SU44's window reaches MS48's tone (the refused step lasts 15 ticks), so its right reads about -57 dBFS in the tone's band, as in T2X-S16AI's own runs. C0 PASS 10/10 (T2C0-S16AI-M, plan 48661467). Stall or guest: not applicable (the absence is read by level, not by a silence's shape).
Trace: by reading, at the pinned SHA: src/audio/trap.asm `.validate_dma` takes the auto-init buffer as the DMA count + 1 (1476-1478) and `.large_block` refuses it above 32 KB: `cmp ebx, 32768` / `ja .command_unsupported` (1501-1505), so the 1Ch (or the B6h) is dropped. Minimal reproduction: `T2.EXE AI8` under C2 (matrix T2X-AI8), step A2; `T2.EXE S16AI` (T2X-S16AI), step SS44.
Hypothesis (labelled, not tested): the author's Beta 0.9.4-a3 (fork main 8252786, RELEASE-NOTES.md:37): "Accept short Sound Blaster DMA blocks, blocks shorter than one output period, and DMA buffers up to 64 KB. This fixes the sound in The Incredible Machine 2 and Alien Terminator." The pinned line predates it; his a6 and our merge-a6 (02193d1, trap.asm:1627-1631) have no 32 KB cap after the 512-byte minimum, built, not run. His fix is taken under the merging rule, not rewritten. Evidence: emulator (plans ed15c007 and 0add08f0; e5406064 and d085604b), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk touches the buffer limit; his fix is 0.9.4-a3, in the Hypothesis)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), split by the two cases. (1) T2X-AI8-A1, plan fd1de08d `fail: 10`: `A2: 0 interrupts before DAh, one more after it no, none after that no; A3: 0 interrupts ...` and no tone at A2 and A3 in all ten (A0 and A1 pass). By reading (a1 src/audio/trap.asm:1328-1336, `.buffer_size`, "The mixer uses 16-bit buffer offsets"): a buffer of more than 65535 frames is refused, and A2's 8-bit mono 64 KB buffer (count FFFFh) is 65536. On a1 this half narrows to a buffer of the full 64 KB: upstream candidate (SBG:1300-1326: a buffer within one 64 KB page). (2) T2X-S16AI-A1, plan 3694b485 `fail: 10`, but T2.TXT PASS in every run: all twelve formats, SS44, SU44, SS48 and SU48 included, 15 interrupts, one more after D9h, none after that. That half passes on a1: the fork line lacks the upstream fix, the author's 0.9.4-a3 note (RELEASE-NOTES.md:79 at c5531c8, quoted in the Hypothesis), B's backlog. Its tonecheck fails are at 48000 Hz only: the tone at 2000.0 Hz against the pin's 1892.2 Hz (a1 plays 41h's rate as asked, not through the DSP 4.13 register: the item on B's list of 27 Oct, not a Project A report), and the third harmonic at -18.9 to -19.9 dB against the 20 dB rule in 4 of the 40 windows at 48 kHz (MS48, SS48 twice, SU48): recorded, not filed, a rate above the guide's ceiling. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): split, the 8-bit 64 KB half an upstream candidate, the 16-bit half B's backlog; the owner to confirm the split (STATE, Project A question 28). Confirmed (the owner, 28 Oct 2026, question 28): CAND-10A and CAND-10B below; this row keeps the evidence and the trace, the two rows carry the labels. Evidence: emulator (plans 0add08f0, d085604b, fd1de08d, 3694b485), dynarec off; the 64 KB limit by reading.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-AI8-A2 `fail: 10` (0f027f1c-101 to 110); T2X-S16AI-A2 `fail: 10` (0f027f1c-111 to 120), harness retakes not counted. the same lines as a1: A2 and A3 `0 interrupts before DAh, one more after it no, none after that no`, no tone; A0 and A1 pass; SS44, SU44, SS48, SU48 as a1

### CAND-10A Tier 2, T2X-S16AI (SS44, SU44, SS48, SU48): a 16-bit auto-init buffer over 32 KB refused (split from CAND-10, 28 Oct 2026; the fork line lacks the upstream fix, LACKS-FIX, B's backlog)

Split (the owner, 28 Oct 2026, question 28): CAND-10's 16-bit half. Its evidence, trace and Hypothesis stay in CAND-10 above. Pin: count-position 546b389, T2X-S16AI, plan d085604b `fail: 10` (SS44, SU44, SS48, SU48: `0, no, no`; buffers of 35280 and 38400 bytes against the 32 KB test, pin src/audio/trap.asm:1501-1505); the size, not the rate (T2X-S16AIH, b77d8093 `pass: 10`). a1: T2X-S16AI-A1, plan 3694b485, T2.TXT PASS in all ten (every format 15 interrupts, one more after D9h, none after); its tonecheck fails are 48 kHz's pitch as asked and four third-harmonic windows at 48 kHz (CAND-10). Expected: SBG:2112-2113 (a buffer within a 64 KB page), SBG:3864 (a length of up to FFFFh samples), SBG:2164-2165 (an interrupt a block). Note cited: the author's 0.9.4-a3, RELEASE-NOTES.md:79 at c5531c8 ("DMA buffers up to 64 KB"). Label: LACKS-FIX (the fork line lacks the upstream fix), B's backlog. Evidence: emulator (plans d085604b, 3694b485), dynarec off. Hardware: UNCONFIRMED (48 kHz on AKIT, CAND-10).
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-S16AI-A2 `fail: 10` (0f027f1c-111 to 120), harness retakes not counted. SS44, SU44, SS48, SU48 `15, yes, yes, 82h 02h then 00h` as on a1

### CAND-10B Tier 2, T2X-AI8 (A2, A3): an 8-bit auto-init buffer of the full 64 KB (8237 count FFFFh) is refused, so it never plays and its interrupt never comes (split from CAND-10, 28 Oct 2026, open; upstream candidate)

Split (the owner, 28 Oct 2026, question 28): CAND-10's 8-bit half. Its pin evidence, stall judgement and trace stay in CAND-10 above. Structure as CAND-4's: pin and a1 sections, one expectation, the upstream report from the a1 section.
Expected (the owner's citation, 28 Oct 2026): the guide codes a length as a 16-bit count less one, so 65536 is the largest it can code: 48h "wBlockSize is a word giving the number of bytes to transfer less 1" (SBG:3604-3610; also SBG:1585-1587 and 1657, "one less than the actual transfer size"). The size refused here is the buffer's, not the block's (A2's blocks are 32 KB, 48h 7FFFh; its buffer is the 8237 count FFFFh), and the buffer's count is coded the same way: the 8237's word count is 16 bits (8237:33, "a full 64K address and word count capability") and a transfer ends when it rolls over from zero to FFFFh (8237:253-256), so FFFFh moves 65536 bytes; the buffer must not straddle a 64 KB page (SBG:1308-1311), which a 65536-byte buffer on a page boundary does not. An interrupt each block (SBG:1303-1306). The C0 behaviour (T2C0-AI8, ed15c007 `pass: 10`).
Observed, pin: T2X-AI8, plan 0add08f0 `fail: 10`: `A2: 0 interrupts before DAh ...; A3: 0 interrupts ...`, no tone at A2 and A3 (CAND-10); with the CD, T2X-AI8-M dcad8722 `fail: 10`.
Observed, a1: T2X-AI8-A1, plan fd1de08d `fail: 10`: the same lines, A0 and A1 pass (CAND-10's a1 section).
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-AI8-A2 `fail: 10` (0f027f1c-101 to 110), harness retakes not counted. A2 and A3 `0 interrupts before DAh, one more after it no, none after that no` as on a1
Hypothesis, pin (labelled, not tested): the 32 KB test (pin src/audio/trap.asm:1501-1505), CAND-10's trace.
Hypothesis, a1 (labelled, not tested; by reading): a1's `.buffer_size` (src/audio/trap.asm:1328-1336 at c5531c8, "The mixer uses 16-bit buffer offsets") lets 65536 bytes through (`cmp ebx, 65536` / `ja`) and then refuses more than 65535 frames (`cmp eax, 65535` / `ja .argument_rejected`); an 8-bit mono buffer of 64 KB is 65536 frames. A 16-bit offset holds 0 to 65535, the buffer's every frame; the length 65536 itself is what does not fit. The upstream report: the case, its T2.TXT line and this reading.
Label: upstream candidate, CANDIDATE_UCDD_SFX. Evidence: emulator (plans ed15c007, 0add08f0, dcad8722, fd1de08d), dynarec off; the a1 limit by reading. Hardware: UNCONFIRMED.

### CAND-11 Tier 2, T2X-AI8 (A4): the 8237 channel moved at a block end during auto-init is not followed: the old buffer goes on sounding (found 26 Oct 2026, open; upstream candidate: fails on a1 in 3 of 10, 27 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, one identical line for this step (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that switch DMA buffers during auto-init are not known yet (the census can look for 8237 address writes while their channel runs).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-AI8, plan ed15c007: after the move the capture is silence, `SW+0.3-1.0 s silence: RMS -240.0 dBFS`); C1 not applicable.
Observed: in all ten C2 runs (plan 0add08f0): the channel's address and count written again (mask, flip-flop, mode 59h, address, count, page, unmask) just after a block's interrupt, from the 8 KB tone to 8 KB of silence; the interrupts go on (8 after the move) but tonecheck `SW+0.3-1.0 s silence: RMS -24.6 dBFS FAIL`: the tone of the old buffer, at its level. Expected: a write to the channel's address port is "Base and Current Address" (8237:530-531): "The base registers are written simultaneously with their corresponding current register" (8237:380-382), so the transfer goes on from the new address, and the auto-init reload brings back the new base (374-379). The C0 behaviour.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): not applicable: the failing check is sound where silence is due (the old buffer), not silence.
Also T2X-AI8-M (27 Oct 2026; plan dcad8722, FAIL 10/10): with T1A's track 2 playing, after SW the 2 kHz still sounds in its band (`SW+0.3-1.0 s 2000 Hz quiet among others: ... FAIL`, about -21.7 dBFS on the dev run), the old buffer going on. C0 PASS 10/10 (plan d7c3511f).
Trace: by reading, at the pinned SHA: src/audio/trap.asm `.address` and `.dma_word` (688-700) store the new address in the virtual channel and zero its position; the sound kept the old buffer, so where the sample fetch takes its address (at the DSP command, `.buffer_address`, 1564 on) and whether it reads the virtual channel again during a transfer was not traced. Minimal reproduction: `T2.EXE AI8` under C2 (matrix T2X-AI8), step A4.
Hypothesis (labelled, not tested): the fetch taking the channel's address from the virtual 8237 at each block (or at each write to it) instead of once at the command would follow the move; no note of the author's names it (0.9.4-a6 and 0.9.5-a1 read). Evidence: emulator (plans ed15c007 and 0add08f0), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk in src/audio/trap.asm touches the 8237 address; RELEASE-NOTES.md:15, 'Start a single-cycle block that is longer than the DMA count, as a real card does', is another case)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-AI8-A1, plan fd1de08d: A4 `16 interrupts before DAh, one more after it yes, none after that yes, interrupts after the move 8` in all ten; tonecheck `SW+0.3-1.0 s silence: RMS -19.3 dBFS FAIL` in 3 of the 10 (fd1de08d-006, -007, -009: the old buffer still sounding), silence in the other 7. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate, 3 of 10 on a1 (the pin 10 of 10). Evidence: emulator (plans ed15c007, 0add08f0, fd1de08d), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-AI8-A2 `fail: 10` (0f027f1c-101 to 110), harness retakes not counted. A4 `16 interrupts before DAh, one more after it yes, none after that yes, interrupts after the move 8` in all ten as on a1; tonecheck `SW+0.3-1.0 s silence ... FAIL` (the old buffer still sounding) in 2 of the 10 (0f027f1c-108, -109) where a1 had 3 of 10: the same fault, its rate within the spread of ten runs

### CAND-12 Tier 2, T2X-S16ODD1: a 16-bit stereo auto-init block of an odd count of samples, shorter than its buffer, is refused: no sound and no interrupt (found 26 Oct 2026, open; upstream candidate: fails on a1 too (the D9h exit), 27 Oct; pin and a1 sections, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, one identical line for these steps (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; the author names Surface Tension (below). The census can look for Bxh/Cxh commands with a stereo mode byte and an odd sample count.
Affected: Surface Tension by the author's note; others not known. Controls: C0 PASS 10/10 (T2C0-S16ODD1, plan 2224f8c2: 86Box's own card plays each step, 15 interrupts at 22050 Hz and 30 at 44100, the tone left and the right silent); C1 not applicable.
Structure (the owner, 28 Oct 2026, question 28): one row, two observed sections, pin and a1, under one expectation and citation; the upstream report is written from the a1 section; a Hypothesis per build where the mechanism differs. The a1 section is the row's former 0.9.5-a1 line, its text unchanged.
Observed, pin: in all ten C2 runs (plan 96dbfaff, folders 96dbfaff-001 to -010): B6h with mode 30h or 20h and a length of 1138h (4409 samples, an odd count) over a buffer of 4410 whole frames (17640 bytes; channel 5, mode 59h, word count 2273h) gives no sound and no interrupt: T2.TXT `SS22: 0, no, no, 82h FFh then FFh; SU22: 0, no, no, 82h FFh then FFh; SS44: 0, no, no, 82h FFh then FFh; SU44: 0, no, no, 82h FFh then FFh`, tonecheck `SS22+0.1-1.1 s L 2002 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL` and the same for the other three. Even counts over the same kind of buffer play (T2X-S16AI's SS22 and SU22, plan d085604b). Expected: the guide is silent on an odd stereo count (wLength, "the number of 16-bit samples less 1", SBG:3864; an interrupt at the end of each block, SBG:2164-2165); both emulators play it on, an interrupt a block, the frames still paired (EMUSRC: DOSBox-X src/hardware/sblaster.cpp at 97ff66a, SB_INFO::GenerateDMASound keeps the odd last sample for the next transfer, `remain_size`; 86Box src/sound/snd_sb_dsp.c at 6311adc, sb_poll_o reads two words a frame and plays whole frames, one sample over), so emulation decides (rule 1): it plays. Grade emulator.
Also T2X-S16ODD-M (27 Oct 2026; plan ddd99d59, FAIL 10/10, the same line in every run): with T1A's track 2 playing the same refusal, T2.TXT `SS22: 0, no, no` to `SU44: 0, no, no`; each step ends 0.22 to 0.27 s after its tick, so tonecheck reads it too short to judge (NOT_JUDGED, which counts toward no candidate: the evidence here is T2.TXT's line); the CD's 1 kHz on without a drop. C0 PASS 10/10 (T2C0-S16ODD-M, plan dcfe1886).
Not CAND-10's cap (the owner's question, 27 Oct 2026; measured): T2X-S16AIH's SS44 has the same buffer as S16ODD1's SS44, 4410 frames, 17640 bytes, under 32 KB, and plays on the pinned C2 with blocks of 4410 samples (plan b77d8093 `pass: 10`, `SS44: 30, yes, yes`); with blocks of 4409 it is refused (96dbfaff, ddd99d59). Same routine, another test: `.large_block`'s whole-frames test on the block (trap.asm:1516-1520), not its 32 KB test on the buffer (CAND-10); the author's notes fix them in separate lines (0.9.4, RELEASE-NOTES.md:166, odd counts; 0.9.4-a3, :37, 64 KB buffers).
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): guest. Plan 96dbfaff: one run of exact zeros on every channel in each capture, 4019 to 4074 ms, the whole case; no fade, not on the buffer edge, not one buffer long; T2.EXE's own count: 0 interrupts each step.
Trace: by reading, at the pinned SHA: src/audio/trap.asm `.large_block`, after the buffer's own checks (1501-1511), refuses a block that is not whole frames unless it is longer than the buffer: `cmp edx, ebx` / `ja .block_aligned` / `test edx, eax` / `jz .block_aligned` / `jmp .command_unsupported` (1516-1520), so the B6h is dropped. The rule beside it is ours (`odd-long-block`, HMI's ESS driver: a block longer than its buffer need not be whole frames). Single-cycle blocks skip the test (`.validate_dma`, 1474-1475): T2.EXE S16ODD2, held on STATE question 14. Minimal reproduction: `T2.EXE S16ODD1` under C2 (matrix T2X-S16ODD1), any step.
Hypothesis, pin (labelled, not tested): the author's Beta 0.9.4 (fork main, RELEASE-NOTES.md:166): "Accept stereo DMA blocks with an odd number of 16-bit samples. This fixes missing sound effects in Surface Tension." The pinned line predates it; his a6 and a1 test only the buffer for whole frames in that path (a6 trap.asm `.buffer_size`, 1290-1303), not the block. Our merge-a6 (02193d1, trap.asm:1648-1652) kept our block test beside his sizes (the merge table's "our rule for a block longer than its buffer", line 562 above), so by reading it still refuses these blocks: against the merging rule (his fix kept where both sides touched the behaviour), built, not run. His fix is taken under that rule, not rewritten; the HMI rule stays only where his does not cover it. Evidence: emulator (plans 2224f8c2 and 96dbfaff), dynarec off. Hardware: UNCONFIRMED.
Observed, a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none new (reading, a1 c5531c8 against a6 8252786: no hunk touches the block test; his fix is 0.9.4, in the Hypothesis)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-S16ODD1-A1, plan 81daa1fc `fail: 10`, a different failure: the odd block plays (tonecheck PASS, every format) and its interrupts come, but after D9h the one more interrupt never comes: T2.TXT `SS22: 15, no, no, 82h 02h then 00h` and the same for SU22 (15), SS44 and SU44 (30) in all ten (the wait for it timed out). Even blocks exit right on a1 (T2X-S16AI-A1, 3694b485). The pinned build's refusal is gone on a1 (the author's 0.9.4 note, RELEASE-NOTES.md:166 at c5531c8, quoted in the Hypothesis); the exit after D9h for an odd block fails. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate, for the D9h exit (SBG:4020-4030). Evidence: emulator (plans 96dbfaff, 81daa1fc), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-S16ODD1-A2 `fail: 10` (0f027f1c-121 to 130), harness retakes not counted. The same result and the same lines as a1.
Hypothesis, a1 (labelled, not tested; by reading, in part): the mechanism differs from the pin's (the pin refuses the block; a1 plays it). a1's D9h path (src/audio/trap.asm:894-941 at c5531c8) sets the exit frame from the blocks consumed, rounded up to a whole block, then turned into frames by a shift (`shr eax, cl` by the frame shift, 912-913 and 930-931); a block of 4409 16-bit samples (1138h, the count in samples, SBG:3864) is 8818 bytes, 2204.5 stereo frames, so the shift drops the half frame and the exit frame falls half a frame short of a block's end; whether the one more interrupt is lost there was not traced. The upstream report: the case and its T2.TXT line; the cause left to the author.

### CAND-13 Tier 2, T2X-S16ODD2: 16-bit stereo single-cycle blocks of an odd count of samples start every other block on the right channel: the channels swap block by block (found 26 Oct 2026, open; upstream candidate: fails on a1 too, 27 Oct; pin and a1 sections, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing checks in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that send single-cycle stereo blocks of an odd count are not known (the census can look for B0h-B3h with a stereo mode byte and an odd sample count).
Affected: not known. Controls: C0 not available: 86Box's own card gives no interrupt for this block (86ODDSC, an emulator row); the control is DOSBox-X at T6 and the judge the CT2291 in AKIT (the owner, 26 Oct 2026, question 14). C1 not applicable.
Structure (the owner, 28 Oct 2026, question 28): one row, two observed sections, pin and a1, under one expectation and citation; the upstream report is written from the a1 section; a Hypothesis per build where the mechanism differs. The a1 section is the row's former 0.9.5-a1 line, its text unchanged.
Observed, pin: in all ten C2 runs (plan a0c1f221, folders a0c1f221-001 to -010): B0h with mode 30h or 20h and a length of 1138h (4409 samples), each block from where the last one ended, the channel and B0h sent again at each interrupt; every block's interrupt comes (T2.TXT `SS22: 15 blocks, 15 interrupts, 82h 82h then 80h; ... SS44: 29 blocks, 29 interrupts, ...`, PASS), but the tone, written left only, comes out left and right in turn, block by block (a0c1f221-001, quarter-block windows: `LLL-RRR-LLL-RRR`): tonecheck `SS22+0.1-1.1 s R silence: RMS -27.7 dBFS FAIL` and the same on SU22, SS44 and SU44, 40 readings from -27.4 to -27.9 dBFS, the left channel at about the same level. Expected: the guide gives the 16-bit stereo order, a left word then a right word for each sample (SBG:1230-1237), and the count in 16-bit samples, one word each (SBG:3864; "2K of 16-bit samples" for half of an 8 KB buffer, SBG:2161-2164); it says nothing on where a block of an odd count leaves the next one: silent, and the hardware decides (the CT2291 in AKIT). DOSBox-X keeps the odd last sample and pairs it with the next block's first, so the right channel stays silent there (src/hardware/sblaster.cpp at 97ff66a, SB_INFO::GenerateDMASound, `remain_size`): the control at T6, grade emulator; not yet run.
Also T2X-S16ODD2-M (27 Oct 2026; plan 8b7732c9, FAIL 10/10, the same checks in every run): with T1A's track 2 playing, every block and interrupt in T2.TXT as T2X-S16ODD2's, and the right side holding the card's tone at -24.9 dBFS in its band in all four steps (`SS22+0.1-1.1 s R 2002 Hz quiet among others: -24.9 dBFS FAIL`), the CD's 1 kHz on without a drop. Its C0 twin held as T2C0-S16ODD2's (question 14).
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): not applicable: the failing check is sound where silence is due (the right channel), not silence.
Trace: by reading, in part, at the pinned SHA: each block's source is the channel's current address at the command (src/audio/trap.asm 1625, kept as game_offset and game_segment at 1677-1679), and single-cycle blocks skip the frame test that refuses CAND-12's auto-init blocks (`.validate_dma`, 1474-1475); the capture shows each block's first word taken as left, so after an odd block the next starts on a right word. Where the odd last word goes was not traced. Minimal reproduction: `T2.EXE S16ODD2` under C2 (matrix T2X-S16ODD2), any step.
Hypothesis, pin (labelled, not tested; mine): keeping the odd last word of a stereo block and pairing it with the next block's first, as DOSBox-X does, would keep the channels; whether the CT2291 does that, plays the half frame, or drops it is what AKIT decides. The author's 0.9.4 note on odd blocks (RELEASE-NOTES.md:166) concerns accepting them; his a1 mixer names no carry of an odd word (read for "odd", "leftover" and the like only). Evidence: emulator (plan a0c1f221), dynarec off. Hardware: UNCONFIRMED.
Observed, a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk touches the stereo fetch)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-S16ODD2-A1, plan 937c49e7 `fail: 10`: signed, the same swap: SS22 and SS44 every block and interrupt, the right side holding the tone (`SS22+0.1-1.1 s R silence: RMS -21.8 dBFS FAIL`, SS44 -21.6 dBFS) in all ten; unsigned, refused on a1 where the pin plays it: `SU22: 0 blocks, 0 interrupts, a block's interrupt never came, 82h FFh then FFh` and the same for SU44, all ten. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate; the unsigned refusal is a1's own (not read). Evidence: emulator (plans a0c1f221, 937c49e7), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-S16ODD2-A2 `fail: 10` (0f027f1c-131 to 140), harness retakes not counted. The same result and the same lines as a1.
Hypothesis, a1 (labelled, not tested; by reading, in part): signed, the same swap as the pin, mechanism not read on a1. Unsigned, the mechanism differs: the pin plays the unsigned case that a1 refuses (`SU22: 0 blocks`), so on that half a1 is behind the pin. a1's single-cycle checks (src/audio/trap.asm:1364-1390 at c5531c8) refuse a block when the channel's remaining count is zero (1381-1384) or the 16-bit buffer is over 64 KB (1370-1371); why the unsigned block meets one of them, or another, was not traced. The upstream report: the swap (signed) and the refusal (unsigned) as two lines.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: the case ran with the driver in (B01, B13), and which side the tone is on after an odd block was not listened for. The card gives an interrupt for every odd block (A01: 15, 15, 30 and 30), as uCDD does.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): his refusal of unsigned blocks is confirmed (K01, and K13 with a CD track): SU22 and SU44 give 0 blocks and no interrupt, where the card without uCDD gives 15 and 30 (A01). The signed blocks play, 15 and 30 interrupts; which side they are on was not listened for, so of the swap this kit says nothing, as AKIT did not. One run each; the bench's a4: the same lines, 3 of 3 (plan 090fb4f5).

### CAND-14 Tier 2, T2X-S16ON8: mixer 81h written with no 16-bit channel bit is ignored, and 16-bit samples cannot move on the 8-bit channel: no sound, no interrupt (found 26 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, one identical line (Tier 2; the template's 3/3 is the sweep's; run 001's first capture HARNESS_ERROR, taken again).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; DigPak's SB16 driver writes 81h = 02h (the sound engine library, digpak.md, "81h written"), and the author names The Horde (below).
Affected: The Horde by the author's note; DigPak's games by reading; others not known. Controls: C0 PASS 10/10 (T2C0-S16ON8, plan cd52e937: 86Box's own non-PnP SB16 takes the write, `81h 22h, written 02h, reads 02h`, and plays all four formats through channel 1); C1 not applicable.
Observed: in all ten C2 runs (plan dc6405c7, folders dc6405c7-001 to -010): 81h written 02h (channel 1's bit alone) reads back 22h, and B6h on channel 1 (mode 59h, byte counts) gives no sound and no interrupt: T2.TXT `81h 22h, written 02h, reads 22h; ... MS22: 0, no, no, 82h FFh then FFh; MU22: 0, no, no, 82h FFh then FFh; SS22: 0, no, no, 82h FFh then FFh; SU22: 0, no, no, 82h FFh then FFh`, tonecheck `MS22+0.1-1.1 s 2002 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL` and the same on the other three. Expected: the CT2291's (vsb-spec.md 9.4, VSB:570-603, changed 26 Oct 2026 on the owner's word, question 15): its 81h takes the write (HWPROBE 19 Oct 2026, `X W81 22 20 20 22 22`; F12), and with no 16-bit channel bit set, only an 8-bit one, 16-bit data moves on that 8-bit channel (SBG:1136-1138). (Struck 27 Oct 2026 with vsb-spec 9.4's caveat, rule 7; the old text: "PnP boards differ, their 80h and 81h read only (SBG:1140-1148); the virtual card presents the CT2291." The CT2291 is a non-PnP SB16: SBG:1100-1106 decides.) What the CT2291 does with the transfer itself was not measured: the hardware kit judges it (STATE's AKIT list).
Also T2X-S16ON8-M (27 Oct 2026; plan 0759ed5c, FAIL 10/10, the same line in every run): with T1A's track 2 playing, 81h reads back 22h after 02h was written and every format is refused (`MS22: 0, no, no` to SU22); each step too short to judge in tonecheck (NOT_JUDGED, which counts toward no candidate: the evidence is T2.TXT's line); the CD's 1 kHz on without a drop. C0 PASS 10/10 (T2C0-S16ON8-M, plan 4856be64).
Status (rule 7 form). Old text (27 Oct 2026, the hold, withdrawn the same evening): "Held (the owner, 27 Oct 2026, from rules-bot): pending the CT2291's answer in AKIT (T2X-S16ON8: 16-bit samples on the 8-bit channel after 81h is written with the 8-bit channel's bit alone). The decision called the CT2291 a PnP card; the hardware record says otherwise: HWPROBE 19 Oct 2026 measured its 81h taking the write (`X W81 22 20 20 22 22`; F12), which SBG:1140-1148 says a PnP board's 81h does not ('read-only'); vsb-spec 9.4 and question 15 follow the measurement. Put to the owner as STATE question 24, with the judgeable row he asked for (UCDD.CFG and BLASTER without a high DMA channel), which cannot be configured as asked: the config reader takes the virtual high channel only from 5, 6, 7 in the pinned build and in the author's line (setup/config_file.asm, dma16_values), and his 0.9.3d path is switched by the guest's 81h write (merge-a6 sb_mixer.asm:31-39), not by the configuration." New text (the owner, 27 Oct 2026, from rules-bot, correcting his ruling): CAND-14 is not held; a plain candidate against SBG: the CT2291 is a second-generation, non-PnP SB16, on which 80h and 81h are written as any mixer register (SBG:1100-1106; the DMA select and 16-bit data on an 8-bit channel, SBG:1131-1138); the CT2291 in AKIT (T2X-S16ON8) confirms. The PnP caveat is struck from vsb-spec 9.4 and from question 15's record. The second row he asked for, the author's 0.9.3d shape (BLASTER without a high channel, the game's 81h write, 16-bit on channel 1), is T2X-S16ON8-NOH.
Also T2X-S16ON8-NOH (27 Oct 2026; plan 86e1bfc6, FAIL 10/10, the same line in every run): the author's 0.9.3d shape, BLASTER without H (A220 I5 D1 T6) and the game's 81h write with channel 1's bit alone: 81h reads back 22h and every format is refused (NOT_JUDGED in tonecheck; the evidence T2.TXT's line). C0 PASS 10/10 (T2C0-S16ON8-NOH, plan fe1c914d). UCDD.CFG keeps its virtual high channel 5, the only kind it holds.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): guest. Plan dc6405c7: one run of exact zeros on every channel in each capture, 4128 to 4183 ms, the whole case; no fade, not on the buffer edge, not one buffer long; T2.EXE's own count: 0 interrupts each step.
Trace: by reading, at the pinned SHA: the virtual 81h is built from the setup's channels and a write does not change it (src/audio/sb_mixer.asm:27, 255-283); UCDDSET offers only channels 5 to 7 for the virtual 16-bit DMA (src/setup.asm:631-636); the trap takes every 16-bit transfer from the high controller's virtual channel (src/audio/trap.asm:1449-1455, its ports by guest_dma16 at 524-560), which T2.EXE left unprogrammed, so its count reads as one word and `.large_block` refuses the B6h (`cmp ebx, 512` / `jb .command_unsupported`, 1501-1503). Minimal reproduction: `T2.EXE S16ON8` under C2 (matrix T2X-S16ON8), any step.
Trace, step by step (the owner, 27 Oct 2026, from rules-bot: say how the result stands against the 0.9.3d note). What T2.EXE S16ON8 does (dos/src/t2/t2.asm): (1) 81h read (22h: channels 1 and 5), written 02h (channel 1's bit alone: `mov ah, 1` / `shl ah, cl` with cl = BLASTER's D), read back; the C0 card answers 02h, the pinned C2 22h; (2) channel 1 programmed by dma_auto: mask (0Ah), flip-flop (0Ch), mode 59h (0Bh: channel 1, single, auto-init, read from memory), the buffer's page, address and byte count less one, unmask; (3) B6h (16-bit output, auto-init, FIFO; s16_start), the mode byte (10h signed mono, 00h unsigned mono, 30h signed stereo, 20h unsigned stereo), the block length in 16-bit samples less one (half the 0.2 s buffer). "Refused" in T2.TXT is `MS22: 0, no, no, 82h FFh then FFh`: 0 interrupts before D9h, no interrupt after D9h, the third flag left unset because the step ended on its wait for a first interrupt, and 82h never read at an interrupt (FFh, the value before any). In the pinned build (count-position 546b389): the 81h write is not taken (src/audio/sb_mixer.asm:27-31: "80h-82h are read only"; the virtual 81h built from the setup's channels, 255-283), so the read-back is 22h; the B6h is a 16-bit transfer, taken from the high controller's virtual channel (trap.asm:1449-1455: `mov si, dma16`), which T2.EXE never programmed, so its count reads as one word and `.large_block` drops the command (`cmp ebx, 512` / `jb .command_unsupported`, 1501-1503): no sound and no interrupt. Related entry, the author's 0.9.3d note (fork main 8252786, RELEASE-NOTES.md:136): "Support Sound Blaster interrupt detection with high DSP time constants and 16-bit audio through an 8-bit DMA channel. This fixes sound card detection and sound effects in The Horde." Its shape in his code (a6; merge-a6 02193d1): a guest write to 81h is stored and, with no 16-bit channel bit set, sets sb_dma16_low (sb_mixer.asm:31-39); a 16-bit transfer then takes the 8-bit channel (trap.asm:1550-1556). That is the shape the test drives: the same. It is not a regression in the pinned build: the pinned line is on top of 0.9.3b (its RELEASE-NOTES.md opens "These changes are on top of Beta 0.9.3b") and never had the 0.9.3d support; CAND-14 is the pinned line lacking the author's 0.9.3d fix, which merge-a6 carries, built, not run. No narrowing row: the test is the note's shape (T2X-S16ON8; the BLASTER-without-H variant T2X-S16ON8-NOH).
Hypothesis (labelled, not tested): the author's Beta 0.9.3d (fork main, RELEASE-NOTES.md:178): "Support Sound Blaster interrupt detection with high DSP time constants and 16-bit audio through an 8-bit DMA channel. This fixes sound card detection and sound effects in The Horde." His a1 stores an 81h write and sets `sb_dma16_low` when no high-channel bit is set (src/audio/trap.asm:445-470, `.dma_select`; a6 437-459). The pinned line predates it; our merge-a6 carries it (02193d1: sb_mixer.asm:39, trap.asm:1556; the merge table's "with his 81h write", line 553 above), built, not run. His fix is taken under the merging rule, not rewritten. Evidence: emulator (plans cd52e937 and dc6405c7), dynarec off. Hardware: UNCONFIRMED; the CT2291 in AKIT judges.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none new (reading, a1 c5531c8 against a6 8252786: no hunk touches `.dma_select`; his fix is 0.9.3d, in the Hypothesis)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-S16ON8-A1, plan 1f4c4a00 `pass: 10` (81h written 02h reads 02h; every format plays on channel 1, the tone at 2000.0 Hz). Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): the fork line lacks the upstream fix: the author's 0.9.3d note (fork main 8252786, RELEASE-NOTES.md:136, quoted above); moved to B's backlog. Evidence: emulator (plans dc6405c7, 1f4c4a00), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-S16ON8-A2 `pass: 10` (0f027f1c-071 to 080), harness retakes not counted. The same result and the same lines as a1.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed: without uCDD 81h takes 02h and all four formats give their 15 interrupts on channel 1 (A06); with the pin 81h stays 22h and none comes (B06). The sound was not judged.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen, by the program's own check: 81h takes 02h and all four formats give their 15 interrupts (K06), as the card does without uCDD (A06). One run; the bench's a4 passes 3 of 3 (plan 090fb4f5).

### CAND-15 Tier 2, T2X-PROST: on the virtual SB Pro the data's first byte after the procedure's silent byte goes left, where the guide read literally and both emulators send it right: the channels swapped (found 26 Oct 2026, open; upstream candidate: fails on a1 too, 27 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing checks in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; every game that plays SB Pro stereo by the guide's procedure would have its channels the other way round from 86Box and DOSBox-X (not surveyed).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-PROST, plan e555a482: 86Box's own SB Pro v2 sends the tone right, the left silent); C1 not applicable.
Observed: in all ten C2 runs (plan 04866e8f, folders 04866e8f-001 to -010): T2.TXT PASS (15 interrupts a step, the silent byte's interrupt, the reset answered AAh, none after), but the tone, written in each pair's first byte, comes out left: tonecheck `ST11+0.1-1.1 s R 2000 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL; ST11+0.1-1.1 s L silence: RMS -24.6 dBFS FAIL` and the same at ST22, all ten runs. PROST2 under C2 (plan 716a3de7, EMU_DISPUTE, reported, not judged) has its three transfers left as well, where 86Box has them right (plan c81f7242). Expected: vsb-spec.md 7.4 as changed on 26 Oct 2026 (the owner, question 16): the guide read literally, the silent byte is the first digitized sound data byte and goes left, the data's first byte right (SBG:2394-2396, 1954-1960); both emulators (EMUSRC: 86Box src/sound/snd_sb_dsp.c at 6311adc, the toggle reset to the right at every DMA start; DOSBox-X src/hardware/sblaster.cpp at 97ff66a, the silent byte carried into the next transfer, remain_size). Grade emulator; hardware UNCONFIRMED (no SB Pro on the bench or the PC; an SB Pro 2 on the owner's missing-hardware list).
Also T2X-PROST-M (27 Oct 2026; plan 6615af3e, FAIL 10/10, the same checks in every run): with T1A's track 2 playing, the tone on the left in its band (-22.1 dBFS in ST11, -21.7 in ST22), the right's 2 kHz at -87 dBFS, the CD's 1 kHz on without a drop; T2.TXT PASS, as T2X-PROST's. C0 PASS 10/10 (T2C0-PROST-M, plan 9caca7c2).
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): guest. Plan 04866e8f: the right channel alone exact zero for 100 ms or more in all 10 captures while the left plays the tone (the recorder zeroes every channel); the runs of exact zeros on every channel (768 to 834 ms, one a capture) are none of the stall's shapes and fall outside the failing checks.
Trace: by reading, at the pinned SHA: the legacy commands take the mixer's stereo switch for output (src/audio/trap.asm 1316-1318) but play a transfer whose length word is 0, one byte, as mono (`test ax, ax` / `jz .legacy_mono`, 1327-1328), so the silent byte leaves nothing behind; each stereo transfer starts its frames at its own first byte, taken as left (frame shift 1, 1330). Minimal reproduction: `T2.EXE PROST` under C2 (matrix T2X-PROST), either step.
Hypothesis (labelled, not tested; mine): taking the one-byte transfer into the stereo stream when the switch is on, and keeping its byte's place for the next transfer as DOSBox-X does, would send the data's first byte right; whether a reset between transfers clears that, as DOSBox-X does and 86Box does not need to, is PROST2's open question. None of the author's release notes names the SB Pro's channel order (a1's RELEASE-NOTES.md read for "stereo", "left", "swap"); two older ones concern odd or short stereo transfers: RELEASE-NOTES.md:319 (Beta 0.9.1c), "Support combined SB Pro mixer writes and odd-length stereo transfers" (Battle Chess in SB Pro mode), and :359 (Beta 0.9.1), the "short stereo transfer used by Archimedean Dynasty during sound detection"; what they do with a one-byte transfer was not read. Evidence: emulator (plans e555a482 and 04866e8f), dynarec off. Hardware: UNCONFIRMED.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: none (reading, a1 c5531c8 against a6 8252786: no hunk touches the legacy commands' stereo)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-PROST-A1, plan fc0a98b9 `fail: 10`, the same: T2.TXT PASS, the tone on the left (`ST11+0.1-1.1 s L silence: RMS -18.6 dBFS FAIL`, the same at ST22) and nothing on the right, all ten. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate. Evidence: emulator (plans 04866e8f, fc0a98b9), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-PROST-A2 `fail: 10` (0f027f1c-141 to 150), harness retakes not counted. The same result and the same lines as a1.
Firmware re-read (the owner, 28 Oct 2026: PROST's expected result against the CT1341's 3.02, grade [fw], cited by command and behaviour; rule 7: the row's text above unchanged, this added): silent. The 3.02 sends 14h's single byte, 1Ch's and 90h/91h's bytes from the DMA to its one DAC port the same way and keeps no channel state (FW302, vsb-spec 7.4); the left and right alternation is the CT1345 mixer's, undocumented. The expectation stands as vsb-spec 7.4 has it (emulation decides: the data's first byte right); the label stands; an SB Pro 2 decides when one is on hand.
Re-graded (the owner, 28 Oct 2026, from rules-bot; rule 7: the Expected line above, grade emulator, superseded and kept): data sheet, two manufacturers. The CT1345 sends the first byte after the switch left and its toggle persists (SBG:2393-2395, 2476-2478; the silent primer, SBG:1845-1854), so the application's first byte goes right; the ESS starts every transfer right (ES1868:2457-2459). Either way the data's first byte is the right channel, where the pinned build and a1 put it left: CAND-15 stands, stronger. The firmware re-read above (silent) stands beside it. Hardware: the PC's ES1868 in AKIT for the ESS's side; an SB Pro 2 is now low priority (vsb-spec 7.4).

### CAND-16 Tier 2, T2X-TIMERSTOP: with the timer stopped, CD audio drops out for 307 ms 1.73 s later, until IRQ 0 comes back: the CD queue is refilled only from the timer interrupt for a real-mode program (found 26 Oct 2026; the fork line lacks the upstream fix, B's backlog, 27 Oct; LACKS-FIX, 28 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_AUDIO (the CD audio; CAND-6 the same), FAIL 10/10 under C2, the same failing check at the same place in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; every real-mode program that stops or slows PIT channel 0 for more than about 1.7 s while a CD track plays would lose the track's audio until its timer comes back (not surveyed; the author's notes name Future Dimension and Judge Dredd, RELEASE-NOTES.md:132).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-TIMERSTOP, plan 8c669cc2: 86Box's own drive plays on through the stop, no gap, closing beep -0.000 s in 8, +0.010 and +0.020 s in one each); C1 not applicable.
Observed: in all ten C2 runs (plan 1279f08e, runs 1279f08e-001 to -010, recorded 26 Oct 11:33Z on the Logo=0 bench): T2.TXT PASS (channel 0 stopped for 36 ticks, 1977608 us on the TSC; 16015 interrupts of 16015 at 8000 Hz), the 1000 Hz tone in every phase's window (SNR 214 dB), but tonecheck `STOP+-0.5-2.5 s gaps of 20 ms or more: +1.73 s 307 ms ringing (the guest) FAIL` (and the same gap seen from RATE, `+-0.25 s` or `+-0.24 s`), all ten; the closing beep -0.000 s in nine, +0.010 s in one. The gap ends about 57 ms after channel 0 runs again. Expected: a drive plays its audio until its sectors are exhausted or a STOP, whatever the caller's interrupts do (MSC:1040-1042; HOSTCD M-12, 94-95, "a drive's audio does not depend on the game's interrupts"); the timer stopped by a control word and no count raises no interrupt (INTEL94:17304-17420). Grade emulator (the CD path under uCDD is uCDD's own, not 86Box's drive).
Observed, pin, protected mode (28 Oct 2026): T2X-W-TIMERSTOP (T2D4GW.EXE TIMERSTOP MIX under DOS/4GW, ring 3 under uCDD's host; the same phases, the CD's play and stop through INT 31h 0300h), plan bc67c0af `pass: 10` (runs bc67c0af-001 to -010): the 1000 Hz tone in every phase and no gap of 20 ms or more, the 36-tick STOP included, where the real-mode case loses 307 ms 1.73 s into it; 16015 interrupts of 16015 at 8 kHz; the closing beep +0.060 or +0.070 s, the guest's (no underrun; the BIOS count 63.5 to 64.2 ms behind the TSC, the trap cost of RATE's reflections and STOP's polling; tonecheck GUEST_LATE). C0 27da659d `pass: 10`; L4 2378bb31 `fail: 1` (T1AP). So the dropout is a real-mode program's, as the row's title says; why a protected-mode client's stop does not starve the queue is not traced.
Stall or guest (the owner, 26 Oct 2026: a Tier 2 FAIL on exact digital zero is judged by hand before it is a candidate; thresholds.toml [stall], STALLCAL; measured 27 Oct 2026 on every capture of the plan): guest. Plan 1279f08e: one run of exact zeros on every channel in each capture, 306 to 307 ms (15 buffers), the same within 1 ms in all ten, ringing into it (edge(): rings), no fade, not on the buffer edge; the closing beep -0.000 s; C0 plays through (8c669cc2).
Trace: by reading, at the pinned SHA: the refill runs inside the timer interrupt (src/audio/background.asm cd_timer, on INT 08h, 11-88; installed by resident_init.asm 146-159), 16 KB a pass, and only while the queue is under 448 KB of its 512 KB (44); the SB16 period handler marks a refill wanted (src/audio/sb16.asm 486-506, cd_refill_pending) but only the DPMI host acts on that, for its own client (background.asm 46-55, cd_deferred_refill 91 on); a real-mode program gets no refill without IRQ 0. Two seconds into the play the queue holds about 305 KB, 1.73 s of audio at 176400 bytes a second: the gap's place. Minimal reproduction: `T2.EXE TIMERSTOP 8000 MIX` under C2 (matrix T2X-TIMERSTOP).
Hypothesis (labelled, not tested; the author's): his 0.9.4-a3, RELEASE-NOTES.md:132, "Fill the CD-Audio queue from the Sound Blaster interrupt when a game stops the timer. This fixes the CD-Audio in Future Dimension and Judge Dredd"; merge-a6 keeps his timer refill with its entry from the audio IRQ (ISSUES.md UPA6, the merge table, background.asm row): built, not run, so whether merge-a6 passes TIMERSTOP is the harness's to say once the freeze allows. His 0.9.5-a1 changes it again (RELEASE-NOTES.md:12, "Fill the CD-Audio queue from the audio interrupt only when the timer stops or the queue is almost empty"). The older 0.9.3d note (RELEASE-NOTES.md:229, refills kept while games stop the BIOS timer, SuperKarts) is what the pinned build's deferred refill does for the host's own clients. Evidence: emulator (plans 8c669cc2 and 1279f08e), dynarec off; the planted T2L4-TIMERSTOP (T1AP, track 2 at 440 Hz) 5441bf40 `fail: 1`, `PLAY+0.5-1.5 s 1000 Hz: 0/1 windows (peak 440.0 Hz, SNR 217 dB) FAIL`. Hardware: not run.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: claimed by the note above (RELEASE-NOTES.md:12; not run)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-TIMERSTOP-A1, plan e94f7425 `pass: 10` (channel 0 stopped 36 ticks; track 2's 1000 Hz through PLAY and STOP, no gap). Label (rule 7: the old, CANDIDATE_UCDD_AUDIO against the pinned C2): the fork line lacks the upstream fix: the author's 0.9.4-a3 note (RELEASE-NOTES.md:83 at c5531c8, quoted in the Hypothesis), changed again in 0.9.5-a1 (RELEASE-NOTES.md:12 at c5531c8); moved to B's backlog. Evidence: emulator (plans 8c669cc2, 1279f08e, e94f7425), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-TIMERSTOP-A2 `pass: 10` (0f027f1c-151 to 160), harness retakes not counted. The same result and the same lines as a1.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day): T2X-TIMERSTOP-A4 `pass: 10`, as on 0.9.5-a2, and T2X-W-TIMERSTOP-A4 `pass: 10`, as on the pin (it was not run on 0.9.5-a2; plan c462fe9c): his change to the refill request in a4 does not bring the gap back. No case counts the refill requests themselves.
At 64 frames (31 Dec 2026; item 3 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan 05ba56d4, three runs each, emulator, dynarec off): the pin `fail: 3`, 304 ms with no CD audio 1.73 s after the stop, as at 32 (307 ms) and at 128 (304 to 307 ms); 0.9.5-a4 `pass: 3`. The period does not matter here.

### CAND-17 Tier 2, T2X-DMAMCR: after an 8237 master clear and the channel set up again, the block interrupt comes at once, not after the rest of the interrupted block (found 27 Oct 2026, open; upstream candidate: fails on a1 too, 27 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing check in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that master-clear the 8237 during playback: the author names Assault Rigs, Oscar and The End of the World for the master clear (0.9.4-a3, merge-a6 RELEASE-NOTES.md:130), whether any of them depends on where the next interrupt comes is not known.
Affected: not known. Controls: C0 PASS 10/10 (T2C0-DMAMCR, plan 9b053b5b: 86Box's own card keeps the DSP's block, 2034 bytes left, due 92244 us, the interrupt 92194 to 92241 us after the set-up); C1 not applicable.
Observed: in all ten C2 runs (plan 22599c44, runs 22599c44-001 to -010; -007's first take, kept as .stall1, misread by tonecheck at midnight and taken again): half a block after a block interrupt the channel's count read 1998 to 2018 bytes left of the block, then the master clear (port 0Dh), 27 ticks with no interrupt (right), then the channel set up again: the first interrupt came 89 to 725 us after the unmask, against 90612 to 91519 us due. T2.TXT `FAIL DMAMCR ... 2011 bytes of the block left, due 91201 us after the set-up; the first interrupt came 176 us after it (within 2000); during the clear 0 interrupts (none) ...`. Expected: the first interrupt after the remainder of the interrupted block: the master clear is the DMA controller's ("the same effect as the hardware Reset ... the Mask register is set", 8237:485-491) and the block counter is the DSP's (SBG:1590-1591, 1652-1668, 3604-3612); the owner, 27 Oct 2026.
Stall or guest (the owner, 26 Oct 2026): not applicable: no silence judged; the failing check is the guest's own time of an interrupt.
Trace: by reading, in part, at the pinned SHA: the master clear marks the owned channel masked and keeps the output ring's channel unmasked (src/audio/trap.asm 612-631); the fork's note says the stream stops and resumes "as the controller would" (RELEASE-NOTES.md:47); where the block count stands at the resume is not traced. Every interrupt came within one output period (0.73 ms at 32 frames) of the unmask. DMAMC's MS phase under C2 (plan 98fb5e2c: 9 interrupts in 27 ticks in three runs, 8 on C0 in all ten) fits it. Minimal reproduction: T2X-DMAMCR.
Hypothesis (labelled, not tested; mine): the virtual DSP's bytes into its block are not kept across the clear, or the position is re-based to the new address so that a block end is crossed at the first output period; keeping the DSP's count of the block where the transfer stopped, and counting on from the set-up, would give the remainder.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: the reading-grade line replaced by a plan; rule 7, the old line: "0.9.5-a1: adds a starved state (sb_starved) cleared at each unmask of the owned channel (a1 c5531c8 against a6 8252786, src/audio/trap.asm); its release notes name no master clear change; whether it moves the first interrupt after a set-up is not read further (a1 read-only). Related: DMAMASK (a single mask, open). Evidence: emulator (plan 22599c44), dynarec off. Hardware: UNCONFIRMED (AKIT: the CT2291 confirms; 86Box can be as wrong here as uCDD, the owner 27 Oct 2026)."): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt), T2X-DMAMCR-A1, plan 6a3448dc `fail: 10`, the same: the first interrupt after the set-up 384 to 758 us after the unmask, against 92154 or 92879 us due, all ten; none during the clear. This answers the line to check below: a1 does not keep the DSP's block across a master clear. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): upstream candidate. Evidence: emulator (plans 22599c44, 6a3448dc), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-DMAMCR-A2 `fail: 10` (0f027f1c-161 to 170), harness retakes not counted. The same result and the same lines as a1.

Line to check at the re-pin (the owner, 27 Oct 2026): the author's 0.9.5-a1, RELEASE-NOTES.md:15-17 (c5531c8): "Start a single-cycle block that is longer than the DMA count, as a real card does"; "Send the interrupt of a single-cycle block that starts a stream after one output period, not during the start command" (an interrupt one output period after a start is what C2 gave here, though this is auto-init after a set-up); "At the exact start of a new lap of an auto-initialize transfer, report the DMA count of the end of the previous lap". Whether a1 keeps the DSP's block across a master clear: DMAMCR on the re-pinned build says.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed: without uCDD the interrupt came 92311 us after the set-up, due 92380 (A04); with the pin 282 us, due 91156 (B04). 86Box was right here.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed on his build too: the interrupt came 714 us after the set-up, due 92154 (K04). One run; the bench's a4: 0, 417 and 495 us of 92154 in its three takes, fail 3 of 3 (plan 090fb4f5).

### CAND-18 Tier 2, T2X-DAC-M: direct DAC output (10h) paced from IRQ 0 at 8 kHz plays 2.4 to 3.0 % slow while uCDD plays a CD track (found 27 Oct 2026, open; bin pending the PC; upstream candidate: fails on a1 too, 27 Oct)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: pending, CANDIDATE_UCDD_SFX or EXPECTED_PERF by the PC (the owner, 26 Oct 2026, question 17: the 8 kHz DAC's trap cost; EXPECTED_PERF if the PC loses the time too); FAIL 10/10 under C2, the same failing check in every run.
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that play digitised sound by direct DAC writes from a fast timer while a CD track plays (not surveyed).
Affected: not known. Controls: C0 PASS 10/10 (T2C0-DAC-M, plan 8f2bf0c3: the tone at 2002 Hz, ticks_lost -2.2 to -2.3 ms); without the CD, T2X-DAC on C2 (plan d376fe5b) plays 1983 Hz (0.95 % slow, inside tonecheck's 1.5 %), ticks_lost 16.7 to 17.4 ms over 77 ticks; C1 not applicable.
Observed: in all ten C2 runs (plan 98a5b358, runs 98a5b358-001 to -010): T2.TXT PASS (16015 bytes sent of 16015, none given up); the tone's peak 1942 to 1953 Hz against 2002.0 Hz due (`D8000+0.1-1.1 s 2001 Hz among others: 0/1 windows ... FAIL`, the band's peak not the neighbourhood's: tonecheck's band rule of bench 695ccc3); ticks_lost 58.2 to 59.4 ms over 117 BIOS ticks (the guest's count behind the TSC); the closing beep +0.060 or +0.070 s with a clean host record (no underrun: the guest's, question 21); the CD's 1 kHz on without a drop. Expected: the tone at a quarter of 8007.9 Hz, 2002.0 Hz (T2X-DAC's keys: SBG:3250-3261, the DAC fed at the program's rate).
Stall or guest (the owner, 26 Oct 2026): not applicable: no silence judged; the failing check is the tone's pitch, the guest's timing.
Trace: not read. Measured only: the guest's IRQ 0 at 8 kHz under uCDD with a CD track playing loses about three times the time it loses without the CD (ticks_lost 58 ms against 17 ms; the DAC's 2.0 s run 2.4 to 3.0 % long against 0.95 %).
Hypothesis (the owner, 28 Oct 2026, from rules-bot; labelled, not tested): the pitch is lost time: 17 ms in the 2.0 s DAC phase is 0.85 %, the measured pitch (1983.4 to 1984.4 Hz against 2001, d376fe5b .take3); the 8 kHz IRQ 0 handler outlasts its 125 us under 16,000 trapped port writes a second (10h and its byte), so requests merge and the bytes go out late. Not the resampler, not the rate register (the DAC is paced by IRQ 0, not by a time constant). Rule 7, the old reading (mine, 27 Oct 2026), kept: every DSP port access traps (four a sample, 32000 a second, question 17), and with the CD stream running each trap or the IRQ 0 chain costs more in the host, so the guest's timer interrupts arrive late; the PC decides whether the time is uCDD's or the platform's (AKIT: T2X-DAC at 8 kHz, with the CD variant added 27 Oct 2026). Related: the band rule of 695ccc3 also moved T2X-SC8-M on C2 (a9b15826) from PASS to FAIL on S4's pitch (1965 Hz, 1.9 % low, with the CD; 1980 Hz without), the same family if the rule stands (STATE question 25).
AKIT (STATE, the AKIT list): T2X-DAC at 8 kHz and its CD variant (`T2.EXE DAC 8000`, `DAC 8000 MIX`; ticks_lost C2 16.7 to 17.4 ms over 77 ticks, 58 ms over 117 with the CD; C0 -1.4 and -2.2), and T2X-W-TIMERSTOP at 8 kHz, the same question from protected mode, ticks_lost by extender over 182 ticks under C2: DOS/4GW 63.5 to 64.2 ms (bc67c0af), PMODE/W 53.4 to 54.3 ms (0b94fe39); C0 0.5 to 0.6. EXPECTED_PERF if the PC loses the same without uCDD.
Plain variant (the owner, 27 Oct 2026, question 26: the plain DAC's fail on C2 under the calibrated 0.5 % is this row's plain variant; rule 7, the old reading: T2X-DAC on C2, d376fe5b, PASS 10/10 at 1983 Hz inside the 1.5 %): T2X-DAC taken again, plan d376fe5b into d376fe5b-NNN.take2 (the first captures kept), `fail: 10`: the tone 1983.3 to 1984.7 Hz against 2002.0 Hz (0.9 % slow; `D8000+0.1-1.1 s 2001 Hz: 0/1 windows (peak 1984.0 Hz, SNR 58 dB) FAIL`), ticks_lost 16.4 to 17.3 ms over 77 ticks, the closing beep +0.020 s with a clean host record, T2.TXT PASS. Evidence: emulator (plan d376fe5b), dynarec off.
Plain variant under question 31 (the owner, 28 Oct 2026: a late closing beep judged when the host record is clean and the TSC log agrees): T2X-DAC taken a third time (plan d376fe5b, the takes kept as .take2 and .take3; 28 Oct 04:35Z), `fail: 10` at 1983.4 to 1984.4 Hz as on 27 Oct; the closing beep +0.020 s, the guest's in all ten (no underrun; ticks_lost 16.8 to 17.3 ms, all of it in the 2.0 s DAC phase: 16015 bytes over 2.017 s, 0.85 % slow, the pitch measured).
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: each candidate's C2 case on a1, 10 runs; this row had no a1 line): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt). With the CD, T2X-DAC-M-A1, plan 8e4b82b8 `fail: 10`, further off than the pin: the tone 1910 to 1913 Hz (4.4 to 4.6 % slow; measured by hand on -001 and -005, tonecheck `D8000+0.1-1.1 s 2001 Hz among others: 0/1 windows (SNR 24 to 29 dB, -34.5 dBFS) FAIL`), ticks_lost 101.5 to 103.9 ms over 117 ticks, the closing beep +0.100 or +0.110 s with a clean host record, T2.TXT PASS (status reads that found the DSP busy 4575). Without the CD, T2X-DAC-A1, plan 563f449b `fail: 10`: the tone 1946.5 to 1947.6 Hz (2.7 % slow), ticks_lost 55.4 to 56.2 ms over 77 ticks, the closing beep +0.050 or +0.060 s, clean record. Label: upstream candidate, both variants; on a1 the guest's IRQ 0 loses about three times the pin's time. The bin stays pending the PC (question 17). Evidence: emulator (plans 98a5b358, d376fe5b, 8e4b82b8, 563f449b), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-DAC-A2 `fail: 10` (0f027f1c-191 to 200); T2X-DAC-M-A2 `fail: 10` (0f027f1c-171 to 180), harness retakes not counted. DAC closing beep +0.050 s as on a1; DAC-M +0.100 s (a1 +0.110 s): the same failure
Hardware (AKIT, 28 Dec 2026; read from the PC's files 29 Dec 2026, late: the first reading of the answers left these stamps unread): confirmed for the time lost with a CD track, at less than half the bench's size; the pitch itself was not recorded. tonecheck's own ticks_lost on the PC's T2.TXT files, one run each: DAC 8000 plain, no driver (A05) -0.8 ms over 77 ticks and with the pin (B05) -0.9 (the bench: C0 -1.4, C2 16.7 to 17.4), so the plain variant's loss is not seen on the PC; DAC 8000 MIX with the pin (B15) 23.5 ms over 117 ticks, 23.0 of them between the sound's start and the CD's stop, about 1.1 percent of its 2.0 s (the bench: 58.2 to 59.4); TIMERSTOP 8000 MIX, the same timer and CD without the DAC's writes (B16) 0.1 over 184. From protected mode, W-TIMERSTOP MIX under DOS/4GW (B18) 73.3 ms over 182 ticks, 62.7 of them in the 2.0 s at 8 kHz (the bench: 63.5 to 64.2). Not run on the PC: a CD variant without uCDD, which is what EXPECTED_PERF was to rest on. The bin stays pending: the owner's.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed on his build for the time lost, with and without a CD track, and larger than on the pin; the pitch itself was not recorded (the bench's a4 plays it at 1945.6 to 1945.8 Hz of 2001 without a CD, plan 090fb4f5), and no CD variant has been run on the PC without a driver. Time lost by the same sum as above, one run each: DAC 8000 plain (K05) 49.8 ms over 77 ticks (the bench's a4 53.0 to 53.4, plan 090fb4f5; the PC without a driver -0.8, with the pin -0.9); DAC 8000 MIX (K15) 105.2 over 117, 106.2 of them between the sound's start and the CD's stop (the bench's a4 100.0 to 101.3; the PC's pin 23.5); TIMERSTOP 8000 MIX (K16) 6.4 over 184 (the bench's a4 2.9 to 3.1, plan c462fe9c; the PC's pin 0.1); W-TIMERSTOP MIX under DOS/4GW (K18) 174.0 over 182, 171.6 of them in the 2.0 s at 8 kHz (the bench's a4 55.2 to 56.1; the PC's pin 73.3). In real mode the PC comes near the bench's a4 with the DAC (within 7 percent) and loses twice as much without it, though little (TIMERSTOP); from protected mode it loses three times the bench's. Why is not known. The bench's figures are three runs each, for TIMERSTOP and W-TIMERSTOP the last three of ten. The bin stays pending: the owner's.
The output period (30 Dec 2026; items 2 d and e of the owner's decision of that day; plan e58d99c5, three runs each, emulator, dynarec off), milliseconds lost over the case: direct output, 0.9.5-a4 53.0 to 53.4 at 32 frames and 126.7 to 127.1 at 128 (his own period), the pin 16.4 to 17.3 and 132.1 to 132.4; with a CD track, a4 100.0 to 101.3 and 191.1 to 191.9, the pin 58.2 to 59.4 and 190.9 to 191.3; from protected mode (T2W TIMERSTOP), a4 54.4 to 56.4 and 87.5 to 88.6, the pin 63.5 to 64.2 and 65.1 to 68.1. No verdict changes. At 128 the two lines lose the same in direct output; the pin's lead is a lead at 32 only.
At 64 frames (31 Dec 2026; item 3 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan 05ba56d4, three runs each, emulator, dynarec off), milliseconds lost over the case: direct output, 0.9.5-a4 102.0 to 102.4, the pin 92.2 to 92.5; with a CD track, a4 190.8 to 191.7, the pin 152.2 to 152.7; from protected mode, a4 75.2 to 76.7, the pin 65.4 to 66.7. No verdict changes. So 64 frames is nearer 128 than 32 in direct output: the loss grows from 16 to 92 to 132 ms on the pin and from 53 to 102 to 127 on a4, and with a CD track a4 loses as much at 64 as at 128. Why a longer period loses more is not known.

### CAND-19 Tier 2, T2X-SC8-M: 8-bit single-cycle blocks of 256 bytes at 22050 Hz play 1.9 % low, with sidebands near +-40 Hz, while uCDD plays a CD track (found 27 Oct 2026; UNKNOWN, measured on the base 10 Nov 2026 (item 6; rule 7: was "FORK-REGRESSION, B's backlog, 28 Oct", a reading); B's backlog, 28 Oct (rule 7: was "the fork line lacks the upstream fix, B's backlog, 27 Oct"; no note of the author's names it, so a1 is read as never having had it; bisected over the fork's own commits when B unfreezes))

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing check in every run (the owner, 27 Oct 2026, question 25: its own row and candidate).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that play short single-cycle blocks (14h) at 22 kHz under a CD track (not surveyed).
Affected: not known. Controls: C0 S4 at 1997 to 1999 Hz with and without the CD (T2C0-SC8-M 374e7ae5 and T2C0-SC8 2c278c7c PASS 10/10; sidebands near +-40 Hz 24 to 26 dB down without the CD, 54 to 56 with it); C1 not applicable.
Observed: S4 (14h single-cycle, 256-byte blocks at 22050 Hz by 41h, each block sent at the last one's interrupt): plain C2 (T2X-SC8, plan 9646a9cc, PASS 10/10) peaks at 1978 to 1980 Hz (1.2 % low, inside tonecheck's 1.5 %), its strongest sideband near +-40 Hz 12 to 16 dB down; with T1A's track 2 playing (T2X-SC8-M, plan a9b15826, taken again 27 Oct 2026 under the band rule of bench 695ccc3: FAIL 10/10, `S4+0.1-1.1 s 2000 Hz among others: 0/1 windows ... FAIL`, every other step and the CD's 1 kHz passing) 1965 to 1966 Hz (1.9 % low), the strongest sideband 9 to 12 dB down. Expected: the tone at 2003.0 Hz on the virtual SB16 (SC8 sets the rate by 41h, SBG:3570-3577, not a time constant; the DSP 4.13's rate register, VSB:290-304: 22050 asked plays 22083.5 Hz) and 2000.0 Hz on 86Box's own card. The plan's first ten captures (PASS under the earlier band rule) were overwritten by the retake (plan_run's recordings go to the plan-id folders); their S4 figures are in bench 695ccc3's message (1965 Hz, sidebands near +-40 Hz).
Stall or guest (the owner, 26 Oct 2026): not applicable: no silence judged; the failing check is the tone's pitch.
Trace: not read.
Hypothesis (labelled, not tested; mine): each 256-byte block (11.6 ms at 22050 Hz) restarts at its interrupt, and the time from the block's end to the next block's first sample comes out of the stream, more of it while the CD stream also runs: the tone stretched (lower) and chopped at the block rate (the sidebands). Related, not the same row (the owner): CAND-18, the 8 kHz direct DAC slowed under the CD.
Plain variant (the owner, 27 Oct 2026, question 26: the plain SC8's fail on C2 under the calibrated 0.5 % is this row's plain variant; rule 7, the old reading above: "plain C2 (T2X-SC8, plan 9646a9cc, PASS 10/10) peaks at 1978 to 1980 Hz (1.2 % low, inside tonecheck's 1.5 %)"): T2X-SC8 taken again, plan 9646a9cc into 9646a9cc-NNN.take2 (the first captures kept), `fail: 10`: S4 at 1977.0 to 1977.5 Hz against 2003.0 Hz due (1.3 % low; `S4+0.1-1.1 s 2000 Hz: 0/1 windows (peak 1977.1 Hz, ...) FAIL`), every other step passing. Evidence: emulator (plan 9646a9cc), dynarec off.
0.9.5-a1 (the owner, 27 Oct 2026, rules-bot's fold: each candidate's C2 case on a1, 10 runs; this row had no a1 line): the author's 0.9.5-a1 built as the bench's option a1 (fork main c5531c8, fixtures/a1/MANIFEST.txt). With the CD, T2X-SC8-M-A1, plan 7ee92532 `pass: 10`; without it, T2X-SC8-A1, plan 5efe322c `pass: 10`: S4 at 2000.0 to 2000.1 Hz, every step's interrupts as asked. Label (rule 7: the old, CANDIDATE_UCDD_SFX against the pinned C2): the fork line lacks the upstream fix; no note of the author's names short single-cycle blocks' pitch (a1 plays 41h's rate as asked, the item on B's list, which alone would give 2000.0 Hz against the pin's 2003.0, not 1.3 to 1.9 % low); which change moves it is not read. Moved to B's backlog. Evidence: emulator (plans a9b15826, 9646a9cc, 7ee92532, 5efe322c), dynarec off.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-SC8-A2 `pass: 10` (0f027f1c-201 to 210); T2X-SC8-M-A2 `pass: 10` (0f027f1c-181 to 190), harness retakes not counted. The same result and the same lines as a1.
Label (item 6), measured: UNKNOWN by the owner's rule (the decision of 10 Nov 2026 on the 11:15Z report, item 6: LACKS-FIX where the base reads as the pin reads, FORK-REGRESSION where it reads as the control and a2 read, otherwise UNKNOWN with its reading named). The base, upstream's 0.9.3b (the pin's merge base; the bench's fixtures/base/MANIFEST.txt, UCDD.EXE f3058ba7; its UCDD.CFG layout proven byte for byte, run cfgsave-base), plan c593f936, recompiler off: T2X-SC8-M-BASE `fail: 10` (c593f936-021 to 030): the 2000 Hz tone is not found in any window (S0 "0/1 windows (SNR 23 dB, -61.4 dBFS) FAIL" beside the CD track's 1000 Hz at -21.6 dBFS), not the pin's 1.9 % low; its plain twin T2X-SC8-BASE `fail: 10` (c593f936-031 to 040) plays the 2000 Hz tone at 4000 Hz (S0 "peak 4007.9 Hz"), where the pin's plain variant reads 1.2 % low and a2 passes both. The base reads neither as the pin nor as a2. Evidence: emulator, one emulator.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day): T2X-SC8-M-A4 `pass: 10` (plan c462fe9c), as on 0.9.5-a1 and a2.

### CAND-20 Tier 2, T2X-DMAMASK: while the 8237 channel is masked during auto-init the virtual transfer runs on: the count moves and, at the unmask, the block interrupt comes at once, not after the rest of the interrupted block (found 27 Oct 2026, open; the notes' DMAMASK of 23 Oct, its symptom; upstream candidate: fails on a1 too, 28 Oct; pin and a1 sections)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing checks in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2.EXE, real mode, no game), scope not applicable; games that mask the sound channel during playback (to pause, or around a buffer refill) are not known; the census can look for writes to 0Ah (04h-07h), 0Fh and 0Eh during a transfer.
Affected: not known. Controls: C0 PASS 10/10 (T2C0-DMAMASK, plan d34e05da: 86Box's own card, the count 17F1h before and after the hold in all ten, 2034 bytes left, due 92244 us, the interrupt 92201 to 92202 us after the unmask); C1 not applicable.
Related: DMAMASK (23 Oct 2026, SBT16's M case: through uCDD the interrupt after an unmask came mid-block and at no fixed time); CAND-17 (the same remainder after a master clear and a set-up).
Structure (the owner, 28 Oct 2026, question 28): pin and a1 sections, one expectation and citation, the upstream report from the a1 section.
Expected: a mask bit "can be set to disable the incoming DREQ" (8237:421-427), so while the channel is masked nothing is transferred: the count stands (8237:225-230, read twice) and the DSP, waiting for its bytes, gives no block interrupt (SBG:1590-1591, the interrupt after the programmed number of bytes) and no sound; "Clear Mask Register ... enabling them to accept DMA requests" (8237:493-495), so the transfer goes on from where it stood and the block that was playing ends after its remainder: within 2.00 ms of the remainder at 22050 bytes a second (DMAMCR's window: the CT2291's FIFO of 16 samples, one output period at 32 frames, the count read). The C0 behaviour.
Observed, pin: T2X-DMAMASK, plan 3b9b90c9 `fail: 10` (runs 3b9b90c9-001 to -010): half a block into a block, Write All Mask Register Bits (port 0Fh); 27 ticks with no interrupt (right) and quiet (tonecheck PASS in all ten: MK silence -240.0 dBFS, the tone in MP and MU at its pitch, no gap); but the count read once masked and again before the unmask moved, 17D6h to 17E1h then 1B7Dh to 1B88h (in -001, 17DAh to 1B83h: 7255 bytes past whole laps of the 8 KB buffer; with three laps 31831 bytes, about the 32700 that 1.48 s carries at 22050 bytes a second: the transfer ran on at its rate through the hold); after Clear Mask Register (0Eh) the first interrupt came 167 to 708 us after it, against 133424 to 133922 us due for the remainder computed from the second count. T2.TXT, 3b9b90c9-001: `FAIL DMAMASK auto-init 8-bit at 22050 Hz, 4 KB blocks: playing, 7 interrupts in 27 ticks (7 or 8 blocks, within 2); masked (port 0Fh, all four), 0 interrupts (none), the count 17DAh then 1B83h (unchanged); unmasked (port 0Eh), 2940 bytes of the block left, due 133696 us; the first interrupt came 230 us after it (within 2000); then 8 interrupts in 27 ticks (within 2)`. Underruns: none in a case (22 captures with a host record).
Stall or guest (the owner, 26 Oct 2026): not applicable: no silence failed; the failing checks are the guest's own reading of the count and the time of an interrupt.
L4 (the checks fail on a known-bad input, on C0 where they pass): T2L4-DMAMASK, plan 871d558f `fail: 1` (the mask left out: 8 interrupts in the hold, the count 17F1h then 1BDDh, tonecheck MK -18.7 dBFS FAIL); T2L4-DMAMASK-T, plan 81ad7f7c `fail: 1` (the DSP's block started again at the unmask: the interrupt 185762 us after it against 92244 due; the hold and tonecheck pass).
Trace: by reading, in part, at the pinned SHA: the all-mask write sets the owned channel's virtual mask bit and keeps the output ring's channel unmasked (src/audio/trap.asm 632-675); while the virtual mask is set the mixer sums silence in place of the game's sample (src/audio/mix.asm 473-477: `cmp byte [si+DMA_MASK], 0` / `mov si, 0` / `jne .sum`) but goes on advancing the stream's frame, from which the count and the block ends are worked out (the 23 Oct guess: game_elapsed, nothing re-based at the unmask as .resume does after D4h); where the interrupt is held back during the mask was not traced. Every interrupt came within one output period (0.73 ms) of the unmask: the block end was crossed during the hold. Minimal reproduction: `T2.EXE DMAMASK` under C2 (matrix T2X-DMAMASK).
Observed, pin, protected mode (28 Oct 2026): T2X-W-DMA (T2D4GW.EXE DMA under DOS/4GW, ring 3 under uCDD's host; the same mask half a block in, port 0Fh, inside DMAREAD's and DMAMC's phases), plan e77493eb `fail: 10` (runs e77493eb-001 to -010), the same failure: MK 0 interrupts and quiet (tonecheck PASS in all ten), the count 17F6h to 17FAh then 1B6Ah to 1B78h across the hold; every other check passing in all ten (DR 7 interrupts, 1728 readings inside the buffer, none torn; MU 9; MC 0 and quiet; MS 9). So the virtual transfer runs on under a mask written from protected mode as from real mode: the mask's path does not depend on the client's mode. C0 control T2C0-W-DMA, plan c14ca056 `pass: 10`; L4 T2L4-W-DMA, plan d716334f-001 `fail` (the mask unwritten: the count 17FFh then 1BCDh, 8 interrupts, MK -18.7 dBFS; its first capture HARNESS_ERROR, the closing beep +0.100 s, kept as .stall1). T2W has no TSC, so the unmask window is DMAMASK's alone.
Observed, pin, PMODE/W (28 Oct 2026): T2X-WP-DMA (the same program bound with PMODE/W v1.33, T2PMW.EXE, uCDD's ring-3 DPMI client), plan 0b94fe39 `fail: 10` (runs 0b94fe39-051 to -060), the same failure: MK 0 interrupts and quiet, the count 17F7h to 17F9h then 1B6Ch to 1B7Ah; every other check passing. C0 control T2C0-WP-DMA (37775321) `pass: 10`; L4 T2L4-WP-DMA (ae71f6fe) `fail`. Two extenders, one result: the mask's path does not depend on the client.
Observed, pin, the raw client (28 Oct 2026): T2X-P-DMA (T2P.EXE, a 16-bit DPMI client of uCDD's host, NASM), plan daf122a0 `fail: 10` (runs daf122a0-031 to -040 by the plan's order), the same failure: MK 0 interrupts and quiet (tonecheck PASS in all ten), the count 17F7h or 17F8h then 1B72h to 1B7Bh; every other check passing. C0 control T2C0-P-DMA under HDPMI16 (e191d648) `pass: 10`; L4 T2L4-P-DMA (a5a88cca) `fail`. Real mode, two extenders and a raw client: one result.
Hypothesis, pin (labelled, not tested; mine): treat a masked owned channel as the DSP starved: hold the stream's frame (as D4h's pause does) while the mask is set and count on from the unmask, so the count stands and the block's remainder is kept. The fork's 0.9.5-a1 reading (CAND-17's line): a1 adds a starved state (sb_starved) cleared at each unmask of the owned channel.
Observed, a1: T2X-DMAMASK-A1, plan f8c012c0 `fail: 10` (runs f8c012c0-001 to -010), the same failure: 0 interrupts and quiet in the hold (tonecheck PASS in all ten, the tone at 1999.9 Hz: a1 plays 41h's rate as asked), the count moving across it, 17EFh (17FFh in -002) then 1BCFh or 1BDFh, and the first interrupt 203 to 751 us after the unmask against 137142 to 137868 us due. T2.TXT, f8c012c0-001: `FAIL DMAMASK ... masked (port 0Fh, all four), 0 interrupts (none), the count 17EFh then 1BDFh (unchanged); unmasked (port 0Eh), 3040 bytes of the block left, due 137868 us; the first interrupt came 410 us after it (within 2000); then 8 interrupts in 27 ticks (within 2)`. Underruns: none in a case.
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-DMAMASK-A2 `fail: 10` (0f027f1c-231 to 240), harness retakes not counted. The same result and the same lines as a1.
Hypothesis, a1 (labelled, not tested; by reading): the same mechanism as the pin's: a1's mixer sums silence while the owned channel is masked and advances the frame (src/audio/mix.asm 432-437 at c5531c8, the pin's lines); its starved state (sb_starved) is set only for a single-cycle block longer than the DMA count (trap.asm:1391) and cleared at an unmask, so a mask during auto-init does not hold the stream. The upstream report: the case, its T2.TXT line, the two counts and this reading. Label: upstream candidate (8237:421-427, 493-495).
Evidence: emulator (plans d34e05da, 3b9b90c9, 871d558f, 81ad7f7c, f8c012c0; protected mode c14ca056, e77493eb, d716334f), dynarec off; the mechanism by reading, in part. Hardware: UNCONFIRMED (AKIT: the CT2291 confirms the remainder; 86Box can be as wrong here as uCDD, as for CAND-17).

### CAND-21 Tier 2, T2X-P-DMAHI: an 8-bit auto-init transfer from a buffer above 1 MB (below 16 MB) gives no interrupt and no sound (found 28 Oct 2026, open; the fork line lacks the upstream fix: a1 passes, B's backlog, LACKS-FIX; pin and a1 sections)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_SFX, FAIL 10/10 under C2, the same failing checks in every run (Tier 2; the template's 3/3 is the sweep's).
Cell: none (Tier 2: T2P.EXE, the raw 16-bit DPMI client, no game), scope not applicable; games whose DMA buffer is above 1 MB are not known (a DOS extender's buffer is DOS memory as a rule); the census can look for a channel address with a page register value of 10h or more.
Affected: not known. Controls: C0 PASS 10/10 (T2C0-P-DMAHI, plan 1854895f: HDPMI16 on 86Box's own card, the 16 KB at physical 0024C000h, 3, 1, 0 interrupts, 1999.9 Hz); C1 not applicable.
Related: UPA6's table (this file, 24 Oct 2026): "trap.asm, a DMA buffer above 1 MB | every format, single-cycle and auto-init (a2) | 8-bit mono single-cycle only | his": the author's line takes every format there, the fork's line 8-bit mono single-cycle only; merge-a6 keeps his (built, not run).
Structure (the owner, 28 Oct 2026, question 28): pin and a1 sections, one expectation and citation.
Expected: the channel programmed with a physical address at or above 1 MB and below 16 MB (the page register's 24 bits; 8237:405-410, SBG:1285-1294; the owner, 28 Oct 2026, question 33) reads that memory as any other: AI8's playback from it, 3 to 5 block interrupts in 27 ticks, 1 after DAh, 0 after (SBG:3328-3345, 1678-1680), and the tone. The buffer: a locked XMS block (XMS30:572-590: "32-bit physical address of the locked block") mapped into the client by INT 31h 0800h (DPMI09:2502-2533).
Observed, pin: T2X-P-DMAHI, plan 442cbb02 `fail: 10` (runs 442cbb02-011 to -020 by the plan's order): the 16 KB at physical 00217400h (linear 00400400h through uCDD's host) in all ten; 0 interrupts in 27 ticks, 0 after DAh; tonecheck no tone in AI (`AI+0.2-1.2 s 2002 Hz: 0/1 windows (peak nan Hz, SNR -inf dB) FAIL`). T2.TXT, the dev run t2pdev-hi2: `FAIL DMAHI a DMA buffer above 1 MB from XMS (locked, mapped by INT 31h 0800h): the 16 KB at physical 00217400h ... 1 request(s), linear 00400400h; AI8's playback from it: 0 interrupts in 27 ticks (3 to 5), 0 after DAh (1), 0 after that (0)`. Underruns: none in a case.
Stall or guest (the owner, 26 Oct 2026): not applicable: no interrupt at all; the failing checks are the guest's own counts and the absent tone.
L4 (the checks fail on a known-bad input, on C0 where they pass): T2L4-P-DMAHI-P, plan da543803 `fail` (L4P: 11025 Hz, the tone at 999.9 Hz); the counts' plant is AI8's (T2L4-P-AI8, a5a88cca), the same code.
Trace: by reading, in part: UPA6's table above (the fork's line: memory above 1 MB for 8-bit mono single-cycle only); the pinned trap.asm not read for this row yet.
Hypothesis, pin (labelled, not tested; mine): the virtual transfer refuses, or never starts, an auto-init (or any but 8-bit mono single-cycle) block whose source is above 1 MB, so no block ends and no interrupt comes; the author's a2 change is the fix (his: every format, single-cycle and auto-init).
Observed, a1: T2X-P-DMAHI-A1, plan ef79c67d `pass: 10`: the 16 KB at physical 00218000h (linear 00400000h), 3 interrupts in 27 ticks, 1999.9 Hz (a1 plays 41h's rate as asked). The fork line lacks the upstream fix: B's backlog (LACKS-FIX, the owner, 28 Oct 2026, question 28's labels).
0.9.5-a2 (the owner, 2 Nov 2026: a2 replaces a1 as the second build; every candidate row's a1 line joined by an a2 line from a 10-run plan): the author's 0.9.5-a2 built as the bench's second build (fork main 245759c, fixtures/a2/MANIFEST.txt; step-aside off, UCDD.CFG version 5), plan 0f027f1c, recompiler off: T2X-P-DMAHI-A2 `pass: 10` (0f027f1c-241 to 250), harness retakes not counted. The same result and the same lines as a1.
Evidence: emulator (plans 1854895f, 442cbb02, da543803, ef79c67d), dynarec off. Hardware: UNCONFIRMED (the CT2291 reads any physical address below 16 MB; the PC confirms the pin's failure in AKIT if the owner adds it).

### CAND-22 Tier 2, T2X-SETMUL: SETMUL.EXE (the library's SLOW helpers) faults under the pinned build's DPMI host, "General Protection Fault at eip=e0003843" then SIGSEGV (found 31 Oct 2026 in the sweep; a row 2 Nov 2026; open: a2 passes; LACKS-FIX, measured on the base 10 Nov 2026 (item 6; rule 7: was "label not yet placed"))

- decides = "DPMI09:1376-1386, silent: what SETMUL itself expects is in no document; the control decides (the same program with the CWSDPMI r5 it carries: 27e0029e; both calls exit 0 on C0)"
- searched = "terms: SETMUL, CWSDPMI; hits: 1 in 1 documents (DPMI10 1); 2 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33; the bench's fixtures/pinned/MANIFEST.txt). Bin: CANDIDATE_UCDD_HOST (the DPMI host; the owner, 2 Nov 2026: "a failure is CAND-22 (DPMI host)"), FAIL 10/10 under C2 (Tier 2; the template's 3/3 is the sweep's).
Cell: the library's SLOW helpers: 81 launchers of the 838 call LAUNCH\SLOW6.BAT (C:\UTIL\SETMUL.EXE CCD DCD BPD VPD) and later SLOW0.BAT (SETMUL.EXE PFE): 56 in DOS_ACT, 25 in DOS_THNK; scope CELL (every one meets the fault in its launcher on the pin under C2). In the calibration: 386 Spies (with its own EXPECTED_VCPI) and Ultima 0 (CANDIDATE_UCDD_HOST, reaching its title) showed it.
Affected: those 81 games' C2 runs on the pin. Attribution (the owner, 2 Nov 2026: "a C2 crash before LAUNCHED in a boot helper is attributed to the helper's row, never to the game"): the SLOW helpers run inside a game's launcher, after LAUNCHED, so the sweep attributes by the screen's own "program=C:\UTIL\SETMUL.EXE" in the fault dump, which names the helper: such a fault is this row's, not the game's.
Controls: C0 PASS 10/10 (T2C0-SETMUL, plan ba483de6 runs -001 to -010: JemmEx and SETMUL's own CWSDPMI r5, both calls exit 0, "CPU detect: Intel Pentium MMX detected (5.4.3)"); C1 not applicable (the CD-only build supplies no DPMI host).
Expected: SETMUL v1.24 (kit/pcboot, as on the PC) runs both calls to their end and exits 0, as under its own DPMI host; a processor exception it raises goes to the host first and then through the client's handler chain (DPMI09:1376-1386).
Observed, pin: T2X-SETMUL, plan ba483de6 `fail: 10` (runs -011 to -020): both calls exit 1 or more with nothing in their redirected output; the screen (dev run smdev-c2, the same build and boot): "SetMul v1.24 - Multiplier control for VIA C3 / AMD K6+7+8 Mobile / Cyrix 5x86", "143MHz", then "General Protection Fault at eip=e0003843", "cs: sel=000b invalid", "ss: sel=0010 invalid", "program=C:\UTIL\SETMUL.EXE", "Exiting due to signal SIGSEGV", the same for the second call. The sweep's screens of 31 Oct showed the same address (28b798e7, Ultima 0 and 386 Spies on C2).
Stall or guest: not applicable (no sound in the case).
L4: the check is the program's own exit code, PASS on C0 and a2, FAIL on the pin, all three 10/10; no plant (the known-bad case is the pin itself).
Trace: none (B is frozen; the pinned host not read for this row).
Hypothesis (labelled, not tested; mine): SETMUL's CPU detection raises a processor exception the pinned host does not handle or reflect as CWSDPMI and a2's host do, and the client's handler is entered with CS and SS selectors that are not valid. The nearest a2-side notes are generic, not naming SETMUL: "support nested exceptions in programs" (RELEASE-NOTES.md:51, backported from this fork) and "run INT 0, 1, 2, 5, 6, and 7 from a protected-mode program as software interrupts" (:56). Whether the fork lacks an upstream fix (LACKS-FIX) or introduced the fault (FORK-REGRESSION) is not placed: no note names it; an a1 run or a bisect places it.
0.9.5-a2 (the owner, 2 Nov 2026: a2 the second build): T2X-SETMUL-A2, plan ba483de6 `pass: 10` (runs -021 to -030): both calls exit 0, as on C0 (fixtures/a2/MANIFEST.txt; UCDD.EXE 8421d411).
Label (item 6), measured: LACKS-FIX by the owner's rule (the decision of 10 Nov 2026 on the 11:15Z report, item 6: LACKS-FIX where the base reads as the pin reads, FORK-REGRESSION where it reads as the control and a2 read, otherwise UNKNOWN with its reading named). The base, upstream's 0.9.3b (the pin's merge base; the bench's fixtures/base/MANIFEST.txt, UCDD.EXE f3058ba7; its UCDD.CFG layout proven byte for byte, run cfgsave-base), plan c593f936, recompiler off: T2X-SETMUL-BASE `fail: 10` (c593f936-001 to 010): "FAIL SETMUL CCD DCD BPD VPD: exit code 1 or more (S1.TXT) | FAIL SETMUL PFE: exit code 1 or more (S2.TXT)", the check the pin fails 10 of 10, where a2 and C0 pass 10 of 10. Evidence: emulator, one emulator.
Evidence: emulator (plan ba483de6), dynarec off. Hardware: UNCONFIRMED (the PC's UCDD boot runs the SLOW helpers in every such game's launcher; the kit can carry SETMUL alone).
Hardware (AKIT, 28 Dec 2026): not seen: the fault's own message is in no file or photo from the PC. BALAOPOW's launcher log there has SLOW6.BAT "returned with errorlevel 1 or higher" with the pin in, which is what this fault leaves; no log of a run without uCDD was kept.

### CAND-23 A6 sweep, first sound: a CD-audio game's first sound comes 1.22 s later on the pinned build than without uCDD (median of 15; ADARK1 the largest, 4.71 s) (found 4 Nov 2026 in the baseline's runs; a finding for the PC at A7, open)

- decides = "silent: the owner's ruling of 4 Nov 2026, question 57 (the family medians are findings, one candidate row per family per build); no document sets a first-sound allowance"
- searched = "terms: start latency, load time, spin-up, spin up time, first sound, seek time; hits: 74 in 18 documents (INTEL94 20, INTEL96 20, INTEL486_1995 10, 1543 3, MSCDEX 3, RBIL_E 3); 4 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33). Bin: a finding, the CD-audio family's baseline for CANDIDATE_UCDD_LOAD (question 57).
Cell: the CD-audio family (the bench's catalogue: a disc with one or more audio tracks): 152 of the 838 games.
Family (item 5): FAM-28, FAM-7 (by rule; the bench's reports/families.md).
Controls: C0 in the same plan, one take each: 86Box's own drive with OAKCDROM and MSCDEX, the same boot, the same JemmEx line.
Expected: no document sets how soon a game's first sound comes after its launch (the search above; the closest, MSCDEX:128, names CD-ROM drives' "comparatively long seek times" and sets no allowance). By the ruling (the owner, 4 Nov 2026, question 57) the family's median delta is a finding, one row per family per build, and the family's largest delta plus 3.0 s, over C0's median, is a CD-audio title's first-sound limit; a pair past it whose sound still arrives in the window is CANDIDATE_UCDD_LOAD.
Affected: every CD-audio game's start under the pin; in the sweep so far 30 C2 and A2 pairs over the limit with their sound inside the window, each a CANDIDATE_UCDD_LOAD until the 2-of-3 re-runs (the bench's STATE lists them; the first five batches ran on v1's drives, so their membership waits for v2 re-runs).
Observed, pin: plan a06419fc (the bench environment v2: the PC's DOS, E: and F: FAT32 at 32 KB clusters; the 15 CD-audio games that passed the calibration), each C2 first sound less its C0's, in the guest's time, the detector at its calibrated 0.17 s (question 58): THEPATRI +0.28, RAYMAN +0.58, TEMPEST2 +0.60, FWARS +0.61, SPIREXC +0.68, SUPERKAR +0.87, LOOM +1.01, CEO +1.22, REDRAMRA +1.68, LEGENDS +1.75, TOMBRAIG +1.80, ARCHIMED +2.04, BATTLEAR +2.47, MI1 +3.89, ADARK1 +4.71 s: median +1.22 s over 15.
L4: the detector's own test (the bench's test_sweep: one frame short, the length exactly, a short burst then the length) fails 2 of 3 cases planted at 0.02, 0.16 and 0.18 s; the re-judge reproduces the records' instants at the old length in 447 of 462 checks, the other 15 being the frame grid's alignment (both readings reproduced by a shift of up to 24 samples). No plant of a known-late build.
Trace: none (B is frozen).
Hypothesis (labelled, not tested; mine): two parts, not separated. The launcher mounts the disc with uCDD after the launch beep, where C0's drive is ready before it (the 31 Oct calibration's note on first_audio_extra_s); and uCDD reads the image through DOS, so the first read depends on the file system: on the bench's v2 drives the pin's first sound falls as the clusters grow (ADARK1 6.92, 6.05, 5.95 s at 4, 16 and 32 KB; MI1 7.39, 5.67, 5.39; C0 unmoved), and the PC's E: and F: are at 32 KB.
0.9.5-a2: CAND-24, the same family on a2: median +1.27 s, largest +4.74 s (ADARK1), so the delay is upstream's as much as the fork's.
Evidence: emulator (plan a06419fc, dynarec off), one take per game and configuration. Hardware: UNCONFIRMED (A7: the same titles' first sound on the PC from the UCDD boot against a real CD in the JEMM boot).
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): REDRAM (2cb24606-004): RUNNING, sound from 13.89 s; level -0.04 dB (differs); first sound +4.44 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 14 over 4; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): CHASMTHE on the pin: 61.83, 69.97, 70.40 and 60.44 s, the limit 10.55 s, 4 of 4: late as before, its family FAM-7 (FAM-28 before).
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): CHASMTHE (98afa4fe-026) cannot be set beside a take at 32, HOSTLOAD; a4 not taken at 32; a2 passes in four takes. At 128: first sound 15.4 s late, limit 9.9; by the first loud sound 8.2 s, inside it: the two readings disagree. Also 1.2 dB louder.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): CHASMTHE, its first take at 32: in time, 5.95 s, limit 9.91. **Which of the two readings of the late start the sorting uses, and why:** the detector's, 15.41 s at 128, so late. A disc game's delay is read by the alignment where that is confirmed and its cover passes, else by the detector of the first sound (the first stretch that sounds unbroken for 0.35 s, quiets of 0.02 s or less passed over); the limits were measured with that same detector on the recording as it is, 48 kHz. The other reading (8.24 s at 128, 5.81 s at 32) is the same rule on the copy the cover count reads, 22 kHz. It goes against the limit only for a pair whose cover count it moved (item 3 g of 23 Dec 2026), and here the plain count passes (0.95), so it moved nothing. Why they disagree: the opening is a run of bursts of 0.1 to 0.3 s with short quiets between. At 19.5 s of the recording the copy sounds unbroken for 0.64 s, and the recording itself breaks there; its first unbroken stretch comes 7 s later, at 26.5 s. So the verdict hangs on one short quiet. No change made: the bin stands on the sorting's rule, and how firmly it stands is said here.

### CAND-24 A6 sweep, first sound: a CD-audio game's first sound comes 1.27 s later on 0.9.5-a2 than without uCDD (median of 14; ADARK1 the largest, 4.74 s) (found 4 Nov 2026 in the baseline's runs; a finding for the PC at A7, open; the author's build)

- decides = "silent: the owner's ruling of 4 Nov 2026, question 57 (one candidate row per family per build); no document sets a first-sound allowance"
- searched = "terms: start latency, load time, spin-up, spin up time, first sound, seek time; hits: 74 in 18 documents (INTEL94 20, INTEL96 20, INTEL486_1995 10, 1543 3, MSCDEX 3, RBIL_E 3); 4 Nov 2026"
Pinned: 0.9.5-a2, fork main 245759c (UCDD.EXE 8421d411; the bench's fixtures/a2/MANIFEST.txt). Bin: a finding, the CD-audio family's baseline for CANDIDATE_UCDD_LOAD on a2 (question 57).
Cell: the CD-audio family (the bench's catalogue: a disc with one or more audio tracks): 152 of the 838 games.
Family (item 5): FAM-17, FAM-24, FAM-28 (by rule; the bench's reports/families.md).
Controls: C0 in the same plan, one take each: 86Box's own drive with OAKCDROM and MSCDEX, the same boot, the same JemmEx line.
Expected: no document sets how soon a game's first sound comes after its launch (the search above; the closest, MSCDEX:128, names CD-ROM drives' "comparatively long seek times" and sets no allowance). By the ruling (the owner, 4 Nov 2026, question 57) the family's median delta is a finding, one row per family per build, and the family's largest delta plus 3.0 s, over C0's median, is a CD-audio title's first-sound limit; a pair past it whose sound still arrives in the window is CANDIDATE_UCDD_LOAD.
Affected: every CD-audio game's start under a2.
Observed, a2: plan a06419fc, as CAND-23: THEPATRI +0.29, SUPERKAR +0.60, FWARS +0.71, TEMPEST2 +0.73, SPIREXC +0.76, CEO +1.05, LOOM +1.13, TOMBRAIG +1.41, REDRAMRA +1.53, LEGENDS +1.71, BATTLEAR +2.23, ARCHIMED +2.24, MI1 +2.87, ADARK1 +4.74 s: median +1.27 s over 14 (RAYMAN has no sound on A2: a06419fc-024, as in the sweep's b02).
L4: the detector's own test (the bench's test_sweep: one frame short, the length exactly, a short burst then the length) fails 2 of 3 cases planted at 0.02, 0.16 and 0.18 s; the re-judge reproduces the records' instants at the old length in 447 of 462 checks, the other 15 being the frame grid's alignment (both readings reproduced by a shift of up to 24 samples). No plant of a known-late build.
Trace: none (B is frozen).
Hypothesis (labelled, not tested; mine): two parts, not separated. The launcher mounts the disc with uCDD after the launch beep, where C0's drive is ready before it (the 31 Oct calibration's note on first_audio_extra_s); and uCDD reads the image through DOS, so the first read depends on the file system: on the bench's v2 drives the pin's first sound falls as the clusters grow (ADARK1 6.92, 6.05, 5.95 s at 4, 16 and 32 KB; MI1 7.39, 5.67, 5.39; C0 unmoved), and the PC's E: and F: are at 32 KB.
Pin: CAND-23 (+1.22 s).
Evidence: emulator (plan a06419fc, dynarec off), one take per game and configuration. Hardware: UNCONFIRMED (A7).
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): SHADOWWA (2cb24606-010): RUNNING, sound from 32.52 s; level -6.02 dB (agrees); first sound +12.87 s against C0, allowed 9.91 (differs); wave READ_DIFFERS cover 0.82; on 0.9.5-a2 CANDIDATE_UCDD_HOSTLOAD by time, on a3 CANDIDATE_UCDD_HOSTLOAD by time. COMCONRA (2cb24606-011): RUNNING, sound from 44.80 s; level -0.02 dB (differs); first sound +23.63 s against C0, allowed 9.91 (differs); wave READ_DIFFERS cover 0.67; on 0.9.5-a2 CANDIDATE_UCDD_HOSTLOAD by time, on a3 CANDIDATE_UCDD_LEVEL by level.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): CHASMTHE leaves this row: its program PS10.EXE runs in protected mode (read by hand; CHASM.EXE only starts it), so its limit on 0.9.5-a2 is 9.91 s, not the 3.77 s of real mode, and its four takes (9.17, 4.3, 4.4 and 7.6 s) are within it: RUNS_WITH_SOUND. BLOOD is read as protected mode too (BLOOD.EXE, by hand); it was within its limit either way.
Read again 26 Dec 2026, later (the owner's decision of 26 Dec 2026, item 5's reading): CHASMTHE on 0.9.5-a2, its sound compared now (c7cfcb37-078 against c7cfcb37-076), is the control's: PASS.

### CAND-25 A6 sweep, memory: on the same 64 MB machine and the same JemmEx line, a DOS extender's program sees about 31 MB without uCDD and about 62 MB under it, and some games fail on one side only (found 4 Nov 2026 in b06 and b07; open; both builds; a finding by the owner's ruling)

- decides = "JR:134-137 (VCPI memory limited by MAX=, default 120 MB), JR:230-233 (EMS limited to 2048 pages, 32 MB); the driver's own policy, VCPI hidden while it provides DPMI (docs/host-cdrom-spec.md D-16); silent on which a game's extender takes: the games' own messages decide"
- searched = "terms: MAX=, VCPI memory, JemmEx, Jemm386, NOVCPI; hits: 24 in 10 documents (JR 6, notes/hosts-and-cdrom.md 6, docs/history.md 3, VCPI 2, notes/processors.md 2, INDEX.md 1); 4 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: a finding (the owner, 4 Nov 2026: "If both boots run the same manager, the difference is uCDD's: VCPI memory capped by the manager under C0, uCDD's DPMI host offering all of it under C2 and A2; that is a finding in its own right").
Controls: the boots' CONFIG.SYS (the sweep's b07, STAR's three runs): C0, C2 and A2 each start with "DEVICE=C:\JEMMEX.EXE", no options, the same file (sha256 407233e2313a4f2f...); C0 adds only "DEVICEHIGH=C:\OAKCDROM.SYS /D:OAKCD001". MEM /C in the same boots: C0 and C2 the same XMS (65,962,672 and 65,962,688 bytes). So the manager is the same; the difference is uCDD's.
Cell: games whose extender takes VCPI or EMS from JemmEx without uCDD and DPMI from uCDD's host under it (DOS/4GW among them).
Family (item 5): FAM-19 (by rule; the bench's reports/families.md).
Affected (the sweep so far): Zork Nemesis (DOS/4GW 1.97) prints "Detected 32276480 bytes of available memory" on C0, 62590976 on the pin and 62574592 on a2 (b06). I Have No Mouth and I Must Scream (DOS/4GW) runs on C0 and stops on both builds with a memory message (CAND-26). Pirates! Gold stops on C0 alone, "A PAGE FAULT HAS OCCURRED DUE TO INSUFFICIENT MEMORY", and runs with sound on both builds (b07). Wing Commander Armada runs with sound on C0 and stops on both builds at "EMS driver is not VCPI compliant." (b07): the other side, VCPI hidden while uCDD provides DPMI. Star Trail prints 33554432 bytes of free EMS (2048 pages) on all three boots and stops at its own check on all three: not this row's.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for WINGCOMM is Origin's JEMM, read from its own files (REALMODE before): its bin CANDIDATE_UCDD_HOST on both builds, its cell miles x Origin JEMM (3 games, 1 shares this outcome, scope SINGLETON), its family FAM-37 (FAM-19 before).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): Pirates! Gold's extender is X-32, and it is not alone. Of the nine games the catalogue now names X-32, four end on C0 at a page fault of the extender's own: PIRATES (acca1005-031), DEUS (c7cfcb37-094) and TIMEWARR (c7cfcb37-136) with the same line, "A PAGE FAULT HAS OCCURRED DUE TO INSUFFICIENT MEMORY", and SIMLIFE (0978ab15-025) with "ILLEGAL ADDRESS HAS CAUSED A PAGE FAULT"; a fifth, BASS (db8eed0f-088), ends at "Fatal System Error". None of the five stops with that line under uCDD: PIRATES and TIMEWARR run with sound on both builds, DEUS on 0.9.5-a2, BASS runs silent on both, SIMLIFE hangs on both. The other four do not stop so on C0: METLTECB and METLTECE run there with sound, and ISHAR3 and ROBINSON stand at their own setup menus on every build. So the extender and the memory manager without the driver do not explain it alone, and what sets the five apart is not known; which call the extender makes is not read. DEUS hangs silent on the pin (c7cfcb37-095). METLTECB, the one X-32 game that runs on C0 and stops under uCDD, stops at a memory message of its own (CAND-109). Evidence: emulator, one take each; hardware: not run.
Expected: rule 1 (the real hardware's behaviour): the PC's UCDD boot is the same JemmEx; without uCDD a VCPI client gets VCPI memory up to MAX (default 120 MB, JR:134-137) and EMS up to 2048 pages (JR:230-233). Under uCDD the memory a game sees is the DPMI host's, and VCPI is hidden by the driver's design (D-16).
Observed: as Affected; the screens' text in the sweep's records (b06 plan c87998b0, b07 plan acca1005).
L4: none (the games' own messages; no plant).
Trace: none (B is frozen).
Hypothesis (labelled, not tested; mine): Zork Nemesis's 32276480 bytes sit just under EMS's 2048 pages (33554432) and far under VCPI's 120 MB default, so its extender meets JemmEx's EMS limit without uCDD; which call it makes is not read, and the library holds no DOS/4GW document (searched = "terms: DOS/4GW, DOS4GW, DOS/4G; hits: 15 in 4 documents (RBIL_C 4, RBIL_J 4, docs/history.md 4, RBIL_L 3); 4 Nov 2026").
0.9.5-a2: the same as the pin in all four games (the a2 lines above).
Evidence: emulator (dynarec off), one take per game and configuration. Hardware: UNCONFIRMED (A7: Zork Nemesis's line in the JEMM and the UCDD boots).
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not judged: SIMLIFE stops without uCDD with the bench's own page fault (eip 00000922; two photos, the same registers), and with the pin it is a black screen, as on the bench.

### CAND-26 A6 sweep, b06: I Have No Mouth and I Must Scream stops under uCDD with a memory message (pin "Can't allocate enough memory for scene cache.", a2 "Unable to initialize temp image memory pool.") and runs with sound without it (found 4 Nov 2026 in b06, a row the same day; open; both builds)

- decides = "silent: the game's own messages and its run without uCDD decide; no document says what memory the game asks for"
- searched = "terms: scene cache, image memory pool, temp image, available memory; hits: 8 in 6 documents (RBIL_F 2, RBIL_N 2, PORTS_B 1, RBIL_G 1, RBIL_P 1, RBIL_Q 1); 4 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33). Bin: CANDIDATE_UCDD_HOST (the owner, 4 Nov 2026: "a C2-only failure whose message names memory (IHNMAIMS this batch) is a _HOST candidate with 'memory path: DPMI host, not VCPI' on its row"). memory path: DPMI host, not VCPI.
Cell: CAND-25's (DOS/4GW, bound; Miles MSS 3; a data disc).
Affected: this game's runs under uCDD.
Controls: C0 c87998b0-094: into its graphics, first sound at 3.62 s, RUNNING at the window's end.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): IHNMAIMS is in FAM-37 with WINGCOMM (CAND-25), a family by rule since its extender was corrected.
Expected: as on C0 (rule 1: the PC's UCDD boot has the same JemmEx).
Observed, pin: c87998b0-095, "Can't allocate enough memory for scene cache.", then the prompt, no sound.
L4: none (the game's own message).
Trace: none (B is frozen).
Hypothesis (labelled, not tested; mine): under uCDD the game gets its memory from the DPMI host, whose answer it reads as too little for its caches, where without uCDD its extender takes JemmEx's VCPI and XMS (CAND-25); the opposite direction to Zork Nemesis, so the size alone does not explain it.
0.9.5-a2: c87998b0-096, "Unable to initialize temp image memory pool.", then the prompt, no sound: a different message, an earlier stop.
Observed, 0.9.5-a3 (A7, plan 0b2299c9; the owner's decision of 10 Nov 2026 on the 11:15Z report, item 2: "CAND-26 says what a3's take showed"): 0b2299c9-061 against C0 c87998b0-094, RECORDED, RUNNING with sound at the window's end, as C0. On one take a3 runs what a2 stopped. The pin and a2 are taken twice more each in plan 531c872d (the charter's 11.3); a3 keeps its one take.
Evidence: emulator (dynarec off), one take per configuration. Hardware: UNCONFIRMED (A7).
- Upstream (the owner's decision of 9 Nov 2026): addressed in upstream a3 by
  its release notes; unverified until A7. a3: v0.9.5-a3, commit 6c2f3e3,
  published 7 Nov 2026 23:38:22Z (the bench's VERSIONS); its note, verbatim:
  "DPMI host: report less free memory than before, so that a program that
  takes the largest free block can still allocate more. The host now keeps
  1/8 of the free memory, up to 4 MB. This fixes the stop at "Unable to
  initialize temp image memory pool." in I Have No Mouth and I Must Scream."
  It names a2's message; the pin's ("Can't allocate enough memory for scene
  cache.") is another stop and is not named. At A7 a3 runs on the candidate
  games as a third build column, with any shift in CAND-25's memory figures
  and the host-load costs measured; nothing is written as fixed until that
  run.
- Public and independence (the owner's decision of 9 Nov 2026 on the 05:19Z
  report): the row was public from 4 Nov 12:52Z; independence unknown.
  Withdrawn in rule 7 form, for ISSUES.md: the ground "the notes repository
  has no remote" (his a3 decision of 9 Nov 2026, from rules-bot); this file
  lives on the fork's public notes branch.
  The check as written before, kept:
- Independence (the owner's grounds, 9 Nov 2026: IHNMAIMS was not in the 2 Nov
  docs, and the notes repository has no remote), checked 9 Nov 2026. The
  first holds: on 2 Nov the fork named IHNMAIMS only as a library entry (the
  census's and the inventory's driver tables on sound-engine-library
  7b08a1c, its sweep test in the method's matrix), with no fault and neither
  message. The second holds for the top folder's repository, not for this
  row: ISSUES.md is on the fork's notes branch, TrongDog/uCDD is public (a
  fork of vorvek/uCDD), and this row with both messages was pushed there in
  1e06ce1 at 2026-11-04T12:52:49Z (the push's own record, the clone's
  origin/notes reflog), three days before a3. So a3's note is not shown
  independent of this row; it may still be the author's own finding.
- 0.9.5-a4 (30 Dec 2026; item 4 of the owner's decision of 29 Dec 2026; emulator, dynarec off): the game runs with sound to the end of the window, 3 takes of 3 (b592f64e-042, 6096673c-001 and -002), and its sound matches the control's (match 1.00, no limit passed). 0.9.5-a4 carries a3's change to the free-memory answer. Metaltech Battledrome, the other game picked for that change, still ends at DOS on it (b592f64e-043).

### CAND-27 CD audio: the disc's music comes out 6.0 dB under the card's own CD path on both builds, with every mixer level at 0 dB (found 3 Nov 2026 as "MI1 30 dB quieter", corrected 4 Nov; a row 4 Nov 2026; open; upstream: the author's build the same)

- decides = "SBDK:2681-2686 and 2688-2696 (the CT1745's master, voice, MIDI and CD levels: '0 to 31 => - 62 dB to 0 dB, in 2 dB steps'), so F8h (31) is 0 dB; the card's own CD path at the same register values is the control (rule 1)"
- searched = "terms: CD volume, CD audio level, CD input, line-out, line out, CD-ROM audio; hits: 104 in 21 documents (Sound Cards/Superset references/Developer_Kit_SB_Series_Library_Reference.txt 20, Sound Cards/Superset references/Developer_Kit_SB_Series_Programmers_Guide.txt 20, CS4232 13, CS4231A 9, SBDK 9, SBG 9); 4 Nov 2026" (register definitions; none compares a mixed CD path with the card's input)
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: an upstream candidate (the owner, 4 Nov 2026, question 59: "the row: CD audio 6.0 dB under the card's CD path, both builds, upstream, with the mixer readings").
Cell: every CD-audio game, every card uCDD presents.
Affected: the six calibration CD-audio games read firmly (ADARK1, BATTLEAR, LEGENDS, RAYMAN, FWARS, MI1), all six the same.
Controls: C0, 86Box's own SB16 with its own drive (OAKCDROM, MSCDEX): the disc's analogue path into the card's CD input.
Expected: with the mixer's CD, master and voice levels at 0 dB, the music at the card's CD path's level, as C0 plays it.
Observed (the bench's cdlevel, results/calibration/cdlevel.txt, each capture against the disc's own track, AC level): -9.6 dB on C0, -15.6 dB on the pin and on a2, 6.0 dB under C0 on both builds in all six games.
Mixer readings (the bench's MIXREAD 1.0, results/mixer, one boot each, 4 Nov 2026; the index port written, the data port read; under uCDD the virtual mixer's values): after the boot, C0 (86Box's card, no driver), the pin and a2 all read 30h-37h = F8h (master, voice, MIDI and CD at 31, 0 dB); 3Ch 1Fh on C0 and the pin (every output switch closed, SBDK:2703-2707), 00h on a2; 41h/42h 00h on all three (0 dB, SBDK:2735-2738). After SBPROBE's reset (00h written to 00h, SBDK:2651-2653): C0 still F8h in 30h-37h, where SBDK's defaults are 24 for master, voice and MIDI (C0h, -14 dB, SBDK:2686) and 0 for CD (00h, -62 dB, SBDK:2696): 86Box's reset is not the data sheet's (written here as a disagreement, rule 1); the pin C0h x6 and 00h x2, SBDK's; a2 C0h in all eight, CD at -14 dB where SBDK says -62 dB (a2's reset, written here). The planted check: 36h written A0h reads back A0h on all three (28h follows as AFh); the read after SBPROBE equals SBPROBE's dump on C0 and the pin, and on a2 but for 83h (00h, then FFh). So the registers say 0 dB for CD on all three; the 6 dB is not in them.
L4: cdlevel's plant (MI1's track 18 in noise: 3 ok, and 2 BAD on the level with the DC left in); MIXREAD's plant above.
Trace (reading only; B is frozen). Pin 546b389: src/audio/mounted.asm:591-620, cd_gain_update: each channel's gain is (cd_volume + 1) x config_cd_volume / 100, then times the virtual mixer's CD level (sb_mixer_gain of 36h) shifted right 15: 256 with every level at its top. src/audio/mix.asm:150-152 ("Unity gain halves each sample"), 166-173 (each disc sample times cd_gain, shifted right 9: at 256, half, -6.02 dB), 179-181 ("A gain of 256 or less keeps every sample inside 16 bits, so nothing needs clipping"). The game's own sound: src/audio/mix_run.asm:77-78 (times sb_pcm_gain, shifted right 15) and 160-162 ("A PCM gain of 32768 in both channels leaves every sample as it is"): unity. The install's note, src/audio/guest_config.asm:122-124: "the reset values with every level at its top, as the card's own setup program leaves it, and CD audio at 0 dB". a2 245759c: src/audio/mounted.asm:574-603, the same cd_gain_update; src/audio/mix.asm:181-194, the same shift by 9 (no comment there).
By design: the code says so for its mix (mix.asm:150, its unity gain halves each sample; 179-181, so a sum needs no clipping), and its install's note calls the same setting 0 dB (guest_config.asm:122-124); the two disagree. The row stays (the owner, 4 Nov 2026: "the row stays, since half level is heard"): the disc's music is 6 dB under the game's own sound relative to the real card.
Hypothesis (labelled; mine): headroom for the sum of the disc and the game's sound in 16 bits.
0.9.5-a2: the same 6.0 dB and the same code (above): upstream.
Evidence: emulator (the captures of plan 28b798e7 and the sweep; MIXREAD one boot each). Hardware: UNCONFIRMED. A7: the same track recorded from the card's line-out through a real CD on the card's CD input (the JEMM boot) and through uCDD (the UCDD boot), the levels compared.
Accepted as applied (the owner, 5 Nov 2026, on the 13:22Z report: "58 and 59 as applied are accepted, the 6 dB row carrying both comments and the code line"). a2's mixer reset is filed here as a disagreement with the data sheet: after a reset (SBDK:2651-2652, "After a reset, all the registers will be restored to their default values") a2's virtual mixer reads C0h in 36h/37h, CD at 24 (-14 dB), where SBDK:2688 and 2696 give the CD's default as "0 => - 62 dB" (MIXREAD after SBPROBE's reset, results/mixer/mixread_a2.txt); the pin reads 00h, SBDK's. For the line-out measurement at A7 (the PC's CT2291 read after the same reset). 86Box's own card's reset is 86MIXRESET (the emulator disagreements).
- Measured (the owner's decision of 8 Nov 2026 on question 72: "a2's
  game-sound level during CD playback against outside it, on the CD-audio
  games with both, for the PC's line-out at A7"; the bench's
  runs/rec/cdgame.py, results/sweep/cdgame_ac.txt, 8 Nov 2026; emulator):
  the disc's track taken out of each 0.5 s window by least squares, the
  game's own sound left, against C0's. 23 CD-audio readings; 4 with game
  sound under the music over the fit's floor (C0's residual over -15 dB of
  the window), 2 readable on a2: ADARK1 a06419fc, a2 -5.93 dB during CD
  playback against -1.14 outside it (the pin -5.04 and -5.85); LOOM
  a06419fc, a2 -5.98 during, outside not read (its a2 music fit -8.90 dB,
  not -6.0: weaker). On these two, a2's game sound comes out about 6 dB
  under C0's while the CD plays and near C0's outside it. The music-only
  games read the fit's floor (-20 to -23 dB) and say nothing of game sound.
- decides = "SBDK:2528-2532 ('The output mixing path takes signals from the
  PC Speaker, Voice, MIDI, Mic, CD or Line-In sources'): each source at its
  own volume, the closest line; none says in words that one source's level
  does not move with another's"
- searched = "terms: CD, voice, mix; hits: 10 in 4 documents (SBDK 3, SBG 3,
  ES1868 2, notes/sound-cards.md 2); 8 Nov 2026"
- Evidence: emulator (two games, one firm). For A7: the PC's line-out with a
  game's sound under its CD music, the bare card against the UCDD boot.

### CAND-28 A6 sweep, a class: DOS's "Packed file is corrupt" under uCDD where the bare card runs the same game, CANDIDATE_UCDD_LOWMEM (the class from 5 Nov 2026; no member yet; both builds)

- decides = "silent: DOS's own loader message decides, the bare card's run of the same game (C0) the control (the owner, 5 Nov 2026, the EXEPACK ruling)"
- searched = "terms: Packed file is corrupt, EXEPACK, LOADFIX; hits: 2 in 1 documents (RBIL_G 2); 5 Nov 2026"
Bin: CANDIDATE_UCDD_LOWMEM (the owner, 5 Nov 2026: "a run whose screen shows "Packed file is corrupt" under uCDD while the bare card runs the same game is a candidate of a new class, CANDIDATE_UCDD_LOWMEM, open in both builds, remedy LOADFIX; where the bare card fails too (Contra, Thexder) the row is GAME_FAULT with the message").
Cell: any program packed with EXEPACK that the game's launcher runs under uCDD's boot.
The class's number, each boot's free low memory (MEM /C in the sweep's v2 boot, results/env-v2/memc_*.txt, line 12 and line 29): C0 free conventional 609,888 bytes, largest executable program 609,616; the pin 635,584 and 635,312; a2 630,624 and 630,352. uCDD's boots leave 25 KB (the pin) and 20 KB (a2) more low memory free, so a program loads that much lower.
Members: none so far. GAME_FAULT with the message (the bare card fails too; results/calibration/bins.csv): THEXDER (the calibration: C0 and C2 at "Packed file is corrupt"), CONTRA (b08: C0 a black screen after its own loader; C2 and A2 at "Packed file is corrupt", A2 after "JemmEx: exception 06 occured at CS:EIP=0000:0000C38D" in program 052C).
Hypothesis (the calibration's, untested): the loader's unpacking fails when the program is loaded below 64 KB with DOS high; LOADFIX the remedy. Not measured: the load address.
Classifier: calclass.py's packed() and the bin before the other candidates (test_calclass.py, three real screens).
Evidence: emulator.

### CAND-29 A6 sweep, b07: Gabriel Knight 2 stops under uCDD at DOS's "General failure reading drive G" (the pin) and "General failure reading device aep" (a2), 1.4 s after the launch, and runs with sound without it (found 4 Nov 2026 in b07; a row 5 Nov 2026; open; both builds)

- decides = "MSCDEX:347 ('C  General failure'): the device driver's error code 0Ch, which DOS reports as "General failure reading drive G"; which request uCDD failed is not read"
- searched = "terms: General failure, drive not ready, reading drive; hits: 30 in 12 documents (RBIL_G 6, DOC_MEMORY 4, MSCDEX 3, RBIL_J 3, RBIL_K 3, RBIL_B 2); 5 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: a candidate on both builds (the owner, 5 Nov 2026: "GK2's "General failure reading drive G" is a candidate on both builds ... confirmed by the 2-of-3 rule"); its sub-type waits for the re-runs.
Cell: GK2 is a five-disc set mounted through uCDD's .MDM list (catalogue/games.csv: multi_disc_n 5, image_type MDM); DOS/4GW, its own SB and AdLib code.
Controls: C0 acca1005-055 (86Box's drive, OAKCDROM, MSCDEX): RUNNING with sound from 6.32 s (guest time at 0.17 s).
Observed: the pin acca1005-056 and a2 acca1005-057, both "Abort, Retry, Fail?" at 1.4 s (CRASH); a2's device name garbled ("aep"), a lead not followed.
Re-runs: two more takes of each build (the 2-of-3 rule), in the re-run set.
Evidence: emulator, one take each.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): GK2 (98afa4fe-045) gives the same answer as at 32 frames, CDROM; both: stopped with an error silent; control: runs with sound.

### CAND-30 A6 sweep, b07: Ultimate Domain plays no sound on the pinned build where a2 and the bare card do (a fork-regression candidate; found 4 Nov 2026 in b07; a row 5 Nov 2026; open; the pin only)

- decides = "silent: the author's 0.9.5-a2 on the same bench is the control for a fork regression (the owner, 4 Nov 2026, question 57: a pin-to-a2 gap is a fork-regression candidate until the re-run says otherwise)"
- searched = "terms: Ultimate Domain, ULTIDOMA; hits: 0 in 0 documents; 5 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); control 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: fork-regression candidate (the owner, 5 Nov 2026: "Ultimate Domain a fork-regression candidate ... confirmed by the 2-of-3 rule").
Cell: Ultimate Domain (1994), real mode, its own SB and AdLib code (catalogue/games.csv); one ISO.
Observed: the same pictures on all three, RUNNING to the end; first sound C0 12.86 s, a2 13.11 s (acca1005-142, -144); the pin none in the window (acca1005-143).
Re-runs: two more takes on the pin (the 2-of-3 rule), in the re-run set.
Evidence: emulator, one take each.

### CAND-31 A6 sweep, the calibration and b08: Gabriel Knight 1's menu is silent on the pinned build where a2 and the bare card play on to the end (a fork-regression candidate; seen 2 Nov 2026 in the calibration as cover 0.16, read 5 Nov 2026 from the pictures; open; the pin only)

- decides = "silent: the author's 0.9.5-a2 on the same bench is the control for a fork regression (the owner, 4 Nov 2026, question 57: a pin-to-a2 gap is a fork-regression candidate until the re-run says otherwise)"
- searched = "terms: Gabriel Knight, GK1, menu music; hits: 0 in 0 documents; 5 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); control 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: fork-regression candidate by question 57, as CAND-30.
Cell: GK1 (Sierra SCI, DOS/4GW; catalogue/games.csv), a data disc (no audio track): its music is the game's own, through the virtual card.
Family (item 5): FAM-6 (by rule; the bench's reports/families.md).
Observed (b08, v2 at 32 KB; sound spans over -60 dBFS from the launch): C0 eecd58bf-013 2.7 to 15.4 s and 16.2 to 96.4 s; a2 eecd58bf-015 5.6 to 18.3 s and 18.4 to 96.5 s; the pin eecd58bf-014 6.4 to 19.1 s only, then the menu (RESTORE, PLAY, INTRO, QUIT) still and silent from 21.4 s to the end, HANG under question 62 (a). The pictures are the same on all three (the Sierra logo, then the menu). The calibration's three takes on the pin (28b798e7-448 to -450): cover 0.16 against C0 (28b798e7-445), HANG; C0's three takes RUNNING with cover 1.00.
Corrected (rule 7 form, 5 Nov 2026): old text (question 62, 4 Nov 2026): "GK1's C2, its Sierra logo held silent over 20 s before the menu"; new text: the logo has sound on the pin (6.4 to 19.1 s); the still, silent screen is the menu, to the end of the run. The first-sound delta (+3.65 s on the pin) stands as measured and goes to the LOAD check as ruled.
Re-runs: two more takes of a2 (the 2-of-3 rule for the control), in the re-run set.
Evidence: emulator; the pin 4 takes of 4, a2 1 take.
Label (item 6): GK1: LACKS-FIX: dcf071c4-027 the base differs first by state (state differs, sound agrees, level agrees)

### CAND-32 A6 sweep, the level part: game sound on the voice path comes out 6.0 dB under the bare card on the pinned build alone, a2 matching it (found 7 Nov 2026 when the level part read the matched measure; a row 8 Nov 2026 by the owner's decision on question 71; open; the pin only)

- decides = "SBDK:2681-2685 ('Registers 0x30/0x31 (Master volume .L/.R)', 'Registers 0x32/0x33 (Voice volume .L/.R)': '0 to 31 => - 62 dB to 0 dB, in 2 dB steps', the document's arrow and dash written so), so with 30h to 33h at F8h the voice path is at 0 dB; the bare card at the same register values is the control (rule 1)"
- Corrected (rule 7 form, 8 Nov 2026, the key opened at its lines, L42): old text "SBDK:2681-2686"; new text "SBDK:2681-2685" (2686 is the default's line, "Default is 24 => - 14 dB").
- searched = "terms: voice level, voice volume, DAC output level, 8-bit sample; hits: 57 in 15 documents (SBDK 13, SBG 13, ES1888 5, ES1868 4, AWE 3, CS4232 3); 7 Nov 2026" (register definitions; none compares a mixed voice path with the card's own)
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); control 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: the pin-only family, labelled FORK-REGRESSION or LACKS-FIX at A7 with the rest.
the owner, 8 Nov 2026 (from rules-bot, question 71): "(b), as a new row: CAND-32, game sound on the voice path a median 5.9 dB under C0 on the pin alone, a2 matching C0; pin-only family, labelled FORK-REGRESSION or LACKS-FIX at A7 with the rest; distinct from CAND-27 (CD music, both builds, by the code's own comment). The 82 games are listed under it, surveyed by sound engine under rule 10, and any engine that departs from the shape is named. Confirmation: three of the 82 re-run, one per major sound engine, and the code read for the line that halves the voice path on the pin and not on a2, cited by file and line, reading only. A pin-only level row whose offset is within the matched tolerance of -6.0 dB belongs to CAND-32; any other magnitude (TYRIAN, TYRIAN20) stays its own row."
Cell: every game whose sound reaches uCDD's virtual card as samples (the DSP's DMA path), on every card uCDD presents; FM and the speaker do not pass through it.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Distinct from CAND-27: CAND-27 is the disc's music, 6.0 dB under on both builds; this is the game's own samples, 6.0 dB under on the pin alone.
The rule, corrected (rule 7 form; the owner, 8 Nov 2026, question 72, 72.1): old text "any other magnitude (TYRIAN, TYRIAN20) stays its own row"; new text "any other cause stays its own row". "The expected level offset is the matched sound's source: -6.0 dB for the disc's track on both builds (CAND-27), 0 dB for game samples on a2 and the CAND-32 shape on the pin"; "The voice path is measured alone from the recorder's per-source record wherever it exists, else from pieces that carry samples; a row whose voice-source offset is within the matched tolerance of -6.0 dB is CAND-32's, FM dilution notwithstanding." Not installed yet (the order: the confirmations and T6 first, then the re-run set): the members below are the rule before 72.1, read on the whole matched gap; the rows between and the a2-only family's CD rows are read again under it. The recorder's per-source record (alrec.txt) holds each source's buffer times and states, not its samples, so for every capture so far the voice path comes from the pieces that carry samples.
CYBERIA2 (the owner, 8 Nov 2026, 72.2): "CYBERIA2's level part to CAND-32, its state its own row."
Also the shape, read through CAND-27's offset (found 8 Nov 2026, question 72): in 8 CD-audio games (ARCHIMED, BIGREDRA, CEO, DEDERBY2, DESCNT2V, REDRAMRA, SUPERKAR, TOMBRAIG) the raw matched gaps are the pin -5.9 to -6.1 dB and a2 within 0.25 dB of C0, the window holding game sound; under the family offset (-6.0 dB for CD audio) they were a2-only rows.
Members (the bench's cand32.py, the rule: a pin-only row by level whose pin gap to C0 lies within the matched tolerance, 0.5 dB, of -6.0 dB; results/sweep/cand32_ac.csv): 56 of the 84 level rows, 55 by level alone and CYBERIA2 by state and level (its level part only; its state keeps its own row). The members' median: the pin -5.98 dB, a2 -0.03 dB. By engine (the catalogue's sound_engine): Miles MSS 3 16 (ABZERO, ALIENODY, MEGARAC2, MK, ALBION, ASCENDY, DEATH, DW2, JAGGALLD, LORDORM2, MASTORI2, MCRITIC, ODDWORLD, SIMISLE, STARCON3, TERRANOV); HMI SOS 13 (CYBERMAG, MDK, ROTH, TERMFS, WITCHAV2, ANVLDAWN, CONQESTN, ESDAGGER, KYRA3, NORMAL, NORSEBYN, XCOMAP, AMULARM); own code, SB 7 (CYBERIA, JAZZCD, TNFSSE, CANNFOD2, HANNIBAL, LEXPRESS, FRANKOTH); DMX 5 (HERETICS, STRIFE, DOOM, FINALDOO, ULTDOOM); Sierra SCI 4 rows, 3 games (KQ5, KQ7, LSL7DOS twice); one each: NOVASTOR (engine unread), RAPTORCA (DMX, Apogee SS), INDY4 (Creative driver, iMUSE), THEMHOSP (Miles MSS 3, DigPak/MidPak), CYBERIA2 (Miles, HMI SOS, DiamondWare, DSMI), TERMVEL (Miles AIL 2, DigPak/MidPak), WC4POF (Miles, HMI SOS), SWTIECD (iMUSE), CANNFOD (Miles, HMI SOS), DUKE3D (Apogee SS), FLYINGT2 (own code, SB and AdLib).
Outside the rule, each its own row (28 level rows, 26 games, the pin's gap): TYRIAN20 -26.68, TOONSTRK -5.44, DW1 -5.14, EXTREMER -5.13, CAESAR2 -5.11, LSL6CD -5.00, XCOMUF -4.97 (two plans), BLUBROJA -4.88, ROTTDW -4.74, CELTTALE -4.68, FREDDY -3.92, BLAKESTP -3.62, POPULS2 -3.06, SWDFORC -2.74, QG4CD -2.65, SQ6 -2.52 (two plans), ALIENLEG -2.30, WACKYWHE -2.11, DESSTR -1.70, SQ4 -1.53, SIMCITY2 -1.47, GODTHUND -1.42, HOCUSPOC -1.19, REALMSOF -1.11, XANTH -0.79, JUNGLEST -0.62 dB; TYRIAN (-21.40 dB, by sound) the same. The pin-only family's count both ways: 99 games in all (103 rows); by cause, 46: CAND-32 with 54 games, and 45 games each with a row of its own (CYBERIA2's level part CAND-32's).
Survey (rule 10; cand32.py, results/sweep/cand32_survey_ac.csv and cand32_ac.txt: every A6 reading on the voice path, no CD music, with C2 and A2 matched; the shape is the pin within 0.5 dB of -6.0 dB and a2 within 0.5 dB of C0): the shape holds in the sample engines: DMX 5 of 5, Miles MSS 3 16 of 26, HMI SOS 15 of 26; the FM, speaker and MIDI engines read unchanged (both builds within 0.5 dB of C0): Creative driver 8 of 8, own AdLib 19 of 21, own speaker 25 of 28, Sierra SCI 25 of 34, AdLib driver 6 of 7, Miles AIL 2 3 of 3, Sound Images 3 of 3, CMS 3 of 4. Departs from the shape (a reading between, or a2 off C0), by engine: Miles MSS 3 10 (FADETOBL -12.32/-12.73, MEGAMANX, PRIMALRA, SYSTEMSH, ALIENLEG, BUBBBRI, CAESAR2, DW1, JAGGALL, PRIV2SE); HMI SOS 4 (METLTECE, TOONSTRK, JUNGLEST, DUMAST2); Apogee SS 4 (EXTREMER, REALMSOF, ROTTDW, DUKE3D's other plan); Loudness SS 2 (TYRIAN, TYRIAN20, -21 and -27 dB); Vision SL 1 (SEEKANDD, both builds -7.0 and -5.4); and 17 more engines in the report. A reading between 0 and -6 dB fits a mix of the game's FM or speaker sound (not on the voice path) with its samples (halved): a reading of the shape, not measured; the games' sources in the window are not separated.
Code (reading only; B is frozen). The line that halves is the same on both builds; what differs is a2's doubling of it while no disc plays, which the pin lacks.
  Pin 546b389: src/audio/mix_run.asm:406-408 (the 8-bit source: "sub edx, 128" then "shl edx, 7": half of full scale) and 469-470 (the 16-bit source: "sar edx, 1"), 379-382 ("a sample here is a 16-bit one halved"); then times sb_pcm_gain shifted right 15 (mix_run.asm:77; sb_state.inc:28, 32768 with every mixer level at its top: mixer.asm sb_pcm_update): unity on a halved sample. The general loop the same (mix.asm:539, "shl edx, 7"; 382, times sb_pcm_gain). No game_boost and no mix_gain anywhere in the pin's src/ (git grep: none).
  a2 245759c: the same half-level decode (mix.asm:795 "shl edx, 7"; 823 "sar edx, 1"), then mix.asm:18-19 ("Game samples decode at half level. The gain doubles them while no CD audio plays."), 22 (the target 65536), 47-55 (mix_gain: sb_pcm_gain times game_boost, shifted right 15), 227 ("The decoded game samples are half level: gain 32768 with CD, 65536 without."), 364 and 489 (each sample times mix_gain). game_boost came with the author's a5f3f18 ("Fix game sound and launch faults from the VOGONS report", 24 Oct 2026), not in the pin's history (git log -S game_boost 546b389: none; merge base 90ad361f). So with a disc playing a2 also halves game sound, as the pin does always (CAND-27's headroom).
  Corrected (rule 7 form, 8 Nov 2026, the lines opened again, L42): old text "21 (the target 65536)"; new text "22 (the target 65536)": line 21 is "pushad".
  Recorded as ruled (the owner, 8 Nov 2026, question 72): "CAND-32's row records the code lines read (pin mix_run.asm:406-408 and 469-470; a2 mix.asm:18-21, 227, 364, 489) and upstream's a5f3f18 as the commit the pin's history lacks; the label waits for A7 as ruled." a5f3f18 is the author's, in a2's history and not in the pin's.
Confirmation (the owner: "three of the 82 re-run, one per major sound engine"; the picks cand32.picks(), the agent's choice, question 72): ABZERO (Miles MSS 3, c87998b0, b06), XCOMAP (HMI SOS, c87998b0, b06), DOOM (DMX, 310ed652, b13), each "C2, two more takes", the 2-of-3 rule. Confirmed, all three (8 Nov 2026; plan 613746b1, bench 7a42043, 21:21:30Z to 21:34:19Z by its log; 6 of 6 RECORDED, ledger bf7cfe7; judged by the bench's rerunjudge.py, each take against its A6 plan's C0, results/rerun/613746b1/judged.txt): "DOS_ACT/ABZERO c87998b0 C2: confirmed (3 takes: the shape, the shape, the shape; gaps -6.01, -6.01, -6.01 dB, the sweep's first)", "DOS_ACT/DOOM 310ed652 C2: confirmed (3 takes: the shape, the shape, the shape; gaps -5.73, -5.78, -5.74 dB, the sweep's first)", "DOS_THNK/XCOMAP c87998b0 C2: confirmed (3 takes: the shape, the shape, the shape; gaps -6.01, -6.01, -6.02 dB, the sweep's first)". The judge's known-bad (no recording): ABZERO's b06 A2 take read the same way, "wave -0.01 dB, not the shape". ABZERO's watchdog state HANG at about 19 s on every take, as on C0 and a2 in b06: no state change. Old text (rule 7 form): "Not run yet: the re-run plan and the judge that reads a take against its own plan's C0 are still to be built."
Evidence: emulator (the A6 captures, one take each; the matched measure, levelcmp.py sweep); the code by reading. Hardware: UNCONFIRMED (A7: a sample game's level from the card's line-out on the JEMM boot and the UCDD boot).
- Membership by the voice-source offset (the owner's decision of 8 Nov 2026 on
  question 72, 72.1, with 73.3's pick; the bench's runs/rec/voicepick.py,
  cand32.py, results/sweep/voicepick_games_ac.csv and cand32_ac.txt): the
  pin's gap over the pieces where it falls more than 0.5 dB under a2. The
  level offset now by the matched sound's source (levelcmp.level_family):
  the disc's track -6.0 dB on both builds, game sound 0 dB. So the eight
  CD-audio games whose a2-only level rows read a2 6 dB over the CD offset
  (ARCHIMED, BIGREDRA, CEO, DEDERBY2, DESCNT2V, REDRAMRA, SUPERKAR,
  TOMBRAIG) are read on game sound, a2 within, and are CAND-32's. Members 76
  of the pin-only family's 100 level rows (75 whole, CYBERIA2 by its level
  part); 24 stay their own rows, voice-source offsets -6.76 to -3.3 dB
  (73.3's limit: FM and samples in one piece dilute).
- Membership by source (the owner's decision of 8 Nov 2026 on question 76,
  76.4: "which source carries FM is established per build on a game with
  FM-only music, recorded; if on the pin FM lands in source 1 with the
  samples, the voice-source gap is read only over pieces where C0's FM
  source is silent; the known-bad covers both cases. CAND-32's within the
  matched tolerance of -6.0 dB on that gap, its own row otherwise"; his
  order of 9 Nov 2026: the per-source measure first). FM is in source 2
  (the OPL's) on C0, the pin and a2 (REALMSOF's takes), so the 21 between
  rows of the re-run set (plan 824f772f) are read on source 1 alone (the
  card's digital output: the samples), the pin against C0 (C0 taken again
  for 17 of them, plan 706b82c9), two takes alike (three for the v1 rows).
  The bench's runs/rec/srcgap.py, results/sweep/srcgap_ac.txt (9 Nov 2026):
  CAND-32's, 12: ROTTDW, DESSTR, JUNGLEST, SWDFORC, ALIENLEG, HOCUSPOC,
  CELTTALE, FREDDY, POPULS2, SQ4, SQ6, GODTHUND (-5.56 to -6.42 dB on
  source 1, where the mix read -3.15 to -6.10). Their own rows, 3: EXTREMER
  (-5.32, -5.39, -5.10), XCOMUF (-5.40, -5.41, -5.63), BLUBROJA (-5.22,
  -5.19). Not settled, 6: SIMCITY2 (-6.12 and -6.52) and QG4CD (-6.81 and
  -5.76), their two takes either side of the edge; REALMSOF and XANTH,
  their samples too few (under 50 pieces: FM carries them); BLAKESTP and
  WACKYWHE, their C0 takes' sources not rebuilding the mix (the measure's
  limit: a repeated sample placed 1.9 s late; a leftover that grows
  through the take). the owner's decision of 9 Nov 2026 on the 05:19Z report:
  the 12 memberships stand; EXTREMER, XCOMUF and BLUBROJA stay their own
  rows by the rule, flagged "near CAND-32" with their readings above, for
  the line-out at A7; SIMCITY2 and QG4CD take a third take (the candidate
  step); REALMSOF, XANTH, BLAKESTP and WACKYWHE are not read, the measure's
  limit as named above, and a level row not read is not a candidate. Was:
  "The member count waits for the re-run judge."
  decides: silent: the bench's own measure under the owner's decision above;
  searched = "terms: FM, OPL, voice level, mixer source, sample level;
  hits: 860 in 84 documents (1543 20, 630 20, 686A 20, 686B 20, 8231 20,
  CS4232 20); 9 Nov 2026" (the chips' own mixers and OPL registers: none
  says how a bench reads a recorder's sources).
- Measured on C1 (the owner, 10 Nov 2026, question 80, 80.1: "The 17 are
  read once by the matched gap against C0 under the voice offset (0 dB),
  one worker, and the result goes on CAND-32's row as a measurement of
  whether the CD-only build also halves the voice path; it decides nothing
  for C1"): it does not. The 17 rows read by source (the pin's level
  between CAND-32 and their own), their C1 takes (plan 8439670a, three
  each; the bench's results/rerun/8439670a/judged.txt, rerunjudge
  dab24b5d): gaps -0.50 to 0.56 dB against C0, 50 of 51 takes within
  level_spread_db of 0 dB, EXTREMER's third take (0.56 dB) the one
  outside; the pin's full build (C2) read -0.62 to -5.13 dB on the same
  17 by the whole matched gap (the list above). So what lowers the pin's
  level on these games shows only where the build carries the game's
  sound (C2), not on its CD path alone (an inference from the two builds'
  readings). It
  decides nothing for C1 (80.1); C1's level takes are not applicable for
  bin 7.
  decides: none (a measurement; it states no expected result).
- Evidence: emulator.

<!-- A7 triage's candidate rows, CAND-33 to CAND-169 (project_a.md:406; the owner's decision of 10 Nov 2026 on the 11:15Z report, item 8): every pin or a2 row of the bench's results/sweep/triage.csv binned CANDIDATE_UCDD_* or FLAKY_ goes to one row; 284 candidates (a game on a build), 83 to the existing rows (CAND-32 63, CAND-23 8, CAND-24 5, CAND-25 2, CAND-26 2, CAND-29 2, CAND-31 1), 201 to these 137; the map and the cell scope of each: the bench's reports/candidates.md. The label of the pin-only rows (item 6) is added when the base plan is read. -->
Label (item 6), the family: each member without a base take of its own points to its family's base readings (FAM-1; the bench's reports/families.md); the three picks as below
Label (item 6): ABZERO, a pick: LACKS-FIX: dcf071c4-041 the base differs first by level (state agrees, sound agrees, level differs; gap -6.01 dB against the pin's -6.01); a confirmation pick of CAND-32, standing for the family
Label (item 6): DOOM, a pick: UNKNOWN: dcf071c4-042 the base differs first by state (state differs, sound differs, level not read; gap - dB against the pin's -5.73); a confirmation pick of CAND-32, standing for the family
Label (item 6): XCOMAP, a pick: LACKS-FIX: dcf071c4-043 the base differs first by level (state agrees, sound agrees, level differs; gap -6.02 dB against the pin's -6.01); a confirmation pick of CAND-32, standing for the family
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): DUKE3D (2cb24606-020): RUNNING, sound from 9.90 s; level -0.23 dB (agrees); wave READ_DIFFERS gaps 7 over 5; on 0.9.5-a2 PASS, on a3 PASS (its stored a2 take b3894b8a-063, matched beside it the same day, reads the same: gaps 8 over 5, one take. Its PASS there stands on state, sound, level and time: its wave was not read, as the owner ruled for the pairs without CD audio on 10 Nov 2026). SUPERKAR (2cb24606-021): RUNNING, sound from 2.54 s; level -0.11 dB (agrees); first sound +0.59 s against C0, allowed 9.91 (agrees); wave READ_SAME; on 0.9.5-a2 PASS, on a3 RUNS_WITH_SOUND.
Duke Nukem 3D on 0.9.5-a2, 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): the note above ends. Its two further takes read gaps 6 and 6 over the 5 its own control allows, after the 8 of its first: 3 of 3, CANDIDATE_UCDD_SFX by wave, CAND-173 and FAM-42. On 0.9.5-a3 it has one take of its own whose wave is not read; it stays a pass there on state and sound.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): TERMVEL is read as protected mode (TV.EXE only starts GAME.EXE, which carries DOS/4GW; read by hand): on the pin it starts late as well, 18.5 s after the control, the limit 10.79 s, on all 3 takes. Its level reading does not move.

### CAND-33 A7 triage, the PMODE/W extender: stops under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3, 4 of 4.
Cell: the PMODE/W extender across its cells (the owner, 10 Nov 2026, item 8: "PMODE/W on a2 is one report for its cell"), 5 games, 5 share this outcome on a2.
Family (item 5): FAM-3, FAM-6 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/BLASTER! (Blaster! (1997)), DOS_ACT/DEATHRAL (Death Rally (1996)), DOS_ACT/RAYMAN (Rayman (1996)), DOS_ACT/RAYMANF (Rayman Forever (1996)), DOS_ACT/STORM96 (S.T.O.R.M. (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BLASTER! (plan 012e9f79): C0 012e9f79-142 RUNNING, sound from 15.02 s; a2 012e9f79-144 EXITED, silent; its last screen "PMODE/W DOS Extender v1.33 / Copyright (C) 1994-1997, Charles Scheffold and Thomas Pytel"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Observed: DEATHRAL (plan acca1005): C0 acca1005-061 RUNNING, sound from 2.68 s; a2 acca1005-063 EXITED, silent; its last screen "JemmEx v5.86 [01/25/26] / JemmEx loaded"; runs with -vcpi (-install -vcpi take 0b2299c9-029 RUNNING where the take without is EXITED); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Observed: RAYMAN (plan a06419fc): C0 a06419fc-022 RUNNING, sound from 7.44 s; a2 a06419fc-024 EXITED, silent; its last screen "JemmEx v5.86 [01/25/26] / JemmEx loaded"; runs with -vcpi (-install -vcpi take 0b2299c9-031 RUNNING where the take without is EXITED); not identified as VCPI-only; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Observed: RAYMANF (plan 012e9f79): C0 012e9f79-022 RUNNING, sound from 8.23 s; a2 012e9f79-024 EXITED, silent; its last screen "JemmEx loaded / Bad command or file name"; runs with -vcpi (-install -vcpi take 0b2299c9-033 RUNNING where the take without is EXITED); not identified as VCPI-only; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Observed: STORM96 (plan 012e9f79): C0 012e9f79-025 HANG, silent; a2 012e9f79-027 EXITED, silent; its last screen "This game is comprised of 3 CDs. / Press Ctrl+Alt+PgDn to switch discs when prompted."; runs with -vcpi (-install -vcpi take 0b2299c9-035 HANG where the take without is EXITED); not identified as VCPI-only; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Observed, a3 plain (0.9.5-a3; plan 0b2299c9): BLASTER! 0b2299c9-028 EXITED, silent; DEATHRAL 0b2299c9-030 EXITED, silent; RAYMAN 0b2299c9-032 EXITED, silent; RAYMANF 0b2299c9-034 EXITED, silent; STORM96 0b2299c9-036 EXITED, silent.
Observed, a1 (0.9.5-a1, plain install; plan 531c872d, item 4 (c)): BLASTER! 531c872d-004 EXITED, silent; DEATHRAL 531c872d-007 EXITED, silent; RAYMAN 531c872d-008 EXITED, silent; RAYMANF 531c872d-005 EXITED, silent; STORM96 531c872d-006 EXITED, silent.
Observed, a3 with -install -vcpi (plan 531c872d, item 4 (b)): BLASTER! 531c872d-011 HANG, silent; DEATHRAL 531c872d-014 RUNNING, sound; RAYMAN 531c872d-015 RUNNING, sound; RAYMANF 531c872d-016 RUNNING, sound; STORM96 531c872d-017 HANG, silent.
Observed, the pin with -install -vcpi (plan 531c872d, item 4 (b)): BLASTER! 531c872d-021 RUNNING, sound; DEATHRAL 531c872d-022 RUNNING, sound.
Observed, the base (upstream's 0.9.3b, plan 1d1a7ae0; the owner's decision of 10 Nov 2026 on the 22:11Z report, item 4): RAYMAN 1d1a7ae0-014 RUNNING, sound; RAYMANF 1d1a7ae0-003 RUNNING, sound; STORM96 1d1a7ae0-006 HANG, silent, as its control; BLASTER! 1d1a7ae0-002 HANG, silent; DEATHRAL 1d1a7ae0-010 CRASH, silent. For RAYMAN, RAYMANF and STORM96, which a1, a2 and a3 stop and the pin does not, the base reads as the pin: the author's line moved since 0.9.3b (UPSTREAM-REGRESSION). BLASTER! and DEATHRAL stop on the base as on the pin and a2. Every base take's install line "The uCDD driver is installed."; one take each.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, items 6 and 8): a sixth game, DOS_ACT/STARGUNN (Stargunner (1996); its own row, CAND-41): PMODE/W by its program file, EXITED on a2 in 4 of 4 takes, RUNNING with sound from 6.75 s with -install -vcpi (20ccf7ed-007).
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): STORM96: UPSTREAM-REGRESSION: 1d1a7ae0-006 the base differs by nothing read (state agrees, sound agrees, level not read)
Label (item 4 of the decision on the 22:11Z report): RAYMANF: UPSTREAM-REGRESSION: 1d1a7ae0-003 the base differs by nothing read (state agrees, sound agrees, level agrees)
Label (item 4 of the decision on the 22:11Z report): RAYMAN: UPSTREAM-REGRESSION: 1d1a7ae0-014 the base differs by nothing read (state agrees, sound agrees, level agrees)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-BLASTER! (plan 012e9f79), SWP-P133-A2-DEATHRAL (plan acca1005), SWP-P133-A2-RAYMAN (plan a06419fc); two more takes each in plan 531c872d (the charter's 11.3): BLASTER!, DEATHRAL.
Hypothesis: none. Evidence: emulator (plans 012e9f79, a06419fc, acca1005, 0b2299c9, 531c872d), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): RAYMAN (2cb24606-015): EXITED, silent; on 0.9.5-a2 CANDIDATE_UCDD_HOST by state, on a3 CANDIDATE_UCDD_HOST by state. RAYMANF (2cb24606-016): EXITED, silent; on 0.9.5-a2 CANDIDATE_UCDD_HOST by state, on a3 CANDIDATE_UCDD_HOST by state.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed: DEATHRAL stops and is back at DOS after its loading line and "Stack Overflow!" (a photo). On the bench 0.9.5-a4 stops too, with no message read (250e6848-002, the recompiler off); the words were seen there with a4 in the kit's try (the recompiler on), and with the pin and 0.9.3b. Without a driver it plays on this PC (AKIT, run 29).

### CAND-34 A7 triage, sierra-sci x DOS/4GW: its sound is -5.00 to -2.52 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only by level; SQ6 on 0.9.5-a2 too, by its sound)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1, 3 of 3; SQ6 on a2 CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: sierra-sci x DOS/4GW, 7 games, 5 share this outcome, scope MAJORITY.
Family (item 5): FAM-1, FAM-2, FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/LSL6CD (Leisure Suit Larry 6 - Shape Up or Slip Out (1993)), DOS_THNK/QG4CD (Quest for Glory IV - Shadows of Darkness (Enhanced) (1993)), DOS_THNK/SQ6 (Space Quest VI - Roger Wilco in the Spinal Frontier (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read, not run; for SQ6 two takes, below.
Observed: LSL6CD (plan eecd58bf): C0 eecd58bf-019 RUNNING, sound from 8.06 s; pin eecd58bf-020 RUNNING, sound from 10.77 s, level -5.00 dB; pin takes 1 of 1.
Observed: QG4CD (plan eecd58bf): C0 eecd58bf-028 RUNNING, sound from 2.29 s; pin eecd58bf-029 RUNNING, sound from 4.61 s, level -2.65 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Observed: SQ6 (plan 9068b37f): C0 9068b37f-004 RUNNING, sound from 6.46 s; pin 9068b37f-005 RUNNING, sound from 9.20 s, level -2.52 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Label (item 6): LSL6CD: UNKNOWN: no base take of its own; its family's base readings: FAM-1 (reports/families.md)
Label (item 6): QG4CD: LACKS-FIX: dcf071c4-035 the base differs first by level (state agrees, sound agrees, level differs; gap -2.66 dB against the pin's -2.65)
Label (item 6): SQ6: UNKNOWN: dcf071c4-038 the base differs first by level (state agrees, sound agrees, level differs; gap -3.16 dB against the pin's -2.52)
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 5): SQ6 on 0.9.5-a2 passed on state, sound, level and time; its sound differed on one take and was counted; with two further takes it is CANDIDATE_UCDD_SFX by wave (FAM-38): reproduced, 3 of 3 (the sweep's pair first, then d39077e5-039, d39077e5-040): READ_DIFFERS back 74 over 22; jumps 120 over 34 | READ_DIFFERS back 84 over 22; jumps 115 over 34 | READ_DIFFERS back 66 over 22; jumps 120 over 34. 0.9.5-a3: CANDIDATE_UCDD_SFX, carried from 0.9.5-a2. The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-063 and d39077e5-064): steps back 18, jumps 33, gaps 0 and steps back 15, jumps 27, gaps 0. By the same limits both takes read as the bare card: the steps are not there without the virtual sound card and the host. That build is the pin's source: it does not say where 0.9.5-a2's own come from. The steps on 0.9.5-a2: steps back and jumps together 194, 199 and 186; of them where the control repeats itself 90, 93 and 87, where chance alone would give 45, 48 and 40; the net shift at the window's end -2.082, -9.485 and -2.152 s; the control against its own second take: 16, of them 9, its net shift 0.005 s.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LSL6CD (plan eecd58bf), SWP-P133-C2-QG4CD (plan eecd58bf), SWP-P133-C2-SQ6 (plan 9068b37f).
Hypothesis: none. Evidence: emulator (plans 9068b37f, eecd58bf, d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): SQ6 on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: SQ6 on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 1 of ten cuts of 60 ms (still inside), 1 of ten cuts of 120 ms (still inside) and 1 of ten repeats of 120 ms (still inside). Inside the allowance does not show that there is no step.

### CAND-35 A7 triage, digpak x Phar Lap: stops under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: digpak x Phar Lap, 2 games, 2 share this outcome, scope CELL.
Family (item 5): FAM-3, FAM-6 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/TRANSPOR (Transport Tycoon (1994)), DOS_THNK/TRANTDLX (Transport Tycoon Deluxe (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TRANSPOR (plan db8eed0f): C0 db8eed0f-187 RUNNING, sound from 6.07 s; pin db8eed0f-188 HANG, silent; runs with -vcpi (-install -vcpi take 0b2299c9-016 RUNNING where the take without is HANG); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-189 EXITED, silent; its last screen "Fatal Error TNT.10093: Unable to allocate hardwired LDT descriptors from DPMI ho / st"; runs with -vcpi (-install -vcpi take 0b2299c9-015 RUNNING where the take without is EXITED); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Observed: TRANTDLX (plan db8eed0f): C0 db8eed0f-190 RUNNING, sound from 9.84 s; pin db8eed0f-191 HANG, silent; runs with -vcpi (-install -vcpi take 0b2299c9-020 RUNNING where the take without is HANG); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-192 EXITED, silent; its last screen "Fatal Error TNT.10093: Unable to allocate hardwired LDT descriptors from DPMI ho / st"; runs with -vcpi (-install -vcpi take 0b2299c9-019 RUNNING where the take without is EXITED); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Second emulator (22 Dec 2026; the owner's rule of that day, item 2 of the decision on the 03:07Z report; bench rows REF-P133-X0-TRANSPOR and REF-P133-XA2-TRANSPOR): REPRODUCED for TRANSPOR on 0.9.5-a2. It ends there (4fa5b56d-002) with the same message as on 86Box (db8eed0f-189), "Fatal Error TNT.10093: Unable to allocate hardwired LDT descriptors from DPMI ho[st]", and its control runs on both (4fa5b56d-001, db8eed0f-187). TRANTDLX and the pin were not taken there.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TRANSPOR (plan db8eed0f), SWP-P133-A2-TRANSPOR (plan db8eed0f), SWP-P133-C2-TRANTDLX (plan db8eed0f), SWP-P133-A2-TRANTDLX (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): TRANSPOR, TRANTDLX.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed: TRANSPOR gives up by itself after some seconds, as on both emulators. No run without uCDD with its disc.

### CAND-36 A7 triage, hmi-sos x Borland RTM: stops under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 4 of 4.
Cell: hmi-sos x Borland RTM, 2 games, 2 share this outcome, scope CELL.
Affected: DOS_ACT/SSF2T (Super Street Fighter II Turbo (1995)), DOS_THNK/FRONTIER (Frontier - First Encounters (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: SSF2T (plan db8eed0f): C0 db8eed0f-004 RUNNING, sound from 22.94 s; pin db8eed0f-005 CRASH, silent; its last screen "DS=045C ES=045C FS=CC9D GS=052C [CS:IP]=FF FF F7 45 08 FF 0F 00 / Press ESC to abort program ?"; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Observed: FRONTIER (plan cd5dead2): C0 cd5dead2-043 RUNNING, sound from 5.59 s; pin cd5dead2-044 CRASH, silent; its last screen "DS=043F ES=00C9 FS=CC9D GS=052C [CS:IP]=FF FF 00 00 00 00 FF 00 / Press ESC to abort program ?"; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): SSF2T: LACKS-FIX: 1d1a7ae0-001 the base differs first by state (state differs, sound differs, level not read)
Label (item 6): FRONTIER: LACKS-FIX: dcf071c4-011 the base differs first by state (state differs, sound differs, level differs)
Read again 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): on 0.9.5-a2 FRONTIER passed on state, sound, level and time until its recordings were compared; against the game's own second control, which repeats itself, and with two further takes it is CANDIDATE_UCDD_SFX by wave (FAM-38): reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-043, ef6e74bc-044): READ_DIFFERS back 154 over 130; jumps 183 over 174 | READ_DIFFERS back 163 over 130; jumps 183 over 174 | READ_DIFFERS back 171 over 130; jumps 183 over 174; pieces of sound compared: 1494, 1443, 1455. The row holds both builds from today.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SSF2T (plan db8eed0f), SWP-P133-C2-FRONTIER (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2, db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. FRONTIER on 0.9.5-a2, takes cd5dead2-045, ef6e74bc-043, ef6e74bc-044: steps back and jumps together 337, 346, 354; of them where the control repeats itself 93, 108, 106, where chance alone would give 43, 46, 53; of one 40 ms piece 4, 2, 5, the rest larger; the net shift at the window's end -0.82, -0.82, -0.30 s. The control against its own second take: 264 steps, 103 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): FRONTIER on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: FRONTIER on 0.9.5-a2, three takes: 0 and 0, 0 and 1, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 28, 23, 28; planted in one of these takes, the count finds 1 of ten cuts of 60 ms (still inside), 1 of ten cuts of 120 ms (still inside) and 1 of ten repeats of 120 ms (still inside). Inside the allowance does not show that there is no step.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SSF2T (98afa4fe-042) gives the same answer as at 32 frames, AUDIO; gaps 22 over 16; at 128: gaps 20 over 16.

### CAND-37 A7 triage, own-code x Phar Lap: stops under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: own-code x Phar Lap, 2 games, 2 share this outcome, scope CELL.
Family (item 5): FAM-3 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/CRUSREGR (Crusader - No Regret (1996)), DOS_ACT/CRUSREMO (Crusader - No Remorse (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: CRUSREGR (plan acca1005): C0 acca1005-064 RUNNING, sound from 7.32 s; pin acca1005-065 CRASH, silent; its last screen "DS=8F91 ES=0000 FS=CC9C GS=052C [CS:IP]=FF FF 91 8F 59 20 91 8F / Press ESC to abort program ?"; runs with -vcpi (-install -vcpi take 0b2299c9-009 RUNNING where the take without is CRASH); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 acca1005-066 EXITED, silent; its last screen "Halted file DOSFIX32\DESCRIPT.C, line 244. / ════════════════════════════════════"; runs with -vcpi (-install -vcpi take 0b2299c9-008 RUNNING where the take without is EXITED); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Observed: CRUSREMO (plan acca1005): C0 acca1005-067 RUNNING, silent; pin acca1005-068 CRASH, silent; its last screen "DS=8F91 ES=0000 FS=CC9C GS=052C [CS:IP]=FF FF 91 8F 59 20 91 8F / Press ESC to abort program ?"; runs with -vcpi (-install -vcpi take 0b2299c9-012 RUNNING where the take without is CRASH); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 acca1005-069 EXITED, silent; its last screen "Halted file DOSFIX32\DESCRIPT.C, line 244. / ════════════════════════════════════"; runs with -vcpi (-install -vcpi take 0b2299c9-011 RUNNING where the take without is EXITED); not identified as VCPI-only; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the cell own-code x Phar Lap has 3 games since INCA2's extender was corrected (CAND-112, another outcome); 2 of the 3 share this one, scope MAJORITY (CELL before).
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-CRUSREGR (plan acca1005), SWP-P133-A2-CRUSREGR (plan acca1005), SWP-P133-C2-CRUSREMO (plan acca1005), SWP-P133-A2-CRUSREMO (plan acca1005); two more takes each in plan 531c872d (the charter's 11.3): CRUSREGR, CRUSREMO.
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-38 A7 triage, ADARK2 (Alone in the Dark 2 (1993)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x REALMODE, 152 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-5 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ADARK2 (Alone in the Dark 2 (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ADARK2 (plan c7cfcb37): C0 c7cfcb37-070 RUNNING, sound from 2.45 s; pin c7cfcb37-071 RUNNING, sound from 3.25 s, level -5.52 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 10 over 4 | READ_DIFFERS gaps 9 over 4 | READ_DIFFERS gaps 11 over 4; the calibration, 3 of 3: READ_DIFFERS gaps 10 over 4 | READ_DIFFERS gaps 9 over 4 | READ_DIFFERS gaps 11 over 4; pin takes 1 of 1; a2 c7cfcb37-072 RUNNING, sound from 3.31 s; wave gaps 5 over 4; gaps 5 over 4; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ADARK2 (plan c7cfcb37), SWP-P133-A2-ADARK2 (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-39 A7 triage, ADARK394 (Alone in the Dark 3 (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x REALMODE, 152 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-5 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ADARK394 (Alone in the Dark 3 (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ADARK394 (plan c7cfcb37): C0 c7cfcb37-073 RUNNING, sound from 9.48 s; pin c7cfcb37-074 RUNNING, sound from 12.20 s, level -5.85 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 4 over 2 | READ_DIFFERS gaps 4 over 2 | READ_DIFFERS gaps 4 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 4 over 2 | READ_DIFFERS gaps 4 over 2 | READ_DIFFERS gaps 4 over 2; pin takes 1 of 1; a2 c7cfcb37-075 RUNNING, sound from 12.33 s; wave gaps 4 over 2; gaps 4 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ADARK394 (plan c7cfcb37), SWP-P133-A2-ADARK394 (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-40 A7 triage, GTRACING (GT Racing 97 (1997)): exits to DOS under uCDD where the bare card sits still (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by state, 3 of 3.
Cell: own-code x REALMODE, 152 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-20 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue has a signature for GTRACING's extender, Blue Sphere's own ("Dos Protected Mode Extender Ver 2.0 (C)BLUE SPHERE 1994,1996"; by its own messages it runs on XMS, VCPI or DPMI), REALMODE before: its bin on 0.9.5-a2 and a3 is CANDIDATE_UCDD_HOST, its cell own-code x Blue Sphere (1 game, scope SINGLETON), its family FAM-3 (FAM-20 before).
Affected: DOS_ACT/GTRACING (GT Racing 97 (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: GTRACING (plan c7cfcb37): C0 c7cfcb37-079 HANG, silent; a2 c7cfcb37-081 EXITED, silent; its last screen "TREVOAN Cyril / System DPMI"; crash noted: the build EXITED where C0 HANG (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-GTRACING (plan c7cfcb37); two more takes each in plan 531c872d (the charter's 11.3): GTRACING.
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-41 A7 triage, STARGUNN (Stargunner (1996)): exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by state, 4 of 4.
Cell: own-code x REALMODE, 152 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-20 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/STARGUNN (Stargunner (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STARGUNN (plan c7cfcb37): C0 c7cfcb37-088 RUNNING, sound from 6.18 s; a2 c7cfcb37-090 EXITED, sound from 7.53 s; its last screen "RAM DAC:       S3 Trio/Virge Internal 24 bit DAC / Clock Chip:    S3 Trio/Virge Internal Clock"; crash noted: the build EXITED where C0 RUNNING (extender REALMODE); 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, items 6 and 8): the catalogue's extender for STARGUNN is PMODE/W, read from its own program file (REALMODE before), so its bin on a2 is CANDIDATE_UCDD_HOST, its cell own-code x PMODE/W (2 games, 2 share this outcome, scope CELL) and its family FAM-3. Installed with -vcpi, 0.9.5-a2 runs it with sound from 6.75 s (plan 20ccf7ed, 20ccf7ed-007), where all four takes without the switch are EXITED: it belongs with CAND-33, the PMODE/W extender's row. The lines above are the first reading.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): STARGUNN: UNKNOWN: 1d1a7ae0-005 the base differs first by level (state agrees, sound agrees, level differs; gap 0.01 dB against the a2's -)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-STARGUNN (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): STARGUNN (2cb24606-014): EXITED, sound from 7.54 s; level -0.00 dB (differs); first sound +1.36 s against C0, allowed 3.77 (agrees); wave READ_DIFFERS cover 0.03; on 0.9.5-a2 CANDIDATE_UCDD_HOST by state, on a3 CANDIDATE_UCDD_HOST by state.

### CAND-42 A7 triage, ETERNAM (Eternam (1992)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x REALMODE, 152 games, 4 share this outcome, scope ISOLATED.
Family (item 5): FAM-23 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ETERNAM (Eternam (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ETERNAM (plan c7cfcb37): C0 c7cfcb37-097 RUNNING, sound from 5.51 s; a2 c7cfcb37-099 RUNNING, sound from 6.63 s; wave gaps 8 over 7; gaps 8 over 7; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-ETERNAM (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-43 A7 triage, SPIREXC (Spirit of Excalibur (1990)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 3 of 3.
Cell: own-code x REALMODE, 152 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-27 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/SPIREXC (Spirit of Excalibur (1990)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: SPIREXC (plan a06419fc): C0 a06419fc-040 RUNNING, sound from 13.38 s; pin a06419fc-041 RUNNING, sound from 14.06 s, level +0.00 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-123, 531c872d-124): READ_DIFFERS back 148 over 92; jumps 177 over 114 | READ_DIFFERS back 99 over 92; ; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-123, 531c872d-124): READ_DIFFERS back 148 over 92; jumps 177 over 114 | READ_DIFFERS back 99 over 92; jumps 134 over 114 | READ_DIFFERS back 108 over 92; jumps 13; pin takes 3 of 3; a2 a06419fc-042 RUNNING, sound from 14.14 s, level -0.03 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-121, 531c872d-122): READ_DIFFERS back 163 over 92; jumps 216 over 114 | READ_DIFFERS back 164 over 92;; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-121, 531c872d-122): READ_DIFFERS back 163 over 92; jumps 216 over 114 | READ_DIFFERS back 164 over 92; jumps 230 over 114 | READ_DIFFERS back 167 over 92; jumps 2; a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SPIREXC (plan a06419fc), SWP-P133-A2-SPIREXC (plan a06419fc); two more takes each in plan 531c872d (the charter's 11.3): SPIREXC.
Hypothesis: none. Evidence: emulator (plans a06419fc), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. SPIREXC on the pin, takes 531c872d-123, 531c872d-124, a06419fc-041: steps back and jumps together 233, 238, 313; of them where the control repeats itself 159, 164, 204, where chance alone would give 45, 43, 59; of one 40 ms piece 7, 6, 11, the rest larger; the net shift at the window's end +0.00, +0.00, +0.00 s. No second control is stored. SPIREXC on 0.9.5-a2, takes 531c872d-121, 531c872d-122, a06419fc-042: steps back and jumps together 394, 396, 372; of them where the control repeats itself 228, 232, 194, where chance alone would give 79, 83, 78; of one 40 ms piece 20, 15, 21, the rest larger; the net shift at the window's end +0.00, +0.00, -0.00 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): SPIREXC on the pin and SPIREXC on 0.9.5-a2 rest on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: SPIREXC on the pin, six takes: 0 and 0, 0 and 0, 0 and 0, 0 and 0, 2 and 4, 0 and 0 steps back and on, over the allowance in one of them (1 and 2 allowed); planted in one of these takes, the count finds 3 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). SPIREXC on 0.9.5-a2, three takes: 2 and 1, 0 and 2, 1 and 0 steps back and on, over the allowance in one of them (1 and 2 allowed); planted in one of these takes, the count finds 5 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 1 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step. Of the counted steps of SPIREXC on the pin (one take) four of six are 0.88 s, out and home, the music's own repeat.

### CAND-44 A7 triage, ST25 (Star Trek - 25th Anniversary (1992)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x REALMODE, 152 games, 4 share this outcome, scope ISOLATED.
Affected: DOS_THNK/ST25 (Star Trek - 25th Anniversary (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ST25 (plan c7cfcb37): C0 c7cfcb37-124 RUNNING, sound from 2.39 s; pin c7cfcb37-125 RUNNING, sound from 3.55 s; wave match 0.94; match 0.94; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ST25 (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-45 A7 triage, ADARK1 (Alone in the Dark (1992)): its sound is -5.95 to -1.66 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-1, FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ADARK1 (Alone in the Dark (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ADARK1 (plan a06419fc): C0 a06419fc-028 RUNNING, sound from 5.40 s; pin a06419fc-029 RUNNING, sound from 5.95 s, level -5.95 dB; pin takes 1 of 1; a2 a06419fc-030 RUNNING, sound from 5.98 s, level -1.66 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ADARK1 (plan a06419fc), SWP-P133-A2-ADARK1 (plan a06419fc).
Hypothesis: none. Evidence: emulator (plans a06419fc), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-46 A7 triage, BLAKESTP (Blake Stone - Planet Strike (1994)): its sound is -3.62 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/BLAKESTP (Blake Stone - Planet Strike (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BLAKESTP (plan acca1005): C0 acca1005-070 RUNNING, sound from 1.57 s; pin acca1005-071 RUNNING, sound from 1.76 s, level -3.62 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): BLAKESTP: LACKS-FIX: dcf071c4-013 the base differs first by level (state agrees, sound agrees, level differs; gap -3.43 dB against the pin's -3.62)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BLAKESTP (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-47 A7 triage, HOCUSPOC (Hocus Pocus (1994)): its sound is -1.19 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/HOCUSPOC (Hocus Pocus (1994)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: HOCUSPOC (plan acca1005): C0 acca1005-076 RUNNING, sound from 35.92 s; pin acca1005-077 RUNNING, sound from 36.14 s, level -1.19 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): HOCUSPOC: UNKNOWN: dcf071c4-017 the base differs first by level (state agrees, sound agrees, level differs; gap 12.40 dB against the pin's -1.19)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-HOCUSPOC (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-48 A7 triage, INNERWOR (Inner Worlds (1996)): its sound is -5.95 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/INNERWOR (Inner Worlds (1996)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: INNERWOR (plan 6d5d7c39): C0 6d5d7c39-136 RUNNING, sound from 1.78 s; pin 6d5d7c39-137 RUNNING, sound from 19.98 s, level -5.95 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-INNERWOR (plan 6d5d7c39); two more takes each in plan 531c872d (the charter's 11.3): INNERWOR.
Hypothesis: none. Evidence: emulator (plans 6d5d7c39), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): INNERWOR (2cb24606-017): EXITED, silent; on 0.9.5-a2 CANDIDATE_UCDD_SFX by state, on a3 CANDIDATE_UCDD_SFX by state.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): INNERWOR (98afa4fe-069) gives the same answer as at 32 frames, SFX; both: ended silent; control: runs with sound.

### CAND-49 A7 triage, DUNE2 (Dune 2 - The Building of a Dynasty (1992)): its sound is -3.71 to +9.16 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-11, FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/DUNE2 (Dune 2 - The Building of a Dynasty (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DUNE2 (plan acca1005): C0 acca1005-106 RUNNING, sound from 2.98 s; pin acca1005-107 RUNNING, sound from 3.19 s, level -3.71 dB; pin takes 1 of 1; a2 acca1005-108 RUNNING, sound from 3.27 s, level +9.16 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DUNE2 (plan acca1005), SWP-P133-A2-DUNE2 (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-50 A7 triage, ETERNAM (Eternam (1992)): its sound is -8.31 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ETERNAM (Eternam (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ETERNAM (plan c7cfcb37): C0 c7cfcb37-097 RUNNING, sound from 5.51 s; pin c7cfcb37-098 RUNNING, sound from 6.52 s, level -8.31 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ETERNAM (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-51 A7 triage, FWARS (Future Wars (1990)): its sound is -6.02 to -6.02 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-13 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/FWARS (Future Wars (1990)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: FWARS (plan a06419fc): C0 a06419fc-034 RUNNING, sound from 5.96 s; pin a06419fc-035 RUNNING, sound from 6.49 s, level -6.02 dB; pin takes 1 of 1; a2 a06419fc-036 RUNNING, sound from 6.59 s, level -6.02 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FWARS (plan a06419fc), SWP-P133-A2-FWARS (plan a06419fc).
Hypothesis: none. Evidence: emulator (plans a06419fc), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-52 A7 triage, GODTHUND (God of Thunder (1993)): its sound is -1.42 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/GODTHUND (God of Thunder (1993)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: GODTHUND (plan ebdee792): C0 ebdee792-118 RUNNING, sound from 12.44 s; pin ebdee792-119 RUNNING, sound from 14.27 s, level -1.42 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): GODTHUND: LACKS-FIX: dcf071c4-028 the base differs first by level (state agrees, sound agrees, level differs; gap -1.37 dB against the pin's -1.42)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-GODTHUND (plan ebdee792).
Hypothesis: none. Evidence: emulator (plans ebdee792), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-53 A7 triage, KYRA1 (Legend of Kyrandia Book 1 (1992)): its sound is +1.83 to +13.87 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-18, FAM-35 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/KYRA1 (Legend of Kyrandia Book 1 (1992)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: KYRA1 (plan acca1005): C0 acca1005-124 RUNNING, sound from 15.27 s; pin acca1005-125 RUNNING, sound from 15.42 s, level +1.83 dB; pin takes 1 of 1; a2 acca1005-126 RUNNING, sound from 2.02 s, level +13.87 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-KYRA1 (plan acca1005), SWP-P133-A2-KYRA1 (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-54 A7 triage, KYRA2 (Legend of Kyrandia Book 2 - The Hand of Fate (1994)): its sound is -2.70 to +11.85 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-18, FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/KYRA2 (Legend of Kyrandia Book 2 - The Hand of Fate (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: KYRA2 (plan acca1005): C0 acca1005-127 RUNNING, sound from 23.09 s; pin acca1005-128 RUNNING, sound from 23.34 s, level -2.70 dB; pin takes 1 of 1; a2 acca1005-129 RUNNING, sound from 8.46 s, level +11.85 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-KYRA2 (plan acca1005), SWP-P133-A2-KYRA2 (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-55 A7 triage, LLTOC (Lands of Lore - The Throne of Chaos (1993)): its sound is -3.34 to +12.29 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 18 share this outcome, scope ISOLATED.
Family (item 5): FAM-18, FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/LLTOC (Lands of Lore - The Throne of Chaos (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: LLTOC (plan acca1005): C0 acca1005-130 RUNNING, sound from 2.88 s; pin acca1005-131 RUNNING, sound from 24.00 s, level -3.34 dB; pin takes 1 of 1; a2 acca1005-132 RUNNING, sound from 3.50 s, level +12.29 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LLTOC (plan acca1005), SWP-P133-A2-LLTOC (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-56 A7 triage, ULTIDOMA (Ultimate Domain (1994)): its sound is +7.88 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x REALMODE, 152 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-11 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ULTIDOMA (Ultimate Domain (1994)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: ULTIDOMA (plan acca1005): C0 acca1005-142 RUNNING, sound from 12.86 s; a2 acca1005-144 RUNNING, sound from 13.11 s, level +7.88 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-ULTIDOMA (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-57 A7 triage, XANTH (Companions of Xanth (1993)): its sound is -0.79 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x REALMODE, 152 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/XANTH (Companions of Xanth (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: XANTH (plan acca1005): C0 acca1005-145 RUNNING, sound from 3.53 s; pin acca1005-146 RUNNING, sound from 3.80 s, level -0.79 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): XANTH: LACKS-FIX: dcf071c4-039 the base differs first by level (state agrees, sound agrees, level differs; gap -0.95 dB against the pin's -0.79)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-XANTH (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-58 A7 triage, INNERWOR (Inner Worlds (1996)): exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: own-code x REALMODE, 152 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/INNERWOR (Inner Worlds (1996)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: INNERWOR (plan 6d5d7c39): C0 6d5d7c39-136 RUNNING, sound from 1.78 s; a2 6d5d7c39-138 EXITED, silent; crash noted: the build EXITED where C0 RUNNING (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-INNERWOR (plan 6d5d7c39); two more takes each in plan 531c872d (the charter's 11.3): INNERWOR.
Hypothesis: none. Evidence: emulator (plans 6d5d7c39), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): INNERWOR (2cb24606-017): EXITED, silent; on 0.9.5-a2 CANDIDATE_UCDD_SFX by state, on a3 CANDIDATE_UCDD_SFX by state.

### CAND-59 A7 triage, ISHAR1 (Ishar - Legend of the Fortress (1992)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: own-code x REALMODE, 152 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-22 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ISHAR1 (Ishar - Legend of the Fortress (1992)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: ISHAR1 (plan ebdee792): C0 ebdee792-130 RUNNING, sound from 4.15 s; a2 ebdee792-132 RUNNING, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): ISHAR1: FORK-FIX: 1d1a7ae0-019 the base differs first by sound (state agrees, sound differs, level differs)
Read again 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): on the pin ISHAR1 passed on state and sound until its recordings were compared; against the game's own second control, which repeats itself, and with two further takes it is CANDIDATE_UCDD_SFX by wave (FAM-40): reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-045, ef6e74bc-046): READ_DIFFERS match 0.25 | READ_DIFFERS match 0.25 | READ_DIFFERS match 0.18; pieces of sound compared: 3, 3, 2. The row holds both builds from today.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-ISHAR1 (plan ebdee792).
Hypothesis: none. Evidence: emulator (plans ebdee792), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): ISHAR1 (2cb24606-012): RUNNING, silent; on 0.9.5-a2 CANDIDATE_UCDD_SFX by sound, on a3 CANDIDATE_UCDD_SFX by sound.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen as filed: some PC speaker sound in the intro before the game crashed (from memory, the evening of the run), where the bench has card and speaker both silent; sound from the card was not reported, so the card's half has no answer. The crash is CAND-212.

### CAND-60 A7 triage, MI2 (Monkey Island 2 - LeChuck's Revenge (1991)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: own-code x REALMODE, 152 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-14 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/MI2 (Monkey Island 2 - LeChuck's Revenge (1991)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: MI2 (plan ebdee792): C0 ebdee792-145 RUNNING, silent; pin ebdee792-146 HANG, silent; crash noted: the build HANG where C0 RUNNING (extender REALMODE); 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): MI2: UNKNOWN: dcf071c4-031 the base differs first by level (state agrees, sound agrees, level differs; gap -14.10 dB against the pin's -)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-MI2 (plan ebdee792).
Hypothesis: none. Evidence: emulator (plans ebdee792), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-61 A7 triage, PLANEDGE (Planet's Edge - The Point of No Return (1991)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: own-code x REALMODE, 152 games, 3 share this outcome, scope ISOLATED.
Affected: DOS_THNK/PLANEDGE (Planet's Edge - The Point of No Return (1991)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: PLANEDGE (plan 0978ab15): C0 0978ab15-007 RUNNING, sound from 0.94 s; pin 0978ab15-008 RUNNING, silent, level -28.11 dB; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 0978ab15-009 RUNNING, silent, level -13.94 dB; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PLANEDGE (plan 0978ab15), SWP-P133-A2-PLANEDGE (plan 0978ab15); two more takes each in plan 531c872d (the charter's 11.3): PLANEDGE.
Hypothesis: none. Evidence: emulator (plans 0978ab15), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): PLANEDGE (98afa4fe-061) gives the same answer as at 32 frames, SFX; both: runs silent; control: runs with sound.

### CAND-62 A7 triage, ULTIDOMA (Ultimate Domain (1994)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: own-code x REALMODE, 152 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-10 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ULTIDOMA (Ultimate Domain (1994)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: ULTIDOMA (plan acca1005): C0 acca1005-142 RUNNING, sound from 12.86 s; pin acca1005-143 RUNNING, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ULTIDOMA (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-63 A7 triage, LOLLYPOP (Lollypop (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: NONE x REALMODE, 137 games, 1 share this outcome, scope SINGLETON.
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the X-32 text in this game's files is its film player's (P.EXE, PlayFLC 3.12G), which its batch file runs before the game; the game itself, LOLLY_CD.EXE, is a real-mode program, so its extender stays REALMODE. The stored screens show what the film does: on the pin (fce952ae-002) the publisher's animated sign plays before the game's own pictures, and on C0 (fce952ae-001) no stored screen shows it. So the two recordings do not begin with the same material, and part of the match of 0.93 (0.88 on 0.9.5-a2) may be that; why the film does not show on C0 is not known, and how much of the difference it explains is not measured. Its bin does not move.
Affected: DOS_ACT/LOLLYPOP (Lollypop (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: LOLLYPOP (plan fce952ae): C0 fce952ae-001 RUNNING, sound from 12.98 s; pin fce952ae-002 RUNNING, sound from 4.80 s, level -6.26 dB; wave the calibration, 3 of 3: READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93; speed 0.97 | READ_DIFFERS match 0.93; the calibration, 3 of 3: READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93; speed 0.97 | READ_DIFFERS match 0.93; pin takes 1 of 1; a2 fce952ae-003 RUNNING, sound from 4.83 s; wave match 0.88; match 0.88; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LOLLYPOP (plan fce952ae), SWP-P133-A2-LOLLYPOP (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): LOLLYPOP (98afa4fe-058) fails by another measure than at 32, pass; match 0.86, level as due; at 128 the sound matches and is 1.5 dB under what is due. The pin at 128 (886a1d56-009): another measure, as for 0.9.5-a4: at 32 match 0.93 in three takes, at 128 the sound matches and is 1.5 dB under what is due.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): at 32 the match is short in 3 of 3 (0.86, 0.87, 0.87); at 128 it is inside in 3 of 3 (0.95, 0.95, 0.96), one of them 3 percent slow (speed 1.03). The level was read on the first take of each only: 1.5 dB under what is due at 128.

### CAND-64 A7 triage, BLUBROJA (Blues Brothers, The - Jukebox Adventure (1993)): its sound is -4.88 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: NONE x REALMODE, 137 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/BLUBROJA (Blues Brothers, The - Jukebox Adventure (1993)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: BLUBROJA (plan eecd58bf): C0 eecd58bf-094 RUNNING, sound from 3.87 s; pin eecd58bf-095 RUNNING, sound from 6.20 s, level -4.88 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): BLUBROJA: LACKS-FIX: dcf071c4-014 the base differs first by level (state agrees, sound agrees, level differs; gap -4.72 dB against the pin's -4.88)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BLUBROJA (plan eecd58bf).
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-65 A7 triage, CARMAGED (Carmageddon Max Pack (1998)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED; miles x DOS/4GW, 75 games, 9 share this outcome, scope ISOLATED; others x DOS/4GW, 10 games, 3 share this outcome, scope ISOLATED.
Affected: DOS_ACT/CARMAGED (Carmageddon Max Pack (1998)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: CARMAGED (plan fce952ae): C0 fce952ae-112 RUNNING, sound from 10.13 s; a2 fce952ae-114 RUNNING, sound from 17.25 s; wave match 0.82; match 0.82; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-CARMAGED (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): the pin 21.67 and 2.63 s, the limit 10.55 s, 1 of 2: FLAKY_CANDIDATE_UCDD_HOSTLOAD, as before; its family is FAM-46.

### CAND-66 A7 triage, DARKLIGH (Darklight Conflict (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 10 share this outcome, scope ISOLATED.
Family (item 5): FAM-5 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DARKLIGH (Darklight Conflict (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DARKLIGH (plan 012e9f79): C0 012e9f79-067 RUNNING, sound from 7.43 s; pin 012e9f79-068 RUNNING, sound from 13.69 s, level -5.94 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 7 over 2 | READ_DIFFERS gaps 8 over 2 | READ_DIFFERS gaps 7 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 7 over 2 | READ_DIFFERS gaps 8 over 2 | READ_DIFFERS gaps 7 over 2; pin takes 1 of 1; a2 012e9f79-069 RUNNING, sound from 10.49 s; wave gaps 3 over 2; gaps 3 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DARKLIGH (plan 012e9f79), SWP-P133-A2-DARKLIGH (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-67 A7 triage, EXTREMEA (Extreme Assault (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED; miles x DOS/4GW, 75 games, 9 share this outcome, scope ISOLATED.
Family (item 5): FAM-16 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/EXTREMEA (Extreme Assault (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: EXTREMEA (plan fce952ae): C0 fce952ae-124 RUNNING, sound from 11.05 s; a2 fce952ae-126 RUNNING, sound from 15.77 s; wave back 184 over 31; jumps 242 over 44; back 184 over 31; jumps 242 over 44; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-EXTREMEA (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): EXTREMEA (2cb24606-008): RUNNING, sound from 15.77 s; level -0.47 dB (differs); first sound +4.72 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS back 73 over 31; jumps 99 over 44; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. EXTREMEA on 0.9.5-a2, takes d8ea93b5-011, d8ea93b5-012, fce952ae-126: steps back and jumps together 458, 189, 426; of them where the control repeats itself 91, 96, 86, where chance alone would give 36, 25, 31; of one 40 ms piece 6, 7, 5, the rest larger; the net shift at the window's end +0.06, +0.06, +0.06 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): EXTREMEA on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: EXTREMEA on 0.9.5-a2, three takes: 0 and 1, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 10, 2, 13; planted in one of these takes, the count finds 3 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-68 A7 triage, LBA (Little Big Adventure (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 10 share this outcome, scope ISOLATED.
Family (item 5): FAM-32, FAM-8 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/LBA (Little Big Adventure (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: LBA (plan 012e9f79): C0 012e9f79-082 RUNNING, sound from 1.85 s; pin 012e9f79-083 RUNNING, sound from 2.99 s, level -6.00 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 19 over 2; back 18 over 17 | READ_DIFFERS gaps 19 over 2; back 19 over 17 | READ_DIFFERS gaps 21 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 19 over 2; back 18 over 17 | READ_DIFFERS gaps 19 over 2; back 19 over 17 | READ_DIFFERS gaps 21 over 2; pin takes 1 of 1; a2 012e9f79-084 RUNNING, sound from 3.07 s; wave gaps 18 over 2; gaps 18 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LBA (plan 012e9f79), SWP-P133-A2-LBA (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): LBA (2cb24606-002): RUNNING, sound from 3.08 s; level -5.18 dB (differs); first sound +1.23 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 18 over 2; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. LBA on the pin, takes e28c5588-133, e28c5588-134: steps back and jumps together 24, 15; of them where the control repeats itself 2, 0, where chance alone would give 2, 1; of one 40 ms piece 0, 0, the rest larger; the net shift at the window's end -0.36, -0.39 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.

### CAND-69 A7 triage, MASSDEST (Mass Destruction (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 9 share this outcome, scope ISOLATED.
Affected: DOS_ACT/MASSDEST (Mass Destruction (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: MASSDEST (plan 012e9f79): C0 012e9f79-085 RUNNING, sound from 6.16 s; a2 012e9f79-087 RUNNING, sound from 14.51 s; wave cover 0.80; gaps 7 over 2; cover 0.80; gaps 7 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-MASSDEST (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): MASSDEST (98afa4fe-041) gives the same answer as at 32 frames, AUDIO; cover 0.80; gaps 7 over 2; at 128: speed 1.13; gaps 7 over 2; back 20 over 15.

### CAND-70 A7 triage, XMENCHI (X-Men - Children of the Atom (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 9 share this outcome, scope ISOLATED.
Family (item 5): FAM-8 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/XMENCHI (X-Men - Children of the Atom (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: XMENCHI (plan 012e9f79): C0 012e9f79-103 RUNNING, sound from 3.37 s; a2 012e9f79-105 RUNNING, sound from 5.74 s; wave gaps 4 over 2; gaps 4 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-XMENCHI (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): XMENCHI (2cb24606-003): RUNNING, sound from 5.74 s; level -5.56 dB (agrees); first sound +2.37 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 4 over 2; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_AUDIO by wave.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: no drop-outs heard in XMENCHI in about 80 seconds, its loading included. No run without uCDD with its disc.

### CAND-71 A7 triage, BUSTMOV2 (Bust-A-Move 2 (1996)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 10 share this outcome, scope ISOLATED.
Affected: DOS_THNK/BUSTMOV2 (Bust-A-Move 2 (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BUSTMOV2 (plan 012e9f79): C0 012e9f79-106 RUNNING, sound from 14.07 s; pin 012e9f79-107 RUNNING, sound from 17.34 s; wave cover 0.72; cover 0.72; pin takes 1 of 1; a2 012e9f79-108 RUNNING, sound from 17.33 s; wave cover 0.64; cover 0.64; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BUSTMOV2 (plan 012e9f79), SWP-P133-A2-BUSTMOV2 (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): BUSTMOV2 (98afa4fe-057) gives the same answer as at 32 frames, AUDIO; cover 0.73; gaps 10 over 2; at 128: cover 0.79; gaps 7 over 2.

### CAND-72 A7 triage, STARCOMM (Star Command - Revolution (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 10 share this outcome, scope ISOLATED.
Family (item 5): FAM-5 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/STARCOMM (Star Command - Revolution (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STARCOMM (plan 012e9f79): C0 012e9f79-127 RUNNING, sound from 3.90 s; pin 012e9f79-128 RUNNING, sound from 5.70 s, level -5.99 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 8 over 2 | READ_DIFFERS gaps 9 over 2 | READ_DIFFERS gaps 8 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 8 over 2 | READ_DIFFERS gaps 9 over 2 | READ_DIFFERS gaps 8 over 2; pin takes 1 of 1; a2 012e9f79-129 RUNNING, sound from 5.66 s; wave gaps 8 over 2; gaps 8 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-STARCOMM (plan 012e9f79), SWP-P133-A2-STARCOMM (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: STARCOMM's film and menu play without a drop (the bench: 8 or 9 gaps in the minute where the control has 2). No fair run without uCDD.

### CAND-73 A7 triage, WARCRAFD (Warcraft II - Tides of Darkness (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-33 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/WARCRAFD (Warcraft II - Tides of Darkness (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: WARCRAFD (plan 012e9f79): C0 012e9f79-136 RUNNING, sound from 4.89 s; pin 012e9f79-137 RUNNING, sound from 6.27 s; wave speed 1.10; speed 1.10; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-WARCRAFD (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-74 A7 triage, WARCRAFT (WarCraft - Orcs and Humans (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 9 share this outcome, scope ISOLATED.
Affected: DOS_THNK/WARCRAFT (WarCraft - Orcs and Humans (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: WARCRAFT (plan db8eed0f): C0 db8eed0f-031 RUNNING, sound from 3.58 s; a2 db8eed0f-033 RUNNING, sound from 4.81 s; wave match 0.13; match 0.13; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-WARCRAFT (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): WARCRAFT (98afa4fe-044) gives the same answer as at 32 frames, AUDIO; match 0.14; back 19 over 15; at 128: match 0.13; speed 0.80; back 24 over 15.

### CAND-75 A7 triage, AMOK (Amok (1996)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_CDROM by state, 4 of 4.
Cell: miles x DOS/4GW, 75 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/AMOK (Amok (1996)).
Controls: C0 as below, each game's own A6 take; C1 fail.
Observed: AMOK (plan 012e9f79): C0 012e9f79-061 RUNNING, sound from 35.94 s; pin 012e9f79-062 HANG, silent; its last screen "CD command error! / ESCAPE to exit !"; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): AMOK: LACKS-FIX: dcf071c4-001 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-AMOK (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-76 A7 triage, RENBFJS (Renegade - Battle for Jacob's Star (1995)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-12 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/RENBFJS (Renegade - Battle for Jacob's Star (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: RENBFJS (plan 012e9f79): C0 012e9f79-091 RUNNING, silent; pin 012e9f79-092 HANG, silent; its last screen "Mel Protected Mode Version 2.2.7, 10/14/94 / Error Message:"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 012e9f79-093 HANG, silent; its last screen "Mel Protected Mode Version 2.2.7, 10/14/94 / Error Message: ?"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-RENBFJS (plan 012e9f79), SWP-P133-A2-RENBFJS (plan 012e9f79); two more takes each in plan 531c872d (the charter's 11.3): RENBFJS.
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-77 A7 triage, BSWORD1 (Circle of Blood (1996)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-12 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/BSWORD1 (Circle of Blood (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BSWORD1 (plan c87998b0): C0 c87998b0-073 RUNNING, silent; pin c87998b0-074 HANG, silent; its last screen "?????? ????????? ? ?????"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 c87998b0-075 HANG, silent; its last screen "?????? ????????? ? ?????"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BSWORD1 (plan c87998b0), SWP-P133-A2-BSWORD1 (plan c87998b0); two more takes each in plan 531c872d (the charter's 11.3): BSWORD1.
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-78 A7 triage, MEGAMANX (Mega Man X (1995)): its first sound comes later than the bare card's, over its limit (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOSTLOAD by time, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-7 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/MEGAMANX (Mega Man X (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: MEGAMANX (plan c87998b0): C0 c87998b0-037 RUNNING, sound from 11.73 s; pin c87998b0-038 RUNNING, sound from 77.66 s, level +0.13 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-MEGAMANX (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-79 A7 triage, CAPTLSM (Capitalism (1995)): its first sound comes later than the bare card's, over its limit (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2, and the pin on one take of two)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOSTLOAD by time, a2 4 of 4; the pin FLAKY_, 1 of 2.
Cell: digpak x DOS/4GW, 8 games, 1 share this outcome, scope SINGLETON; miles x DOS/4GW, 75 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-17 on 0.9.5-a2 and FAM-46 on the pin (by rule; the bench's reports/families.md).
Affected: DOS_THNK/CAPTLSM (Capitalism (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: CAPTLSM (plan db8eed0f): C0 db8eed0f-172 RUNNING, sound from 4.03 s; a2 db8eed0f-174 RUNNING, sound from 22.95 s, level -0.29 dB; 8439670a: reproduced (3 takes: differs, agrees, differs; 1 first in 824f772f); a2 takes 3 of 4.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-CAPTLSM (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 0.9.5-a2: 18.92, 16.49, 13.91 and 15.05 s, the limit 10.00 s, 4 of 4 (3 of 4 before). The pin, a pass before: 17.57 and 10.23 s, the limit 10.79 s, 1 of 2: FLAKY_CANDIDATE_UCDD_HOSTLOAD. 0.9.5-a3: late beside its level, 1 of 1.

### CAND-80 A7 triage, DEDERBY (Destruction Derby (1996)): its sound is -6.24 to -6.01 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 32 share this outcome, scope ISOLATED.
Family (item 5): FAM-13 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DEDERBY (Destruction Derby (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DEDERBY (plan 0605fc71): C0 0605fc71-013 RUNNING, sound from 3.15 s; pin 0605fc71-014 RUNNING, sound from 4.86 s, level -6.01 dB; pin takes 1 of 1; a2 0605fc71-015 RUNNING, sound from 4.73 s, level -6.24 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DEDERBY (plan 0605fc71), SWP-P133-A2-DEDERBY (plan 0605fc71).
Hypothesis: none. Evidence: emulator (plans 0605fc71), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-81 A7 triage, EXTREMEA (Extreme Assault (1997)): its sound is +0.08 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 17 share this outcome, scope ISOLATED; miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-35 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/EXTREMEA (Extreme Assault (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: EXTREMEA (plan fce952ae): C0 fce952ae-124 RUNNING, sound from 11.05 s; pin fce952ae-125 RUNNING, sound from 21.94 s, level +0.08 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-EXTREMEA (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): EXTREMEA (2cb24606-008): RUNNING, sound from 15.77 s; level -0.47 dB (differs); first sound +4.72 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS back 73 over 31; jumps 99 over 44; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.

### CAND-82 A7 triage, FADETOBL (Fade to Black (1995)): its sound is -12.73 to -12.32 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 32 share this outcome, scope ISOLATED.
Affected: DOS_ACT/FADETOBL (Fade to Black (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: FADETOBL (plan c87998b0): C0 c87998b0-034 RUNNING, sound from 8.72 s; pin c87998b0-035 RUNNING, sound from 31.38 s, level -12.32 dB; pin takes 1 of 1; a2 c87998b0-036 RUNNING, sound from 41.27 s, level -12.73 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FADETOBL (plan c87998b0), SWP-P133-A2-FADETOBL (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on the pin it starts late as well: 22.66, 31.1 and 22.8 s after the control, the limit 10.79 s (DOS/4GW), 3 of 3; on 0.9.5-a2 it was late already. Its bin is by level as before.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): FADETOBL (98afa4fe-060) gives the same answer as at 32 frames, LEVEL; -11.65 dB; at 128: -14.59 dB.

### CAND-83 A7 triage, GTA (Grand Theft Auto (1997)): its sound is -2.96 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 4 of 4.
Cell: miles x DOS/4GW, 75 games, 7 share this outcome, scope ISOLATED; others x DOS/4GW, 10 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/GTA (Grand Theft Auto (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: GTA (plan 0605fc71): C0 0605fc71-019 RUNNING, sound from 3.50 s; a2 0605fc71-021 RUNNING, sound from 6.31 s, level -2.96 dB; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): GTA: UPSTREAM-REGRESSION: 1d1a7ae0-011 the base differs by nothing read (state agrees, sound agrees, level agrees; gap -5.84 dB against the a2's -2.96)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-GTA (plan 0605fc71).
Hypothesis: none. Evidence: emulator (plans 0605fc71), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-84 A7 triage, MEGAMANX (Mega Man X (1995)): its sound is -1.31 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/MEGAMANX (Mega Man X (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: MEGAMANX (plan c87998b0): C0 c87998b0-037 RUNNING, sound from 11.73 s; a2 c87998b0-039 RUNNING, sound from 13.12 s, level -1.31 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): MEGAMANX: UPSTREAM-REGRESSION: 1d1a7ae0-012 the base differs by nothing read (state agrees, sound agrees, level agrees; gap 0.17 dB against the a2's -1.31)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-MEGAMANX (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-85 A7 triage, MKTRIL (Mortal Kombat Trilogy (1997)): its sound is -4.63 to -4.54 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 17 share this outcome, scope ISOLATED; miles x DOS/4GW, 75 games, 32 share this outcome, scope ISOLATED.
Family (item 5): FAM-13 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/MKTRIL (Mortal Kombat Trilogy (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: MKTRIL (plan 0605fc71): C0 0605fc71-007 RUNNING, sound from 2.48 s; pin 0605fc71-008 RUNNING, sound from 4.14 s, level -4.54 dB; pin takes 1 of 1; a2 0605fc71-009 RUNNING, sound from 4.04 s, level -4.63 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-MKTRIL (plan 0605fc71), SWP-P133-A2-MKTRIL (plan 0605fc71).
Hypothesis: none. Evidence: emulator (plans 0605fc71), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-86 A7 triage, PRIMALRA (Primal Rage (1995)): its sound is -3.43 to -0.66 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 32 share this outcome, scope ISOLATED.
Family (item 5): FAM-29 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/PRIMALRA (Primal Rage (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: PRIMALRA (plan c87998b0): C0 c87998b0-046 RUNNING, sound from 17.26 s; pin c87998b0-047 RUNNING, sound from 33.18 s, level -3.43 dB; pin takes 1 of 1; a2 c87998b0-048 RUNNING, sound from 19.03 s, level -0.66 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PRIMALRA (plan c87998b0), SWP-P133-A2-PRIMALRA (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on the pin it starts late as well: 15.92 s after the control on the sweep's take, the limit 10.79 s (DOS/4GW), and over it on both further takes. Its bin is by level as before.

### CAND-87 A7 triage, SYSTEMSH (System Shock (1994)): its sound is -5.93 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/SYSTEMSH (System Shock (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: SYSTEMSH (plan c87998b0): C0 c87998b0-052 RUNNING, sound from 14.07 s; pin c87998b0-053 RUNNING, sound from 16.89 s, level -5.93 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SYSTEMSH (plan c87998b0); two more takes each in plan 531c872d (the charter's 11.3): SYSTEMSH.
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SYSTEMSH (98afa4fe-053) gives the same answer as at 32 frames, pass.

### CAND-88 A7 triage, XMENCHI (X-Men - Children of the Atom (1997)): its sound is -5.30 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/XMENCHI (X-Men - Children of the Atom (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: XMENCHI (plan 012e9f79): C0 012e9f79-103 RUNNING, sound from 3.37 s; pin 012e9f79-104 RUNNING, sound from 5.76 s, level -5.30 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-XMENCHI (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): XMENCHI (2cb24606-003): RUNNING, sound from 5.74 s; level -5.56 dB (agrees); first sound +2.37 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 4 over 2; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_AUDIO by wave.

### CAND-89 A7 triage, ALIENLEG (Alien Legacy (1994)): its sound is -2.30 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ALIENLEG (Alien Legacy (1994)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: ALIENLEG (plan c87998b0): C0 c87998b0-064 RUNNING, sound from 11.75 s; pin c87998b0-065 RUNNING, sound from 12.71 s, level -2.30 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): ALIENLEG: LACKS-FIX: dcf071c4-023 the base differs first by level (state agrees, sound agrees, level differs; gap -2.32 dB against the pin's -2.30)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ALIENLEG (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-90 A7 triage, BUBBBRI (Bubble Bobble also featuring Rainbow Islands (1996)): its sound is -5.76 to -1.13 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 32 share this outcome, scope ISOLATED.
Family (item 5): FAM-1, FAM-17 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/BUBBBRI (Bubble Bobble also featuring Rainbow Islands (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BUBBBRI (plan c87998b0): C0 c87998b0-076 RUNNING, sound from 60.03 s; pin c87998b0-077 RUNNING, sound from 67.22 s, level -5.76 dB; pin takes 1 of 1; a2 c87998b0-078 RUNNING, sound from 72.58 s, level -1.13 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BUBBBRI (plan c87998b0), SWP-P133-A2-BUBBBRI (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on 0.9.5-a2 it is a late start: 12.49, 11.88 and 12.52 s after the control, the limit 10.00 s (DOS/4GW), 3 of 3; FAM-17. The level reading that filed its a2 here was not repeated (1 of 3 takes) and stands beside it as that. 0.9.5-a3: 12.47 s on one take. The pin keeps its level, 3 of 3, FAM-1.

### CAND-91 A7 triage, CAESAR2 (Caesar 2 (1995)): its sound is -5.11 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/CAESAR2 (Caesar 2 (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: CAESAR2 (plan c87998b0): C0 c87998b0-079 RUNNING, sound from 17.79 s; pin c87998b0-080 RUNNING, sound from 19.04 s, level -5.11 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Label (item 6): CAESAR2: UNKNOWN: no base take of its own; its family's base readings: FAM-1 (reports/families.md)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-CAESAR2 (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-92 A7 triage, DW1 (Discworld (1995)): its sound is -5.14 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/DW1 (Discworld (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DW1 (plan c87998b0): C0 c87998b0-085 RUNNING, sound from 5.82 s; pin c87998b0-086 RUNNING, sound from 7.82 s, level -5.14 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Label (item 6): DW1: UNKNOWN: no base take of its own; its family's base readings: FAM-1 (reports/families.md)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DW1 (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-93 A7 triage, JAGGALL (Jagged Alliance (1995)): its sound is -1.94 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/JAGGALL (Jagged Alliance (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: JAGGALL (plan c87998b0): C0 c87998b0-097 HANG, sound from 6.88 s; pin c87998b0-098 HANG, sound from 8.53 s, level -1.94 dB; its last screen "████████████████████████████████████████ / ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀"; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-JAGGALL (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-94 A7 triage, SIMCITY2 (SimCity 2000 - CD Collection (1995)): its sound is -1.47 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: miles x DOS/4GW, 75 games, 30 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/SIMCITY2 (SimCity 2000 - CD Collection (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: SIMCITY2 (plan c87998b0): C0 c87998b0-124 RUNNING, sound from 3.90 s; pin c87998b0-125 RUNNING, sound from 4.84 s, level -1.47 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): SIMCITY2: UNKNOWN: dcf071c4-036 the base differs first by level (state agrees, sound agrees, level differs; gap -6.21 dB against the pin's -1.47)
Read again 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): on 0.9.5-a2 SIMCITY2 passed on state, sound, level and time until its recordings were compared; against the game's own second control, which repeats itself, and with two further takes it is CANDIDATE_UCDD_SFX by wave (FAM-41): reproduced, 2 of 3 (the sweep's pair first, then ef6e74bc-055, ef6e74bc-056): READ_DIFFERS cover 0.58; gaps 17 over 12 | READ_SAME | READ_DIFFERS gaps 14 over 12; pieces of sound compared: 1081, 1672, 1325. The row holds both builds from today.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SIMCITY2 (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-95 A7 triage, SYSTEMSH (System Shock (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_SFX by wave, 1 of 3.
Cell: miles x DOS/4GW, 75 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/SYSTEMSH (System Shock (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: SYSTEMSH (plan c87998b0): C0 c87998b0-052 RUNNING, sound from 14.07 s; a2 c87998b0-054 RUNNING, sound from 4.28 s; wave not reproduced, 1 of 3 (the sweep's pair first, then 531c872d-099, 531c872d-100): READ_DIFFERS match 0.00 | READ_SAME | READ_SAME; not reproduced, 1 of 3 (the sweep's pair first, then 531c872d-099, 531c872d-100): READ_DIFFERS match 0.00 | READ_SAME | READ_SAME; a2 takes 1 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SYSTEMSH (plan c87998b0); two more takes each in plan 531c872d (the charter's 11.3): SYSTEMSH.
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-96 A7 triage, BCRACERS (BC Racers (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; passes on every build read, 24 Dec 2026; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED.
Family (item 5): none now; FAM-26 to 24 Dec 2026.
Affected: DOS_ACT/BCRACERS (BC Racers (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BCRACERS (plan db8eed0f): C0 db8eed0f-010 RUNNING, sound from 58.99 s; pin db8eed0f-011 RUNNING, sound from 64.94 s, level -6.03 dB; wave the calibration, 3 of 3: READ_DIFFERS cover 0.80 | READ_DIFFERS cover 0.80 | READ_DIFFERS cover 0.80; the calibration, 3 of 3: READ_DIFFERS cover 0.80 | READ_DIFFERS cover 0.80 | READ_DIFFERS cover 0.80; pin takes 1 of 1; a2 db8eed0f-012 RUNNING, sound from 67.59 s; wave cover 0.70; cover 0.70; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BCRACERS (plan db8eed0f), SWP-P133-A2-BCRACERS (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): PASS on every build. Its cover reads 1.00 on each of its takes (0.69 to 0.80 on the old count, which counted the late start as missing sound); it starts 5.8 to 6.1 s late on the pin (limit 10.55) and 8.5 to 9.0 s on 0.9.5-a2 and 0.9.5-a3 (limit 9.91).

### CAND-97 A7 triage, SCREAMR2 (Screamer 2 (1996)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED; others x DOS/4GW, 10 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-28 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/SCREAMR2 (Screamer 2 (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: SCREAMR2 (plan fce952ae): C0 fce952ae-136 RUNNING, silent; pin fce952ae-137 RUNNING, sound from 35.07 s; wave cover 0.73; cover 0.73; pin takes 1 of 1; a2 fce952ae-138 RUNNING, sound from 30.98 s; wave cover 0.78; speed 1.02; cover 0.78; speed 1.02; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SCREAMR2 (plan fce952ae), SWP-P133-A2-SCREAMR2 (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): a late start, by time, on both builds, 3 of 3 takes on each. Its cover reads 1.00 on every take (0.73 to 0.79 before); its first loud sound is 19.33 to 20.40 s after the bare card's on the pin (limit 10.55) and 15.77 to 16.31 s on 0.9.5-a2 (limit 9.91). On 0.9.5-a3 it is 15.90 s late and the row stays by speed, 0.88. Read with it: the opening is the control's piece with other voices (0.43 to 0.49 where two takes of the bare card read 0.87), and later parts cannot be compared, because two takes of the bare card do not follow each other there.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2; a speed of exactly 1.02 or 0.98 is within the limit of 0.02): its three takes on each build fail on cover alone but one (a2, d8ea93b5-035, speed 1.26); its family FAM-26 (FAM-31 before). The verdicts do not move.

### CAND-98 A7 triage, SCRMRAL (Screamer Rally (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED; others x DOS/4GW, 10 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-26 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/SCRMRAL (Screamer Rally (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: SCRMRAL (plan fce952ae): C0 fce952ae-139 RUNNING, silent; pin fce952ae-140 RUNNING, sound from 50.49 s; wave cover 0.59; speed 0.98; cover 0.59; speed 0.98; pin takes 1 of 1; a2 fce952ae-141 RUNNING, sound from 48.77 s; wave cover 0.62; cover 0.62; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SCRMRAL (plan fce952ae), SWP-P133-A2-SCRMRAL (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): the pin's row does not move. On the new count its three takes read 1.00 and would pass, 27.4 to 27.9 s late, but the pictures do not bear it out: its first 8 s are the control's piece (0.42 to 0.43), every later 8 s is not (0.19 or less), and two takes of the bare card do follow each other there (0.71 to 0.84). It stays CANDIDATE_UCDD_AUDIO by wave on the old count, 3 of 3. On 0.9.5-a2 the openings are not shown the same, the old count stands and nothing moves.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2; a speed of exactly 1.02 or 0.98 is within the limit of 0.02): its takes fail on cover alone but one (the pin, d8ea93b5-037, speed 0.97); its family FAM-26 (FAM-15 before). The verdicts do not move.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): SCRMRAL (2cb24606-006): RUNNING, sound from 48.84 s; wave READ_DIFFERS cover 0.62; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_AUDIO by wave.

### CAND-99 A7 triage, TRACKATT (Track Attack (1996)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by sound, 3 of 3.
Cell: hmi-sos x DOS/4GW, 50 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-30 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/TRACKATT (Track Attack (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TRACKATT (plan 012e9f79): C0 012e9f79-001 RUNNING, sound from 3.10 s; pin 012e9f79-002 HANG, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TRACKATT (plan 012e9f79); two more takes each in plan 531c872d (the charter's 11.3): TRACKATT.
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-100 A7 triage, XCAREXPE (XCar Experimental Racing (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-15 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/XCAREXPE (XCar Experimental Racing (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: XCAREXPE (plan 012e9f79): C0 012e9f79-010 RUNNING, sound from 13.98 s; pin 012e9f79-011 RUNNING, sound from 18.33 s; wave cover 0.84; cover 0.84; pin takes 1 of 1; a2 012e9f79-012 RUNNING, sound from 17.86 s; wave cover 0.64; cover 0.64; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-XCAREXPE (plan 012e9f79), SWP-P133-A2-XCAREXPE (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): on the pin its cover reads 0.91 from the first loud sound (0.84 before, inside the reader's own edge, not read): PASS where it was RUNS_WITH_SOUND. On 0.9.5-a2 nothing moves.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): XCAREXPE (2cb24606-007): RUNNING, sound from 17.87 s; level -2.09 dB (differs); first sound +3.89 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS cover 0.56; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: XCAREXPE's menu sounds about 9 s after its opening film; the bench is silent there for 40 s with uCDD and for 20 without.

### CAND-101 A7 triage, RARKANI3 (Realms of Arkania 3 - Shadows over Riva (1996)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-17 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/RARKANI3 (Realms of Arkania 3 - Shadows over Riva (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: RARKANI3 (plan 012e9f79): C0 012e9f79-016 RUNNING, sound from 69.90 s; pin 012e9f79-017 RUNNING, sound from 78.82 s, level -6.01 dB; wave the calibration, 3 of 3: READ_DIFFERS cover 0.59 | READ_DIFFERS cover 0.54 | READ_DIFFERS cover 0.60; the calibration, 3 of 3: READ_DIFFERS cover 0.59 | READ_DIFFERS cover 0.54 | READ_DIFFERS cover 0.60; pin takes 1 of 1; a2 012e9f79-018 RUNNING, sound from 81.97 s; wave cover 0.38; cover 0.38; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-RARKANI3 (plan 012e9f79), SWP-P133-A2-RARKANI3 (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): on the pin PASS: cover 1.00 on its takes (0.54 to 0.60 before; on 0.9.5-a2 0.38 and 0.39), the start 7.9 to 9.0 s late (limit 10.55). On 0.9.5-a2 a late start, by time: cover 1.00, and 4 of its 6 takes over the limit of 9.91 s (12.06, 12.02, 11.97 and 10.00; the other two 8.23 and 9.78), so CANDIDATE_UCDD_HOSTLOAD, grade 1. On 0.9.5-a3 by level, late as well (12.00 s).

### CAND-102 A7 triage, MAX (MAX - Mechanized Assault and Exploration (1996)): exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 4 of 4.
Cell: hmi-sos x DOS/4GW, 50 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/MAX (MAX - Mechanized Assault and Exploration (1996)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: MAX (plan cd5dead2): C0 cd5dead2-106 RUNNING, sound from 7.23 s; pin cd5dead2-107 EXITED, silent; its last screen "Not enough Extended Memory available to run M.A.X. / Amount Needed: 6000000, Amount found: -4096"; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): MAX: LACKS-FIX: dcf071c4-012 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-MAX (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-103 A7 triage, TOONSTRK (Toonstruck (1996)): its sound is -5.44 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: hmi-sos x DOS/4GW, 50 games, 17 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/TOONSTRK (Toonstruck (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TOONSTRK (plan cd5dead2): C0 cd5dead2-124 RUNNING, sound from 2.30 s; pin cd5dead2-125 RUNNING, sound from 3.35 s, level -5.44 dB; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Label (item 6): TOONSTRK: UNKNOWN: no base take of its own; its family's base readings: FAM-1 (reports/families.md)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TOONSTRK (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-104 A7 triage, DESCENT (Descent (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: hmi-sos x DOS/4GW, 50 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DESCENT (Descent (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DESCENT (plan c8b067d9): C0 c8b067d9-007 RUNNING, sound from 6.34 s; pin c8b067d9-008 RUNNING, sound from 6.56 s, level -0.02 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-093, 531c872d-094): READ_DIFFERS back 48 over 30; jumps 61 over 40 | READ_DIFFERS back 62 over 30; jum; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-093, 531c872d-094): READ_DIFFERS back 48 over 30; jumps 61 over 40 | READ_DIFFERS back 62 over 30; jumps 72 over 40 | READ_DIFFERS back 52 over 30; jumps 65 over ; pin takes 3 of 3; a2 c8b067d9-009 RUNNING, sound from 6.39 s, level -0.20 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-091, 531c872d-092): READ_DIFFERS speed 1.03; back 120 over 30; jumps 143 over 40 | READ_DIFFERS speed ; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-091, 531c872d-092): READ_DIFFERS speed 1.03; back 120 over 30; jumps 143 over 40 | READ_DIFFERS speed 1.02; back 107 over 30; jumps 133 over 40 | READ_DIFFERS spe; a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DESCENT (plan c8b067d9), SWP-P133-A2-DESCENT (plan c8b067d9); two more takes each in plan 531c872d (the charter's 11.3): DESCENT.
Hypothesis: none. Evidence: emulator (plans c8b067d9), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. DESCENT on the pin, takes 531c872d-093, 531c872d-094, c8b067d9-008: steps back and jumps together 134, 117, 114; of them where the control repeats itself 9, 16, 14, where chance alone would give 2, 2, 1; of one 40 ms piece 2, 1, 1, the rest larger; the net shift at the window's end -0.38, -0.30, -0.28 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): DESCENT on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: DESCENT on the pin, six takes: 0 and 0, 0 and 0, 0 and 0, 1 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 10, 8, 8, 11, 7, 7; planted in one of these takes, the count finds 10 of ten cuts of 60 ms (over the allowance), 10 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-105 A7 triage, STELLAR7 (Stellar 7 (1990)): its sound is +0.87 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 4 of 4.
Cell: UNKNOWN x REALMODE, 43 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-21 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/STELLAR7 (Stellar 7 (1990)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STELLAR7 (plan 0605fc71): C0 0605fc71-001 RUNNING, sound from 1.72 s; a2 0605fc71-003 RUNNING, sound from 2.30 s, level +0.87 dB; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): STELLAR7: UPSTREAM-REGRESSION: 1d1a7ae0-015 the base differs by nothing read (state agrees, sound agrees, level agrees; gap 0.04 dB against the a2's 0.87)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-STELLAR7 (plan 0605fc71).
Hypothesis: none. Evidence: emulator (plans 0605fc71), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-106 A7 triage, TINCM2 (Incredible Machine 2, The (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: sierra-sci x REALMODE, 36 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-27 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/TINCM2 (Incredible Machine 2, The (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TINCM2 (plan db8eed0f): C0 db8eed0f-046 RUNNING, sound from 17.11 s; pin db8eed0f-047 RUNNING, sound from 21.38 s, level -6.44 dB; wave the calibration, 3 of 3: READ_DIFFERS back 72 over 43; jumps 77 over 54 | READ_DIFFERS back 67 over 43; jumps 76 over 54 | READ_DIFFERS back 88 over 43; jumps 1; the calibration, 3 of 3: READ_DIFFERS back 72 over 43; jumps 77 over 54 | READ_DIFFERS back 67 over 43; jumps 76 over 54 | READ_DIFFERS back 88 over 43; jumps 101 over 54; pin takes 1 of 1; a2 db8eed0f-048 RUNNING, sound from 18.13 s; wave back 57 over 43; jumps 70 over 54; back 57 over 43; jumps 70 over 54; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TINCM2 (plan db8eed0f), SWP-P133-A2-TINCM2 (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. TINCM2 on the pin, takes e28c5588-127, e28c5588-128: steps back and jumps together 173, 174; of them where the control repeats itself 4, 4, where chance alone would give 2, 2; of one 40 ms piece 6, 6, the rest larger; the net shift at the window's end -0.00, -0.00 s. No second control is stored. TINCM2 on 0.9.5-a2, takes d8ea93b5-079, d8ea93b5-080, db8eed0f-048: steps back and jumps together 152, 138, 127; of them where the control repeats itself 5, 3, 2, where chance alone would give 2, 2, 2; of one 40 ms piece 2, 5, 5, the rest larger; the net shift at the window's end -0.17, -0.18, -0.18 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): TINCM2 on the pin and TINCM2 on 0.9.5-a2 rest on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: TINCM2 on the pin, five takes: 0 and 4, 0 and 4, 0 and 1, 0 and 2, 0 and 2 steps back and on, over the allowance in two of them (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 11, 11, 13, 14, 12; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). TINCM2 on 0.9.5-a2, three takes: 6 and 7, 6 and 6, 6 and 7 steps back and on, over the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 14, 14, 12; planted in one of these takes, the count finds 3 of ten cuts of 60 ms (over the allowance), 1 of ten cuts of 120 ms (over the allowance) and 5 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step. The counted steps of TINCM2 go to places 0.4 to 0.7 s off on 0.9.5-a2 (one of 0.95 s in each take) and 0.26 to 0.36 s off on the pin, and come home again, nearly all at the same moments in every take of a build.

### CAND-107 A7 triage, FREDDY (Freddy Pharkas Frontier Pharmacist (1993)): its sound is -3.92 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: sierra-sci x REALMODE, 36 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/FREDDY (Freddy Pharkas Frontier Pharmacist (1993)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: FREDDY (plan eecd58bf): C0 eecd58bf-040 RUNNING, sound from 1.93 s; pin eecd58bf-041 RUNNING, sound from 2.19 s, level -3.92 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): FREDDY: LACKS-FIX: dcf071c4-026 the base differs first by level (state agrees, sound agrees, level differs; gap -3.94 dB against the pin's -3.92)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FREDDY (plan eecd58bf).
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-108 A7 triage, SQ4 (Space Quest IV - Roger Wilco and the Time Rippers (CD) (1991)): its sound is -1.53 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: sierra-sci x REALMODE, 36 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/SQ4 (Space Quest IV - Roger Wilco and the Time Rippers (CD) (1991)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: SQ4 (plan eecd58bf): C0 eecd58bf-049 RUNNING, sound from 4.52 s; pin eecd58bf-050 RUNNING, sound from 4.75 s, level -1.53 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): SQ4: LACKS-FIX: dcf071c4-037 the base differs first by level (state agrees, sound agrees, level differs; gap -1.55 dB against the pin's -1.53)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SQ4 (plan eecd58bf).
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-109 A7 triage, METLTECB (Metaltech Battledrome (1994)): exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: hmi-sos x REALMODE, 14 games, 3 share this outcome, scope ISOLATED; sierra-sci x REALMODE, 36 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-19 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue's extender for METLTECB is X-32 by its author's line in the program file ("DOS extender Copyright 1991 ... by Doug Huffman"; the same line stands in X32MEM.EXE, whose own message is "available X32 memory"), REALMODE before: its bin is CANDIDATE_UCDD_HOST on both builds and a3, its cells hmi-sos x X-32 (2 games, 1 shares this outcome, scope SINGLETON) and sierra-sci x X-32 (1 game, scope SINGLETON), its family FAM-37 (FAM-19 before).
Affected: DOS_ACT/METLTECB (Metaltech Battledrome (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: METLTECB (plan cd5dead2): C0 cd5dead2-127 RUNNING, sound from 5.30 s; pin cd5dead2-128 EXITED, silent; its last screen "Assert::err: Line 472 in 'code\memory.cpp': Memory::expand: Hole found in memory / expansion"; crash noted: the build EXITED where C0 RUNNING (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 cd5dead2-129 EXITED, silent; its last screen "Assert::err: Line 472 in 'code\memory.cpp': Memory::expand: Hole found in memory / expansion"; crash noted: the build EXITED where C0 RUNNING (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-METLTECB (plan cd5dead2), SWP-P133-A2-METLTECB (plan cd5dead2); two more takes each in plan 531c872d (the charter's 11.3): METLTECB.
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-110 A7 triage, LONGBOW (Conquests of the Longbow - The Legend of Robin Hood (1991)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: sierra-sci x REALMODE, 36 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-10 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/LONGBOW (Conquests of the Longbow - The Legend of Robin Hood (1991)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: LONGBOW (plan 5f654686): C0 5f654686-028 HANG, sound from 2.58 s; pin 5f654686-029 HANG, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): LONGBOW: LACKS-FIX: dcf071c4-030 the base differs first by sound (state agrees, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LONGBOW (plan 5f654686).
Hypothesis: none. Evidence: emulator (plans 5f654686), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-111 A7 triage, QG3E (Quest for Glory III - Wages of War (1992)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: sierra-sci x REALMODE, 36 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-14 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/QG3E (Quest for Glory III - Wages of War (1992)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: QG3E (plan 5f654686): C0 5f654686-064 RUNNING, sound from 1.58 s; pin 5f654686-065 HANG, silent; crash noted: the build HANG where C0 RUNNING (extender REALMODE); 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): its first take at 32 fails on steps alone (23 back and 29 on, over 16 and 26); at 128 (98afa4fe-019) it passes. By the count with long pieces the take at 32 has 0 and 0.
Expected: as on C0 (rule 1).
Label (item 6): QG3E: LACKS-FIX: dcf071c4-034 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-QG3E (plan 5f654686).
Hypothesis: none. Evidence: emulator (plans 5f654686), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-112 A7 triage, INCA2 (Inca II - Nations of Immortality (1994)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by sound, 3 of 3.
Cell: own-code x UNKNOWN, 35 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/INCA2 (Inca II - Nations of Immortality (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: INCA2 (plan c7cfcb37): C0 c7cfcb37-127 RUNNING, sound from 16.97 s; pin c7cfcb37-128 RUNNING, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 c7cfcb37-129 RUNNING, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for INCA2 is the Phar Lap extender, read from its own files (UNKNOWN before); its cell is own-code x Phar Lap (3 games, 1 shares this outcome, scope SINGLETON). Its bin and its family do not move.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-INCA2 (plan c7cfcb37), SWP-P133-A2-INCA2 (plan c7cfcb37); two more takes each in plan 531c872d (the charter's 11.3): INCA2.
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): INCA2 (98afa4fe-056) gives the same answer as at 32 frames, AUDIO; both: runs silent; control: runs with sound.

### CAND-113 A7 triage, BLAKESTA (Blake Stone - Aliens of Gold (1993)): its sound is -3.26 to +0.85 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x UNKNOWN, 35 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-2, FAM-21 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): JAZZJACK left the cell own-code x UNKNOWN with its extender read (CAND-114); on 0.9.5-a2 BLAKESTA is now alone in it with this outcome (1 of 31, scope SINGLETON; ISOLATED before).
Affected: DOS_ACT/BLAKESTA (Blake Stone - Aliens of Gold (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BLAKESTA (plan eecd58bf): C0 eecd58bf-001 RUNNING, sound from 22.75 s; pin eecd58bf-002 RUNNING, sound from 22.99 s, level -3.26 dB; pin takes 1 of 1; a2 eecd58bf-003 RUNNING, sound from 23.04 s, level +0.85 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BLAKESTA (plan eecd58bf), SWP-P133-A2-BLAKESTA (plan eecd58bf).
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-114 A7 triage, JAZZJACK (Jazz Jackrabbit (1994)): its sound is -10.92 to -4.89 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: own-code x UNKNOWN, 35 games, 3 share this outcome, scope ISOLATED.
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue's extender for JAZZJACK is Borland's RTM by its stub's own message ("memory manager does not support DPMI or VCPI"), UNKNOWN before; its cell is own-code x Borland RTM (1 game, scope SINGLETON). Its bin does not move.
Affected: DOS_ACT/JAZZJACK (Jazz Jackrabbit (1994)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: JAZZJACK (plan 0978ab15): C0 0978ab15-103 RUNNING, sound from 1.42 s; pin 0978ab15-104 RUNNING, sound from 2.67 s, level -10.92 dB; pin takes 1 of 1; a2 0978ab15-105 RUNNING, sound from 2.27 s, level -4.89 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-JAZZJACK (plan 0978ab15), SWP-P133-A2-JAZZJACK (plan 0978ab15).
Hypothesis: none. Evidence: emulator (plans 0978ab15), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): JAZZJACK (98afa4fe-047) gives the same answer as at 32 frames, LEVEL; -4.90 dB; at 128: -4.88 dB.

### CAND-115 A7 triage, POPULS2 (Populous II - Trials of the Olympian Gods (1991)): its sound is -3.06 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x UNKNOWN, 35 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/POPULS2 (Populous II - Trials of the Olympian Gods (1991)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: POPULS2 (plan eecd58bf): C0 eecd58bf-010 RUNNING, sound from 4.61 s; pin eecd58bf-011 RUNNING, sound from 4.79 s, level -3.06 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): POPULS2: UNKNOWN: dcf071c4-033 the base differs first by level (state agrees, sound agrees, level differs; gap -5.47 dB against the pin's -3.06)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-POPULS2 (plan eecd58bf).
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-116 A7 triage, DESERT (It Came from the Desert (1990)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: own-code x UNKNOWN, 35 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-10 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DESERT (It Came from the Desert (1990)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: DESERT (plan 0978ab15): C0 0978ab15-097 HANG, sound from 12.36 s; pin 0978ab15-098 HANG, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Second emulator (22 Dec 2026; the owner's rule of that day, item 2 of the decisions on the 03:07Z and 08:08Z reports; bench rows REF-P133-X0-DESERT and REF-P133-X2-DESERT): REPRODUCED. Under the pin the game hangs silent on DOSBox-X (5160a2a3-006) as on 86Box (0978ab15-098, bench environment v2), and its control reads the same on both, a still picture with sound (5160a2a3-005, 0978ab15-097); a game of its class (no extender) that runs under the pin on both emulators: BLUBROJA. The catalogue does not name this game's extender, and the class rests on its files, quoted: no extender was found in the game's files: of its 11 programs 7 read "a plain MZ program, no extender named" and 4 "a loader", none with an extender's signature; no DPMI or VCPI word or call in its 123 files.
Expected: as on C0 (rule 1).
Label (item 6): DESERT: LACKS-FIX: dcf071c4-015 the base differs first by sound (state agrees, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DESERT (plan 0978ab15).
Hypothesis: none. Evidence: emulator (plans 0978ab15), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-117 A7 triage, BALAOPOW (Balance of Power (1985)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: own-code x UNKNOWN, 35 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-14 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/BALAOPOW (Balance of Power (1985)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: BALAOPOW (plan 0978ab15): C0 0978ab15-127 RUNNING, sound from 1.38 s; pin 0978ab15-128 HANG, sound from 1.38 s; crash noted: the build HANG where C0 RUNNING (extender UNKNOWN); 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 5): the pin take 0978ab15-128 ends on "JemmEx: exception 06 occured at CS:EIP=1EEC:00008B56, ERRC=00000000". It and the re-run take 824f772f-117 were recorded HANG, the third, 824f772f-118, CRASH; the mended reader reads the exception as a CRASH in the first two as well, and its reading supersedes the recorded state, the first kept beside it (the bench's watchdog_rejudged_ac.csv). So the title's "sits still" is the first reading; its symptom is CRASH and it is a family of one, no longer FAM-14's. The other builds' lines do not move.
Second emulator (22 Dec 2026; the owner's rule of that day, item 2; bench rows REF-P133-X0-BALAOPOW and REF-P133-X2-BALAOPOW): EMU_DISPUTE. Under the pin the game crashes on 86Box (0978ab15-128, bench environment v2) and runs on DOSBox-X with sound (5160a2a3-010), as its control does there (5160a2a3-009, recorded CRASH on one unreadable screen and read RUNNING by the mended reader); a game of its class (no extender) that runs under the pin on both emulators: BLUBROJA. The catalogue does not name this game's extender, and the class rests on its files (the owner's decision of the same day on the 08:08Z report, item 2, the reading that found fourteen other games' extenders, quoted): no extender was found in the game's files: of its 27 programs 24 read "a NE program, no extender named" (Windows 1.0 and its programs), 2 "a loader", 1 no program, none with an extender's signature; no DPMI or VCPI word or call in its 34 files. The two emulators disagree, so whose fault the crash is stays open.
Expected: as on C0 (rule 1).
Label (item 6): BALAOPOW: LACKS-FIX: dcf071c4-024 the base differs first by state (state differs, sound agrees, level agrees)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BALAOPOW (plan 0978ab15).
Hypothesis: none. Evidence: emulator (plans 0978ab15), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not judged: BALAOPOW prints "Incorrect DOS version" and garbage with and without uCDD, as on the bench, whose bare card then goes on to a file list. The sound the bench hears from 1 s falls in that message: probably its beeps.

### CAND-118 A7 triage, SEALTEAM (Seal Team (1993)): exits to DOS under uCDD where the bare card sits still (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_CDROM by state, 4 of 4.
Cell: digpak x REALMODE, 17 games, 1 share this outcome, scope SINGLETON; miles x REALMODE, 34 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/SEALTEAM (Seal Team (1993)).
Controls: C0 as below, each game's own A6 take; C1 fail.
Observed: SEALTEAM (plan cd5dead2): C0 cd5dead2-001 HANG, silent; a2 cd5dead2-003 EXITED, silent; its last screen "Bad command or file name / ╫└C:\>?"; 824f772f: reproduced (3 takes: differs, differs, differs); a2 takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 4 of the decision on the 22:11Z report): SEALTEAM: UPSTREAM-REGRESSION: 1d1a7ae0-004 the base differs by nothing read (state agrees, sound agrees, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SEALTEAM (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SEALTEAM (98afa4fe-046) gives the same answer as at 32 frames, CDROM; both: ended silent; control: stands silent.

### CAND-119 A7 triage, TERMRAMP (Terminator, The - Rampage (1993)): its sound is +0.52 to +2.99 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x REALMODE, 34 games, 5 share this outcome, scope ISOLATED.
Affected: DOS_ACT/TERMRAMP (Terminator, The - Rampage (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TERMRAMP (plan acca1005): C0 acca1005-001 RUNNING, sound from 2.66 s; pin acca1005-002 RUNNING, sound from 2.84 s, level +0.52 dB; pin takes 1 of 1; a2 acca1005-003 RUNNING, sound from 3.01 s, level +2.99 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TERMRAMP (plan acca1005), SWP-P133-A2-TERMRAMP (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-120 A7 triage, CONTZACK (Contraption Zack (1992)): its sound is -1.33 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: digpak x REALMODE, 17 games, 1 share this outcome, scope SINGLETON; miles x REALMODE, 34 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/CONTZACK (Contraption Zack (1992)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: CONTZACK (plan b3894b8a): C0 b3894b8a-133 RUNNING, sound from 1.76 s; a2 b3894b8a-135 RUNNING, sound from 22.24 s, level -1.33 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-CONTZACK (plan b3894b8a).
Hypothesis: none. Evidence: emulator (plans b3894b8a), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): the level is not one an ear can judge. Its late first sound (the bench: 22 s) is not seen: CONTZACK sounds in under 1 s.

### CAND-121 A7 triage, CONTZACK (Contraption Zack (1992)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: digpak x REALMODE, 17 games, 1 share this outcome, scope SINGLETON; miles x REALMODE, 34 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-14 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/CONTZACK (Contraption Zack (1992)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: CONTZACK (plan b3894b8a): C0 b3894b8a-133 RUNNING, sound from 1.76 s; pin b3894b8a-134 HANG, sound from 1.91 s; crash noted: the build HANG where C0 RUNNING (extender REALMODE); 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first) (its cut read by hand); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-CONTZACK (plan b3894b8a).
Hypothesis: none. Evidence: emulator (plans b3894b8a), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-122 A7 triage, WC4POF (Wing Commander IV The Price of Freedom (1996)): its first sound comes later than the bare card's, over its limit (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_HOSTLOAD by time, 1 of 2.
Cell: hmi-sos x REALMODE, 14 games, 1 share this outcome, scope SINGLETON; miles x REALMODE, 34 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-24 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/WC4POF (Wing Commander IV The Price of Freedom (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: WC4POF (plan cd5dead2): C0 cd5dead2-136 RUNNING, sound from 12.74 s; a2 cd5dead2-138 RUNNING, sound from 27.78 s, level -0.01 dB; 824f772f: a reading: agrees (1 takes: agrees); a2 takes 1 of 2.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for WC4POF is Origin's JEMM, read from its own files (REALMODE before); its cell is hmi-sos x Origin JEMM (2 games, 1 shares this outcome, scope SINGLETON) and miles x Origin JEMM (3 games, 1 shares this outcome, scope SINGLETON). Its bin and its family do not move.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-WC4POF (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): on 0.9.5-a3 its cover reads 1.00 (0.82 before) and it starts 14.95 s late (limit 14.99): PASS on one take, at the limit's edge. On 0.9.5-a2 15.05 s, over it on one take of two: nothing moves.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): its extender is Origin's JEMM, protected mode, so its limits are 10.79 s on the pin and 10.00 s on the author's builds (14.99 s before, by its kind of disc). The pin: a late start beside its level, 12.08, 2.38, 12.80 and 12.75 s, 3 of 4 takes over. 0.9.5-a2: 15.04 and 2.20 s, 1 of 2, as before. 0.9.5-a3: 14.95 s on one take, no longer at the edge of a limit but over it: CANDIDATE_UCDD_HOSTLOAD, 1 of 1, where the line above says PASS.

### CAND-123 A7 triage, ALIENBRT (Alien Breed - Tower Assault (1994)): crashes under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: UNKNOWN x UNKNOWN, 31 games, 2 share this outcome, scope ISOLATED.
Affected: DOS_ACT/ALIENBRT (Alien Breed - Tower Assault (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ALIENBRT (plan db8eed0f): C0 db8eed0f-106 RUNNING, sound from 29.52 s; pin db8eed0f-107 CRASH, silent; its last screen "DS=044D ES=044D FS=CC9D GS=052C [CS:IP]=0F 06 9B DB E4 C3 C7 06 / Press ESC to abort program ?"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ALIENBRT (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): ALIENBRT.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): ALIENBRT (2cb24606-013): RUNNING, silent; on 0.9.5-a2 CANDIDATE_UCDD_SFX by sound, on a3 CANDIDATE_UCDD_SFX by sound.

### CAND-124 A7 triage, WIPEOUT (WipEout (1995)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 4 of 4.
Cell: UNKNOWN x UNKNOWN, 31 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-6 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/WIPEOUT (WipEout (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: WIPEOUT (plan fce952ae): C0 fce952ae-043 RUNNING, sound from 2.69 s; pin fce952ae-044 HANG, silent; 8439670a: reproduced (3 takes: differs, differs, differs; 1 first in 824f772f); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): WIPEOUT: LACKS-FIX: dcf071c4-010 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-WIPEOUT (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-125 A7 triage, ZOOL2 (Zool 2 (1994)): its sound is -5.83 to -0.57 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: UNKNOWN x UNKNOWN, 31 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-1, FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ZOOL2 (Zool 2 (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ZOOL2 (plan db8eed0f): C0 db8eed0f-121 RUNNING, sound from 1.91 s; pin db8eed0f-122 RUNNING, sound from 2.10 s, level -5.83 dB; pin takes 1 of 1; a2 db8eed0f-123 RUNNING, sound from 2.19 s, level -0.57 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ZOOL2 (plan db8eed0f), SWP-P133-A2-ZOOL2 (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-126 A7 triage, ALIENBRT (Alien Breed - Tower Assault (1994)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: UNKNOWN x UNKNOWN, 31 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-22 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ALIENBRT (Alien Breed - Tower Assault (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ALIENBRT (plan db8eed0f): C0 db8eed0f-106 RUNNING, sound from 29.52 s; a2 db8eed0f-108 RUNNING, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-ALIENBRT (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): ALIENBRT.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): ALIENBRT (2cb24606-013): RUNNING, silent; on 0.9.5-a2 CANDIDATE_UCDD_SFX by sound, on a3 CANDIDATE_UCDD_SFX by sound.

### CAND-127 A7 triage, STARCRUS (Star Crusader (1994)): exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: UNKNOWN x UNKNOWN, 31 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-19 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/STARCRUS (Star Crusader (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STARCRUS (plan db8eed0f): C0 db8eed0f-115 RUNNING, sound from 4.81 s; pin db8eed0f-116 EXITED, silent; its last screen "Unable to locate CD-ROM with the Star Crusader on it.  Make sure that / the disc has been inserted into your CD-ROM drive."; crash noted: the build EXITED where C0 RUNNING (extender UNKNOWN); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-117 EXITED, silent; its last screen "Unable to locate CD-ROM with the Star Crusader on it.  Make sure that / the disc has been inserted into your CD-ROM drive."; crash noted: the build EXITED where C0 RUNNING (extender UNKNOWN); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-STARCRUS (plan db8eed0f), SWP-P133-A2-STARCRUS (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): STARCRUS.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-128 A7 triage, CREATURE (Creature Shock (1994)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by sound, 4 of 4.
Cell: own-code x DOS/4GW, 28 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-30 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/CREATURE (Creature Shock (1994)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: CREATURE (plan db8eed0f): C0 db8eed0f-034 RUNNING, sound from 25.01 s; pin db8eed0f-035 RUNNING, silent; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): CREATURE: UNKNOWN: dcf071c4-002 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-CREATURE (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-129 A7 triage, FXFIGHTE (FX Fighter (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x DOS/4GW, 28 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-15 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/FXFIGHTE (FX Fighter (1995)).
Controls: C0 as below, each game's own A6 take; C1 fail.
Observed: FXFIGHTE (plan c7cfcb37): C0 c7cfcb37-046 RUNNING, sound from 73.60 s; a2 c7cfcb37-048 RUNNING, sound from 79.14 s; wave cover 0.24; cover 0.24; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-FXFIGHTE (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): FXFIGHTE (2cb24606-005): RUNNING, sound from 69.41 s; level +9.70 dB (differs); first sound -4.19 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS cover 0.44; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_CDROM by level.

### CAND-130 A7 triage, FXFIGHTE (FX Fighter (1995)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_CDROM by sound, 4 of 4.
Cell: own-code x DOS/4GW, 28 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/FXFIGHTE (FX Fighter (1995)).
Controls: C0 as below, each game's own A6 take; C1 fail.
Observed: FXFIGHTE (plan c7cfcb37): C0 c7cfcb37-046 RUNNING, sound from 73.60 s; pin c7cfcb37-047 RUNNING, silent, level -6.12 dB; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): FXFIGHTE: UNKNOWN: dcf071c4-004 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FXFIGHTE (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): FXFIGHTE (2cb24606-005): RUNNING, sound from 69.41 s; level +9.70 dB (differs); first sound -4.19 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS cover 0.44; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_CDROM by level.

### CAND-131 A7 triage, PROJECTP (Project Paradise (1997)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 4 of 4.
Cell: own-code x DOS/4GW, 28 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-6 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/PROJECTP (Project Paradise (1997)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: PROJECTP (plan c7cfcb37): C0 c7cfcb37-055 RUNNING, sound from 29.59 s; pin c7cfcb37-056 HANG, silent; its last screen "▀▀ / ▀▀▀     ·?,???? ?? ?? ???? ???????????"; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): PROJECTP: UNKNOWN: dcf071c4-005 the base differs first by sound (state agrees, sound differs, level agrees)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PROJECTP (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-132 A7 triage, SUPERFRO (Superfrog (1994)): crashes under uCDD where the bare card sits still (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: own-code x DOS/4GW, 28 games, 3 share this outcome, scope ISOLATED.
Affected: DOS_ACT/SUPERFRO (Superfrog (1994)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: SUPERFRO (plan 6d5d7c39): C0 6d5d7c39-055 HANG, silent; pin 6d5d7c39-056 CRASH, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 6d5d7c39-057 CRASH, silent; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SUPERFRO (plan 6d5d7c39), SWP-P133-A2-SUPERFRO (plan 6d5d7c39).
Hypothesis: none. Evidence: emulator (plans 6d5d7c39), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SUPERFRO (98afa4fe-059) gives the same answer as at 32 frames, HOST; both: stopped with an error silent; control: stands silent.

### CAND-133 A7 triage, THEHORDE (Horde, The (1994)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: own-code x DOS/4GW, 28 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-12 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/THEHORDE (Horde, The (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: THEHORDE (plan c7cfcb37): C0 c7cfcb37-061 RUNNING, sound from 7.46 s; pin c7cfcb37-062 HANG, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 c7cfcb37-063 HANG, silent; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-THEHORDE (plan c7cfcb37), SWP-P133-A2-THEHORDE (plan c7cfcb37); two more takes each in plan 531c872d (the charter's 11.3): THEHORDE.
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-134 A7 triage, WACKYWHE (Wacky Wheels (1994)): its sound is -2.11 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: own-code x DOS/4GW, 28 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/WACKYWHE (Wacky Wheels (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: WACKYWHE (plan acca1005): C0 acca1005-046 RUNNING, sound from 16.79 s; pin acca1005-047 RUNNING, sound from 25.48 s, level -2.11 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): WACKYWHE: UNKNOWN: dcf071c4-022 the base differs first by level (state agrees, sound agrees, level differs; gap -1.06 dB against the pin's -2.11)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-WACKYWHE (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-135 A7 triage, FUTUREDI (Future Dimension (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: NONE x UNKNOWN, 25 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/FUTUREDI (Future Dimension (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: FUTUREDI (plan fce952ae): C0 fce952ae-013 RUNNING, sound from 4.52 s; pin fce952ae-014 RUNNING, sound from 7.23 s, level -5.88 dB; wave the calibration, 3 of 3: READ_DIFFERS cover 0.09; gaps 4 over 2 | READ_DIFFERS cover 0.08; gaps 4 over 2 | READ_DIFFERS cover 0.08; gaps 3 over 2; the calibration, 3 of 3: READ_DIFFERS cover 0.09; gaps 4 over 2 | READ_DIFFERS cover 0.08; gaps 4 over 2 | READ_DIFFERS cover 0.08; gaps 3 over 2; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FUTUREDI (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-136 A7 triage, DARKLAND (Darklands (1992)): its sound is -2.33 to -0.69 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: others x REALMODE, 23 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-29 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/DARKLAND (Darklands (1992)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: DARKLAND (plan 310ed652): C0 310ed652-076 RUNNING, sound from 8.74 s; pin 310ed652-077 RUNNING, sound from 9.95 s, level -2.33 dB; pin takes 1 of 1; a2 310ed652-078 RUNNING, sound from 4.72 s, level -0.69 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DARKLAND (plan 310ed652), SWP-P133-A2-DARKLAND (plan 310ed652).
Hypothesis: none. Evidence: emulator (plans 310ed652), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-137 A7 triage, LOSTEDEN (Lost Eden (1995)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: dmx x REALMODE, 3 games, 1 share this outcome, scope SINGLETON; hmi-sos x REALMODE, 14 games, 3 share this outcome, scope ISOLATED; others x REALMODE, 23 games, 1 share this outcome, scope SINGLETON.
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): METLTECB and METLTECE left the cell hmi-sos x REALMODE with their extender read (CAND-109, CAND-144); on 0.9.5-a2 LOSTEDEN is now alone in it with this outcome (1 of 10, scope SINGLETON; ISOLATED before); on the pin 2 of 10 share it, with SKYNET, ISOLATED.
Affected: DOS_THNK/LOSTEDEN (Lost Eden (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: LOSTEDEN (plan cd5dead2): C0 cd5dead2-040 RUNNING, sound from 5.56 s; pin cd5dead2-041 HANG, silent; its last screen "(graphics)"; crash noted: the build HANG where C0 RUNNING (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 cd5dead2-042 HANG, silent; its last screen "(graphics)"; crash noted: the build HANG where C0 RUNNING (extender REALMODE); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LOSTEDEN (plan cd5dead2), SWP-P133-A2-LOSTEDEN (plan cd5dead2); two more takes each in plan 531c872d (the charter's 11.3): LOSTEDEN.
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): LOSTEDEN (98afa4fe-063) gives the same answer as at 32 frames, SFX; both: stands silent; control: runs with sound.

### CAND-138 A7 triage, QUAKE (Quake (1996)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x DJGPP, 19 games, 2 share this outcome, scope ISOLATED.
Affected: DOS_ACT/QUAKE (Quake (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: QUAKE (plan c7cfcb37): C0 c7cfcb37-025 RUNNING, sound from 10.36 s; pin c7cfcb37-026 RUNNING, sound from 12.61 s, level -5.76 dB; wave the calibration, 3 of 3: READ_DIFFERS match 0.82; speed 1.05 | READ_DIFFERS match 0.81; speed 1.05 | READ_DIFFERS match 0.82; speed 1.05; the calibration, 3 of 3: READ_DIFFERS match 0.82; speed 1.05 | READ_DIFFERS match 0.81; speed 1.05 | READ_DIFFERS match 0.82; speed 1.05; pin takes 1 of 1; a2 c7cfcb37-027 RUNNING, sound from 13.63 s; wave match 0.87; speed 1.02; match 0.87; speed 1.02; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-QUAKE (plan c7cfcb37), SWP-P133-A2-QUAKE (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): QUAKE (98afa4fe-043) gives the same answer as at 32 frames, AUDIO; match 0.87; speed 1.58; at 128: match 0.81; speed 1.14.

### CAND-139 A7 triage, QUAKEM1 (Quake Mission Pack No 1 Scourge of Armagon (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: own-code x DJGPP, 19 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-33 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/QUAKEM1 (Quake Mission Pack No 1 Scourge of Armagon (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: QUAKEM1 (plan c7cfcb37): C0 c7cfcb37-028 RUNNING, sound from 10.85 s; pin c7cfcb37-029 RUNNING, sound from 12.53 s; wave speed 1.03; speed 1.03; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-QUAKEM1 (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-140 A7 triage, TWINSEN (Twinsen's Odyssey (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: miles x UNKNOWN, 11 games, 1 share this outcome, scope SINGLETON; others x UNKNOWN, 16 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-9 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/TWINSEN (Twinsen's Odyssey (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: TWINSEN (plan c7cfcb37): C0 c7cfcb37-013 RUNNING, sound from 12.26 s; pin c7cfcb37-014 RUNNING, sound from 14.56 s, level -6.01 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 9 over 2 | READ_DIFFERS gaps 11 over 2 | READ_DIFFERS gaps 11 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 9 over 2 | READ_DIFFERS gaps 11 over 2 | READ_DIFFERS gaps 11 over 2; pin takes 1 of 1.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for TWINSEN is DOS/4GW, read from its own files (UNKNOWN before); its cell is miles x DOS/4GW (80 games, 8 share this outcome, scope ISOLATED) and others x DOS/4GW (11 games, 3 share this outcome, scope ISOLATED). Its bin and its family do not move.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TWINSEN (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-141 A7 triage, CELTTALE (Celtic Tales - Balor of the Evil Eye (1995)): its sound is -4.68 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: others x UNKNOWN, 16 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/CELTTALE (Celtic Tales - Balor of the Evil Eye (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: CELTTALE (plan acca1005): C0 acca1005-034 RUNNING, sound from 7.06 s; pin acca1005-035 RUNNING, sound from 7.47 s, level -4.68 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): CELTTALE: LACKS-FIX: dcf071c4-025 the base differs first by level (state agrees, sound agrees, level differs; gap -5.15 dB against the pin's -4.68)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-CELTTALE (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-142 A7 triage, TYRIAN (Tyrian (1995)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: others x UNKNOWN, 16 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-10 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue's extender for TYRIAN is Borland's RTM (1.5 by its banner), named by its own files, UNKNOWN before; its cell is others x Borland RTM (3 games, 2 share this outcome, scope MAJORITY; ISOLATED before). Its bin and its family do not move.
Affected: DOS_ACT/TYRIAN (Tyrian (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: TYRIAN (plan 310ed652): C0 310ed652-121 RUNNING, sound from 20.81 s; pin 310ed652-122 RUNNING, silent, level -21.40 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): TYRIAN: LACKS-FIX: dcf071c4-020 the base differs first by sound (state agrees, sound differs, level differs)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TYRIAN (plan 310ed652).
Hypothesis: none. Evidence: emulator (plans 310ed652), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-143 A7 triage, TYRIAN20 (Tyrian 2000 (1999)): silent under uCDD where the bare card sounds (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by sound, 3 of 3.
Cell: others x UNKNOWN, 16 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-10 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue's extender for TYRIAN20 is Borland's RTM (1.5 by its banner), named by its own files, UNKNOWN before; its cell is others x Borland RTM (3 games, 2 share this outcome, scope MAJORITY; ISOLATED before). Its bin and its family do not move.
Affected: DOS_ACT/TYRIAN20 (Tyrian 2000 (1999)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: TYRIAN20 (plan 310ed652): C0 310ed652-124 RUNNING, sound from 26.63 s; pin 310ed652-125 RUNNING, silent, level -26.68 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): TYRIAN20: LACKS-FIX: dcf071c4-021 the base differs first by sound (state agrees, sound differs, level agrees)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TYRIAN20 (plan 310ed652).
Hypothesis: none. Evidence: emulator (plans 310ed652), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-144 A7 triage, METLTECE (Metaltech Earthsiege (1994)): its sound is +7.82 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: hmi-sos x REALMODE, 14 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-11 (by rule; the bench's reports/families.md).
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): the catalogue's extender for METLTECE is X-32 by its author's line in the program file ("DOS extender Copyright 1991 ... by Doug Huffman"; the same line stands in X32MEM.EXE, whose own message is "available X32 memory"), REALMODE before; its cell is hmi-sos x X-32 (2 games, 1 shares this outcome, scope SINGLETON). Its bin and its family do not move.
Affected: DOS_ACT/METLTECE (Metaltech Earthsiege (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: METLTECE (plan cd5dead2): C0 cd5dead2-130 RUNNING, sound from 5.10 s; a2 cd5dead2-132 RUNNING, sound from 2.95 s, level +7.82 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Read again 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): on the pin METLTECE passed on state, sound and time until its recordings were compared; against the game's own second control, which repeats itself, and with two further takes it is CANDIDATE_UCDD_SFX by wave: reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-025, ef6e74bc-026): READ_DIFFERS match 0.86; speed 0.96 | READ_DIFFERS match 0.85 | READ_DIFFERS match 0.85; pieces of sound compared: 1665, 1638, 1639. The row holds both builds from today.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-METLTECE (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-145 A7 triage, SKYNET (SkyNET (1996)): crashes under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 4 of 4.
Cell: hmi-sos x REALMODE, 14 games, 3 share this outcome, scope ISOLATED.
Affected: DOS_ACT/SKYNET (SkyNET (1996)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: SKYNET (plan cd5dead2): C0 cd5dead2-133 RUNNING, sound from 8.98 s; pin cd5dead2-134 CRASH, silent; its last screen "CR0: unavailable / Crash address (unrelocated) = 2:0010526E"; crash noted: the build CRASH where C0 RUNNING (extender REALMODE); 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): SKYNET: LACKS-FIX: dcf071c4-008 the base differs first by state (state differs, sound differs, level not read)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SKYNET (plan cd5dead2).
Hypothesis: none. Evidence: emulator (plans cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-146 A7 triage, STREETRA (Street Racer (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x UNKNOWN, 12 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-31 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/STREETRA (Street Racer (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STREETRA (plan 012e9f79): C0 012e9f79-031 RUNNING, sound from 3.03 s; pin 012e9f79-032 RUNNING, sound from 5.09 s; wave the calibration, 3 of 3: READ_DIFFERS cover 0.03 | READ_DIFFERS cover 0.03 | READ_DIFFERS cover 0.03; the calibration, 3 of 3: READ_DIFFERS cover 0.03 | READ_DIFFERS cover 0.03 | READ_DIFFERS cover 0.03; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-STREETRA (plan 012e9f79).
Hypothesis: none. Evidence: emulator (plans 012e9f79), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-147 A7 triage, WITCHAVE (Witchaven (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x UNKNOWN, 12 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-9 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/WITCHAVE (Witchaven (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: WITCHAVE (plan db8eed0f): C0 db8eed0f-016 RUNNING, sound from 2.07 s; pin db8eed0f-017 RUNNING, sound from 3.23 s, level -6.02 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 10 over 2 | READ_DIFFERS gaps 10 over 2 | READ_DIFFERS gaps 9 over 2; the calibration, 3 of 3: READ_DIFFERS gaps 10 over 2 | READ_DIFFERS gaps 10 over 2 | READ_DIFFERS gaps 9 over 2; pin takes 1 of 1.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for WITCHAVE is DOS/4GW, read from its own files (UNKNOWN before); its cell is hmi-sos x DOS/4GW (54 games, 6 share this outcome, scope ISOLATED). Its bin and its family do not move.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-WITCHAVE (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-148 A7 triage, STONKEEP (Stonekeep (1995)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by state, 3 of 3.
Cell: hmi-sos x UNKNOWN, 12 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-25 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/STONKEEP (Stonekeep (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: STONKEEP (plan db8eed0f): C0 db8eed0f-022 RUNNING, sound from 5.31 s; pin db8eed0f-023 HANG, silent; its last screen "╚═════════════════════════════════════════════════════════╝ / _"; crash noted: the build HANG where C0 RUNNING (extender UNKNOWN); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-024 HANG, silent; its last screen "╚═════════════════════════════════════════════════════════╝ / _"; crash noted: the build HANG where C0 RUNNING (extender UNKNOWN); 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-STONKEEP (plan db8eed0f), SWP-P133-A2-STONKEEP (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): STONKEEP.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-149 A7 triage, DESSTR (Desert Strike - Return to the Gulf (1994)): its sound is -1.70 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: hmi-sos x UNKNOWN, 12 games, 4 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DESSTR (Desert Strike - Return to the Gulf (1994)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: DESSTR (plan c87998b0): C0 c87998b0-004 RUNNING, sound from 1.50 s; pin c87998b0-005 RUNNING, sound from 1.69 s, level -1.70 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): DESSTR: UNKNOWN: dcf071c4-016 the base differs first by level (state agrees, sound agrees, level differs; gap -1.18 dB against the pin's -1.70)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DESSTR (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-150 A7 triage, JUNGLEST (Jungle Strike (1995)): its sound is -0.62 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: hmi-sos x UNKNOWN, 12 games, 4 share this outcome, scope ISOLATED.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/JUNGLEST (Jungle Strike (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: JUNGLEST (plan c87998b0): C0 c87998b0-007 RUNNING, sound from 2.92 s; pin c87998b0-008 RUNNING, sound from 3.14 s, level -0.62 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): JUNGLEST: LACKS-FIX: dcf071c4-018 the base differs first by level (state agrees, sound agrees, level differs; gap -0.66 dB against the pin's -0.62)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-JUNGLEST (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-151 A7 triage, DUMAST2 (Dungeon Master II - The Legend of Skullkeep (1995)): its sound is -1.86 to +4.70 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: hmi-sos x UNKNOWN, 12 games, 4 share this outcome, scope ISOLATED.
Family (item 5): FAM-11, FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/DUMAST2 (Dungeon Master II - The Legend of Skullkeep (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: DUMAST2 (plan c87998b0): C0 c87998b0-013 HANG, sound from 3.65 s; pin c87998b0-014 HANG, sound from 3.98 s, level -1.86 dB; its last screen "(graphics)"; pin takes 1 of 1; a2 c87998b0-015 HANG, sound from 3.96 s, level +4.70 dB; its last screen "(graphics)"; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DUMAST2 (plan c87998b0), SWP-P133-A2-DUMAST2 (plan c87998b0).
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-152 A7 triage, REDRAM (Redneck Rampage (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: apogee x DOS/4GW, 11 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-8 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/REDRAM (Redneck Rampage (1997)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: REDRAM (plan fce952ae): C0 fce952ae-049 RUNNING, sound from 9.45 s; a2 fce952ae-051 RUNNING, sound from 13.91 s; wave gaps 12 over 4; gaps 12 over 4; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-REDRAM (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): REDRAM (2cb24606-004): RUNNING, sound from 13.89 s; level -0.04 dB (differs); first sound +4.44 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 14 over 4; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.

### CAND-153 A7 triage, TIMECOMM (Time Commando (1996)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by state, 4 of 4.
Cell: miles x UNKNOWN, 11 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-25 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/TIMECOMM (Time Commando (1996)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: TIMECOMM (plan c7cfcb37): C0 c7cfcb37-019 RUNNING, sound from 3.77 s; pin c7cfcb37-020 HANG, silent; crash noted: the build HANG where C0 RUNNING (extender UNKNOWN); 8439670a: reproduced (3 takes: differs, differs, differs; 1 first in 824f772f); pin takes 4 of 4; a2 c7cfcb37-021 HANG, silent; crash noted: the build HANG where C0 RUNNING (extender UNKNOWN); 8439670a: reproduced (3 takes: differs, differs, differs; 1 first in 824f772f); a2 takes 4 of 4.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for TIMECOMM is DOS/4GW, read from its own program file (UNKNOWN before), so its bin is CANDIDATE_UCDD_HOST on both builds, its cell miles x DOS/4GW (80 games, 4 share this outcome, scope ISOLATED) and its family FAM-12. The lines above are the first reading.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TIMECOMM (plan c7cfcb37), SWP-P133-A2-TIMECOMM (plan c7cfcb37).
Hypothesis: none. Evidence: emulator (plans c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-154 A7 triage, EXTREMER (Extreme Rise of the Triad (1995)): its sound is -5.13 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 4 of 4.
Cell: apogee x DOS/4GW, 11 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/EXTREMER (Extreme Rise of the Triad (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: EXTREMER (plan db8eed0f): C0 db8eed0f-139 RUNNING, sound from 8.30 s; pin db8eed0f-140 RUNNING, sound from 11.69 s, level -5.13 dB; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): EXTREMER: UNKNOWN: dcf071c4-003 the base differs first by level (state agrees, sound agrees, level differs; gap -1.24 dB against the pin's -5.13)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-EXTREMER (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-155 A7 triage, PRIV2SE (Privateer 2 The Darkening (Special Edition) (1996)): its sound is -5.11 to -0.63 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: miles x UNKNOWN, 11 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-1, FAM-4 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/PRIV2SE (Privateer 2 The Darkening (Special Edition) (1996)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: PRIV2SE (plan acca1005): C0 acca1005-019 RUNNING, sound from 9.64 s; pin acca1005-020 RUNNING, sound from 26.01 s, level -5.11 dB; pin takes 1 of 1; a2 acca1005-021 RUNNING, sound from 10.07 s, level -0.63 dB; a2 takes 1 of 1.
Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): the catalogue's extender for PRIV2SE is DOS/4GW, read from its own files (UNKNOWN before); its cell is miles x DOS/4GW (80 games; 31 share its outcome on the pin and 7 on 0.9.5-a2, scope ISOLATED). Its bin and its family do not move.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PRIV2SE (plan acca1005), SWP-P133-A2-PRIV2SE (plan acca1005).
Hypothesis: none. Evidence: emulator (plans acca1005), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on the pin it starts late as well: 16.37 s after the control, the limit 10.79 s (DOS/4GW), on all 3 takes. Its bin is by level as before.

### CAND-156 A7 triage, ROTTDW (Rise of the Triad - Dark War (1995)): its sound is -4.74 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 4 of 4.
Cell: apogee x DOS/4GW, 11 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ROTTDW (Rise of the Triad - Dark War (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: ROTTDW (plan db8eed0f): C0 db8eed0f-145 RUNNING, sound from 6.65 s; pin db8eed0f-146 RUNNING, sound from 9.98 s, level -4.74 dB; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): ROTTDW: UNKNOWN: dcf071c4-007 the base differs first by level (state agrees, sound agrees, level differs; gap 1.32 dB against the pin's -4.74)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ROTTDW (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-157 A7 triage, HEXENBEY (Hexen - Beyond Heretic (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: dmx x DOS/4GW, 8 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-16, FAM-32 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/HEXENBEY (Hexen - Beyond Heretic (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: HEXENBEY (plan fce952ae): C0 fce952ae-094 RUNNING, sound from 7.86 s; pin fce952ae-095 RUNNING, sound from 12.97 s, level -6.00 dB; wave the calibration, 3 of 3: READ_DIFFERS gaps 3 over 2; back 92 over 57; jumps 108 over 98 | READ_DIFFERS back 102 over 57; jumps 109 over 98 | READ_DIFFERS back 9; the calibration, 3 of 3: READ_DIFFERS gaps 3 over 2; back 92 over 57; jumps 108 over 98 | READ_DIFFERS back 102 over 57; jumps 109 over 98 | READ_DIFFERS back 95 over 57; jumps 110 over 98; pin takes 1 of 1; a2 fce952ae-096 RUNNING, sound from 16.75 s; wave back 95 over 57; jumps 105 over 98; back 95 over 57; jumps 105 over 98; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-HEXENBEY (plan fce952ae), SWP-P133-A2-HEXENBEY (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): HEXENBEY (2cb24606-009): RUNNING, sound from 16.85 s; level -5.99 dB (agrees); first sound +8.99 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS back 101 over 57; jumps 100 over 98; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_AUDIO by wave.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. HEXENBEY on the pin, takes e28c5588-131, e28c5588-132: steps back and jumps together 227, 211; of them where the control repeats itself 1, 2, where chance alone would give 1, 0; of one 40 ms piece 1, 2, the rest larger; the net shift at the window's end -3.07, -2.52 s. No second control is stored. HEXENBEY on 0.9.5-a2, takes d8ea93b5-015, d8ea93b5-016, fce952ae-096: steps back and jumps together 198, 192, 200; of them where the control repeats itself 4, 2, 3, where chance alone would give 1, 0, 0; of one 40 ms piece 3, 0, 2, the rest larger; the net shift at the window's end -4.29, -4.34, -4.42 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): HEXENBEY on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: HEXENBEY on 0.9.5-a2, three takes: 2 and 6, 2 and 4, 1 and 3 steps back and on, over the allowance in two of them (2 and 3 allowed); places where a long piece does not fit, which the count cannot judge: 39, 37, 53; planted in one of these takes, the count finds 1 of ten cuts of 60 ms (over the allowance), 3 of ten cuts of 120 ms (over the allowance) and 3 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step. The counted steps of HEXENBEY go to a place 0.5 to 0.6 s off and come home again; beside them the sound falls 4.4 s behind in the first half minute and stays there (the net shift above); in one take one second of that, at 8.9 s, is a counted step, the rest is not counted.

### CAND-158 A7 triage, THEPATRI (Patrician, The (1993)): its sound is -6.03 to -6.03 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 1 of 1.
Cell: creative x UNKNOWN, 8 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-13 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/THEPATRI (Patrician, The (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: THEPATRI (plan a06419fc): C0 a06419fc-013 RUNNING, sound from 1.40 s; pin a06419fc-014 RUNNING, sound from 1.68 s, level -6.03 dB; pin takes 1 of 1; a2 a06419fc-015 RUNNING, sound from 1.69 s, level -6.03 dB; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-THEPATRI (plan a06419fc), SWP-P133-A2-THEPATRI (plan a06419fc).
Hypothesis: none. Evidence: emulator (plans a06419fc), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-159 A7 triage, XCOMUF (X-COM - UFO Defense (1994)): its sound is -4.97 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 4 of 4.
Cell: digpak x DOS/4GW, 8 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-1 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/XCOMUF (X-COM - UFO Defense (1994)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: XCOMUF (plan c8b067d9): C0 c8b067d9-004 RUNNING, sound from 3.25 s; pin c8b067d9-005 RUNNING, sound from 7.05 s, level -4.97 dB; 824f772f: reproduced (3 takes: differs, differs, differs); pin takes 4 of 4.
Expected: as on C0 (rule 1).
Label (item 6): XCOMUF: LACKS-FIX: dcf071c4-040 the base differs first by level (state agrees, sound agrees, level differs; gap -5.38 dB against the pin's -4.97)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-XCOMUF (plan c8b067d9); two more takes each in plan 531c872d (the charter's 11.3): XCOMUF.
Hypothesis: none. Evidence: emulator (plans c8b067d9), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): XCOMUF (2cb24606-018): RUNNING, sound from 11.25 s; level -0.04 dB (agrees); first sound +8.00 s against C0, allowed 10.00 (agrees); wave READ_DIFFERS jumps 53 over 43; on 0.9.5-a2 CANDIDATE_UCDD_SFX by wave, on a3 CANDIDATE_UCDD_SFX by wave.

### CAND-160 A7 triage, PIZZATYC (Pizza Tycoon (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, 1 of 1.
Cell: creative x DOS/4GW, 1 games, 1 share this outcome, scope SINGLETON; digpak x DOS/4GW, 8 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/PIZZATYC (Pizza Tycoon (1994)).
Controls: C0 as below, each game's own A6 take; C1 not a disc game.
Observed: PIZZATYC (plan b3894b8a): C0 b3894b8a-067 RUNNING, sound from 7.42 s; pin b3894b8a-068 RUNNING, sound from 13.04 s, level +0.01 dB; wave the calibration, 3 of 3: READ_DIFFERS back 23 over 20; jumps 55 over 31 | READ_DIFFERS back 26 over 20; jumps 49 over 31 | READ_DIFFERS jumps 42 over 31; the calibration, 3 of 3: READ_DIFFERS back 23 over 20; jumps 55 over 31 | READ_DIFFERS back 26 over 20; jumps 49 over 31 | READ_DIFFERS jumps 42 over 31; pin takes 1 of 1.
Expected: as on C0 (rule 1).
Read again 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): on 0.9.5-a2 its sound differs as well as its first sound's time, against the game's own second control, which repeats itself: reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-051, ef6e74bc-052): READ_DIFFERS back 38 over 20; jumps 77 over 31 | READ_DIFFERS back 28 over 20; jumps 68 over 31 | READ_DIFFERS back 38 over 20; jumps 80 over 31; pieces of sound compared: 1607, 1632, 1634. Its bin stays CANDIDATE_UCDD_HOSTLOAD by time, the measure read first.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PIZZATYC (plan b3894b8a).
Hypothesis: none. Evidence: emulator (plans b3894b8a), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): on 0.9.5-a2 its cover reads 1.00 (0.79 before) and it starts 17.60 s late where its limit is 10.00: CANDIDATE_UCDD_HOSTLOAD by time, one take, where it was a PASS whose wave had never been set beside its time; its steps back and jumps are over the control's there too (38 over 20, 77 over 31). On the pin nothing moves (FAM-36); on 0.9.5-a2 its family is FAM-17.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. PIZZATYC on the pin, takes e28c5588-135, e28c5588-136: steps back and jumps together 72, 79; of them where the control repeats itself 50, 47, where chance alone would give 15, 17; of one 40 ms piece 3, 8, the rest larger; the net shift at the window's end -0.00, +0.00 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): PIZZATYC on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: PIZZATYC on the pin, five takes: 0 and 0, 0 and 0, 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 4 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-161 A7 triage, XCOMUF (X-COM - UFO Defense (1994)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: digpak x DOS/4GW, 8 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/XCOMUF (X-COM - UFO Defense (1994)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: XCOMUF (plan c8b067d9): C0 c8b067d9-004 RUNNING, sound from 3.25 s; a2 c8b067d9-006 RUNNING, sound from 11.24 s, level +0.04 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-125, 531c872d-126): READ_DIFFERS back 37 over 36; jumps 49 over 43 | READ_DIFFERS back 42 over 36; jum; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-125, 531c872d-126): READ_DIFFERS back 37 over 36; jumps 49 over 43 | READ_DIFFERS back 42 over 36; jumps 54 over 43 | READ_DIFFERS back 38 over 36; jumps 48 over ; a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-XCOMUF (plan c8b067d9); two more takes each in plan 531c872d (the charter's 11.3): XCOMUF.
Hypothesis: none. Evidence: emulator (plans c8b067d9), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2; a speed of exactly 1.02 or 0.98 is within the limit of 0.02): its family FAM-38, with PQ4. Nothing else moves.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): XCOMUF (2cb24606-018): RUNNING, sound from 11.25 s; level -0.04 dB (agrees); first sound +8.00 s against C0, allowed 10.00 (agrees); wave READ_DIFFERS jumps 53 over 43; on 0.9.5-a2 CANDIDATE_UCDD_SFX by wave, on a3 CANDIDATE_UCDD_SFX by wave.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. XCOMUF on 0.9.5-a2, takes 531c872d-125, 531c872d-126, c8b067d9-006: steps back and jumps together 96, 86, 88; of them where the control repeats itself 45, 36, 39, where chance alone would give 30, 25, 26; of one 40 ms piece 4, 2, 5, the rest larger; the net shift at the window's end -0.00, -0.34, -0.00 s. No second control is stored. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: nothing repeated heard in XCOMUF in under two minutes, its loading included; the kit asked for Sound Blaster FM for the music.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): XCOMUF on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: XCOMUF on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 3 allowed); places where a long piece does not fit, which the count cannot judge: 25, 28, 25; planted in one of these takes, the count finds 1 of ten cuts of 60 ms (still inside), 1 of ten cuts of 120 ms (still inside) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-162 A7 triage, PQ4 (Police Quest 4 - Open Season (1993)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_SFX by wave, 1 of 3.
Cell: sierra-sci x DOS/4GW, 7 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/PQ4 (Police Quest 4 - Open Season (1993)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: PQ4 (plan eecd58bf): C0 eecd58bf-025 RUNNING, sound from 4.31 s; a2 eecd58bf-027 RUNNING, sound from 7.29 s, level +0.10 dB; wave not reproduced, 1 of 3 (the sweep's pair first, then 531c872d-119, 531c872d-120): READ_DIFFERS speed 0.98 | NOT_READ over a zero base, no control pair: back 37 ; not reproduced, 1 of 3 (the sweep's pair first, then 531c872d-119, 531c872d-120): READ_DIFFERS speed 0.98 | NOT_READ over a zero base, no control pair: back 37 over 15; jumps 33 over 25 | NOT_READ over a zero base, no co; a2 takes 1 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-PQ4 (plan eecd58bf); two more takes each in plan 531c872d (the charter's 11.3): PQ4.
Hypothesis: none. Evidence: emulator (plans eecd58bf), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2; a speed of exactly 1.02 or 0.98 is within the limit of 0.02): its three takes fail on steps back alone (36, 37 and 31 over 23), 3 of 3; its family FAM-38, with XCOMUF. The verdict does not move.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. PQ4 on 0.9.5-a2, takes 531c872d-119, 531c872d-120, eecd58bf-027: steps back and jumps together 70, 59, 70; of them where the control repeats itself 37, 36, 44, where chance alone would give 7, 5, 6; of one 40 ms piece 0, 0, 0, the rest larger; the net shift at the window's end -0.80, -0.60, +0.05 s. The control against its own second take: 16 steps, 16 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): PQ4 on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: PQ4 on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 2 of ten cuts of 60 ms (still inside), 3 of ten cuts of 120 ms (over the allowance) and 3 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-163 A7 triage, QUARANT (Quarantine (1994)): sits still under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: hmi-sos x DOS/32A, 2 games, 1 share this outcome, scope SINGLETON; miles x DOS/32A, 5 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-12 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/QUARANT (Quarantine (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: QUARANT (plan db8eed0f): C0 db8eed0f-007 RUNNING, sound from 4.03 s; pin db8eed0f-008 HANG, silent; its last screen "(graphics)"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-009 HANG, silent; its last screen "(graphics)"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-QUARANT (plan db8eed0f), SWP-P133-A2-QUARANT (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): QUARANT.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-164 A7 triage, ULTIMA8 (Ultima VIII - Pagan (1994)): crashes or exits to DOS under uCDD where the bare card runs (from the sweep's takes; a row 10 Nov 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOST by state, 3 of 3.
Cell: UNKNOWN x Phar Lap, 3 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-3 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/ULTIMA8 (Ultima VIII - Pagan (1994)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: ULTIMA8 (plan db8eed0f): C0 db8eed0f-070 RUNNING, sound from 25.00 s; pin db8eed0f-071 CRASH, silent; its last screen "DS=8F91 ES=0000 FS=CC9D GS=052C [CS:IP]=FF FF 91 8F 59 20 91 8F / Press ESC to abort program ?"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); pin takes 3 of 3; a2 db8eed0f-072 EXITED, silent; its last screen "Program halted by code. / Rest, Avatar...you will need it!"; 531c872d: reproduced (3 takes: differs, differs, differs; the sweep's first); a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ULTIMA8 (plan db8eed0f), SWP-P133-A2-ULTIMA8 (plan db8eed0f); two more takes each in plan 531c872d (the charter's 11.3): ULTIMA8.
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-165 A7 triage, BLOOD (Blood (1997)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: apogee x REALMODE, 2 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-8 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/BLOOD (Blood (1997)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: BLOOD (plan fce952ae): C0 fce952ae-058 RUNNING, sound from 7.49 s; a2 fce952ae-060 RUNNING, sound from 11.26 s; wave gaps 3 over 2; gaps 3 over 2; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-BLOOD (plan fce952ae).
Hypothesis: none. Evidence: emulator (plans fce952ae), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-166 A7 triage, SSF2T (Super Street Fighter II Turbo (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_AUDIO by wave, 1 of 1.
Cell: hmi-sos x Borland RTM, 2 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/SSF2T (Super Street Fighter II Turbo (1995)).
Controls: C0 as below, each game's own A6 take; C1 pass.
Observed: SSF2T (plan db8eed0f): C0 db8eed0f-004 RUNNING, sound from 22.94 s; a2 db8eed0f-006 RUNNING, sound from 26.78 s; wave match 0.93; gaps 22 over 16; match 0.93; gaps 22 over 16; a2 takes 1 of 1.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SSF2T (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-167 A7 triage, REALMSOF (Realms of Chaos (1995)): its sound is -1.11 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 4.
Cell: apogee x REALMODE, 2 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/REALMSOF (Realms of Chaos (1995)).
Controls: C0 as below, each game's own A6 take; C1 not run.
Observed: REALMSOF (plan db8eed0f): C0 db8eed0f-151 RUNNING, sound from 10.64 s; pin db8eed0f-152 RUNNING, sound from 11.17 s, level -1.11 dB; 824f772f: reproduced (3 takes: differs, differs, agrees); pin takes 3 of 4.
Expected: as on C0 (rule 1).
Label (item 6): REALMSOF: LACKS-FIX: dcf071c4-006 the base differs first by level (state agrees, sound agrees, level differs; gap -1.15 dB against the pin's -1.11)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-REALMSOF (plan db8eed0f).
Hypothesis: none. Evidence: emulator (plans db8eed0f), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-168 A7 triage, SWDFORC (Star Wars - Dark Forces (1995)): its sound is -2.74 dB from the bare card's (from the sweep's takes; a row 10 Nov 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_LEVEL by level, 3 of 3.
Cell: lucasarts x DOS/4GW, 2 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/SWDFORC (Star Wars - Dark Forces (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: SWDFORC (plan c87998b0): C0 c87998b0-019 RUNNING, sound from 4.54 s; pin c87998b0-020 RUNNING, sound from 8.96 s, level -2.74 dB; 824f772f: reproduced (3 takes: differs, differs, differs; the sweep's first); the calibration's ruling on its own takes: GAME_FAULT; pin takes 3 of 3.
Expected: as on C0 (rule 1).
Label (item 6): SWDFORC: LACKS-FIX: dcf071c4-019 the base differs first by level (state agrees, sound agrees, level differs; gap -2.60 dB against the pin's -2.74)
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SWDFORC (plan c87998b0); two more takes each in plan 531c872d (the charter's 11.3): SWDFORC.
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): SWDFORC (2cb24606-019): RUNNING, sound from 9.29 s; level -0.16 dB (agrees); first sound +4.75 s against C0, allowed 10.00 (agrees); wave READ_DIFFERS speed 1.03; on 0.9.5-a2 CANDIDATE_UCDD_SFX by wave, on a3 PASS.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SWDFORC (98afa4fe-070) fails by another measure than at 32, LEVEL; speed 1.03 at both; at 128 also 0.61 dB softer, limit 0.5. The pin at 128 (d420f2ac-005): the same as at 32: 2.08 dB softer (2.74 at 32), speed 1.04 at both, and 3 gaps over 2.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): 3 to 4 percent slow in 3 of 3 at both (1.03 at 32; 1.03, 1.03, 1.04 at 128); at 128 also softer than the limit in two of three (0.61, 0.54; 0.40 dB is inside), at 32 in none (0.16, 0.24, 0.03). The period makes no difference to the verdict.

### CAND-169 A7 triage, SWDFORC (Star Wars - Dark Forces (1995)): its sound under uCDD is not the bare card's, matched piece by piece (from the sweep's takes; a row 10 Nov 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: lucasarts x DOS/4GW, 2 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/SWDFORC (Star Wars - Dark Forces (1995)).
Controls: C0 as below, each game's own A6 take; C1 not read.
Observed: SWDFORC (plan c87998b0): C0 c87998b0-019 RUNNING, sound from 4.54 s; a2 c87998b0-021 RUNNING, sound from 9.35 s, level -0.29 dB; wave reproduced, 3 of 3 (the sweep's pair first, then 531c872d-097, 531c872d-098): READ_DIFFERS speed 1.05 | READ_DIFFERS speed 1.03 | READ_DIFFERS speed 1.02; reproduced, 3 of 3 (the sweep's pair first, then 531c872d-097, 531c872d-098): READ_DIFFERS speed 1.05 | READ_DIFFERS speed 1.03 | READ_DIFFERS speed 1.02; a2 takes 3 of 3.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SWDFORC (plan c87998b0); two more takes each in plan 531c872d (the charter's 11.3): SWDFORC.
Hypothesis: none. Evidence: emulator (plans c87998b0), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2; a speed of exactly 1.02 or 0.98 is within the limit of 0.02): its third take (531c872d-098, speed 1.02) reads the same as the control: 2 of 3 where it was 3 of 3, so the row keeps its verdict and is grade 1 where it was 2. Its speeds, 1.05, 1.03 and 1.02, are the build playing slower.

<!-- A7's families (the owner's decision of 10 Nov 2026 on the 22:11Z report, item 5): 36 families of two games or more, by rule; each member's row points to its family. One-game families stay their rows. The bench's reports/families.md ranks them. -->
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): SWDFORC (2cb24606-019): RUNNING, sound from 9.29 s; level -0.16 dB (agrees); first sound +4.75 s against C0, allowed 10.00 (agrees); wave READ_DIFFERS speed 1.03; on 0.9.5-a2 CANDIDATE_UCDD_SFX by wave, on a3 PASS.

### CAND-170 A7 triage, ULTIMA2 (Ultima II - Revenge of the Enchantress (1982)): crashes with a divide overflow under uCDD where the bare card runs on to the game's own disk check (from the sweep's takes, read again; a row 22 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: divide overflow, divide error, disk protection, copy protection; hits: 26 in 15 documents (I386 10, HOSTCD 2, INTEL486_1995 2, 4031 1, DOC_OVERVIEW 1, EISA 1); 22 Dec 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by state, 3 of 3.
Cell: digpak x REALMODE, 17 games, 2 share this outcome on the pin and 1 on 0.9.5-a2; sierra-sci x REALMODE, 36 games, 3 share it on the pin and 2 on 0.9.5-a2, scope ISOLATED.
Read again 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): METLTECB left the cell sierra-sci x REALMODE with its extender read (CAND-109); on 0.9.5-a2 ULTIMA2 is now alone in it with this outcome (1 of 35, scope SINGLETON; ISOLATED before).
Affected: DOS_THNK/ULTIMA2 (Ultima II - Revenge of the Enchantress (1982)).
Controls: C0 as below; C1, the CD-only build, as C0 in 3 of 3 (8439670a-118 to -120, "WRONG DISK").
Observed: ULTIMA2 (plan b3894b8a): C0 b3894b8a-139 shows "ORIGIN / PROUDLY PRESENTS", then "WRONG DISK", and stops there, silent; pin b3894b8a-140 and a2 b3894b8a-141 end at the prompt under "Your program caused a divide overflow error. / If the problem persists, contact your program vendor.", silent, and no stored screen of theirs shows the title; 824f772f: reproduced on both builds (3 takes each).
How it came to be a row (the owner's decision of that day on the 03:07Z report, item 5): the sweep recorded the driver's takes RUNNING, because the message is in 40 columns, broken across two lines, and the reader of the time did not know it; the game was NO_CONTROL. The mended reader reads CRASH in all six takes; the first readings are kept beside it.
Expected: as on C0 (rule 1): "WRONG DISK" too. The game does not start on this bench without uCDD either, so nothing a player would hear or see is lost by this row; it is a difference the driver makes, no more.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ULTIMA2, SWP-P133-A2-ULTIMA2 (plan b3894b8a).
Hypothesis: none. The CD-only build does not crash it; that build has neither the resident audio nor the DPMI host, so the difference comes with one of the two (corrected 22 Dec 2026; before, "comes with the resident audio driver"). Evidence: emulator (plans b3894b8a, 824f772f and 8439670a), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): ULTIMA2 (98afa4fe-062) comes out better than at 32, as the control, no sound; stops with a divide overflow at 32; at 128 it goes on as the control does, to the game's own "WRONG DISK", and stands there silent; no sound of it is judged. The pin at 128 (d420f2ac-003): better than at 32: it goes on as the control does, where at 32 it stops with the error.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): at 32 it stops with the divide error 3 of 3; at 128 it goes on as the control does 3 of 3. The period decides it.

### CAND-171 A7 triage, ADVTIN (Adventures of Tintin, The - Prisoners of the Sun (1997)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: pin CANDIDATE_UCDD_HOSTLOAD by time, 3 of 3 (its sound differs too, 3 of 3); a2 CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: hmi-sos x DOS/4GW, 54 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-7, FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/ADVTIN (Adventures of Tintin, The - Prisoners of the Sun (1997)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: ADVTIN (plan cd5dead2): C0 cd5dead2-052 RUNNING, sound from 46.56 s; pin cd5dead2-053 RUNNING, sound from 62.02 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-003, ef6e74bc-004): READ_DIFFERS back 50 over 49; jumps 89 over 58 | READ_DIFFERS jumps 65 over 58 | READ_DIFFERS jumps 88 over 58; pieces of sound compared: 683, 681, 683; a2 cd5dead2-054 RUNNING, sound from 56.04 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-001, ef6e74bc-002): READ_DIFFERS back 61 over 49; jumps 77 over 58 | READ_DIFFERS back 63 over 49; jumps 73 over 58 | READ_DIFFERS back 62 over 49; jumps 81 over 58; pieces of sound compared: 832, 833, 832. 0.9.5-a3: PASS, its own take, the sound's shape not read.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-ADVTIN, SWP-P133-A2-ADVTIN (plan cd5dead2); two more takes of each build in block A7K.
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan cd5dead2 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on the pin it is a late start first: 15.46, 15.51 and 15.46 s after the control, the limit 10.79 s (a data disc, DOS/4GW, read from its own program), 3 of 3; its family there is FAM-7. Its sound differs on all three takes as before. On 0.9.5-a2 9.47 s, within 10.00 s: still a sound fault, FAM-38.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. ADVTIN on the pin, takes cd5dead2-053, ef6e74bc-003, ef6e74bc-004: steps back and jumps together 139, 102, 136; of them where the control repeats itself 128, 86, 102, where chance alone would give 70, 52, 63; of one 40 ms piece 6, 2, 2, the rest larger; the net shift at the window's end -0.00, +0.01, +0.00 s. The control against its own second take: 67 steps, 62 of them in its repeats. ADVTIN on 0.9.5-a2, takes cd5dead2-054, ef6e74bc-001, ef6e74bc-002: steps back and jumps together 138, 136, 143; of them where the control repeats itself 97, 83, 87, where chance alone would give 59, 63, 60; of one 40 ms piece 2, 0, 0, the rest larger; the net shift at the window's end +0.02, +0.04, +0.07 s. The control against its own second take: 67 steps, 62 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): ADVTIN on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: ADVTIN on 0.9.5-a2, three takes: 1 and 0, 0 and 0, 0 and 1 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 1 of ten cuts of 60 ms (still inside), 1 of ten cuts of 120 ms (still inside) and 1 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-172 A7 triage, BARONBAL (Baron Baldric - A Grave Adventure (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 4 share this outcome, scope ISOLATED.
Affected: DOS_ACT/BARONBAL (Baron Baldric - A Grave Adventure (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: BARONBAL (plan 6d5d7c39): C0 6d5d7c39-082 HANG, sound from 1.11 s; pin 6d5d7c39-083 HANG, sound from 1.21 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-007, ef6e74bc-008): READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93; pieces of sound compared: 14, 14, 13; a2 6d5d7c39-084 HANG, sound from 1.21 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-005, ef6e74bc-006): READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93 | READ_DIFFERS match 0.93; pieces of sound compared: 14, 14, 14. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-BARONBAL, SWP-P133-A2-BARONBAL (plan 6d5d7c39); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 6d5d7c39 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): BARONBAL (98afa4fe-065) cannot be set beside a take at 32, no control; its control waits at "press any key", so nothing can be judged; both takes wait there too, match 0.93 and 0.94.

### CAND-173 A7 triage, DUKE3D (Duke Nukem 3D (1996)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: apogee x DOS/4GW, 11 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-42 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DUKE3D (Duke Nukem 3D (1996)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: DUKE3D (plan b3894b8a): C0 b3894b8a-061 RUNNING, sound from 8.17 s; a2 b3894b8a-063 RUNNING, sound from 9.98 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-009, ef6e74bc-010): READ_DIFFERS gaps 8 over 5 | READ_DIFFERS gaps 6 over 5 | READ_DIFFERS gaps 6 over 5; pieces of sound compared: 958, 941, 954. The other build: the pin CANDIDATE_UCDD_LEVEL by level (FAM-1). 0.9.5-a3: PASS, its own take, the sound's shape not read.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-DUKE3D (plan b3894b8a); two more takes of each build in block A7K.
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan b3894b8a and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-174 A7 triage, FLY1984 (Fly (1984)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: UNKNOWN x REALMODE, 39 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-40 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/FLY1984 (Fly (1984)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: FLY1984 (plan e6399b69): C0 e6399b69-100 HANG, sound from 1.39 s; pin e6399b69-101 HANG, sound from 1.40 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-011, ef6e74bc-012): READ_DIFFERS match 0.89 | READ_DIFFERS match 0.88 | READ_DIFFERS match 0.80; pieces of sound compared: 8, 7, 8. The other build: 0.9.5-a2 NO_CONTROL.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-FLY1984 (plan e6399b69); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan e6399b69 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-175 A7 triage, GALACTIX (Galactix (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 4 share this outcome, scope ISOLATED.
Affected: DOS_ACT/GALACTIX (Galactix (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: GALACTIX (plan 6d5d7c39): C0 6d5d7c39-127 RUNNING, sound from 9.01 s; pin 6d5d7c39-128 RUNNING, sound from 9.08 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-015, ef6e74bc-016): READ_DIFFERS cover 0.74 | READ_DIFFERS cover 0.74 | READ_DIFFERS cover 0.74; pieces of sound compared: 49, 49, 49; a2 6d5d7c39-129 RUNNING, sound from 9.09 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-013, ef6e74bc-014): READ_DIFFERS cover 0.35 | READ_DIFFERS cover 0.35 | READ_DIFFERS cover 0.38; pieces of sound compared: 20, 20, 19. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-GALACTIX, SWP-P133-A2-GALACTIX (plan 6d5d7c39); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 6d5d7c39 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): GALACTIX (98afa4fe-064) gives the same answer as at 32 frames, SFX; both: cover 0.35.

### CAND-176 A7 triage, GREATESC (Great Escape, The (1987)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: UNKNOWN x REALMODE, 39 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-40 on the pin (by rule; the bench's reports/families.md).
Affected: DOS_ACT/GREATESC (Great Escape, The (1987)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: GREATESC (plan e6399b69): C0 e6399b69-106 RUNNING, sound from 1.32 s; pin e6399b69-107 RUNNING, sound from 1.34 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-019, ef6e74bc-020): READ_DIFFERS match 0.59 | READ_DIFFERS match 0.59 | READ_DIFFERS match 0.59; pieces of sound compared: 1289, 1297, 1306; a2 e6399b69-108 RUNNING, sound from 1.10 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-017, ef6e74bc-018): READ_DIFFERS match 0.12; speed 0.00 | READ_DIFFERS match 0.11; speed 0.00 | READ_DIFFERS match 0.12; speed 0.00; pieces of sound compared: 262, 251, 255. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-GREATESC, SWP-P133-A2-GREATESC (plan e6399b69); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan e6399b69 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): GREATESC (98afa4fe-049) gives the same answer as at 32 frames, SFX; match 0.12; speed 0.00; at 128: match 0.79.

### CAND-177 A7 triage, HERETICS (Heretic - Shadow of the Serpent Riders (1996)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: dmx x DOS/4GW, 8 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/HERETICS (Heretic - Shadow of the Serpent Riders (1996)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: HERETICS (plan cd5dead2): C0 cd5dead2-025 RUNNING, sound from 3.86 s; a2 cd5dead2-027 RUNNING, sound from 6.31 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-021, ef6e74bc-022): READ_DIFFERS match 0.76; back 19 over 16 | READ_DIFFERS match 0.79 | READ_DIFFERS match 0.76; pieces of sound compared: 716, 733, 726. The other build: the pin CANDIDATE_UCDD_LEVEL by level (FAM-1). 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-HERETICS (plan cd5dead2); two more takes of each build in block A7K.
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan cd5dead2 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): HERETICS (98afa4fe-052) gives the same answer as at 32 frames, SFX; match 0.76; at 128: match 0.75.

### CAND-178 A7 triage, MACH3 (Mach 3 (1987)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: UNKNOWN x UNKNOWN, 23 games, 2 share this outcome, scope ISOLATED.
Affected: DOS_ACT/MACH3 (Mach 3 (1987)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: MACH3 (plan b3894b8a): C0 b3894b8a-028 RUNNING, sound from 3.73 s; a2 b3894b8a-030 RUNNING, sound from 3.56 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-023, ef6e74bc-024): READ_DIFFERS match 0.70; speed 0.94; back 27 over 15 | READ_DIFFERS match 0.71; speed 0.90; back 26 over 15 | READ_DIFFERS match 0.71; speed 0.65; gaps 8 over 4; back 24 over 15; pieces of sound compared: 1224, 1230, 1226. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-MACH3 (plan b3894b8a); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan b3894b8a and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): MACH3 (98afa4fe-050) gives the same answer as at 32 frames, SFX; match 0.71; speed 0.96; gaps 11 over 4; back 25 over 15; at 128: match 0.80; gaps 6 over 4.

### CAND-179 A7 triage, PACIN-T (Pac-in-Time (1994)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-44 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/PACIN-T (Pac-in-Time (1994)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: PACIN-T (plan ebdee792): C0 ebdee792-016 RUNNING, sound from 1.54 s; a2 ebdee792-018 RUNNING, sound from 1.64 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-027, ef6e74bc-028): READ_DIFFERS speed 1.21; back 25 over 20; jumps 49 over 30 | READ_DIFFERS speed 1.19; back 31 over 20; jumps 54 over 30 | READ_DIFFERS speed 1.21; back 28 over 20; jumps 46 over 30; pieces of sound compared: 2028, 2021, 2025. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-PACIN-T (plan ebdee792); two more takes of each build in block A7K.
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan ebdee792 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: PACIN-T's music is not slow by ear (the bench, 0.9.5-a2: it takes 1.19 to 1.21 times as long, about a sixth slow; the kit's question said a seventh). By ear alone: nothing measured it.

### CAND-180 A7 triage, THESMURF (Smurfs, The (1996)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOSTLOAD by time, pin 3 of 3 (its sound differs too, 3 of 3); a2 CANDIDATE_UCDD_SFX by wave, 3 of 3.
Cell: hmi-sos x DOS/4GW, 54 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-7, FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/THESMURF (Smurfs, The (1996)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: THESMURF (plan cd5dead2): C0 cd5dead2-082 RUNNING, sound from 48.84 s; pin cd5dead2-083 RUNNING, sound from 60.06 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-029, ef6e74bc-030): READ_DIFFERS back 37 over 21; jumps 55 over 36 | READ_DIFFERS back 36 over 21; jumps 49 over 36 | READ_DIFFERS back 34 over 21; jumps 50 over 36; pieces of sound compared: 732, 732, 731. The other build: 0.9.5-a2 PASS.
Expected: as on C0 (rule 1).
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 5): THESMURF on 0.9.5-a2 passed on state, sound, level and time; its sound differed on one take and was counted; with two further takes it is CANDIDATE_UCDD_SFX by wave (FAM-38): reproduced, 3 of 3 (the sweep's pair first, then d39077e5-029, d39077e5-030): READ_DIFFERS back 108 over 21; jumps 127 over 36 | READ_DIFFERS back 115 over 21; jumps 126 over 36 | READ_DIFFERS back 112 over 21; jumps 124 over 36. 0.9.5-a3: CANDIDATE_UCDD_SFX, carried from 0.9.5-a2. The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-053 and d39077e5-054): steps back 10, jumps 17, gaps 0 and steps back 4, jumps 12, gaps 0. By the same limits both takes read as the bare card: the steps are not there without the virtual sound card and the host. That build is the pin's source: it does not say where 0.9.5-a2's own come from. The steps on 0.9.5-a2: steps back and jumps together 235, 241 and 236; of them where the control repeats itself 46, 42 and 40, where chance alone would give 17, 16 and 15; the net shift at the window's end -0.013, -0.007 and 0.009 s; the control against its own second take: 17, of them 12, its net shift 0.0 s.
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-THESMURF (plan cd5dead2); two more takes of the pin in block A7K; two of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan cd5dead2, block A7K's and plan d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Read again 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): on the pin it is a late start first: 11.22, 11.20 and 11.23 s after the control, the limit 10.79 s (a data disc, DOS/4GW, read from its own program), 3 of 3; its family FAM-7 (FAM-36 before). Its sound differs on all three takes as before. On 0.9.5-a2 4.26 s, within 10.00 s.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. THESMURF on the pin, takes cd5dead2-083, ef6e74bc-029, ef6e74bc-030: steps back and jumps together 92, 85, 84; of them where the control repeats itself 23, 19, 17, where chance alone would give 5, 3, 4; of one 40 ms piece 4, 2, 4, the rest larger; the net shift at the window's end -0.01, -0.25, -0.03 s. The control against its own second take: 17 steps, 12 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): THESMURF on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: THESMURF on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 1 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 40, 47, 48; planted in one of these takes, the count finds 0 of ten cuts of 60 ms (still inside), 0 of ten cuts of 120 ms (still inside) and 0 of ten repeats of 120 ms (still inside). Inside the allowance does not show that there is no step.

### CAND-181 A7 triage, TNFSSE (Need for Speed, The - Special Edition (1996)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 2 of 3.
Cell: own-code x DOS/4GW, 30 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-42 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/TNFSSE (Need for Speed, The - Special Edition (1996)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: TNFSSE (plan acca1005): C0 acca1005-091 RUNNING, sound from 4.85 s; a2 acca1005-093 RUNNING, sound from 6.78 s; wave reproduced, 2 of 3 (the sweep's pair first, then ef6e74bc-031, ef6e74bc-032): READ_DIFFERS gaps 3 over 2 | READ_SAME | READ_DIFFERS gaps 4 over 2; pieces of sound compared: 1370, 1360, 1598. The other build: the pin CANDIDATE_UCDD_LEVEL by level (FAM-1). 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-TNFSSE (plan acca1005); two more takes of each build in block A7K.
Where it comes from: a pass on state, sound, level and time since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan acca1005 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-182 A7 triage, TRAFFICD (Traffic Department 2192 (1994)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 2 of 3.
Cell: own-code x REALMODE, 147 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-43 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/TRAFFICD (Traffic Department 2192 (1994)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: TRAFFICD (plan ebdee792): C0 ebdee792-049 RUNNING, sound from 2.59 s; a2 ebdee792-051 RUNNING, sound from 2.68 s; wave reproduced, 2 of 3 (the sweep's pair first, then ef6e74bc-033, ef6e74bc-034): READ_DIFFERS match 0.94; gaps 6 over 2 | READ_SAME | READ_DIFFERS match 0.94; pieces of sound compared: 214, 213, 214. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-TRAFFICD (plan ebdee792); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan ebdee792 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-183 A7 triage, WIZBALL (Wizball (1987)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: NONE x REALMODE, 137 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-45 on the pin, FAM-39 on 0.9.5-a2 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/WIZBALL (Wizball (1987)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: WIZBALL (plan a86ada3a): C0 a86ada3a-145 RUNNING, sound from 1.49 s; pin a86ada3a-146 RUNNING, sound from 1.51 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-037, ef6e74bc-038): READ_DIFFERS speed 0.93 | READ_DIFFERS speed 0.96 | READ_DIFFERS speed 0.80; pieces of sound compared: 95, 96, 96; a2 a86ada3a-147 RUNNING, sound from 1.29 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-035, ef6e74bc-036): READ_DIFFERS match 0.87 | READ_DIFFERS speed 0.89 | READ_DIFFERS match 0.91; speed 0.86; pieces of sound compared: 87, 95, 91. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-WIZBALL, SWP-P133-A2-WIZBALL (plan a86ada3a); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan a86ada3a and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-184 A7 triage, DUMAST1 (Dungeon Master (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: UNKNOWN x UNKNOWN, 23 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/DUMAST1 (Dungeon Master (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: DUMAST1 (plan b3894b8a): C0 b3894b8a-046 RUNNING, sound from 1.18 s; pin b3894b8a-047 RUNNING, sound from 1.26 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-041, ef6e74bc-042): READ_DIFFERS match 0.63; speed 0.82; back 95 over 15; jumps 63 over 25 | READ_DIFFERS match 0.64; speed 0.82; gaps 3 over 2; back 82 over 15; jumps 52 over 25 | READ_DIFFERS match 0.62; back 87 over 15; jumps 55 over 25; pieces of sound compared: 1250, 1267, 1232; a2 b3894b8a-048 RUNNING, sound from 1.26 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-039, ef6e74bc-040): READ_DIFFERS match 0.83; speed 1.03; back 16 over 15 | READ_DIFFERS match 0.83 | READ_DIFFERS match 0.83; pieces of sound compared: 1661, 1655, 1640. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DUMAST1, SWP-P133-A2-DUMAST1 (plan b3894b8a); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan b3894b8a and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): DUMAST1 (98afa4fe-051) gives the same answer as at 32 frames, SFX; match 0.83; speed 1.03; at 128: match 0.20; speed 1.03.

### CAND-185 A7 triage, KQ2 (King's Quest II - Romancing the Throne (1987)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 2 of 3.
Cell: sierra-sci x REALMODE, 35 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-45 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/KQ2 (King's Quest II - Romancing the Throne (1987)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: KQ2 (plan 5f654686): C0 5f654686-022 RUNNING, sound from 1.49 s; pin 5f654686-023 RUNNING, sound from 1.55 s; wave reproduced, 2 of 3 (the sweep's pair first, then e51ec1c1-001, e51ec1c1-002): READ_DIFFERS speed 0.96 | READ_DIFFERS speed 0.96 | READ_SAME; pieces of sound compared: 1614, 1624, 1614. The other build: 0.9.5-a2 PASS.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-KQ2 (plan 5f654686); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 5f654686 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-186 A7 triage, MAGCAND1 (Magic Candle, The (1989)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: sierra-sci x REALMODE, 35 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-39 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/MAGCAND1 (Magic Candle, The (1989)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: MAGCAND1 (plan 5f654686): C0 5f654686-043 HANG, sound from 1.19 s; a2 5f654686-045 HANG, sound from 1.36 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-049, ef6e74bc-050): READ_DIFFERS match 0.88 | READ_DIFFERS match 0.73 | READ_DIFFERS match 0.73; pieces of sound compared: 23, 19, 19. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-MAGCAND1 (plan 5f654686); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 5f654686 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-187 A7 triage, SIDALS (Sid and Al's Incredible Toons (1993)): its sound under uCDD differed from the bare card's on one take of three, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_SFX by wave, pin 1 of 3.
Cell: sierra-sci x REALMODE, 35 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/SIDALS (Sid and Al's Incredible Toons (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: SIDALS (plan 5f654686): C0 5f654686-067 RUNNING, sound from 3.18 s; pin 5f654686-068 RUNNING, sound from 3.30 s; wave not reproduced, 1 of 3 (the sweep's pair first, then ef6e74bc-053, ef6e74bc-054): READ_DIFFERS speed 0.93 | READ_SAME | READ_SAME; pieces of sound compared: 926, 923, 926. The other build: 0.9.5-a2 PASS.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SIDALS (plan 5f654686); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 5f654686 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-188 A7 triage, SMRAILTD (Sid Meier's Railroad Tycoon Deluxe (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-39 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/SMRAILTD (Sid Meier's Railroad Tycoon Deluxe (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: SMRAILTD (plan 0978ab15): C0 0978ab15-034 RUNNING, sound from 5.04 s; a2 0978ab15-036 RUNNING, sound from 1.40 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-057, ef6e74bc-058): READ_DIFFERS match 0.84 | READ_DIFFERS match 0.87 | READ_DIFFERS match 0.92; pieces of sound compared: 21, 20, 22. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SMRAILTD (plan 0978ab15); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 0978ab15 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-189 A7 triage, SQ1 (Space Quest I - The Sarien Encounter (1986)): its sound under uCDD differed from the bare card's on one take of three, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_SFX by wave, a2 1 of 3.
Cell: sierra-sci x UNKNOWN, 12 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/SQ1 (Space Quest I - The Sarien Encounter (1986)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: SQ1 (plan 5f654686): C0 5f654686-103 RUNNING, sound from 1.99 s; a2 5f654686-105 RUNNING, sound from 2.06 s; wave not reproduced, 1 of 3 (the sweep's pair first, then e51ec1c1-003, e51ec1c1-004): READ_DIFFERS speed 1.03 | READ_SAME | READ_SAME; pieces of sound compared: 2019, 2008, 2010. The other build: the pin PASS. 0.9.5-a3: FLAKY_CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SQ1 (plan 5f654686); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 5f654686 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SQ1 (98afa4fe-055) gives the same answer as at 32 frames, SFX; both: speed 0.97.

### CAND-190 A7 triage, STARCON2 (Star Control II (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 4 share this outcome, scope ISOLATED.
Family (item 5): FAM-43 on 0.9.5-a2 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/STARCON2 (Star Control II (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: STARCON2 (plan 0978ab15): C0 0978ab15-040 RUNNING, sound from 8.11 s; pin 0978ab15-041 RUNNING, sound from 8.23 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-063, ef6e74bc-064): READ_DIFFERS match 0.83; speed 1.05; gaps 6 over 2 | READ_DIFFERS match 0.84; speed 1.03; gaps 7 over 2 | READ_DIFFERS match 0.83; gaps 6 over 2; pieces of sound compared: 1195, 1222, 1209; a2 0978ab15-042 RUNNING, sound from 8.23 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-061, ef6e74bc-062): READ_DIFFERS match 0.84; gaps 5 over 2 | READ_DIFFERS match 0.84; gaps 5 over 2 | READ_DIFFERS match 0.84; gaps 5 over 2; pieces of sound compared: 1208, 1201, 1217. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-STARCON2, SWP-P133-A2-STARCON2 (plan 0978ab15); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 0978ab15 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-191 A7 triage, SWORDOFA (Sword of Aragon (1989)): its sound under uCDD differed from the bare card's on one take of three, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: FLAKY_CANDIDATE_UCDD_SFX by wave, a2 1 of 3.
Cell: own-code x REALMODE, 147 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/SWORDOFA (Sword of Aragon (1989)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: SWORDOFA (plan 0978ab15): C0 0978ab15-052 HANG, sound from 1.07 s; a2 0978ab15-054 HANG, sound from 1.11 s; wave not reproduced, 1 of 3 (the sweep's pair first, then ef6e74bc-065, ef6e74bc-066): READ_DIFFERS speed 0.93 | READ_SAME | READ_SAME; pieces of sound compared: 182, 182, 182. The other build: the pin PASS. 0.9.5-a3: FLAKY_CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-SWORDOFA (plan 0978ab15); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 0978ab15 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SWORDOFA (98afa4fe-054) comes out worse than at 32, SFX; speed 1.07 at 128, as the control at 32. Not settled: over five builds its speed is 7 percent off in 3 takes of 7, twice fast (0.93: a2, the pin at 128) and once slow (1.07; the check's speed is time, above 1.00 is slower). The pin at 128 (d420f2ac-004): speed 0.93, as the control at 32; not settled, as for 0.9.5-a4.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): its speed at 32 is 1.00, 0.96, 1.00 and at 128 1.07, 1.00, 0.93: it varies from take to take at both, and the period does not decide it.

### CAND-192 A7 triage, TINCM1 (Incredible Machine, The (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 25 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 7 share this outcome, scope ISOLATED.
Family (item 5): FAM-41 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/TINCM1 (Incredible Machine, The (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 not run.
Observed: TINCM1 (plan 0978ab15): C0 0978ab15-058 RUNNING, sound from 5.22 s; a2 0978ab15-060 RUNNING, sound from 5.37 s; wave reproduced, 3 of 3 (the sweep's pair first, then ef6e74bc-067, ef6e74bc-068): READ_DIFFERS cover 0.84; gaps 6 over 2 | READ_DIFFERS gaps 3 over 2 | READ_DIFFERS cover 0.84; gaps 6 over 2; pieces of sound compared: 97, 99, 99. The other build: the pin PASS. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-TINCM1 (plan 0978ab15); two more takes of each build in block A7K.
Where it comes from: a pass on state and sound since the sweep; its pair was first compared on 23 Dec 2026 (question 85) and read against the game's own second control, with two further takes, on 24 and 25 Dec (question 86.1 (c)). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plan 0978ab15 and block A7K's), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-193 A7 triage, SPIROU (Spirou (1996)): its first sound comes later than the bare card's, over its limit (a pass until its limit was its extender's; a row 26 Dec 2026; open; the pin only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOSTLOAD by time, pin 1 of 1.
Cell: hmi-sos x DOS/4GW, 54 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-7 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/SPIROU (Spirou (1996)).
Controls: C0 as below, the game's own A6 take; C1 not run.
Observed: SPIROU (plan cd5dead2): C0 cd5dead2-076, pin cd5dead2-077, the first sound 11.45 s after C0's by the alignment. 0.9.5-a2: 4.32 s, a pass.
Its limit: 10.79 s, a data disc under DOS/4GW, read from the game's own program (extender_read.csv).
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-SPIROU (plan cd5dead2).
Where it comes from: a pass since the sweep; the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build. One take, so grade 1: no further take is made for it by that decision.
Hypothesis: none. Evidence: emulator (plan cd5dead2), dynarec off; one emulator. Hardware: UNCONFIRMED.


### CAND-194 A7 triage, RAVAGER (Dark Sun II - Wake of the Ravager (1994)): its first sound comes later than the bare card's, over its limit (a pass until its limit was its extender's; a row 26 Dec 2026; open; 0.9.5-a2 only)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_HOSTLOAD by time, a2 1 of 1.
Cell: miles x REALMODE, 31 games, 1 shares this outcome, scope SINGLETON.
Family (item 5): FAM-17 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/RAVAGER (Dark Sun II - Wake of the Ravager (1994)).
Controls: C0 as below, the game's own A6 take; C1 not run.
Observed: RAVAGER (plan c7cfcb37): C0 c7cfcb37-010, sound from 4.0 s; a2 c7cfcb37-012, sound from 8.77 s, 4.77 s later. The pin: a pass. 0.9.5-a3: not taken, carried from a2.
Its limit: 3.77 s, a disc with CD-audio tracks in real mode: DSUN.EXE is itself the game, with no extender in it (read by hand, since the reading tool could not say).
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-RAVAGER (plan c7cfcb37).
Where it comes from: a pass since the sweep; the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build. One take, so grade 1: no further take is made for it by that decision.
Hypothesis: none. Evidence: emulator (plan c7cfcb37), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 (30 Dec 2026; item 4 of the owner's decision of 29 Dec 2026; emulator, dynarec off): 3.61, 3.61 and 3.62 s late in three takes (b592f64e-052, 6096673c-003 and -004), within a2's limit of 3.77 s by 0.15 s, where a2's one take is 4.77 s late. The pin is 4.60 s late (c7cfcb37-011) and passes on its own limit, 5.67 s. Why is not known. By reading, two of a4's four changes cannot do it, the memory answer and the CD refill; the other two (the rotating EOI, the direction flag) act only if the game writes that command or traps with the flag set, which was not looked at. This game runs in real mode with no DPMI client, and there a4's change to the CD refill (94c0cee: none asked above the cancel level) alters nothing, since the sound interrupt refills by itself only when the queue is urgent, in both builds (a4's src/audio/sb16.asm, .refill_ready to .host_checked). a2 was not taken again, so a chance difference in its one take is not ruled out. (Rule 7, the first wording, corrected the same day: "The likely cause, by reading: a4 refills its CD buffer as the releases before 0.9.4 did.")
0.9.5-a2 twice more (30 Dec 2026; item 7 c of the owner's decision of that day; plans 886a1d56 and d420f2ac, emulator, dynarec off): RAVAGER's first sound comes 3.62 s late in both (886a1d56-011, d420f2ac-006), within the 3.77 s; the first take's 4.77 s was not repeated, so a2 is over in 1 take of 3 and a4 (at 32 frames) in none of 3, each at 3.61 or 3.62 s. Neither better nor worse on a4: the difference was one take. By the 2-of-3 rule this is no reproduced fault on a2; the sorting's table is not made again for it and still counts it.

### CAND-195 A7 triage, DOOM (DOOM (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 2 of 3.
Cell: dmx x DOS/4GW, 8 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/DOOM (DOOM (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: DOOM (plan 310ed652): C0 310ed652-010 RUNNING, sound from 3.76 s; a2 310ed652-012 RUNNING, sound from 6.04 s; wave reproduced, 2 of 3 (the sweep's pair first, then d39077e5-017, d39077e5-018): READ_DIFFERS back 20 over 15 | READ_SAME | READ_DIFFERS back 16 over 15. The other build: the pin CANDIDATE_UCDD_LEVEL by level; its sound was not compared. 0.9.5-a3: PASS, its own take, the sound's shape not compared.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-043 and d39077e5-044): steps back 11, jumps 9, gaps 0 and steps back 3, jumps 3, gaps 0. Both takes are within the limits, but the first has 11 steps back where the bare card has none against itself, and one of 0.9.5-a2's three takes, with 12, is within them too: for this game the CD-only takes settle nothing.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 42, 31 and 36; of them where the control repeats itself 3, 1 and 0, where chance alone would give 0, 0 and 0; the net shift at the window's end -9.622, -0.383 and -0.435 s; the control against its own second take: 0, of them 0, its net shift -0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-DOOM (plan 310ed652); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state, sound, level and time since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 310ed652 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): DOOM on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: DOOM on 0.9.5-a2, three takes: 0 and 0, 0 and 1, 0 and 1 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 10, 7, 7; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 2 of ten cuts of 120 ms (over the allowance) and 0 of ten repeats of 120 ms (still inside). Inside the allowance does not show that there is no step.

### CAND-196 A7 triage, EPIC (Epic (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; both builds)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3, a2 3 of 3.
Cell: creative x REALMODE, 22 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_ACT/EPIC (Epic (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: EPIC (plan b3894b8a): C0 b3894b8a-073 RUNNING, sound from 4.80 s; pin b3894b8a-074 RUNNING, sound from 4.89 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-021, d39077e5-022): READ_DIFFERS back 153 over 39; jumps 197 over 49 | READ_DIFFERS back 136 over 39; jumps 178 over 49 | READ_DIFFERS back 233 over 39; jumps 251 over 49; a2 b3894b8a-075 RUNNING, sound from 4.89 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-019, d39077e5-020): READ_DIFFERS back 199 over 39; jumps 240 over 49 | READ_DIFFERS back 227 over 39; jumps 250 over 49 | READ_DIFFERS back 187 over 39; jumps 236 over 49. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-045 and d39077e5-046): steps back 212, jumps 268, gaps 0 and steps back 235, jumps 259, gaps 0. By the same limits both takes differ from the bare card (back 212 over 39; jumps 268 over 49; back 235 over 39; jumps 259 over 49): steps are there without the virtual sound card and the host too. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 350, 314 and 484; of them where the control repeats itself 53, 49 and 42, where chance alone would give 23, 17 and 24; the net shift at the window's end 0.038, 0.008 and -12.212 s; the control against its own second take: 48, of them 19, its net shift -2.105 s; 0.9.5-a2, steps back and jumps together 439, 477 and 423; of them where the control repeats itself 56, 54 and 59, where chance alone would give 23, 23 and 22; the net shift at the window's end -4.773, 0.177 and 0.096 s; the control against its own second take: 48, of them 19, its net shift -2.105 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-EPIC, SWP-P133-A2-EPIC (plan b3894b8a); two more takes of each build and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans b3894b8a and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): EPIC on the pin and EPIC on 0.9.5-a2 rest on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: EPIC on the pin, three takes: 0 and 0, 0 and 0, 0 and 1 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 1, 1, 14; planted in one of these takes, the count finds 3 of ten cuts of 60 ms (over the allowance), 2 of ten cuts of 120 ms (over the allowance) and 1 of ten repeats of 120 ms (still inside). EPIC on 0.9.5-a2, three takes: 0 and 1, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 10, 10, 10; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 3 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): EPIC (98afa4fe-066) gives the same answer as at 32 frames, SFX; back 203 over 39; on 230 over 49; at 128: back 259 over 39; on 281 over 49.

### CAND-197 A7 triage, GHOSTBU2 (Ghostbusters II (1989)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: others x REALMODE, 22 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/GHOSTBU2 (Ghostbusters II (1989)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: GHOSTBU2 (plan 310ed652): C0 310ed652-055 RUNNING, sound from 1.59 s; a2 310ed652-057 RUNNING, sound from 1.17 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-023, d39077e5-024): READ_DIFFERS back 80 over 24; jumps 93 over 40 | READ_DIFFERS back 86 over 24; jumps 98 over 40 | READ_DIFFERS back 89 over 24; jumps 87 over 40. The other build: the pin PASS; its one take reads as the bare card's (steps back 16, jumps 24). 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-047 and d39077e5-048): steps back 93, jumps 99, gaps 0 and steps back 90, jumps 87, gaps 0. By the same limits both takes differ from the bare card (back 93 over 24; jumps 99 over 40; back 90 over 24; jumps 87 over 40): steps are there without the virtual sound card and the host too. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 173, 184 and 176; of them where the control repeats itself 36, 26 and 12, where chance alone would give 14, 20 and 8; the net shift at the window's end 0.333, 0.03 and -0.742 s; the control against its own second take: 24, of them 14, its net shift -0.084 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-GHOSTBU2 (plan 310ed652); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 310ed652 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): GHOSTBU2 on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: GHOSTBU2 on 0.9.5-a2, three takes: 0 and 0, 1 and 1, 1 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 0, 3, 2; planted in one of these takes, the count finds 7 of ten cuts of 60 ms (over the allowance), 8 of ten cuts of 120 ms (over the allowance) and 9 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-198 A7 triage, IRONASSA (Iron Assault (1995)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: own-code x REALMODE, 147 games, 8 share this outcome, scope ISOLATED.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/IRONASSA (Iron Assault (1995)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: IRONASSA (plan acca1005): C0 acca1005-079 RUNNING, sound from 4.79 s; a2 acca1005-081 RUNNING, sound from 5.01 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-025, d39077e5-026): READ_DIFFERS back 317 over 44; jumps 402 over 55 | READ_DIFFERS back 78 over 44; jumps 87 over 55 | READ_DIFFERS back 314 over 44; jumps 383 over 55. The other build: the pin PASS; its one take differs too (back 275 over 44; jumps 296 over 55), counted, not taken again. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-049 and d39077e5-050): steps back 371, jumps 430, gaps 0 and steps back 373, jumps 421, gaps 0. By the same limits both takes differ from the bare card (back 371 over 44; jumps 430 over 55; back 373 over 44; jumps 421 over 55): steps are there without the virtual sound card and the host too. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 709, 165 and 697; of them where the control repeats itself 321, 113 and 323, where chance alone would give 105, 36 and 104; the net shift at the window's end -0.0, 0.0 and 0.004 s; the control against its own second take: 59, of them 47, its net shift 0.0 s; the first take is 719 in the stored comparison, 709 in this recount.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-IRONASSA (plan acca1005); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state, sound, level and time since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans acca1005 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): IRONASSA on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: IRONASSA on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 1 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 22, 0, 21; planted in one of these takes, the count finds 1 of ten cuts of 60 ms (still inside), 2 of ten cuts of 120 ms (over the allowance) and 1 of ten repeats of 120 ms (still inside). Inside the allowance does not show that there is no step.

### CAND-199 A7 triage, LETHALWE (Lethal Weapon (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 2 of 3.
Cell: own-code x REALMODE, 147 games, 5 share this outcome, scope ISOLATED.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/LETHALWE (Lethal Weapon (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: LETHALWE (plan 6d5d7c39): C0 6d5d7c39-145 RUNNING, sound from 8.72 s; pin 6d5d7c39-146 RUNNING, sound from 8.76 s; wave reproduced, 2 of 3 (the sweep's pair first, then d39077e5-001, d39077e5-002): READ_DIFFERS back 145 over 15; jumps 186 over 25 | READ_SAME | READ_DIFFERS back 32 over 15; jumps 77 over 25. The other build: 0.9.5-a2 PASS; its one take differs too (back 37 over 15; jumps 76 over 25), counted, not taken again.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-009 and d39077e5-010): steps back 130, jumps 167, gaps 0 and steps back 124, jumps 164, gaps 0. By the same limits both takes differ from the bare card (back 130 over 15; jumps 167 over 25; back 124 over 15; jumps 164 over 25): steps are there without the virtual sound card and the host too.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 331, 18 and 109; of them where the control repeats itself 46, 7 and 27, where chance alone would give 6, 1 and 4; the net shift at the window's end -0.0, -0.0 and 0.0 s; the control against its own second take: 0, of them 0, its net shift 0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-LETHALWE (plan 6d5d7c39); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 6d5d7c39 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: LETHALWE sounds the same with and without the pin (runs 8 and 26). Its keyboard is dead in both.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): LETHALWE on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: LETHALWE on the pin, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 6 of ten cuts of 60 ms (over the allowance), 6 of ten cuts of 120 ms (over the allowance) and 7 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): LETHALWE (98afa4fe-027) gives the same answer as at 32 frames, SFX; a4 not taken at 32. a2 passes in the tables, but its take has the same steps (back 37, on 76; at 128 back 30, on 71).

### CAND-200 A7 triage, PPERSIA2 (Prince of Persia 2 - The Shadow and The Flame (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: others x REALMODE, 22 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/PPERSIA2 (Prince of Persia 2 - The Shadow and The Flame (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: PPERSIA2 (plan 310ed652): C0 310ed652-061 RUNNING, sound from 1.26 s; pin 310ed652-062 RUNNING, sound from 1.33 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-027, d39077e5-028): READ_DIFFERS back 109 over 32; jumps 155 over 46 | READ_DIFFERS back 102 over 32; jumps 152 over 46 | READ_DIFFERS back 115 over 32; jumps 173 over 46. The other build: 0.9.5-a2 PASS; its one take differs too (back 81 over 32; jumps 128 over 46), counted, not taken again.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-051 and d39077e5-052): steps back 37, jumps 47, gaps 0 and steps back 37, jumps 47, gaps 0. Both takes are over the limits by a little (back 37 over 32; jumps 47 over 46): about a third of the pin's steps are there without the virtual sound card and the host.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 264, 254 and 288; of them where the control repeats itself 73, 82 and 94, where chance alone would give 26, 29 and 30; the net shift at the window's end -0.253, -0.282 and -0.265 s; the control against its own second take: 38, of them 17, its net shift 0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PPERSIA2 (plan 310ed652); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 310ed652 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): PPERSIA2 on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: PPERSIA2 on the pin, three takes: 1 and 2, 0 and 3, 0 and 3 steps back and on, over the allowance in two of them (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 37, 39, 31; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 2 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step. Of the six counted steps of PPERSIA2 on the pin (the two takes over) five end at the take's one place: what comes just before lies up to 0.33 s early, once at the same moment (22.0 s) in both; the sixth (8.3 s) leaves it by 60 ms.

### CAND-201 A7 triage, VINYLGOD (Vinyl Goddess from Mars (1995)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: NONE x REALMODE, 137 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_ACT/VINYLGOD (Vinyl Goddess from Mars (1995)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: VINYLGOD (plan a86ada3a): C0 a86ada3a-136 RUNNING, sound from 1.18 s; a2 a86ada3a-138 RUNNING, sound from 1.27 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-031, d39077e5-032): READ_DIFFERS back 170 over 15; jumps 270 over 25 | READ_DIFFERS back 131 over 15; jumps 223 over 25 | READ_DIFFERS back 111 over 15; jumps 204 over 25. The other build: the pin PASS; its one take differs too (back 47 over 15; jumps 87 over 25), counted, not taken again. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-055 and d39077e5-056): steps back 141, jumps 203, gaps 0 and steps back 118, jumps 226, gaps 0. By the same limits both takes differ from the bare card (back 141 over 15; jumps 203 over 25; back 118 over 15; jumps 226 over 25): steps are there without the virtual sound card and the host too. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 440, 354 and 315; of them where the control repeats itself 37, 59 and 61, where chance alone would give 11, 12 and 11; the net shift at the window's end 0.01, -0.029 and -0.0 s; the control against its own second take: 0, of them 0, its net shift 0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-VINYLGOD (plan a86ada3a); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans a86ada3a and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): VINYLGOD on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: VINYLGOD on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 5 of ten cuts of 60 ms (over the allowance), 6 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-202 A7 triage, AMBSORI (Ambush at Sorinor (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: digpak x REALMODE, 17 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/AMBSORI (Ambush at Sorinor (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: AMBSORI (plan b3894b8a): C0 b3894b8a-130 RUNNING, sound from 4.74 s; a2 b3894b8a-132 RUNNING, sound from 5.06 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-003, d39077e5-004): READ_DIFFERS back 45 over 15; jumps 123 over 27 | READ_DIFFERS back 77 over 15; jumps 104 over 27 | READ_DIFFERS back 18 over 15; jumps 39 over 27. The other build: the pin PASS; its one take reads as the bare card's (steps back 0, jumps 1). 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-011 and d39077e5-012): steps back 1, jumps 1, gaps 0 and steps back 2, jumps 3, gaps 0. By the same limits both takes read as the bare card: the steps are not there without the virtual sound card and the host. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 168, 181 and 57; of them where the control repeats itself 24, 12 and 22, where chance alone would give 12, 6 and 4; the net shift at the window's end -0.0, -28.929 and -0.0 s; the control against its own second take: 2, of them 1, its net shift -28.932 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-AMBSORI (plan b3894b8a); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans b3894b8a and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen: no jumps heard in AMBSORI. Its intro runs too fast here with and without a driver.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): AMBSORI on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: AMBSORI on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 0, 7, 0; planted in one of these takes, the count finds 7 of ten cuts of 60 ms (over the allowance), 7 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-203 A7 triage, DRAGONLO (Dragon Lord (1990)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: NONE x REALMODE, 137 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/DRAGONLO (Dragon Lord (1990)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: DRAGONLO (plan 76a89c63): C0 76a89c63-052 RUNNING, sound from 27.47 s; pin 76a89c63-053 RUNNING, sound from 27.48 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-033, d39077e5-034): READ_DIFFERS back 155 over 48; jumps 184 over 58 | READ_DIFFERS back 175 over 48; jumps 199 over 58 | READ_DIFFERS back 162 over 48; jumps 189 over 58. The other build: 0.9.5-a2 PASS; its one take differs too (back 185 over 48; jumps 208 over 58), counted, not taken again.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-057 and d39077e5-058): steps back 38, jumps 38, gaps 0 and steps back 27, jumps 26, gaps 0. By the same limits both takes read as the bare card: the steps are not there without the virtual sound card and the host.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 339, 374 and 351; of them where the control repeats itself 142, 192 and 181, where chance alone would give 43, 51 and 48; the net shift at the window's end 0.034, -0.012 and -0.07 s; the control against its own second take: 66, of them 51, its net shift 0.003 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-DRAGONLO (plan 76a89c63); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 76a89c63 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): DRAGONLO on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: DRAGONLO on the pin, three takes: 1 and 0, 1 and 0, 1 and 1 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 3 of ten cuts of 120 ms (over the allowance) and 5 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-204 A7 triage, LEATHERG (Leather Goddesses of Phobos 2 (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: UNKNOWN x REALMODE, 39 games, 2 share this outcome, scope ISOLATED.
Affected: DOS_THNK/LEATHERG (Leather Goddesses of Phobos 2 (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: LEATHERG (plan e6399b69): C0 e6399b69-142 RUNNING, sound from 27.39 s; a2 e6399b69-144 RUNNING, sound from 27.77 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-035, d39077e5-036): READ_DIFFERS gaps 8 over 2; back 33 over 15; jumps 42 over 25 | READ_DIFFERS gaps 7 over 2; back 35 over 15; jumps 51 over 25 | READ_DIFFERS gaps 8 over 2; back 43 over 15; jumps 62 over 25. The other build: the pin PASS; its one take differs too (gaps 8 over 2; back 18 over 15), counted, not taken again. 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-059 and d39077e5-060): steps back 14, jumps 36, gaps 0 and steps back 23, jumps 46, gaps 0. By the same limits both takes differ from the bare card by their steps (jumps 36 over 25; back 23 over 15; jumps 46 over 25); the gaps are not there. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 75, 86 and 105; of them where the control repeats itself 21, 24 and 33, where chance alone would give 8, 7 and 8; the net shift at the window's end -16.087, -18.244 and -16.736 s; the control against its own second take: 0, of them 0, its net shift -0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-LEATHERG (plan e6399b69); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans e6399b69 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): LEATHERG (98afa4fe-048) gives the same answer as at 32 frames, SFX; gaps 8 over 2; back 28 over 15; on 47 over 25; at 128: gaps 5 over 2; back 61 over 15; on 78 over 25.

### CAND-205 A7 triage, LEMM2 (Lemmings 2 - The Tribes (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; 0.9.5-a2 only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, a2 3 of 3.
Cell: miles x UNKNOWN, 6 games, 1 share this outcome, scope SINGLETON.
Family (item 5): FAM-38 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/LEMM2 (Lemmings 2 - The Tribes (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: LEMM2 (plan 310ed652): C0 310ed652-034 RUNNING, sound from 1.92 s; a2 310ed652-036 RUNNING, sound from 2.19 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-005, d39077e5-006): READ_DIFFERS back 46 over 15; jumps 65 over 25 | READ_DIFFERS back 37 over 15; jumps 70 over 25 | READ_DIFFERS back 44 over 15; jumps 70 over 25. The other build: the pin PASS; its one take reads as the bare card's (steps back 14, jumps 13). 0.9.5-a3: CANDIDATE_UCDD_SFX by wave, carried from 0.9.5-a2, no take of its own.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-013 and d39077e5-014): steps back 21, jumps 27, gaps 0 and steps back 37, jumps 66, gaps 0. By the same limits both takes differ from the bare card (back 21 over 15; jumps 27 over 25; back 37 over 15; jumps 66 over 25): steps are there without the virtual sound card and the host too. That build is the pin's source: it does not say where 0.9.5-a2's own come from.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): 0.9.5-a2, steps back and jumps together 111, 107 and 114; of them where the control repeats itself 7, 5 and 8, where chance alone would give 1, 2 and 1; the net shift at the window's end 0.0, -1.262 and -1.013 s; the control against its own second take: 0, of them 0, its net shift 0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-A2-LEMM2 (plan 310ed652); two more takes of 0.9.5-a2 and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 310ed652 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): LEMM2 on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: LEMM2 on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 6, 6, 9; planted in one of these takes, the count finds 5 of ten cuts of 60 ms (over the allowance), 3 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-206 A7 triage, MASTORI (Master of Orion (1993)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: UNKNOWN x REALMODE, 39 games, 3 share this outcome, scope ISOLATED.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/MASTORI (Master of Orion (1993)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: MASTORI (plan e6399b69): C0 e6399b69-145 RUNNING, sound from 9.41 s; pin e6399b69-146 RUNNING, sound from 9.10 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-037, d39077e5-038): READ_DIFFERS back 188 over 48; jumps 236 over 59 | READ_DIFFERS back 180 over 48; jumps 214 over 59 | READ_DIFFERS back 179 over 48; jumps 214 over 59. The other build: 0.9.5-a2 PASS; its one take reads as the bare card's (steps back 33, jumps 50).
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-061 and d39077e5-062): steps back 38, jumps 52, gaps 0 and steps back 38, jumps 47, gaps 0. By the same limits both takes read as the bare card: the steps are not there without the virtual sound card and the host.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 424, 394 and 393; of them where the control repeats itself 123, 122 and 123, where chance alone would give 69, 65 and 69; the net shift at the window's end 0.014, 0.003 and 0.014 s; the control against its own second take: 67, of them 44, its net shift 0.015 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-MASTORI (plan e6399b69); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans e6399b69 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): MASTORI on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: MASTORI on the pin, three takes: 0 and 0, 1 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 23, 13, 12; planted in one of these takes, the count finds 0 of ten cuts of 60 ms (still inside), 1 of ten cuts of 120 ms (still inside) and 1 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.
0.9.5-a2 twice more (30 Dec 2026; item 7 c of the owner's decision of that day; plans 886a1d56 and d420f2ac, emulator, dynarec off): MASTORI by steps is inside the limits in the first two of its three takes and over them in the third (back 50 over 48; 886a1d56-016), as a4 at 32 frames is in two of three. Its level, which was never read on a2's first take, is 2.37 and 2.19 dB over the control in the two new ones (tolerance 0.5), and 2.35, 2.45 and 2.02 in a4's three. So the author's two releases answer alike, and both play this game about 2 dB louder than the bare card. For a2 that is new; a4's first take was read before (2.4 dB, the report of 30 Dec, 09:42Z). Corrected the same day (rule 7, old text: "That is new: until now the level was read on no build"): the window method, which the sorting does not use, had read a2's first take +1.82 and the pin's -1.29 dB (levels_ac.csv, e6399b69-147 and -146). The sorting's table is not made again for it.

### CAND-207 A7 triage, PQ3 (Police Quest 3 - The Kindred (1991)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: sierra-sci x REALMODE, 35 games, 2 share this outcome, scope ISOLATED.
Family (item 5): FAM-36 (by rule; the bench's reports/families.md).
Affected: DOS_THNK/PQ3 (Police Quest 3 - The Kindred (1991)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: PQ3 (plan 5f654686): C0 5f654686-055 RUNNING, sound from 2.51 s; pin 5f654686-056 RUNNING, sound from 2.60 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-007, d39077e5-008): READ_DIFFERS back 126 over 24; jumps 171 over 36 | READ_DIFFERS back 128 over 24; jumps 181 over 36 | READ_DIFFERS back 119 over 24; jumps 182 over 36. The other build: 0.9.5-a2 PASS; its one take differs too (back 79 over 24; jumps 103 over 36), counted, not taken again.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-015 and d39077e5-016): steps back 112, jumps 155, gaps 0 and steps back 97, jumps 129, gaps 0. By the same limits both takes differ from the bare card (back 112 over 24; jumps 155 over 36; back 97 over 24; jumps 129 over 36): steps are there without the virtual sound card and the host too.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 297, 309 and 301; of them where the control repeats itself 150, 182 and 186, where chance alone would give 50, 63 and 58; the net shift at the window's end -0.067, -0.05 and -0.033 s; the control against its own second take: 20, of them 14, its net shift -0.0 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-PQ3 (plan 5f654686); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 5f654686 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: PQ3 sounds the same with and without the pin (runs 9 and 27).
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): PQ3 on the pin rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: PQ3 on the pin, three takes: 0 and 0, 0 and 1, 1 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 5, 1, 0; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 2 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### CAND-208 A7 triage, TREASSAV (Treasures of the Savage Frontier (1992)): its sound under uCDD is not the bare card's, matched piece by piece (a pass until its recordings were compared; a row 26 Dec 2026; open; the pin only so far)

- decides = "silent: the control take decides (rule 1: the PC's UCDD boot has the same JemmEx and the bare card is the control; project_a.md's Classification: bin 7 by the first measure that differs); no document says what the game does; the closest, CT2290:15: a difference between it and the bare card is a fault under rule 1 unless noted"
- searched = "terms: zero-interaction, control take, bare card, sweep candidate; hits: 16 in 8 documents (VSB 4, SNDLIB 3, CT2290 2, HOSTCD 2, docs/sound-engines/methods.md 2, SPECFIRST 1); 10 Nov 2026"
Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33); 0.9.5-a2 245759c (UCDD.EXE 8421d411). Bin: CANDIDATE_UCDD_SFX by wave, pin 3 of 3.
Cell: digpak x UNKNOWN, 5 games, 1 share this outcome, scope SINGLETON.
Affected: DOS_THNK/TREASSAV (Treasures of the Savage Frontier (1992)).
Controls: C0 as below, the game's own A6 take, and a second one that repeats it by the limits in force; C1 two takes, below.
Observed: TREASSAV (plan 310ed652): C0 310ed652-007 RUNNING, sound from 5.21 s; pin 310ed652-008 RUNNING, sound from 5.33 s; wave reproduced, 3 of 3 (the sweep's pair first, then d39077e5-041, d39077e5-042): READ_DIFFERS gaps 5 over 2 | READ_DIFFERS gaps 5 over 2 | READ_DIFFERS gaps 5 over 2. The other build: 0.9.5-a2 PASS; its one take differs too (gaps 7 over 2), counted, not taken again.
The CD-only build (C1: the pin's source without the virtual sound card and without the DPMI host; d39077e5-065 and d39077e5-066): steps back 11, jumps 15, gaps 1 and steps back 10, jumps 18, gaps 1. Both takes are within the limits, gaps too (2 are allowed), so the gaps this row stands on are not there without the virtual sound card and the host.
The steps (arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): the pin, steps back and jumps together 59, 51 and 64; of them where the control repeats itself 28, 20 and 27, where chance alone would give 15, 14 and 16; the net shift at the window's end -9.823, -6.689 and -5.893 s; the control against its own second take: 26, of them 9, its net shift -3.365 s.
Expected: as on C0 (rule 1).
Trace: none (B is frozen). Minimal reproduction: the sweep's SWP-P133-C2-TREASSAV (plan 310ed652); two more takes of the pin and two of the CD-only build in block A7L (plan d39077e5).
Where it comes from: a pass on state and sound since the sweep; its pair differed on one take on 23 to 25 Dec 2026 and was counted, not moved; two further takes on 26 Dec (the owner's decision of 26 Dec 2026, item 5). What a listener would hear of it is not known.
Hypothesis: none. Evidence: emulator (plans 310ed652 and d39077e5), dynarec off; one emulator. Hardware: UNCONFIRMED.

### CAND-209 AKIT on the PC, T2X-PICSMM2: special mask mode is taken and dropped, so an interrupt below a masked one in service waits for its end (found 29 Dec 2026, open; hardware; the fork line lacks the upstream fix, by reading)

- decides = "8259:669-681"
- searched = "terms: special mask mode; SMM; hits: 1569 in 38 files (the row of 28 Oct 2026, 'held for the emulator, not for a document')"
Pinned: count-position 546b389 (UCDD.EXE 03d92066).
Affected: not known. The author's release note for 0.9.4 names Wipeout for it (RELEASE-NOTES.md, Changes in 0.9.4: "Support demand-mode DMA and PIC special mask mode used by Wipeout"). WIPEOUT hangs on the pin on the bench (CAND-124, LACKS-FIX), but 86Box has no special mask mode at all and 0.9.5-a2 passes there, so on the bench the mode is not what decides it.
Controls: the PC without uCDD PASS (A03: 1 interrupt during it, 1 wanted). 86Box cannot be one (86SMM).
Observed: the PC with the pin, B03, and B14 with T1A's track 2 playing: `FAIL PICSMM2 IRQ 0 in service and masked, special mask mode (OCW3 68h), F2h: 0 interrupt(s) during it (1 wanted), in all 1 (1 wanted)`.
Expected: "when a mask bit is set in OCW1, it inhibits further interrupts at that level and enables interrupts from all other levels (lower as well as higher) that are not masked" (8259:669-673).
Trace: by reading. virtual_pic_write (src/audio/irq.asm, 453-466) decodes OCW3 and leaves at `.done` for 68h; its comment keeps the mode for the physical controller, which serves the mixer too. At the fork's base (90ad361) the command was a fault; 340e949 (12 Oct 2026) made it a no-op. The author's 0.9.5-a2 sends 48h and 68h to the physical controller (src/audio/irq.asm, 424-427). Minimal reproduction: `T2.EXE PICSMM2` on a PC with the pin.
Hypothesis (labelled, not tested): his pass-through is the fix, taken under the merging rule, not rewritten. Whether his passes on the PC is not known: part D was not run.
Evidence: hardware (the PC, 28 Dec 2026; one run each of A03, B03 and B14).
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed on his build too: K03, and K14 with a CD track playing, print the pin's own line, 0 interrupts during it where 1 is wanted. His build does send 68h on to the physical controller (his src/audio/irq.asm, 424-427), and that is not enough. **The Hypothesis above is refuted**, and with it the title's "the fork line lacks the upstream fix, by reading" (rule 7: kept as written, withdrawn here): upstream candidate, fails on 0.9.5-a4 too. Hypothesis (labelled, not tested): F2h's interrupt is the virtual card's, which uCDD delivers by itself, and it may wait there for the interrupt in service without asking the mode. One run each.
**Corrected 30 Dec 2026: no CD track played in B14 or in K14.** T2.EXE's list of the cases whose MIX plays a track (t2.asm, pic_mixed) lacked PICSMM2, so "PICSMM2 MIX" took the word, said nothing and ran the plain case; neither PC log holds a TICK MIX line. "with T1A's track 2 playing" and "with a CD track playing" above are withdrawn (rule 7: kept as written). What stands: the plain case, twice with the pin and twice with 0.9.5-a4, all four FAIL. The other mixed cases of both kits show their marks. The program is mended the same day.
Control on a second emulator (30 Dec 2026; plan 2327f295; emulator): DOSBox-X has the mode, and without uCDD the plain case passes there 10 of 10 (T2C0-PICSMM2-DBX: 1 interrupt during it, 1 wanted), as on the PC's bare card. With the program mended it passes there with CD music too, 10 of 10, the music heard through the case (T2C0-PICSMM2-M-DBX, plan 18d1996a); a disc with its tracks swapped fails it (T2L4-PICSMM2-M-DBX).

### CAND-210 AKIT on the PC, TCTABLE: the virtual SB16's rate step is 0.16 percent above the CT2291's, for every rate (found 29 Dec 2026, open; a measured difference from the card; hardware)

- decides = "silent: the CT2291's own table (TCTABLE, AKIT case A10), as the owner ruled on question 30, 28 Oct 2026: the data sheets give the rate as 1000000/(256-TC) (SBG:1249-1257) and no document names the SB16's step"
- searched = "terms: time constant; hits: 82 in 17 documents (SBDK 20, SBG 20, INTEL486_1995 6, PBOOK 6, 630 4, DOC_I2C 4); 29 Dec 2026"
Pinned: count-position 546b389 (UCDD.EXE 03d92066).
Affected: every sound the virtual SB16 plays, by 40h and by 41h alike, on every game: the step is one constant (vsb-spec.md 6). Too small to hear by itself (0.16 percent is under 3 hundredths of a semitone); over a minute the virtual card's blocks end 97 ms early.
Controls: the PC without uCDD, A10: 256 time constants, each timed between its first and last block interrupt over 18 timer ticks.
Observed: the card's rate over its register's value is 177.798 to 177.800 Hz in all 236 entries of the table (00h to EBh); from ECh on it holds 45338.9 Hz. Four examples, card against uCDD: A5h 10845.8 and 10863.3; C8h 17779.9 and 17808.7; D2h 21691.5 and 21726.6; E9h 43383.1 and 43453.2.
Expected: the card's step, 177.80 Hz. uCDD's is 4096/23 = 178.087 Hz, taken from the firmware's own sum (vsb-spec.md 6), 0.16 percent high. The table itself, which register value each constant gives, is the card's in all 256.
Trace: by reading, count-position src/audio/trap.asm, 2727 ("its count times 4096/23 Hz"). uCDD's side is its source's figure; it was not timed on the PC.
Hypothesis (labelled, not tested): none is needed for the difference; whether it is mended is for the fix gate (B), not decided here.
Evidence: hardware (the PC, 28 Dec 2026; one run of A10, 256 measurements against the PC's own timer).
0.9.5-a4, read 29 Dec 2026 from plan 090fb4f5 (emulator, the recompiler off): his virtual card is off by more, at the one constant a tone was read for. ADPCM4 at A5h plays its 2 kHz tone at 1999.9 Hz, 3 of 3: the manual's 10989.01 Hz. The CT2291's table gives 10845.8, so 1973.9 Hz: 1.3 percent high (the pin 0.16). Not measured on the PC: nothing recorded it there.

### CAND-211 AKIT on the PC, LBA (Little Big Adventure (1994)): once the game is left by its own menu, the DOS prompt takes no key (found on the PC 28 Dec 2026, on the bench 29 Dec 2026; the cause found 30 Dec 2026; open; the pin and 0.9.3b, mended in the author's 0.9.4)

- decides = "8259:71-72, PORTS:7564, PORTS:7589, DPMI10:1409-1418"
Pinned: count-position 546b389 (UCDD.EXE 03d92066).
Affected: DOS_ACT/LBA, and since 30 Dec 2026 RAPTORCA, SHADOWWA, DUKE3D, ROTTDW and DOS_THNK/COMCON (below). As of 29 Dec: on the PC DOS_THNK/COMCON (Command and Conquer) froze the same way; on the bench, with the key tapped, it did not. Hexen's freeze after exit (the older entry above, "Hexen: the machine sometimes freezes after the game exits") may be the same: tried on 30 Dec, alive 3 of 3.
Controls: no uCDD, 3 of 3 alive. The CD-only build of the pin (C1), 3 of 3 alive. The author's 0.9.5-a4 (3a72480), 3 of 3 alive.
Observed: the pin, 3 of 3 dead. The game goes back to DOS, its launcher finishes (DONE.TXT is written), "C:\>" is on the screen, and nothing typed shows or runs: a line to write a file, then VER, leave neither text nor file. The same with the recompiler on at a Pentium MMX 233 while the second kit was tried: the pin 3 of 3 dead, a4 4 of 4 alive.
COMCON on the bench: the pin, 3 of 3 alive; at the PC's own CPU (Pentium MMX 233, the recompiler on) 3 of 3 alive. The PC's freeze after it (AKIT run 16) was not reproduced then; it was on 30 Dec, with the key held.
Expected: as without uCDD (rule 1).
Label, from the ledger, 30 Dec 2026: LACKS-FIX: 0.9.3b (90ad361) is dead 3 of 3, as the pin; 9e1baaa (0.9.3d) dead 3 of 3; 6a911e9 (0.9.4) alive 3 of 3; 0.9.5-a4 alive 3 of 3.
Withdrawn (rule 7 form), 30 Dec 2026. Old text: "Label, by named comparisons: FORK-REGRESSION: the base (0.9.3b, 90ad361) reads as the control and 0.9.5-a4 read, 3 of 3 alive (0.9.5-a2 not run)." and the row's old decides line ("silent: the same game left without uCDD on the same set-up, where the prompt takes keys ..."). The runs behind it tapped the last key for a third of a second, and then the fault is a matter of luck; with the key held through the game's end 0.9.3b shows it every time.
Release notes: a search of 0.9.5-a4's RELEASE-NOTES.md on the symptom (keyboard, prompt, exit, freeze, hang) finds no line that names it.
Trace: none (B is frozen). Minimal reproduction: DOS_ACT/LBA under the pin; Escape past the films, Up to "Quit", Enter; type at the prompt.
Hypothesis of 29 Dec (withdrawn 30 Dec: "among the fork's own commits after 90ad361" is wrong; "the DPMI host" is right).
Evidence: hardware for the sight (AKIT run 21, one run); on the bench a named comparison, the recompiler off, a Pentium 133, each run by hand script and none in the ledger. The sweep could not find it: it never leaves a game.
Hardware, the second kit (A4KIT, 29 Dec 2026): 0.9.5-a4, three runs, the prompt took the next line each time. The pin, three runs: dead once (the first), alive twice (65 s and 13 s at the prompt, then the start line). With 28 Dec the pin is dead 2 of 4 on the PC, where the bench has it dead 3 of 3. So on the PC it comes and goes; what differs between the runs is not known. a4 alive 3 of 3 on the PC does not clear it by itself at that rate, and stands beside the bench's 3 of 3. The two builds did not start alike: a4's three runs shared one boot, after PACIN-T, CONTZACK and AMBSORI; the pin's dead run was the first game after a restart, and so was its second, which lived. LBA was not run on this PC without a driver.
The cause, 30 Dec 2026. Documents: the controller takes a request as a line going from low to high (8259A sheet, 71-72); the keyboard controller raises IRQ 1 "when output buffer full" (PORTS 7564, 7589), so a byte nobody reads means no further edge; a protected-mode program's hardware interrupts are to be reflected "so that it can be serviced by the original real mode owner" (DPMI 1.0, 1409-1418). What happens: the host accepts IRQ 1 from the controller at once and ends it there, and holds it for the program until the program's interrupts are on (by reading, count-position src/host/pic.asm); the program ends with its interrupts off; what is held is dropped; port 60h is never read; the keyboard is dead until a restart. Measured: port 64h reads 1Dh (a byte waiting) at every dead prompt and 1Ch at every living one, but one of Rise of the Triad's, read while the key was still down; the masks and the in-service register are the same in both.
What mends it, by measurement: 6a911e9 adds src/host/handoff.asm (dpmi_physical_handoff), which gives what is held to the real-mode handlers when the program ends. A scratch copy of 6a911e9 with that one step emptied is dead 3 of 3 (a look, not in the ledger).
The first prediction (any protected-mode program left with a key down) failed: plan 2ff92ddd, Raptor dead 3 of 3; Heretic, Hexen and Quake alive 3 of 3 each. A scratch copy of the pin that notes the host's state at a program's end then showed the difference (one look at each game): LBA, RAPTORCA, DUKE3D, ROTTDW, SHADOWWA and COMCON end with their interrupts off and IRQ 0 and IRQ 1 held; HERETICS and HEXENBEY with them off and nothing held; QUAKE and DOOM with them on and nothing held. The second wording, plan 6eecf2ad: the six die (the pin: LBA 2 of 3, RAPTORCA 3 of 3, COMCON 2 of 3, SHADOWWA 2 of 3, DUKE3D 2 of 2 that left, ROTTDW 1 of 3), DOOM and BLAKESTP live 3 of 3 each. No driver: none of 8 dead. 0.9.5-a4: none of 8 dead (RAPTORCA, ROTTDW, SHADOWWA, COMCON 2 each; DUKE3D was not left, no answer). Real-mode games under the pin, all alive: WOLF3D, BIOMENAC, JILLJUNG, COSMOSCO 3 of 3 each. So the wording stands; how often a game dies under it is a rate, and the six were chosen after the look.
COMCON, the PC's freeze of 28 Dec: reproduced on the bench, dead 2 of 3 with the key held. HEXENBEY, the older freeze: not reproduced, alive 3 of 3.
The probe's own fault, found and mended the same day: a key held 8 s fills DOS's command line and nothing typed fits, so Doom without a driver read dead. It now starts a new line first (Escape), and its known cases were run again (6eecf2ad). The rows read with the old form (LBA on 0.9.3b, 0.9.3d, 0.9.4 and 0.9.5-a4, plan e13b53f7) were taken again with the new one, plan 7e4a7aaf: 0.9.3b dead 3 of 3, 0.9.3d 2 of 3, 0.9.4 and 0.9.5-a4 alive 3 of 3 each. Of plan 2ff92ddd's runs, those that lived need no repeat (the old form erred towards dead only), RAPTORCA's three were repeated, and ROTTDW's two that lived are not counted: the key was up before the game ended.
Seen and not chased: with uCDD in, LBA stayed at an early picture and its menu never came, once in the plans' 30 runs with a driver (18 before plan 7e4a7aaf) and more often in the looks; not seen in 6 runs without.
What would mend it in the fork: the author's hand-off comes in with his release (PLANS.md, step 1). Nothing under src changes before.
Evidence, 30 Dec 2026: emulator, plans bfe4d8ec, e13b53f7, 2ff92ddd, 6eecf2ad, 7e4a7aaf. The scratch copies are looks and no evidence.
When the key is let go decides, and the processor moves the moment (31 Dec 2026, looks made while the third kit was proven, through the kit, the real game, the recompiler off unless said; not in the ledger). The pin on a Pentium MMX 233, the PC's own: Enter held 2.5 s, dead 2 of 10 (both while eight more emulated PCs ran beside it; alive 8 of 8 otherwise, three of them with the recompiler on); let go after 0.35 s, dead 7 of 7 (three with it on); after 0.12 s, alive 3 of 3. The pin on the Pentium 133 the plans use: held 2.5 s, dead 2 of 3. 0.9.5-a4 as its author builds it (128 frames) on the MMX 233: held, alive 4 of 4; 0.35 s, alive 5 of 5. It fits the cause: a key's byte must come after the game has turned its interrupts off and before it has ended. A held key sends its next byte only after some half a second, and by then the faster machine has mostly left the game; on the bench that pause runs on the host's clock, so a slower emulation lets the byte fall inside again (this last reasoned and not measured). So "the key held" is the sure way on the plans' processor only; on the PC the fault came 2 times of 4 with the key pressed as usual.
0.9.5-a4 as its author builds it, the plans' processor, the key held: alive 6 of 6 (plan a7f23a5b, 31 Dec 2026).

### CAND-212 A4KIT on the PC, ISHAR1 (Ishar - Legend of the Fortress (1992)): crashes during its opening pictures, after a key is pressed (found on the PC and reproduced on the bench 29 Dec 2026; the turning commit found 30 Dec 2026; open; upstream's own, every run since 0.9.4-a4, now and then before; not with the pin, on the bench)

- decides = "silent: the same game with the same keys without uCDD on the same set-up, where it goes on to its language menu (rule 1); no document says what a resident driver may do to a game's own flow"
- searched = "terms: general protection, invalid opcode, exception 6, exception 13; hits: 95 in 15 documents (I386 20, INTEL486_1995 20, DOC_OPCODES 12, AWE 9, DOC_86BUGS 9, PBOOK 7); 29 Dec 2026"
Pinned: count-position 546b389 (UCDD.EXE 03d92066); 0.9.5-a4 3a72480 (UCDD.EXE 580a1619).
Affected: DOS_THNK/ISHAR1. Surveyed on 30 Dec 2026 by the cause (below): two other games hold the same construction, and neither crashed.
Controls, on the bench, the same keys: no uCDD, 3 of 3 went on to the language menu; the pin, 4 of 4; 0.9.3b (90ad361), 4 of 4. On the PC without a driver it played (AKIT, run 37, 28 Dec 2026); the pin was not played with this game there.
Observed on the PC, 0.9.5-a4, one run: after Space at the first title JemmEx printed exception 0D (general protection) at 9B2D:AEA7, a photo; the machine had to be restarted. The bytes it showed there do not look like program code.
Observed on the bench: 0.9.5-a4 crashed 4 of 4, a3 2 of 3, a2 3 of 3, a1 2 of 3, within the first six key presses. In the other two, one of a3 and one of a1, the game was still at its title at the last picture, never at the menu; a3's took a further key there and did not move. JemmEx's exception is 06 (invalid opcode) in nine of the eleven crashes and 0D in two. The eleven stop at eight addresses, two of them more than once: 19C0:16DB on a2, a3 and a4, and 05E9:BE9D on a1 and a4; none is the PC's 9B2D:AEA7. In five the code segment is the one the data register holds, and in two it is 0000, low memory above the interrupt table (0C0Fh and D313h): read from the pictures, not traced, it looks in these seven as if something that is not the game's code is being run. In the last run of each of the six builds the driver's own install message and its file's hash were read off the disk: each was the build named. The other fifteen runs with a driver were not checked that way. Every run: the bench's results/hardware/A4KIT/20261229/ISHAR.tsv.
Expected: as without uCDD (rule 1).
Label: UPSTREAM-REGRESSION after 0.9.3b; from the ledger, 30 Dec 2026, every run from 3159fed (0.9.4-a4) on, now and then before it. Withdrawn (rule 7 form), old text: "by 0.9.5-a1 at the latest (the nine releases between, 0.9.3c, 0.9.3d, 0.9.4 and 0.9.4-a1 to a6, not run)".
Release notes: a search of 0.9.5-a4's RELEASE-NOTES.md on the symptom (crash, exception, invalid opcode, general protection, the game's name) finds no line that names it.
Trace: none (B is frozen). Minimal reproduction: DOS_THNK/ISHAR1 under 0.9.5-a4 at 32 frames; from the first title, a key every 12 to 15 s.
Hypothesis of 29 Dec: none. It is not the silence of CAND-59 alone: 0.9.3b is silent in this game too (plan 1d1a7ae0, 1d1a7ae0-019) and does not crash.
Evidence: hardware for the crash (A4KIT run G09, one run); on the bench a named comparison, the recompiler off, a Pentium 133, read from pictures, none in the ledger. For the merge of his release: to be checked before it is taken.
The search, 30 Dec 2026, quick Space keys through the opening, from the ledger (plan 7e4a7aaf): the language menu is reached with no driver 4 of 4, the pin 4 of 4, 0.9.3b 4 of 4, fedc465 (0.9.4-a3) 4 of 4; 3159fed (0.9.4-a4), the next version, crashes, 4 of 4; 0.9.5-a4 crashes 3; the fourth never reached the menu. One run of fedc465 crashed in the first round (e13b53f7-022; the round's other three are withdrawn below, so 1 of the 5 that count), and 0.9.4 (6a911e9) failed 2 of 4 in a look, so 3159fed makes an older fault frequent and does not create it. By reading, 3159fed keeps a record of the game's part of each output word. Scratch copies of 3159fed, four runs each with the sound mark (looks): without that record 4 reach the menu; without its switch of the DMA block 4 crash; without its start value for the filter 4 crash.
Withdrawn (rule 7 form), 30 Dec 2026: the first round's verdicts, plans bfe4d8ec and e13b53f7, "WENT_ON" on 0.9.3b, fedc465 and 0.9.5-a4 (nine runs). The menu is mostly black, and its mark over the whole picture passed a black screen; one of the nine, 0.9.5-a4's bfe4d8ec-013, had printed an error and stood at the prompt. The mark is now the menu's box alone (the menu 0.2, black 12.8, the most 6), and the probe refuses a mark that black would pass. Withdrawn with them: the looks at 75 and 233 MHz, read with the same mark. Lesson hits: L4 and L11.
The cause, as a hypothesis: the game's timer interrupt is interrupted by itself until its stack runs over. Memory read from outside after two crashes (looks): the 2 KB stack is one block of return addresses about 40 times over. By reading the game's program, in our own words: each tick waits for the vertical retrace (3DAh bit 3, "in vertical retrace", PORTS_B 7425; this row said 4564 until 30 Dec 2026, which is the mono port's table), sets the timer to just under one frame, ends the interrupt, turns interrupts on, and then looks for the same retrace again in its palette routine. The pulse is about 64 microseconds (two lines at 31.47 kHz, worked out; searched = "terms: vertical retrace pulse, vertical sync pulse width, retrace duration, vertical retrace in progress; hits: 3 in 1 documents (PORTS_B 3); 30 Dec 2026"). A driver's interrupt that falls between the two looks and outlasts the pulse makes the game wait a whole frame with interrupts on, and the next tick starts on top.
Why the PC's crash looks different: from 0.9.4-a6 on the driver's port trap has a stack of its own (by reading), so the game's stack runs over into the game and the exception comes at the game's own addresses; up to 0.9.4-a5 it comes inside the driver.
That the driver's interrupt falls between the two looks was not itself measured.
The prediction (plan 61f91ea9 and, for Railroad Tycoon Deluxe, 6eecf2ad), on 3159fed and 0.9.5-a4: of the 838 games' programs only ISHAR2 and CRYARBOR (Crystals of Arborea) hold the second look, and both should fail. **Neither did: 8 of 8 went on, each.** CRYARBOR plays no sound in its opening (the control's recording), so the driver had nothing of the game's to mix and the runs decide nothing. ISHAR2 plays 16 s of samples there: a fair test, and it failed the prediction. Why is not known. The four that should not fail did not: THELOSTV, WHALVOY2, DARKLAND, SMRAILTD, 6 of 6 each. By the decision's own test (the owner, 29 Dec 2026, item 3 e: "If not, say so: it is wrong, or not the whole of it") the mechanism is therefore wrong or not the whole of it. The two memory readings and the copies, all looks, fit it for this game; it is not shown to reach another. Withdrawn (rule 7 form), 30 Dec 2026, old text: "So the mechanism stands on the two memory readings and the copies, for this game alone; it is not shown to reach another."
What would mend it: the driver's longest hold of the processor in one interrupt kept below one retrace pulse, about 64 microseconds. Not tried; a plan, not a fix.
Evidence, 30 Dec 2026: emulator, plans 7e4a7aaf, 61f91ea9 and 6eecf2ad; the scratch copies and the memory readings are looks and no evidence.
The output period (30 Dec 2026; items 2 a to d of the owner's decision of that day on the 09:42Z report): everything above on the author's 0.9.4-a3 and later was measured on his source at 32 frames, not on his own builds, which are 128 since 0.9.4-a2 (63d0fd7; his notes: "Use a 128-frame audio output period instead of 32 frames."). 0.9.5-a4 as he builds it (UCDD.EXE ec16699a) reaches the language menu 4 of 4, the pin built at 128 4 of 4 (plan 0c06a82a, the same probe and mark). a4 at 32 over all recorded runs: none of the 7 whose end is known reached the menu: five crashes, one at the prompt under an error (bfe4d8ec-013), one black in the opening and staying so (7e4a7aaf-018). The eighth (bfe4d8ec-014) was stopped by the probe at its first black picture, 2 s after the title; a clean run (0c06a82a-001) shows the same black picture just before the menu, so its end is not known. Corrected the same day (rule 7, old text: "2 of 8, five crashes, one never at the opening ... four clean runs would come about once in fifty": it had counted the two withdrawn runs above as passes). None of 7 against 4 of 4 would come about once in 330 if the period made no difference (once in a hundred if the eighth would have reached it); a crash in one run of three would still give four clean runs one time in five. At 128 a4 took 15 or 16 key presses to reach the menu, the bare card and the pin 8 each time; why was not looked for. So the label reads: on his source at 32 frames, frequent from 3159fed (0.9.4-a4) on; not seen on 0.9.5-a4 as he builds it. Withdrawn (rule 7 form), old text of this row's title, kept there as written: "upstream's own, every run since 0.9.4-a4, now and then before". The PC has not met his 128-frame build.
At 64 frames (31 Dec 2026; item 3 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan b85be883, the same probe and mark, emulator, dynarec off): 0.9.5-a4 built at 64 reached the language menu 8 of 8, the pin built at 64 4 of 4. None of 7 at 32 against 8 of 8 at 64 is not chance (once in about 6,400 if the period made no difference). The presses it took: a4 at 64, 18, 18, 17, 18, 21, 18, 18, 21; a4 at 128, 15 or 16; the pin and the bare card 8 at every period. The probe presses the space bar every 1.9 s until the menu comes, so 18 presses is about 33 s from the first press and 8 is about 14: on a4 the opening either takes longer or passes over some of the presses. Seen, not followed (item 7 c of the same decision).

### CAND-213 The owner's listening, 30 Dec 2026: with uCDD in, sound played at a low rate keeps treble the card's own filter takes away, because the virtual SB16 has no output filter that follows the sample rate (open; no bin; measured on the bench with a tone, by reading for the cause; the real card not measured)

- decides = "SPECFIRST:63 and :64 (the output: \"Game stream held (zero-order), not band-limited\"; \"No emulation of the card's reconstruction filter\"), SPECFIRST:279-295 (the design: a band-limited interpolator whose cutoff is the emulated card's filter; on the SB16 it follows the rate, \"No document in the library says so: to be measured, or marked firmware-derived\"); SBG:2571 (the CT1745 mixer \"features dynamic filtering\", so it has no filter switch, where the CT1345 had one, SBG:2385-2388)"
- searched = "terms: dynamic filter, output filter, low-pass filter, reconstruction; hits: 75 in 17 documents (SBDK 18, SBG 18, ES1869 7, ES1869B 7, ES1868 4, CS4231A 3); 30 Dec 2026"
Pinned: count-position 546b389 (UCDD.EXE 03d92066).
Affected: by reading, digital sound a program plays at a rate well under the output's 44100 Hz (11025 Hz: anything above 5.5 kHz is not the sound but its image), on the virtual SB16, in the pin and in 0.9.5-a4, not alike (below; the row had "alike"). Not music from the FM chip, not the CD.
Controls: the same games' recordings without uCDD, where the emulated card filters by the rate.
Observed: the 30 pairs of ten seconds the owner compared by ear (item 5 of the decision of 29 Dec 2026). Above 8 kHz the driver's side holds more than the control's by 4.5 dB or more in six: DOOM on a2 (41.9 dB), HEXENBEY on a2 (13.5), TINCM2 on the pin (13.1), PPERSIA2 on the pin (6.8), XCOMUF on a2 (5.1), TINCM2 on a2 (4.5). In the other 24 it lies between 0.6 dB less and 0.9 more. Five of the six are among the seven pairs the owner did not call the same; one was called the same (TINCM2 on a2). The brighter side was called the worse twice (HEXENBEY, XCOMUF) and the better three times (DOOM, TINCM2 and PPERSIA2 on the pin).
Corrected the same day: the two sides of each pair had been evened in loudness before the listening and before this measure. In three pairs the driver's side had been raised about 6 dB (HEXENBEY on a2, TINCM2 on both builds). As recorded, they stand at about 7.5, 7.2 (the pin) and -1.4 dB (a2), so five of the thirty are brighter as recorded, and all five are among the seven. In those three pairs the two sides also fit each other worst (bands 0.47, 0.69 and 0.56 of 1), so part of the difference may be different material.
Against it: the measure is a scratch script's, made after the answers were in, and its limit of 4.5 dB was set with the figures in view. A look, no evidence. Two pairs not called the same show no such difference (IRONASSA, EXTREMEA).
Expected: a filter that follows the sample rate. The guide says of this mixer only that it "features dynamic filtering" (SBG:2571); that this means a filter following the rate is our reading of it (corrected 30 Dec 2026; the row had "as the guide says of this mixer"). Its corner and slope are given nowhere in the library.
Trace: by reading, src/audio/trap.asm at 546b389: the only output filter is the SB Pro's 3.2 kHz one (sb_filter_legacy), and its comment says "The SB16's filter follows the sample rate"; for the SB16 it is cleared and nothing takes its place. The author's 0.9.5-a4 has the same one filter; his release notes for 0.9.1c say "CD-Audio and SB16 PCM playback retain their existing output quality" (corrected 30 Dec 2026, rule 7: the row had "his note at 0.9.4 is that ..., so it is his choice as it stands"; the note is 0.9.1c's, 974b12d, and nothing is added about him).
What the comparison missed: runs/rec/audiocmp.py compares 150 Hz to 5 kHz, so no bin of the sweep has read this, in either build.
What would settle it: the real CT2291 playing a sound at 8 or 11 kHz with and without uCDD, by ear or by a recorder on its line output. The owner's to order.
Evidence: by reading for the cause; a look at recordings for the sight. No ledger entry.
Joined 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 5) to what the project already held and this row's search did not read (L30): docs/spec-first.md has it since 15 Oct 2026 as two faults of the output layer (lines 63 and 64) with the design that answers both (lines 279 to 295); and the agent's own reading of 25 Dec 2026 (the 09:11Z report) found 95 games 6 dB or more apart between 8.4 and 10.5 kHz, DOOM on a2 by 33 dB, and set it aside as a known edge. By rule 1 it was a row from that day.
Measured 30 Dec 2026 from recordings the bench already had (T2.EXE TCROUND, a tone near 2 kHz at rising rates; no new take): how far the first image (the rate less the tone) lies under the tone. Asked 8000 Hz, the image at 6 kHz: no driver -51.0 dB (d14471f4-010), the pin at 128 frames -9.7 (c7c365bb-060), 0.9.5-a4 at 32 frames -21.2 (3bdf3c26-021) and at 128 -21.1 (c7c365bb-057). Asked 11025 Hz, near 9 kHz: -95.3, -13.7, -33.5, -33.5. Asked 5000 Hz, near 3 kHz: -11.5, -3.5, -5.4, -5.4. A held sample gives -9.5, -13.1 and -3.5 by arithmetic: the pin is that, within 0.6 dB. The pin at 32 frames, read the same evening from dbe2111e-010 (plan dbe2111e was run after this line was written; the line had "No recording of the pin at 32 frames is kept"): the same figures as at 128 to the tenth, -9.7, -13.7 and -3.5; so the period plays no part on either line. Straight lines alone would leave -19.1, -26.2 and -7.0: a4 lies below that from 8000 Hz up, by 7 dB at 11025 and 17 at 16000 Hz (-50.6 against -33.8). Why was not known on 30 Dec; it is now (the correction below).
Corrected 31 Dec 2026 (rule 7; found when the third kit's tone test was recorded): what makes a4's second tone weaker in these recordings is not his straight lines. It is the SB Pro's 3.2 kHz filter. By reading 3a72480, src/audio/trap.asm:1559-1565: every sound started by a command below A0h (14h, 1Ch, 90h and their kin, and T2.EXE's TCROUND is one) goes through that filter whatever card is being played, unless the program sets bit 5 of mixer register 0Eh; the straight lines (sb_pcm_interpolate) are passed over for such a sound. The pin asks for the SB Pro first (9c64dfd). By arithmetic, a held sample and his filter's own numbers give -5.4, -21.0, -32.9, -49.3 and -78.5 dB at 5000, 8000, 11025, 16000 and 22050 Hz; measured -5.4, -21.1, -33.5, -50.6 and -80.4. Straight lines would give -7.0, -19.1, -26.2, -33.8 and -40.0. Sounds started by the SB16's own commands do get the straight lines. His note at 0.9.1c says as much: "Honor SB Pro PCM volume and output-filter settings for cleaner legacy sound effects."
What follows, and is new: on 0.9.5-a4 a sound started by an older command loses real treble too. A tone of 6 kHz played at 22222 Hz by command 1Ch lies 12 dB lower under a 2 kHz tone than without a driver, or on the pin (a look, 31 Dec 2026: -22 dB where -10 was played, -11 without a driver, -11 on the pin; by arithmetic 11.4 and the hold's 1). So the two lines err on opposite sides for such sounds: the pin leaves tones the card would take away, a4 takes away tones the card would leave. The control is an emulator's; that the real CT2291's filter follows the rate for these commands is the pin's comment and is not in a document (SBG:2571, above).
Withdrawn (rule 7 form), 31 Dec 2026, old text: "The two lines differ: the author's has drawn straight lines between a game's samples since 0.9.3d ('Improve conversion of low-rate Sound Blaster PCM with linear interpolation', 9e1baaa; sb_pcm_interpolate in src/audio/mix.asm, there still at 3a72480). The pin has no such routine and holds each sample. So his image is 11 to 20 dB weaker than the pin's at 8000 and 11025 Hz, and still about 30 dB or more above the control's." Its last clause stands: his image is still about 30 dB or more above the control's.
Counted by build from the stored recordings (8.4 to 10.5 kHz against the control, less the change of the low band, the middle of each game's takes; the 25 Dec 2026 reading done again with every pair since; no new take). The control against itself: 289 games, 6 dB or more up in 2 (CKRYNN, where one of the two takes is silent, and CAPTLSM), down in none. The pin: 337 games, 46 up by 6 dB or more, 6 down. a2: 372 games, 52 up, 13 down. On the 321 games both have: the pin 42 up and 4 down, a2 33 up and 11 down, and the two lines 6 dB or more apart in 40. 0.9.5-a4 at 32 and at 128 frames on the 46 games both have: 14 up and 1 down each, no game more than 1.9 dB apart, so the period plays no part. 93 games in all move by 6 dB or more on some build. The count is of games whose treble moved, not of games with this fault: other faults move it too.
The case for the PC: the same tone, 2 kHz at 8000 Hz, shows its second tone at 6 kHz with either driver and 51 dB down without one, on the bench. The control is an emulator's filter; what the real CT2291 does is what the case would say.

### FAM-1 A7 family: pin only, CANDIDATE_UCDD_LEVEL by level: under the control, class 2 of 3 (-8.31 to -3.92 dB) (81 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ABUSE, ABZERO, ADARK1, ALBION, ALIENODY, AMULARM, ANVLDAWN, ARCHIMED, ASCENDY, BIGREDRA, BLUBROJA, BUBBBRI, CAESAR2, CANNFOD, CANNFOD2, CELTTALE, CEO, CONQESTN, CYBERIA, CYBERIA2, CYBERMAG, DEATH, DESCNT2V, DOOM, DUKE3D, DW1, DW2, ESDAGGER, ETERNAM, EXTREMER, FINALDOO, FLYINGT2, FRANKOTH, FREDDY, HANNIBAL, HERETICS, INDY4, INNERWOR, JAGGALLD, JAZZCD, KQ5, KQ7, KYRA3, LEXPRESS, LORDORM2, LSL6CD, LSL7DOS, MASTORI2, MCRITIC, MDK, MEGARAC2, MK, NORMAL, NORSEBYN, NOVASTOR, ODDWORLD, PRIV2SE, RAPTORCA, REDRAMRA, ROTH, ROTTDW, SIMISLE, STARCON3, STRIFE, SUPERKAR, SWTIECD, SYSTEMSH, TERMFS, TERMVEL, TERRANOV, THEMHOSP, TNFSSE, TOMBRAIG, TOONSTRK, ULTDOOM, WC4POF, WITCHAV2, XCOMAP, XCOMUF, XMENCHI, ZOOL2.
Their rows: CAND-32, CAND-34, CAND-45, CAND-48, CAND-50, CAND-64, CAND-87, CAND-88, CAND-90, CAND-91, CAND-92, CAND-103, CAND-107, CAND-125, CAND-141, CAND-154, CAND-155, CAND-156, CAND-159.
Split test (the charter's 10.5): none found.
Read again 23 Dec 2026: the split test lines of the family rows are as filed on 11 Nov 2026, except where a row's own Changed line gives a newer one; the catalogue and the readings have moved since, and today's tests are in the bench's results/sweep/families_ac.csv and reports/families.md.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-2 A7 family: pin only, CANDIDATE_UCDD_LEVEL by level: under the control, class 3 of 3 (-3.71 to -0.57 dB) (21 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ALIENLEG, BLAKESTA, BLAKESTP, DESSTR, DUMAST2, DUNE2, GODTHUND, HOCUSPOC, JAGGALL, JUNGLEST, KYRA2, LLTOC, POPULS2, QG4CD, REALMSOF, SIMCITY2, SQ4, SQ6, SWDFORC, WACKYWHE, XANTH.
Their rows: CAND-34, CAND-46, CAND-47, CAND-49, CAND-52, CAND-54, CAND-55, CAND-57, CAND-89, CAND-93, CAND-94, CAND-108, CAND-113, CAND-115, CAND-134, CAND-149, CAND-150, CAND-151, CAND-167, CAND-168.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-3 A7 family: a2 only, CANDIDATE_UCDD_HOST by state: EXITED; last message: C:\> (12 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BLASTER!, CRUSREGR, CRUSREMO, DEATHRAL, GTRACING, RAYMAN, RAYMANF, STARGUNN, STORM96, TRANSPOR, TRANTDLX, ULTIMA8.
Their rows: CAND-33, CAND-35, CAND-37, CAND-40, CAND-41, CAND-164.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, items 6 and 8): 10 games to 11. STARGUNN joined from FAM-20: the catalogue now reads its extender, PMODE/W, from its own program file, so its a2 bin is CANDIDATE_UCDD_HOST where it was CANDIDATE_UCDD_AUDIO; its row, CAND-41, stays as filed. The number stays.
Changed 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): 11 games to 12. GTRACING joined from FAM-20: the catalogue now has a signature for its extender, Blue Sphere's own ("Dos Protected Mode Extender Ver 2.0 (C)BLUE SPHERE 1994,1996"), so its a2 bin is CANDIDATE_UCDD_HOST where it was CANDIDATE_UCDD_AUDIO; its row, CAND-40, stays as filed. The number stays.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): TRANSPOR (98afa4fe-001) gives the same answer as at 32 frames, HOST; both: ended silent; control: runs with sound. DEATHRAL (98afa4fe-002) gives the same answer as at 32 frames, HOST; both: ended silent; control: runs with sound.

### FAM-4 A7 family: a2 only, CANDIDATE_UCDD_LEVEL by level: under the control, class 3 of 3 (-3.71 to -0.57 dB) (6 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ADARK1, CONTZACK, GTA, MEGAMANX, PRIV2SE, ZOOL2.
Their rows: CAND-45, CAND-83, CAND-84, CAND-120, CAND-125, CAND-155.
Changed 3 Dec 2026 (the owner's decision of that day on the 10:37Z report, item 2): 7 games to 6. BUBBBRI left: its a2 level did not hold on its retakes (plan e964bd8c, judged 3 Dec 2026), so its a2 bin is FLAKY_CANDIDATE_UCDD_LEVEL, a family of one (reports/families.md); its row, CAND-90, stays as filed. The number stays.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): CONTZACK (98afa4fe-012) gives the same answer as at 32 frames, LEVEL; -1.38 dB; at 128: -1.34 dB. MEGAMANX (98afa4fe-025) cannot be set beside a take at 32, SFX; a4 not taken at 32. a2: 1.31 dB softer. At 128: gaps 10 over 2, back 40 over 22, on 39 over 34.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): MEGAMANX, its first take at 32: the same answer as at 128, gaps 10 over 2, steps 25 back over 22 (27 on, inside). By the count with long pieces: 0 and 0.

### FAM-5 A7 family: both, CANDIDATE_UCDD_AUDIO by wave: gaps (6 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ADARK2, ADARK394, DARKLIGH, GOB2, MARBMAST, STARCOMM.
Their rows: CAND-38, CAND-39, CAND-66, CAND-72.
Split test (the charter's 10.5): cd_audio True: members 6 of 6, the other evaluable games of their cells 39 of 138; image_type CUE: members 6 of 6, the other evaluable games of their cells 37 of 138; multi_disc_n 1: members 6 of 6, the other evaluable games of their cells 76 of 138.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): STARCOMM (98afa4fe-003) gives the same answer as at 32 frames, AUDIO; both: gaps 8 over 2.

### FAM-6 A7 family: pin only, CANDIDATE_UCDD_HOST by state: HANG; last message: none read (6 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BLASTER!, GK1, PROJECTP, TRANSPOR, TRANTDLX, WIPEOUT.
Their rows: CAND-31, CAND-33, CAND-35, CAND-124, CAND-131.
Split test (the charter's 10.5): multi_disc_n 1: members 6 of 6, the other evaluable games of their cells 14 of 26.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed in DOSBox-X's form, not in 86Box's: TRANSPOR does not start with the pin: its title line, then DOS again with no message; one launch ended in TNT.10013, too little conventional memory, whose own figures (412624 available, 256000 to be left, 75376 needed) do not explain it. No run without uCDD with its disc.

### FAM-7 A7 family: pin only, CANDIDATE_UCDD_HOSTLOAD by time: late (10 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ADVTIN, ALIENTRI, CHASMTHE, FIROKLAW, MEGAMANX, REDRAM, SPIROU, SWIV3D, SYNDWARS, THESMURF.
Their rows: CAND-23, CAND-78, CAND-171, CAND-180, CAND-193.
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 6 games to 10. ADVTIN (15.46, 15.51 and 15.46 s) and THESMURF (11.22, 11.20 and 11.23 s) joined from the sound faults: over 10.79 s on all three takes, and their sound differs too (CAND-171, CAND-180). SPIROU joined from the pin's passes: 11.45 s on its one take (CAND-193). CHASMTHE joined from FAM-28: its game runs in protected mode, so its start on 0.9.5-a2 is within the limit and only the pin's is late.
Split test (the charter's 10.5): multi_disc_n 1: members 10 of 10, the other evaluable games of their cells 104 of 169.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed for MEGAMANX: its intro is silent with the pin and its menu sounds (no run without uCDD on the PC). Not seen for CHASMTHE: sound from 15 s, where the bench's pin took 72 to 82 s (a Pentium 133 there, 233 here).

### FAM-8 A7 family: a2 only, CANDIDATE_UCDD_AUDIO by wave: gaps (5 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BLOOD, HEROMM2D, LBA, REDRAM, XMENCHI.
Their rows: CAND-68, CAND-70, CAND-152, CAND-165.
Split test (the charter's 10.5): cd_audio True: members 5 of 5, the other evaluable games of their cells 30 of 63; image_type CUE: members 5 of 5, the other evaluable games of their cells 29 of 63.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 (22 Dec 2026, item 9 of the owner's decision of that day; plan 2cb24606, one take a game, against the game's own C0): HEROMM2D (2cb24606-001): RUNNING, sound from 6.19 s; level -0.90 dB (differs); first sound +2.58 s against C0, allowed 9.91 (agrees); wave READ_DIFFERS gaps 4 over 2; on 0.9.5-a2 CANDIDATE_UCDD_AUDIO by wave, on a3 CANDIDATE_UCDD_LEVEL by level.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): XMENCHI (98afa4fe-004) gives the same answer as at 32 frames, AUDIO; both: gaps 4 over 2. LBA (98afa4fe-022) gives the same answer as at 32 frames, AUDIO; both: gaps 18 over 2.

### FAM-9 A7 family: pin only, CANDIDATE_UCDD_AUDIO by wave: gaps (5 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: COMCON, FANTGEN, RAYMANF, TWINSEN, WITCHAVE.
Their rows: CAND-140, CAND-147.
Split test (the charter's 10.5): cd_audio True: members 5 of 5, the other evaluable games of their cells 33 of 75.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: COMCON, no gaps heard, sound from 5 s.
0.9.5-a4 (30 Dec 2026; item 4 of the owner's decision of 29 Dec 2026; emulator, dynarec off): COMCON, a pass on a2 (2 gaps in its one take, the limit itself), has 3 gaps in each of three takes (b592f64e-055, 6096673c-005 and -006); the pin has 4 in each of three. The control has none. No candidate is filed: a4 has no sweep of its own.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): COMCON (98afa4fe-017) comes out better than at 32, pass; 3 gaps over 2 in each of three takes; at 128 inside the limit. The pin at 128 (886a1d56-003): the same as at 32: 4 gaps over 2.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): COMCON at 32 has 3 gaps over 2 in 3 of 3; at 128 2 gaps, inside, in 3 of 3. The period decides it.
0.9.5-a2 twice more (30 Dec 2026; item 7 c of the owner's decision of that day; plans 886a1d56 and d420f2ac, emulator, dynarec off): COMCON has 3 gaps over the 2 allowed in both (886a1d56-013, d420f2ac-009), where its first take had 2. So a2 fails in 2 takes of 3 and a4 at 32 frames in 3 of 3: the same fault on both, not worse on a4. The sorting's table is not made again for it and still has a2 as a pass.

### FAM-10 A7 family: pin only, CANDIDATE_UCDD_SFX by sound: silent where the control sounds (5 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DESERT, LONGBOW, TYRIAN, TYRIAN20, ULTIDOMA.
Their rows: CAND-62, CAND-110, CAND-116, CAND-142, CAND-143.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not judged: DESERT freezes on a black screen without uCDD too.

### FAM-11 A7 family: a2 only, CANDIDATE_UCDD_LEVEL by level: over the control, class 2 of 3 (4.70 to 9.16 dB) (4 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DUMAST2, DUNE2, METLTECE, ULTIDOMA.
Their rows: CAND-49, CAND-56, CAND-144, CAND-151.
Split test (the charter's 10.5): image_type ISO: members 4 of 4, the other evaluable games of their cells 26 of 93; data_mode ISO/2048: members 4 of 4, the other evaluable games of their cells 26 of 93; multi_disc_n 1: members 4 of 4, the other evaluable games of their cells 42 of 93.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): DUNE2 (98afa4fe-028) gives the same answer as at 32 frames, LEVEL; 9.17 dB; at 128: 9.15 dB.

### FAM-12 A7 family: both, CANDIDATE_UCDD_HOST by state: HANG; last message: none read (5 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BSWORD1, QUARANT, RENBFJS, THEHORDE, TIMECOMM.
Their rows: CAND-76, CAND-77, CAND-133, CAND-153, CAND-163.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): 4 games to 5. TIMECOMM joined from FAM-25: the catalogue now reads its extender, DOS/4GW, from its own program file, so its bin is CANDIDATE_UCDD_HOST on both builds where it was CANDIDATE_UCDD_AUDIO; its row, CAND-153, stays as filed. The number stays.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed: QUARANT stays on the first picture of its intro film with the pin. No run without uCDD: its launcher has no disc there.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): QUARANT (98afa4fe-018) gives the same answer as at 32 frames, HOST; at 128: stands silent; control: runs with sound.

### FAM-13 A7 family: both, CANDIDATE_UCDD_LEVEL by level: under the control, class 2 of 3 (-8.31 to -3.92 dB) (4 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DEDERBY, FWARS, MKTRIL, THEPATRI.
Their rows: CAND-51, CAND-80, CAND-85, CAND-158.
Split test (the charter's 10.5): cd_audio True: members 4 of 4, the other evaluable games of their cells 52 of 164; image_type CUE: members 4 of 4, the other evaluable games of their cells 49 of 164; data_mode MODE1/2352: members 4 of 4, the other evaluable games of their cells 41 of 164; multi_disc_n 1: members 4 of 4, the other evaluable games of their cells 102 of 164.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): DEDERBY (98afa4fe-029) gives the same answer as at 32 frames, LEVEL; both: -6.05 dB.

### FAM-14 A7 family: pin only, CANDIDATE_UCDD_SFX by state: HANG; last message: none read (3 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: CONTZACK, MI2, QG3E.
Their rows: CAND-60, CAND-111, CAND-121.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 5): 4 games to 3. BALAOPOW left: the mended screen reader reads its pin takes' last screen, a JemmEx exception, as a crash where the sweep had recorded HANG, so its symptom is CRASH, a family of one (the bench's reports/families.md); its row, CAND-117, stays as filed. The number stays.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): confirmed: QG3E gives the bench's own message, "Unable to initialize your audio hardware", with the pin; its music plays. No run without uCDD on this 233 MHz PC, where its driver's wait may be too short for any card.

### FAM-15 A7 family: a2 only, CANDIDATE_UCDD_AUDIO by wave: cover (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: FXFIGHTE, XCAREXPE.
Their rows: CAND-100, CAND-129.
Changed 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2: three faults of the reader corrected): 3 games to 2. SCRMRAL left for FAM-26: a speed of exactly 0.98 is within the limit of 0.02, so its pin fails on cover alone, as its a2 does, and it shows on both builds.
Split test (the charter's 10.5): extender_version 1.97: members 2 of 2, the other evaluable games of their cells 27 of 49; cd_audio True: members 2 of 2, the other evaluable games of their cells 20 of 49; image_type CUE: members 2 of 2, the other evaluable games of their cells 18 of 49; data_mode MODE1/2352: members 2 of 2, the other evaluable games of their cells 17 of 49; multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 34 of 49.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): XCAREXPE (98afa4fe-008) gives the same answer as at 32 frames, AUDIO; cover 0.60; at 128: cover 0.69.

### FAM-16 A7 family: a2 only, CANDIDATE_UCDD_AUDIO by wave: steps back and jumps (3 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: EXTREMEA, HEXENBEY, JURASSIC.
Their rows: CAND-67, CAND-157.
Split test (the charter's 10.5): cd_audio True: members 3 of 3, the other evaluable games of their cells 43 of 105; image_type CUE: members 3 of 3, the other evaluable games of their cells 41 of 105; data_mode MODE1/2352: members 3 of 3, the other evaluable games of their cells 33 of 105; multi_disc_n 1: members 3 of 3, the other evaluable games of their cells 79 of 105.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. JURASSIC on 0.9.5-a2, takes d8ea93b5-017, d8ea93b5-018, db8eed0f-042: steps back and jumps together 274, 297, 249; of them where the control repeats itself 237, 248, 208, where chance alone would give 152, 183, 147; of one 40 ms piece 0, 0, 0, the rest larger; the net shift at the window's end -0.22, -0.42, -0.42 s. The control against its own second take: 174 steps, 140 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): not seen for JURASSIC: it runs well; a figure of the intro's percussion repeats and was taken for the music's own. No run without uCDD with its disc.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): JURASSIC on 0.9.5-a2 rests on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: JURASSIC on 0.9.5-a2, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); planted in one of these takes, the count finds 0 of ten cuts of 60 ms (still inside), 3 of ten cuts of 120 ms (over the allowance) and 4 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): JURASSIC (98afa4fe-005) comes out better than at 32, pass; steps alone: back 113 over 92, on 132 over 122; at 128 inside the limit. The pin at 128 (886a1d56-001): passes, as at 32.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): JURASSIC at 32 fails 3 of 3 on steps alone (113 back and 132 on, 133 and 164, 127 and 155, over 92 and 122); at 128 it passes 2 of 3 (85 and 120, 63 and 81) and fails once (96 and 128). By the count with long pieces (item 6 of the same decision; results/steps/steps_ac.csv), steps back and on in the new takes at 32: 0 and 2, 0 and 1; at 128: 0 and 0, 0 and 0.

### FAM-17 A7 family: a2 only, CANDIDATE_UCDD_HOSTLOAD by time: late (7 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BUBBBRI, CAPTLSM, COMCONRA, PIZZATYC, RARKANI3, RAVAGER, SHADOWWA.
Their rows: CAND-24, CAND-79, CAND-90, CAND-101, CAND-160, CAND-194.
Changed again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): 3 games to 5. RARKANI3 joined from FAM-26 and PIZZATYC from its a2's pass: both play everything the bare card plays, later than their limit.
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 5 games to 7. BUBBBRI joined from its a2's level reading, which its further takes did not repeat (1 of 3): 12.49, 11.88 and 12.52 s, over 10.00 s on all three (CAND-90). RAVAGER joined from a2's passes: 4.77 s over the 3.77 s of real mode on its one take (CAND-194). CAPTLSM was in it on 3 of 4 takes and is now over on all 4.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 (30 Dec 2026; item 4 of the owner's decision of 29 Dec 2026; emulator, dynarec off): one take of each member, three of RAVAGER. Six of the seven are still over their limits: BUBBBRI 12.8 s, CAPTLSM 11.4, PIZZATYC 16.6, RARKANI3 12.0, COMCONRA 23.6, SHADOWWA 12.9. RAVAGER is within its limit (CAND-194).
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): PIZZATYC (98afa4fe-011) gives the same answer as at 32 frames, HOSTLOAD: its first loud sound is 14.7 s late (16.6 at 32), limit 10.0 (corrected the same day; the line had SFX by its steps alone); back 37 over 20; on 76 over 31; at 128: back 48 over 20; on 86 over 31.

### FAM-18 A7 family: a2 only, CANDIDATE_UCDD_LEVEL by level: over the control, class 3 of 3 (11.85 to 13.87 dB) (3 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: KYRA1, KYRA2, LLTOC.
Their rows: CAND-53, CAND-54, CAND-55.
Split test (the charter's 10.5): sound_engine own: SB + AdLib: members 3 of 3, the other evaluable games of their cells 57 of 78; driver_file none: members 3 of 3, the other evaluable games of their cells 75 of 78; image_type ISO: members 3 of 3, the other evaluable games of their cells 17 of 78; data_mode ISO/2048: members 3 of 3, the other evaluable games of their cells 17 of 78; multi_disc_n 1: members 3 of 3, the other evaluable games of their cells 30 of 78.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): KYRA1 (98afa4fe-030) gives the same answer as at 32 frames, LEVEL; 14.50 dB; at 128: 14.03 dB.

### FAM-19 A7 family: both, CANDIDATE_UCDD_SFX by state: EXITED; last message: C:\> (1 game; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: STARCRUS.
Their rows: CAND-127.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): 3 games to 2. WINGCOMM left for FAM-37: the catalogue now reads its extender, Origin's JEMM, from its own files, so its bin is CANDIDATE_UCDD_HOST where it was CANDIDATE_UCDD_SFX. The split test is the bench's for the two (it read 3 of 3 and 19, 19 and 26 of 51 before). The number stays.
Changed 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): 2 games to 1. METLTECB left for FAM-37: the catalogue now has a signature for its extender, X-32 by its author's line, so its bin is CANDIDATE_UCDD_HOST where it was CANDIDATE_UCDD_SFX. The filed families are of two games or more; the row stays for its number, and STARCRUS's row, CAND-127, carries the report.
Split test (the charter's 10.5): one game.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): STARCRUS (98afa4fe-039) gives the same answer as at 32 frames, SFX; both: ended silent; control: runs with sound.

### FAM-20 A7 family: a2 only, CANDIDATE_UCDD_AUDIO by state: EXITED; last message: C:\> (0 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: none.
Their rows: none.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, items 6 and 8): 2 games to 1. STARGUNN left for FAM-3 (its line there). The filed families are of two games or more; the row stays for its number, and GTRACING's row, CAND-40, carries the report.
Changed 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): 1 game to none. GTRACING left for FAM-3 (its line there). The row stays for its number.
Split test (the charter's 10.5): no game.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-21 A7 family: a2 only, CANDIDATE_UCDD_LEVEL by level: over the control, class 1 of 3 (0.08 to 2.99 dB) (3 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: BLAKESTA, STELLAR7, TERMRAMP.
Their rows: CAND-105, CAND-113, CAND-119.
Split test (the charter's 10.5): driver_file none: members 3 of 3, the other evaluable games of their cells 26 of 39; multi_disc_n 1: members 3 of 3, the other evaluable games of their cells 15 of 39.
Changed 3 Dec 2026 (the owner's decision of that day on the 10:37Z report, item 2): 2 games to 3. TERMRAMP joined: its a2 level held on its retakes (plan e964bd8c, judged 3 Dec 2026) and reads over the control, class 1 of 3; its row, CAND-119, stays as filed. The split test is the bench's for the three (it read 2 of 2 and 5 of 23 before). The number stays.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): STELLAR7 (98afa4fe-031) gives the same answer as at 32 frames, LEVEL; 0.93 dB; at 128: 1.02 dB.

### FAM-22 A7 family: a2 only, CANDIDATE_UCDD_SFX by sound: silent where the control sounds (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ALIENBRT, ISHAR1.
Their rows: CAND-59, CAND-126.
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 84 of 87.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): ISHAR1 (98afa4fe-009) gives the same answer as at 32 frames, SFX; both: runs silent; control: runs with sound.

### FAM-23 A7 family: a2 only, FLAKY_CANDIDATE_UCDD_AUDIO by wave: gaps (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ETERNAM, FANTGEN.
Their rows: CAND-42.
Split test (the charter's 10.5): cd_audio True: members 2 of 2, the other evaluable games of their cells 43 of 138; image_type CUE: members 2 of 2, the other evaluable games of their cells 41 of 138; data_mode MODE1/2352: members 2 of 2, the other evaluable games of their cells 32 of 138; multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 80 of 138.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): FANTGEN (98afa4fe-033) gives the same answer as at 32 frames, pass.

### FAM-24 A7 family: a2 only, FLAKY_CANDIDATE_UCDD_HOSTLOAD by time: late (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ALIENTRI, WC4POF.
Their rows: CAND-24, CAND-122.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): ALIENTRI (98afa4fe-034) comes out better than at 32, pass; first sound 10.3 s late, limit 9.9; at 128 5.8 s. On a2 at 32 it came and went: 10.23 and 8.51 s. The pin at 128 (d420f2ac-002): better than at 32: first sound 9.2 s late, limit 10.6 (14.5 to 16.3 s in four takes at 32).
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): ALIENTRI at 32 is late in 3 of 3 (first sound 10.27, 10.29, 10.29 s after the control's, limit 9.91); at 128 in time in 3 of 3 (5.81, 5.85, 5.86). The period decides it.

### FAM-25 A7 family: both, CANDIDATE_UCDD_AUDIO by state: HANG; last message: none read (1 game; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: STONKEEP.
Their rows: CAND-148.
Changed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): 2 games to 1. TIMECOMM left for FAM-12 (its line there). The filed families are of two games or more; the row stays for its number, and STONKEEP's row, CAND-148, carries the report.
Split test (the charter's 10.5): one game.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): STONKEEP (98afa4fe-040) gives the same answer as at 32 frames, AUDIO; both: stands silent; control: runs with sound.

### FAM-26 A7 family: both, CANDIDATE_UCDD_AUDIO by wave: cover (1 game; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: SCRMRAL.
Their rows: CAND-98.
Changed 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2: three faults of the reader corrected): 2 games to 4. SCREAMR2 joined from FAM-31 and SCRMRAL from FAM-15: a speed of exactly 1.02 or 0.98 is within the limit of 0.02, so both fail on cover alone, on both builds. The number stays.
Changed again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): 4 games to 1. BCRACERS passes on every build; RARKANI3 passes on the pin and its a2 is late (FAM-17); SCREAMR2 is late on both builds (FAM-28). SCRMRAL stays: its pin is held on the old count (its row says why) and its a2 still fails. The filed families are of two games or more; the row stays for its number, and CAND-98 carries the report.
Split test (the charter's 10.5): one game.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SCRMRAL (98afa4fe-068) gives the same answer as at 32 frames, AUDIO; cover 0.62; at 128: cover 0.73.

### FAM-27 A7 family: both, CANDIDATE_UCDD_AUDIO by wave: steps back and jumps (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: SPIREXC, TINCM2.
Their rows: CAND-43, CAND-106.
Split test (the charter's 10.5): cd_audio True: members 2 of 2, the other evaluable games of their cells 14 of 103; image_type CUE: members 2 of 2, the other evaluable games of their cells 13 of 103; data_mode MODE1/2352: members 2 of 2, the other evaluable games of their cells 12 of 103; multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 40 of 103.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: TINCM2, no stutter heard, sound from 20 s.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): TINCM2 (98afa4fe-020) gives the same answer as at 32 frames, AUDIO; at 128: back 59 over 43; on 69 over 54.

### FAM-28 A7 family: both, CANDIDATE_UCDD_HOSTLOAD by time: late (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: SCREAMER, SCREAMR2.
Their rows: CAND-23, CAND-24, CAND-97.
Changed again 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 3: cover counted from each take's own first loud sound where the two open with the same material, the late start read by itself): 2 games to 3. SCREAMR2 joined from FAM-26: from its first loud sound nothing is missing, and it starts 15.77 to 20.40 s late.
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 3 games to 2. CHASMTHE left for FAM-7: CHASM.EXE only starts PS10.EXE, a protected-mode program (Borland's extender; read by hand), and against that mode's limit of 9.91 s its four takes on 0.9.5-a2 (9.17, 4.3, 4.4 and 7.6 s) are not late.
Split test (the charter's 10.5): driver_file HMIDET.386 HMIDRV.386 HMIMDRV.386: members 2 of 2, the other evaluable games of their cells 18 of 37; cd_audio True: members 2 of 2, the other evaluable games of their cells 18 of 37; image_type CUE: members 2 of 2, the other evaluable games of their cells 17 of 37; data_mode MODE1/2352: members 2 of 2, the other evaluable games of their cells 15 of 37; multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 30 of 37.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): SCREAMR2 (98afa4fe-035) gives the same answer as at 32 frames, HOSTLOAD; late: first loud sound 16.0 s after the control's; at 128: 11.7 s; limit 9.9. Speed 0.94 at 32, as the control at 128. The pin at 128 (886a1d56-005): the same as at 32: 18.8 s late, limit 10.6 (19.3 to 20.4 s in three takes at 32).

### FAM-29 A7 family: both, CANDIDATE_UCDD_LEVEL by level: under the control, class 3 of 3 (-3.71 to -0.57 dB) (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DARKLAND, PRIMALRA.
Their rows: CAND-86, CAND-136.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): PRIMALRA (98afa4fe-036) fails by another measure than at 32, SFX; 0.87 dB louder, match 0.89; at 128 the level agrees, match 0.90 and gaps 11 over 9. The pin at 128 (886a1d56-008): the same as at 32: 3.71 dB softer (3.43 at 32) and 15.1 s late, limit 10.8.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): PRIMALRA fails by match at both, 3 of 3 (at 32 0.89, 0.89, 0.86; at 128 0.90, 0.85, 0.94), and by level (0.87 dB louder) on the one take at 32 where it was read: the period makes no difference to the verdict.

### FAM-30 A7 family: pin only, CANDIDATE_UCDD_AUDIO by sound: silent where the control sounds (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: CREATURE, TRACKATT.
Their rows: CAND-99, CAND-128.
Split test (the charter's 10.5): cd_audio True: members 2 of 2, the other evaluable games of their cells 18 of 47.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: CREATURE sounds with the pin once its own setup has named the card (Sound Blaster 16, General MIDI for music). The bench's takes run the library's file, so the two are not the same run. New: a crackle that grows during the intro (below, AKIT on the PC).
Hardware, the second kit (A4KIT, 29 Dec 2026): CREATURE's crackle on the pin again: "A4KIT on the PC", below.

### FAM-31 A7 family: pin only, CANDIDATE_UCDD_AUDIO by wave: cover (1 game; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: STREETRA.
Their rows: CAND-146.
Changed 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2: three faults of the reader corrected): 2 games to 1. SCREAMR2 left for FAM-26. The filed families are of two games or more; the row stays for its number, and STREETRA's row, CAND-146, carries the report.
Split test (the charter's 10.5): one game.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-32 A7 family: pin only, CANDIDATE_UCDD_AUDIO by wave: gaps, steps back and jumps (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: HEXENBEY, LBA.
Their rows: CAND-68, CAND-157.
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 11 of 64; cd_audio True: members 2 of 2, the other evaluable games of their cells 29 of 64; image_type CUE: members 2 of 2, the other evaluable games of their cells 28 of 64; data_mode MODE1/2352: members 2 of 2, the other evaluable games of their cells 21 of 64; multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 51 of 64.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: LBA, no gaps heard, sound from 3 s, its setup run first.

### FAM-33 A7 family: pin only, CANDIDATE_UCDD_AUDIO by wave: speed slow (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: QUAKEM1, WARCRAFD.
Their rows: CAND-73, CAND-139.
Changed 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2: three faults of the reader corrected): the symptom reads "speed slow" where it read "speed fast". The figures are as before (QUAKEM1 1.03 to 1.04, WARCRAFD 1.10): they are the build's time over the control's, so above 1.00 the build plays slower. The members and the number stay.
Split test (the charter's 10.5): cd_audio True: members 2 of 2, the other evaluable games of their cells 33 of 63.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: QUAKEM1, no drag heard. The bench's three takes read 1.03, 1.04 and 1.15; 3 to 4 percent is small for an ear.

### FAM-34 A7 family: pin only, CANDIDATE_UCDD_AUDIO by wave: steps back and jumps (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: HIST1914, MM6.
Their rows: none filed (each member reads as its row says).
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 123 of 126; cd_audio True: members 2 of 2, the other evaluable games of their cells 14 of 126.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Note 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 3: arithmetic on the stored takes; nothing moves by it, and whether the counts change is decided after the PC): this fault rests on counts of steps back and jumps alone. HIST1914 on the pin, takes d8ea93b5-065, d8ea93b5-066, fce952ae-011: steps back and jumps together 105, 102, 182; of them where the control repeats itself 76, 75, 118, where chance alone would give 37, 34, 64; of one 40 ms piece 3, 9, 11, the rest larger; the net shift at the window's end +0.07, +0.00, -0.11 s. The control against its own second take: 2 steps, 1 of them in its repeats. MM6 on the pin, takes c7cfcb37-116, d8ea93b5-071, d8ea93b5-072: steps back and jumps together 82, 70, 57; of them where the control repeats itself 52, 51, 36, where chance alone would give 8, 12, 10; of one 40 ms piece 0, 1, 0, the rest larger; the net shift at the window's end -0.14, -0.17, -0.33 s. The control against its own second take: 23 steps, 16 of them in its repeats. "Where the control repeats itself": the control's own sound at the place the build should have reached is alike, 0.90 or more, to the sound it did play.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not seen: HIST1914, no repeats named; some sounds of the intro are cut short. No run without uCDD.
Note 30 Dec 2026 (the owner's decision of that day on the 09:42Z report, item 3): HIST1914 on the pin and MM6 on the pin rest on steps alone; the listening of 30 Dec did not ask about clicks, skips or repeats and missed five of six planted faults, so it clears nothing and proves nothing. The result stands as it is.
Read again 31 Dec 2026 (item 6 d of the owner's decision of 30 Dec 2026 on the 21:18Z report; arithmetic on the stored takes; no bin moves) by the count that also asks pieces of 400 ms: HIST1914 on the pin, three takes: 0 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (2 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 0, 4, 4; planted in one of these takes, the count finds 2 of ten cuts of 60 ms (still inside), 2 of ten cuts of 120 ms (still inside) and 4 of ten repeats of 120 ms (over the allowance). MM6 on the pin, three takes: 1 and 0, 0 and 0, 0 and 0 steps back and on, inside the allowance in each (1 and 2 allowed); places where a long piece does not fit, which the count cannot judge: 3, 1, 3; planted in one of these takes, the count finds 5 of ten cuts of 60 ms (over the allowance), 4 of ten cuts of 120 ms (over the allowance) and 5 of ten repeats of 120 ms (over the allowance). Inside the allowance does not show that there is no step.

### FAM-35 A7 family: pin only, CANDIDATE_UCDD_LEVEL by level: over the control, class 1 of 3 (0.08 to 2.99 dB) (2 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: EXTREMEA, KYRA1.
Their rows: CAND-53, CAND-81.
Split test (the charter's 10.5): multi_disc_n 1: members 2 of 2, the other evaluable games of their cells 105 of 168.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-36 A7 family: pin only, CANDIDATE_UCDD_SFX by wave: steps back and jumps (7 games; by rule, 11 Nov 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DESCENT, DRAGONLO, LETHALWE, MASTORI, PIZZATYC, PPERSIA2, PQ3.
Their rows: CAND-104, CAND-160, CAND-199, CAND-200, CAND-203, CAND-206, CAND-207.
Changed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): 2 games to 3. THESMURF joined on the pin (CAND-180): a pass until its sound was compared, over the limit on all three takes.
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 3 games to 2. THESMURF left for FAM-7: on the pin it starts late on all three takes, and a late start is read before the sound. Its sound still differs on all three (CAND-180).
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 5): 2 games to 7. Each a pass whose sound differed on one take; with two further takes it is over the limit on two or three of three: DRAGONLO (CAND-203, 3 of 3), LETHALWE (CAND-199, 2 of 3), MASTORI (CAND-206, 3 of 3), PPERSIA2 (CAND-200, 3 of 3), PQ3 (CAND-207, 3 of 3). Two takes each of the CD-only build (the pin's source without the virtual sound card and the DPMI host): over the limits there too, LETHALWE and PQ3; as the bare card, DRAGONLO and MASTORI; PPERSIA2 over them by a little, with a third of the pin's steps.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware (AKIT, the PC with the CT2291, 28 and 29 Dec 2026): not judged: PIZZATYC is garbled on this card without uCDD (runs 3 and 39); with the pin it starts at 7 s, as without.

### FAM-37 A7 family: both, CANDIDATE_UCDD_HOST by state: EXITED; last message: C:\> (3 games; by rule, 22 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: IHNMAIMS, METLTECB, WINGCOMM.
Their rows: CAND-25, CAND-26, CAND-109.
Filed 22 Dec 2026 (the owner's decision of that day on the 03:07Z report, item 8): WINGCOMM came from FAM-19 with its corrected extender, and shares its builds, bin, first measure and symptom with IHNMAIMS, a family of one until then. The symptom is the prompt after the game's own message, and the two messages differ: "EMS driver is not VCPI compliant." (WINGCOMM) and a memory message (IHNMAIMS).
Changed 23 Dec 2026 (the owner's decision of 22 Dec 2026 on the 08:08Z report, item 5): 2 games to 3. METLTECB joined from FAM-19: the catalogue now has a signature for its extender, X-32 by its author's line, so its bin is CANDIDATE_UCDD_HOST where it was CANDIDATE_UCDD_SFX; its message is a third, "Memory::expand: Hole found in memory". The number stays.
Split test (the charter's 10.5): image_type ISO: members 3 of 3, the other evaluable games of their cells 23 of 62; data_mode ISO/2048: members 3 of 3, the other evaluable games of their cells 23 of 62; multi_disc_n 1: members 3 of 3, the other evaluable games of their cells 50 of 62.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
Hardware, 0.9.5-a4 (A4KIT, the PC with the CT2291, 29 Dec 2026): confirmed for WINGCOMM: it gives up by itself after some seconds, as on the bench. Without a driver it plays on this PC (AKIT, run 34).
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): WINGCOMM (98afa4fe-006) gives the same answer as at 32 frames, HOST; both: ended silent; control: runs with sound.

### FAM-38 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: steps back and jumps (12 games; by rule, 24 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: ADVTIN, AMBSORI, DOOM, FRONTIER, GHOSTBU2, IRONASSA, LEMM2, PQ4, SQ6, THESMURF, VINYLGOD, XCOMUF.
Their rows: CAND-34, CAND-36, CAND-161, CAND-162, CAND-171, CAND-180, CAND-195, CAND-197, CAND-198, CAND-201, CAND-202, CAND-205.
Filed 24 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 2): PQ4's first take read a speed of exactly 0.98 as over the limit of 0.02 by a rounding error of the reader; without it the game fails on steps back alone (36, 37 and 31 over 23 on its three takes), as XCOMUF does.
Changed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): 2 games to 3. FRONTIER joined on 0.9.5-a2 (CAND-36): a pass until its sound was compared, over the limit on all three takes.
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): 3 games to 4. ADVTIN joined on 0.9.5-a2: its two builds had one row for the same fault, but on the pin it is now a late start first (FAM-7).
Changed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 5): 4 games to 12. Each a pass whose sound differed on one take; with two further takes it is over the limit on two or three of three: AMBSORI (CAND-202, 3 of 3), DOOM (CAND-195, 2 of 3), GHOSTBU2 (CAND-197, 3 of 3), IRONASSA (CAND-198, 3 of 3), LEMM2 (CAND-205, 3 of 3), SQ6 (CAND-34, 3 of 3), THESMURF (CAND-180, 3 of 3), VINYLGOD (CAND-201, 3 of 3). Two takes each of the CD-only build (the pin's source without the virtual sound card and the DPMI host): over the limits there too, GHOSTBU2, IRONASSA, LEMM2 and VINYLGOD; as the bare card, AMBSORI, SQ6 and THESMURF; DOOM within them, but not settled. 0.9.5-a2 has no such build, so this does not say where its steps come from.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): XCOMUF (98afa4fe-007) comes out better than at 32, pass; steps alone: on 53 over 43; at 128 inside the limit. The pin at 128 (d420f2ac-001): the same as at 32: 5.40 dB softer (4.97 at 32); steps back 46 over 36, on 62 over 43. AMBSORI (98afa4fe-013) comes out better than at 32, pass; steps alone: back 64 over 15, on 96 over 27; at 128 inside the limit. LEMM2 (98afa4fe-014) gives the same answer as at 32 frames, SFX; back 39 over 15; on 66 over 25; at 128: back 36 over 15; on 67 over 25.
0.9.5-a4, three takes at each period (31 Dec 2026; item 4 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan ac917876 beside the earlier takes, emulator, dynarec off, each take against the game's stored control): AMBSORI at 32 fails 3 of 3 on steps alone (64 back and 96 on, 14 and 39, 39 and 79, over 15 and 27); at 128 it passes 2 of 3 (1 and 4, 0 and 1) and fails once (73 and 99). By the count with long pieces (item 6 of the same decision; results/steps/steps_ac.csv), steps back and on in the new takes at 32: 0 and 0, 0 and 0; at 128: 0 and 0, 0 and 0. XCOMUF at 32 fails 2 of 3 on steps alone (34 and 53, 38 and 51, over 36 and 43; 31 and 41 pass); at 128 it passes 2 of 3 (30 and 32, 25 and 31) and fails once (38 and 50). By the count with long pieces (item 6 of the same decision; results/steps/steps_ac.csv), steps back and on in the three takes at 32: 2 and 1, 0 and 0, 0 and 1 (1 and 3 allowed: over in one of three); at 128: 0 and 3, 0 and 4, 0 and 6 (over in two of three). The takes at 32 are not to be read as clean: about half of the places where a short piece steps have a long piece that fits nowhere (31, 28 and 24 places; at 128 0, 0 and 1), so the count cannot judge them. Of the 13 steps counted at 128 seven are of 46 ms, between the same two places, and four moments (27.0, 32.3, 34.3 and 76.9 s) have one in two takes.

### FAM-39 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: match (3 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: MAGCAND1, SMRAILTD, WIZBALL.
Their rows: CAND-183, CAND-186, CAND-188.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): driver_file none: members 3 of 3, the other evaluable games of their cells 123 of 147.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): WIZBALL (98afa4fe-032) gives the same answer as at 32 frames, SFX; match 0.91; at 128: speed 0.95.

### FAM-40 A7 family: pin only, CANDIDATE_UCDD_SFX by wave: match (3 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: FLY1984, GREATESC, ISHAR1.
Their rows: CAND-59, CAND-174, CAND-176.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): driver_file none: members 3 of 3, the other evaluable games of their cells 86 of 89.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-41 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: cover, gaps (2 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: SIMCITY2, TINCM1.
Their rows: CAND-94, CAND-192.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 79 of 138.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): TINCM1 (98afa4fe-037) gives the same answer as at 32 frames, SFX; cover 0.81; gaps 7 over 2; at 128: cover 0.82; gaps 6 over 2.

### FAM-42 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: gaps (2 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DUKE3D, TNFSSE.
Their rows: CAND-173, CAND-181.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 18 of 20.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): DUKE3D (98afa4fe-067) gives the same answer as at 32 frames, SFX; gaps 7 over 5; at 128: gaps 6 over 5.

### FAM-43 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: gaps, match (2 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: STARCON2, TRAFFICD.
Their rows: CAND-182, CAND-190.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): sound_engine own: SB + AdLib: members 2 of 2, the other evaluable games of their cells 58 of 76; driver_file none: members 2 of 2, the other evaluable games of their cells 73 of 76.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): STARCON2 (98afa4fe-038) gives the same answer as at 32 frames, SFX; match 0.84; speed 0.97; gaps 5 over 2; at 128: match 0.86; gaps 9 over 2.

### FAM-44 A7 family: a2 only, CANDIDATE_UCDD_SFX by wave: speed slow, steps back and jumps (2 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: DESCENT, PACIN-T.
Their rows: CAND-104, CAND-179.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): PACIN-T was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes. DESCENT was a family of one before.
Split test (the charter's 10.5): none found.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.
0.9.5-a4 as its author builds it, at 128 frames (30 Dec 2026; item 2 of the owner's decision of that day; plan 98afa4fe, one take a game, emulator, dynarec off): PACIN-T (98afa4fe-010) gives the same answer as at 32 frames, SFX; speed 1.15; back 28 over 20; on 49 over 30; at 128: speed 1.14; back 33 over 20; on 51 over 30.

### FAM-45 A7 family: pin only, CANDIDATE_UCDD_SFX by wave: speed fast (2 games; by rule, 25 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: KQ2, WIZBALL.
Their rows: CAND-183, CAND-185.
Filed 25 Dec 2026 (the owner's decision of 23 Dec 2026 on the 08:19Z report, item 4): each member was a pass until its sound was compared with its control's; read against the game's own second control, with two further takes.
Split test (the charter's 10.5): driver_file none: members 2 of 2, the other evaluable games of their cells 49 of 70.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### FAM-46 A7 family: pin only, FLAKY_CANDIDATE_UCDD_HOSTLOAD by time: late (2 games; by rule, 26 Dec 2026; open)

- decides = "silent: the owner's decision of 10 Nov 2026 on the 22:11Z report item 5 (a family by rule: the builds, the bin and its first differing measure, the symptom); each member's own row keeps its decides"
- searched = "terms: fork fix, upstream regression, merge base, base build; hits: 1 in 1 documents (FIRE 1); 10 Nov 2026"
Members: CAPTLSM, CARMAGED.
Their rows: CAND-65, CAND-79.
Filed 26 Dec 2026 (the owner's decision of 26 Dec 2026, item 2: a late start is judged on the limit of the extender of the program that runs the game, one set for every build): CAPTLSM, a pass on the pin before, is late on one take of two (17.57 and 10.23 s, the limit 10.79 s) and joins CARMAGED (21.67 and 2.63 s, the limit 10.55 s), which stood alone.
Split test (the charter's 10.5): extender_version 1.97: members 2 of 2, the other evaluable games of their cells 48 of 95.
Evidence: the members' rows; the bench's reports/families.md and results/sweep/families_ac.csv. Hardware: UNCONFIRMED.

### CTRL-ONLY A6 sweep: games that run under uCDD and not under the control (a list, no verdict; from 5 Nov 2026)

the owner, 5 Nov 2026: "Control failures where only the bare card fails (Pirates! Gold, Bruce Lee) are listed for A7 and for the docs as "runs under uCDD, not under the control", cause unread, no verdict."
- PIRATES (b07, acca1005-031 to -033): C0 "A PAGE FAULT HAS OCCURRED DUE TO INSUFFICIENT MEMORY"; the pin and a2 run with sound. Cause unread.
- BRUCELEE (b08, eecd58bf-097 to -099): C0 restarts the machine 3.7 s after its title, again on every boot (9 boots in the window); the pin and a2 run to the game's play screen, silent. Cause unread.
the owner, 6 Nov 2026 (question 68): "FLYINGTI: control fails, control-only list." So the list also takes a game whose control fails where uCDD fails too; its entries say which builds fail.
- FLYINGTI (b14, 6d5d7c39-046 to -048; DOS/4GW 1.97 by its banner, version UNKNOWN in the catalogue): C0 and the pin "DOS/4GW Professional error (2001): exception 0Eh (page fault)" 3.4 to 3.8 s in; a2 stops at the DOS/4GW banner. The control fails, and both uCDD builds fail too. Cause unread. SLIPSTRE (b05, cd5dead2) has the same states (C0 and the pin CRASH, a2 HANG); it is not on this list, since no decision names it (question 69: the control fails, by rule or by name).
- MCKIDS (b15, ebdee792-004 to -006): C0 boots, then stays black and silent to the end of the window; the pin and a2 play the Virgin intro with sound (first sound 9.49 and 9.52 s). Cause unread; to the re-runs (the 2-of-3 rule).
- SF2 (b15, ebdee792-034 to -036): C0 "JemmEx: exception 0D occured at CS:EIP=53E1:000002D9, ERRC=00000000 ... Press ESC to abort program" (40-column text); the pin and a2 run with sound. Cause unread; to the re-runs.

### FLAKY-1 Tier 2, T2X-PICHOLD and T2X-PICHOLD12: 2 of 10 and 1 of 10 runs under C2 lose 20 ms of the 2 kHz tone in silence of the recorder stall's shape (filed 27 Oct 2026, closed the same day: recorder insertions)

Pinned: count-position 546b389 (C2 hash UCDD.EXE 03d92066, UCDDHOST.BIN 447ace33). Bin: FLAKY (the owner, 27 Oct 2026; project_a.md has no FLAKY bin: as on 25 Oct, "9/10 is FAIL with the count" carries it), until the host's record can be cited.
Rule (the owner, 27 Oct 2026): the capture's shape cannot tell a recorder stall from a refill uCDD missed inside one 86Box buffer period, so under C2 a "stall" is a FAIL unless the recorder's host-side record shows a stall at the same instant. Runs before 27 Oct have no such record; the record exists from bench 565a960 (runs/rec/alrec.c, alrec.txt beside each sound.wav).
Rate: T2X-PICHOLD (IRQ 4) plan 7211c04e reverts to 8 of 10: -006 and -009's first captures FAIL (their retakes' passes do not count); T2X-PICHOLD12 (IRQ 12) plan 7ae43d11: 9 of 10, -003's first take FAIL (the same rule, applied the same way; the owner named 7211c04e). Over PICHOLD's 20 C2 runs, 3 (15 %). C0 (27312daa, 1985f3dc): 0 of 20.
Observed: each a band drop of the 2 kHz tone read 20 or 21 ms, 896 exact zeros (18.67 ms) on every channel after a straight fade, ending on 86Box's 20 ms buffer edge; the closing beep +0.020 s in each. tonecheck now: `FAIL PICHOLD tonecheck: a band drop holding silence of the recorder stall's shape MIX+11.666 s 2000 Hz 20 ms, and no host record for the run: under C2 a FAIL (the owner, 27 Oct 2026)` (and +11.016 s, +0.916 s).
The six C2 recorder faults since the Logo=0 bench (runs/stalls.py; case, run, position, hold at that moment):
- T1-PLAY23, ccb39d17-410 (first capture, kept as .stall1): the capture broken, the closing beep +0.060 s; no silence, so no position in the capture (the break shows only at the closing beep, between PLAY and END); T1.EXE holds no interrupt. Still HARNESS_ERROR: a closing beep out of place is the recorder's clock, not a silence's shape (my reading of the rule; asked in STATE).
- T1-PLAY23, ccb39d17-403: 18.67 ms at PLAY+6.666 s (1.67 s after the track 2/3 boundary); no hold. Under the gap rule's 20 ms: PASS stands.
- T1-PLAY23, ccb39d17-405: 18.67 ms at PLAY+5.186 s (0.19 s after the track 2/3 boundary); no hold. PASS stands, as -403.
- T2X-PICHOLD, 7211c04e-006 (first capture): MIX+11.666 s, FREE+0.681 s: no hold active (the last ended about 725 ms before). FAIL.
- T2X-PICHOLD, 7211c04e-009 (first capture): MIX+11.016 s, FREE+0.031 s: no hold active (the last ended about 75 ms before). FAIL.
- T2X-PICHOLD12, 7ae43d11-003 (first take, .stall1): MIX+0.916 s, 73 ms before HOLD: no hold yet. FAIL.
None fell while a line was held.
Related (the owner, 26 Oct 2026): the author's 0.9.4-a2, RELEASE-NOTES.md:158, the 128-frame period against a mouse driver holding its interrupt for several milliseconds; 0.9.4-a6, RELEASE-NOTES.md:98, three output periods in the ring against a mouse driver keeping interrupts off longer than one period (the F2 ring row: the sound during a hold is not fixed by the ring).
Next: PICHOLD and PICHOLD12 under C2 again with alrec.txt (bench 565a960 on), so a stall can be read against the host's record. Evidence: emulator (plans 7211c04e, 7ae43d11), dynarec off. Hardware: UNCONFIRMED.

Closed (the owner, 27 Oct 2026): a missed refill cannot move the closing beep; only samples the recorder adds can. A silence whose buffer-rounded length equals the closing beep's lateness is the recorder's insertion (HARNESS_ERROR); with the beep on time it is the guest's (FAIL). All six faults above are insertions: -403, -405, 7211c04e-006, -009 and 7ae43d11-003 each 18.67 ms of silence, 20 ms in whole buffers, the closing beep +0.020 s; ccb39d17-410 +0.060 s with no silence (buffers played again). tonecheck now (bench c426591): `HARNESS_ERROR PICHOLD tonecheck: recorder insertion, not judged: silence at 24.52 s, 18.67 ms (20 ms in whole buffers), the closing beep +0.020 s late (no host record)`. So PICHOLD (7211c04e) and PICHOLD12 (7ae43d11) return to their clean re-run results, 10 of 10 each, the re-takes standing; the C2 rule this row was filed under is retired (STALLCAL, rule 7 form).

### 86CUE2048: 86Box misreads a CUE sheet whose data track has 2048-byte sectors (an emulator limitation; found 25 Oct 2026)

- Seen [86Box] while setting Project A's C0 control for gate A2 (OAKCDROM
  and MSCDEX 2.25 on 86Box's own ATAPI drive, development run t1dev-c0,
  not recorded; 86Box 6.0 build 9001, dynarec off). On T1A
  (fixtures/synth: TRACK 01 MODE1/2048, 538 sectors, then five AUDIO
  tracks, track 6 behind PREGAP 00:02:00) the lead-out comes out at
  02:10:18 (Audio Disk Info) and the volume size 9618, where the sheet
  gives 02:11:13 and 9688: the BIN's 22269824 bytes taken as 2352-byte
  sectors (9468) plus the 150-sector gap. The track starts (Audio Track
  Info) are right. On T1B, the same disc with the data track MODE1/2352,
  86Box reads 02:11:13 and 9688.
- Also, on both discs: a cooked READ LONG across the end of the data track
  into the first audio sector returns no error (status 0100h), where the
  pinned build answers 8108h with nothing written past the end. A real
  drive refuses a cooked read of an audio sector; 86Box's drive is no
  reference for it.
- Rule (the owner, 25 Oct 2026): T1A stays the C2 disc (uCDD reads the sheet
  as written); T1B is the C0 control disc; any C0 result on a CUE with a
  2048-byte data track is not a control until the second emulator agrees
  (tightening r3, T6).
- Not ours to fix (86Box's CUE loader); nothing in uCDD changes. Evidence:
  emulator (development runs t1dev-c0 and t1dev-c0b, 25 Oct). Hardware:
  not applicable.

### 86SMM: 86Box's 8259 has no special mask mode outside the IBM 5140 (an emulator limitation; found 26 Oct 2026)

- Seen [86Box] writing Project A's T2X-PICSMM (gate A3), development run
  t2dev-c0p (not recorded; 86Box 6.0 build 9001, dynarec off): on C0, with
  IRQ 0 in service, IRQ 0 masked and OCW3 68h written (special mask mode),
  F2h's interrupt on IRQ 5 does not come until IRQ 0 is ended. The 8259A:
  "In the special Mask Mode, when a mask bit is set in OCW1, it inhibits
  further interrupts at that level and enables interrupts from all other
  levels (lower as well as higher) that are not masked" (8259:669-673). The
  first phase (the fully nested mode, 8259:615-617) behaves.
- 86Box's source (src/pic.c, master, read 26 Oct 2026): OCW3 bits 6:5 set
  `special_mask_mode`, and a non-specific EOI skips a masked in-service
  level; but `find_best_interrupt()` lets a masked in-service level stop
  blocking lower ones only when the board is the IBM 5140 (`PIC_IBM5140`);
  on every other board an in-service level blocks every lower request.
- So on this bench C0 cannot validate T2.EXE PICSMM's second phase, and a
  C2 result cannot be told from the emulator's: under C2 the case gave the
  same 0 (the driver also drops OCW3 68h, irq.asm:456-466: its comment,
  450-454, keeps special mask mode for the physical controller, which
  serves the mixer). Nothing in uCDD changes. Evidence: emulator (the
  development run) and 86Box's source. Hardware: not run.
- The second emulator has it (read 26 Oct 2026): DOSBox-X 2025.02.01, the
  build T6 installed, src/hardware/pic.cpp: OCW3 bit 6 with bit 5 sets
  `special` (write_command), and `PIC_Controller::check_for_irq()` and
  `PIC_runIRQs()` scan to level 8 instead of stopping at the highest level
  in service when it is set (`special?8:active_irq`), so a lower request
  comes while a higher level is in service; its rule is wider than the
  document's (any unmasked level not in service, not only beside a masked
  one), the same for PICSMM2. the owner's decision (26 Oct 2026, question
  12): PICSMM split; PICSMM1 (the fully nested mode) runs on the bench;
  PICSMM2's control is DOSBox-X's path (EMUSRC, grade emulator), read, not
  run (T6 wires no runner); the CT2291 in AKIT judges, and the case is on
  the AKIT list (STATE).
- Hardware (AKIT, 28 Dec 2026): the PC's 8259 has special mask mode as the data sheet says (A03 PASS, F2h's interrupt
  during it). 86Box is wrong here. With the pin the same case fails on the same PC (B03, B14), so "Nothing in uCDD
  changes" above no longer stands (the old text kept, rule 7): CAND-209.

### 86DMAPAGE: with JemmEx loaded, an 8-bit block that crosses the 64 KB page reads back 1000h on 86Box, on DOSBox-X and on the PC; without it both emulators wrap (found 26 Oct 2026 as an emulator disagreement; answered on the bench 29 Dec 2026)

- Seen [86Box] writing Project A's T2.EXE SC8 (gate A3), development runs
  t2dev-sc8c0 and t2dev-page (not recorded; 86Box 6.0 build 9001, dynarec
  off), C0 (86Box's own SB16 and 8237, no uCDD): a 4096-byte 14h block
  programmed at F800h in a page (channel 1, mode 49h, the page register
  set once) plays its first 2048 bytes and then the bytes beyond the page
  (silence there: a gap of 186 ms a block at 11025 Hz, 93 at 22050, edges
  ringing; RMS -19 dBFS in the first half, -37 dBFS in the second, where
  the page's start held a 1378 Hz square), and its interrupt comes each
  block. The channel's current address reads back 0000h straight after
  F800h was written, and 1000h after the block.
- The 8237A: the current address register is 16 bits and the page lies
  outside it (8237:405-410); a transfer cannot straddle a page and wraps in
  it (SBG:1285-1294). 86Box's own source at master (src/dma.c,
  dma_channel_read_legacy and dma_advance_n, read 26 Oct 2026) masks an
  8-bit channel's address to 16 bits and keeps the page: it should wrap,
  so this build and that source disagree; not traced further.
- The second emulator wraps (read 26 Oct 2026): DOSBox-X 2025.02.01,
  src/hardware/dma.cpp, DmaChannel::Read masks the current address with
  `dma_wrapping` (0xffff by default) before and after each advance and
  never moves the page base; ports 0-7 read the current address back.
- A verdict 86Box and the second emulator disagree on is a finding, not a
  choice (the bench's CLAUDE.md): C0 cannot validate T2.EXE SC8PAGE's wrap. The
  page-crossing steps were taken out of SC8 into SC8PAGE, held on STATE
  question 13. Under C2 the same block's interrupt never came (0 blocks,
  the address left at F800h; development run t2dev-sc8c2, not recorded).
  Nothing in uCDD changes. Evidence: emulator (the development runs) and
  both emulators' sources. Hardware: not run.
- (WITHDRAWN 29 Dec 2026, by the owner; this row's last item.)
  the owner's ruling (26 Oct 2026, question 13): this 86Box build (6.0, build
  9001) differs from its own master source, which wraps: a build-specific
  regression of 86Box's, recorded as such. (Mine, not the ruling: a later
  86Box build could be checked with T2C0-SC8PAGE2 before its C0 counts for
  the wrap.) SC8PAGE split:
  SC8PAGE1 (the crossing block's interrupt) on the bench, C0 10/10 (plan
  5fb0d861), C2 0/10 (plan 49b66842, CAND-9); SC8PAGE2 (the wrap) decides
  8237:405-410, grade data sheet, DOSBox-X's dma.cpp corroborating, judged
  on the CT2291 in AKIT (STATE's AKIT list).
- Citation corrected (3 Nov 2026): this row and the SC8PAGE2 rows cited
  8237:331-338 for the 16-bit register; those lines are the data sheet's
  memory-to-memory transfer. The register is 8237:405-410: "Each channel
  has a 16-bit Current Address register. This register holds the value of
  the address used during DMA transfers. The address is automatically
  incremented or decremented after each transfer". The cited text was never
  quoted, so the wrong lines went unseen from 26 Oct (lesson L42). T2.EXE
  still prints the old lines in its verdict (t2.asm, t_page_cite) until its
  next build; T2.TXT lines quoted above stay as printed.
- T6's twin on DOSBox-X 2026.10.01 (3 Nov 2026; plan 74def8fa,
  T2C0-SC8PAGE2-DBX, ten runs, the runner proven by plan 797ac16e;
  emulator): every run the same, recorded fail. T2.TXT: "FAIL SC8PAGE2 C0
  P0 4096 bytes at 11025 Hz: 4 blocks, 4 interrupts, the address after it
  1000h (0800h: wrapped within the page); P1 4096 bytes at 22050 Hz: 8
  blocks, 8 interrupts, the address after it 1000h". tonecheck: "PASS
  SC8PAGE2", the 2 kHz tone through each block with no gap of 20 ms or
  more. So DOSBox-X plays the block's second half from the page's start
  (the wrap, as its source reads) and interrupts each block, but reads
  back 1000h, where a 16-bit Current Address register that wrapped holds
  0800h (8237:405-410). 86Box read 1000h after the block too (above). Two
  emulators on one value the data sheet does not give: either both read
  the register back alike, or T2.EXE's read is wrong (dma_address: the
  flip-flop cleared, then the low and high bytes of port 2 for channel 1).
  Not traced; the next step is DOSBox-X's dma.cpp at its 2026.10.01 tag.
  The CT2291 in AKIT judges, as ruled.
- Hardware (AKIT, 28 Dec 2026): not judged. Without uCDD the PC left 1000h after a 4096-byte block placed at F800h, as
  86Box does; an 8237 loaded with F800h ends at 0800h, and no block of that size from there ends at 1000h. So the 8237 was
  not left with what the case wrote. JemmEx is in every one of these boots, traps the DMA ports and has a buffer it can put
  in place of a block that crosses a page: the likely cause, by inference, not shown. The case in a boot without JemmEx
  decides, on 86Box first.
- Answered on the bench (29 Dec 2026; plan ff55c3ff, nine runs, no uCDD; emulator). The boot decides it, not the emulator:
  one CONFIG.SYS line differs, `DEVICE=C:\JEMMEX.EXE`.
  With it, 86Box: 1000h after both blocks and the second half of each silent (T2C0-SC8PAGE2-JEMM, 3 of 3 fail).
  Without it, 86Box: 0800h after both, the 2 kHz tone whole (T2C0-SC8PAGE2-NOJ, 3 of 3 pass).
  Without it, DOSBox-X: the same (T2C0-SC8PAGE2-NOJ-DBX, 3 of 3 pass).
  That is what the data sheet asks (8237:405-410), and what both emulators' sources read as. The DOSBox-X runs of 3 Nov 2026
  that read 1000h (plan 74def8fa) had JemmEx in their boot too, so neither emulator is at fault, and T2.EXE's read is right.
- Jemm's readme names a DMA buffer of its own, 64 kB unless D= sets it (JEMM:69, 108). That it stands in for a block that
  crosses a page is by inference: its code was not read. With JemmEx, DOSBox-X plays the block whole and 86Box does not;
  why was not traced.
- The ruling of 26 Oct 2026 (question 13), a build-specific regression of 86Box's, rested on runs with JemmEx in the boot.
  These runs do not bear it out. It is the owner's to withdraw. CAND-9 stands: uCDD refuses the block, with a boot that is
  otherwise the same. The PC has not run the case without JemmEx.
- Ten runs each, no uCDD, no JemmEx (30 Dec 2026; plan 2327f295; emulator): T2C0-SC8PAGE2-NOJ on 86Box 10 of 10 pass,
  T2C0-SC8PAGE2-NOJ-DBX on DOSBox-X 10 of 10 pass: an interrupt a block, 0800h after every one, the 2 kHz tone with no gap.
- Withdrawn, 30 Dec 2026, by the owner's words of 29 Dec 2026 (on questions 89 and 90, item 7): "89.3: the ruling of 26
  Oct 2026 on question 13 is withdrawn." The ruling withdrawn, as this row held it: "this 86Box build (6.0, build 9001)
  differs from its own master source, which wraps: a build-specific regression of 86Box's, recorded as such." This build
  wraps as its source reads and as the data sheet asks. The split of SC8PAGE into two cases stands, and so does the PC as
  the wrap's judge: it has not run the case without JemmEx.

### 86ODDSC: 86Box's own SB16 gives no interrupt for a 16-bit stereo single-cycle block of an odd count of samples; DOSBox-X carries the odd sample (an emulator disagreement; found 26 Oct 2026; uCDD's own behaviour is CAND-13)

- Seen [86Box] writing Project A's T2.EXE S16ODD (gate A3), development
  run t2dev-odd2c0 (not recorded; 86Box 6.0 build 9001, dynarec off), C0
  (86Box's own SB16 and 8237, no uCDD): B0h, mode 30h or 20h, length
  1138h (4409 samples), the 16-bit channel programmed for exactly the
  block's 4409 words: no interrupt within the block's length and 200 ms,
  at 22050 and 44100 Hz (`SS22: 0 blocks, 0 interrupts, a block's
  interrupt never came`).
- 86Box's own source at master (src/sound/snd_sb_dsp.c at 6311adc,
  sb_poll_o, read 26 Oct 2026) reads two words for each stereo frame and
  counts the length down by 2, interrupting below 0: the block's last
  frame wants a word past the channel's count, the channel (single mode)
  has masked itself at its terminal count, the read returns no data and
  the count never goes below 0. Auto-init plays on (whole frames, one
  sample over a block): T2C0-S16ODD1 PASS 10/10, plan 2224f8c2.
- The second emulator reads exactly the programmed count and keeps the odd
  last sample for the next transfer, paired with its first (DOSBox-X
  src/hardware/sblaster.cpp at 97ff66a, SB_INFO::GenerateDMASound,
  `remain_size`): an interrupt each block, the frames still paired.
- The guide is silent (SBG:3864). A verdict 86Box and the second emulator
  disagree on is a finding, not a choice: C0 cannot validate T2.EXE
  S16ODD2. Nothing in uCDD changes for this row. Evidence: emulator (the
  development runs) and both emulators' sources. Hardware: not run.
- the owner's ruling (26 Oct 2026, question 14): DOSBox-X the control at T6,
  the CT2291 in AKIT the judge, the case on the AKIT list; this row stays
  the emulator's. What uCDD does under C2 is its own and deterministic, a
  candidate row of its own: CAND-13 (every other block starts on the right
  channel, plan a0c1f221, 10/10).
- T6's twin on DOSBox-X 2026.10.01 (3 Nov 2026; plan 74def8fa,
  T2C0-S16ODD2-DBX, ten runs, the runner proven by plan 797ac16e;
  emulator): every run the same, recorded fail. T2.TXT: "PASS S16ODD2 C0",
  an interrupt each block in all four formats (SS22 and SU22: 15 blocks,
  15 interrupts; SS44 and SU44: 30 and 30), as DOSBox-X's source reads
  and unlike 86Box's own card. tonecheck FAIL:
  - SS22: the right channel, due silent, at -46.8 dBFS;
  - SU22: no 2 kHz on the left ("peak 0.2 Hz"), the right at -9.6 dBFS:
    the tone on the wrong channel;
  - SS44 and SU44: right (2 kHz on the left, the right silent).
  So DOSBox-X interrupts each block, but the left and right do not stay
  paired at 22050 Hz: the source reading above ("the frames still
  paired") holds at 44100 Hz only. Neither emulator gives S16ODD2's
  expected sound; the CT2291 in AKIT is the judge, as ruled. Nothing in
  uCDD changes (CAND-13 is uCDD's own).
- Hardware (AKIT, 28 Dec 2026): the CT2291 gives an interrupt for every odd block (A01: 15, 15, 30 and 30). 86Box is wrong
  here; DOSBox-X and uCDD are right. What the card does with the odd sample was not heard.

### 86TCRATE: 86Box's own SB16 plays the manual's formula for every time constant; the CT2291 plays its table (an emulator difference; found 29 Dec 2026)

- decides = "silent: the CT2291's own table (TCTABLE, AKIT case A10), as for CAND-210; the formula 1000000/(256-TC) is the guide's (SBG:1249-1257)"
- searched = "terms: time constant; hits: 82 in 17 documents (SBDK 20, SBG 20, INTEL486_1995 6, PBOOK 6, 630 4, DOC_I2C 4); 29 Dec 2026"
- Seen: TCTABLE.EXE on 86Box's bare card (development runs t2dev-ttx0 and akit-try-a2, not recorded; 86Box 6.0 build 9001) against the
  PC's (A10, 28 Dec 2026). 86Box gives the formula to two decimals for all 256 constants, up to 999994 Hz at FFh; the card gives a
  multiple of 177.80 Hz and holds 45338.9 Hz from EBh up. From 00h to EBh they differ by -0.01 to +5.03 percent; 73 of
  the 236 are within 0.5 percent. At A5h (11 kHz) 86Box plays 1.32 percent faster than the card.
- What it touches: C0 is this card, and uCDD plays the table (0.16 percent high, CAND-210). So a game that sets its rate by 40h may
  play up to 5 percent slower under uCDD than on C0 with uCDD right. Past the wave reader's 2 percent: 46 constants, 45 of them
  under 8 kHz and EBh. A row that rests on speed alone has to be read with this beside it; no bin moves by this line.
- Not the cause of the steps in three pairs tried (audiocmp on DRAGONLO 76a89c63-052/-053, MASTORI e6399b69-145/-146, PQ3
  5f654686-055/-056, a scratch reading): within each sound the speed reads 1.00.
- Evidence: hardware for the card's side, a named comparison for 86Box's.

### DBXPIT2: DOSBox-X 2025.02.01 restarts PIT channel 2's mode 0 count as if 65536 had been loaded when the gate goes high; short counts end at once (an emulator disagreement with the data sheet; found 2 Nov 2026)

- Seen [DOSBox-X] in Project A's T6 (development runs dbxdev-sc0, -sc0b,
  -sc0c, 28 Oct 2026, DOSBox-X 2025.02.01 SDL2, Ubuntu's package, core
  normal): T2.EXE SC8 on C0, a case that passes 10/10 on 86Box, gave "0
  blocks, 0 interrupts, a block's interrupt never came" in every step,
  each step ending in the BIOS tick it began. T2.EXE's short waits
  (wait_pit) gate channel 2 off, write mode 0 (B0h) and the count, gate it
  on at port 61h bit 0, and poll OUT at port 61h bit 5.
- DOSBox-X's own source at the tag dosbox-x-v2025.02.01
  (src/hardware/timer.cpp, read 2 Nov 2026): the count's write loads it at
  once (write_latch: reset_count_at, latch_next_counter, which also sets
  last_counter to it); the gate's rise in mode 0 calls
  restart_counter_at(now, last_counter.counter), which sets the time
  already counted to (65536 - count) clocks, so OUT reads high at once
  for any count below 32768 (1193 for T2's 1 ms) and early for any other
  but 0 (65536). Port 61h bit 5 is TIMER_GetOutput2() or the gate off
  (src/hardware/keyboard.cpp, read_p61).
- The data sheet (the 82C54, INTEL94:66588-66606): in mode 0 "OUT is
  initially low, and will remain low until the Counter reaches zero";
  "GATE = 1 enables counting; GATE = 0 disables counting"; "for an
  initial count of N, OUT does not go high until N + 1 CLK pulses after
  the initial count is written". 86Box follows it (SC8 C0 10/10).
- decides = "INTEL94:66588-66606 (the 82C54's mode 0: the gate enables
  counting, OUT high only after the count's N + 1 clocks)"
- DOSBox-X's master and its release dosbox-x-v2026.10.01 (2 Oct 2026)
  count the time from the count loaded (restart_counter_at, modes 0 and 4:
  cntr_cur - counter); 2026.08.31 and earlier do not (checked at each
  release tag's timer.cpp, 2 Nov 2026). Not run here: the bench's
  DOSBox-X is Ubuntu's package, and the newer release would be a
  downloaded build.
- Nothing in uCDD or in T2.EXE changes for this row (the owner, 28 Oct
  2026, question 35: no instrument change for an emulator quirk). Until a
  DOSBox-X that follows the sheet is on the bench, no T2.EXE case runs on
  DOSBox-X, so the T6 twins of 86ODDSC and 86DMAPAGE wait (STATE,
  question 49). Evidence: emulator (development runs) and the emulator's
  source; data sheet. Hardware: not run.

### DBXCTRL: the DOSBox-X referee's game control against 86Box's (a bench setting; 8 Nov 2026)

- What it is: the second emulator's game control (Project A's T6; the owner's
  decision of 7 Nov 2026, 69.9: "Every control failure that a uCDD build
  passes is run on the DOSBox-X referee at the re-run step"). DOSBox-X
  2026.10.01, core normal, the Tier 3 CPU in its own cycle figure, the
  sweep's v2 disk and boot lines, its own SB16 at 220/5/1/5 (game_live.py
  GL_EMU=dbx); the runner calbatch.py's REF- tests (results/referee/), the
  verdicts runs/rec/referee.py.
- Set to 86Box's where DOSBox-X's own options allow (the bench.DBX_CONF; each
  option's name read from the binary's own help text; development runs
  dbxset-a to -d, HOC's C0 boot under v2, 8 Nov 2026): vmemsize = 4 (S3VBE20
  "4 MB video memory", 2 MB before), biosps2 = false (CTMOUSE "Installed at
  COM1 (03F8h/IRQ4)" as on 86Box, the PS/2 port before), aux = false (no
  PS/2 port, 86Box's machine shows none; nothing then raises IRQ 12 into
  its zero vector). ems = false tried and not adopted: JemmEx still found no
  page frame.
- The differences left (the bench's results/env-v2/dbxset.txt): no
  expanded memory page frame on DOSBox-X (JemmEx: "Warning: no suitable
  page frame found, EMS functions limited"; INT 67h 41h status 80h; the
  32M of expanded memory is there) and no upper memory (MEM: Upper 0K,
  86Box 95K); no CD drive for a game without a disc (OAKCDROM "No drives
  found, aborting installation", MSCDEX not loaded: 605K conventional
  against 596K); the PIC masks the boot leaves (21h=E8 A1h=2C against
  A8 0D); IRQ 2 to 6, 10 and 11 on DOS's STACKS handlers (the BIOS's default
  handler on 86Box); IRQ 12 and 13 vectors 0000:0000. The mixer's 80h to
  82h read alike (02 22 20).
- Proven on the referee (8 Nov 2026): v2's drives (dbxdp-v2 and
  dbxdp-past8g right, the known-bad dbxdp-v1bad wrong; dbx_disk.txt); the
  screen reader (the FONT plant and the 40-column plants; test_screen.py);
  the watchdog plants through sweep.py (dbx_plants.txt); the runner (plan
  3a84e1aa: HOC's control on DOSBox-X EXITED, silent, as on 86Box, with the
  same message of the game's own).
- What the differences mean for a verdict: a referee run that fails with a
  memory message on its screen while the page frame differs is not judged
  (referee.py; question 74.4). A game with no disc meets no CD driver on
  DOSBox-X, where 86Box's C0 has OAKCDROM and MSCDEX on an empty drive.
- Not judged for the page frame (the owner's decision of 9 Nov 2026: "The
  referee's page-frame search is dropped; the four games stay not judged, in
  DBXCTRL"): LEMM3, TIMEWARR, DEUS and SF2; their control failures stand
  unrefereed. No search was made (77.3's bounded search, ruled the same
  day, was withdrawn before it ran).
- decides = "silent: the bench's measure of the two emulators' set-ups (development runs dbxset-a to -d and hocprobe-c0); the owner's decision of 7 Nov 2026 69.9"
- searched = "terms: DOSBox-X, page frame, second emulator, game control; hits: 142 in 34 documents (EMS 20, I386 17, VSB 17, JR 15, RBIL_P 12, RBIL_G 8); 8 Nov 2026"
- Evidence: emulator. Questions: 74.2, 74.4, 74.5 (answered, the owner, 8 Nov 2026: the placeholder disc made if under an hour; 74.4 confirmed; 74.5 DOSBox-X's interpreter counts as recompiler off, its runs evidence).
- The placeholder disc (the owner, 8 Nov 2026, 74.2; the bench's
  bench.placeholder_iso, results/env-v2/dbx_nodisc.txt; development run
  dbxnd-hoc): with it OAKCDROM and MSCDEX load on the referee, but with no
  upper memory OAKCDROM loads low: 542K free against 86Box's 595K (605K
  without it), and HOC stops at its own memory check. Off by default
  (game_live.py GL_DBX_NODISC=1; question 76.1). Evidence: emulator.
- What the twelve controls show (the owner's decision of 22 Dec 2026 on the
  08:08Z report, item 3: "One word, one meaning. For the twelve controls of
  November, "reproduced" gives way to what the takes show"; the bench's
  results/referee/referee_ac.txt, runs/rec/referee.py):
  - fails there too with the same event shown, 4: HOC (the same message of the
    game's own on both), LSL5 (the same message, drawn: "Unable to initialize
    your music hardware."), DUNGKEEP (both stand at its first picture) and
    NOVA9RET (both stand at one scene of its opening);
  - fails there too, differently, 3: TIMEWARR, DEUS and SF2 (a crash on
    86Box; on DOSBox-X no crash, silent to the end of the window);
  - not judged, 5: SUPERC (it ends at the prompt, silent, on both, and the one
    line both show is its starter's sign-off, printed whatever the game did, so
    nothing shows it the same event), LEMM3 (the page frame, by its own
    message), REDGUARD, MCKIDS and PIRATES (the referee's own run did not
    stand);
  - disputes 0.
  Where the lines below say "reproduced" of these twelve, it is the word used
  until that day for any failure there, whatever its kind.
- The referee's twelve judged (9 Nov 2026; the bench's
  results/referee/referee_ac.txt): REFEREE_REPRODUCED 5 (DUNGKEEP, SUPERC,
  NOVA9RET, HOC, LSL5), REFEREE_DISPUTE 0, REFEREE_NOT_JUDGED 7: the page
  frame on DOSBox-X's screen 4 (LEMM3, TIMEWARR, DEUS, SF2: the difference
  this row records costs a third of the set), the referee's run not standing
  3 (REDGUARD and MCKIDS EMULATOR_ENDED; PIRATES WALL_LIMIT: its writes to
  ROM logged without end, the disk-full of 8 Nov 2026). Evidence: emulator.
- Read again 22 Dec 2026 (the owner's decision of that day on the 03:07Z
  report, item 5: the page frame's reason "reads only what a game printed,
  not the memory manager's boot line"). For TIMEWARR, DEUS and SF2 the only
  "page frame" on the screen was JemmEx's boot line, "Warning: no suitable
  page frame found, EMS functions limited."; without it their control
  failures read REFEREE_REPRODUCED: on DOSBox-X TIMEWARR and SF2 stop at
  the boot's last lines, silent, to the end of the window (fb3a6746-005 and
  -010) and DEUS stands silent at its first message (fb3a6746-004), where
  on 86Box all three crash. LEMM3 stays not judged on its own message,
  "Error 5.4 : EMS error 80h" (fb3a6746-001). The twelve now:
  REFEREE_REPRODUCED 8, REFEREE_DISPUTE 0, REFEREE_NOT_JUDGED 4 (LEMM3 for
  the page frame; REDGUARD, MCKIDS and PIRATES for runs that did not stand).
  (These three fail there differently: the count by what the takes show is
  above.)
- The proof repeated on this install (22 Dec 2026, item 4 of the same
  decision), before any verdict was written: the capture pair with a
  planted host stall is identical over its common 8.8 s, the 1000.4 ms stall
  read at 3.0 s; the card test's beeps 275 ms at 1996 Hz; plan bbfdd437:
  T2C0-SC8-DBX-HOST2 `pass: 10`, its known-bad T2L4-SC8-DBX-HOST2 fails
  every step's 2 kHz check, as in November. Evidence: emulator.
- The install unchanged under the pairs of 22 Dec 2026 (the owner's decision
  of that day on the 08:08Z report, item 2): between the pairs of DESERT and
  BALAOPOW (5160a2a3-005, -006, -009 and -010, 02:40Z to
  02:47Z) and the proof (bbfdd437,
  04:40Z) nothing of DOSBox-X's changed (binary sha256 261629d6, launcher
  5d748cd9, the list of its 185 files 23810ebb, the same at 01:47Z and after
  the proof; the one package changed between the
  pairs and the proof, libslirp0 at 03:07Z, is not
  the copy it loads, 0b6387b6), so the pairs stand.

### DBXEXIT: under uCDD on DOSBox-X, games with a DOS extender return to DOS without a message (no cause known; 22 Dec 2026; open)

- What is seen (Project A's T6, DOSBox-X 2026.10.01 with its interpreting
  core): of the reports' games that carry a DOS extender, the control runs
  on DOSBox-X and the same game under uCDD is back at the prompt, silent,
  with no message of its own on the screen. 15 reports on 14 takes when they
  were counted on 22 Dec 2026 (the 03:07Z report, 7.3). The takes, by
  extender: DOS/4GW: STARCOMM, MEGAMANX, WITCHAVE, BCRACERS, SCREAMER,
  TRACKATT, STREETRA, PIZZATYC, LSL6CD and TIMECOMM on the pin, LBA on the
  pin and on 0.9.5-a2; Phar Lap: TRANSPOR on the pin; PMODE/W: DEATHRAL on
  0.9.5-a2 (plans b4efd0be, 5160a2a3 and 4fa5b56d). On 86Box ten of the 14
  run under the same build; TRACKATT, TIMECOMM and TRANSPOR hang there and
  DEATHRAL exits. TRACKATT's own batch file sends its output to NUL, so its
  silence says nothing; SCREAMER's control ran with sound and then ended
  with the emulator's own stop. STARGUNN (PMODE/W, 0.9.5-a2) exits on both
  emulators after its display driver's lines, with sound, and is not among
  the 14.
- Beside it: three takes on 0.9.5-a2 (FXFIGHTE, CAPTLSM and ALIENTRI, all
  DOS/4GW 1.97) end with the emulator stopping itself, "E_Exit: TSS not busy
  for IRET" (b4efd0be-027, -031 and -045); no control shows that line. Two
  games on the pin crash at JemmEx's exception 06 (QUARANT, DOS/32A;
  FRONTIER, Borland RTM) and one stands still (CRUSREGR, Phar Lap).
- The games without an extender are another matter: where one of the
  reports' stops there under uCDD, its own message mostly says memory is
  short (read again 22 Dec 2026): CONTZACK on both builds ("requires at
  least 572k of free DOS memory"), BLAKESTA, HIST1914 ("No Memory"), DUNE2,
  JURASSIC, ETERNAM, TINCM2 and KYRA1; DARKLAND stops on an EMS error,
  KYRA2 crashes. From DUNE2 on, the control stops there as well. DOSBox-X's set-up here has no upper memory. The extender
  games above print nothing of the kind.
- What does run there: QUAKEM1 (DJGPP) under the pin, with sound
  (4fa5b56d-006), as its control does. So the driver's DPMI host does carry
  a 32-bit client on DOSBox-X.
- With the driver installed with -vcpi (22 Dec 2026, plan 20ccf7ed; the
  switch leaves VCPI visible beside the driver's DPMI host; one take each):

  | Game | Extender | Build | Without -vcpi | With -vcpi |
  |---|---|---|---|---|
  | TRANSPOR | Phar Lap | pin | EXITED, silent | RUNNING, sound from 1.08 s |
  | TRANSPOR | Phar Lap | 0.9.5-a2 | EXITED, silent, its message TNT.10093 | RUNNING, sound from 1.10 s |
  | CRUSREGR | Phar Lap | pin | HANG, silent | RUNNING, sound from 4.46 s |
  | DEATHRAL | PMODE/W | 0.9.5-a2 | EXITED, silent | RUNNING, sound from 1.50 s |
  | LBA | DOS/4GW 1.8 | pin | EXITED, silent | EXITED, silent |
  | STARCOMM | DOS/4GW 1.97 | pin | EXITED, silent | EXITED, silent |

  The largest program that fits is the same with and without the switch
  (531,360 bytes on the pin, 541,200 on 0.9.5-a2; the bench's
  results/env-v2/memc_dbx_*_vcpi.txt), so memory is not what the switch
  changes.
- Cause: not known; the driver's DPMI host or the emulator. The takes above
  fit one reading, not tested: a game fails there when it runs through the
  driver's DPMI host and runs when its extender takes VCPI instead (the
  README names PMODE/W as one that prefers it); QUAKEM1 is a client the host
  carries, so it would not be every client. What the notes hold (HOSTCD, on
  86Box): with VCPI alone, on the bare machine, DOS/4GW is its own host
  under VCPI; under uCDD's host it is a DPMI client (the INT 16h item,
  D-7); and STARCOMM ran there once its child programs no longer saw VCPI
  (D-16). Which of the two DOS/4GW takes when both are on offer, as with
  -vcpi, is not written there, nor in Ralf Brown's list of its interrupts
  (RBIL_C, RBIL_J), the only other text on it a search of the library finds
  beside our own notes. That LBA and STARCOMM still exit with -vcpi fits it
  taking DPMI first; it is not shown.
- What would settle it: a DOS/4GW game on DOSBox-X under another DPMI host,
  no uCDD (if it runs, the emulator can carry it and the host is the
  suspect; if it exits, the emulator is); the same games on the real PC; and
  for the three stops, DOSBox-X's own check read in its source against the
  processor's document. None is run: no new test is made for this row
  (Project A's freeze), and it changes no verdict.
- What follows for the reports: on 0.9.5-a2 no game with an extender is known
  to run on both emulators, so a report of that class on a2 is judged only by
  a message of the game's own (the owner's rule of 22 Dec 2026, item 2). The
  same on the pin for every extender family but one: a known-good stands for
  its own family only (his decision of the same day on the 08:08Z report,
  item 2), and QUAKEM1's is DJGPP.
- decides = "silent: the control take on the same emulator decides (rule 1); no document says why a program returns to DOS without a message; DPMI09's host interface is what a client may expect of the host"
- searched = "terms: DPMI host, protected mode switch, TSS busy, second emulator; hits: 78 in 14 documents (DPMI09 20, DPMI10 20, RBIL_N 20, JR 4, RBIL_F 2, docs/bench-reference.md 2); 22 Dec 2026"
- searched = "terms: DOS/4GW; hits: 57 in 11 documents (RBIL_J 20, HOSTCD 13, RBIL_C 6, SNDLIB 4, RBIL_L 3, SPECFIRST 3); 22 Dec 2026"
- Evidence: emulator (DOSBox-X; dynarec off). Hardware: not run.

### HOCCARD: Heart of China's card test waits 512 loop passes for the interrupt of a one-byte DMA block (a game's test, read; 8 Nov 2026; open: the PC decides)

- What it tests (the owner's decision of 8 Nov 2026, 74.1; read with Ghidra
  and an unpacker on this machine, the game's code kept there; the bench's
  results/env-v2/hoc_cardtest.txt): HOC.EXE holds no card code; its Sound
  Blaster music driver is an LZW-packed piece of the overlay SXCODE1.OVL in
  VOLUME.002. Its start-up: DSP reset (AAh), E0h with AAh (55h), E1h (1.01
  or later), then IRQ 2, 3, 5 and 7 hooked, DMA channel 1 (fixed in the
  driver) set for one byte, 40h with time constant 64h and 14h for one byte,
  and 512 passes of a loop with no port access waiting for the interrupt.
  Any check failing: "Unable to initialize the sound driver!" and "Sound
  card interrupt is already in use by another card.". The driver touches no
  mixer register (no base+4 or base+5, no absolute mixer port), so 82h is
  not the cause.
- Seen [86Box, DOSBox-X] at the Pentium 133 (the sweep's b15 and the IRQ 5
  read, hocprobe-c0, -c2, -a2; the referee's plan 3a84e1aa): 86Box's SB16
  (C0), DOSBox-X's SB16 and the pin fail; a2 passes. IRQ 5 is alike in all
  three boots. What separates them is how soon the interrupt follows the
  block's start against a loop the CPU's speed alone sets: a2's comes inside
  it, the others' after it or never.
- The mixer (74.1): the pin answers the CT2291's own 80h to 82h (F2 22 80);
  a2 (02 22 00) and both emulators (02 22 20) do not (EMUMIX8X, A2MIX8X).
  HOC's test reads none of them.
- Predicted for the PC (A7's kit line: HOC in the JEMM boot, then the UCDD
  boot; written 8 Nov 2026 before it runs): the bare CT2291 fails as C0 and
  the referee do, at a loop of about 20 us at 233 MHz (an estimate from
  recalled clock counts) against 156 us for one sample at 6410 Hz;
  confidence low, both emulators modelling the DSP's timing from the same
  silent documents. The UCDD boot: as the kit's build does on 86Box. If the
  bare card fails: the pin answers as the card, the failure is the game's
  own on a fast CPU, and a2's early interrupt is a fidelity note on a2. If
  it passes: both emulators and the pin are late against the card, a
  candidate row for the pin.
- Rule 10: the Dynamix survey (the re-run step) reads the same driver piece
  in the family's other games before any row calls this HOC's own.
- decides = "SBDK:1004-1008 (the DSP interrupts for each DMA-mode DAC block), 1249 (the time constant: 64h is 6410 Hz); silent: how soon the real DSP's interrupt follows the start of a one-byte single-cycle block, and the loop's length on a given CPU; emulation first (C0 and the referee fail), then the PC (A7)"
- searched = "terms: single-cycle, interrupt; hits: 1 in 1 documents (notes/sound-cards.md 1); 8 Nov 2026"
- searched = "terms: LOOP, Clocks; hits: 1 in 1 documents (PBOOK 1); 8 Nov 2026" (a PLL line: the library holds no CPU timing manual)
- Evidence: emulator (the outcomes), reading (the test). Hardware:
  UNCONFIRMED.
- The family (rule 10; the owner's decision of 8 Nov 2026, 75.7; the bench's
  results/sweep/dynamix_survey.txt, 9 Nov 2026): the 512-pass wait is in
  HOC's and NOVA9RET's driver pieces, the two games where C0 and the pin
  fail and a2 alone gets past; BEAMISH, TINCM1 and TINCM2, on other drivers,
  sound alike on all three, RDRAGON is silent alike on all three. The shape
  is one Dynamix driver version's timing loop, not the family's. NOVA9RET
  joins the A7 kit line as its second game. Evidence: reading (the drivers),
  emulator (the outcomes).
- A7's kit lines (the owner's decision of 9 Nov 2026, 77.5: "NOVA9RET joins
  HOC's kit line with the same prediction, and the driver version is named
  on both rows"). Neither driver piece carries a version string; each is
  named by its sha256 and size. HOC: the Sound Blaster piece 75efed58da61
  (9674 bytes; SXCODE1.OVL and SXCODE2.OVL in VOLUME.002, both the same
  piece), in the JEMM boot then the UCDD boot. NOVA9RET: the piece
  623eeaece12e (9768 bytes; SX.OVL in VOLUME.001), the same two boots. The
  same prediction for each: the bare CT2291 fails as C0 and the referee do
  (HOC exits with its card message; NOVA9RET hangs silent, as on C0 and the
  pin), confidence low; the UCDD boot as the kit's build does on 86Box; the
  outcomes read as above. The referee reproduced both (REFEREE_REPRODUCED, 9
  Nov 2026).

### 86THRE: 86Box's 16550 raises the transmit-empty interrupt a second time when the shift register empties (an emulator difference; found 26 Oct 2026)

- Seen [86Box] in Project A's T2X-PICHOLD and T2C0-PICHOLD (gate A3; plans
  27312daa, 7211c04e and the development runs t2dev-ph0, t2dev-ph2, 86Box
  6.0 build 9001, dynarec off): one byte to COM1's THR (FIFO off,
  transmit-empty interrupt on) every 50 ms gives two interrupts on IRQ 4,
  one held by the case and one after its EOI; 201 not asked for in 200
  bytes (one at IER's write). Reported, not judged.
- The data sheet (the 82091AA's serial port, 16550 compatible,
  INTEL96:65815): THRE "is set to 1 when a character is transferred from
  the Transmitter Holding Register into the Transmitter Shift Register.
  THRE is set to 0 when the CPU loads the Transmitter Holding Register"
  (71246-71253); the interrupt is reset by "Reading the IIR Register (if
  Source of Interrupt) or Writing the Transmitter Holding Register"
  (70891-70895). One interrupt a character, when it moves on; nothing when
  the shift register empties. Whether enabling THREIE with THRE set raises
  one: silent (70787-70789). The library's SIO key names the 82378
  PCI-ISA bridge, which has no UART.
- 86Box's source (src/device/serial.c, master, read 27 Oct 2026): in
  non-FIFO mode serial_move_to_txsr() calls serial_xmit_d_empty_evt(),
  which sets THRE and the transmit interrupt (the data sheet's), and
  serial_process_txsr() calls it again once the byte is shifted out, with
  the THR still empty, so the interrupt comes again (not the data
  sheet's); its IER write (case 1) raises it when THREIE is set with THRE
  set (the one at IER's write).
- So: the second interrupt a byte is 86Box's. It costs the case one short
  extra interrupt on IRQ 4 after each hold and changes no verdict; the PC's
  line is IRQ 12 (its serial ports off: T2X-PICHOLD12). Nothing in uCDD.
  Evidence: data sheet and 86Box's source; emulator (the runs).

### DOSDATE: MS-DOS 7.1's Get Date sets the BIOS tick count again (found 28 Oct 2026; environment; question 32 answered the same day)

- Seen [86Box, both C0 and C2] in T2P CHILD (the raw DPMI client EXECing
  itself through INT 31h 0300h): across INT 21h 2Ah alone the count at
  0040:006Ch moved -10 ticks (C0, t2pdev-chd0) and +7 (C2, t2pdev-chd2)
  while the TSC moved 9 ms; DOS's EXEC asks for the date, so a program it
  starts reads the new count from its first instruction (t2pdev-chc0,
  -chc2). Neither host's: HDPMI16 and uCDD's host show it alike. The size
  and sign differ run to run (the RTC's second against the tick count
  the run has kept).
- Documents: RBIL INTERRUP.F:4657-4664 (Get Date) says nothing of the
  count; 4674-4677, the closest, has the default CLOCK$ as "the BIOS
  time-of-day clock". libsearch: "terms: CLOCK$, tick count, ticks since
  midnight, 1A01, real-time clock; hits: 179 in 23 documents; 28 Oct
  2026", none on a reset. Searched again over the whole library (tightening r3.9, T11 item 4): "terms: CLOCK$, tick count, ticks since midnight, 1A01, real-time clock; hits: 246 in 42 documents (206 20, 756 20, 766 20, 768 20, PIIX4 18, PBOOK 12); 3 Nov 2026", still none on a reset; the closest new lines RBIL_L:529 (the MS-DOS 7 kernel's "count of days" in the default CLOCK$ driver) and RBIL_G:8809 (the CLOCK$ transfer record).
- For the sweep and the kit (the owner, 28 Oct 2026, question 32): on MS-DOS
  7.1 a BIOS tick count read across a DOS date or time call is unreliable;
  the sweep's alignment (the beep before launch) is unaffected; AKIT
  confirms on the PC. Seen again at a child program's end (t2pdev-che0:
  the parent's next mark 18 ticks below the child's last).
- Effect: a capture placed by the BIOS tick (tonecheck) cannot be placed
  across a DOS date read or an EXEC: each phase is placed by a beep in its
  own count (tonecheck: the nearest beep before it; T2P CHILD's BEEP,
  BEEPC and BEEP2). T2.EXE and T2W ask for no date; T2P
  CHILD must EXEC (question 32). Hardware: UNCONFIRMED (AKIT, the Get
  Date check). Evidence: emulator.

### IOSYS08: MS-DOS 7.1's IO.SYS holds IRQ 0 in service for up to 8 ms every other BIOS tick (a bench and PC finding, not uCDD's; found 26 Oct 2026; closed the same day: MSDOS.SYS [Options] Logo=0)

- Seen [86Box] chasing Project A's T2X-DAC (gate A3): with PIT channel 0
  reprogrammed (T2.EXE DAC, variant A: 8 kHz, an ISR that counts and
  passes the BIOS tick on, no sound), the guest's TSC shows 18 gaps over
  1 ms in 2 s, every 880th interrupt (two BIOS ticks), 3.5 to 8 ms long,
  and the capture's closing beep comes 70 to 90 ms late: the interrupts
  in a gap are lost, and the BIOS time counted from them falls behind.
  86Box 6.0 build 9001, machine p55t2p4 (ASUS P/I-P55T2P4, 430HX, Award
  4.51PG), Pentium MMX 233, development runs t2dev-csipA1 to -A4,
  t2dev-bare1 to -3, t2dev-stk0, t2dev-bios8, dynarec off (not recorded).
- The holder, by its own timing: T2.EXE's ISR calls the IRQ 0 handler it
  replaced (`pushf` / `call far`) and times it on the TSC: 37 calls, 18 or
  19 over 1 ms, the longest matching the longest gap (7.9 ms against 8.0
  ms, t2dev-csipA3). The interrupted CS:IP names nothing: always the test's
  own HLT (JEMMEX's HLT stub at C800:0016, 16014 of 16015 interrupts; on
  the bare boot T2.EXE's own loop).
- The boot bisection: bare (an empty CONFIG.SYS, no JEMMEX): the holds
  stay (three runs: longest 3.8, 6.0, 6.5 ms, +80, +70, +90 ms); with
  STACKS=0,0 too: the replaced handler is IO.SYS's own at 0070:02DE, still
  18 long calls (3.8 ms); chained straight to the BIOS's INT 08h entry
  (F000:FEA5, past IO.SYS): no gap over 1 ms (the longest interval 116 us),
  the closing beep -0.000 s. JEMMEX and DOS's STACKS stub only make the
  holds longer (up to 8 ms under JEMMEX, V86 costs).
- What it does, by reading its first bytes (0070:02DE, disassembled): it
  reads the BIOS tick count (0040:006C) and on even ticks re-enables
  interrupts (STI) and, while a flag of its own (0070:02D8) is set, polls
  the VGA input status port 3DAh for vertical retrace (bit 3), patching
  itself out if the wait never ends; all before the BIOS's INT 08h sends
  the EOI, so IRQ 0 stays in service at the 8259 and faster IRQ 0s are
  lost. The PC boots the same IO.SYS (Windows 98 SE, MS-DOS 7.1), so it
  may well do the same there: Project A's hardware kit carries variant A as
  the discriminator (STATE's AKIT list).
- What it touches: any program that reprograms channel 0 above 18.2 Hz and
  counts time by its own interrupts (direct-DAC players, T2X-DAC,
  T2X-TIMERSTOP) loses up to 8 ms of interrupts every 110 ms under this DOS.
  Not uCDD's; under C2 the same holds show in the capture (t2dev-d8c2: 18
  long periods at the same cadence). Evidence: emulator (the development
  runs above), reading (IO.SYS's bytes). Hardware: not run.
- the owner's ruling (26 Oct 2026): environment shared with the PC, not
  routed around, measured and separated. The labelled hypothesis, the boot
  logo's hook, tested first: MSDOS.SYS [Options] Logo=0 and no LOGO.SYS,
  variant A, three runs (t2dev-logo0_1 to -3): no gap over 1 ms (the
  longest interval 125 us), the replaced handler's longest call 2 us, the
  closing beep -0.000 s each. Closed by that setting: the bench adopts it
  (its boot/MSDOS.SYS, [Options] BootGUI=0 and Logo=0, written onto every
  run's disk; BootGUI=0 as on the PC, without it the boot waits 30 s), the
  hardware kit's README tells the owner to set it, and the kit's variant A
  runs under both settings. Runs before 26 Oct 2026 10:30Z booted with the
  logo hook in place. The table stands as the capture check's calibration
  entry for ticks_lost (runs/rec/thresholds.toml), and a program that fails
  identically in C0 by losing fast PIT ticks cites this row, not a bare
  GAME_FAULT (the owner).
- Corrected (rule 7 form, 26 Oct 2026): old text "The table stands as the
  capture check's calibration entry for ticks_lost
  (runs/rec/thresholds.toml)"; new text: the capture check keeps the BIOS
  tick; the TSC clock and ticks_lost are withdrawn (the owner), T2.EXE's TSC
  lines stay as a diagnostic, thresholds.toml has no ticks_lost entry.
- Closed (the owner, 26 Oct 2026): cause, the boot logo's timer hook; fix,
  MSDOS.SYS [Options] Logo=0 and no LOGO.SYS; grade emulator, hardware
  pending the hardware kit's variant A run under Logo=1 and Logo=0, so
  the PC grades the hold. The bench boots Logo=0 from 26 Oct 2026 (the
  bench's dc9f970, 10:38Z; its first plan a6ce4cf8, 10:43Z); every ledger
  entry before it is annotated "Logo=1 boot (IOSYS08 holds present)"
  (1852 entries in 50 plans; the annotations are kept with the ledger).
  Passes before it stay evidence. Run again on Logo=0, 10 runs each: T1-LOAD,
  T1-PLAY23 and every Tier 1 row that failed under CAND-4, 5 or 6; a fail
  that passes there is filed again as an interrupt-latency candidate citing
  this row, not dropped. The kit's README: set Logo=0 on the PC, this row
  the reason.

### 86FILL: with its recompiler off, 86Box falls behind real time when the guest spins at 233 MHz, and the recorder fills (an emulator and host limitation; found 26 Oct 2026)

- Seen [86Box] chasing Project A's T2X-DAC: T2.EXE DAC with its main
  loop spinning (`T2.EXE DAC 8000 BUSY`, C0, the bench's p55t2p4 at a
  Pentium MMX 233, dynarec off) fills the capture with repeated buffers:
  exact repeats of 960-sample blocks 4 back and more tone cycles than the
  guest's bytes make. With HLT or a port-read wait in the loop instead,
  no fill (IOSYS08's holds alone remain). Development runs, not recorded.
- The table (C0, 8000 Hz, the busy loop; repeats, cycles over the guest's
  4004, the closing beep by tonecheck):
  MMX 233, dynarec off (t2dev-dacc0b): 33, +397, outside the 1 s window;
  MMX 233, dynarec on (t2dev-fillDYN, a comparison): 0, +0, +0.090 s;
  MMX 200, dynarec off (t2dev-fill200_1 to _3): 21, 24, 9; +789, +937,
  +335; +0.49, +0.51, +0.24 s;
  MMX 166, dynarec off (t2dev-fill166_1 to _3): 0, 0, 0; +0; +0.09,
  +0.08, +0.08 s (IOSYS08's holds, not fill). Zero fill at the MMX 166.
- Not the guest's and not uCDD's: the host's interpreter cannot keep a
  233 MHz emulated CPU in real time through a tight loop. No configuration
  change made: the cells a slower CPU would affect are the owner's to weigh
  (STATE). Evidence: emulator (the runs above). Hardware: not applicable.
- the owner's ruling (26 Oct 2026): this 86Box cannot record sound in
  emulated time (its "Record" and ".wav" are the cassette drive's; the
  bench's capture is OpenAL Soft's real-time wave writer), so the row stays
  open. Tiers 0 to 2 stay at the MMX 233: no program spins, and every run's
  capture check proves it, now that its guest clock is the TSC (fill adds
  audio the guest never played and moves the closing beep: over 50 ms is
  HARNESS_ERROR; an exact-repeat scan cannot tell fill from a steady tone,
  the 86Box SB16's own captures repeating 960-sample blocks). The Tier 3
  CPU is decided at A5 from the calibration set's fill rate at 233; if
  games fill, A6 runs at the MMX 166 for the whole sweep, recorded once, no
  CPU axis.
- Under C2 an idle is no idle (the owner, 28 Oct 2026, question 29): a
  HLT under uCDD wakes on its period interrupt, 1378 times a second at 32
  frames, so a game that idles in HLT costs the host what a spinning one
  does on this bench. Seen in T2X-DMAREAD (plan 6fc1a31d's first takes):
  bursts of port reads with one HLT between them ran nearly flat out on C2
  (18176 readings, 18624 with no HLT at all) and broke 4 captures in 14,
  every underrun in the reading with 86Box's thread at 90 % or more; on
  C0, where the HLT waits for the next real interrupt, none in 10. The
  case now idles to the next BIOS tick (a HLT that returns at once is not
  a wait). A5's fill-rate measurement expects it: the calibration set's
  games under C2 fill as busy loops would, whether they spin or halt.
- Again on 28 Oct 2026 (the owner: the 86FILL mechanism): T2L4-13, T1.EXE
  PLAY2 on T1AP with 86Box's SB Pro v2 as uCDD's physical card, plan
  74c07910's first take: three captures stretched (the tone 10.6 and 12.0
  s where 10.0 was due, the closing beep +0.74 and +2.2 s), T1.EXE's waits
  then spinning (wait_mark looping on INT 1Ah). T1.EXE converted to halting
  waits (bench 060dc9e): the same plant twice (t1h-prop, -prop2) with
  intact captures. T1.EXE's earlier evidence stands as recorded.

### 86MIXRESET: 86Box's SB16 mixer keeps 0 dB after a reset; the data sheet's defaults are -14 dB and -62 dB (an emulator disagreement; found 4 Nov 2026, filed 5 Nov 2026)

- decides = "SBDK:2651-2652 ('Write any 8-bit value to this register to reset the mixer. After a reset, all the registers will be restored to their default values.'), 2686 (master, voice and MIDI: 'Default is 24 => - 14 dB.') and 2688, 2696 (CD: 'Default is 0 => - 62 dB.')"
- Seen [86Box] with the bench's MIXREAD 1.0 (results/mixer/mixread_c0.txt; C0, 86Box's own SB16, no uCDD; one boot, 4 Nov 2026): after SBPROBE writes 00h to register 00h, 30h-37h still read F8h (31, 0 dB) where SBDK's defaults are C0h (24, -14 dB) for master, voice and MIDI and 00h (0, -62 dB) for CD. The boot leaves F8h in all eight on C0, the pin and a2 alike.
- Filed (the owner, 5 Nov 2026, on the 13:22Z report): "the mixer reset values of 86Box's card and of a2's virtual mixer are filed as disagreements with the data sheet, 86Box's on the emulator-dispute list, a2's on CAND-27, both for the line-out measurement at A7". The PC's CT2291 after the same reset, read at A7, says which the real card does; the DOSBox-X twin (T6) the second emulator's.
- Effect on the sweep: none seen; no game in the sweep is known to reset the mixer and rely on the default levels (not searched).
- Evidence: emulator (one boot). Hardware: UNCONFIRMED.

### EMUMIX8X: 86Box's and DOSBox-X's SB16 read mixer 80h and 82h unlike the CT2291 (an emulator disagreement; 8 Nov 2026)

- decides = "SBDK:1027-1045 (82h: D2 to D0 defined, the rest reserved), 1106-1112 (80h: D3 to D0 defined, the rest reserved); silent on the reserved bits' values: the CT2291 decides (rule 1, the real hardware's response)"
- searched = "terms: Interrupt Status; hits: 164 in 36 documents (1543 6, 5595 6, 630 6, 686A 6, 686B 6, 756 6); 8 Nov 2026" (the chipsets' own status registers; SBDK the only SB16 one)
- Seen [86Box, DOSBox-X] with the bench's MIXREAD 1.0 in the sweep's boot
  without uCDD (results/env-v2/mixread_C0.txt and mixread_X0.txt, 8 Nov
  2026): 80h 02, 81h 22, 82h 20 on both. The CT2291 [hardware, 17 Oct 2026;
  vsb/hw/ct2290_20261017/J/PROBE.TXT]: F2 22 80. Both emulators clear 80h's
  D7 to D4 where the card sets them, and set 82h's D5 where the card sets
  D7.
- On the emulator-dispute list with 86MIXRESET (the owner, 8 Nov 2026, 74.1).
- Effect: none seen. HOC's card test, the case that raised it, reads no
  mixer register (HOCCARD).
- Evidence: emulator; hardware (one card, one reading).

### A2MIX8X: a2's virtual mixer reads 80h 02 and 82h 00 where the CT2291 reads F2 and 80 (a fidelity note on the author's 0.9.5-a2; 8 Nov 2026)

- decides = "SBDK:1027-1045 (82h: D2 to D0 defined, the rest reserved), 1106-1112 (80h: D3 to D0 defined, the rest reserved); silent on the reserved bits' values: the CT2291 decides (rule 1, the real hardware's response)"
- Seen [86Box] with MIXREAD 1.0 under a2 before any game
  (results/env-v2/mixread_A2.txt, 8 Nov 2026): 02 22 00. The pin: F2 22 80,
  the card's own.
- A fidelity note (the owner, 8 Nov 2026, 74.1): a2 does not answer the card's
  reserved bits. No game is known to read them; HOC does not (HOCCARD).
- Evidence: emulator. Hardware: the CT2291's reading (EMUMIX8X).

### PARALLEL: how many 86Box recordings at once (A5's measured setting: one; measured 29 Oct 2026; a bench limit)

- decides = "silent: the owner's ruling of 29 Oct 2026 (the highest count of recordings at once that matches the single run) and the measurement"
- searched = "terms: parallel instances; hits: 0 in 0 documents; 2 Nov 2026"
- searched = "terms: underrun; hits: 84 in 14 documents (INTEL96 20, INTEL486_1995 13, INTEL94 10, CS4231A 9, CS4232 9, 630 6); 3 Nov 2026" (chip FIFO underruns, not 86Box's recorder; r3.9's new hits the same, PORTS_B's devices)

- Asked (the owner, 29 Oct 2026): "ten selected games recorded one at a time,
  then two at a time, then four, each instance with its own display, work
  copies and capture; compare in-case underruns per capture (alrec.txt) and
  HARNESS_ERROR retakes. The highest instance count whose rates match the
  single-instance run is A5's and A6's setting, recorded in NOTES with the
  data."
- Measured [86Box 6.0 b9001 on the bench's 20-thread host, dynarec off, the
  pinned C2 build at 32 frames, the sweep's zero-interaction run of 90 s]:
  the recorder's stopped-source records inside the window, per capture.

  | game | 1 at a time | 2 at a time | 4 at a time |
  |---|---|---|---|
  | DOS_ACT/LOLLYPOP | 230 | 296 | 1395 |
  | DOS_ACT/REDRAMRA | 10 | 12 | 619 |
  | DOS_ACT/BATTLEAR | 774 | 1412 | 2337 |
  | DOS_ACT/TRACKATT | 5 | 450 | 1937 |
  | DOS_ACT/DEDERBY | 40 | 233 | 1736 |
  | DOS_THNK/STARGENE | 5 | 474 | 2041 |
  | DOS_ACT/FXFIGHTE | 0 | 12 | 1188 |
  | DOS_THNK/GOB3 | 5 | 359 | 1989 |
  | DOS_THNK/XCOMUF | 114 | 554 | 615 |
  | DOS_THNK/ADOM | 9 | 6 | 6 |
  | median | 10 | 328 | 1566 |
  | total | 1192 | 3808 | 13863 |

  HARNESS_ERROR: 0, 0 and 0 (every capture within 0.02 % of the wall
  clock). Runs pm1-, pm2- and pm4-GAME; the first 2 and 4 passes (.take1)
  had every second instance refused by the bench's recording guard and are
  not counted.
- Reading: two at a time already multiplies the underruns (median 10 to
  328; 8 of 10 games up); four at a time by about 150. The capture check
  does not see it: the recorder fills a starved stretch with silence and
  the length stays right, so only the underrun record shows the harm.
  BATTLEAR's watchdog read HANG alone and RUNNING beside others: the
  sound's gaps move the verdicts too. Only one at a time matches.
- Setting: one recording at a time for A5 and A6 (the bench's
  results/parallel.json, instances 1). A5's 762 runs at about 2 minutes
  each: about 26 hours.
- Note: even alone, some games starve the recorder (BATTLEAR 774,
  LOLLYPOP 230, XCOMUF 114 in 90 s): 86FILL's mechanism (above), the
  emulated machine behind real time without the recompiler. Those games'
  gaps are the bench's on C0 and C2 alike; the whole-window comparison
  must read them against the run's underrun record before calling a gap
  the driver's.

### TIER3CPU: the sweep's CPU (Tier 3 at a Pentium 133; measured 29 Oct 2026; a bench limit)

- decides = "silent: the owner's ruling of 29 Oct 2026 (the highest CPU at which all ten games stay under 2 % inserted silence, Pentium-class the floor) and the measurement"
- searched = "terms: inserted silence; hits: 0 in 0 documents; 2 Nov 2026"

- Ruled (the owner, 29 Oct 2026): "Measure the same ten games one at a time
  at MMX 200, MMX 166 and Pentium 133 (C2; C0 for the three heavy ones as
  well). Inserted silence per capture from alrec.txt as a fraction of the
  90 s window. The Tier 3 CPU is the highest of the three at which all ten
  stay under 2 %; the floor is Pentium-class (uCDD's documented
  sub-Pentium limitation; no 486). C0 and C2 run at the same CPU. Tier 0-2
  stay at MMX 233." With it, a new harness rule: a sweep run whose recorder
  filled over 2 % of the window is HARNESS_ERROR and taken again, and the
  HANG test counts silence only outside the filled spans.
- Inserted silence: from the recorder's record, each streaming OpenAL
  source's queue replayed with its measured buffer (20.0, 27.83 and 22.26
  ms; source 4 queues only when it has sound and is not counted); where a
  buffer comes after the queue ran out, the recorder filled. The worst
  source's share of the window. Proven: a 3 s stall of 86Box's sound
  thread read 3.34 % (HARNESS_ERROR), a 1 s stall 1.14 % (recorded).
- Measured [86Box 6.0 b9001, dynarec off, the pinned C2 build at 32
  frames and C0, the sweep's zero-interaction run; MMX 233 from PARALLEL's
  single-instance runs (C2) and three C0 runs]: the inserted share and the
  watchdog's state.

| game | 233 C2 | 200 C2 | 166 C2 | 133 C2 | 233 C0 | 200 C0 | 166 C0 | 133 C0 |
|---|---|---|---|---|---|---|---|---|
| LOLLYPOP | 5.54 % running | 2.41 % running | 0.02 % running | 0.00 % running | 6.50 % running | 3.01 % running | 0.12 % running | 0.00 % running |
| REDRAMRA | 0.16 % running | 0.09 % running | 0.00 % running | 0.01 % running |  |  |  |  |
| BATTLEAR | 17.63 % hang | 9.58 % hang | 3.09 % hang | 0.00 % hang | 15.15 % hang | 10.29 % hang | 2.91 % hang | 0.01 % hang |
| TRACKATT | 0.13 % exited | 0.00 % exited | 0.01 % exited | 0.50 % hang |  |  |  |  |
| DEDERBY | 0.78 % running | 0.19 % running | 0.09 % running | 0.00 % running |  |  |  |  |
| STARGENE | 0.09 % running | 0.00 % exited | 0.16 % exited | 0.00 % exited |  |  |  |  |
| FXFIGHTE | 0.01 % running | 0.00 % running | 0.01 % running | 0.04 % running |  |  |  |  |
| GOB3 | 0.15 % running | 0.10 % running | 0.11 % running | 0.01 % running |  |  |  |  |
| XCOMUF | 2.63 % running | 0.00 % running | 0.01 % running | 0.04 % running | 2.07 % running | 0.08 % running | 0.18 % running | 0.00 % running |
| ADOM | 0.20 % hang | 0.10 % hang | 0.03 % hang | 0.00 % hang |  |  |  |  |
| worst | 17.63 % | 9.58 % | 3.09 % | 0.50 % | 15.15 % | 10.29 % | 2.91 % | 0.01 % |

- Restated (the owner, 3 Nov 2026, question 51: filled time counts the
  confirmed underruns only, those the recorder's record shows as AL_STOPPED
  and the restart; "Restate TIER3CPU's inserted-silence figures under the
  new counting for the record"; rule 7 form, the table above kept as
  measured). The same runs (cpu-*, pm1-*), the worst source's share of the
  90 s window on confirmed underruns, and the worst union over sources (the
  sweep's own measure since 3 Nov, question 48's reading 1):

| game | 233 C2 | 200 C2 | 166 C2 | 133 C2 | 233 C0 | 200 C0 | 166 C0 | 133 C0 |
|---|---|---|---|---|---|---|---|---|
| LOLLYPOP | 3.98 % | 1.48 % | 0.00 % | 0.00 % | 4.76 % | 1.89 % | 0.09 % | 0.00 % |
| REDRAMRA | 0.11 % | 0.05 % | 0.00 % | 0.00 % |  |  |  |  |
| BATTLEAR | 12.66 % | 6.61 % | 1.76 % | 0.00 % | 11.98 % | 7.14 % | 1.73 % | 0.00 % |
| TRACKATT | 0.08 % | 0.00 % | 0.00 % | 0.33 % |  |  |  |  |
| DEDERBY | 0.46 % | 0.07 % | 0.08 % | 0.00 % |  |  |  |  |
| STARGENE | 0.08 % | 0.00 % | 0.16 % | 0.00 % |  |  |  |  |
| FXFIGHTE | 0.00 % | 0.00 % | 0.00 % | 0.00 % |  |  |  |  |
| GOB3 | 0.09 % | 0.06 % | 0.09 % | 0.00 % |  |  |  |  |
| XCOMUF | 1.50 % | 0.00 % | 0.00 % | 0.00 % | 1.19 % | 0.06 % | 0.14 % | 0.00 % |
| ADOM | 0.20 % | 0.08 % | 0.00 % | 0.00 % |  |  |  |  |
| worst | 12.66 % | 6.61 % | 1.76 % | 0.33 % | 11.98 % | 7.14 % | 1.73 % | 0.00 % |
| worst, union | 22.55 % | 12.12 % | 3.82 % | 0.65 % | 19.47 % | 12.92 % | 3.53 % | 0.00 % |

  The planted stalls on the same counting: 3000 ms 3.33 to 3.42 % (each one
  confirmed span of 3.0 s), 1000 ms 1.09 to 1.14 %. As TIER3CPU measured it
  (the worst source), MMX 166 would now meet the 29 Oct rule (1.76 % on C2,
  1.73 % on C0); on the sweep's union it fails (BATTLEAR 3.82 %, 3.53 %),
  and the Pentium 133 stays under (0.65 % at worst, TRACKATT C2). The CPU is
  unchanged: the charter sets it per batch and nothing changes mid-sweep
  but the referee (the owner, 3 Nov 2026).
- Chosen: the Pentium 133 (pentium_p54c, 133 MHz, multiplier 2), every
  game under 2 % on C2 (0.50 % at worst) and on C0 (0.01 %). MMX 200
  fails on two games, MMX 166 on one. Set in the bench's thresholds.toml
  [sweep] cpu; the sweep uses it unless told otherwise.
- The CPU moves some games' own outcomes, on C0 as on C2: TRACKATT returns
  to DOS at 166 and above and sits still at 133; STARGENE runs at 233 and
  returns to DOS at the three slower CPUs. So C0 and C2 at the same CPU is
  the only fair comparison, as ruled.
- Timing: the bench's sweep timing comes from a Pentium 133; the PC at MMX
  233 decides timing (A7's kit entries say so).

### ACSIG: every sound measure reads the AC signal (the owner, 5 Nov 2026, questions 64 (a) and 63 (a); a bench setting)

- decides = "silent: the owner's ruling of 5 Nov 2026 (question 64 (a), with 63 (a)); no document describes this bench's capture or its measures"
- searched = "terms: DC offset, DC level, AC coupled, high-pass, DAC output, silence; hits: 108 in 27 documents (CS4231A 12, ES1869 12, ES1869B 12, CS4232 10, SB202SPEC 9, ES1878 7); 5 Nov 2026" (closest: ES1869:645 "FOUT_R is AC-coupled externally to CIN_R to remove DC offsets", an ESS sheet; SB202SPEC:103, the DAC's mute and its pops)

- Ruled (the owner, 5 Nov 2026, on the 04:35Z report): "64: (a), with these
  additions. The high-pass is applied to the whole recording before every
  measure that reads samples: the first-sound detector, sound in the
  window, the watchdog's silence test, cover, and any other consumer the
  agent lists (the list is in the row, and each is marked AC after the
  change). The filter's corner and order are recorded in thresholds.toml,
  chosen as the lowest corner at which the planted flat step (-10 dBFS, no
  sound) reads silent with margin under the detector's length and a planted
  50 Hz tone at -40 dBFS reads as sound; both plants in the test." 63: "gaps
  of up to one recorder buffer (20 ms) are bridged before the length test;
  a planted burst train (14-frame bursts, 10 ms gaps) must read as one
  sound starting at its first burst; the detector length is re-derived with
  bridging on."
- Why: 86Box's own SB16 holds its DAC's last value (a DC level near -10
  dBFS on C0), a held PC speaker leaves one on any configuration, and a
  card's line out is AC-coupled; the measures read each frame's RMS with
  the DC in, so C0's DAC hold read as sound (acfirst.csv: 148 of 497 A6 C0
  runs read otherwise).
- The filter: runs/rec/acsig.py, a Butterworth high-pass ([sweep] hp_order,
  hp_corner_hz), causal, run once over the whole recording from its first
  sample before any window is cut; the stored capture is never changed.
  The bridge: [sweep] first_sound_bridge_s (0.02 s). Plants:
  runs/rec/test_plants.py; the corner: runs/rec/corner_select.py
  (results/sweep/hp_corner.txt).
- Set (5 Nov 2026, bench 03dd357 and e3123d9; emulator): order 1 at 6.4 Hz,
  the lowest corner at which the -10 dBFS step runs at most 12 frames over
  -50 dBFS (17 less a margin of 5) and the 50 Hz tone at -40 dBFS reads as
  sound from its first frame. The length then re-derived by the 58 rule on
  the AC signal with the bridge: 35 frames, 0.35 s (HEXENBEY's takes part
  from 14 to 34 frames; the bridge alone gives 35 on the raw signal too).
  For 35 frames the corner rule's lowest would be 2.5 Hz, where the launch
  beep's tail reads as sound and the 58 rule falls to 2 frames: the corner
  kept at 6.4 Hz, the question put to the owner (STATE question 65).
  Reproduction: the new code with the filter and bridge off passes the old
  detector's 54 test cases and fsmin's 4 Nov calibration line for line.
- Answered (the owner, 5 Nov 2026, question 65): "The corner and the length are
  one calibration, not two: the corner must make every bench-made transient
  (the planted -10 dBFS step and the launch beep's end) read silent within
  the detector length, with the planted 50 Hz tone at -40 dBFS still reading
  as sound; the length is the 58 agreement length or the longest bench-made
  transient at that corner plus margin, whichever is greater. The pair 6.4
  Hz with 0.35 s satisfies this and is adopted". Its 64 wording "the lowest
  corner at which the step reads silent" withdrawn (rule 7 form: the text
  above kept). The pair's plants recorded beside it (bench 7648958;
  thresholds.toml [sweep] ac_transient_step_frames = 12, the -10 dBFS step;
  ac_transient_beep_frames = 8, the launch beep's end; the length 35 frames,
  the greater of the 58 agreement length and the longest plus the margin of
  5) and checked by test_plants.py; corner_select.py --pair checks a pair
  against the rule: 2.0 Hz does not hold (the step needs 43 frames), nor
  100 Hz (the tone's quietest frame -52.11 dBFS); 2.5 Hz with 35 frames
  does (30 + 5), so the rule bounds the pair and the ruling chose 6.4 Hz.
- Known limits (test_plants.py info lines): a sound-free DC step inside a
  still stretch keeps the watchdog at RUNNING at any corner the 50 Hz tone
  allows; a step to full scale runs 14 to 15 frames. Notes shorter than the
  length (the owner, 5 Nov 2026, question 65): HEROLANC's PC-speaker music,
  notes of 0.21 to 0.23 s with gaps of 40 to 50 ms, reads no first sound on
  C0 and the pin at 0.35 s; a known limit of the detector, its row judged on
  match and cover; a detector counting a run of short notes as one sound is
  listed for A7's instrument review, not changed now.

The list (the consumers that read a capture's samples, from reading every
reader in runs/ and runs/rec; marked AC once its change is in and its test
has run):

| AC | Consumer | Where | Mark |
|---|---|---|---|
| AC-1 | the first-sound detector and sound in the window (first_audio_s, first_audio_guest_s, audio_present), and through it the harness rule's instant (C0's own; C2's and A2's from the C0 twin) | sweep.py main | AC (bench 03dd357) |
| AC-2 | the first sound before a reboot (REBOOT cut) | sweep.py main | AC (bench 03dd357) |
| AC-3 | the watchdog's silence test (HANG) and silent waits | sweep.py watchdog | AC (bench 03dd357; the filled-span mask runs on by the filter's settling time) |
| AC-4 | fsmin: calibrate (the length) and rejudge (first_rejudged_ac.csv) | runs/rec/fsmin.py | AC (bench e3123d9) |
| AC-5 | the harness rule's first sound found again (harness_rejudged_ac.csv) | runs/rec/rejudge_inserted.py | AC (bench fbcfb09, 19eb4dd: harness_rejudged_ac.csv on the 18 A6 plans; the raw reproduction, run lines identical on b01 to b03) |
| AC-6 | the re-judged watchdog, REBOOT cut and sound in the window (watchdog_rejudged_ac.csv) | runs/rec/rejudge.py | AC (bench fbcfb09, daaa855, 19eb4dd: watchdog_rejudged_ac.csv on every A5 and A6 plan; the raw reproduction, "0 runs otherwise" on c8b067d9 and a06419fc) |
| AC-7 | audiocmp --whole present (a pair's sound in the window) | runs/rec/audiocmp.py | AC (bench fbcfb09: test_audiocmp "0 bad", wholeplant's silent, dchold and tone50) |
| AC-8 | audiocmp --whole first | runs/rec/audiocmp.py | AC (bench fbcfb09: test_audiocmp's burst trains and tone) |
| AC-9 | audiocmp --whole gaps | runs/rec/audiocmp.py | AC (bench fbcfb09: test_audiocmp's C0 hold, wholeplant's gap and dcafter) |
| AC-10 | audiocmp --whole cover | runs/rec/audiocmp.py | AC (bench fbcfb09: test_audiocmp's cover case, grid 1.01; cover_rule "grid" provisional, STATE question 66 (1)) |

- Derived (read no samples; AC through the above): calclass.py,
  calpairs.py, calthresh.py, sweeppairs.py, loadcheck.py, calbatch.py's C0
  reference for C2 and A2, the re-run set.
- Measured at the re-judge (5 Nov 2026, bench fbcfb09): audiocmp's counts (pieces, steps back, jumps,
  on time) move by one to ten with the window's decode, not the filter: the whole recording decoded
  and cut (the AC path) against ffmpeg's windowed decode (the raw path). wholeplant's repeat plant
  (a 0.3 s piece played three more times) reads back 6 against the clean copy's 4 on the windowed
  decode (as on 29 Oct) and 5 against 5 on the whole decode, with the filter or without it. So the
  re-judge's fast path keeps the counts and match from the raw reports and reads present, first, gaps
  and cover again on the AC signal; its proofs (27 pairs read whole too) agree on present, gaps,
  cover and match in all 27 and differ only in the counts (STATE question 66 (3), for the owner).
- AC already (by their own band or each frame's mean), unchanged:
  audiocmp's match, speed, back, jumps, ontime (150 to 4000 Hz); locate,
  envelope, the CD lag (300 to 3000 Hz); cdlevel; sweep.launch_beep;
  tonecheck's silence, side, tone and band checks.
- Kept raw on purpose (they read exact zeros, ramps or sample-exact
  repeats, which a high-pass would remove): the readers (the bench's read_wav,
  sweep.wav_tail), the capture hash and store, tonecheck's exact-zero,
  ramp, grid and edge checks and beep_onset, capbreak, stalls, hoststall,
  underruns, pitchcal, stale.py, closing_beep, the live launch-beep poll.
- Outside A5 and A6, reading the DC, not in this change (for a later row):
  tonecheck's onset check and sndreg's loudness.

### CALTHRESH: the sweep's pass limits, from the control's own spread (set 1 Nov 2026 from plan 28b798e7; a bench setting)

- decides = "silent: the owner's rulings of 30 and 31 Oct 2026 (the limits from the control's own run-to-run spread on the known-good games) and plan 28b798e7's measurement; no document sets a pass limit for this comparison"
- searched = "terms: threshold; hits: 316 in 40 documents (1543 20, 5597 20, 630 20, INTEL486_1995 20, INTEL94 20, INTEL96 20); 3 Nov 2026" (electrical and FIFO thresholds of chips, none a sound comparison; r3.9's new hits the same)

- Ruled (the owner, 30 Oct 2026): "Thresholds from the C0/C2 distributions
  of the WIKI-WORKS and SNDREG games, each value with its data in NOTES and
  thresholds.toml"; 31 Oct 2026 (question 38 item 3): "Thresholds from the
  new plan's pairs; the provisional values stay in thresholds.toml marked
  provisional until then; '2 of 3 runs to pass' stands."
- The data [86Box 6.0 b9001, dynarec off, Pentium 133, the PC's boot; plan
  28b798e7, pass: 504]: the 54 known-good games with sound; each game's C0
  runs 2 and 3 and C2 runs 1 to 3 against its C0 run 1 (audiocmp --whole,
  89 s from each run's own launch beep); all 54 have 50 or more matched
  pieces in every C0 pair, so all 54 set the limits. The bench's
  runs/rec/calthresh.py 28b798e7 prints every number here.
- The rule: match and cover at the largest multiple of 0.05 below C0's own
  floor; gaps, steps back and jumps at the game's own C0 maximum plus the
  95th percentile of |C0-2 - C0-3| rounded up; first audio at C0's largest
  spread plus C2's median lag, rounded up to the half second.

| limit | set | provisional (c22a5073, the bench's boot) | C0 against C0 | C2, for scale |
|---|---|---|---|---|
| match_min | 0.95 | 0.85 | floor 0.96 (SSF2T), p5 0.99, 108 pairs | p5 0.00, 162 pairs |
| cover_min | 0.85 | 0.90 | floor 0.86 (RAYMAN), p5 1.00 | p5 0.00 |
| speed_tol | 0.02 | 0.02 | max 0.000, 108 of 108 at 1.00 | Quake alone off by more than 0.02 (1.05) |
| gaps_extra | 1 | 2 | p95 0.4, max 5 | over the C0 max: p95 18.9 |
| back_extra | 15 | 9 | p95 14.1, max 50 | p95 43.7 |
| jumps_extra | 25 | 17 | p95 24.5, max 58 | p95 39.8 |
| first_audio_extra_s | 3.0 | 3.0 | spread max 0.81 s, p95 0.08 | median lag 1.71 s (uCDD mounts after the beep) |
| runs_to_pass | 2 | 2 | the owner's | |

- Moved by the new limits (each read): to C2_DIFFERS BIGREDRA, DEDERBY,
  GTA, LOLLYPOP, MKTRIL, SWTIECD; to PASS RAYMAN, SPIREXC. Under them the
  84 games classify PASS 17 (the bench's reports/calibration.md has every
  game's bin).
- The classifier's plants hold under the new limits (runs/rec/calclass.py's
  silent, slow and pitch plants fail; a 1 s gap and three 0.3 s repeats
  pass, inside the control's own noise).

### SWEEPWD: the sweep's watchdog misread three ways a game stops (found and fixed 1 Nov 2026; a bench fault)

- decides = "5597 (5597:4993-4998, the video mode table: modes 0 and 1 are 40x25 in 8x8 cells at 320x200 and in 9x16 cells at 360x400, the two geometries the reader read first; 8x14 at 320x350 (5597:4994, 4997), listed too, read since 2 Nov 2026: rule 7, the old text \"is not read: a limit, noted 2 Nov 2026\"); silent for the screens' words (the prompt after a message's own text, the cursor's two phases, DOS's 'Abort, Retry, Fail', 'Packed file is corrupt', DOS/4GW's 'Crash address (unrelocated)'): no document holds them; this bench's own screens decide (test_sweep's cases)"
- searched = "terms: 40x25; hits: 43 in 7 documents (RBIL_A 20, 5597 13, DOC_MEMORY 4, RBIL_B 3, DOC_CMOS 1, RBIL_M 1); 3 Nov 2026" (r3.9: RBIL_A's INT 10h mode table names the same 40x25 modes; 5597 decides)
- searched = "terms: Abort, Retry; hits: 874 in 74 documents (1533 20, 1543 20, 496 20, 5582 20, 5597 20, 630 20); 3 Nov 2026" (chipset documents, not DOS's prompt; r3.9: RBIL_K:999 is another API's response codes; no document gives DOS's prompt)
- searched = "terms: critical error; hits: 56 in 13 documents (RBIL_G 14, RBIL_J 13, RBIL_K 8, RBIL_F 7, RBIL_H 3, DPMI09 2); 3 Nov 2026" (INT 24h named; none gives the prompt's screen form; r3.9: RBIL_J:8914 is INT 24h itself, RBIL_J:8955-8958 has COMMAND.COM's handler replace the kernel's; none gives the prompt's screen form)
- searched = "terms: Crash address; hits: 0 in 0 documents; 2 Nov 2026"
- searched = "terms: Packed file; hits: 0 in 0 documents; 2 Nov 2026"
- searched = "terms: 8x8 font; hits: 2 in 1 documents (RBIL_M 2); 3 Nov 2026" (r3.9: RBIL_M:4464 is another product's 80x43 mode)
- searched = "terms: reboot, reset vector, power-on self test; hits: 104 in 44 documents (RBIL_L 11, RBIL_C 6, 766 5, 768 5, EMS 5, RBIL_D 5); 3 Nov 2026" (REBOOT: the chipsets' reset logic and A20 at a reset; none gives what a screen shows after one; r3.9: the new hits are BIOS and chipset reset services; the watchdog's REBOOT is the bench's)
- searched = "terms: FFFF:0000, FFFF0; hits: 56 in 20 documents (DOC_OPCODES 7, I386 7, INTEL94 7, INTEL96 6, 1543 4, PIIX4 3); 3 Nov 2026" (I386:9993, execution begins at FFFFFFF0H after a reset: the plant's jump goes there in real mode; what the machine shows after is the bench's own screens, the plants decide; r3.9: the same, I386:9993 still the line)

- Found reading the last screen of every record of plans 28b798e7 and
  4a2b8cd3 (L11), emulator: a message with no newline puts the prompt at
  the end of its own line (THEXDER "Packed file is corruptC:\>" read
  HANG); the cursor reads "_" in one phase as it reads "?" in the other
  (JURASSIC "Please run INSTALL.EXEC:\>_" and ALIENTRI's "You must have
  the Alien Trilogy CD in the drive." read RUNNING, the blink changing the
  screen); DOS's critical error waits for a key (JOHNNYBA's C0 "CDR101: Not
  ready reading drive G / Abort, Retry, Fail?" read RUNNING with audio, the
  launcher's CD track playing under it).
- Fixed (bench 02a5235, 3f64781): the prompt counts at the end of the last
  line, both cursor phases are stripped, "Abort, Retry, Fail" is CRASH.
  L4: the four real screens are runs/rec/test_sweep.py cases, BAD on the old
  rules, ok on the new (0 bad); the HANG, CRASH and EXIT plants re-judge as
  recorded. rejudge.py: 24 of 504 runs of 28b798e7 moved, all in those four
  games; 0 of 160 of 4a2b8cd3. c22a5073, the bench-boot baseline, was not
  re-judged.
- The verdicts it moved: four games became C0_NOT_PASS, each given its C0
  run at MMX 233 (plan fda2f4b5, pass: 4; the cpu_sensitive rule), each
  failing there as at the Pentium 133; bins in the bench's
  results/calibration/bins.csv.
- 40-column text (2 Nov 2026; the owner, 31 Oct 2026, question 39: "the
  screen reader gains the 40-column mode before A6, with a plant"): the
  reader read only 80 columns, so Assault Rigs' DOS/4GW crash dump (40
  columns) read HANG. screen.py now reads a shot that fails 80 columns as
  40 columns of 18 pixels in both geometries 86Box draws: 400-line (9x16,
  the 8x16 font, dots 2 px wide) and 200-line (8x8, the BIOS's 8x8 font,
  dots 2.25 px wide, lines 2 px high); every pixel of a cell checked
  against its glyph drawn at full size; a geometry counts only when 98 % of
  its edge cells read (Destruction Derby's graphics frames had read as
  text from samples alone; found in the re-judge, fixed). DOS/4GW's "Crash
  address (unrelocated)" is CRASH (its error line can scroll off). Plants
  (fixtures/sweepplant CRASH40, CRASH40L: mode 1 in 400 and 200 lines, then
  a divide by zero; C0 development runs pcb4-plant-*, recompiler off): both
  read CRASH with the 40-column read and RUNNING without it; CRASH40 read
  in the 400-line geometry (129 of 129 lit cells), CRASH40L in the 200-line
  (128 of 129, the cursor). test_sweep: Assault Rigs' C0 screen BAD before,
  ok after. Re-judge: Assault Rigs' six runs HANG -> CRASH (the same dump
  on C0 and C2), nothing else moved in 28b798e7, 4a2b8cd3, fda2f4b5 (bench
  7f8057d, 5cd47a2, 878940d, 2042f2d).
- The EGA shape (the owner, 2 Nov 2026: "Add the EGA 40-column shape (8x14,
  350 lines) to the screen reader with a plant before A6; it is the SWEEPWD
  search's finding"): plant CRASH40E (mode 1 after 350 scan lines selected;
  fixtures/sweepplant, bench 403303b), development run pcb6-plant-CRASH40E
  with GL_VOODOO=1, read RUNNING before the change. 86Box draws the 350
  lines scaled to 400: each 14-line cell in 16 pixels, glyph rows 4 and 11
  doubled; 8 dots at 9/4. The maps of all three geometries fitted to the
  plants' known text, 0 pixels off each; the first 8-dot map (x / 2.25) had
  been 908 pixels off on CRASH40L and read within MAXDIST. screen.py reads
  the 8x14 shape with the BIOS's 8x14 font (bench a426e9e); test_sweep: the
  CRASH40E case BAD before, ok after, with the 400- and 200-line plants and
  every earlier case, 0 bad.
  REBOOT (2 Nov 2026; the owner, the fifth decision, item 2: "the boot marker
  written twice, or a POST screen after launch, proven on a plant that jumps
  to FFFF:0000"): the watchdog had no state for a machine that restarts; the
  plant REBOOT (fixtures/sweepplant, bench d5faee7: a line, then jmp
  FFFF:0000) restarts 86Box every few seconds under JemmEx on C0 and under
  the pin on C2 (development runs pcb7-plant-REBOOT-c0 and -c2: 10 and 8
  boots in the window), and both read RUNNING. Now (bench ce23c37, taken by
  the hourly backup, its record f97d577): game_live's GL_BOOTMARK writes
  "boot" to C:\OUT\BOOT.TXT from AUTOEXEC's first line, the sweep sets it
  and records boots; REBOOT, before every other state, when the marker is
  there twice or the S3 video BIOS's banner is a shot's first line after
  the beep. Only the banner on the first line: the BIOS's later lines (PCI
  device listing, Update ESCD, Starting Windows 98) are still on screen
  after the launch in 332 to 394 of 28b798e7's 504 runs, none restarted,
  and Twinsen's Odyssey prints the banner's words on line 19 as it starts
  (5 runs). test_sweep (e1b0e42): 6 bad before (both plants RUNNING; the
  marker cases without the parameter), 0 bad after (REBOOT by shots and
  marker, by the shots alone, by the marker alone; one boot RUNNING).
  Re-judge of 28b798e7, 4a2b8cd3, fda2f4b5: 0 moved. End to end with the
  changed sweep (pcb8-plant-REBOOT-c0, -c2): "REBOOT at 1.9 s", 10 boots;
  "REBOOT at 1.4 s", 8 boots. calclass ranks REBOOT as a stop. Evidence:
  emulator (development runs, recompiler off; not ledger plans).
- Known limit (seen 5 Nov 2026 in A6 batch b11, plan e6399b69; not changed:
  for A7's instrument review): the HANG test reads the level over the whole
  still stretch, from the first shot that matches to the window's end, and
  the shots are 2 s apart, so the state follows the shot grid's phase.
  FLY1984: the same still screen and silence on all three after a short
  opening sound (its last frame over -60 dBFS at 1.69 to 1.82 s); C0 and C2
  HANG, A2 RUNNING, because A2's first still shot came before the sound's
  end (the stretch at -45.5 dBFS on the AC signal against -60). OSTEALTH:
  all three silent at the same screen whose TOP SECRET blinks slowly; the
  shots caught a change near the end on C0 and A2 (RUNNING) and none in
  C2's last 28 s (HANG at 67.4 s). Read from the pictures and the AC
  signal (scratch stilllvl.py, spanlvl.py, keys.py); evidence: emulator.

### VOODOO: 86Box's Voodoo Graphics on the sweep machine (proven 2 Nov 2026; a bench setting)

- decides = "silent: the owner's ruling of 31 Oct 2026 (question 39 (a): added for A6 once proven on the watchdog plants, one Glide game, and one non-Glide known-good game whose C0/C2 pair must match its pre-Voodoo pair, timing and recorder unchanged) and the measurement; the PC's card is a Diamond Voodoo 1, 4 MB (the owner, 2 Nov 2026)"
- searched = "terms: Voodoo; hits: 1 in 1 documents (docs/history.md 1); 2 Nov 2026" (the bench's own history, naming the PC's card)
- searched = "terms: Glide; hits: 1 in 1 documents (DOC_INTERRUP__ 1); 2 Nov 2026" (an interrupt-list entry, not the card)
- The setting: game_live.py GL_VOODOO=1 (bench 5aab3e1, ceaa5c9): [Video] voodoo = 1 and [3Dfx Voodoo Graphics] type 0, framebuffer_memory 2, texture_memory 2 (4 MB, as the PC's), 86Box's defaults otherwise (bilinear 1, dithersub 1, dacfilter 0, recompiler 1: the rasterizer's, not the CPU's), render_threads 2 (host load, L6). 86Box saves the section under that name.
- Proven [86Box 6.0 b9001, recompiler off, Pentium 133, the PC's boot; development runs pcb5-vd-*]: the five watchdog plants (HANG, CRASH, EXIT, CRASH40, CRASH40L) read as without the Voodoo, no underruns, inserted under 0.03 %; Shadow Warrior's Glide build (SW3DFX, "Version 1.2 (3Dfx v1.1)") reaches its 3D menu with sound on C0 and C2, where without the Voodoo it stopped at its Glide check (C2 against C0: match 1.00, cover 0.93, speed 1.00); Alone in the Dark with the Voodoo against 28b798e7's C0 run 1 without it: C0 x3 and C2 x3 pass the classifier's limits (calclass.judge_run), first audio 1.27-1.28 s and 2.15 s as without (1.26-1.27, 2.14-2.15), inserted at most 0.1 %, underruns at most 4 as before (bench 397b202, results/calibration/voodoo_pairs.csv).

### TOL2: "within 2" in the interrupt counts of CLIGAP, PICHOLD and DMAMC (a bench tolerance; written 27 Oct 2026)

- What: T2.EXE judges the card's interrupts over a span against the blocks
  due in it (22050/4096 a second over the span's BIOS ticks), within 2:
  CLIGAP and PICHOLD from MIX to OFF, DMAMC each 27-tick phase.
- Origin: mine (bench ec21fab, CLIGAP; copied into PICHOLD e7815d4 and
  DMAMC 8e94c0a), not a document's. The span is measured in BIOS ticks
  (55 ms) and a block (186 ms) can fall either side of each end: one at
  the start, one at the end, 2 in all.
- What it judges: that blocks keep coming at their rate through the span,
  not when any one block's interrupt comes. That is DMAMCR's (the owner, 27
  Oct 2026: the first interrupt after a set-up comes after the remainder
  of the interrupted block, SBG's block counter being the DSP's,
  8237:485-491 scoping the clear to the DMA controller).

### PITCHCAL The captured pitch's tolerance, calibrated from C0 (27 Oct 2026)

Rule (the owner, 27 Oct 2026, question 26, from rules-bot): tolerance = max(0.5 %, 3 x the largest C0 pitch deviation over all plans to date). The 1.5 % that stood before was rules-bot's uncalibrated figure in the fold (context/docs/project_a.md:205); the charter's 0.5 % at project_a.md:146-147 is Tier 0's resampler check on a synthetic tone, another measurement.
Figures (the bench's runs/rec/pitchcal.py, bench b36f058): every current C0 capture on disk, 1990 tone and band checks in 36 C0 plans, each check's peak within 5 % of its expected frequency in its own window (Hann, a parabola through the peak bin). The largest deviation 0.161 % (T2C0-SC8-M, S4, 374e7ae5-006: 1996.77 Hz against 2000); then T2C0-AI8 A0 0.129 % (2002.58 Hz), T2C0-SC8-M S0 0.099 %, T2C0-SC8 S4 0.092 %; every S16SC-M step 0.045 to 0.047 %. Result: max(0.5 %, 3 x 0.161 % = 0.483 %) = 0.5 % (thresholds.toml tone.freq_tolerance 0.005).
Applied with it: the band check's neighbourhood its own 5 % (tone.neighbourhood; three tolerances hid the 1940 Hz skirt plant at 0.5 %); ADPCM4's C2 expected from the DSP 4.13's table (VSB:292-304: A5h, R = 61, 10863.3 Hz, the tone 1977.1 Hz; measured 1976.7; the CT2291 1974). test_rec.py 36 of 36.
Judged again (887 current captures in 100 plans), the moves the tolerance makes: T2X-DAC d376fe5b PASS to FAIL x10 (1982.8 to 1984.9 Hz against 2002.0: 0.9 % low) and T2X-SC8 9646a9cc x9 (S4 1977.6 to 1980.2 Hz, 1.1 % low), both taken again as the owner asked (the plain variants of CAND-18 and CAND-19); A2's Tier 1 CD cases on C2, plan 0cf7cb43 (T1-PLAY6 x10, PLAY23 x4, PLAY5 x1: the CD's 440 and 1000 Hz at 438.2 to 1002.8 Hz in single 1 s windows, so under 90 % of windows inside 0.5 %), put to the owner (STATE question 27). The other moves are not the tolerance's: ccb39d17's T1 captures from before T1.EXE's TICK END; nine single captures to HARNESS_ERROR by question 21's rule (no host record, an unexplained lateness); one a fault in the re-judging script (a C0 plant judged as C2).
Open: the C2 expected pitch of SC8, AI8 and the other 41h cases is 2000 Hz in tonecheck, where the DSP 4.13's register plays 2003.0 Hz (VSB:292-304): a 0.15 % bias inside the 0.5 %, not yet corrected.

### STALLCAL: the recorder's stall, calibrated (a bench instrument; the owner, 26 Oct 2026)

- What: 86Box's recorder (OpenAL's writer running dry) puts exact digital
  silence into sound.wav, reached on a straight fade and ending on 86Box's
  20 ms buffer edge; the guest's own silence reaches the recording through
  86Box's SB16 filter and rings. A stall is no verdict (HARNESS_ERROR,
  plan_run takes the run again); a silence that is not one is the guest's.
- Thresholds: the bench's runs/rec/thresholds.toml [stall]: level 0 (exact
  silence), buffer_s 0.020 (the buffer edge), edge_samples 16, ramp_spread
  2, min_step 1.0 (the straight fade), band_min_s 0.001 and band_margin_s
  0.005 (a stall inside a band drop); bench b1db940.
- Data: the five breaks of 0cf7cb43-001, -013, -018 and ccb39d17-410 (25
  Oct 2026; the fade 35 to 43 counts a sample, equal to 1 count),
  7b2cdd5e-001 (26 Oct: 780 and 38 ms ending on the grid, no fade),
  7211c04e-006 and -009 (26 Oct: 896 exact zeros, 18.67 ms, on the grid
  after a fade of 59 to 60 counts a sample; under the gap check's 20 ms,
  read 20 and 21 ms by the mixed cases' band-drop check, which called them
  FAIL until bench 6d2f5db; taken again, both pass). Every stall since the
  Logo=0 bench is 896 zeros after a 64-sample fade: one 20 ms buffer.
- Proof, permanent: the bench's runs/rec/test_rec.py plants 13 faults on a
  capture it makes (stalls at a tone peak of 20.0, 20.5 and 30 ms, the grid,
  the guest's shape at 19.5 and 25 ms, each source gone, three broken
  captures, and the limit) and checks each verdict: 13 of 13 at b1db940;
  against e7815d4's tonecheck (before the band-drop rule) 11 of 13.
- Limit: a stall that starts within a sample or two of a zero crossing has
  no fade to see; if it does not end on the grid it is read as a gap
  (test_rec.py keeps it as a FAIL). So a Tier 2 FAIL on exact digital zero
  is judged stall or guest by hand in its row before it is a candidate
  (the owner, 26 Oct 2026); CAND-7 to CAND-16 carry that line.
- Rate (the owner, 26 Oct 2026: counted per plan; more on C2 than on C0 makes
  the stalls the subject; open in STATE until the cause is found or the
  rate shown stable): the bench's runs/stalls.py. Since the Logo=0 bench
  (a6ce4cf8, 26 Oct 10:43Z): C0 50 captures, no broken one, no stall's
  shape in the 40 on disk; C2 93 captures, ccb39d17-410 broken (the
  closing beep +0.060 s) and 7211c04e-006 and -009 stalls, and the scan
  finds two more inside passing captures (ccb39d17-403 and -405, 18.67 ms,
  under the gap check): 4 of 83 on disk. More on C2: the subject (STATE).
  Evidence: emulator.
- The C2 rule (the owner, 27 Oct 2026): the shape cannot tell a recorder
  stall from a refill uCDD missed inside one 86Box buffer, so under C2 the
  shape is a FAIL unless the recorder's host-side record shows a stall at
  that instant; C0 keeps HARNESS_ERROR. The record: the bench's
  runs/rec/alrec.c (bench 565a960), loaded into 86Box with LD_AUDIT for
  every recording, alrec.txt beside sound.wav: each OpenAL buffer queued
  and each underrun on the host's clock; thresholds.toml stall.host_window_s
  0.10 (provisional until a stall is caught with its record) and
  host_startup_s 1.0. test_rec.py judges each stall plant four ways: 25 of
  25. PICHOLD's three C2 stalls are FAILs by it (FLAKY-1).

- Corrected 27 Oct 2026 (the owner), in the rule 7 form, both kept:
  - Old text (26 Oct, and the morning of 27 Oct): the recorder's stall is
    told by the silence's shape (exact zeros on a straight fade or ending
    on the 20 ms buffer edge), HARNESS_ERROR; then, as the stalls fell on
    C2 only (C0 0 of 90 against C2 6 of 135: the rate's asymmetry,
    inferred, not measured), the shape under C2 a FAIL unless the host's
    record showed the recorder stalled at that instant.
  - New text (27 Oct 2026): whose silence is measured by the closing beep.
    A missed refill cannot move the beep; only samples the recorder adds
    can. An exact silence where sound is due whose length in whole
    buffers equals the closing beep's lateness is the recorder's insertion
    (HARNESS_ERROR); with the beep on time it is the guest's (FAIL by the
    gap rule); C0 and C2 alike, old captures included; the host record
    (alrec.txt) confirms from 27 Oct on. The shape rule is retired. The
    measure: every one of the six faults had the beep late by its silence
    in whole buffers (+0.020 s for 18.67 ms; -410 +0.060 s, no silence).
    Bench c426591; thresholds.toml [stall] beep_tol_s 0.010 (the beep read
    in 10 ms frames), insert_min_s 0.010; test_rec.py: insertions of one
    and two buffers HARNESS_ERROR four ways, silence in place four shapes
    FAIL on C0 and C2, 25 of 25 (against the shape rule's tonecheck 11).
- The planted host stall (the owner, 27 Oct 2026; the bench's
  runs/rec/hoststall.py, C0, T2.EXE SC8 C0, 18.3 s after the device
  opened). SIGSTOP and SIGCONT: 25 ms nothing; 50 ms an underrun in the
  record, nothing in the capture; 100 ms 38.67 ms of silence, the beep
  +0.060 s; 200 ms 138.67 ms, +0.160 s. SIGSTOP freezes OpenAL's mixer too,
  which a real stall does not, so the plant was also made inside 86Box
  (alrec.c RIG_ALSTALL: the sound thread held while the mixer runs on): 25
  ms nothing; 50 ms an underrun only; 70 ms no silence, the beep +0.020 s;
  80 ms 18.67 ms, +0.040 s; 90 ms 38.67 ms, +0.040 s (tonecheck: recorder
  insertion, the host record shows an underrun there); 100 ms 38.67 ms,
  +0.060 s. So the +20 ms signature (the beep late by the silence in whole
  buffers) holds for every real fault and for the 90 ms plant, but a
  planted stall can also leave the beep one buffer later than its silence
  (80 and 100 ms): the rule as written would call such a silence the
  guest's (STATE question 20). The record logs the underrun 1 to 23 ms
  after the silence ends in every plant: stall.host_after_s 0.040 (bench
  07ef9be) replaces the 0.10 s window around the start, which a 140 ms
  silence would have missed.
- Old captures judged again under the rule (27 Oct 2026, every capture
  with a tonecheck verdict, 552): three passes turned out insertions
  (0cf7cb43-033 T1-PLAY5, ccb39d17-403 and -405 T1-PLAY23, each 18.67 ms
  with the beep +0.020 s), kept as .ins1 and taken again: pass, pass,
  pass; no FAIL changed. 70 more (ccb39d17-391 to -470 bar PLAY23) read as
  unfinished because they predate T1.EXE's closing beep; plan 0cf7cb43
  replaced them as the audio evidence on 25 Oct.
- The rule as a sum (the owner, 27 Oct 2026, question 20): the buffers the
  recorder put in are the silences' in whole buffers (those no longer than
  the lateness) plus the buffers 86Box played again (a copy of the buffer 4
  back: 86Box's src/sound/openal.c queues 4 buffers a source and, finding
  it stopped, plays them again); an insertion when the closing beep is late
  by exactly that sum; silence where sound is due then HARNESS_ERROR;
  copies alone inside the 50 ms limit: the verdict stands, noted with
  their count; past the limit a broken capture; lateness not explained:
  reported, not judged (bench d0bed03; test_rec.py 29 of 29).
- Measured against it (27 Oct 2026). Replays: 22599c44-002 (C2), 9b053b5b-004
  (C0) and 4de3c65b-006 (C2) each hold three copies of the buffers 4 back
  at the record's underrun, the beep only 1 buffer late; 4de3c65b-005 (C2)
  the same three with the beep on time: a replay mostly takes the guest's
  place rather than adding to it, so the sum does not hold and these read
  "not explained". DAC C2: all ten of d376fe5b and both new runs with a
  record (corr-dac2-1, -2) +0.020 s, no underrun, no copy, the writer
  steady: that lateness is not the recorder's; the guest's beep comes 20
  ms late in DAC under C2 (C0 -0.000 s in all ten). The replay scan counts
  the SC8 tone's own repetition on C0 as copies (14.2 to 15.0 s, the same
  in 2c278c7c-005, corr-c0-1 and -5): not yet fit to count. Every capture
  judged again: 27 move to "not explained" (STATE question 21; none taken
  again yet).
- The record outranks the capture (the owner, 27 Oct 2026, question 21;
  bench eda4e08). With alrec.txt: an underrun where the checks judge is a
  recorder event (HARNESS_ERROR), whether it put sound in or took the
  guest's place; elsewhere it is noted; none makes the capture the guest's
  and the closing beep's lateness a result. Without a record: the silence
  and the beep's sum as before, the replay scan not used, "not explained"
  kept; only runs that are current evidence for a FAIL or a candidate are
  taken again, superseded runs never judged again. The replay scan is
  dropped (it counted a tone's own repetition, and could not tell it from
  86Box's replays within one capture). DAC under C2 judged: its record
  clean, its lateness the guest's; ticks_lost from the TSC (the guest's
  BIOS count behind real time) 16.7 to 17.4 ms over 77 ticks under C2,
  -1.4 ms on C0: the bench's trap cost, shown, not judged; it feeds the
  AKIT 8 kHz entry (EXPECTED_PERF if the PC loses ticks too). The current
  evidence judged again: 20 moved; the five that were evidence for a FAIL
  or a candidate taken again (0add08f0-008, -009, dc6405c7-005,
  0cf7cb43-079, 22599c44-002): the same verdicts, each record with no
  underrun where the checks judge; the 15 that were PASS evidence left as
  recorded. test_rec.py 31 of 31.
- The stall is the box's (the owner, 27 Oct 2026): host underruns at the same
  rate on C0 and C2 (since bench 565a960: C0 3 of 10, C2 3 of 14; the batch
  corr-*: C0 2 of 8, C2 1 of 8, DAC C2 0 of 2). The single-step hypothesis
  is demoted to why C2 gets silence where C0 gets a repeat. Correlation
  (bench 22da675, alrec.txt's writer lines, watch.txt): the nearest DONE
  poll or screenshot 280 to 900 ms from each underrun (polls 2.6 ms on
  average); OpenAL's wave writer kept writing every 20.2 to 20.3 ms through
  each (longest gap in any run 21 to 28 ms); 86Box's main source last
  queued 40 to 86 ms before: 86Box's sound thread fell behind. Nothing
  aligned, so each run now logs the host's load and the agent's CPU seconds
  at its start and end, and no build, test or git work runs while a plan
  records (plan_run's recording.flag; the backups to wait on it through
  runs/quiet.sh, the crontab change the owner's to apply). Same family as
  86FILL; the A5 CPU decision covers both.
## The feature branches (rows reconstructed 24 Oct 2026)

These four changes were ported from the fork's line onto the author's
0.9.4-a6 on 23 Oct 2026, one `feature/*` branch each, and committed with
Issue trailers but no row. The rows below are reconstructed 24 Oct 2026
from each commit's own message and HANDOFF ("four feature branches for the
author"), for the fixes index (tightening r3, T1). Each change is built,
not run, on that base: built at 128 and 32 frames and without resident
audio, and no test of any kind has run on it there.

### DISKIRQ: disk controller IRQs go straight to DOS (reconstructed 24 Oct 2026; built, not run)
- Fault: a PCI disk controller holds its level-triggered request until its
  real-mode handler runs. A protected-mode program waiting in a real-mode
  call for the disk never took the IRQ the DPMI host queued for it, so
  DOS/4GW games froze at their banner on a PC whose only IDE controller is
  a PCI card (the owner's Promise Ultra133 TX2, on IRQ 9, 14 or 3 by BIOS
  settings).
- Change: `UCDD -install` scans the PCI BIOS for mass storage controllers
  and builds a mask (IRQ 14 and 15, the IRQs found, one set by hand in
  UCDDSET's Disk row); the host's real-mode IRQ stubs and its
  protected-mode IRQ path send those IRQs to the real-mode handler. CDF5
  carries the mask at +24; UCDD.CFG version 5 holds the hand-set IRQ at
  offset 42. `SET UCDDPCI=OFF` skips the scan. Details: docs/disk-irq.md
  on feature/disk-irq.
- Commit: 6cdde91 on feature/disk-irq (also under feature/fast-dma).
- Evidence: data sheet (PCI BIOS 2.1, INT 1Ah B101h, B10Ah, B108h; class
  01h; PCI interrupts level-triggered and held until serviced); reading.
  Built, not run on 0.9.4-a6.
- Evidence state (24 Oct 2026): built, not run; no emulator claim and no ledger entry; prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

### STEPASIDE: the driver steps aside while it has nothing to add (reconstructed 24 Oct 2026; built, not run)
- Behaviour: while no mounted image is bound for CD audio and the
  physical card can be the virtual one at the same port, IRQ and DMA, the
  driver stops its output, gives back the trapped ports but the
  keyboard's, and the host offers no DPMI and hides no VCPI: a game talks
  to the real card as without the driver. A mount of an audio disc (or an
  MDM list with one) brings it back; the state changes only at a mount, an
  eject and the end of the install.
- Change: UCDDSET's "uCDD driver always on" keeps the driver on (greyed
  while the cards cannot pair); UCDD.CFG version 5 offset 43; the host's
  dormant byte is offset 10 of its resident state. Details:
  docs/step-aside.md on feature/step-aside.
- Commit: f7560a6 on feature/step-aside (also under feature/fast-dma).
- Evidence: data sheet silent (the driver's own policy: a game on the real
  card, as without the driver); reading. Built, not run on 0.9.4-a6.
- Evidence state (24 Oct 2026): built, not run; no emulator claim and no ledger entry; prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.
- The step aside in the pin and in 0.9.5-a4, run (31 Dec 2026; item 5 of the owner's decision of 30 Dec 2026 on the 21:18Z report; plan bc895b99, emulator, dynarec off, the PC's own settings: "always on" off, fast DMA on): Raptor and Heretic on the pin at 32 frames, Doom and Blake Stone: Planet Strike on 0.9.5-a4 as its author builds it (128), two runs each and one without a driver, started and left by their own menus. 8 of 8 with a driver and 4 of 4 without gave the prompt back, and a key typed there was taken. The driver's own count of output periods: 31 before the game and 31 after it on the pin (over 713 to 838 timer ticks), 8 and 8 on a4: no output while the game ran. With a disc that has music mounted after the game the count moved (31 to 235 or 236; 8 to 50 or 52), so it stepped back in; a4 says so itself (`uCDD is inactive (no CD-Audio image mounted)`, `uCDD is active`, and inactive again after the unmount). Raptor's prompt was dead in 6 runs of 6 with the pin held on (plans 2ff92ddd and 6eecf2ad, CAND-211) and alive in 2 of 2 here. On the pin the second stepping aside, after the unmount, is not shown: its status has no word for it and one reading of a count says nothing.

### FASTDMA: the chipset's own fast DMA timing on the output channel (reconstructed 24 Oct 2026; built, not run)
- Cost addressed: in the default ISA DMA timing each byte holds the bus
  for about a microsecond; on a PIIX3 with an ES1868 the output stream cost
  9 percent of memory copy speed at the half rate and 18 at the full rate.
- Change: UCDDSET's "Enable platform fast DMA" sets the chipset's
  documented fast timing on the output channel while the output runs and
  puts the old value back when it stops. The install's PCI scan finds the
  ISA bridge in a table (Intel PIIX family, 82378 SIO and EISA, ALi, OPTi,
  VIA and AMD-756, SiS); 386 and 486 chipsets are left alone. UCDD.CFG
  version 5 offset 44. Details: docs/fast-dma.md and docs/platform-dma.md
  on feature/fast-dma.
- Commit: 0017996 on feature/fast-dma.
- Evidence: data sheet (each chipset's, cited in docs/platform-dma.md:
  Intel 82371FB/SB/AB MBDMA, 82378 and EISA 40Bh/4D6h, ALi, OPTi, VIA 45h,
  SiS 70h/71h); reading. Built, not run on 0.9.4-a6. STATE question 2
  (ALi and OPTi bits 3:2) is the owner's to overrule.
- Evidence state (24 Oct 2026): built, not run; no emulator claim and no ledger entry; prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

### ESSOUT: native ESS AudioDrive output (reconstructed 24 Oct 2026; built, not run)
- Limit addressed: an ESS AudioDrive could only be the physical card as a
  Sound Blaster Pro (8-bit stereo at 22 kHz).
- Change: UCDDSET's "ESS AudioDrive" model plays 44.1 kHz 16-bit stereo
  through the chip's extended mode, on the 8-bit DMA channel in demand
  mode, with the WSS codec's ring. The ES1868 and ES1878 (identified by
  mixer register 40h) get their clock trimmed to 44,100 Hz (BAh bit 6);
  any other ESS runs at its data sheet rate, 44194 Hz, and the mixer is
  told so. The stop resets the chip to Sound Blaster mode and puts its
  mixer registers back. Details: docs/ess.md on feature/ess.
- Commits: 443cb9d on feature/ess; 0a655b7 on feature/ess (wss_stop read
  sb_irq after LDS had changed DS, so it restored the old handler on the
  wrong vector and left the card's vector in the driver; on the fork's
  line this fix is d60f0bd, found when a UCDDSET Test froze the PC).
- Evidence: data sheet (ES1868 and ES1878 sheets: extended mode registers
  A1h-B9h, the rate divider, BAh bit 6, identification by mixer 40h; for
  0a655b7 silent, INT 21h AX=25xxh takes the vector in AL and the handler
  in DS:DX); reading. Built, not run on 0.9.4-a6 (443cb9d built at 128 and
  32 frames and without resident audio; 0a655b7 at 128 frames).
- Evidence state (24 Oct 2026): built, not run; no emulator claim and no ledger entry; no plan covers the ESS path yet (list a and the sound check are Sound Blaster only); a plan for it is needed before this reaches fixes.

## Performance

### IRQCOST: the fixed cost of each card interrupt (23 Oct 2026)

- Symptom: at 32 frames (the period for all testing since 22 Oct) the
  card interrupts 1378 times a second, four times as often as at 128.
  On the PC (hardware, PLKIT) Hexen's timedemo took 415 realtics on
  period-late at 32 frames against 369 on D7 at 128: 12.5% slower.
- Citation: data sheet: silent. The cost is the driver's own plumbing, not
  the card's behaviour; nothing a game sees may change.
- Family: none (every engine pays it).
- Where it goes (period-late e1470b8, read in the code): every port the
  handler touches is trapped, because the physical card shares 220h with
  the virtual one, so each access is a call into JemmEx's API (function
  1Ah, served by host_gate): 13 per period on the SB16 (mask 2, mixer
  82h 2, acknowledge 1, the DMA count read twice by output_clock 6, end
  of interrupt 1, unmask 1). A game's read of the virtual DMA count takes
  output_clock's 6 too. With a protected-mode client running, the host
  bridges to the real-mode handler by a VCPI round trip (two CR3 loads).
  While CD audio plays, the handler asks for a refill bridge whenever the
  queue is not full enough to skip, and the refill often cancels on
  arrival because the queue is above CD_QUEUE_BYTES-64 KB.
- Measured [86Box, profile build, Hexen timedemo]: the handler without
  mixing 4355 cycles a period at 32 frames, 4360 at 128; mixing 1412 and
  3463; the host's entry from protected mode, handler included, 9514 and
  10126. On the PC 18 Oct (TKIT): ~19000 cycles per interrupt.
- Changes on irq-batch, one at a time: (1) the port accesses batched into
  a few host_gate calls, the same ports in the same order (the DMA count
  read twice as one call; mask, mixer 82h and the 16-bit acknowledge as
  one when the MPU-401 is not signalling); (2) no refill request when the
  queue is above the refill's own cancel line. Later, if needed: the
  virtual interrupt's take inside the audio bridge, then the card's
  interrupt without leaving protected mode.
- Proof: the profile build's per-period cycles before and after in 86Box,
  and on the PC (PROFKIT, with UNITCOST for one access's cost); the
  standard regression and the sound check unchanged.
- Result, changes 1 and 2 (aa6c098, 83c552a) [hardware: the PC, PROFKIT
  against PK2, Hexen's timedemo with the profile builds]: the handler 11750
  cycles a period -> 8848 (its fixed part ~7400 -> ~4700); the host's
  protected-mode entry with the handler 20723 -> 17695; refill bridges
  4062 -> 614; the timedemo 429 -> 406 realtics. One call into JemmEx's
  API costs ~350 cycles over the port access itself (UNITCOST: 446
  against 95); a port uCDD traps, 1746. [86Box] the regression the same
  as period-late; the sound check as D9. Left: the host's own round trip
  (~9000 cycles when the card interrupts a protected-mode client), the
  second bridge for each virtual interrupt.


Measured in 86Box (13 Oct 2026): a Pentium MMX 233 with the
ES1688 for the ES1868, an Am386DX-40 with 8 MB and a 486DX2-66 with 16 MB,
each with MS-DOS 7.1 and JEMMEX 5.86. Ratios between builds on one machine
are reliable; the 386 and 486 absolute figures are approximate, since the
emulator runs those CPUs slower per clock than the real chips. The
`--profile-host` and `--profile-driver` builds (BUILDING.md) gave the cycle
counts; the CPU shares come from a counting loop over five seconds.

**What the driver costs Doom on the Pentium**, 256 frames, against sound
on the bare card: 5.9 percent of realtics, of which the mixer interrupt's
work 1.7, the port traps' crossings into real mode 1.8, the host's fault
handling for the trapped ports 0.7, CLI and STI faults 0.5 (700 cycles of
handler against a 14 microsecond fault, so the CPU's cost, not ours), the
rest interrupt entries. A trapped port access from a protected-mode game
costs a fault plus a switch to real mode and back, about 26 microseconds
inside Doom; CLI and STI fault because port trapping needs IOPL below 3,
which is the price of the design.

**What CD audio costs**: 7.4 percent of the Pentium from the hard disk at
256 frames, of which 2.3 points are the BIOS reading the image by
programmed I/O (a bus-master IDE driver such as UIDE takes that off the
CPU; the Promise card's BIOS has no DOS driver of its own). On the ES1868's
exact-rate path the mixing is 1.8 percent; the ES1688 without the clock
trim runs the interpolating path at 4.8 percent, which is what any ESS
other than the ES1868 and ES1878 pays. On the 386 CD audio from the hard
disk took 33 percent on the exact-rate path and 66 on the interpolating
one; on the 486 17 and 30.

Changes made from these figures, each checked bit-identical by the
verify-mix build or byte-identical in the DSP test output:

- The host answers four of the seven trapped ports per virtual interrupt
  in protected mode (mixer index write, mixer data read, the two DSP
  status reads that acknowledge interrupts, the DMA flip-flop reset): the
  accesses crossing into the driver fell from 7.4 to 3.4 per interrupt,
  Doom 0.4 percent faster.
- The common mixer chains run as single loops: the 8-bit stereo and mono
  sources with and without the disc into a word or a halved store, and
  silence with the disc into a halved store. The CD-only exact-rate case
  fell from 13.3k to 8.8k cycles per interrupt on the Pentium, from 33 to
  26 percent of the 386 and 17 to 12.5 of the 486 from the hard disk; a
  mono stream alone from 19 to 16 percent of the 386, with the disc from
  38 to 26 (RAM disk). Doom's mixing fell 8 percent: its chain was
  shorter than estimated, and the gain is the jumps between the pieces.
- The timer refill reads 16 KB per pass instead of up to 128 KB, since
  the foreground program waits for the whole pass. On the 386 with an ISA
  disk the longest wait fell from 170 to 200 ms to 30 to 37 ms (17 ms on
  the exact-rate path), about eleven passes a second instead of three, no
  dropouts; the Pentium is unchanged.

**On the real PC** (ECS P5HX-A, Pentium MMX 233, ES1868 at half rate,
Promise Ultra133, measured 13 Oct 2026 with the HWLOG scripts) the picture
is different from the emulator's, and 86Box does not model the cause. The
driver costs 11 to 13 percent on memory copies, fills and video fills and
11 to 19 percent in Doom and Quake with or without sound, but only 1.5
percent on a register loop. The output stream is the cost: the ESS card
streams by demand-mode ISA DMA all the time, and on this chipset each DMA
byte takes about a microsecond of the bus. With no driver loaded and the
card streaming silence, the same memory tests lose 8 to 10 percent at
22.05 kHz 16-bit stereo (88 KB/s) and 18 to 21 percent at 44.1 kHz (176
KB/s); a test build that installs the driver and then stops the output
costs 0 to 3 percent in the same tests, Doom without sound 2.7 percent
instead of 18.7. The audio interrupts themselves take 1.6 percent of the
CPU. The gains worth having on this machine are therefore in the stream,
not the code: stopping the output while nothing plays (no game DMA, no
disc audio) would give a soundless game the no-output figures, at the
price of a start delay for the next sound; the half-rate "fast" model
already halves the bus time against 44.1 kHz. Neither is done: games
are meant to play sound and disc audio, so the soundless case is not
worth a design change in the output path. A real ESS output start takes
0.66 ms with the first interrupt 1.25 ms after the call, should it ever
be revisited.

The ES1868 clock trim had never been applied on real hardware before the
ESS identification fix (13 Oct 2026): `ess_identify` rewrote the mixer
index before each of its four reads, which restarts the chip's answer
(the real chip gives 18h 18h 18h 18h that way and 18h 68h with the index
written once), and then kept the first byte in AH across a port read that
loads AX. Every ESS ran the interpolating path. With the fix the real
PC's CD-alone mixing fell from 43.5k to 12.2k cycles per interrupt and
the cost of disc audio over idle from 5.2 to 3.1 percent from the hard
disk and 4.0 to 1.9 from a RAM disk; the hard-disk cases keep about 1.2
points for the BIOS reads. A real ESS output start takes 0.66 ms, with
the first audio interrupt 1.25 ms after the call.

**Type F DMA** (13 Oct 2026, real PC): the PIIX family can run an ISA
DMA channel at 3 clocks per transfer instead of 8, through a 4-byte
buffer. With the ESS streaming and no driver loaded the memory copy loss
fell from 9.0 to 0.7 percent at the half rate and from 18.0 to 1.5 at
the full rate, the register loop unchanged; under μCDD Doom went from
1788 to 1613 realtics and full Quake with CD music from 19.8 to 22.0 fps,
which leaves the driver's whole cost in Doom at about 6 percent. The
ES1868 takes the faster cycle cleanly (its data sheet asks for a 100 ns
write strobe and releases its request within 30 ns). The option is a
UCDDSET switch, off by default; no other chipset family is known to the
driver, and a card that cannot keep up gives garbled audio, not damage,
since playback reads memory.

Not worth changing: the CLI and STI path; a virtual ESS model (the
capture and mix are the same whatever the game believes it talks to); the
mixer for MMX (a few percent of the mixer's share, in a full segment).
- Evidence state (24 Oct 2026): the emulator claim predates the ledger; re-prove under plan 45bc14ec (list a) and plan cdee6f75 (the sound check, once it has recompiler-off references: DYNAREC) before this reaches fixes.

## Fixed after the reviews

Found by the review of UCDD.EXE and the specification pass, fixed in
`fixes`, checked in 86Box against the build before the review
(02dedf6) unless the note says otherwise. Ctrl+Break with BREAK=ON needs
MS-DOS (FreeDOS does not run the break check in those calls) and was checked
in 86Box.

Driver and CD:

- A disc hotkey (MDM list, or eject and insert of a single image) bound the
  new disc for CD audio from the timer tick and from the request entry, and
  read the image through DOS with the game's PSP and without the DOS state
  swap. A game's file on the same handle number lost its position. The bind
  runs inside `dos_enter` now, and the timer does not switch discs while the
  BIOS disk code runs. 86Box: twelve handles open on one file, the position
  no longer jumps to 0.
- With `BREAK=ON`, Ctrl+C or Ctrl+Break during a CD read reached the default
  INT 23h handler with the resident's PSP current, which ended the resident.
  `dos_enter` points INT 23h at an `iret` and `dos_leave` puts it back, as
  for INT 24h.
- `UCDD -unmount NAME.CUE` never matched, because the mount stores the BIN
  file's name. The unmount resolves a CUE sheet the same way.
- `UCDD -install` failed with "UCDDSET.EXE cannot be started" on a DOS that
  cannot link UMBs. The UMBs are unlinked only when they are linked, and a
  refusal is not an error.
- A read request whose transfer address ends above 1 MiB returns general
  failure (0Ch), not sector not found.
- MSCDEX: a volume space larger than the image is clamped; interleave size
  and skip are ignored; Read Long takes Red Book addresses; Stop and Seek on
  a unit without audio return done; Eject works with the driver's own audio
  bound; audio channel control accepts every mapping, with inputs 2 and 3
  as silence; the volume size is the disc up to the lead-out; the track
  control byte carries ADR 1; the raw sector size is 2352; a bad request
  length is error 5; a volume descriptor's version is checked only for the
  primary one; the media-changed answer stays "changed" after the mounting
  helper's own query until the redirector reads the disc. The CD filter
  owner is taken from DOS (AH=62h), not from an SDA offset.
- An installation that failed with the trap code kept in memory did not
  free its environment block. The internal host loader did not accept the
  one-zero-byte empty environment.
- The SDA swap moves dwords.

Sound card emulation:

- With the physical card on IRQ 7, the in-service check that `setup-audit`
  added to the physical interrupt handler left the controller's answer in
  AX, and the stack switch that follows loads SS from AX. Every audio
  interrupt then ran on a stack in segment 800Ah or 800Bh, inside
  conventional memory at 512 KB, and wrote over whatever was there. Found by
  a second reading of the handler after the IRQ 7 work; the games it ran
  at 7/7 happened to survive it. The handler loads CS again before the
  switch. The hardware tests before it ran with the card on IRQ 5, so no real-PC
  run has had this fault.
- The single-cycle block patch, reached from the port trap when a game
  starts a block, ran the mixer's string stores with the game's direction
  flag: the JemmEx trap entry clears only IF and TF in the game's flags
  image. A game with the direction flag set at that DSP write would have had
  the patch written backwards through the output ring and past its start.
  Found by the data-flow pass after the IRQ 7 stack fault; `sb_patch` clears
  the flag under its own flag save now.
- A refused DSP command or argument left the argument counter set, so the
  bytes the game wrote next were taken as arguments. 86Box: E1h after a
  refused short block replies 04.05, no reply before.
- A refused rate was already stored, and a rate of 0 later divided in the
  silence command and the single-cycle block start.
- DAh/D9h while paused with D0h/D5h was dropped; it is held and applied at
  the resume, as the DSP does. 86Box: D0h, DAh, D4h on an auto-initialize
  stream ends the block after the resume, looped before.
- 41h/42h set the rate of the legacy commands too; A0h and A8h are accepted;
  20h answers 80h, F8h answers 0, F3h raises the 16-bit interrupt; the status
  ports read 7Fh/FFh in the undefined bits; the SB16 stop resets the DSP.
- The virtual mixer's FM register 26h starts at FFh, as its 5-bit twins
  34h/35h do.
- 8237: the command, master clear, all-mask and status registers of both
  controllers are trapped. 86Box: a write to the slave all-mask register
  during playback first stopped the stream, because the per-channel write
  went to port 0Fh; fixed, and the master and slave all-mask stop and resume
  the stream as the controller would. The status read hides the ring's
  channel and shows the owned channel's terminal count; the write-only
  registers read as FFh.
- The interpolation of the last CD frame of a half read one frame past the
  data loaded when the output rate is above 44100 Hz (SB 2.0, ESS).
- The spurious IRQ 7 check in the physical interrupt handler put the PIC
  read register back to IRR whatever the game had selected. The handler
  writes the saved mask back instead of reading it again.
- ESS: register BAh is written only on an ES1868 or ES1878 (mixer 40h
  identification, with the index written once and the first byte kept
  clear of the port read, see "Performance"); the analog control write
  changes bits 1 and 0 only; the mixer registers the start writes (14h,
  22h, 26h) are put back at the stop.
- WSS: the board register's IRQ codes follow the documented table (none, 7,
  9, 10, 11, 5); the codec start no longer fails when the calibration bit is
  never seen set.

Virtual PIC:

- An EOI from a real-mode handler whose interrupt the DPMI host had already
  ended at the controller was taken for the game's own and cleared the
  virtual in-service state. The host marks that EOI as spent (CDF5). An EOI
  with nothing virtual in service goes through without a read of the
  in-service register, which spares three port traps on every interrupt of
  every device.
- After an ICW1 the ICW2 to ICW4 bytes are counted off instead of being
  written to the mask. The rotate forms of the EOI commands, set priority,
  special mask mode and poll are accepted in the driver and in the host.
- Doom with the physical and the virtual card both on IRQ 7 turned its
  effects into a constant wash in most runs. The virtual PIC set its
  in-service bit when the interrupt was taken, before the game's handler
  ran, and credited any non-specific EOI arriving in between to the virtual
  card when the physical in-service register was empty. Under the DPMI host
  that register is always empty during a client's handler, since the host
  ends every IRQ it queues at the controller first. DMX's timer handler
  chains to the real-mode vector (or calls INT 08h through 0300h, whose
  BIOS EOI was not marked) and then sends its own EOI, which ended the
  virtual service while the virtual interrupt was still held. DMX's IRQ 7
  handler then read the in-service register, saw no bit 7, took the
  interrupt for a spurious one and never acknowledged it; no further
  interrupt was raised, DMX never retired its channels and sounds piled up.
  On IRQ 5 DMX has no such filter. Now a delivered mark, set by the
  real-mode jump or by the host's delivery (CDF6), gates the attribution; a
  0300h call to a hardware vector the host holds in service is treated as a
  chain; a signalled interrupt that is neither requested nor in service for
  two periods is raised again; and the host answers the plain EOIs with
  nothing virtual to end itself. 86Box: the recording build shows one EOI per
  run landing on the held interrupt and the last delivery unacknowledged in
  the washed runs, and that EOI forwarded on the fixed build.

DPMI host:

- Found by the data-flow pass: the delivered mark of the IRQ 7 fix sat on
  a join label that the ordinary IRQ reflection also reaches, so a timer or
  keyboard interrupt reflected to real mode while the virtual interrupt was
  held marked it delivered, and the next EOI could end it before the client
  had it. The mark is on the virtual path alone now. Also found: the
  default-vector stub that brings a client's INT 21h or INT 31h to the host
  kept the client's direction flag, and the services copy with string
  instructions; the flag is cleared at the stub's entry. Also found: the
  stray-EOI mark of the specification pass stood on the label that both
  hardware vectors and register-only BIOS and DOS reflections (INT 10h, 11h,
  12h, 16h, 1Ah and a few INT 21h functions) reach, so a real-mode handler
  that ran during such a reflected call, a key arriving while a client
  polled INT 16h without its own keyboard handler for one, lost its EOI and
  left its IRQ in service at the controller. The mark is on the hardware
  path alone now. The client init after the mode switch clears the
  direction flag before its fills instead of trusting the VCPI server's.
- A real-mode callback of a suspended parent (a mouse event handler armed
  before the parent started a child program) ended the child. The stub
  returns to its caller with the registers unchanged when the slot is not
  the running client's. The decision between an interrupt frame and a far
  call is made from the IVT and the shape of the flags word, so it is a
  heuristic; the parent's slots are kept off limits to the child.
- INT 20h and INT 21h AH=00h or AH=31h from a client ended the DOS process
  under the host and leaked its memory. They end the client as AH=4Ch does.
- A client that DOS ends from real mode (an INT 24h handler answering abort,
  an INT 23h handler asking for the end, a 4Ch from real-mode code) left the
  host busy and the stubs in the IVT until reboot. The host saves the
  client's PSP terminate address and points it at a hook that switches to
  protected mode on the host's stack, runs the normal release, restores the
  parent gateway when nested, and jumps on to the saved address on DOS's
  stack. The normal exit restores the address.
- An INT 23h handler's carry did not reach DOS. The real-mode return is a
  RETF with the carry set when the handler asked for the end.
- 0800h maps a physical range below 1 MiB to itself instead of refusing it;
  0801h accepts such an address.
- The hardware PIC masks a child left behind are put back to the parent's
  when the child exits.
- The slave PIC read register is put back after the spurious IRQ 15 check;
  the real-mode bridge stubs drop a spurious IRQ 15, and a spurious IRQ 7
  unless the virtual Sound Blaster is on IRQ 7.
- INT 2Fh AX=1686h answers AX=0 in protected mode; a 0302h procedure is
  entered with interrupts off; software INT 0 to 7 reach a protected-mode
  handler with virtual interrupts off; exceptions 1, 3, 4 and 5 without a
  handler are reflected as real-mode interrupts instead of ending the
  client; a reflected interrupt with a data segment that no real-mode
  segment reaches gets the sink segment instead of failing; the return from
  a real-mode callback honours the ES:(E)DI the client returns with; the
  master in-service probes put the read register back; the spurious cascade
  EOI is specific.
- Real-mode INT 1Ch, 23h and 24h reach a protected-mode handler the client
  installed (DPMI 0.9, section 2.4.2; the same in 1.0). Three stubs in the
  IVT enter the bridge; the handler runs on the locked stack with the
  client's interrupt flag unchanged, and an INT 24h handler's AL goes back
  to DOS. Without a handler, during a CD refill, or at the bridge or stack
  depth limit, the stub chains to the vector it replaced. A suspended
  parent's handler does not run while a child runs.
- 386 time: the pending test comes before the controller reads in
  dpmi_pic_next; the interrupt-flag site table is hashed; the general
  protection fault decoder fetches four code bytes with one page walk; the
  real-mode transfer copies doublewords.

UCDDSET and documentation:

- The Disk row text stops before the IRQ field.
- README: `-units` applies to the data-only driver; the audio driver takes
  one drive.

### REFEXCL: repositories evaluated and excluded as references (28 Oct 2026)

- NationDMA/NationDMA and Shocka-Zulu/Soundblaster-Emu-Fw ("DMA-Nations
  Free Firmware"): firmware for PCIe FPGA DMA cards, with no relation to
  the Sound Blaster DSP (the owner, 28 Oct 2026). Excluded; recorded here so
  they are not evaluated twice. The reference library's README says the
  same.
- Kept as firmware references, not in the library (the same ruling):
  S95Sedan/CT1741_DSP, schlae/sb-firmware and schlae/snark-barker's
  firmware/sb.hex, local read-only clones pinned by commit in the bench's
  downloads.lock, cited by command and behaviour only; the Snark Barker's
  Sb202Spec.md is in the library as key SB202SPEC (CC BY-SA 4.0).

### VESS-STEREO: the virtual ESS takes compatibility-mode 8-bit stereo's first byte as left, where the ESS starts every transfer right (28 Oct 2026, open; the virtual ESS is parked)

- Expected: "For 8-bit data, the ES1868 expects the first byte transferred
  to be for the right channel, and subsequent bytes to alternate left,
  right etc." (ES1868:2457-2459; the same in all five ESS sheets,
  vess-spec 7.2, E68:2456); the first byte of every stereo transfer right
  (the owner, 28 Oct 2026: ES1868 decides for an ESS).
- Observed, by reading only: uCDD takes the first byte as left
  (mix.asm .stereo8_normal), vess-spec 17 item 1. No Project A run: the
  virtual ESS is parked (rule 6 keeps the ESS and the SB families apart).
- Hardware: the PC's ES1868 confirms in AKIT (the PROST case on the ESS
  in compatibility mode). Evidence: data sheet; the virtual card's
  behaviour by reading. Hardware: UNCONFIRMED.

### LIBAUDIT: every silent and held row searched against the whole library (28 Oct 2026)

the owner, 28 Oct 2026, from rules-bot: for every matrix row whose `decides` says silent (planted faults aside) and every held row, the whole reference library's text (refs worktree, every .txt and .md, INDEX.md aside) searched for the row's subject terms, case-insensitive; the hits per row group below, and what the library answers. 76 rows in 20 subjects. Rows the library answers were rewritten with the citation, in rule 7 form. From r3.7, silent needs a searched: term list and hit count, checked by plan.py (not yet installed). The search: the bench's runs/libaudit.py, its terms listed here.

- **BOOTCHK** (3 rows: BOOT-C0 BOOT-C1 BOOT-C2). terms: boot check; hits 0 in 0 files. procedural (the bench's boot check); no document decides; silent stands.
- **CUE-INDEX02** (2 rows: T0-CUE-I02 T0-CUE-I02-A1). terms: INDEX 02; INDEX 2 ; subindex; index point; hits 57 in 15 files; most: M1543C_Desktop_Southbridge.txt (12), adip301.txt (10), M1533_PCI_to_ISA_Bus_Bridge_v1.56_199811.txt (8), 82C556M_82C557M_82C558M_Viper-M_Preliminary_Data_Book_199504.txt (7), 290562_82371AB_PCI-TO-ISA_IDE_XCELERATOR_PIIX4_199704.txt (5), SiS-5597-5598_199704.txt (3). the hits are chipset index registers and the AWE32's; no CUE sheet syntax in the library; silent stands (the owner's answer to question 6).
- **CUE-BOM** (2 rows: T0-CUE-BOM T0-CUE-BOM-A1). terms: byte order mark; EF BB BF; UTF-8; hits 0 in 0 files. no hits; silent stands.
- **CUE-PREGAP** (1 rows: T0-CUE-GAPA). terms: PREGAP; pre-gap; pause before; hits 1 in 1 files; most: hosts-and-cdrom.md (1). one hit, notes/hosts-and-cdrom.md:405 (the Q channel's index 0 in a disc's pregap), not CUE sheet syntax; silent stands.
- **RES-TOLERANCE** (5 rows: T0-RES-44100 T0-RES-43478 T0-RES-44444 T0-RES-44192 T0-RES-22050). terms: resampl; sample rate conversion; interpolat; hits 37 in 10 files; most: SiS-5597-5598_199704.txt (14), SiS-630_199910.txt (9), emu8kpgm.txt (4), DS1869_other_revision.txt (2), DS1869.txt (2), DS1878A.txt (2). the hits are chipset and ESS resampling registers, none a tolerance for uCDD's resampler; silent stands (A1's 0.5 %).
- **DEEMPHASIS** (5 rows: T0-DEEM-1K T0-DEEM-3K5 T0-DEEM-10K T0-DEEM-16K T1-PLAY5). terms: emphasis; 50/15; 50 us; 15 us; hits 19 in 14 files; most: MSCDEX21.txt (4), adip301.txt (2), M1487_M1489_486_PCI_Chip_Set_199707.txt (2), DS1869_other_revision.txt (1), DS1869.txt (1), DS1878A.txt (1). no 'emphasis' in MSCDEX21 or the ISO 9660 text; the hits are unrelated; the 50/15 us curve is the analytic one; silent stands.
- **T2X-13** (1 rows: T2X-13). terms: physical axis; hits 0 in 0 files. no hits (the physical axis); silent stands, held.
- **S16ODD2** (5 rows: T2X-S16ODD2 T2C0-S16ODD2 T2X-S16ODD2-M T2C0-S16ODD2-M T2X-S16ODD2-A1). terms: odd number; odd count; odd length; multiple of 4; multiple of four; hits 41 in 21 files; most: CS4031_Chipset_F84031_F84035_199305.txt (5), 82C556M_82C557M_82C558M_Viper-M_Preliminary_Data_Book_199504.txt (5), 1996_Intel_Peripheral_Components.txt (4), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (3), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (3), 1994_Intel_Peripheral_Components.txt (2). for the ESS the library answers: all six ESS sheets require 16-bit stereo DMA transfers in multiples of 4 (ES1868:2462-2466; ES1888 Design Guide:816; ES1887:1842; DS1878A:2464; DS1869:3115 and its other revision:3083), so an odd count is outside the ESS's sheet; for the SB16 (the rows' subject, B0h) the guide stays silent; silent stands for the SB16, the ESS finding recorded in STATE's AKIT entry.
- **PROST2** (2 rows: T2X-PROST2 T2C0-PROST2). terms: stereo switch; first byte transferred; alternate left; directed to the left; hits 14 in 9 files; most: ES1888_Design_Guide_1995-10_rev_C.txt (3), DS1878A.txt (2), Sound_Blaster_Series_Hardware_Programming_Guide.txt (2), Developer_Kit_SB_Series_Hardware_Programming_Reference.txt (2), DS1869_other_revision.txt (1), ESS_ES1868_Data_Sheet_1996.txt (1). answered the same day by the owner's ruling: SBG:2393-2395, 2476-2478, 1845-1854 and ES1868:2457-2459 (rows and CAND-15 rewritten, vsb-spec 7.4); what no document gives stays: the CT1345 toggle after a reset (EMU_DISPUTE kept for that).
- **IRQ-WINDOW** (6 rows: T2X-DMAMCR T2C0-DMAMCR T2X-DMAMASK T2C0-DMAMASK T2X-DMAMCR-A1 T2X-DMAMASK-A1). terms: FIFO; interrupt latency; request latency; hits 3539 in 46 files; most: 1996_Intel_Peripheral_Components.txt (950), 1994_Intel_Peripheral_Components.txt (545), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (481), M1543C_Desktop_Southbridge.txt (247), DS1869.txt (117), DS1869_other_revision.txt (115). SBG names the SB16's FIFO (3844-3852: the mode bit, re-initialised at each new digitized I/O command) but not its depth; the 16 samples are the CT2291's measurement (fork docs ct2291.md); the 2.00 ms window stays mine; silent stands.
- **GAPCHECK** (13 rows: T2X-TIMERSTOP T2C0-TIMERSTOP T2X-CLIGAP T2C0-CLIGAP T2X-PICHOLD T2X-PICHOLD12 T2C0-PICHOLD T2C0-PICHOLD12 T2X-P-TIMERSTOP T2C0-P-TIMERSTOP T2X-W-TIMERSTOP T2C0-W-TIMERSTOP T2X-TIMERSTOP-A1). terms: dropout; audible gap; glitch; hits 84 in 23 files; most: 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (25), 82C556M_82C557M_82C558M_Viper-M_Preliminary_Data_Book_199504.txt (12), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (10), 1996_Intel_Peripheral_Components.txt (6), 82C700_Firestar_Single-Chip_Notebook_Solution_199702.txt (6), 1994_Intel_Peripheral_Components.txt (4). the bench's threshold ([gaps], the owner 26 Oct 2026); the hits are unrelated; silent stands.
- **LATENCY16MS** (2 rows: T2X-CLIGAP T2C0-CLIGAP). terms: 16 ms; latency; hits 879 in 40 files; most: 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (121), 1996_Intel_Peripheral_Components.txt (101), 1994_Intel_Peripheral_Components.txt (98), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (45), 290562_82371AB_PCI-TO-ISA_IDE_XCELERATOR_PIIX4_199704.txt (40), SiS-5597-5598_199704.txt (38). the mantra's rule 5 ceiling; the hits are bus and cache latencies; silent stands.
- **KBC-D3** (2 rows: T2X-PICHOLD12 T2C0-PICHOLD12). terms: D3h; auxiliary device; mouse port; write auxiliary; hits 169 in 32 files; most: Developer_Kit_SB_Series_Programmers_Guide.txt (32), Developer_Kit_SB_Series_Library_Reference.txt (17), DS1869_other_revision.txt (11), DS1869.txt (11), ES1887_Data_Sheet_part_1_of_2.txt (10), SiS-630_199910.txt (8). answered: VIA's integrated keyboard controller documents D3h, 'Write Mouse Output Buffer & set status bit-5 (... so it appears to have come from the mouse)' (586B:1763-1765; 596B:1848-1850); T2X-PICHOLD12 and T2C0-PICHOLD12 rewritten with the citation (rule 7).
- **NAMED-COMPARISON** (2 rows: T2X-S16AI-M-HALT T2X-S16AI-M-SPIN). terms: HLT; hits 100 in 13 files; most: 1996_Intel_Peripheral_Components.txt (34), 1994_Intel_Peripheral_Components.txt (25), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (14), i386.txt (13), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (5), SiS-5595_PCI_System_IO_199811.txt (2). a named comparison, not evidence; procedural; silent stands.
- **BUILD-COMPARISON** (3 rows: SADUMP verify-mix verify-mix-legacy). terms: verify; hits 543 in 41 files; most: 1996_Intel_Peripheral_Components.txt (175), 1994_Intel_Peripheral_Components.txt (152), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (50), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (26), Intel_80C52_Data_Sheet.txt (13), 290562_82371AB_PCI-TO-ISA_IDE_XCELERATOR_PIIX4_199704.txt (13). comparisons between builds with no expected value; procedural; silent stands.
- **ENVELOPE** (1 rows: TONE4). terms: envelope; hits 209 in 9 files; most: adip301.txt (85), emu8kpgm.txt (50), SiS-630_199910.txt (36), Yamaha YM3812 Application Manual_text.txt (24), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (5), YMF262_199411.txt (3). a measurement with no expected value (the fast mode's pair averaging is the driver's design); silent stands.
- **GAME-RECORDING** (15 rows: MKTRIL THEMHOSP DESCENT HEXENBEY DUKE3D XCOMUF GK1 JILLJUNG SWDFORC SSTRDUST KYRA1 F4-highspeed DUNGKE01 F1-probe F15-fade). terms: game; hits 496 in 39 files; most: VT8231_PC99_South_Bridge_199910.txt (54), VT82C686A_Super_South_Bridge_V1.1_199904.txt (40), VT82C686B.txt (33), CS4232_datasheet.txt (32), DS1869_other_revision.txt (32), DS1869.txt (32). each game's recording without uCDD decides (CONTEXT.md: checking a game); procedural; silent stands.
- **SC8PAGE2** (2 rows: T2X-SC8PAGE2 T2C0-SC8PAGE2). terms: page register; wrap; roll over; rolls over; 64K boundary; 64 KB boundary; page boundary; hits 934 in 69 files; most: 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (161), 1993_Intel_82378_PCI-ISA_System_IO.txt (105), 1996_Intel_Peripheral_Components.txt (88), 1994_Intel_Peripheral_Components.txt (73), 82374EB.txt (49), 290571-001_82378ZB_82379ZB_System_IO_and_System_IO_APIC_199603.txt (45). held for the emulator (86DMAPAGE), not for a document: 8237:405-410 already decides; the chipset hits restate the 8237's page registers; no change.
- **PICSMM2** (4 rows: T2X-PICSMM2 T2C0-PICSMM2 T2X-PICSMM2-M T2C0-PICSMM2-M). terms: special mask mode; SMM; hits 1569 in 38 files; most: 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (422), 1996_Intel_Peripheral_Components.txt (208), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (196), M1487_M1489_486_PCI_Chip_Set_199707.txt (101), 1994_Intel_Peripheral_Components.txt (84), 82C700_Firestar_Single-Chip_Notebook_Solution_199702.txt (70). held for the emulator (86SMM), not for a document: 8259:669-681 already decides; no change.
- **TCROUND** (1 rows: T2X-TCROUND). terms: time constant; TC table; sample rate table; 1 MHz; 1MHz; hits 217 in 29 files; most: Sound_Blaster_Series_Hardware_Programming_Guide.txt (39), 1994_Intel_Peripheral_Components.txt (25), Developer_Kit_SB_Series_Hardware_Programming_Reference.txt (24), 241732-003_Pentium_and_Pentium_Pro_Processors_and_Related_Products_1996.txt (19), 1996_Intel_Peripheral_Components.txt (15), 241731-002_Intel486_Microprocessors_and_Related_Products_1995.txt (14). SBG's formula (1249-1257, 3553-3568) and the 4.13 firmware table; SB202SPEC's 1 MHz timer concerns the DSP 2.0x, not the SB16; held for the CT2291's measured table (question 30); no change.

Accepted (the owner, 28 Oct 2026): the standing reasons above, as written. Carried into the matrix by r3.7 (T9 item 3, method cc3c581): each silent row's `searched` line from libsearch.py --searched with these terms (the planted rows: "planted fault"); libsearch also searches the fork's own specifications, and its new hits there were read and change no row (HOSTCD M-4 for PREGAP, the volume size; SPECFIRST, uCDD's own resampler design, for the resampler's tolerance; ES1888:1553, the ESS's side, for PROST2).

### OLDIDS: the fork's text cites commits by their ids from before the history rewrite of 10 Nov 2026 (found 10 Nov 2026; open until every pushed branch reads 0)
- The rule (the owner's decision of 10 Nov 2026 on the old history on GitHub, item 5): no text on a pushed ref cites a commit id that the pushed history does not hold. The old history is served by id until GitHub Support collects it, so such an id is a way in.
- Found, by the rewrite's map over every pushed ref: 22 citations of 10 old ids on seven branches (a source comment in src/audio/trap.asm on count-position, merge-a6 and notes; documents on event-timer, play-harness, reference-library and spec-first) and 194 in the trees of 30 tags (29 archive tags and the tag references), which are listed and not moved. Corrected (rule 7 form, 10 Nov 2026): old text "the trees of 38 archive tags"; new text as above, counted by tag (38 was a count of lines).
- Each becomes its new id by the map; where the rewrite kept no commit for one, the sentence names the branch and the date instead. The source comment's text only: count-position's binaries byte for byte the same before and after, built here (C2 and C1, four files each; only the assembler's listing differs). Wording, not development; the pin 546b389 is not touched.
- decides: silent: the owner's decision of 10 Nov 2026 (a rule of the repository, no document); searched = "terms: commit id, history rewrite; hits: 0 in 0 documents; 10 Nov 2026"
- Evidence: none (wording); the check's count afterwards, by the map over every pushed branch, is this row's close.
- Closed (10 Nov 2026): every citation on a branch translated (count-position, merge-a6 and notes, the comment; event-timer, play-harness, reference-library and spec-first, the documents); the check afterwards, by the map over every pushed ref: 20 branches read, 0 citations of old ids; 30 tags hold 194, listed and not moved.

## AKIT on the PC (28 and 29 Dec 2026): what it showed beside the rows above

The Pentium MMX 233 with the CT2291; the bench's results/hardware/AKIT/20261229 (READING.tsv: each run's mark). Parts A and
B, 30 small cases, and runs 1 to 27 are good. Runs 28 to 42 had no driver and no disc (0.9.5-a2 was not loaded), so
0.9.5-a2 has no hardware answer yet.

How the PC's answers are written, here and in every row (the owner, 29 Dec 2026, on question 88): confirmed: the event was
seen with the driver in, and not without it where a run without it exists. Not seen: it was played and the event was not
seen or heard; one run, by ear, so nothing is cleared by it. Not judged: it fails without uCDD too, or no driver was in. A
row keeps its bench verdict beside the word. The emulator rows (86SMM, 86ODDSC) say which side the card is on instead.

- The small cases: 27 of 30 answer as 86Box does (this line said 28 until later on 29 Dec 2026: A10 was counted as alike because
  both printed 256 lines; the tables differ, 86TCRATE). Of the other two, A01 (86ODDSC) and A03 (86SMM), the PC is
  right and 86Box is not.
- The rate of each time constant (question 30, TCTABLE, A10): the CT2291 plays the DSP 4.13 firmware's table, all 256
  constants. Its step is 177.80 Hz (177.798 to 177.800 over the table's 236 entries, against the PC's own timer), uCDD's
  4096/23 = 178.09 Hz, 0.16 percent high: CAND-210.
  The table judges 40h pitches on the bench since 29 Dec 2026 (within 0.5 percent). T2X-TCROUND, held for it, was then run:
  pass, 10 of 10 (plan 4104f379), its seven pitches 0.14 to 0.16 percent above the card's. Its planted fault, and
  ADPCM4's two, fail as they must (plan e58239e8, 3 of 3). Of 77 stored recordings judged both ways, none moved.
- A crackle that grows (run 20, CREATURE, the pin, Sound Blaster 16 with General MIDI): in no row before. X-COM freezes on
  this PC with General MIDI and no uCDD at all (run 35), so General MIDI is to be ruled out first. Open.
- Faults that are not uCDD's, since they are there without it: DESERT (freezes at the start), LEMM2 (halts at its memory
  manager), SIMLIFE (page fault), PIZZATYC (garbled or silent), CONTZACK (title samples cut off), LETHALWE (dead keyboard),
  AMBSORI (intro too fast), ISHAR1 (sound from the PC speaker), XCOMUF (freezes with General MIDI). DESERT and LEMM2 go on
  to run on the bench's bare card: the PC's speed, memory or settings, not known which.
  Both were then run on the bench's bare card as a Pentium MMX 233, the PC's own speed (plan dd358b43, 29 Dec 2026): both
  start and run on, DESERT to its first question, LEMM2 to its menu. The host could not keep that speed with the
  recompiler off (48 and 64 percent of the sound had to be filled), so the takes are HARNESS_ERROR: a named comparison of
  what the screen shows, no verdict on the sound. The emulated CPU's speed alone does not make either fail.
- Late output: after the last session of the pin's games (5.3 minutes) its counters read 108 periods refilled late and 584 a
  whole period late, of 446236. Which game was running is not in the file; PQ3 was the last.
- Evidence: hardware, one PC, one run each, by ear and by the programs' own lines.

## A4KIT on the PC (29 Dec 2026): the second kit, and what it showed beside the rows above

The same PC; the bench's results/hardware/A4KIT/20261229 (CASES.tsv, READING.tsv). The author's 0.9.5-a4 (3a72480) on 18 small
cases and 15 game runs, then the pin on 5 game runs, both at 32 frames, each checked to be loaded before its round. The three
words are those of the section above.

- The small cases: 18 of 18 answer as the bench's own runs of 0.9.5-a4 do, by the programs' own checks (plans 090fb4f5 and
  c462fe9c, the recompiler off; K02, K03, K09 and K14 only against the kit's try on the bench, the recompiler on). Four of them fail in
  the ledger all the same, 3 of 3, by the sound the bench records and the PC does not: K05 and K15 (the DAC's tone low, CAND-18)
  and K08 and K17 (the ADPCM tone at A5h's rate as the manual gives it, not as the card plays it: CAND-210).
- CREATURE's crackle, the pin: heard in the intro film again with Sound Blaster music (G19), where the menu that follows is
  badly distorted too, and with General MIDI (G20), where the menu's music is clean. So General MIDI is not its cause, the point
  left open above. The driver's own counters for the two runs: 2 periods refilled late and 14 a whole period late of 281607, and
  2 and 134 of 251839. Hypothesis (labelled, not tested): those late periods are the crackle in the film. Against it: the run that sounded worse has a
  tenth of the other's, and the counters do not say when in a run they fell. G19's distorted menu is new, heard once (AKIT's run
  used General MIDI), and they do not explain it. No run without uCDD: open.
- Late sound of the bench is not seen on this PC in three games now: the late first sound of CHASM (the pin) and CONTZACK
  (0.9.5-a4), and XCAREXPE's long silence after its film (0.9.5-a4). On the bench it comes with uCDD (CONTZACK 22 s with it, 2
  without; XCAREXPE 40 and 20), so uCDD has a part in it there; the bench is a Pentium 133 with the recompiler off, the PC a
  Pentium MMX 233, and which of these brings it out is not known.
- CONTZACK leaves the old keyboard handler's address in interrupt 60h when it ends, with no uCDD loaded (the bench, one run;
  61h is free in the same boot). The PC's network driver would not load on 60h after it, five times, until a restart. Neither
  build of uCDD writes that vector. - decides = "silent: the run without uCDD"; searched = "terms: interrupt 60h, INT 60h, user
  interrupt; hits: 57 in 7 documents (DOC_OVERVIEW 20, RBIL_R 14, RBIL_O 11, RBIL_P 8, PORTS_B 2, RBIL_B 1); 29 Dec 2026"
- Conventional memory with 0.9.5-a4 loaded: 578 KB free.
- Evidence: hardware, one PC, one run each but where a number is given, by eye and ear and by the programs' own lines.
