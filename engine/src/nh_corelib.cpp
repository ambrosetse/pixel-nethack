#include "nh_corelib.h"

#include <atomic>
#include <cstdio>
#include <fstream>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#include <fcntl.h>
#include <unistd.h>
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

} // namespace pixelnethack
