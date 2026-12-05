# Pixel Nethack

A touch-first Godot 4 client for [NetHack](https://github.com/NetHack/NetHack) 5.0.0, for
Windows, Linux, macOS, Android and iOS. NetHack's own engine runs unmodified underneath, through
a GDExtension window port.

## Download

Builds for every platform are on the [Releases page](../../releases/latest).

## Building (Linux x86_64)

Needs Python 3, [SCons](https://scons.org) 4.x, GCC or Clang, and
[Godot 4.7.2](https://godotengine.org/download).

```sh
git submodule update --init --recursive
scons            # add target=template_release for a release build
```

This builds the extension and NetHack into `godot/bin/` and NetHack's data
into `godot/nethack/`. Set `CC`/`CXX` to choose the compiler.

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

How the bridge works, and its API: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Licence

NetHack is distributed under the NetHack General Public License; see `LICENSE`.
