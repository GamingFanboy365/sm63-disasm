/* Course scenery streaming (see gba/README.md "How it works").
 *
 * Maps: each layer's 64 x 32 hardware map is a ring buffer. Level tile (x, y) always goes to
 * entry (x mod 64, y mod 32), and only the WIN_W x WIN_H tiles around the view are kept; the
 * entries that leave that window are cleared again.
 *
 * Tiles: a course has more tiles than VRAM holds, so each pool's VRAM slots are a cache. A tile
 * gets a slot when the first map entry using it comes into the window and gives it back when
 * the last one leaves (reference counts). Each pool has one fixed transparent tile.
 *
 * Everything that changes VRAM (new tiles and changed maps) is queued and written together in
 * VBlank (checklist item 7), so a slot is never refilled while the picture still shows its old
 * tile.
 */
#include "scenery.h"

#define RING_ENTRIES 2048          /* 64 x 32 map = two screen blocks */
#define WIN_W 32
#define WIN_H 22
#define MAX_TILES 16384            /* per pool, in the course data */
#define MAX_UPLOADS 1600

typedef struct {
    char magic[4];
    u16 version, nlayers;
    u32 pal_off;
    u16 backdrop, pad;
    u32 pool_off[1], pool_a_n, pool_b_off, pool_b_n;
    u16 scale_num, scale_den, peak_a, peak_b;
    u32 pad2[2];
} CourseHeader;

typedef struct {
    u8 bg, prio, pool, div;
    s32 ox, oy;
    u16 w, h;
    u32 map_off;
    u8 pad[12];
} LayerRec;

typedef struct {
    const LayerRec *rec;
    const u32 *map;
    s32 x0, y0;                    /* tile window now in the ring */
    int valid, dirty;
    u16 hofs, vofs;
} Layer;

/* VRAM for tiles (maps fill character block 3, 0xC000-0xFFFF):
 *   pool A (BackGFX, FrontGFX): character base 0, slots 0-639 (0x0000-0x4FFF), slot 0 blank;
 *   pool B (background layers): character base 1 (0x4000), slots 128-895 (0x5000-0xBFFF),
 *   slot 128 blank. Map tile numbers are relative to the layer's character base. */
typedef struct {
    const u8 *tiles;               /* 32 bytes per tile, in ROM */
    u32 count;
    u32 vram;                      /* character base address */
    u16 blank;                     /* slot of the transparent tile */
    u16 first, end;                /* usable slots: first .. end-1 */
    u16 free_n;
} Pool;

static Layer layers[4];
static int nlayers;
static Pool pools[2];
static u32 scale_num, scale_den;

static u16 ring_hw[4][RING_ENTRIES] EWRAM_BSS;   /* what goes to VRAM */
static u32 ring_src[4][RING_ENTRIES] EWRAM_BSS;  /* the course map entry behind each */
static u16 slot_of[2][MAX_TILES] EWRAM_BSS;      /* 0 = not loaded */
static u16 refs[2][1024] EWRAM_BSS;              /* indexed by slot */
static u16 free_slots[2][1024] EWRAM_BSS;
static struct { u32 dst; const u8 *src; } uploads[MAX_UPLOADS] EWRAM_BSS;
static u32 n_uploads;

static inline u32 ring_index(s32 tx, s32 ty)
{
    return (u32)((tx & 31) + ((ty & 31) << 5) + ((tx & 32) << 5));
}

static void release(int pool, u32 tile)
{
    Pool *P = &pools[pool];
    u16 slot = slot_of[pool][tile];
    if (--refs[pool][slot] == 0) {
        slot_of[pool][tile] = 0;
        free_slots[pool][P->free_n++] = slot;
    }
}

static u16 acquire(int pool, u32 tile)
{
    Pool *P = &pools[pool];
    u16 slot = slot_of[pool][tile];
    if (slot == 0) {
        if (P->free_n == 0 || n_uploads == MAX_UPLOADS)
            fail(0x7C00);          /* blue: tile cache full (more tiles in view than slots) */
        slot = free_slots[pool][--P->free_n];
        slot_of[pool][tile] = slot;
        uploads[n_uploads].dst = P->vram + slot * 32u;
        uploads[n_uploads].src = P->tiles + tile * 32u;
        n_uploads++;
    }
    refs[pool][slot]++;
    return slot;
}

