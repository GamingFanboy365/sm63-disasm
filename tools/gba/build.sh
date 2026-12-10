#!/bin/sh
# Build the GBA scenery test ROM for one course from your own SWF.
#
# usage: tools/gba/build.sh <sm63.swf> <ffdec-cli.jar> <course> <out_dir> [--logo-from <your.gba>]
#
# Needs arm-none-eabi-gcc (tested with 13.2.1 from Debian/Ubuntu's gcc-arm-none-eabi), Java
# for FFDec, and Python 3 with numpy and Pillow. Output (out_dir/<course>.gba) is made from
# your files: don't commit or share it.
set -eu
[ $# -ge 4 ] || { sed -n '2,8p' "$0"; exit 2; }
SWF=$1; JAR=$2; COURSE=$3; OUT=$4; shift 4
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$OUT"
CC=arm-none-eabi-gcc
FLAGS="-mcpu=arm7tdmi -mthumb -mthumb-interwork -O2 -ffreestanding -fno-builtin -nostdlib -Wall -Wextra"
$CC $FLAGS -T "$ROOT/gba/gba.ld" -Wl,--gc-sections -Wl,-Map,"$OUT/program.map" \
    "$ROOT/gba/crt0.S" "$ROOT/gba/main.c" "$ROOT/gba/scenery.c" -lgcc -o "$OUT/program.elf"
arm-none-eabi-objcopy -O binary "$OUT/program.elf" "$OUT/program.bin"
arm-none-eabi-size "$OUT/program.elf"
python3 -I "$ROOT/tools/gba/mkcourse.py" "$SWF" "$JAR" "$COURSE" "$OUT/work-$COURSE" "$OUT/$COURSE.bin"
python3 -I "$ROOT/tools/gba/mkrom.py" "$OUT/program.bin" "$OUT/$COURSE.gba" "$OUT/$COURSE.bin" "$@"
