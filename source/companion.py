"""Bonus Maps: who comes with the hero. The usual companions, nobody, or one of your choice.

The choice comes after the difficulty and holds until the main menu. The campaign and link
play always have the usual companions.

A level lets a companion follow the hero with a command of its story, number 30. That is
where he leaves, and the chosen one takes his place. Others who are only part of the story,
and never follow the hero, stay. In a level where nobody follows him at the start, the
chosen one is made next to the hero, by the same routine and with the same command.

Without companions the story goes on: link play leaves them out as well.
"""

# who can come: his number as a hero, and his number as a companion
WHO = [(0, 0), (6, 6), (2, 2), (1, 1), (5, 5), (3, 3), (4, 4), (7, 9)]
FIRST_NAME = 19  # the game's text with the name of hero 0
LAST_COMPANION = 11  # above that: soldiers and others
KIND = 20  # of an object: somebody who is not an enemy
OURS = 0xFE  # a group that no level has: the one we made

swap_area()
# --- In the level. r0 = address of x and y, both * 65536: make the chosen one there.
follow_hero = data(bytes([30, 0, 0, 0, OURS, 0, 0, 0xFF, 0, 0x32, 0x1E, 0xFF]))
make_companion = add(f"""
    push {{r4, r5, lr}}
    // what a level says of somebody: kind, x, y, who, which way he looks, and two that
    // are not used here
    ldr r4, ={COMPANION_DATA}
    movs r1, #{KIND}
    str r1, [r4]
    ldrh r1, [r0, #2]
    strh r1, [r4, #4]
    ldrh r1, [r0, #6]
    strh r1, [r4, #6]
    movs r1, #0
    str r1, [r4, #8]
    ldr r1, ={COMPANION_CHOICE}
    ldrb r1, [r1]
    subs r1, #2
    strb r1, [r4, #8]
    movs r0, #{OURS}
    movs r1, #0
    bl {game.make_somebody}
    ldr r4, ={OUR_COMPANION}
    str r0, [r4]
    cmp r0, #0
    beq none
    // he belongs to the level, so he does not leave after a while
    adds r0, #0xe8
    ldr r1, [r0]
    movs r2, #1
    lsls r2, r2, #31
    orrs r1, r2
    str r1, [r0]
    ldr r0, ={follow_hero}
    bl {game.follow}
none:
    pop {{r4, r5, pc}}
""")
# The routine asks for what the level says.
hook(
    0x356EA,
    f"""
    cmp r0, #{OURS}
    beq ours
    push {{lr}}
    bl {game.level_data}
    pop {{pc}}
ours:
    ldr r0, ={COMPANION_DATA}
    bx lr
""",
)
# Command 30: r0, r1 = group and number of the one who has to follow, r5 = the command.
# Returns his object, or 0 to leave it.
hook(
    0x1753E,
    f"""
    push {{r4, r6, r7, lr}}
    cmp r0, #{OURS}
    bne usual
    ldr r0, ={OUR_COMPANION}
    ldr r0, [r0]
    b end
usual:
    adds r6, r0, #0
    adds r7, r1, #0
    bl {game.find_object}
    adds r4, r0, #0
    beq end
    ldr r1, ={COMPANION_CHOICE}
    ldrb r1, [r1]
    cmp r1, #0
    beq end
    // only for good, not to come and say something
    ldrb r1, [r5, #8]
    cmp r1, #0
    bne end
    adds r1, r4, #0
    adds r1, #0xf0
    ldrh r1, [r1]
    cmp r1, #{KIND}
    bne end
    adds r1, r4, #0
    adds r1, #0x60
    ldrb r1, [r1]
    cmp r1, #{LAST_COMPANION}
    bhi end
    // Take him out, as the game does in link play.
    adds r0, r4, #0
    adds r0, #0xe8
    ldr r1, [r0]
    movs r2, #0x82
    orrs r1, r2
    movs r2, #1
    bics r1, r2
    str r1, [r0]
    ldr r1, ={COMPANIONS}
    movs r2, #0
    ldr r0, [r1]
    cmp r0, r4
    bne second
    str r2, [r1]
second:
    ldr r0, [r1, #4]
    cmp r0, r4
    bne gone
    str r2, [r1, #4]
gone:
    adds r0, r6, #0
    adds r1, r7, #0
    bl {game.level_data}
    subs r0, #8
    movs r1, #0
    str r1, [r0]
    // The chosen one comes in his place, once.
    ldr r0, ={COMPANION_CHOICE}
    ldrb r0, [r0]
    cmp r0, #2
    blo nobody
    ldr r0, ={OUR_COMPANION}
    ldr r0, [r0]
    cmp r0, #0
    bne nobody
    adds r0, r4, #0
    adds r0, #0xac
    bl {make_companion}
nobody:
    movs r0, #0
end:
    pop {{r4, r6, r7, pc}}
""",
)
# Command 31 lets somebody walk somewhere, and starts the next part of the story when he
# gets there. Mostly he only leaves then. When a companion is not there to do it, the next
# part starts at once. r0, r1 = who, r5 = the command
hook(
    0x17306,
    f"""
    push {{r4, r6, lr}}
    adds r4, r0, #0
    adds r6, r1, #0
    bl {game.find_object}
    cmp r0, #0
    bne end
    ldr r1, ={COMPANION_CHOICE}
    ldrb r1, [r1]
    cmp r1, #0
    beq end
    cmp r4, #0
    beq nobody
    adds r0, r4, #0
    adds r1, r6, #0
    bl {game.level_data}
    ldr r1, [r0]
    cmp r1, #{KIND}
    bne nobody
    ldrb r1, [r0, #8]
    cmp r1, #{LAST_COMPANION}
    bhi nobody
    ldrb r0, [r5, #6]
    ldrb r1, [r5, #7]
    bl {game.next_part}
nobody:
    movs r0, #0
end:
    pop {{r4, r6, pc}}
""",
)
# A new level, before anybody is there
wrap(
    0x31B3A,
    called_from(0x31B3A),
    before=f"""
    ldr r1, ={OUR_COMPANION}
    movs r2, #0
    str r2, [r1]
""",
)
# The level is ready: nobody took a companion's place, so he comes next to the hero.
wrap(
    0x31D3A,
    called_from(0x31D3A),
    before=f"""
    ldr r0, ={COMPANION_CHOICE}
    ldrb r0, [r0]
    cmp r0, #2
    blo ready
    ldr r0, ={OUR_COMPANION}
    ldr r0, [r0]
    cmp r0, #0
    bne ready
    ldr r0, ={HERO}
    ldr r0, [r0]
    adds r0, #0xac
    bl {make_companion}
ready:
""",
)

