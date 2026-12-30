"""Bugs of the original game.

Most were found and first fixed by TheKidPunisher, some of them with Ïgni ("Bug
Fixes V1.4.1"), and are used here with his permission. Those marked "ours" were
found while checking his list.

Where a number did not fit its description in the game, the number was changed.
"8 damage +1 / level" means 8 at level 1.
"""

swap_area()


def change(address, old, new):
    """Replace bytes, after making sure that they are the ones we expect."""
    old, new = bytes(old), bytes(new)
    assert len(old) == len(new) and rom[address : address + len(old)] == old, hex(address)
    rom[address : address + len(new)] = new


# --- Armor. When it was higher than a hit, the hero always lost 5 health, more than
# from a hit just as strong as the armor. Now he loses 1, as enemies do. (ours)
for address, register, skip in [
    (0xFF50, "r4", 0xFF54),  # hits
    (0x1022C, "r2", 0x10230),  # blasts
    (0x102DC, "r1", 0x102E0),  # arrows
]:
    patch_one(address, f"bgt {skip:#x}")
    patch_one(address + 2, f"movs {register}, #1")
# Armor below zero counted as 65,535.
patch_one(0x10AB2, "asrs r0, r0, #16")
patch_one(0xFF2C, "asrs r0, r0, #16")
# The stats screen showed it like that too: melee and missile armor.
patch(0x27F92, "movs r4, #0\nldrsh r0, [r0, r4]")
# It also showed more than the 75% that Dodge and Shield Block really stop at.
hook(
    0x27FE8,
    f"""
    push {{lr}}
    cmp r0, #75
    ble shown
    movs r0, #75
shown:
    bl {game.number_text}
    pop {{pc}}
""",
)
hook(
    0x28012,
    """
    movs r3, #0
    ldrsh r0, [r0, r3]
    cmp r0, #75
    ble shown
    movs r0, #75
shown:
    bx lr
""",
)

# --- Experience. The table asked for 1 point after level 51, so level 50 went straight
# to 52. The last step costs 131,073 now. autosave.py stops the count at level 52.
change(0x62998, [1, 0, 0, 0], struct.pack("<I", 131073))
patch_one(0x10650, "cmp r0, #50")
patch_one(0x27E12, "cmp r0, #50")

# A companion who defeats an enemy gave half of the experience, and the arrows of Legolas
# none: the arrow was asked whether it follows the hero, not the one who shot it. (ours)
# Now all of them give as much as the hero himself, with the same bonuses. It is a choice,
# only the arrows were a mistake.
patch_one(0x16424, "adds r0, r1, #0")
patch_one(0x11A42, "b 0x11a68")

# --- Attribute points. The number still to spend is a single byte, and past 255 it started
# again at 0. Stop there instead: after 500 enemies, a new level or a reward in a level.
for address, more, then in (
    (0x105C8, "adds r0, #2", "movs r2, #0"),
    (0x10738, "adds r0, #5", "strb r0, [r4]"),
    (0x17F9A, "adds r0, r0, r3", "strb r0, [r1]"),
):
    hook(
        address,
        f"""
    {more}
    cmp r0, #255
    bls fits
    movs r0, #255
fits:
    {then}
    bx lr
""",
    )
# A shop does not sell another one then, as when 255 were bought. r1 = hero, r2 = bought
hook(
    0x1E26A,
    f"""
    ldrb r0, [r2]
    ldr r3, ={HERO_LEVEL+1-HERO}
    ldrb r3, [r1, r3]
    cmp r3, #255
    bne sell
    movs r0, #255
sell:
    cmp r0, #254
    bx lr
""",
)

