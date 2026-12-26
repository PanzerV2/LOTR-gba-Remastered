"""The quill that shows an autosave, and its small version for crowded levels."""

swap_area()
# The quill, drawn on the HUD layer with the frame of the ability icons.
# Its colours: 1 to 7 are the frame colours every hero's ability set shares,
# 8 to 13 the green of the abilities.
quill_rows = [
    "55444343322221111122223343444557",
    "56666666666622222226666666666657",
    "40223400002345666543200004322047",
    "40266600235600000006543006662047",
    "40300002560000000000065300003047",
    "30400025000000000000000530004037",
    "40600250000000000000099d54006047",
    "30000300000000000000988d04000037",
    "3000250000aaaaaaaad9888d05400037",
    "200030000ad999999998188d00400027",
    "100250000a9bbbbbc98188dd00540027",
    "100200000a99999c98188dd000040017",
    "100200000a9dddd98188dd0000040017",
    "100200000a9999991889d00000040017",
    "100250000a9dda9888cad00000040017",
    "200640000a999a98c99ad00000460027",
    "300030000a99aa99dd9ad00000400037",
    "300063000a9a9999999ad00004600037",
    "400003000adbbbbbbbdad00004000047",
    "304006300daaaaaaaaadd00056004037",
    "4030006300dddddddddd000560003047",
    "40200006440000000000055600002047",
    "40223400664400000005566004322047",
    "55666643326644444446623346666557",
]
greens = struct.pack(
    "<16H",
    0,
    0xFFFF,
    0xAB7E,
    0x82BF,
    0x8238,
    0x1916,
    0xAA,
    0x8002,
    0xDFB6,
    0xC32C,
    0x32A6,
    0xADE4,
    0x2122,
    0x9C20,
    0,
    0,
)
ink = data(greens)


# quill_rows with some colours changed, packed as 4 x 3 tiles
def tiles(t):
    r = [x.translate(str.maketrans(*t)) for x in quill_rows]
    return bytes.fromhex(
        "".join(
            row[i : i + 2][::-1]
            for y in (0, 8, 16)
            for x in range(0, 32, 8)
            for row in r[y : y + 8]
            for i in range(x, x + 8, 2)
        )
    )


