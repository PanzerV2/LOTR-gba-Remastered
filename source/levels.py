"""Bonus Maps: every level of the campaign and of the Bonus Maps, in two lists.

After the card comes the list of places, then the levels of that place, with a map of the
level where the cards were. The names of places and levels are the game's own.

A level opens for a hero once he has done it in his campaign. The save only keeps the level
where he is now, but his story is one line, so all before it are done.
"""

# --- The story of each path, in order: a place, then its levels. The number of a place is
# also that of its name. A place can come twice, its levels are put together.
ANDUIN, ORC_TOWER, CIRITH, FLAGSHIP, CRACK, DIMHOLT, DOCKS, MT_DOOM, DUNHARROW = range(9)
ENTWOOD, GORGOROTH, HORNBURG, ICE_CAVE, ISENGARD, ITHILIEN, MINAS_TIRITH = range(9, 16)
MORGUL, DWARF_HALLS, PATHS_OF_DEAD, BEACON, BATTLE, FIELDS, ROHAN, SHELOB, AMON_SUL = range(18, 27)
MOUNTAINS = 27
# The strand is the part of the story that a level shows, some change when a hero returns.
STORY = [
    # Paths of the Dead: Aragorn, Legolas, Gimli
    (
        0,
        [
            (ISENGARD, [51, 55, 54, 52, 56, 57, 50]),
            (ROHAN, [113, 114, 112, 108]),
            (DUNHARROW, [32, 34, 30, 31]),
            (DIMHOLT, [23, 20, 21, 19, 22]),
            (PATHS_OF_DEAD, [88, 87, 85, 86]),
            (MOUNTAINS, [125, 124, 127, 123]),
            (ANDUIN, [2, 3, 0, 1]),
            (DOCKS, [24]),
            (FLAGSHIP, [15, 14]),
            (DOCKS, [25]),
            (FIELDS, [107, 102]),
            (BEACON, [92]),
            (ITHILIEN, [60, 61, 59, 58]),
        ],
    ),
    # Pelennor Fields: Eowyn
    (
        4,
        [
            (ROHAN, [109, 110, 112, 113, 114, 111, 108]),
            (DUNHARROW, [32, 34, 30, 35, 33, 31]),
            (MOUNTAINS, [125, 129]),
            (ICE_CAVE, [48]),
            (MOUNTAINS, [124, 127, 123]),
            (BATTLE, [93]),
            (FIELDS, [104]),
            (BATTLE, [96]),
            (FIELDS, [106, 100, 101, 99]),
            (BATTLE, [94, 98]),
        ],
    ),
    # Minas Tirith: Gandalf. He is in 92 and 62 before the West Fields too, 97, and in 63 before
    # the tomb, 67. The lists have the second time: the first ones are mostly story.
    # So is 68, the balcony.
    (
        2,
        [
            (ISENGARD, [51, 55, 57, 53, 50]),
            (ROHAN, [113, 114, 112, 108]),
            (MOUNTAINS, [128, 126, 122, 123]),
            (BATTLE, [97]),
            (FIELDS, [105, 103]),
            (BEACON, [90, 91]),
            (BATTLE, [95]),
            (FIELDS, [100]),
            (BEACON, [92]),
            (MINAS_TIRITH, [62, 69, 73, 72, 71, 67, 63]),
            (ITHILIEN, [60, 61, 59, 58]),
        ],
    ),
    # Mt Doom: Frodo, and Sam while he is on his own
    (
        6,
        [
            (MORGUL, [79, 76, 78, 77, 74, 80, 75]),
            (CIRITH, [12, 8, 10]),
            (SHELOB, [117, 115, 116]),
            (CIRITH, [13, 6, 9]),
            (ORC_TOWER, [5, 4]),
            (CIRITH, [7]),
            (GORGOROTH, [42, 43, 41, 40]),
            (MT_DOOM, [27, 29, 28, 26]),
            (CRACK, [18, 16, 17]),
        ],
    ),
]
# The Bonus Maps, in the order of their cards
BONUS = [
    (DWARF_HALLS, [82, 83, 84, 81, 49]),
    (AMON_SUL, [121]),
    (HORNBURG, [46, 47]),
    (ENTWOOD, [37, 38, 39, 36]),
]
# Where the story begins a level in another way: (path, level): (strand, entrance)
BEGINS = {(2, 51): (2, 2), (2, 57): (2, 1)}
# How far a hero is when he is there again: path, level, strand or ANY, 0 at any entrance or 1
# not at the first one, and the level that comes next in his story.
ANY = 255
AGAIN = [
    (0, 55, 1, 0, 50),
    (2, 55, ANY, 1, 50),
    (2, 92, 3, 0, 97),
    (2, 92, 4, 0, 97),
    (2, 62, 3, 0, 97),
    (2, 62, 4, 0, 97),
    (2, 63, 3, 0, 67),
    (3, 115, 7, 0, 13),
    (3, 117, 7, 0, 13),
    (3, 10, 7, 0, 13),
    (3, 13, ANY, 1, 10),
]
# Levels beside the story of a path. A hero there counts as being at this level.
BESIDE = [
    {53: 50, 111: 108, 35: 31, 33: 31, 129: 124, 48: 124},
    {},
    {54: 57, 52: 57, 56: 57, 111: 108, 68: 63},
    # The Secret Cave, a hidden way from the Gate to the Bridge with nothing to do in it
    {89: 74},
]
PLACE_STATE, LEVEL_STATE = 1, 7  # of the screen: 0 card, 2 difficulty, 3 go, then our own
MULTI_CARDS = 0x6C9E4  # the cards of link play
CARD = 28  # three addresses of its picture, x and y at 16, name, colours, unlock bits
PLACE_NAMES, LEVEL_NAMES = 107, 136  # the game's texts with the first name of each

