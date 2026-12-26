"""Letting the processor sleep until the next frame."""

# The game waits for the next screen refresh by reading a flag in a loop.
# Sleep in between instead. Interrupts are held off while the flag is read,
# so a refresh can never slip in between the check and the sleep: the CPU
# still wakes, and the handler runs as soon as they are allowed again.
idle = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={FRAME_FLAG}
    ldr r5, ={REG_IME}
    ldrh r1, [r4]
    lsrs r1, r1, #1
    lsls r1, r1, #1
    strh r1, [r4]
wait:
    movs r1, #0
    strh r1, [r5]
    ldrh r1, [r4]
    lsrs r1, r1, #1
    bcs done
    swi #2
    movs r1, #1
    strh r1, [r5]
    b wait
done:
    movs r1, #1
    strh r1, [r5]
    pop {{r4, r5, pc}}
""")
# In place of the loop.
patch(
    0x2A398,
    f"""
    push {{lr}}
    bl {idle}
    pop {{r0}}
    bx r0
""",
)
