"""Builds the game. Run it in this folder:

    python -m pip install -r requirements.txt
    python qos.py

It needs the game file it starts from, named rom without an extension, and writes
the finished game as shoprom. Rename that to .gba.

The parts share their names and are placed in this order. Changing the order, or
the size of anything, moves everything that follows it.

    names      what the addresses in the game are
    texts      everything we wrote on the screen, in five languages
    toolkit    how new code gets into the game
    linkplay   link play: backpack 2 of both players, and is it the same game
    base       backpack 2, and saving to battery memory
    qos        this file: drops, Sam, Bonus Map hints, picking up gems, stash pages
    fav        locking items
    padlock    the small padlock on locked items
    compare    Compare in the item menu
    movebag    Move Item, from one backpack to the other
    map        the map on the pause screen (its pictures are in maps.bin)
    icon       the quill that shows an autosave
    xp         the experience just gained, inside the vial
    damage     damage numbers above enemies
    bars       health bars, and everything drawn on top of a frame
    pickup     how many gems were just picked up
    menus      Mods, and our lines on the Options screen
    shop       shops, Ranger Hollow, and how long items stay on the ground
    saves      the save file: safety copies, save numbers, autosaves
    loadgame   the Load Game screen
    autosave   when to autosave, and Continue on the main menu
    speed      Animation Speed
    warning    the question before a save of another version is used
    bugfixes   bugs of the original game: fights, items, skills, prices, texts
    levels     Bonus Maps: the lists of places and levels, and the small maps (maps_small.bin)
    bonusmaps  the campaign paths on the Bonus Maps screen, and the difficulty there
    companion  who comes with the hero in Bonus Maps
    strength   Companions Level Up: how hard they hit
    idle       letting the processor sleep
    sound      mixing the sound with less work

How the texts of the routines are written: labels at the start of the line, all
else indented; // starts a comment; {NAMES} are filled in when building, which is
why the brackets of the assembler appear twice.
"""

for part in ("names", "texts", "toolkit", "linkplay", "base"):
    exec(open(part + ".py", encoding="utf-8").read())
# --- Our texts in the language of the game. The code uses the English ones, and
# the other languages follow at a fixed distance.
# r0 = text -> the same in the chosen language. Leaves all other texts alone.
local_text = add(f"""
    push {{r1, r2, lr}}
    ldr r1, ={ROM_START+TEXTS}
    subs r2, r0, r1
    lsrs r2, r2, #14
    bne out
    ldr r2, ={LANGUAGE}
    ldrb r2, [r2]
    cmp r2, #{len(LANGUAGES)-1}
    bhi out
    lsls r2, r2, #14
    adds r0, r0, r2
out:
    pop {{r1, r2, pc}}
""")
# The two routines that draw text, at the point where they pick it up.
hook(
    0x1D10E,
    f"""
    push {{lr}}
    mov sl, r0
    adds r0, r3, #0
    bl {local_text}
    adds r6, r0, #0
    pop {{pc}}
""",
)
hook(
    0x1D220,
    f"""
    str r0, [sp, #0x120]
    push {{lr}}
    adds r0, r3, #0
    bl {local_text}
    adds r5, r0, #0
    pop {{pc}}
""",
)
# Items with a name of their own have to pass one more chance, 1 in 20 or 1 in 10, or
# another item takes their place. With Rare Drops on High, the dice always show the
# highest number, which is the one that wins. Always High in link play: both games
# work out the finds by themselves, so they have to agree.
luck = add(f"""
    ldr r2, ={PLAYERS}
    ldrb r2, [r2]
    cmp r2, #1
    bne high
    ldr r2, ={SAVE_OPTIONS}
    ldrb r2, [r2]
    movs r3, #12
    ands r2, r3
    cmp r2, #8
    beq dice
high:
    adds r0, r1, #0
    bx lr
dice:
    push {{lr}}
    bl {game.random}
    pop {{pc}}
""")
for a in [0x3A9D0, 0x3AA1C, 0x3AA68]:
    call(a, luck)
