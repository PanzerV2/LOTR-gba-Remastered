"""Move Item, from one backpack to the other.

The game moves an item with a second cursor: the first one stays on the item, A exchanges
it with what is under the second. While it waits for that, L and R turn to the other
backpack now, with the item still in hand. ITEM_IN_HAND remembers where it came from, and
nothing changes before A is pressed. An item that is in the way goes back to that square,
so this also works when both backpacks are full.
"""

swap_area()
# Is the item in hand from the other backpack? r0 = its square there, or 0. Sets the flags.
from_other = add(f"""
    ldr r0, ={ITEM_IN_HAND}
    ldrb r0, [r0]
    cmp r0, #0
    beq no
    ldr r1, ={BAG_NUMBER}
    ldrb r1, [r1]
    lsrs r2, r0, #4
    cmp r1, r2
    beq no
    movs r1, #15
    ands r0, r1
    bx lr
no:
    movs r0, #0
    bx lr
""")
# r0 = square: put the first cursor there, in case it was hidden
first_cursor = add(f"""
    push {{r4, r5, lr}}
    adds r5, r0, #0
    ldr r4, ={BAG_CURSOR}
    ldr r4, [r4]
    adds r0, r4, #0
    adds r0, #0x62
    strb r5, [r0]
    lsls r2, r5, #3
    ldr r0, ={SQUARE_PLACES}
    adds r2, r2, r0
    ldr r1, [r2]
    ldr r2, [r2, #4]
    lsls r1, r1, #16
    lsls r2, r2, #16
    adds r0, r4, #0
    bl {game.place_object}
    adds r4, #0xe8
    ldr r0, [r4]
    movs r1, #129
    orrs r0, r1
    str r0, [r4]
    adds r0, r5, #0
    bl {game.cursor_look}
    pop {{r4, r5, pc}}
""")
hint = add(f"""
    push {{r4, lr}}
    sub sp, #8
    ldr r0, ={string("Press L or R to take it to the other backpack.")}
    bl {local_text}
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #19
    movs r1, #121
    movs r2, #80
    movs r3, #118
    bl {game.draw_paragraph}
    add sp, #8
    pop {{r4, pc}}
""")
# Move Item was chosen in the menu.
wrap(
    0x2C8FE,
    game.target_cursor,
    after=f"""
    ldr r0, ={ITEM_IN_HAND}
    movs r1, #0
    strb r1, [r0]
    bl {hint}
""",
)
# L or R meanwhile: turn to the other backpack. r1 = buttons, r7 = square of the first
# cursor. Changing backpacks works as in base.py.
hook(
    0x2ABA4,
    f"""
    push {{r4, lr}}
    adds r4, r1, #0
    lsls r0, r1, #22
    lsrs r0, r0, #30
    beq done
    movs r4, #0
    bl {from_other}
    bne turn
    ldr r1, ={BAG_NUMBER}
    ldrb r1, [r1]
    lsls r1, r1, #4
    orrs r1, r7
    ldr r0, ={ITEM_IN_HAND}
    strb r1, [r0]
turn:
    movs r0, #2
    bl {game.play_sound}
    ldr r1, ={GAME_FLAGS}
    ldr r0, [r1]
    movs r2, #128
    lsls r2, r2, #12
    orrs r0, r2
    str r0, [r1]
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne linked
    bl {swap}
    movs r0, #10
    bl {game.open_screen}
    b done
linked:
    ldr r0, ={BAG_NUMBER}
    ldrb r0, [r0]
    movs r1, #1
    eors r0, r1
    movs r1, #10
    bl {changebag}
done:
    adds r1, r4, #0
    movs r0, #240
    ands r0, r1
    pop {{r4, pc}}
""",
)
# The page opens, about to describe square 8: go on with the item in hand.
hook(
    0x2A6EA,
    f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    ldr r5, ={ITEM_IN_HAND}
    ldrb r0, [r5]
    cmp r0, #0
    beq normal
    ldr r0, ={PREVIOUS_SCREEN}
    ldr r0, [r0]
    cmp r0, #10
    beq go
    movs r0, #0
    strb r0, [r5]
normal:
    adds r0, r4, #0
    bl {game.describe_item}
    b out
go:
    ldr r1, ={SCREEN_STATE}
    movs r0, #6
    str r0, [r1]
    movs r0, #0
    bl {game.target_cursor}
    bl {from_other}
    bne other
    // back where it is: as before
    ldrb r0, [r5]
    movs r1, #15
    ands r0, r1
    bl {first_cursor}
    bl {hint}
    b out
other:
    // Describe the item in hand, as if it was in square 8. The first cursor hides.
    lsls r0, r0, #2
    ldr r6, ={OTHER_BAG-32}
    adds r6, r6, r0
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r1, #214
    lsls r1, r1, #1
    muls r0, r1
    ldr r7, ={BACKPACK}
    adds r7, r7, r0
    ldr r5, [r7]
    ldr r0, [r6]
    str r0, [r7]
    adds r0, r4, #0
    bl {game.describe_item}
    str r5, [r7]
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0xe8
    ldr r1, [r0]
    movs r2, #1
    bics r1, r2
    str r1, [r0]
    // the second cursor: to the first empty square, if there is one
    movs r4, #0
square:
    ldrb r0, [r7]
    lsls r0, r0, #28
    lsrs r0, r0, #28
    cmp r0, #15
    beq empty
    adds r7, #4
    adds r4, #1
    cmp r4, #8
    bne square
    b out
empty:
    ldr r0, ={TARGET_CURSOR}
    ldr r0, [r0]
    adds r4, #8
    adds r1, r0, #0
    adds r1, #0x62
    strb r4, [r1]
    lsls r2, r4, #3
    ldr r1, ={SQUARE_PLACES}
    adds r2, r2, r1
    ldr r1, [r2]
    ldr r2, [r2, #4]
    lsls r1, r1, #16
    lsls r2, r2, #16
    bl {game.place_object}
out:
    pop {{r4, r5, r6, r7, pc}}
""",
)
# r0 = player, r1 = square in the other backpack, r2 = square in the one he uses: exchange
# these two. No bonus changes: items that work from the backpack do so in both.
exchange = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r2, #0
    lsls r5, r1, #2
    movs r6, #214
    lsls r6, r6, #1
    muls r6, r0
    ldr r1, ={BACKPACK-32}
    adds r6, r6, r1
    lsls r7, r4, #2
    adds r6, r6, r7
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    eors r1, r0
    push {{r1}}
    bl {otherof}
    adds r5, r5, r0
    subs r5, #{32-4}
    ldr r0, [r5]
    ldr r1, [r6]
    str r0, [r6]
    str r1, [r5]
    pop {{r1}}
    cmp r1, #0
    bne out
    ldr r1, ={SCREEN}
    ldr r1, [r1]
    cmp r1, #10
    bne out
    // On the screen of this player: another picture on that square
    ldr r1, ={BAG_ICONS}
    adds r1, r1, r7
    ldr r2, [r1]
    cmp r2, #0
    beq gone
    adds r2, #0xe8
    ldr r3, [r2]
    movs r0, #2
    orrs r3, r0
    movs r0, #1
    bics r3, r0
    str r3, [r2]
    movs r3, #0
    str r3, [r1]
gone:
    ldrb r0, [r6]
    lsls r0, r0, #28
    lsrs r0, r0, #28
    cmp r0, #15
    beq out
    adds r0, r4, #0
    bl {game.show_icon}
out:
    pop {{r4, r5, r6, r7, pc}}
""")
on_message(
    MOVE_ITEM,
    add(f"""
    mov r0, r9
    ldrb r1, [r6, #4]
    ldrb r2, [r6, #5]
    bl {exchange}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r9
    bne out
    // his buttons work again, and the item is described
    movs r0, #0
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
    ldr r1, ={SCREEN}
    ldr r0, [r1]
    cmp r0, #10
    bne out
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r0, [r0]
    bl {game.cursor_look}
    ldr r1, ={SCREEN}
    ldr r0, [r1, #{SCREEN_STATE-SCREEN}]
    cmp r0, #0
    bne out
    movs r0, #2
    str r0, [r1, #{SCREEN_STATE-SCREEN}]
out:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
"""),
)
# A: r0 = the square of the second cursor, r7 = that of the first
hook(
    0x2AB4C,
    f"""
    ldrb r3, [r0]
    push {{r3, lr}}
    bl {from_other}
    bne other
    pop {{r3}}
    cmp r3, r7
    pop {{pc}}
other:
    adds r1, r0, #0
    ldr r2, [sp]
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne linked
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    bl {exchange}
    b moved
linked:
    sub sp, #8
    mov r0, sp
    strb r1, [r0]
    strb r2, [r0, #1]
    ldr r1, ={BAG_ASKED}
    movs r0, #1
    strb r0, [r1]
    movs r0, #{MOVE_ITEM}
    mov r1, sp
    bl {send}
    add sp, #8
moved:
    add sp, #8
    // on as after any other move: the sound, and the second cursor goes
    ldr r0, =0x802ab8b
    bx r0
""",
)
# The second cursor goes, after A or B: the first one takes its place, when it was hidden.
hook(
    0x2ABC6,
    f"""
    push {{lr}}
    bl {from_other}
    beq keep
    ldr r0, ={TARGET_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r0, [r0]
    bl {first_cursor}
keep:
    ldr r0, ={ITEM_IN_HAND}
    movs r1, #0
    strb r1, [r0]
    ldr r4, ={TARGET_CURSOR}
    ldr r0, [r4]
    pop {{pc}}
""",
)
swap_area()
