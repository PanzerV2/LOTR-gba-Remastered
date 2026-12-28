# Compare: a fifth entry in the menu of a backpack item. It shows the item next
# to the worn one, bonus by bonus, over the left half of the backpack.
# Multiplayer uses this entry for trading, and gets a sixth one for Compare.
# RAM: 7914 page, 7915 pages, 7916 worn slot. Backpack mode 9 = panel open.
# -> r0 = where the items of the player at this console are
myitems = add(f"""
    push {{r1, lr}}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r1, #214
    lsls r1, r1, #1
    muls r0, r1
    ldr r1, ={HERO_ITEMS}
    adds r0, r0, r1
    pop {{r1, pc}}
""")
swap_area()
COLS, ROWS = 15, 17
T_ART, T_TEXT, T_LOAD = 224, 288, 560
O_WORN, O_NEW = 968, 980
PER = 6
LINE0 = 61
# --- static picture: colours 13 panel, 14 gold, 15 dark gold, 1 light grey
panel = [[0] * (COLS * 8) for _ in range(ROWS * 8)]


# Draw a frame, filled or not.
def box(x0, y0, x1, y1, edge, fill=None):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                panel[y][x] = edge
            elif fill is not None:
                panel[y][x] = fill


box(0, 0, 113, 135, 15, 13)
box(1, 1, 112, 134, 14)
box(2, 2, 111, 133, 15)
box(45, 13, 76, 38, 1)
box(79, 13, 110, 38, 1)
# The gold lines between the rows.
for n in range(PER - 1):
    for x in range(5, 109):
        panel[LINE0 - 16 + 12 * n + 9][x] = 15
# Cut the picture into tiles and keep each different one once.
panel_tiles, panel_layout = [bytes(32)], []
for ty in range(ROWS):
    for tx in range(COLS):
        t = bytes(
            panel[ty * 8 + y][tx * 8 + x] | panel[ty * 8 + y][tx * 8 + x + 1] << 4
            for y in range(8)
            for x in range(0, 8, 2)
        )
        if t not in panel_tiles:
            panel_tiles.append(t)
        panel_layout.append(panel_tiles.index(t))
