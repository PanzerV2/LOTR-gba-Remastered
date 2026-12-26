"""Animation Speed: how fast menus open and close."""

# --- Animation Speed: Fast (121) and Remove Animations (122). Only the loops that
# wait for the screen change; what a transition sets up and cleans up stays.
pref = f"""
    ldr r0, ={SAVE_ANIMATION}
    ldrb r0, [r0]
"""
# Loops that wait two frames per step: one or none.
for a in [0x3E15C, 0x3E388, 0x3E1E0, 0x3E414, 0x3D354, 0x3D4B2]:
    hook(
        a,
        f"""
    push {{lr}}
    {pref}
    cmp r0, #122
    beq done
    cmp r0, #121
    beq once
    bl {game.wait_for_screen}
once:
    bl {game.wait_for_screen}
done:
    pop {{pc}}
""",
    )
    patch_one(a + 4, "mov r8, r8")
    patch_one(a + 6, "mov r8, r8")
# Loops with a number of steps in r4: half of them or none.
for a, reg in [(0x3DFA8, 7), (0x3E01C, 6)]:
    hook(
        a,
        f"""
    {pref}
    adds r4, r{reg}, #0
    cmp r0, #122
    bne check
    movs r4, #0
check:
    cmp r0, #121
    bne ok
    lsrs r4, r4, #1
ok:
    {"adds" if reg==7 else "subs"} r5, r3, #1
    bx lr
""",
    )
# Brightness in steps of 1: steps of 2, or go to the end at once.
for a, op, last in [(0x3D08C, "subs", 0), (0x3D190, "adds", 15)]:
    hook(
        a,
        f"""
    push {{r0}}
    {pref}
    cmp r0, #122
    bne more
    movs r4, #{last}
more:
    {op} r7, r4, #1
    cmp r0, #121
    bne done
    {op} r7, #1
done:
    movs r5, #0
    pop {{r0}}
    bx lr
""",
    )
# Start at the final brightness when skipping the animated sprite fades.
for a, start, end in [(0x3D07A, 16, 0), (0x3D17E, 0, 15)]:
    hook(
        a,
        f"""
    {pref}
    movs r4, #{start}
    cmp r0, #122
    bne done
    movs r4, #{end}
done:
    ldr r0, ={PLAYERS}
    bx lr
""",
    )
# The fade to black.
hook(
    0x3D3D4,
    "push {r0}" + pref + """
    movs r4, #0
    cmp r0, #122
    bne go
    movs r4, #15
go:
    adds r5, r4, #0
    pop {r0}
    bx lr
""",
)
# Title/character menu fades update sprites between waits.
for a, start, end, wait in [(0x3E3B2, 0, 15, 0x3E3CC), (0x3E182, 16, 0, 0x3E19C)]:
    hook(
        a,
        f"""
    orrs r0, r1
    strh r0, [r2]
    {pref}
    cmp r0, #122
    bne done
    movs r0, #{end}
    bx lr
done:
    movs r0, #{start}
    bx lr
""",
    )
    patch_one(a + 4, "adds r4, r0, #0")
    hook(
        wait,
        "push {lr}" + pref + f"""
    cmp r0, #121
    beq skip
    cmp r0, #122
    beq skip
    bl {game.wait_for_screen}
skip:
    pop {{pc}}
""",
    )
    hook(
        wait + 20,
        "push {lr}" + pref + f"""
    cmp r0, #122
    beq skip
    bl {game.wait_for_screen}
skip:
    pop {{pc}}
""",
    )
