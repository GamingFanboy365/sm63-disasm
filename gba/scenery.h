/* Course scenery: up to four background layers streamed from mkcourse.py data. */
#ifndef SM63_SCENERY_H
#define SM63_SCENERY_H

#include "gba.h"

/* Loads palette and layer setup from the course data at `base` (forced blank expected).
 * Returns the BG enable bits for DISPCNT. Calls fail() on bad data. */
u16 scenery_init(const u8 *base);

/* Camera = the level point shown at the screen centre, in game pixels. Works out each layer's
 * scroll and brings the maps and the tile cache up to date. Outside VBlank. */
void scenery_update(s32 cam_x, s32 cam_y);

/* In VBlank: load the new tiles, copy changed maps, set the scroll registers. */
void scenery_present(void);

#endif
