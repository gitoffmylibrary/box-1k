# BOX 32. 16-bit real mode, VGA, origin 0100h. Run in the disposable VM.
.intel_syntax noprefix
.code16
.text
start:
 mov al,0x13             # requires AH = 0 at entry
 int 0x10
 cli                     # interrupts would push over the instruction stream
 .byte 0xbc              # mov sp, offset halt
 .short 0x100+halt-start
 pop ds                  # F4 9F at the tail is the word 9FF4h
 pop cx                  # little-endian unsigned point count
next:
 pop bx                  # BL = Z, BH = palette index
 pop ax                  # Y
 idiv bl
 cbw
 imul di,ax,320
 pop ax                  # X
 idiv bl
 cbw
 xchg ax,bx              # BX = projected X, AH = palette index
 mov [bx+di+32352],ah    # 9FF4:7E60 = A000:7DA0, center of the screen
 loop next
halt:
 hlt                     # shared byte F4, also the low byte of DS
 .byte 0x9f              # high byte of DS, counted in full
model:
