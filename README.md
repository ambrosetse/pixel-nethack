# Pixel Nethack

A touch-first Godot 4 client for [NetHack](https://github.com/NetHack/NetHack) 5.0.0, for
Windows, Linux, macOS, Android and iOS. NetHack's own engine runs unmodified underneath, through
a GDExtension window port.

- **Every command by mouse or touch:** the dock at the bottom holds the most-used commands, and
  **More** opens every NetHack command as an icon grid in tabs (Move, Actions, Items, Magic, Look,
  Game). Whatever a command asks next (an item, a direction, a spot on the map, yes or no) is
  answered by tapping too.
- **Equipment view:** the hero drawn large in their gear, beside every slot (rings and amulet
  too) with its item; from the game menu or the Armour command.
- **Tilesets:** the map is drawn with **Lantern** by default: 32×32 original pixel art for Pixel
  Nethack (CC BY-SA 4.0), made entirely by the project's own scripts. It covers every NetHack
  tile, with three-quarter walls in every wall style, several subtle variants of each floor,
  corridor and wall picked per cell, soft shadows under walls, creatures and objects, a second
  frame for every hero and monster, and animated water, lava, fountains, altars and traps. Also
  **DawnLike HD** (the
  [DawnLike](https://opengameart.org/content/dawnlike-16x16-universal-rogue-like-tileset-v181)
  16×16 tileset by DawnBringer and DragonDePlatino, CC BY 4.0, upscaled to 48×48 with the
  Scale3x pixel-art scaler), DawnLike at its own size, **Dungeon Crawl** (32×32 dungeon tiles
  from [Dungeon Crawl Stone Soup](https://github.com/crawl/tiles), CC0, with an animated
  fountain, water, altar flames and vortices), **Crypt** (32×32, from Pixel_Poem's dungeon packs,
  with detailed skeleton and vampire animations, see [below](#the-crypt-tileset)), and NetHack's
  own tiles, plain or HD.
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

- **Web** (`…-web.zip`): see below.

### Play in the browser / upload to itch.io

`…-web.zip` is the game for a web page, with `index.html` at its root. It runs NetHack on its
own thread, so the page must be cross-origin isolated (SharedArrayBuffer). CI plays it in
desktop Chrome (Chromium) and Firefox, and by touch on an iPhone emulated in WebKit; no real mobile
browser has been tested yet. Saves, scores and
settings stay in the browser's storage (IndexedDB) for that site, with two limits:

- **A game in progress is lost if you close or reload the tab.** Save first: **Menu › Save and
  quit**, or `S`.
- **Bones are not kept.** The ghost levels a dead character leaves are dropped when the next
  game starts or the page reloads.

- **Locally:** unzip it and run `python3 tools/web/serve.py <folder>`, then open
  <http://127.0.0.1:8060/>. A plain file server will not do, because the page needs the
  `Cross-Origin-Opener-Policy` and `Cross-Origin-Embedder-Policy` headers that this script sends.
- **On itch.io:** create a project of kind **HTML**, upload the zip, and tick
  **This file will be played in the browser**. Under *Embed options*:
  - **SharedArrayBuffer support:** on. Without it the game stops at a cross-origin isolation
    error.
  - **Viewport dimensions:** 1280 × 720. The game fills whatever size it gets, so any
    landscape size works.
  - **Fullscreen button:** on.
  - **Mobile friendly:** on, orientation *Landscape*. Phones then open it full screen.
- **Automatic upload:** the Release workflow pushes each release's web zip to itch.io
  (`ambrosetse/pixel-nethack`, channel `web`, the tag as its version) with butler, once every
  build and browser test has passed. One-time setup:
  1. In the GitHub repository, create the environment `ITCHIO` and give it the secret `API_KEY`
     (an itch.io API key, from *Settings › API keys* on itch.io).
  2. On the itch.io project page, set the kind to **HTML** and turn on
     **SharedArrayBuffer support** under *Embed options*, with the other options above.
  3. After the first push, edit the project and tick **This file will be played in the
     browser** on the `web` upload. Later pushes keep it.

  Without the secret the job only checks the zip and prints the command it would run. Pull
  requests always do just that.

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
scons platform=web target=template_release                     # emsdk 4.0.20 active (source emsdk_env.sh)
```

Add `generate_bindings=yes` to the first build after switching between a 64-bit and a 32-bit
target (web is 32-bit) in the same checkout: godot-cpp does not regenerate its bindings for the
word size on its own, and an extension built with the other size's crashes.

The web build makes the extension and NetHack Emscripten side modules, threads on. Export it
with the `Web` preset (the `web_dlink_release.zip` template), then
`python3 tools/web/package.py export/web <version>` writes the itch.io zip. On a machine
with no native C compiler, the NetHack generators can be built with Emscripten too and run
under node: `HOST_CC=emcc HOST_LDFLAGS=-sNODERAWFS=1 HOST_RUN=node`.
`node tools/web/browser_test.mjs` plays an export in Chromium or Firefox (see its header).

Then export with a preset from `godot/export_presets.cfg`, for example
`godot --headless --path godot --export-release "Linux" ../export/linux/PixelNethack.x86_64`.
`tools/godot_templates.py` installs just the export templates you need.
The Android export needs a keystore in the `GODOT_ANDROID_KEYSTORE_*` environment variables, and the
iOS export a team id; never commit either.

## The Lantern tileset

Lantern is made entirely by `tools/tilesets/lantern/` (pure Python, no image library): 32 px
pixel art in one 132-colour palette of hue-shifted ramps, lit from the top left as rounded
solids (a highlight, a core shadow, reflected light and a rim), with selective outlines, and each
surface drawn as its material: worn, cracked and mossy flagstones, masonry with mortar and chisel
marks, rippling water and lava, polished metal with a glint and a sheen, cut gems, glass that
bends the light, cloth in creases, hair in strands, grained wood and leather. Room floors, corridors and walls have variants (5, 3 and 3 pictures) the map picks
per cell from a stable hash, so a cell always shows the same one, and the map draws soft
shadows under walls, creatures and objects. After changing a script there, redraw the sheets
and `map.json` and commit them:

```sh
python3 tools/tilesets/lantern/lantern.py build      # redraw the sheets and map.json
python3 tools/tilesets/lantern/lantern.py check      # what CI runs
python3 tools/tilesets/lantern/lantern.py preview    # redraw the docs/images/lantern_*.png previews
python3 tools/tilesets/lantern/lantern.py coverage   # what is drawn, per kind
```

Its art is original: every picture is made by committed, deterministic code, from pixel grids
written in the source and shapes the scripts draw. Nothing is fetched, traced or copied from
another game or asset pack; other games are a reference for the genre's standard only. The heroes
and the monsters met first and in the Mines are drawn one by one; every other monster comes from
its class's body plan, in NetHack's own colour and size from `monsters.h`. Objects are drawn from
their unidentified appearance only. More in [docs/GAME_UI.md](docs/GAME_UI.md#tilesets).

![Lantern terrain](docs/images/lantern_terrain.png)

![Lantern heroes](docs/images/lantern_heroes_anim.png)

![Lantern monsters](docs/images/lantern_monsters_anim.png)

![Lantern monsters and their variants](docs/images/lantern_monsters.png)

![Lantern objects](docs/images/lantern_objects.png)

## The Crypt tileset

Crypt draws the map from two asset packs: 2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence. Their PNGs are vendored unmodified in
`tools/tilesets/crypt/source/` (SHA-256 sums in `SOURCE.txt` there), and
`tools/tilesets/crypt/crypt_tiles.py` builds `godot/tilesets/crypt/` from them:

```sh
python3 tools/tilesets/crypt/crypt_tiles.py build      # rebuild the sheets and map.json
python3 tools/tilesets/crypt/crypt_tiles.py check      # what CI runs
python3 tools/tilesets/crypt/crypt_tiles.py preview    # redraw the docs/images/crypt_*.png previews
python3 tools/tilesets/crypt/crypt_tiles.py coverage   # per kind: pack, pack style, Lantern
```

Each pack pixel is drawn 2×2, so the 16 px art fills a 32 px tile. Skeletons (with a sword, or a
scythe on some cells) and the vampires idle, walk, attack, flinch and die through the Enemy
Animations Set's frames, drawn 64 px and centred on their square; ghosts, priests, the Priest and
archeologist heroes and a shopkeeper idle. Walls, floors, doors, stairs, traps (arrow, spikes,
flamethrower), coins, chests, boxes, keys, candlesticks and four potions come from the packs, a
chest opens when you loot it, and lit rooms get the pack's torches and banners. The rest of the
map (other walls, features, every trap and effect) and every other object (weapons, armour,
food, tools, potions, scrolls, spellbooks, rings, amulets, wands, gems) are drawn new in the packs'
style by `tools/tilesets/crypt/drawn_*.py`. Every other monster and hero, each role in both genders,
and the paperdoll's bodies and gear layers are drawn new in the packs' style by
`tools/tilesets/crypt/crypt_creatures/`, with an idle loop and walk, attack, hurt and death frames.
No picture is Lantern's; the paperdoll's layer order and families are read from Lantern's map.json,
so rebuild Crypt after Lantern changes (`check` fails until then). More in
[docs/GAME_UI.md](docs/GAME_UI.md#tilesets).

![A Crypt room](docs/images/crypt_room_anim.png)

![Crypt creatures: idle, walk, attack, hurt and death](docs/images/crypt_creatures.png)

![Crypt tiles drawn in the packs' style](docs/images/crypt_drawn.png)

![Crypt monsters drawn in the packs' style, every frame](docs/images/crypt_bestiary.png)

![Crypt heroes, every role and gender](docs/images/crypt_heroes.png)

![Crypt heroes dressed by the paperdoll](docs/images/crypt_paperdoll.png)

## Releasing

Push a tag `vX.Y.Z` on `main`: the Release workflow builds every platform and publishes a
GitHub Release with one package per platform and the source archive, and pushes the web
build to itch.io (see above). Running the workflow by hand makes the same files as an artifact
instead of a GitHub Release; it pushes to itch.io only when you give it a ref to build.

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
in each release archive's `THIRD-PARTY-NOTICES.txt`. The Lantern tileset's sheets are under
CC BY-SA 4.0 (`godot/tilesets/lantern/LICENSE.txt`). The Crypt tileset's own sheets are made from
the 2D Pixel Dungeon Asset Pack v2.0 and Enemy Animations Set by Pixel_Poem (pixel-poem.itch.io), used under the asset licence; they are not under the project's licence (`godot/tilesets/crypt/LICENSE.txt`). The Painted UI style's pictures are original
art drawn for this project by `tools/ui/painted_art.py`, under CC BY-SA 4.0
(`godot/assets/ui/painted/LICENSE.txt`).
