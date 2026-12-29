"""The Bonus Maps screen with one player: the campaign can be played again from there.

Link play has a screen of eight cards: four campaign paths with five places each, and the
four Bonus Maps. With one player there were only the last four. Now all eight show, the
Bonus Maps above. The screen of link play stays as it was.

A place opens for a hero once he has done the level where it starts, and only on his own
path. A hero who has finished his campaign can go anywhere: the game keeps a mark for each
of the six. Sam and Smeagol have no campaign, for them Frodo's counts.

The game puts the campaign aside in Bonus Maps, so playing here never moves it.
"""

# Of a hero in Bonus Maps, CAMPAIGN_LEVEL has the level, 2 bytes, the strand and the entrance.
# A strand is one part of the story: some levels change when a hero comes back later.
PATHS = 4
PLACES = 5
MULTI_CARDS, MULTI_LISTS = 0x6C9E4, 0x283030  # link play: the cards, and lists of places
CARD = 28  # three addresses of its picture, x and y at 16, name, colours, unlock bits
# Our order: first the Bonus Maps, then the paths. Then the picture of a locked card.
order = [4, 5, 6, 7, 0, 1, 2, 3, 8]
swap_area()
cards = bytearray()
for number, old in enumerate(order):
    card = bytearray(rom[MULTI_CARDS + CARD * old : MULTI_CARDS + CARD * (old + 1)])
    if number < 8:
        # the place of the card that has this position in link play
        card[16:20] = rom[MULTI_CARDS + CARD * number + 16 :][:4]
    cards += card
bonus_bits = data(b"".join(cards[CARD * n + 24 : CARD * n + 28] for n in range(4)))
cards = data(cards)
# Each place: level, 2 bytes, then two that go along: entrance and strand
lists = [struct.unpack_from("<I", rom, MULTI_LISTS + 4 * n)[0] - ROM_START for n in order[:8]]
places = data(b"".join(rom[a : a + 4 * PLACES] for a in lists))
lists = data(struct.pack("<8I", *(places + 4 * PLACES * n for n in range(8))))

# How many places of his path a hero has done, by the level where he is now. A pair is for
# levels that come twice: the second number counts when he is there for the last time.
progress = [bytearray(LEVELS) for path in range(PATHS)]
for path, steps in enumerate(
    [
        # Paths of the Dead: Aragorn, Legolas, Gimli
        {
            1: [55, 54, 52, 56, 57, 53, 50, 113, 114, 112, 111, 108, 32],
            2: [34, 30, 35, 33, 31, 23, 20, 21, 19, 22, 88],
            3: [87, 85, 86, 125, 129, 48, 124, 127, 123, 2],
            4: [3, 0, 1, 24, 15, 14, 25],
            5: [107, 102, 92, 60, 61, 59, 58],
        },
        # Pelennor Fields: Eowyn
        {
            1: [110, 112, 113, 114, 111, 108, 32],
            2: [34, 30, 35, 33, 31, 125],
            3: [129, 48, 124, 127, 123, 93],
            4: [104, 96, 106, 100, 101, 99],
            5: [94, 98],
        },
        # Minas Tirith: Gandalf
        {
            1: [55, 57, 53, 50, 113],
            2: [114, 112, 111, 108, 128],
            3: [126, 122, 123, 97],
            (3, 4): [92, 62],
            4: [105, 103, 90, 91, 95, 100, 69],
            5: [73, 72, 71, 63, 67, 68, 60, 61, 59, 58],
        },
        # Mt Doom: Frodo, and Sam while he is on his own
        {
            1: [76, 78, 77, 89, 74, 80, 75, 12, 8],
            (1, 2): [117, 10, 13],
            2: [115, 116, 6],
            3: [9, 5, 4, 7, 42, 43, 41, 40, 27],
            4: [29, 28, 26, 18],
            5: [16, 17],
        },
    ]
):
    for done, levels in steps.items():
        first, last = done if isinstance(done, tuple) else (done, done)
        for level in levels:
            progress[path][level] = first | last << 3