# --- Weapons. Bonuses of the off hand count half. Changing between a two-handed weapon
# and a shield moves the weapon there for a moment, and half of its damage stayed for
# good. A two-handed weapon always counts in full now. The item is still on the stack.
hook(
    0x2DF52,
    f"""
    ldr r0, [sp, #0xc]
    cmp r0, #2
    bne done
    cmp r4, #1
    bhi done
    ldr r1, [sp, #0x44]
    lsls r2, r1, #28
    lsrs r2, r2, #28
    movs r3, #40
    muls r2, r3
    ldr r3, ={ITEM_KINDS+32}
    ldr r2, [r3, r2]
    lsls r1, r1, #16
    lsrs r1, r1, #24
    lsls r1, r1, #3
    ldr r1, [r2, r1]
    lsls r1, r1, #14
    bpl done
    movs r0, #0
done:
    cmp r0, #2
    bx lr
""",
)
# r0 = player: the bonus damage. The skills for shields, blades, axes and bows looked at
# the kind of the weapon, and weapons with a name of their own are of another kind. Ask
# for the marks that every item has. Fire and Poison Damage were never counted. (ours)
used = patch(
    0x27994,
    f"""
    adds r0, #0xa8
    ldrh r4, [r0]
    ldrh r2, [r0, #2]
    adds r4, r4, r2
    ldrh r2, [r0, #6]
    adds r4, r4, r2
    movs r6, #0x40
hand:
    mov r0, ip
    ldrh r2, [r0, r6]
    movs r1, #15
    ands r1, r2
    cmp r1, #15
    beq next
    movs r0, #40
    muls r0, r1
    ldr r7, itemmarks
    ldr r7, [r7, r0]
    lsrs r2, r2, #8
    lsls r2, r2, #3
    ldr r7, [r7, r2]
    movs r3, #0
    lsrs r0, r7, #6
    bcs skill
    movs r3, #2
    lsrs r0, r7, #1
    bcs skill
    movs r3, #4
    lsrs r0, r7, #2
    bcs skill
    movs r3, #6
    lsrs r0, r7, #5
    bcc next
skill:
    movs r0, #0x93
    lsls r0, r0, #1
    adds r0, r0, r3
    add r0, ip
    ldrh r0, [r0]
    adds r4, r4, r0
next:
    adds r6, #4
    cmp r6, #0x48
    bne hand
    lsls r4, r4, #16
    lsrs r4, r4, #16
    b 0x27a80
    .balign 4
itemmarks:
    .word {ITEM_KINDS+32}
""",
)
assert 0x27994 + used <= 0x27A80
# Attacks that need a bow, a sword, a staff or a shield: any that is worn will do, as no
# hero can wear a wrong one there.
for address, code in [
    (0x25D16, "cmp r4, #15\nbeq 0x25d60"),  # Legolas, drawn bow
    (0x20E36, "cmp r0, #15\nbeq 0x20e50"),  # Gandalf, Sword of Power
    (0x250D8, "cmp r2, #15\nbeq 0x2511c"),
    (0x4372A, "cmp r0, #15\nbne 0x43752"),  # Lightstrike
    (0x43740, "cmp r1, #15\nbne 0x43752"),  # Eowyn, Shield Bash
]:
    assert patch(address, code) == 4
