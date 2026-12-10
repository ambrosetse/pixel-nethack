#include "nethack_session.h"

#include <godot_cpp/classes/dir_access.hpp>
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/project_settings.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <cstdlib>
#include <cstring>
#include <fstream>

#ifdef _WIN32
#include <direct.h>
#define pn_chdir _chdir
#else
#include <unistd.h>
#define pn_chdir chdir
#endif
#ifdef __EMSCRIPTEN__
#include <dirent.h>
#include <sys/stat.h>
#endif

using namespace godot;

namespace pixelnethack {

namespace {

// NetHack's globals are process-wide, so only one session can run at a time.
std::atomic<NetHackSession *> g_active{nullptr};

// NetHack's PL_NSIZ (include/global.h), less the terminating NUL.
constexpr int kNameBytes = 31;

std::string utf8(const String &s) {
    CharString cs = s.utf8();
    return std::string(cs.get_data(), cs.length());
}

// NetHack counts bytes, not characters: a name cut to fit its buffer, or an
// engraving rubbed out one byte at a time (' ' or '?' in place of a byte),
// leaves pieces of a multibyte character. Those pieces are dropped, so the
// character is cut or rubbed out whole instead of showing as U+FFFD.
std::string valid_utf8(const std::string &s) {
    std::string out;
    out.reserve(s.size());
    size_t i = 0;
    while (i < s.size()) {
        unsigned char c = static_cast<unsigned char>(s[i]);
        size_t n = c < 0x80 ? 1 : (c >> 5) == 0x6 ? 2 : (c >> 4) == 0xE ? 3 : (c >> 3) == 0x1E ? 4 : 0;
        bool ok = n > 0 && i + n <= s.size();
        for (size_t k = 1; ok && k < n; k++)
            ok = (static_cast<unsigned char>(s[i + k]) & 0xC0) == 0x80;
        if (ok)
            out.append(s, i, n);
        i += ok ? n : 1;
    }
    return out;
}

String godot_str(const std::string &s) {
    std::string v = valid_utf8(s);
    return String::utf8(v.c_str(), static_cast<int>(v.size()));
}

std::string safe(const char *s) {
    return s ? std::string(s) : std::string();
}

#ifdef __EMSCRIPTEN__
// NetHack works in its playground as the current directory, and on the web
// that directory is the whole page's: Godot opens its own .pck by a path
// relative to it. So the game's directory there is an in-memory one holding
// links to every file of the playground, and to the files Godot keeps at
// the root. What NetHack adds at its top level (level files, new bones) is
// not kept; saves, scores and the data files are links into user://.
std::string web_game_dir(const std::string &playground) {
    const std::string dir = "/tmp/pixelnethack-game";
    mkdir(dir.c_str(), 0700);
    if (DIR *d = opendir(dir.c_str())) {
        while (dirent *e = readdir(d)) {
            std::string name = e->d_name;
            if (name != "." && name != "..") {
                unlink((dir + "/" + name).c_str());
            }
        }
        closedir(d);
    }
    for (const std::string &from : {playground, std::string("/")}) {
        DIR *d = opendir(from.c_str());
        if (!d) {
            continue;
        }
        while (dirent *e = readdir(d)) {
            std::string name = e->d_name;
            std::string target = (from == "/" ? "/" : from + "/") + name;
            struct stat st;
            if (name == "." || name == ".." || stat(target.c_str(), &st) != 0) {
                continue;
            }
            if (from == "/" && !S_ISREG(st.st_mode)) {
                continue;
            }
            symlink(target.c_str(), (dir + "/" + name).c_str());
        }
        closedir(d);
    }
    return dir;
}
#endif

} // namespace

const pnb_host *host_table();  // the C callbacks the core library calls

NetHackSession *NetHackSession::active() {
    return g_active.load();
}

NetHackSession::NetHackSession() {}

NetHackSession::~NetHackSession() {
    stop_thread();
}

void NetHackSession::_notification(int what) {
    if (what == NOTIFICATION_READY) {
        set_process(true);
    } else if (what == NOTIFICATION_PROCESS) {
        drain_events();
    } else if (what == NOTIFICATION_PREDELETE) {
        stop_thread();
    }
}

bool NetHackSession::is_running() const {
    return running_.load();
}

// --- lifecycle ---------------------------------------------------------------

bool NetHackSession::prepare_playground(const Dictionary &options, std::string &playground_out) {
    String data_dir = options.get("data_dir", "res://nethack/dat");
    String playground = options.get("playground", "user://nethack");

    String manifest_path = data_dir.path_join("manifest.txt");
    String manifest = FileAccess::get_file_as_string(manifest_path);
    if (manifest.is_empty()) {
        UtilityFunctions::push_error("NetHackSession: cannot read ", manifest_path);
        return false;
    }
    if (DirAccess::make_dir_recursive_absolute(playground.path_join("save")) != OK) {
        UtilityFunctions::push_error("NetHackSession: cannot create ", playground);
        return false;
    }
    // A language's translated data files (data_dir/i18n/<language>/, listed
    // in its own manifest) are copied in place of the English ones.
    String language = options.get("language", "");
    String overlay_dir = data_dir.path_join("i18n").path_join(language);
    String overlay;
    if (!language.is_empty() && language != "en" && !language.contains("/") && !language.contains("\\")) {
        overlay = FileAccess::get_file_as_string(overlay_dir.path_join("manifest.txt"));
    }
    String wanted = overlay.is_empty() ? manifest : manifest + "language " + language + "\n" + overlay;
    // Copy the data files when the playground's manifest differs: first run,
    // an app update that changed them, or another language. Save files and
    // scores stay.
    String installed = FileAccess::get_file_as_string(playground.path_join("manifest.txt"));
    if (installed != wanted) {
        PackedStringArray names = manifest.split("\n", false);
        PackedStringArray translated = overlay.split("\n", false);
        if (!translated.is_empty()) {
            translated.remove_at(0);
        }
        for (const String &name : translated) {
            if (!names.has(name)) {
                names.append(name);
            }
        }
        for (int i = 1; i < names.size(); i++) {
            String source = translated.has(names[i]) ? overlay_dir.path_join(names[i])
                                                     : data_dir.path_join(names[i]);
            PackedByteArray bytes = FileAccess::get_file_as_bytes(source);
            Ref<FileAccess> out = FileAccess::open(playground.path_join(names[i]), FileAccess::WRITE);
            if (out.is_null()) {
                UtilityFunctions::push_error("NetHackSession: cannot write ", names[i]);
                return false;
            }
            out->store_buffer(bytes);
        }
        Ref<FileAccess> out = FileAccess::open(playground.path_join("manifest.txt"), FileAccess::WRITE);
        if (out.is_valid()) {
            out->store_string(wanted);
        }
    }
    for (const char *name : {"record", "logfile", "xlogfile", "perm"}) {
        String path = playground.path_join(name);
        if (!FileAccess::file_exists(path)) {
            Ref<FileAccess> f = FileAccess::open(path, FileAccess::WRITE);
        }
    }

    // Options NetHack reads from its configuration file.
    String rc = "# written by NetHackSession.start_game\n";
    static const char *const keys[] = {"name", "role", "race", "gender", "alignment"};
    static const char *const opts[] = {"name", "role", "race", "gender", "align"};
    for (int i = 0; i < 5; i++) {
        if (options.has(keys[i])) {
            String value = options[keys[i]];
            // NetHack keeps the name in kNameBytes bytes, and cuts a longer one
            // inside a character, which also names the save file: cut it
            // here at a whole character instead.
            if (i == 0) {
                while (value.utf8().length() > kNameBytes) {
                    value = value.substr(0, value.length() - 1);
                }
            }
            rc += String("OPTIONS=") + opts[i] + ":" + value + "\n";
        }
    }
    Array extra = options.get("options", Array());
    for (int i = 0; i < extra.size(); i++) {
        rc += "OPTIONS=" + String(extra[i]) + "\n";
    }
    Ref<FileAccess> rcf = FileAccess::open(playground.path_join("pixelnethack.rc"), FileAccess::WRITE);
    if (rcf.is_null()) {
        UtilityFunctions::push_error("NetHackSession: cannot write pixelnethack.rc");
        return false;
    }
    rcf->store_string(rc);

    playground_out = utf8(ProjectSettings::get_singleton()->globalize_path(playground));
#ifdef __EMSCRIPTEN__
    playground_out = web_game_dir(playground_out);
#endif
    return true;
}

bool NetHackSession::start_game(const Dictionary &options) {
    if (running_.load() || thread_.joinable()) {
        UtilityFunctions::push_error("NetHackSession: a game is already running");
        return false;
    }
    NetHackSession *expected = nullptr;
    if (!g_active.compare_exchange_strong(expected, this)) {
        UtilityFunctions::push_error("NetHackSession: another session is running a game");
        return false;
    }
    if (!prepare_playground(options, playground_)) {
        g_active.store(nullptr);
        return false;
    }
    std::string error;
    if (!core_.load(error)) {
        g_active.store(nullptr);
        UtilityFunctions::push_error("NetHackSession: ", String::utf8(error.c_str()));
        return false;
    }
    {
        std::lock_guard<std::mutex> lock(mutex_);
        events_.clear();
        keys_.clear();
        ext_commands_.clear();
        pending_ = Pending::None;
        answer_ = Answer();
        hangup_ = false;
    }
    argv_storage_ = {"nethack", "--nethackrc=" + playground_ + "/pixelnethack.rc"};
    running_.store(true);
    if (!thread_.start([this]() { game_thread_main(); })) {
        running_.store(false);
        core_.unload();
        g_active.store(nullptr);
        UtilityFunctions::push_error("NetHackSession: cannot start the game thread");
        return false;
    }
    return true;
}

// Runs on the NetHack thread: no Godot API from here on.
void NetHackSession::game_thread_main() {
    int game_over = 0, saved = 0, status = 1;
    // NetHack opens its data, save and score files relative to the working
    // directory (the port is built without CHDIR), so the game thread moves
    // the process into the playground. Godot itself uses absolute paths.
    if (pn_chdir(playground_.c_str()) == 0) {
        std::vector<char *> argv;
        for (std::string &s : argv_storage_) {
            argv.push_back(&s[0]);
        }
        argv.push_back(nullptr);
        status = core_.run()(host_table(), static_cast<int>(argv.size()) - 1, argv.data(),
                             &game_over, &saved);
#ifdef __EMSCRIPTEN__
        // Back to where Godot's relative paths start (web_game_dir()).
        pn_chdir("/");
#endif
    } else {
        Event msg{EventType::Message};
        msg.s1 = "Cannot open the playground directory " + playground_;
        push_event(std::move(msg));
    }
    Event ev{EventType::GameEnded};
    ev.i[0] = status;
    ev.i[1] = game_over;
    ev.i[2] = saved;
    push_event(std::move(ev));
    running_.store(false);
}

void NetHackSession::save_and_exit() {
    std::lock_guard<std::mutex> lock(mutex_);
    hangup_ = true;
    cv_.notify_all();
}

void NetHackSession::stop_thread() {
    if (thread_.joinable()) {
        save_and_exit();
        thread_.join();
    }
    core_.unload();
    NetHackSession *self = this;
    g_active.compare_exchange_strong(self, nullptr);
}

// --- main thread: drain events into signals ----------------------------------

void NetHackSession::drain_events() {
    std::deque<Event> batch;
    {
        std::lock_guard<std::mutex> lock(mutex_);
        batch.swap(events_);
    }
    for (const Event &ev : batch) {
        emit_event(ev);
    }
}

void NetHackSession::emit_event(const Event &ev) {
    switch (ev.type) {
        case EventType::Message:
            emit_signal("message", godot_str(ev.s1), ev.i[0]);
            break;
        case EventType::MapGlyph:
            emit_signal("map_glyph", ev.i[0], ev.i[1], ev.i[2], ev.i[3], ev.i[4], ev.i[5], ev.i[6],
                        ev.i[7], ev.i[8]);
            break;
        case EventType::MapUnder:
            emit_signal("map_under", ev.i[0], ev.i[1], ev.i[2], ev.i[3]);
            break;
        case EventType::Hero:
            emit_signal("hero_changed", ev.i[0], ev.i[1], ev.i[2], ev.i[3]);
            break;
        case EventType::MapClear:
            emit_signal("map_cleared");
            break;
        case EventType::MapFlush:
            emit_signal("map_flushed");
            break;
        case EventType::Cursor:
            emit_signal("cursor_moved", ev.i[0], ev.i[1]);
            break;
        case EventType::Player:
            emit_signal("player_moved", ev.i[0], ev.i[1]);
            break;
        case EventType::Status:
            emit_signal("status_changed", godot_str(ev.s1), godot_str(ev.s2), ev.i[0], ev.i[1]);
            break;
        case EventType::Conditions: {
            PackedStringArray names;
            for (const std::string &s : ev.lines) {
                names.push_back(godot_str(s));
            }
            emit_signal("conditions_changed", names);
            break;
        }
        case EventType::StatusFlush:
            emit_signal("status_flushed");
            break;
        case EventType::Inventory: {
            Array items;
            for (const InventoryItem &it : ev.inventory) {
                Dictionary d;
                d["letter"] = String::chr(it.letter);
                d["text"] = godot_str(it.text);
                d["glyph"] = it.glyph;
                d["tile"] = it.tile;
                d["object_class"] = it.oclass;
                d["quantity"] = static_cast<int64_t>(it.quantity);
                d["worn"] = it.worn;
                Array slots;
                for (const std::string &slot : it.slots) {
                    slots.push_back(godot_str(slot));
                }
                d["slots"] = slots;
                items.push_back(d);
            }
            emit_signal("inventory_changed", items);
            break;
        }
        case EventType::Bell:
            emit_signal("bell");
            break;
        case EventType::InputRequest:
            if (ev.i[0]) {
                emit_signal("position_requested");
            }
            emit_signal("input_requested");
            break;
        case EventType::PromptRequest:
            emit_signal("prompt_requested", godot_str(ev.s1), godot_str(ev.s2), ev.i[0],
                        ev.request_id);
            break;
        case EventType::DirectionRequest:
            emit_signal("direction_requested", godot_str(ev.s1), ev.request_id);
            break;
        case EventType::TextRequest: {
            static const char *const kinds[] = {"getlin", "name", "extcmd"};
            emit_signal("text_requested", godot_str(ev.s1), String(kinds[ev.i[0]]), ev.request_id);
            break;
        }
        case EventType::MenuRequest: {
            Array items;
            for (size_t n = 0; n < ev.items.size(); n++) {
                const MenuItem &it = ev.items[n];
                Dictionary d;
                d["index"] = static_cast<int64_t>(n);
                d["text"] = godot_str(it.text);
                d["glyph"] = it.glyph;
                d["tile"] = it.tile;
                d["accelerator"] = it.accelerator ? String::chr(it.accelerator) : String();
                d["group_accelerator"] =
                        it.group_accelerator ? String::chr(it.group_accelerator) : String();
                d["attr"] = it.attr;
                d["color"] = it.color;
                d["selectable"] = it.selectable;
                d["preselected"] = it.preselected;
                items.push_back(d);
            }
            emit_signal("menu_requested", ev.i[0], godot_str(ev.s1), ev.i[1], items, ev.request_id);
            break;
        }
        case EventType::TextWindowRequest: {
            PackedStringArray lines;
            for (const std::string &s : ev.lines) {
                lines.push_back(godot_str(s));
            }
            emit_signal("text_window_requested", ev.i[0], lines, ev.request_id);
            break;
        }
        case EventType::RequestClosed:
            emit_signal("request_closed", ev.request_id);
            break;
        case EventType::GameEnded:
            thread_.join();
            core_.unload();
            {
                NetHackSession *self = this;
                g_active.compare_exchange_strong(self, nullptr);
            }
            emit_signal("game_ended", ev.i[0], ev.i[1] != 0, ev.i[2] != 0);
            break;
    }
}

// --- main thread: input and answers ------------------------------------------

void NetHackSession::send_key(int key) {
    std::lock_guard<std::mutex> lock(mutex_);
    keys_.push_back(pnb_input{key, 0, 0, 0});
    cv_.notify_all();
}

void NetHackSession::send_keys(const String &keys) {
    std::string s = utf8(keys);
    std::lock_guard<std::mutex> lock(mutex_);
    for (unsigned char c : s) {
        keys_.push_back(pnb_input{c, 0, 0, 0});
    }
    cv_.notify_all();
}

void NetHackSession::send_extended_command(const String &command) {
    std::lock_guard<std::mutex> lock(mutex_);
    ext_commands_.push_back(utf8(command));
    keys_.push_back(pnb_input{'#', 0, 0, 0});
    cv_.notify_all();
}

void NetHackSession::send_click(int x, int y, int button) {
    std::lock_guard<std::mutex> lock(mutex_);
    keys_.push_back(pnb_input{0, x, y, button == 2 ? 2 : 1});
    cv_.notify_all();
}

bool NetHackSession::accepts_answer(Pending kind, int request_id, const char *method) const {
    if (pending_ != kind || answer_.ready) {
        UtilityFunctions::push_warning("NetHackSession.", method, ": no such request is open");
        return false;
    }
    if (request_id >= 0 && request_id != pending_id_) {
        UtilityFunctions::push_warning("NetHackSession.", method, ": request ", request_id,
                                       " is closed");
        return false;
    }
    return true;
}

bool NetHackSession::answer_prompt(int key, int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Prompt, request_id, "answer_prompt")) {
        return false;
    }
    answer_.prompt = pnb_prompt_answer{key, 0, 0, 0, 0};
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::choose_direction(int dx, int dy, int dz, int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Prompt, request_id, "choose_direction")) {
        return false;
    }
    answer_.prompt = pnb_prompt_answer{0, 1, dx, dy, dz};
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::submit_text(const String &text, int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Text, request_id, "submit_text")) {
        return false;
    }
    answer_.text = utf8(text);
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::cancel_text(int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Text, request_id, "cancel_text")) {
        return false;
    }
    answer_.cancelled = true;
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::choose_menu_items(const Array &indices, const Array &counts, int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Menu, request_id, "choose_menu_items")) {
        return false;
    }
    answer_.chosen.clear();
    answer_.counts.clear();
    for (int i = 0; i < indices.size(); i++) {
        answer_.chosen.push_back(int(indices[i]));
        answer_.counts.push_back(i < counts.size() ? int64_t(counts[i]) : -1);
    }
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::cancel_menu(int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::Menu, request_id, "cancel_menu")) {
        return false;
    }
    answer_.cancelled = true;
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

