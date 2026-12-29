"""Mixing the sound with less work. What you hear is the same, byte for byte.

The sound engine of the game is Krawall, by Sebastian Kienzl. He published its source at
https://github.com/sebknzl/krawall, which is how we know what each part does. The loops
replaced here are mixStereoHQ, mixLeftHQ, mixRightHQ and mixCenterHQ in lib/mixer_func.S.

The GBA cannot blend recorded sounds by itself, so the processor works out about 16,000
values per second for each side, and does it again for every sound that is playing. Each
value lies somewhere between two neighbouring bytes of the recording: a + (b - a) * how far.

The original fetches both bytes from the cartridge for every value, and that is slow. Most
sounds play slower than they were recorded, so it is often the same two bytes again. Here a
and b - a stay in registers, and only when the position moves on to the next byte is one
new byte fetched.

This works while the position moves less than one byte per value. Anything else, like faster
or backward sounds, still goes to the original loops.

These routines run from the fast memory of the console, in ARM code. They take the place of
loops the game never uses, those of the low quality mode and the one for the exact centre,
so no other memory is needed.
"""

from keystone import KS_MODE_ARM

FAST_RAM = 0x3000000
FAST_RAM_IMAGE = 0xFF9F98  # the game copies it from here to FAST_RAM when it starts
LOW_QUALITY = (0x3000604, 0x30007C0)  # free: five loops the game never uses
CENTER = (0x30008C8, 0x30009B0)  # free: the stereo loop does the same with equal volumes
OLD_STEREO, OLD_LEFT, OLD_RIGHT = 0x30009B0, 0x30007C0, 0x30008A4
LOOPS = 0x280D10  # which loop to use: stereo, left, stereo, right, centre. +32: high quality

arm_assembler = Ks(KS_ARCH_ARM, KS_MODE_ARM)


def place(address, space, code):
    """Put ARM code into the fast memory. Returns the address after it."""
    machine_code = bytes(arm_assembler.asm(code, address)[0])
    end = address + len(machine_code)
    assert space[0] <= address and end <= space[1], f"no room for {end - address} bytes"
    start = FAST_RAM_IMAGE + address - FAST_RAM
    rom[start : start + len(machine_code)] = machine_code
    return end


# r0 = channel, r1 = where to add the values, r2 = how many, always a multiple of 4.
# The channel: +8 position, +20 step (65536 = one byte), +28 fraction, +30 volumes.
def begin(old_loop):
    """The original loop takes over if the step is a whole byte or more, or negative."""
    return f"""
    ldr r12, [r0, #20]
    cmp r12, #0x10000
    bhs {old_loop:#x}
    push {{r0, r4-r11, lr}}
"""


# r3, r4 = volumes, r5 = position of b, r6 = step, r7 = fraction, r8 = a, r9 = b - a.
# Step and fraction are in the upper half, so that the next byte shows as a carry.
SETUP = """
    ldr r5, [r0, #8]
    ldrh r7, [r0, #28]
    lsr r2, r2, #2
    lsl r6, r12, #16
    lsl r7, r7, #16
    ldrb r8, [r5]
    ldrb r9, [r5, #1]!
    sub r9, r9, r8
"""
# Move on. Only with a carry: a = b, and fetch the new b.
MOVE_ON = """
    adds r7, r7, r6
    addcs r8, r8, r9
    ldrbcs r9, [r5, #1]!
    subcs r9, r9, r8
"""


def two_values(pair):
    """Two values into one register, in its lower and upper half."""
    return f"""
    lsr r10, r7, #16
    mul r12, r10, r9
    add {pair}, r8, r12, lsr #16
    {MOVE_ON}
    lsr r10, r7, #16
    mul r12, r10, r9
    add r12, r8, r12, lsr #16
    add {pair}, {pair}, r12, lsl #16
    {MOVE_ON}
"""


FOUR_VALUES = two_values("r11") + two_values("lr")


def add_side(volume):
    """Add the four values to one side, as loud as volume."""
    return f"""
    ldmia r1, {{r0, r10}}
    mul r12, r11, {volume}
    bic r12, r12, #0x70000
    add r0, r0, r12, lsr #3
    mul r12, lr, {volume}
    bic r12, r12, #0x70000
    add r10, r10, r12, lsr #3
    stmia r1!, {{r0, r10}}
"""


stereo_loop = LOW_QUALITY[0]
right_loop = place(
    stereo_loop,
    LOW_QUALITY,
    f"""
    {begin(OLD_STEREO)}
    ldrb r3, [r0, #30]
    ldrb r4, [r0, #31]
    {SETUP}
next:
    {FOUR_VALUES}
    {add_side("r3")}
    {add_side("r4")}
    subs r2, r2, #1
    bne next
finish:
    pop {{r0}}
    sub r5, r5, #1
    lsr r7, r7, #16
    str r5, [r0, #8]
    strh r7, [r0, #28]
    pop {{r4-r11, lr}}
    bx lr
""",
)
finish = right_loop - 28  # its last seven instructions
# Sounds on one side only. The buffer holds four values left, four right, and so on.
left_loop = CENTER[0]
place(
    left_loop,
    CENTER,
    f"""
    {begin(OLD_LEFT)}
    ldrb r3, [r0, #30]
    {SETUP}
next:
    {FOUR_VALUES}
    {add_side("r3")}
    add r1, r1, #8
    subs r2, r2, #1
    bne next
    b {finish:#x}
""",
)
left_setup = left_loop + 20
place(
    right_loop,
    LOW_QUALITY,
    f"""
    {begin(OLD_RIGHT)}
    ldrb r3, [r0, #31]
    add r1, r1, #8
    b {left_setup:#x}
""",
)
# Both rows of the table, as the loops of the low quality mode are gone.
for row in (LOOPS, LOOPS + 32):
    struct.pack_into("<5I", rom, row, stereo_loop, left_loop, stereo_loop, right_loop, stereo_loop)