# Build 1.6.1 had left out what follows the dice. Put it back.
patch_one(0x3A9D8, "beq 0x3a9dc")
patch_one(0x3A9DA, "b 0x3aae2")
patch_one(0x3AA24, "bne 0x3aae2")
patch_one(0x3AA70, "bne 0x3aae2")
# Ten items could only drop after a link cable event. Leave out that check.
patch_one(0x3A96C, "b 0x3a97c")
# Sam can always be chosen.
patch(
    0x30940,
    """
    movs r4, #1
    mov r8, r8
    mov r8, r8
""",
)
# Stats screen: name the line with the missing experience.
hook(
    0x27D48,
    f"""
    push {{lr}}
    cmp r5, #1
    bne old
    ldr r0, ={string("XP to level")}
    bl {local_text}
    pop {{pc}}
old:
    bl {game.text}
    pop {{pc}}
""",
)
# Locked Bonus Maps: a name and three lines on how to unlock each.
bonus_hints = strings(
    [text for hint in zip(*BONUS_HINTS.values()) for text in zip(*hint)],
    16,
)
# The game asks for the text "Locked" (106): give the hint of the selected map.
gethint = add(f"""
    push {{lr}}
    cmp r0, #106
    bne old
    ldr r0, ={MENU_ROW}
    ldr r0, [r0]
    movs r1, #3
    ands r0, r1
    lsls r0, r0, #6
    ldr r1, ={bonus_hints}
    adds r0, r0, r1
    pop {{pc}}
old:
    bl {game.text}
    pop {{pc}}
""")
# Draw it. A hint has four lines, any other text one.
drawhint = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #8
    adds r4, r3, #0
    movs r0, #1
    str r0, [sp]
    movs r5, #24
    ldr r6, =440
    movs r7, #1
    ldr r0, ={bonus_hints}
    subs r0, r4, r0
    cmp r0, #255
    bhi line
    movs r7, #4
line:
    adds r0, r6, #0
    movs r1, #200
    adds r2, r5, #0
    adds r3, r4, #0
    bl {game.draw_text}
    adds r6, #24
    adds r4, #16
    adds r5, #16
    subs r7, #1
    bne line
    add sp, #8
    pop {{r4, r5, r6, r7, pc}}
