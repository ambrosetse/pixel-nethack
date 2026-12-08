#!/usr/bin/env python
# Builds Pixel Nethack's native side into godot/bin/:
#   libpixelnethack.<platform>.<target>.<arch>   the GDExtension (NetHackSession)
#   libnethackcore.<platform>.<target>.<arch>    NetHack (unmodified, from
#                                                thirdparty/NetHack) + our window
#                                                port, loaded fresh for each game
# and stages NetHack's runtime data under godot/nethack/.
#
#   scons                       # Linux x86_64, template_debug
#   scons target=template_release
#   scons platform=windows use_mingw=yes            # cross-compile with MinGW-w64
#   scons platform=macos arch=universal             # on macOS
#   scons platform=ios arch=arm64                   # on macOS, with Xcode
#   scons platform=android arch=arm64               # ANDROID_HOME with the NDK
#
# Set SCONS_CACHE to a directory to cache objects between builds.
#
# The compiler comes from godot-cpp's platform tools; set CC / CXX / AR /
# RANLIB in the environment to override it, and HOST_CC for the build-time
# NetHack generators (makedefs, tilemap) when cross-compiling.

import json
import os
import sys

base = Environment(tools=["default"], PLATFORM="")
for var in ("CC", "CXX", "AR", "RANLIB"):
    if os.environ.get(var):
        base[var] = os.environ[var]

env = SConscript("thirdparty/godot-cpp/SConstruct", {"env": base, "api_version": "4.7"})
# Name shared objects like godot-cpp names its own (".linux.template_debug.
# x86_64.o"): per-build, and with an extension every linker recognizes.
env["SHOBJSUFFIX"] = env["suffix"] + ".o"

nethack = SConscript("engine/nethack.SConscript", exports={"env": env})

core_name = "libnethackcore{}{}".format(env["suffix"], env["SHLIBSUFFIX"])
platform = env["platform"]
core_env = env.Clone()
if platform in ("linux", "android"):
    core_env.Append(LIBS=["m"])
if platform == "android":
    # The extension finds the core by this name in the app's library path.
    core_env.Append(LINKFLAGS=["-Wl,-soname," + core_name])
if platform == "windows":
    # What NetHack's Windows system layer (sys/windows/windsys.c) calls.
    core_env.Append(LIBS=["user32", "gdi32", "advapi32", "shell32", "ole32", "userenv",
                          "winmm", "bcrypt", "rpcrt4", "uuid"])
core = core_env.SharedLibrary("godot/bin/" + core_name, nethack["objects"])

ext = env.Clone()
ext.Append(CPPPATH=["engine/src"], CPPDEFINES=[("PN_CORE_LIB_NAME", '\\"{}\\"'.format(core_name))])
if platform in ("linux", "android"):
    ext.Append(LIBS=["dl"])
lib_name = "godot/bin/libpixelnethack{}{}".format(ext["suffix"], ext["SHLIBSUFFIX"])
library = ext.SharedLibrary(lib_name, source=Glob("engine/src/*.cpp"))

# The licences shown in the app's About view: NetHack's, the MIT notices of
# the code built into the extension (godot-cpp) and the core (Lua), the CJK
# font's, and where the translations come from.
def lua_notice(target, source, env):
    text = source[0].get_text_contents()
    start = text.rindex("/****")
    block = text[start:text.index("****/", start)]
    lines = [line.lstrip("*").strip() for line in block.splitlines()[1:]]
    with open(str(target[0]), "w") as out:
        out.write("\n".join(lines).strip() + "\n")


licences = [
    env.Command("godot/nethack/LICENSE", "LICENSE", Copy("$TARGET", "$SOURCE")),
    env.Command("godot/nethack/licenses/godot-cpp.txt", "thirdparty/godot-cpp/LICENSE.md",
                Copy("$TARGET", "$SOURCE")),
    env.Command("godot/nethack/licenses/lua.txt", "thirdparty/NetHack/submodules/lua/lua.h",
                lua_notice),
    env.Command("godot/nethack/licenses/cinzel.txt", "godot/assets/fonts/cinzel/OFL.txt",
                Copy("$TARGET", "$SOURCE")),
    env.Command("godot/nethack/licenses/noto-sans-cjk.txt", "godot/assets/fonts/OFL.txt",
                Copy("$TARGET", "$SOURCE")),
    env.Command("godot/nethack/licenses/translations.txt", "i18n/NOTICE.txt",
                Copy("$TARGET", "$SOURCE")),
]


# DawnLike HD: every sheet its map.json names, Scale3x copies of the committed
# DawnLike sheets (tools/tilesets/pixelscale.py), next to that map.json.
sys.path.insert(0, os.path.abspath("tools/tilesets"))
import dawnlike  # noqa: E402
import pixelscale  # noqa: E402


def scale_sheet(target, source, env):
    pixelscale.scale_png(source[0].abspath, target[0].abspath, dawnlike.HD_FACTOR, dawnlike.TILE)
    with open(target[1].abspath, "w") as f:
        f.write('[remap]\n\nimporter="keep"\n')


with open("godot/tilesets/dawnlike_hd/map.json") as f:
    hd_sheets = json.load(f)["sheets"]
tilesets_hd = [env.Command(["godot/tilesets/dawnlike_hd/" + s, "godot/tilesets/dawnlike_hd/%s.import" % s],
                           ["godot/tilesets/dawnlike/" + s, "tools/tilesets/pixelscale.py"], scale_sheet)
               for s in hd_sheets]

Default(library, core, nethack["data"], licences, tilesets_hd)
