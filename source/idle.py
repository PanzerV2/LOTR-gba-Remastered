"""Letting the processor sleep until the next frame."""

# The game waits for the next screen refresh by reading a flag in a loop. Sleep in between
# instead. Any interrupt wakes the CPU, and the loop then looks at the flag again.
#
# A refresh between that look and the sleep would go unnoticed, and the CPU would sleep a
# frame too long. So stay awake during the last lines before a refresh, which begins at line
# 160. Holding off the interrupts would do as well, on a real GBA and in mGBA. But VBA-M,
# Delta, VBA Next and gpSP never wake up then, and the game stayed on a white screen.
AWAKE_FROM, AWAKE_LINES = 150, 12
idle = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={FRAME_FLAG}
    ldr r5, ={REG_VCOUNT}
    ldrh r1, [r4]
    lsrs r1, r1, #1
    lsls r1, r1, #1
    strh r1, [r4]
wait:
    ldrh r1, [r5]
    subs r1, #{AWAKE_FROM}
    ldrh r0, [r4]
    lsrs r0, r0, #1
    bcs done
    cmp r1, #{AWAKE_LINES}
    blo wait
    swi #2
    b wait
done:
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
