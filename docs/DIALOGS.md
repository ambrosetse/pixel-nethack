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

Dialogs go under a CanvasLayer named `Dialogs` beside the session, if the
game scene has one, and otherwise under the router's own layer. While a dialog
is open it takes all key presses, so none reaches the game's own keyboard
handling. On desktop, letters choose menu items, Enter accepts and Esc
cancels. `PromptRouter.is_dialog_open()` tells the rest of the interface
whether a dialog is open.

A **Menu** button in the top-right corner (also opened by the Android back
button) opens Inventory, Help, Discoveries and **Save and quit**. **Save and
quit** sends NetHack's own save command, `S`.

## Title screen and saving

`res://scenes/title/title.tscn` is the main scene. **Continue** appears when
NetHack has a save file for the last player name. **New Game** takes a name,
and either picks a random character or lets NetHack ask through its menus.
Both call `PromptRouter.launch(options)`. That opens
`res://scenes/game/game.tscn` and starts the game through the scene's
`start_options` and `start()` when the scene has them. NetHack restores a save
by itself when a game starts under a name that has one.

| Event | What happens |
|---|---|
| `NOTIFICATION_APPLICATION_PAUSED`, or focus lost on mobile | hangup save (`save_and_exit`), and wait until the save file is written |
| `NOTIFICATION_APPLICATION_RESUMED`, or focus back on mobile | the saved game is started again, which restores it |
| Window close request | save, then quit |
| The game ends (saved or over) | back to the title screen |

If the OS kills the app while it is paused, the save is already on disk and
the title screen offers Continue.

## Test

```sh
godot --headless --path godot -s res://tests/dialogs/prompt_router_test.gd
```

The test answers every request with key presses and button presses through
the dialogs. It covers a pick-one menu, the inventory, yes/no, direction,
text entry, a pick-none menu, a "which object?" question, pick-any menus, help
text, a save through the game menu, Continue from the title screen, and a
suspend and resume. It exits 0 on a pass.
