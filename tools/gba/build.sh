#!/bin/sh
# Build the GBA ROM for one course from your own SWF.
#
# usage: tools/gba/build.sh <sm63.swf> <ffdec-cli.jar> <course> <out_dir> [--view] [--logo-from <your.gba>]
#
# By default the ROM is the playable demo: Mario's state sprites and the course's collision
# masks are converted and packed with the scenery. --view packs only the scenery (the D-pad
# scrolls the camera; tools/gba/scrolltest.py checks that build). Converted files are reused
# from out_dir if they exist; delete them to convert again.
# Needs arm-none-eabi-gcc (tested with 13.2.1 from Debian/Ubuntu's gcc-arm-none-eabi), Java
# for FFDec, and Python 3 with numpy and Pillow. Output (out_dir/<course>.gba) is made from
# your files: don't commit or share it. Extra compiler flags can be passed in GBA_CFLAGS, e.g.
# GBA_CFLAGS=-DPROFILE for the sampling profiler (tools/gba/profile.py).
set -eu
[ $# -ge 4 ] || { sed -n '2,12p' "$0"; exit 2; }
SWF=$1; JAR=$2; COURSE=$3; OUT=$4; shift 4
VIEW=0
if [ "${1:-}" = "--view" ]; then VIEW=1; shift; fi
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$OUT"
CC=arm-none-eabi-gcc
FLAGS="${GBA_CFLAGS:-} -std=c99 -mcpu=arm7tdmi -mthumb -mthumb-interwork -O2 -ffreestanding -fno-builtin -nostdlib -Wall -Wextra"
$CC $FLAGS -T "$ROOT/gba/gba.ld" -Wl,--gc-sections -Wl,-Map,"$OUT/program.map" \
    "$ROOT/gba/crt0.S" "$ROOT/gba/main.c" "$ROOT/gba/scenery.c" "$ROOT/gba/sprites.c" \
    "$ROOT/gba/collide.c" "$ROOT/gba/demo.c" "$ROOT/gba/player.c" "$ROOT/gba/profile.c" -lgcc -o "$OUT/program.elf"
arm-none-eabi-objcopy -O binary "$OUT/program.elf" "$OUT/program.bin"
arm-none-eabi-size "$OUT/program.elf"
[ -f "$OUT/$COURSE.bin" ] ||
    python3 -I "$ROOT/tools/gba/mkcourse.py" "$SWF" "$JAR" "$COURSE" "$OUT/work-$COURSE" "$OUT/$COURSE.bin"
DATA="$OUT/$COURSE.bin"
if [ $VIEW = 0 ]; then
    [ -f "$OUT/$COURSE.col" ] ||
        python3 -I "$ROOT/tools/gba/mkcollide.py" "$SWF" "$JAR" "$COURSE" "$OUT/work-$COURSE-col" "$OUT/$COURSE.col"
    # Mario's state sprites, origins moved to Char (docs/engine/player.md section 8)
    [ -f "$OUT/mario.spr" ] ||
        python3 -I "$ROOT/tools/gba/mksprites.py" "$SWF" "$JAR" "$OUT/work-mario" "$OUT/mario.spr" --in 1732 \
            1093 1096 1097 1103 1109 1113 1118 1139 1466 1470 1475 1478 1480
    DATA="$DATA $OUT/$COURSE.col $OUT/mario.spr"
fi
# shellcheck disable=SC2086
python3 -I "$ROOT/tools/gba/mkrom.py" "$OUT/program.bin" "$OUT/$COURSE.gba" $DATA "$@"
