#pragma once

#include <functional>

#ifndef _WIN32
#include <pthread.h>
#endif

namespace pixelnethack {

// A thread with an explicit stack size. NetHack (level generation, Lua) needs
// more stack than some platforms give secondary threads by default (512 KiB
// on macOS and iOS), and std::thread cannot set it.
class GameThread {
public:
    static constexpr unsigned long STACK_SIZE = 16ul * 1024 * 1024;

    bool start(std::function<void()> fn);
    void join();
    bool joinable() const { return started_; }

private:
    static void *trampoline(void *self);

    std::function<void()> fn_;
    bool started_ = false;
#ifdef _WIN32
    void *handle_ = nullptr;
#else
    pthread_t handle_{};
#endif
};

} // namespace pixelnethack
