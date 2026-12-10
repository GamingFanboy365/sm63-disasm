/* Course collision masks (tools/gba/mkcollide.py has the format).
 *
 * A level point (x, y) is in mask pixel (floor(x + ox), floor(y + oy)), where (ox, oy) is the
 * layer origin inside the mask, stored in twips. Flash Player answered hitTest from the drawn
 * screen image, so its answers moved with the layer's sub-pixel screen position
 * (docs/port/README.md section 6); a fixed mask is the drawn image at one position.
 */
#include "collide.h"

typedef struct {
    u8 kind, pad[3];
    s32 ox, oy;                    /* twips */
    u16 w, h;
    u32 stride, bits_off;
} MaskRec;

static const u8 *col_base;
static const MaskRec *by_kind[8];
static double ox_px[8], oy_px[8];  /* origin / 20, computed once */

void collide_init(const u8 *base)
{
    int i, n;
    if (base[0] != 'S' || base[1] != 'M' || base[2] != '6' || base[3] != 'C' || *(const u16 *)(base + 4) != 1)
        fail(0x001F);
    col_base = base;
    for (i = 0; i < 8; i++)
        by_kind[i] = 0;
    n = *(const u16 *)(base + 6);
    for (i = 0; i < n; i++) {
        const MaskRec *r = (const MaskRec *)(base + 8 + 24 * i);
        if (r->kind < 8) {
            by_kind[r->kind] = r;
            ox_px[r->kind] = r->ox / 20.0;
            oy_px[r->kind] = r->oy / 20.0;
        }
    }
}

static inline s32 floor_d(double v)
{
    s32 i = (s32)v;               /* truncates toward zero */
    return (v < 0 && (double)i != v) ? i - 1 : i;
}

int collide_hit(int kind, double x, double y)
{
    const MaskRec *r;
    const u32 *row;
    s32 px, py;
    if (kind < 0 || kind > 7 || !(r = by_kind[kind]))
        return 0;
    px = floor_d(x + ox_px[kind]);     /* same expression as tools/gba/host/refrun.c */
    py = floor_d(y + oy_px[kind]);
    if (px < 0 || py < 0 || px >= r->w || py >= r->h)
        return 0;
    row = (const u32 *)(col_base + r->bits_off + (u32)py * r->stride);
    return (int)((row[px >> 5] >> (px & 31)) & 1);
}
