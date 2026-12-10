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
| `scripts/hud/status_bar.gd` | In the Painted style, a framed portrait of the hero (the tile on the hero's square, or the hero's own tile while riding, in the chosen tileset); HP and Pw bars, branch, level name and depth (depth only when the level name does not already give it), AC, XL, gold, turns, encumbrance and conditions, refreshed on `status_flushed`; beside the bars, the hunger indicator: a drumstick drawn in `CommandIcons` (the same in every tileset) coloured by NetHack's hunger field, with its word, pulsing when Weak or Fainting (slower under reduced animations, still when off), a toast over the map on getting worse into Hungry, Weak or Fainting, and a tap opening `HungerDialog` (`scripts/dialogs/hunger_dialog.gd`), which follows the state while open and whose Eat runs the eat command (disabled while NetHack is not waiting for one). |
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
`[tiles] tileset` (`lantern`, `dawnlike_hd`, `dawnlike`, `dcss`, `crypt`, `nethack_hd` or `nethack`).
A player with no saved choice gets Lantern; a saved choice is kept, except
`painted`, the original-art set Lantern replaced, which is read as `lantern`
and written back as `lantern` (`Tilesets.REPLACED`).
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
| DawnLike HD | 48 px | DawnLike, scaled 3x with Scale3x |
| DawnLike | 16 px | DawnLike |
| Dungeon Crawl | 32 px | Dungeon Crawl Stone Soup's tiles (CC0) |
| Lantern (default) | 32 px | Original pixel art for Pixel Nethack, made by its own scripts (CC BY-SA 4.0) |
| Crypt | 32 px | Pixel_Poem's dungeon packs at 2x, the rest of the map, the objects and the creatures drawn in their style |
| NetHack HD | 48 px | NetHack's own tiles, scaled 3x with Scale3x |
| NetHack | 16 px | NetHack's own tiles |

**DawnLike** (DragonDePlatino and DawnBringer, CC BY 4.0) is the art of
DawnLike and DawnLike HD. Its sheets are committed unmodified under `godot/tilesets/dawnlike/`, with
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

**Lantern** is the default, and the project's own art: 32 px pixel art,
drawn on a 32×32 grid and shown crisp (nearest filtering, whole-step zoom,
see **Crisp 32 px** below). Every pixel is one of a 132-colour master
palette of hue-shifted ramps (shadows lean cool, highlights warm), lit
from the top left, with selective outlines coloured by each sprite's own
ramp, no anti-aliasing and no gradients. Creatures, heroes and objects
are lit as rounded solids (`volume.py`): a highlight, a lit side, a half
tone, a core shadow inside the edge and reflected light on it, with a
rim light behind. Each surface is drawn as its material: flagstones
worn, stained, pitted, cracked and mossy in the grout; masonry with
recessed mortar, chisel marks and grain; polished metal with a specular
glint and a sheen streak;
cut gems in facets, potions with light bent through the glass, water and
lava rippling, ice frosted; cloth hanging in creases, hair in strands, wood
and leather grained (`kit.detail()`, `dungeon.weather()`). Walls are three-quarter view, a
lit top face over a darker front of stone courses, drawn for every wall
orientation in each wall style (main, Mines, Gehennom, Fort Ludios,
Sokoban). Room floors (lit and dark) have 5 pictures, corridors 3 and
every wall 3, picked per cell by the map's **Variants** (below), and the
map file asks for **Shadows** (below) under walls, creatures and objects.
It covers every NetHack tile: every dungeon feature (122), effect (118) and
"other" tile, every object (483), every monster (763 tiles) and the hero
of every role (26). The heroes and the monsters met first and in the
Mines are drawn one by one, with a second frame; every other monster comes
from its class's body plan in NetHack's colour and size. Objects are drawn
from their appearance only, so objects NetHack shows alike are one
picture and an unidentified object gives nothing away. The sheets and
`map.json` are committed under `godot/tilesets/lantern/` under CC BY-SA 4.0
(`LICENSE.txt` there; listed under **About**), and the scripts are under the
project's licence.

The **originality rule**: every picture is made by committed,
deterministic code in `tools/tilesets/lantern/`, from pixel grids written
in the source and shapes drawn by it. Nothing is fetched, traced or copied
from another game or asset pack, and no image is read except NetHack's tile
list (to know which tiles there are) and the committed sheets (to compare
them). Other games are a reference for the genre's standard only.

```sh
python3 tools/tilesets/lantern/lantern.py build      # draw the sheets, write map.json
python3 tools/tilesets/lantern/lantern.py check      # CI: fail if anything is stale or wrong
python3 tools/tilesets/lantern/lantern.py preview    # the docs/images/lantern_*.png previews
python3 tools/tilesets/lantern/lantern.py coverage   # coverage per kind, tiles not drawn
```

`check` fails on a stale `map.json`; a committed sheet whose pixels differ
from the generator's, is missing or left over, or has no `.import`; a
frame or variant that is not 32×32 or is blank; any colour outside the
palette, or alpha other than 0 or 255; two different monsters with the same
pixels; objects NetHack shows alike drawn differently; any kind of tile
below its floor in `floors.txt` (100% for every kind); a hero, or a monster
not on the temporary `actions_exempt.txt`, without a 4-frame idle with
frame times and its walk (2 or more), attack, hurt and death (2–3) frames;
an action frame that is blank or not 32×32; frame times not one per frame;
and variant frames or actions out of line with the tile's variants. How the
scripts are laid out is in the docstring of `lantern.py`: `palette.py` (the
ramps), `sprite.py` and `shapes.py` (grids, outline, light), `kit.py` (the
shading, rim light, outline and size rules the heroes and items are drawn
with, and the monsters will be), `anim.py` (idle frames, frame times and
actions), `people.py` (the heroes), `dungeon.py` (floors, corridors and
walls), the creature modules (`figure.py`, `outfits.py`, `creatures.py`,
`beasts.py`, `early.py`, `classes.py`, `bodies.py`), `wares.py` for
objects, and one module per sheet in `kinds/`. A kind module defines
`sprites(tiles)` and may define `variants(tiles)`; a tile no module draws
falls back to NetHack's.

![Lantern terrain: walls of every style and orientation, floors and corridors with their variants, doors, stairs, furniture, water, lava and traps](images/lantern_terrain.png)

![Lantern monsters: a hero beside the biggest monsters, every monster drawn one by one followed by its variants, then one monster of each class plan](images/lantern_monsters.png)

![Lantern objects: the common kit, food, gold and gems, every appearance of potions, rings, wands, amulets and scrolls, then objects with their variants](images/lantern_objects.png)

Objects drawn to the kit's standard are in `items.py` (`lay()` lights a
material map and sets it on the ground; `ITEM_BOX` is the most an object
fills, smaller than a human so a creature on a pile is never crowded); the
rest go through `wares.place()`, which grows them toward that box and lifts
them to the kit's ramps, edge light, rim light and outline. Gold, gems,
wands, rings, amulets and potions glint or bubble: a still held for
seconds, then three short frames under `"frame_ms"`, every variant with its
own under `"variant_frames"`. The kit objects and every food, gold, rock
and gem have one to three variants: another pose (a potion on its side, a
shield lying flat), another arrangement (two or three of it, a stack) or
another state (a box open, a cloak folded), chosen from the appearance
only, so look-alikes share them. The tests hold every variant apart from
the tile's other pictures (`wares.picture_difference`, which sees through a
lean or a mirror) and every variant of a shuffled appearance apart from
every variant of the others.
`lantern_objects_anim.png` (an APNG) plays the sparkle.

![The Lantern heroes, every role, male above, female below](images/lantern_heroes.png)

`lantern_heroes_anim.png` (an APNG) plays every hero through idle, walk,
attack, hurt and death; `lantern_heroes_frames.png` lays each hero's frames
out in a row. `lantern_monsters_anim.png` plays a row of monsters the
same way.

Frames: water and the Plane of Water's water, molten lava and the wall of
lava, the fountain and every magical trap have 4; the fire trap 3; the
sink and every altar 2. That is every feature the terrain animator gives
an effect to ([Animated terrain](#animated-terrain)), so the tileset test
checks each has frames. Every hero has a 4-frame idle (a breath, a
blink, a glance) with its frame times, and walk, attack, hurt and death
frames under `"actions"`. So does every monster, posed by its gait: wings
beat, slimes wobble, serpents ripple, floating things bob and rooted
things pulse. The common monsters drawn one by one have 2 or 3 variants
each (markings, coat, scars, gear), with frames and actions of their own.

**Crypt** is drawn from the 2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence. `tools/tilesets/crypt/crypt_tiles.py
build|check|preview|coverage` makes `godot/tilesets/crypt/` from the pack's
PNGs, vendored unmodified in `tools/tilesets/crypt/source/` and pinned by
SHA-256 in `SOURCE.txt` there (`check` refuses a changed or unpinned file).

- **Pixel scale: 2.** Every pack pixel is drawn 2×2, nearest neighbour,
  into `crypt.png`, so the 16 px terrain, items and characters fill a 32 px
  tile. The Enemy Animations Set's 32 px frames draw their figures at the
  same 16 px scale with room for a swing or a fall, so they become 64 px
  action frames in `crypt_actions.png` (`"cell_sizes"`, below), drawn
  centred on the creature's square: a pixel is the same size in every
  picture, and a swing reaches into the next squares.
- **Creatures.** Skeletons (a sword, or on some cells a scythe: a variant
  with its own actions), vampires, vampire leaders (red cloak) and
  vampire mages (violet cloak) idle on the enemy set's 6-frame idle cut to
  the 16 px window the figure stands in, and walk (4 frames), attack (6),
  flinch (4) and die (8) through its strips, each moved by the same amount
  so the figure does not jump. Ghosts (a floating skull), ghouls, aligned
  and high clerics, the Priest and Archeologist heroes and shopkeepers
  idle on the pack's 4-frame (or 2-frame) loops; shades are a blue flame.
  The pack draws its characters facing right and the map expects art
  facing left, so every creature picture is mirrored.
- **Terrain and objects.** Room floors (5 pictures), dark floors (the same,
  darkened), corridors (3), the main walls (top face, side pillars,
  corners), doors, an up ladder and a ladder into a hole for the stairs, the
  hole, the arrow trap, spiked pit and fire trap (the flamethrower) with
  their frames, webs, coins, chests, large and ice boxes, the skeleton
  key, candles and the Candelabrum (candlesticks), arrows, the iron chain,
  the large shield and four potions (ruby, pink, brilliant blue, sky blue:
  each a flask of its own, so no two appearances look alike), each prop
  with the pack's frames under `"frame_ms"`.
- **Wall decorations.** `"decor"` gives the pack's torch and flag, which the
  terrain animator draws in place of its own torch and as banners between
  them ([Animated terrain](#animated-terrain)).
- **Drawn in the packs' style.** Every other terrain, feature, trap and
  effect tile, and every object whose class shares one shape, is drawn new
  by `drawn_terrain.py`, `drawn_effects.py` and `drawn_objects.py` in
  `tools/tilesets/crypt/`, with the helpers in `pack_style.py`: 16 px art
  scaled 2x like the pack tiles, in the packs' palette (a few ramps the
  packs lack, green and violet, at the same steps of lightness), ringed by
  their one-pixel `#25131a` outline. The Gnomish Mines, Gehennom, Fort
  Ludios and Sokoban walls are the pack's wall pieces retoned. Altars,
  fountain, sink, throne, grave, tree, iron bars, water, lava, ice, air,
  cloud, drawbridges, ladders and the branch stairs, every trap, the zaps
  and beams, the nine-cell explosions, the inside of an engulfer, the
  warnings and the cursor are drawn here. So are potions (on the pack's
  flask), rings, amulets, scrolls, spellbooks, wands, gems and grey stones,
  boulders, statues, the iron ball and venom, each coloured and marked by
  its appearance. `check` fails when two objects of a class that NetHack
  tells apart by appearance have fewer than six pack pixels that differ
  in shape or by a colour difference (CIE 1976 ΔE) of 15 or more, about
  seven times the smallest difference an eye can see. Wands of close
  materials carry bands of different colours or places. Only objects of one class and one appearance look
  alike, as in NetHack: the white gems, the gray stones (a rock is drawn
  apart from them), and the real and imitation Amulets.
- **Gear drawn in the packs' style.** `drawn_gear.py` draws every weapon,
  armour, food and tool the packs lack, and each class's generic icon, in
  families: blades by length (daggers, short, broad, long, two-handed and
  curved swords), polearms by their heads, bows, missiles, clubs and
  maces; helmets, cloaks, boots, gloves and shields by appearance, body
  armour by material (plate, chain, ring, scale, splint, banded, mithril,
  leather, the dragon mails and scales); food by shape; tools by kind. The
  long sword (Excalibur's), the unicorn horn, the Bell of Opening, the Book
  of the Dead, the crystal ball, the lamp and the tinning kit are one-off
  drawings, and the corpse and the egg have two piles each as variants, as
  Lantern's do. Objects NetHack shows alike share one picture (the magic
  lamp is the oil lamp, the three wooden shields one shield), and `check`
  fails if they do not. It also fails if any object or map tile falls
  back to Lantern.
- **Creatures drawn in the packs' style.** Every monster and hero the
  packs do not draw is drawn new by `tools/tilesets/crypt/crypt_creatures/`
  onto `crypt_creatures*.png`, from constants measured on the packs
  (`style.py`: palette ramps, the `#25131a` outline, a head as tall as the
  body below it, two or three tones lit from the top left, a 4-frame idle
  at 200 ms). Humanoids are a chibi rig (`rig.py`) dressed per monster;
  the other classes are hand-drawn 16 px body plans (`plans.py`: quadruped,
  snake, insect, blob, dragon, eye, bird and more), coloured by the
  monster's NetHack colour and varied by size and per-class features. The
  Mines and early monsters, soldier ants, dragons, liches, the Riders and
  the major demons are designed one by one (`bestiary.py`). Each creature
  idles on 4 frames and has 4 walk, 2 attack, 1 hurt and 3 death frames
  on 32 px cells. `check` fails if one falls back to Lantern, if two of
  a class, or two of one silhouette, cannot be told apart (at least 18
  source pixels differing in shape or by ΔE 20 in colour, stricter than
  the objects' rule), or if a grown pet or steed is not drawn a size step
  bigger than its young. The heroes (`heroes.py`) are every role in both genders with
  their role gear.
- **What still comes from Lantern.** No picture: the build reads
  `godot/tilesets/lantern/map.json` for the paperdoll's layer order,
  families and two-handed weapons, and Crypt draws its own bodies and gear
  layers for them. map.json lists Lantern's own sheets
  (`"../lantern/terrain.png"`, ...), the fallback for a tile Crypt does
  not draw (its picture, frames, actions and variants); `coverage` counts
  any such tile and `check` fails on it. A rebuild picks up any change to Lantern, and
  `check` fails while Crypt is stale.
- **Coverage.** `crypt_tiles.py coverage` counts, per kind, the tiles from
  the packs, drawn in their style, and Lantern's:

  | Kind | Pack | Pack style | Lantern |
  |---|---|---|---|
  | monster | 20 | 743 | 0 |
  | hero | 4 | 22 | 0 |
  | object | 15 | 468 | 0 |
  | feature | 29 | 93 | 0 |
  | effect | 0 | 118 | 0 |
  | other | 0 | 3 | 0 |
- **Chests open.** The chest has the pack's four open frames as its
  `"open"` action. When NetHack asks what to do with the container under
  the hero ("Do what with the chest?"), the badge that shows it in front of
  the hero opens through them and stays open until the next update.
- **Paperdoll.** Every role, the Priest and Archeologist included, has a
  pack-style paperdoll body (`dolls.py`), and every slot's gear family a
  layer drawn on the same rig, in the same 14 poses, so the map and
  Equipment show what the hero wears. The order, families and two-handed
  weapons are Lantern's.

`crypt_room_anim.png` (an APNG) shows a room, `crypt_creatures.png`
every action frame of the animated creatures, `crypt_drawn.png` every
tile drawn in the packs' style, `crypt_bestiary.png` one monster of each
body plan and the signature monsters in every frame, `crypt_heroes.png`
every role and gender, and `crypt_paperdoll.png` each role's body bare
and in four outfits:

![A Crypt room](images/crypt_room_anim.png)

![Crypt creatures: idle, walk, attack, hurt and death](images/crypt_creatures.png)

![Crypt tiles drawn in the packs' style](images/crypt_drawn.png)

![Crypt monsters drawn in the packs' style, every frame](images/crypt_bestiary.png)

![Crypt heroes, every role and gender](images/crypt_heroes.png)

![Crypt heroes dressed by the paperdoll](images/crypt_paperdoll.png)

**The HD tilesets** are made by the build, not committed: SCons runs
`tools/tilesets/pixelscale.py` (Scale2x / Scale3x, pure Python, one tile at
a time so no sprite picks up its neighbour) to write `res://nethack/tiles_x2.png`
and `tiles_x3.png` beside NetHack's atlas, and a Scale3x copy of every sheet
`godot/tilesets/dawnlike_hd/map.json` names into that folder. That map is
DawnLike's, at 48 px, and `dawnlike.py build` writes and `check` checks it
with DawnLike's. Scaling at build time keeps the game's start fast and the
result the same on every platform; the tileset test ties each HD tile to
its source (Scale3x keeps every source pixel at the centre of its 3×3
block). DawnLike HD is smoothed rather than blocky at the larger size,
and a 48 px source tile shows less uneven pixel widths than a 16 px one at
the camera's fractional zoom.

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
| `frame_count(tile, variant = 0) -> int` | 1 for a still tile (NetHack's tiles, most features, any tile out of range), 2 for a tile with a second frame (table above), more where the map gives more. A variant has the frames `"variant_frames"` gives it. |
| `frame_region(tile, frame, variant = 0) -> Rect2i` | The frame's region in `frame_texture()`. `frame` wraps around `frame_count`, so a running counter can be passed as it is. Frame 0 is `variant_region(tile, variant)`. |
| `frame_texture(tile, frame, variant = 0) -> Texture2D` | `texture` for frame 0; `frames_texture(frame)` for the others. |
| `frames_texture(frame) -> Texture2D` | One texture per frame after the first holding that frame of every tile and variant that has it, at the tileset's tile size (Scale3x in DawnLike HD), packed in its own layout: always go through `frame_region`. Null when none has that many. `frame1_texture` is `frames_texture(1)`. |
| `timed_frame(tile, seconds, variant = 0) -> int` | The frame showing `seconds` into the loop by the tile's `"frame_ms"`; -1 where it has none, and the caller keeps its own timing. |

Dungeon Crawl's frames come from `dcss.map` (`tile = a | b | c`), from the
numbered sprites Dungeon Crawl itself animates: the fountain (2 frames),
pools and water (2), the chaotic altar's flames (8) and
the dust, ice, energy and fire vortices (4 each). A frame past the second
is in its own texture: `frame_texture(tile, frame)` gives it.

Frame 0 is exactly what the map draws, so a caller that ignores frames
sees no change. `MapAnimator` animates creatures with them (see [Animations](#animations)), and
map features and objects with frames animate as [Animated terrain](#animated-terrain) describes.

**Frame times.** `"frame_ms"` gives a tile's frames their own times, one per
frame in milliseconds, the first included:

```json
"frame_ms": {"newt,male": [420, 90, 300, 90], "white / diamond": [2400, 80, 80, 80]}
```

Without it, or with fewer times than frames, today's timing applies: 0.55 s
a frame (give or take a fifth) for a creature's idle, 0.5 s for terrain. A
variant takes the tile's times for as many frames as it has. A long first
time and short ones after make an object's sparkle: mostly still, a glint
now and then.

**Actions.** `"actions"` gives a creature's tile the frames played for an
event, each list `[sheet, col, row]` cells in order:

```json
"actions": {"newt,male": {"walk": [[7, 4, 0], [7, 5, 0]], "attack": [[7, 6, 0], [7, 7, 0]],
                          "hurt": [[7, 8, 0]], "death": [[7, 9, 0], [7, 10, 0], [7, 11, 0]]}}
```

`walk` plays across a move's glide in place of the hop and second frame,
`attack` across the wind-up and lunge, `hurt` across the recoil and hit
flash, and `death` where a creature the hero killed stood, then the sprite
fades (see [Animations](#animations)). An object's tile may have `open`:
a container under the hero plays it on its badge when NetHack asks what to
do with it, holds the last frame and shuts at the next update. A missing list keeps today's motion
for that event, so DawnLike, Dungeon Crawl and NetHack's tiles, which give
none, animate exactly as before. `MapTileset` packs every action frame into
textures at most 4096 px a side, each sheet cell once however many tiles
use it.

**Larger action frames.** `"cell_sizes"` gives a sheet cells of another
size, by its index in `"sheets"`: `{"1": 64}` reads sheet 1's
`[sheet, col, row]` cells as 64 px squares. Only action frames may come from
such a sheet (a tile, frame or variant naming one is ignored); the animator
draws an action frame centred on the creature's square, so a 64 px frame in
a 32 px tileset reaches 16 px into each neighbour. `action_region()` gives
the frame's own size. A sheet path may climb out of the map's folder
(`"../lantern/terrain.png"`); it is read as the simplified path.

| Call | Gives |
|---|---|
| `action_count(tile, action, variant = 0) -> int` | How many frames `action` (`walk`, `attack`, `hurt`, `death` or `open`) has; 0 for none. |
| `action_texture(tile, action, i, variant = 0) -> Texture2D` | The texture holding frame `i`; `i` wraps around. |
| `action_region(tile, action, i, variant = 0) -> Rect2i` | Frame `i`'s region in it. |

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
level looks the same each visit. Icons outside the map (dialogs, quick bar,
portrait) always show variant 0, frame 0. `MapTileset` keeps the variants in
`texture` after the tiles; a cell holding one has that slot's atlas
coordinates, so read a cell's tile with `MapView.tile_at()` or
`MapTileset.tile_at_coords()`, and its variant with
`MapTileset.variant_at_coords()`, never from its coordinates.

**Animated variants.** `"variant_frames"` and `"variant_actions"` give each
variant its own frames and actions, in lists aligned with the tile's
`"variants"` (the first entry is variant 1):

```json
"variants":        {"newt,male": [[7, 0, 1], [7, 0, 2]]},
"variant_frames":  {"newt,male": [[[7, 1, 1], [7, 2, 1], [7, 3, 1]], [[7, 1, 2]]]},
"variant_actions": {"newt,male": [{"walk": [[7, 4, 1], [7, 5, 1]]}, {}]}
```

A variant's frames are those after its first, like `"frames"`; a variant
without an entry has none. A variant without its own action list uses the
tile's. A tile with frames shows its variants only when it has
`"variant_frames"` (`MapTileset.shows_variants()`); one with frames and only
still variants shows variant 0, as before variants could animate.

**Carried creature variants.** Items and terrain show their cell's variant.
A creature picks its variant from the hash of the cell where it is first
seen, and keeps it while `MapAnimator` tracks it moving: when a glyph leaves
one cell and the same glyph arrives within 2 squares (the moves it glides),
the arriving cell is drawn with the variant the creature showed
(`MapView.set_carried_variant()`), in every animation setting, `off`
included. A redraw of the cell keeps it. It picks again from its new cell
when tracking is lost: a longer jump or teleport, leaving sight, a new level.

| Call | Gives |
|---|---|
| `variant_count(tile) -> int` | How many variants `tile` has besides its own picture; 0 for most. |
| `variant_region(tile, variant) -> Rect2i` | The variant's region in `texture`; 0 (or out of range) is `region(tile)`. |
| `tile_at_coords(coords) -> int` | The tile drawn from atlas coordinates `coords`, its own picture or a variant; -1 for neither. |
| `variant_at_coords(coords) -> int` | The variant of its tile `coords` draws; 0 for the tile's own picture. |
| `shows_variants(tile) -> bool` | Whether the map shows `tile`'s variants (see above). |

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

### Paperdoll

A map file may give a `"paperdoll"`: a plain body for each role tile and
gear drawn over it by slot and family. Where it does, and the hero's map
tile is one of those role tiles (the hero is not polymorphed), the hero on
the map and the HUD portrait show the hero composed in what they wear;
otherwise the hero is its own tile, as before.

```json
"paperdoll": {
  "order": ["cloak_back", "base", "shirt", "boots", "body", "gloves", "cloak", "shield", "helmet", "weapon"],
  "bodies": {"valkyrie,female": {"idle": [[7, 0, 0], ...], "walk": [...], "attack": [...],
                                 "hurt": [...], "death": [...], "frame_ms": [800, 520, 130, 520]}},
  "layers": {"body": {"plate": {...}}, "cloak": {"cloak": {...}}, "cloak_back": {"cloak": {...}}},
  "families": {"body": {"plate mail": "plate", "ring mail": "mail"}, "weapon": {"long sword": "long_sword"}},
  "two_handed": ["two_handed_sword", "two_handed_axe"]
}
```

- `"order"`: the layers, back to front. `"base"` marks where the body is
  drawn; without it the body is drawn first. `"cloak_back"` is the part of
  the cloak drawn behind the body (so it goes before `"base"`), from the
  cloak slot's item; a `"shirt"` entry draws only with no body armour or
  cloak worn.
- `"bodies"`: `{hero tile key: set}`, one per role and gender.
- `"layers"`: `{layer: {family: set}}`, a layer being a slot or `"cloak_back"`.
- `"families"`: `{slot: {object tile key: family}}`, by the item's appearance
  tile, so it shows nothing the map does not. An item with no family, or
  `""`, draws no layer.
- `"two_handed"`: the weapon families that hide the shield.
- A set is `{"idle": cells, "walk": ..., "attack": ..., "hurt": ..., "death":
  ...}`, each a list of `[sheet, col, row]` cells with the Lantern heroes'
  counts (4, 4, 2, 1, 3), and an optional `"frame_ms"` for the idle frames
  (without it, the hero tile's own timing applies). A layer frame is a whole
  cell, lined up with the body frame of the same index; frame k of the
  composed hero is frame k of the body and of each layer, drawn in order.

The slots drawn are `boots`, `body`, `shirt`, `gloves`, `cloak`, `shield`,
`helmet` and `weapon`. They come from the engine: each item of
`inventory_changed` carries `"slots"`, the slots it is in from its
`owornmask`, one or more of `body`, `shirt`, `cloak`, `helmet`, `shield`,
`gloves`, `boots`, `weapon`, `offhand` (the second weapon when fighting
with two), `swap`, `quiver`, `ring_left`, `ring_right`, `amulet`,
`blindfold` (any eyewear) and `saddle`; `[]` for an item not worn.

`Paperdoll` (one per game, fed the inventory) keeps the slots and composes
the hero; `PaperdollLook` is one composed hero, every frame in one strip
texture. A composition is cached per outfit, so an outfit is composed once
and the frame rate does not change. The map draws the hero's cell from
atlases holding the composed idle frames where the hero's tile is, so it
idles, walks, attacks and is hurt through the same paths as any creature,
in each animation setting, and reports its own tile. An equipment change
shows at once.

| Call | Gives |
|---|---|
| `Paperdoll.set_inventory(items)` | Fills the slots from `inventory_changed`; emits `changed` when they change. |
| `Paperdoll.slot_items() -> Dictionary` | `{slot: inventory item}` for every filled slot, rings and amulet included. |
| `Paperdoll.item_in(slot) -> Dictionary` | The item in `slot`, or `{}`. `Paperdoll.SLOTS` lists every slot. |
| `Paperdoll.look(tileset, hero_tile) -> PaperdollLook` | The hero composed in the current outfit; null to draw the hero's own tile. |
| `Paperdoll.hero_texture(tileset, hero_tile) -> Texture2D` | The composed first idle frame, or the hero's own tile. |
| `PaperdollLook.texture`, `count(action)`, `region(action, i)`, `icon(action, i)` | The strip, how many frames an action has, a frame's region, a frame as a texture. |
| `MapTileset.has_paperdoll()`, `paperdoll_order()`, `paperdoll_body(tile)`, `paperdoll_layer(layer, family)`, `paperdoll_family(slot, tile)`, `paperdoll_two_handed(family)` | The map file's paperdoll, read. |

### Equipment view

`scripts/dialogs/equipment_dialog.gd` (`EquipmentDialog`) shows what the
hero wears. It opens from **Equipment** in the game menu and from the
**Armour** command (`seearmor`, a `local` command: the button opens the view
instead of sending `[`; the `[` key still goes to NetHack). Back, Esc or the
Android back button closes it.

- **The hero**, large: the composed hero (`Paperdoll.look()`) at the largest
  whole-number scale up to 192 px (at least 96 px), drawn with nearest
  filtering, playing its idle frames by the body's `frame_ms`, else the hero
  tile's timing, else 0.55 s a frame. With animation `off` it stands on idle
  frame 0; `reduced` idles as every creature does. With no paperdoll in the
  tileset, or a polymorphed hero, it is the hero's own tile.
- **Every slot** in `Paperdoll.SLOTS` order, rings and amulet included: the
  slot's name, the item's icon from the chosen tileset and its inventory
  text, or "empty". It follows `Paperdoll.changed`, so a change shows while
  it is open.
- **Tapping a slot** shows the item's full inventory line (`a - a +1 long
  sword (weapon in hand)`) below the list. The view has no actions and
  sends NetHack nothing; the game waits underneath.

The hero sits beside the list on a screen wider than tall, and above it on
a phone held upright; the list scrolls.

### Under the hero, and riding

- **Under a creature.** When the hero, or a monster the hero sees, stands on
  an object, a boulder, a trap or a dungeon feature (stairs, an altar, a
  fountain...), the engine's `map_under` names what the hero sees or
  remembers there. `MapView` draws it on its `Under` layer, between the
  terrain and the creature, the way it lies on the floor. It also draws it
  as a half-size badge in front of the creature, in the cell's lower-right
  corner, with a one-pixel dark outline, so the creature never hides it.
  Stepping off or picking it up sends `-1`, and the cell is drawn as before,
  with no badge.
- **Riding.** NetHack draws the steed on the hero's square. The engine's
  `hero_changed` gives the hero's own tile and the steed's. While riding,
  `MapAnimator` draws the rider above the steed's back, set toward its rear
  so the steed's head shows. Where the tileset
  has a paperdoll body for the hero's tile, the rider is the composed hero.
  Otherwise it is the hero's own tile. The rider plays its idle and follows
  the steed's walk and lunge. A flash on the steed flashes the rider too.
  `MapView.hero_tile()` is the rider's tile, so the portrait and the
  Equipment view show the hero, not the steed. On dismounting, the hero is
  drawn alone again.
- An engine without these signals draws nothing under creatures, and the
  steed alone.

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
| Hero or monster moves up to 2 squares | Walks there (0.14 s): a hop with squash and stretch, the tile's second frame mid-step where it has one, and it turns to face the way it walks and keeps facing that way. A tile with `walk` frames plays them across the step instead, without the hop. It keeps its variant | `player_moved`; a creature glyph leaving one cell and the same glyph arriving near it |
| Farther move, or any move onto a new level | Snaps | |
| Hero attacks | Pulls back, lunges toward the target and back, playing its `attack` frames where it has them. A hit draws a slash (a bite for `You bite`) on the target, with sparks, a flash and a recoil, the target playing its `hurt` frames. On a kill only sparks, as the corpse does not move, and a target with `death` frames collapses through them where it stood (0.12 s each), then fades (0.2 s). A miss draws a grey whiff with a puff, and the target sidesteps | `You hit …` / `You kill …` / `You miss …` messages; the target is the square the last move pointed at |
| A monster attacks | The same at the hero, when exactly one hostile creature is next to the hero: a claw mark for `claws`/`scratches`, a bite mark for `bites`/`stings`, a slash for any other blow, and a whiff for `misses` | `The jackal bites!`-style messages |
| HP drops | The hero flashes (with its `hurt` frames); a loss over a fifth of max HP shakes the camera | `status_changed` `hp` |
| Idle | Every creature on the map, pets and the hero included, cycles through all its frames (or its variant's): each for its `"frame_ms"` time where the tileset gives one, else 0.55 s each, give or take a fifth. Each creature runs on its own timer. A tile with one frame (all of NetHack's own tiles) breathes instead, a pixel or so up and down | creature glyphs on the map |
| New level | The map fades in (0.3 s) | `map_cleared` with a change of `depth` or `dungeon` |
| Pickup | The item hops over the hero | `f - a dagger.` for a letter that `inventory_changed` shows as new or grown (the same line on wield or identify does not count) |

Messages are read as NetHack sends them, before any translation.

**Idle uses no sprites**, so a screen full of monsters costs one look at each
creature's cell every 0.05 s, plus a `set_cell` when its picture changes.
The animator adds atlas sources to the foreground layer's tile set from id 1
(`FRAME_SOURCE`) up, one per frame after the first. Each is an atlas built
once per tileset from `frame_region()`, laid out like the map's own atlas
(each variant's frame where the variant's first frame is), so a cell shows
frame k by switching source and keeps its atlas coordinates. A full map of
creatures with four timed frames each costs about 0.5 µs a creature per
tick more than two frames at a fixed time, and nothing is allocated per
tick (`tests/game/action_frames_test.gd` prints the measured cost). A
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
above. **Reduced** keeps walking (shorter, with frames, walk frames and
facing but no hop or squash), the attack's mark and the hit flashes, idle
frames and the fade (shorter), and plays attack, hurt and death frames in
place. It drops the wind-up and lunge, sparks, recoil, sidestep and puff,
the breathing bob, hops and the shake. **Off** starts no tween at all and
stops idle: every cell shows frame 0, and no action frames play.

### Animated terrain

`TerrainAnimator` animates what is not a creature: NetHack's tiles from
`stone` on (map features, traps, zaps, explosions and the like), and the
frames of objects on the map (from `strange object` up to `stone`).
`game.gd` tells it of every cell it draws (`note_cell`) and of a cleared map
(`note_cleared`); it reads the tile of the cell's background and foreground
layers from the map itself.

**Frames.** A feature whose tile has more than one frame in the tileset
(`frame_count(tile) > 1`) cycles through them every 0.5 s, all in step, or
by its `"frame_ms"` times where the tileset gives them. An object with
frames (a gem's glint, a potion's bubble) cycles them by its times too, each
object starting at its own point so a pile does not glint in step; its
icons outside the map stay on frame 0. Cells with frame times are looked at
up to 20 times a second (`EFFECT_FPS`), and swapped only when their frame
changes. In
DawnLike that is the `sink`, `fountain`, `cloud` and `poison cloud`, the
`dig beam` and `flash beam`, the four `shield` tiles, `warning 0`–`3`,
every zap tile, the eight `swallow` tiles and the explosions (115 tiles).
No trap, tree, altar, water or lava tile has a second DawnLike frame, and
NetHack's own tiles have none. In Lantern the frames are the water, lava,
fountain, sink, altars and magical and fire traps listed under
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

**The tileset's own torch and banner.** A map file may give `"decor"`:

```json
"decor": {"torch": {"frames": [[0, 4, 6], [0, 5, 6]], "frame_ms": [120, 120]},
          "banner": {"frames": [[0, 6, 6]], "frame_ms": [220]}}
```

A tileset with a `torch` has its frames drawn over the torch's wall cell
in place of the bracket and flame (cycling by their times in **On**, frame
0 in **Reduced**), with the same halo. One with a `banner` also hangs a
banner, on the same terms as a torch, on one wall spot in every two torch
spacings, between two torches (`TerrainAnimator.banner_spot()`); a banner
casts no light. `MapTileset.decor_count()`, `decor_region()`,
`decor_frame()` and `decor_texture` read them. Without `"decor"` (every
tileset but Crypt) nothing changes.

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

**Setting.** **On**: frames (sparkle included), effects, flickering torches
and halos.
**Reduced**: frames (sparkle included), and torches and halos held still; nothing else moves,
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
godot --headless --path godot -s res://tests/game/under_rider_test.gd
godot --headless --path godot -s res://tests/game/action_frames_test.gd
godot --headless --path godot -s res://tests/game/terrain_animator_test.gd
godot --headless --path godot -s res://tests/game/map_look_test.gd
godot --headless --path godot -s res://tests/tiles/tileset_test.gd
godot --headless --path godot -s res://tests/tiles/crypt_test.gd
godot --headless --path godot -s res://tests/tiles/paperdoll_test.gd
godot --headless --path godot -s res://tests/dialogs/equipment_view_test.gd
python3 tools/tilesets/dawnlike.py check
python3 tools/tilesets/dcss.py check
python3 tools/tilesets/lantern/lantern.py check
python3 tools/tilesets/crypt/crypt_tiles.py check
python3 -m unittest tools/test_pixelscale.py tools/test_lantern_tileset.py tools/test_lantern_creatures.py tools/test_lantern_objects.py tools/test_crypt_tileset.py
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
animated tile with only still variants or on an icon), shadow bands only below walls and ellipses only
under creatures and objects, a set without the keys drawing as before, and
whole-step zoom at 32 px. `tileset_test` checks each tileset against the sheets it
comes from, the HD tilesets against their sources (same tiles mapped,
Scale3x centres, smoothed rather than enlarged), the frame calls on a
two-frame creature and a one-frame object, map files with 32 px and 24 px
tiles, and an open map switching tile size; for Lantern, that it loads at
32 px, draws every feature, "other" tile, hero, monster, object and effect
from its own sheets, draws objects NetHack shows alike as one picture and
monsters and objects NetHack tells apart apart, has its variants and
frames on its sheets, and that the command icons, menu icons and quick bar
draw objects from it once chosen; and the default: Lantern with no saved
choice, a saved choice of another set kept, a saved `painted` read and
written back as `lantern`. `map_animator_test` walks and idles creatures
in Lantern as in DawnLike. `action_frames_test` loads
`godot/tests/tiles/fixtures/actions.json`, whose sheet paints each cell one
flat colour so a sprite's colour names its frame, and checks each new key:
idle through every frame at its `"frame_ms"` times, walk frames across a
glide without the hop, attack frames in the lunge, hurt frames in the
recoil with the flash riding on them, death frames then the fade, today's
motion for a tile without them, variant frames and actions and their
fallbacks, a creature carrying its variant across glides and picking again
when tracking is lost, items keeping per-cell variants, objects sparkling
out of step, icons on variant 0 frame 0, `reduced` and `off`, and the cost
of a full map. `paperdoll_test` loads `godot/tests/tiles/fixtures/paperdoll.json`
with a sheet it paints so each pixel names its layer and frame, and checks
the reader, the drawing order and frame alignment, `"base"` placing the
body among the layers, a two-handed weapon
hiding the shield, an item with no family drawing nothing, the polymorph
and no-paperdoll fallbacks, the portrait, the cache (an outfit composed
once), the slots, and the hero on the map idling, acting, changing gear
and standing still with animation `off`. `crypt_test` checks that Crypt
loads at 32 px with every tile drawn, its pack tiles from `crypt.png` and a
sample of the pack-style tiles (a fountain, Mines walls, a zap, an
explosion, a potion, a scroll, a gem) from it too, and a sample of the
rest exactly Lantern's (picture, frames, variants, actions,
paperdoll); a skeleton's six idle frames and 64 px walk, attack, hurt and
death frames, its scythe variant's own actions, the vampires told apart,
animated props and potions drawn apart; the animator walking a skeleton
on a 64 px frame centred on its square, its attack and hurt frames and,
after `You destroy the skeleton!`, its death frames where it stood; a
chest under the hero opening on its badge when asked `Do what with the
chest?` (at once in **Reduced**, not in **Off**) and shutting at the next
update, a box without open frames left as it is; the
tileset's torch and banner on a lit room's wall, flickering in **On**,
still in **Reduced**, and the animator's own torch and no banner after a
switch to Lantern; that the other tilesets give no decorations and
Lantern's action frames keep its tile size; and that Crypt is offered,
saved and read back with Lantern still the default.
`test_crypt_tileset.py` tests its generator: the 2x nearest-neighbour
scale, mirroring, the figure window, the strip sampling, the merge with
Lantern's map, that no tile points at Lantern's sheets, and that
every pack-style tile is 16 px art
drawn 2x. The smoke test checks the engine's
`"slots"` on the Valkyrie's starting kit. `test_lantern_tileset.py`,
`test_lantern_creatures.py` and `test_lantern_objects.py` test the
generator: its palette and check rules, its walls, variants and frames,
its creatures and its objects.

`equipment_view_test` opens the Equipment view on the paperdoll test's
fixture map and checks every slot in order with its item or "empty", a
tapped slot's full line, Back and Esc, the live update on an equipment
change, the composed hero at a whole-number scale idling (still with
animation off), the hero's own tile with no paperdoll and while
polymorphed, the view on screen at 720x1280, 1280x720 and 1920x1080 in both
styles, the slot names in all five languages, and that the game menu and
the Armour command open it without sending NetHack anything.

`under_rider_test` checks the `Under` layer and its badge under the hero and
under a monster: stepping off, a tileset change and a cleared map. It also checks
the rider with and without a paperdoll: drawn over the steed and lifted
onto its back and toward its rear, idling (still with animation off), following the steed's
walk and facing, flashing with it, and gone on dismounting. The portrait and
the Equipment view show the hero while riding.
