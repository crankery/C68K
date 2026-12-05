# Early C68K emulator tests

Run `make test` from the project root. The test builds the vendored [Musashi](../tools/musashi/C68K.md) MC68010 core with the host C compiler; vasm and network access are not required.

`c68k_emulator.c` supplies a minimal 24-bit C68K bus model:

- 1 MiB ROM at `$E00000–$EFFFFF` and, during boot, readable at `$000000–$0FFFFF`;
- 4 MiB RAM starting at zero; writes to low RAM work while ROM is visible on reads;
- a supervisor data write to `$040000` ends the low ROM overlay;
- unmodelled addresses return `$FF` and are counted as bad accesses.

`test_emulator.py` runs a small hand-encoded ROM. It checks reset SSP/PC fetches, writes to RAM under ROM, overlay exit, and a CPU readback from low RAM. The executable accepts any interleaved ROM binary of 8 bytes to 1 MiB and prints final CPU/bus state as JSON:

```sh
sw/tests/build/c68k-emulator path/to/rom.bin
```

This is a functional CPU and address-map check. It does not model GAL propagation, DTACK timing, bus arbitration, flash programming, UART hardware, or the full four-board RAM stack. The `$040000` exit rule is a proposed C68K behaviour based on rosco_m68k's [bootstrap](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/firmware/rosco_m68k_firmware/stage1/bootstrap.asm) and [glue equations](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/glue/ic5_glue_logic.pld); the C68K schematic does not implement it yet.
