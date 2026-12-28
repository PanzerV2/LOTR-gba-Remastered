"""Shops and Ranger Hollow: both backpacks, locked items and stash pages."""

# Existing loot lifetime is 225 << 3. Use 9,000 simulation ticks at all
# four dynamic spawn sites and the timed map loot initializer.
for register, sites in [("r0", [0x14BA6, 0x2EF4E]), ("r4", [0x30016, 0x3A764, 0x461C6])]:
    routine = add(f"""
    ldr {register}, =9000
    bx lr
""")
    for site in sites:
        assert BUILT or rom[site : site + 4] == bytes(
            assembler.asm(
                f"""
    movs {register}, #225
    lsls {register}, {register}, #3
""",
                site,
            )[0]
        )
        call(site, routine)

# r0 = zero-based grid slot. Read the current page, never the character cursor.
blocked = add(f"""
    push {{r1, r2, r3, lr}}
    cmp r0, #7
    bhi no
    ldr r1, ={SHOP_KIND}
    ldrb r1, [r1]
    cmp r1, #1
    beq no
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    movs r2, #214
    lsls r2, r2, #1
    muls r1, r2
    lsls r0, r0, #2
    adds r0, r0, r1
    ldr r1, ={BACKPACK}
    ldr r1, [r1, r0]
    movs r0, #2
    bl {favorite}
    pop {{r1, r2, r3, pc}}
no:
    movs r0, #0
    pop {{r1, r2, r3, pc}}
""")
# Give the cursor the picture of the item under it -> r0 = square
cursorpicture = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={SHOP_CURSOR}
    ldr r4, [r4]
    adds r0, r4, #0
    adds r0, #98
    ldrb r5, [r0]
    cmp r5, #7
    bhi out
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r1, #214
    lsls r1, r1, #1
    muls r0, r1
    ldr r1, ={BACKPACK}
    adds r1, r1, r0
    lsls r0, r5, #2
    ldr r0, [r1, r0]
    movs r1, #0
    bl {game.item_picture}
    lsls r0, r0, #24
    lsrs r0, r0, #20
    ldr r1, =0x8062c64
    adds r1, r0, r1
    adds r0, r4, #0
    bl {game.set_picture}
out:
    adds r0, r5, #0
    pop {{r4, r5, pc}}
""")
# The backpacks have changed: draw the visible eight slots again. Retire only bag icons,
# preserve the merchant stock, selected grid square, and the active Hollow page.
redraw = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r4, ={SHOP_BAG_ICONS}
    movs r5, #8
remove:
    ldr r0, [r4]
    cmp r0, #0
    beq skip
    adds r0, #232
    ldr r1, [r0]
    movs r2, #1
    bics r1, r2
    movs r2, #2
    orrs r1, r2
    str r1, [r0]
    movs r0, #0
    str r0, [r4]
skip:
    adds r4, #4
    subs r5, #1
    bne remove
    movs r0, #1
    bl {game.draw_shop_bag}
    bl {cursorpicture}
    adds r5, r0, #0
    cmp r5, #7
    bhi describe
    // The icon initializer has already described any occupied bag square.
    ldr r1, ={SHOP_BAG_ICONS}
    lsls r0, r5, #2
    ldr r0, [r1, r0]
    cmp r0, #0
    bne complete
describe:
    adds r0, r5, #0
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    bl {game.describe_shop_item}
complete:
    pop {{r4, r5, r6, r7, pc}}
""")
# Change them. In link play that takes a message, see linkplay.py.
flip = add(f"""
    push {{lr}}
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    beq alone
    ldr r0, ={BAG_NUMBER}
    ldrb r0, [r0]
    movs r1, #1
    eors r0, r1
    movs r1, #0
    bl {changebag}
    pop {{pc}}
alone:
    bl {swap}
    bl {redraw}
    pop {{pc}}
""")
# --- Sell all: START in a shop, for both backpacks, and not in Ranger Hollow. In link play
# both consoles have to carry out the sale, see linkplay.py.
# SCREEN_STATE is 0 while browsing, 1 for the question about buying, 2 about selling one
# item, and SELLING for ours. The game itself moves between Yes and No, and B leaves.
SELLING = 3
MOST_GEMS = 65535
# r0 = item -> r0 = 1 when Sell all takes it. Locked items stay, and so do those with a
# name of their own, kind 14, like Sting and Celeborn's Phial. 15 is an empty square.
sellable = add(f"""
    push {{r1, lr}}
    lsls r1, r0, #28
    lsrs r1, r1, #28
    cmp r1, #14
    bhs no
    adds r1, r0, #0
    movs r0, #2
    bl {favorite}
    cmp r0, #0
    bne no
    movs r0, #1
    pop {{r1, pc}}
no:
    movs r0, #0
    pop {{r1, pc}}
""")
# -> r0 = how many items Sell all takes from both backpacks, r1 = gems for all of them,
# r2 = a bit for each of their squares, the backpack in use first
sale = add(f"""
    push {{r3, r4, r5, r6, r7, lr}}
    movs r0, #0
    str r0, [sp]
    movs r5, #0
    movs r6, #0
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r7, #214
    lsls r7, r7, #1
    muls r7, r0
    ldr r0, ={BACKPACK}
    adds r7, r7, r0
    movs r4, #16
square:
    ldr r0, [r7]
    bl {sellable}
    cmp r0, #0
    beq next
    adds r5, #1
    movs r0, #1
    movs r1, #16
    subs r1, r1, r4
    lsls r0, r1
    ldr r1, [sp]
    orrs r1, r0
    str r1, [sp]
    ldr r0, [r7]
    bl {game.item_price}
    lsls r0, r0, #16
    asrs r0, r0, #16
    adds r6, r6, r0
next:
    adds r7, #4
    subs r4, #1
    cmp r4, #8
    bne same
    ldr r7, ={OTHER_BAG}
same:
    cmp r4, #0
    bne square
    adds r0, r5, #0
    adds r1, r6, #0
    ldr r2, [sp]
    pop {{r3, r4, r5, r6, r7, pc}}
""")
sell_texts = strings(
    [
        "Sell all @ unlocked items",
        "Sell 1 unlocked item",
        "in both backpacks?",
        "Locked and rare items stay.",
        "Only 65,535 gems fit.",
        "The rest is lost.",
        "START: Sell all",
    ],
    40,
)
# r0 = square that was described: the hint on the last line, when Sell all would take
# something and the description leaves that line free
hint = add(f"""
    push {{r4, lr}}
    sub sp, #4
    cmp r0, #7
    bhi out
    ldr r0, ={SHOP_KIND}
    ldrb r0, [r0]
    cmp r0, #1
    beq out
    // line 18 of the layout, places 15 to 29: all alike when nothing is written there
    ldr r4, ={MENU_LAYER}
    ldr r4, [r4]
    ldr r0, ={2 * (32 * 18 + 15)}
    adds r4, r4, r0
    ldrh r1, [r4]
    movs r2, #14
place:
    adds r4, #2
    ldrh r0, [r4]
    cmp r0, r1
    bne out
    subs r2, #1
    bne place
    bl {sale}
    cmp r0, #0
    beq out
    // 4 is a steady gold. 0 to 2 pulse, like a selected line
    movs r0, #0
    movs r1, #4
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    movs r0, #191
    movs r1, #184
    movs r2, #144
    ldr r3, ={sell_texts + 6 * 40}
    bl {game.draw_text}
out:
    add sp, #4
    pop {{r4, pc}}
""")
# START was pressed: ask, with No selected.
question = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #56
    bl {sale}
    adds r4, r0, #0
    adds r5, r1, #0
    ldr r0, ={SQUARES_TO_SELL}
    strh r2, [r0]
    cmp r4, #0
    bne ask
    movs r0, #5
    bl {game.play_sound}
    b out
