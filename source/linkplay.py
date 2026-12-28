"""Link play: Backpack 2 for both players, and the check that both have the same game.

Both consoles run the whole game and only tell each other what their players do. They do
that in turns: each sends one message of 8 bytes, or its buttons, and then both carry out
both messages, their own included. So whatever a message changes, it changes on both
consoles at the same moment. The game left some numbers of messages unused. Ours are:

    5   the number of this build, sent while the players choose their heroes
    6   the next 8 bytes of the sender's backpack 2, after his hero
    7   the sender changes backpacks: the one he wants, and the page to open then
    8   Sell all: a bit for each square to sell, 8 of the backpack in use, 8 of the other
    9   Move Item: the square in the other backpack, and the one in the backpack in use

Each console keeps backpack 2 of its own player where it always is, at OTHER_BAG, and that
of the other player at PARTNER_BAG. All other messages name items by their square, and
those of the backpack in use are always 8 to 15, so they need no changes.
"""

HELLO, BAG_PART, CHANGE_BAG, SELL_ALL, MOVE_ITEM = 5, 6, 7, 8, 9
# This number is different for every build. It is filled in at the end of qos.py.
build_number = data(b"LOTR" + bytes(4))


def on_message(number, routine):
    """Let the game run a routine when a message arrives: r6 = message, r9 = player."""
    struct.pack_into("<I", rom, 0x3F69C + 4 * number, ROM_START + routine)


def handler(number):
    """What the game does now when this message arrives."""
    return struct.unpack_from("<I", rom, 0x3F69C + 4 * number)[0] + 1