""")
# The two screens that show Bonus Maps.
for address in [0x134FE, 0x35112]:
    call(address, gethint)
for address in [0x1351A, 0x3512E]:
    call(address, drawhint)
# Going to another map wipes 7 rows of tiles. A hint needs one more.
for address in [0x13316, 0x3500E]:
    patch_one(address, "movs r0, #8")
# --- Auto Pickup Gems. Objects of kind 13 and 14 lie on the ground, and those with 15 in
# the low four bits are gems. In link play both games work out who picks up what, so each
# has to know the setting of the other player. It travels with his buttons: a console sends
# 16 bits, of which the upper six are always set. The highest is cleared when it is Off.
hook(
    0x3FF00,
    f"""
    mvns r0, r0
    strb r0, [r5, #4]
    push {{r1}}
    ldr r1, ={SAVE_OPTIONS}
    ldrb r1, [r1]
    lsls r1, r1, #31
    lsrs r1, r1, #16
    bics r0, r1
    pop {{r1}}
    bx lr
""",
)
# r0 = player, r1 = object -> r0 = 1 when he picks this one up by himself
autopick = add(f"""
    push {{r1, r2, lr}}
    adds r2, r1, #0
    adds r2, #0x60
    ldrb r2, [r2]
    subs r2, #13
    cmp r2, #1
    bhi no
    adds r1, #0x88
    ldrb r1, [r1]
    lsls r1, r1, #28
    lsrs r1, r1, #28
    cmp r1, #15
    bne no
    ldr r1, ={PLAYERS}
    ldrb r1, [r1]
    cmp r1, #1
    beq alone
    lsls r0, r0, #1
    ldr r1, ={PLAYER_HELD}
    ldrh r0, [r1, r0]
    lsrs r0, r0, #15
    pop {{r1, r2, pc}}
alone:
    ldr r0, ={SAVE_OPTIONS}
    ldrb r0, [r0]
    mvns r0, r0
    lsls r0, r0, #31
    lsrs r0, r0, #31
    pop {{r1, r2, pc}}
no:
    movs r0, #0
    pop {{r1, r2, pc}}
""")
# First: no button prompt for them.
hook(
    0x2F178,
    f"""
    ands r4, r0
    str r1, [sp, #0x24]
    push {{r0, r1, lr}}
    adds r0, r7, #0
    mov r1, r8
    bl {autopick}
    cmp r0, #0
    beq finish
    movs r4, #0
finish:
    pop {{r0, r1, pc}}
""",
)
# Then: when the hero is close enough, pick the gem up in the usual way.
hook(
    0x2F19E,
    f"""
    push {{lr}}
    bl {game.distance}
    cmp r0, #15
    bgt done
    push {{r0}}
    adds r0, r7, #0
    mov r1, r8
    bl {autopick}
    cmp r0, #0
    pop {{r0}}
    beq done
    mov r1, r8
    adds r1, #0x8c
    movs r2, #1
    strb r2, [r1, r7]
    mov r0, r8
    adds r1, r6, #0
    bl {game.pick_up}
    movs r0, #16
done:
    pop {{pc}}
""",
)
# And there: act as if the pick up button was pressed.
hook(
    0x2F5A4,
    f"""
    push {{r2, lr}}
    ldrh r2, [r0]
    adds r0, r5, #0
    mov r1, r8
    bl {autopick}
    lsls r1, r0, #8
    orrs r1, r2
    movs r0, #128
    lsls r0, r0, #1
    pop {{r2, pc}}
""",
)
patch_one(0x2F5A8, "mov r8, r8")


# --- Ranger Hollow: pages 2 to 10 of the stash. This makes the routine that loads
# them, or the one that saves them. The byte after them is 117 once they exist.
def storage(write):
    return add(
        f"""
    push {{r0, r1, r2, r3, r4, lr}}
    ldr r0, ={STASH_PAGE}
    movs r1, #0
    str r1, [r0]
    adds r0, #8
    ldr r1, ={SAVE_STASH_PAGES}
    ldr r2, =324
"""
        + (
            """
    movs r4, #0
loop:
    ldrb r3, [r0, r4]
    strb r3, [r1, r4]
    adds r4, #1
    cmp r4, r2
    blo loop
    movs r3, #0x75
    strb r3, [r1, r2]
"""
            if write
            else """
    ldrb r4, [r1, r2]
loop:
    subs r2, #1
    movs r3, #255
    cmp r4, #0x75
    bne empty
    ldrb r3, [r1, r2]
empty:
    strb r3, [r0, r2]
    cmp r2, #0
    bne loop
"""
        )
        + """
    pop {r0, r1, r2, r3, r4, pc}
"""
    )


loadpages = storage(False)
savepages = storage(True)
# Follow the hero: emptied, new, loaded and saved. saves.py and loadgame.py replace
# the last three.
for a in (0x47F2C, 0x31024, 0x314A8, 0x30F7C, 0x3105E):
    old = called_from(a)
    wrap(a, old, after="bl " + str(savepages if a in (0x30F7C, 0x3105E) else loadpages))
# r0 = page: exchange it with the one on the screen, after putting that one back. In link
# play this needs no message: the stash is only on the console of its player, and an item
# that is taken out travels with the message about it.
page = add(f"""
    push {{r0, r1, r2, r3, r4, r5, lr}}
    ldr r1, ={STASH_PAGE}
    ldr r2, [r1]
    str r0, [r1]
    cmp r2, #0
    beq restore
    adds r0, r2, #0
    bl exchange
    ldr r0, [r1]
restore:
    bl exchange
    pop {{r0, r1, r2, r3, r4, r5, pc}}
exchange:
    cmp r0, #0
    beq end
    subs r0, #1
    movs r2, #36
    muls r0, r2
    ldr r2, ={STASH_PAGES}
    adds r0, r0, r2
    ldr r2, ={LOCAL_PLAYER}
    ldrb r2, [r2]
    movs r3, #214
    lsls r3, r3, #1
    muls r3, r2
    ldr r2, ={STASH_SHOWN}
    adds r2, r2, r3
    movs r3, #9
loop:
    ldr r4, [r0]
    ldr r5, [r2]
    stm r0!, {{r5}}
    stm r2!, {{r4}}
    subs r3, #1
    bne loop
end:
    bx lr
""")
titles = strings([fill("L/R Stash  {}/10", (str(i),) * 5) for i in range(1, 11)], 32)
# Heading of Ranger Hollow (text 298): add the page.
hook(
    0x1DE12,
    f"""
    push {{lr}}
    ldr r1, =298
    cmp r0, r1
    bne old
    ldr r0, ={STASH_PAGE}
    ldr r0, [r0]
    lsls r0, r0, #5
    ldr r1, ={titles}
    adds r0, r0, r1
    pop {{pc}}
old:
    bl {game.text}
    pop {{pc}}
""",
)
for part in (
    "fav",
    "padlock",
    "compare",
    "movebag",
    "map",
    "icon",
    "xp",
    "damage",
    "bars",
    "pickup",
    "menus",
    "shop",
    "saves",
    "loadgame",
    "autosave",
    "speed",
    "warning",
    "bugfixes",
    "levels",
    "bonusmaps",
    "companion",
    "strength",
    "idle",
    "sound",
):
    exec(open(part + ".py", encoding="utf-8").read())
print("low area", hex(pos), "of 0x286200, new area", hex(high_pos), "of", hex(LIMIT))
# The number of this build, for link play: the checksum of everything else
rom[build_number - ROM_START + 4 : build_number - ROM_START + 8] = struct.pack(
    "<I", zlib.crc32(rom)
)
open("shoprom", "wb").write(rom)
