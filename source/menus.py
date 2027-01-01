"""The Mods guide on the main menu, and the Options screen."""


# Code that empties a rectangle on a layer. The caller needs 8 bytes of stack.
def clearbox(bg, x, y, w, h):
    return f"""
    movs r0, #{h}
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r0, #{bg}
    movs r1, #{x}
    movs r2, #{y}
    movs r3, #{w}
    bl {game.clear_tiles}
"""


# Code that draws one line of text. The caller needs 4 bytes of stack.
def line(tile, x, y, txt, color=3, center=1):
    return f"""
    movs r0, #1
    movs r1, #{color}
    movs r2, #0
    bl {game.text_colour}
    movs r0, #{center}
    str r0, [sp]
    ldr r0, ={tile}
    movs r1, #{x}
    movs r2, #{y}
    ldr r3, ={string(txt)}
    bl {game.draw_text}
"""


# The answer when a locked item is offered for sale.
warning = add(
    """
    push {lr}
    sub sp, #8
"""
    + clearbox(1, 15, 10, 15, 10)
    + "".join(
        line(40 + i * 20, 180, 88 + i * 12, t, 0 if i == 0 else 3)
        for i, t in enumerate(zip(*LOCKED_ITEM.values()))
    )
    + """
    add sp, #8
    pop {pc}
"""
)
# --- Main menu: one more line below Bonus Maps. autosave.py adds Continue and
# replaces these two.
patch_one(0x48156, "cmp r4, #6")
patch_one(0x48438, "movs r2, #6")
# Text 18 is the new line.
name = add(f"""
    cmp r0, #18
    bne old
    ldr r0, ={string("Mods")}
    bx lr
old:
    push {{lr}}
    bl {game.text}
    pop {{pc}}
""")
for a in [0x48526, 0x4845E, 0x48490]:
    call(a, name)
# Main menu > Mods: a title and up to six lines per page, 51 characters at most
pages = len(GUIDE["en"])


def guide_lines(pages, last):
    """All pages of one language, 8 lines each, with the title and the keys."""
    return [
        line
        for n, (title, *text) in enumerate(pages, 1)
        for line in [f"Mods   {n}/{len(pages)}   {title}"] + (text + [""])[:6] + [last]
    ]


keys_line = translate("L/R   Pages      B   Back")
lines = list(zip(*map(guide_lines, GUIDE.values(), keys_line)))
assert len(lines) == 8 * pages
table = strings(lines, 52)
erase = clearbox(0, 0, 11, 30, 9)
# r0 = page: draw it, the first and last line in grey
guide = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #8
    ldr r1, ={GUIDE_PAGE}
    strb r0, [r1]
    subs r0, #1
    ldr r4, =416
    muls r4, r0
    ldr r1, ={table}
    adds r4, r4, r1
    {erase}
    movs r5, #88
    movs r6, #1
    movs r7, #1
    str r7, [sp]
loop:
    movs r0, #1
    movs r1, #3
    cmp r5, #88
    beq white
    cmp r5, #144
    bne normal
    movs r5, #152
white:
    movs r1, #0
normal:
    movs r2, #0
    bl {game.text_colour}
    adds r0, r6, #0
    movs r1, #120
    adds r2, r5, #0
    adds r3, r4, #0
    bl {game.draw_text}
    adds r4, #52
    adds r6, #30
    adds r5, #8
    cmp r5, #152
    blo loop
    add sp, #8
    pop {{r4, r5, r6, r7, pc}}
""")
# The main menu starts with the guide closed.
wrap(
    0x480FE,
    0x48550,
    after=f"""
    ldr r0, ={GUIDE_PAGE}
    movs r1, #0
    strb r1, [r0]
