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
# Stop before opening a sale, and independently check the actual item
# at the point where the game would award gems and remove it.
hook(
    0x1DF58,
    f"""
    push {{lr}}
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
        # link play: the page keys are off
        "Backpack",
        "Locked",
    ],
    32,
)
# r0 = square: heading of the item side, with the bag and whether the item is locked
caption = add(f"""
    push {{r4, r5, lr}}
    sub sp, #8
    bl {blocked}
    adds r4, r0, #0
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    beq alone
    adds r4, #6
    b label
alone:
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
label:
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
# Draw it when the shop opens.
wrap(
    0x1DE26,
    0x1F728,
    after=f"""
    movs r0, #0
    bl {caption}
""",
)
# Hook the tail of the description renderer, including empty slots.
hook(
    0x1EBB2,
    f"""
    push {{lr}}
    adds r0, r6, #0
    bl {caption}
    pop {{r0}}
    mov lr, r0
    add sp, #240
    pop {{r3, r4, r5}}
    bx lr
""",
)
# Change the visible eight slots in place. Retire only bag icons, preserve
# the merchant stock, selected grid square, and the active Hollow page.
flip = add(f"""
    push {{r4, r5, r6, r7, lr}}
    bl {swap}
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
    ldr r4, ={SHOP_CURSOR}
    ldr r4, [r4]
    adds r0, r4, #0
    adds r0, #98
    ldrb r5, [r0]
    cmp r5, #7
    bhi describe
    ldr r1, ={BACKPACK}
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
    // The icon initializer has already described any occupied bag square.
    ldr r1, ={SHOP_BAG_ICONS}
    lsls r0, r5, #2
    ldr r0, [r1, r0]
    cmp r0, #0
    bne complete
describe:
    adds r0, r5, #0
    movs r1, #0
    bl {game.describe_shop_item}
complete:
    pop {{r4, r5, r6, r7, pc}}
""")
# Only act on a single page key while browsing. No swapping inside
# purchase/sale confirmations, and no changing link play inventories.
hook(
    0x1DF48,
    f"""
    push {{lr}}
    ldr r0, ={PLAYERS}
    ldrb r0, [r0]
    cmp r0, #1
    bne done
    ldr r0, ={SCREEN_STATE}
    ldr r0, [r0]
    cmp r0, #0
    bne done
    ldr r0, ={SHOP_KIND}
    ldrb r0, [r0]
    ldr r1, ={KEYS_NEW}
    ldrh r1, [r1]
    cmp r0, #1
    bne vendor
    cmp r1, #4
    beq bag
vendor:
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
# Leaving: put stash page 1 and backpack 1 back.
wrap(
    0x1FE5E,
    0x33170,
    before=f"""
    push {{r0, r1, r2}}
    movs r0, #0
    bl {page}
    ldr r0, ={BAG_NUMBER}
    ldr r0, [r0]
    cmp r0, #1
    bne clean
    bl {swap}
clean:
    pop {{r0, r1, r2}}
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
    ldr r2, ={PLAYERS}
    ldrb r2, [r2]
    cmp r2, #1
    bne test
    movs r0, #2
test:
    ands r0, r1
    bx lr
""",
)