bool NetHackSession::dismiss_text_window(int request_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!accepts_answer(Pending::TextWindow, request_id, "dismiss_text_window")) {
        return false;
    }
    answer_.ready = true;
    cv_.notify_all();
    return true;
}

// --- NetHack thread ------------------------------------------------------------

void NetHackSession::push_event(Event &&ev) {
    std::lock_guard<std::mutex> lock(mutex_);
    // Consecutive flushes carry no extra information.
    if (ev.type == EventType::MapFlush && !events_.empty() &&
            events_.back().type == EventType::MapFlush) {
        return;
    }
    events_.push_back(std::move(ev));
}

void NetHackSession::inventory_begin() {
    inventory_staging_.clear();
}

void NetHackSession::inventory_add(InventoryItem &&item) {
    inventory_staging_.push_back(std::move(item));
}

void NetHackSession::inventory_end() {
    Event ev{EventType::Inventory};
    ev.inventory.swap(inventory_staging_);
    push_event(std::move(ev));
}

bool NetHackSession::wait_answer(std::unique_lock<std::mutex> &lock, Pending kind, Event &&request,
                                 bool keys_answer) {
    pending_ = kind;
    pending_id_ = ++next_request_id_;
    answer_ = Answer();
    request.request_id = pending_id_;
    events_.push_back(std::move(request));
    cv_.wait(lock, [&] {
        if (hangup_ || answer_.ready) {
            return true;
        }
        if (!keys_answer) {
            return false;
        }
        return kind == Pending::Input ? !keys_.empty() : key_waiting();
    });
    if (kind != Pending::Input) {
        Event closed{EventType::RequestClosed};
        closed.request_id = pending_id_;
        events_.push_back(std::move(closed));
    }
    pending_ = Pending::None;
    return !hangup_;
}