assert T_ART + len(panel_tiles) <= T_TEXT, len(panel_tiles)
artdata = data(b"".join(panel_tiles))
artmap = data(
    b"".join((0x7000 + T_ART + e if e else 0).to_bytes(2, "little") for e in panel_layout)
)
rgb = lambda r, g, bl: (r >> 3) | (g >> 3) << 5 | (bl >> 3) << 10
artpal = data(
    struct.pack(
        "<16H",
        0,
        0x56F8,
        0x2DD1,
        0x7FFF,
        0x3FF,
        0x33C,
        0x259,
        0xBF,
        0xB9,
        0xB3,
        0x3E0,
        0x300,
        0x200,
        rgb(41, 24, 33),
        rgb(255, 173, 0),
        rgb(90, 66, 16),
    )
)
# --- the game's bonus list: name and kind (0 number, 1 percent, 2 yes/no, 3 range)
kinds = [
    ("Weapon Dmg", 3),
    ("", 0),
    ("Fire Damage", 0),
    ("Poison Dmg", 0),
    ("2H Damage", 0),
    ("Bonus Dmg", 0),
    ("Ally Damage", 0),
    ("vs Animals", 0),
    ("vs Crebain", 0),
    ("vs Wargs", 0),
    ("vs Orcs", 0),
    ("vs Uruk-Hai", 0),
    ("vs Nazgul", 0),
    ("Melee Armor", 0),
    ("Missile Armor", 0),
    ("Fire Protect.", 0),
    ("Crit. Armor", 0),
    ("Strength", 0),
    ("Accuracy", 0),
    ("Health", 0),
    ("Defense", 0),
    ("Courage", 0),
    ("Hit Points", 0),
    ("Spirit Points", 0),
    ("Speed", 1),
    ("HP per Kill", 0),
    ("SP per Kill", 0),
    ("HP per Kill", 1),
    ("SP per Hit", 0),
    ("HP Regen", 0),
    ("SP Regen", 0),
    ("Extra Gems", 1),
    ("Treasure", 1),
    ("Food Healing", 1),
    ("Experience", 1),
    ("Critical", 1),
    ("Critical Dmg", 0),
    ("Push Back", 1),
    ("Stun Time", 0),
    ("Reflect Dmg", 0),
    ("Corrupt. Res.", 1),
    ("Fear Resist", 1),
    ("Poison Resist", 1),
    ("Parry", 1),
    ("Dodge", 1),
    ("Riposte", 1),
    ("Shield Block", 1),
    ("Extra Shots", 2),
    ("Knockback", 2),
    ("Immobilize", 2),
    ("Armor Pierce", 2),
    ("Fragile", 2),
    ("Wisdom", 0),
    ("Sunburst", 2),
    ("Nightburst", 2),
    ("Cursed", 2),
    ("Fireburst", 2),
    ("Backstab", 2),
    ("Gemfinder", 2),
    ("Valuable", 2),
    ("Cheap", 2),
    ("Venomous", 2),
    ("Meditative", 2),
    ("All Stats", 0),
    ("Herb Healing", 0),
]
NK = len(kinds)
names = strings([k for k, _ in kinds], 16)
kindof = data(bytes(k for _, k in kinds))
# r0 = pairs (bonus, amount), r1 = how many, r5 = list. 90 means none.
pairs = add("""
    push {r4, lr}
pairloop:
    ldrb r2, [r0]
    cmp r2, #90
    bhs skip
    movs r3, #1
    ldrsb r3, [r0, r3]
    lsls r2, r2, #1
    ldrh r4, [r5, r2]
    adds r4, r4, r3
    strh r4, [r5, r2]
skip:
    adds r0, #2
    subs r1, #1
    bne pairloop
    pop {r4, pc}
""")
# r0 = item, r1 = 90 halfwords: add up what the item text lists
bonuses = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    adds r5, r1, #0
    movs r0, #0
    movs r2, #180
wipe:
    subs r2, #2
    strh r0, [r5, r2]
    bne wipe
    lsls r7, r4, #28
    lsrs r7, r7, #28
    cmp r7, #15
    beq out
    movs r0, #40
    muls r0, r7
    ldr r6, ={ITEM_KINDS}
    adds r6, r6, r0
    // the item itself
    lsls r1, r4, #16
    lsrs r1, r1, #24
    ldr r0, [r6]
    bl part
    // its rune
    lsls r0, r4, #24
    lsrs r0, r0, #28
    cmp r0, #15
    beq norune
    lsls r0, r0, #2
    ldr r1, ={RUNES}
    adds r0, r0, r1
    movs r1, #2
    bl {pairs}
