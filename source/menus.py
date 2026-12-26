"""The Mods guide on the main menu, and our three lines on the Options screen."""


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
        for i, t in enumerate(
            ["Locked items cannot", "be sold.", "Press SELECT in", "your backpack", "to unlock."]
        )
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
pages = [
    [
        "Backpacks",
        "Press START to open your backpack.",
        "There are two, with 8 items each.",
        "R: Backpack 2. L: back to Backpack 1.",
        "At a Shrine or Forge, L/R also switches them",
        "and A sells an item. The game asks first.",
        "Backpack 2 and the stash have safety copies.",
    ],
    [
        "Compare gear",
        "Press A on an item and choose Compare.",
        "You see it next to the one you are wearing.",
        "Green: better. Red: worse. Yellow: the same.",
        "If there is more to read, A turns the page.",
        "Weapons are compared with your main hand.",
        "Items you can never use cannot be compared.",
    ],
    [
        "Lock items",
        "Press SELECT on an item to lock or unlock it.",
        "A small gold lock appears on the item.",
        "Locked items cannot be sold or discarded.",
        "You can still equip, use and store them.",
        "Identical items share the same lock.",
        "After a Forge or Shrine, check the lock again.",
    ],
    [
        "Map",
        "Press SELECT in a level and choose Map.",
        "Gold arrow: you. Star: your objective.",
        "Green arrow: entrance. Red arrow: exit.",
        "Icons: Shrine, Forge, Rune Forge, Hollow.",
        "R zooms in, L zooms out, D-pad moves around.",
        "Some places appear only later in a level.",
    ],
    [
        "Ranger Hollow",
        "One stash, shared by all heroes.",
        "90 items on 10 pages. L/R changes the page.",
        "SELECT switches backpacks.",
        "A moves an item to or from the stash.",
        "Use Save Game afterwards to keep the changes.",
        "Loading an older save? See the next page.",
    ],
    [
        "Stash and older saves",
        "Loading a save does not change the stash by itself.",
        "If that hero moved items since, the game asks:",
        "A: put the stash back as it was at that save.",
        "B: keep the stash as it is now.",
        "START: cancel.",
        "A also undoes what other heroes moved since.",
    ],
    [
        "Saving",
        "72 save slots on 18 pages.",
        "Credit for the slots: supersaiyajinstackz",
        "Continue loads your latest save, manual or auto.",
        "The title screen shows its hero and level.",
        "Loading restarts the level, as in the original.",
        "Artifacts are lost only if you delete all saves.",
    ],
    [
        "Auto Save",
        "Experimental: keep saving by hand too.",
        "Off by default. Turn it on in Options.",
        "Saves about every minute, after a level up",
        "and after entering a new area.",
        "Gold quill: saved.",
        "Red quill: not saved. It tries again by itself.",
    ],
    [
        "More about Auto Save",
        "Each hero has one autosave slot. Sam has two.",
        "The newer autosave replaces the older one.",
        "To see them: Load Game, then Left from page 1.",
        "The timer pauses in menus and in the backpack.",
        "Bonus Maps can load them too, in the same way.",
        "There it saves your hero, not the Bonus Map.",
    ],
    [
        "Options",
        "L: Auto Gems picks up nearby gems for you.",
        "R: HP Bars shows health bars above enemies.",
        "Skip Intro Screens: the game starts faster.",
        "Auto Save: on or off.",
        "Animation Speed: see the next page.",
        "These settings apply to all heroes.",
    ],
    [
        "Animation Speed",
        "How fast menus open and close:",
        "Default: as in the original.",
        "Fast: about half the time. Recommended.",
        "Remove Animations: the fastest, but less pretty.",
        "The speed of the game itself does not change.",
    ],
    [
        "Loot",
        "Rare items drop more often.",
        "The same hero can find them more than once.",
        "10 link cable items now drop in single player.",
        "Loot stays for 5 minutes instead of 1.",
        "The timer stops while your backpack is open.",
        "Leaving the area can still clear it.",
    ],
    [
        "Sam and Bonus Maps",
        "Sam can be played without a link cable.",
        "In Bonus Maps, choose an empty slot and",
        "press Left or Right until you see him.",
        "Highlight a locked Bonus Map to see",
        "how to unlock it.",
    ],
    [
        "Flashcart saves",
        "Set the save type to SRAM (32 KB) by hand.",
        '"Auto" keeps only 8 KB. You would lose',
        "Backpack 2, most of the stash, your settings",
        "and the autosaves.",
        "The .sav needs the same name as the .gba.",
        "After playing, let the cart finish its backup.",
    ],
    [
        "Battery",
        "In the original, the processor never rests.",
        "Now it sleeps when there is nothing to do,",
        "for example while you read a menu.",
        "The game runs at the same speed",
        "and should use less battery.",
    ],
]
lines = sum(
    (
        [f"Mods   {n}/{len(pages)}   {p[0]}"] + (p[1:] + [""])[:6] + ["L/R   Pages      B   Back"]
        for n, p in enumerate(pages, 1)
    ),
    [],
)
assert len(lines) == 8 * len(pages) and max(map(len, lines)) < 52
swap_area()
table = strings(lines, 52)
swap_area()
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
    movs r0, #{len(pages)}
    b draw
