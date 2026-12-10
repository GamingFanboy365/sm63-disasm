/* SM63 GBA test build: one course's scenery, scrolled with the D-pad.
 *
 * Not the game yet: no Mario, no collision, no objects. It shows whether the art converter's
 * output (tools/gba/mkcourse.py, built from your own SWF) looks right on GBA hardware and
 * whether streaming maps and tiles (gba/scenery.c) keeps up.
 *
 * D-pad moves the camera 4 game pixels a frame, 12 with B held. The level origin is at the
 * screen centre when the camera is at (0, 0), as in the converter's preview.py.
 *
 * Hardware checklist (docs/port/GBA-HARDWARE-CHECKLIST.md): items 2 (HardwareReset), 3 (the
 * safe ROM timing only; there is no fast-timing test yet, so the fast timing is never set),
 * 4 (no saves, so no save marker), 6 (irq_handler), 7 (16/32-bit video writes, DMA3 only,
 * changes in VBlank) and 8 (no unaligned accesses: all asset offsets are 4-aligned).
 */
#include "gba.h"
#include "scenery.h"
#include "demo.h"
#include "sprites.h"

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
volatile u32 vblank_count;

IWRAM_ARM void irq_handler(void)
{
    u16 f = REG_IF & REG_IE;
    REG_IF = f;
    BIOS_IF |= f;
    if (f & 1)
        vblank_count++;
#ifdef PROFILE
    if (f & (1 << 3))
        profile_sample();
#endif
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
    REG_WAITCNT = 0x0003;           /* checklist item 3: ROM 4/2, SRAM 8, no prefetch; main()
                                       switches to the fast timing only if cart_timing() passes */
}

extern const u8 __rom_end[];

/* Checklist item 3: the fast cartridge timing (ROM 3/1 wait states with prefetch, as retail
 * games use) only after testing it. Everything here runs from IWRAM, so a cart that can't keep
 * up only returns wrong data to the checksum and can't crash the test. The program is summed at
 * the safe timing, then four more times at the fast timing; any difference, or Select held at
 * power-on, keeps the safe timing. Build with -DCART_TIMING_TEST_FAIL to act as a failing cart.
 * Returns the WAITCNT value in use. */
#define WAITCNT_SAFE 0x0003         /* ROM 4/2, SRAM 8, no prefetch */
#define WAITCNT_FAST 0x4317         /* ROM 3/1, SRAM 8, prefetch on */

IWRAM_ARM static u32 rom_sum(const volatile u32 *p, u32 words)
{
    u32 s = 0, i;
    for (i = 0; i < words; i++)
        s = (s << 1 | s >> 31) ^ p[i];
    return s;
}

IWRAM_ARM u16 cart_timing(void)
{
    const volatile u32 *rom = (const volatile u32 *)0x08000000;
    u32 words = ((u32)__rom_end - 0x08000000u) / 4, ref;
    int i;
    REG_WAITCNT = WAITCNT_SAFE;
    if (!(REG_KEYINPUT & KEY_SELECT))
        return WAITCNT_SAFE;       /* the player asked for the safe timing */
    ref = rom_sum(rom, words);
    REG_WAITCNT = WAITCNT_FAST;
    for (i = 0; i < 4; i++) {
        u32 s = rom_sum(rom, words);
#ifdef CART_TIMING_TEST_FAIL
        s ^= 1;
#endif
        if (s != ref) {
            REG_WAITCNT = WAITCNT_SAFE;
            return WAITCNT_SAFE;
        }
    }
    return WAITCNT_FAST;
}

/* The data pack mkrom.py appends at the next 256-byte boundary after the program. Returns the
 * file whose 4-character tag is `tag`, or 0. */
static const u8 *find_data(const char *tag)
{
    const u8 *pack = (const u8 *)(((u32)__rom_end + 255) & ~255u);
    const u32 *dir = (const u32 *)pack;
    u32 i, n;
    if (pack[0] != 'S' || pack[1] != 'M' || pack[2] != '6' || pack[3] != 'P')
        return 0;
    n = dir[1];
    for (i = 0; i < n; i++) {
        const u8 *f = pack + dir[2 + 2 * i];
        if (f[0] == tag[0] && f[1] == tag[1] && f[2] == tag[2] && f[3] == tag[3])
            return f;
    }
    return 0;
}

/* Stops with a plain backdrop colour, for errors found before anything can be shown. */
void fail(u16 colour)
{
    BG_PALETTE[0] = colour;
    REG_DISPCNT = 0;
    for (;;)
        ;
}

int main(void)
{
    u16 dispcnt;
    s32 cam_x = 0, cam_y = 0;
    int play;

    hardware_reset();
    demo_waitcnt = cart_timing();
    if (!find_data("SM6B"))
        fail(0x001F);              /* red: no course data appended */
    dispcnt = scenery_init(find_data("SM6B"));
    /* With Mario's sprites and the collision masks in the pack, play the course; without
     * them, the scenery viewer (D-pad scrolls; tools/gba/scrolltest.py checks it). */
    play = find_data("SM6S") && find_data("SM6C");
    if (play) {
        demo_init(find_data("SM6S"), find_data("SM6C"));
        dispcnt |= (1 << 12) | (1 << 6);   /* OBJ on, 1D tile mapping */
    } else
        scenery_update(cam_x, cam_y);
    scenery_present();
    if (play)
        sprites_present();

    /* Checklist item 6: handler first, then VBlank IRQ in DISPSTAT, IE, and IME last. */
    BIOS_IRQ_HANDLER = (u32)irq_handler;
    REG_DISPSTAT = 1 << 3;
    REG_IE = 1;
    REG_IME = 1;

    vblank_intr_wait();
    REG_DISPCNT = dispcnt;          /* mode 0, forced blank off */
    if (play)
        demo_run();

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
        scenery_update(cam_x, cam_y);
        vblank_intr_wait();
        scenery_present();
    }
}
