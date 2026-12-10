/* Sampling profiler for debug builds (-DPROFILE; tools/gba/profile.py reads the result).
 *
 * Timer 0 interrupts every 1,024 cycles. The BIOS interrupt dispatcher saves r0-r3, r12 and lr
 * on the IRQ stack (top 0x03007FA0, set in crt0.S), so the interrupted address is the saved lr
 * minus 4, at 0x03007F9C. When that address is in IWRAM (libgcc's arithmetic routines, see
 * gba.ld), the caller's address is taken from the interrupted mode's lr instead, so the time
 * spent in soft-float lands on the engine code that called it. Samples while the CPU waits in
 * VBlankIntrWait show up as BIOS addresses (idle time).
 */
#include "gba.h"

#ifdef PROFILE
#define PROF_MAX 16384
u32 prof_buf[PROF_MAX] EWRAM_BSS;
volatile u32 prof_n EWRAM_BSS;

#define REG_TM0CNT_L REG16(0x04000100)
#define REG_TM0CNT_H REG16(0x04000102)

void profile_start(void)
{
    prof_n = 0;
    REG_TM0CNT_H = 0;
    REG_TM0CNT_L = (u16)(65536 - 1024);
    REG_TM0CNT_H = 0x00C0;            /* enable, IRQ, 1 cycle */
    REG_IE |= 1 << 3;
}

IWRAM_ARM void profile_sample(void)
{
    u32 pc = *(volatile u32 *)0x03007F9C - 4, lr;
    if ((pc >> 24) == 0x03) {
        /* read lr of system/user mode (the program runs in system mode) */
        __asm__ volatile("mrs r2, cpsr\n\t"
                         "orr r3, r2, #0x1F\n\t"
                         "msr cpsr_c, r3\n\t"
                         "mov %0, lr\n\t"
                         "msr cpsr_c, r2"
                         : "=r"(lr) : : "r2", "r3");
        pc = lr | 0x80000000u;        /* mark: caller of an IWRAM routine */
    }
    prof_buf[prof_n++ & (PROF_MAX - 1)] = pc;   /* ring: holds the last PROF_MAX samples */
}
#endif
