# Host build of the player engine (gba/player.c) and the reference-run harness.
#   make                      build ./refrun (host gcc)
#   make check-arm            compile gba/player.c for the GBA (arm-none-eabi-gcc), report symbols
#   make run COL=<mask.col>   run the 1-1 reference spec and compare with the Flash log
ROOT    := ../../..
CC      ?= gcc
CFLAGS  ?= -std=c99 -O2 -Wall -Wextra -pedantic
ARMCC   ?= arm-none-eabi-gcc
ARMFLAGS = -std=c99 -mcpu=arm7tdmi -mthumb -O2 -ffreestanding -fno-builtin -nostdlib -Wall -Wextra
OUT     ?= .
SPEC    ?= $(ROOT)/tools/research/refruns/specs/1-1-run.json
REF     ?= $(ROOT)/tools/research/refruns/results/1-1-run.flash-32.0.0.387.txt

$(OUT)/refrun: refrun.c $(ROOT)/gba/player.c $(ROOT)/gba/player.h
	$(CC) $(CFLAGS) -o $@ refrun.c $(ROOT)/gba/player.c -lm

check-arm: $(ROOT)/gba/player.c $(ROOT)/gba/player.h
	$(ARMCC) $(ARMFLAGS) -c $(ROOT)/gba/player.c -o $(OUT)/player.arm.o
	arm-none-eabi-nm -u $(OUT)/player.arm.o
	arm-none-eabi-size $(OUT)/player.arm.o

run: $(OUT)/refrun
	$(OUT)/refrun $(RUNFLAGS) $(COL) $(SPEC) > $(OUT)/port.txt
	python3 -I $(ROOT)/tools/research/refruns/compare.py $(REF) $(OUT)/port.txt || true

.PHONY: check-arm run