/* Put course map entry `e` (0 = empty) at ring position i of layer li. */
static void set_entry(int li, u32 i, u32 e)
{
    Layer *L = &layers[li];
    int pool = L->rec->pool;
    u32 old = ring_src[li][i] & 0xFFFF, tile = e & 0xFFFF;
    if (old == tile) {
        ring_src[li][i] = e;
        if (tile)
            ring_hw[li][i] = (u16)((ring_hw[li][i] & 1023) | ((e >> 6) & 0x0C00) | ((e >> 8) & 0xF000));
        return;
    }
    if (old)
        release(pool, old);
    ring_src[li][i] = e;
    if (tile) {
        u16 slot = acquire(pool, tile);
        /* hardware entry: bits 0-9 tile, 10 H flip, 11 V flip, 12-15 palette */
        ring_hw[li][i] = (u16)(slot | ((e >> 6) & 0x0C00) | ((e >> 8) & 0xF000));
    } else {
        ring_hw[li][i] = pools[pool].blank;
    }
}

static inline u32 map_entry(const Layer *L, s32 tx, s32 ty)
{
    if (tx < 0 || ty < 0 || tx >= L->rec->w || ty >= L->rec->h)
        return 0;
    return L->map[ty * L->rec->w + tx];
}

static void put_column(int li, s32 tx, s32 y0, int clear)
{
    s32 y;
    for (y = y0; y < y0 + WIN_H; y++)
        set_entry(li, ring_index(tx, y), clear ? 0 : map_entry(&layers[li], tx, y));
}

static void put_row(int li, s32 ty, s32 x0, int clear)
{
    s32 x;
    for (x = x0; x < x0 + WIN_W; x++)
        set_entry(li, ring_index(x, ty), clear ? 0 : map_entry(&layers[li], x, ty));
}

/* Floor division for a positive divisor. */
static inline s32 fdiv(s32 a, s32 b)
{
    s32 q = a / b;
    return (a % b != 0 && a < 0) ? q - 1 : q;
}

u16 scenery_init(const u8 *base)
{
    const CourseHeader *hdr = (const CourseHeader *)base;
    const u16 *pal;
    u16 dispcnt = 0;
    int i, p;
    if (hdr->magic[0] != 'S' || hdr->magic[1] != 'M' || hdr->magic[2] != '6' || hdr->magic[3] != 'B' ||
        hdr->version != 2 || hdr->nlayers == 0 || hdr->nlayers > 4)
        fail(0x001F);              /* red: no course data appended */
    pools[0].tiles = base + hdr->pool_off[0];
    pools[0].count = hdr->pool_a_n;
    pools[0].vram = VRAM;
    pools[0].blank = 0;
    pools[0].first = 1;
    pools[0].end = 640;
    pools[1].tiles = base + hdr->pool_b_off;
    pools[1].count = hdr->pool_b_n;
    pools[1].vram = VRAM + 0x4000;
    pools[1].blank = 128;
    pools[1].first = 129;
    pools[1].end = 896;
    if (pools[0].count > MAX_TILES || pools[1].count > MAX_TILES)
        fail(0x7C1F);              /* magenta: too many tiles for the tables */
    for (p = 0; p < 2; p++) {
        u32 s;
        for (s = 0; s < pools[p].count; s++)
            slot_of[p][s] = 0;
        for (s = 0; s < 1024; s++)
            refs[p][s] = 0;
        pools[p].free_n = 0;
        for (s = pools[p].end - 1; s >= pools[p].first; s--)
            free_slots[p][pools[p].free_n++] = (u16)s;
        dma3_copy32(pools[p].vram + pools[p].blank * 32u, pools[p].tiles, 8);  /* course tile 0: blank */
    }
    scale_num = hdr->scale_num;
    scale_den = hdr->scale_den;

    /* Palette: 16-bit writes (checklist item 7). */
    pal = (const u16 *)(base + hdr->pal_off);
    for (i = 0; i < 256; i++)
        BG_PALETTE[i] = pal[i];

    nlayers = hdr->nlayers;
    for (i = 0; i < nlayers; i++) {
        const LayerRec *rec = (const LayerRec *)(base + 48 + 32 * i);
        Layer *L = &layers[i];
        u32 k;
        if (rec->bg > 3 || rec->pool > 1)
            fail(0x03E0);          /* green: bad layer record */
        L->rec = rec;
        L->map = (const u32 *)(base + rec->map_off);
        L->valid = 0;
        L->dirty = 0;
        for (k = 0; k < RING_ENTRIES; k++) {
            ring_hw[i][k] = pools[rec->pool].blank;
            ring_src[i][k] = 0;
        }
        /* 4bpp, 64 x 32 tiles (size 1), screen blocks 24/26/28/30 for BG0-3. */
        REG_BGCNT(rec->bg) = (u16)((rec->prio & 3) | ((rec->pool ? 1 : 0) << 2) |
                                   ((24 + 2 * rec->bg) << 8) | (1 << 14));
        dispcnt |= (u16)(0x100 << rec->bg);
    }
    n_uploads = 0;
    return dispcnt;
}

