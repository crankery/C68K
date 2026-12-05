# Draft CPU boot logic and schematic handoff

These are **proposed** connections for the current CPU board. The GALs are not yet wired in KiCad. `make pld-drafts` assembles the two draft GALasm sources into `build/pld/drafts/`; ordinary `make pld` does not produce a programmable CPU image.

## Address map

| Address | Reset, BOOT=0 | After overlay exit, BOOT=1 |
| --- | --- | --- |
| `$000000–$0FFFFF` reads | 1 MiB flash alias | RAM, when a card is present |
| `$000000–$0FFFFF` writes | RAM beneath flash alias | RAM |
| `$100000–$DFFFFF` | RAM card windows | RAM card windows |
| `$E00000–$EFFFFF` reads | Permanent flash | Permanent flash |
| `$F00000–$FFFFFF` | I/O expansion | I/O expansion |

No device acknowledges writes to the permanent ROM window. The first RAM board must decode bank zero so writes beneath the low ROM alias have somewhere to go. With ROM and I/O windows reserved, 14 MiB of the possible 16 MiB physical SRAM is visible at once.

## U2, `cpu_decode.gal`, GAL22V10

The names below are physical signals. `AS`, `UDS`, `LDS`, `ROMCS`, `RAMCS`, `ROMOEU`, `ROMOEL`, `IOSEL`, `MEMWE`, `MEMOE` and `ROMACK` are active low. `RW=1` denotes a read. `BOOT=0` enables the low flash alias. `CYCLEOK=0` during interrupt acknowledge.

| Pin | Net | Connection |
| --- | --- | --- |
| 1 | AS | CPU `/AS` |
| 2 | RW | CPU R/W |
| 3, 4 | UDS, LDS | CPU `/UDS`, `/LDS` |
| 5–8 | A20–A23 | CPU address |
| 9 | BOOT | U5 pin 23 |
| 10 | CYCLEOK | U5 pin 22 |
| 11, 13–15 | NC | No connection |
| 12, 24 | GND, VCC | Power |
| 16 | ROMACK | Shared `/DTACK` with pull-up; high impedance except ROM reads |
| 17 | ROMCS | `/CE` on both SST39SF040 chips |
| 18 | RAMCS | Memory header J1 pin 40 `/RAM_CS` |
| 19 | ROMOEU | `/OE` on upper-byte flash U4, D8–D15 |
| 20 | ROMOEL | `/OE` on lower-byte flash U3, D0–D7 |
| 21 | IOSEL | Proposed I/O-select signal to control header J2 spare pin 25; choose and label consistently on all boards |
| 22 | MEMWE | Memory header J1 pin 44 `/WE` |
| 23 | MEMOE | Memory header J1 pin 42 `/OE` |

Tie both flash `/WE` pins high for out-of-circuit programming. Flash A0 remains connected to CPU A1; byte-lane `/OE` signals suppress the unselected data byte. ROMACK is a tri-state low output, so it shares `/DTACK` with external open-collector or tri-state responders. Confirm the chosen GAL's tri-state behavior and propagation time before fabrication.

## U5, `cpu_boot.gal`, second GAL22V10

| Pin | Net | Connection |
| --- | --- | --- |
| 1 | AS | CPU `/AS`; rising edge clocks BOOT at cycle end |
| 2 | RESET | External active-low reset circuit, also to CPU `/RESET` and `/HALT` as appropriate |
| 3–5 | FC2–FC0 | CPU function-code pins |
| 6 | RW | CPU R/W |
| 7–12 | A18–A22, GND | CPU address, ground |
| 13 | A23 | CPU address |
| 14–21 | NC | No connection |
| 22 | CYCLEOK | U2 pin 10; low only for FC=`111`, CPU-space cycle |
| 23 | BOOT | U2 pin 9; asynchronous clear on `/RESET` |
| 24 | VCC | Power |

After reset, BOOT stays zero until a **supervisor data write** to `$040000–$0BFFFF` completes. This address band is decoded by A18 XOR A19 with A20–A23 low. The write can be a harmless word store to the RAM below the overlay. U5 samples the bus at the rising edge of `/AS`, then BOOT becomes one and remains one until the next hardware reset. The extra address terms keep ordinary low-memory vector writes from accidentally ending the overlay.

The firmware should place the initial SSP at flash offset 0 and a **high ROM address** at flash offset 4 for the initial PC. Execute boot code from `$E00000–$EFFFFF`, copy the vector table into RAM at zero, perform the supervisor data write to `$040000`, then use RAM vectors and initialize the serial hardware. Rosco's [stage 1 bootstrap](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/firmware/rosco_m68k_firmware/stage1/bootstrap.asm) is the sequence to adapt; its [r2 address decoder](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/address_decoder/ic2_address_decoder.pld) and [glue GAL](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/glue/ic5_glue_logic.pld) are the circuit references. C68K uses a full 1 MiB low flash alias, matching the two 512 KiB x8 chips.

## Connections still needed before a board can boot

1. Fix **J1 pin 1**: it is GND on the memory PCB and +5 V on CPU and I/O PCBs. Check header orientation and every pin across the stack after correcting it.
2. Return RAM acknowledge to the CPU. Proposed **J1 pin 49** becomes shared active-low `MEM_DTACK` rather than GND on all boards; J1 pin 50 remains GND. Each RAM board asserts it only when its selected 4 MiB bank responds, using an open-collector or tri-state output. Tie this net to CPU `/DTACK` with a pull-up, along with U2 ROMACK and I/O `/DTACK` from J2 pin 11. Verify no existing board relies on pin 49 as a ground return before repurposing it.
3. Add a power-on reset circuit with a defined pulse for the MC68010 and GAL, defined inactive levels for bus-control inputs, and a bus-error timeout for unacknowledged accesses. Resolve interrupt-acknowledge cycles separately; CYCLEOK prevents ROM/RAM/I/O decoding them, but no interrupt vector response is implemented here.
4. Finish RAM byte-lane control and response timing, then measure decode, flash and RAM access against the 10 MHz bus. Do not assume the present SRAM-card logic meets the bus timing merely because the equations assemble.
5. Build a serial interface and its I/O acknowledge path before expecting a TUTOR prompt. TUTOR's original MC6850 I/O mapping differs from the drafted 68901.

The GALasm build checks syntax, pin allocation and product-term fit. It does not prove electrical timing, connector wiring or a working reset circuit.
