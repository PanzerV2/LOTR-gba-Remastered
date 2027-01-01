"""Companions Level Up: companions fight with the hero's own numbers, each in his way.

In the original every companion does 6 to 12 damage with an accuracy of 50, from the first
level to the last. With this option he takes the hero's damage, accuracy and critical chance
of that moment, changed a little by who he is. A critical hit does half more than his highest
damage. Off by default, and never in link play, which has no companions.

The numbers make up for how often each one hits: some swings touch an enemy several times,
others once. Gimli and Smeagol also needed twice as long as the others to get up after a
hit, so a strong enemy could hit them again before they did anything. Now they get up at
double speed.

Only for the heroes and Smeagol while they are on our side. Enemies hit through other
routines, soldiers and enemies who fight for us keep the numbers of the original.
"""

# part of the hero's damage in %, more accuracy, more critical chance in %
STYLES = {
    0: (75, 0, 20),  # Frodo
    1: (115, 10, 10),  # Legolas
    2: (90, 0, 0),  # Aragorn
    3: (85, 10, 0),  # Gandalf
    4: (100, 0, 15),  # Eowyn
    5: (110, -5, 0),  # Gimli
    6: (75, 0, 20),  # Sam
    9: (170, 0, 30),  # Smeagol
}
swap_area()
styles = data(b"".join(struct.pack("Bbbx", *STYLES.get(who, (0, 0, 0))) for who in range(10)))
# r0 = damage of the hero, r6 = the style: the part of it that the companion does, rounded
share = add(f"""
    push {{lr}}
    ldrb r1, [r6]
    muls r0, r1
    adds r0, #50
    movs r1, #100
    bl {game.divide}
    pop {{pc}}
""")
# The game's routine for a hit by somebody who is not a hero, after it has chosen the damage.
# r4 = damage, r5 = enemy, r7 = address of his state. Armor is taken off here.
hurt = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r0, ={ROM_START + 0x1137E + 1}
    bx r0
""")
# r0 = companion, r1 = enemy, r2 and r3 = accuracy and damage of the original
companion_hit = add(f"""
    push {{r0, r1, r2, r3, r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    adds r5, r1, #0
    ldr r0, ={SAVE_COMPANIONS}
    ldrb r0, [r0]
    cmp r0, #117
    bne usual
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne usual
    adds r0, r4, #0
    adds r0, #0xf0
    ldrh r0, [r0]
    cmp r0, #{KIND}
    bne usual
    adds r0, r4, #0
    adds r0, #0x60
    ldrb r0, [r0]
    cmp r0, #9
    bhi usual
    lsls r0, r0, #2
    ldr r6, ={styles}
    adds r6, r6, r0
    ldrb r0, [r6]
    cmp r0, #0
    bne ours
usual:
    pop {{r0, r1, r2, r3, r4, r5, r6, r7}}
    bl {game.ally_hit}
    pop {{pc}}
ours:
    // an enemy who cannot be hurt now
    adds r7, r5, #0
    adds r7, #0xe8
    ldr r0, [r7]
    movs r1, #0x40
    tst r0, r1
    bne done
    adds r0, r5, #0
    adds r0, #0x61
    ldrb r0, [r0]
    bl {game.enemy_defense}
    adds r1, r0, #0
    ldr r0, ={HERO + 0xC8}
    ldrh r0, [r0]
    movs r2, #1
    ldrsb r2, [r6, r2]
    adds r0, r0, r2
    bl {game.does_it_hit}
    lsls r0, r0, #24
    beq missed
    // 1 gives the hero experience for this enemy. That is for those who follow him.
    adds r0, r4, #0
    adds r0, #0x63
    ldrb r0, [r0]
    movs r1, #2
    cmp r0, #0x2e
    bne mark
    movs r1, #1
mark:
    adds r0, r5, #0
    adds r0, #0x65
    strb r1, [r0]
    adds r0, r5, #0
    bl {game.is_protected}
    lsls r0, r0, #24
    bne done
    movs r0, #0
    bl {game.highest_damage}
    bl {share}
    adds r4, r0, #0
    ldr r0, ={HERO + 0xEA}
    ldrh r0, [r0]
    movs r2, #2
    ldrsb r2, [r6, r2]
    adds r0, r0, r2
    bl {game.percent}
    lsls r0, r0, #24
    beq normal
    lsrs r0, r4, #1
    adds r4, r4, r0
    b hit
normal:
    movs r0, #0
    bl {game.lowest_damage}
    bl {share}
    adds r1, r4, #0
    bl {game.random}
    adds r4, r0, #0
hit:
    bl {hurt}
    b done
missed:
    // the sound of a miss, which each kind of enemy has
    adds r0, r5, #0
    adds r0, #0x61
    ldrb r0, [r0]
    movs r1, #12
    muls r0, r1
    ldr r1, ={ENEMY_SOUNDS + 10}
    ldrh r0, [r1, r0]
    bl {game.play_sound}
done:
    add sp, #16
    pop {{r4, r5, r6, r7, pc}}
""")
# A hit with the weapon, and one with an arrow
for a in (0x163DE, 0x1642C):
    assert called_from(a) == game.ally_hit
    call(a, companion_hit)

# Getting up. What somebody does is a number at +0x62: 6 is thrown back by a hit. One hit in
# ten makes him fall instead: 0x31 down, 0x30 on the ground, 0x22 up again.
# The routine for those who follow the hero, once for each step. r0 = who
follow_step = add(f"""
    push {{r4, lr}}
    adds r4, r0, #0
    adds r0, #0x62
    ldrb r1, [r0]
    // a new animation is about to start
    ldrb r2, [r0, #2]
    lsls r2, r2, #30
    bne usual
    subs r0, #2
    ldrb r2, [r0]
    cmp r2, #9
    beq smeagol
    cmp r2, #5
    bne usual
    cmp r1, #6
    beq faster
    b usual
smeagol:
    cmp r1, #6
    beq faster
    cmp r1, #0x31
    beq faster
    cmp r1, #0x30
    beq faster
    cmp r1, #0x22
    bne usual
faster:
    ldr r0, ={SAVE_COMPANIONS}
    ldrb r0, [r0]
    cmp r0, #117
    bne usual
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne usual
    adds r0, r4, #0
    adds r0, #0xf0
    ldrh r0, [r0]
    cmp r0, #{KIND}
    bne usual
    // The game does this once for each step, so now it happens twice.
    adds r0, r4, #0
    bl {game.animate}
usual:
    adds r0, r4, #0
    bl {game.follow_step}
    pop {{r4, pc}}
""")
assert called_from(0xA07E) == game.follow_step
call(0xA07E, follow_step)
swap_area()