# --- The choice, on the screen of Bonus Maps. The game's states are 0 card, 1 place,
# 2 difficulty and 3 go. Ours are 4 for the three options and 5 for the names.
CHOSEN_ROW = SCREEN_STATE + 4  # free on this screen
options = strings(COMPANION_OPTIONS, 20)
companion_title = string(COMPANION_TITLE)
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
# The three options, in the place of the difficulty
draw_options = add(f"""
    push {{r4, r5, lr}}
    movs r0, #13
    movs r1, #3
    bl {clear_rows}
    movs r4, #0
line:
    movs r0, #15
    muls r0, r4
    adds r0, #101
    lsls r1, r4, #3
    adds r1, #104
    movs r2, #20
    muls r2, r4
    ldr r3, ={options}
    adds r2, r2, r3
    ldr r3, ={CHOSEN_ROW}
    ldr r3, [r3]
    movs r5, #0
    cmp r3, r4
    bne other
    movs r5, #1
other:
    adds r3, r5, #0
    bl {draw_line}
    adds r4, #1
    cmp r4, #3
    blo line
    pop {{r4, r5, pc}}
""")
heroes_first = data(bytes(hero for hero, companion in WHO))
companions_first = data(bytes(companion for hero, companion in WHO))
# r0 = line -> r0 = its place in the lists above. The hero himself is left out.
who_is = add(f"""
    push {{r4, lr}}
    ldr r1, ={HERO_NUMBER}
    ldrb r1, [r1]
    ldr r2, ={heroes_first}
    movs r3, #0
look:
    ldrb r4, [r2, r3]
    cmp r4, r1
    beq himself
    subs r0, #1
    bmi found
himself:
    adds r3, #1
    b look
found:
    adds r0, r3, #0
    pop {{r4, pc}}
""")
NAMES = len(WHO) - 1
draw_names = add(f"""
    push {{r4, r5, lr}}
    movs r0, #3
    movs r1, #8
    bl {clear_rows}
    movs r0, #81
    movs r1, #24
    ldr r2, ={companion_title}
    movs r3, #0
    bl {draw_line}
    movs r4, #0
name:
    adds r0, r4, #0
    bl {who_is}
    ldr r1, ={heroes_first}
    ldrb r0, [r1, r0]
    adds r0, #{FIRST_NAME}
    bl {game.text}
    adds r2, r0, #0
    ldr r3, ={CHOSEN_ROW}
    ldr r3, [r3]
    movs r5, #0
    cmp r3, r4
    bne other
    movs r5, #1
other:
    movs r0, #20
    muls r0, r4
    adds r0, #146
    lsls r1, r4, #3
    adds r1, #32
    adds r3, r5, #0
    bl {draw_line}
    adds r4, #1
    cmp r4, #{NAMES}
    blo name
    pop {{r4, r5, pc}}
""")
# After the difficulty: not go, but this. r4 = SCREEN
hook(
    0x132B0,
    f"""
    push {{lr}}
    movs r0, #4
    str r0, [r4, #16]
    movs r0, #0
    str r0, [r4, #20]
    bl {draw_options}
    pop {{pc}}
""",
)
no_keys = data(bytes(4))
# r0 = state, r5 = SCREEN. Gives the game its keys, r1, and where they are, r2. None when
# the state is ours.
hook(
    0x130CC,
    f"""
    ldr r2, ={PLAYER_KEYS}
    ldrh r1, [r2]
    cmp r0, #4
    bhs ours
    bx lr
ours:
    push {{r4, r6, lr}}
    adds r4, r0, #0
    adds r6, r1, #0
    lsls r0, r6, #31
    bne choose
    movs r0, #6
    tst r0, r6
    bne back
    // Up and Down
    movs r0, #0xc0
    ands r0, r6
    beq end
    movs r1, #3
    cmp r4, #4
    beq known
    movs r1, #{NAMES}
known:
    ldr r2, [r5, #20]
    cmp r0, #0x40
    beq up
    adds r2, #1
    cmp r2, r1
    blo moved
    movs r2, #0
    b moved
up:
    subs r2, #1
    bpl moved
    subs r2, r1, #1
moved:
    str r2, [r5, #20]
    movs r0, #2
    bl {game.play_sound}
    cmp r4, #4
    bne names
    bl {draw_options}
    b end
names:
    bl {draw_names}
    b end
back:
    movs r0, #4
    bl {game.play_sound}
    cmp r4, #4
    bne options
    // the difficulty again
    movs r0, #2
    str r0, [r5, #16]
    movs r0, #13
    movs r1, #3
    bl {clear_rows}
    movs r4, #0
difficulty:
    adds r0, r4, #0
    ldr r1, [r5, #4]
    bl {game.draw_difficulty}
    adds r4, #1
    cmp r4, #3
    blo difficulty
    b end
options:
    // the places again, the chosen one as it was, and the three options
    movs r0, #1
    str r0, [r5, #16]
    movs r0, #2
    str r0, [r5, #20]
    movs r0, #3
    movs r1, #8
    bl {clear_rows}
    bl {game.draw_path_title}
    bl {opened_here}
    adds r6, r0, #0
    movs r4, #0
place:
    adds r0, r4, #0
    ldr r1, [r5, #12]
    bl {game.draw_path_place}
    adds r4, #1
    cmp r4, r6
    blo place
    movs r0, #4
    str r0, [r5, #16]
    bl {draw_options}
    b end
choose:
    movs r0, #3
    bl {game.play_sound}
    ldr r0, [r5, #20]
    cmp r4, #4
    bne chosen
    cmp r0, #2
    beq list
    b go
list:
    movs r0, #5
    str r0, [r5, #16]
    movs r0, #0
    str r0, [r5, #20]
    bl {draw_names}
    b end
chosen:
    bl {who_is}
    ldr r1, ={companions_first}
    ldrb r0, [r1, r0]
    adds r0, #2
go:
    ldr r1, ={COMPANION_CHOICE}
    strb r0, [r1]
    movs r0, #3
    str r0, [r5, #16]
end:
    movs r1, #0
    ldr r2, ={no_keys}
    pop {{r4, r6, pc}}
""",
)
# The main menu: from now on the usual ones
wrap(
    0x47F1C,
    called_from(0x47F1C),
    before=f"""
    ldr r0, ={COMPANION_CHOICE}
    movs r1, #0
    strb r1, [r0]
""",
)
swap_area()
