"""When to autosave, and Continue on the main menu."""

# Rare items could be found only once per hero. Leave out the check and the mark.
patch_one(0x3A9FE, "mov r8, r8")
patch_one(0x2F624, "mov r8, r8")
# Latch a level gain in the native XP loop. The normal gameplay
# hook consumes it after XP rollover and point awards have finished.
# Level 52, stored as 51, is the last one: drop the points that are left.
hook(
    0x10734,
    f"""
    strb r1, [r2]
    cmp r1, #51
    bne more
    movs r6, #0
more:
    // r7 = player: only the one at this console
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r7, r0
    bne resume
    ldr r0, ={LEVEL_GAINED}
    movs r1, #1
    strb r1, [r0]
resume:
    ldrb r0, [r4]
    bx lr
""",
)
# Only reached after the game's death and input-lock checks. In link play each console saves
# the hero of its own player. That takes a quarter of a frame and changes nothing in the
# level, so the other console does not have to know. r5 = this player.
hook(
    0x31F18,
    f"""
    push {{r0, r1, r2, r3, r4, r5, r6, r7, lr}}
    ldr r4, ={AUTOSAVE_TIMER}
    ldr r0, ={SAVE_AUTOSAVE_ON}
    ldrb r0, [r0]
    cmp r0, #117
    bne done
    ldr r5, ={LOCAL_PLAYER}
    ldrb r5, [r5]
    // link play: back from backpack 2, but not changed back yet
    ldr r0, ={BAG_NUMBER}
    ldr r0, [r0]
    cmp r0, #0
    bne done
    ldr r0, ={NEXT_SCREEN}
    ldr r0, [r0]
    cmp r0, #1
    bne done
    ldr r0, ={GAME_FLAGS}
    ldr r0, [r0]
    ldr r1, =0x40082000
    tst r0, r1
    bne away
    // 0x4000: set for good in link play. Without a link, do not save either.
    movs r1, #1
    lsls r1, r1, #14
    ands r1, r0
    lsrs r1, r1, #9
    movs r2, #32
    ands r2, r0
    cmp r1, r2
    bne away
    // Bonus Maps (128) and link play (32): the game keeps the campaign level aside
    // there and puts it back into every record it builds.
    movs r1, #160
    tst r0, r1
    beq story
    ldr r0, ={CAMPAIGN_LEVEL}
    lsls r1, r5, #3
    ldrh r0, [r0, r1]
    cmp r0, #129
    bls story
away:
    b done
story:
    ldr r0, ={HERO_HEALTH}
    movs r1, #214
    lsls r1, r1, #1
    muls r1, r5
    ldrh r0, [r0, r1]
    lsls r0, r0, #16
    bmi done
    cmp r0, #0
    beq done
    ldr r0, ={PLAYER_KEYS}
    lsls r1, r5, #1
    ldrh r0, [r0, r1]
    movs r1, #12
    tst r0, r1
    bne done
    ldr r0, ={LEVEL}
    ldr r0, [r0]
    cmp r0, #129
    bhi done
    adds r0, #1
    ldr r1, [r4, #4]
    str r0, [r4, #4]
    ldr r3, ={LEVEL_GAINED}
    ldrb r2, [r3]
    cmp r2, #1
    bne normalmap
    movs r2, #0
    strb r2, [r3]
    movs r2, #1
    str r2, [r4]
    b timing
normalmap:
    cmp r1, #0
    beq reset
    cmp r0, r1
    beq timing
    movs r0, #60
    str r0, [r4]
    subs r4, #1
    movs r0, #0
    strb r0, [r4]
    b done
timing:
    subs r4, #1
    ldrb r2, [r4]
    cmp r2, #30
    bhs cap
    adds r2, #1
cap:
    movs r0, #128
    orrs r0, r2
    strb r0, [r4]
    adds r4, #1
    ldr r0, [r4]
    cmp r0, #1
    bls due
    ldr r1, =1800
    cmp r0, r1
    bhi reset
    subs r0, #1
    str r0, [r4]
    bne done
due:
    cmp r2, #30
    blo done
    bl {saveauto}
    cmp r0, #0
    bne reset
    movs r0, #30
    str r0, [r4]
    b done
reset:
    ldr r0, =1800
    str r0, [r4]
done:
    pop {{r0, r1, r2, r3, r4, r5, r6, r7}}
    ldr r2, ={PLAYER_KEYS}
    lsls r0, r3, #1
    pop {{pc}}
""",
)
# Title screen: move an old autosave once, then look for the newest save.
wrap(
    0x4809E,
    0x16BDC,
    after=f"""
    ldr r0, ={AUTO_PAGE_OPEN}
    movs r1, #0
    str r1, [r0]
    str r1, [r0, #8]
    subs r0, #1
    strb r1, [r0]
    bl {startup}
""",
)
# Continue is logical index 7, rendered one line above index 0.
patch_one(0x48156, "cmp r4, #7")
patch_one(0x48438, "movs r2, #7")
for a in [0x48526, 0x4845E, 0x48490]:
    hook(
        a,
        f"""
    push {{lr}}
    cmp r0, #19
    bne old
    movs r5, #88
    bl {label}
    pop {{pc}}
old:
    bl {name}
    pop {{pc}}
""",
    )
# Never treat an empty bank as a manual slot.
wrap(
    0x3061C,
    0x3CCBC,
    after=f"""
    ldr r0, ={AUTO_PAGE_OPEN}
    movs r1, #0
    strb r1, [r0]
""",
)
# Choosing a line of the main menu: 7 is Continue, 6 is Mods.
hook(
    0x48210,
    f"""
    push {{r4, lr}}
    ldr r0, [r5, #8]
    cmp r0, #7
    bne check
    ldr r4, ={SAVE_STATE}
    ldrb r0, [r4, #{NEWEST_KIND}]
    cmp r0, #0
    beq none
    cmp r0, #2
    bne open
    // Open Load Game on the page and slot of the newest manual save.
    ldrb r0, [r4, #{NEWEST_PLACE}]
    lsrs r1, r0, #2
    ldr r2, ={SAVE_PAGE}
    str r1, [r2]
    lsls r0, r0, #30
    lsrs r0, r0, #30
    ldr r2, ={LAST_SLOT}
    strb r0, [r2]
open:
    ldr r0, ={CONTINUE_CHOSEN}
    movs r1, #1
    strb r1, [r0]
    movs r0, #1
    str r0, [r5, #8]
    b old
none:
    movs r0, #5
    bl {game.play_sound}
    pop {{r4, pc}}
check:
    cmp r0, #6
    bne old
    movs r0, #1
    bl {guide}
    pop {{r4, pc}}
old:
    bl {game.choose_title_row}
    pop {{r4, pc}}
""",
)
# The save screen clears a card at the column of its text.
patch(
    0x30DF0,
    """
    mov r0, r8
    lsrs r1, r0, #3
""",
)
# Keep the highlight legible but dim Continue when there is nothing to load.
for addr in (0x48532, 0x4846A, 0x4849C):
    hook(
        addr,
        f"""
    push {{lr}}
    cmp r5, #88
    bne render
    ldr r3, ={SAVE_STATE+NEWEST_KIND}
    ldrb r3, [r3]
    cmp r3, #0
    bne render
    cmp r1, #0
    beq render
    movs r1, #6
render:
    bl {game.text_colour}
    pop {{pc}}
""",
    )