""",
)
# Choosing the line opens page 1. autosave.py replaces this one too.
hook(
    0x48210,
    f"""
    push {{lr}}
    ldr r0, [r5, #8]
    cmp r0, #6
    bne old
    movs r0, #1
    bl {guide}
    pop {{pc}}
old:
    bl {game.choose_title_row}
    pop {{pc}}
""",
)
# Keys while the guide is open: L, R and B. The menu sees none of them.
hook(
    0x48206,
    f"""
    ldrh r1, [r0]
    ldr r0, ={GUIDE_PAGE}
    ldrb r0, [r0]
    cmp r0, #0
    beq original
    push {{r4, lr}}
    ldr r1, ={KEYS_NEW}
    ldrh r1, [r1]
    cmp r1, #2
    beq close
    lsrs r1, r1, #8
    cmp r1, #1
    beq forward
    cmp r1, #2
    bne done
    subs r0, #1
    bne draw
    movs r0, #{pages}
    b draw
forward:
    adds r0, #1
    cmp r0, #{pages+1}
    blo draw
    movs r0, #1
draw:
    bl {guide}
    b done
close:
    ldr r0, ={GUIDE_PAGE}
    movs r4, #0
    strb r4, [r0]
    sub sp, #8
    {erase}
    add sp, #8
again:
    adds r0, r4, #0
    movs r1, #6
    bl {game.draw_title_row}
    adds r4, #1
    cmp r4, #8
    blo again
done:
    pop {{r4}}
    pop {{r0}}
    mov lr, r0
    movs r1, #0
original:
    movs r0, #9
    bx lr
""",
)
# --- The Options screen has two pages, and L and R switch between them. The first has
# the 8 lines of the game, 0 to 7. The second has ours: 8 Skip Intro Screens, 9 Auto
# Save, 10 Animation Speed, 11 Auto Pickup Gems, 12 Enemy HP Bars, 13 Damage Numbers,
# 14 XP Numbers, 15 Rare Drops and 16 Companions Level Up. The selected line tells which
# page is open.
#
# Most lines do not start on a row of tiles, so neighbours can share tiles. Text is
# therefore mixed into what is there, and only the pixels of the old value are
# wiped. Every line has tiles of its own, so it can be drawn again at any time.
OPTIONS = 17
OUR_OPTIONS = 8  # the first of ours
GAME_X, OPTION_X, VALUE_X = 64, 24, 152
TITLE_Y, FIRST_LINE_Y, HINT_Y = 8, 28, 146
LINE_HEIGHT, OUR_LINE_HEIGHT = 14, 13  # ours are one more
TITLE_TILE, HINT_TILE = 226, 262
# The white of the game blinks, for the selected line. So borrow a colour that this screen
# does not use, a dark blue, and make it a steady white until the screen closes.
HINT_COLOUR = 13
HINT_WHITE = BG_COLOURS + 2 * (HINT_COLOUR + 1)
# How many tiles the longest name and value of a line are wide, in any language.
option_widths = [11, 12, 14, 12, 12, 16, 11, 8, 14, 18, 22, 16, 17, 21, 21, 21, 21]
option_ys, option_tiles = [], []
for number, width in enumerate(option_widths):
    if number in (0, OUR_OPTIONS):
        y, tile = FIRST_LINE_Y, HINT_TILE + 2 * 20
    option_ys.append(y)
    option_tiles.append(tile)
    y += LINE_HEIGHT if number < OUR_OPTIONS else OUR_LINE_HEIGHT
    tile += (width + 1) * 2
    assert y <= HINT_Y and tile <= 768
assert len(option_tiles) == OPTIONS
ys = data(bytes(option_ys))
optiles = data(struct.pack(f"<{OPTIONS}H", *option_tiles))
# The title of the first page is the game's own.
call(0x36968, game.text)
patch_one(0x36974, "movs r1, #120")
patch_one(0x36976, f"movs r2, #{TITLE_Y}")
call(0x36978, game.draw_text)
# r0 = height of a line: wipe its value. The map of the layer is at 0x600e000.
wipevalue = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    movs r5, #8
line:
    lsrs r1, r4, #3
    lsls r1, r1, #6
    ldr r2, ={VRAM + 0xE000 + VALUE_X // 8 * 2}
    adds r2, r2, r1
    movs r1, #7
    ands r1, r4
    lsls r1, r1, #2
    ldr r3, ={VRAM_TEXT}
    adds r3, r3, r1
    movs r6, #{30 - VALUE_X // 8}
    movs r7, #0
cell:
    ldrh r0, [r2]
    lsls r0, r0, #22
    lsrs r0, r0, #22
    cmp r0, #226
    blo empty
    lsls r0, r0, #5
    str r7, [r3, r0]
empty:
    adds r2, #2
    subs r6, #1
    bne cell
    adds r4, #1
    subs r5, #1
    bne line
    pop {{r4, r5, r6, r7, pc}}
""")
# The game's lines: height and first tile, with the old value wiped.
hook(
    0x36B32,
    f"""
    push {{lr}}
    ldr r0, ={optiles}
    lsls r1, r5, #1
    ldrh r0, [r0, r1]
    mov r8, r0
    ldr r6, ={ys}
    ldrb r6, [r6, r5]
    adds r0, r6, #0
    bl {wipevalue}
    adds r0, r5, #0
    pop {{pc}}
""",
)
# r0 = font, r1 = colour: text without a background
mixed_colour = add(f"""
    movs r2, #0
    mvns r2, r2
    push {{lr}}
    bl {game.text_colour}
    pop {{pc}}
""")
call(0x36B46, mixed_colour)
patch_one(0x36B50, f"movs r1, #{GAME_X}")
patch_one(0x36B5C, f"movs r7, #{VALUE_X}")
# Leave out clearing the rest of the row, which would cut into the neighbours.
patch_one(0x36BDE, "b 0x36c0e")
for a in range(0x36BE0, 0x36C0E, 2):
    patch_one(a, "mov r8, r8")
