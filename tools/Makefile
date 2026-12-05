LOCAL_VASM := build/vasm/vasmm68k_mot
VASM ?= $(LOCAL_VASM)
PYTHON ?= python3
BUILD := build
SOURCE := examples/reset.s

ifeq ($(VASM),$(LOCAL_VASM))
VASM_DEP := $(LOCAL_VASM)
endif

.PHONY: all setup clean

all: $(BUILD)/rom-1m.bin

setup: $(LOCAL_VASM)

$(LOCAL_VASM): bootstrap_vasm.py
	$(PYTHON) bootstrap_vasm.py $(BUILD)

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/reset.bin: $(SOURCE) $(VASM_DEP) | $(BUILD)
	$(VASM) -m68010 -Fbin -o $@ $<

$(BUILD)/rom-1m.bin: $(BUILD)/reset.bin split_rom.py
	$(PYTHON) split_rom.py $(BUILD)/reset.bin $(BUILD)

clean:
	rm -rf $(BUILD)
