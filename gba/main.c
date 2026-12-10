/* SM63 GBA test build: one course's scenery at scale 1/2, scrolled with the D-pad.
 *
 * Not the game: there is no Mario, no collision and no objects. It shows whether the art
 * converter's output (tools/gba/mkcourse.py, built from your own SWF) looks right on GBA
 * hardware and whether streaming the maps through 64x32 ring buffers keeps up.
 *
 * D-pad moves the camera 4 game pixels a frame, 12 with B held. The level origin is at the
 * screen centre when the camera is at (0, 0), as in the converter's preview.py.
 *
 * Hardware checklist (docs/port/GBA-HARDWARE-CHECKLIST.md): items 2 (HardwareReset), 3 (the
 * safe ROM timing only; there is no fast-timing test yet, so the fast timing is never set),
 * 4 (no saves, so no save marker), 6 (irq_handler), 7 (16/32-bit video writes, DMA3 only,
 * changes in VBlank) and 8 (no unaligned accesses: all asset offsets are 4-aligned).
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed int s32;

#define REG16(a) (*(volatile u16 *)(a))
#define REG32(a) (*(volatile u32 *)(a))

#define REG_DISPCNT   REG16(0x04000000)
#define REG_DISPSTAT  REG16(0x04000004)
#define REG_BGCNT(n)  REG16(0x04000008 + 2 * (n))
#define REG_BGHOFS(n) REG16(0x04000010 + 4 * (n))
#define REG_BGVOFS(n) REG16(0x04000012 + 4 * (n))
#define REG_KEYINPUT  REG16(0x04000130)
#define REG_IE        REG16(0x04000200)
#define REG_IF        REG16(0x04000202)
#define REG_WAITCNT   REG16(0x04000204)
#define REG_IME       REG16(0x04000208)
#define REG_DMA3SAD   REG32(0x040000D4)
#define REG_DMA3DAD   REG32(0x040000D8)
#define REG_DMA3CNT   REG32(0x040000DC)
#define BIOS_IF       (*(volatile u16 *)0x03007FF8)
#define BIOS_IRQ_HANDLER (*(volatile u32 *)0x03007FFC)

#define BG_PALETTE ((volatile u16 *)0x05000000)
#define VRAM       0x06000000u

#define KEY_B     (1 << 1)
#define KEY_RIGHT (1 << 4)
#define KEY_LEFT  (1 << 5)
#define KEY_UP    (1 << 6)
#define KEY_DOWN  (1 << 7)

#define EWRAM_BSS __attribute__((section(".ewram_bss")))
#define IWRAM_ARM __attribute__((section(".iwram"), target("arm"), noinline))

/* The compiler may emit calls to these for struct copies and clears; there is no C library. */
void *memset(void *d, int c, unsigned n)
{
    u8 *p = d;
    while (n--)
        *p++ = (u8)c;
    return d;
}

void *memcpy(void *d, const void *s, unsigned n)
{
    u8 *p = d;
    const u8 *q = s;
    while (n--)
        *p++ = *q++;
    return d;
}

/* Checklist item 6: acknowledge in IF and in the BIOS flag word, or VBlankIntrWait never
 * returns on hardware. Runs in ARM state from IWRAM; the BIOS saves r0-r3, r12 and lr. */
IWRAM_ARM void irq_handler(void)
{
    u16 f = REG_IF & REG_IE;
    REG_IF = f;
    BIOS_IF |= f;
}

static inline void vblank_intr_wait(void)
{
    __asm__ volatile("swi 0x05" ::: "r0", "r1", "r2", "r3", "memory");
}

/* Checklist item 7: ROM is only read by DMA3. Word copy; both addresses 4-aligned. */
static void dma3_copy32(u32 dst, const void *src, u32 words)
{
    REG_DMA3SAD = (u32)src;
    REG_DMA3DAD = dst;
    REG_DMA3CNT = words | (0x8400u << 16); /* enable, 32-bit, increment both */
    (void)REG_DMA3CNT;
}

