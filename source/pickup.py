"""How many gems were just picked up, at the right end of the bar for item names.

With Auto Pickup Gems the hero takes them while walking, so their number never shows
on its own. Everything picked up while the text is on the screen is added up, and each
time it stays for another 1.5 seconds. In link play every player sees only his own.
"""

SHOWN_FOR = XP_STEPS  # steps of the game, 30 per second
FIRST_CELL = VRAM_HUD + 0x2800 + 64 * 19 + 2 * 3  # the bar: 24 cells from column 3, line 19
# The game draws a name from tile 16 on, one tile for each cell. Ours use the tile before
# that, 15 for the first cell, so both can show and it is easy to see whose a cell is.
OUR_TILE = 15
RIGHT_END = 214

swap_area()
# Where gems are added. r5 = player, r4 = his gems before, r1 = the new sum
hook(
    0x2F7E2,
    f"""
    push {{r1, r2, r3, lr}}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r5
    bne done
    ldr r0, ={SAVE_OPTIONS}
    ldrb r0, [r0]
    lsls r0, r0, #31
    bmi done
    // no more than fits
    ldr r3, =65535
    cmp r1, r3
    bls sum
    adds r1, r3, #0
sum:
    subs r1, r1, r4
    beq done
    ldr r2, ={GEMS_SHOWN}
    ldrh r0, [r2]
    adds r1, r1, r0
    cmp r1, r3
    bls store
    adds r1, r3, #0
store:
    strh r1, [r2]
    movs r0, #{SHOWN_FOR+1}
    strb r0, [r2, #{GEMS_TIME-GEMS_SHOWN}]
    strb r0, [r2, #{GEMS_CHANGED-GEMS_SHOWN}]
done:
    pop {{r1, r2, r3}}
    // what was here
    ldr r0, =65534
    cmp r1, r0
    pop {{pc}}
""",
)
# A new level starts without it, and without the number of xp.py.
wrap(
    0x31D00,
    game.setup_bars,
    before=f"""
    ldr r2, ={GEMS_SHOWN}
    movs r3, #0
    str r3, [r2]
    ldr r2, ={XP_NUMBER}
    strb r3, [r2, #4]
""",
)
one_gem, more_gems = string(" Gem"), string(" Gems")
# At every step, after the game has drawn the name of an item. r0 = player
show_gems = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #24
    adds r4, r0, #0
    ldr r5, ={GEMS_SHOWN}
    ldrb r6, [r5, #{GEMS_TIME-GEMS_SHOWN}]
    cmp r6, #0
    beq out
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r4
    bne out
    // the bars are hidden
    ldr r0, ={GAME_FLAGS}
    ldr r0, [r0]
    lsls r0, r0, #9
    bmi out
    ldr r0, ={TEXT_LAYOUT}
    ldr r0, [r0]
    ldr r1, ={VRAM_HUD+0x2800}
    cmp r0, r1
    bne out
    ldr r7, ={FIRST_CELL}
    subs r6, #1
    strb r6, [r5, #{GEMS_TIME-GEMS_SHOWN}]
    beq erase
    ldrb r0, [r5, #{GEMS_CHANGED-GEMS_SHOWN}]
    cmp r0, #0
    bne erase
    // Still there? Otherwise the game has cleared the bar.
    ldrh r0, [r7, #46]
    cmp r0, #{OUR_TILE+23}
    beq out
    b draw
erase:
    movs r2, #23
cell:
    lsls r3, r2, #1
    ldrh r0, [r7, r3]
    adds r1, r2, #{OUR_TILE-8}
    adds r1, #8
    cmp r0, r1
    bne next
    ldr r1, ={EMPTY_BAR}
    ldrh r0, [r1, r3]
    adds r0, #5
    strh r0, [r7, r3]
next:
    subs r2, #1
    bpl cell
    movs r0, #0
    strb r0, [r5, #{GEMS_CHANGED-GEMS_SHOWN}]
    cmp r6, #0
    bne draw
    strh r0, [r5]
    b out
draw:
    mov r1, sp
    movs r0, #43
    strb r0, [r1]
    adds r1, #1
    ldrh r0, [r5]
    bl {game.number_text}
    mov r4, sp
end:
    adds r4, #1
    ldrb r0, [r4]
    cmp r0, #0
    bne end
    ldr r0, ={one_gem}
    ldrh r1, [r5]
    cmp r1, #1
    beq word
    ldr r0, ={more_gems}
word:
    bl {local_text}
letter:
    ldrb r1, [r0]
    strb r1, [r4]
    adds r0, #1
    adds r4, #1
    cmp r1, #0
    bne letter
    mov r0, sp
    bl {game.text_width}
    movs r6, #{RIGHT_END}
    subs r6, r6, r0
    // Room for it, and one empty cell to the left? A long name stays, without ours.
    lsrs r4, r6, #3
    subs r4, #4
    adds r2, r4, #0
free:
    lsls r3, r2, #1
    ldrh r0, [r7, r3]
    ldr r1, ={EMPTY_BAR}
    ldrh r1, [r1, r3]
    adds r1, #5
    cmp r0, r1
    bne out
    adds r2, #1
    cmp r2, #24
    bne free
    // The game has just chosen the font. Only borrow the colour.
    ldr r5, ={TEXT_COLOUR}
    ldr r7, [r5]
    movs r0, #1
    str r0, [r5]
    adds r0, r4, #{OUR_TILE-14}
    adds r0, #15
    adds r1, r6, #0
    movs r2, #152
    mov r3, sp
    bl {game.draw_page_number}
    str r7, [r5]
out:
    add sp, #24
    pop {{r4, r5, r6, r7, pc}}
""")
wrap(
    0x28B6A,
    game.draw_name,
    before="push {r0}",
    after=f"""
    pop {{r0}}
    bl {show_gems}
""",
)
swap_area()
