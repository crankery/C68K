PYTHON ?= python3
KICAD_CLI ?= $(or $(shell command -v kicad-cli 2>/dev/null),/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli)
PCB_ZIPS := build/pcb/C68K.zip build/pcb/io.zip build/pcb/mem.zip
GALASM := sw/tools/GALasm/src/galasm
GALASM_SOURCES := $(wildcard sw/tools/GALasm/src/*.c sw/tools/GALasm/src/*.h sw/tools/GALasm/src/Makefile)
GAL_SOURCES := $(wildcard hw/pld/*.gal)
GAL_JEDECS := $(patsubst hw/pld/%.gal,build/pld/%.jed,$(GAL_SOURCES))
GAL_FUSE_MAPS := $(patsubst hw/pld/%.gal,build/pld/%.fus,$(GAL_SOURCES))
GAL_PIN_REPORTS := $(patsubst hw/pld/%.gal,build/pld/%.pin,$(GAL_SOURCES))

.PHONY: all rom tools pld pld-drafts pcb test clean

all: rom pld

tools:
	$(MAKE) -C sw/tools setup
	$(MAKE) -C sw/tools/GALasm/src galasm

$(GALASM): $(GALASM_SOURCES)
	$(MAKE) -C sw/tools/GALasm/src galasm

# GALasm writes outputs beside the input, so assemble a copy under build/.
build/pld/%.jed build/pld/%.fus build/pld/%.pin: hw/pld/%.gal $(GALASM)
	@mkdir -p build/pld
	cp $< build/pld/$*.gal
	$(GALASM) build/pld/$*.gal

pld: $(GALASM) $(GAL_JEDECS) $(GAL_FUSE_MAPS) $(GAL_PIN_REPORTS)

# Provisional CPU equations are assembled separately until the schematic agrees.
pld-drafts: $(GALASM)
	@mkdir -p build/pld/drafts
	@cp hw/pld/drafts/*.gal build/pld/drafts/
	@for source in build/pld/drafts/*.gal; do $(GALASM) "$$source" || exit 1; done

pcb: $(PCB_ZIPS)

build/pcb/C68K.zip: hw/C68K.kicad_pcb hw/C68K.kicad_pro sw/tools/package_pcb.py
	$(PYTHON) sw/tools/package_pcb.py --kicad-cli "$(KICAD_CLI)" $< $@

build/pcb/io.zip: hw/io/io.kicad_pcb hw/io/io.kicad_pro sw/tools/package_pcb.py
	$(PYTHON) sw/tools/package_pcb.py --kicad-cli "$(KICAD_CLI)" $< $@

build/pcb/mem.zip: hw/mem/mem.kicad_pcb hw/mem/mem.kicad_pro sw/tools/package_pcb.py
	$(PYTHON) sw/tools/package_pcb.py --kicad-cli "$(KICAD_CLI)" $< $@

rom:
	$(MAKE) -C sw/tools all

test:
	$(MAKE) -C sw/tests test

clean:
	$(MAKE) -C sw/tools clean
	$(MAKE) -C sw/tests clean
	$(MAKE) -C sw/tools/GALasm/src clean
	rm -rf build/pld build/pcb