# Full green, green for levels without a spare colour set (two greens borrow the
# unused entries 14 and 15 of the ability set) and red for a failed save.
quill_tiles = data(tiles(("0", "0")) + tiles(("89abcd", "1eff77")) + tiles(("89abcd", "155667")))
TILE, CELL = 360, 0x600E834
BESIDE = CELL - 10
# 16x16 parchment with quill, HUD palette 3.
small_rows = [
    "0000000000000000",
    "0000000000000440",
    "0000000000004940",
    "0044444444049940",
    "043111111449d940",
    "04122222249d9400",
    "0411111149d94000",
    "041333349d940000",
    "04111144d9440000",
    "0413344944140000",
    "0411144411140000",
    "0411441133140000",
    "0414111111140000",
    "0432222222340000",
    "0044444444400000",
    "0000000000000000",
]
small_red_rows = [row.translate(str.maketrans("9d", "fe")) for row in small_rows]
small = data(
    b"".join(
        bytes.fromhex(
            "".join(
                row[i : i + 2][::-1]
                for y in [0, 8]
                for x in [0, 8]
                for row in art[y : y + 8]
                for i in range(x, x + 8, 2)
            )
        )
        for art in (small_rows, small_red_rows)
    )
)
sizes = data(bytes([1, 4, 16, 64, 2, 4, 8, 32, 2, 4, 8, 32, 64, 64, 64, 64]))
# r0 = place on the HUD layer: 1 when it is free or already ours
corner = add(f"""
    push {{r4, lr}}
    adds r4, r0, #0
    ldr r0, ={REG_BG0CNT}
    ldrh r0, [r0]
    ldr r1, =0x1d0c
    cmp r0, r1
    bne busy
    adds r0, r4, #0
    movs r2, #0
cell:
    ldrh r1, [r0]
    cmp r1, #0
    beq good
    lsls r1, r1, #20
    lsrs r1, r1, #20
    ldr r3, ={TILE}
    adds r3, r3, r2
    cmp r1, r3
    bne busy
good:
    adds r0, #2
    adds r2, #1
    movs r3, #3
    tst r2, r3
    bne cell
    adds r0, #56
    cmp r2, #12
    bne cell
    movs r0, #1
    pop {{r4, pc}}
busy:
    movs r0, #0
    pop {{r4, pc}}
""")
# Take our tiles off the layer and hand the spare set back. Its first entry never
# shows, so it kept the filler colour.
takeoff = add(f"""
    push {{lr}}
    movs r2, #0
cell:
    ldrh r1, [r0]
    lsls r1, r1, #20
    lsrs r1, r1, #20
    ldr r3, ={TILE}
    adds r3, r3, r2
    cmp r1, r3
    bne other
    movs r1, #0
    strh r1, [r0]
other:
    adds r0, #2
    adds r2, #1
    movs r3, #3
    tst r2, r3
    bne cell
    adds r0, #56
    cmp r2, #12
    bne cell
    pop {{pc}}
""")
eraseicon = add(f"""
    push {{r4, r5, lr}}
    ldr r0, ={CELL}
    bl {takeoff}
    ldr r0, ={BESIDE}
    bl {takeoff}
    ldr r0, ={VRAM_HUD+32*TILE}
    ldr r1, ={quill_tiles}
    ldr r2, [r0]
    ldr r1, [r1]
    cmp r1, r2
    bne notiles
    movs r1, #96
    movs r2, #0
wipe:
    stm r0!, {{r2}}
    subs r1, #1
    bne wipe
notiles:
    ldr r0, =0x5000040
    movs r5, #14
bank:
    ldr r1, ={ink}
    bl sameset
    bne nextbank
    ldrh r1, [r0]
    movs r2, #30
fill:
    strh r1, [r0, r2]
    subs r2, #2
    bne fill
nextbank:
    adds r0, #32
    subs r5, #1
    bne bank
    ldr r0, =0x500003c
    ldr r1, =0x3e6f3e6f
    str r1, [r0]
    pop {{r4, r5, pc}}
sameset:
    movs r2, #30
same:
    ldrh r3, [r0, r2]
    ldrh r4, [r1, r2]
    cmp r3, r4
    bne differ
    subs r2, #2
    bne same
differ:
    bx lr
""")
# Some levels count down in the corner, with sprites in colour set 4. r0 = 1 then.
counter = add(f"""
    push {{r4, lr}}
    ldr r0, ={SPRITE_LIST}
    ldr r0, [r0]
    movs r1, #128
look:
    ldrh r2, [r0]
    lsrs r3, r2, #8
    movs r4, #3
    ands r3, r4
    cmp r3, #2
    beq next
    lsls r2, r2, #24
    lsrs r2, r2, #24
    cmp r2, #24
    bhs next
    ldrh r2, [r0, #2]
    lsls r2, r2, #23
    lsrs r2, r2, #23
    subs r2, #200
    cmp r2, #40
    bhs next
    ldrh r2, [r0, #4]
    lsrs r2, r2, #10
    cmp r2, #16
    beq yes
next:
    adds r0, #8
    subs r1, #1
    bne look
    movs r0, #0
    pop {{r4, pc}}
yes:
    movs r0, #1
    pop {{r4, pc}}
""")
# Next to the counter, or in the corner. Once it stepped aside it stays there.
place = add(f"""
    push {{r4, lr}}
    ldr r4, ={BESIDE}
    ldrh r0, [r4]
    lsls r0, r0, #20
    lsrs r0, r0, #20
    ldr r1, ={TILE}
    cmp r0, r1
    beq chosen
    bl {counter}
    cmp r0, #0
    beq usual
    ldr r0, ={CELL}
    bl {takeoff}
    b chosen
usual:
    ldr r4, ={CELL}
chosen:
    adds r0, r4, #0
    pop {{r4, pc}}
""")
# r1 = place, r0 = 0 saved, 1 failed. Draw it, every frame while it shows.
drawicon = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r7, r1, #0
    movs r6, #1
    cmp r0, #0
    bne red
    // a set that is ours already, or one filled with a single colour
    ldr r5, =0x5000040
    movs r6, #2
search:
    ldr r1, ={ink}
    bl sameset
    beq ready
    ldrh r3, [r5]
    movs r2, #30
uniform:
    ldrh r1, [r5, r2]
    cmp r1, r3
    bne nextbank
    subs r2, #2
    bne uniform
    ldr r1, ={ink}
    movs r2, #30
take:
    ldrh r3, [r1, r2]
    strh r3, [r5, r2]
    subs r2, #2
    bne take
    b ready
nextbank:
    adds r5, #32
    adds r6, #1
    cmp r6, #16
    bne search
    movs r6, #1
    ldr r0, =0x500003c
    ldr r1, =0x32a6432c
    str r1, [r0]
    ldr r0, ={quill_tiles+384}
    b paint
ready:
    ldr r0, ={quill_tiles}
    b paint
red:
    ldr r0, ={quill_tiles+768}
paint:
    ldr r1, ={VRAM_HUD+32*TILE}
    movs r2, #96
