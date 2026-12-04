#!/usr/bin/env python
# Builds Pixel Nethack's native side into godot/bin/:
#   libpixelnethack.<platform>.<target>.<arch>   the GDExtension (NetHackSession)
#   libnethackcore.<platform>.<target>.<arch>    NetHack 5.0.0 (unmodified, from
#                                                thirdparty/NetHack) + our window
#                                                port, loaded fresh for each game
# and stages NetHack's runtime data under godot/nethack/.
#
#   scons                       # Linux x86_64, template_debug
#   scons target=template_release
#
# The compiler comes from godot-cpp's platform tools; set CC / CXX / AR /
# RANLIB in the environment to override it, and HOST_CC for the build-time
# NetHack generators (makedefs, tilemap) when cross-compiling.

import os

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
core_env = env.Clone()
if env["platform"] == "linux":
    core_env.Append(LIBS=["m"])
core = core_env.SharedLibrary("godot/bin/" + core_name, nethack["objects"])

ext = env.Clone()
ext.Append(CPPPATH=["engine/src"], CPPDEFINES=[("PN_CORE_LIB_NAME", '\\"{}\\"'.format(core_name))])
if env["platform"] == "linux":
    ext.Append(LIBS=["dl"])
lib_name = "godot/bin/libpixelnethack{}{}".format(ext["suffix"], ext["SHLIBSUFFIX"])
library = ext.SharedLibrary(lib_name, source=Glob("engine/src/*.cpp"))

Default(library, core, nethack["data"])
