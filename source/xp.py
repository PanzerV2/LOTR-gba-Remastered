"""XP Numbers: how much experience the hero just gained, in white inside the green vial.

Off by default. It stays for 1.5 seconds. What he gains in the meantime is added, and the
time starts again. It counts what he really gets, with the bonuses of items, skills and
difficulty.

Like the damage numbers, it is only for the eyes: nothing in the game reads it.
"""

XP_STEPS = 45  # how long it stays, 30 steps per second. pickup.py uses the same
XP_TILE = 956  # 4 tiles, the damage numbers follow
XP_MOST = 99999
XP_X, XP_Y = 11, 147  # the middle of the vial, and the top of the digits' outline
# sound.py has freed this part of the fast memory. It has to be empty at the start.
XP_START = 0xFF9F98 + XP_NUMBER - 0x3000000
rom[XP_START : XP_START + 8] = bytes(8)

SMALL_DIGITS = """
### .#. ##. ##. #.# ### .## ### ### ### ...
#.# ##. ..# ..# #.# #.. #.. ..# #.# #.# .#.
#.# .#. .#. .#. ### ##. ### .#. ### ### ###
#.# .#. #.. ..# ..# ..# #.# .#. #.# ..# .#.
### ### ### ##. ..# ##. ### .#. ### ##. ...
"""
PLUS = 10


def small_digit(number):
    """8 x 8 dots: 3 x 5 of the digit, with a dark line around it."""
    rows = [line.split()[number] for line in SMALL_DIGITS.split("\n") if line]
    lit = {(x + 1, y + 1) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"}
    around = {(x + i, y + j) for x, y in lit for i in (-1, 0, 1) for j in (-1, 0, 1)}
    # the colours of the panel, as in damage.py: 9 white, 4 a very dark brown
    dots = [
        "9" if (x, y) in lit else "4" if (x, y) in around else "0"
        for y in range(8)
        for x in range(8)
    ]
    return bytes.fromhex("".join(dots[i + 1] + dots[i] for i in range(0, 64, 2)))


swap_area()
small_digits = data(b"".join(small_digit(n) for n in range(11)))
# The rows of one digit. r0 = tile in the picture, r1 = digit, r5 = 0 or 16: how far to the
# right, in bits. Its last column of dots is then in the next tile.
digit_rows = "".join(f"""
    ldr r2, [r1, #{row}]
    lsls r2, r5
    ldr r3, [r0, #{row}]
    orrs r3, r2
    str r3, [r0, #{row}]
""" for row in range(0, 28, 4))
overhang = "".join(f"""
    ldr r2, [r1, #{row}]
    lsrs r2, r5
    ldr r3, [r0, #{row + 32}]
    orrs r3, r2
    str r3, [r0, #{row + 32}]
""" for row in range(0, 28, 4))
# r0 = the last sprite that may be free, or 0 to only let the time pass. Returns the next.
# On the stack: 0 the picture of 32 x 8 dots, 128 the digits from the right, 136 r0.
draw_xp = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #140
    adds r7, r0, #0
    ldr r5, ={XP_NUMBER}
    ldrb r0, [r5, #4]
    cmp r0, #0
    beq nothing
    // the bars are hidden, and the vial with them
    ldr r1, ={GAME_FLAGS}
    ldr r1, [r1]
    lsls r1, r1, #9
    bmi nothing
    subs r0, #1
    strb r0, [r5, #4]
    beq nothing
    cmp r7, #0
    bne show
nothing:
    b out
show:
    str r7, [sp, #136]
    mov r0, sp
    movs r1, #0
    movs r2, #128
wipe:
    subs r2, #4
    str r1, [r0, r2]
    bne wipe
    // Its digits, the last one first, and then the plus
    mov r6, sp
    adds r6, #128
    ldr r0, [r5]
    movs r4, #0
divide:
    movs r1, #10
    svc #6  // the console's own division: r0 the result, r1 what is left
    strb r1, [r6, r4]
    adds r4, #1
    cmp r0, #0
    bne divide
    movs r1, #{PLUS}
    strb r1, [r6, r4]
    lsls r7, r4, #1
    adds r7, #2
    adds r4, #1
    // r7 = half its width. Draw them from the left, 4 dots each.
    movs r6, #0
digit:
    subs r4, #1
    mov r0, sp
    adds r0, #128
    ldrb r1, [r0, r4]
    lsls r1, r1, #5
    ldr r0, ={small_digits}
    adds r1, r1, r0
    lsrs r0, r6, #3
    lsls r0, r0, #5
    add r0, sp
    lsls r5, r6, #29
    lsrs r5, r5, #27
    {digit_rows}
    cmp r5, #0
    beq whole
    {overhang}
whole:
    adds r6, #4
    cmp r4, #0
    beq copy
    b digit
copy:
    mov r0, sp
    ldr r1, ={VRAM_SPRITES + 32 * XP_TILE}
    movs r2, #32
    svc #12  // the console's own fast copy
    // A free sprite, from the end of the list
    ldr r0, ={SPRITE_LIST}
    ldr r0, [r0]
    ldr r5, [sp, #136]
free:
    cmp r5, r0
    blo none
    ldrh r1, [r5]
    lsrs r1, r1, #9
    cmp r1, #1
    beq found
    subs r5, #8
    b free
none:
    movs r7, #0
    b out
found:
    movs r0, #{XP_X}
    subs r0, r0, r7
    lsls r0, r0, #23
    lsrs r0, r0, #7
    ldr r1, ={0x40004000 + XP_Y}
    orrs r0, r1
    ldr r1, ={0x3000 + XP_TILE}
    // both lists of the game
    str r0, [r5]
    strh r1, [r5, #4]
    ldr r2, =1024
    adds r2, r2, r5
    str r0, [r2]
    strh r1, [r2, #4]
    adds r7, r5, #0
    subs r7, #8
out:
    adds r0, r7, #0
    add sp, #140
    pop {{r4, r5, r6, r7, pc}}
""")
swap_area()
# The game gives experience in one place only. r0 = bonus of his items, r4 = address of what
# he has, r6 = all else that he gets, r7 = player
hook(
    0x106EC,
    f"""
    push {{r0, lr}}
    adds r1, r0, r6
    ldr r2, ={LOCAL_PLAYER}
    ldrb r2, [r2]
    cmp r2, r7
    bne done
    ldr r2, ={SAVE_OPTIONS}
    ldrb r2, [r2]
    lsrs r2, r2, #6
    cmp r2, #2
    bne done
    cmp r1, #0
    ble done
    ldr r2, ={XP_NUMBER}
    ldrb r3, [r2, #4]
    cmp r3, #0
    beq new
    ldr r3, [r2]
    adds r1, r1, r3
new:
    ldr r3, ={XP_MOST}
    cmp r1, r3
    bls fits
    adds r1, r3, #0
fits:
    str r1, [r2]
    movs r1, #{XP_STEPS + 1}
    strb r1, [r2, #4]
done:
    pop {{r0}}
    ldr r1, [r4]
    adds r1, r1, r0
    pop {{pc}}
""",
)