NEXT_MESSAGE = 0x803FDAD
assert all(handler(n) == NEXT_MESSAGE for n in (HELLO, BAG_PART, CHANGE_BAG, SELL_ALL, MOVE_ITEM))
# r0 = player -> where his other backpack is: which one that is, then the 8 items. The heroes
# are unpacked before the game sets LOCAL_PLAYER, but the link knows its number already.
otherof = add(f"""
    push {{r1, lr}}
    ldr r1, ={GAME_FLAGS}
    ldr r1, [r1]
    lsrs r1, r1, #6
    ldr r1, ={LOCAL_PLAYER}
    bcc number
    ldr r1, ={LINK_NUMBER}
number:
    ldrb r1, [r1]
    cmp r0, r1
    beq own
    ldr r0, ={PARTNER_BAG_NUMBER}
    pop {{r1, pc}}
own:
    ldr r0, ={BAG_NUMBER}
    pop {{r1, pc}}
""")
# r0 = player: exchange the backpack he uses with the other one, and remember which it is
swapof = add(f"""
    push {{r0, r1, r2, r3, r4, lr}}
    ldr r1, ={BACKPACK}
    movs r2, #214
    lsls r2, r2, #1
    muls r2, r0
    adds r1, r1, r2
    bl {otherof}
    ldr r2, [r0]
    movs r3, #1
    eors r2, r3
    stm r0!, {{r2}}
    movs r2, #8
loop:
    ldr r3, [r0]
    ldr r4, [r1]
    stm r0!, {{r4}}
    stm r1!, {{r3}}
    subs r2, #1
    bne loop
    pop {{r0, r1, r2, r3, r4, pc}}
""")
# r0 = player: back to backpack 1. Both consoles do this at the same moment.
firstbag = add(f"""
    push {{r0, r1, lr}}
    adds r1, r0, #0
    bl {otherof}
    ldrb r0, [r0]
    cmp r0, #0
    beq done
    adds r0, r1, #0
    bl {swapof}
done:
    pop {{r0, r1, pc}}
""")
# r0 = number of a message, r1 = its 8 bytes
send = add(f"""
    push {{r4, lr}}
    adds r4, r1, #0
    movs r1, #0
    movs r2, #0
    movs r3, #0
    bl {game.send_message}
    ldr r1, ={MESSAGE_OUT+4}
    ldr r0, [r4]
    str r0, [r1]
    ldr r0, [r4, #4]
    str r0, [r1, #4]
    pop {{r4, pc}}
""")
# --- Changing backpacks. r0 = the backpack this player wants, r1 = the page to open when
# both consoles have changed it, 0 in a shop. Until then his buttons do nothing.
changebag = add(f"""
    push {{r0, r1, lr}}
    lsls r1, r1, #8
    orrs r0, r1
    str r0, [sp]
    movs r0, #1
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
    movs r0, #{CHANGE_BAG}
    mov r1, sp
    bl {send}
    pop {{r0, r1, pc}}
""")
on_message(
    CHANGE_BAG,
    add(f"""
    mov r4, r9
    adds r0, r4, #0
    bl {otherof}
    ldrb r0, [r0]
    ldrb r1, [r6, #4]
    cmp r0, r1
    beq changed
    adds r0, r4, #0
    bl {swapof}
changed:
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r4
    bne out
    // On the console of this player: show it. A shop does so by itself.
    ldr r2, ={BAG_ASKED}
    movs r1, #2
    ldrb r0, [r6, #5]
    cmp r0, #0
    beq shop
    movs r1, #0
shop:
    strb r1, [r2]
    cmp r0, #0
    beq out
    ldr r1, ={SCREEN}
    ldr r1, [r1]
    cmp r1, #10
    beq open
    cmp r1, #14
    beq open
    cmp r1, #15
    bne out
open:
    ldr r1, ={GAME_FLAGS}
    ldr r2, [r1]
    movs r3, #128
    lsls r3, r3, #12
    orrs r2, r3
    str r2, [r1]
    bl {game.open_screen}
out:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
"""),
)
# Sell all. Only the console of the seller knows which items he locked, so it says which
# squares to sell. Nobody can change those in the meantime: what the other player trades to
# him goes to empty ones. No kind of item below 14 works from the backpack, so there are
# no bonuses to take away.
on_message(
    SELL_ALL,
    add(f"""
    ldrh r7, [r6, #4]
    mov r0, r9
    movs r4, #214
    lsls r4, r4, #1
    muls r4, r0
    ldr r0, ={BACKPACK}
    adds r4, r4, r0
    movs r5, #16
    // the sum, in the place of the next message
    movs r0, #0
    str r0, [r6, #8]
square:
    lsrs r7, r7, #1
    bcc next
    ldr r0, [r4]
    lsls r1, r0, #28
    lsrs r1, r1, #28
    cmp r1, #14
    bhs next
    bl {game.item_price}
    lsls r0, r0, #16
    asrs r0, r0, #16
    ldr r1, [r6, #8]
    adds r1, r1, r0
    str r1, [r6, #8]
    movs r0, #0
    mvns r0, r0
    str r0, [r4]
next:
    adds r4, #4
    subs r5, #1
    cmp r5, #8
    bne same
    mov r0, r9
    bl {otherof}
    adds r4, r0, #4
same:
    cmp r5, #0
    bne square
    // the game adds 32767 gems at most, and a hero has 65535 at most: in three parts
    ldr r4, [r6, #8]
    movs r5, #3
gems:
    ldr r0, =30000
    cmp r4, r0
    bhs part
    adds r0, r4, #0
part:
    subs r4, r4, r0
    mov r1, r9
    bl {game.add_gems}
    cmp r4, #0
    beq sold
    subs r5, #1
    bne gems
sold:
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r9
    bne out
    // the shop draws the squares again
    ldr r1, ={BAG_ASKED}
    movs r0, #2
    strb r0, [r1]
out:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
"""),
)
# The same when he sells an item or moves one to or from the stash: he could turn the page
# before the message about it is carried out, and it only has the number of the square.
for address in (0x1F0AA, 0x1ED60, 0x1EE06, 0x1FCE8, 0x1FD5E):
    wrap(
        address,
        game.send_message,
        after=f"""
    movs r0, #1
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
""",
    )
for number in (0x24, 0x2F, 0x30):
    on_message(
        number,
        add(f"""
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r9
    bne other
    movs r0, #0
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
other:
    ldr r0, ={handler(number)}
    bx r0
"""),
    )
# An item from the stash comes with the number of an empty square. When the other player
# traded something at the same moment, that is where it went, and the original game put the
# item from the stash over it. Look for another square, or leave it in the stash. (ours)
after_stash = handler(0x30)
on_message(
    0x30,
    add(f"""
    mov r0, r9
    movs r4, #214
    lsls r4, r4, #1
    muls r4, r0
    ldr r0, ={BACKPACK}
    adds r4, r4, r0
    ldrb r5, [r6, #4]
    subs r5, #8
    movs r2, #0
square:
    lsls r0, r5, #2
    ldrb r0, [r4, r0]
    lsls r0, r0, #28
    lsrs r0, r0, #28
    cmp r0, #15
    beq empty
    adds r5, #1
    movs r0, #7
    ands r5, r0
    adds r2, #1
    cmp r2, #8
    bne square
    // no room: the buttons of this player work again, and that is all
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    cmp r0, r9
    bne other
    movs r0, #0
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
other:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
empty:
    adds r5, #8
    strb r5, [r6, #4]
    ldr r0, ={after_stash}
    bx r0
"""),
)
# His buttons do nothing until then. Not when the link is lost, or he could not leave.
hook(
    0x29CAC,
    f"""
    eors r0, r1
    ands r0, r1
    ldr r1, ={BAG_ASKED}
    ldrb r1, [r1]
    cmp r1, #1
    bne done
    ldr r1, ={GAME_FLAGS}
    ldr r1, [r1]
    lsls r1, r1, #26
    bpl done
    movs r0, #0
done:
    bx lr
""",
)
# A player opens his backpack (52), or is back in the level (42): start with backpack 1.
for number in (52, 42):
    on_message(
        number,
        add(f"""
    mov r0, r9
    bl {firstbag}
    ldr r0, ={handler(number)}
    bx r0
"""),
    )
