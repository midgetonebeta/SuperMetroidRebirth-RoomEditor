# Metroid Command Center

The room editor for Super Metroid Rebirth mods (it was called "Room editor" before).
You build rooms from the pictures of Super Metroid, Zero Mission and Fusion, put doors, lifts, enemies and items in them, and make a mod the game loads.

Private. The game, the ROMs and all pulled art stay on this PC: none of it goes to GitHub.
The pictures on this page were taken from a test copy with every game picture hidden (the grey stripes).

![The whole window](../docs/pictures/command_center_layout.png)

## Start it

Double-click `editor/Metroid Command Center.bat` (`Room Editor.bat` still works too).
It runs `py -3.12 editor.py --open`, which serves the page at http://127.0.0.1:8778 (only this PC can reach it) and opens it in its own Edge window.
If another program has port 8778, it says which one and takes the next free port. An editor already running with older code is stopped and started again.

Needs: Python 3.12 with Pillow, the game unpacked in `game/`, and the pulled art in `pulled/`.

## The window

- **Menu row**: File, Edit, View, Room, Tools, Help. Every command is also in a menu, with its key. View shows `on` / `off` next to each toggle. Help has the keys, the GitHub page and this README on GitHub (the private repo: sign in to GitHub in the browser first).
- **Top bar**: Undo, Redo, Project, New project, Room (jump to any of your rooms), the Find box, then **Play test**, **Make mod** and **Save**.
- **Left dock**
  - **World map**: a small map of your rooms. Click a room to open it. **Pop out** (or M) opens it big.
  - **My rooms**: New room, Delete room, Duplicate room.
  - **Room contents**: Doors, Enemies, Items, Pictures (loose pieces) and Other (start, launcher), each with a count. Click one to select it in the room; the view scrolls to it. A door or lift that leads nowhere says so.
- **Middle**
  - **Tools**: Select (V), Stamp (B), Erase (E or X), Pick up (C), Block type (K) with its list, Door (D) and Enemy (N) open those lists on the right.
  - **Show**: Pictures, Doors, Enemies (and items), Grid, Block types. Hidden things cannot be clicked either.
  - **Status line** under the room: block under the mouse, screen number, zoom, snap.
- **Right dock**
  - **Inspector**: what is selected. For an enemy: where it is (block and screen), health, touch damage, drops and death drops, read from the game's own file. Then "Saved at ... / rooms changed since opened", and **This room** (name, size, shift, music).
  - **Pieces & enemies**: the old left tabs (Room blocks, Loose pieces, Background, Doors, Templates, Menus) plus **Enemies & items**. The **Filter** box hides everything in the open tab that does not match.
- **Bottom drawer** (Hide / Show)
  - **Problems**: the same check Make mod does, run after every save. Errors stop the mod, warnings do not. **Go to** opens the room and selects the thing.
  - **Changes**: what changed in each room since the project was opened.
  - **Log**: every message of this session.
  - **Check room**: the longer check (gaps too high to jump, hidden pieces).
- **Status bar**: project, git branch, last saved, pictures loaded.

![Enemy selected, View menu open](../docs/pictures/command_center_enemy_menu.png)

## Find (Ctrl+K)

Searches your rooms, everything in them, enemies and items, the rooms of the three games and the loose pieces.
Numbers work too: `contact damage 50`, `health 30`, `drops missile`. A number only matches that whole number.
Up and down choose, Enter goes there, Esc closes. An enemy you pick is in your hand: click in the room to put it down.

![Find](../docs/pictures/command_center_find.png)

## Map of my rooms (M)

One square is one screen. Yellow lines join doors (solid) and lifts (dotted) that lead to each other; a white X is one that leads nowhere; a dashed border means two rooms lie over each other on the map.
Click a room to open it, drag it to move it (Ctrl+Z undoes it). The places are kept in the project (`room.map`) and only help you; the game is not changed by them.

![Map](../docs/pictures/command_center_map.png)

## Open in Photoshop or Aseprite

Under the Inspector (a loose piece or the background) and under the room picture in Room blocks: **Open in Photoshop**, **Aseprite**, **Select editor**.
The first time, **Select editor** (or the program's own button) opens a Windows file box: pick `Photoshop.exe` or `Aseprite.exe`. The paths stay in `editor/image_editors.json` on this PC only.
Before a picture is opened, a copy of it as it was goes to `pulled/custom/older/edited/`. Save it in the other program under the same name as PNG, come back to the editor window, and it is shown new.
A loose piece cut out of a room opens the whole room picture.

## Make mod and Play test

**Make mod** checks the project and writes `mods/room-editor-<project>/` and a zip of it. **Play test** (F5) does the same and starts the game with the mod; press it only when the game is closed.
The editor saves by itself a moment after every change; **Save** (Ctrl+S) saves at once. Older copies: `editor/projects/older/` (one every ten minutes, the newest 20).

## Keys

| Key | Does |
| --- | --- |
| V B E/X C K | Select, Stamp, Erase, Pick up, Block type |
| D, N | Doors list, Enemies & items list |
| M | Map of my rooms |
| Ctrl+K | Find |
| Ctrl+S, F5 | Save, Play test |
| Ctrl+Z, Ctrl+Y | Undo, Redo |
| Ctrl+D | Duplicate the picked blocks or the selected thing |
| Del / Backspace | Delete what is selected |
| H, F, R | Flip, upside down, turn |
| Arrows | Move what is selected (Shift: a whole block) |
| Ctrl + wheel, Ctrl + / -, Ctrl+0 | Zoom the room, normal zoom |
| ? | This list in the editor |

## Files

- `editor.py`: the local server: rooms, pictures, check, Make mod, Play test.
- `page.html`: the whole window.
- `look.py`: draws the project's rooms to `projects/pictures` and lists what looks wrong. `screens.py`: the Menus tab.
- `older_code/`: copies of the code from before each change.
