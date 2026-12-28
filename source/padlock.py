# A padlock in the lower left corner of every locked item: both backpacks,
# the Ranger Hollow stash and the shop screens.
# RAM: 7908 hash of the items last looked up, 790c one bit per locked item
padlock_art = [
    "..kkkk..",
    ".kwssdk.",
    ".kskkdk.",
    "kkskkdkk",
    "kyyggggk",
    "kygkkgok",
    "kggkkgok",
    "kggggook",
    ".kkkkkk.",
] + ["........"] * 7
shades = [
    (0, 0, 0),
    (24, 16, 8),
    (255, 255, 255),
    (206, 206, 222),
    (132, 132, 156),
    (255, 239, 115),
    (255, 198, 24),
    (214, 132, 0),
]
padlock_pixels = ["".join(str(".kwsdygo".index(c)) for c in row) for row in padlock_art]
swap_area()
# r0 = hash of r1 bytes at r0, continuing from r2
digest = add("""
    push {r4, lr}
loop:
    ldrb r3, [r0]
    adds r0, #1
    lsls r4, r2, #5
    adds r2, r2, r4
    adds r2, r2, r3
    subs r1, #1
    bne loop
    adds r0, r2, #0
    pop {r4, pc}
""")
padlock_data = data(
    struct.pack("<8H", *[sum((v >> 3) << (5 * j) for j, v in enumerate(rgb)) for rgb in shades])
    + bytes.fromhex("".join(row[i : i + 2][::-1] for row in padlock_pixels for i in range(0, 8, 2)))
)
# r0 = places (x << 16 | y), r1 = four times their number. Padlocks go first in
# the sprite list so they cover the items, and share their priority so that
# they stay below any message. Both halves of the list are for the screen.
stamp = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #4
    adds r4, r0, #0
    adds r5, r1, #0
    ldr r0, ={padlock_data}
    ldr r1, =0x50002a0
    movs r2, #4
colours:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne colours
    ldr r1, =0x6017fc0
    movs r2, #16
tiles:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne tiles
    ldr r7, ={SPRITE_COUNT}
    ldrb r7, [r7]
    lsrs r0, r5, #2
    adds r0, r0, r7
    cmp r0, #128
    bhi out
    ldr r6, ={SPRITE_LIST}
    ldr r6, [r6]
    movs r0, #2
    str r0, [sp]
half:
    // Move the sprites up. The third halfword pair is shared with rotation
    // data, which must stay where it is.
    lsls r0, r7, #3
    adds r0, r0, r6
    lsls r1, r5, #1
    adds r2, r1, #4
    adds r3, r7, #0
    b shifted