norune:
    // the first part of its name (arrows keep their number there)
    cmp r7, #7
    beq noprefix
    lsls r1, r4, #8
    lsrs r1, r1, #24
    ldr r0, [r6, #8]
    bl part
noprefix:
    // the last part
    lsrs r1, r4, #24
    ldr r0, [r6, #20]
    bl part
    // Melee and impaling damage are one line. Leave out what only sets the price.
    ldrh r0, [r5]
    ldrh r1, [r5, #2]
    adds r0, r0, r1
    strh r0, [r5]
    movs r0, #0
    strh r0, [r5, #2]
    adds r5, #118
    strh r0, [r5]
    strh r0, [r5, #2]
    subs r5, #118
    // a yes/no bonus counts once
    movs r1, #0
flags:
    ldr r0, ={kindof}
    ldrb r0, [r0, r1]
    cmp r0, #2
    bne notflag
    lsls r2, r1, #1
    ldrh r0, [r5, r2]
    cmp r0, #0
    beq notflag
    movs r0, #1
    strh r0, [r5, r2]
notflag:
    adds r1, #1
    cmp r1, #{NK}
    bne flags
out:
    pop {{r4, r5, r6, r7, pc}}
part:
    push {{lr}}
    cmp r1, #255
    beq nopart
    cmp r0, #0
    beq nopart
    movs r2, #12
    muls r1, r2
    adds r0, r0, r1
    adds r0, #3
    movs r1, #4
    bl {pairs}
nopart:
    pop {{pc}}
""")
# item in r0 -> its pictures
picture = add("""
    lsls r1, r0, #28
    lsrs r1, r1, #28
    movs r2, #40
    muls r1, r2
    ldr r2, =0x8068f6c
    ldr r1, [r2, r1]
    lsls r0, r0, #16
    lsrs r0, r0, #24
    movs r2, #28
    muls r0, r2
    adds r0, r0, r1
    bx lr
""")
# r0 = item, r1 = sprite tile: unpack its small picture and hand it to the sprites
loadpic = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #8
    lsls r4, r1, #5
    ldr r1, ={VRAM_SPRITES}
    adds r4, r4, r1
    bl {picture}
    ldr r1, [r0, #20]
    movs r0, #0
    str r0, [sp]
    movs r0, #2
    str r0, [sp, #4]
    movs r0, #1
    ldr r2, ={T_LOAD}
    movs r3, #7
    bl {game.load_picture}
    // The layout lands in the panel's corner. Follow it: one breastplate shares a
    // tile with its mirror image.
    ldr r5, ={MENU_LAYER}
    ldr r5, [r5]
    adds r5, #128
    movs r6, #12
copy:
    ldrh r7, [r5]
    lsls r0, r7, #22
    lsrs r0, r0, #17
    ldr r1, ={VRAM_TEXT}
    adds r0, r0, r1
    movs r1, #8
line:
    ldm r0!, {{r2}}
    lsrs r3, r7, #11
    bcc straight
    push {{r1}}
    movs r1, #8
    movs r3, #0
mirror:
    lsls r3, r3, #4
    push {{r2}}
    lsls r2, r2, #28
    lsrs r2, r2, #28
    orrs r3, r2
    pop {{r2}}
    lsrs r2, r2, #4
    subs r1, #1
    bne mirror
    adds r2, r3, #0
    pop {{r1}}
straight:
    stm r4!, {{r2}}
    subs r1, #1
    bne line
    adds r5, #2
    movs r0, #3
    subs r6, #1
    tst r6, r0
    bne samerow
    adds r5, #56
samerow:
    cmp r6, #0
    bne copy
    add sp, #8
    pop {{r4, r5, r6, r7, pc}}
""")
yes = string("Yes")
dash = string("-")
# r0 = amount, r1 = bonus, r2 = buffer -> text
amount = add(f"""
    push {{r4, r5, r6, lr}}
    adds r4, r0, #0
    adds r5, r2, #0
    ldr r0, ={kindof}
    ldrb r6, [r0, r1]
    cmp r6, #2
    bne number
    ldr r0, ={yes}
    cmp r4, #0
    bne out
    ldr r0, ={dash}
    b out
number:
    adds r1, r5, #0
    adds r0, r4, #0
    cmp r6, #3
    bne single
    cmp r4, #0
    beq single
    asrs r0, r4, #1
    bl {game.number_text}
    bl tail
    movs r0, #45
    strb r0, [r1]
    adds r1, #1
    adds r0, r4, #0
single:
    bl {game.number_text}
    cmp r6, #1
    bne text
    bl tail
    movs r0, #37
    strb r0, [r1]
    movs r0, #0
    strb r0, [r1, #1]
text:
    adds r0, r5, #0
out:
    pop {{r4, r5, r6, pc}}
tail:
    adds r1, r5, #0
seek:
    ldrb r0, [r1]
    cmp r0, #0
    beq found
    adds r1, #1
    b seek
found:
    bx lr
""")
# which divider crosses a row of tiles (counted from 1), and a row without any
rules = [0] * ROWS
for n in range(PER - 1):
    rules[(LINE0 - 16 + 12 * n + 9) // 8] = n + 1
blank = (LINE0 - 16 + 12 * 0 + 9) // 8 + 1
assert (
    rules[blank] == 0
    and len(set(rules)) == PER
    and panel_layout[blank * COLS :][:COLS] == panel_layout[(ROWS - 2) * COLS :][:COLS]
)
ruleof = data(bytes(rules))
none = string("No bonuses")
hw, hn, hb, hm = [string(x) for x in ("Worn", "New", "B  Back", "A  More")]
SZ = 8 + 16 + 184 * 2
# Draw the page. Text goes over the picture, which the game's text routine mixes
# in when it is given no background colour.
drawpage = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r0, ={-SZ&0xffffffff}
    add sp, r0
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r5, [r0]
    bl {myitems}
    adds r4, r0, #0
    lsls r0, r5, #2
    ldr r0, [r4, r0]
    add r1, sp, #24
    bl {bonuses}
    ldr r0, ={COMPARE}
    ldrb r0, [r0, #2]
    lsls r0, r0, #2
    ldr r0, [r4, r0]
    add r1, sp, #208
    bl {bonuses}
    // picture, colours first
    ldr r0, ={artpal}
    ldr r1, =0x50000e0
    movs r2, #8
tint:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne tint
    ldr r0, ={artdata}
    ldr r1, ={VRAM_TEXT+32*T_ART}
    ldr r2, ={len(panel_tiles)*8}
tiles:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne tiles
    // how many lines there are, and how many of them on this page
    movs r4, #0
    movs r5, #0
count:
    bl pair
    orrs r0, r1
    beq zero
    adds r5, #1
zero:
    adds r4, #1
    cmp r4, #{NK}
    blo count
    ldr r0, ={COMPARE}
    ldrb r0, [r0]
    movs r1, #{PER}
    muls r0, r1
    subs r5, r5, r0
    bgt some
    movs r5, #1
some:
    ldr r1, ={MENU_LAYER}
    ldr r1, [r1]
    adds r1, #128
    movs r2, #0
rows:
    ldr r0, ={ruleof}
    ldrb r0, [r0, r2]
    cmp r0, r5
    bhs plain
    adds r0, r2, #0
    b which
plain:
    movs r0, #{blank}
which:
    movs r3, #{2*COLS}
    muls r0, r3
    ldr r3, ={artmap}
    adds r0, r0, r3
    movs r3, #{COLS}
cells:
    ldrh r4, [r0]
    strh r4, [r1]
    adds r0, #2
    adds r1, #2
    subs r3, #1
    bne cells
    adds r1, #{64-2*COLS}
    adds r2, #1
    cmp r2, #{ROWS}
    bne rows
    ldr r7, ={T_TEXT}
    movs r0, #1
    str r0, [sp]
    movs r1, #3
    bl colour
    adds r0, r7, #0
    movs r1, #61
    movs r2, #20
    ldr r3, ={hw}
    bl {game.draw_text}
    movs r1, #95
    movs r2, #20
    ldr r3, ={hn}
    bl {game.draw_text}
    adds r7, r0, #0
    // r4 bonus, r5 lines so far, r6 height
    movs r4, #0
    movs r5, #0
bonus:
    bl pair
    orrs r0, r1
    bne used
    b next
used:
    ldr r2, ={COMPARE}
    ldrb r2, [r2]
    movs r1, #{PER}
    muls r2, r1
    subs r2, r5, r2
    adds r5, #1
    cmp r2, #{PER-1}
    bhi next
    movs r6, #12
    muls r6, r2
    adds r6, #{LINE0}
    movs r0, #0
    str r0, [sp]
    movs r1, #3
    bl colour
    adds r0, r7, #0
    movs r1, #5
    adds r2, r6, #0
    lsls r3, r4, #4
    push {{r0}}
    ldr r0, ={names}
    adds r3, r3, r0
    pop {{r0}}
    bl {game.draw_text}
    adds r7, r0, #0
    movs r0, #2
    str r0, [sp]
    // worn in white
    movs r1, #0
    bl colour
    bl pair
    adds r0, r1, #0
    adds r1, r4, #0
    add r2, sp, #8
    bl {amount}
    adds r3, r0, #0
    adds r0, r7, #0
    movs r1, #79
    adds r2, r6, #0
    bl {game.draw_text}
    adds r7, r0, #0
    // new: green better, red worse, yellow equal
    bl pair
    subs r0, r0, r1
    cmp r4, #51
    beq drawback
    cmp r4, #55
    bne sign
drawback:
    negs r0, r0
sign:
    movs r1, #3
    cmp r0, #0
    beq paint
    bgt better
    movs r1, #6
    b paint
better:
    movs r1, #9
paint:
    bl colour
    bl pair
    adds r1, r4, #0
    add r2, sp, #8
    bl {amount}
    adds r3, r0, #0
    adds r0, r7, #0
    movs r1, #106
    adds r2, r6, #0
    bl {game.draw_text}
    adds r7, r0, #0
next:
    adds r4, #1
    cmp r4, #{NK}
    bhs ended
    b bonus
ended:
    cmp r5, #0
    bne pages
    movs r0, #0
    str r0, [sp]
    movs r1, #0
    bl colour
    adds r0, r7, #0
    movs r1, #5
    movs r2, #{LINE0}
    ldr r3, ={none}
    bl {game.draw_text}
    adds r7, r0, #0
pages:
    // pages
    movs r1, #0
countpages:
    adds r1, #1
    subs r5, #{PER}
    bgt countpages
    ldr r0, ={COMPARE}
    strb r1, [r0, #1]
    adds r5, r1, #0
    movs r0, #0
    str r0, [sp]
    movs r1, #0
    bl colour
    adds r0, r7, #0
    movs r1, #6
    movs r2, #138
    ldr r3, ={hb}
    bl {game.draw_text}
    cmp r5, #1
    beq done
    movs r1, #72
    movs r2, #138
    ldr r3, ={hm}
    bl {game.draw_text}
done:
    ldr r0, ={SZ}
    add sp, r0
    pop {{r4, r5, r6, r7, pc}}
colour:
    push {{lr}}
    movs r0, #0
    movs r2, #0
    mvns r2, r2
    bl {game.text_colour}
    pop {{pc}}
    // amounts of bonus r4: r0 new, r1 worn
pair:
    lsls r2, r4, #1
    add r0, sp, #24
    ldrsh r0, [r0, r2]
    add r1, sp, #208
    ldrsh r1, [r1, r2]
    bx lr
""")
# The entry was chosen. Compare with the square Equip would use, whatever the
# hero's level. A second one-handed weapon is compared with the main hand. In link play
# nothing has to be sent: this only shows something to the player at this console.
opencompare = add(f"""
    push {{r3, r4, r5, r6, r7, lr}}
    bl {myitems}
    adds r7, r0, #0
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r5, [r0]
    cmp r5, #8
    blo refuse
    lsls r0, r5, #2
    ldr r6, [r7, r0]
    ldr r4, ={HERO_LEVEL-HERO_ITEMS}
    adds r4, r4, r7
    ldrb r0, [r4]
    str r0, [sp]
    movs r0, #98
    strb r0, [r4]
    adds r0, r6, #0
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    bl {game.place_for_item}
    ldr r1, [sp]
    strb r1, [r4]
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #7
    bhi refuse
    cmp r0, #2
    bne slotted
    ldrb r1, [r4, #3]
    cmp r1, #2
    bne slotted
    lsls r1, r6, #28
    lsrs r1, r1, #28
    cmp r1, #9
    beq slotted
    ldrb r1, [r7, #8]
    lsls r1, r1, #28
    lsrs r1, r1, #28
    cmp r1, #15
    bne slotted
    movs r0, #1
slotted:
    ldr r1, ={COMPARE}
    movs r2, #0
    strb r2, [r1]
    strb r0, [r1, #2]
    lsls r0, r0, #2
    ldr r4, [r7, r0]
    adds r0, r5, #0
    bl {game.describe_item}
    adds r0, r6, #0
    ldr r1, ={O_NEW}
    bl {loadpic}
    lsls r0, r4, #28
    lsrs r0, r0, #28
    cmp r0, #15
    beq bare
    adds r0, r4, #0
    ldr r1, ={O_WORN}
    bl {loadpic}
bare:
    bl {drawpage}
    ldr r0, ={SCREEN_STATE}
    movs r1, #9
    str r1, [r0]
    movs r0, #3
    b sound
refuse:
    movs r0, #5
sound:
    bl {game.play_sound}
    pop {{r3, r4, r5, r6, r7, pc}}
""")
# The lines of the menu are 0 Equip, 1 Discard, 2 Carve Rune, 3 Move Item and 4 Trade. The
# last one only exists in link play, and is Compare otherwise. In link play, Compare is a
# line of its own below it, number 5. Both are only there for the 8 squares of the backpack.
# Line 4 was chosen
hook(
    0x2C916,
    f"""
    push {{r4, lr}}
    ldr r4, ={GAME_FLAGS}
    ldr r4, [r4]
    lsls r4, r4, #26
    bpl single
    bl {game.send_message}
    pop {{r4, pc}}
single:
    bl {opencompare}
    pop {{r4, pc}}
""",
)
# or line 5. r2 = line
hook(
    0x2C90A,
    f"""
    cmp r2, #4
    bne other
    bx lr
other:
    cmp r2, #5
    bne out
    bl {opencompare}
out:
    ldr r0, =0x802c91b
    bx r0
""",
)
# Menu: draw line 4. r7 = square
hook(
    0x2A92A,
    f"""
    ldr r0, ={GAME_FLAGS}
    ldr r0, [r0]
    cmp r7, #7
    bls old
    movs r0, #32
old:
    bx lr
""",
)
# and line 5. r8 = place of line 4 in the list
wrap(
    0x2A942,
    game.menu_line,
    after=f"""
    cmp r7, #7
    bls out
    ldr r0, ={GAME_FLAGS}
    ldr r0, [r0]
    lsls r0, r0, #26
    bpl out
    ldr r0, ={MENU_PLACES}
    mov r1, r8
    adds r1, #1
    strb r1, [r0, #5]
    ldr r1, ={SCREEN_CURSOR}
    ldrb r1, [r1]
    movs r0, #5
    bl {game.menu_line}
out:
""",
)
# The game gives every line 10 tiles, from 169 on. After line 4 comes our panel, so line 5
# takes some of the item's description, which is not there while the menu is. r2 = line
hook(
    0x2C5DC,
    """
    adds r0, r0, r1
    lsrs r6, r0, #16
    cmp r2, #5
    bne done
    movs r6, #100
done:
    bx lr
""",
)
# Cursor, playing alone: down past the last line, up from the first, and the last line
# itself.
patch_one(0x2CDA4, "movs r2, #4")
patch_one(0x2CDD6, "movs r0, #4")
patch_one(0x2CDFE, "cmp r7, #4")
# The same in link play, for items with a line 2,
patch_one(0x2CD34, "movs r2, #5")
# and for all others. r4 = square, r7 = line. Up from the first line:
hook(
    0x2CD50,
    f"""
    movs r0, #4
    cmp r4, #7
    bls worn
    movs r0, #5
worn:
    ldr r1, =0x802ce0b
    bx r1
""",
)
# down, back to the first one from the last
hook(
    0x2CD26,
    f"""
    movs r0, #4
    cmp r4, #7
    bls worn
    movs r0, #5
worn:
    cmp r7, r0
    bne more
    movs r0, #0
    b set
more:
    // not from ip, as the game does: getting here may have changed it
    adds r0, r7, #1
set:
    ldr r1, =0x802ce0b
    bx r1
""",
)
# Keys while the panel is open
hook(
    0x2A7F4,
    f"""
    push {{r4, lr}}
    ldr r1, [r0, #16]
    adds r5, r0, #0
    cmp r1, #9
    bne out
    ldr r0, ={COMPARE}
    ldrb r0, [r0]
    cmp r0, #255
    beq close
    ldr r0, ={KEYS_NEW}
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    lsls r1, r1, #1
    ldrh r4, [r0, r1]
    movs r0, #2
    tst r4, r0
    bne leave
    movs r0, #1
    tst r4, r0
    beq done
    ldr r1, ={COMPARE}
    ldrb r2, [r1, #1]
    cmp r2, #1
    beq done
    ldrb r0, [r1]
    adds r0, #1
    cmp r0, r2
    blo page
    movs r0, #0
page:
    strb r0, [r1]
    bl {drawpage}
    movs r0, #2
    b sound
leave:
    ldr r1, ={COMPARE}
    movs r0, #255
    strb r0, [r1]
    movs r0, #4
    b sound
close:
    movs r0, #2
    str r0, [r5, #16]
    sub sp, #8
    movs r0, #{ROWS}
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r0, #1
    movs r1, #0
    movs r2, #2
    movs r3, #{COLS}
    bl {game.clear_tiles}
    add sp, #8
    b done
sound:
    bl {game.play_sound}
done:
    movs r1, #9
out:
    pop {{r4, pc}}
""",
)
# Every frame while it is open: hide the sprites under the panel, show the two
# items, and keep the colours in place.
spots = data(
    struct.pack(
        "<6H6H",
        0x4000 | 30,
        0x4000 | 46,
        0x6000 | O_WORN,
        0x4000 | 38,
        0x8000 | 46,
        0x6000 | O_WORN + 4,
        0x4000 | 30,
        0x4000 | 80,
        0x7000 | O_NEW,
        0x4000 | 38,
        0x8000 | 80,
        0x7000 | O_NEW + 4,
    )
)
comparesprites = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r0, ={SCREEN}
    ldr r1, [r0]
    cmp r1, #10
    bne out
    ldr r1, [r0, #16]
    cmp r1, #9
    bne out
    ldr r0, ={artpal}
    ldr r1, =0x50000e0
    bl colours
    bl {myitems}
    adds r4, r0, #0
    ldr r0, ={BAG_CURSOR}
    ldr r0, [r0]
    adds r0, #0x62
    ldrb r0, [r0]
    lsls r0, r0, #2
    ldr r0, [r4, r0]
    bl {picture}
    ldr r0, [r0, #8]
    ldr r1, =0x50002e0
    bl colours
    ldr r0, ={COMPARE}
    ldrb r0, [r0, #2]
    lsls r0, r0, #2
    ldr r7, [r4, r0]
    lsls r7, r7, #28
    lsrs r7, r7, #28
    cmp r7, #15
    beq bare
    ldr r0, [r4, r0]
    bl {picture}
    ldr r0, [r0, #8]
    ldr r1, =0x50002c0
    bl colours
bare:
    ldr r6, ={SPRITE_LIST}
    ldr r6, [r6]
    movs r5, #2
half:
    ldr r0, ={SPRITE_COUNT}
    ldrb r0, [r0]
    adds r1, r6, #0
hide:
    cmp r0, #0
    beq hidden
    subs r0, #1
    ldrh r2, [r1, #2]
    lsls r2, r2, #23
    lsrs r2, r2, #23
    cmp r2, #112
    bhi keep
    ldrb r2, [r1]
    subs r2, #16
    cmp r2, #135
    bhi keep
    movs r2, #128
    lsls r2, r2, #2
    strh r2, [r1]
keep:
    adds r1, #8
    b hide
hidden:
    ldr r1, ={COMPARE}
    ldrb r1, [r1]
    cmp r1, #255
    beq placed
    ldr r1, =992
    adds r1, r1, r6
    ldr r2, ={spots}
    movs r3, #4
    cmp r7, #15
    bne place
    adds r2, #12
    movs r3, #2
place:
    ldrh r0, [r2]
    strh r0, [r1]
    ldrh r0, [r2, #2]
    strh r0, [r1, #2]
    ldrh r0, [r2, #4]
    strh r0, [r1, #4]
    adds r2, #6
    adds r1, #8
    subs r3, #1
    bne place
placed:
    ldr r0, =1024
    adds r6, r6, r0
    subs r5, #1
    bne half
out:
    pop {{r4, r5, r6, r7, pc}}
colours:
    movs r2, #8
one:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne one
    bx lr
""")
swap_area()