# The screen opens with the lines of the first page.
patch_one(0x36A36, f"cmp r4, #{OUR_OPTIONS - 1}")
# Up and Down stay on the page. r0 = address of the selected line -> r1 first, r2 last one
for a in [0x36E7C, 0x36EA6]:
    hook(
        a,
        f"""
    ldr r2, [r0]
    movs r1, #{OUR_OPTIONS}
    cmp r2, r1
    movs r2, #{OPTIONS - 1}
    bhs ours
    movs r1, #0
    movs r2, #{OUR_OPTIONS - 1}
ours:
    bx lr
""",
    )
optnames = strings(
    [
        "Skip Intro Screens",
        "Auto Save (EXPERIMENTAL)",
        "Animation Speed",
        "Auto Pickup Gems",
        "Enemy HP Bars",
        "Damage Numbers",
        "XP Numbers",
        "Rare Drops (blue items)",
        "Companions Level Up",
    ],
    32,
)
optvalues = strings(["On", "Off", "Default", "Fast", "Remove Animations", "High", "Normal"], 20)
# Lines 13 to 15 have two bits each in the save, from here on.
two_bits = data(bytes([4, 6, 2]))
# r0 = line 8 to 15 -> number of its value in optvalues. In the save, 117 is on for
# lines 8, 9 and 16, and 120 to 122 are the three speeds. Lines 11 and 12 are bits, where
# set means off, so that both are off in an empty save. Lines 13 to 15 have two bits: only
# the value 2 is On or Normal, so that an empty save, all set or all clear, means Off and High.
value_of = add(f"""
    cmp r0, #16
    beq companions
    cmp r0, #13
    bhs two
    cmp r0, #11
    bhs bits
    ldr r1, ={SAVE_SKIP_INTRO-8}
    ldrb r1, [r1, r0]
    cmp r0, #10
    beq speed
on_off:
    movs r0, #0
    cmp r1, #117
    beq done
    movs r0, #1
done:
    bx lr
companions:
    ldr r1, ={SAVE_COMPANIONS}
    ldrb r1, [r1]
    b on_off
speed:
    movs r0, #2
    subs r1, #120
    cmp r1, #2
    bhi done
    adds r0, r0, r1
    bx lr
bits:
    ldr r1, ={SAVE_OPTIONS}
    ldrb r1, [r1]
    subs r0, #11
    lsrs r1, r0
    movs r0, #1
    ands r0, r1
    bx lr
two:
    ldr r2, ={two_bits-13}
    ldrb r2, [r2, r0]
    ldr r1, ={SAVE_OPTIONS}
    ldrb r1, [r1]
    lsrs r1, r2
    movs r2, #3
    ands r1, r2
    cmp r0, #15
    beq drops
    movs r0, #0
    cmp r1, #2
    beq shown
    movs r0, #1
shown:
    bx lr
drops:
    movs r0, #6
    cmp r1, #2
    beq normal
    movs r0, #5
normal:
    bx lr
""")
# r0 = line, r1 = selected line: draw it.
row = add(f"""
    push {{r4, r5, r6, lr}}
    cmp r0, #8
    bhs ours
    bl {game.draw_option}
    pop {{r4, r5, r6, pc}}
ours:
    sub sp, #4
    adds r4, r0, #0
    movs r0, #1
    cmp r4, r1
    beq selected
    movs r1, #3
    b colour
selected:
    movs r1, #0
colour:
    bl {mixed_colour}
    ldr r5, ={ys}
    ldrb r5, [r5, r4]
    adds r0, r5, #0
    bl {wipevalue}
    adds r0, r4, #0
    bl {value_of}
    movs r1, #20
    muls r0, r1
    ldr r6, ={optvalues}
    adds r6, r6, r0
    movs r0, #0
    str r0, [sp]
    ldr r3, ={optnames}
    adds r0, r4, #0
    subs r0, #8
    lsls r0, r0, #5
    adds r3, r3, r0
    ldr r0, ={optiles}
    lsls r1, r4, #1
    ldrh r0, [r0, r1]
    movs r1, #{OPTION_X}
    adds r2, r5, #0
    bl {game.draw_text}
    adds r3, r6, #0
    adds r2, r5, #0
    movs r1, #{VALUE_X}
    bl {game.draw_text}
    add sp, #4
    pop {{r4, r5, r6, pc}}
""")
mod_options = string("Mod Options")
page_hints = strings(["L/R   Mod Options", "L/R   Options"], 32)
# The last line says what L and R lead to. r0 = 0 or 32 for the open page
draw_page_hint = add(f"""
    push {{r4, lr}}
    sub sp, #4
    adds r4, r0, #0
    movs r0, #1
    movs r1, #{HINT_COLOUR}
    bl {mixed_colour}
    movs r0, #1
    str r0, [sp]
    ldr r3, ={page_hints}
    adds r3, r3, r4
    ldr r0, ={HINT_TILE}
    movs r1, #120
    movs r2, #{HINT_Y}
    bl {game.draw_text}
    add sp, #4
    pop {{r4, pc}}
""")
hook(
    0x36A3A,
    f"""
    push {{lr}}
    movs r0, #0
    bl {draw_page_hint}
    bl {game.finish_sprites}
    pop {{pc}}
""",
)
# r0 = selected line: draw its whole page, on an empty layer.
draw_options = add(f"""
    push {{r4, r5, r6, lr}}
    sub sp, #8
    adds r5, r0, #0
    movs r0, #20
    str r0, [sp]
    movs r0, #0
    str r0, [sp, #4]
    movs r0, #3
    movs r1, #0
    movs r2, #0
    movs r3, #30
    bl {game.clear_tiles}
    movs r0, #0
    str r0, [sp]
    mov r0, sp
    ldr r1, ={VRAM_TEXT + 32 * TITLE_TILE}
    ldr r2, ={1 << 24 | 8 * (768 - TITLE_TILE)}
    svc #12
    movs r0, #2
    movs r1, #3
    bl {mixed_colour}
    movs r4, #0
    ldr r3, ={mod_options}
    cmp r5, #{OUR_OPTIONS}
    bhs title
    movs r0, #56
    bl {game.text}
    adds r3, r0, #0
title:
    movs r0, #1
    str r0, [sp]
    movs r0, #{TITLE_TILE}
    movs r1, #120
    movs r2, #{TITLE_Y}
    bl {game.draw_text}
    movs r4, #0
    movs r6, #{OUR_OPTIONS - 1}
    cmp r5, #{OUR_OPTIONS}
    blo line
    movs r4, #{OUR_OPTIONS}
    movs r6, #{OPTIONS - 1}
line:
    adds r0, r4, #0
    adds r1, r5, #0
    bl {row}
    adds r4, #1
    cmp r4, r6
    bls line
    movs r0, #0
    cmp r5, #{OUR_OPTIONS}
    blo hint
    movs r0, #32
hint:
    bl {draw_page_hint}
    add sp, #8
    pop {{r4, r5, r6, pc}}
""")
# L or R, and nothing else: the first line of the other page.
hook(
    0x36AD8,
    f"""
    push {{lr}}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    lsls r0, r0, #1
    ldr r1, ={KEYS_NEW}
    ldrh r0, [r1, r0]
    lsls r0, r0, #22
    lsrs r0, r0, #22
    beq done
    lsls r1, r0, #24
    bne done
    ldr r1, ={MENU_ROW}
    ldr r2, [r1]
    movs r0, #0
    cmp r2, #{OUR_OPTIONS}
    bhs change
    movs r0, #{OUR_OPTIONS}
change:
    str r0, [r1]
    bl {draw_options}
    movs r0, #2
    bl {game.play_sound}
done:
    ldr r0, ={HINT_WHITE}
    ldr r1, =0x7fff
    strh r1, [r0]
    bl {game.finish_sprites}
    pop {{pc}}
""",
)
# Closing the screen: put the dark blue back, from the game's copy of all colours.
wrap(
    0x36F12,
    game.stop_effects,
    before=f"""
    ldr r0, ={COLOURS}
    ldr r0, [r0]
    ldrh r0, [r0, #{HINT_WHITE - BG_COLOURS}]
    ldr r1, ={HINT_WHITE}
    strh r0, [r1]
""",
)
# Everywhere the game draws a line.
for a in [0x36A2C, 0x36E3A, 0x36EB8, 0x36EC0]:
    call(a, row)
