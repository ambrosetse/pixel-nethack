#include "nh_corelib.h"

#include <atomic>
#include <cstdio>
#include <fstream>

#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#include <unistd.h>
#endif

#ifndef PN_CORE_LIB_NAME
#error "PN_CORE_LIB_NAME must name the core library file (set by SConstruct)"
#endif

namespace pixelnethack {

namespace {

std::atomic<int> g_copy_counter{0};

void anchor() {}

bool copy_file(const std::string &from, const std::string &to) {
    std::ifstream in(from, std::ios::binary);
    std::ofstream out(to, std::ios::binary | std::ios::trunc);
    if (!in || !out) {
        return false;
    }
    out << in.rdbuf();
    return static_cast<bool>(out);
}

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
std::string temp_dir() {
    char buf[MAX_PATH];
    DWORD n = GetTempPathA(MAX_PATH, buf);
    return std::string(buf, n);
}
int process_id() { return static_cast<int>(GetCurrentProcessId()); }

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
std::string temp_dir() {
    const char *t = getenv("TMPDIR");
    return std::string(t && *t ? t : "/tmp") + "/";
}
int process_id() { return static_cast<int>(getpid()); }

#endif

} // namespace

std::string CoreLibrary::default_path() {
    return module_dir() + PN_CORE_LIB_NAME;
}

bool CoreLibrary::load(std::string &error) {
    unload();
    std::string path = default_path();
    if (is_resident(path)) {
        // The last game's copy is still mapped (its data not reset): load a
        // distinct file so this game gets fresh statics.
        temp_copy_ = temp_dir() + "pixelnethack-core-" + std::to_string(process_id()) + "-" +
                std::to_string(g_copy_counter++) + "-" + PN_CORE_LIB_NAME;
        if (!copy_file(path, temp_copy_)) {
            error = "cannot copy " + path + " to " + temp_copy_;
            temp_copy_.clear();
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
}

} // namespace pixelnethack
