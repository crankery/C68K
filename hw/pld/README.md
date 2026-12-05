# C68K GAL equations

Put GALasm source files (`*.gal`) in this directory. `make pld` from the project root builds the local GALasm executable and assembles every source into `build/pld/`, producing JEDEC (`.jed`), fuse (`.fus`) and pin (`.pin`) reports. GALasm also writes a `.chp` report beside them. The input is copied before assembly because GALasm writes output beside the input file.

No production CPU GAL image is defined yet. U2's signal pins are still unconnected in the KiCad draft, so a JEDEC image cannot be used on the board. See the [rosco_m68k r2 decoder](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/address_decoder/ic2_address_decoder.pld) and [glue equations](https://github.com/rosco-m68k/rosco_m68k/blob/develop/code/pld/r2/glue/ic5_glue_logic.pld) for architectural reference.

Provisional two-GAL equations and their exact pin assignments are in [the boot plan](boot-plan.md). Run `make pld-drafts` to assemble them separately from production sources. They still need schematic wiring, reset/acknowledge hardware and timing review.