ask:
    movs r0, #10
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r0, #1
    movs r1, #15
    movs r2, #10
    movs r3, #15
    bl {game.clear_tiles}
    movs r0, #0
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    // the first line, with the number in the place of @
    ldr r0, ={sell_texts}
    cmp r4, #1
    bne many
    adds r0, #40
many:
    bl {local_text}
    add r1, sp, #8
letter:
    ldrb r2, [r0]
    cmp r2, #64
    bne plain
    // 16 at most
    cmp r4, #10
    blo digit
    movs r2, #49
    strb r2, [r1]
    adds r1, #1
    subs r4, #10
digit:
    adds r2, r4, #0
    adds r2, #48
plain:
    strb r2, [r1]
    adds r0, #1
    adds r1, #1
    cmp r2, #0
    bne letter
    movs r7, #0
    str r7, [sp]
    movs r0, #41
    movs r1, #121
    movs r2, #80
    add r3, sp, #8
    bl {game.draw_text}
    movs r0, #57
    movs r1, #121
    movs r2, #88
    ldr r3, ={sell_texts + 2 * 40}
    bl {game.draw_text}
    movs r0, #73
    movs r1, #121
    movs r2, #96
    ldr r3, ={sell_texts + 3 * 40}
    bl {game.draw_text}
    // more gems than a hero can have
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r1, #214
    lsls r1, r1, #1
    muls r0, r1
    ldr r1, ={GEMS}
    ldrh r0, [r1, r0]
    adds r0, r0, r5
    ldr r1, ={MOST_GEMS}
    cmp r0, r1
    bls fits
    movs r0, #89
    movs r1, #121
    movs r2, #120
    ldr r3, ={sell_texts + 4 * 40}
    bl {game.draw_text}
    movs r0, #105
    movs r1, #121
    movs r2, #128
    ldr r3, ={sell_texts + 5 * 40}
    bl {game.draw_text}
