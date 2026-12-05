# C68K design notes

Goal: a stackable MC68010 computer that boots from two programmed SST39SF040 flash chips, then reaches a Motorola-style serial monitor prompt. These are design notes for the current KiCad drafts, not a fabrication-ready pinout.

## Current boards

- `hw/C68K.kicad_sch`: MC68010P, 10 MHz oscillator, two SST39SF040 devices (512 KiB each, one per byte lane), one GAL22V10, 50-pin memory connector and 30-pin control connector.
- `hw/mem/mem.kicad_sch`: eight AS6C4008 512 KiB SRAM devices, giving 4 MiB per board. A 74HCT139 selects a 4 MiB window with jumper JP1, then one of four 1 MiB pairs within it. Four boards can provide 16 MiB of physical SRAM.
- `hw/io/io.kicad_sch`: connector stubs plus unconnected PCF8584 and 68901 symbols. The I/O PCB currently contains only the two connectors.
- All three PCBs currently have zero routed tracks.
- `sw/tools/` contains the vasm MC68010 build setup, a reset-vector example and a 1 MiB ROM image splitter; see [its instructions](sw/tools/README.md).
- `sw/tests/` contains a small Musashi MC68010 emulator and a reset/overlay test that runs with `make test`; see [its scope](sw/tests/README.md).
- `hw/pld/` is the home for GALasm equations. `make pld` builds JEDEC and reports with the local [GALasm fork](sw/tools/GALasm/C68K.md); see the [PLD notes](hw/pld/README.md).
- A [draft boot plan](hw/pld/boot-plan.md) now gives two GAL22V10 pin maps, provisional equations, and the reset/acknowledge wiring needed to implement the overlay. `make pld-drafts` assembles those drafts separately.

Run `make pcb` to export Gerbers and Excellon drill files for all three boards. The ZIP archives are written to `build/pcb/C68K.zip`, `build/pcb/mem.zip`, and `build/pcb/io.zip`. The target uses `kicad-cli`; set `KICAD_CLI=/path/to/kicad-cli` if it is not on your PATH or in the standard macOS KiCad app bundle. These drafts still need the hardware fixes below before fabrication.

## Fix before assembling a stack

1. **Power pin conflict:** memory connector J1 pin 1 is GND on `hw/mem/mem.kicad_pcb`, but +5 V on `hw/C68K.kicad_pcb` and `hw/io/io.kicad_pcb`. Make the schematic and board pinouts identical before connecting boards. Check every pin and header orientation after updating the PCBs.
2. **CPU support logic is still a stub:** all GAL22V10 signal pins and flash CE/OE/programming control pins are unconnected in the CPU schematic and PCB. Define the decode, byte-lane enables, and DTACK equations, then wire the GAL and flash devices.
3. **Reset and idle inputs:** provide a power-on reset circuit driving both RESET and HALT, and defined inactive levels for BR, BGACK, BERR, VPA and IPL[2:0]. Decide how bus errors and interrupt acknowledge cycles terminate. The MC68010 fetches its initial supervisor stack pointer from address 0 and initial PC from address 4.
4. **Serial hardware:** a prompt requires an actual UART or multifunction peripheral, clock, address decode, DTACK path, connector and level interface. The present I/O board cannot yet provide one. Motorola's original TUTOR used MC6850 ACIAs; the drafted 68901 would require firmware adaptation.
5. **Address-space budget:** the MC68010 exposes a 24-bit (16 MiB) physical address space. Four 4 MiB SRAM boards occupy all of it if all are mapped at once. Any persistent ROM or memory-mapped I/O needs an excluded RAM region or bank switching.

## Suggested first boot map

| Phase | Address | Device | Purpose |
| --- | --- | --- | --- |
| Reset | `$000000–$0FFFFF` | flash | Fetch stack pointer, PC and boot code. |
| Both | `$E00000–$EFFFFF` | flash | Permanent ROM location, following rosco_m68k's 1 MiB layout. |
| After initialization | `$000000–$0FFFFF` | RAM | Writable vectors and workspace. |
| Both | `$F00000–$FFFFFF` | I/O | Serial device and future peripherals. |

The [rosco_m68k r2 decoder](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/address_decoder/ic2_address_decoder.pld) keeps ROM at `$E00000–$EFFFFF` and overlays supervisor reads in the bottom 256 KiB during boot. Its decoder directs writes there to RAM underneath. The [stage 1 bootstrap](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/firmware/rosco_m68k_firmware/stage1/bootstrap.asm) copies vectors to that RAM, then makes a supervisor data write to `$040000` to exit boot mode. A [second GAL](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/glue/ic5_glue_logic.pld) holds the BOOT state and handles reset/glue signals. The C68K [draft boot plan](hw/pld/boot-plan.md) now chooses a full 1 MiB low ROM alias, with an exit write to `$040000–$0BFFFF`. Verify chip select exclusivity, DTACK timing and reset state before wiring it.

With ROM at `$E00000` and I/O at `$F00000`, only 14 MiB of the 16 MiB physical SRAM can be simultaneously addressable. A fourth 4 MiB RAM card would contribute 2 MiB in the `$C00000–$DFFFFF` window unless bank switching is added. Map only one RAM board for first boot.

The flash data pins are currently arranged as low byte D0–D7 on U3 and high byte D8–D15 on U4. Their chip address A0 is connected to CPU A1, which is the correct offset relationship for a 16-bit 68000 bus. Verify even/odd ROM image splitting and byte-lane strobes when the firmware is chosen.

## Monitor target

The Motorola MC68000 Educational Computer Board ran the 16 KiB **TUTOR** monitor. Its command prompt is the historical target. An original ROM image will not simply drop into this board: the ECB has its own RAM/ROM map and MC6850 serial hardware, so the startup, memory map and console routines need porting or replacement. A local copy of the [TUTOR 1.3 source](sw/reference/tutor/tutor13.s) is available for inspection, with provenance in [its reference notes](sw/reference/tutor/README.md). First milestone: a minimal ROM that initializes a stack and serial port, prints a banner and accepts a character. Then port TUTOR, using its source or an available adaptation as a reference.

References:

- [Motorola M68000 User's Manual, reset operation](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)
- [Motorola MEX68KECB Educational Computer Board manual, TUTOR and memory map](https://www.bitsavers.org/components/motorola/68000/MEX68KECB/MEX68KECB_D2_EduCompBd_Jul82.pdf)
- [rosco_m68k repository and hardware reference](https://github.com/rosco-m68k/rosco_m68k)