# A, and Left or Right: change our settings, leave the others to the game.
for a, old in [(0x36A8E, 0x36F20), (0x36AB6, 0x36C1C)]:
    hook(
        a,
        f"""
    push {{lr}}
    ldr r0, ={MENU_ROW}
    ldr r0, [r0]
    cmp r0, #8
    bhs toggle
    bl {old}
    pop {{pc}}
toggle:
    adds r3, r0, #0
    ldr r1, ={SAVE_COMPANIONS}
    cmp r3, #16
    beq one_byte
    cmp r3, #11
    blo bytes
    cmp r3, #13
    bhs two
    // lines 11 and 12 are bits
    subs r0, #10
    ldr r1, ={SAVE_OPTIONS}
    ldrb r2, [r1]
    eors r0, r2
    b store
two:
    // Of the two bits, 2 becomes 1 for Rare Drops and 3 for the others. All else becomes 2.
    push {{r4}}
    ldr r1, ={two_bits-13}
    ldrb r1, [r1, r3]
    ldr r4, ={SAVE_OPTIONS}
    ldrb r2, [r4]
    adds r0, r2, #0
    lsrs r0, r1
    lsls r0, r0, #30
    lsrs r0, r0, #30
    cmp r0, #2
    beq was2
    movs r0, #2
    b joined
was2:
    movs r0, #3
    cmp r3, #15
    bne joined
    movs r0, #1
joined:
    lsls r0, r1
    push {{r3}}
    movs r3, #3
    lsls r3, r1
    bics r2, r3
    pop {{r3}}
    orrs r0, r2
    adds r1, r4, #0
    pop {{r4}}
    b store
bytes:
    ldr r1, ={SAVE_SKIP_INTRO-8}
    adds r1, r1, r0
one_byte:
    ldrb r0, [r1]
    cmp r3, #10
    bne binary
    subs r0, #120
    cmp r0, #2
    bls valid
    movs r0, #0
valid:
    ldr r2, ={KEYS_NEW}
    ldrh r2, [r2]
    lsls r2, r2, #26
    bpl next
    adds r0, #1
next:
    adds r0, #1
    cmp r0, #3
    blo encoded
    subs r0, #3
encoded:
    adds r0, #120
    b store
binary:
    cmp r0, #117
    beq disable
    movs r0, #117
    b store
disable:
    movs r0, #255
store:
    strb r0, [r1]
    cmp r3, #9
    bne keepclock
    ldr r1, ={AUTOSAVE_LEVEL}
    movs r0, #0
    str r0, [r1]
    subs r1, #9
    strb r0, [r1]
keepclock:
    adds r0, r3, #0
    adds r1, r3, #0
    bl {row}
    movs r0, #2
    bl {game.play_sound}
    pop {{pc}}
""",
    )