fits:
    // "That is worth @1 gems", as for a single item
    adds r0, r5, #0
    add r1, sp, #8
    bl {game.number_text}
    bl {game.fill_in}
    ldr r0, =310
    bl {game.text}
    str r0, [sp]
    str r7, [sp, #4]
    movs r0, #121
    movs r1, #121
    movs r2, #144
    movs r3, #111
    bl {game.draw_paragraph}
    ldr r1, ={SCREEN_STATE}
    movs r0, #{SELLING}
    str r0, [r1]
    ldr r1, ={SCREEN_CURSOR}
    movs r0, #1
    str r0, [r1]
    movs r0, #0
    movs r1, #1
    bl {game.draw_yes_no}
    movs r0, #1
    movs r1, #1
    bl {game.draw_yes_no}
    movs r0, #3
    bl {game.play_sound}
out:
    add sp, #56
    pop {{r4, r5, r6, r7, pc}}
""")
# Sell the backpack on the screen. The game sells one item after the other.
sellbag = add(f"""
    push {{r4, r5, lr}}
    movs r4, #0
square:
    ldr r5, ={BACKPACK}
    lsls r0, r4, #2
    ldr r0, [r5, r0]
    bl {sellable}
    cmp r0, #0
    beq next
    movs r0, #0
    adds r1, r4, #0
    adds r1, #8
    adds r2, r4, #0
    bl {game.sell_item}
next:
    adds r4, #1
    cmp r4, #8
    bne square
    pop {{r4, r5, pc}}
""")
# Sell the other backpack. It has no pictures on the screen, so this is only gems for an
# empty square. Do not turn the page for it: pictures are freed at the end of a frame, and
# turning it twice in one frame can use up all the room there is for them.
sellother = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={OTHER_BAG}
    movs r5, #8
square:
    ldr r0, [r4]
    bl {sellable}
    cmp r0, #0
    beq next
    ldr r0, [r4]
    bl {game.item_price}
    lsls r0, r0, #16
    asrs r0, r0, #16
    movs r1, #0
    bl {game.add_gems}
    movs r0, #0
    mvns r0, r0
    str r0, [r4]
next:
    adds r4, #4
    subs r5, #1
    bne square
    pop {{r4, r5, pc}}
""")
# A was pressed on Yes or No.
answer = add(f"""
    push {{r5, lr}}
    ldr r1, ={SCREEN_CURSOR}
    ldr r5, [r1]
    movs r0, #0
    str r0, [r1]
    ldr r1, ={SCREEN_STATE}
    str r0, [r1]
    cmp r5, #0
    bne finish
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    beq alone
    // exactly what the question was about, even if the other player traded something since
    movs r0, #1
    ldr r1, ={BAG_ASKED}
    strb r0, [r1]
    movs r0, #{SELL_ALL}
    ldr r1, ={SQUARES_TO_SELL-2}
    ldr r1, [r1]
    lsrs r1, r1, #16
    push {{r1, r2}}
    mov r1, sp
    bl {send}
    pop {{r1, r2}}
    b finish
alone:
    bl {sellother}
    bl {sellbag}
finish:
    bl {cursorpicture}
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    bl {game.describe_shop_item}
    movs r0, #4
    cmp r5, #0
    bne sound
    movs r0, #3
sound:
    bl {game.play_sound}
    pop {{r5, pc}}
""")
# Stop before opening a sale, and independently check the actual item
# at the point where the game would award gems and remove it.
hook(
    0x1DF58,
    f"""
    push {{lr}}
    ldr r0, ={SCREEN_STATE}
    ldr r0, [r0]
    cmp r0, #{SELLING}
    bne single
    bl {answer}
    pop {{pc}}
single:
    ldr r0, ={SHOP_CURSOR}
    ldr r0, [r0]
    adds r0, #98
    ldrb r0, [r0]
    bl {blocked}
    cmp r0, #0
    beq proceed
    bl {warning}
    movs r0, #5
    bl {game.play_sound}
    pop {{pc}}
proceed:
    bl {game.offer_sale}
    pop {{pc}}
""",
)
# At the sale itself: treat a locked item as an empty square. Not in link play, where both
# games carry out the sale: only the seller's own console knows what he locked, and it
# already refused above.
hook(
    0x1E374,
    f"""
    push {{r1, r2, r3, lr}}
    ands r0, r1
    cmp r0, #15
    beq finish
    ldr r1, ={PLAYERS}
    ldrb r1, [r1]
    cmp r1, #1
    bne finish
    adds r1, r4, #0
    movs r0, #2
    bl {favorite}
    cmp r0, #0
    beq finish
    movs r0, #15
finish:
    cmp r0, #15
    pop {{r1, r2, r3, pc}}
""",
)
# Separate the location and page headings on the native menu text layer.
patch_one(0x1DE1E, "movs r1, #60")
bag_labels = strings(
    [
        "L  Backpack 1  R",
        "L  Backpack 2  R",
        "L  Bag 1 Locked  R",
        "L  Bag 2 Locked  R",
        "SELECT Bag 1",
        "SELECT Bag 2",
    ],
    32,
)
# r0 = square: heading of the item side, with the bag and whether the item is locked
caption = add(f"""
    push {{r4, r5, lr}}
    sub sp, #8
    bl {blocked}
    adds r4, r0, #0
    ldr r0, ={SHOP_KIND}
    ldrb r0, [r0]
    cmp r0, #1
    bne ordinary
    movs r4, #2
ordinary:
    lsls r4, r4, #1
    ldr r0, ={BAG_NUMBER}
    ldrb r0, [r0]
    adds r4, r4, r0
    lsls r4, r4, #5
    movs r0, #2
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r0, #1
    movs r1, #15
    movs r2, #0
    movs r3, #15
    bl {game.clear_tiles}
    movs r0, #2
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    ldr r3, ={bag_labels}
    adds r3, r3, r4
    movs r0, #1
    str r0, [sp]
    ldr r0, =260
    movs r1, #180
    movs r2, #4
    bl {game.draw_text}
    add sp, #8
    pop {{r4, r5, pc}}
""")
# Draw both when the shop opens: an empty first square is not described.
wrap(
    0x1DE26,
    0x1F728,
    after=f"""
    movs r0, #0
    bl {caption}
    movs r0, #0
    bl {hint}
""",
)
# Hook the tail of the description renderer, including empty slots.
hook(
    0x1EBB2,
    f"""
    push {{lr}}
    adds r0, r6, #0
    bl {caption}
    adds r0, r6, #0
    bl {hint}
    pop {{r0}}
    mov lr, r0
    add sp, #240
    pop {{r3, r4, r5}}
    bx lr
""",
)
# Only act on a single page key while browsing. No swapping inside
# purchase/sale confirmations.
hook(
    0x1DF48,
    f"""
    push {{lr}}
    ldr r0, ={BAG_ASKED}
    ldrb r1, [r0]
    cmp r1, #2
    bne browse
    // link play: both consoles have changed the backpacks, or sold the items
    movs r1, #0
    strb r1, [r0]
    bl {redraw}
browse:
    ldr r0, ={SCREEN_STATE}
    ldr r0, [r0]
    cmp r0, #0
    bne done
    ldr r0, ={SHOP_KIND}
    ldrb r0, [r0]
    ldr r1, ={KEYS_NEW}
    lsls r2, r7, #1
    ldrh r1, [r1, r2]
    cmp r0, #1
    bne vendor
    cmp r1, #4
    beq bag
vendor:
    cmp r0, #1
    beq pages
    cmp r1, #8
    bne pages
    bl {question}
    b done
pages:
    lsls r2, r1, #24
    bne done
    lsrs r1, r1, #8
    cmp r1, #0
    beq done
    cmp r1, #2
    bhi done
    cmp r0, #1
    bne bag
    ldr r0, ={STASH_PAGE}
    ldr r0, [r0]
    cmp r1, #1
    bne prev
    adds r0, #1
    cmp r0, #10
    blo change
    movs r0, #0
    b change
prev:
    subs r0, #1
    bpl change
    movs r0, #9
change:
    bl {page}
    movs r0, #20
    movs r1, #1
    movs r2, #0
    bl {game.open_screen_with}
    b sound
bag:
    bl {flip}
sound:
    movs r0, #2
    bl {game.play_sound}
done:
    ldr r0, ={KEYS_NEW}
    lsls r1, r7, #1
    pop {{pc}}
""",
)
# Leaving: put stash page 1 and backpack 1 back. In link play backpack 1 comes back when
# the player is in the level again.
wrap(
    0x1FE5E,
    0x33170,
    before=f"""
    push {{r0, r1, r2}}
    movs r0, #0
    bl {page}
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne clean
    ldr r0, ={BAG_NUMBER}
    ldr r0, [r0]
    cmp r0, #1
    bne clean
    bl {swap}
clean:
    pop {{r0, r1, r2}}
""",
)
# The link is lost while the stash is open: page 1 back too, before the player saves.
wrap(
    0x4666E,
    called_from(0x4666E),
    before=f"""
    push {{r0}}
    movs r0, #0
    bl {page}
    pop {{r0}}
""",
)
# SELECT switches bags inside the Hollow. Keep B as the exit there.
hook(
    0x1DF7A,
    f"""
    movs r0, #6
    ldr r2, ={SHOP_KIND}
    ldrb r2, [r2]
    cmp r2, #1
    bne test
    movs r0, #2
test:
    ands r0, r1
    bx lr
""",
)