patch_one(0x43734, "b 0x4374e")
# r0 = item -> 1 when one of its names is Fragile
fragile = add(f"""
    push {{r4, r5, r6, lr}}
    lsls r1, r0, #28
    lsrs r1, r1, #28
    cmp r1, #15
    beq no
    movs r2, #40
    muls r1, r2
    ldr r4, ={ITEM_KINDS}
    adds r4, r4, r1
    lsrs r5, r0, #8
    movs r6, #0
name:
    // where the lists of names are: 0, 8 and 20
    lsls r2, r6, #3
    cmp r6, #2
    bne place
    movs r2, #20
place:
    ldr r1, [r4, r2]
    cmp r1, #0
    beq next
    lsls r3, r5, #24
    lsrs r3, r3, #24
    cmp r3, #255
    beq next
    movs r2, #12
    muls r3, r2
    adds r3, r3, r1
    movs r2, #4
bonus:
    ldrb r1, [r3, #3]
    cmp r1, #51
    bne other
    ldrb r1, [r3, #4]
    cmp r1, #0
    bne yes
other:
    adds r3, #2
    subs r2, #1
    bne bonus
next:
    lsrs r5, r5, #8
    adds r6, #1
    cmp r6, #3
    blo name
no:
    movs r0, #0
    pop {{r4, r5, r6, pc}}
yes:
    movs r0, #1
    pop {{r4, r5, r6, pc}}
""")
# r0 = weapon in the main hand, r1 = off hand -> 1 or 2, the one that breaks, or 0
breaking = add(f"""
    push {{r4, lr}}
    adds r4, r1, #0
    bl {fragile}
    cmp r0, #0
    bne done
    adds r0, r4, #0
    bl {fragile}
    lsls r0, r0, #1
done:
    pop {{r4, pc}}
""")
# A fragile weapon can break when it kills. The game looked for the mark in one place
# only. If it was in another, the first item of the backpack was gone instead. (ours)
patch(0x11638, "adds r0, r6, #0\nmov r1, r8")
call(0x1163C, breaking)
patch(0x11640, "adds r3, r0, #0\ncmp r3, #0\nbeq 0x116d4\nb 0x116c4")

# --- Prices. "Cheap" and "Valuable" were not seen on every part of an item, and only one
# of them counted. Look at all three parts, then use both.
used = patch(
    0x1FB2E,
    """
    adds r6, r7, #0
    movs r4, #20
    movs r3, #3
part:
    lsrs r2, r6, #24
    cmp r2, #255
    beq next
    lsls r0, r7, #28
    lsrs r0, r0, #28
    movs r1, #40
    muls r0, r1
    adds r0, r0, r5
    ldr r0, [r0, r4]
    cmp r0, #0
    beq next
    movs r1, #12
    muls r1, r2
    adds r0, r0, r1
    ldrb r0, [r0, #9]
    cmp r0, #59
    bne notvaluable
    str r0, [sp]
notvaluable:
    cmp r0, #60
    bne next
    mov sl, r0
next:
    lsls r6, r6, #8
    subs r4, #12
    subs r3, #1
    cmp r3, #2
    beq part
    movs r4, #0
    cmp r3, #1
    beq part
    mov r2, ip
    lsls r0, r2, #16
    asrs r0, r0, #16
    ldr r1, [sp]
    cmp r1, #0
    beq cheap
    lsls r1, r0, #1
    adds r0, r0, r1
cheap:
    mov r1, sl
    cmp r1, #0
    beq done
    movs r1, #3
    bl 0x4e0cc
done:
    b 0x1fc1e
""",
)
assert 0x1FB2E + used <= 0x1FC1E
patch(0x1FC1E, "lsls r0, r0, #16\nasrs r0, r0, #16")

# --- Finding items. Things that work in the backpack could only be found by a hero who
# carried one already. It should be the other way round. The game has a mark for each,
# but never takes it away again (ours), so look into both backpacks instead.
# r5 = 61 + number of the item, r8 = player -> r0 = 1 when he carries one
carried = add(f"""
    push {{r4, lr}}
    adds r4, r5, #0
    subs r4, #61
    lsls r4, r4, #8
    adds r4, #14
    movs r0, #214
    lsls r0, r0, #1
    mov r1, r8
    muls r0, r1
    ldr r1, ={BACKPACK}
    adds r1, r1, r0
    movs r3, #16
item:
    ldrh r2, [r1]
    movs r0, #0xf0
    bics r2, r0
    cmp r2, r4
    beq yes
    adds r1, #4
    subs r3, #1
    beq no
    cmp r3, #8
    bne item
    // the other backpack
    mov r0, r8
    bl {otherof}
    adds r1, r0, #4
    b item
no:
    movs r0, #0
    pop {{r4, pc}}
yes:
    movs r0, #1
    pop {{r4, pc}}
""")
call(0x3AA34, carried)
patch(0x3AA38, "cmp r0, #0\nbne 0x3aae2\nb 0x3ab3e")