progress = data(b"".join(progress))
# For each hero: his path, then the bit of his mark. 0 Frodo, 1 Legolas, 2 Aragorn,
# 3 Gandalf, 4 Eowyn, 5 Gimli, 6 Sam, 7 Smeagol
heroes = data(bytes([3, 0, 0, 2, 1, 0, 3, 255] + [8, 9, 11, 12, 10, 13, 8, 8]))
SAM = 6
# r0 = card -> how many of its places are open. Only changes r0.
opened = add(f"""
    push {{r1, r2, r3, r4, r5, r6, lr}}
    ldr r6, ={SAVE_UNLOCKED}
    ldr r6, [r6]
    subs r0, #4
    bpl path
    // a Bonus Map
    lsls r0, r0, #2
    ldr r1, ={bonus_bits+16}
    ldr r1, [r1, r0]
    movs r0, #1
    tst r1, r6
    bne end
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
    beq unfinished
    movs r0, #{PLACES}
    b end
unfinished:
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
    movs r6, #{LEVELS}
    muls r6, r0
    adds r6, r6, r3
    ldr r2, ={progress}
    ldrb r6, [r2, r6]
    // For the last time? Gandalf: strand 2. Frodo: strand 7, in the Summit entrance 0.
    cmp r0, #2
    beq gandalf
    cmp r3, #13
    beq summit
    cmp r4, #7
    b which
gandalf:
    cmp r4, #2
    b which
summit:
    cmp r5, #0
which:
    bne first
    lsrs r6, r6, #3
first:
    movs r0, #7
    ands r0, r6
end:
    pop {{r1, r2, r3, r4, r5, r6, pc}}
""")
# The same for the selected card
opened_here = add(f"""
    push {{lr}}
    ldr r0, ={MENU_ROW}
    ldr r0, [r0]
    bl {opened}
    pop {{pc}}
""")


def new_word(address, old, value):
    """Change a number that the code of the screen reads."""
    assert struct.unpack_from("<I", rom, address)[0] == old
    struct.pack_into("<I", rom, address, value)


# --- The look: the layers and colours of the screen of link play, and eight cards.
new_word(0x1306C, 0x8050618, 0x806C9C8)
new_word(0x13074, 0x8050620, 0x806C9D0)
new_word(0x13080, 0x805060C, 0x806C9BC)
new_word(0x1344C, 0x8050624, 0x806C9D4)
for address in [0x131C0, 0x1335C, 0x13444]:
    new_word(address, 0x8050634, cards)
patch_one(0x13136, "movs r0, #7")
patch_one(0x13144, f"adds r6, #{CARD * 7 + 16}")
patch_one(0x13146, f"movs r0, #{CARD * 7}")
patch_one(0x1314C, f"movs r7, #{CARD * 7}")
patch_one(0x13194, "mov r0, sb")
call(0x13196, opened)
patch(0x1319A, "cmp r0, #0\n beq 0x131c8\n b 0x131a6")
patch_one(0x131CA, f"adds r0, #{CARD * 8 + 22}")
patch_one(0x131DE, f"adds r1, #{CARD * 8}")
# --- Its keys. Up and Down go to the other row. r0 = address of the selected card
hook(
    0x132EE,
    f"""
    ldr r0, [r0]
    ldr r1, ={PLAYER_KEYS}
    ldrh r1, [r1]
    movs r2, #0xc0
    tst r1, r2
    beq sideways
    movs r1, #4
    eors r0, r1
    bx lr
sideways:
    lsls r1, r1, #26
    bmi left
    lsls r1, r1, #1
    bpl end
    adds r0, #2
left:
    subs r0, #1
    movs r1, #7
    ands r0, r1
end:
    bx lr
""",
)
# A: only a card with an open place can be chosen.
patch_one(0x13224, "ldr r0, [r4, #8]")
call(0x13226, opened)
patch(0x1322A, "cmp r0, #0\n beq 0x13254\n b 0x1323e")
# --- The places
new_word(0x135BC, 0x82825E8, lists)
patch_one(0x1356E, "b 0x13588")
for address in [0x1301C, 0x1332A, 0x13366]:
    call(address, opened_here)
