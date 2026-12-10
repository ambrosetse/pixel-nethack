/* The C ABI between the NetHack window port (nh_winport.c, compiled with
 * NetHack's headers) and the Godot session (nethack_session.cpp, which never
 * includes them).
 *
 * NetHack and the window port are built as their own shared library (the
 * "core"), which the session loads for each game. The core calls the host
 * only through the pnb_host table it is given, always on the NetHack thread.
 * Notifications queue an event and return at once; wait_* functions block
 * the NetHack thread until the Godot side answers, and return PNB_HANGUP
 * instead when the host has asked the game to save and stop. Strings passed
 * in are only valid for the duration of the call.
 */
#ifndef PIXELNETHACK_NH_BRIDGE_H
#define PIXELNETHACK_NH_BRIDGE_H

#ifdef __cplusplus
extern "C" {
#endif

enum pnb_result { PNB_OK = 0, PNB_HANGUP = 1 };

/* Status field ids the port reports beyond NetHack's own (0 .. MAXBLSTATS-1). */
enum pnb_status_extra { PNB_STATUS_DEPTH = 1000, PNB_STATUS_DUNGEON = 1001 };

enum pnb_text_kind { PNB_TEXT_GETLIN = 0, PNB_TEXT_NAME = 1, PNB_TEXT_EXTCMD = 2 };

typedef struct pnb_menu_item {
    const char *text;
    int glyph, tile; /* -1 when the entry has no glyph */
    int accelerator, group_accelerator;
    int attr, color;
    int selectable, preselected;
} pnb_menu_item;

typedef struct pnb_input {
    int key;     /* character code, or 0 for a map click */
    int x, y;    /* map click position */
    int button;  /* map click: NetHack mouse button 1 or 2 */
} pnb_input;

typedef struct pnb_prompt_answer {
    int key;         /* character typed, when has_direction is 0 */
    int has_direction;
    int dx, dy, dz;  /* chosen direction; all 0 means "here / self" */
} pnb_prompt_answer;

/* The host's side of the bridge, handed to pnh_run(). Notifications queue an
   event and return; wait_* block until answered. */
typedef struct pnb_host {
    /* notifications */
    void (*message)(const char *text, int attr);
    void (*map_glyph)(int x, int y, int glyph, int tile, int ch, int color,
                      unsigned flags, int bk_glyph, int bk_tile);
    void (*map_clear)(void);
    void (*map_flush)(void);
    void (*cursor)(int x, int y);
    void (*player)(int x, int y);
    void (*status)(int field, const char *name, const char *value, int color,
                   int percent);
    void (*conditions)(const char *const *names, int count);
    void (*status_flush)(void);
    void (*inventory_begin)(void);
    void (*inventory_item)(int letter, const char *text, int glyph, int tile,
                           int oclass, long quantity, int worn,
                           const char *const *slots, int nslots);
    void (*inventory_end)(void);
    void (*bell)(void);

    /* requests */
    /* picking: NetHack is reading a map position (getpos), not a command */
    int (*wait_input)(pnb_input *out, int picking);
    int (*wait_prompt)(const char *query, const char *choices, int def,
                       int is_direction, pnb_prompt_answer *out);
    /* buf receives at most bufsz-1 bytes; *cancelled is set when the
       player backed out. */
    int (*wait_text)(int kind, const char *prompt, char *buf, int bufsz,
                     int *cancelled);
    /* how: 0 = display only, 1 = pick one, 2 = pick any. On return
       *nchosen is the number of entries in chosen[] / counts[] (each sized
       count), or -1 when the menu was cancelled. counts[i] is -1 for
       "all". */
    int (*wait_menu)(int window, int how, const char *prompt,
                     const pnb_menu_item *items, int count, int *chosen,
                     long *counts, int *nchosen);
    int (*wait_text_window)(int window, const char *const *lines, int count);

    /* notifications added after the requests */
    /* what is under the creature on a map cell: glyph -1 for nothing */
    void (*map_under)(int x, int y, int glyph, int tile);
    /* the hero's own glyph (role and gender, or polymorphed form), and the
       steed's glyph shown on the hero's cell while riding (-1 otherwise) */
    void (*hero)(int glyph, int tile, int steed_glyph, int steed_tile);
} pnb_host;

/* --- exported by the NetHack core library (nh_winport.c) ---------------- */

#define PNH_RUN_SYMBOL "pnh_run"

/* Runs one NetHack session on the calling thread and returns when it ends,
   whether NetHack returned or called exit(). The library must be freshly
   loaded for each call: NetHack keeps state in statics it never resets. */
typedef int (*pnh_run_fn)(const pnb_host *host, int argc, char **argv,
                          int *game_over, int *saved);

/* The address of one of the core's statics: lets the host check that the
   memory it resets between games (on the web) holds the core's data. */
#define PNH_DATA_PROBE_SYMBOL "pnh_data_probe"
typedef const void *(*pnh_data_probe_fn)(void);

#ifdef __cplusplus
}
#endif

#endif /* PIXELNETHACK_NH_BRIDGE_H */
