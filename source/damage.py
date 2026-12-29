"""Damage numbers: how much health an enemy just lost, rising above him for half a second.

Off by default. White for a normal hit, orange for a critical one. Hits that follow each
other very quickly are added up, any later hit starts again with a number of its own.

Only hits by a hero count, not those of companions or of enemies who hit each other.

The numbers are only for the eyes: they are kept in memory of our own and nothing in the
game reads them. So in link play each player can have them on or off.
"""

NUMBERS = 8  # so many at once. After that the oldest makes room
STEPS = 15  # how long one shows, 30 steps per second
ADD_UP = 5  # a hit within so many steps after the last one is added to it
# For each number: 0 the enemy, 4 and 6 x and y in the level, 8 damage, 10 steps left,
# 11 not 0 when it is critical.
SIZE = 12
# sound.py has freed this part of the fast memory. It has to be empty at the start.
FAST_RAM_COPY = 0xFF9F98 + DAMAGE_NUMBERS - 0x3000000
rom[FAST_RAM_COPY : FAST_RAM_COPY + NUMBERS * SIZE] = bytes(NUMBERS * SIZE)

DIGITS = """
.###. ..##. ####. ####. ##.## ##### .###. ##### .###. .###.
##.## .###. ...## ...## ##.## ##... ##... ...## ##.## ##.##
##.## ..##. ...## ...## ##.## ####. ####. ...## ##.## ##.##
##.## ..##. .###. .###. ##### ...## ##.## ..##. .###. .####
##.## ..##. ##... ...## ...## ...## ##.## ..##. ##.## ...##
##.## ..##. ##... ...## ...## ...## ##.## .##.. ##.## ...##
.###. .#### ##### ####. ...## ####. .###. .##.. .###. .###.
"""
# The colours of the panel, which are the same in every level: 9 white, 4 a very dark
# brown, 13 yellow, 5 light orange, 14 orange.
OUTLINE = "4"
WHITE, CRITICAL = "9999999", "ddd55ee"


def digit(number, colours):
    """8 x 16 dots: 5 x 7 of the digit, with a dark line around it."""
    rows = [line.split()[number] for line in DIGITS.split("\n") if line]
    lit = {(x + 1, y + 1) for y, row in enumerate(rows) for x, dot in enumerate(row) if dot == "#"}
    around = {(x + i, y + j) for x, y in lit for i in (-1, 0, 1) for j in (-1, 0, 1)}
    dots = [
        colours[y - 1] if (x, y) in lit else OUTLINE if (x, y) in around else "0"
        for y in range(16)
        for x in range(8)
    ]
    return bytes.fromhex("".join(dots[i + 1] + dots[i] for i in range(0, 128, 2)))


swap_area()
digit_tiles = data(b"".join(digit(n, c) for c in (WHITE, CRITICAL) for n in range(10)))
FIRST_TILE, TILES = XP_TILE + 4, 40  # the health bars follow
# r0 = enemy, r1 = damage, r2 = not 0 when critical. Keeps every register.
count_damage = add(f"""
    push {{r0, r1, r2, r3, r4, r5, r6, r7, lr}}
    ldr r3, ={SAVE_OPTIONS}
    ldrb r3, [r3]
    lsls r3, r3, #26
    lsrs r3, r3, #30
    cmp r3, #2
    bne out
    lsls r1, r1, #16
    asrs r1, r1, #16
    ble out
    // His number, or else the one that ends first
    ldr r4, ={DAMAGE_NUMBERS}
    adds r5, r4, #0
    movs r6, #{NUMBERS}
look:
    ldrb r3, [r4, #10]
    cmp r3, #0
    beq other
    ldr r7, [r4]
    cmp r7, r0
    beq his
other:
    ldrb r7, [r5, #10]
    cmp r3, r7
    bhs next
    adds r5, r4, #0
next:
    adds r4, #{SIZE}
    subs r6, #1
    bne look
    b new
his:
    adds r5, r4, #0
    cmp r3, #{STEPS-ADD_UP}
    bls new
    ldrh r3, [r5, #8]
    adds r1, r1, r3
    ldrb r3, [r5, #11]
    orrs r2, r3
new:
    ldr r3, =999
    cmp r1, r3
    bls fits
    adds r1, r3, #0
fits:
    str r0, [r5]
    strh r1, [r5, #8]
    strb r2, [r5, #11]
    movs r1, #{STEPS+1}
    strb r1, [r5, #10]
    adds r0, #0xae
    ldrh r1, [r0]
    strh r1, [r5, #4]
    ldrh r1, [r0, #4]
    strh r1, [r5, #6]
out:
    pop {{r0, r1, r2, r3, r4, r5, r6, r7, pc}}
""")
# At every step, once the sprites and the health bars are ready: these numbers and the one
# of xp.py. [sp] x and [sp, 4] y of the next digit, 8 to 10 the digits, 11 how many, 12 the
# tile of a 0, 16 not 0 when there are damage numbers.
draw_damage = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #20
    ldr r0, ={SCREEN}
    ldr r0, [r0]
    ldr r4, ={DAMAGE_NUMBERS}
    movs r1, #{NUMBERS}
    movs r2, #0
    cmp r0, #1
    beq any
    cmp r0, #5
    bne leave
    // The main menu: whatever still showed belongs to another game now.
