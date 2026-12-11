# C68K Unix target, draft 1

This is a software target for the proposed stackable MC68010 machine. It is a
contract for firmware, emulator, and OS work, not a claim that the current
schematics implement every signal. The initial target is serial only. Video and
the AM9511 are outside this plan.

## Baseline machine

- MC68010 at the proposed 10 MHz clock, 24-bit physical addresses, 16-bit data
  bus, and at least one 4 MiB SRAM board.
- 1 MiB flash visible at `$E00000-$EFFFFF`. At reset its contents are also
  readable at `$000000-$0FFFFF`, while writes there reach RAM. Boot code runs
  from the high flash address, installs RAM vectors, then exits the overlay.
- `$000000-$DFFFFF` is the candidate RAM region after the overlay exits.
  `$F00000-$FFFFFF` is reserved for memory-mapped I/O. This leaves **14 MiB**
  of directly addressable RAM, even if four 4 MiB cards are installed. The
  fourth card is only partly visible unless the hardware adds banking or
  changes the map.
- An MC68901-class multifunction peripheral supplies the serial console and
  one periodic timer interrupt. CompactFlash presents an ATA-compatible,
  register-level PIO interface; exact register addresses and byte lanes remain
  to be assigned. The kernel needs no DMA for the first version.

The ROM/overlay map is already modeled in `sw/tests/c68k_emulator.c`. Serial,
timer, interrupts, CF, bus errors, and larger RAM configurations are not yet
modeled there.

## Required hardware behavior for an OS

1. A repeatable reset, working `/DTACK` for each populated device, and a bus
   error for unacknowledged cycles. A missing board must not hang the CPU.
2. A working interrupt acknowledge path: either the peripheral supplies a
   vector or the CPU receives an autovector. The ROM and RAM decoders must not
   respond to CPU-space interrupt acknowledge cycles.
3. A periodic interrupt, initially around 50 or 100 Hz, independent of serial
   traffic. This drives sleep, timeouts, and eventual preemption.
4. A stable, documented byte-lane mapping for the 8-bit serial and CF
   registers on the 16-bit bus. The emulator and drivers must use the same
   mapping.
5. User-memory protection is optional for this target. The MC68010's user and
   supervisor modes still provide privileged instructions and a trap path for
   system calls, but without additional bus decoding, user code can address
   kernel RAM, other saved process images, ROM, and I/O.
   Denied cycles must terminate with a bus error. Supervisor code needs a way
   to access user RAM for copies and process loading.

## Memory and process model

The MC68010 can run user and supervisor code and restart faulted instructions,
but it has no address translation of its own. Restartable bus errors make a
future external MMU possible; they do not create virtual memory by themselves.

The active software target has **no MMU and no memory isolation**. Use a resident kernel
and one fixed-address user execution window. Start with one user process. A
later process manager can save inactive process images elsewhere in RAM or on
CF and copy one image into the execution window at a time. `fork` can copy
the parent's image and saved CPU state into another slot; the child runs when
that image is copied into the execution window. Keeping the same execution
address avoids relocating live pointers. Copying whole images makes context
switches slower, and a faulty user program can corrupt any physical memory.

An external MMU is an optional hardware path for direct process mapping,
protection, or eventual demand paging. An MC68451L10 has been obtained for
exploration. It must sit in the CPU memory path and translate/protect cycles
before the RAM and I/O decoders respond. Merely adding another passive RAM
card cannot provide this.

The MC68451L10 is the 10 MHz ceramic DIP version. The MC68451 translates
CPU A8-A23 to physical PA8-PA23; A1-A7 and the byte strobes bypass it. Its
16 physical-address outputs share pins with an MMU data port, so the design
also needs physical-address latches and data-bus transceivers. Motorola's
reset setup can provide an identity map while bootstrap code programs the
descriptors. These are interface requirements to investigate, not a finished
MMU board design. The first useful MMU milestone is identity mapping and a
deliberate fault, followed by fixed segments for kernel and user processes;
demand paging can wait.

## Two software configurations

Keep the kernel's system-call interface, executable format, filesystem, and
user programs common to both configurations. Isolate process memory operations
behind a small machine-specific interface: load an address space, copy one for
`fork`, enter user mode, switch processes, and validate user pointers. Build
the initial configuration as `nommu`, using the fixed execution window and
whole-image copying described above. Reserve `mc68451` as a later configuration
that maps each process through MMU descriptors. These may be separate kernel
builds; selecting one at runtime is not required for initial bring-up.

Do not make an MMU a prerequisite for booting, serial I/O, CF access, or the
first user program. Conversely, do not expose the physical placement of user
images through the user ABI. This leaves room for the MC68451 implementation
without rewriting the shell and other user programs.

## Boot and delivery sequence

1. Extend the existing Musashi bus model with serial output, a timer, CF PIO,
   interrupts, and bus errors. Keep all device addresses in one shared machine
   definition used by firmware and emulator.
2. Build a small ROM bootstrap: initialize vectors and stack, exit the ROM
   overlay, probe RAM, print on serial, read CF sectors, then load and jump to
   a kernel in RAM. The ROM monitor can remain a diagnostic and recovery path.
3. Bring up kernel exceptions, timer ticks, serial console, and a polled CF
   block driver. Mount a filesystem and start `init` and a shell over serial.
4. In the `nommu` configuration, add user mode, system calls, `exec`, and then
   process copying/switching.
   Treat user-memory bounds as software checks, not hardware protection.
   Test each step in the emulator before hardware.

FUZIX is a concrete 68000-family, V7-inspired codebase to evaluate for a
port. A literal historical V7 Unix port is a distinct and substantially
larger undertaking, especially without an MMU. The choice of codebase and
user-visible Unix compatibility is open; the machine contract above supports
either direction.

## Decisions to freeze before driver work

- The actual peripheral parts and whether one MC68901 handles both console
  and system tick.
- Exact I/O addresses, register byte lanes, interrupt level/vector scheme,
  and CF access width.
- The MC68451 board and `mc68451` kernel configuration can be designed after
  the no-MMU ROM and kernel path works.
- Whether the software goal is a V7-inspired system, such as FUZIX, or a port
  of historical Unix source.

References: [Motorola M68000 User's Manual](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf),
[MC68451 MMU manual](https://www.bitsavers.org/components/motorola/68000/68000/MC68451_Memory_Management_Unit_Apr83.pdf),
[MC68901 manual](https://www.bitsavers.org/components/motorola/68000/MC68901_Multi-Function_Peripheral_Jan84.pdf),
and [FUZIX](https://github.com/EtchedPixels/FUZIX).
