# Dialogs, title screen and saving

The interface answers every NetHack request through a dialog. The autoload
`PromptRouter` (`godot/scripts/dialogs/prompt_router.gd`) attaches to any
`NetHackSession` that enters the tree and opens one dialog per request:

| Request signal | Dialog | Answers with |
|---|---|---|
| `menu_requested` | `MenuDialog`: pick none, one or any; headers, tile icons, counts, All/None | `choose_menu_items` / `cancel_menu` |
| `prompt_requested` with choices | `QuestionDialog`: one button per choice, default highlighted | `answer_prompt` |
| `prompt_requested` without choices | `QuestionDialog`: the object letters from the `[...]` in the query, named from the inventory, plus `?` and `*` | `answer_prompt` |
| `direction_requested` | `DirectionDialog`: compass, self, up, down | `choose_direction` / `answer_prompt(27)` |
| `text_requested` | `TextEntryDialog`: a line edit that raises the on-screen keyboard | `submit_text` / `cancel_text` |
| `text_window_requested` | `TextWindowDialog`: a scrolling fixed-width reader | `dismiss_text_window` |

The inventory is NetHack's own: `i` opens it as a menu.

Every command button (see [GAME_UI.md](GAME_UI.md#commands)) ends in one of
these dialogs, or in a map tap: which item (`QuestionDialog`, with `?` and
`*` opening NetHack's menus), which direction including up, down and self
(`DirectionDialog`), which spell (`MenuDialog`), yes/no, a count (the
menus' counts), text (`TextEntryDialog`, for engrave, call, name and wishes,
with the on-screen keyboard where the platform has one). A position (travel,
jump, farlook, teleport) is a tap on the map, and the direction after a
prefix (fight, run, rush) a `DirectionDialog` the game scene opens itself.

Dialogs go under a CanvasLayer named `Dialogs` beside the session, if the
game scene has one, and otherwise under the router's own layer. While a dialog
is open it takes all key presses, so none reaches the game's own keyboard
handling. On desktop, letters choose menu items, Enter accepts and Esc
cancels. `PromptRouter.is_dialog_open()` tells the rest of the interface
whether a dialog is open. The Android back button first closes a dialog,
then what the game scene shows over the map (the command panel, its own
direction dialog, the Equipment view, a position pick: nodes in the
`closes_on_back` group, by
`close_overlay()`), and only then opens the game menu.

A **Menu** button in the top-right corner (also opened by the Android back
button) opens Inventory, **Equipment** (the Equipment view, over the game; see
[GAME_UI.md](GAME_UI.md#equipment-view)), Help, Discoveries, **Settings** (the Settings view, over
the game: tileset, animations and UI style; see [GAME_UI.md](GAME_UI.md#tilesets)) and
**Save and quit**. **Save and
quit** sends NetHack's own save command, `S`.

## Title screen and saving

`res://scenes/title/title.tscn` is the main scene. **Settings** opens
`res://scenes/settings/settings.tscn`. **Continue** appears when
NetHack has a save file for the last player name. **New Game** takes a name,
and either picks a random character or lets NetHack ask through its menus.
Both call `PromptRouter.launch(options)`. That opens
`res://scenes/game/game.tscn` and starts the game through the scene's
`start_options` and `start()` when the scene has them. NetHack restores a save
by itself when a game starts under a name that has one.

Names may use ASCII letters, digits, spaces, `_` and `.`; the name field
drops anything else as it is typed and says so. NetHack cuts a name at its
first `-`, so a save would not match the name the player typed. `SaveGames` finds the save by
the name NetHack gives the file: on Windows `save/<enc>.NetHack-saved-game`,
where `<enc>` keeps A–Z, a–z, 0–9, `_`, `-` and `.` and writes every other
UTF-8 byte as `%` and two hex digits ("Ann Lee" is `Ann%20Lee`); elsewhere
`save/<uid><name>` with `.`, `/` and space turned into `_`.

**Language**, in **Settings** (title screen, or **Menu › Settings** in a
game), lists English, 繁體中文, 简体中文, 한국어 and 日本語. It starts
on the OS locale's language (the Hant or Hans script if given, else zh_TW,
zh_HK or zh_MO: Traditional, other Chinese: Simplified; ko; ja; anything
else: English), and a pick is saved in
`user://settings.cfg` under `[language] code`. Picking one switches the
interface at once (the Settings view and the title screen under it lay
themselves out again) and the game text
from the next game: `launch()` passes the language to `start_game()` and to
`GameText`. Interface strings are `tr()` with English msgids, from
`tools/locale_table.txt` (`python3 tools/build_locale.py` writes
`godot/locale/*.po`). The bundled Noto Sans CJK subset
(`godot/assets/fonts/`, SIL OFL 1.1; rebuild it with
`tools/subset_cjk_font.py` when a translation gains characters) is the
fallback of the default and fixed-width fonts, so every language renders
on every platform.

If a game cannot start (on a phone, usually a second game in one run of the
app), the router goes back to the title screen, which says so and suggests
closing and reopening the app.

| Event | What happens |
|---|---|
| `NOTIFICATION_APPLICATION_PAUSED`, or focus lost on mobile | hangup save (`save_and_exit`), and wait until the save file is written |
| `NOTIFICATION_APPLICATION_RESUMED`, or focus back on mobile | the saved game is started again, which restores it |
| Window close request | save, then quit |
| The game ends (saved or over) | back to the title screen |

If the OS kills the app while it is paused, the save is already on disk and
the title screen offers Continue.

## Look

Every dialog, the title screen, Settings and About take their look from
`DialogStyle` (`scripts/dialogs/dialog_style.gd`): the theme it builds for
the chosen UI style, Classic or Painted (see
[GAME_UI.md](GAME_UI.md#ui-styles)). A dialog names a type variation where
it needs a particular look (`HeaderLabel` for its title, `AccentButton` for
the highlighted button, `SelectedRow` for a chosen menu row) and never a
colour of its own, so switching the style in Settings restyles a dialog
that is open. `PromptDialogBase` joins the `ui_style_users` group and fits
itself again after a switch, since Painted's framed panel has deeper
margins: they come off the scrolling list, never off the 56 px rows and
buttons.

![A menu in the Painted style](images/painted-menu.png)

## Test

```sh
godot --headless --path godot -s res://tests/dialogs/prompt_router_test.gd
```

The test answers every request with key presses and button presses through
the dialogs. It covers a pick-one menu, the inventory, yes/no, direction,
text entry, a pick-none menu, a "which object?" question, pick-any menus, help
text, a save through the game menu, Continue from the title screen, and a
suspend and resume. It exits 0 on a pass.

```sh
godot --headless --path godot -s res://tests/title/save_names_test.gd
```

This one checks the Windows save-name encoding, the name filter, and a game
that fails to start returning to the title screen with its message.

```sh
godot --headless --path godot -s res://tests/i18n/i18n_test.gd
python3 tools/check_translations.py
python3 -m unittest discover -s tools -p "test_*.py"
```

The first runs the game-text matcher on game-nethack-client's cases, a
sample of each catalogue area in each language, the interface catalogues,
the OS-locale mapping, the setting round trip and the title screen's picker,
the font's coverage, and a game in Japanese then English to check the data
files. The others check the catalogues, generated files and tools.