# --- Spirit. More regeneration was a part of 1, not of what the hero has.
patch_one(0x254C0, "mov r0, r4")

# --- Knockback. The rune with "30% knockback chance" set a bonus nobody asks for. When a
# weapon has no knockback of its own, throw the dice for it. (ours)
hook(
    0xF494,
    f"""
    ldrh r2, [r0]
    movs r1, #0
    cmp r2, #0
    beq rune
    bx lr
rune:
    push {{r4, lr}}
    adds r4, r0, #0
    subs r4, #22
    ldrh r1, [r4]
    cmp r1, #0
    beq none
    movs r0, #1
    movs r1, #100
    bl {game.random}
    ldrh r1, [r4]
    cmp r0, r1
    bgt none
    adds r0, r4, #0
    movs r2, #10
    b end
none:
    adds r0, r4, #0
    adds r0, #22
    movs r2, #0
end:
    movs r1, #0
    pop {{r4, pc}}
""",
)

# --- Enemies. "Damage to Animals" had no animals. These were wargs or crebain, two groups
# that no item knows: spiders, Shelob, wargs, bats, crebain and mumakil.
for enemy in (41, 42, 43, 44, 48, 49, 55, 56, 59, 60, 66, 79, 80):
    group = 0x57518 + 20 * enemy + 19
    assert rom[group] in (2, 3)
    rom[group] = 1

# --- Items: numbers that differ from the description. A bonus and its amount, four times.
UNIQUES = 0x64B84


def unique(number, **bonuses):
    """Give an item of the list of unique ones these bonuses."""
    listed = [(BONUS[name], amount & 255) for name, amount in bonuses.items()]
    listed += [(90, 0)] * (4 - len(listed))
    place = UNIQUES + 12 * number + 3
    rom[place : place + 8] = bytes(value for pair in listed for value in pair)


BONUS = dict(
    melee=0,
    damage=5,
    melee_armor=13,
    strength=17,
    health=19,
    defense=20,
    courage=21,
    spirit=23,
    corruption=40,
    fear=41,
    poison=42,
    block=46,
    wisdom=52,
    all_stats=63,
    bow_damage=68,
    weak_below=71,
    weak_regen=72,
)
unique(2, melee=17, courage=5, wisdom=5, spirit=15)  # Glamdring
unique(10, poison=50)  # Celeborn's Phial
unique(13, weak_below=25, weak_regen=4)  # Sam's Cookpot
unique(14, bow_damage=10)  # Fletching Kit
unique(15, wisdom=10)  # Scrolls of Minas Tirith
unique(17, fear=50)  # Galadriel's Phial
unique(18, corruption=-50, all_stats=4)  # Forgotten Palantir
unique(19, corruption=-30, all_stats=4)  # Cracked Palantir
unique(21, strength=5, defense=5)  # Woven Goblin Doll
unique(22, melee_armor=5, health=5)  # Oliphaunt Ivory Statuette
unique(24, damage=9)  # Swollen Spider Glands
unique(25, block=10)  # Featherwood Flute
# Gimli could wear King Aldazar's Longsword, but not hit with it.
change(0x6549F, [0xF0], [0x70])
# Second rune of Men: 10 health more for each herb, not 20.
change(0x691CF, [20], [10])

# --- Skills that are always on: up to three bonuses, each with its amount at five levels.


def passive(address, place, bonus, *amounts):
    amounts = amounts if len(amounts) == 5 else amounts * 5
    struct.pack_into("<6H", rom, address + 12 * place, bonus, *amounts)


