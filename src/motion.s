# BOX / MOTION    x86-64 Mach-O
# The .text section is the complete executable. Supply one binary shot
# on stdin. No arguments renders a sequence. Any argument exports STL.
.intel_syntax noprefix
.text

# A Mach-O header with three load commands. The first segment guards
# the low 4 GiB. The second maps the file read-only and executable.
# The last command gives the initial thread state and entry address.
base:
.long 0xfeedfacf,0x1000007,3,2,3,328,1,0
.long 0x19,72
.asciz "__PAGEZERO"
.space 5
.quad 0,0x100000000,0,0
.long 0,0,0,0
.long 0x19,72
.asciz "__TEXT"
.space 9
.quad 0x100000000,4096,0,finish-base
.long 5,5,0,0
.long 5,184,4,42

# Reuse the initial register slots. The header holds constants and the
# topology of a box. No external code or resources are loaded.
background:
ones: .float 1,1,1,1
four: .float 1440,1440,1440,1440
dim: .float 0.48,0.48,0.48,0.48
.float 0
farval: .float 1.0e+20
.quad 0

# Two outward-facing triangles per side. Low three bits select the
# upper X, Y and Z bounds independently. In each first byte bits 5..6
# select the normal axis and bit 7 is its sign. In each last byte,
# bit 3 ends a triangle and bit 4 ends a box.
indices:
.byte 128,4,14,128,6,10
.byte 1,3,15,1,7,13
.byte 160,1,13,160,5,12
.byte 34,6,15,34,7,11
.byte 192,2,11,192,3,9
.byte 68,5,15,68,7,22
ppm: .ascii "P6\n720 1280\n255\n"
epsilon: .float 0.999999
scale: .float 1440
.scaleEnd:
.space 128-(.scaleEnd-background)
.quad 0x100000000+start-base
.space 32

# The input comprises a header and animated four-lane vectors.
# R12D is frame time. Re-evaluate every channel before tracing a frame.
start:
    sub rsp,0x600000
    mov rbp,rsp
    lea rsi,[rbp+0x400000]
    xor edi,edi
    mov edx,0x100000
    mov eax,0x2000003
    syscall
    cmp eax,192
    jb error
    lea r10,[rsi+rax]
    mov r12d,[rsi]


    lea r15,[rsi+16]
frame:
    mov rsi,r15
    lea rbx,[rbp+0x500080]
    lea rdi,[rbx-128]
vector:
    movaps xmm0,[rsi]
    mov ecx,[rsi+12]
    add rsi,16
    jrcxz store
# Each channel adds A sin(clamp((frame-midpoint)*rate, low, high)).
# Bounded sine segments give eased keys. Wide limits give oscillation.
term:
    cvtsi2ss xmm1,r12d
    subss xmm1,[rsi]
    mulss xmm1,[rsi+4]
    maxss xmm1,[rsi+8]
    minss xmm1,[rsi+12]
    movaps [rdi],xmm1
    fld dword ptr [rdi]
    fsin
    fstp dword ptr [rdi]
    movaps xmm1,[rdi]
    shufps xmm1,xmm1,0
    mulps xmm1,[rsi+16]
    addps xmm0,xmm1
    add rsi,32
    loop term
store:
    movaps [rdi],xmm0
    add rdi,16
    cmp rsi,r10
    jb vector
    mov r9,rdi
    push rbp
    pop rdi
    push rbx
    pop rsi
    cmp qword ptr [rbp+0x600000],1
    je render
    add rdi,84

# Read the sign and axis from the first index. Emit one signed unit
# component by setting the IEEE 754 sign and exponent bits.
box:
    lea rbx,[rip+indices]
face:
    movsx eax,byte ptr [rbx]
    cdq
    shr al,3
    and eax,12
    shl edx,31
    or edx,0x3f800000
    mov [rdi+rax],edx
    scasd
    scasd
    scasd
    inc dword ptr [rbp+80]

# Select lower or upper bound for each coordinate, then restore RSI
# to the start of the box. Attribute bytes are left at zero.
vert:
    mov al,[rbx]
    inc rbx
    push 3
    pop rcx
axis:
    shr al,1
    jnc low
    add rsi,16
    movsd
    sub rsi,16
    jmp advanced
low:
    movsd
advanced:
    loop axis
    sub rsi,12
    test al,3
    jz vert
    scasw
    cmp al,1
    je face
    add rsi,48
    cmp rsi,r9
    jb box
    mov [r15-12],r12d
    jmp write

