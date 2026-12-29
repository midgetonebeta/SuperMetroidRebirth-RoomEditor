# Super Metroid: Rebirth, notes (2026-12-28)
Asked for by Antonio: use it as a base, put an own character in, try the ball mechanics.
- `download/` original zip v2.2.1 (sha256 96d448c0..., same as on GitHub), `game/` unpacked, `source/` code v2.2.1, `wiki/` guides. Nothing started yet.
- Needs Antonio's own ROM: Super Metroid Japan/USA NTSC v1.0 (.smc or .sfc). None found on R:, and Claude does not download ROMs.
- No license file in the project: fine to mod at home, NOT a base for a game that gets published. Metroid itself is Nintendo's.
- Mods: characters = sprite set (72x72 pictures per pose, SpriteSomething sheets can be imported); own rooms, objects, items, abilities as data (JSON); code in Luau.
- Plan: 1 start the game with the ROM. 2 test mod: one room, ball, launcher, golf hit, domino, door. 3 own character instead of Samus. Later move what is fun into Antonio's own Godot game.

## Second idea from Antonio (2026-12-28), only an idea
AM2R the way DoctorM64 supposedly planned it: Zero Mission suit, a part where you lose the suit, custom missions, gun combinations. Private.
Found: official 1.2 was in work and streamed, ended Sept 2016 by a takedown; community AM2R has Fusion suit/difficulty, New Game+, randomizer, palettes. NOT found: suit loss, missions, gun combinations (maybe the 1.2 dev stream or the old forum).
Suggested: build it as Rebirth mods. AM2R community code: github AM2R-Community-Developers/AM2R-Community-Updates (archived, undocumented, own license).
Metroid Fusion on PC: sweatyeggs69/MetroFuse, UwUCammie/Metroid-Fusion-PC (own USA ROM, sprite packs); not as moddable as Rebirth.
2026-12-28 18:53: Antonio's ROM is in download/ and is the exact supported one (sha256 12b77c4b..., same as SupportedCartridge.cs). Asked for the OK to run the exe. Never put the ROM on GitHub.
2026-12-28 18:5x: Antonio started the exe, assets are being made (86 %, 11,311 files). So running it is fine with Antonio. Only this one ROM works, GBA ones don't.

## Merge idea (Antonio, 2026-12-28): Super Metroid + Zero Mission + Fusion in one game
Can't join the engines: Rebirth = Godot/C#, kalasyan/metroid-zm-recomp = GBA C code (metroidret/mzm decomp), MetroFuse = converted GBA code. Way: Rebirth as base, bring looks, moves, rooms over as mods from Antonio's own ROMs (decomps metroidret/mzm + mf show where the data sits).
First proof: one elevator, one ZM room, one ball launcher. Needs own ZM USA ROM (sha1 5de8536afe1f0078ee6fe1089f890e8c7aa0a6e8). Asked if it goes on the list. Private only.
Antonio 2026-12-28: "Not now" to the test room. Reason: "I have to find the files first". Wait for the Zero Mission (and Fusion) USA ROMs, then check them and ask what first.
2026-12-28 19:1x: all three ROMs in game/ and exact (ZM USA 5de8536a..., Fusion USA ca33f434..., SM JU da957f0d...). Test room now on the list after the Legato fights. Never share or push the ROMs or game/assets.

## 2026-12-28 test room (first version made, NOT played yet)
- `zm/build_mod.py` makes `mods/zm-test/` and `mods/zm-test.zip` from Antonio's own Zero Mission ROM: Kraid room 6 (16x32 blocks), a Super Metroid lift room, the launcher (`code/zm_launcher.luau`: speed 7, charge 32 updates, set in `objects/zm_launcher.json`).
- To play: MODS > IMPORT > zm-test.zip, then NEW GAME > "Zero Mission test". Or start the game with `--mod="R:\GameDev\SuperMetroidRebirth\mods\zm-test"`.
- `zm/zmdraw.py` draws any Zero Mission room (`py -3.12 zmdraw.py out.png kraid:6`), `zm/zmsprite.py` puts the launcher's pictures together.
- Floor `solid` numbers rise 0..15 to the right for ground going up to the right; a lift's platform is flush with the floor row.
- Left out for now: enemies, doors, the backdrop layer. Checked only: all files exist, JSON reads, layout matches the room.
- Private: the zip holds Nintendo's pictures, never share or push it.

## 2026-12-28 art and music pulled out of Zero Mission and Fusion (`pulled/`, open `pulled/index.html`)
- Scripts in `zm/`: rip_rooms, rip_sprites, rip_samus, rip_music (Zero Mission, names from the mzm notes) and rip_fusion_rooms, rip_fusion_sprites, rip_fusion_samus, rip_fusion_music (Fusion, tables found in the ROM). `make_index.py` makes the page.
- Fusion addresses (USA): room lists 0x79B8BC, tilesets 0x3BF888, common tiles 0x3F28C8, common colours 0x40801C, sprite pictures 0x79A5D8, sprite colours 0x79A8D4, songs 0xA8D3C, Samus colours 0x28DD7C (fusion, varia, gravity, omega, 32 bytes each).
- Music WAVs carry a loop marker, which Rebirth reads. Made by my own player of the GBA format, no reverb, NOT checked by ear.
- Missing: moving tiles (water, lights) and the far background layer in rooms, Samus' arm cannon tip (separate in Zero Mission), about 570 Fusion animations that lie away from their picture block, names for Fusion songs and enemies, title/ending art.
- Private: never share or push `pulled/`.

## Room editor (2026-12-28)
- `editor/Room Editor.bat` opens it (editor.py on 127.0.0.1:8778 + page.html). Projects: `editor/projects/*.json`, older copies in `projects/older`.
- 989 source rooms from the three games. Pieces keep what their blocks do. Doors sit at row 6 of a screen, like every side door of the game.
- Make mod writes `mods/room-editor-<project>` + zip. Play builds and starts the game with it: only Antonio presses it.
- Sample project `three_games`: Zero Mission Kraid room 006 (launcher under the shaft) with a door to Fusion main deck 001. Files checked, NOT played yet.

## Zero Mission pulled completely (2026-12-28)
Look through it: `pulled/index.html`. Overview picture: `pulled/zero_mission_complete.png`. Count: `pulled/zero_mission/coverage.log` (3594 of 3599 data files that are not sounds read and drawn; left: 3 test/door pieces, 2 that are not art).
Order to redo it, from `zm/`: rip_rooms, rip_layers, rip_sprites, rip_samus, rip_scenes, rip_rest, rip_leftovers, rip_last, rip_nes, rip_instruments, coverage, make_index.
- rip_scenes: menus, maps, cutscenes, endings, Fusion gallery (follows the loading code of the mzm notes).
- rip_rest: moving figures of scenes, arm cannon, beams, effects, HUD. rip_leftovers: block sheet per tileset + glow gifs, hatches, letters, other languages, colour lists.
- rip_last: speed booster / shinespark / screw attack glow, 5 test rooms, 7 layers no room uses. rip_nes: tiles of the 1986 Metroid inside the ROM (colours are guesses, NES tiles hold only 4 shades).
- Not in the room editor yet: far backgrounds, moving tiles, test rooms.

## Fusion pulled completely (2026-12-28, evening)
- 18491 pictures, 99 moving gifs, 385 instrument recordings. 384 of the 386 packed picture blocks are drawn (0x573da4 is one tile repeated over a screen, 0x657f60 is empty). Overview: pulled/fusion_complete.png, page: pulled/index.html
- Redo order in zm/: fz, fcode, fanims, rip_fusion_rooms (kinds), rip_fusion_layers far / blocks / full, rip_fusion_screens, rip_fusion_sprites, rip_fusion_samus, rip_fusion_effects, rip_fusion_figures, rip_fusion_music, fcover, rip_fusion_leftovers, make_index, overview_fusion
- How the tables were found: fcode.py reads the game code and lists what is copied to video memory. Moving tiles 0x3C8D58 (71), sets 0x3C8F90, glowing colours 0x3E3764 (33), area maps 0x79BE5C, story picture pieces 0x79C3C8, SA-X colours 0x2B4344, enemy code 0x79A29C, letters 0x682FAC
- First enemy pass had only 3,114 of 10,921 animation frames: the scan was too strict. fanims.py is the right list.
- Not certain: some colours (pause screens, small menu sheets, 15 enemy variants borrow the movements of their sibling), enemies and songs have numbers, not names. Not pulled: the dialogue as text, story text windows. Art checked on overview sheets, not picture by picture.

## Loose pieces in the room editor (built 2026-12-28, was the priority 2 to do)
- Left side, "Loose pieces": all pulled art of Zero Mission and Fusion. "Make it a loose piece" does the same with a part of any room.
- In the project JSON each room has `pieces`: asset (path in pulled/ without .png), id, x and y (centre, pixels), angle (degrees, clockwise), scale, flipx, flipy, layer (behind / wall / front), z (order), crop, lock.
- `editor/look.py PROJECT` = Claude's eyes: draws every room to projects/pictures and writes projects/pictures/PROJECT.txt with all coordinates, a letter map and what looks wrong. Runs by itself 1.5 s after every save. Jump height 6 blocks is an estimate.
- In the mod: "wall" pieces are drawn into the block pictures, "behind" and "front" are one backdrop picture and its .front.png (the names the game's own rooms use). The game cannot turn or resize pictures itself, so they are drawn turned. They do not move and nobody bumps into them.
- Tested with the mouse in the browser and by putting a mod's pictures back together. NOT seen in the game yet, above all the front layer.

## Backgrounds in the room editor (2026-12-28)
- `zm/rip_editor_layers.py zero_mission|fusion` makes pulled/<game>/rooms_clear (rooms with see-through openings, the editor uses these), rooms_bg.json (which background each room has), background_parts (326 cut-out pieces of far backgrounds), back_decor (1,285 rocks, plants, pipes from behind the walls).
- Room JSON: `bg` = asset, sky (hangs at the bottom), far (moves slower). "Copy whole room" brings its background along. Super Metroid rooms still have black openings.
- In the mod: a normal background is drawn into the room's backdrop picture; "moves slower" is a repeating backdrop at 0.75, the speed the game's own rooms use most. Two backdrops at once (slower background plus loose pieces behind) is not seen in the game yet.

- 2026-12-28 Editor zoom: Ctrl+wheel, Ctrl +/- and the Zoom menu (half to 8) change only the room in the middle, menus keep their size; keeps the spot under the mouse. Ctrl+0 = 2x and resets the window zoom.

- 2026-12-28 21:36 FIRST SIGHT IN THE REAL GAME (Antonio photo): room r3 "Scarlet" with background main_deck_071 and pieces behind and in the wall shows and plays. Not seen yet: front layer, slower (far) background.

- 2026-12-28 Doors tab: 4 Super Metroid, 4 Zero Mission, 4 Fusion doors (zm/rip_doors.py -> pulled/<game>/doors, 32x64, hatch left). Door things have `look` and `colour` (blue red green yellow open). In the mod the hatch is always the game s own in that colour, the tube behind it is the chosen look (backdrop picture). Own hatch pictures would need a barrier of our own: not built. Fusion coloured hatches not found yet. Working doors still only on the outer edge, row 6 of a screen. Not seen in the game yet. Code before: editor/older_code.

- 2026-12-28 Doors now stand on the side of ANY screen (x 0 or 15 in a screen) and at any height (row 0-12 in a screen). From the engine code (DoorTransitionMode.Load): Samus keeps her place within the screen, so linked doors need opposite sides and the same height in their screen; check() stops the mod otherwise. "Leads to" can make the matching door in another room. Not played yet. Code before: editor/older_code/*_before_free_doors.*

- 2026-12-28 Doors tab: "Ready-made, hatch on both sides" = thing type `pass`, 4x4 blocks, anywhere inside a room, no link. Mod: two placed door_cap_<colour>_left/right definitions, tube in the backdrop, 4x4 blocks cleared; colour = left hatch, colour2 = right. Built correctly, not played yet. Code before: editor/older_code/*_before_passage.*

- 2026-12-28 Doors tab has "Up and down": passage with dir v (4x4, hatch on top and below) and doors with side top/bottom (row 0 or 15 of a screen, 3 rows cleared, linked doors same x in their screen). Checked against the 50 up/down doors of the game itself: same rows. Not played yet. Code before: editor/older_code/*_before_updown.*
- 2026-12-28 Erase also removes doors, passages, enemies and items (not the start); Backspace deletes the selected thing.
- 2026-12-28 Boxes: selected thing = thick orange box round all of it (was missing on passages), white under the mouse in Select, red in Erase. Erase button with something selected deletes it.
- 2026-12-28 Duplicate room button: full copy right after the open room, new ids, no start, links to other rooms dropped.
- 2026-12-28 Templates tab: saves a part of a room (blocks, loose pieces, doors, items; whole screens or free), kept in the project file as templates; pasted things are separate and can be erased. Clicking now picks the loose piece you see (layer and see-through pixels count), before it could pick a hidden one behind. Code before: older_code/page_before_templates.html
- 2026-12-28 Templates slide block by block and may hang over the room edge (cut off there); up and down they settle on a screen line within 2 blocks, Alt switches that off; Snap checkbox brings whole-screen steps back.
- 2026-12-28 Replace checkbox (on by default): a piece cut from room blocks takes the place of another one it covers at least half; decor only swaps with a decor piece of about the same size and place; stamped blocks remove cut pieces under them; a template pasted over a filled spot replaces the loose pieces there. Same layer only, locked pieces stay. Code before: older_code/page_before_replace.html
- 2026-12-28 FIRST REAL PLAY of Scarlet (2 floors, 3 passages): jumping, blocks, passages up/down and across all work. Open: the grille vents beside solid blocks (columns 28-29, 60-63, in the backdrop picture) flicker when Samus is near or the view scrolls. The built pictures are clean (checked by putting them back together). Guess, not proven: the game's own lights and shadows (LIGHTING), or its smooth scrolling on fine stripes. The engine part of the source (SMEngine) is not here.
- 2026-12-28 Lights off did not stop the flicker. Now everything behind the blocks (background, behind pieces, door tubes) is drawn into the block pictures, so the game moves one layer; no backdrop picture unless a front piece needs it or the background moves slower. Pixel for pixel the same as before, same blocks. If it still flickers it is the fine stripes themselves. Code before: older_code/editor_before_one_layer.py
- 2026-12-28 Select also takes stamped blocks: click one or drag a box, then drag to move, Flip/Upside down/-90/+90 (H F R), Copy, Delete, arrows. A cell may have a 5th number: quarter turns to the right, +4 when mirrored first (look.turned, page cell()). Steep slopes turn right, gentle slopes on their side become solid. A piece in hand turns with H F R too. A click takes: front piece, door/thing, piece on the blocks, block, piece behind. Not seen in the game yet. Code before: older_code/*_before_blocks.*
- 2026-12-28 Loose pieces cut from room blocks snap to the grid when put down, dragged and turned (Alt: free); other pieces only with Shift. Code before: older_code/page_before_snap.html
- 2026-12-28 Color sliders (hue, saturation, brightness) under Selected for templates, selected blocks and loose pieces. Stored as "h,s,b": template and piece .tint, block 6th value. A template's colors go into the next copy put down. Page uses the canvas filter, look.tint does the same sums (checked, within 1 step). Doors keep their colors. Not seen in the game yet. Code before: older_code/*_before_colours.*
- 2026-12-28 Contrast and Level (middle tones, black and white stay) added to the color sliders; color text is "h,s,b" or "h,s,b,c,l". Page and look.py match within 1 step. Code before: older_code/*_before_contrast.*
- 2026-12-28 Blur slider (0 to 8 px), 6th number of the color text. The whole source picture is blurred, then blocks are cut from it, so neighbours join. Code before: older_code/*_before_blur.*
- 2026-12-28 Color wheel and hex box: the dot is the main color of the selected thing; wheel or hex finds the Hue and Saturation slider values that bring that main color there (brightness stays). Nothing new is stored. Fully gray parts cannot be colored this way. Code before: older_code/page_before_wheel.html
- 2026-12-29 The room background has the same wheel, hex and sliders (Background tab, right side under Selected), stored as bg.tint per room; also used for the slow-moving one. Blur wraps so the repeats join. Antonio: colors on templates work great. Code before: older_code/*_before_bgcolours.*
- 2026-12-29 Background tab: Free move checkbox. A clicked background is then a loose piece (behind layer, under all other loose pieces), one copy, any spot; while Free move is on and that tab is open, dragging in the room grabs those pieces first, also through blocks. Code before: older_code/page_before_freemove.html
- 2026-12-29 Free move cuts the empty black border off a background picture (function filled); such pieces do not snap. Code before: older_code/page_before_trim.html
- 2026-12-29 Import my own picture (button or drop a file) in Background, Doors (made 32x64, left half hatch, right half tube; the hatch in the game stays the game's own) and Templates (cut into 16x16 blocks, clear parts open, Solid blocks checkbox). Saved in pulled/custom, replaced ones in pulled/custom/older. Over 1024 px it offers one screen high. Code before: older_code/*_before_import.*
- 2026-12-29 Delete button next to each import box, with a Yes/No question (function ask). Own backgrounds and doors move to pulled/custom/deleted, rooms that use them keep them; game pictures cannot be deleted. Code before: older_code/*_before_delete.*
- 2026-12-29 Import, Delete and Solid blocks in Room blocks too: own pictures are the game "My own" there (pulled/custom/rooms/blocks, png + json like the pulled rooms). Code before: older_code/*_before_ownblocks.*
- 2026-12-29 Selected blocks: a What they do menu (Air, Solid, ...) for all of them at once; looks stay. Room 4 is becoming Antonio's elevator shaft (own picture elevator1, red and green). Code before: older_code/page_before_what.html
- 2026-12-29 Lifts: slide pixel by pixel sideways (block rows up and down, she stands on blocks), arrow keys, can be dragged while blocks are selected. Mod: solid blocks under the plate, own art stays in the shaft, the ride goes on to the last row (arrives_at_y H*16+64, as the game's rooms). Two lifts in ONE room break in the engine (both answer the arriving ride), so check() refuses that link. Not seen in the game yet. Code before: older_code/*_before_lift.*
- 2026-12-29 Start warnings of three_games fixed in the project file: both lifts (Room 4, Room 2) at x 104, the middle of the shaft (were 103 and 101); Scarlet passage 60,14 moved one block left to 59,14 and the red pipe wall goes on in column 63, rows 15-17 (the tube had touched the room edge, where no block can stand). Start check: no errors, no warnings. Not played yet. Before: editor/projects/backup_1229_before_lifts_and_gap/
- 2026-12-29 Saved games and the Samus start: a save names the room file and the entry "Start". Moving the start crashed old saves (log: no entry point named "Start"; logs in %APPDATA%/Godot/app_userdata/Engine/logs). Now the start room is always built as ed_NAME_start.room, other rooms as ed_NAME_<id>_room.room, and ed_NAME_<id>.room is a copy of the start room for older saves. So every save begins at the start of now; only a save whose room was deleted from the project before this can still fail. Checked in the built files with the start in two different rooms, not played yet. Code before: older_code/editor_before_saves.py. Old saves: game_saves_backup_20261229/
- 2026-12-29 CORRECTION to the line above: the copies ed_NAME_<id>.room are gone. The game stops ("A Mod Stopped the Game") when two rooms have an entry point of the same name (Start, also a lift begins_at); its whole list is in godot.log. Start is now only in ed_NAME_start.room. Play points older saves (EntryPoint Start) to that room, old file kept in game_saves_backup/. twice() checks the built rooms by the same rule, the game rooms included, and stops the mod; check() also stops on two things with one id. The check finds the 10 clashes of the broken build. Waiting for the game to load it. Code before: older_code/editor_before_entry_points.py, projects/backup_1229_before_entry_points/
- 2026-12-29 01:38 CONFIRMED IN THE REAL GAME: loads past the entry point error, begins in ed_three_games_start.room at Start; Antonio rode the lift up to Room 2, down and up again (godot.log). The new save names the start room. Not confirmed yet: the moved Scarlet passage, loading a save after moving the start.
- 2026-12-29 Button "Make black see-through" under Selected for room blocks, loose pieces, the background, doors, passages and templates, only for what is selected; click again brings the black back. Stored as the 7th number of the color text (1 = clear), doors and passages: clear:1. Black = 8 or darker of 255 in the picture itself, looked up before the colors change (BLACK in look.py and page.html). Black outlines inside the art go too. Doors with a Super Metroid look then use our own tube instead of the game doorway; the hatch stays the game its own. Zero Mission doors have no real black (dark blue). Checked in the built pictures and by clicking in the browser: only the selected thing changes. Not seen in the game yet. Code before: older_code/*_before_clear_black.*
- 2026-12-29 Room 2: the top of the shaft (crown, crateria/018 cut 112,144,80,16) is now a loose piece at 120,232 over the elevator1 blocks. The black around it was no black: a cell holds one block, so the stamped crown had replaced the orange wall. Import now sees pictures that were blown up (every n x n square one colour) and offers their real size; the see-through button says so when blocks are clear already. Antonio cut crown.png at 3 times its size. Not seen in the game yet. Before: projects/backup_1229_before_crown/, older_code/page_before_crown.html