bool NetHackSession::key_waiting() {
    while (!keys_.empty() && keys_.front().key == 0) {
        keys_.pop_front();
    }
    return !keys_.empty();
}

int NetHackSession::wait_input(pnb_input *out, bool picking) {
    std::unique_lock<std::mutex> lock(mutex_);
    if (hangup_) {
        return PNB_HANGUP;
    }
    Event ev{EventType::InputRequest};
    ev.i[0] = picking ? 1 : 0;
    if (keys_.empty() && !wait_answer(lock, Pending::Input, std::move(ev), true)) {
        return PNB_HANGUP;
    }
    *out = keys_.front();
    keys_.pop_front();
    return PNB_OK;
}

int NetHackSession::wait_prompt(const char *query, const char *choices, int def, bool is_direction,
                                pnb_prompt_answer *out) {
    std::unique_lock<std::mutex> lock(mutex_);
    if (hangup_) {
        return PNB_HANGUP;
    }
    if (!key_waiting()) {
        Event ev{is_direction ? EventType::DirectionRequest : EventType::PromptRequest};
        ev.s1 = safe(query);
        ev.s2 = safe(choices);
        ev.i[0] = def;
        if (!wait_answer(lock, Pending::Prompt, std::move(ev), true)) {
            return PNB_HANGUP;
        }
        if (answer_.ready) {
            *out = answer_.prompt;
            return PNB_OK;
        }
    }
    // A key typed ahead (or while the prompt was open) answers it.
    *out = pnb_prompt_answer{keys_.front().key, 0, 0, 0, 0};
    keys_.pop_front();
    return PNB_OK;
}

