.text
.global steer, trails
steer:
    ldr w9, [x19, #3200]
    cmp w9, #3
    b.ne resume
    ldrb w8, [x20, #1489]
    cbz w8, resume
    ldrb w8, [x20, #1744]
    cbnz w8, resume
    ldr x8, [x21, #816]
    cbz x8, resume
    stp q0, q1, [sp, #-128]!
    stp q2, q3, [sp, #32]
    stp q4, q5, [sp, #64]
    stp q6, q7, [sp, #96]
    ldr s0, [x8, #368]
    ldr s1, [x8, #376]
    ldr s2, [x19, #5584]
    ldr s3, [x19, #5588]
    ldr s4, [x19, #5560]
    fmov s5, #0.125
    fcmp s4, s5
    b.gt stick
    ldr x8, [x21, #344]
    cbz x8, restore
    ldr x8, [x8, #16]
    cbz x8, restore
    add x8, x8, #0x1b, lsl #12
    ldr s2, [x8, #0xeb0]
    ldr s3, [x8, #0xeb4]
    fmul s4, s2, s2
    fmadd s4, s3, s3, s4
    fmov s5, #0.125
    fmul s5, s5, s5
    fcmp s4, s5
    b.le restore
    fmov s5, #2.25
    fcmp s4, s5
    b.hi restore
stick:
    fmul s4, s0, s2
    fmadd s4, s1, s3, s4
    fmul s5, s1, s2
    fmsub s5, s0, s3, s5
    fmul s6, s4, s4
    fmadd s6, s5, s5, s6
    fmov s7, #0.125
    fmul s7, s7, s7
    fcmp s6, s7
    b.le restore
    fmov s7, #4.0
    fcmp s6, s7
    b.hi restore
    fsqrt s6, s6
    fdiv s4, s4, s6
    fdiv s5, s5, s6
    ldr s0, [x20, #64]
    ldr s1, [x20, #72]
    fmul s2, s0, s0
    fmadd s2, s1, s1, s2
    fmov s3, #1.0
    fcmp s2, s3
    b.le restore
    fsqrt s2, s2
    fmov s3, #31.0
    fcmp s2, s3
    b.hi restore
    ldrb w8, [x20, #1488]
    cbz w8, turn
    fmul s6, s0, s4
    fmadd s6, s1, s5, s6
    ldr s7, alignment
    fmul s7, s7, s2
    fcmp s6, s7
    b.ge restore
    strb wzr, [x20, #1488]
turn:
    fmul s0, s4, s2
    fmul s1, s5, s2
    str s0, [x20, #64]
    str s1, [x20, #72]
    str s4, [x20, #32]
    str s5, [x20, #40]
restore:
    ldp q6, q7, [sp, #96]
    ldp q4, q5, [sp, #64]
    ldp q2, q3, [sp, #32]
    ldp q0, q1, [sp], #128
resume:
    b movement_resume
alignment:
    .float 0.9961947
trails:
    cbnz w8, original_fixed
    ldr x24, [x21, #768]
    cbz x24, original_bones
    ldr w10, [x24, #784]
    cmp w10, #16
    b.hi original_bones
    add x24, x24, #16
next_controller:
    cbz w10, original_bones
    sub w10, w10, #1
    ldrb w11, [x24, #40]
    ldr x12, [x24], #48
    tbz w11, #0, next_controller
    cbz x12, next_controller
    ldr x13, [x12]
    cbz x13, next_controller
    ldr x13, [x13, #64]
    adrp x14, player_update
    add x14, x14, :lo12:player_update
    cmp x13, x14
    b.ne next_controller
    ldr w10, [x12, #3200]
    cmp w10, #3
    b.ne original_bones
    add x12, x12, #0xbd0
    ldrb w10, [x12, #1489]
    cbz w10, original_bones
    ldrb w10, [x12, #1379]
    tbz w10, #0, original_bones
    ldrb w10, [x12, #1744]
    cbnz w10, original_bones
    ldr x0, [x21, #784]
    cbz x0, original_bones
    mov w1, #1
    bl local_avatar
    cmp x0, x20
    b.ne original_bones
    ldr x24, [x20, #32]
    cbz x24, original_bones
    ldr x0, [x24, #824]
    cbz x0, original_bones
    ldr x10, [x24, #832]
    cbz x10, original_bones
    bl bone_position
    str q0, [sp, #64]
    ldr x0, [x24, #832]
    bl bone_position
    str q0, [sp, #48]
    fmov s0, #1.0
    fmov s1, #1.0
    fmov s2, #0.75
    b submit_trails
original_bones:
    b stock_bones
original_fixed:
    b stock_fixed
