"""The Load Game screen, which Bonus Maps uses too.

Checks before loading, putting the stash back, and the Auto Save pages.
"""

# r0 = number of the manual save the stash backup belongs to, zero if the
# backup is incomplete, r1 = its stash hash
backupof = add(f"""
    push {{r4, r5, lr}}
    ldr r4, ={STASH_BACKUP}
    ldr r0, ={STASH_BACKUP+368}
    ldrb r0, [r0]
    cmp r0, #165
    bne bad
    adds r0, r4, #0
    ldr r1, =364
    movs r2, #1
    bl {digest}
    adds r5, r0, #0
    ldr r0, ={STASH_BACKUP+364}
    bl {readw}
    cmp r0, r5
    bne bad
    adds r0, r4, #0
    movs r1, #180
    lsls r1, r1, #1
    movs r2, #1
    bl {digest}
    adds r5, r0, #0
    ldr r0, ={STASH_BACKUP+360}
    bl {readw}
    adds r1, r5, #0
    pop {{r4, r5, pc}}
bad:
    movs r0, #0
    pop {{r4, r5, pc}}
""")
# Returns 0 to load, or the question to ask first.
gate = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #48
    ldr r7, ={SCREEN_CURSOR}
    ldr r7, [r7]
    adds r0, r7, #0
    bl {record}
    adds r4, r0, #0
    ldr r0, ={AUTO_PAGE_OPEN}
    ldrb r0, [r0]
    cmp r0, #1
    bne slot
    movs r7, #0
    ldr r0, ={SAVE_STATE+PICKED}
    ldrb r0, [r0]
    bl {bankof}
    adds r5, r1, #0
    adds r0, #148
    bl {readw}
    adds r6, r0, #0
    b compare