# A locked path says why.
path_hints = strings([line for hint in zip(*PATH_HINTS.values()) for line in zip(*hint)], 16)
# The name of the card, or how to unlock the Bonus Map
call(
    0x134C8,
    add(f"""
    push {{r4, lr}}
    ldr r0, ={MENU_ROW}
    ldr r4, [r0]
    cmp r4, #4
    bhs name
    adds r0, r4, #0
    bl {opened}
    cmp r0, #0
    bne name
    movs r0, #106
    bl {gethint}
    pop {{r4, pc}}
name:
    movs r0, #{CARD}
    muls r4, r0
    ldr r0, ={cards+20}
    ldrh r0, [r0, r4]
    bl {game.text}
    pop {{r4, pc}}
"""),
)
patch_one(0x134CC, "b 0x13502")
call(
    0x1351A,
    add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #4
    bl {drawhint}
    ldr r0, ={MENU_ROW}
    ldr r4, [r0]
    subs r4, #4
    bmi done
    bl {opened_here}
    cmp r0, #0
    bne done
    // 0 his own path, 1 the path of another hero, 2 Sam and Smeagol
    ldr r0, ={HERO_NUMBER}
    ldrb r0, [r0]
    movs r1, #2
    cmp r0, #{SAM}
    bhs why
    ldr r1, ={heroes}
    ldrb r0, [r1, r0]
    movs r1, #0
    cmp r0, r4
    beq why
    movs r1, #1
why:
    movs r0, #48
    muls r1, r0
    ldr r4, ={path_hints}
    adds r4, r4, r1
    movs r0, #1
    str r0, [sp]
    movs r5, #40
    ldr r6, =464
    movs r7, #3
line:
    adds r0, r6, #0
    movs r1, #200
    adds r2, r5, #0
    adds r3, r4, #0
    bl {game.draw_text}
    adds r6, #24
    adds r5, #16
    adds r4, #16
    subs r7, #1
    bne line
done:
    add sp, #4
    pop {{r4, r5, r6, r7, pc}}
"""),
)
# --- Go. Screen 1 is the level, 5 says that it is a Bonus Map and 6 that a strand follows.
call(
    0x1308E,
    add(f"""
    push {{r4, lr}}
    ldr r3, ={SCREEN}
    ldr r0, [r3, #8]
    ldr r1, [r3, #12]
    movs r2, #{4 * PLACES}
    muls r2, r0
    lsls r1, r1, #2
    ldr r4, ={places}
    adds r4, r4, r2
    adds r4, r4, r1
    movs r1, #5
    cmp r0, #4
    blo map
    movs r1, #6
map:
    ldrh r2, [r4]
    movs r0, #1
    bl {game.open_screen_with}
    ldr r1, ={NEXT_SCREEN}
    ldrb r0, [r4, #3]
    str r0, [r1, #16]
    ldrb r0, [r4, #2]
    str r0, [r1, #20]
    pop {{r4, pc}}
"""),
)
patch_one(0x13092, "b 0x13114")

# --- The difficulty. The game has one for the whole save, so choosing Hard here or in link
# play, and saving, made the campaign Hard too. Now that of the campaign is put aside: it is
# what goes into the save, and it comes back on the main menu.
# Change places: the one in use and the one put aside. Only when there is one. Keeps all.
swap_difficulty = add(f"""
    push {{r0, r1, r2, r3, r4, lr}}
    ldr r0, ={CAMPAIGN_DIFFICULTY}
    ldrb r1, [r0]
    lsrs r2, r1, #7
    beq end
    ldr r2, ={SAVE_DIFFICULTY}
    ldrb r3, [r2]
    lsrs r4, r3, #5
    movs r1, #3
    ands r4, r1
    adds r4, #128
    ldrb r1, [r0]
    strb r4, [r0]
    lsls r1, r1, #5
    movs r4, #0x60
    ands r1, r4
    bics r3, r4
    orrs r3, r1
    strb r3, [r2]
end:
    pop {{r0, r1, r2, r3, r4, pc}}
""")
put_aside = add(f"""
    push {{r0, r1, r2, lr}}
    ldr r0, ={CAMPAIGN_DIFFICULTY}
    ldrb r1, [r0]
    cmp r1, #0
    bne end
    ldr r1, ={SAVE_DIFFICULTY}
    ldrb r1, [r1]
    lsrs r1, r1, #5
    movs r2, #3
    ands r1, r2
    adds r1, #128
    strb r1, [r0]
end:
    pop {{r0, r1, r2, pc}}
""")
# Both screens where a difficulty is chosen, when they open
for address in [0x12F96, 0x34C0E]:
    wrap(address, game.set_display, before=f"bl {put_aside}")
# The main menu
wrap(
    0x47F1C,
    0xC6D0,
    before=f"""
    bl {swap_difficulty}
    ldr r0, ={CAMPAIGN_DIFFICULTY}
    movs r1, #0
    strb r1, [r0]
""",
)
# Writing the first 64 bytes of the save: change places before, and again at the end.
wrap(0x3CD78, game.read_blocks, before=f"bl {swap_difficulty}")
hook(
    0x3CDAC,
    f"""
    push {{lr}}
    bl {swap_difficulty}
    pop {{r1}}
    add sp, #64
    pop {{r4, r5}}
    bx r1
""",
)
swap_area()
