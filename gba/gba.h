/* GBA registers and helpers shared by the test build's modules. */
#ifndef SM63_GBA_H
#define SM63_GBA_H

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed short s16;
typedef signed int s32;

#define REG16(a) (*(volatile u16 *)(a))
#define REG32(a) (*(volatile u32 *)(a))

#define REG_DISPCNT   REG16(0x04000000)
#define REG_DISPSTAT  REG16(0x04000004)
#define REG_VCOUNT    REG16(0x04000006)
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

#define BG_PALETTE  ((volatile u16 *)0x05000000)
#define OBJ_PALETTE ((volatile u16 *)0x05000200)
#define VRAM        0x06000000u
#define OBJ_VRAM    0x06010000u
#define OAM         ((volatile u16 *)0x07000000)

#define KEY_A      (1 << 0)
#define KEY_B      (1 << 1)
#define KEY_SELECT (1 << 2)
#define KEY_START  (1 << 3)
#define KEY_RIGHT  (1 << 4)
#define KEY_LEFT   (1 << 5)
#define KEY_UP     (1 << 6)
#define KEY_DOWN   (1 << 7)
#define KEY_R      (1 << 8)
#define KEY_L      (1 << 9)

#define EWRAM_BSS __attribute__((section(".ewram_bss")))
#define IWRAM_ARM __attribute__((section(".iwram"), target("arm"), noinline))

/* Checklist item 7: ROM is only read by DMA3. Word copy; both addresses 4-aligned. */
static inline void dma3_copy32(u32 dst, const void *src, u32 words)
{
    REG_DMA3SAD = (u32)src;
    REG_DMA3DAD = dst;
    REG_DMA3CNT = words | (0x8400u << 16); /* enable, 32-bit, increment both */
    (void)REG_DMA3CNT;
}

void fail(u16 colour);

#ifdef PROFILE
void profile_start(void);         /* profile.c */
void profile_sample(void);
#endif

extern volatile u32 vblank_count;  /* VBlank interrupts so far (main.c) */

/* BIOS VBlankIntrWait (needs the VBlank IRQ enabled and acknowledged in BIOS_IF). Thumb SWI. */
static inline void vblank_intr_wait(void)
{
    __asm__ volatile("swi 0x05" ::: "r0", "r1", "r2", "r3", "memory");
}

#endif
