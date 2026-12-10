@ Start-up code for the SM63 GBA test build (checklist items 1, 2 and 5).
@
@ The header fields below are placeholders: tools/gba/mkrom.py writes the boot logo, 0x96 and
@ the complement check into the final file, so check that file, not this one.

    .section .header, "ax"
    .arm
    .align 2
    .global _start
_start:
    b       reset                       @ 0x00 entry point: ARM branch
    .fill   156, 1, 0                   @ 0x04 boot logo, written by mkrom.py
    .ascii  "SM63 TEST\0\0\0"           @ 0xA0 title, 12 bytes, uppercase
    .ascii  "ZSMT"                      @ 0xAC game code
    .ascii  "00"                        @ 0xB0 maker code
    .byte   0x96                        @ 0xB2 fixed value
    .byte   0x00                        @ 0xB3 unit code
    .byte   0x00                        @ 0xB4 device type
    .fill   7, 1, 0                     @ 0xB5 reserved
    .byte   0x00                        @ 0xBC version
    .byte   0x00                        @ 0xBD complement check, written by mkrom.py
    .fill   2, 1, 0                     @ 0xBE reserved

    .section .text.start, "ax"
    .arm
    .align 2
reset:
    @ Interrupts off first: a flash cart's menu may have left them on.
    mov     r0, #0x04000000
    mov     r1, #0
    add     r2, r0, #0x200
    strh    r1, [r2, #8]                @ IME = 0

    @ Own stacks for IRQ, supervisor (BIOS calls) and system modes.
    msr     cpsr_c, #0xD2               @ IRQ mode, IRQ and FIQ masked
    ldr     sp, =0x03007FA0
    msr     cpsr_c, #0xD3               @ supervisor mode
    ldr     sp, =0x03007FE0
    msr     cpsr_c, #0x1F               @ system mode, CPU interrupts unmasked (IME still 0)
    ldr     sp, =0x03007F00

    @ Copy IWRAM code and initialised data from ROM.
    ldr     r0, =__iwram_lma
    ldr     r1, =__iwram_start
    ldr     r2, =__iwram_end
1:  cmp     r1, r2
    ldrlo   r3, [r0], #4
    strlo   r3, [r1], #4
    blo     1b

    @ Zero bss in IWRAM and EWRAM: nothing is assumed to start at zero.
    mov     r3, #0
    ldr     r1, =__bss_start
    ldr     r2, =__bss_end
2:  cmp     r1, r2
    strlo   r3, [r1], #4
    blo     2b
    ldr     r1, =__ewram_bss_start
    ldr     r2, =__ewram_bss_end
3:  cmp     r1, r2
    strlo   r3, [r1], #4
    blo     3b

    ldr     r0, =main
    mov     lr, pc
    bx      r0
4:  b       4b

    .pool
