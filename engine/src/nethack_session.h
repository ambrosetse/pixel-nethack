#pragma once

#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_string_array.hpp>

#include <atomic>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <string>
#include <vector>

#include "nh_bridge.h"
#include "nh_corelib.h"
#include "nh_thread.h"

namespace pixelnethack {

// Plain-C++ copies of what the NetHack thread reports. Nothing here is a
// Godot type: the NetHack thread never touches the Godot API, so events are
// converted to Variants only when drain_events() runs on the main thread
// (every process frame).
struct MenuItem {
    std::string text;
    int glyph = -1, tile = -1, accelerator = 0, group_accelerator = 0;
    int attr = 0, color = 0;
    bool selectable = false, preselected = false;
};

struct InventoryItem {
    int letter = 0;
    std::string text;
    int glyph = -1, tile = -1, oclass = 0;
    long quantity = 0;
    bool worn = false;
};

enum class EventType {
    Message, MapGlyph, MapClear, MapFlush, Cursor, Player, Status, Conditions,
    StatusFlush, Inventory, Bell, InputRequest, PromptRequest,
    DirectionRequest, TextRequest, MenuRequest, TextWindowRequest, GameEnded,
};

struct Event {
    EventType type;
    int i[9] = {0, 0, 0, 0, 0, 0, 0, 0, 0};
    std::string s1, s2;
    std::vector<std::string> lines;
    std::vector<MenuItem> items;
    std::vector<InventoryItem> inventory;
};

enum class Pending { None, Input, Prompt, Text, Menu, TextWindow };

class NetHackSession : public godot::Node {
    GDCLASS(NetHackSession, godot::Node)

public:
    NetHackSession();
    ~NetHackSession() override;

    void _notification(int what);

    // Game lifecycle (main thread).
    bool start_game(const godot::Dictionary &options);
    void save_and_exit();
    bool is_running() const;

    // Input.
    void send_key(int key);
    void send_keys(const godot::String &keys);
    void send_extended_command(const godot::String &command);
    void send_click(int x, int y, int button);
    void answer_prompt(int key);
    void choose_direction(int dx, int dy, int dz);
    void submit_text(const godot::String &text);
    void cancel_text();
    void choose_menu_items(const godot::Array &indices, const godot::Array &counts);
    void cancel_menu();
    void dismiss_text_window();

    // Called from the NetHack thread through the C bridge.
    void push_event(Event &&ev);
    void inventory_begin();
    void inventory_add(InventoryItem &&item);
    void inventory_end();
    int wait_input(pnb_input *out);
    int wait_prompt(const char *query, const char *choices, int def, bool is_direction,
                    pnb_prompt_answer *out);
    int wait_text(int kind, const char *prompt, char *buf, int bufsz, int *cancelled);
    int wait_menu(int window, int how, const char *prompt, const pnb_menu_item *items,
                  int count, int *chosen, long *counts, int *nchosen);
    int wait_text_window(int window, const char *const *lines, int count);

    static NetHackSession *active();

protected:
    static void _bind_methods();

private:
    struct Answer {
        bool ready = false;
        bool cancelled = false;
        pnb_prompt_answer prompt{};
        std::string text;
        std::vector<int> chosen;
        std::vector<long> counts;
    };

    void drain_events();
    bool prepare_playground(const godot::Dictionary &options, std::string &playground_out);
    void game_thread_main();
    void emit_event(const Event &ev);
    void stop_thread();
    // Caller holds mutex_. Opens a request and waits until it is answered,
    // a queued key may answer it (when keys_answer is true), or hangup.
    bool wait_answer(std::unique_lock<std::mutex> &lock, Pending kind, Event &&request,
                     bool keys_answer);

    mutable std::mutex mutex_;
    std::condition_variable cv_;
    std::deque<Event> events_;
    std::deque<pnb_input> keys_;
    std::deque<std::string> ext_commands_;
    Pending pending_ = Pending::None;
    Answer answer_;
    bool hangup_ = false;
    std::atomic<bool> running_{false};

    GameThread thread_;
    CoreLibrary core_;
    std::string playground_;
    std::vector<std::string> argv_storage_;
    std::vector<InventoryItem> inventory_staging_;  // NetHack thread only
};

} // namespace pixelnethack
