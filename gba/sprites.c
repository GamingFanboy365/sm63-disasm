/* Character sprites (see sprites.h and tools/gba/mksprites.py for the data).
 *
 * One frame at a time: the frame's tiles are copied into sprite VRAM (1D mapping, from tile 0)
 * each time it changes, and the frame is drawn with up to MAX_PIECES 32 x 32 sprites. All
 * changes are queued and written in VBlank (checklist item 7).
 */
#include "sprites.h"

#define MAX_PIECES 16

typedef struct {
    u16 id, nframes;
    s16 ox, oy;
    u8 pw, ph, bank, pad;
    u32 frames_off;
} SpriteRec;

static const u8 *spr_base;
static const SpriteRec *recs;
static int nrecs;

static u16 oam_shadow[MAX_PIECES][4];
static const u8 *pending_tiles;    /* frame data to copy in VBlank, or 0 */
static u32 pending_words;
static const u8 *shown_tiles;      /* frame data now in VRAM */

void sprites_init(const u8 *base)
{
    const u16 *pal;
    int i;
    if (base[0] != 'S' || base[1] != 'M' || base[2] != '6' || base[3] != 'S' || *(const u16 *)(base + 4) != 1)
        fail(0x001F);
    spr_base = base;
    nrecs = *(const u16 *)(base + 6);
    recs = (const SpriteRec *)(base + 16);
    pal = (const u16 *)(base + *(const u32 *)(base + 8));
    for (i = 0; i < 256; i++)
        OBJ_PALETTE[i] = pal[i];
    for (i = 0; i < 128; i++) {
        OAM[i * 4] = 0x0200;       /* hidden */
        OAM[i * 4 + 1] = 0;
        OAM[i * 4 + 2] = 0;
    }
    sprites_hide();
    shown_tiles = 0;
    pending_tiles = 0;
}

void sprites_hide(void)
{
    int k;
    for (k = 0; k < MAX_PIECES; k++) {
        oam_shadow[k][0] = 0x0200;
        oam_shadow[k][1] = 0;
        oam_shadow[k][2] = 0;
    }
}

int sprites_show(int id, int frame, s32 x, s32 y, int hflip)
{
    const SpriteRec *r = 0;
    const u8 *tiles;
    s32 left, top;
    int i, px, py, k = 0;
    for (i = 0; i < nrecs; i++)
        if (recs[i].id == id) {
            r = &recs[i];
            break;
        }
    sprites_hide();
    if (!r || r->pw * r->ph > MAX_PIECES)
        return 0;
    if (frame < 1)
        frame = 1;
    if (frame > r->nframes)
        frame = r->nframes;
    tiles = spr_base + r->frames_off + (u32)(frame - 1) * r->pw * r->ph * 512u;
    if (tiles != shown_tiles) {
        pending_tiles = tiles;
        pending_words = (u32)r->pw * r->ph * 128u;
    }
    top = y - r->oy;
    left = hflip ? x - (r->pw * 32 - r->ox) : x - r->ox;
    for (py = 0; py < r->ph; py++)
        for (px = 0; px < r->pw; px++) {
            s32 sx = left + 32 * (hflip ? r->pw - 1 - px : px);
            s32 sy = top + 32 * py;
            int piece = py * r->pw + px;
            if (sx <= -32 || sx >= 240 || sy <= -32 || sy >= 160)
                continue;
            /* attr0: y, square, 4bpp; attr1: x, H flip, size 32 x 32; attr2: tile, priority 1, bank */
            oam_shadow[k][0] = (u16)(sy & 255);
            oam_shadow[k][1] = (u16)((sx & 511) | (hflip ? 0x1000 : 0) | (2 << 14));
            oam_shadow[k][2] = (u16)((piece * 16) | (1 << 10) | (r->bank << 12));
            k++;
        }
    return 1;
}

void sprites_present(void)
{
    int k;
    if (pending_tiles) {
        dma3_copy32(OBJ_VRAM, pending_tiles, pending_words);
        shown_tiles = pending_tiles;
        pending_tiles = 0;
    }
    for (k = 0; k < MAX_PIECES; k++) {
        OAM[k * 4] = oam_shadow[k][0];
        OAM[k * 4 + 1] = oam_shadow[k][1];
        OAM[k * 4 + 2] = oam_shadow[k][2];
    }
}
