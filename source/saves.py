# Save format, backpack 2 copies, numbered saves and one autosave per hero.
# RAM: 78c3 level latch, 78c4 Auto Save page open, 78c5 continue request,
# 78c6 icon timer, 78c7 stable frames, 78c8 countdown, 78cc map+1
# 78d0 NEWEST_KIND  newest save for Continue: 0 none, 1 autosave, 2 manual
# 78d1 NEWEST_PLACE its autosave place 0..8 or slot 0..71 (manual)
# 78d2 PICKED       autosave place of the selected hero
# 78d3 QUESTION     open question: 1 restore stash, 2 stash changed, 3 damaged bag,
#                   4 the other player has another game
# 78d4 BAG_ACCEPTED the damaged bag was accepted
# 78d5 RED          the last autosave failed
# 78d6 NEWEST_HERO, 78d7 NEWEST_LEVEL, 78d8..7907 TEXT
NEWEST_KIND, NEWEST_PLACE, PICKED, QUESTION, BAG_ACCEPTED, RED, NEWEST_HERO, NEWEST_LEVEL, TEXT = (
    range(9)
)
# SRAM, all numbers little endian:
# 2000+64s  bag 2 of slot s: 32 items, 173, 90, 0, 0, then TAIL
# 3200+48s  second copy: 32 items, TAIL
#   TAIL = hash of the hero record, save number, stash hash, checksum
# 4010      last save number and its complement
# 4020+4h   number of the last save where hero h changed the stash (8 as below)
# 4800      1.6.1 autosave pointer, 0 once moved
# 5200+384h autosaves of hero h, two banks of 192 bytes. Place 8 is for the Sam
#   made in Bonus Maps, 6 for the one who joins Frodo's campaign. Each bank:
#   112 record, 32 items, save number, stash hash, checksum, 165 when complete
# 6000      stash as of the newest manual save: 360 items, number, checksum, 165
# 6200      safety copy: the first 64 bytes of the save (unlocks, language, stash
#   page 1), 325 bytes from 4100 (the other stash pages and their mark), then
#   6388 save number, 638c checksum, 6390 165 when complete
# 6391      165 while the stash is being written
SAFETY_NUMBER, SAFETY_CHECKSUM = SAFETY_COPY + 392, SAFETY_COPY + 396
SAFETY_COMPLETE, STASH_BUSY = SAFETY_COPY + 400, SAFETY_COPY + 401
swap_area()
# copy r2 bytes from r1 to r0
copy = add("""
loop:
    subs r2, #1
    ldrb r3, [r1, r2]
    strb r3, [r0, r2]
    bne loop
    bx lr
""")
# r0 = zero if r2 bytes at r0 and r1 match
differ = add("""
    push {r4, lr}
loop:
    subs r2, #1
    bmi same
    ldrb r3, [r1, r2]
    ldrb r4, [r0, r2]
    cmp r3, r4
    beq loop
    movs r0, #1
    pop {r4, pc}
same:
    movs r0, #0
    pop {r4, pc}
""")
# r0 = address: read a number from the save. It only gives single bytes.
readw = add("""
    ldrb r1, [r0, #3]
    lsls r1, r1, #8
    ldrb r2, [r0, #2]
    orrs r1, r2
    lsls r1, r1, #8
    ldrb r2, [r0, #1]
    orrs r1, r2
    lsls r1, r1, #8
    ldrb r2, [r0]
    orrs r1, r2
    adds r0, r1, #0
    bx lr
""")
# r0 = address, r1 = number
writew = add("""
    strb r1, [r0]
    lsrs r1, r1, #8
    strb r1, [r0, #1]
    lsrs r1, r1, #8
    strb r1, [r0, #2]
    lsrs r1, r1, #8
    strb r1, [r0, #3]
    bx lr
""")
# r0 = record -> its autosave place: the hero, or 8 for a Sam made in Bonus Maps.
# The game marks him with bit 2 of byte 90. Only changes r1.
placeof = add("""
    adds r0, #90
    ldrb r1, [r0]
    ldrb r0, [r0, #11]
    lsrs r0, r0, #4
    cmp r0, #6
    bne done
    lsls r1, r1, #29
    bpl done
    movs r0, #8
done:
    bx lr
""")
# Stash hash: page 1 lives in the shared header, pages 2 to 10 at 4100.
stashram = add(f"""
    push {{lr}}
    ldr r0, ={STASH_FIRST_PAGE}
    movs r1, #36
    movs r2, #1
    bl {digest}
    adds r2, r0, #0
    ldr r0, ={STASH_PAGES}
    ldr r1, =324
    bl {digest}
    pop {{pc}}
""")
# The same for the stash in the save.
stashsaved = add(f"""
    push {{lr}}
    sub sp, #64
    movs r0, #0
    movs r1, #8
    mov r2, sp
    bl {game.read_blocks}
    add r0, sp, #8
    movs r1, #36
    movs r2, #1
    bl {digest}
    adds r2, r0, #0
    ldr r0, ={SAVE_STASH_PAGES}
    ldr r1, =324
    bl {digest}
    add sp, #64
    pop {{pc}}
""")
# --- backpack 2 copies. r0 = slot 0..71, r1 = 0/1, r2 = 48 byte buffer
bagread = add(f"""
    push {{r4, r5, lr}}
    adds r4, r2, #0
    cmp r1, #0
    bne second
    lsls r5, r0, #6
    ldr r0, ={BAG_COPY_1}
    adds r5, r5, r0
    adds r0, r4, #0
    adds r1, r5, #0
    movs r2, #32
    bl {copy}
    adds r0, r4, #0
    adds r0, #32
    adds r1, r5, #0
    adds r1, #36
    movs r2, #16
    bl {copy}
    pop {{r4, r5, pc}}
second:
    movs r1, #48
    muls r1, r0
    ldr r0, ={BAG_COPY_2}
    adds r1, r1, r0
    adds r0, r4, #0
    movs r2, #48
    bl {copy}
    pop {{r4, r5, pc}}
""")
# r0 = slot 0..71, r1 = 0/1, r2 = 48 byte buffer
bagwrite = add(f"""
    push {{r4, r5, lr}}
    adds r4, r2, #0
    cmp r1, #0
    bne second
    lsls r5, r0, #6
    ldr r0, ={BAG_COPY_1}
    adds r5, r5, r0
    adds r0, r5, #0
    adds r1, r4, #0
    movs r2, #32
    bl {copy}
    adds r0, r5, #0
    adds r0, #36
    adds r1, r4, #0
    adds r1, #32
    movs r2, #16
    bl {copy}
    adds r5, #32
    movs r0, #173
    strb r0, [r5]
    movs r0, #90
    strb r0, [r5, #1]
    movs r0, #0
    strb r0, [r5, #2]
    strb r0, [r5, #3]
    pop {{r4, r5, pc}}
second:
    movs r1, #48
    muls r0, r1
    ldr r1, ={BAG_COPY_2}
    adds r0, r0, r1
    adds r1, r4, #0
    movs r2, #48
    bl {copy}
    pop {{r4, r5, pc}}
""")
# r0 = save number of the buffer at r0, zero if its checksum is wrong
bagcheck = add(f"""
    push {{r4, lr}}
    adds r4, r0, #0
    movs r1, #44
    movs r2, #1
    bl {digest}
    ldr r1, [r4, #44]
    cmp r0, r1
    bne bad
    ldr r0, [r4, #36]
    pop {{r4, pc}}
bad:
    movs r0, #0
    pop {{r4, pc}}
""")
# Pick the copy that is intact and belongs to this exact hero record.
# r0 = slot, r1 = record, r2 = buffer. Returns 0 checked, 1 older save
# without a checksum, 2 no backpack 2 in this save, 3 damaged.
bagpick = add(f"""
    push {{r4, r5, r6, r7, lr}}
    adds r4, r0, #0
    adds r5, r2, #0
    adds r0, r1, #0
    movs r1, #112
    movs r2, #1
    bl {digest}
    adds r6, r0, #0
    movs r7, #0
try:
    adds r0, r4, #0
    adds r1, r7, #0
    adds r2, r5, #0
    bl {bagread}
    adds r0, r5, #0
    bl {bagcheck}
    cmp r0, #0
    beq no
    ldr r0, [r5, #32]
    cmp r0, r6
    beq good
no:
    adds r7, #1
    cmp r7, #2
    blo try
    lsls r1, r4, #6
    ldr r0, ={BAG_COPY_1}
    adds r1, r1, r0
    adds r0, r5, #0
    movs r3, #32
    ldrb r6, [r1, r3]
    adds r3, #1
    ldrb r7, [r1, r3]
    movs r2, #32
    bl {copy}
    movs r0, #0
    str r0, [r5, #32]
    str r0, [r5, #36]
    str r0, [r5, #40]
    cmp r6, #173
    bne nomark
    cmp r7, #255
    bne damaged
    movs r0, #1
    pop {{r4, r5, r6, r7, pc}}
nomark:
    cmp r6, r7
    bne damaged
    cmp r6, #0
    beq empty
    cmp r6, #255
    bne damaged
empty:
    mvns r0, r0
    movs r1, #8
fill:
    stm r5!, {{r0}}
    subs r1, #1
    bne fill
    movs r0, #2
    pop {{r4, r5, r6, r7, pc}}
damaged:
    movs r0, #3
    pop {{r4, r5, r6, r7, pc}}
good:
    movs r0, #0
    pop {{r4, r5, r6, r7, pc}}
""")
# --- autosave banks. r0 = bank address -> save number, zero if incomplete
banknumber = add(f"""
    push {{r4, lr}}
    adds r4, r0, #0
    adds r0, #156
    ldrb r0, [r0]
    cmp r0, #165
    bne bad
    adds r0, r4, #0
    movs r1, #152
    movs r2, #1
    bl {digest}
    push {{r0}}
    adds r0, r4, #0
    adds r0, #152
    bl {readw}
    pop {{r1}}
    cmp r0, r1
    bne bad
    adds r0, r4, #0
    adds r0, #144
    bl {readw}
    pop {{r4, pc}}
bad:
    movs r0, #0
    pop {{r4, pc}}
""")
# r0 = autosave place -> r0 = newest complete bank or zero, r1 = its number, r2 = the other bank
bankof = add(f"""
    push {{r4, r5, r6, lr}}
    movs r1, #192
    lsls r1, r1, #1
    muls r0, r1
    ldr r4, ={AUTOSAVES}
    adds r4, r4, r0
    adds r5, r4, #0
    adds r5, #192
    adds r0, r4, #0
    bl {banknumber}
    adds r6, r0, #0
    adds r0, r5, #0
    bl {banknumber}
    cmp r0, r6
    bhi newer
    adds r0, r4, #0
    adds r1, r6, #0
    adds r2, r5, #0
    b have
newer:
    adds r1, r0, #0
    adds r0, r5, #0
    adds r2, r4, #0
have:
    cmp r1, #0
    bne done
    adds r2, r4, #0
    movs r0, #0
done:
    pop {{r4, r5, r6, pc}}
""")
# --- save numbers
highest = add(f"""
    push {{r4, r5, r6, lr}}
    sub sp, #48
    movs r4, #0
    movs r5, #0
heroes:
    adds r0, r5, #0
    bl {bankof}
    cmp r1, r4
    bls lower
    adds r4, r1, #0
lower:
    adds r5, #1
    cmp r5, #9
    blo heroes
    movs r5, #0
slots:
    movs r6, #0
both:
    adds r0, r5, #0
    adds r1, r6, #0
    mov r2, sp
    bl {bagread}
    mov r0, sp
    bl {bagcheck}
    cmp r0, r4
    bls under
    adds r4, r0, #0
under:
    adds r6, #1
    cmp r6, #2
    blo both
    adds r5, #1
    cmp r5, #72
    blo slots
    adds r0, r4, #0
    add sp, #48
    pop {{r4, r5, r6, pc}}
""")
# -> a new save number. Count again when the last one is damaged.
nextnumber = add(f"""
    push {{r4, r5, lr}}
    ldr r5, ={SAVE_NUMBER}
    adds r0, r5, #0
    bl {readw}
    adds r4, r0, #0
    adds r0, r5, #4
    bl {readw}
    mvns r0, r0
    cmp r0, r4
    beq known
    bl {highest}
    adds r4, r0, #0
known:
    adds r4, #1
    adds r0, r5, #0
    adds r1, r4, #0
    bl {writew}
    adds r0, r5, #4
    mvns r1, r4
    bl {writew}
    adds r0, r4, #0
    pop {{r4, r5, pc}}
""")
# r0 = hero, r1 = save number: remember who changed the stash, if anyone did.
# Written before the stash itself, so a power cut in between still warns.
stashnote = add(f"""
    push {{r4, r5, r6, lr}}
    adds r4, r0, #0
    adds r5, r1, #0
    bl {stashsaved}
    adds r6, r0, #0
    bl {stashram}
    cmp r0, r6
    beq same
    push {{r0}}
    lsls r0, r4, #2
    ldr r1, ={STASH_CHANGES}
    adds r0, r0, r1
    adds r1, r5, #0
    bl {writew}
    pop {{r0}}
same:
    pop {{r4, r5, r6, pc}}
""")
# --- safety copy. The game trusts the first 64 bytes of the save blindly: when
# their checksum was wrong it took the save for a new one and erased every slot.
# Copy what is in the save now. The original is complete whenever this runs.
seal = add(f"""
    push {{r4, lr}}
    ldr r4, ={SAFETY_COMPLETE}
    movs r0, #0
    strb r0, [r4]
    ldr r0, ={SAFETY_COPY}
    ldr r1, ={SAVE}
    movs r2, #64
    bl {copy}
    ldr r0, ={SAFETY_COPY+64}
    ldr r1, ={SAVE_STASH_PAGES}
    ldr r2, =325
    bl {copy}
    ldr r0, ={SAVE_NUMBER}
    bl {readw}
    adds r1, r0, #0
    ldr r0, ={SAFETY_NUMBER}
    bl {writew}
    ldr r0, ={SAFETY_COPY}
    ldr r1, =396
    movs r2, #1
    bl {digest}
    adds r1, r0, #0
    ldr r0, ={SAFETY_CHECKSUM}
    bl {writew}
    movs r0, #165
    strb r0, [r4]
    pop {{r4, pc}}
""")
# -> 1 when the copy is complete and intact
sealed = add(f"""
    push {{r4, lr}}
    ldr r0, ={SAFETY_COMPLETE}
    ldrb r0, [r0]
    cmp r0, #165
    bne no
    ldr r0, ={SAFETY_COPY}
    ldr r1, =396
    movs r2, #1
    bl {digest}
    adds r4, r0, #0
    ldr r0, ={SAFETY_CHECKSUM}
    bl {readw}
    cmp r0, r4
    bne no
    movs r0, #1
    pop {{r4, pc}}
no:
    movs r0, #0
    pop {{r4, pc}}
""")
# Put the first 64 bytes, or the stash pages, back from the copy.
mendhead = add(f"""
    push {{lr}}
    ldr r0, ={SAVE}
    ldr r1, ={SAFETY_COPY}
    movs r2, #64
    bl {copy}
    pop {{pc}}
""")
# The stash pages.
mendpages = add(f"""
    push {{lr}}
    ldr r0, ={SAVE_STASH_PAGES}
    ldr r1, ={SAFETY_COPY+64}
    ldr r2, =325
    bl {copy}
    pop {{pc}}
""")
# -> 1 when there are heroes, but this version never saved here: a save of the
# original game or of another version of it. Only reads.
foreign = add(f"""
    push {{r4, r5, lr}}
    sub sp, #112
    ldr r0, ={SAVE_NUMBER+4}
    bl {readw}
    mvns r4, r0
    ldr r0, ={SAVE_NUMBER}
    bl {readw}
    cmp r0, r4
    beq no
    ldr r4, ={SAVE_SLOTS}
    movs r5, #72
slot:
    movs r1, #0
    movs r2, #111
unpack:
    movs r0, #7
    eors r0, r2
    ldrb r0, [r4, r0]
    orrs r1, r0
    mov r3, sp
    strb r0, [r3, r2]
    subs r2, #1
    bpl unpack
    // memory full of zeros would pass for a hero
    cmp r1, #0
    beq next
    mov r0, sp
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bls yes
next:
    adds r4, #112
    subs r5, #1
    bne slot
no:
    movs r0, #0
    b out
yes:
    movs r0, #1
out:
    add sp, #112
    pop {{r4, r5, pc}}
""")
# Start of the game, in place of its own check. Repair first, then check.
# Returns 1 when the first 64 bytes are fine. With a save of another version it
# only looks: nothing is written before the player said yes, see warning.py.
mend = add(f"""
    push {{r4, r5, lr}}
    bl {foreign}
    ldr r1, ={OLD_SAVE}
    strb r0, [r1]
    cmp r0, #0
    beq known
    bl {game.check_head}
    pop {{r4, r5, pc}}
known:
    bl {sealed}
    adds r5, r0, #0
    beq check
    ldr r4, ={STASH_BUSY}
    ldrb r0, [r4]
    cmp r0, #165
    bne notbusy
    // The power went while the stash was being written. Take both parts back to
    // the last complete save.
    bl {mendhead}
    bl {mendpages}
    movs r0, #0
    strb r0, [r4]
    b check
notbusy:
    bl {game.check_head}
    lsls r0, r0, #24
    bne headfine
    bl {mendhead}
headfine:
    // The stash pages have no checksum of their own. They may only differ from the
    // copy when something was saved after it.
    ldr r0, ={SAVE_NUMBER+4}
    bl {readw}
    mvns r4, r0
    ldr r0, ={SAVE_NUMBER}
    bl {readw}
    cmp r0, r4
    bne check
    ldr r0, ={SAFETY_NUMBER}
    bl {readw}
    cmp r0, r4
    bne check
    bl {mendpages}
check:
    bl {game.check_head}
    lsls r4, r0, #24
    beq done
    // Bring the copy up to date if it is missing or older.
    cmp r5, #0
    beq renew
    ldr r0, ={SAVE}
    ldr r1, ={SAFETY_COPY}
    movs r2, #64
    bl {differ}
    cmp r0, #0
    bne renew
    ldr r0, ={SAVE_STASH_PAGES}
    ldr r1, ={SAFETY_COPY+64}
    ldr r2, =325
    bl {differ}
    cmp r0, #0
    beq done
renew:
    bl {seal}
done:
    lsrs r0, r4, #24
    pop {{r4, r5, pc}}
""")
# The check at the start of the game.
call(0x3CC32, mend)
# Nothing to repair from: start those 64 bytes afresh, but keep the heroes. The
# game's own reset runs into the first four slots, and then emptied all 72.
patch_one(0x3CEF4, "movs r1, #8")
# Only blank memory full of zeros needs work, as it would pass for a hero.
keepslots = add(f"""
    push {{r4, r5, lr}}
    ldr r0, ={SAVE_PAGE}
    movs r1, #0
    str r1, [r0]
    ldr r0, ={OLD_SAVE}
    ldrb r0, [r0]
    cmp r0, #0
    bne out
    ldr r4, ={SAVE_SLOTS}
    movs r5, #72
slot:
    movs r1, #0
    movs r2, #112
look:
    subs r2, #1
    ldrb r0, [r4, r2]
    orrs r1, r0
    cmp r2, #0
    bne look
    cmp r1, #0
    bne next
    movs r1, #255
    movs r2, #112
fill:
    subs r2, #1
    strb r1, [r4, r2]
    bne fill
next:
    adds r4, #112
    subs r5, #1
    bne slot
    bl {seal}
out:
    pop {{r4, r5, pc}}
""")
# Where it emptied the slots.
call(0x3CC42, keepslots)
# The fresh 64 bytes: keep them in memory only while the warning shows.
hook(
    0x3CEF8,
    f"""
    ldr r3, ={OLD_SAVE}
    ldrb r3, [r3]
    cmp r3, #0
    beq write
    bx lr
write:
    push {{lr}}
    bl {game.write_blocks}
    pop {{pc}}
""",
)
# Whenever the game writes its 64 bytes, renew the copy. It used to skip the
# writing when the checksum stayed the same, as after swapping two stash items.
patch_one(0x3CD96, "b 0x3cda0")
# Write them, then the copy. This also ends the writing of the stash.
headwrite = add(f"""
    push {{lr}}
    bl {game.write_blocks}
    ldr r0, ={STASH_BUSY}
    movs r1, #0
    strb r1, [r0]
    bl {seal}
    pop {{pc}}
""")
call(0x3CDA6, headwrite)
# Write the stash: its pages, then the 64 bytes with page 1.
stashwrite = add(f"""
    push {{lr}}
    ldr r0, ={STASH_BUSY}
    movs r1, #165
    strb r1, [r0]
    bl {savepages}
    bl {game.write_head}
    pop {{pc}}
""")
# --- manual saves. r0 = record in RAM, r1 = slot on this page.
# Order: second bag copy, hero, first bag copy. Whatever moment the power
# goes, the hero record that is there has a bag copy that belongs to it.
manual = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #52
    str r1, [sp, #48]
    adds r4, r0, #0
    ldr r5, ={SAVE_PAGE}
    ldr r5, [r5]
    lsls r5, r5, #2
    adds r5, r5, r1
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bhi erase
    bl {nextnumber}
    adds r6, r0, #0
    adds r0, r4, #0
    bl {placeof}
    adds r1, r6, #0
    bl {stashnote}
    adds r7, r0, #0
    bl {stashwrite}
    mov r0, sp
    ldr r1, ={OTHER_BAG}
    movs r2, #32
    bl {copy}
    adds r0, r4, #0
    movs r1, #112
    movs r2, #1
    bl {digest}
    str r0, [sp, #32]
    str r6, [sp, #36]
    str r7, [sp, #40]
    mov r0, sp
    movs r1, #44
    movs r2, #1
    bl {digest}
    str r0, [sp, #44]
    adds r0, r5, #0
    movs r1, #1
    mov r2, sp
    bl {bagwrite}
    adds r0, r4, #0
    ldr r1, [sp, #48]
    bl {game.write_slot}
    adds r0, r5, #0
    movs r1, #0
    mov r2, sp
    bl {bagwrite}
    // Keep the stash as it is now for this save.
    ldr r5, ={STASH_BACKUP}
    ldr r7, ={STASH_BACKUP+368}
    movs r0, #0
    strb r0, [r7]
    adds r0, r5, #0
    ldr r1, ={STASH_FIRST_PAGE}
    movs r2, #36
    bl {copy}
    adds r0, r5, #0
    adds r0, #36
    ldr r1, ={STASH_PAGES}
    ldr r2, =324
    bl {copy}
    ldr r0, ={STASH_BACKUP+360}
    adds r1, r6, #0
    bl {writew}
    adds r0, r5, #0
    ldr r1, =364
    movs r2, #1
    bl {digest}
    adds r1, r0, #0
    ldr r0, ={STASH_BACKUP+364}
    bl {writew}
    movs r0, #165
    strb r0, [r7]
    b done
erase:
    adds r0, r4, #0
    ldr r1, [sp, #48]
    bl {game.write_slot}
    mov r0, sp
    movs r1, #0
    movs r2, #12
zero:
    stm r0!, {{r1}}
    subs r2, #1
    bne zero
    adds r0, r5, #0
    movs r1, #1
    mov r2, sp
    bl {bagwrite}
    adds r0, r5, #0
    movs r1, #0
    mov r2, sp
    bl {bagwrite}
    lsls r0, r5, #6
    ldr r1, ={BAG_COPY_1+32}
    adds r0, r0, r1
    movs r1, #0
    strb r1, [r0]
    strb r1, [r0, #1]
done:
    add sp, #52
    pop {{r4, r5, r6, r7, pc}}
""")
# A hero is saved, a new one is made, or a save is deleted.
for a in (0x30F7C, 0x3105E):
    call(a, manual)
# --- autosave. Two banks per hero; the older one is replaced and only
# counts once its last byte is written. Returns 1 when verified.
saveauto = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #160
    mov r0, sp
    ldr r1, ={LEVEL}
    ldr r1, [r1]
    bl {game.pack_hero}
    mov r0, sp
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bhi failed
    add r0, sp, #112
    ldr r1, ={OTHER_BAG}
    movs r2, #32
    bl {copy}
    mov r0, sp
    bl {placeof}
    adds r4, r0, #0
    bl {bankof}
    adds r5, r2, #0
    bl {nextnumber}
    str r0, [sp, #144]
    adds r1, r0, #0
    adds r0, r4, #0
    bl {stashnote}
    str r0, [sp, #148]
    mov r0, sp
    movs r1, #152
    movs r2, #1
    bl {digest}
    str r0, [sp, #152]
    adds r6, r5, #0
    adds r6, #156
    movs r0, #0
    strb r0, [r6]
    ldrb r0, [r6]
    cmp r0, #0
    bne failed
    adds r0, r5, #0
    mov r1, sp
    movs r2, #156
    bl {copy}
    adds r0, r5, #0
    mov r1, sp
    movs r2, #156
    bl {differ}
    cmp r0, #0
    bne failed
    bl {stashwrite}
    movs r0, #165
    strb r0, [r6]
    ldrb r0, [r6]
    cmp r0, #165
    bne failed
    movs r4, #0
    movs r0, #1
    b show
failed:
    movs r4, #1
    movs r0, #0
show:
    ldr r1, ={SAVE_STATE+RED}
    strb r4, [r1]
    ldr r1, ={QUILL_TIME}
    movs r2, #60
    strb r2, [r1]
    add sp, #160
    pop {{r4, r5, r6, r7, pc}}
""")
# --- Move a 1.6.1 autosave into its hero's bank, once.
location = add("""
    movs r1, #1
    ands r0, r1
    lsls r1, r0, #3
    ldr r2, =0xe004808
    adds r1, r1, r2
    lsls r0, r0, #5
    ldr r2, =0xa00
    adds r0, r0, r2
    bx lr
""")
# r0 = old bank, r1 = 144 byte buffer -> 1 if it is a good save
oldvalid = add(f"""
    push {{r4, r5, r6, lr}}
    adds r6, r1, #0
    bl {location}
    adds r5, r1, #0
    movs r1, #18
    adds r2, r6, #0
    bl {game.read_blocks}
    adds r0, r6, #0
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bhi fail
    ldrb r0, [r5]
    cmp r0, #255
    beq ok
    cmp r0, #165
    bne fail
    adds r0, r6, #0
    movs r1, #144
    movs r2, #1
    bl {digest}
    adds r4, r0, #0
    adds r0, r5, #1
    bl {readw}
    cmp r0, r4
    bne fail
ok:
    movs r0, #1
    pop {{r4, r5, r6, pc}}
fail:
    movs r0, #0
    pop {{r4, r5, r6, pc}}
""")
# Runs at the title screen. Does nothing once that is done.
migrate = add(f"""
    push {{r4, r5, r6, lr}}
    sub sp, #160
    ldr r6, ={OLD_AUTOSAVE}
    ldrb r4, [r6]
    subs r4, #112
    cmp r4, #1
    bhi done
    adds r0, r4, #0
    mov r1, sp
    bl {oldvalid}
    cmp r0, #0
    bne found
    movs r0, #1
    eors r0, r4
    mov r1, sp
    bl {oldvalid}
    cmp r0, #0
    beq done
found:
    mov r0, sp
    bl {placeof}
    bl {bankof}
    adds r5, r2, #0
    bl {nextnumber}
    str r0, [sp, #144]
    bl {stashsaved}
    str r0, [sp, #148]
    mov r0, sp
    movs r1, #152
    movs r2, #1
    bl {digest}
    str r0, [sp, #152]
    adds r0, r5, #0
    adds r0, #156
    movs r1, #0
    strb r1, [r0]
    adds r0, r5, #0
    mov r1, sp
    movs r2, #156
    bl {copy}
    adds r4, r5, #0
    adds r4, #156
    movs r1, #165
    strb r1, [r4]
    adds r0, r5, #0
    bl {banknumber}
    cmp r0, #0
    beq done
    movs r0, #0
    strb r0, [r6]
done:
    add sp, #160
    pop {{r4, r5, r6, pc}}
""")
# --- which heroes the game itself lets you load into the campaign: not
# Smeagol, and Sam only in his four levels and without the Bonus Maps mark
# r0 = record -> 1 or 0
loadable = add(f"""
    push {{r4, lr}}
    adds r4, r0, #0
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bhi no
    adds r4, #90
    ldrb r1, [r4]
    lsls r1, r1, #29
    bmi no
    adds r4, #11
    ldrb r1, [r4]
    lsrs r1, r1, #4
    cmp r1, #7
    beq no
    cmp r1, #6
    bne yes
    cmp r0, #9
    beq yes
    subs r0, #4
    cmp r0, #2
    bhi no
yes:
    movs r0, #1
    pop {{r4, pc}}
no:
    movs r0, #0
    pop {{r4, pc}}
""")
# --- find the newest save for Continue
newest = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #160
    ldr r7, ={SAVE_STATE}
    movs r0, #0
    strb r0, [r7, #{NEWEST_KIND}]
    strb r0, [r7, #{QUESTION}]
    strb r0, [r7, #{BAG_ACCEPTED}]
    movs r4, #0
    movs r5, #0
heroes:
    adds r0, r5, #0
    bl {bankof}
    cmp r1, r4
    bls nohero
    adds r6, r1, #0
    adds r1, r0, #0
    mov r0, sp
    movs r2, #112
    bl {copy}
    mov r0, sp
    bl {loadable}
    cmp r0, #0
    beq nohero
    movs r0, #1
    bl note
nohero:
    adds r5, #1
    cmp r5, #9
    blo heroes
    movs r5, #0
slots:
    // Quick look at both numbers first. Most slots are empty or older.
    lsls r0, r5, #6
    ldr r1, ={BAG_COPY_1+40}
    adds r0, r0, r1
    bl {readw}
    adds r6, r0, #1
    movs r0, #48
    muls r0, r5
    ldr r1, ={BAG_COPY_2+36}
    adds r0, r0, r1
    bl {readw}
    adds r0, #1
    cmp r0, r6
    bls larger
    adds r6, r0, #0
larger:
    subs r6, #1
    cmp r6, r4
    ble noslot
    // The hero record, stored in reversed blocks of eight.
    movs r0, #112
    muls r0, r5
    ldr r1, ={SAVE_SLOTS}
    adds r1, r1, r0
    movs r2, #111
    mov r3, sp
unpack:
    movs r0, #7
    eors r0, r2
    ldrb r0, [r1, r0]
    strb r0, [r3, r2]
    subs r2, #1
    bpl unpack
    mov r0, sp
    bl {loadable}
    cmp r0, #0
    beq noslot
    adds r0, r5, #0
    mov r1, sp
    add r2, sp, #112
    bl {bagpick}
    cmp r0, #0
    bne noslot
    ldr r6, [sp, #148]
    cmp r6, r4
    bls noslot
    movs r0, #2
    bl note
noslot:
    adds r5, #1
    cmp r5, #72
    blo slots
    add sp, #160
    pop {{r4, r5, r6, r7, pc}}
note:
    adds r4, r6, #0
    strb r0, [r7, #{NEWEST_KIND}]
    strb r5, [r7, #{NEWEST_PLACE}]
    mov r1, sp
    adds r1, #92
    ldrb r0, [r1]
    adds r0, #1
    strb r0, [r7, #{NEWEST_LEVEL}]
    ldrb r0, [r1, #9]
    lsrs r0, r0, #4
    strb r0, [r7, #{NEWEST_HERO}]
    bx lr
""")
# Title screen.
startup = add(f"""
    push {{lr}}
    bl {migrate}
    bl {newest}
    pop {{pc}}
""")
# --- "Continue: Frodo, Level 9"
join = add(f"""
    ldr r3, ={SAVE_STATE+TEXT+47}
loop:
    ldrb r2, [r1]
    adds r1, #1
    strb r2, [r0]
    cmp r2, #0
    beq done
    cmp r0, r3
    bhs done
    adds r0, #1
    b loop
done:
    movs r2, #0
    strb r2, [r0]
    bx lr
""")
# -> the text for the menu
label = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={SAVE_STATE}
    ldrb r0, [r4, #{NEWEST_KIND}]
    cmp r0, #0
    bne known
    ldr r0, ={string("Continue")}
    pop {{r4, r5, pc}}
known:
    ldr r0, ={string("Continue: ")}
    bl {local_text}
    adds r1, r0, #0
    ldr r0, ={SAVE_STATE+TEXT}
    bl {join}
    adds r5, r0, #0
    ldrb r0, [r4, #{NEWEST_HERO}]
    adds r0, #19
    bl {game.text}
    adds r1, r0, #0
    adds r0, r5, #0
    bl {join}
    ldr r1, ={string(", ")}
    bl {join}
    adds r5, r0, #0
    ldr r0, =267
    bl {game.text}
    adds r1, r0, #0
    adds r0, r5, #0
    bl {join}
    ldrb r0, [r4, #{NEWEST_LEVEL}]
    bl {game.append_number}
    ldr r0, ={SAVE_STATE+TEXT}
    pop {{r4, r5, pc}}
""")
# --- checks before a save is loaded
# r0 = slot -> address of its record in RAM
record = add(f"""
    movs r1, #112
    muls r0, r1
    ldr r1, ={SLOT_RECORDS}
    adds r0, r0, r1
    bx lr
""")
# --- Deleting a save. The game clears the shared unlocks once the four slots
# it can see are empty, which was every slot it had. Look at all 72 instead.
wipe = add(f"""
    push {{r4, r5, lr}}
    sub sp, #112
    movs r4, #0
slots:
    movs r0, #112
    muls r0, r4
    ldr r1, ={SAVE_SLOTS}
    adds r1, r1, r0
    movs r2, #111
    mov r3, sp
unpack:
    movs r0, #7
    eors r0, r2
    ldrb r0, [r1, r0]
    strb r0, [r3, r2]
    subs r2, #1
    bpl unpack
    mov r0, sp
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bls keep
    adds r4, #1
    cmp r4, #72
    blo slots
    ldr r1, ={SAVE_HEAD}
    adds r2, r1, #0
    adds r2, #51
    movs r0, #0
    strb r0, [r2]
    str r0, [r1, #44]
keep:
    add sp, #112
    pop {{r4, r5, pc}}
""")
# Leave out the check of the four slots.
call(0x30FB4, wipe)
for a in range(0x30FB8, 0x30FC0, 2):
    patch_one(a, "mov r8, r8")
