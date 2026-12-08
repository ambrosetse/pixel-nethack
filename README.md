# Pixel Nethack

A touch-first Godot 4 client for [NetHack](https://github.com/NetHack/NetHack) 5.0.0, for
Windows, Linux, macOS, Android and iOS. NetHack's own engine runs unmodified underneath, through
a GDExtension window port.

- **Every command by mouse or touch:** the dock at the bottom holds the most-used commands, and
  **More** opens every NetHack command as an icon grid in tabs (Move, Actions, Items, Magic, Look,
  Game). Whatever a command asks next (an item, a direction, a spot on the map, yes or no) is
  answered by tapping too.
- **Tilesets:** the map is drawn with **DawnLike HD** by default: the
  [DawnLike](https://opengameart.org/content/dawnlike-16x16-universal-rogue-like-tileset-v181)
  16×16 tileset by DawnBringer and DragonDePlatino (CC BY 4.0), upscaled to 48×48 with the
  Scale3x pixel-art scaler. Also DawnLike at its own size, **Dungeon Crawl** (32×32 dungeon tiles
  from [Dungeon Crawl Stone Soup](https://github.com/crawl/tiles), CC0, with an animated fountain,
  water, altar flames and vortices), **Painted** (64×64 original art for Pixel Nethack, drawn by
  the project's own scripts, CC BY-SA 4.0: every dungeon feature, effect, object and monster and the
  hero of every role, with animated water, lava, fountains, altars, magic traps and creatures), and NetHack's own tiles, plain or HD.
  Tiles start larger on screen (12 across the short side) and pinch or the wheel zooms both ways.
  Switch in Settings, from the title screen or the in-game menu.
- **Animations:** creatures walk between squares, with a step hop and DawnLike's second frame,
  facing the way they go. Every creature idles in place. Attacks wind up and lunge, with an
  original slash, claw or bite mark, sparks and a recoil on a hit, and a whiff and a sidestep on
  a miss. A new level fades in, picked-up items hop and heavy hits shake the camera. Fountains
  spray, water ripples and shimmers, lava glows, altars flicker, fire traps burn like braziers,
  and features with a second DawnLike frame animate. Lit rooms have flickering wall torches, and
  torches, lava, altars and fire cast a warm glow, in every tileset. Settings turns them down
  or off.
- **Two UI styles:** **Classic**, flat and dark, and **Painted**: carved wood, leather and gold
  trim, ornate HP and Pw bars, a framed portrait of the hero and a painted title backdrop, with
  headings in the Cinzel serif. Switch in Settings; every open screen restyles at once. The Painted
  art is this project's own, drawn by a script (`tools/ui/painted_art.py`), see
  [docs/GAME_UI.md](docs/GAME_UI.md#ui-styles).

  ![The title screen in the Painted style](docs/images/painted-title.png)
- **Languages:** English, Traditional and Simplified Chinese, Korean and Japanese, interface and
  game text alike (pick one in Settings). The game-text translations come from
  [game-nethack-client](https://github.com/ambrosetse/game-nethack-client), see
  [i18n/README.md](i18n/README.md).

## Download

Get the latest build for your platform from the
[latest release](https://github.com/ambrosetse/pixel-nethack/releases/latest).
None of the builds are signed, so each system asks you to confirm once:

- **Windows** (`…-windows-x86_64.zip`): unzip and run `PixelNethack.exe`. If SmartScreen
  warns you, choose **More info › Run anyway**.
- **Linux** (`…-linux-x86_64.tar.gz`): extract and run `PixelNethack.x86_64`.
- **macOS** (`…-macos-universal.zip`): unzip, then right-click `Pixel Nethack.app` and choose
  **Open**, then **Open** again; or run `xattr -dr com.apple.quarantine "Pixel Nethack.app"`.
- **Android** (`…-android.apk`): open the file on the device and allow your browser or file
  manager to **install unknown apps** when asked. Each release is signed with a new key, so
  uninstall the old version before installing a newer one (this deletes your saves).
- **iOS** (`…-ios-unsigned.ipa`): sideload it with a tool that signs it with your own Apple ID,
  such as AltStore or Sideloadly; or open `…-ios-xcode-project.zip` in Xcode, set your team
  under Signing & Capabilities, and run it on your device.

Each release also includes the full source (`…-source.tar.gz`, NetHack included). The Windows,
Linux, macOS and iOS Xcode archives carry `LICENSE` and `THIRD-PARTY-NOTICES.txt`; the app shows
both under **About and licence**.

## Building

Needs Python 3, [SCons](https://scons.org) 4.x, GCC or Clang, and
[Godot 4.7.2](https://godotengine.org/download).

```sh
git submodule update --init --recursive
scons            # add target=template_release for a release build
```

This builds the extension and NetHack into `godot/bin/` and NetHack's data
into `godot/nethack/`. Set `CC`/`CXX` to choose the compiler.

Other platforms (CI builds them all; see `.github/workflows/build.yml`):

```sh
scons platform=windows use_mingw=yes target=template_release   # on Linux, MinGW-w64 (posix threads)
scons platform=android arch=arm64 target=template_release      # ANDROID_HOME with NDK 28.1.13356709
scons platform=macos arch=universal target=template_release    # on macOS
scons platform=ios arch=arm64 target=template_release          # on macOS with Xcode
```

Then export with a preset from `godot/export_presets.cfg`, for example
`godot --headless --path godot --export-release "Linux" ../export/linux/PixelNethack.x86_64`.
`tools/godot_templates.py` installs just the export templates you need.
The Android export needs a keystore in the `GODOT_ANDROID_KEYSTORE_*` environment variables, and the
iOS export a team id; never commit either.

## The Painted tileset

Painted is drawn entirely by `tools/tilesets/painted/` (pure Python, no image library). After
changing a script there, redraw the sheets and `map.json` and commit them:

```sh
python3 tools/tilesets/painted/painted.py build      # redraw
python3 tools/tilesets/painted/painted.py check      # what CI runs
python3 tools/tilesets/painted/painted.py coverage   # what is drawn, per kind
```

Its art is original: no sprite, palette or traced shape from another game is copied, fetched or
derived, and every picture is reproducible from the scripts. Monsters are drawn from NetHack's own
facts about them in `monsters.h` (class, colour, size, attacks); the hero has a design per role and
gender. More in
[docs/GAME_UI.md](docs/GAME_UI.md#tilesets).

## Releasing

Push a tag `vX.Y.Z` on `main`: the Release workflow builds every platform and publishes a
GitHub Release with one package per platform and the source archive. Running the workflow
by hand is a dry run that uploads the same files as an artifact instead.

## Testing

A headless smoke test plays two short games through the bridge (save, then
restore and quit) and exits 0 on success. On a fresh checkout, import the
project once first so Godot registers the extension:

```sh
godot --headless --path godot --import || true
godot --headless --path godot -s res://tests/smoke_test.gd
```

The import finishes its work but Godot 4.7.2 then crashes while shutting
down, with any godot-cpp 10.0.0 extension loaded (reproduced with a one-class
extension), hence `|| true`.

The other tests, translations included, are listed in [docs/DIALOGS.md](docs/DIALOGS.md) and
[docs/GAME_UI.md](docs/GAME_UI.md); CI runs them all.

How the bridge works, and its API: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Licence

NetHack is distributed under the NetHack General Public License; see `LICENSE`. The app also
contains Godot Engine, godot-cpp and Lua, which are MIT licensed, a subset of Noto Sans CJK,
under the SIL Open Font License 1.1 (`godot/assets/fonts/OFL.txt`), and the Cinzel font, under the
same licence (`godot/assets/fonts/cinzel/OFL.txt`); their notices are in the app's About view and
in each release archive's `THIRD-PARTY-NOTICES.txt`. The Painted tileset's sheets are under
CC BY-SA 4.0 (`godot/tilesets/painted/LICENSE.txt`). The Painted UI style's pictures are original
art drawn for this project by `tools/ui/painted_art.py`, under CC BY-SA 4.0
(`godot/assets/ui/painted/LICENSE.txt`).
