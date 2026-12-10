#pragma once

#include <cstddef>
#include <string>

#include "nh_bridge.h"

namespace pixelnethack {

// The NetHack core library (NetHack + the window port), loaded fresh for each
// game and unloaded after it: NetHack keeps game state in static variables
// that nothing resets, so a second game in the same process needs a new copy
// of the library's data. If the platform does not really unload a closed
// library, the next load uses a copy in a new private temporary directory.
class CoreLibrary {
public:
    ~CoreLibrary() { unload(); }

    // Called once while the extension is initialized, with the core's file.
    // On the web it loads the core for good (see nh_corelib.cpp); elsewhere
    // it does nothing.
    static bool preload(const unsigned char *image, size_t size);

    bool load(std::string &error);
    void unload();
    pnh_run_fn run() const { return run_; }

    // The core sits next to this extension's own library.
    static std::string default_path();

private:
    void *handle_ = nullptr;
    pnh_run_fn run_ = nullptr;
    std::string temp_copy_;
    std::string temp_dir_;
};

} // namespace pixelnethack