/* Checklist item 2: don't trust what a flash cart's menu left behind. */
static void hardware_reset(void)
{
    u32 a;
    REG_IME = 0;
    REG_IE = 0;
    REG_IF = 0xFFFF;
    for (a = 0x040000BA; a <= 0x040000DE; a += 12)
        REG16(a) = 0;               /* DMA0-3 control: stopped */
    for (a = 0x04000102; a <= 0x0400010E; a += 4)
        REG16(a) = 0;               /* timer 0-3 control: stopped */
    REG_DISPCNT = 0x0080;           /* forced blank */
    REG_DISPSTAT = 0;
    for (a = 0x04000008; a < 0x04000010; a += 2)
        REG16(a) = 0;               /* BG0-3 control */
    for (a = 0x04000010; a < 0x04000020; a += 2)
        REG16(a) = 0;               /* BG0-3 scroll */
    for (a = 0x04000020; a < 0x04000040; a += 2)
        REG16(a) = 0;               /* BG2/3 affine */
    REG16(0x04000020) = 0x100;      /* BG2 PA */
    REG16(0x04000026) = 0x100;      /* BG2 PD */
    REG16(0x04000030) = 0x100;      /* BG3 PA */
    REG16(0x04000036) = 0x100;      /* BG3 PD */
    for (a = 0x04000040; a < 0x04000056; a += 2)
        REG16(a) = 0;               /* windows, mosaic, blending */
    REG16(0x04000084) = 0;          /* SOUNDCNT_X: sound off, which also clears the PSG registers */
    REG16(0x04000080) = 0;          /* SOUNDCNT_L */
    REG16(0x04000082) = 0;          /* SOUNDCNT_H */
    REG_WAITCNT = 0x0003;           /* checklist item 3: ROM 4/2, SRAM 8, no prefetch */
}

/* mkcourse.py's file layout; see the docstring there. */
typedef struct {
    char magic[4];
    u16 version, nlayers;
    u32 pal_off;
    u16 backdrop, pad;
    u32 pool_a_off, pool_a_n, pool_b_off, pool_b_n;
} AssetHeader;

typedef struct {
    u8 bg, prio, pool, div;
    s32 ox, oy;
    u16 w, h;
    u32 map_off;
    u8 pad[12];
} LayerRec;

typedef struct {
    const LayerRec *rec;
    const u16 *map;
    s32 x0, y0;           /* tile window now in the ring */
    int valid, dirty;
    u16 hofs, vofs;
} Layer;

#define RING_ENTRIES 2048     /* 64 x 32 map = two screen blocks */
#define WIN_W 32
#define WIN_H 22

static u16 ring[4][RING_ENTRIES] EWRAM_BSS;
static Layer layers[4];
static int nlayers;

extern const u8 __rom_end[];

static const u8 *assets_base(void)
{
    return (const u8 *)(((u32)__rom_end + 255) & ~255u);
}

static inline u32 ring_index(s32 tx, s32 ty)
{
    return (u32)((tx & 31) + ((ty & 31) << 5) + ((tx & 32) << 5));
}

static inline u16 map_entry(const Layer *L, s32 tx, s32 ty)
{
    if (tx < 0 || ty < 0 || tx >= L->rec->w || ty >= L->rec->h)
        return 0;
    return L->map[ty * L->rec->w + tx];
}

static void fill_column(Layer *L, u16 *r, s32 tx, s32 y0)
{
    s32 y;
    for (y = y0; y < y0 + WIN_H; y++)
        r[ring_index(tx, y)] = map_entry(L, tx, y);
}

static void fill_row(Layer *L, u16 *r, s32 ty, s32 x0)
{
    s32 x;
    for (x = x0; x < x0 + WIN_W; x++)
        r[ring_index(x, ty)] = map_entry(L, x, ty);
}

/* Floor division for a positive divisor. */
static inline s32 fdiv(s32 a, s32 b)
{
    s32 q = a / b;
    return (a % b != 0 && a < 0) ? q - 1 : q;
}

/* Work out each layer's scroll and bring its ring up to date (outside VBlank). */
static void update_layers(s32 cam_x, s32 cam_y)
{
    int i;
    for (i = 0; i < nlayers; i++) {
        Layer *L = &layers[i];
        u16 *r = ring[i];
        s32 px, py, nx0, ny0, x, y;
        if (L->rec->div == 0) {
            px = L->rec->ox - 120;
            py = L->rec->oy - 80;
        } else {
            px = L->rec->ox + fdiv(cam_x, 2 * L->rec->div) - 120;
            py = L->rec->oy + fdiv(cam_y, 2 * L->rec->div) - 80;
        }
        L->hofs = (u16)(px & 511);
        L->vofs = (u16)(py & 511);
        nx0 = px >> 3;   /* arithmetic shift: floor */
        ny0 = py >> 3;
        if (!L->valid || nx0 - L->x0 >= WIN_W || L->x0 - nx0 >= WIN_W ||
            ny0 - L->y0 >= WIN_H || L->y0 - ny0 >= WIN_H) {
            for (y = ny0; y < ny0 + WIN_H; y++)
                fill_row(L, r, y, nx0);
            L->valid = 1;
            L->dirty = 1;
        } else if (nx0 != L->x0 || ny0 != L->y0) {
            for (x = nx0; x < nx0 + WIN_W; x++)
                if (x < L->x0 || x >= L->x0 + WIN_W)
                    fill_column(L, r, x, ny0);
            for (y = ny0; y < ny0 + WIN_H; y++)
                if (y < L->y0 || y >= L->y0 + WIN_H)
                    fill_row(L, r, y, nx0);
            L->dirty = 1;
        }
        L->x0 = nx0;
        L->y0 = ny0;
    }
}

