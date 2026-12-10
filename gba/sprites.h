/* Character sprites from mksprites.py data: one animation frame drawn as 32 x 32 pieces. */
#ifndef SM63_SPRITES_H
#define SM63_SPRITES_H

#include "gba.h"

/* Loads the sprite palettes (forced blank expected). Calls fail() on bad data. */
void sprites_init(const u8 *base);

/* Shows frame `frame` (1-based, as _currentframe) of sprite `id` with its own origin at screen
 * pixel (x, y); hflip mirrors it (the original's _xscale < 0). Priority 1: in front of BackGFX
 * and the background layers, behind FrontGFX. Returns 0 if the file has no such sprite.
 * Outside VBlank; the change shows after the next sprites_present(). */
int sprites_show(int id, int frame, s32 x, s32 y, int hflip);
void sprites_hide(void);

/* In VBlank: copy the frame's tiles and the sprite attributes. */
void sprites_present(void);

#endif
