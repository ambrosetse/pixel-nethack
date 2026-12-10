#include <gdextension_interface.h>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/godot.hpp>

#include "nethack_session.h"
#include "nh_corelib.h"

using namespace godot;

static void initialize_pixelnethack(ModuleInitializationLevel level) {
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
    // Before anything else starts threads that a dlopen() must wait for.
    pixelnethack::CoreLibrary::preload();
    GDExtensionBinding::InitObject init_obj(get_proc_address, library, initialization);
    init_obj.register_initializer(initialize_pixelnethack);
    init_obj.register_terminator(uninitialize_pixelnethack);
    init_obj.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
    return init_obj.init();
}

} // extern "C"
