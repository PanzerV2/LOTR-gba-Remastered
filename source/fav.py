"""Locking items.

The save has room for 256 locked items. Each is the item itself, 4 bytes, so
identical items share a lock. The number of arrows in a quiver does not count.
"""

# Locks: the first byte decides most records. 0xff marks an empty one,
# because a stored item never has 15 in its low four bits.
favorite = add(f"""
    push {{r1, r2, r3, r4, r5, r6, r7, lr}}
    adds r7, r0, #0
    cmp r7, #2
    bne character
    adds r5, r1, #0
    movs r7, #0
    b packed
character:
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r0, [r0]
    cmp r0, #15
    bhi none
    lsls r0, r0, #2
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    movs r2, #214
    lsls r2, r2, #1
    muls r1, r2
    adds r0, r0, r1
    ldr r1, ={HERO_ITEMS}
    ldr r5, [r1, r0]
packed:
    lsls r0, r5, #28
    lsrs r0, r0, #28
    cmp r0, #15
    beq none
    // Arrows (kind 7) keep their number in the third byte. Take 255 for it, here
    // and in the list, so that shooting does not change the item.
    cmp r0, #7
    bne notarrows
    movs r0, #255
    lsls r0, r0, #16
    orrs r5, r0
notarrows:
    ldr r1, ={SAVE_LOCKS_LAST}
    ldr r2, ={SAVE_LOCKS}
    movs r6, #0
    lsls r4, r5, #24
    lsrs r4, r4, #24
scan:
    ldrb r3, [r1]
    cmp r3, r4
    beq whole
    cmp r3, #255
    bne next
    cmp r6, #0
    bne next
    adds r6, r1, #0
    b next
whole:
    ldrb r0, [r1, #3]
    lsls r0, r0, #8
    ldrb r3, [r1, #2]
    orrs r0, r3
    lsls r0, r0, #8
    ldrb r3, [r1, #1]
    orrs r0, r3
    lsls r0, r0, #8
    orrs r0, r4
    lsls r3, r4, #28
    lsrs r3, r3, #28
    cmp r3, #7
    bne compare
    movs r3, #255
    lsls r3, r3, #16
    orrs r0, r3
compare:
    cmp r0, r5
    beq found
next:
    subs r1, #4
    cmp r1, r2
    bhs scan
    cmp r7, #0
    beq none
    cmp r6, #0
    beq none
    adds r1, r6, #0
    b write
found:
    movs r0, #1
    cmp r7, #0
    beq done
    movs r5, #0
    mvns r5, r5
write:
    movs r4, #0
save:
    strb r5, [r1, r4]
    lsrs r5, r5, #8
    adds r4, #1
    cmp r4, #4
    blo save
    // Have the padlocks looked up again.
    ldr r1, ={LOCKS_SEEN}
    movs r0, #0
    str r0, [r1]
none:
    movs r0, #0
done:
    pop {{r1, r2, r3, r4, r5, r6, r7, pc}}
""")
# SELECT in the backpack: lock or unlock the item under the cursor.
hook(
    0x2A844,
    f"""
    push {{lr}}
    ldrh r1, [r1, r0]
    cmp r1, #4
    bne done
    movs r0, #1
    bl {favorite}
    movs r1, #1
done:
    pop {{pc}}
""",
)
# Item menu: a fifth line, Compare, or a sixth in link play, where Trade (34) is the fifth
# (see compare.py), and "Locked" where Discard (317) would be.
hook(
    0x2C630,
    f"""
    push {{lr}}
    cmp r0, #34
    bne notfifth
    ldr r1, ={GAME_FLAGS}
    ldr r1, [r1]
    lsls r1, r1, #26
    bmi normal
compare:
    ldr r0, ={string("Compare")}
    bl {local_text}
    pop {{pc}}
notfifth:
    ldr r1, =321
    cmp r0, r1
    beq compare
    subs r1, #4
    cmp r0, r1
    bne normal
    movs r0, #0
    bl {favorite}
    cmp r0, #0
    ldr r0, =317
    beq normal
    ldr r0, ={string("Locked")}
    bl {local_text}
    pop {{pc}}
normal:
    bl {game.text}
    pop {{pc}}
""",
)
# Choosing that line does nothing for a locked item.
hook(
    0x2A9D8,
    f"""
    push {{lr}}
    ldr r0, ={SCREEN_CURSOR}
    ldr r0, [r0]
    cmp r0, #1
    bne normal
    movs r0, #0
    bl {favorite}
    cmp r0, #0
    beq normal
    movs r0, #2
    bl {game.play_sound}
    pop {{pc}}
normal:
    bl {game.discard_item}
    pop {{pc}}
""",
)
# Help below an empty square.
hook(
    0x2A894,
    f"""
    push {{lr}}
    ldr r0, ={string("Press SELECT on an item to lock or unlock it.")}
    bl {local_text}
    pop {{pc}}
""",
)