passive(0x6E3D4, 1, 41, 5)  # Fearless: 5% fear resistance
passive(0x6E5DC, 0, 7, 2)  # Woodsman: 2 damage to animals, not a bonus nobody asks for
passive(0x6E604, 0, 32, 10)  # Dwarf Sense: 10% better items
passive(0x6E76C, 0, 13, 1)  # Battle Scarred: 1 melee armor
passive(0x6E76C, 1, 14, 1)  # and 1 missile armor
passive(0x6E7E4, 0, 12, 4)  # Wraithslayer: 4 damage
passive(0x6E7E4, 1, 90, 0)  # and nothing else
passive(0x6E924, 1, 90, 0)  # The Precious: 10% once, not twice

# --- Skills to use: up to two numbers. Stored are a start and what each level adds.
# Times are in steps, 30 for a second.
FRODO, SAM, SMEAGOL, LEGOLAS = 0x6E94C, 0x6EA48, 0x6EB44, 0x6EC40
ARAGORN, GANDALF, EOWYN, GIMLI = 0x6ED3C, 0x6EE38, 0x6EF34, 0x6F030


def active(hero, skill, place, first, step):
    """The number is first at level 1 and grows by step."""
    struct.pack_into("<6h", rom, hero + 40 * skill + 8 + 12 * place, first, 0, *[step] * 4)


active(FRODO, 0, 0, 8, 1)  # Knife Toss
active(FRODO, 1, 0, 5, 3)  # Snare
active(FRODO, 2, 0, 120, 60)  # Galadriel's Cloak: level 5 was too long (ours)
active(FRODO, 3, 0, 0, 0)  # The One Ring gives no damage
active(FRODO, 4, 0, 10, 10)  # Ring's Persuasion: chance
active(FRODO, 4, 1, 300, 150)  # and time
active(SAM, 0, 0, 8, 1)  # Knife Toss
active(SAM, 1, 0, 15, 3)  # Snare: did 5, like Frodo's (ours)
active(SAM, 2, 0, 120, 60)  # Galadriel's Cloak: level 5 was too short (ours)
active(SAM, 3, 0, 5, 5)  # Cookpot Smash
active(SMEAGOL, 4, 0, 10, 0)  # Pitiful Wail
active(LEGOLAS, 2, 1, 3, 3)  # Friend of Mirkwood
active(LEGOLAS, 4, 0, 75, 15)  # Silent Stride
active(ARAGORN, 2, 0, 10, 2)  # Sword Throw
active(GANDALF, 0, 1, 240, 240)  # Sword of Power: time
active(GANDALF, 1, 0, 10, 10)  # Lightstrike
active(GANDALF, 2, 0, 30, 20)  # Shield
active(GANDALF, 3, 0, 10, 2)  # Blinding Aura: damage
active(GANDALF, 3, 1, 90, 60)  # and time
active(GANDALF, 4, 0, 6, 6)  # Summon Gwaihir
active(EOWYN, 0, 0, 2, 2)  # Double Strike
active(EOWYN, 1, 0, 300, 60)  # Shieldmaiden of Rohan: time
active(EOWYN, 1, 1, 15, 3)  # and chance
active(EOWYN, 3, 1, 30, 30)  # Shield Bash: the time grew faster than it says (ours)
active(EOWYN, 4, 0, 30, 10)  # Forth Eorlingas!
active(GIMLI, 0, 0, 12, 2)  # Axe Throw
active(GIMLI, 3, 0, 15, 10)  # Stoicism: less damage
active(GIMLI, 3, 1, 90, 60)  # and time
# Foraging: 15 health for each level, not 25. The numbers are in the code.
for level, address in enumerate((0x2F8A0, 0x2F8B2, 0x2F8C4, 0x2F8D6, 0x2F8E8), 1):
    patch_one(address, f"movs r1, #{15 * level}")
patch_one(0x1C6F0, "movs r1, #150")  # Rohan Sprint: 10 seconds, not 15 (ours)
patch_one(0x222CC, "movs r3, #0x78")  # Dwarven Rage: from 3 seconds, not 4 (ours)

# --- Texts of the game. They are packed: every letter is a path through a tree.
GAME_TEXTS = dict(en=0x7500C, fr=0x7EE28, de=0x89864, it=0x93C6C, es=0x9E330)


