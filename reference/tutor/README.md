# TUTOR source reference

`tutor13.s` is a local copy of the [TUTOR 1.3 assembly source in jefftranter/68000](https://github.com/jefftranter/68000/blob/master/tutor/tutor13.s), retrieved from GitHub `master` as blob `4dacabf1000cab925aaef97d8281e4e7c3b19593`. It is a single-file version modified for a cross assembler; its opening comments describe differences from the original Motorola source. It is reference material, not C68K firmware.

The [original 33-file Motorola BBS source archive (`tutorsrc.zip`)](https://www.bitsavers.org/components/motorola/68000/MEX68KECB/tutorsrc.zip) and [single-file X68K adaptation (`tutorx68.zip`)](https://www.bitsavers.org/components/motorola/68000/MEX68KECB/tutorx68.zip) are also archived by Bitsavers. The original archive could not be copied into this workspace because the local shell has no network DNS access; the source file above was obtained through the connected GitHub service.

For a C68K port, inspect the RAM layout and reset path at the start of `tutor13.s`, then the ACIA I/O routines. TUTOR assumes the MEX68KECB's memory and peripheral map. Its assembly syntax and original copyright terms also need review before building a derivative firmware image.