# Write a binary PPM header. Sample odd coordinates on a grid
# with two samples along each axis.
render:
    lea rsi,[rip+ppm]
    push 16
    pop rcx
    rep movsb
    mov edx,-2559
row:
    mov ecx,-1439
pixel:
    xorps xmm10,xmm10

# D = 1440 * forward + x * right + y * down.
# XMM8 is the eye, XMM5 is D, XMM3 is inverse D and XMM6 is color.
# EAX distinguishes a primary ray (0) from a shadow ray (1).
sample:
    cvtsi2ss xmm5,ecx
    shufps xmm5,xmm5,0
    mulps xmm5,[rbx-96]
    cvtsi2ss xmm0,edx
    shufps xmm0,xmm0,0
    movaps xmm6,xmm0
    mulps xmm6,[rbx-48]
    addps xmm6,[rbx-64]
    mulps xmm0,[rbx-80]
    addps xmm5,xmm0
    movaps xmm0,[rip+four]
    mulps xmm0,[rbx-112]
    addps xmm5,xmm0
    movaps xmm8,[rbx-128]
    movaps xmm3,[rip+ones]
    divps xmm3,xmm5
    xor eax,eax
trace:
    mov rsi,rbx
    movss xmm7,[rip+farval]
    xor r8d,r8d

# Intersect XYZ slabs at once. Entry is the largest near value
# and exit is the smallest far value. Reject nonpositive entries,
# hits behind an earlier surface, and disjoint intervals.
scan:
    movaps xmm0,[rsi]
    subps xmm0,xmm8
    mulps xmm0,xmm3
    movaps xmm1,[rsi+16]
    subps xmm1,xmm8
    mulps xmm1,xmm3
    movaps xmm2,xmm0
    minps xmm2,xmm1
    maxps xmm1,xmm0
    movshdup xmm0,xmm2
    maxss xmm0,xmm2
    movhlps xmm4,xmm2
    maxss xmm0,xmm4
    comiss xmm0,xmm7
    jae skip
    xorps xmm4,xmm4
    comiss xmm0,xmm4
    jbe skip
    movshdup xmm4,xmm1
    minss xmm4,xmm1
    movhlps xmm1,xmm1
    minss xmm1,xmm4
    comiss xmm0,xmm1
    ja skip
    test eax,eax
    jnz dark

# Remember the closest entry distance, per-axis near values and
# box pointer. An occluded shadow ray can return immediately.
    movaps xmm7,xmm0
    movaps xmm9,xmm2
    mov r8,rsi
skip:
    add rsi,48
    cmp rsi,r9
    jb scan
    test r8,r8
    jz done

# Compare the near distances to the winning distance to find the
# face. Shade by axis and trace toward the light from just in
# front of the hit. A miss on this second pass keeps that color.
    shufps xmm7,xmm7,0
    cmpeqps xmm9,xmm7
    movaps xmm6,[r8+32]
    andps xmm9,[rbx-16]
    haddps xmm9,xmm9
    haddps xmm9,xmm9
    mulps xmm6,xmm9
    mulss xmm7,[rip+epsilon]
    shufps xmm7,xmm7,0
    mulps xmm5,xmm7
    addps xmm8,xmm5
    rcpps xmm3,[rbx-32]
    inc eax
    jmp trace
dark:
    mulps xmm6,[rip+dim]

# Sum four weighted samples. Toggle bit 1 of X then Y to visit
# the four sample locations within the pixel. Pack RGB and advance
# three bytes so the next write overwrites an unused fourth byte.
done:
    addps xmm10,xmm6
    btc ecx,1
    jnc sample
    btc edx,1
    jnc sample
    cvtps2dq xmm6,xmm10
    packusdw xmm6,xmm6
    packuswb xmm6,xmm6
    movd eax,xmm6
    stosd
    dec rdi
    add ecx,4
    cmp ecx,1441
    jne pixel
    add edx,4
    cmp dh,10
    jne row

# Send the finished buffer to standard output and exit.
# The only system calls in this file are read, write and exit.
write:
    mov rdx,rdi
    sub rdx,rbp
    mov rsi,rbp
    push 1
    pop rdi
    mov eax,0x2000004
    syscall
    jc error
    inc r12d
    cmp r12d,[r15-12]
    jl frame
    xor edi,edi
    jmp exit
error:
    push 1
    pop rdi
exit:
    mov eax,0x2000001
    syscall
finish:
