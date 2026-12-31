# The Lord of the Rings: The Return of the King (gba) - REMASTERED

This is my vision of the game "remastered". The story, levels and heroes are the same. A short version of this guide is in the game: **Main menu > Mods**.

**What's new:**

- **In-game map** of every level, with zoom, your current objective and Shrines/Forges/Ranger Hollows
- **Second backpack** (16 items in total) and **Ranger Hollow (shared stash)** with room for 90 items
- **Compare** item stats with what you are wearing
- **Lock items** you want to keep, to avoid accidental selling or discard
- **Sell all** unlocked items at once in shops
- **Continue** button, 72 save slots\* and auto save (experimental)
- **Better loot:** rare items drop more often (you can turn this off), and loot stays on the ground 5 minutes (original is 1 minute)
- **Bug fixes:** many bugs of the original game are fixed, most of them thanks to TheKidPunisher and Ïgni. See [Bug fixes](#9-bug-fixes)
- **Link cable content in single player:** ten special items, and Sam in Bonus Maps
- **Play the campaign again:** Bonus Maps also has all campaign levels, with a map of each, and the difficulty and companion you choose. See [Campaign in Bonus Maps](#campaign-in-bonus-maps)
- **Multiplayer:** the map, item locks and auto pickup gems work there too. See [Multiplayer](#multiplayer)
- **New options:** enemy HP bars, damage numbers, XP numbers, auto pickup gems, rare drops, faster menus and skip intro
- **Stronger companions (you can turn this on):** they grow with your hero, and each one has his own style. See [Companions Level Up](#companions-level-up)
- **Faster sound mixing:** the same sound with less work for the processor, so big fights slow down less. See [Sound optimization](#10-sound-optimization)
- **Safer saves:** safety copies, and a warning when you use an older save
- **All new texts in five languages:** English, French, German, Italian and Spanish (they are all machine translated)

\* The 72 save slots were made by "supersaiyajinstackz". See [Save slots](#save-slots).

| Main menu with "Continue" and "Mods" | The guide in the game |
|:---:|:---:|
| ![Main menu with a Continue line that names the hero and level](screenshots/main-menu.png) | ![First page of the Mods guide](screenshots/mods-guide-first-page.png) |

> [!NOTE]
> I'm a Software Engineer but want to be clear - Claude AI was used for coding, review and for this GitHub page documentation.
> I've done tests on mGBA and played most campaigns on a Gameboy Advance SP using an EZ-Flash Omega Definitive Edition. I've tested multiplayer only in mGBA, not with a real link cable.
> 
> This was done entirely for fun during my vacation time and because I love this game.

## Contents

1. [Before you play](#1-before-you-play)
   - [How to get the game](#how-to-get-the-game)
2. [Buttons at a glance](#2-buttons-at-a-glance)
3. [Map](#3-map)
4. [Backpacks and items](#4-backpacks-and-items)
5. [Ranger Hollow (shared stash)](#5-ranger-hollow-shared-stash)
6. [Saving](#6-saving)
7. [Options](#7-options)
8. [Loot, heroes and Bonus Maps](#8-loot-heroes-and-bonus-maps)
9. [Bug fixes](#9-bug-fixes)
10. [Sound optimization](#10-sound-optimization)
11. [The code](#11-the-code)

## 1. Before you play

### How to get the game

The game itself is not on this page. You need your own original `.gba` file, and the patch turns it into this version. Your original file is not changed.

1. Download the patch: [**REMASTERED.bps**](https://github.com/PanzerV2/LOTR-gba-Remastered/raw/main/Lord%20of%20the%20Rings,%20The%20-%20The%20Return%20of%20the%20King%20-%20REMASTERED.bps)
2. Open [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) in your browser.
3. In "ROM file", choose your original `.gba` file.
4. In "Patch file", choose the `.bps` file you downloaded.
5. If "ROM file" is green, click "Apply patch". The new game is downloaded, with "(patched)" in its name.
6. (Optional) Rename it to `Lord of the Rings, The - The Return of the King - REMASTERED.gba` (or any name you like).

> [!IMPORTANT]
> If you see "Source ROM checksum mismatch", do not continue. The site still lets you click "Apply patch", but the game would be broken. It means your file is a different version, or was already modded. You need the untouched original "(USA, Europe) (En,Fr,De,Es,It)", with CRC32 `7590ebfa`.

| Right file | Wrong file |
|:---:|:---:|
| ![ROM file is green and there is no error](screenshots/patch-right-file.png) | ![ROM file is red, with the message Source ROM checksum mismatch](screenshots/patch-wrong-file.png) |

When there is a new patch, use it on your original file again, not on the patched game. Keep your `.sav` file.

### Before the first start

- Make a copy of your save first.
- Set the save type to SRAM (32 KB) if your emulator or flashcart asks.
- The `.sav` file must have the same name as the `.gba` file.
- Load with Load Game or Continue, not with old emulator save states.
- Do not go back to an older build with this save. It would not see the new autosaves.

### Using an older save

You can keep playing with a save from the original game, or from the mod that only adds more save slots. The first time you start the game with one, it shows a warning and asks if you want to continue. Your save is not changed unless you choose "Yes".

On a flashcart (like EZ-Flash Omega), convert the save to SRAM first. An old save file is too small there, so new progress can be lost. On an emulator like mGBA you do not need to convert it, but it is still an easy way to get a backup.

1. Open [`save-converter.html`](save-converter.html) here on GitHub, click the download button at the top right of the file, and open the downloaded file in your browser. It works without internet, and your save stays on your device.
2. Choose your old `.sav` file.
3. Download both files: the untouched copy, named "(original backup)", and the converted 32 KB save.
4. Give the converted save the same name as the `.gba` file. The page does this for you if you type the name there.

| The warning in the game | The save converter |
|:---:|:---:|
| ![Warning: this save is from the original game or from another version of it. Yes or No, with No selected](screenshots/old-save-warning.png) | ![The converter page with three heroes found and two downloads](screenshots/save-converter.png) |

### EZ-Flash Omega Definitive Edition

- Choose SRAM by hand. "Auto" keeps only 8 KB, so you would lose Backpack 2, most of the stash, your settings and the autosaves.
- The cart remembers SRAM by file name. If you rename the game, choose SRAM again and rename the `.sav` too.
- The `.sav` must be exactly 32 KB (32,768 bytes). One made on "Auto" stays at 8 KB, even if you change the setting later.
- After playing, let the cart finish its backup to the microSD card the next time its menu starts. If you press B at the backup question, the next launch loads the older save.

## 2. Buttons at a glance

| Where | Button | What it does |
|---|---|---|
| In a level | START | Open your backpack |
| | SELECT | Pause menu, with Map |
| Map | R / L | Zoom in / zoom out |
| | D-pad | Move around when zoomed in |
| | B | Back |
| Backpack | R / L | Backpack 2 / Backpack 1 |
| | A | Item actions, with Compare |
| | SELECT | Lock or unlock the item - Locked items can't be sold or discarded |
| Shops | L / R | Switch backpacks |
| | A | Sell the item. Locked items cannot be sold. Unlock them first to sell |
| | START | Sell all unlocked items of both backpacks. The game asks first |
| Ranger Hollow | L / R | Change stash page |
| | SELECT | Switch backpacks |
| | A | Move the item |
| Load Game | Left | From page 1: see the autosaves. This also works in Bonus Maps and multiplayer. You cannot manually save on top of them |

## 3. Map

> [!NOTE]
> The map functionality was done using Claude. I took the full picture of each level from the game's own graphics using an emulator. A script made each one small enough to fit on one GBA screen, with its own set of colours. All 122 pictures together take 2.8 MB and are stored in maps.bin.
> Claude generated the map icons and graphics as per my instructions and stitched everything together.

Press SELECT in a level and choose Map to see the whole level.

| Pause menu | Map |
|:---:|:---:|
| ![Pause menu with the Map line selected](screenshots/pause-menu.png) | ![Map of a whole level with markers and a legend](screenshots/map.png) |

| Marker | Meaning |
|---|---|
| Gold arrow, blinking | You and the direction you face |
| Green arrow | Where the level starts |
| Red arrow | Exit |
| Star | Your current objective |
| Icons | Shrine, Forge, Rune Forge (blue spark) and Ranger Hollow |

- The star and your position are up to date each time you open it.
- R zooms in, centred on you. It enlarges the same picture.
- It works for all heroes, in Bonus Maps and in multiplayer.
- Dark tunnels are shown lit, so you can see the map.
- A few places and shrines/forges appear/spawn only later in a level. Some of them show on the map only once they are there.

**Zooming in and moving around:**

![Animation: zooming into the map, moving around and zooming out](screenshots/map-zoom.gif)

## 4. Backpacks and items

### Second backpack!

You have two backpacks with 8 items each, 16 in total.

| Backpack 1 | Backpack 2 |
|:---:|:---:|
| ![Backpack 1](screenshots/backpack-1.png) | ![Backpack 2](screenshots/backpack-2.png) |

### Compare

Press A on an item and choose Compare. You see it next to the one your hero is wearing.

Green = better, red = worse, yellow = the same.

If there is more to read, A turns the page. Weapons are compared with the one in your main hand. Items your hero can never use cannot be compared.

![Two items side by side, with their differences in colour](screenshots/compare.png)

### Lock items

Press SELECT on an item to lock it. A small gold lock appears. Locked items cannot be sold or discarded, but you can still equip, use and store them. Press SELECT again to unlock.

| A locked item | Trying to sell it |
|:---:|:---:|
| ![An item with a small gold padlock](screenshots/locked-item.png) | ![The shop says that locked items cannot be sold](screenshots/locked-item-in-shop.png) |

- Identical items share the same lock - this is because there is no item ID, so the game compares the item itself: its type, affix/suffix and any changes made to it. If any of these are different, it will count as a different item. The number of arrows in a quiver does not matter.
- If you change a locked item at a Forge or Shrine, check that it is still locked. It may count as a different item, so you would need to lock it again.

### Sell all

Press START at a Shrine, Forge or Rune Forge to sell all unlocked items of both backpacks at once. The game shows how many items and gems it is, and asks first. "No" is selected, so pressing A by accident sells nothing.

| START: Sell all | The question |
|:---:|:---:|
| ![A Forge with "START: Sell all" at the bottom](screenshots/sell-all-hint.png) | ![Sell all 8 unlocked items in both backpacks? Locked and rare items stay.](screenshots/sell-all-question.png) |

- Locked items stay.
- Rare items stay too, even when they are not locked: those with a blue name, like Sting, or a red name, like Celeborn's Phial. You can still sell them one by one.
- Sold items cannot be bought back.
- A hero can carry 65,535 gems at most, as in the original. The game warns you if the sale would go over that.

## 5. Ranger Hollow (shared stash)

The stash has 10 pages with room for 90 items, shared by all heroes.

| Page 1 | Page 2 |
|:---:|:---:|
| ![Stash page 1 of 10 next to the backpack](screenshots/ranger-hollow.png) | ![Stash page 2 of 10](screenshots/ranger-hollow-page-2.png) |

- After moving items, use Save Game to keep the changes.
- The stash is shared, so loading an older save does not change it back by itself. If the hero has moved stash items since that save, the game asks what to do:

![Load Game asking whether to restore or keep the stash](screenshots/stash-question.png)

| Button | What it does |
|---|---|
| A | Put the stash back as it was at that save. This also undoes what other heroes moved since then. |
| B | Keep the stash as it is now. |
| START | Cancel. |

- Only your latest manual save can put the stash back. With older saves and autosaves you can load anyway or cancel. If you load anyway, items may be lost or doubled.

## 6. Saving

### Save slots

There are 72 slots on 18 pages. This was not done by me - All credit goes to "supersaiyajinstackz" on Discord. Additionally see: [the first major romhack for Return of the King](https://www.reddit.com/r/lotrrotkgba/comments/1ljl8c2/the_first_major_romhack_for_return_of_the_king/) on Reddit.

![Load Game, page 1 of 18](screenshots/load-game.png)

### Continue

Loads your latest save, manual or automatic. The title screen shows its hero and level.
![Main menu with a Continue line that names the hero and level](screenshots/main-menu.png)

### Auto Save

Turn it on in Options. It is off by default.

> [!WARNING]
> **EXPERIMENTAL.** Do not rely solely on auto save. Still do regular manual saves. I've done many tests so far and found no issues, but cannot 100% guarantee it always works.

| Saved successfully | It did not save, and tries again by itself |
|:---:|:---:|
| ![Gold-framed quill at the top right](screenshots/autosave-saved.png) | ![Red quill at the top right](screenshots/autosave-failed.png) |

- It saves about every minute, after a level up and after entering a new area. The timer pauses in menus and in the backpack.
- Each hero has one autosave slot. Two games with the same hero share it, so the newer one replaces the older one.
- Sam has two: one for the campaign and one for Bonus Maps.
- To see the autosaves, open Load Game and press Left from page 1. You can do the same in Bonus Maps and multiplayer, to play there with an autosave.

![The list of autosaves](screenshots/auto-save-list.png)

- In Bonus Maps it keeps your level, items and gems, but not the Bonus Map itself. You return to your campaign level.
- Smeagol and the Bonus Maps Sam are saved there too. They have no campaign, so you only see them in Bonus Maps, not in Load Game or Continue. The Sam from Frodo's campaign does appear on both.
- After loading, the level resets, as is default by the game.

### Safety copy

Backpack 2 is saved twice. If one copy is damaged, the other one repairs it. This is only a precaution for the saves and to prevent file corruption.

The stash, artifacts and language have a safety copy too, checked at every start. Before, one damaged byte there could erase all save slots.

### Unlocks

Deleting a save does not clear your artifacts unless all 72 slots are empty. This is default game behaviour, when all saves are deleted you lose your artifacts.

## 7. Options

Options has two pages. Press L or R to switch between them. The first page has the original options, and the second has the mod options, which apply to all heroes.

| Page 1: Options | Page 2: Mod Options |
|:---:|:---:|
| ![The eight original options](screenshots/options-page-1.png) | ![The nine mod options](screenshots/options-page-2.png) |

| Setting | What it does |
|---|---|
| Skip Intro Screens | Goes straight to the title screen when you turn on the game. Basically a faster startup. |
| Auto Save (EXPERIMENTAL) | Turn on/off. It's off by default due to being experimental. |
| Animation Speed | How fast menus open and close. The speed of the game itself does not change. |
| Auto Pickup Gems | Automatically picks up nearby gems for you. Other loot stays on the ground. |
| Enemy HP Bars | Shows health bar above enemies. |
| Damage Numbers | Shows how much damage you do, above the enemy. White is a normal hit, orange a critical one. Off by default. |
| XP Numbers | Shows the XP you gain, inside the green vial, for 1.5 seconds. Quick kills are added together. Off by default. |
| Rare Drops (blue items) | High (default): rare items drop more often. Normal: as rare as in the original game. It covers items with a blue name, like Sting, and backpack items with a red name, like Celeborn's Phial. Always High in multiplayer. |
| Companions Level Up | Companions fight with your own damage, accuracy and critical chance, each in his own way. Off by default. See [Companions Level Up](#companions-level-up). |

Animation Speed has three choices:

- **Default:** as in the original.
- **Fast:** about half the time - it's my recommendation, makes the game feel snappier, while remaining faithful to the original.
- **Remove Animations:** no menu animations. The fastest, but visually ugly. May be useful for speed runners?

**Enemy HP Bars in a fight:**

| Health bars above enemies | Attacking the troll |
|:---:|:---:|
| ![Three enemies with health bars above them](screenshots/hp-bars.png) | ![Animation: Aragorn attacks a troll and its health bar goes down](screenshots/hp-bars.gif) |

**Damage Numbers in a fight:**

| Normal and critical hit | Attacking the troll |
|:---:|:---:|
| ![A white 13 above one enemy and an orange 14 above another](screenshots/damage-numbers.png) | ![Animation: Aragorn attacks a troll, and the damage of each hit rises above it](screenshots/damage-numbers.gif) |

**XP Numbers in a fight:**

| Inside the green vial | Quick kills are added together |
|:---:|:---:|
| ![Close up of the green vial with +34 in it](screenshots/xp-numbers.png) | ![Animation: Gimli defeats enemies, and the number in the vial goes from +17 to +34 and +69](screenshots/xp-numbers.gif) |

### Companions Level Up

In the original game, companions never get stronger. Each hit does 6 to 12 damage from the first level to the last, so later in the game they mostly miss or do very little.

With this option, companions use the damage, accuracy and critical chance of the hero you are playing. They grow with your level and your gear, and each one has his own style. It works in the campaign and in Bonus Maps. It is off by default, and it does nothing in multiplayer.

| Companion | Damage | Accuracy | Critical chance | Hits per second\* |
|---|---|---|---|---|
| Aragorn | 90% of yours | Same as yours | Same as yours | 1.7 |
| Gimli | 110% | 5 less | Same | 1.5 |
| Eowyn | 100% | Same | +15% | 1.0 |
| Gandalf | 85% | 10 more | Same | 1.5 |
| Legolas | 115% | 10 more | +10% | 0.6, from a distance |
| Frodo | 75% | Same | +20% | 1.4 |
| Sam | 75% | Same | +20% | 1.4 |
| Smeagol | 170% | Same | +30% | 0.4 |

- A companion's critical hit does 50% more than his highest damage.
- They attack as fast as in the original.
- Gimli and Smeagol get up faster after a hit: in half a second, like Aragorn. In the original they need a whole second.
- Only your companions change. Enemies stay the same, also Smeagol when you fight against him.

**Example:** your hero has 24-32 damage, 114 accuracy and 25% critical chance, like a level 25 Aragorn.

| Companion | Damage | Critical hit | Critical chance | Time to defeat the green orc\* |
|---|---|---|---|---|
| Aragorn | 22-29 | 43 | 25% | 4 seconds |
| Gimli | 26-35 | 52 | 25% | 4 seconds |
| Eowyn | 24-32 | 48 | 40% | 5 seconds |
| Gandalf | 20-27 | 40 | 25% | 5 seconds |
| Legolas | 28-37 | 55 | 35% | 7 seconds |
| Frodo | 18-24 | 36 | 45% | 5 seconds |
| Sam | 18-24 | 36 | 45% | 5 seconds |
| Smeagol | 41-54 | 81 | 55% | 5 seconds |

With the option off, they all need more than 2 minutes for this orc.

![Gimli fights the green orc with the axe, next to Aragorn](screenshots/companions-level-up.png)

\* The green orc with the axe in Outpost, in Pelennor Fields (the game gives him no name). He has 135 health, 8 armor and 65 defense. Average of 45 fights for each companion, alone against him, on Normal. Measured in mGBA, not on a real console.

## 8. Loot, heroes and Bonus Maps

- Rare items drop more often, and the same hero can find them again. If you want them as rare as in the original, set Rare Drops to Normal in [Options](#7-options). The original game limits blue items to only drop once for a character, then it can never drop again.
- Ten items that needed a link cable event can now drop in single player, including the Prestige Sword, Imperial Sword and Horn Bow.
- Loot stays on the ground for about 5 minutes - original was 1 minute. The timer stops while your backpack is open. Leaving the area can still clear it.
- Sam can be played without a link cable. In Bonus Maps, choose an empty slot and press Left or Right until you see him.
- Highlight a locked Bonus Map to see how to unlock it.

| Playing as Sam | How to unlock a Bonus Map |
|:---:|:---:|
| ![An empty slot with Sam selected](screenshots/play-as-sam.png) | ![Weathertop, locked: find all 8 artifacts](screenshots/bonus-map-hint.png) |

- CPU optimization: in the original game, the processor never rests, even when it has nothing to do. Now it sleeps in the tiny pauses before each new frame. For example, it can sleep while you read a menu or stand in a quiet area, and little or not at all in a big fight. The game runs at the same speed and should use less battery. This is very difficult to test, but nothing should be affected or broken by this.

### Campaign in Bonus Maps

In the original, only multiplayer lets you choose where in the campaign to play. Now you can do it alone too. Open Bonus Maps and choose a hero. The four Bonus Maps are above, and the four campaign paths below.

| 1. Choose a path and a place | 2. Choose the level |
|:---:|:---:|
| ![Eight cards, with Paths of the Dead selected and its places on the right](screenshots/bonus-maps-campaign.png) | ![The levels of White Mountains on the right, and the map of Foothills on the left](screenshots/bonus-maps-level.png) |

| The four Bonus Maps work like this too | A path that is still locked |
|:---:|:---:|
| ![Helm's Deep: Fortress and Valley, with the map of Valley](screenshots/bonus-maps-helms-deep.png) | ![Mt Doom, locked: finish this hero's own campaign](screenshots/bonus-maps-locked-path.png) |

- All campaign levels are there, except the Secret Cave, where there is nothing to do. Each path has the levels that its hero visits in his story, in the same order.
- While you choose a level, you see its map.
- You play on from the level you chose, level after level.
- A level opens for a hero once he has done it, on his own path. Side areas he skipped open as well.
- When a hero has finished the campaign, he can go to any level of any path. The game remembers this for each hero, not for each save slot. Finishing a Bonus Map counts too, as in the original.
- Sam and Smeagol have no campaign. For them, all paths open once Frodo has finished his.
- Your hero keeps the XP, gems and items he finds. His real campaign stays where it was, and so does its difficulty.

After the difficulty, you choose who comes with you. This works for the campaign levels and for the four Bonus Maps:

- **Default:** the usual companions of each level.
- **No companion:** you play alone.
- **Choose:** one hero of your choice. He replaces the usual companions, and also comes along in levels that have none. You cannot choose the hero you are playing.

| Choose a companion | Gandalf with Smeagol |
|:---:|:---:|
| ![The list of names, with Smeagol selected](screenshots/bonus-maps-companion.png) | ![Gandalf and Smeagol fighting orcs side by side](screenshots/bonus-maps-smeagol.png) |

- Your choice stays for the next levels too, until you go back to the main menu. The real campaign always has its usual companions.
- The story and its texts do not change. Other characters who are part of the story still appear.
- Companions fight as they do in the campaign. Smeagol is clearly weaker than the others. To make them all stronger, turn on [Companions Level Up](#companions-level-up).
- Enemies they kill give you full XP, in the campaign too.

### Multiplayer

Both players need this same version of the game, the same .gba file. With different versions, the two games would stop matching, so the game checks it while you choose your heroes. If the other player has another version or the original game, a message tells you, and B takes both players back to the title screen.

![The other player has a different game file. You both need the same .gba.](screenshots/multiplayer-different-game.png)

![The same map on two consoles: each player sees his own position](screenshots/map-multiplayer.png)

- **Map:** pausing stops the game for both players, as in the original. Each player can then open the map and sees his own position.
- **Both backpacks:** they work as in single player: in a level, in shops and in Ranger Hollow. If a player's backpack is full, items you give him with Trade go to his other one.

![Two consoles, each player looking at his own Backpack 2](screenshots/multiplayer-backpack-2.png)

- **Item locks:** each player locks his own items. You can still give a locked item to the other player with Trade.
- **Auto Pickup Gems:** each player uses his own setting.
- **Compare:** it is the last line of the item menu, below Trade. The game does not pause, so enemies can still hit you.

![The item menu with Compare below Trade, and the comparison](screenshots/multiplayer-compare.png)

- **Sell all:** it works as in single player. If the other player gives you something while the question is open, that item stays.
- **Ranger Hollow:** all 10 stash pages work. Each player uses the stash of his own save.
- **Auto Save:** each game saves its own hero, in the same autosave slot as in single player.
- **Your campaign:** what your hero gets in multiplayer stays with him, like experience, items and gems. In single player he continues his campaign where he was.
- Rare Drops is always High.

This was tested with two linked games in an emulator, not with a real link cable.

## 9. Bug fixes

These are bugs of the original game. Most of them were found and first fixed by **TheKidPunisher**, some together with **Ïgni** (Bug Fixes V1.4.1), and are used here with permission. Thank you both! See https://drive.google.com/drive/folders/1AIO0perNEfQXuQvjX59MvxOz34I4ssJp for full details. You can also join the awesome Discord server for LOTR GBA https://discord.gg/yjHm8uf49e

The ones marked with \* were other bugs found while checking that list and comparing to game files.

![The bug fixes page of the Mods guide](screenshots/mods-guide-bug-fixes.png)

**Fights**

- Changing between a two-handed weapon and a shield could leave extra damage behind until you loaded your save again.
- When your armor was higher than a hit, you always lost 5 health, so armor could make weak hits stronger. Now you lose 1. \*
- Armor below zero counted as 65,535.
- When Legolas was your companion, enemies killed by his arrows gave you no XP at all. \*
- Enemies killed by any companion now give you full XP, with all your XP bonuses. The original gave half. That was not a bug, but companions often take the last hit after you did most of the work. \*
- Skills that need a sword, axe, bow, staff or shield now also work with unique weapons.
- "Damage to Animals" and the Woodsman skill did nothing. They now work on spiders, wargs, bats, crebain and mumakil.
- "Fire Damage", "Poison Damage" and the "30% knockback chance" of Morgul Rune III did nothing. \*
- Obsidian weapons and the Crystal Crook of Jas Mynn could delete the first item of your backpack instead of breaking. Now the weapon itself breaks. \*

**Items**

- 14 of the 16 special backpack items, like Celeborn's Phial, could never be found.
- A hero could find each of those only once, even after selling or dropping it. Now it can be found again when he no longer carries one. \*
- Items now do what their description says: Glamdring, Celeborn's Phial, Galadriel's Phial, Sam's Cookpot, Fletching Kit, Scrolls of Minas Tirith, both Palantirs, Woven Goblin Doll, Oliphaunt Ivory Statuette, Swollen Spider Glands and Featherwood Flute. Some get better, some get worse.
- "Cheap" and "Valuable" now always count in the price.
- Man Rune II (Nature) gives +10 health from herbs, as it says, not +20.
- Gimli can no longer equip King Aldazar's Longsword. He could not attack with it.
- A few wrong names and numbers in the texts, mostly in French, German, Italian and Spanish.

**Heroes and skills**

- Level 50 went straight to 52. Now level 51 comes in between.
- About 30 skills now have the numbers in their description. For example, "8 damage +1 / level" means 8 at level 1. Some get better, some get worse.
- Bonuses to spirit regeneration did almost nothing.
- The stats screen shows the real limit of 75% for Dodge and Shield Block.
- Unspent attribute points went back to 0 after 255. Now they stop at 255. \*
- Choosing Hard or Grueling in Bonus Maps or multiplayer, and then saving, changed the difficulty of your campaign too. \*
- In multiplayer, the two games could disagree about which skill a player had selected. A herb or skill then worked on only one of them. \*
- In multiplayer, an item you gave to the other player could disappear when he took something from the stash at the same moment. \*


## 10. Sound optimization

The music and effects sound the same, but the processor needs less time for them. Big fights slow down less.

**Why sound is so much work**

The GBA cannot blend recorded sounds by itself, so the processor has to do it. It works out about 16,000 values per second for each side (left and right), and repeats that for every sound that is playing. In a big fight, that is often 12 or 13 sounds at once.

**What changed**

- Each value lies between two neighbouring bytes of a recording. The original game reads both bytes from the cartridge every time, which is slow.
- Most sounds play slower than they were recorded, so it is often the same two bytes again. Now the game remembers them, and only reads a new byte when it needs one.

**Results**

| | Before | Now |
|---|---|---|
| Processor time for sound, normal play | 10-23% | 8-18% |
| Processor time for sound, big fight | 36-39% | about 29% |
| Game speed in that fight | 88% | 93% |
| Slow seconds in that fight (out of 120) | 59 | 40 |

Measured in mGBA, not on a real console. Normal play: 15 levels. Big fight: 8 enemies at the broken wall of Helm's Deep. A slow second is one below 93% speed.

The mixing gives exactly the same result as the original. This was compared with 180,000 random sounds and almost 4,000 moments from 12 levels.

**Credit**

The sound engine of the game is Krawall, by **Sebastian Kienzl**. This optimization is based on the source code he published (LGPL v2.1): https://github.com/sebknzl/krawall. It showed how each part works. The faster loops were written for this mod, and are in [`sound.py`](source/sound.py).

## 11. The code

Everything is in the [`source`](source) folder. [`qos.py`](source/qos.py) builds the game, and the text at the top explains how and what each file does.

`maps.bin` holds the small level pictures of the map, and `maps_small.bin` the even smaller ones for Bonus Maps.
