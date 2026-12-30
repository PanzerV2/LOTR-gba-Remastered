"""Names for the addresses used in this project.

The game exists only in compiled form, so these names are ours. They were chosen
by watching what each address is used for. Three kinds:

    CAPITALS          data: the console's memory, the save file and the hardware
    game.lower_case   routines of the original game, called with bl
    REG_...           hardware registers, with their usual names

Routines are called with their arguments in r0 to r3 and a fifth on the stack.
They keep r4 to r7, and so do ours.
"""


class Address(int):
    """A number that prints in hexadecimal, as the assembler text needs it."""

    def __str__(self):
        return hex(self)

    def __format__(self, spec):
        return hex(self) if not spec else int.__format__(self, spec)


def addresses(**names):
    for name, value in names.items():
        globals()[name] = Address(value)


# --- the game's memory
addresses(
    COLOURS=0x3001AC0,  # address of the game's copy of the background colours
    TEXT_LAYOUT=0x3001B6C,  # address of the layout of the layer that text goes to
    TEXT_COLOUR=0x3001B5C,
    SHOP_CURSOR=0x3001C90,  # the cursor's object in a shop, its square at +98
    SHOP_BAG_ICONS=0x3001C98,  # eight item pictures of the backpack in a shop
    SHOP_KIND=0x3001CB8,  # 1 in Ranger Hollow
    FRAME_FLAG=0x3001F10,  # bit 0 set at every screen refresh
    BAG_CURSOR=0x3001FE0,  # the cursor's object in the backpack, its square at +98
    BAG_ICONS=0x3001F20,  # the pictures of 16 items in the backpack, 0 for an empty square
    TARGET_CURSOR=0x3001FE4,  # Move Item: the second cursor
    MENU_PLACES=0x3001FE8,  # item menu: for each line, how far down it is
    BUTTON_A=0x3002030,  # button pictures on the save screens, shown when bit 0
    BUTTON_R=0x3002034,  # of +232 is set
    CAMERA=0x30020F8,  # x, y
    OBJECT_LIST=0x3002420,  # everything alive in the level
    VISIBLE_OBJECTS=0x3002428,  # how many are on the screen, their addresses at +8
    LEVEL_OBJECTS=0x3003234,  # what the level contains, in groups
    LEVEL_ENTRANCES=0x300324C,
    MENU_LAYER=0x30032E0,  # address of the layout of background layer 1
    HERO=0x3003C00,  # address of the hero's object, then his own data
    HERO_HEALTH=0x3003C28,
    HERO_ITEMS=0x3003C3C,  # 8 worn, then the 8 of the backpack
    BACKPACK=0x3003C5C,
    GEMS=0x3003D84,  # 2 bytes
    STASH_SHOWN=0x3003C7C,  # the stash page on the screen, 9 items
    HERO_LEVEL=0x3003D9C,
    HERO_NUMBER=0x3003D9F,
    PLAYERS=0x3003F58,
    LOCAL_PLAYER=0x3003F59,  # in link play: 0 or 1, whose console this is
    LANGUAGE=0x300215C,  # 0 English, 1 French, 2 German, 3 Italian, 4 Spanish
    QUEST_TARGET=0x3004074,  # what the compass points to
    PLAYER_HELD=0x300407C,  # buttons held by each player, 2 bytes each, sent over the link
    PLAYER_KEYS=0x3004080,
    KEYS_HELD=0x3004090,
    KEYS_NEW=0x3004094,
    LINK_NUMBER=0x3006D05,  # which end of the cable this is, 0 or 1
    MESSAGE_OUT=0x30069C0,  # link play: number, count, 2 bytes to check it, 8 bytes
    GAME_FLAGS=0x3004144,  # 32 link play, 128 Bonus Maps
    LEVEL=0x3004174,
    FRAME_COUNT=0x30041A4,
    SCREEN=0x30041B0,  # number of the screen, then five words of its own:
    SCREEN_MODE=0x30041B4,
    MENU_ROW=0x30041B8,
    SCREEN_CURSOR=0x30041BC,
    SCREEN_STATE=0x30041C0,
    PREVIOUS_SCREEN=0x30041D0,
    NEXT_SCREEN=0x30041F0,
    SPRITE_COUNT=0x3004220,
    SPRITE_LIST=0x3004B40,  # address of the sprites for the next refresh
    COMPANIONS=0x3004218,  # the objects of the first and the second one, or 0
    CAMPAIGN_LEVEL=0x30055B0,  # kept here in Bonus Maps and link play, 8 bytes per player
    SLOT_RECORDS=0x3005630,  # the four heroes on the save screen, 112 bytes each
    SAVE_HEAD=0x30057F0,  # the first 64 bytes of the save
    STASH_FIRST_PAGE=0x30057F8,
    SAVE_UNLOCKED=0x300581C,  # what has been unlocked, 8 to 13 the finished campaigns
    SAVE_DIFFICULTY=0x3005820,  # 0x20 Hard, 0x40 Grueling, and other settings
    LAST_SLOT=0x3005834,
)

# --- memory the original never uses
addresses(
    SAVE_PAGE=0x3007740,  # page of four save slots (72-slot edition)
    BAG_NUMBER=0x3007744,  # 1 while the two backpacks are swapped
    OTHER_BAG=0x3007748,  # the backpack that is not in use, 8 items
    STASH_PAGE=0x3007768,  # 0 for the first
    STASH_PAGES=0x3007770,  # pages 2 to 10, 9 items each
    GUIDE_PAGE=0x30078C0,  # open page of Mods, 0 when closed
    LEVEL_GAINED=0x30078C3,  # 1 until the autosave after a level up
    AUTO_PAGE_OPEN=0x30078C4,  # 1 while the Auto Save pages show
    CONTINUE_CHOSEN=0x30078C5,  # 1 on the way from Continue to the save screen
    QUILL_TIME=0x30078C6,  # frames the quill still shows
    STEADY_FRAMES=0x30078C7,  # frames without interruption, +128 while counting
    AUTOSAVE_TIMER=0x30078C8,  # frames until the next autosave
    AUTOSAVE_LEVEL=0x30078CC,  # level the timer belongs to, plus 1
    SAVE_STATE=0x30078D0,  # see saves.py
    QUILL_RED=0x30078D5,
    LOCKS_SEEN=0x3007908,  # hash of the items on the screen, their locks at +4
    AUTO_PAGE=0x3007910,  # page of the Auto Save list
    COMPARE=0x3007914,  # page, number of pages and worn slot
    OLD_SAVE=0x3007917,  # 1 the warning about an old save shows, 2 the answer was no
    # link play, see linkplay.py
    PARTNER_BAG_NUMBER=0x3007918,  # the same two for the other player
    PARTNER_BAG=0x300791C,
    SAME_GAME=0x300793C,  # 1 the other player has the same game, 2 another one
    LINK_TURNS=0x300793D,  # turns since the players can choose their heroes
    BAG_SENT=0x300793E,  # parts of backpack 2, of 4
    BAG_ARRIVED=0x300793F,
    BAG_ASKED=0x3007940,  # 1 waiting for the other backpack, 2 the shop has to draw it
    SQUARES_TO_SELL=0x3007942,  # 2 bytes, while Sell all asks
    # Auto Pickup Gems, see pickup.py
    GEMS_SHOWN=0x3007944,  # 2 bytes, the number in the bar
    GEMS_TIME=0x3007946,  # steps it still shows, 30 per second
    GEMS_CHANGED=0x3007947,  # 1 it has to be drawn again
    # Move Item to the other backpack, see movebag.py
    ITEM_IN_HAND=0x3007948,  # its square, 8 to 15, +16 when that is in backpack 2, or 0
    # Bonus Maps and link play, see bonusmaps.py
    CAMPAIGN_DIFFICULTY=0x3007949,  # 128 + that of the campaign, 0 to 2, or 0
    # see companion.py
    COMPANION_CHOICE=0x300794A,  # 0 the usual ones, 1 nobody, 2 + who
    OUR_COMPANION=0x300794C,  # his object, 0 when there is none in this level
    COMPANION_DATA=0x3007950,  # 12 bytes: what a level says of somebody
    CHOSEN_LEVEL=0x300795C,  # Bonus Maps: which line of the list of levels
)

# --- sound.py frees this in the middle of the game's fast memory
addresses(
    DAMAGE_NUMBERS=0x3000740,  # 8 of 12 bytes, see damage.py
    XP_NUMBER=0x30007A0,  # how much, and at +4 how many steps it still shows
)

