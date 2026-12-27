/* Linker script of the standalone build: sections are placed one after the other, so they can grow. */

OUTPUT_ARCH(mips)
ENTRY(_start)

/* The game loads its files at fixed addresses starting from here (see MC_WORK_ADDRESS) */
_memory_limit = 0x420000;

/* _stack is set in make/standalone.mk, as it depends on the region */
_stack_size = 0x100000;
_heap_size = 0xffffffff;

PHDRS
{
    main PT_LOAD FLAGS(7);
}

SECTIONS
{
    .text 0x100000 :
    {
        *crt0.o(.text)
        *(.text)
    } :main

    .vutext : { *(.vutext) } :main

    .data ALIGN(128) : { *(.data) } :main
    .rodata ALIGN(128) : { *(.rodata) } :main

    .lit4 ALIGN(128) :
    {
        /* small data (from .lit4 to .sbss) must stay within 64 KB, as it's accessed through $gp */
        _gp = . + 0x7ff0;
        *(.lit4)
    } :main

    .sdata ALIGN(128) : { *(.sdata) } :main

    .sbss ALIGN(128) (NOLOAD) :
    {
        _fbss = .;
        *(.sbss .scommon)
    } :main

    .bss ALIGN(128) (NOLOAD) :
    {
        *(.bss COMMON)
        . = ALIGN(16);
        _end = .;
        end = .;
    } :main

    ASSERT(_end <= _memory_limit, "The game is too big: it overlaps the memory where it loads its files")

    /DISCARD/ : { *(*) }
}