/* In VBlank: copy changed rings to VRAM and set the scroll registers. */
static void present_layers(void)
{
    int i;
    for (i = 0; i < nlayers; i++) {
        Layer *L = &layers[i];
        u8 bg = L->rec->bg;
        if (L->dirty) {
            dma3_copy32(VRAM + 0xC000 + bg * 0x1000, ring[i], RING_ENTRIES / 2);
            L->dirty = 0;
        }
        REG_BGHOFS(bg) = L->hofs;
        REG_BGVOFS(bg) = L->vofs;
    }
}

static void fail(u16 colour)
{
    BG_PALETTE[0] = colour;
    REG_DISPCNT = 0;
    for (;;)
        ;
}

int main(void)
{
    const u8 *base;
    const AssetHeader *hdr;
    const u16 *pal;
    u32 pool_a_off, pool_a_n, pool_b_off, pool_b_n;
    u16 dispcnt = 0;
    s32 cam_x = 0, cam_y = 0;
    int i;

    hardware_reset();

    base = assets_base();
    hdr = (const AssetHeader *)base;
    if (hdr->magic[0] != 'S' || hdr->magic[1] != 'M' || hdr->magic[2] != '6' || hdr->magic[3] != 'B' ||
        hdr->version != 1 || hdr->nlayers == 0 || hdr->nlayers > 4)
        fail(0x001F);   /* red: no course data appended */
    pool_a_off = hdr->pool_a_off;
    pool_a_n = hdr->pool_a_n;
    pool_b_off = hdr->pool_b_off;
    pool_b_n = hdr->pool_b_n;
    if (pool_a_n > 1024 || pool_b_n > 512)
        fail(0x7C1F);   /* magenta: tile pools too large for this layout */

    /* Palette: 16-bit writes (checklist item 7). */
    pal = (const u16 *)(base + hdr->pal_off);
    for (i = 0; i < 256; i++)
        BG_PALETTE[i] = pal[i];

    /* Tiles: pool A in character blocks 0-1, pool B in character block 2. */
    if (pool_a_n)
        dma3_copy32(VRAM, base + pool_a_off, pool_a_n * 8);
    if (pool_b_n)
        dma3_copy32(VRAM + 0x8000, base + pool_b_off, pool_b_n * 8);

    nlayers = hdr->nlayers;
    for (i = 0; i < nlayers; i++) {
        const LayerRec *rec = (const LayerRec *)(base + 32 + 32 * i);
        Layer *L = &layers[i];
        if (rec->bg > 3 || rec->pool > 1)
            fail(0x03E0);   /* green: bad layer record */
        L->rec = rec;
        L->map = (const u16 *)(base + rec->map_off);
        L->valid = 0;
        L->dirty = 0;
        /* 4bpp, 64x32 tiles (size 1), screen blocks 24/26/28/30 for BG0-3. */
        REG_BGCNT(rec->bg) = (u16)((rec->prio & 3) | ((rec->pool ? 2 : 0) << 2) |
                                   ((24 + 2 * rec->bg) << 8) | (1 << 14));
        dispcnt |= (u16)(0x100 << rec->bg);
    }

    update_layers(cam_x, cam_y);
    present_layers();

    /* Checklist item 6: handler first, then VBlank IRQ in DISPSTAT, IE, and IME last. */
    BIOS_IRQ_HANDLER = (u32)irq_handler;
    REG_DISPSTAT = 1 << 3;
    REG_IE = 1;
    REG_IME = 1;

    vblank_intr_wait();
    REG_DISPCNT = dispcnt;          /* mode 0, forced blank off */

    for (;;) {
        u16 keys = (u16)~REG_KEYINPUT;
        s32 step = (keys & KEY_B) ? 12 : 4;
        if (keys & KEY_LEFT)
            cam_x -= step;
        if (keys & KEY_RIGHT)
            cam_x += step;
        if (keys & KEY_UP)
            cam_y -= step;
        if (keys & KEY_DOWN)
            cam_y += step;
        update_layers(cam_x, cam_y);
        vblank_intr_wait();
        present_layers();
    }
}