def unpack_text(language, number):
    base = GAME_TEXTS[language]
    at = (
        base
        + struct.unpack_from(
            "<I", rom, base + int.from_bytes(rom[base : base + 4], "little") + 4 * number
        )[0]
    )
    text, bit = bytearray(), 0
    while True:
        node = 256
        while node > 255:
            side = rom[at + bit // 8] >> bit % 8 & 1
            node = struct.unpack_from("<H", rom, base + 4 + 4 * (node - 256) + 2 * side)[0]
            bit += 1
        if node == 0:
            return bytes(text)
        text.append(node)


def paths(base):
    """Every letter of a tree, with the way that leads to it."""
    found, seen, waiting = {}, {256}, [(256, ())]
    for node, path in waiting:
        for side in (0, 1):
            child = struct.unpack_from("<H", rom, base + 4 + 4 * (node - 256) + 2 * side)[0]
            if child < 256:
                found.setdefault(child, path + (side,))
            elif child not in seen:
                seen.add(child)
                waiting.append((child, path + (side,)))
    return found


def reword(number, **versions):
    """Replace parts of a text: for each language what to look for, and the new words."""
    for language, (old, new) in versions.items():
        base = GAME_TEXTS[language]
        text = unpack_text(language, number)
        assert text.count(encode(old)) == 1, (language, number)
        letters = paths(base)
        text = text.replace(encode(old), encode(new)) + b"\0"
        bits = [bit for letter in text for bit in letters[letter]]
        bits += [0] * (-len(bits) % 8)
        packed = bytes(
            sum(bit << i for i, bit in enumerate(bits[n : n + 8])) for n in range(0, len(bits), 8)
        )
        table = base + int.from_bytes(rom[base : base + 4], "little")
        struct.pack_into("<I", rom, table + 4 * number, data(packed) - ROM_START - base)


reword(753, fr=("Epée runique", "Hadhafang"))
reword(754, fr=("Epée d'argent", "Hache d'argent"))
reword(1378, fr=("du sud", "du Sud"))  # of Southfarthing, not of the South
# of Eodig was called of Numenor, in three more languages too (ours)
reword(
    1384,
    fr=("de Numenor", "d'Eodig"),
    de=("v. Numenor", "v. Eodig"),
    it=("di Numenor", "di Eodig"),
    es=("de Numenor", "de Eodig"),
)
# Silveraxe: the lowest damage of a weapon is half of the highest, rounded down (ours)
reword(401, **dict.fromkeys(GAME_TEXTS, ("12-23", "11-23")))
# Shieldmaiden of Rohan: 15% +3%, as in English and French (ours)
reword(549, de=("20%", "15%"), it=("+20%", "+15%"), es=("+20%", "+15%"))
reword(549, de=("+5%", "+3%"), it=("+5%", "+3%"), es=("+5%", "+3%"))
reword(522, it=("+0,5", "+5"))  # Ring's Persuasion (ours)

swap_area()
# L changes the skill, but not while its icon opens (1) or closes (3). In link play each
# console animates the icons by itself, and closing a menu starts them anew there. So one
# could take the button and the other not, and from then on they disagreed about the skill.
# There L always works now, and a closing icon opens again.
hook(
    0x4325A,
    f"""
    ldrb r0, [r1]
    str r2, [sp]
    ldr r3, ={PLAYERS}
    ldrb r3, [r3]
    cmp r3, #1
    beq done
    cmp r0, #3
    bne always
    movs r0, #1
    strb r0, [r1]
    subs r1, #2
    strh r0, [r1]
always:
    movs r0, #0
done:
    bx lr
""",
)
# The skill buttons of a player were skipped while his own menu is open, but only on his own
# console. A button pressed just as the menu opened therefore counted on the other one alone,
# and so did the automatic change to the next skill. A console sends no buttons while its
# menu is open, so both can always run this. Without link play the check never applied.
patch_one(0x23798, "b 0x237a6")