places, levels = bytearray(), bytearray()  # 4 bytes each
card_lists = bytearray()  # for each card: its first place, how many places
progress = bytearray()  # for each path and level: how many of the story come before it
story_lines = []
for path, (strand, story) in enumerate([(0, [bonus]) for bonus in BONUS] + STORY):
    path -= len(BONUS)
    line = [level for place, some in story for level in some]
    story_lines.append(line)
    card_lists += bytes([len(places) // 4, len(dict(story))])
    for place in dict(story):
        here = [level for name, some in story if name == place for level in some]
        places += bytes([place, len(here), len(levels) // 4, line.index(here[0])])
        for level in here:
            part, entrance = BEGINS.get((path, level), (strand, 0))
            levels += bytes([level, entrance, part, line.index(level)])
    if path >= 0:
        before = {level: number for number, level in enumerate(line)}
        before.update((level, before[at]) for level, at in BESIDE[path].items())
        progress += bytes(before.get(level, 0) for level in range(LEVELS))
again = bytearray()
for path, level, strand, entrance, following in AGAIN:
    again += bytes([path, level, strand, entrance, story_lines[4 + path].index(following), 0])
swap_area()
places, levels = data(bytes(places)), data(bytes(levels))
card_lists, progress = data(bytes(card_lists)), data(bytes(progress))
again = data(bytes(again) + bytes([ANY] * 2))
# For each hero: his path, then the bit of his mark. 0 Frodo, 1 Legolas, 2 Aragorn,
# 3 Gandalf, 4 Eowyn, 5 Gimli, 6 Sam, 7 Smeagol
heroes = data(bytes([3, 0, 0, 2, 1, 0, 3, 255] + [8, 9, 11, 12, 10, 13, 8, 8]))
SAM = 6
bonus_bits = data(b"".join(rom[MULTI_CARDS + CARD * n + 24 :][:4] for n in range(4, 8)))
# r0 = card -> how many levels of its story are open, 0 when the card is locked. 255 is all.
# Only changes r0.
opened = add(f"""
    push {{r1, r2, r3, r4, r5, r6, r7, lr}}
    ldr r6, ={SAVE_UNLOCKED}
    ldr r6, [r6]
    subs r0, #4
    bpl path
    // a Bonus Map
    lsls r0, r0, #2
    ldr r1, ={bonus_bits+16}
    ldr r1, [r1, r0]
    tst r1, r6
    beq none
all:
    movs r0, #255
    b end
none:
    movs r0, #0
    b end
path:
    ldr r1, ={HERO_NUMBER}
    ldrb r1, [r1]
    ldr r2, ={heroes}
    adds r2, r2, r1
    ldrb r3, [r2, #8]
    lsrs r6, r3
    lsls r6, r6, #31
    bne all
    ldrb r3, [r2]
    cmp r3, r0
    bne none
    ldr r2, ={CAMPAIGN_LEVEL}
    ldrh r3, [r2]
    cmp r3, #{LEVELS}
    bhs none
    ldrb r4, [r2, #2]
    ldrb r5, [r2, #3]
    // a Sam made in Bonus Maps has no strand
    cmp r1, #{SAM}
    bne known
    cmp r4, #0
    beq none
known:
    // there again?
    ldr r2, ={again}
look:
    ldrb r1, [r2]
    cmp r1, #{ANY}
    beq first
    cmp r1, r0
    bne other
    ldrb r1, [r2, #1]
    cmp r1, r3
    bne other
    ldrb r1, [r2, #2]
    cmp r1, #{ANY}
    beq anywhere
    cmp r1, r4
    bne other
anywhere:
    ldrb r1, [r2, #3]
    cmp r1, #0
    beq found
    cmp r5, #0
    bne found
other:
    adds r2, #6
    b look
found:
    ldrb r0, [r2, #4]
    b end
first:
    movs r6, #{LEVELS}
    muls r6, r0
    adds r6, r6, r3
    ldr r2, ={progress}
    ldrb r0, [r2, r6]
end:
    pop {{r1, r2, r3, r4, r5, r6, r7, pc}}
""")
# The same for the selected card
opened_here = add(f"""
    push {{lr}}
    ldr r0, ={MENU_ROW}
    ldr r0, [r0]
    bl {opened}
    pop {{pc}}
""")
# r0 = 0 for the places of the selected card, 1 for the levels of the selected place
# -> r0 = how many of them are open, r1 = their list
open_list = add(f"""
    push {{r4, r5, r6, lr}}
    adds r4, r0, #0
    ldr r5, ={SCREEN}
    ldr r0, [r5, #8]
    lsls r0, r0, #1
    ldr r1, ={card_lists}
    adds r1, r1, r0
    ldrb r2, [r1, #1]
    ldrb r1, [r1]
    lsls r1, r1, #2
    ldr r0, ={places}
    adds r1, r1, r0
    cmp r4, #0
    beq known
    ldr r0, [r5, #12]
    lsls r0, r0, #2
    adds r1, r1, r0
    ldrb r2, [r1, #1]
    ldrb r1, [r1, #2]
    lsls r1, r1, #2
    ldr r0, ={levels}
    adds r1, r1, r0
known:
    bl {opened_here}
    adds r3, r0, #0
    movs r0, #0
    adds r4, r1, #3
count:
    ldrb r5, [r4]
    cmp r5, r3
    bhs end
    adds r4, #4
    adds r0, #1
    cmp r0, r2
    blo count
end:
    pop {{r4, r5, r6, pc}}
""")
# r1 -> the four bytes of the selected level
selected_level = add(f"""
    push {{r2, lr}}
    movs r0, #1
    bl {open_list}
    ldr r2, ={CHOSEN_LEVEL}
    ldr r2, [r2]
    lsls r2, r2, #2
    adds r1, r1, r2
    pop {{r2, pc}}
""")

# --- The lists on the right
LINES = 6  # what fits
LIST_TILE, LIST_Y, TITLE_TILE, TITLE_Y = 146, 40, 81, 24
ARROW_TILE = 340
ARROW_COLOUR, ARROW_RGB = 15, 18 | 11 << 5 | 2 << 10
arrow = data(
    b"".join(
        sum((ARROW_COLOUR if x >= 9 - y else 0) << 4 * x for x in range(8)).to_bytes(4, "little")
        if 2 <= y < 6
        else bytes(4)
        for y in [0, 0, 2, 3, 4, 5, 0, 0]
    )
)
# Clear rows of text on the right. r0 = first row, r1 = how many
clear_rows = add(f"""
    push {{lr}}
    sub sp, #8
    str r1, [sp]
    movs r1, #0
    str r1, [sp, #4]
    adds r2, r0, #0
    movs r0, #2
    movs r1, #12
    movs r3, #20
    bl {game.clear_tiles}
    add sp, #8
    pop {{pc}}
""")
# r0 = tile, r1 = y, r2 = text, r3 = not 0 when it is the selected line
draw_line = add(f"""
    push {{r4, r5, r6, lr}}
    sub sp, #4
    adds r4, r0, #0
    adds r5, r1, #0
    adds r6, r2, #0
    movs r1, #0
    cmp r3, #0
    bne selected
    movs r1, #12
selected:
    movs r0, #1
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    adds r0, r4, #0
    movs r1, #200
    adds r2, r5, #0
    adds r3, r6, #0
    bl {game.draw_text}
    add sp, #4
    pop {{r4, r5, r6, pc}}
""")
# r0 = place in the text layer, r1 = 0 for up or 8 for down: an arrow in two halves
draw_arrow = add(f"""
    push {{r4, lr}}
    lsls r1, r1, #8
    ldr r2, ={ARROW_TILE}
    adds r1, r1, r2
    strh r1, [r0]
    movs r2, #4
    lsls r2, r2, #8
    adds r1, r1, r2
    strh r1, [r0, #2]
    ldr r0, ={arrow}
    ldr r1, ={VRAM_TEXT+32*ARROW_TILE}
    ldr r2, =0x4000008
    bl {game.copy_words}
    ldr r1, ={BG_COLOURS+2*ARROW_COLOUR}
    ldr r2, ={ARROW_RGB}
    strh r2, [r1]
    pop {{r4, pc}}
""")
# The title and the list, as the state of the screen asks: the first lines while a card is
# selected, the places while one of them is chosen, and the levels from then on.
draw_list = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #8
    movs r0, #3
    movs r1, #9
    bl {clear_rows}
    ldr r5, ={SCREEN}
    ldr r1, [r5, #16]
    ldr r2, [r5, #8]
    // sp = 0 places, 1 levels. r7 = the selected line
    movs r0, #1
    ldr r7, ={CHOSEN_LEVEL}
    ldr r7, [r7]
    cmp r1, #{PLACE_STATE}
    bhi levels
    beq places
    movs r7, #0
    subs r7, #1
    cmp r2, #4
    blo levels
    b places_known
places:
    ldr r7, [r5, #12]
places_known:
    movs r0, #0
levels:
    str r0, [sp]
    // the levels of a path have the name of their place above them
    cmp r0, #0
    beq card
    cmp r2, #4
    blo card
    movs r0, #0
    bl {open_list}
    ldr r0, [r5, #12]
    lsls r0, r0, #2
    ldrb r0, [r1, r0]
    adds r0, #{PLACE_NAMES}
    bl {game.text}
    adds r2, r0, #0
    movs r0, #{TITLE_TILE}
    movs r1, #{TITLE_Y}
    movs r3, #0
    bl {draw_line}
    b title_done
card:
    bl {game.draw_path_title}
title_done:
    ldr r0, [sp]
    bl {open_list}
    adds r4, r0, #0
    beq done
    adds r6, r1, #0
    // the first line that shows: the selected one is the third, except at both ends
    subs r5, r7, #2
    subs r0, r4, #{LINES}
    cmp r5, r0
    ble not_last
    adds r5, r0, #0
not_last:
    cmp r5, #0
    bge scrolled
    movs r5, #0
scrolled:
    cmp r5, #0
    beq no_more_above
    ldr r0, ={TEXT_MAP+64*4+2*24}
    movs r1, #0
    bl {draw_arrow}
no_more_above:
    adds r0, r5, #{LINES}
    cmp r0, r4
    bhs no_more_below
    ldr r0, ={TEXT_MAP+64*11+2*24}
    movs r1, #8
    bl {draw_arrow}
no_more_below:
    lsls r0, r5, #2
    adds r6, r6, r0
    movs r0, #0
    str r0, [sp, #4]
line:
    cmp r5, r4
    bhs done
    ldrb r0, [r6]
    adds r0, #{PLACE_NAMES}
    ldr r1, [sp]
    cmp r1, #0
    beq named
    adds r0, #{LEVEL_NAMES-PLACE_NAMES}
named:
    bl {game.text}
    adds r2, r0, #0
    movs r3, #1
    cmp r5, r7
    beq this
    movs r3, #0
this:
    ldr r1, [sp, #4]
    movs r0, #20
    muls r0, r1
    adds r0, #{LIST_TILE}
    lsls r1, r1, #3
    adds r1, #{LIST_Y}
    bl {draw_line}
    adds r6, #4
    adds r5, #1
    ldr r1, [sp, #4]
    adds r1, #1
    str r1, [sp, #4]
    cmp r1, #{LINES}
    blo line
done:
    add sp, #8
    pop {{r4, r5, r6, r7, pc}}
""")

# --- The map on the left, in the place of the cards. The pictures come from maps_small.bin:
# a table with the address of each level, then width and height in tiles, 192 colours and
# the tiles. The screen leaves colours 64 to 255 and two parts of picture memory free.
SMALL_MAPS = -(-len(rom) // 0x10000) * 0x10000
small_maps = open("maps_small.bin", "rb").read()
rom += bytes(SMALL_MAPS - len(rom)) + small_maps
rom += bytes(-(len(rom) + 0x2000) & 0xFFFF) + bytes(0x2000)
SMALL_MAPS += ROM_START
TILES_1, TILES_2, FIRST_PART = 0x6005800, 0x600BC00, 160
NUMBER_1, NUMBER_2 = [(at - 0x6004000) // 64 for at in (TILES_1, TILES_2)]
EMPTY = NUMBER_2 + 143  # a tile that stays empty
MAP_LAYER = 0x600E000
hide_map = add(f"""
    ldr r2, ={REG_DISPCNT}
    ldrh r0, [r2]
    ldr r1, =0x800
    bics r0, r1
    lsls r1, r1, #1
    orrs r0, r1
    strh r0, [r2]
    bx lr
""")
show_map = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #4
    // without the cards, and without the old picture
    ldr r2, ={REG_DISPCNT}
    ldrh r0, [r2]
    ldr r1, =0x1800
    bics r0, r1
    strh r0, [r2]
    bl {selected_level}
    ldrb r0, [r1]
    lsls r0, r0, #2
    ldr r1, ={SMALL_MAPS}
    ldr r4, [r1, r0]
    cmp r4, #0
    beq end
    adds r4, r4, r1
    movs r0, #0
    str r0, [sp]
    mov r0, sp
    ldr r1, ={0x6004000+64*EMPTY}
    ldr r2, =0x5000010
    bl {game.copy_words}
    ldr r0, ={EMPTY|EMPTY<<16}
    str r0, [sp]
    mov r0, sp
    ldr r1, ={MAP_LAYER}
    ldr r2, =0x5000200
    bl {game.copy_words}
    adds r0, r4, #4
    ldr r1, ={BG_COLOURS+2*64}
    ldr r2, =0x4000060
    bl {game.copy_words}
    // r5 = how many tiles. The first ones, then the rest
    ldrb r0, [r4]
    ldrb r5, [r4, #1]
    muls r5, r0
    movs r6, #{FIRST_PART}
    cmp r5, r6
    bhs two_parts
    adds r6, r5, #0
two_parts:
    movs r0, #194
    lsls r0, r0, #1
    adds r7, r4, r0
    adds r0, r7, #0
    ldr r1, ={TILES_1}
    lsls r2, r6, #4
    movs r3, #64
    lsls r3, r3, #20
    orrs r2, r3
    bl {game.copy_words}
    subs r2, r5, r6
    beq copied
    lsls r0, r6, #6
    adds r0, r0, r7
    ldr r1, ={TILES_2}
    lsls r2, r2, #4
    movs r3, #64
    lsls r3, r3, #20
    orrs r2, r3
    bl {game.copy_words}
copied:
    // in the middle of 19 columns and 17 rows, below the title
    ldrb r5, [r4]
    ldrb r6, [r4, #1]
    movs r0, #19
    subs r0, r0, r5
    lsrs r0, r0, #1
    movs r1, #17
    subs r1, r1, r6
    lsrs r1, r1, #1
    adds r1, #2
    lsls r1, r1, #5
    adds r0, r0, r1
    lsls r0, r0, #1
    ldr r1, ={MAP_LAYER}
    adds r0, r0, r1
    movs r1, #{NUMBER_1}
rows:
    adds r2, r0, #0
    adds r3, r5, #0
cells:
    strh r1, [r2]
    adds r2, #2
    adds r1, #1
    cmp r1, #{NUMBER_1+FIRST_PART-1}
    bls same_part
    ldr r7, ={NUMBER_1+FIRST_PART}
    cmp r1, r7
    bne same_part
    ldr r1, ={NUMBER_2}
same_part:
    subs r3, #1
    bne cells
    adds r0, #64
    subs r6, #1
    bne rows
    ldr r2, ={REG_BG0CNT}
    ldr r0, ={2 | 1 << 2 | 0x80 | (MAP_LAYER - VRAM) // 0x800 << 8}
    strh r0, [r2, #6]
    // half a tile further when it cannot be in the middle otherwise
    movs r1, #1
    ldrb r0, [r4]
    mvns r0, r0
    ands r0, r1
    lsls r0, r0, #2
    rsbs r0, r0, #0
    strh r0, [r2, #20]
    ldrb r0, [r4, #1]
    mvns r0, r0
    ands r0, r1
    lsls r0, r0, #2
    rsbs r0, r0, #0
    strh r0, [r2, #22]
    ldr r2, ={REG_DISPCNT}
    ldrh r0, [r2]
    ldr r1, =0x800
    orrs r0, r1
    strh r0, [r2]
end:
    add sp, #4
    pop {{r4, r5, r6, r7, pc}}
""")

# --- The keys while a place or a level is chosen. r0 = state, r1 = keys
list_keys = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    adds r6, r1, #0
    ldr r5, ={SCREEN}
    lsls r0, r6, #31
    bne choose
    movs r0, #6
    tst r0, r6
    bne back
    // Up and Down
    movs r0, #0xc0
    ands r6, r0
    beq end
    movs r0, #0
    cmp r4, #{PLACE_STATE}
    beq counted
    movs r0, #1
counted:
    bl {open_list}
    cmp r0, #2
    blo end
    ldr r7, ={SCREEN_CURSOR}
    cmp r4, #{PLACE_STATE}
    beq known
    ldr r7, ={CHOSEN_LEVEL}
known:
    ldr r2, [r7]
    cmp r6, #0x40
    beq up
    adds r2, #1
    cmp r2, r0
    blo moved
    movs r2, #0
    b moved
up:
    subs r2, #1
    bpl moved
    subs r2, r0, #1
moved:
    str r2, [r7]
    movs r0, #2
    bl {game.play_sound}
    bl {draw_list}
    cmp r4, #{PLACE_STATE}
    beq end
    bl {show_map}
    b end
back:
    movs r0, #4
    bl {game.play_sound}
    cmp r4, #{PLACE_STATE}
    beq cards
    bl {hide_map}
    ldr r0, [r5, #8]
    cmp r0, #4
    blo cards
    movs r0, #{PLACE_STATE}
    b go_back
cards:
    movs r0, #0
go_back:
    str r0, [r5, #16]
    bl {draw_list}
    b end
choose:
    movs r0, #3
    bl {game.play_sound}
    cmp r4, #{PLACE_STATE}
    bne difficulty
    movs r0, #{LEVEL_STATE}
    str r0, [r5, #16]
    movs r0, #0
    ldr r1, ={CHOSEN_LEVEL}
    str r0, [r1]
    bl {draw_list}
    bl {show_map}
    b end
difficulty:
    movs r0, #2
    str r0, [r5, #16]
    ldr r1, [r5, #4]
    adds r0, r1, #0
    bl {game.draw_difficulty}
end:
    pop {{r4, r5, r6, r7, pc}}
""")
# A on a card: its places, or the levels of a Bonus Map at once
choose_card = add(f"""
    push {{r5, lr}}
    ldr r5, ={SCREEN}
    movs r0, #0
    str r0, [r5, #12]
    ldr r1, ={CHOSEN_LEVEL}
    str r0, [r1]
    movs r0, #{PLACE_STATE}
    ldr r1, [r5, #8]
    cmp r1, #4
    bhs path
    movs r0, #{LEVEL_STATE}
path:
    str r0, [r5, #16]
    bl {draw_list}
    ldr r0, [r5, #16]
    cmp r0, #{PLACE_STATE}
    beq end
    bl {show_map}
end:
    pop {{r5, pc}}
""")
# B on the difficulty: the levels again
levels_again = add(f"""
    push {{lr}}
    movs r0, #{LEVEL_STATE}
    ldr r1, ={SCREEN}
    str r0, [r1, #16]
    bl {draw_list}
    pop {{pc}}
""")
swap_area()
