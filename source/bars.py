"""Health bars, and everything else that is drawn on top of a finished frame.

overlay runs once per frame, just before the sprites go to the screen, and calls
the routine that belongs to the current screen.
"""


# 16x8 4bpp OBJ, warm border and shaded scarlet fill from the HUD palette
def meter(n):
    rows = [
        "0" + "2" * 14 + "0",
        "1" + "e" * n + "c" * (14 - n) + "2",
        "2" + "f" * n + "c" * (14 - n) + "3",
        "0" + "4" * 14 + "0",
    ] + ["0" * 16] * 4
    return bytes.fromhex(
        "".join(
            row[i : i + 2][::-1] for col in (0, 8) for row in rows for i in range(col, col + 8, 2)
        )
    )


bar_tiles = data(b"".join(meter(i) for i in range(15)))
# Read the game's visible object list and camera, append bars to the back of the sprite buffer.
# This runs just before the game marks the buffer as ready for the screen. Up to 1.6.1
# it ran afterwards, so a refresh in between showed a frame without bars or quill.
overlay = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r0, ={STEADY_FRAMES}
    ldrb r1, [r0]
    subs r1, #128
    bpl stable
    movs r1, #0
stable:
    strb r1, [r0]
    ldr r0, ={SCREEN}
    ldr r0, [r0]
    cmp r0, #1
    beq playing
    // Backpack and shop screens
    cmp r0, #10
    beq items
    cmp r0, #20
    beq items
    cmp r0, #21
    bne notmap
    bl {mapsprites}
    b leave
notmap:
    cmp r0, #9
    bne leave
    bl {bbutton}
    b leave
items:
    bl {padlocks}
    bl {comparesprites}
leave:
    b out
playing:
    bl {drawsave}
    ldr r0, ={SAVE_OPTIONS}
    ldrb r0, [r0]
    movs r1, #2
    tst r0, r1
    bne leave
    ldr r4, ={VISIBLE_OBJECTS}
    ldr r5, [r4]
    cmp r5, #128
    bhi out
    adds r4, #8
    movs r6, #0
    ldr r0, ={SPRITE_LIST}
    ldr r7, [r0]
    ldr r0, =1016
    adds r7, r7, r0
loop:
    cmp r5, #0
    beq out
    subs r5, #1
    ldm r4!, {{r3}}
    lsrs r0, r3, #18
    cmp r0, #128
    bne loop
    ldr r0, [r3, #28]
    ldr r1, ={ENEMY}
    cmp r0, r1
    bne loop
    adds r3, #90
    movs r0, #0
    ldrsh r0, [r3, r0]
    cmp r0, #0
    ble loop
    adds r3, #84
    ldr r2, ={CAMERA}
    ldrh r0, [r3]
    ldr r1, [r2]
    subs r0, r0, r1
    cmp r0, #239
    bhi loop
    ldrh r1, [r3, #4]
    ldr r2, [r2, #4]
    subs r1, r1, r2
    cmp r1, #175
    bhi loop
    cmp r1, #22
    blo loop
    subs r1, #39
    bpl onscreen
    movs r1, #0
onscreen:
    // The first bar checks once that the game leaves the last tiles alone.
    cmp r6, #0
    bne clear
    push {{r0, r1, r3}}
    ldr r0, =1016
    subs r0, r7, r0
    movs r1, #128
    ldr r3, =936
check:
    ldrh r2, [r0]
    lsls r2, r2, #22
    lsrs r2, r2, #30
    cmp r2, #2
    beq next
    ldrh r2, [r0, #4]
    lsls r2, r2, #22
    lsrs r2, r2, #22
    cmp r2, r3
    bhs busy
next:
    adds r0, #8
    subs r1, #1
    bne check
busy:
    cmp r1, #0
    pop {{r0, r1, r3}}
    bne out
clear:
    ldrh r2, [r7]
    lsrs r2, r2, #9
    cmp r2, #1
    bne out
    ldr r2, =1024
    ldrh r2, [r7, r2]
    lsrs r2, r2, #9
    cmp r2, #1
    bne out
    movs r2, #64
    lsls r2, r2, #8
    orrs r1, r2
    strh r1, [r7]
    subs r0, #8
    lsls r0, r0, #23
    lsrs r0, r0, #23
    strh r0, [r7, #2]
    ldr r0, =0x33e8
    adds r0, r0, r6
    strh r0, [r7, #4]
    ldr r1, =1024
    adds r1, r1, r7
    ldr r2, [r7]
    str r2, [r1]
    strh r0, [r1, #4]
    subs r3, #84
    ldrb r0, [r3, #7]
    ldrh r1, [r3]
    push {{r1}}
    bl {game.max_health}
    pop {{r1}}
    movs r2, #14
    muls r1, r2
    movs r2, #0
frac:
    adds r2, #1
    cmp r2, #14
    beq draw
    subs r1, r1, r0
    bgt frac
draw:
    lsls r2, r2, #6
    ldr r0, ={bar_tiles}
    adds r0, r0, r2
    ldr r1, =0x6017d00
    lsls r2, r6, #5
    adds r1, r1, r2
    movs r2, #16
copy:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne copy
    subs r7, #8
    adds r6, #2
    cmp r6, #24
    blo loop
out:
    pop {{r4, r5, r6, r7, pc}}
""")
# Earlier builds hooked in here. Give the game its own call back.
call(0x330C4, 0x16D88)
# The sprites of this frame are complete: add ours.
hook(
    0x366D2,
    f"""
    push {{lr}}
    bl {overlay}
    bl {draw_damage}
    ldr r1, [r5]
    movs r0, #1
    pop {{pc}}
""",
)
