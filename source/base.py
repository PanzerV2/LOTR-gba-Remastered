"""Backpack 2, and saving to battery memory instead of the original save chip."""

# Exchange the backpack in use with the other one and remember which is which.
swap = add(f"""
    push {{r0, r1, r2, r3, r4, r5, lr}}
    ldr r0, ={BAG_NUMBER}
    ldr r1, [r0]
    movs r2, #1
    eors r1, r2
    str r1, [r0]
    adds r0, #4
    ldr r1, ={BACKPACK}
    movs r2, #8
loop:
    ldr r3, [r0]
    ldr r4, [r1]
    stm r0!, {{r4}}
    stm r1!, {{r3}}
    subs r2, #1
    bne loop
    pop {{r0, r1, r2, r3, r4, r5, pc}}
""")
# Leaving the backpack with L or R. Backpack 2 is an extra stop next to screen 15:
# swap the bags and open the backpack (screen 10) again.
hook(
    0x2A99C,
    f"""
    push {{lr}}
    ldr r2, ={PLAYERS}
    ldrb r2, [r2]
    ldr r1, ={BAG_NUMBER}
    ldr r1, [r1]
    cmp r2, #1
    bne linked
    cmp r1, #0
    bne second
    cmp r0, #15
    bne done
    b change
second:
    cmp r0, #15
    beq restore
change:
    movs r0, #10
restore:
    bl {swap}
done:
    bl {game.open_screen}
    pop {{pc}}
linked:
    // L from backpack 2 or R from backpack 1: change them, on both consoles. Leaving
    // backpack 2 to the right needs no change, the next page is the same for both.
    subs r0, #14
    cmp r0, r1
    bne turn
    adds r0, #14
    b done
turn:
    movs r0, #1
    eors r0, r1
    movs r1, #10
    bl {changebag}
    pop {{pc}}
""",
)
# In link play, coming back from the pages next to it: r0 = page to open. From screen 14
# that is backpack 1, from screen 15 backpack 2.
for address, bag in ((0x277DC, 0), (0x4178A, 1)):
    hook(
        address,
        f"""
    push {{lr}}
    cmp r0, #10
    bne open
    ldr r1, ={PLAYERS}
    ldrb r1, [r1]
    cmp r1, #1
    beq open
    ldr r1, ={BAG_NUMBER}
    ldrb r1, [r1]
    cmp r1, #{bag}
    beq open
    movs r0, #{bag}
    movs r1, #10
    bl {changebag}
    pop {{pc}}
open:
    bl {game.open_screen}
    pop {{pc}}
""",
    )
