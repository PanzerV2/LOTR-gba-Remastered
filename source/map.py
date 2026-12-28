# Map: a new line on the pause screen opens a picture of the whole level with
# markers. The pictures come from maps.bin, shrunk from the game's own levels.
# Places, exits and the current objective are read from the running level each
# time the map opens. It is a screen of its own and uses the empty slot 21 of
# the game's screen table. It keeps nothing in RAM: while it is open, unused
# picture memory at 600E000 holds the list of markers.
swap_area()
MAPSCREEN = 21
MAPROM = 0x1100000
MAPS = 0x8000000 + MAPROM
MAP_LIST = 0x600E000  # +0 count, +4 kinds shown, +8 record, +16 sprites
MAP_VIEW = 0x600E700  # +0 zoomed in, +4 x, +8 y of the view, +12 x, +16 y last drawn, +20 how far the star stepped aside
VIEWW, VIEWH = 120, 73  # what fits on the screen at double size
ICONTILE, ICONPAL = 960, 8
UP, DIAG, RIGHT = 0, 1, 2
# --- icons, 16x16 with the centre at 8,8
INK = {
    ".": 0,
    "#": 1,
    "G": 2,
    "g": 3,
    "W": 4,
    "n": 5,
    "N": 6,
    "r": 7,
    "R": 8,
    "s": 9,
    "S": 10,
    "b": 11,
    "B": 12,
    "o": 13,
    "k": 14,
}
inkpal = [
    (0, 0, 0),
    (24, 8, 8),
    (255, 208, 48),
    (208, 136, 0),
    (248, 248, 248),
    (64, 216, 72),
    (24, 128, 40),
    (248, 72, 56),
    (152, 16, 16),
    (200, 200, 208),
    (128, 128, 144),
    (88, 176, 248),
    (144, 88, 40),
    (255, 144, 32),
    (56, 48, 56),
    (0, 0, 0),
]


# Text to rows of equal length.
def grid(s):
    g = s.split()
    w = max(map(len, g))
    return [r.ljust(w, ".") for r in g]


# Turn a drawing a quarter to the left.
def turn(g):
    return [
        "".join(g[y][len(g[0]) - 1 - x] for y in range(len(g))) for x in range(len(g[0]))
    ]  # quarter turn, right to up


player_up = grid("""....#....
...#G#...
...#G#...
..#GGG#..
..#GGg#..
.#GGGgg#.
.#GG#gg#.
#GG#.#gg#
###...###""")
player_right = ["".join(player_up[8 - x][y] for x in range(9)) for y in range(9)]
player_diag = grid("""......####
...###GGG#
.##GGGGGG#
#GGGGGGg#.
.##GGGGg#.
...#GGGg#.
....#Ggg#.
....#Gg#..
.....#g#..
.....##...""")
arrow_right = grid("""....##...
....#n#..
#####nn#.
#nnnnnnn#
#nnnnnnN#
#NNNNNN#.
#####N#..
....#N#..
....##...""")
arrow_diag = grid(""".########
.#nnnnnn#
.##nnnnn#
...#nnnn#
..#nnnnN#
.#nnnN#N#
#nnnN#.##
#nnN#....
.###.....""")
red = lambda g: [r.replace("n", "r").replace("N", "R") for r in g]
star = grid(""".....#.....
....#G#....
....#G#....
####GGG####
#GGGWGGGgg#
.#GGGGGgg#.
..#GGGgg#..
..#GGGgg#..
.#GG#.#gg#.
.##.....##.""")
shrineart = grid("""....#....
...#s#...
..#sWs#..
..#sss#..
...#s#...
..##S##..
.#bsSsb#.
#bbbbbbb#
#SSSSSSS#
#########""")
forgeart = grid("""..#o#....
.#oGo#...
..#o#....
#########
#ssssssS#
.#sssSS#.
..##S##..
..#sSS#..
.#sssSS#.
.#######.""")
runeart = [r.replace("o", "b").replace("G", "W") for r in forgeart]
hollowart = grid(""".#..#.#..#.
#g##g#g##g#
.#gGgGgGg#.
#g#gGGGg#g#
.#gGkkkGg#.
..#GkkkG#..
.#ggkkkgg#.
#orgGGGgro#
#roooooroo#
.#########.""")
icons = [
    player_up,
    player_diag,
    player_right,
    turn(arrow_right),
    arrow_diag,
    arrow_right,
    red(turn(arrow_right)),
    red(arrow_diag),
    red(arrow_right),
    star,
    shrineart,
    forgeart,
    runeart,
    hollowart,
]
PLAYER, ENTER, LEAVE, STAR, SHRINE, FORGE, RUNE, HOLLOW = 0, 3, 6, 9, 10, 11, 12, 13