shift:
    subs r0, #8
    push {{r3}}
    ldr r3, [r0]
    str r3, [r0, r1]
    ldrh r3, [r0, #4]
    strh r3, [r0, r2]
    pop {{r3}}
    subs r3, #1
shifted:
    cmp r3, #0
    bne shift
    adds r0, r6, #0
    adds r1, r5, #0
write:
    subs r1, #4
    ldr r2, [r4, r1]
    // 8 x 16, lower byte y and upper half x as they are
    movs r3, #128
    lsls r3, r3, #8
    orrs r2, r3
    str r2, [r0]
    ldr r3, =0x57fe
    strh r3, [r0, #4]
    adds r0, #8
    cmp r1, #0
    bne write
    ldr r0, =1024
    adds r6, r6, r0
    ldr r0, [sp]
    subs r0, #1
    str r0, [sp]
    bne half
out:
    add sp, #4
    pop {{r4, r5, r6, r7, pc}}
""")
# The backpack page (8 items) and the stash page (9 items) follow each other
# at 3003c5c. Looking 17 items up takes a while, so only do it after a change.
padlocks = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #68
    movs r7, #8
    ldr r0, ={SCREEN}
    ldr r0, [r0]
    cmp r0, #20
    bne counted
    ldr r0, ={SHOP_KIND}
    ldrb r0, [r0]
    cmp r0, #1
    bne counted
    movs r7, #17
counted:
    ldr r4, ={BACKPACK}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r1, #214
    lsls r1, r1, #1
    muls r0, r1
    adds r4, r4, r0
    adds r0, r4, #0
    lsls r1, r7, #2
    adds r2, r7, #0
    bl {digest}
    movs r1, #1
    orrs r0, r1
    ldr r5, ={LOCKS_SEEN}
    ldr r1, [r5]
    cmp r0, r1
    beq current
    str r0, [r5]
    movs r6, #0
    subs r7, #1
look:
    lsls r1, r7, #2
    ldr r1, [r4, r1]
    movs r0, #2
    bl {favorite}
    lsls r6, r6, #1
    orrs r6, r0
    subs r7, #1
    bpl look
    str r6, [r5, #4]
current:
    ldr r6, [r5, #4]
    cmp r6, #0
    beq done
    // Collect the places. Backpack items: the upper half of an item sprite is
    // 32 x 8 and its palette is 8 plus the square, so follow the sprite.
    movs r7, #0
    ldr r4, ={SPRITE_LIST}
    ldr r4, [r4]
    ldr r5, ={SPRITE_COUNT}
    ldrb r5, [r5]
    cmp r5, #0
    beq stash
sprites:
    ldrh r0, [r4]
    lsrs r1, r0, #14
    cmp r1, #1
    bne other
    lsrs r1, r0, #8
    movs r2, #3
    ands r1, r2
    cmp r1, #2
    beq other
    ldrh r1, [r4, #2]
    lsrs r2, r1, #14
    cmp r2, #1
    bne other
    ldrh r2, [r4, #4]
    lsrs r2, r2, #12
    subs r2, #8
    bmi other
    adds r3, r6, #0
    lsrs r3, r2
    lsls r3, r3, #31
    beq other
    lsls r1, r1, #23
    lsrs r1, r1, #7
    lsls r0, r0, #24
    lsrs r0, r0, #24
    orrs r0, r1
    ldr r1, =0x1000e
    adds r0, r0, r1
    mov r1, sp
    str r0, [r1, r7]
    adds r7, #4
    cmp r7, #32
    beq stash
other:
    adds r4, #8
    subs r5, #1
    bne sprites
stash:
    // Stash squares are part of the background, 40 by 32 apart. Their bits are
    // only ever set in Ranger Hollow.
    lsrs r6, r6, #8
    ldr r0, =0x20025
    movs r2, #3
squares:
    cmp r6, #0
    beq gathered
    lsrs r6, r6, #1
    bcc free
    mov r1, sp
    str r0, [r1, r7]
    adds r7, #4
free:
    ldr r1, =0x280000
    adds r0, r0, r1
    subs r2, #1
    bne squares
    ldr r1, =0x780000
    subs r0, r0, r1
    adds r0, #32
    movs r2, #3
    b squares
gathered:
    cmp r7, #0
    beq done
    mov r0, sp
    adds r1, r7, #0
    bl {stamp}
done:
    add sp, #68
    pop {{r4, r5, r6, r7, pc}}
""")
# The B button on the Auto Save pages, made like the game's own A button and
# shown with its colours, wherever A is on screen and R is not.
b_button = [
    "000aaaa000",
    "0a988889a0",
    "a98111189a",
    "a81771818a",
    "9887171889",
    "9887711889",
    "a88717188a",
    "a98771189a",
    "7a988889a7",
    "07a9999a70",
    "0077777700",
]
b_button = [r + "0" * 6 for r in b_button] + ["0" * 16] * 5
b_button = data(
    bytes.fromhex(
        "".join(
            r[i : i + 2][::-1]
            for y in (0, 8)
            for x in (0, 8)
            for r in b_button[y : y + 8]
            for i in range(x, x + 8, 2)
        )
    )
)
# Draw it behind the last sprite.
bbutton = add(f"""
    push {{r4, lr}}
    ldr r4, ={BUTTON_A}
    ldr r0, [r4]
    adds r0, #232
    ldr r0, [r0]
    lsls r0, r0, #31
    beq out
    ldr r0, [r4, #4]
    adds r0, #232
    ldr r0, [r0]
    lsls r0, r0, #31
    bne out
    ldr r2, ={SPRITE_COUNT}
    ldrb r2, [r2]
    cmp r2, #127
    bhi out
    ldr r0, ={b_button}
    ldr r1, =0x6017f00
    movs r3, #32
tiles:
    ldm r0!, {{r4}}
    stm r1!, {{r4}}
    subs r3, #1
    bne tiles
    ldr r0, ={SPRITE_LIST}
    ldr r0, [r0]
    // Pixelate along with A, the first sprite, when the screen closes.
    ldrh r4, [r0]
    movs r1, #16
    lsls r1, r1, #8
    ands r4, r1
    lsls r2, r2, #3
    adds r0, r0, r2
    ldr r1, =0x40a00088
    orrs r1, r4
    ldr r2, =0xe3f8
    str r1, [r0]
    strh r2, [r0, #4]
    movs r3, #4
    lsls r3, r3, #8
    adds r0, r0, r3
    str r1, [r0]
    strh r2, [r0, #4]
out:
    pop {{r4, pc}}
""")
swap_area()
