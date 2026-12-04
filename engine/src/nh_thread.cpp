#include "nh_thread.h"

#ifdef _WIN32
#include <windows.h>
#endif

namespace pixelnethack {

void *GameThread::trampoline(void *self) {
    static_cast<GameThread *>(self)->fn_();
    return nullptr;
}

bool GameThread::start(std::function<void()> fn) {
    if (started_) {
        return false;
    }
    fn_ = std::move(fn);
#ifdef _WIN32
    handle_ = CreateThread(nullptr, STACK_SIZE,
                           [](LPVOID self) -> DWORD {
                               GameThread::trampoline(self);
                               return 0;
                           },
                           this, STACK_SIZE_PARAM_IS_A_RESERVATION, nullptr);
    started_ = handle_ != nullptr;
#else
    pthread_attr_t attr;
    pthread_attr_init(&attr);
    pthread_attr_setstacksize(&attr, STACK_SIZE);
    started_ = pthread_create(&handle_, &attr, &GameThread::trampoline, this) == 0;
    pthread_attr_destroy(&attr);
#endif
    return started_;
}

void GameThread::join() {
    if (!started_) {
        return;
    }
#ifdef _WIN32
    WaitForSingleObject(static_cast<HANDLE>(handle_), INFINITE);
    CloseHandle(static_cast<HANDLE>(handle_));
    handle_ = nullptr;
#else
    pthread_join(handle_, nullptr);
#endif
    started_ = false;
}

} // namespace pixelnethack
