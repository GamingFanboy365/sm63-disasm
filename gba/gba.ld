/* Linker script for the SM63 GBA test build.
 *
 * ROM code is Thumb; IWRAM holds the interrupt handler, libgcc's arithmetic routines and
 * initialised data, copied there by crt0.S. The course data (tools/gba/mkcourse.py output, built from your own SWF) is appended
 * by tools/gba/mkrom.py after the program, at the next 256-byte boundary past __rom_end.
 *
 * Checklist item 5: the build fails if IWRAM code, data and bss pass 0x03007500, which leaves
 * 2.5 KB under the user stack top (0x03007F00) for the stacks.
 */
OUTPUT_FORMAT("elf32-littlearm")
OUTPUT_ARCH(arm)
ENTRY(_start)

MEMORY
{
    rom   (rx)  : ORIGIN = 0x08000000, LENGTH = 32M
    ewram (rwx) : ORIGIN = 0x02000000, LENGTH = 256K
    iwram (rwx) : ORIGIN = 0x03000000, LENGTH = 32K
}

SECTIONS
{
    .text :
    {
        KEEP(*(.header))
        *(.text.start)
        *(EXCLUDE_FILE(*libgcc.a:*) .text EXCLUDE_FILE(*libgcc.a:*) .text.*)
        *(.rodata .rodata.*)
        . = ALIGN(4);
    } > rom

    .iwram :
    {
        __iwram_start = .;
        *(.iwram .iwram.*)
        /* libgcc's soft-float and division routines: the engine (player.c) does all its
         * arithmetic in doubles, as the original does, and these run several times faster
         * from IWRAM (32-bit, no wait states) than from the cartridge. */
        *libgcc.a:*(.text .text.*)
        *(.data .data.*)
        . = ALIGN(4);
        __iwram_end = .;
    } > iwram AT> rom
    __iwram_lma = LOADADDR(.iwram);
    __rom_end = LOADADDR(.iwram) + SIZEOF(.iwram);

    .bss (NOLOAD) :
    {
        __bss_start = .;
        *(.bss .bss.*)
        *(COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > iwram

    .ewram_bss (NOLOAD) :
    {
        __ewram_bss_start = .;
        *(.ewram_bss .ewram_bss.*)
        . = ALIGN(4);
        __ewram_bss_end = .;
    } > ewram

    ASSERT(__bss_end <= 0x03007500, "IWRAM code, data and bss pass 0x03007500 (checklist item 5)")

    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }
}
