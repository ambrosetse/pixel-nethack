# Architecture: the NetHack bridge

The interface (GDScript) talks to one node, `NetHackSession`. Underneath it,
unmodified NetHack 5.0.0 runs on its own thread and reaches Godot only through
a window port we supply.

```
GDScript UI ── methods ──▶ NetHackSession (C++, main thread)
            ◀── signals ──      │  event queue ▲   ▼ answers / keys
                                │              │   │
                        libnethackcore (C, NetHack thread)
                        NetHack 5.0.0 + engine/src/nh_winport.c
```

## Pieces

| Path | What it is |
|---|---|
| `thirdparty/NetHack` | NetHack at `NetHack-5.0.0_Released`, never edited |
| `engine/src/nh_winport.c` | The window port: NetHack's `window_procs`, built as its `shim` port |
| `engine/src/nh_bridge.h` | The C ABI between the port and C++ (`pnb_host` callback table) |
| `engine/src/nethack_session.*` | The `NetHackSession` node: queue, blocking answers, signals |
| `engine/src/nh_corelib.*` | Loads the NetHack library for each game |
| `engine/nethack.SConscript` | Builds NetHack, runs its generators under `build/`, stages data |
| `godot/bin/` | Built libraries and `pixelnethack.gdextension` |
| `godot/nethack/` | Built data: `dat/` (NetHack's files), `tiles.png` + `tiles.json` |

## Thread model

- `start_game()` starts a dedicated thread (16 MiB stack) that runs NetHack's
  own Unix `main` until the game ends. Only one game runs at a time.
- Window procs that only report (map glyph, message, status) queue an event and
  return. Procs that need an answer (key, yes/no, direction, text, menu, text
  window) queue a request event and **block the NetHack thread** until the
  matching method is called.
- The node drains the queue every process frame and emits every signal **on the
  main thread**. The NetHack thread never touches the Godot API; events carry
  plain C++ data.
- Every request signal carries a `request_id`, unique for the life of the
  node. Answer with that id: an answer whose request is no longer open is
  refused (the method returns `false`), so a late tap can never land on the
  next prompt. Passing `-1` answers whichever request of that kind is open.
- Every request ends with `request_closed(request_id)`, however it ended: the
  UI's answer, a queued key, NetHack re-asking, or `save_and_exit()`. Close
  the matching dialog on it, not on your own answer.
- Keys are queued, so typing ahead works: a queued key also answers a yes/no
  or direction prompt and dismisses a text window, as on a terminal. Map
  clicks queued while one of those is open are dropped; they never answer it.
- NetHack keeps state in statics it never resets, so NetHack and the port are
  a separate shared library (`libnethackcore.*`), loaded fresh for each game
  and unloaded after it. If a platform does not really unload it, the next
  game loads a copy placed in a new private temporary directory.
- NetHack ends a game by calling `exit()`; the core is compiled with
  `exit` redirected to a function that returns to the thread's entry point.
- NetHack opens its files relative to the working directory, so the game
  thread `chdir`s into the playground. Godot itself uses absolute paths.
- NetHack's Unix `main` sets a restrictive process-wide umask. The port puts
  the host's umask back as soon as its window procs start, so directories
  Godot creates mid-game stay usable.

## Data

`scons` generates NetHack's data (`makedefs`), the glyph→tile map
(`tilemap`) and a tile atlas from NetHack's own tileset, into
`godot/nethack/`. On `start_game()` the files listed in
`res://nethack/dat/manifest.txt` are copied into the playground
(`user://nethack` by default) when its manifest differs. Saves, scores and
bones stay there. Exports must include `nethack/*` as non-resource files.

Translated data files (help, rumours, oracles, encyclopedia, quest text;
`i18n/dat`, see `i18n/README.md`) are staged as `dat/i18n/<language>/` with
a manifest each; the compiled ones go through `makedefs_utf8`, a makedefs
that keeps UTF-8. `start_game()` with a `language` copies them over the
English files, and records the language in the playground's manifest, so
starting in another language (or English) copies again. NetHack itself is
not changed: it reads whatever files the playground has. A save restored in
another language than it was made in can show a garbled oracle, since
NetHack keeps the oracle file's offsets in the save.

The atlas is `tiles.png`: tile *n* is at column `n % columns`, row
`n / columns` of `tile_size` squares (`tiles.json`). The tile index in
signals comes from NetHack's tilemap. Background is transparent.

## API

### Methods

| Method | Use |
|---|---|
| `start_game(options: Dictionary) -> bool` | Keys (all optional): `name`, `role`, `race`, `gender`, `alignment`, `options` (Array of NetHack option strings, e.g. `"!autopickup"`), `playground`, `data_dir`, `language` (`zh_TW`, `zh_CN`, `ko` or `ja`: that language's data files, see Data). Missing role/race/gender/alignment are asked through `menu_requested`. |
| `save_and_exit()` | Save now and end the game, from any state (NetHack's hangup save). For app backgrounding and closing. Freeing the node does this too. |
| `is_running() -> bool` | A game thread is active. |
| `send_key(key: int)` / `send_keys(text: String)` | Queue keystrokes (NetHack commands). |
| `send_extended_command(name: String)` | Queue `#name`, e.g. `"pray"`. |
| `send_click(x, y, button := 1)` | Map click as NetHack mouse button 1 or 2. By default 1 runs `therecmdmenu` (a menu of actions for that square) and 2 runs `clicklook`; NetHack's `BIND` config option rebinds them. |
| `answer_prompt(key: int, request_id := -1) -> bool` | Answer `prompt_requested` (or a direction by key). |
| `choose_direction(dx, dy, dz := 0, request_id := -1) -> bool` | Answer `direction_requested`; `dz` ±1 is up/down, all 0 is self. |
| `submit_text(text, request_id := -1) -> bool` / `cancel_text(request_id := -1) -> bool` | Answer `text_requested`. |
| `choose_menu_items(indices: Array, counts := [], request_id := -1) -> bool` / `cancel_menu(request_id := -1) -> bool` | Answer `menu_requested` with item `index` values; a count of -1 (default) means all. |
| `dismiss_text_window(request_id := -1) -> bool` | Answer `text_window_requested`. |

Each answer method returns `false`, with a warning, when the request it names
(or, with `-1`, any request of its kind) is no longer open.

### Signals

| Signal | Meaning |
|---|---|
| `map_glyph(x, y, glyph, tile, ch, color, flags, bg_glyph, bg_tile)` | A map cell changed. `x` 1–79, `y` 0–20. `flags` are NetHack's `MG_*` glyph flags. `bg_glyph` is the terrain under an object, monster or the hero on a seen cell (floor, corridor, water…), otherwise unexplored. |
| `map_cleared()` / `map_flushed()` | Map wiped (level change) / a batch of updates is complete. |
| `map_under(x, y, glyph, tile)` | What the hero sees or remembers under the creature on a cell: an object, boulder, trap or dungeon feature from NetHack's map memory. `-1` means nothing, or no creature there. It is sent when it changes. |
| `cursor_moved(x, y)` / `player_moved(x, y)` | Map cursor / hero position. |
| `hero_changed(glyph, tile, steed_glyph, steed_tile)` | The hero's own glyph (role and gender, or a polymorphed form), and while riding the steed's glyph on the hero's square (`-1` on foot). Sent when either changes. |
| `status_changed(field, value, color, percent)` | `field` is one of `title str dx co in wi ch align score cap gold energy energy_max xp_level ac hit_dice time hunger hp hp_max level_desc exp_points weapon armor terrain version`, plus `depth` (the level's depth as a number string, e.g. `"3"`) and `dungeon` (the branch name, e.g. `"The Dungeons of Doom"`, `"The Quest"`), which follow every `level_desc`; `percent` drives HP/Pw bars. |
| `conditions_changed(conditions)` | Active conditions, e.g. `["Blind", "Conf"]`. |
| `status_flushed()` | A batch of status updates is complete. |
| `message(text, attr)` | A message-log line. |
| `inventory_changed(items)` | Full inventory, one Dictionary per item: `letter` (a one-character String), `text`, `glyph`, `tile`, `object_class`, `quantity`, `worn`, and `slots`, an Array of the slots the item is in (`[]` when not worn; names in [GAME_UI.md](GAME_UI.md#paperdoll)). |
| `input_requested()` | NetHack waits for a command. |
| `position_requested()` | NetHack is picking a map position (travel, jump, farlook…); the `input_requested()` that follows asks for it, and a click answers. |
| `prompt_requested(query, choices, default_key, request_id)` | Yes/no-style question; `choices` empty means any key. |
| `direction_requested(query, request_id)` | Pick a direction. |
| `text_requested(prompt, kind, request_id)` | Text entry; `kind` is `getlin`, `name` or `extcmd`. |
| `menu_requested(window, prompt, how, items, request_id)` | `how`: 0 display only, 1 pick one, 2 pick any. Items: `index, text, glyph, tile, accelerator, group_accelerator, attr, color, selectable, preselected`. |
| `text_window_requested(window, lines, request_id)` | A text page to show until dismissed. |
| `request_closed(request_id)` | That request is over, answered by the UI or not. |
| `bell()` | NetHack beeped. |
| `game_ended(status, game_over, saved)` | The thread finished; a new game may start. |

## Building and testing

See the README. The smoke test (`godot/tests/smoke_test.gd`) is the
executable example of this API.

## Platforms

| Platform | Build | Core library | A second game in one process |
|---|---|---|---|
| Linux x86_64 | GCC/Clang | `.so` beside the extension | reloaded; copy fallback |
| Windows x86_64 | MinGW-w64, cross from Linux | `.dll` beside the extension | reloaded; copy fallback |
| macOS universal | Apple Clang | `.dylib` in `Contents/Frameworks` | reloaded; copy fallback |
| Android arm64, x86_64 | NDK Clang | `.so` in the APK, opened by name | reloaded if Android unloads it |
| iOS arm64 | Xcode Clang | its own framework, embedded by Godot | reloaded if iOS unloads it |

- **Reloading.** Each game loads the core and closes it afterwards. Where the
  system keeps a closed library mapped, desktop builds load a copy from a
  private temporary directory. Android and iOS only run code from the app's
  own package, so there is no copy: `start_game()` returns `false` with the
  error "close and reopen the app to play again".
- **iOS** wraps every `.dylib` the export lists in a framework
  (`Frameworks/<name>.framework/<name>`), so `CoreLibrary` looks for the core
  in `../<core>.framework/` beside the extension's own framework.
- **Windows** does not use NetHack's `sys/windows/windmain.c`: that starts its
  console or GUI port and keeps files beside the executable and in the user
  profile. `engine/src/nh_winmain.c` follows the Unix entry point instead, so
  every file stays in the playground, with saves in `save/`. Windows NetHack
  names a save `<name>.NetHack-saved-game`, with the name `fname_encode`d
  (characters other than letters, digits, `_`, `-` and `.` become `%XX`)
  rather than regularized. NetHack's Windows sources expect a
  case-insensitive file system, so the build writes lowercase-forwarding
  headers under `build/nh/winshim/`.
- **Data.** Exports include `nethack/*` (the data, tiles, `LICENSE` and the
  godot-cpp and Lua notices under `licenses/`) and `tilesets/*` (other
  tilesets' sheets, maps and licences, also imported with `keep`) as
  plain files inside the `.pck`, APK or app bundle; `start_game()` copies
  `nethack/dat` from `res://` to the playground under `user://`, so the same
  code works from inside an APK or an iOS bundle. `tiles.png` is read as
  plain bytes, so the build gives it a `keep` import file: imported as a
  texture, the PNG itself would be left out of exports.
- **Signing.** None. The Android build is signed with a key CI generates for
  each run; the iOS project is built with signing off (Godot needs a team id
  to write it, so CI passes a placeholder); macOS gets Godot's ad-hoc
  signature.

## Notes for platform builds

- Compiler: GCC or Clang (`CC`/`CXX` to override, `HOST_CC` for the
  generators when cross-compiling). The zig toolchain builds but the
  extension crashes at process exit (its static libc++), so it is not
  supported.
- A new platform needs its entries in `pixelnethack.gdextension`, under both
  `[libraries]` and `[dependencies]` (the core library), and a check that
  `CoreLibrary` can find and load the core there.