void scenery_update(s32 cam_x, s32 cam_y)
{
    int i;
    for (i = 0; i < nlayers; i++) {
        Layer *L = &layers[i];
        s32 px, py, nx0, ny0, x, y;
        if (L->rec->div == 0) {
            px = L->rec->ox - 120;
            py = L->rec->oy - 80;
        } else {
            s32 d = (s32)(scale_den * L->rec->div);
            px = L->rec->ox + fdiv(cam_x * (s32)scale_num, d) - 120;
            py = L->rec->oy + fdiv(cam_y * (s32)scale_num, d) - 80;
        }
        L->hofs = (u16)(px & 511);
        L->vofs = (u16)(py & 511);
        nx0 = px >> 3;             /* arithmetic shift: floor */
        ny0 = py >> 3;
        if (!L->valid || nx0 - L->x0 >= WIN_W || L->x0 - nx0 >= WIN_W ||
            ny0 - L->y0 >= WIN_H || L->y0 - ny0 >= WIN_H) {
            if (L->valid)
                for (y = L->y0; y < L->y0 + WIN_H; y++)
                    put_row(i, y, L->x0, 1);
            for (y = ny0; y < ny0 + WIN_H; y++)
                put_row(i, y, nx0, 0);
            L->valid = 1;
            L->dirty = 1;
        } else if (nx0 != L->x0 || ny0 != L->y0) {
            /* Clear what leaves the window first, so its slots can be reused. */
            for (x = L->x0; x < L->x0 + WIN_W; x++)
                if (x < nx0 || x >= nx0 + WIN_W)
                    put_column(i, x, L->y0, 1);
            for (y = L->y0; y < L->y0 + WIN_H; y++)
                if (y < ny0 || y >= ny0 + WIN_H)
                    put_row(i, y, L->x0, 1);
            for (x = nx0; x < nx0 + WIN_W; x++)
                if (x < L->x0 || x >= L->x0 + WIN_W)
                    put_column(i, x, ny0, 0);
            for (y = ny0; y < ny0 + WIN_H; y++)
                if (y < L->y0 || y >= L->y0 + WIN_H)
                    put_row(i, y, nx0, 0);
            L->dirty = 1;
        }
        L->x0 = nx0;
        L->y0 = ny0;
    }
}

void scenery_present(void)
{
    u32 k;
    int i;
    for (k = 0; k < n_uploads; k++)
        dma3_copy32(uploads[k].dst, uploads[k].src, 8);
    n_uploads = 0;
    for (i = 0; i < nlayers; i++) {
        Layer *L = &layers[i];
        u8 bg = L->rec->bg;
        if (L->dirty) {
            dma3_copy32(VRAM + 0xC000 + bg * 0x1000, ring_hw[i], RING_ENTRIES / 2);
            L->dirty = 0;
        }
        REG_BGHOFS(bg) = L->hofs;
        REG_BGVOFS(bg) = L->vofs;
    }
}