int NetHackSession::wait_text(int kind, const char *prompt, char *buf, int bufsz, int *cancelled) {
    std::unique_lock<std::mutex> lock(mutex_);
    if (hangup_) {
        return PNB_HANGUP;
    }
    std::string text;
    *cancelled = 0;
    if (kind == PNB_TEXT_EXTCMD && !ext_commands_.empty()) {
        text = ext_commands_.front();
        ext_commands_.pop_front();
    } else {
        Event ev{EventType::TextRequest};
        ev.s1 = safe(prompt);
        ev.i[0] = kind;
        if (!wait_answer(lock, Pending::Text, std::move(ev), false)) {
            return PNB_HANGUP;
        }
        *cancelled = answer_.cancelled ? 1 : 0;
        text = answer_.text;
    }
    size_t n = std::min(text.size(), static_cast<size_t>(bufsz - 1));
    std::memcpy(buf, text.data(), n);
    buf[n] = '\0';
    return PNB_OK;
}

int NetHackSession::wait_menu(int window, int how, const char *prompt, const pnb_menu_item *items,
                              int count, int *chosen, long *counts, int *nchosen) {
    std::unique_lock<std::mutex> lock(mutex_);
    if (hangup_) {
        return PNB_HANGUP;
    }
    Event ev{EventType::MenuRequest};
    ev.i[0] = window;
    ev.i[1] = how;
    ev.s1 = safe(prompt);
    for (int i = 0; i < count; i++) {
        MenuItem m;
        m.text = safe(items[i].text);
        m.glyph = items[i].glyph;
        m.tile = items[i].tile;
        m.accelerator = items[i].accelerator;
        m.group_accelerator = items[i].group_accelerator;
        m.attr = items[i].attr;
        m.color = items[i].color;
        m.selectable = items[i].selectable != 0;
        m.preselected = items[i].preselected != 0;
        ev.items.push_back(std::move(m));
    }
    if (!wait_answer(lock, Pending::Menu, std::move(ev), false)) {
        return PNB_HANGUP;
    }
    if (answer_.cancelled) {
        *nchosen = -1;
        return PNB_OK;
    }
    int n = 0;
    for (size_t i = 0; i < answer_.chosen.size() && n < count; i++) {
        int idx = answer_.chosen[i];
        if (idx >= 0 && idx < count && items[idx].selectable) {
            chosen[n] = idx;
            counts[n] = answer_.counts[i];
            n++;
        }
    }
    *nchosen = n;
    return PNB_OK;
}