copy:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne copy
    lsls r6, r6, #12
    ldr r0, ={TILE}
    adds r6, r6, r0
    adds r0, r7, #0
    movs r2, #0
cell:
    strh r6, [r0]
    adds r0, #2
    adds r6, #1
    adds r2, #1
    movs r3, #3
    tst r2, r3
    bne cell
    adds r0, #56
    cmp r2, #12
    bne cell
    pop {{r4, r5, r6, r7, pc}}
sameset:
    movs r2, #30
same:
    ldrh r3, [r5, r2]
    ldrh r4, [r1, r2]
    cmp r3, r4
    bne differ
    subs r2, #2
    bne same
differ:
    bx lr
""")
# Every frame while playing. Shows the quill as long as QUILL_TIME runs: on the HUD
# layer, or as a small sprite when that place is taken.
drawsave = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldr r0, ={QUILL_TIME}
    ldrb r1, [r0]
    cmp r1, #0
    bne live
    b out
live:
    subs r1, #1
    strb r1, [r0]
    cmp r1, #0
    bne show
    ldr r0, ={REG_BG0CNT}
    ldrh r0, [r0]
    ldr r1, =0x1d0c
    cmp r0, r1
    bne leave
    bl {eraseicon}
leave:
    b out
show:
    bl {place}
    adds r7, r0, #0
    bl {corner}
    cmp r0, #0
    beq sprite
    ldr r0, ={QUILL_RED}
    ldrb r0, [r0]
    adds r1, r7, #0
    bl {drawicon}
    b out
sprite:
    // Pick a high tile range beyond the currently visible objects.
    ldr r0, ={SPRITE_LIST}
    ldr r7, [r0]
    adds r0, r7, #0
    movs r1, #128
    // Mark occupied groups of four 32-byte tiles in the top 128 tiles.
    movs r5, #0
check:
    ldrh r2, [r0]
    lsrs r2, r2, #8
    movs r3, #3
    ands r3, r2
    cmp r3, #2
    beq next
    ldrh r3, [r0, #4]
    lsls r3, r3, #22
    lsrs r3, r3, #22
    ldr r4, =768
    cmp r3, r4
    blo next
    lsrs r4, r2, #6
    lsls r4, r4, #2
    ldrh r6, [r0, #2]
    lsrs r6, r6, #14
    adds r4, r4, r6
    ldr r6, ={sizes}
    ldrb r4, [r6, r4]
    lsls r2, r2, #26
    bpl fourbit
    lsls r4, r4, #1
fourbit:
    adds r4, r4, r3
    subs r4, #1
    ldr r6, =896
    subs r4, r4, r6
    bmi next
    subs r3, r3, r6
    bpl inside
    movs r3, #0
inside:
    lsrs r3, r3, #2
    lsrs r4, r4, #2
    movs r2, #1
    lsls r2, r3
mark:
    orrs r5, r2
    lsls r2, r2, #1
    adds r3, #1
    cmp r3, r4
    bls mark
next:
    adds r0, #8
    subs r1, #1
    bne check
fallback:
    ldr r6, =932
    lsrs r5, r5, #9
    movs r0, #1
findsmall:
    tst r5, r0
    beq quill
    adds r6, #4
    lsrs r5, r5, #1
    ldr r1, =1020
    cmp r6, r1
    blo findsmall
quill:
    ldr r0, ={small}
    ldr r2, ={QUILL_RED}
    ldrb r2, [r2]
    lsls r2, r2, #7
    adds r0, r0, r2
    movs r2, #32
    ldr r4, =0x40dc0004
    ldr r5, =0x3000
tiles:
    adds r5, r5, r6
    lsls r6, r6, #5
    ldr r1, ={VRAM_SPRITES}
    adds r1, r1, r6
copy:
    ldm r0!, {{r3}}
    stm r1!, {{r3}}
    subs r2, #1
    bne copy
    // Priority zero and OAM index zero. Relocate the displaced object.
    movs r6, #2
buffer:
    ldr r0, [r7]
    cmp r0, r4
    beq put
    lsls r1, r0, #22
    lsrs r1, r1, #30
    cmp r1, #2
    beq put
    adds r1, r7, #0
    movs r2, #127
seek:
    adds r1, #8
    ldrh r3, [r1]
    lsls r3, r3, #22
    lsrs r3, r3, #30
    cmp r3, #2
    beq move
    subs r2, #1
    bne seek
move:
    str r0, [r1]
    ldrh r0, [r7, #4]
    strh r0, [r1, #4]
put:
    str r4, [r7]
    strh r5, [r7, #4]
    ldr r0, =1024
    adds r7, r7, r0
    subs r6, #1
    bne buffer
out:
    pop {{r4, r5, r6, r7, pc}}
""")
swap_area()
