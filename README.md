# Super Metroid Rebirth: Metroid Command Center

Metroid Command Center (it was called Room Editor before) is the room editor for Antonio's private Super Metroid Rebirth mod. You build rooms from the blocks, backgrounds, doors and pieces of Super Metroid, Zero Mission and Fusion, put in Samus, enemies, items, doors and lifts, and the editor turns the project into a mod that the Rebirth game loads.

Everything here is private and for home use. The games and their art belong to Nintendo. The ROMs, the pulled art (`pulled/`) and the built mods stay on the PC and never go on GitHub.

> **What is new in Metroid Command Center** (the new window, Find, the map of your rooms, Open in Photoshop or Aseprite, the Problems drawer): see also [editor/README.md](editor/README.md).

> **About the pictures in this README:** they show the real editor, but the rooms are drawn with plain stand-in blocks, because the game art only lives on Antonio's PC. On the PC the same screens show the real game art.

## Contents

1. [What you need](#1-what-you-need)
2. [Start the editor](#2-start-the-editor)
3. [The window](#3-the-window)
4. [Projects and rooms](#4-projects-and-rooms)
5. [Room blocks: build the walls and floors](#5-room-blocks-build-the-walls-and-floors)
6. [Select, move, turn and recolor](#6-select-move-turn-and-recolor)
7. [Loose pieces](#7-loose-pieces)
8. [Background](#8-background)
9. [Doors and passages](#9-doors-and-passages)
10. [Samus start, lifts, launcher, enemies and items](#10-samus-start-lifts-launcher-enemies-and-items)
11. [Templates](#11-templates)
12. [Menus: the Status, Map and Title screens](#12-menus-the-status-map-and-title-screens)
13. [Import your own pictures](#13-import-your-own-pictures)
14. [Check room, Make mod and Play](#14-check-room-make-mod-and-play)
15. [Keys and mouse](#15-keys-and-mouse)
16. [Tools next to the editor](#16-tools-next-to-the-editor)
17. [The art folder](#17-the-art-folder)
18. [What is tested and what is not](#18-what-is-tested-and-what-is-not)

## 1. What you need

- Windows, with the project at `R:\GameDev\SuperMetroidRebirth`. The editor lives in its `editor` folder.
- Python 3.12, started with `py -3.12`, with Pillow and NumPy.
- The Rebirth game in `game\`, with your own Super Metroid ROM, the only one it accepts.
- The art pulled from your own Zero Mission and Fusion ROMs in `pulled\`. The scripts in `zm\` make it; `NOTES.md` lists the order to run them.

Folders the editor uses, all under `R:\GameDev\SuperMetroidRebirth`:

| Folder | What is in it |
|---|---|
| `editor\` | the editor (`editor.py`, `page.html`, `look.py`, `screens.py`) and its tools |
| `editor\projects\` | your projects, one `.json` file each |
| `editor\projects\older\` | older copies the editor keeps by itself |
| `pulled\` | the art of the three games, and `pulled\custom\` for your own pictures |
| `mods\` | the mods the editor makes |

## 2. Start the editor

1. Double-click `editor\Metroid Command Center.bat` (`Room Editor.bat` does the same).
2. A small black window opens (the editor's server), and then the editor opens in its own Edge window. If Edge is missing, it opens in your normal browser at `http://127.0.0.1:8778`.
3. Leave the black window open while you work. Closing it stops the editor.

The same from PowerShell:

```powershell
cd R:\GameDev\SuperMetroidRebirth\editor
py -3.12 editor.py --open
```

Starting it a second time only brings back its window. The editor can only be reached from your own PC.

**When another program uses port 8778:** the editor first asks whatever answers on 8778 whether it is the room editor. If it is another program, such as a bot's web page, the black window says which program it is and the editor starts on the next free port (8779, 8780 and so on, up to 8797), and opens its window there. A second start finds the editor on that port too. To start on a port of your own choice: `py -3.12 editor.py 8790 --open`.

To see which program has a port, in PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 8778 -State Listen | ForEach-Object { Get-CimInstance Win32_Process -Filter "ProcessId=$($_.OwningProcess)" | Select-Object ProcessId,Name,CommandLine }
```

The editor remembers the last project you opened for each address. On a new port it opens three games first; pick your project in the list once.

The editor saves by itself after every change. It also keeps an older copy of the project for every ten minutes of work, the newest 20, in `editor\projects\older\`.

## 3. The window

![The editor window, with six parts numbered](docs/pictures/01_overview.png)

1. **Menu row and top bar:** File, Edit, View, Room, Tools and Help (every command with its key; Help also opens the GitHub page). Below them Undo, Redo, the Project list, New project, the Room list (jumps to any of your rooms), the **Find** box (Ctrl+K), and on the right **Play test** (F5), **Make mod** and **Save** (Ctrl+S).
2. **Left side:** the **World map** of your rooms (click one to open it, **Pop out** or M for the big map), **My rooms** with New room, Delete room and Duplicate room, and **Room contents**: the doors, enemies, items, pictures and the rest in the open room, each with a count. Click one to select it.
3. **The room:** the tools in a row above it (Select V, Stamp B, Erase E or X, Pick up C, Block type K, Door D, Enemy N) and the **Show** options. The thin orange lines mark the screens (16 x 16 blocks each). The line under the room shows the room's size, the block under the mouse, its screen, what the tool does, the zoom and "Saved".
4. **Right side:** the **Inspector** (what is selected: its place, for an enemy its health, touch damage and drops, its colors, Open in Photoshop or Aseprite; and **This room**: name, size, shift, music). Below it **Pieces & enemies**: the tabs Room blocks, Loose pieces, Background, Doors, Templates, Menus and Enemies & items, with a **Filter** box. This is where you pick what to put in the room.
5. **Bottom drawer:** **Problems** (the same check Make mod does, after every save, each with **Go to**), **Changes** (what changed in each room since the project was opened), **Log**, and **Check room**. **Hide** folds it away.
6. **Status bar:** the project, the git branch, when it was last saved and how many pictures are loaded.

Show options above the room:

- **Pictures, Doors, Enemies:** hide loose pieces, doors and lifts, or enemies and items, to see what is under them. Hidden things cannot be clicked either.
- **Grid:** shows the block grid.
- **Block types:** shows what each block does (solid, breakable, slope) instead of only how it looks.
- **Replace:** on by default. A piece you put down on another one takes its place. Off, they pile up.
- **Zoom:** half to 8 times. Ctrl + mouse wheel and Ctrl + plus or minus also zoom, around the spot under the mouse. Ctrl + 0 goes back to 2 times. Only the room zooms; the menus keep their size.

## 4. Projects and rooms

**Start a project**

1. Click **New project** in the top bar.
2. Type a name and press OK. Letters and numbers work best.
3. Switch between projects with the **Project** list in the top bar.

**Add and set up rooms** (left side, under My rooms)

1. **New room** adds an empty room.
2. Click a room in the list to open it.
3. On the right, open **This room** in the Inspector and type its name.
4. Set its size in screens across and down (1 to 8 each), then click **Set**. The game takes 50 screens at most in one room.
5. **Shift** with the arrows moves everything in the room one block in that direction.
6. Pick its **Music**.
7. **Duplicate room** makes a full copy right after the open room, with new names for everything in it and without the Samus start. Links to other rooms are dropped. It is the quick way to make the other end of a lift.
8. **Delete room** removes the open room, after asking first.

## 5. Room blocks: build the walls and floors

![The Room blocks tab with a part picked, the room you pick from under it](docs/pictures/02_room_blocks.png)

**Copy blocks from a game room**

1. Open the **Room blocks** tab on the right, under Pieces & enemies.
2. Pick a game (Zero Mission, Fusion, Super Metroid, or My own) and an area.
3. Click a room in the small pictures. It opens big below them.
4. Drag over the part you want in the big picture. An orange box shows what you took.
5. With **Stamp** on (B), click in your room to put it down. Click again to put down more copies.
6. Before you click, H flips the piece in your hand, F turns it upside down and R turns it.

Each block keeps what it does in the game: solid, slope, breakable and so on.

**Copy a whole room:** pick a game room in Room blocks and click **Copy whole room**. It asks first, then replaces the blocks of your open room with a full copy of that room, with its background. Doors and enemies are not part of it, so you put your own.

**Make it a loose piece:** after dragging over a part, this button makes it a picture you can turn, resize and lay over other blocks (see [Loose pieces](#7-loose-pieces)). Use it when you want art on top of other blocks, because a spot in the grid holds only one block.

**Other tools for blocks**

- **Erase** (E): click or drag to take blocks away. It also removes doors, passages, enemies and items, but not the Samus start.
- **Pick up** (C): drag over blocks in your own room to pick them up as a piece in your hand, then click to put copies down.
- **Block type** (K): paint what a block does without changing how it looks. Pick the kind in the list next to it: Air, Solid, Shoot to break, Bomb to break, Speed booster, Crumbles underfoot, Power bomb, Super missile, Spikes, and the slopes.

## 6. Select, move, turn and recolor

Turn on **Select** (V). A click takes what lies on top: a front piece, then a door or thing, then a piece on the blocks, then a block, then a piece behind. A white box shows what is under the mouse, and a thick orange box shows what is selected.

**Selected blocks**

![Eight by three blocks selected, with Flip, Upside down, turn, Copy, Delete and the What they do menu](docs/pictures/03_blocks_selected.png)

1. With Select on, click a block or drag a box over several.
2. Drag them to move them, or use the arrow keys.
3. **Flip**, **Upside down**, **-90** and **+90** (or H, F and R) turn them. Steep slopes turn with them; gentle slopes laid on their side become plain solid, because the game has no such slope.
4. **Copy** (Ctrl+D) puts a copy in your hand. **Delete** (Delete or Backspace) removes them.
5. The menu under them sets **what they do** for all of them at once. How they look stays.

**A selected loose piece**

![A loose piece selected, with its place, size, layer, order and color settings](docs/pictures/05_piece_selected.png)

- Drag it to move it. The round handle turns it, the square handle resizes it.
- Type its X, Y, Angle and Size, or use the arrow keys (Shift moves 16 at a time).
- The layer menu sets where it is drawn: behind the blocks, on the blocks (behind Samus), or in front of everything.
- **To front**, **Up**, **Down**, **To back** (or ] and [) change which piece is on top.
- **Lock it, clicks go through** keeps it from being picked by mistake.
- **Copy** (Ctrl+D) makes a copy next to it.

**Colors** (for blocks, loose pieces, templates and the background)

- The color wheel: drag the dot around for the hue and outward for more color. The hex box does the same with a color code.
- Sliders for Hue, Saturation, Brightness, Contrast, Level (middle tones), and Blur (0 to 8 pixels).
- **Reset colors** brings the picture's own colors back.
- **Make black see-through:** the black in that picture becomes clear, only for what is selected. Click again to bring the black back. Gray parts can't be colored with the wheel.

## 7. Loose pieces

![The Loose pieces tab with Fusion plants, rocks and pipes](docs/pictures/04_loose_pieces.png)

Loose pieces are pictures that sit freely in the room: plants, rocks, pipes, cave parts, enemies as pictures, story pictures and more, from Zero Mission and Fusion. The game does not bump into them; they are only art.

1. Open the **Loose pieces** tab.
2. Pick a game, a kind and a folder.
3. Click a piece, then click in your room. Hold Shift to keep it in your hand and put down more.
4. Select it to move, turn, resize, recolor and layer it (see [section 6](#6-select-move-turn-and-recolor)).

Pieces cut from room blocks snap to the block grid when you move or turn them (hold Alt to move them freely). Other pieces snap only while you hold Shift.

All the loose pieces of the open room are listed on the left under Room contents, Pictures. Click one there to select it.

## 8. Background

![The Background tab, with the color settings for the room's background on the right](docs/pictures/06_background.png)

The background shows through the open parts of the room.

1. Open the **Background** tab.
2. Click a background to put it behind the whole room.
3. **No background** takes it away. **Same as the room in Room blocks** uses the background the game itself has in the room that is open under Room blocks.
4. **Moves slower than the room** makes it scroll slower, like a far background in the game.
5. **Hangs at the bottom (sky)** is for sky pictures that hang from the bottom of the room.
6. Its colors are in the Inspector on the right, the same as for pieces.

**Free move:** turn it on, click a background, then click in the room. The background is then a picture of its own behind everything else, at the spot you clicked, and you can drag it anywhere, also through blocks. Its empty black border is cut off.

## 9. Doors and passages

![The Doors tab, with a door selected on the right](docs/pictures/07_doors.png)

**A door to another room**

1. Open the **Doors** tab.
2. Choose **Side to side** for a door in a wall, or **Up and down** for one in a floor or ceiling.
3. Click a door picture, then click in your room. It snaps to the nearest side of a screen (the orange lines). A side door can stand at any height; a floor or ceiling door at any spot across.
4. Select the door. On the right:
   - **Opens with:** any shot (blue), missiles (red), super missiles (green), power bombs (yellow) or nothing (it stands open).
   - **Leads to...:** the door it connects to. It can also make the matching door in another room.
5. Linked doors must face each other (a left door leads to a right door, a top door to a bottom door) and stand at the same height (or the same spot across) in their screen. Check room and Make mod tell you when they don't.

**Ready-made passage, hatch on both sides:** a 4 x 4 block passage with a hatch on each side. Put it anywhere inside the room, in a wall or a floor. It clears its own way and needs no "Leads to".

**Only a picture:** with the box at the bottom on, a door is only a picture you can turn, resize and put anywhere. It does not open.

In the game the hatch is always the game's own in that color. The look you pick is the tube behind it.

## 10. Samus start, lifts, launcher, enemies and items

![A lift selected in Room 4, with Goes up and Leads to on the right](docs/pictures/08_lift.png)

Everything here is in the **Enemies & items** tab on the right (N, or Enemy above the room). Click it, then click in your room. A selected enemy shows its health, touch damage and drops from the game's own file.

- **Samus start:** where a new game begins. Keep exactly one in the whole project. Saved games also begin at the start as it is now.
- **Ball launcher:** the Zero Mission launcher. Select it to set its speed with the slider (3 to 15, 7 to begin with).
- **Door:** a door you then set up as in [section 9](#9-doors-and-passages).
- **Lift:** select it and set **Goes up** or **Goes down** and **Leads to...** a lift that goes the other way in another room. Arrow keys slide it a pixel at a time sideways (Shift: a block) and a block up or down. Two lifts in one room don't work in the game, so the check refuses that link.
- **Enemies** and **Items:** the game's own, placed the way its own rooms place them.

## 11. Templates

![The Templates tab with four saved templates](docs/pictures/09_templates.png)

A template is a part of a room saved with everything in it: blocks, loose pieces, doors and items.

1. Open the **Templates** tab.
2. Click **Save a part of my room**, then drag over the part in your room.
3. With **Save whole screens** on, it takes whole screens (the orange lines). Off, it takes exactly what you dragged.
4. Click a template in the list, then click in a room to put it down. It slides block by block and may hang over the edge of the room (the part outside is cut off). Up and down it settles on a screen line within 2 blocks; hold Alt to stop that. **Snap to the orange lines** puts it in whole screen steps.
5. Everything in the copy is separate: you can pick, move and erase each part. A template put down over a filled spot replaces the loose pieces there.
6. Under each template: **Rename** and **Delete**. Its colors (set while it is selected) go into the next copy you put down.

## 12. Menus: the Status, Map and Title screens

![The Menus tab with the Status screen and its parts (stand-in pictures)](docs/pictures/10_menus.png)

The Menus tab shows the game's pause screens and title screen as the game draws them in a wide window, and lets you put your own pictures in them.

1. Open the **Menus** tab.
2. Pick a screen: **Status (Samus)**, **Map** or **Title**.
3. Under **Pictures on this screen**, pick a part, or click it in the big picture.
4. Under **Put a picture in it**, click a picture from Zero Mission, Fusion or My own, or **Import my own picture**.
5. Drag your picture on the screen to move it. Set its **Size** in percent; **Fit** puts it back in the middle as big as fits.
6. **Move things** moves groups on the Status screen: Samus' body, Beams, Suits, Ball/bombs/screw attack, Boots.
7. **Back to the game's own** undoes a part.

Settings for a picture of yours:

- **Keep the old picture under it** and **Make black see-through.**
- **Darker** (0 to 90 %): makes your picture darker so the white words on it are easy to read.
- **Hide the game's words on it**, for a picture that has its own words, and **Hide this part.**
- Only for the Status page ("Page and boxes"):
  - **Put the game's list frames on top:** the boxes around SUPPLY, SUIT, MISC., BEAM and BOOTS come back over your picture, with their black insides see-through.
  - **Make the reserve tank box see-through:** the black box under SUPPLY, which the game draws when you have no reserve tank, shows your picture through it.
  - **Hide the reserve tank:** the box, the bar and the arrow at the left side all go away.

A picture as big as the whole page (256 x 256) goes on at 100 %, and picking a picture again keeps your settings.

**Your own Status and Map pictures with the game's buttons hidden:** when the button bar, the Map and Samus buttons and the Exit button are hidden and both pages have a picture of yours, mouse clicks move up to the top row: left is L (settings), the middle is the way out, right is R (Status or Map). This is made for a 16:9 window. What L and R do is part of the game's code and can't be changed here.

**Moving Samus on the Status screen:** see `samus_glow.py` in [Tools next to the editor](#16-tools-next-to-the-editor).

The page picture is drawn over the button bar in the game, so it stops at row 200. REBIRTH and PRESS START on the title screen, the list of saves and the options are drawn by the game's code and can't be changed here.

To check the Status screen of a project, and to bring a lost Menus setting back, see [Tools next to the editor](#16-tools-next-to-the-editor).

## 13. Import your own pictures

**Import my own picture** is in Room blocks, Background, Doors, Templates and Menus. You can also drop a picture file on it.

| Where | What happens to your picture |
|---|---|
| Room blocks | It becomes a sheet of blocks under the game "My own". Clear parts stay open. **Solid blocks** on: mostly filled blocks are solid. |
| Background | A background of your own. Over 1024 pixels, it offers to make it one screen high. |
| Doors | A door look, 32 x 64 pixels: the left half is the hatch, the right half the tube. In the game the hatch stays the game's own. |
| Templates | It is cut into 16 x 16 blocks. Clear parts stay open. **Solid blocks** works the same as above. |
| Menus | A picture for the part that is picked. |

- Pictures that were blown up (every 2 x 2 or 3 x 3 square one color) are found, and the editor offers their real size.
- Importing a name you already have asks whether to replace it, also where you used it, or keep both.
- Your pictures are saved in `pulled\custom\`. Replaced ones go to `pulled\custom\older\`.
- **Delete** next to each import box removes one of your own pictures after a Yes/No question. It moves to `pulled\custom\deleted\`, and rooms that use it keep it. The games' pictures can't be deleted.

## 14. Check room, Make mod and Play

![Check room found nothing wrong](docs/pictures/11_check_room.png)

1. **Check room** looks for doors that lead nowhere, gaps too high to jump, hidden pieces and more, and lists them. "Nothing looks wrong" means it found nothing.
2. **Make mod** builds the mod in `mods\room-editor-<project>\` and a zip next to it. Errors stop it and say what to fix in plain words, for example "Place a Samus start in one room" or a door that must lead to a door on the other side. Warnings only tell you something.
3. **Play test** (F5) saves, builds the mod and starts the game with it. In the game choose a new game, then your project's name. Saved games of the project are pointed to the Samus start as it is now; the old save file is kept in `game_saves_backup\`.

To play a mod later without the editor: in the game, MODS > IMPORT, then pick the zip.

The editor also draws every room of the project to `editor\projects\pictures\` and writes a report there, `PROJECT.txt`, a moment after every save. Check room runs the same check.

## 15. Keys and mouse

| Key | What it does |
|---|---|
| B | Stamp |
| E or X | Erase |
| D / N | the Doors tab / the Enemies & items tab |
| M | the map of your rooms |
| Ctrl+K | Find |
| Ctrl+S | Save |
| F5 | Play test |
| ? | the list of keys |
| C | Pick up |
| K | Block type |
| V | Select |
| Esc | Select, with nothing selected |
| H / F / R | flip / upside down / turn (the piece in your hand, selected blocks, or a selected piece) |
| Arrow keys | move selected blocks, a selected piece (Shift: 16 pixels) or a selected lift |
| [ and ] | a selected piece one step back or forward |
| Delete, Backspace | delete what is selected |
| Ctrl+Z / Ctrl+Y | undo / redo |
| Ctrl+D | copy the selected blocks or piece |
| Ctrl + wheel, Ctrl + plus / minus | zoom the room |
| Ctrl+0 | zoom back to 2 times |
| Shift | while putting down: keep the piece in your hand; while dragging a piece: snap it |
| Alt | while dragging a cut piece: let it go anywhere; while putting down a template: no settling on screen lines |

## 16. Tools next to the editor

Run them from PowerShell in `R:\GameDev\SuperMetroidRebirth\editor`.

**look.py**, the editor's eyes. It draws every room of a project and writes what is in it and what looks wrong:

```powershell
py -3.12 look.py three_games
```

**samus_glow.py** (or double click `Samus Glow.bat`) makes Samus and the words ENERGY, MISSILE and P-BOMB change color on the Status screen, runs a red wave over the pink squares behind her, runs the title bars (BEAM, MISSILE, BOMB, SUIT, MISC) through the five blues of the screen, puts `art/ui/metroid_logo.png` in place of the small METROID word, and moves CONFIG and STATUS on the Map screen the same way. It reads your own Status picture and never changes it. The numbers at the top of the script set how far the colors go, how pale and bright they get, and the speed; `ON=False` stops it. It writes a `preview.gif` to look at before you press Play. The Status screen stands still until Samus owns an item of that page. For the moving words on the Map screen, the map can be scrolled a little further up and down than before.

```powershell
py -3.12 samus_glow.py
```

**menus_check.py** draws the Status screen of a project before and after the Menus page fixes (Darker, list frames, reserve box) and checks it:

```powershell
py -3.12 menus_check.py three_games
py -3.12 menus_check.py three_games --dark 40
py -3.12 menus_check.py three_games --file projects\older\three_games_1229_0250.json
```

- It writes `projects\pictures\menus_status_before.png` and `menus_status_after.png`.
- It prints ALL CHECKS PASSED only when every check passed, and otherwise what failed.
- When the project has no picture of yours on the Status page, it lists the older copies that do.
- It does not change the project.

**menus_restore.py** brings only the Menus tab setting back from an older copy of a project. Rooms and everything else stay as they are now.

1. Close Metroid Command Center first. An open editor page would save over the restored file.
2. Run it with the project and the older copy:

```powershell
py -3.12 menus_restore.py three_games projects\older\three_games_1229_0320.json
```

3. It copies the project as it is now to `projects\backup_MMDD_HHMM_before_menus_restore\` first.
4. It stops without changing anything when the project already has a different Menus setting.
5. It prints RESTORED only after reading the file back and finding the setting in place.
6. Then check it with `py -3.12 menus_check.py three_games`.

**zm\ scripts** pull the art and music out of your own Zero Mission and Fusion ROMs into `pulled\`. `NOTES.md` has the order to run them and what each one makes.

**editor\older_code\** holds the editor's code as it was before each big change, so any change can be looked at or undone.

## 17. The art folder

`art\` holds pictures made for the game. The pink backgrounds are taken out, so the logo, the game over screens and the sprites are see-through. None of them has been tried in the editor or the game yet.

**Room backgrounds** (`art\backgrounds\`, 1344 x 756): `broken_tank_room.png` and `lab_console_room.png`.

<img src="art/backgrounds/broken_tank_room.png" width="400" alt="Broken tank room"> <img src="art/backgrounds/lab_console_room.png" width="400" alt="Lab console room">

**Title logo and game over screens** (`art\ui\`): `title_logo.png`, `game_over_screen.png` and the all-red `game_over_screen_red.png`, of which `red_glow.py` uses the all-red one and the logo: five reds run through GAME OVER, PRESS START and the red parts of the title logo, in front of the two rooms of `art\backgrounds` with moving lights (run by `Samus Glow.bat` too; not seen in the game yet), and `metroid_logo.png`, which `samus_glow.py` puts on the Status screen. The logo reads "SUPER METROID RAMPAGE", while the project is called Rebirth.

<img src="art/ui/title_logo.png" width="400" alt="Title logo"> <img src="art/ui/game_over_screen_red.png" width="400" alt="Game over screen, all red">

**Sprites** (`art\sprites\`): 4 frames each of a Metroid, an explosion and a heart monitor, and a looping preview GIF of each.

<img src="art/sprites/metroid_preview.gif" alt="Metroid, moving"> <img src="art/sprites/explosion_preview.gif" alt="Explosion, moving"> <img src="art/sprites/monitor_preview.gif" alt="Heart monitor, moving">

How they can go into the editor today:

- **Backgrounds:** Background tab > Import my own picture. They are bigger than 1024 pixels, so it offers to make them one screen high.
- **Title logo:** Menus tab > Title > Logo > Import my own picture.
- **Game over screen:** the Menus tab has no game over screen yet.
- **Sprites:** the Loose pieces tab only lists the art pulled from the games, so there is no place for your own sprites as pictures yet. Importing them in Templates cuts them into 16 x 16 blocks. They are also much bigger than the game's own sprites.

## 18. What is tested and what is not

`NOTES.md` keeps the full, dated record of every change and what was seen in the real game. In short:

- Seen in the real game: rooms with backgrounds and loose pieces behind and on the blocks, passages up and down and across, lifts both ways with no holes in the shafts, Samus' whole boots at the bottom of a room, loading past the entry point error.
- Not seen in the game yet: the front layer, the slower-moving background, the new Menus tab screens and their page fixes, own door pictures, recolored blocks, and loading a save after moving the start.
- Seen in the real game, 2026-12-29: the title loads again after the hidden words crash, and the Map and Status pages open. Not seen in the game yet: the clicks on the top row, the hidden reserve tank arrow, and the moving Samus.
- The Menus page fixes were tested in the cloud with stand-in pictures only, not with the real game pictures.

The pictures in this README were made by running the editor with stand-in blocks; they show the editor's real buttons and panels, not the game art.