# --- the save file. saves.py has the full layout
addresses(
    SAVE=0xE000000,
    SAVE_SLOTS=0xE000040,
    # bit 0 Auto Pickup Gems off, bit 1 Enemy HP Bars off, bits 2 and 3 the value 2 when
    # Rare Drops is Normal, bits 4 and 5 the value 2 when Damage Numbers is on, bits 6 and
    # 7 the same for XP Numbers. An empty save has all bits set or none: High, and off.
    SAVE_OPTIONS=0xE004000,
    SAVE_SKIP_INTRO=0xE004001,  # 117 on
    SAVE_AUTOSAVE_ON=0xE004002,  # 117 on
    SAVE_ANIMATION=0xE004003,  # 121 Fast, 122 none
    SAVE_COMPANIONS=0xE004004,  # Companions Level Up, 117 on
    SAVE_STASH_PAGES=0xE004100,
    SAVE_LOCKS=0xE004400,  # 256 locked items
    SAVE_LOCKS_LAST=0xE0047FC,
    OLD_AUTOSAVE=0xE004800,  # of build 1.6.1, 0 once moved
    BAG_COPY_1=0xE002000,  # backpack 2 of each slot, 64 bytes
    BAG_COPY_2=0xE003200,  # the same again, 48 bytes
    SAVE_NUMBER=0xE004010,
    STASH_CHANGES=0xE004020,
    AUTOSAVES=0xE005200,
    STASH_BACKUP=0xE006000,
    SAFETY_COPY=0xE006200,
)

LEVELS = 130

# --- in the game file
addresses(
    ITEM_KINDS=0x8068F50,  # 40 bytes for each of the 15 kinds of items
    RUNES=0x80691A8,
    SQUARE_PLACES=0x8062AA4,  # x and y of each square in the backpack
    EMPTY_BAR=0x8781D92,  # the 24 cells of the bar for names, minus 5
    ENEMY_SOUNDS=0x8057B94,  # 12 bytes for each kind of enemy
    ENEMY=0x80150B9,  # what objects run that are ordinary enemies
    LOAD_SAVE_PAGE=0x8FFDE49,  # part of the 72-slot edition
)

# --- hardware
addresses(
    REG_DISPCNT=0x4000000,
    REG_VCOUNT=0x4000006,
    REG_BG0CNT=0x4000008,
    REG_BG2X=0x4000028,
    REG_IME=0x4000208,
    BG_COLOURS=0x5000000,
    SPRITE_COLOURS=0x5000200,
    VRAM=0x6000000,
    VRAM_TEXT=0x6008000,
    TEXT_MAP=0x600E800,  # Bonus Maps: which tile shows where, for text
    VRAM_HUD=0x600C000,
    VRAM_SPRITES=0x6010000,
)


