# Test harness only. Load 127 sectors from HDD via BIOS extended read.
.intel_syntax noprefix
.code16
.text
base:
 cli
 xor ax,ax
 mov ss,ax
 mov sp,0x7c00
 mov ds,ax
 sti
 cld
 .byte 0xbe
 .short 0x7c00+packet-base
 mov ah,0x42
 int 0x13
 jc bad
 cli
 mov ax,0x1000
 mov ds,ax
 mov es,ax
 mov ss,ax
 mov sp,0xfffe
 mov word ptr [0xfffe],0
 mov word ptr [0],0xebfa   # scratch bytes below renderer origin
 mov byte ptr [2],0xfe
 cld
 xor ax,ax               # variant entry contract: clear AX, no drawing
 sti
 .byte 0xea
 .short 0x0100,0x1000
bad:
 jmp bad
.balign 4
packet:
 .byte 16,0
 .short 127,0x100,0x1000
 .quad 1
.org 510
.short 0xaa55
