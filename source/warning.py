"""The first screen of the game, and the warning about a save of another version.

Heroes of the original game and of the 72-slot edition are stored in the same way,
so nothing has to be converted. But a player should make a backup first. Until
the answer is yes nothing is written, see foreign and mend in saves.py.

The warning is the Options screen without its lines. OLD_SAVE is 1 for the question
and 2 after a no. SCREEN_CURSOR is 0 on Yes and 1 on No.
"""

# Height and font of every line, all in the middle of the screen
question_lines = [(4, 2), (26, 1), (36, 1), (54, 1), (64, 1), (82, 1), (92, 1), (112, 1)]
answer_lines = [(24, 2), (58, 1), (70, 1), (112, 1)]
assert len(question_lines) == len(OLD_SAVE_QUESTION["en"])
assert len(answer_lines) == len(OLD_SAVE_ANSWER["en"])
warnlook = data(bytes(sum(question_lines + answer_lines, ())))
warntext = strings(
    list(zip(*OLD_SAVE_QUESTION.values())) + list(zip(*OLD_SAVE_ANSWER.values())), 52
)
# Yes and No, the selected one in white. They have tiles of their own, so they can
# be drawn again at any time.
CHOICE_TILES, CHOICE_X, CHOICE_Y = 740, 90, 130
choices = add(f"""
    push {{r4, lr}}
    sub sp, #4
    movs r4, #0
choice:
    movs r1, #3
    ldr r2, ={SCREEN_CURSOR}
    ldr r2, [r2]
    cmp r2, r4
    bne colour
    movs r1, #0
colour:
    movs r0, #2
    bl {mixed_colour}
    // texts 78 and 79 of the game: Yes and No
    adds r0, r4, #0
    adds r0, #78
    bl {game.text}
    adds r3, r0, #0
    movs r0, #1
    str r0, [sp]
    movs r1, #60
    muls r1, r4
    adds r1, #{CHOICE_X}
    movs r2, #14
    muls r2, r4
    ldr r0, ={CHOICE_TILES}
    adds r0, r0, r2
    movs r2, #{CHOICE_Y}
    bl {game.draw_text}
    adds r4, #1
    cmp r4, #2
    blo choice
    add sp, #4
    pop {{r4, pc}}
""")
# Empty the text layer and draw the question or the answer to a no.
warnpage = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #4
    ldr r0, ={VRAM+0xE000}
    movs r1, #0
    movs r2, #160
    lsls r2, r2, #1
empty:
    stm r0!, {{r1}}
    subs r2, #1
    bne empty
    ldr r4, ={warnlook}
    ldr r5, ={warntext}
    movs r6, #{len(question_lines)}
    ldr r0, ={OLD_SAVE}
    ldrb r0, [r0]
    cmp r0, #1
    beq first
    adds r4, #{2*len(question_lines)}
    movs r0, #52
    muls r0, r6
    adds r5, r5, r0
    movs r6, #{len(answer_lines)}
first:
    movs r7, #226
line:
    ldrb r0, [r4, #1]
    movs r1, #3
    bl {mixed_colour}
    movs r0, #1
    str r0, [sp]
    adds r0, r7, #0
    movs r1, #120
    ldrb r2, [r4]
    adds r3, r5, #0
    bl {game.draw_text}
    adds r7, r0, #0
    adds r4, #2
    adds r5, #52
    subs r6, #1
    bne line
    ldr r0, ={OLD_SAVE}
    ldrb r0, [r0]
    cmp r0, #1
    bne done
    bl {choices}
done:
    add sp, #4
    pop {{r4, r5, r6, r7, pc}}
""")
# When the Options screen opens: the warning in place of the title,
hook(
    0x36978,
    f"""
    push {{r4, lr}}
    ldr r4, ={OLD_SAVE}
    ldrb r4, [r4]
    cmp r4, #0
    beq title
    ldr r0, ={SCREEN_CURSOR}
    movs r1, #1
    str r1, [r0]
    bl {warnpage}
    pop {{r4, pc}}
title:
    sub sp, #4
    str r7, [sp]
    bl {game.draw_text}
    add sp, #4
    pop {{r4, pc}}
""",
)
# and none of the lines.
hook(
    0x36A2C,
    f"""
    push {{lr}}
    ldr r2, ={OLD_SAVE}
    ldrb r2, [r2]
    cmp r2, #0
    bne out
    bl {row}
out:
    pop {{pc}}
""",
)
# Open the first screen: the warning, the choice of a language, the title or the
# logos.
firstscreen = add(f"""
    push {{lr}}
    ldr r0, ={OLD_SAVE}
    ldrb r0, [r0]
    cmp r0, #0
    beq known
    movs r0, #6
    b open
known:
    ldr r0, ={SAVE_HEAD+0x35}
    ldrb r0, [r0]
    cmp r0, #0
    bne chosen
    movs r0, #18
    b open
chosen:
    ldr r0, ={SAVE_SKIP_INTRO}
    ldrb r0, [r0]
    cmp r0, #117
    beq skip
    movs r0, #2
    b open
skip:
    movs r0, #5
open:
    bl {game.open_screen}
    pop {{pc}}
""")
patch_one(0x33112, "b 0x3312c")
call(0x3312C, firstscreen)
patch_one(0x33130, "mov r8, r8")
# Yes: from now on this is a save of ours. Number it, let the game check and read
# it again, and go on as usual.
accept = add(f"""
    push {{lr}}
    bl {nextnumber}
    bl {game.load_save}
    ldr r0, ={OLD_SAVE}
    movs r1, #0
    strb r1, [r0]
    bl {keepslots}
    bl {game.read_records}
    bl {firstscreen}
    pop {{pc}}
""")
# One frame of the Options screen, or of the warning.
warnkeys = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={OLD_SAVE}
    ldrb r0, [r4]
    cmp r0, #0
    bne ours
    bl {game.options_keys}
    pop {{r4, r5, pc}}
ours:
    ldr r5, ={KEYS_NEW}
    ldrh r5, [r5]
    ldr r1, ={SCREEN_CURSOR}
    cmp r0, #1
    bne answered
    lsls r0, r5, #30
    beq arrows
    bmi no
    // A
    ldr r0, [r1]
    cmp r0, #0
    bne no
    movs r0, #3
    bl {game.play_sound}
    bl {accept}
    b done
no:
    movs r0, #2
    strb r0, [r4]
    b back
arrows:
    movs r0, #48
    ands r0, r5
    beq done
    ldr r0, [r1]
    movs r2, #1
    eors r0, r2
    str r0, [r1]
    bl {choices}
    movs r0, #2
    bl {game.play_sound}
    b done
answered:
    // A or B: ask again, with No selected
    lsls r0, r5, #30
    beq done
    movs r0, #1
    strb r0, [r4]
    str r0, [r1]
back:
    bl {warnpage}
    movs r0, #4
    bl {game.play_sound}
done:
    bl {game.finish_sprites}
    pop {{r4, r5, pc}}
""")
assert struct.unpack_from("<I", rom, 0x6C828 + 6 * 12 + 4)[0] == ROM_START + 1 + game.options_keys
struct.pack_into("<I", rom, 0x6C828 + 6 * 12 + 4, ROM_START + 1 + warnkeys)