forward:
    adds r0, #1
    cmp r0, #{len(pages)+1}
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
# The Options heading, 4 dots from the top.
patch_one(0x36976, "movs r2, #4")
# Options: 11 lines, 12 pixels apart. Every second line sits half a tile down,
# so its text needs two rows of tiles: twice the tiles, and two rows to clear.
ys = data(bytes([24 + 12 * i for i in range(8)]))
optiles = data(b"".join(x.to_bytes(2, "little") for x in [246, 271, 321, 346, 396, 490, 540, 565]))
# Height and first tile of a line.
hook(
    0x36B32,
    f"""
    ldr r0, ={optiles}
    lsls r1, r5, #1
    ldrh r0, [r0, r1]
    mov r8, r0
    ldr r6, ={ys}
    ldrb r6, [r6, r5]
    adds r0, r5, #0
    bx lr
""",
)
# Clear one row of tiles, or two for the lines in between.
hook(
    0x36BF0,
    """
    movs r0, #1
    lsls r1, r6, #29
    beq one
    movs r0, #2
one:
    str r0, [sp]
    adds r0, r6, #0
    cmp r6, #0
    bx lr
""",
)
patch_one(0x36BFE, "mov r8, r8")
patch_one(0x36C00, "mov r8, r8")
# Number of the last line.
for a in [0x36A36, 0x36E7E, 0x36EA8]:
    patch_one(a, "cmp r4, #10" if a == 0x36A36 else "movs r2, #10")
optnames = strings(["Skip Intro Screens", "Auto Save", "Animation Speed"], 20)
optvalues = strings(["On", "Off", "Default", "Fast", "Remove Animations"], 20)
optstart = data(b"".join(x.to_bytes(2, "little") for x in [615, 645, 695]))
# r0 = line, r1 = selected line: draw it. The game draws 0 to 7, we draw 8 to 10:
# Skip Intro Screens, Auto Save and Animation Speed. Their settings follow each
# other in the save: 117 is on for the first two, 120 to 122 are the three speeds.
row = add(f"""
    push {{r4, lr}}
    cmp r0, #8
    bhs special
    bl {game.draw_option}
    pop {{r4, pc}}
special:
    sub sp, #8
    str r0, [sp, #4]
    adds r4, r1, #0
    cmp r0, #10
    bne regular
    {clearbox(3,0,18,30,1)}
    movs r0, #10
    str r0, [sp, #4]
regular:
    movs r0, #1
    movs r1, #3
    ldr r2, [sp, #4]
    cmp r4, r2
    bne norm
    movs r1, #0
norm:
    movs r2, #0
    bl {game.text_colour}
    ldr r0, ={SAVE_SKIP_INTRO-8}
    ldr r2, [sp, #4]
    ldrb r0, [r0, r2]
    movs r4, #0
    cmp r2, #10
    bne binary
    movs r4, #2
    subs r0, #120
    cmp r0, #2
    bhi named
    adds r4, r4, r0
    b named
binary:
    cmp r0, #117
    beq named
    movs r4, #1
named:
    movs r0, #20
    muls r4, r0
    ldr r0, ={optvalues}
    adds r4, r4, r0
    subs r2, #8
    movs r0, #20
    muls r0, r2
    ldr r3, ={optnames}
    adds r3, r3, r0
    movs r0, #0
    str r0, [sp]
    ldr r0, ={optstart}
    lsls r1, r2, #1
    ldrh r0, [r0, r1]
    movs r1, #12
    muls r2, r1
    adds r2, #120
    str r2, [sp, #4]
    movs r1, #64
    bl {game.draw_text}
    adds r3, r4, #0
    ldr r2, [sp, #4]
    movs r1, #152
    bl {game.draw_text}
    add sp, #8
    pop {{r4, pc}}
""")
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
    ldr r1, ={SAVE_SKIP_INTRO-8}
    adds r1, r1, r0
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
# Start of the game: go to the title screen (5) instead of the first logo (2).
hook(
    0x3312C,
    f"""
    push {{lr}}
    ldr r0, ={SAVE_SKIP_INTRO}
    ldrb r0, [r0]
    cmp r0, #117
    bne normal
    movs r0, #5
    b start
normal:
    movs r0, #2
start:
    bl {game.open_screen}
    pop {{pc}}
""",
)
patch_one(0x33130, "mov r8, r8")
