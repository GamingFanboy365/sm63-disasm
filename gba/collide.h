/* Course collision masks from mkcollide.py: the original's hitTest(x, y, true) per layer. */
#ifndef SM63_COLLIDE_H
#define SM63_COLLIDE_H

#include "gba.h"

/* Reads the mask file. Calls fail() on bad data. */
void collide_init(const u8 *base);

/* Is level point (x, y) inside layer `kind` (0 Platforms, 1 BPlatforms, 2 Water, 3 Lava,
 * 4 Ice, 5 Puddle, 6 Edge, 7 CamEdge)? Layers the course doesn't have are never hit. */
int collide_hit(int kind, double x, double y);

#endif
