# C68K assembly tools

Use **vasm** with the m68k CPU and Motorola syntax modules (`vasmm68k_mot`). It supports the MC68010 instruction set and raw binary output. rosco_m68k uses the same assembler. The source archive is downloaded and built locally; generated files stay under `sw/tools/build/`, following the layout of [crank68's Makefile](https://github.com/crankery/crank68/blob/main/src/Makefile).

From the project root:

```sh
make tools
make rom
```

`make rom` also builds the tool automatically if it is missing. The source URL and SHA-256 are pinned to [rosco_m68k's vasm 1.9d formula](https://github.com/rosco-m68k/homebrew-toolchain/blob/master/Formula/vasm-m68k.rb). To use an existing vasm instead, run `make -C sw/tools VASM=/path/to/vasmm68k_mot`. The source archive is fetched on first build, so that build needs network access. This workspace currently has no shell DNS access; the local assembler build has not yet run.

The default build assembles `examples/reset.s` for MC68010 and produces:

- `build/reset.bin`: short, unpadded ROM image;
- `build/rom-1m.bin`: full 1 MiB interleaved image, filled with `0xFF`;
- `build/rom-even-u4.bin`: 512 KiB for flash U4 on D8–D15, containing even byte addresses;
- `build/rom-odd-u3.bin`: 512 KiB for flash U3 on D0–D7, containing odd byte addresses.

The example sets the initial PC to `$E00008`, using the proposed permanent ROM alias. It only enters a stopped loop. It is a byte-lane and reset-vector build example, **not a bootable monitor**. The CPU board's flash selects, reset and DTACK still need hardware work.

The packer can also be used directly:

```sh
python3 sw/tools/split_rom.py input.bin output-directory
```

The input must be at most 1 MiB. It is padded with `0xFF` before splitting. Do not feed it a full address-space image with the ROM positioned at `$E00000`; the file starts with the reset vectors at offset zero.

The checked-in [TUTOR source](../reference/tutor/tutor13.s) is reference material and uses a different assembler dialect. A port will need syntax and hardware-map changes before it can be built here.
