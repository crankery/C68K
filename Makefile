PYTHON ?= python3
GALASM := tools/GALasm/src/galasm
GALASM_SOURCES := $(wildcard tools/GALasm/src/*.c tools/GALasm/src/*.h tools/GALasm/src/Makefile)
GAL_SOURCES := $(wildcard hw/pld/*.gal)
GAL_JEDECS := $(patsubst hw/pld/%.gal,build/pld/%.jed,$(GAL_SOURCES))
GAL_FUSE_MAPS := $(patsubst hw/pld/%.gal,build/pld/%.fus,$(GAL_SOURCES))
GAL_PIN_REPORTS := $(patsubst hw/pld/%.gal,build/pld/%.pin,$(GAL_SOURCES))

.PHONY: all rom tools pld test clean

all: rom pld

tools:
	$(MAKE) -C tools setup
	$(MAKE) -C tools/GALasm/src galasm

$(GALASM): $(GALASM_SOURCES)
	$(MAKE) -C tools/GALasm/src galasm

# GALasm writes outputs beside the input, so assemble a copy under build/.
build/pld/%.jed build/pld/%.fus build/pld/%.pin: hw/pld/%.gal $(GALASM)
	@mkdir -p build/pld
	cp $< build/pld/$*.gal
	$(GALASM) build/pld/$*.gal

pld: $(GALASM) $(GAL_JEDECS) $(GAL_FUSE_MAPS) $(GAL_PIN_REPORTS)

rom:
	$(MAKE) -C tools all

test:
	$(MAKE) -C tests test

clean:
	$(MAKE) -C tools clean
	$(MAKE) -C tests clean
	$(MAKE) -C tools/GALasm/src clean
	rm -rf build/pld
