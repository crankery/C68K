CC ?= cc
PYTHON ?= python3
BUILD := build
MUSASHI := ../tools/musashi
CFLAGS := -O2 -std=c99 -DM68K_EMULATE_FC=1 -I$(MUSASHI) -I$(BUILD)

.PHONY: test clean

test: $(BUILD)/c68k-emulator
	$(PYTHON) test_emulator.py $(BUILD)/c68k-emulator

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/m68kmake: $(MUSASHI)/m68kmake.c | $(BUILD)
	$(CC) -O2 -std=c99 -o $@ $<

$(BUILD)/m68kops.c $(BUILD)/m68kops.h: $(BUILD)/m68kmake $(MUSASHI)/m68k_in.c
	$(BUILD)/m68kmake $(BUILD) $(MUSASHI)/m68k_in.c

$(BUILD)/c68k-emulator: c68k_emulator.c $(MUSASHI)/m68kcpu.c $(MUSASHI)/m68kcpu.h $(MUSASHI)/m68kfpu.c $(MUSASHI)/m68kmmu.h $(MUSASHI)/softfloat/softfloat.c $(BUILD)/m68kops.c $(BUILD)/m68kops.h
	$(CC) $(CFLAGS) -o $@ c68k_emulator.c $(MUSASHI)/m68kcpu.c $(BUILD)/m68kops.c $(MUSASHI)/softfloat/softfloat.c -lm

clean:
	rm -rf $(BUILD)
