#include "nh_corelib.h"

#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
#endif
#ifdef __APPLE__
#include <TargetConditionals.h>
#endif

// Where a closed library may still be mapped, the next game loads a copy of
// the core from a temporary directory. Android and iOS only run code from
// the app's own package, so a copy cannot be loaded there.
#if defined(__ANDROID__) || (defined(__APPLE__) && TARGET_OS_IPHONE)
#define PN_CORE_COPY_FALLBACK 0
#else
#define PN_CORE_COPY_FALLBACK 1
#endif

#ifndef PN_CORE_LIB_NAME
#error "PN_CORE_LIB_NAME must name the core library file (set by SConstruct)"
#endif

namespace pixelnethack {

namespace {

void anchor() {}

#ifdef _WIN32

std::string module_dir() {
    HMODULE self = nullptr;
    GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                       reinterpret_cast<LPCSTR>(&anchor), &self);
    char buf[MAX_PATH];
    DWORD n = GetModuleFileNameA(self, buf, MAX_PATH);
    std::string path(buf, n);
    return path.substr(0, path.find_last_of("\\/") + 1);
}

void *open_lib(const std::string &path) { return LoadLibraryA(path.c_str()); }
bool is_resident(const std::string &path) { return GetModuleHandleA(path.c_str()) != nullptr; }
void close_lib(void *h) { FreeLibrary(static_cast<HMODULE>(h)); }
void *find_symbol(void *h, const char *name) {
    return reinterpret_cast<void *>(GetProcAddress(static_cast<HMODULE>(h), name));
}
std::string last_error() { return "error " + std::to_string(GetLastError()); }

// GetTempPath is already per user. The file is created exclusively.
std::string make_private_dir() {
    char buf[MAX_PATH];
    DWORD n = GetTempPathA(MAX_PATH, buf);
    return std::string(buf, n);
}
void remove_private_dir(const std::string &) {}
bool copy_exclusive(const std::string &from, const std::string &to) {
    std::ifstream in(from, std::ios::binary);
    if (!in) {
        return false;
    }
    HANDLE h = CreateFileA(to.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW,
                           FILE_ATTRIBUTE_NORMAL, nullptr);
    if (h == INVALID_HANDLE_VALUE) {
        return false;
    }
    std::vector<char> buf(1 << 16);
    bool ok = true;
    while (ok && in) {
        in.read(buf.data(), static_cast<std::streamsize>(buf.size()));
        DWORD written = 0;
        DWORD want = static_cast<DWORD>(in.gcount());
        ok = want == 0 || (WriteFile(h, buf.data(), want, &written, nullptr) && written == want);
    }
    CloseHandle(h);
    return ok;
}
std::atomic<int> g_copy_counter{0};
std::string unique_name() {
    return std::to_string(GetCurrentProcessId()) + "-" + std::to_string(g_copy_counter++) + "-";
}

#else

std::string module_dir() {
    Dl_info info{};
    if (!dladdr(reinterpret_cast<void *>(&anchor), &info) || !info.dli_fname) {
        return std::string();
    }
    std::string path(info.dli_fname);
    size_t slash = path.find_last_of('/');
    return slash == std::string::npos ? std::string() : path.substr(0, slash + 1);
}

void *open_lib(const std::string &path) { return dlopen(path.c_str(), RTLD_NOW | RTLD_LOCAL); }
bool is_resident(const std::string &path) {
    void *h = dlopen(path.c_str(), RTLD_NOW | RTLD_NOLOAD);
    if (h) {
        dlclose(h);
    }
    return h != nullptr;
}
void close_lib(void *h) { dlclose(h); }
void *find_symbol(void *h, const char *name) { return dlsym(h, name); }
std::string last_error() {
    const char *e = dlerror();
    return e ? e : "unknown error";
}

// A fresh directory only this user can enter, with an unpredictable name,
// so nobody else can plant or swap the library before it is loaded.
std::string make_private_dir() {
    const char *t = getenv("TMPDIR");
    std::string tmpl = std::string(t && *t ? t : "/tmp") + "/pixelnethack-XXXXXX";
    std::vector<char> buf(tmpl.begin(), tmpl.end());
    buf.push_back('\0');
    if (!mkdtemp(buf.data())) {
        return std::string();
    }
    return std::string(buf.data()) + "/";
}
void remove_private_dir(const std::string &dir) {
    rmdir(dir.c_str());
}
bool copy_exclusive(const std::string &from, const std::string &to) {
    std::ifstream in(from, std::ios::binary);
    if (!in) {
        return false;
    }
    int fd = open(to.c_str(), O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC | O_NOFOLLOW, 0700);
    if (fd < 0) {
        return false;
    }
    std::vector<char> buf(1 << 16);
    bool ok = true;
    while (ok && in) {
        in.read(buf.data(), static_cast<std::streamsize>(buf.size()));
        const char *p = buf.data();
        std::streamsize left = in.gcount();
        while (ok && left > 0) {
            ssize_t n = write(fd, p, static_cast<size_t>(left));
            ok = n > 0;
            p += n;
            left -= n;
        }
    }
    return close(fd) == 0 && ok;
}
std::string unique_name() {
    return std::string();
}

#endif

#ifdef __APPLE__
bool file_exists(const std::string &path) {
    std::ifstream f(path, std::ios::binary);
    return static_cast<bool>(f);
}
#endif

} // namespace

std::string CoreLibrary::default_path() {
#if defined(__ANDROID__)
    // Android loads the app's libraries from its package, often straight out
    // of the APK; the bare name finds the core in the app's library path.
    return PN_CORE_LIB_NAME;
#else
    std::string beside = module_dir() + PN_CORE_LIB_NAME;
#ifdef __APPLE__
    // An iOS export wraps each library in its own framework,
    // Frameworks/<name>.framework/<name> with <name> the file name less
    // ".dylib", so the core's framework sits beside this extension's.
    if (!file_exists(beside)) {
        std::string stem(PN_CORE_LIB_NAME);
        stem = stem.substr(0, stem.rfind('.'));
        std::string framework = module_dir() + "../" + stem + ".framework/" + stem;
        if (file_exists(framework)) {
            return framework;
        }
    }
#endif
    return beside;
#endif
}

#ifdef __EMSCRIPTEN__

// On the web the core is loaded once, while the extension is initialized
// and before Godot starts its audio, and reset before each game by writing
// back its static data as it was then.
// A dlopen() on the browser's main thread waits until every other thread
// has loaded the module as well, and Godot's audio thread does not answer
// until the page has audio, so the page would hang on a later dlopen().
namespace {

// The first fields of Emscripten's struct dso, which dlopen() returns as the
// handle (system/lib/libc/musl/src/internal/dynlink.h in the emsdk pinned
// by CI): where the module's static data lives.
struct EmscriptenDsoHead {
    void *event;
    int flags;
    uint8_t mem_allocated;
    void *mem_addr;
    size_t mem_size;
};

void *g_resident = nullptr;
std::vector<unsigned char> g_pristine;
std::string g_preload_error = "the NetHack core is missing from res://bin/";

} // namespace

bool CoreLibrary::preload(const unsigned char *image, size_t size) {
    // The export ships the core in the .pck (res://bin/), not as an extension
    // dependency: those are loaded before the extension starts, by a path
    // that leaves dlopen() no record of where their static data is.
    std::string path = std::string("/tmp/") + PN_CORE_LIB_NAME;
    {
        std::ofstream out(path, std::ios::binary | std::ios::trunc);
        out.write(reinterpret_cast<const char *>(image), static_cast<std::streamsize>(size));
        if (!image || !size || !out) {
            g_preload_error = "cannot write the NetHack core to " + path;
            return false;
        }
    }
    void *h = dlopen(path.c_str(), RTLD_NOW | RTLD_LOCAL);
    if (!h) {
        g_preload_error = "cannot load " + path + ": " + last_error();
        return false;
    }
    const EmscriptenDsoHead *dso = static_cast<const EmscriptenDsoHead *>(h);
    auto probe = reinterpret_cast<pnh_data_probe_fn>(dlsym(h, PNH_DATA_PROBE_SYMBOL));
    const unsigned char *begin = static_cast<const unsigned char *>(dso->mem_addr);
    const unsigned char *data = probe ? static_cast<const unsigned char *>(probe()) : nullptr;
    if (!dso->mem_allocated || !begin || !data || data < begin || data >= begin + dso->mem_size) {
        g_preload_error = "cannot find the static data of " + path;
        return false;
    }
    g_pristine.assign(begin, begin + dso->mem_size);
    g_resident = h;
    return true;
}

bool CoreLibrary::load(std::string &error) {
    unload();
    if (!g_resident) {
        error = g_preload_error;
        return false;
    }
    const EmscriptenDsoHead *dso = static_cast<const EmscriptenDsoHead *>(g_resident);
    std::memcpy(dso->mem_addr, g_pristine.data(), g_pristine.size());
    handle_ = g_resident;
    run_ = reinterpret_cast<pnh_run_fn>(dlsym(handle_, PNH_RUN_SYMBOL));
    if (!run_) {
        error = std::string(PNH_RUN_SYMBOL) + " not found in the NetHack core";
        handle_ = nullptr;
        return false;
    }
    return true;
}

void CoreLibrary::unload() {
    handle_ = nullptr;
    run_ = nullptr;
}

#else

bool CoreLibrary::preload(const unsigned char *, size_t) {
    return true;
}

bool CoreLibrary::load(std::string &error) {
    unload();
    std::string path = default_path();
    if (is_resident(path)) {
#if !PN_CORE_COPY_FALLBACK
        error = "NetHack from the last game is still loaded; close and reopen the app to play again";
        return false;
#endif
        // The last game's copy is still mapped (its data not reset): load a
        // distinct file so this game gets fresh statics.
        temp_dir_ = make_private_dir();
        if (temp_dir_.empty()) {
            error = "cannot create a private directory for a copy of " + path;
            return false;
        }
        temp_copy_ = temp_dir_ + "pixelnethack-core-" + unique_name() + PN_CORE_LIB_NAME;
        if (!copy_exclusive(path, temp_copy_)) {
            error = "cannot copy " + path + " to " + temp_copy_;
            std::remove(temp_copy_.c_str());
            temp_copy_.clear();
            unload();
            return false;
        }
        path = temp_copy_;
    }
    handle_ = open_lib(path);
    if (!handle_) {
        error = "cannot load " + path + ": " + last_error();
        unload();
        return false;
    }
    run_ = reinterpret_cast<pnh_run_fn>(find_symbol(handle_, PNH_RUN_SYMBOL));
    if (!run_) {
        error = std::string(PNH_RUN_SYMBOL) + " not found in " + path;
        unload();
        return false;
    }
    return true;
}

void CoreLibrary::unload() {
    if (handle_) {
        close_lib(handle_);
        handle_ = nullptr;
    }
    run_ = nullptr;
    if (!temp_copy_.empty()) {
        std::remove(temp_copy_.c_str());
        temp_copy_.clear();
    }
    if (!temp_dir_.empty()) {
        remove_private_dir(temp_dir_);
        temp_dir_.clear();
    }
}

#endif

} // namespace pixelnethack