# Both players back to backpack 1, whatever they were doing
firstbags = add(f"""
    push {{r0, r1, lr}}
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #2
    bne done
    movs r0, #0
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
    bl {firstbag}
    movs r0, #1
    bl {firstbag}
done:
    pop {{r0, r1, pc}}
""")
# when a new level starts,
wrap(0x31DE4, game.fill_bytes, before=f"bl {firstbags}")
# and when the link is lost: the player can still save his hero then.
wrap(0x4666E, game.open_screen, before=f"bl {firstbags}")
# --- Connecting. Message 50 opens the screen where both choose their heroes.
wrap(
    0x3FD7E,
    game.open_screen_with,
    before=f"""
    push {{r0, r1, r2}}
    movs r1, #0
    ldr r0, ={PARTNER_BAG_NUMBER}
    str r1, [r0]
    ldr r0, ={SAME_GAME}
    str r1, [r0]
    str r1, [r0, #4]
    // no question open, QUESTION in saves.py
    ldr r0, ={SAVE_STATE+3}
    strb r1, [r0]
    pop {{r0, r1, r2}}
""",
)
# The number of the build of the other player: 1 the same as ours, 2 another one
on_message(
    HELLO,
    add(f"""
    cmp r7, #0
    beq out
    ldr r0, ={build_number}
    ldr r1, [r0]
    ldr r2, [r6, #4]
    cmp r1, r2
    bne other
    ldr r1, [r0, #4]
    ldr r2, [r6, #8]
    cmp r1, r2
    bne other
    movs r1, #1
    b known
other:
    movs r1, #2
known:
    ldr r0, ={SAME_GAME}
    strb r1, [r0]
out:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
"""),
)
# Backpack 2 of the other player, in four parts
on_message(
    BAG_PART,
    add(f"""
    cmp r7, #0
    beq out
    ldr r2, ={BAG_ARRIVED}
    ldrb r1, [r2]
    cmp r1, #3
    bhi out
    adds r0, r1, #1
    strb r0, [r2]
    lsls r1, r1, #3
    ldr r2, ={PARTNER_BAG}
    adds r2, r2, r1
    ldr r0, [r6, #4]
    str r0, [r2]
    ldr r0, [r6, #8]
    str r0, [r2, #4]
out:
    ldr r0, ={NEXT_MESSAGE}
    bx r0
"""),
)
# The game exchanges the two heroes, 112 bytes in 14 messages, and goes on when flags 1
# (sent) and 2 (arrived) are set. Send backpack 2 after that, and only go on when both have
# arrived. Until then, keep saying hello: the other player may still be choosing.
hook(
    0x30716,
    f"""
    ldr r0, [sp, #12]
    push {{r4, lr}}
    adds r4, r0, #0
    lsrs r0, r4, #1
    bcc out
    push {{r2}}
    ldr r2, ={BAG_SENT}
    ldrb r0, [r2]
    cmp r0, #4
    beq sent
    adds r1, r0, #1
    strb r1, [r2]
    lsls r0, r0, #3
    ldr r1, ={OTHER_BAG}
    adds r1, r1, r0
    movs r0, #{BAG_PART}
    b tell
sent:
    ldrb r0, [r2, #{BAG_ARRIVED-BAG_SENT}]
    cmp r0, #4
    beq both
    movs r0, #{HELLO}
    ldr r1, ={build_number}
tell:
    bl {send}
    // not yet
    movs r0, #2
    bics r4, r0
both:
    pop {{r2}}
out:
    movs r1, #1
    adds r0, r4, #0
    str r4, [sp, #20]
    pop {{r4, pc}}
""",
)