# Leaving it in any other way: put backpack 1 back first. In link play that happens when
# the player is back in the level.
hook(
    0x2A9BE,
    f"""
    push {{lr}}
    ldr r3, ={PLAYERS}
    ldrb r3, [r3]
    cmp r3, #1
    bne done
    ldr r3, ={BAG_NUMBER}
    ldr r3, [r3]
    cmp r3, #1
    bne done
    bl {swap}
done:
    bl {game.open_screen_with}
    pop {{pc}}
""",
)
# Heading: add the number, "Backpack 1" or "Backpack 2".
hook(
    0x2A6CC,
    f"""
    push {{lr}}
    bl {game.text}
    adds r1, r0, #0
loop:
    ldrb r2, [r1]
    cmp r2, #0
    beq end
    adds r1, #1
    b loop
end:
    movs r2, #32
    strb r2, [r1]
    ldr r2, ={BAG_NUMBER}
    ldrb r2, [r2]
    adds r2, #49
    strb r2, [r1, #1]
    movs r2, #0
    strb r2, [r1, #2]
    pop {{pc}}
""",
)
# Empty the other backpack.
clear = add(f"""
    push {{r0, r1, r2, lr}}
    ldr r0, ={BAG_NUMBER}
    movs r1, #0
    stm r0!, {{r1}}
    mvns r1, r1
    movs r2, #8
loop:
    stm r0!, {{r1}}
    subs r2, #1
    bne loop
    pop {{r0, r1, r2, pc}}
""")
# The game empties all items of a hero: also those of backpack 2.
hook(
    0x47F2C,
    f"""
    push {{lr}}
    bl {clear}
    bl {game.clear_items}
    pop {{pc}}
""",
)
# The game gives a new hero his first items: start with an empty backpack 2.
hook(
    0x31024,
    f"""
    push {{lr}}
    bl {clear}
    bl {game.starting_items}
    pop {{pc}}
""",
)
# A new item goes to the first empty square. After squares 8 to 15 of the backpack in use,
# continue with 16 to 23, the other one. r2 = player * 428, r4 = player
hook(
    0x2AE56,
    f"""
    lsls r0, r0, #24
    lsrs r3, r0, #24
    cmp r3, #16
    beq other
    bx lr
other:
    push {{lr}}
    adds r0, r4, #0
    bl {otherof}
    adds r6, r0, #0
    subs r6, #{0x7C-4}
    subs r6, r6, r2
    pop {{pc}}
""",
)
patch(0x2AE5A, "cmp r3, #23")
# Coming from screen 15 on the other side: start with backpack 2. Not in link play.
hook(
    0x2A4EA,
    f"""
    push {{lr}}
    ldr r0, ={PREVIOUS_SCREEN}
    ldr r0, [r0]
    cmp r0, #15
    bne skip
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne skip
    bl {swap}
skip:
    bl {game.link_state}
    pop {{pc}}
""",
)
# Some items work from the backpack. When the game goes through all items to add up their
# bonuses, include the other backpack too. r4 = square, r5 = player -> r0 = where the
# item is, counted from HERO_ITEMS
hook(
    0x2AC7C,
    f"""
    lsls r0, r4, #2
    cmp r4, #16
    bhs other
    adds r0, r0, r7
    bx lr
other:
    push {{r0, lr}}
    adds r0, r5, #0
    bl {otherof}
    pop {{r1}}
    adds r0, r0, r1
    ldr r1, ={HERO_ITEMS+64-4}
    subs r0, r0, r1
    pop {{pc}}
""",
)
patch(0x2ACBE, "lsls r0, r0, #24\nlsrs r4, r0, #24")
patch(0x2ACC2, "cmp r4, #23")
# Items of the other backpack: swap the bags while the game looks at them. r2 = player
passive = add(f"""
    push {{r4, lr}}
    cmp r1, #16
    blo normal
    subs r1, #8
    adds r4, r2, #0
    push {{r0}}
    adds r0, r4, #0
    bl {swapof}
    pop {{r0}}
    bl {game.apply_bonuses}
    adds r0, r4, #0
    bl {swapof}
    pop {{r4, pc}}
normal:
    bl {game.apply_bonuses}
    pop {{r4, pc}}
""")
call(0x2ACB8, passive)
call(0x2AE4A, passive)
# --- Saving. The game used an EEPROM chip, in blocks of 8 bytes. Save to battery
# RAM (SRAM) instead, with the same blocks and the same order of bytes. Emulators
# look for this name to choose the kind of save.
rom[0x281FAC : 0x281FAC + 11] = b"SRAM_V113\0\0"
for write, a in enumerate((0x3CF10, 0x3CF40)):
    d = add(
        f"""
    push {{r4, r5, r6, r7, lr}}
    lsls r0, r0, #3
    ldr r3, ={SAVE}
    adds r0, r0, r3
    lsls r1, r1, #3
    movs r3, #7
loop:
    subs r1, #1
    adds r4, r1, #0
    eors r4, r3
"""
        + (
            """
    ldrb r5, [r2, r1]
    strb r5, [r0, r4]
"""
            if write
            else """
    ldrb r5, [r0, r4]
    strb r5, [r2, r1]
"""
        )
        + """
    cmp r1, #0
    bne loop
    movs r0, #0
    pop {r4, r5, r6, r7, pc}
"""
    )
    patch(
        a,
        f"""
    ldr r3, =0x{0x8000001+d:x}
    bx r3
""",
    )
# --- Backpack 2 in manual saves. Everything from here to the end of this file is no
# longer called: saves.py and loadgame.py replaced it. It stays so that the build
# remains the same.
slot = add(f"""
    ldr r2, ={SAVE_PAGE}
    ldr r2, [r2]
    lsls r2, r2, #2
    adds r1, r1, r2
    lsls r1, r1, #6
    ldr r2, ={BAG_COPY_1}
    adds r1, r1, r2
    bx lr
""")
for addr in (0x30F7C, 0x3105E):
    hook(
        addr,
        f"""
    push {{r0, r1, lr}}
    bl {slot}
    ldr r2, ={OTHER_BAG}
    movs r3, #31
loop:
    ldrb r0, [r2, r3]
    strb r0, [r1, r3]
    subs r3, #1
    bpl loop
    adds r1, #32
    movs r0, #173
    strb r0, [r1]
    pop {{r0, r1}}
    bl {game.write_slot}
    pop {{pc}}
""",
    )
hook(
    0x314A8,
    f"""
    push {{r0, r1, lr}}
    bl {clear}
    ldr r1, ={SCREEN_CURSOR}
    ldr r1, [r1]
    bl {slot}
    adds r2, r1, #0
    adds r2, #32
    ldrb r2, [r2]
    cmp r2, #173
    bne skip
    ldr r2, ={OTHER_BAG}
    movs r3, #31
loop:
    ldrb r0, [r1, r3]
    strb r0, [r2, r3]
    subs r3, #1
    bpl loop
skip:
    pop {{r0, r1}}
    bl {game.unpack_hero}
    pop {{pc}}
""",
)
