# BOX • a 1 KiB macOS x86-64 ray tracer and binary STL exporter
# The entire .text section is the executable, including its own header.
# Build and usage instructions are in README.md.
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

# The kernel reads the thread state and we reuse its register slots
# as constant data. Leave RSP zero. The background and face brightness
# already include the 1/4 weight of each subpixel sample. The light
# vector holds reciprocals, with Y also supplying a float 1.
background: .float 56.75,58.75,61.75,0
light: .float 2.8,1,1.7,0
tone: .float 0.1725,0.25,0.2125,0
shadow: .float 0.58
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
ppm: .ascii "P6\n1024 1024\n255\n"
epsilon: .float 0.999999
scale: .float 2048
.scaleEnd:
.space 128-(.scaleEnd-background)
.quad 0x100000000+start-base
.space 32

# Read the argument count, align the stack and reserve 5 MiB.
# RBP is the output buffer. Read one regular file into the next
# 64 KiB after 4 MiB, followed by the array of aligned float triples.
start:
    mov r8,[rsp]
    sub rsp,0x500000
    mov rbp,rsp
    lea rsi,[rbp+0x400000]
    xor edi,edi
    mov edx,65536
    mov eax,0x2000003
    syscall
    dec eax
    cmp eax,65534
    ja error
    lea r9,[rsi+rax+1]
    lea rdi,[rbp+0x410000]
    mov rbx,rdi

# Convert a signed decimal triple to three floats. Keep the minus
# flag over digit accumulation. SCASD advances RDI by four bytes,
# including the padding slot after every third component.
parse:
    push 3
    pop rcx
num:
    xor eax,eax
    cdq
space:
    cmp rsi,r9
    jae end_input
    lodsb
    cmp al,32
    jbe space
    cmp al,45
    pushfq
    jne digit
    lodsb
digit:
    imul edx,edx,10
    sub al,48
    cmp al,9
    ja error
    add edx,eax
    lodsb
    cmp al,48
    jae digit
    cmp al,32
    ja error
    popfq
    jne positive
    neg edx
positive:
    cvtsi2ss xmm0,edx
    movss [rdi],xmm0
    scasd
    loop num
    scasd
    jmp parse
end_input:
    cmp cl,3
    jne error

# The first four vectors are the camera. Require at least one
# 48-byte record following it and reject incomplete records.
    mov r9,rdi
    sub rdi,rbx
    sub edi,64
    jbe error
    push 48
    pop rcx
    xchg eax,edi
    cdq
    div ecx
    test edx,edx
    jz valid
error:
    push 1
    pop rdi
    mov eax,0x2000001
    syscall

# No extra argument renders. Any extra argument exports STL.
# Fresh stack memory provides zero header, count and attribute bytes.
valid:
    mov rdi,rbp
    lea rsi,[rbx+64]
    dec r8d
    jz render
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
    jmp write

# Write a binary PPM header. Sample odd coordinates on a grid
# from -2047 through 2047. The image plane extends to +/-2048.
render:
    lea rsi,[rip+ppm]
    push 17
    pop rcx
    rep movsb
    mov edx,-2047
row:
    mov ecx,-2047
pixel:
    xorps xmm10,xmm10

# D = 2048 * forward + x * right + y * down.
# XMM8 is the eye, XMM5 is D, XMM3 is inverse D and XMM6 is color.
# EAX distinguishes a primary ray (0) from a shadow ray (1).
sample:
    cvtsi2ss xmm5,ecx
    shufps xmm5,xmm5,0
    mulps xmm5,[rbx+32]
    cvtsi2ss xmm0,edx
    shufps xmm0,xmm0,0
    mulps xmm0,[rbx+48]
    addps xmm5,xmm0
    movss xmm0,[rip+scale]
    shufps xmm0,xmm0,0
    mulps xmm0,[rbx+16]
    addps xmm5,xmm0
    movaps xmm8,[rbx]
    movaps xmm6,[rip+background]
    movaps xmm3,[rip+light]
    shufps xmm3,xmm3,0x55
    divps xmm3,xmm5
    xor eax,eax
trace:
    lea rsi,[rbx+64]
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
    andps xmm9,[rip+tone]
    haddps xmm9,xmm9
    haddps xmm9,xmm9
    mulps xmm6,xmm9
    mulss xmm7,[rip+epsilon]
    shufps xmm7,xmm7,0
    mulps xmm5,xmm7
    addps xmm8,xmm5
    movaps xmm3,[rip+light]
    inc eax
    jmp trace
dark:
    movss xmm0,[rip+shadow]
    shufps xmm0,xmm0,0
    mulps xmm6,xmm0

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
    cmp ch,8
    jne pixel
    add edx,4
    cmp dh,8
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
    sbb edi,edi  # Darwin sets carry for a failed write
    mov eax,0x2000001
    syscall
finish:
