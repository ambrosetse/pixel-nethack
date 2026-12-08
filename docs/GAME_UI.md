# The game scene: map, HUD and input

`godot/scenes/game/game.tscn` is the main scene. Its script,
`godot/scripts/game/game.gd`, owns one `NetHackSession` (see
[ARCHITECTURE.md](ARCHITECTURE.md)) and connects it to the pieces below.

```
Game (game.gd)
├── Session      NetHackSession
├── World
│   ├── Map      map_view.gd     two TileMapLayers: background under foreground
│   │   ├── Terrain   terrain_animator.gd  frames and effects on map features (added by game.gd)
│   │   └── Animator  map_animator.gd  sprites over the map (added by game.gd)
│   └── Camera   follow_camera.gd
├── Hud/Root     hud.gd          status, messages, command dock and panel, quick-use bar, MapTouch
└── Dialogs      CanvasLayer     where a dialog host attaches (see Prompts)
```

| Script | What it does |
|---|---|
| `scripts/game/map_view.gd` | Sets one cell per `map_glyph` signal, with the region the chosen tileset gives for the glyph's tile (or the cell's variant of it, see [Tilesets](#tilesets)); `map_cleared` clears it. |
| `scripts/game/map_shadows.gd` | `MapShadows`: soft shadows under walls, creatures and objects, for a tileset that asks for them. |
| `scripts/tiles/map_tileset.gd` | `MapTileset`: a picture for every NetHack tile, in NetHack's tile order, at the tileset's own tile size. `region(tile)` and `tile_texture(tile)` are all the map, the quick-use bar and the dialogs ask of it; `frame_count()`, `frame_region()` and `frame_texture()` give animation frames (see [Tilesets](#tilesets)). |
| `scripts/tiles/tilesets.gd` | `Tilesets`: the choices (DawnLike HD, the default, DawnLike, Dungeon Crawl, NetHack HD and NetHack's own), the saved choice, and `select()`, which redraws every open map. |
| `scripts/game/map_animator.gd` | The animations (below). |
| `scripts/game/terrain_animator.gd` | `TerrainAnimator`: fountains, water, lava and other features animated, wall torches and light halos (see [Animated terrain](#animated-terrain)). |
| `scripts/game/animation_settings.gd` | The animation setting: `on`, `reduced` or `off` in `user://settings.cfg` under `[animation]`. |
| `scripts/game/follow_camera.gd` | Follows the hero with smoothing; starts with 12 tiles across the screen's short side; zoom clamped so a tile is 12–128 screen pixels, whatever the tile size, in whole steps for a 32 px tileset; a drag pans until the hero moves. |
| `scripts/game/map_touch.gd` | Full-screen control under the HUD: tap, long press (0.5 s, or right click), drag, pinch, wheel and trackpad zoom. A touch that starts on a HUD control is left to that control. |
| `scripts/hud/status_bar.gd` | In the Painted style, a framed portrait of the hero (the tile on the hero's square, in the chosen tileset); HP and Pw bars, branch, level name and depth (depth only when the level name does not already give it), AC, XL, gold, turns, hunger, encumbrance and conditions, refreshed on `status_flushed`. |
| `scripts/hud/message_log.gd` | The newest messages over the map for 4 s, letting taps through to the map; Log opens the scrollable log (300 lines). |
| `scripts/hud/command_catalogue.gd` | `CommandCatalogue`: every NetHack command as a button (see [Commands](#commands)). |
| `scripts/hud/command_dock.gd` | The bottom row: the most-used commands, Log and More. |
| `scripts/hud/command_panel.gd` | Every command as an icon grid, a tab per group. |
| `scripts/hud/command_button.gd`, `command_icons.gd` | A command's button, and its icon: a tile from the chosen tileset, or one drawn for this project. |
| `scripts/hud/quick_bar.gd` | Five slots. **Set**, then a slot, picks an inventory item; a tap uses it. Saved per character in `<playground>/quickbar-<name>.json`, removed when that game ends for good. |
| `scripts/hud/item_commands.gd` | Item class to command: potion `q`, scroll/spellbook `r`, wand `z`, tool `a`, food `e`, ring/amulet `P`, armour `W`, gem `t`, weapon `w` (a stack of missiles `t`). |

## Tilesets

The map draws from a tileset chosen in **Settings** (title screen, or
**Menu › Settings** in a game), saved in `user://settings.cfg` as
`[tiles] tileset` (`dawnlike_hd`, `dawnlike`, `dcss`, `painted`, `nethack_hd` or `nethack`).
A change redraws an open map at once: running animations finish first, and
cells keep their NetHack tile. A tileset of the same tile size only swaps
the texture; one of another size gets a new `TileSet`, every cell is placed
again, and `MapView.tile_size_changed` has the game keep tiles the same
size on screen and the camera on the hero. The same view holds the
animation setting (see [Animations](#animations)) and the language (see
[DIALOGS.md](DIALOGS.md)).

Under an object, a monster or the hero the background layer draws the
terrain there (floor, dark floor, corridor, water…), which the bridge works
out for each seen cell; walls and unseen cells get none.

| Choice | Tile size | Pictures |
|---|---|---|
| DawnLike HD (default) | 48 px | DawnLike, scaled 3x with Scale3x |
| DawnLike | 16 px | DawnLike |
| Dungeon Crawl | 32 px | Dungeon Crawl Stone Soup's tiles (CC0) |
| Painted | 64 px | Original art for Pixel Nethack, drawn by its own scripts (CC BY-SA 4.0) |
| NetHack HD | 48 px | NetHack's own tiles, scaled 3x with Scale3x |
| NetHack | 16 px | NetHack's own tiles |

**DawnLike** (DragonDePlatino and DawnBringer, CC BY 4.0) is the art of the
default. Its sheets are committed unmodified under `godot/tilesets/dawnlike/`, with
their SHA-256 sums and source in `SOURCE.txt`
(`tools/tilesets/fetch_dawnlike.py --check` compares them with the
published files). `map.json` there says which sprite draws each NetHack
tile; at startup `MapTileset.from_map()` builds an atlas in NetHack's tile
order from it, keeping NetHack's tile wherever the map has none.

`map.json` is generated: edit `tools/tilesets/dawnlike.map` and run
`tools/tilesets/dawnlike.py build`. `check` (run in CI) fails when
`map.json` is stale, a chosen sprite is blank, or objects that look alike
in NetHack would look different; it prints the coverage per kind of tile.
Objects are matched by their appearance only, never by what they are, so an
unidentified object gives nothing away.

**Dungeon Crawl** is a 32 px dungeon-themed set: Dungeon Crawl Stone Soup's
tiles as packaged by [crawl/tiles](https://github.com/crawl/tiles), which
releases them under CC0 1.0 (the packager's statement, the CC0 text and the
artists who signed off are committed beside the sprites;
`TILES_UNDER_UNKNOWN_LICENSE.md` lists the tiles it could not clear, by
name and, per artist, by path, and `dcss.py check` refuses any of them; the
2010 release predates that list, so its `dc-mon/`, `dc-dngn/` and
`dc-misc/` paths are also checked under their later names, and a sprite
with the same pixels as a listed one is refused too, by the digests
`fetch_dcss.py --excluded` pins in `tools/tilesets/dcss_excluded.txt`). Each sprite is its own 32×32 file,
committed unmodified under `godot/tilesets/dcss/` (`2015/` from the Nov-2015
release, `2010/` from the Oct-5-2010 one, which has the RLTiles-era
monsters NetHack needs), so a map cell is always `[sheet, 0, 0]`.
`SOURCE.txt` pins the upstream commit and every file's SHA-256;
`tools/tilesets/fetch_dcss.py` fetches exactly the sprites `map.json` names
and removes the rest, `--check` compares them with the published files.
`tools/tilesets/dcss_files.txt` lists every upstream sprite the map may
name, so `dcss.map` can use a file name (`giant newt`) or a path.
`tools/tilesets/dcss.py build|check|unmapped` follows DawnLike's rules and
checks; `check` also fails on a sprite that is not 32×32, and on two
different monsters drawn with the same picture (compared by pixels, since
the releases carry identical copies under different paths). A monster
Dungeon Crawl has nothing like is left to NetHack's tile rather than drawn
as something else. Coverage: 458 of 763 monster tiles, all 26 hero tiles,
248 of 483 objects, 93 of 122 dungeon features (walls, floors, doors,
stairs, fountain, altars, traps, water, lava), 88 of 118 effects (zaps as
Dungeon Crawl's coloured bolts, lightning as its zigzags, explosions as a
cloud of their colour); the rest stay NetHack's.

**Painted** is the project's own art: 64 px tiles in a painted style
(soft shading, one warm light from the top left, dark outlines), every
picture drawn by the Python scripts in `tools/tilesets/painted/`, with no
image library and nothing fetched. The sheets and `map.json` are
committed under `godot/tilesets/painted/` under CC BY-SA 4.0 (`LICENSE.txt`
there; listed under **About**), and the scripts are under the project's
licence.

The **originality rule**: the set is a painted, high-fantasy look in
general, never anyone's in particular. No sprite, frame, palette dump or
traced shape from another game (Battle for Wesnoth included) is copied,
fetched or derived; every picture is built from shapes and noise in the
generator, so it is reproducible from the source alone.

How the generator is laid out:

| File | Does |
|---|---|
| `painted.py build` | Draws every sheet and writes `map.json` (about 15 s) |
| `painted.py check` | CI: fails on a stale `map.json`; a committed sheet that differs from what the scripts draw (by more than 1 per channel), is missing, is left over or has no `.import`; a blank or non-64×64 picture; two different monsters with the same pixels; objects NetHack shows alike drawn differently; a kind of tile below its floor |
| `painted.py coverage [KIND]` | Coverage per kind, and the tiles not drawn yet |
| `canvas.py` | An anti-aliased raster: shapes as distance functions, tileable noise |
| `paint.py` | The house style: drop shadow, outline, light-to-shadow shading, brush texture |
| `ground.py` | Floors, corridors, rock and the five wall styles (main, mines, Gehennom, Fort Ludios, Sokoban), repeating every 64 px so they join across tiles |
| `items.py` | Shared by the object sheets: a turned frame for long things on the diagonal, the named colours and materials of NetHack's appearances, and `look()`, the only name an object drawer sees |
| `kinds/*.py` | One module per sheet, found by the build: `terrain`, `furniture`, `traps`, `effects`; objects in `weapons`, `armour`, `tools`, `food`, `magic` (rings, amulets, potions, scrolls, spellbooks, wands) and `stones` (gold, gems, boulder, statue, ball, chain, venom, the strange object); `monsters` and `heroes` |
| `monsters_h.py` | NetHack's monster list read from `include/monsters.h` (class, size, colour, flags, attacks), paired with the monster tiles by position |
| `creature.py` | The creatures' body plans: a humanoid dressed by a `Look` (head, hair, hat, clothes, weapon, wings, tail…), a four-legged `Beast`, and insects, spiders, blobs, spheres, fungi, snakes, nagas, dragons, bats and birds, vortices, worms, lights, elementals, fish, lizards, mimics and the rest; a `Pen` scales one drawing to a monster's size |
| `floors.txt` | The coverage floor per kind, in percent |

A kind module defines `sprites(tiles)`, returning `{key: [frame, ...]}`
for the tiles it draws; it becomes `godot/tilesets/painted/<module>.png`,
each distinct picture once. A tile is drawn by one module only, and a
tile no module draws falls back to NetHack's, enlarged to 64 px. Adding
monsters or objects is a new module and a raised floor, nothing else.
Coverage: every dungeon feature (122), effect (118) and the dark,
unexplored and targeting squares; every object (483), every monster
(763 tiles) and the hero (26).

Monsters are drawn from NetHack's own facts about them, read from
`monsters.h`: the class picks the body plan (an ant is an insect, a `d` a
four-legged canine, an `@` a dressed humanoid), NetHack's colour paints
it, its size scales it, and its attacks add a mark (a flame for fire,
frost for cold, sparks for lightning). The iconic monsters of each class,
the quest leaders and guardians and the riders have hand-set looks in
`kinds/monsters.py`; a monster's male and female tiles share one picture.
The hero has a hand-set design per role (the archeologist's hat and pick,
the valkyrie's winged helm, the wizard's pointed hat and staff) in a male
and a female version (`kinds/heroes.py`). Every monster and hero picture
faces left, as the map animator expects, and has a second, breathing
frame for walking and idling. `check` fails if two different monsters
end up with the same pixels; `monsters.py` gives a picture that would
repeat another a small mark of its own, so it never does.

Statues on the map have no picture: `stones` draws the one `statue`
object tile, but NetHack gives each monster's statue a tile numbered
past the end of its tile files (`win/share/tilemap.c`), and the atlas of
every tileset holds only the tiles in those files.

Objects are drawn from their **appearance** only, the words NetHack
shows before an object is identified: potions by colour and glass,
scrolls by label (each letter of the label is one rune-like mark), rings
and wands by material, spellbooks by cover, amulets by shape, gems by
colour. The drawing is never given the object's identity, so objects
NetHack shows alike are one picture (`check` fails otherwise) and an
unidentified object gives nothing away. Weapons, armour, tools and food
are drawn one by one; the appearance families are parametric. An object
known only by its class gets its class's shape in grey.

![Painted: one monster of every class, then the hero of every role, male and female](images/painted_monsters.png)

![Every distinct Painted object picture, one block per object class: class-only (grey), weapons, armour, rings, amulets, tools, food, potions, scrolls, spellbooks, wands, then gold, gems and stones, boulder, statue, ball, chain and venom](images/painted_objects.png)

![A first-level room drawn with Painted, before the monsters, the hero and the objects were painted](images/painted_tileset.png)

Frames: water and the Plane of Water's water, molten lava and the wall of
lava, the fountain and every magical trap have 4; the fire trap 3; the
sink and every altar 2. That is every feature the terrain animator gives
an effect to ([Animated terrain](#animated-terrain)), so the tileset test
checks each has frames. Every monster and hero has 2: its picture, and
the same picture squashed a little at its feet, which the map animator
shows mid-step and while idling.

**The HD tilesets** are made by the build, not committed: SCons runs
`tools/tilesets/pixelscale.py` (Scale2x / Scale3x, pure Python, one tile at
a time so no sprite picks up its neighbour) to write `res://nethack/tiles_x2.png`
and `tiles_x3.png` beside NetHack's atlas, and a Scale3x copy of every sheet
`godot/tilesets/dawnlike_hd/map.json` names into that folder. That map is
DawnLike's, at 48 px, and `dawnlike.py build` writes and `check` checks it
with DawnLike's. Scaling at build time keeps the game's start fast and the
result the same on every platform; the tileset test ties each HD tile to
its source (Scale3x keeps every source pixel at the centre of its 3×3
block). DawnLike HD is the default because it is the same art, smoothed
rather than blocky at the larger size, and because a 48 px source tile
shows less uneven pixel widths than a 16 px one at the camera's fractional
zoom. A player's saved choice is kept.

**Tile size.** A map file declares its own `tile_size`, any size. NetHack's
tiles fill what it leaves out, scaled to that size: the build's Scale2x or
Scale3x copy at 32 or 48 px, otherwise the nearest smaller copy enlarged by
repeating pixels. A new tileset is one more entry in `Tilesets.CHOICES` with
its own map file. Nothing else in `godot/scripts` assumes a tile size: the
camera, touch, animator, quick-use bar, dialogs and command icons all read
it from the current tileset or the map's `TileSet`.

**Animation frames.** A map file's `"frames"` lists, per tile key, the
tile's frames after its first as `[sheet, col, row]`. DawnLike draws its
creatures, and some decor, effects, traps and trees, on two sheets
(`Pest0.png`, `Pest1.png`), and `dawnlike.py` records the cell on the `1`
sheet as the second frame where it is drawn and differs. In the map that
gives two frames to:

| Tiles | From |
|---|---|
| Most monsters and every hero role | `Characters/*1.png` |
| The fountain and the sink | `Objects/Decor1.png` |
| 113 zap, explosion and other effect tiles | `Objects/Effect1.png` |

No other DawnLike object or dungeon feature has one: the trap and tree cells the map
uses are the same on `Trap1.png` and `Tree1.png`. Those two sheets are still
pinned, because `dawnlike.py` compares against them. So "two frames" does
not mean "a creature". Tell a creature from terrain or an effect by its
glyph, as the animator does. The `1` sheets are pinned in `SOURCE.txt` like
the rest. `Door0`/`Door1` and `Chest0`/`Chest1` are closed and open
pictures, not frames, and never pair. `MapTileset` gives the frames to
callers through:

| Call | Gives |
|---|---|
| `frame_count(tile) -> int` | 1 for a still tile (NetHack's tiles, objects, most features, any tile out of range), 2 for a tile with a second frame (table above). |
| `frame_region(tile, frame) -> Rect2i` | The frame's region in `frame_texture(tile, frame)`. `frame` wraps around `frame_count`, so a running counter can be passed as it is. Frame 0 is `region(tile)`. |
| `frame_texture(tile, frame) -> Texture2D` | `texture` for frame 0; `frame1_texture` for frame 1. |
| `frame1_texture` | One texture holding every tile's second frame, at the tileset's tile size (Scale3x in DawnLike HD), packed in its own layout: always go through `frame_region`. Null if no tile has one. |

Dungeon Crawl's frames come from `dcss.map` (`tile = a | b | c`), from the
numbered sprites Dungeon Crawl itself animates: the fountain (2 frames),
pools and water (2), the chaotic altar's flames (8) and
the dust, ice, energy and fire vortices (4 each). A frame past the second
is in its own texture: `frame_texture(tile, frame)` gives it.

Frame 0 is exactly what the map draws, so a caller that ignores frames
sees no change. `MapAnimator` animates creatures with them (see [Animations](#animations)), and
map features with frames animate as [Animated terrain](#animated-terrain) describes.

**Variants.** A map file may give a tile more still pictures than its
`"tiles"` entry, under `"variants"`, each `[sheet, col, row]` like a tile:

```json
"variants": {"floor of a room": [[2, 1, 0], [2, 2, 0], [2, 3, 0]]}
```

Absent, a tile has none. On each cell the map shows variant
`MapView.cell_hash(cell, level) % (1 + count)`, 0 being the `"tiles"`
picture: a fixed integer hash (FNV-1a, then mixed) of the cell and the
level, named by NetHack's branch and depth. So a cell shows the same
picture through redraws, camera moves, saves and tileset switches, and a
level looks the same each visit. A tile with animation frames ignores its
variants, and icons outside the map (dialogs, quick bar, portrait) always
show variant 0. `MapTileset` keeps the variants in `texture` after the
tiles; a cell holding one has that slot's atlas coordinates, so read a
cell's tile with `MapView.tile_at()` or `MapTileset.tile_at_coords()`,
never from its coordinates.

| Call | Gives |
|---|---|
| `variant_count(tile) -> int` | How many variants `tile` has besides its own picture; 0 for most. |
| `variant_region(tile, variant) -> Rect2i` | The variant's region in `texture`; 0 (or out of range) is `region(tile)`. |
| `tile_at_coords(coords) -> int` | The tile drawn from atlas coordinates `coords`, its own picture or a variant; -1 for neither. |

**Shadows.** `"shadows": true` in a map file has the map draw soft
shadows (`MapShadows`): a darkening band along the top of a floor,
corridor or doorway cell whose north neighbour is a wall, and a small
dark ellipse under each creature and object, beneath the sprite and above
the floor. An ellipse follows its creature's glide and hop, staying on the
ground. Only the cells in view are drawn, at most 20 times a second, as
the terrain effects are. Absent or `false` (the default), nothing is drawn.

**Crisp 32 px.** A 32 px tileset zooms in whole steps: the camera shows a
tile at a whole multiple of 32 screen pixels (counting the window's
stretch), within the same 12–128 canvas units every tileset zooms over,
so with the map's nearest filtering every source pixel is the same width.
A zoom asked for between two steps shows the nearest one. Other tile sizes
zoom freely, as before.

## Languages

NetHack's text is translated where it is shown, never in the session's
signals: the message log (`game.gd`), the status bar's values, and every
dialog call `GameText.t()` (`scripts/i18n/game_text.gd`) on the line they
display. Code that reads NetHack's text (the getpos help line, the depth
in a level name, the letters a question offers) reads the English. Status
conditions are NetHack's abbreviations, shown through
`GameText.CONDITIONS` and the interface catalogue. Interface strings use
`tr()`; see `i18n/README.md` and `tools/locale_table.txt`.

## Input

| Input | NetHack receives |
|---|---|
| Tap an adjacent square | A vi-key step (`hjklyubn`) |
| Tap a farther square | `_` (travel) and a click on that square |
| Tap the hero | `:` (look here) |
| Long press / right click | `;` (farlook) and a click; the answer lands in the message log |
| Tap or long press while NetHack picks a position | A click on that square (see [Commands](#commands)) |
| Dock and panel buttons | The command's keys, or `#name` (see [Commands](#commands)) |
| Keyboard | Keys as typed; arrows, numpad and Home/End/PgUp/PgDn as vi-keys, Shift to run; Ctrl and Alt combinations, except that a character typed with AltGr or macOS Option is sent as typed |

Map taps and buttons act only while NetHack waits for a command; while NetHack
picks a position a tap gives it that square instead. The
position-picking instructions NetHack prints for a tap-travel or long press
are not logged, since the tap has already picked the square. The game
starts with NetHack's `time` and `showexp` options on, for the status bar,
`tips` off: the tips describe keyboard controls, and the position-picking tip
would interrupt a tap-travel or long press. The scene knows NetHack is
picking a position from the session's `position_requested` signal, so no
option a player can change turns map picks off.

## Commands

Every command a player can give in a normal game is a button.
`CommandCatalogue` lists them from NetHack's own command table (`extcmdlist`
in `src/cmd.c`): for each, what it sends, its group (Move, Actions, Items,
Magic, Look, Game), icon, label and description; the tooltip shows the
label, the key or `#name`, and the description, which is NetHack's own.
Wizard-mode and internal commands are left out, and so are the few in
`CommandCatalogue.EXCLUDED`, each with its reason (`#whatdoes`, `#perminv`,
`#shell`, `#suspend`, `#bugreport`, `#toggle`). The run, rush and move
commands for each direction are the Run, Rush and Move buttons.

- **Dock.** The bottom row holds `CommandCatalogue.DOCK` (Search, Rest, Pick
  up, Inventory, Eat, Fire, Cast, Down, Up, Log) and **More**, beside the
  quick-use slots. Where the window shows the game at full size or larger and
  the dock fits one row, each button shows its icon over its label. Where the
  window shrinks the game (a phone) or the row would not fit, the buttons are
  icon-only squares at least 48 window pixels a side, wrapping into rows of
  even length, and the label stays in the tooltip; the quick-use slots wrap
  under them.
- **Panel.** More opens every command as an icon grid, one tab per group. It
  closes after a command, on Esc or the Android back button, on Close, or on
  a tap outside it.
- **Follow-ups.** What a command asks next opens the usual dialog (see
  [DIALOGS.md](DIALOGS.md)). Run, Rush, Fight and Move only are NetHack
  prefixes that read a direction key, so the scene asks the direction itself
  with a `DirectionDialog` and sends the prefix and the key together. When
  NetHack picks a map position (travel, jump, farlook, teleport…), a banner
  asks for a tap and offers Cancel (Esc); the tap is sent as a click.
- **Not now.** Commands that only apply sometimes (ride, pray, untrap…) are
  always there; NetHack says when one cannot be done. Buttons send nothing
  while a prompt is open, a position is being picked, or the scene's own
  direction dialog is open.
- **Icons.** Item commands show a tile from the chosen tileset (eat: food
  ration, quaff: potion, read: scroll, zap: wand, wear: armour, wield: long
  sword, put on: ring…), and follow a tileset change. Every other icon, and
  the small badges (take off, show, all…), are 12x12 pixel grids drawn for
  this project in `command_icons.gd`.
- **Words.** Labels and descriptions go through `tr()`, with rows in
  `tools/locale_table.txt`; the descriptions reuse game-nethack-client's
  wording of NetHack's command list (`i18n/core_text/ui_text.txt`).

## Prompts

Menus, yes/no, directions, text entry and text windows are not built here.
A dialog host goes under the `Dialogs` CanvasLayer and connects to
`$Session`'s request signals. While `Dialogs` has no children, `game.gd`
answers each request the cautious way (the default or `n`, cancel, dismiss),
passing the signal's `request_id`, and writes it to the message log, so the scene is playable on its own.

`game.gd` emits `command_sent(kind, keys, cell)` for every command and
`game_finished(game_over, saved)` when the game thread ends. `start(options)`
starts a game; `start_options` and `autostart` set what the scene starts on
its own.

## Animations

`MapAnimator` reads only what the session already reports and draws sprites
over the map, cut from whatever atlas texture a cell's tile resolves to, so
it works with any tileset and tile size. It never changes which tile a cell
shows: while a sprite stands in for a cell, the cell is drawn with a
transparent alternative of its own tile. Attack effects are original, drawn
in code by `CreatureEffect` in square pixels a sixteenth of a tile wide, so
they scale with the tiles.

| Event | Animation | From |
|---|---|---|
| Hero or monster moves up to 2 squares | Walks there (0.14 s): a hop with squash and stretch, the tile's second frame mid-step where it has one, and it turns to face the way it walks and keeps facing that way | `player_moved`; a creature glyph leaving one cell and the same glyph arriving near it |
| Farther move, or any move onto a new level | Snaps | |
| Hero attacks | Pulls back, lunges toward the target and back. A hit draws a slash (a bite for `You bite`) on the target, with sparks, a flash and a recoil (only sparks on a kill, as the corpse does not move). A miss draws a grey whiff with a puff, and the target sidesteps | `You hit …` / `You miss …` messages; the target is the square the last move pointed at |
| A monster attacks | The same at the hero, when exactly one hostile creature is next to the hero: a claw mark for `claws`/`scratches`, a bite mark for `bites`/`stings`, a slash for any other blow, and a whiff for `misses` | `The jackal bites!`-style messages |
| HP drops | The hero flashes; a loss over a fifth of max HP shakes the camera | `status_changed` `hp` |
| Idle | Every creature on the map, pets and the hero included, alternates its two frames (0.55 s each, give or take a fifth). Each creature runs on its own timer. A tile with one frame (all of NetHack's own tiles) breathes instead, a pixel or so up and down | creature glyphs on the map |
| New level | The map fades in (0.3 s) | `map_cleared` with a change of `depth` or `dungeon` |
| Pickup | The item hops over the hero | `f - a dagger.` for a letter that `inventory_changed` shows as new or grown (the same line on wield or identify does not count) |

Messages are read as NetHack sends them, before any translation.

**Idle uses no sprites**, so a screen full of monsters costs one look at each
creature's cell every 0.05 s, plus a `set_cell` when its picture changes.
The animator adds atlas sources to the foreground layer's tile set from id 1
(`FRAME_SOURCE`) up, one per frame after the first. Each is an atlas built
once per tileset from `frame_region()`, laid out like the map's own atlas, so
a cell shows frame 1 by switching source and keeps its atlas coordinates. A
breath is the alternative tile `BOB_ALT`, which has a raised
`texture_origin`. Facing is the cell's `TRANSFORM_FLIP_H` bit: DawnLike, like
most of NetHack's tiles, draws creatures facing left (`ART_FACES_LEFT`), so a
creature that walks or attacks to the right is flipped. Idle only touches
cells holding a creature glyph. It leaves alone a cell a sprite stands in
for, and a cell NetHack has just redrawn, until the next tick. A new level
forgets every creature. `finish_all()`, which every tileset switch calls
first, puts every idling cell back as NetHack drew it.

The animator's alternative ids (`HIDDEN_ALT` 4094, `BOB_ALT` 4093) stay
under 4096. From `TileSetAtlasSource.TRANSFORM_FLIP_H` (4096) up, an id's
high bits are transforms, so 4096 is alternative 0 flipped. `TerrainAnimator`
uses 4095.

Animations never hold anything up: input and answers go to NetHack as
before, and the first event after NetHack next asks for input (or redraws a
cell under a running animation) finishes every running animation at once.
Idle motion picks up again on its next tick.

The setting, under **Animations** in **Settings**: **On** is all of the
above. **Reduced** keeps walking (shorter, with frames and facing but no
hop or squash), the attack's mark and the hit flashes, idle frame
alternation and the fade (shorter). It drops the wind-up and lunge, sparks,
recoil, sidestep and puff, the breathing bob, hops and the shake. **Off**
starts no tween at all and stops idle: every cell shows frame 0.

### Animated terrain

`TerrainAnimator` animates what is not a creature or an object: NetHack's
tiles from `stone` on (map features, traps, zaps, explosions and the like).
`game.gd` tells it of every cell it draws (`note_cell`) and of a cleared map
(`note_cleared`); it reads the tile of the cell's background and foreground
layers from the map itself.

**Frames.** A feature whose tile has more than one frame in the tileset
(`frame_count(tile) > 1`) alternates them every 0.5 s, all in step. In
DawnLike that is the `sink`, `fountain`, `cloud` and `poison cloud`, the
`dig beam` and `flash beam`, the four `shield` tiles, `warning 0`–`3`,
every zap tile, the eight `swallow` tiles and the explosions (115 tiles).
No trap, tree, altar, water or lava tile has a second DawnLike frame, and
NetHack's own tiles have none. In Painted the frames are the water, lava,
fountain, sink, altar candles and magical and fire traps listed under
[Tilesets](#tilesets). Frame 1 is drawn on an overlay layer
inserted just above the cell's own layer, and the cell's tile is hidden
meanwhile with a transparent alternative (id 4095) of the same tile; the
cell keeps NetHack's tile throughout, and frame 0 is exactly what the map
draws.

**Effects.** Drawn over the cell, scaled to the tile size, in any tileset,
on features that are the top of their cell (a fountain under a monster
keeps its frames but no spray):

| Tiles | Effect |
|---|---|
| `fountain` | A shimmer on the basin and droplets thrown up from the spout |
| `pool` (pools and moat), `water` | A ring spreading out and fading, a glint now and then, two slow light bands drifting across the water in step from cell to cell, and a shimmer along each side that meets a seen cell of something else |
| `molten lava`, `wall of lava` | A slow glow pulse and a bubble that rises and pops |
| every `altar` | A warm flicker and a wavering candle flame |
| `sink` | A drop falling from the tap and a small splash |
| `magic trap`, `anti-magic field`, `polymorph trap`, `teleportation trap`, `level teleporter`, `magic portal` | Three twinkling sparkles |
| `fire trap` | A brazier: four tongues of flame of their own heights, flickering over a hot core, and sparks rising and fading |

**Wall torches.** A torch (an iron bracket and a flame) stands on the top
wall of a lit room: a cell whose terrain is a horizontal wall
(`… walls horizontal`, any wall style) with `floor of a room` directly
below. Doors, corners and T-junctions have tiles of their own, so they never
get one, and neither does a dark room (`dark part of a room`). The spots are
fixed by the cell's position alone, one every 5 cells along a row with each
row shifted by its own amount, so the same walls get the same torches
however the map is redrawn. A dark room also shows the floor around the
hero as `floor of a room`, usually 3 cells along a row (4 for a moment as
the hero steps), so the floor below a torch must be part of a lit stretch
of at least 5 cells along its row. That needs nothing of where the hero is,
which the map learns only after the cells; a torch spot within 2 cells of a
room's side wall gets one only if the floor is lit 5 cells the other way,
and a room narrower than 5 cells gets none. A hero carrying a light that
reaches far enough would light some in a dark room, and so, rarely, can a
jump or a short teleport within one, which can leave 5 cells lit for a
moment. A torch once lit stays
until its wall is redrawn as something else or the map is cleared (a
tileset switch keeps it), so it does not go out as the hero leaves the
room. Decoration only: no game state is implied.

**Light halos.** A soft round glow, added to the colours under it (additive
blending, on the animator's `Glow` child), around every torch (centred on
the foot of its wall and cut off at the wall's top, so it lights the wall
and the floor but nothing beyond), the shore cells of `molten lava` and
`wall of lava` (those beside a seen cell of something else), `fire trap`,
every `altar` and the `explosion fiery` tiles. One light's centre is at
most `HALO_MAX` (0.4) bright, each kind a fraction of it; where lights
overlap they add, so a fire explosion's nine cells are each dim. Halos
draw under the HUD. In **On** they flicker a little, never above the cap.

![Torches, halos, lava, water and a fire trap in DawnLike HD](images/ambience-dawnlike_hd.png)
![The same room in Dungeon Crawl](images/ambience-dcss.png)

`godot --path godot --resolution 1280x720 -s res://tests/game/ambience_screenshots.gd`
renders these (it needs a display).

**Setting.** **On**: frames, effects, flickering torches and halos.
**Reduced**: frames, and torches and halos held still; nothing else moves,
and they are drawn again only when a cell changes or the camera shows
other cells.
**Off**: every cell back on frame 0 at once, nothing drawn.

**Cost.** Nothing waits on it, and input never looks at it. A drawn cell
costs two layer reads. The frame swap touches only the cells with frames,
twice a second. Effects are redrawn at most 20 times a second, and only
for cells inside the camera's view (two cells more for halos, which
spill over). On a large lit level, such as a water level, that is the few
hundred cells on screen, each a handful of rectangles or one arc; a halo
is one textured rectangle. In **Reduced** nothing is redrawn until a cell
changes or the camera shows other cells. A level with no effect cell or torch draws nothing.

## Layout

The project stretches with `canvas_items` / `expand` from a 720×720 base (a
1280×720 window on desktop), so the short side is always 720 units and
a portrait phone gets a taller canvas rather than smaller controls. The HUD is
anchored to the screen edges, the bottom row wraps on narrow screens, and on
mobile the margins follow the display's safe area. The camera keeps the hero
in the middle of the map left open between the status bar and the bottom
row, so the dock never covers the hero.

## UI styles

Two looks, chosen under **UI style** in Settings and saved in
`user://settings.cfg` as `[ui] style`: **Classic** (`classic`: flat dark
panels and teal accents) and **Painted** (`painted`, the default: carved wood
frames and buttons with gold trim, dark leather panels, a stone dock, ornate
HP and Pw bars, a framed hero portrait in the status bar, a dusk landscape
behind the title, and headings and buttons in the Cinzel serif). A saved
choice of either is kept. A switch
restyles every open screen at once (title, Settings, About, any dialog,
the HUD and the command panel), with no restart.

![The game in the Painted style](images/painted-game.png)

`scripts/dialogs/dialog_style.gd` (`DialogStyle`) is the one place a look is
defined. It builds two `Theme`s, `theme()` for the title screen, Settings,
About, the dialogs, the dock and the panel, and `hud_theme()` for the HUD
over the map (in Classic that one holds only the HUD's own boxes, so the rest
of the HUD keeps Godot's default look, as before). Screens set no colour, box
or font of their own: they name a type variation (`HeaderLabel`,
`MutedLabel`, `AccentLabel`, `AccentButton`, `SelectedRow`,
`CommandButton`, `ScreenBackground`, `TextWindow`; in the HUD `HudPanel`,
`LogPanel`, `DockPanel`, `HpBar`, `PwBar`, `BarLabel`, `ConditionLabel`,
`PortraitFrame`), which both styles define. `DialogStyle.select(id)` saves
the choice and refills both themes in place, which redraws every control
that uses them; nodes in the `ui_style_users` group are then called with
`apply_ui_style()` for what a theme cannot carry (the title's backdrop, the
portrait, a dialog or the dock fitting deeper margins). A new style is one
more entry in `STYLES` and `PALETTES` and one more pair of fill functions.

Both styles keep the same touch targets: rows and buttons 56 px high, the
dock and quick-use bar the sizes [Layout](#layout) gives. Painted's deeper
panel margins come off a dialog's scrolling area and the dock's width, not
off its controls. NetHack's text windows stay in the fixed-width font in
both.

**The art is drawn by a script, not copied.** `tools/ui/painted_art.py`
draws every Painted picture from shapes and seeded noise, in pure Python
(no Pillow), into `godot/assets/ui/painted/`, with `painted.json` giving
each nine-patch's margins, which `DialogStyle.art()` reads. The pictures are
under CC BY-SA 4.0 (`LICENSE.txt` there, listed under **About**); the
script is under the project's licence. It uses only
arithmetic and square roots, so the pixels are the same on every machine:

```sh
python3 tools/ui/painted_art.py build   # after changing the script
python3 tools/ui/painted_art.py check   # CI: fails if a committed picture differs
```

Battle for Wesnoth was the reference for the genre and mood only (painted,
warm, framed). No file, sprite, frame, font, palette or traced shape from it
or any other game is in this project, and a change to the Painted art goes
through the generator, never a pasted or edited image.

**The display font** is [Cinzel](https://github.com/NDISCOVER/Cinzel) by
Natanael Gama (SIL Open Font License 1.1), used for Painted headings and
buttons, with the interface font and the CJK font behind it for what it
lacks. `tools/ui/fetch_font.py` downloads it from the Google Fonts
repository at a pinned commit, checks its SHA-256, and writes it with its
`OFL.txt` to `godot/assets/fonts/cinzel/`; `--check` (CI) compares the
committed files with the pins. The licence is staged by SCons to
`nethack/licenses/cinzel.txt` for About and `THIRD-PARTY-NOTICES.txt`.

**Screenshots** (`docs/images/painted-*.png`) are rendered by a script that
needs a display, so it is not in CI:

```sh
godot --path godot --resolution 1280x720 -s res://tests/ui/ui_screenshots.gd
```

## Test

```sh
godot --headless --path godot -s res://tests/ui/ui_style_test.gd
godot --headless --path godot -s res://tests/game/game_scene_test.gd
godot --headless --path godot -s res://tests/hud/command_catalogue_test.gd
godot --headless --path godot -s res://tests/game/map_animator_test.gd
godot --headless --path godot -s res://tests/game/terrain_animator_test.gd
godot --headless --path godot -s res://tests/game/map_look_test.gd
godot --headless --path godot -s res://tests/tiles/tileset_test.gd
python3 tools/tilesets/dawnlike.py check
python3 tools/tilesets/dcss.py check
python3 tools/tilesets/painted/painted.py check
python3 -m unittest tools/test_pixelscale.py tools/test_painted_tileset.py
python3 tools/ui/painted_art.py check
python3 tools/ui/fetch_font.py --check
```

`ui_style_test` checks the `[ui] style` setting (Painted by default, a saved
Classic kept, saved, read back, an unknown value giving Painted, other
sections kept), that every
Painted picture and the display font load, with the CJK fallback, that the
UI style buttons in Settings restyle an open title screen, Settings, menu
dialog and HUD at once and back, and that the HUD and a 30-row menu fit
720x1280 and 1280x720 in both styles: every control on screen, none
overlapping another, menu rows at least 56 px, and no Painted button
smaller than its Classic self. It also puts the hero's tile on a map and
checks the portrait shows it, in the chosen tileset and after a switch.

The first also presses dock and panel buttons in a real game and answers
what they ask by mouse: a direction (kick), an item (eat), a prefix's
direction (fight) and a map position (travel), and switches the open game
between 16 px and 48 px tilesets (camera on the hero, tiles the same size
on screen, 12 tiles across at the start). The second fails when a
command in NetHack's table has neither a button nor a reason in `EXCLUDED`,
and checks every label and description in each language, every icon in
every tileset, a tileset switch, and the panel opening and closing. The
third feeds the animator events without a game: glide target, the snap
on a long jump, completion on a new update, attacks, fade, hop, and that
`off` starts no tween. `terrain_animator_test` finds a fountain on the
map, swaps it to its own frame 1 and back, follows a cell that changes, a
fountain under a creature and a cleared map, checks `reduced` and `off`,
NetHack's one-frame tiles, a tile-size switch, and a map file whose
fountain has three frames. `map_look_test` loads the small map files in
`godot/tests/tiles/fixtures/` and checks variants (the hash against values
worked out by hand, at least 3 pictures over a 20x20 floor, the same picture
after a redraw, a level change and back, and tileset switches, none on an
animated tile or an icon), shadow bands only below walls and ellipses only
under creatures and objects, a set without the keys drawing as before, and
whole-step zoom at 32 px. `tileset_test` checks each tileset against the sheets it
comes from, the HD tilesets against their sources (same tiles mapped,
Scale3x centres, smoothed rather than enlarged), the frame calls on a
two-frame creature and a one-frame object, map files with 32 px and 24 px
tiles, and an open map switching tile size; for Painted, that it loads at
64 px, draws every feature, effect, object, monster and hero from its own
sheets, gives frames to every feature the terrain animator animates and
to its creatures, gives a monster a 64 px icon, draws objects NetHack
shows alike as one picture, and that the command icons, menu icons and
quick bar draw objects from it once chosen. `map_animator_test` walks and
idles creatures in Painted as in DawnLike. `test_painted_tileset.py`
tests the generator's rules (blank and wrong-size pictures, look-alike
objects, monsters sharing pixels, coverage floors) on made-up pictures,
the pairing of `monsters.h` with the tile list, the two frames of
monsters and heroes, and that an object's picture comes from its
appearance alone.
