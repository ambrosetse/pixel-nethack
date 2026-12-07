# The game scene: map, HUD and input

`godot/scenes/game/game.tscn` is the main scene. Its script,
`godot/scripts/game/game.gd`, owns one `NetHackSession` (see
[ARCHITECTURE.md](ARCHITECTURE.md)) and connects it to the pieces below.

```
Game (game.gd)
├── Session      NetHackSession
├── World
│   ├── Map      map_view.gd     two TileMapLayers: background under foreground
│   │   └── Animator  map_animator.gd  sprites over the map (added by game.gd)
│   └── Camera   follow_camera.gd
├── Hud/Root     hud.gd          status, messages, buttons, quick-use bar, MapTouch
└── Dialogs      CanvasLayer     where a dialog host attaches (see Prompts)
```

| Script | What it does |
|---|---|
| `scripts/game/map_view.gd` | Sets one cell per `map_glyph` signal, with the region the chosen tileset gives for the glyph's tile; `map_cleared` clears it. |
| `scripts/tiles/map_tileset.gd` | `MapTileset`: a picture for every NetHack tile, in NetHack's tile order. `region(tile)` and `tile_texture(tile)` are all the map, the quick-use bar and the dialogs ask of it. |
| `scripts/tiles/tilesets.gd` | `Tilesets`: the choices (DawnLike, the default, and NetHack's own), the saved choice, and `select()`, which redraws every open map. |
| `scripts/game/map_animator.gd` | The animations (below). |
| `scripts/game/animation_settings.gd` | The animation setting: `on`, `reduced` or `off` in `user://settings.cfg` under `[animation]`. |
| `scripts/game/follow_camera.gd` | Follows the hero with smoothing; zoom clamped to 0.75–8; a drag pans until the hero moves. |
| `scripts/game/map_touch.gd` | Full-screen control under the HUD: tap, long press (0.5 s, or right click), drag, pinch, wheel and trackpad zoom. A touch that starts on a HUD control is left to that control. |
| `scripts/hud/status_bar.gd` | HP and Pw bars, branch, level name and depth (depth only when the level name does not already give it), AC, XL, gold, turns, hunger, encumbrance and conditions, refreshed on `status_flushed`. |
| `scripts/hud/message_log.gd` | The newest messages over the map for 4 s, letting taps through to the map; Log opens the scrollable log (300 lines). |
| `scripts/hud/quick_bar.gd` | Five slots. **Set**, then a slot, picks an inventory item; a tap uses it. Saved per character in `<playground>/quickbar-<name>.json`, removed when that game ends for good. |
| `scripts/hud/item_commands.gd` | Item class to command: potion `q`, scroll/spellbook `r`, wand `z`, tool `a`, food `e`, ring/amulet `P`, armour `W`, gem `t`, weapon `w` (a stack of missiles `t`). |

## Tilesets

The map draws from a tileset chosen in **Settings** (title screen, or
**Menu › Settings** in a game), saved in `user://settings.cfg` as
`[tiles] tileset` (`dawnlike` or `nethack`). A change redraws an open map
at once: cells keep their NetHack tile and the map swaps the texture, and
running animations finish first. The same view holds the animation setting
(see [Animations](#animations)) and the language (see
[DIALOGS.md](DIALOGS.md)).

Under an object, a monster or the hero the background layer draws the
terrain there (floor, dark floor, corridor, water…), which the bridge works
out for each seen cell; walls and unseen cells get none.

**DawnLike** (DragonDePlatino and DawnBringer, CC BY 4.0) is the default.
Its sheets are committed unmodified under `godot/tilesets/dawnlike/`, with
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

A new tileset is one more entry in `Tilesets.CHOICES` with its own map file;
it must use NetHack's tile size (16 px).

## Languages

NetHack's text is translated where it is shown, never in the session's
signals: the message log (`game.gd`), the status bar's values, and every
dialog call `GameText.t()` (`scripts/i18n/game_text.gd`) on the line they
display. Code that reads NetHack's text (the getpos instructions, the depth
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
| Search, Rest, Pick up | `s`, `20.` (rest up to 20 turns), `,` |
| Keyboard | Keys as typed; arrows, numpad and Home/End/PgUp/PgDn as vi-keys, Shift to run; Ctrl and Alt combinations, except that a character typed with AltGr or macOS Option is sent as typed |

Map taps and buttons act only while NetHack waits for a command. The
position-picking instructions NetHack prints for a tap-travel or long press
are not logged, since the tap has already picked the square. The game
starts with NetHack's `time` and `showexp` options on, for the status bar, and
`tips` off: the tips describe keyboard controls, and the position-picking tip
would interrupt a tap-travel or long press.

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
it works with any tileset. It never changes which tile a cell shows: while a
sprite stands in for a cell, the cell is drawn with a transparent alternative
of its own tile.

| Event | Animation | From |
|---|---|---|
| Hero or monster moves up to 2 squares | Glides there (0.1 s) | `player_moved`; a creature glyph leaving one cell and the same glyph arriving near it |
| Farther move, or any move onto a new level | Snaps | |
| Hero attacks | Lunges toward the target and back; the target flashes on a hit | `You hit …` / `You miss …` messages; the target is the square the last move pointed at |
| A monster attacks | Lunges at the hero, when exactly one hostile creature is next to the hero | `The jackal bites!`-style messages |
| HP drops | The hero flashes; a loss over a fifth of max HP shakes the camera | `status_changed` `hp` |
| New level | The map fades in (0.3 s) | `map_cleared` with a change of `depth` or `dungeon` |
| Pickup | The item hops over the hero | `f - a dagger.` for a letter that `inventory_changed` shows as new or grown (the same line on wield or identify does not count) |

Messages are read as NetHack sends them, before any translation.

Animations never hold anything up: input and answers go to NetHack as
before, and the first event after NetHack next asks for input (or redraws a
cell under a running animation) finishes every running animation at once.

The setting, under **Animations** in **Settings**: **On** is all of the
above; **Reduced** keeps glides and the fade (shorter) and hit flashes, with no
lunge, hop or shake; **Off** starts no tween at all.

## Layout

The project stretches with `canvas_items` / `expand` from a 720×720 base (a
1280×720 window on desktop), so the short side is always 720 units and
a portrait phone gets a taller canvas rather than smaller controls. The HUD is
anchored to the screen edges, the bottom row wraps on narrow screens, and on
mobile the margins follow the display's safe area.

## Test

```sh
godot --headless --path godot -s res://tests/game/game_scene_test.gd
godot --headless --path godot -s res://tests/game/map_animator_test.gd
godot --headless --path godot -s res://tests/tiles/tileset_test.gd
python3 tools/tilesets/dawnlike.py check
```

The second feeds the animator events without a game: glide target, the snap
on a long jump, completion on a new update, attacks, fade, hop, and that
`off` starts no tween.
