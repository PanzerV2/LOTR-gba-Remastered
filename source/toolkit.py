"""Tools for changing the game file: assemble, place and hook in new routines.

New code and data go into two areas:

    low    0x283400 to 0x286200, unused space inside the original 16 MB
    high   0x1000000 to 0x10E0000, one extra megabyte, for everything large

After those come our texts, 16 KB for each of the five languages.

swap_area() switches between them. What add(), data() and string() return is the
address of the new piece, ready to be used in the text of the next routine.
"""

import re
import struct
import zlib

from keystone import KS_ARCH_ARM, KS_MODE_THUMB, Ks

LOW, LOW_END = 0x283400, 0x286200
HIGH, LIMIT = 0x1000000, 0x10E0000
TEXTS, TEXTS_SIZE = 0x10E0000, 0x4000
ROM_START = 0x8000000  # where the console sees the game file

rom = bytearray(open("rom", "rb").read())
# Accepts the 72-slot ROM or a finished 1.6.1 build. Both give the same result.
assert zlib.crc32(rom) in (0x5CAF0D25, 0x33591277), "rom must be the 72-slot ROM or QoL 1.6.1"
BUILT = zlib.crc32(rom) == 0x33591277
rom[LOW:LOW_END] = bytes(LOW_END - LOW)
# One extra megabyte. The last 8 KB stay empty for flashcart add-ons.
rom += bytes(0x100000)

assembler = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
pos = LOW  # next free byte in the area in use
high_pos = HIGH  # the same for the other area
text_pos = TEXTS
veneers = {}


def swap_area():
    """Continue in the other area."""
    global pos, high_pos
    pos, high_pos = high_pos, pos


def patch(address, code):
    """Assemble code over what is at address. Returns its size."""
    machine_code = bytes(assembler.asm(code, address)[0])
    rom[address : address + len(machine_code)] = machine_code
    return len(machine_code)


def patch_one(address, instruction):
    """Replace a single 2-byte instruction."""
    assert patch(address, instruction) == 2


def veneer(target):
    """A stepping stone to a routine in the other area.

    A Thumb bl only reaches 4 MB. Go through ARM state, which only changes ip.
    """
    global pos
    key = (pos >= HIGH, target)
    if key not in veneers:
        jump = bytes.fromhex("7847c04600c09fe51cff2fe1")
        rom[pos : pos + 16] = jump + struct.pack("<I", ROM_START + 1 + target)
        veneers[key] = pos
        pos += 16
    return veneers[key]


def check(start, end, targets):
    """Make sure the assembler did what the source says.

    It may pick Thumb-2 branches, which this CPU lacks. Walk the routine up to
    its literal pool and compare every call with the source.
    """
    seen = []
    at = start
    while at < end:
        code = rom[at] | rom[at + 1] << 8
        if code >> 11 == 9:  # ldr from the literal pool: the code ends before it
            end = min(end, (at + 4 & ~3) + (code & 255) * 4)
        if code >> 13 == 7 and code >> 11 != 28:  # first half of a bl
            second = rom[at + 2] | rom[at + 3] << 8
            assert code >> 11 == 30 and second >> 11 == 31, f"branch out of range near {at:#x}"
            offset = (code & 0x7FF) << 12 | (second & 0x7FF) << 1
            seen.append(at + 4 + offset - (offset & 0x400000) * 2)
            at += 2
        at += 2
    for target in targets:
        assert target in seen, f"call to {target:#x} went astray"


def add(code):
    """Put a new routine in the area in use. Returns its address."""
    global pos
    in_high = pos >= HIGH
    targets = []

    def reach(match):
        target = int(match[1], 0)
        targets.append(veneer(target) if (target >= HIGH) != in_high else target)
        return "bl " + hex(targets[-1])

    code = re.sub(r"\bbl (0x[0-9a-f]+|[0-9]+)\b", reach, code)
    start = pos
    size = patch(start, code)
    check(start, start + size, targets)
    pos = (start + size + 3) & ~3
    assert pos < (LIMIT if in_high else LOW_END)
    return start


def call(address, routine):
    """Put a call to routine at address, over 4 bytes of the game."""
    if routine >= HIGH:
        in_high = pos >= HIGH
        if in_high:
            swap_area()
        routine = veneer(routine)
        if in_high:
            swap_area()
    assert patch(address, "bl " + hex(routine)) == 4


def hook(address, code):
    """Let the game call new code at address, over 4 bytes of the game."""
    call(address, add(code))


def wrap(address, original, before="", after=""):
    """Add code before or after a call the game already makes at address."""
    hook(
        address,
        f"""
    push {{lr}}
    {before}
    bl {original}
    {after}
    pop {{pc}}
""",
    )


def called_from(address):
    """The routine that the bl at address leads to."""
    first, second = struct.unpack_from("<HH", rom, address)
    offset = (first & 0x7FF) << 12 | (second & 0x7FF) << 1
    return address + 4 + offset - (offset & 0x400000) * 2


def data(values):
    """Store bytes. Returns the address the game uses for them."""
    global pos
    start = pos
    rom[start : start + len(values)] = values
    pos = (start + len(values) + 3) & ~3
    return ROM_START + start


def translate(text):
    """A text in every language. A tuple is translated already."""
    if isinstance(text, tuple):
        return text
    return (text,) * len(LANGUAGES) if text in SAME else (text, *WORDS[text])


def fill(text, *values):
    """Translate a text and put values where it has {}."""
    values = [translate(value) for value in values]
    return tuple(t.format(*v) for t, v in zip(translate(text), zip(*values)))


def strings(texts, size):
    """Store texts one after the other, each in a field of size bytes.

    Returns the address of the English ones. Every other language has the same
    layout, a whole number of TEXTS_SIZE further on. local_text finds the right one.
    """
    global text_pos
    versions = [[encode(t) for t in language] for language in zip(*map(translate, texts))]
    start = text_pos
    text_pos = (start + size * len(texts) + 3) & ~3
    assert text_pos <= TEXTS + TEXTS_SIZE
    for number, version in enumerate(versions):
        assert all(len(text) < size for text in version), version
        stored = b"".join(text.ljust(size, b"\0") for text in version)
        place = start + number * TEXTS_SIZE
        rom[place : place + len(stored)] = stored
    return ROM_START + start


def string(text):
    return strings([text], max(len(t) for t in translate(text)) + 1)