int NetHackSession::wait_text_window(int window, const char *const *lines, int count) {
    std::unique_lock<std::mutex> lock(mutex_);
    if (hangup_) {
        return PNB_HANGUP;
    }
    if (key_waiting()) {
        keys_.pop_front();  // a typed-ahead key dismisses it, as on a terminal
        return PNB_OK;
    }
    Event ev{EventType::TextWindowRequest};
    ev.i[0] = window;
    for (int i = 0; i < count; i++) {
        ev.lines.push_back(safe(lines[i]));
    }
    if (!wait_answer(lock, Pending::TextWindow, std::move(ev), true)) {
        return PNB_HANGUP;
    }
    if (!answer_.ready && key_waiting()) {
        keys_.pop_front();
    }
    return PNB_OK;
}

// --- bindings ------------------------------------------------------------------

void NetHackSession::_bind_methods() {
    ClassDB::bind_method(D_METHOD("start_game", "options"), &NetHackSession::start_game);
    ClassDB::bind_method(D_METHOD("save_and_exit"), &NetHackSession::save_and_exit);
    ClassDB::bind_method(D_METHOD("is_running"), &NetHackSession::is_running);
    ClassDB::bind_method(D_METHOD("send_key", "key"), &NetHackSession::send_key);
    ClassDB::bind_method(D_METHOD("send_keys", "keys"), &NetHackSession::send_keys);
    ClassDB::bind_method(D_METHOD("send_extended_command", "command"),
                         &NetHackSession::send_extended_command);
    ClassDB::bind_method(D_METHOD("send_click", "x", "y", "button"), &NetHackSession::send_click,
                         DEFVAL(1));
    ClassDB::bind_method(D_METHOD("answer_prompt", "key", "request_id"),
                         &NetHackSession::answer_prompt, DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("choose_direction", "dx", "dy", "dz", "request_id"),
                         &NetHackSession::choose_direction, DEFVAL(0), DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("submit_text", "text", "request_id"), &NetHackSession::submit_text,
                         DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("cancel_text", "request_id"), &NetHackSession::cancel_text,
                         DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("choose_menu_items", "indices", "counts", "request_id"),
                         &NetHackSession::choose_menu_items, DEFVAL(Array()), DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("cancel_menu", "request_id"), &NetHackSession::cancel_menu,
                         DEFVAL(-1));
    ClassDB::bind_method(D_METHOD("dismiss_text_window", "request_id"),
                         &NetHackSession::dismiss_text_window, DEFVAL(-1));

    ADD_SIGNAL(MethodInfo("message", PropertyInfo(Variant::STRING, "text"),
                          PropertyInfo(Variant::INT, "attr")));
    ADD_SIGNAL(MethodInfo("map_glyph", PropertyInfo(Variant::INT, "x"), PropertyInfo(Variant::INT, "y"),
                          PropertyInfo(Variant::INT, "glyph"), PropertyInfo(Variant::INT, "tile"),
                          PropertyInfo(Variant::INT, "ch"), PropertyInfo(Variant::INT, "color"),
                          PropertyInfo(Variant::INT, "flags"), PropertyInfo(Variant::INT, "bg_glyph"),
                          PropertyInfo(Variant::INT, "bg_tile")));
    ADD_SIGNAL(MethodInfo("map_under", PropertyInfo(Variant::INT, "x"), PropertyInfo(Variant::INT, "y"),
                          PropertyInfo(Variant::INT, "glyph"), PropertyInfo(Variant::INT, "tile")));
    ADD_SIGNAL(MethodInfo("hero_changed", PropertyInfo(Variant::INT, "glyph"),
                          PropertyInfo(Variant::INT, "tile"), PropertyInfo(Variant::INT, "steed_glyph"),
                          PropertyInfo(Variant::INT, "steed_tile")));
    ADD_SIGNAL(MethodInfo("map_cleared"));
    ADD_SIGNAL(MethodInfo("map_flushed"));
    ADD_SIGNAL(MethodInfo("cursor_moved", PropertyInfo(Variant::INT, "x"), PropertyInfo(Variant::INT, "y")));
    ADD_SIGNAL(MethodInfo("player_moved", PropertyInfo(Variant::INT, "x"), PropertyInfo(Variant::INT, "y")));
    ADD_SIGNAL(MethodInfo("status_changed", PropertyInfo(Variant::STRING, "field"),
                          PropertyInfo(Variant::STRING, "value"), PropertyInfo(Variant::INT, "color"),
                          PropertyInfo(Variant::INT, "percent")));
    ADD_SIGNAL(MethodInfo("conditions_changed", PropertyInfo(Variant::PACKED_STRING_ARRAY, "conditions")));
    ADD_SIGNAL(MethodInfo("status_flushed"));
    ADD_SIGNAL(MethodInfo("inventory_changed", PropertyInfo(Variant::ARRAY, "items")));
    ADD_SIGNAL(MethodInfo("bell"));
    ADD_SIGNAL(MethodInfo("input_requested"));
    ADD_SIGNAL(MethodInfo("position_requested"));
    ADD_SIGNAL(MethodInfo("prompt_requested", PropertyInfo(Variant::STRING, "query"),
                          PropertyInfo(Variant::STRING, "choices"), PropertyInfo(Variant::INT, "default_key"),
                          PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("direction_requested", PropertyInfo(Variant::STRING, "query"),
                          PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("text_requested", PropertyInfo(Variant::STRING, "prompt"),
                          PropertyInfo(Variant::STRING, "kind"), PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("menu_requested", PropertyInfo(Variant::INT, "window"),
                          PropertyInfo(Variant::STRING, "prompt"), PropertyInfo(Variant::INT, "how"),
                          PropertyInfo(Variant::ARRAY, "items"), PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("text_window_requested", PropertyInfo(Variant::INT, "window"),
                          PropertyInfo(Variant::PACKED_STRING_ARRAY, "lines"),
                          PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("request_closed", PropertyInfo(Variant::INT, "request_id")));
    ADD_SIGNAL(MethodInfo("game_ended", PropertyInfo(Variant::INT, "status"),
                          PropertyInfo(Variant::BOOL, "game_over"), PropertyInfo(Variant::BOOL, "saved")));
}

} // namespace pixelnethack

// --- pnb_host: called from the core library on the NetHack thread ---------------

using pixelnethack::Event;
using pixelnethack::EventType;
using pixelnethack::NetHackSession;

namespace {

void push(Event &&ev) {
    if (NetHackSession *s = NetHackSession::active()) {
        s->push_event(std::move(ev));
    }
}

std::string str(const char *s) {
    return s ? std::string(s) : std::string();
}

void pnb_message(const char *text, int attr) {
    Event ev{EventType::Message};
    ev.s1 = str(text);
    ev.i[0] = attr;
    push(std::move(ev));
}

void pnb_map_glyph(int x, int y, int glyph, int tile, int ch, int color, unsigned flags, int bk_glyph,
                   int bk_tile) {
    Event ev{EventType::MapGlyph};
    int v[9] = {x, y, glyph, tile, ch, color, static_cast<int>(flags), bk_glyph, bk_tile};
    std::memcpy(ev.i, v, sizeof v);
    push(std::move(ev));
}

void pnb_map_under(int x, int y, int glyph, int tile) {
    Event ev{EventType::MapUnder};
    ev.i[0] = x;
    ev.i[1] = y;
    ev.i[2] = glyph;
    ev.i[3] = tile;
    push(std::move(ev));
}

void pnb_hero(int glyph, int tile, int steed_glyph, int steed_tile) {
    Event ev{EventType::Hero};
    ev.i[0] = glyph;
    ev.i[1] = tile;
    ev.i[2] = steed_glyph;
    ev.i[3] = steed_tile;
    push(std::move(ev));
}

void pnb_map_clear(void) {
    push(Event{EventType::MapClear});
}

void pnb_map_flush(void) {
    push(Event{EventType::MapFlush});
}

void pnb_cursor(int x, int y) {
    Event ev{EventType::Cursor};
    ev.i[0] = x;
    ev.i[1] = y;
    push(std::move(ev));
}

void pnb_player(int x, int y) {
    Event ev{EventType::Player};
    ev.i[0] = x;
    ev.i[1] = y;
    push(std::move(ev));
}

void pnb_status(int field, const char *name, const char *value, int color, int percent) {
    (void) field;
    Event ev{EventType::Status};
    ev.s1 = str(name);
    ev.s2 = str(value);
    ev.i[0] = color;
    ev.i[1] = percent;
    push(std::move(ev));
}

void pnb_conditions(const char *const *names, int count) {
    Event ev{EventType::Conditions};
    for (int i = 0; i < count; i++) {
        ev.lines.push_back(str(names[i]));
    }
    push(std::move(ev));
}

void pnb_status_flush(void) {
    push(Event{EventType::StatusFlush});
}

void pnb_inventory_begin(void) {
    if (NetHackSession *s = NetHackSession::active()) {
        s->inventory_begin();
    }
}

void pnb_inventory_item(int letter, const char *text, int glyph, int tile, int oclass, long quantity,
                        int worn, const char *const *slots, int nslots) {
    if (NetHackSession *s = NetHackSession::active()) {
        pixelnethack::InventoryItem it;
        it.letter = letter;
        it.text = str(text);
        it.glyph = glyph;
        it.tile = tile;
        it.oclass = oclass;
        it.quantity = quantity;
        it.worn = worn != 0;
        for (int i = 0; i < nslots; i++) {
            it.slots.push_back(str(slots[i]));
        }
        s->inventory_add(std::move(it));
    }
}

void pnb_inventory_end(void) {
    if (NetHackSession *s = NetHackSession::active()) {
        s->inventory_end();
    }
}

void pnb_bell(void) {
    push(Event{EventType::Bell});
}

int pnb_wait_input(pnb_input *out, int picking) {
    NetHackSession *s = NetHackSession::active();
    return s ? s->wait_input(out, picking != 0) : PNB_HANGUP;
}

int pnb_wait_prompt(const char *query, const char *choices, int def, int is_direction,
                    pnb_prompt_answer *out) {
    NetHackSession *s = NetHackSession::active();
    return s ? s->wait_prompt(query, choices, def, is_direction != 0, out) : PNB_HANGUP;
}

int pnb_wait_text(int kind, const char *prompt, char *buf, int bufsz, int *cancelled) {
    NetHackSession *s = NetHackSession::active();
    return s ? s->wait_text(kind, prompt, buf, bufsz, cancelled) : PNB_HANGUP;
}

int pnb_wait_menu(int window, int how, const char *prompt, const pnb_menu_item *items, int count,
                  int *chosen, long *counts, int *nchosen) {
    NetHackSession *s = NetHackSession::active();
    return s ? s->wait_menu(window, how, prompt, items, count, chosen, counts, nchosen) : PNB_HANGUP;
}

int pnb_wait_text_window(int window, const char *const *lines, int count) {
    NetHackSession *s = NetHackSession::active();
    return s ? s->wait_text_window(window, lines, count) : PNB_HANGUP;
}

const pnb_host kHost = {
    pnb_message, pnb_map_glyph, pnb_map_clear, pnb_map_flush, pnb_cursor, pnb_player,
    pnb_status, pnb_conditions, pnb_status_flush, pnb_inventory_begin, pnb_inventory_item,
    pnb_inventory_end, pnb_bell, pnb_wait_input, pnb_wait_prompt, pnb_wait_text,
    pnb_wait_menu, pnb_wait_text_window, pnb_map_under, pnb_hero,
};

} // namespace

const pnb_host *pixelnethack::host_table() {
    return &kHost;
}
