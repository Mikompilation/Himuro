# Startup code: clear the bss, set up the main thread and the heap, then call main(argc, argv)

.set noat
.set noreorder

.text
.align 3

    nop
    nop

.align 3
.globl _start
.ent _start
_start:
    lui         $v0, %hi(_fbss)
    lui         $v1, %hi(_end)
    addiu       $v0, $v0, %lo(_fbss)
    addiu       $v1, $v1, %lo(_end)

zerobss:
    sq          $zero, 0x0($v0)
.ifdef BUILD_EU_VERSION
    nop
    sltu        $at, $v0, $v1
.else
    sltu        $at, $v0, $v1
    nop
.endif
    nop
    nop
    bnez        $at, zerobss
     addiu      $v0, $v0, 0x10

    # SetupThread(_gp, _stack, _stack_size, _args, _root)
    lui         $a0, %hi(_gp)
    lui         $a1, %hi(_stack)
    lui         $a2, %hi(_stack_size)
    lui         $a3, %hi(_args)
    lui         $t0, %hi(_root)
    addiu       $a0, $a0, %lo(_gp)
    addiu       $a1, $a1, %lo(_stack)
    addiu       $a2, $a2, %lo(_stack_size)
    addiu       $a3, $a3, %lo(_args)
    addiu       $t0, $t0, %lo(_root)
    daddu       $gp, $a0, $zero
    addiu       $v1, $zero, 0x3C
    syscall
    daddu       $sp, $v0, $zero

    # SetupHeap(_end, _heap_size)
    lui         $a0, %hi(_end)
    lui         $a1, %hi(_heap_size)
    addiu       $a0, $a0, %lo(_end)
    addiu       $a1, $a1, %lo(_heap_size)
    addiu       $v1, $zero, 0x3D
    syscall

    jal         _InitSys
     nop
    jal         FlushCache
     daddu      $a0, $zero, $zero
    ei

    lui         $v0, %hi(_args)
    addiu       $v0, $v0, %lo(_args)
    lw          $a0, 0x0($v0)
    jal         main
     addiu      $a1, $v0, 0x4
    j           Exit
     daddu      $a0, $v0, $zero
.end _start

.align 3
.globl _exit
.ent _exit
_exit:
    j           Exit
     daddu      $a0, $zero, $zero
.end _exit

.align 3
.ent _root
_root:
    # ExitThread()
    addiu       $v1, $zero, 0x23
    syscall
.end _root

# filled by SetupThread: argc, argv[16] and the strings
.bss
.align 6
_args:
    .space 4 + 4 * 16 + 256