forget:
    strb r2, [r4, #10]
    adds r4, #{SIZE}
    subs r1, #1
    bne forget
    ldr r4, ={XP_NUMBER}
    strb r2, [r4, #4]
    b leave
    // Is there any?
any:
    ldrb r0, [r4, #10]
    orrs r2, r0
    adds r4, #{SIZE}
    subs r1, #1
    bne any
    str r2, [sp, #16]
    ldr r4, ={XP_NUMBER}
    ldrb r0, [r4, #4]
    orrs r2, r0
    bne some
leave:
    b out
some:
    // Does a sprite of the game need our tiles? Then only let the time pass.
    ldr r0, ={SPRITE_LIST}
    ldr r7, [r0]
    adds r0, r7, #0
    movs r1, #128
sprite:
    ldrh r2, [r0]
    lsls r3, r2, #22
    lsrs r3, r3, #30
    cmp r3, #2
    beq clear
    ldrh r3, [r0, #4]
    lsls r3, r3, #22
    lsrs r3, r3, #22
    ldr r4, ={XP_TILE-128}
    cmp r3, r4
    blo clear
    ldr r4, ={FIRST_TILE+TILES}
    cmp r3, r4
    bhs clear
    lsrs r4, r2, #14
    lsls r4, r4, #2
    ldrh r6, [r0, #2]
    lsrs r6, r6, #14
    adds r4, r4, r6
    ldr r6, ={sizes}
    ldrb r4, [r6, r4]
    lsls r2, r2, #18
    bpl small
    lsls r4, r4, #1
small:
    adds r3, r3, r4
    ldr r4, ={XP_TILE}
    cmp r3, r4
    bhi busy
clear:
    adds r0, #8
    subs r1, #1
    bne sprite
    ldr r0, [sp, #16]
    cmp r0, #0
    beq only_xp
    ldr r0, ={digit_tiles}
    ldr r1, ={VRAM_SPRITES + 32 * FIRST_TILE}
    ldr r2, ={8 * TILES}
    svc #12  // the console's own fast copy
only_xp:
    ldr r0, =1016
    adds r7, r7, r0
    b start
busy:
    movs r7, #0
start:
    adds r0, r7, #0
    bl {draw_xp}
    adds r7, r0, #0
    ldr r5, ={DAMAGE_NUMBERS}
    movs r6, #{NUMBERS}
number:
    ldrb r0, [r5, #10]
    cmp r0, #0
    beq skip
    subs r0, #1
    strb r0, [r5, #10]
    beq skip
    // Follow him, but not if his place in memory has become something far away.
    ldr r1, [r5]
    adds r1, #0xae
    ldrh r2, [r1]
    ldrh r3, [r1, #4]
    ldrh r0, [r5, #4]
    subs r0, r2, r0
    adds r0, #32
    cmp r0, #64
    bhi stays
    ldrh r0, [r5, #6]
    subs r0, r3, r0
    adds r0, #32
    cmp r0, #64
    bhi stays
    strh r2, [r5, #4]
    strh r3, [r5, #6]
stays:
    cmp r7, #0
    beq skip
    b show
skip:
    b next
show:
    // Its digits
    ldrh r0, [r5, #8]
    mov r4, sp
    movs r1, #0
hundreds:
    subs r0, #100
    bmi tens
    adds r1, #1
    b hundreds
tens:
    adds r0, #100
    movs r2, #0
ten:
    subs r0, #10
    bmi ones
    adds r2, #1
    b ten
ones:
    adds r0, #10
    movs r3, #3
    cmp r1, #0
    bne counted
    subs r3, #1
    cmp r2, #0
    bne two
    subs r3, #1
    b counted
two:
    // move them to the front
    adds r1, r2, #0
    adds r2, r0, #0
counted:
    cmp r3, #1
    bne kept
    adds r1, r0, #0
kept:
    strb r1, [r4, #8]
    strb r2, [r4, #9]
    strb r0, [r4, #10]
    strb r3, [r4, #11]
    ldrb r0, [r5, #11]
    cmp r0, #0
    beq normal
    movs r0, #20
normal:
    ldr r1, ={0x3000 + FIRST_TILE}
    adds r0, r0, r1
    str r0, [r4, #12]
    // Six dots for each digit, centred above him
    ldr r1, ={CAMERA}
    ldrh r0, [r5, #4]
    ldr r2, [r1]
    subs r0, r0, r2
    lsls r2, r3, #1
    adds r2, r2, r3
    subs r0, r0, r2
    adds r2, r0, #7
    cmp r2, #246
    bhi hidden
    str r0, [r4]
    // From just above the health bar, 9 dots up
    ldrh r0, [r5, #6]
    ldr r2, [r1, #4]
    subs r0, r0, r2
    subs r0, #{39+11+9}
    ldrb r1, [r5, #10]
    lsls r2, r1, #2
    adds r1, r1, r2
    lsrs r1, r1, #3
    adds r0, r0, r1
    adds r1, r0, #7
    cmp r1, #140
    bhi hidden
    str r0, [r4, #4]
    movs r3, #0
    b place
hidden:
    b next
place:
    // A free sprite, from the end of the list. The health bars were first.
    ldr r0, ={SPRITE_LIST}
    ldr r0, [r0]
free:
    cmp r7, r0
    blo out
    ldrh r1, [r7]
    lsrs r1, r1, #9
    cmp r1, #1
    beq found
    subs r7, #8
    b free
found:
    mov r4, sp
    ldr r0, [r4, #4]
    lsls r0, r0, #24
    lsrs r0, r0, #24
    movs r1, #128
    lsls r1, r1, #8
    orrs r0, r1
    ldr r1, [r4]
    lsls r2, r1, #23
    lsrs r2, r2, #7
    orrs r0, r2
    adds r1, #6
    str r1, [r4]
    adds r1, r4, r3
    ldrb r1, [r1, #8]
    lsls r1, r1, #1
    ldr r2, [r4, #12]
    adds r1, r1, r2
    // both lists of the game
    str r0, [r7]
    strh r1, [r7, #4]
    ldr r2, =1024
    adds r2, r2, r7
    str r0, [r2]
    strh r1, [r2, #4]
    subs r7, #8
    adds r3, #1
    ldrb r0, [r4, #11]
    cmp r3, r0
    blo place
next:
    adds r5, #{SIZE}
    subs r6, #1
    beq out
    b number
out:
    add sp, #20
    pop {{r4, r5, r6, r7, pc}}
""")
swap_area()

# --- Everywhere a hero takes health from an enemy. Two more routines, at 0x10304 and
# 0x11330, are left out: those hits come from companions, explosions and other enemies.
# What our calls replace is repeated in each piece, before or after counting.
# A hit with a weapon or an arrow. The sound tells whether it is critical: 17.
hook(
    0xF41A,
    f"""
    ldr r1, [sp, #0x20]
    ldr r2, [sp, #0x18]
    push {{lr}}
    adds r0, r5, #0
    cmp r2, #17
    beq critical
    movs r2, #0
critical:
    bl {count_damage}
    ldrh r0, [r7]
    pop {{pc}}
""",
)
# Skills
hook(
    0x1042C,
    f"""
    push {{lr}}
    mov r3, r8
    adds r0, r5, #0
    asrs r1, r3, #16
    movs r2, #0
    bl {count_damage}
    ldrh r0, [r4]
    pop {{pc}}
""",
)
# What an attacker gets back from the hero's armor
hook(
    0xFE94,
    f"""
    push {{r1, r2, lr}}
    mov r0, sb
    adds r1, r2, #0
    movs r2, #0
    bl {count_damage}
    pop {{r1, r2}}
    ldrh r0, [r1]
    subs r0, r0, r2
    pop {{pc}}
""",
)
# A spark that jumps from one enemy to the next: always 7
hook(
    0x11834,
    f"""
    push {{r2, lr}}
    adds r0, r4, #0
    movs r1, #7
    movs r2, #0
    bl {count_damage}
    pop {{r2}}
    subs r1, r3, #7
    strh r1, [r2]
    pop {{pc}}
""",
)
# An enemy made of several parts, which share their health
hook(
    0x3B9DC,
    f"""
    push {{r2, lr}}
    adds r0, r4, #0
    movs r2, #0
    bl {count_damage}
    adds r0, r3, #0
    adds r0, #0x84
    pop {{r2, pc}}
""",
)