# Centre a drawing on 16 x 16 and pack it as four sprite tiles.
def icon16(g):
    c = [[0] * 16 for _ in range(16)]
    y0, x0 = 8 - (len(g) // 2), 8 - (len(g[0]) // 2)
    for y, r in enumerate(g):
        for x, v in enumerate(r):
            c[y0 + y][x0 + x] = INK[v]
    return bytes(
        c[ty + y][tx + x] | c[ty + y][tx + x + 1] << 4
        for ty in (0, 8)
        for tx in (0, 8)
        for y in range(8)
        for x in range(0, 8, 2)
    )


iconart = data(b"".join(map(icon16, icons)))
iconcolours = data(
    struct.pack("<16H", *[(r >> 3) | (g >> 3) << 5 | (c >> 3) << 10 for r, g, c in inkpal])
)
assert ICONTILE + 4 * len(icons) <= 1016
# the text colours of the game's menus, on a dark page
textcolours = data(
    struct.pack(
        "<16H",
        24 >> 3 | (16 >> 3) << 5 | (24 >> 3) << 10,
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
        24 >> 3 | (16 >> 3) << 5 | (24 >> 3) << 10,
        31 | 21 << 5,
        0,
    )
)
# a direction (0 up, then clockwise) as picture and mirror bits
MIRROR_H, MIRROR_V = 0x1000, 0x2000
turns = data(
    struct.pack(
        "<8H",
        UP,
        DIAG,
        RIGHT,
        DIAG | MIRROR_V,
        UP | MIRROR_V,
        DIAG | MIRROR_H | MIRROR_V,
        RIGHT | MIRROR_H,
        DIAG | MIRROR_H,
    )
)
# kinds in the order of the legend: 0 you, 1 entrance, 2 exit, 3 objective, 4 shrine, 5 forge, 6 rune forge, 7 hollow
legend_labels = strings(
    ["You", "Entrance", "Exit", "Quest", "Shrine", "Forge", "Rune Forge", "Hollow"], 12
)
legendart = data(
    bytes([PLAYER + UP, ENTER + RIGHT, LEAVE + RIGHT, STAR, SHRINE, FORGE, RUNE, HOLLOW])
)
placekind = data(bytes([5, 7, 4, 6]))  # the game's code: 0 forge, 1 hollow, 2 shrine, 3 rune forge
maptitle, mapback = string("Map"), string("B: back")
mapin, mapout, mapmove = string("R: zoom in"), string("L: zoom out"), string("D-pad: move")
# r0 = record of this level, 0 when it has no picture
maprecord = add(f"""
    ldr r0, ={LEVEL}
    ldr r0, [r0]
    cmp r0, #132
    bhs none
    lsls r0, r0, #2
    ldr r1, ={MAPS}
    ldr r0, [r1, r0]
    cmp r0, #0
    beq none
    adds r0, r0, r1
    bx lr
none:
    movs r0, #0
    bx lr
""")
# Append a sprite: r0 x, r1 y on the screen, r2 picture and mirror bits
putsprite = add(f"""
    push {{r4, lr}}
    ldr r3, ={MAP_LIST}
    ldr r4, [r3]
    cmp r4, #48
    bhs full
    adds r4, #1
    str r4, [r3]
    adds r4, #1
    lsls r4, r4, #3
    adds r3, r3, r4
    subs r1, #8
    lsls r1, r1, #24
    lsrs r1, r1, #24
    strh r1, [r3]
    subs r0, #8
    lsls r0, r0, #23
    lsrs r0, r0, #23
    movs r1, #64
    lsls r1, r1, #8
    orrs r0, r1
    lsrs r1, r2, #12
    lsls r1, r1, #12
    orrs r0, r1
    strh r0, [r3, #2]
    lsls r2, r2, #26
    lsrs r2, r2, #24
    ldr r1, ={ICONTILE|ICONPAL<<12}
    adds r2, r2, r1
    strh r2, [r3, #4]
full:
    pop {{r4, pc}}
""")
# r0 x, r1 y in the level, r2 picture, r3 kind
mark = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r5, r2, #0
    ldr r4, ={MAP_LIST}
    movs r6, #1
    lsls r6, r3
    ldr r7, [r4, #4]
    orrs r7, r6
    str r7, [r4, #4]
    ldr r4, [r4, #8]
    ldrh r2, [r4, #12]
    muls r0, r2
    lsrs r0, r0, #16
    ldrb r2, [r4, #10]
    ldrb r3, [r4, #8]
    bl inside
    adds r6, r0, #0
    ldrh r2, [r4, #14]
    adds r0, r1, #0
    muls r0, r2
    lsrs r0, r0, #16
    ldrb r2, [r4, #11]
    ldrb r3, [r4, #9]
    bl inside
    adds r1, r0, #0
    adds r0, r6, #0
    adds r2, r5, #0
    bl {putsprite}
    pop {{r4, r5, r6, r7, pc}}
    // keep r0 at least 5 away from both ends of r2, then add r3
inside:
    cmp r0, #5
    bhs high
    movs r0, #5
high:
    subs r2, #6
    cmp r0, r2
    bls fits
    adds r0, r2, #0
fits:
    adds r0, r0, r3
    bx lr
""")
# r0 x, r1 y in the level -> direction of the edge it is next to, or 255
edge = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={MAP_LIST}
    ldr r4, [r4, #8]
    movs r5, #96
    movs r2, #255
    // left, right, top, bottom
    cmp r0, r5
    bhs right
    adds r5, r0, #0
    movs r2, #6
right:
    ldrh r3, [r4, #16]
    subs r3, r3, r0
    bpl right1
    movs r3, #0
right1:
    cmp r3, r5
    bhs top
    adds r5, r3, #0
    movs r2, #2
top:
    cmp r1, r5
    bhs bottom
    adds r5, r1, #0
    movs r2, #0
bottom:
    ldrh r3, [r4, #18]
    subs r3, r3, r1
    bpl bottom1
    movs r3, #0
bottom1:
    cmp r3, r5
    bhs known
    movs r2, #4
known:
    adds r0, r2, #0
    pop {{r4, r5, pc}}
""")
# r0 x, r1 y of a door inside the level -> the way out: against the way heroes
# face when they come in there
doorway = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r4, ={LEVEL_ENTRANCES}
    ldr r4, [r4]
    ldrh r5, [r4, #2]
    adds r4, #4
    movs r6, #220
    movs r7, #4
look:
    cmp r5, #0
    beq found
    ldrh r2, [r4]
    subs r2, r2, r0
    bpl x1
    negs r2, r2
x1:
    ldrh r3, [r4, #2]
    subs r3, r3, r1
    bpl y1
    negs r3, r3
y1:
    adds r2, r2, r3
    cmp r2, r6
    bhs next
    adds r6, r2, #0
    ldrb r7, [r4, #6]
next:
    adds r4, #8
    subs r5, #1
    b look
found:
    adds r0, r7, #4
    movs r1, #7
    ands r0, r1
    pop {{r4, r5, r6, r7, pc}}
""")
# Two levels have a treasure room with its own door that cannot be walked to
# from the rest: Shelob's Lair (117) and Cirith Ungol (13).
# r0 x, r1 y -> r0 = 1 inside that room
closedrooms = data(
    struct.pack("<16H", 117, 344, 512, 704, 400, 13, 1256, 440, 312, 168, 13, 1696, 48, 392, 88, 0)
)
# r0 = 1 when the place is in one of the boxes of this level
closed = add(f"""
    push {{r4, r5, r6, lr}}
    ldr r2, ={LEVEL}
    ldr r2, [r2]
    ldr r3, ={closedrooms}
box:
    ldrh r4, [r3]
    cmp r4, #0
    beq outside
    cmp r4, r2
    bne nextbox
    ldrh r5, [r3, #2]
    subs r5, r0, r5
    ldrh r6, [r3, #4]
    cmp r5, r6
    bhs nextbox
    ldrh r5, [r3, #6]
    subs r5, r1, r5
    ldrh r6, [r3, #8]
    cmp r5, r6
    bhs nextbox
    movs r0, #1
    pop {{r4, r5, r6, pc}}
nextbox:
    adds r3, #10
    b box
outside:
    movs r0, #0
    pop {{r4, r5, r6, pc}}
""")
# r0 = list of groups, r1 = group: does walking into some area bring it in?
trigger = add("""
    push {r4, r5, r6, r7, lr}
    sub sp, #4
    str r1, [sp]
    adds r4, r0, #0
    ldrh r5, [r4]
group:
    subs r5, #1
    bmi no
    lsls r1, r5, #1
    adds r1, r1, r4
    ldrh r6, [r1, #2]
    adds r6, r6, r4
    ldrh r7, [r6]
object:
    subs r7, #1
    bmi group
    lsls r1, r7, #1
    adds r1, r1, r6
    ldrh r1, [r1, #2]
    adds r1, r1, r6
    ldrh r2, [r1, #8]
    cmp r2, #5
    bne object
    ldrb r2, [r1, #21]
    ldr r3, [sp]
    cmp r2, r3
    bne object
    movs r0, #1
    b done
no:
    movs r0, #0
done:
    add sp, #4
    pop {r4, r5, r6, r7, pc}
""")
# -> r1 = the hero this console belongs to
myhero = add(f"""
    push {{r0, r2, lr}}
    ldr r0, ={LOCAL_PLAYER}
    ldrb r0, [r0]
    movs r2, #214
    lsls r2, r2, #1
    muls r0, r2
    ldr r1, ={HERO}
    ldr r1, [r1, r0]
    pop {{r0, r2, pc}}
""")
# Collect everything the map shows. r0 = record
markers = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #16
    ldr r1, ={MAP_LIST}
    str r0, [r1, #8]
    movs r0, #0
    str r0, [r1]
    str r0, [r1, #4]
    // the hero, facing as in the level
    bl {myhero}
    adds r4, r1, #0
    adds r4, #0xf8
    ldrh r2, [r4]
    movs r0, #7
    ands r2, r0
    lsls r2, r2, #1
    ldr r0, ={turns}
    ldrh r2, [r0, r2]
    subs r4, #0x4a
    ldrh r0, [r4]
    ldrh r1, [r4, #4]
    movs r3, #0
    bl {mark}
    // where heroes enter: entrance 0, first player. One level lists only the second
    ldr r7, =0xffff
entrances:
    ldr r4, ={LEVEL_ENTRANCES}
    ldr r4, [r4]
    ldrh r5, [r4, #2]
    adds r4, #4
entrance:
    cmp r5, #0
    bne checkentrance
    lsrs r7, r7, #8
    bne entrances
    b objects
checkentrance:
    ldrh r0, [r4, #4]
    tst r0, r7
    bne nextentrance
    ldrh r0, [r4]
    ldrh r1, [r4, #2]
    bl {edge}
    adds r0, #4
    cmp r0, #8
    bls inward
    cmp r0, #11
    blo inward
    ldrb r0, [r4, #6]
inward:
    movs r1, #7
    ands r0, r1
    lsls r0, r0, #1
    ldr r1, ={turns}
    ldrh r2, [r1, r0]
    adds r2, #{ENTER}
    ldrh r0, [r4]
    ldrh r1, [r4, #2]
    movs r3, #1
    bl {mark}
    b objects
nextentrance:
    adds r4, #8
    subs r5, #1
    b entrance
    // exits and places: [sp] groups, [sp,4] group, r5 group, r6 object
objects:
    ldr r0, ={LEVEL_OBJECTS}
    ldr r0, [r0]
    str r0, [sp]
    movs r1, #0
    str r1, [sp, #4]
group:
    ldr r0, [sp]
    ldr r1, [sp, #4]
    ldrh r2, [r0]
    cmp r1, r2
    bhs objective
    lsls r1, r1, #1
    adds r1, r1, r0
    ldrh r5, [r1, #2]
    adds r5, r5, r0
    ldrh r6, [r5]
object:
    subs r6, #1
    bpl one
    ldr r1, [sp, #4]
    adds r1, #1
    str r1, [sp, #4]
    b group
one:
    lsls r1, r6, #1
    adds r1, r1, r5
    ldrh r4, [r1, #2]
    adds r4, r4, r5
    ldrh r0, [r4, #8]
    cmp r0, #3
    beq exit
    cmp r0, #17
    bne object
    // a place. The late ones show when something brings them in, or once they are there
    ldrb r7, [r4, #16]
    cmp r7, #3
    bhi object
    ldr r0, [r4]
    cmp r0, #0
    bne visible
    ldr r1, [sp, #4]
    cmp r1, #2
    blo visible
    ldr r0, [sp]
    bl {trigger}
    cmp r0, #0
    beq object
visible:
    ldr r0, ={placekind}
    ldrb r3, [r0, r7]
    ldr r0, ={legendart}
    ldrb r2, [r0, r3]
    ldrh r0, [r4, #12]
    ldrh r1, [r4, #14]
    bl {mark}
    b object
exit:
    // only the doors on the hero's side of a closed room
    ldrh r0, [r4, #12]
    ldrh r1, [r4, #14]
    bl {closed}
    adds r7, r0, #0
    bl {myhero}
    adds r1, #0xae
    ldrh r0, [r1]
    ldrh r1, [r1, #4]
    bl {closed}
    cmp r0, r7
    bne object
    ldrh r0, [r4, #12]
    ldrh r1, [r4, #14]
    bl {edge}
    cmp r0, #255
    bne outward
    ldrh r0, [r4, #12]
    ldrh r1, [r4, #14]
    bl {doorway}
outward:
    lsls r0, r0, #1
    ldr r1, ={turns}
    ldrh r2, [r1, r0]
    adds r2, #{LEAVE}
    ldrh r0, [r4, #12]
    ldrh r1, [r4, #14]
    movs r3, #2
    bl {mark}
    b object
    // the spot the compass points to
objective:
    ldr r0, ={QUEST_TARGET}
    ldr r4, [r0]
    lsrs r0, r4, #18
    cmp r0, #128
    bne finished
    adds r4, #0xf0
    ldrh r0, [r4]
    cmp r0, #18
    bne finished
    subs r4, #0x42
    ldrh r0, [r4]
    ldrh r1, [r4, #4]
    movs r2, #{STAR}
    movs r3, #3
    bl {mark}
    // step aside when it lands on another marker
    ldr r4, ={MAP_LIST}
    ldr r5, [r4]
    subs r5, #1
    lsls r6, r5, #3
    adds r6, r6, r4
    adds r6, #16
compare:
    subs r5, #1
    beq finished
    lsls r1, r5, #3
    adds r1, r1, r4
    adds r1, #16
    ldrh r0, [r1, #2]
    ldrh r2, [r6, #2]
    lsls r0, r0, #23
    lsls r2, r2, #23
    lsrs r0, r0, #23
    lsrs r2, r2, #23
    subs r0, r0, r2
    adds r0, #9
    cmp r0, #18
    bhi compare
    ldrh r0, [r1]
    ldrh r2, [r6]
    subs r0, r0, r2
    adds r0, #9
    cmp r0, #18
    bhi compare
    ldrh r2, [r1, #2]
    lsls r2, r2, #23
    lsrs r2, r2, #23
    adds r2, #12
    ldr r0, [r4, #8]
    ldrb r1, [r0, #8]
    ldrb r0, [r0, #10]
    adds r0, r0, r1
    subs r0, #14
    cmp r2, r0
    bls beside
    subs r2, #24
beside:
    ldrh r0, [r6, #2]
    lsls r1, r0, #23
    lsrs r1, r1, #23
    subs r1, r2, r1
    ldr r3, ={MAP_VIEW}
    str r1, [r3, #20]
    lsrs r0, r0, #9
    lsls r0, r0, #9
    orrs r0, r2
    strh r0, [r6, #2]
finished:
    add sp, #16
    pop {{r4, r5, r6, r7, pc}}
""")
# Title, legend and the way back
maptext = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #12
    ldr r7, ={MAP_LIST}
    ldr r7, [r7, #8]
    movs r0, #2
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    movs r1, #120
    movs r2, #2
    ldrb r3, [r7, #20]
    cmp r3, #0
    bne title
    ldrb r1, [r7, #21]
    adds r1, #28
    movs r2, #5
title:
    ldr r3, ={maptitle}
    bl {game.draw_text}
    movs r0, #0
    str r0, [sp]
    movs r1, #0
    movs r2, #0
    bl {game.text_colour}
    movs r4, #0
    movs r5, #0
kind:
    ldr r0, ={MAP_LIST}
    ldr r0, [r0, #4]
    lsrs r0, r4
    lsls r0, r0, #31
    beq next
    adds r0, r5, #0
    bl spot
    adds r5, #1
    str r1, [sp, #4]
    str r2, [sp, #8]
    adds r0, r1, #6
    adds r1, r2, #4
    ldr r2, ={legendart}
    ldrb r2, [r2, r4]
    bl {putsprite}
    ldr r1, [sp, #4]
    adds r1, #15
    ldr r2, [sp, #8]
    lsls r0, r4, #4
    adds r0, #40
    movs r3, #12
    muls r3, r4
    ldr r6, ={legend_labels}
    adds r3, r3, r6
    bl {game.draw_text}
next:
    adds r4, #1
    cmp r4, #8
    blo kind
    movs r0, #0
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #7
    bl spot
    ldrb r0, [r7, #20]
    cmp r0, #0
    bne back
    movs r2, #148
back:
    adds r1, #1
    movs r0, #180
    str r1, [sp, #4]
    str r2, [sp, #8]
    ldr r3, ={mapback}
    bl {game.draw_text}
    // R: zoom in, above it or to its left
    ldr r1, [sp, #4]
    ldr r2, [sp, #8]
    ldrb r0, [r7, #20]
    cmp r0, #0
    bne left
    subs r2, #12
    b zoomline
left:
    subs r1, #58
zoomline:
    movs r0, #200
    ldr r3, ={mapin}
    bl {game.draw_text}
    add sp, #12
    pop {{r4, r5, r6, r7, pc}}
    // place r0 of the legend -> r1 x, r2 y. r7 = record
spot:
    ldrb r1, [r7, #21]
    ldrb r2, [r7, #20]
    cmp r2, #0
    bne below
    lsls r2, r0, #4
    adds r2, #26
    movs r3, #7
    bics r2, r3
    bx lr
below:
    movs r3, #3
    ands r3, r0
    movs r2, #58
    muls r3, r2
    adds r1, r1, r3
    lsrs r2, r0, #2
    movs r3, #12
    muls r2, r3
    adds r2, #136
    bx lr
""")
# r0 = background layers to show, the mode stays as it is
layers = add(f"""
    ldr r2, ={REG_DISPCNT}
    ldrh r1, [r2]
    lsls r1, r1, #20
    lsrs r3, r1, #20
    movs r1, #15
    lsls r1, r1, #8
    bics r3, r1
    ldrh r1, [r2]
    lsrs r1, r1, #12
    lsls r1, r1, #12
    orrs r3, r1
    orrs r3, r0
    strh r3, [r2]
    bx lr
""")
# The whole page: picture, markers and legend
mapdraw = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #4
    // empty the background memory
    movs r0, #0
    str r0, [sp]
    mov r0, sp
    ldr r1, ={VRAM}
    ldr r2, =0x5004000
    bl {game.copy_words}
    movs r0, #0
    ldr r1, =0x1e08
    bl {game.setup_layer}
    movs r0, #1
    ldr r1, =0x1f81
    bl {game.setup_layer}
    ldr r0, =0x1e08
    bl {game.setup_text}
    movs r0, #0
    bl {layers}
    // colours
    ldr r0, ={textcolours}
    ldr r1, ={BG_COLOURS}
    ldr r2, ={REG_BG0CNT}
    bl {game.copy_words}
    ldr r0, ={iconcolours}
    ldr r1, ={SPRITE_COLOURS+32*ICONPAL}
    ldr r2, ={REG_BG0CNT}
    bl {game.copy_words}
    bl {maprecord}
    adds r4, r0, #0
    beq empty
    ldr r5, [r4]
    ldr r0, ={MAPS}
    adds r5, r5, r0
    adds r0, r5, #0
    ldr r1, =0x5000020
    ldr r2, =0x4000078
    bl {game.copy_words}
    // the picture, from tile 1
    movs r0, #240
    lsls r0, r0, #1
    adds r0, r0, r5
    ldr r1, =0x6000040
    ldrb r2, [r4, #4]
    ldrb r3, [r4, #5]
    muls r2, r3
    lsls r2, r2, #4
    movs r3, #64
    lsls r3, r3, #20
    orrs r2, r3
    bl {game.copy_words}
    ldr r0, ={iconart}
    ldr r1, ={VRAM_SPRITES+32*ICONTILE}
    ldr r2, ={REG_DISPCNT|32*len(icons)}
    bl {game.copy_words}
    ldrb r0, [r4, #7]
    lsls r0, r0, #6
    ldrb r1, [r4, #6]
    lsls r1, r1, #1
    adds r0, r0, r1
    ldr r1, =0x600f800
    adds r0, r0, r1
    movs r1, #1
    ldrb r2, [r4, #5]
rows:
    ldrb r3, [r4, #4]
    adds r5, r0, #0
cells:
    strh r1, [r5]
    adds r5, #2
    adds r1, #1
    subs r3, #1
    bne cells
    adds r0, #64
    subs r2, #1
    bne rows
    adds r0, r4, #0
    bl {markers}
    bl {maptext}
empty:
    movs r0, #3
    lsls r0, r0, #8
    bl {layers}
    add sp, #4
    pop {{r4, r5, r6, r7, pc}}
""")
mapopen = add(f"""
    push {{lr}}
    movs r0, #0
    bl {game.set_link_flag}
    movs r0, #0
    bl {game.set_display}
    movs r0, #0x80
    lsls r0, r0, #5
    bl {game.add_to_display}
    bl {mapdraw}
    bl {game.finish_sprites}
    movs r0, #0x3f
    bl {game.fade_in}
    pop {{pc}}
""")
# --- zoom: the same picture at double size. The screen shows 120x73 dots of it.
# The tiles around them sit in a 16x16 block that wraps round; when the view
# moves, only their contents change.
# r0 wanted start, r1 first and r2 last+1 of the picture, r3 size of the view
viewrange = add("""
    push {r4, lr}
    subs r1, #3
    adds r2, #3
    subs r4, r2, r1
    subs r4, r3, r4
    bpl centre
    subs r2, r2, r3
    cmp r0, r1
    bge notlow
    adds r0, r1, #0
notlow:
    cmp r0, r2
    ble inrange
    adds r0, r2, #0
inrange:
    pop {r4, pc}
centre:
    lsrs r4, r4, #1
    subs r0, r1, r4
    pop {r4, pc}
""")
# r0 x, r1 y: where the view should start
setview = add(f"""
    push {{r4, r5, r6, lr}}
    ldr r4, ={MAP_LIST}
    ldr r4, [r4, #8]
    ldr r5, ={MAP_VIEW}
    adds r6, r1, #0
    ldrb r1, [r4, #8]
    ldrb r2, [r4, #10]
    adds r2, r2, r1
    movs r3, #{VIEWW}
    bl {viewrange}
    str r0, [r5, #4]
    adds r0, r6, #0
    ldrb r1, [r4, #9]
    ldrb r2, [r4, #11]
    adds r2, r2, r1
    movs r3, #{VIEWH}
    bl {viewrange}
    str r0, [r5, #8]
    pop {{r4, r5, r6, pc}}
""")
# Draw the part of the picture the view is on, if it moved
drawview = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #36
    ldr r7, ={MAP_VIEW}
    ldr r0, [r7, #4]
    ldr r1, [r7, #8]
    ldr r2, [r7, #12]
    ldr r3, [r7, #16]
    cmp r0, r2
    bne moved
    cmp r1, r3
    bne moved
    b same
moved:
    str r0, [r7, #12]
    str r1, [r7, #16]
    ldr r2, ={REG_BG2X}
    lsls r3, r0, #8
    str r3, [r2]
    lsls r3, r1, #8
    str r3, [r2, #4]
    asrs r0, r0, #3
    asrs r1, r1, #3
    str r0, [sp, #16]
    adds r0, #16
    str r0, [sp, #12]
    str r1, [sp, #20]
    movs r0, #10
    str r0, [sp, #24]
    ldr r4, ={MAP_LIST}
    ldr r4, [r4, #8]
    ldr r0, [r4]
    ldr r1, ={MAPS+480}
    adds r0, r0, r1
    str r0, [sp, #28]
    ldrb r0, [r4, #6]
    str r0, [sp, #8]
    str r4, [sp, #32]
row:
    ldr r4, [sp, #32]
    ldr r0, [sp, #20]
    movs r7, #15
    ands r7, r0
    lsls r7, r7, #10
    movs r1, #6
    lsls r1, r1, #24
    adds r7, r7, r1
    ldrb r1, [r4, #7]
    subs r0, r0, r1
    movs r2, #0
    ldrb r1, [r4, #5]
    cmp r0, r1
    bhs norow
    ldrb r2, [r4, #4]
norow:
    str r2, [sp, #4]
    muls r0, r2
    lsls r0, r0, #6
    ldr r1, [sp, #28]
    adds r0, r0, r1
    str r0, [sp]
    ldr r4, [sp, #16]
tile:
    movs r1, #15
    ands r1, r4
    lsls r1, r1, #6
    adds r1, r1, r7
    ldr r0, [sp, #8]
    subs r0, r4, r0
    ldr r2, [sp, #4]
    cmp r0, r2
    bhs blank
    lsls r0, r0, #6
    ldr r2, [sp]
    adds r0, r0, r2
    ldmia r0!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    ldmia r0!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    ldmia r0!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    ldmia r0!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    b nexttile
blank:
    movs r2, #0
    movs r3, #0
    movs r5, #0
    movs r6, #0
    stmia r1!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
    stmia r1!, {{r2, r3, r5, r6}}
nexttile:
    adds r4, #1
    ldr r0, [sp, #12]
    cmp r4, r0
    bne tile
    ldr r0, [sp, #20]
    adds r0, #1
    str r0, [sp, #20]
    ldr r0, [sp, #24]
    subs r0, #1
    str r0, [sp, #24]
    beq same
    b row
same:
    add sp, #36
    pop {{r4, r5, r6, r7, pc}}
""")
BAR = 700
# Hide all sprites until the next frame of the map.
nosprites = add(f"""
    ldr r0, ={REG_DISPCNT}
    ldrh r1, [r0]
    movs r2, #16
    lsls r2, r2, #8
    bics r1, r2
    strh r1, [r0]
    bx lr
""")
# R: change to the zoomed page.
zoomin = add(f"""
    push {{r4, r5, lr}}
    sub sp, #4
    movs r0, #0
    bl {layers}
    bl {nosprites}
    // away with the legend and the old picture's layout
    movs r0, #0
    str r0, [sp]
    mov r0, sp
    ldr r1, ={VRAM_TEXT}
    ldr r2, =0x5001800
    bl {game.copy_words}
    mov r0, sp
    ldr r1, =0x600f000
    ldr r2, =0x5000400
    bl {game.copy_words}
    // layout of the 16x16 block
    ldr r0, =0x600e800
    movs r1, #1
    lsls r1, r1, #8
    ldr r2, =0x202
    movs r3, #128
block:
    strh r1, [r0]
    adds r0, #2
    adds r1, r1, r2
    subs r3, #1
    bne block
    // a dark bar with a gold line on top
    ldr r0, ={VRAM_TEXT+32*BAR+8}
    ldr r1, =0xeeeeeeee
    str r1, [r0]
    ldr r1, =0xdddddddd
    movs r3, #13
bar:
    adds r0, #4
    str r1, [r0]
    subs r3, #1
    bne bar
    ldr r0, ={0x600f800+64*18}
    ldr r1, ={BAR}
    movs r3, #32
barcells:
    strh r1, [r0]
    adds r2, r0, #0
    adds r2, #64
    adds r1, #1
    strh r1, [r2]
    subs r1, #1
    adds r0, #2
    subs r3, #1
    bne barcells
    // layer 1 the bar, layer 2 the picture at double size
    ldr r0, ={REG_DISPCNT}
    ldr r1, =0x1f08
    strh r1, [r0, #10]
    ldr r1, =0x3d02
    strh r1, [r0, #12]
    movs r1, #128
    movs r2, #0
    strh r1, [r0, #32]
    strh r2, [r0, #34]
    strh r2, [r0, #36]
    strh r1, [r0, #38]
    movs r0, #0
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #0
    str r0, [sp]
    movs r0, #1
    movs r1, #6
    movs r2, #149
    ldr r3, ={mapout}
    bl {game.draw_text}
    movs r0, #30
    movs r1, #92
    movs r2, #149
    ldr r3, ={mapmove}
    bl {game.draw_text}
    movs r0, #60
    movs r1, #196
    movs r2, #149
    ldr r3, ={mapback}
    bl {game.draw_text}
    // start on the hero, the first sprite of the list
    ldr r4, ={MAP_LIST}
    ldrh r0, [r4, #18]
    lsls r0, r0, #23
    lsrs r0, r0, #23
    subs r0, #{VIEWW//2-8}
    ldrh r1, [r4, #16]
    lsls r1, r1, #24
    lsrs r1, r1, #24
    subs r1, #{VIEWH//2-8}
    bl {setview}
    ldr r5, ={MAP_VIEW}
    movs r0, #1
    str r0, [r5]
    lsls r0, r0, #30
    str r0, [r5, #12]
    bl {drawview}
    ldr r0, ={REG_DISPCNT}
    ldrh r1, [r0]
    movs r2, #7
    bics r1, r2
    adds r1, #1
    strh r1, [r0]
    movs r0, #7
    lsls r0, r0, #8
    bl {layers}
    add sp, #4
    pop {{r4, r5, pc}}
""")
# L: draw the normal page again.
zoomout = add(f"""
    push {{lr}}
    movs r0, #0
    bl {layers}
    bl {nosprites}
    ldr r0, ={REG_DISPCNT}
    ldrh r1, [r0]
    movs r2, #7
    bics r1, r2
    strh r1, [r0]
    bl {mapdraw}
    pop {{pc}}
""")
# B or SELECT goes back to the pause screen, R zooms in, L zooms out and the
# D-pad moves the zoomed view
mapkeys = add(f"""
    push {{r4, r5, r6, lr}}
    ldr r4, ={MAP_VIEW}
    ldr r1, ={LOCAL_PLAYER}
    ldrb r1, [r1]
    lsls r1, r1, #1
    ldr r0, ={KEYS_NEW}
    ldrh r5, [r0, r1]
    ldr r6, [r4]
    // the sprites were off while the page changed
    ldr r0, ={REG_DISPCNT}
    ldrh r1, [r0]
    movs r2, #16
    lsls r2, r2, #8
    orrs r1, r2
    strh r1, [r0]
    movs r1, #6
    tst r5, r1
    beq shoulder
    movs r0, #16
    bl {game.open_screen}
    b sound
shoulder:
    bl {maprecord}
    cmp r0, #0
    beq stay
    cmp r6, #0
    bne zoomed
    lsrs r0, r5, #9
    bcc stay
    bl {zoomin}
    b sound
zoomed:
    lsrs r0, r5, #10
    bcc pad
    bl {zoomout}
sound:
    movs r0, #4
    bl {game.play_sound}
    b stay
pad:
    ldr r2, ={KEYS_HELD}
    ldr r3, ={LOCAL_PLAYER}
    ldrb r3, [r3]
    lsls r3, r3, #1
    ldrh r2, [r2, r3]
    ldr r0, [r4, #4]
    ldr r1, [r4, #8]
    lsrs r3, r2, #5
    bcc notright
    adds r0, #2
notright:
    lsrs r3, r2, #6
    bcc notleft
    subs r0, #2
notleft:
    lsrs r3, r2, #7
    bcc notup
    subs r1, #2
notup:
    lsrs r3, r2, #8
    bcc notdown
    adds r1, #2
notdown:
    bl {setview}
    bl {game.finish_sprites}
    // a moved picture appears together with its markers, on the next screen
    ldr r0, [r4, #4]
    ldr r1, [r4, #12]
    cmp r0, r1
    bne moved
    ldr r0, [r4, #8]
    ldr r1, [r4, #16]
    cmp r0, r1
    beq still
moved:
    ldr r1, ={REG_VCOUNT}
passing:
    ldrh r0, [r1]
    cmp r0, #160
    bhs passing
showing:
    ldrh r0, [r1]
    cmp r0, #160
    blo showing
    bl {drawview}
still:
    pop {{r4, r5, r6, pc}}
stay:
    bl {game.finish_sprites}
    pop {{r4, r5, r6, pc}}
""")
# Leave the screen the way the game leaves its own.
mapclose = add(f"""
    push {{lr}}
    sub sp, #4
    movs r0, #0x3f
    bl {game.fade_out}
    // leave no icons behind
    movs r0, #0
    str r0, [sp]
    mov r0, sp
    ldr r1, ={VRAM_SPRITES+32*ICONTILE}
    ldr r2, ={BG_COLOURS|32*len(icons)}
    bl {game.copy_words}
    ldr r0, ={OBJECT_LIST}
    bl {game.free_objects}
    bl {game.free_layers}
    bl {game.stop_effects}
    bl {game.leave_menu}
    add sp, #4
    pop {{pc}}
""")
assert rom[0x6C828 + 12 * MAPSCREEN : 0x6C828 + 12 * MAPSCREEN + 12] == bytes(12)
rom[0x6C828 + 12 * MAPSCREEN : 0x6C828 + 12 * MAPSCREEN + 12] = struct.pack(
    "<3I", *(0x8000001 + x for x in (mapopen, mapkeys, mapclose))
)
# The markers at double distance, below the bar and without the legend.
# r4 list, r6 the game's sprites, r7 = 1 while the hero is blinked away
zoomsprites = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #8
    ldr r5, [r4]
    ldr r0, [r4, #4]
legend:
    cmp r0, #0
    beq counted
    lsrs r0, r0, #1
    bcc legend
    subs r5, #1
    b legend
counted:
    adds r4, #16
    adds r3, r7, #0
sprite:
    cmp r3, r5
    bge out
    ldr r7, ={MAP_VIEW}
    lsls r0, r3, #3
    adds r1, r0, r4
    adds r2, r0, r6
    str r2, [sp]
    ldrh r0, [r1, #2]
    lsls r0, r0, #23
    lsrs r0, r0, #23
    adds r0, #8
    ldr r2, [r7, #4]
    subs r0, r0, r2
    lsls r0, r0, #1
    subs r0, #8
    adds r2, r3, #1
    cmp r2, r5
    bne placed
    ldr r2, [r7, #20]
    subs r0, r0, r2
placed:
    adds r2, r0, #0
    adds r2, #15
    cmp r2, #255
    bhs next
    lsls r0, r0, #23
    lsrs r0, r0, #23
    str r0, [sp, #4]
    ldrh r0, [r1]
    lsls r0, r0, #24
    lsrs r0, r0, #24
    adds r0, #8
    ldr r2, [r7, #8]
    subs r0, r0, r2
    lsls r0, r0, #1
    subs r0, #8
    adds r2, r0, #0
    adds r2, #15
    cmp r2, #161
    bhs next
    lsls r0, r0, #24
    lsrs r0, r0, #24
    ldr r2, [sp]
    strh r0, [r2]
    ldrh r7, [r1, #2]
    lsrs r7, r7, #9
    lsls r7, r7, #9
    ldr r0, [sp, #4]
    orrs r7, r0
    strh r7, [r2, #2]
    ldrh r0, [r1, #4]
    movs r7, #4
    lsls r7, r7, #8
    orrs r0, r7
    strh r0, [r2, #4]
    adds r7, r2, r7
    ldrh r0, [r2]
    strh r0, [r7]
    ldrh r0, [r2, #2]
    strh r0, [r7, #2]
    ldrh r0, [r2, #4]
    strh r0, [r7, #4]
next:
    adds r3, #1
    b sprite
out:
    add sp, #8
    pop {{r4, r5, r6, r7, pc}}
""")
# Every frame: hand the sprites over, the hero blinking
mapsprites = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r4, ={MAP_LIST}
    ldr r5, [r4]
    ldr r0, ={FRAME_COUNT}
    ldr r0, [r0]
    movs r1, #63
    ands r0, r1
    movs r7, #0
    cmp r0, #44
    blo shown
    movs r7, #1
shown:
    ldr r6, ={SPRITE_LIST}
    ldr r6, [r6]
    ldr r0, ={MAP_VIEW}
    ldr r0, [r0]
    cmp r0, #0
    beq whole
    bl {zoomsprites}
    pop {{r4, r5, r6, r7, pc}}
whole:
    adds r4, #16
    movs r3, #0
sprite:
    cmp r3, r5
    bhs out
    cmp r7, #0
    beq draw
    movs r7, #0
    b next
draw:
    lsls r0, r3, #3
    adds r1, r0, r4
    adds r2, r0, r6
    ldrh r0, [r1]
    strh r0, [r2]
    ldrh r0, [r1, #2]
    strh r0, [r2, #2]
    ldrh r0, [r1, #4]
    strh r0, [r2, #4]
    movs r0, #128
    lsls r0, r0, #3
    adds r2, r2, r0
    ldrh r0, [r1]
    strh r0, [r2]
    ldrh r0, [r1, #2]
    strh r0, [r2, #2]
    ldrh r0, [r1, #4]
    strh r0, [r2, #4]
next:
    adds r3, #1
    b sprite
out:
    pop {{r4, r5, r6, r7, pc}}
""")
# --- the pause screen: Save Game, Map, Options, Artifacts, Quit Game.
# In link play Artifacts is grey and cannot be chosen, as in the original.
pausey = data(bytes([32, 44, 56, 68, 80]))
pausetile = data(struct.pack("<5H", 0xE7, 0x1F0, 0xFB, 0x10F, 0x123))
# -> not zero during link play
linkplay = add(f"""
    push {{r4, lr}}
    ldr r4, ={GAME_FLAGS}
    ldr r4, [r4]
    movs r0, #32
    ands r4, r0
    bl {game.link_state}
    lsrs r0, r0, #15
    movs r1, #1
    ands r0, r1
    orrs r0, r4
    pop {{r4, pc}}
""")
# r0 line, r1 selected line
pauseline = add(f"""
    push {{r4, r5, r6, lr}}
    sub sp, #4
    adds r4, r0, #0
    adds r5, r1, #0
    ldr r0, ={SCREEN_STATE}
    ldr r0, [r0]
    cmp r0, #1
    bne ours
    adds r0, r4, #0
    adds r1, r5, #0
    bl {game.draw_pause_line}
    b out
ours:
    cmp r4, #3
    bne notartifacts
    bl {linkplay}
    movs r1, #12
    cmp r0, #0
    bne lit
notartifacts:
    movs r1, #3
    cmp r4, #1
    bne lit
    bl {maprecord}
    movs r1, #3
    cmp r0, #0
    bne lit
    movs r1, #12
lit:
    cmp r4, r5
    bne colour
    movs r1, #0
colour:
    movs r0, #1
    movs r2, #0
    bl {game.text_colour}
    ldr r3, ={string('Map')}
    cmp r4, #1
    beq named
    adds r0, r4, #0
    cmp r4, #0
    beq first
    subs r0, #1
first:
    adds r0, #0x5a
    bl {game.text}
    adds r3, r0, #0
named:
    movs r0, #1
    str r0, [sp]
    ldr r0, ={pausey}
    ldrb r2, [r0, r4]
    ldr r0, ={pausetile}
    lsls r1, r4, #1
    ldrh r0, [r0, r1]
    movs r1, #120
    bl {game.draw_text}
out:
    add sp, #4
    pop {{r4, r5, r6, pc}}
""")
# Every place where the game draws a line of this menu.
for a in [
    0x3977A,
    0x397A4,
    0x399DC,
    0x399F8,
    0x39AB8,
    0x39AC0,
    0x39B06,
    0x39B0E,
    0x39B9E,
    0x39BA6,
    0x39BF6,
]:
    call(a, pauseline)
# Five lines instead of four, both when drawing and for the cursor.
for a in [0x39780, 0x397AA, 0x399E2, 0x399FE, 0x39BFC]:
    patch_one(a, "cmp r4, #4")
for a in [0x39B4A, 0x39B74, 0x39B8E]:
    patch_one(a, "movs r2, #4")
# Link play skips Artifacts
patch_one(0x39B82, "cmp r0, #3")
# A: line 1 opens the map, the lines below are one further down than before
hook(
    0x39A30,
    f"""
    push {{lr}}
    ldr r0, [r5, #8]
    cmp r0, #1
    blo old
    beq map
    subs r0, #1
    b old
map:
    bl {maprecord}
    cmp r0, #0
    beq refuse
    movs r0, #{MAPSCREEN}
    bl {game.open_screen}
    b opened
refuse:
    movs r0, #5
    bl {game.play_sound}
opened:
    movs r0, #9
old:
    cmp r0, #1
    pop {{pc}}
""",
)
# Back from the map, its line is still selected
hook(
    0x39666,
    f"""
    str r4, [r0, #16]
    ldr r1, ={PREVIOUS_SCREEN}
    ldr r1, [r1]
    subs r1, #{MAPSCREEN}
    negs r2, r1
    adcs r1, r2
    str r1, [r0, #8]
    bx lr
""",
)
swap_area()
# The pictures go behind everything else, with the last 8 KB left empty again
rom += bytes(MAPROM - len(rom)) + open("maps.bin", "rb").read()
rom += bytes(-(len(rom) + 0x2000) & 0xFFFF) + bytes(0x2000)
