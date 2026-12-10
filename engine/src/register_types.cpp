#include <gdextension_interface.h>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/godot.hpp>

#ifdef __EMSCRIPTEN__
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#endif

#include "nethack_session.h"
#include "nh_corelib.h"

using namespace godot;

#ifdef __EMSCRIPTEN__
// The web export carries the NetHack core in the .pck. It is loaded at the
// core initialization level, before Godot starts its audio (nh_corelib.cpp).
static void preload_core() {
    String path = String("res://bin/") + PN_CORE_LIB_NAME;
    PackedByteArray image = FileAccess::get_file_as_bytes(path);
    if (!pixelnethack::CoreLibrary::preload(image.ptr(), static_cast<size_t>(image.size()))) {
        UtilityFunctions::push_error("NetHackSession: cannot load the NetHack core from ", path);
    }
}
#endif

static void initialize_pixelnethack(ModuleInitializationLevel level) {
#ifdef __EMSCRIPTEN__
    if (level == MODULE_INITIALIZATION_LEVEL_CORE) {
        preload_core();
    }
#endif
    if (level != MODULE_INITIALIZATION_LEVEL_SCENE) {
        return;
    }
    GDREGISTER_CLASS(pixelnethack::NetHackSession);
}

static void uninitialize_pixelnethack(ModuleInitializationLevel level) {
    (void) level;
}

extern "C" {

GDExtensionBool GDE_EXPORT pixelnethack_library_init(GDExtensionInterfaceGetProcAddress get_proc_address,
                                                     GDExtensionClassLibraryPtr library,
                                                     GDExtensionInitialization *initialization) {
    GDExtensionBinding::InitObject init_obj(get_proc_address, library, initialization);
    init_obj.register_initializer(initialize_pixelnethack);
    init_obj.register_terminator(uninitialize_pixelnethack);
#ifdef __EMSCRIPTEN__
    init_obj.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_CORE);
#else
    init_obj.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
#endif
    return init_obj.init();
}

} // extern "C"