class game:
    """Routines of the original game."""

    free_objects = Address(0xBBC)
    next_part = Address(0xC4AC)  # r0 group to bring in, r1 script to start, 0 for none
    level_data = Address(0xC5D0)  # r0 group, r1 number: what the level says of somebody
    find_object = Address(0xC5F8)  # r0 group, r1 number -> his object, or 0
    draw_path_title = Address(0x134C4)  # Bonus Maps: the name of the card
    draw_path_place = Address(0x13528)  # r0 line, r1 the selected one
    draw_difficulty = Address(0x135C8)  # the same
    animate = Address(0x22E4)  # r0 object: one step of its animation
    follow_step = Address(0x5AF4)  # what a companion does, once for each step
    follow = Address(0x17530)  # command 30 of a level's story, r0 its address
    make_somebody = Address(0x356E0)  # r0 group, r1 number -> object
    place_object = Address(0x1C20)  # r0 object, r1 x, r2 y, both * 65536
    set_picture = Address(0x1AC4)
    max_health = Address(0x10818)  # r0 level, r1 health now
    enemy_defense = Address(0x1113C)  # r0 kind of enemy. The difficulty counts
    does_it_hit = Address(0x11AC0)  # r0 accuracy, r1 defense -> 1 or 0
    percent = Address(0x11B00)  # r0 a chance in % -> 1 or 0
    is_protected = Address(0x11B20)  # r0 enemy
    ally_hit = Address(0x11988)  # r0 who, r1 enemy, r2 accuracy, r3 damage
    highest_damage = Address(0x287DC)  # r0 player: of his weapon, with all bonuses
    lowest_damage = Address(0x28800)
    divide = Address(0x4E0CC)  # r0 / r1
    setup_layer = Address(0x123E0)  # r0 layer, r1 settings
    set_display = Address(0x12478)
    add_to_display = Address(0x1250C)
    clear_tiles = Address(0x12660)  # r0 layer, r1 x, r2 y, r3 width, [sp] height
    load_picture = Address(0x12794)
    free_layers = Address(0x12B04)
    stop_effects = Address(0x16D70)
    draw_text = Address(0x1D104)  # r0 tile, r1 x, r2 y, r3 text, [sp] 1 = centred
    draw_page_number = Address(0x1D210)  # r0 tile, r1 x, r2 y, r3 text
    setup_text = Address(0x1D578)
    text_colour = Address(0x1D5C0)  # r0 font, r1 colour, r2 background
    text_width = Address(0x1D608)
    append_number = Address(0x1D844)
    draw_paragraph = Address(0x1D6D0)  # r0 tile, r1 x, r2 y, r3 width, [sp] text
    fill_in = Address(0x1D7C8)  # r0 text that takes the place of "@1" in the next one
    sell_item = Address(0x1E338)  # r0 player, r1 square + 8, r2 square
    describe_shop_item = Address(0x1E568)  # r0 square, r1 player
    draw_shop_bag = Address(0x1EBC8)
    offer_sale = Address(0x1EC8C)
    add_gems = Address(0x1F7D4)  # r0 gems, r1 player. Draws the new sum in a shop
    item_price = Address(0x1F9BC)  # r0 item -> gems
    draw_yes_no = Address(0x1FEFC)  # r0 line, 0 Yes or 1 No, r1 the selected line
    item_picture = Address(0x1FFB0)
    starting_items = Address(0x26424)
    wait_for_screen = Address(0x2A398)
    setup_bars = Address(0x28870)  # r0 player, r1 0 new level, 1 back from a menu
    draw_name = Address(0x2951C)  # r0 player: the name of the item he stands on
    menu_line = Address(0x2C5BC)  # item menu: r0 line, r1 the selected one
    discard_item = Address(0x2C658)
    describe_item = Address(0x2CFFC)
    place_for_item = Address(0x2D634)  # where Equip would put it
    apply_bonuses = Address(0x2DB90)  # r0 item, r1 its place, r3 1 = take away
    clear_items = Address(0x2E8F0)
    show_icon = Address(0x2E1E0)  # r0 square: the picture of its item
    target_cursor = Address(0x2E540)  # r0 0 for Move Item
    cursor_look = Address(0x2E600)  # r0 the square it is on
    options_keys = Address(0x36A74)  # one frame of the Options screen
    pick_up = Address(0x2F580)
    draw_save_buttons = Address(0x30C80)
    draw_save_card = Address(0x30DA0)
    draw_save_hero = Address(0x311E4)
    distance = Address(0x329E0)
    open_screen = Address(0x33154)
    open_screen_with = Address(0x33170)
    fill_bytes = Address(0x32D9C)  # r0 from, r1 value, r2 count
    finish_sprites = Address(0x366A4)
    draw_option = Address(0x36AE8)
    random = Address(0x3A4BC)  # a whole number from r0 to r1
    draw_pause_line = Address(0x398D0)
    unpack_hero = Address(0x3C294)  # r0 record, r1 player
    pack_hero = Address(0x3C6CC)  # r0 record, r1 level
    blank_record = Address(0x3CC8C)
    load_save = Address(0x3CC30)  # at the start: the first 64 bytes and four heroes
    read_records = Address(0x3CCBC)  # the four heroes of this page
    record_level = Address(0x3CD28)  # above 129 when there is no hero
    write_head = Address(0x3CD6C)
    write_slot = Address(0x3CE24)
    check_head = Address(0x3CE60)
    read_blocks = Address(0x3CF10)  # r0 first, r1 count, r2 target
    write_blocks = Address(0x3CF40)
    fade_out = Address(0x3D3CC)
    fade_in = Address(0x3E148)
    send_message = Address(0x3FDF0)  # link play: r0 its number, r1 to r3 what it says
    set_link_flag = Address(0x46D8C)
    link_state = Address(0x46DC4)
    play_sound = Address(0x46EEC)  # 2 move, 3 choose, 4 back, 5 refuse
    leave_menu = Address(0x47230)  # every full-page screen ends with it
    number_text = Address(0x477F0)
    text = Address(0x47A68)  # r0 number of a text -> its address
    choose_title_row = Address(0x48368)
    draw_title_row = Address(0x4850C)
    copy_words = Address(0x4DC4C)  # r0 from, r1 to, r2 count and mode
    call_r4 = Address(0x4E0A0)