slot:
    ldr r0, ={SAVE_PAGE}
    ldr r0, [r0]
    lsls r0, r0, #2
    adds r0, r0, r7
    adds r1, r4, #0
    mov r2, sp
    bl {bagpick}
    ldr r5, [sp, #36]
    ldr r6, [sp, #40]
    movs r7, #1
    cmp r0, #3
    bne compare
    ldr r1, ={SAVE_STATE+BAG_ACCEPTED}
    ldrb r1, [r1]
    cmp r1, #0
    beq done
compare:
    // Only a problem if this hero moved something in or out after this save.
    adds r0, r4, #0
    bl {placeof}
    lsls r0, r0, #2
    ldr r1, ={STASH_CHANGES}
    adds r0, r0, r1
    bl {readw}
    adds r1, r0, #1
    beq fine
    cmp r0, r5
    bls fine
    bl {stashram}
    cmp r0, r6
    beq fine
    adds r4, r0, #0
    cmp r7, #0
    beq warn
    cmp r5, #0
    beq warn
    // The backup belongs to the newest manual save only.
    bl {backupof}
    cmp r0, r5
    bne warn
    cmp r1, r4
    beq warn
    movs r0, #1
    b done
warn:
    movs r0, #2
    b done
fine:
    movs r0, #0
done:
    add sp, #48
    pop {{r4, r5, r6, r7, pc}}
""")
# Put the backup in place of the stash. The backup stays, so a power cut here
# only means being asked again. Numbering the change makes autosaves made in
# between ask too.
restore = add(f"""
    push {{r4, lr}}
    ldr r0, ={SCREEN_CURSOR}
    ldr r0, [r0]
    bl {record}
    bl {placeof}
    adds r4, r0, #0
    bl {nextnumber}
    adds r1, r0, #0
    lsls r0, r4, #2
    ldr r2, ={STASH_CHANGES}
    adds r0, r0, r2
    bl {writew}
    ldr r0, ={STASH_PAGES}
    ldr r1, ={STASH_BACKUP+36}
    ldr r2, =324
    bl {copy}
    ldr r0, ={STASH_FIRST_PAGE}
    ldr r1, ={STASH_BACKUP}
    movs r2, #36
    bl {copy}
    bl {stashwrite}
    pop {{r4, pc}}
""")
# --- load. Replaces both earlier loaders. r0 = record, r1 = player
loadhero = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #96
    adds r4, r0, #0
    adds r5, r1, #0
    bl {clear}
    ldr r7, ={AUTO_PAGE_OPEN}
    ldrb r0, [r7]
    cmp r0, #1
    bne slot
    movs r0, #0
    strb r0, [r7]
    // link play still needs the cursor, to send the hero from this place
    ldr r1, ={GAME_FLAGS}
    ldr r1, [r1]
    lsls r1, r1, #26
    bmi keep
    ldr r1, ={SCREEN_CURSOR}
    str r0, [r1]
keep:
    ldr r0, ={SAVE_STATE+PICKED}
    ldrb r0, [r0]
    bl {bankof}
    cmp r0, #0
    beq loaded
    adds r1, r0, #0
    adds r1, #112
    b items
slot:
    ldr r0, ={SAVE_PAGE}
    ldr r6, [r0]
    lsls r6, r6, #2
    ldr r0, ={SCREEN_CURSOR}
    ldr r0, [r0]
    adds r6, r6, r0
    adds r0, r6, #0
    adds r1, r4, #0
    mov r2, sp
    bl {bagpick}
    cmp r0, #2
    bhs loaded
    cmp r0, #0
    bne usebuffer
    // Rewrite whichever copy is not the same as the good one.
    movs r7, #0
mend:
    adds r0, r6, #0
    adds r1, r7, #0
    add r2, sp, #48
    bl {bagread}
    mov r0, sp
    add r1, sp, #48
    movs r2, #48
    bl {differ}
    cmp r0, #0
    beq intact
    adds r0, r6, #0
    adds r1, r7, #0
    mov r2, sp
    bl {bagwrite}
intact:
    adds r7, #1
    cmp r7, #2
    blo mend
usebuffer:
    mov r1, sp
items:
    ldr r0, ={OTHER_BAG}
    movs r2, #32
    bl {copy}
loaded:
    adds r0, r4, #0
    adds r1, r5, #0
    bl {game.unpack_hero}
    bl {loadpages}
    ldr r0, ={AUTOSAVE_TIMER}
    movs r1, #0
    str r1, [r0, #4]
    subs r0, #2
    strh r1, [r0]
    subs r0, #3
    strb r1, [r0]
    add sp, #96
    pop {{r4, r5, r6, r7, pc}}
""")
# Loading a hero from this screen.
call(0x314A8, loadhero)
call(0x314AE, 0x25FDC)
# r0 = 36 byte buffer, filled with the save number of each autosave place.
# Load Game leaves out Smeagol and the Sam of Bonus Maps: they have no campaign.
autolist = add(f"""
    push {{r4, r5, lr}}
    adds r5, r0, #0
    movs r4, #0
loop:
    adds r0, r4, #0
    bl {bankof}
    cmp r4, #7
    blo keep
    ldr r2, ={SCREEN_MODE}
    ldr r2, [r2]
    cmp r2, #0
    bne keep
    movs r1, #0
keep:
    lsls r2, r4, #2
    str r1, [r5, r2]
    adds r4, #1
    cmp r4, #9
    blo loop
    pop {{r4, r5, pc}}
""")
# --- Auto Save pages. They are the game's own save page with autosaves in the
# four places, newest first: page 0 left of manual page 1, the others left of that.
# r0 = page: put its autosaves in the four records in RAM. Returns how many
# autosaves there are in all.
autofill = add(f"""
    push {{r4, r5, r6, r7, lr}}
    sub sp, #40
    adds r7, r0, #0
    ldr r0, ={AUTO_PAGE}
    strb r7, [r0]
    mov r0, sp
    bl {autolist}
    movs r0, #0
    str r0, [sp, #36]
    movs r4, #0
place:
    // r5 = newest hero still in the list, r6 = its number
    movs r5, #0
    movs r6, #0
    movs r2, #0
    mov r3, sp
heroes:
    lsls r0, r2, #2
    ldr r0, [r3, r0]
    cmp r0, r6
    bls older
    adds r6, r0, #0
    adds r5, r2, #0
older:
    adds r2, #1
    cmp r2, #9
    blo heroes
    cmp r6, #0
    beq counted
    lsls r0, r5, #2
    movs r1, #0
    str r1, [r3, r0]
    ldr r0, [sp, #36]
    adds r0, #1
    str r0, [sp, #36]
counted:
    lsrs r0, r4, #2
    cmp r0, r7
    bne next
    movs r0, #3
    ands r0, r4
    bl {record}
    cmp r6, #0
    beq empty
    push {{r0}}
    adds r0, r5, #0
    bl {bankof}
    adds r1, r0, #0
    pop {{r0}}
    movs r2, #112
    bl {copy}
    b next
empty:
    bl {game.blank_record}
next:
    adds r4, #1
    cmp r4, #12
    blo place
    ldr r0, [sp, #36]
    add sp, #40
    pop {{r4, r5, r6, r7, pc}}
""")
# Bottom bar as on the other pages, with Back in place of Delete. The B
# button is drawn by bbutton, which looks for A shown and R hidden.
autobar = add(f"""
    push {{lr}}
    sub sp, #8
    {clearbox(1,0,16,30,4)}
    bl {game.draw_save_buttons}
    {clearbox(1,18,17,12,2)}
    ldr r0, ={BUTTON_R}
    ldr r0, [r0]
    adds r0, #232
    ldr r1, [r0]
    lsrs r1, r1, #1
    lsls r1, r1, #1
    str r1, [r0]
    movs r0, #3
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #0
    str r0, [sp]
    movs r0, #61
    movs r1, #176
    movs r2, #138
    ldr r3, ={string("Back")}
    bl {game.draw_text}
    add sp, #8
    pop {{pc}}
""")
# r0 = text: heading of the screen
page_title = add(f"""
    push {{r4, lr}}
    sub sp, #8
    adds r4, r0, #0
    {clearbox(1,0,0,30,2)}
    movs r0, #2
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    movs r1, #120
    movs r2, #3
    adds r3, r4, #0
    bl {game.draw_text}
    add sp, #8
    pop {{r4, pc}}
""")
# r0 = page, r1 = cursor
autoopen = add(f"""
    push {{r4, r5, r6, lr}}
    ldr r4, ={SCREEN_CURSOR}
    str r1, [r4]
    adds r6, r0, #0
    ldr r2, ={AUTO_PAGE_OPEN}
    movs r1, #1
    strb r1, [r2]
    bl {autofill}
    adds r5, r0, #0
    ldr r0, ={string("Auto Save")}
    bl {page_title}
    cmp r5, #4
    bls single
    // 1/2 or the like where the manual pages have theirs
    ldr r0, ={SAVE_STATE+TEXT}
    adds r5, #3
    lsrs r5, r5, #2
    lsls r5, r5, #16
    ldr r1, =0x302f31
    adds r1, r1, r5
    adds r1, r1, r6
    str r1, [r0]
    movs r0, #3
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    ldr r0, =418
    movs r1, #216
    movs r2, #3
    ldr r3, ={SAVE_STATE+TEXT}
    bl {game.draw_page_number}
single:
    movs r5, #0
cards:
    adds r0, r5, #0
    ldr r1, [r4]
    bl {game.draw_save_card}
    adds r0, r5, #0
    bl {game.draw_save_hero}
    adds r5, #1
    cmp r5, #4
    blo cards
    bl {autobar}
    pop {{r4, r5, r6, pc}}
""")
# r0 = cursor on manual page 1
manualopen = add(f"""
    push {{r4, r5, lr}}
    adds r5, r0, #0
    ldr r0, ={SCREEN_CURSOR}
    str r5, [r0]
    movs r1, #0
    ldr r0, ={AUTO_PAGE_OPEN}
    strb r1, [r0]
    ldr r0, ={SAVE_PAGE}
    str r1, [r0]
    movs r0, #13
    bl {game.text}
    bl {page_title}
    adds r0, r5, #0
    ldr r4, ={LOAD_SAVE_PAGE}
    bl {game.call_r4}
    bl {game.draw_save_buttons}
    pop {{r4, r5, pc}}
""")
# r0 = autosave place: page and cursor of that autosave, for Continue
autofind = add(f"""
    push {{r4, r5, r6, lr}}
    adds r6, r0, #0
    movs r5, #0
pages:
    adds r0, r5, #0
    bl {autofill}
    movs r4, #0
slots:
    adds r0, r4, #0
    bl {record}
    bl {placeof}
    cmp r0, r6
    bne no
    adds r0, r4, #0
    bl {record}
    bl {loadable}
    cmp r0, #0
    bne found
no:
    adds r4, #1
    cmp r4, #4
    blo slots
    adds r5, #1
    cmp r5, #3
    blo pages
    movs r4, #0
found:
    ldr r0, ={SCREEN_CURSOR}
    str r4, [r0]
    ldr r0, ={AUTO_PAGE_OPEN}
    movs r1, #1
    strb r1, [r0]
    pop {{r4, r5, r6, pc}}
""")
# --- questions, drawn over the key help at the bottom
asks = strings(
    [
        "Stash changed since this save.",
        "A  Restore stash    B  Keep stash    START  Cancel",
        "Stash changed since this save.",
        "A  Load anyway      B  Cancel",
        "Backpack 2 in this save is damaged.",
        "A  Load without it      B  Cancel",
        "The other player has a different game file.",
        "You both need the same .gba.      B  Back",
    ],
    52,
)
# r0 = question 1..4
ask = add(f"""
    push {{r4, r5, lr}}
    sub sp, #8
    ldr r1, ={SAVE_STATE+QUESTION}
    strb r0, [r1]
    subs r0, #1
    movs r4, #104
    muls r4, r0
    ldr r0, ={asks}
    adds r4, r4, r0
    {clearbox(1,0,16,30,4)}
    // No A and R buttons next to the text.
    ldr r0, ={BUTTON_A}
    movs r3, #2
hide:
    ldm r0!, {{r1}}
    adds r1, #232
    ldr r2, [r1]
    lsrs r2, r2, #1
    lsls r2, r2, #1
    str r2, [r1]
    subs r3, #1
    bne hide
    movs r0, #1
    movs r1, #0
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    movs r0, #31
    movs r1, #120
    movs r2, #134
    adds r3, r4, #0
    bl {game.draw_text}
    movs r0, #1
    movs r1, #3
    movs r2, #0
    bl {game.text_colour}
    movs r0, #1
    str r0, [sp]
    ldr r0, =340
    movs r1, #120
    movs r2, #145
    adds r3, r4, #0
    adds r3, #52
    bl {game.draw_text}
    movs r0, #3
    bl {game.play_sound}
    add sp, #8
    pop {{r4, r5, pc}}
""")
# --- link play: both choose a hero here (mode 2). Consoles with this game say hello every
# four turns. No hello for 90 turns, 3 seconds, means that the other player has
# the original or an older version. The two would soon disagree about what happens, so stop
# here. r0 = keys -> r0 = keys the game may see
WAIT_FOR_HELLO = 90
linkkeys = add(f"""
    push {{r4, r5, lr}}
    adds r4, r0, #0
    ldr r5, ={SAVE_STATE+QUESTION}
    ldrb r0, [r5]
    cmp r0, #4
    bne choose
    // A, B or START: the game's own message for going back, for both players
    movs r0, #11
    ands r0, r4
    beq nothing
    movs r0, #0
    strb r0, [r5]
    movs r0, #40
    movs r1, #0
    movs r2, #0
    movs r3, #0
    bl {game.send_message}
    movs r0, #4
    bl {game.play_sound}
    b nothing
choose:
    ldr r5, ={SAME_GAME}
    ldrb r1, [r5, #{LINK_TURNS-SAME_GAME}]
    cmp r1, #{WAIT_FOR_HELLO}
    beq waited
    adds r1, #1
    strb r1, [r5, #{LINK_TURNS-SAME_GAME}]
waited:
    ldrb r0, [r5]
    cmp r0, #1
    beq hello
    cmp r0, #2
    beq different
    cmp r1, #{WAIT_FOR_HELLO}
    beq different
    // Not known yet: no A
    lsrs r4, r4, #1
    lsls r4, r4, #1
hello:
    ldr r0, ={FRAME_COUNT}
    ldr r0, [r0]
    lsls r0, r0, #30
    bne quiet
    movs r0, #{HELLO}
    ldr r1, ={build_number}
    bl {send}
quiet:
    adds r0, r4, #0
    pop {{r4, r5, pc}}
different:
    ldr r1, ={SCREEN_STATE}
    movs r0, #0
    str r0, [r1]
    movs r0, #4
    bl {ask}
nothing:
    movs r0, #0
    pop {{r4, r5, pc}}
""")
# --- keys on the Load Game screen, which Bonus Maps and link play use too (modes 4 and 2). r0 = key address -> r1 = keys the game may see
keys = add(f"""
    push {{r4, r5, r6, r7, lr}}
    ldrh r7, [r0]
    ldr r4, ={SCREEN}
    ldr r5, ={SAVE_STATE}
    ldr r6, ={AUTO_PAGE_OPEN}
    ldr r0, [r4, #4]
    cmp r0, #0
    beq ours
    cmp r0, #4
    beq ours
    cmp r0, #2
    bne leave
    adds r0, r7, #0
    bl {linkkeys}
    adds r7, r0, #0
    ldrb r0, [r5, #{QUESTION}]
    cmp r0, #4
    bne ours
leave:
    b pass
ours:
    ldrb r0, [r5, #{QUESTION}]
    cmp r0, #0
    bne question
    ldr r0, [r4, #16]
    cmp r0, #0
    bne leave
    ldrb r0, [r6, #1]
    cmp r0, #1
    bne browse
    // Arrived from Continue.
    movs r0, #0
    strb r0, [r6, #1]
    ldrb r0, [r5, #{NEWEST_KIND}]
    cmp r0, #1
    bne try
    ldrb r0, [r5, #{NEWEST_PLACE}]
    strb r0, [r5, #{PICKED}]
    bl {autofind}
    bl {gate}
    cmp r0, #0
    bne first
    b load
first:
    adds r7, r0, #0
    ldr r0, ={AUTO_PAGE}
    ldrb r0, [r0]
    ldr r1, [r4, #12]
    bl {autoopen}
    adds r0, r7, #0
    bl {ask}
    b block
question:
    b answer
browse:
    ldrb r0, [r6]
    cmp r0, #1
    beq autopage
    cmp r7, #32
    bne notleft
    ldr r0, ={SAVE_PAGE}
    ldr r0, [r0]
    cmp r0, #0
    bne leave
    ldr r0, [r4, #12]
    lsls r0, r0, #31
    bne leave
    movs r0, #0
    movs r1, #0
    bl {autoopen}
    movs r0, #2
    bl {game.play_sound}
    b block
notleft:
    lsls r0, r7, #31
    beq leave
    b try
autopage:
    ldr r2, ={AUTO_PAGE}
    ldrb r2, [r2]
    ldr r3, [r4, #12]
    lsls r1, r3, #31
    lsrs r1, r1, #31
    movs r0, #240
    ands r0, r7
    beq buttons
    cmp r0, #16
    beq right
    cmp r0, #32
    beq left
within:
    adds r7, r0, #0
    b pass
right:
    cmp r1, #0
    beq within
    subs r1, r3, #1
    cmp r2, #0
    beq tomanual
    subs r0, r2, #1
    b turn
tomanual:
    adds r0, r1, #0
    bl {manualopen}
    b turned
left:
    cmp r1, #0
    bne within
    // Is there anything on the next page?
    adds r0, r2, #0
    bl {autofill}
    ldr r2, ={AUTO_PAGE}
    ldrb r2, [r2]
    adds r2, #1
    lsls r1, r2, #2
    cmp r0, r1
    bls blocked
    adds r0, r2, #0
    ldr r1, [r4, #12]
    adds r1, #1
turn:
    bl {autoopen}
turned:
    movs r0, #2
    bl {game.play_sound}
blocked:
    b block
buttons:
    cmp r7, #2
    beq leave
    lsls r0, r7, #31
    beq blocked
    b try
try:
    ldr r0, [r4, #12]
    bl {record}
    push {{r0}}
    bl {placeof}
    strb r0, [r5, #{PICKED}]
    pop {{r0}}
    ldr r1, [r4, #4]
    cmp r1, #0
    beq campaign
    // Bonus Maps and link play take every hero. An empty place starts a new one, but not
    // among the autosaves.
    bl {game.record_level}
    lsls r0, r0, #24
    lsrs r0, r0, #24
    cmp r0, #129
    bls check
    ldrb r0, [r6]
    cmp r0, #1
    bne load
    movs r0, #5
    bl {game.play_sound}
    b block
campaign:
    bl {loadable}
    cmp r0, #0
    beq load
check:
    bl {gate}
    cmp r0, #0
    beq load
    bl {ask}
    b block
answer:
    adds r1, r0, #0
    lsls r0, r7, #31
    beq notyes
    cmp r1, #3
    bne nodamage
    movs r0, #1
    strb r0, [r5, #{BAG_ACCEPTED}]
    movs r0, #0
    strb r0, [r5, #{QUESTION}]
    b try
nodamage:
    cmp r1, #1
    bne accept
    bl {restore}
    b accept
notyes:
    lsls r0, r7, #30
    bpl notb
    cmp r1, #1
    beq accept
    b cancel
notb:
    lsls r0, r7, #28
    bpl block
cancel:
    movs r0, #0
    strb r0, [r5, #{QUESTION}]
    strb r0, [r5, #{BAG_ACCEPTED}]
    ldrb r0, [r6]
    cmp r0, #1
    bne bar
    bl {autobar}
    b quiet
bar:
    sub sp, #8
    {clearbox(1,0,16,30,4)}
    add sp, #8
    bl {game.draw_save_buttons}
quiet:
    movs r0, #4
    bl {game.play_sound}
    b block
accept:
    movs r0, #0
    strb r0, [r5, #{QUESTION}]
load:
    movs r0, #0
    strb r0, [r5, #{BAG_ACCEPTED}]
    movs r7, #1
pass:
    adds r1, r7, #0
    b out
block:
    movs r1, #0
out:
    movs r0, #240
    pop {{r4, r5, r6, r7, pc}}
""")
# The screen reads its keys here.
call(0x307BC, keys)
swap_area()
