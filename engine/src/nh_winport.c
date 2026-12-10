/* Pixel Nethack window port.
 *
 * Built with NetHack's SHIM_GRAPHICS configuration, which makes "shim" the
 * only window system NetHack knows; this file supplies that port's
 * shim_procs (instead of NetHack's win/shim/winshim.c) and translates every
 * window proc into a call on the C ABI in nh_bridge.h. It runs entirely on
 * the NetHack thread.
 *
 * Compiled with -Dexit=pnh_exit: see pnh_run().
 */

#include "hack.h"
#include "dlb.h"
#include "func_tab.h"
#include "nh_bridge.h"

#include <setjmp.h>
#include <sys/stat.h>
#include <unistd.h>

#define PNW_MAX_WINDOWS 64

struct pnw_window {
    boolean used;
    int type;
    char **lines;
    int nlines, lines_cap;
    pnb_menu_item *items;
    anything *ids;
    unsigned *itemflags;
    int nitems, items_cap;
    char *prompt;
};

static const pnb_host *pnb;
static struct pnw_window pnw_windows[PNW_MAX_WINDOWS];
static int pnw_last_ux = -1, pnw_last_uy = -1;
/* The hero's own glyph and the steed's glyph last reported (-2: never). */
static int pnw_last_hero = -2, pnw_last_steed = -2;
/* The under glyph last sent for each map cell, -1 for none. */
static int pnw_under_sent[COLNO][ROWNO];
static boolean pnw_inventory_sent;
/* The host process's umask, saved by pnh_run(). NetHack's unixmain sets a
   restrictive process-wide umask meant for a setgid terminal game; the host
   gets its own back as soon as the window port starts. */
static mode_t pnw_host_umask;

/* stable field names, in enum statusfields order (BL_TITLE .. BL_VERS) */
static const char *const pnw_field_names[MAXBLSTATS] = {
    "title", "str", "dx", "co", "in", "wi", "ch", "align", "score", "cap",
    "gold", "energy", "energy_max", "xp_level", "ac", "hit_dice", "time",
    "hunger", "hp", "hp_max", "level_desc", "exp_points", "condition",
    "weapon", "armor", "terrain", "version",
};

static struct pnw_window *
pnw_get(winid w)
{
    if (w < 0 || w >= PNW_MAX_WINDOWS || !pnw_windows[w].used)
        return (struct pnw_window *) 0;
    return &pnw_windows[w];
}

static void
pnw_clear_contents(struct pnw_window *win)
{
    int i;

    for (i = 0; i < win->nlines; i++)
        free(win->lines[i]);
    win->nlines = 0;
    for (i = 0; i < win->nitems; i++)
        free((genericptr_t) win->items[i].text);
    win->nitems = 0;
    if (win->prompt)
        free(win->prompt), win->prompt = 0;
}

static void
pnw_add_line(struct pnw_window *win, const char *text)
{
    if (win->nlines == win->lines_cap) {
        win->lines_cap = win->lines_cap ? win->lines_cap * 2 : 32;
        win->lines = (char **) realloc(win->lines,
                                       win->lines_cap * sizeof (char *));
    }
    win->lines[win->nlines++] = dupstr(text);
}

/* After hangup() NetHack replaces these procs with its own stubs; returning
   ESC lets whatever was waiting for input unwind to a point where the core
   saves the game and exits. */
static int
pnw_hangup(void)
{
    hangup(1);
    return '\033';
}

static void pnw_update_inventory(int);
static void pnw_sync_under(void);
static int pnw_tile_of(int);

/* Called before every input request. The core reports inventory only when
   it changes during play, so the starting (or restored) inventory is sent
   once here. */
static void
pnw_report_player(void)
{
    if (program_state.in_moveloop && !pnw_inventory_sent) {
        pnw_inventory_sent = TRUE;
        pnw_update_inventory(0);
    }
    if (program_state.in_moveloop && (u.ux != pnw_last_ux || u.uy != pnw_last_uy)) {
        pnw_last_ux = u.ux, pnw_last_uy = u.uy;
        pnb->player(u.ux, u.uy);
    }
    if (program_state.in_moveloop) {
        int hero = hero_glyph, here = glyph_at(u.ux, u.uy);
        int steed = (u.usteed && glyph_is_ridden_monster(here)) ? here : -1;

        if (hero != pnw_last_hero || steed != pnw_last_steed) {
            pnw_last_hero = hero, pnw_last_steed = steed;
            pnb->hero(hero, pnw_tile_of(hero), steed, pnw_tile_of(steed));
        }
        pnw_sync_under();
    }
}

static int
pnw_tile_of(int glyph)
{
    glyph_info gi;

    if (glyph < 0 || glyph >= MAX_GLYPH)
        return -1;
    map_glyphinfo(0, 0, glyph, 0, &gi);
    return gi.gm.tileidx;
}

/* --- startup / shutdown ------------------------------------------------- */

static void
pnw_init_nhwindows(int *argcp UNUSED, char **argv UNUSED)
{
    memset(pnw_windows, 0, sizeof pnw_windows);
    pnw_last_ux = pnw_last_uy = -1;
    pnw_last_hero = pnw_last_steed = -2;
    memset(pnw_under_sent, 0xff, sizeof pnw_under_sent);
    pnw_inventory_sent = FALSE;
    (void) umask(pnw_host_umask);
    iflags.window_inited = TRUE;
}

static int
pnw_pick(const char *prompt, const char **names, const int *values, int n)
{
    pnb_menu_item items[64];
    int chosen[64];
    long counts[64];
    int i, nchosen = 0;

    for (i = 0; i < n && i < 63; i++) {
        memset(&items[i], 0, sizeof items[i]);
        items[i].text = names[i];
        items[i].glyph = items[i].tile = -1;
        items[i].accelerator = 'a' + i;
        items[i].selectable = 1;
    }
    memset(&items[i], 0, sizeof items[i]);
    items[i].text = "Random";
    items[i].glyph = items[i].tile = -1;
    items[i].accelerator = '*';
    items[i].selectable = 1;
    n = i + 1;

    if (pnb->wait_menu(-1, PICK_ONE, prompt, items, n, chosen, counts, &nchosen)
        == PNB_HANGUP) {
        (void) pnw_hangup();
        return ROLE_NONE;
    }
    if (nchosen <= 0) {
        clearlocks();
        nh_terminate(EXIT_SUCCESS);
    }
    return chosen[0] == n - 1 ? ROLE_RANDOM : values[chosen[0]];
}

static void
pnw_player_selection(void)
{
    const char *names[64];
    int values[64];
    int i, n;

    rigid_role_checks();

    if (flags.initrole == ROLE_NONE) {
        for (i = n = 0; roles[i].name.m && n < 63; i++)
            if (ok_role(i, flags.initrace, flags.initgend, flags.initalign))
                names[n] = roles[i].name.m, values[n++] = i;
        flags.initrole = pnw_pick("Pick a role", names, values, n);
    }
    if (flags.initrole == ROLE_RANDOM)
        flags.initrole = pick_role(flags.initrace, flags.initgend,
                                   flags.initalign, PICK_RANDOM);
    if (flags.initrole < 0)
        return;

    if (flags.initrace == ROLE_NONE) {
        for (i = n = 0; races[i].noun && n < 63; i++)
            if (ok_race(flags.initrole, i, flags.initgend, flags.initalign))
                names[n] = races[i].noun, values[n++] = i;
        flags.initrace = n == 1 ? values[0]
                                : pnw_pick("Pick a race", names, values, n);
    }
    if (flags.initrace == ROLE_RANDOM)
        flags.initrace = pick_race(flags.initrole, flags.initgend,
                                   flags.initalign, PICK_RANDOM);

    if (flags.initgend == ROLE_NONE) {
        for (i = n = 0; i < ROLE_GENDERS; i++)
            if (ok_gend(flags.initrole, flags.initrace, i, flags.initalign))
                names[n] = genders[i].adj, values[n++] = i;
        flags.initgend = n == 1 ? values[0]
                                : pnw_pick("Pick a gender", names, values, n);
    }
    if (flags.initgend == ROLE_RANDOM)
        flags.initgend = pick_gend(flags.initrole, flags.initrace,
                                   flags.initalign, PICK_RANDOM);

    if (flags.initalign == ROLE_NONE) {
        for (i = n = 0; i < ROLE_ALIGNS; i++)
            if (ok_align(flags.initrole, flags.initrace, flags.initgend, i))
                names[n] = aligns[i].adj, values[n++] = i;
        flags.initalign = n == 1 ? values[0]
                                 : pnw_pick("Pick an alignment", names, values, n);
    }
    if (flags.initalign == ROLE_RANDOM)
        flags.initalign = pick_align(flags.initrole, flags.initrace,
                                     flags.initgend, PICK_RANDOM);
}

static void
pnw_askname(void)
{
    char buf[BUFSZ];
    int cancelled = 0;

    buf[0] = '\0';
    if (pnb->wait_text(PNB_TEXT_NAME, "Who are you?", buf, PL_NSIZ, &cancelled)
        == PNB_HANGUP) {
        (void) pnw_hangup();
        return;
    }
    if (cancelled || !*buf) {
        clearlocks();
        nh_terminate(EXIT_SUCCESS);
    }
    (void) strncpy(svp.plname, buf, PL_NSIZ - 1);
    svp.plname[PL_NSIZ - 1] = '\0';
}

static void
pnw_get_nh_event(void)
{
}

static void
pnw_exit_nhwindows(const char *str)
{
    int i;

    if (str && *str)
        pnb->message(str, ATR_NONE);
    for (i = 0; i < PNW_MAX_WINDOWS; i++) {
        if (pnw_windows[i].used) {
            pnw_clear_contents(&pnw_windows[i]);
            free(pnw_windows[i].lines);
            free(pnw_windows[i].items);
            free(pnw_windows[i].ids);
            free(pnw_windows[i].itemflags);
        }
    }
    memset(pnw_windows, 0, sizeof pnw_windows);
    iflags.window_inited = FALSE;
}

static void
pnw_suspend_nhwindows(const char *str UNUSED)
{
}

static void
pnw_resume_nhwindows(void)
{
}

/* --- windows ------------------------------------------------------------ */

static winid
pnw_create_nhwindow(int type)
{
    int i;

    for (i = 0; i < PNW_MAX_WINDOWS; i++) {
        if (!pnw_windows[i].used) {
            memset(&pnw_windows[i], 0, sizeof pnw_windows[i]);
            pnw_windows[i].used = TRUE;
            pnw_windows[i].type = type;
            return i;
        }
    }
    return WIN_ERR;
}

static void
pnw_clear_nhwindow(winid w)
{
    struct pnw_window *win = pnw_get(w);

    if (!win)
        return;
    if (win->type == NHW_MAP) {
        memset(pnw_under_sent, 0xff, sizeof pnw_under_sent);
        pnb->map_clear();
    }
    else if (win->type == NHW_TEXT || win->type == NHW_MENU)
        pnw_clear_contents(win);
}

static void
pnw_display_nhwindow(winid w, boolean blocking UNUSED)
{
    struct pnw_window *win = pnw_get(w);

    if (!win)
        return;
    if (win->type == NHW_MAP) {
        pnb->map_flush();
    } else if ((win->type == NHW_TEXT || win->type == NHW_MENU)
               && win->nlines > 0) {
        if (pnb->wait_text_window(w, (const char *const *) win->lines,
                                 win->nlines) == PNB_HANGUP)
            (void) pnw_hangup();
    }
}

static void
pnw_destroy_nhwindow(winid w)
{
    struct pnw_window *win = pnw_get(w);

    if (!win)
        return;
    pnw_clear_contents(win);
    free(win->lines);
    free(win->items);
    free(win->ids);
    free(win->itemflags);
    memset(win, 0, sizeof *win);
}

static void
pnw_curs(winid w, int x, int y)
{
    struct pnw_window *win = pnw_get(w);

    if (win && win->type == NHW_MAP)
        pnb->cursor(x, y);
}

static void
pnw_putstr(winid w, int attr, const char *str)
{
    struct pnw_window *win = pnw_get(w);

    if (!win || !str)
        return;
    switch (win->type) {
    case NHW_MESSAGE:
        pnb->message(str, attr);
        break;
    case NHW_TEXT:
    case NHW_MENU:
        pnw_add_line(win, str);
        break;
    default:
        break;
    }
}

static void
pnw_display_file(const char *fname, boolean complain)
{
    char buf[BUFSZ];
    dlb *f = dlb_fopen(fname, "r");
    winid w;
    struct pnw_window *win;

    if (!f) {
        if (complain)
            pline("Cannot open \"%s\".", fname);
        return;
    }
    w = pnw_create_nhwindow(NHW_TEXT);
    win = pnw_get(w);
    while (win && dlb_fgets(buf, BUFSZ, f)) {
        char *nl = strchr(buf, '\n');

        if (nl)
            *nl = '\0';
        pnw_add_line(win, buf);
    }
    (void) dlb_fclose(f);
    pnw_display_nhwindow(w, TRUE);
    pnw_destroy_nhwindow(w);
}

/* --- menus -------------------------------------------------------------- */

static void
pnw_start_menu(winid w, unsigned long mbehavior UNUSED)
{
    struct pnw_window *win = pnw_get(w);

    if (win)
        pnw_clear_contents(win);
}

static void
pnw_add_menu(winid w, const glyph_info *glyphinfo, const ANY_P *identifier,
             char ch, char gch, int attr, int clr, const char *str,
             unsigned int itemflags)
{
    struct pnw_window *win = pnw_get(w);
    pnb_menu_item *it;

    if (!win)
        return;
    if (win->nitems == win->items_cap) {
        win->items_cap = win->items_cap ? win->items_cap * 2 : 32;
        win->items = (pnb_menu_item *) realloc(
            win->items, win->items_cap * sizeof (pnb_menu_item));
        win->ids = (anything *) realloc(win->ids,
                                        win->items_cap * sizeof (anything));
        win->itemflags = (unsigned *) realloc(
            win->itemflags, win->items_cap * sizeof (unsigned));
    }
    it = &win->items[win->nitems];
    it->text = dupstr(str ? str : "");
    if (glyphinfo && glyphinfo->glyph != NO_GLYPH) {
        it->glyph = glyphinfo->glyph;
        it->tile = glyphinfo->gm.tileidx;
    } else {
        it->glyph = it->tile = -1;
    }
    it->accelerator = (unsigned char) ch;
    it->group_accelerator = (unsigned char) gch;
    it->attr = attr;
    it->color = clr;
    it->selectable = identifier && identifier->a_void != 0;
    it->preselected = (itemflags & MENU_ITEMFLAGS_SELECTED) != 0;
    win->ids[win->nitems] = identifier ? *identifier : cg.zeroany;
    win->itemflags[win->nitems] = itemflags;
    win->nitems++;
}

static void
pnw_end_menu(winid w, const char *prompt)
{
    struct pnw_window *win = pnw_get(w);

    if (!win)
        return;
    if (win->prompt)
        free(win->prompt);
    win->prompt = prompt ? dupstr(prompt) : 0;
}

static int
pnw_select_menu(winid w, int how, MENU_ITEM_P **menu_list)
{
    struct pnw_window *win = pnw_get(w);
    int *chosen;
    long *counts;
    int i, nchosen = 0;

    *menu_list = (MENU_ITEM_P *) 0;
    if (!win)
        return -1;
    if (win->nitems == 0 && win->nlines > 0) {
        /* a menu window used for plain text */
        pnw_display_nhwindow(w, TRUE);
        return 0;
    }
    chosen = (int *) alloc((win->nitems + 1) * sizeof (int));
    counts = (long *) alloc((win->nitems + 1) * sizeof (long));
    if (pnb->wait_menu(w, how, win->prompt, win->items, win->nitems, chosen,
                      counts, &nchosen) == PNB_HANGUP) {
        free(chosen), free(counts);
        (void) pnw_hangup();
        return -1;
    }
    if (how == PICK_NONE || nchosen <= 0) {
        free(chosen), free(counts);
        return how == PICK_NONE ? 0 : nchosen;
    }
    if (how == PICK_ONE && nchosen > 1)
        nchosen = 1;
    *menu_list = (MENU_ITEM_P *) alloc(nchosen * sizeof (MENU_ITEM_P));
    for (i = 0; i < nchosen; i++) {
        (*menu_list)[i].item = win->ids[chosen[i]];
        (*menu_list)[i].count = counts[i];
        (*menu_list)[i].itemflags = win->itemflags[chosen[i]];
    }
    free(chosen), free(counts);
    return nchosen;
}

static void
pnw_mark_synch(void)
{
    pnb->map_flush();
}

static void
pnw_wait_synch(void)
{
    pnb->map_flush();
}

#ifdef CLIPPING
static void
pnw_cliparound(int x UNUSED, int y UNUSED)
{
}
#endif

#ifdef POSITIONBAR
static void
pnw_update_positionbar(char *posbar UNUSED)
{
}
#endif

/* --- map ---------------------------------------------------------------- */

/* The terrain under a seen cell, for the map to draw beneath an object,
   monster or the hero. NetHack's own (get_bkglyph_and_framecolor) runs only
   with iflags.use_background_glyph, which also resends every map cell on
   each update, and it leaves a lit floor unexplored. This follows its
   choices, and gives walls and unseen cells no background. */
static int
pnw_background(coordxy x, coordxy y, int glyph)
{
    struct rm *lev;
    int idx;

    if (!isok(x, y) || glyph == GLYPH_UNEXPLORED)
        return GLYPH_UNEXPLORED;
    lev = &levl[x][y];
    if (!lev->seenv)
        return GLYPH_UNEXPLORED;
    switch (lev->typ) {
    case CORR:
        idx = (lev->waslit || flags.lit_corridor) ? S_litcorr : S_corr;
        break;
    case ICE:
        idx = S_ice;
        break;
    case AIR:
        idx = S_air;
        break;
    case CLOUD:
        idx = S_cloud;
        break;
    case POOL:
    case MOAT:
        idx = S_pool;
        break;
    case WATER:
        idx = S_water;
        break;
    case LAVAPOOL:
        idx = S_lava;
        break;
    case LAVAWALL:
        idx = S_lavawall;
        break;
    default:
        if (!ACCESSIBLE(lev->typ))
            return GLYPH_UNEXPLORED;
        idx = S_room;
        break;
    }
    if (!cansee(x, y) && (!lev->waslit || flags.dark_room)) {
        if (idx == S_litcorr)
            idx = S_corr;
        else if (idx == S_room)
            idx = (flags.dark_room && iflags.use_color) ? DARKROOMSYM : S_stone;
    }
    return cmap_to_glyph(idx);
}

/* What the hero sees or remembers under the creature drawn at a cell: the
   top object, boulder, trap or dungeon feature in the map memory, which
   NetHack keeps under a seen monster and the hero. -1 for terrain (floor,
   doorways, doors, walls...) and for anything but a creature. */
static int
pnw_under(coordxy x, coordxy y, int glyph)
{
    int mem;

    if (!isok(x, y) || !glyph_is_monster(glyph) || u.uswallow)
        return -1;
    mem = levl[x][y].glyph;
    if (glyph_is_object(mem) || glyph_is_trap(mem))
        return mem;
    if (!glyph_is_cmap(mem))
        return -1;
    /* Features worth seeing under a creature; floors, corridors, liquids,
       doorways, doors, walls, bars and trees are not. */
    switch (glyph_to_cmap(mem)) {
    case S_engroom:
    case S_engrcorr:
    case S_upstair:
    case S_dnstair:
    case S_upladder:
    case S_dnladder:
    case S_brupstair:
    case S_brdnstair:
    case S_brupladder:
    case S_brdnladder:
    case S_altar:
    case S_grave:
    case S_throne:
    case S_sink:
    case S_fountain:
        return mem;
    default:
        return -1;
    }
}

static void
pnw_send_under(coordxy x, coordxy y, int under)
{
    if (pnw_under_sent[x][y] == under)
        return;
    pnw_under_sent[x][y] = under;
    pnb->map_under(x, y, under, pnw_tile_of(under));
}

/* NetHack prints a cell only when its glyph changes, so an object picked
   up from under the hero, or by a monster, leaves the creature's glyph as
   it was: every cell is checked again before input. */
static void
pnw_sync_under(void)
{
    coordxy x, y;

    for (x = 1; x < COLNO; x++)
        for (y = 0; y < ROWNO; y++)
            pnw_send_under(x, y, pnw_under(x, y, glyph_at(x, y)));
}

static void
pnw_print_glyph(winid w, coordxy x, coordxy y, const glyph_info *gi,
                const glyph_info *bkgi)
{
    struct pnw_window *win = pnw_get(w);
    int bg;

    if (!win || win->type != NHW_MAP || !gi)
        return;
    bg = (bkgi && bkgi->glyph != GLYPH_UNEXPLORED)
             ? bkgi->glyph : pnw_background(x, y, gi->glyph);
    pnb->map_glyph(x, y, gi->glyph, gi->gm.tileidx, gi->ttychar,
                  gi->gm.sym.color, gi->gm.glyphflags, bg, pnw_tile_of(bg));
    if (isok(x, y))
        pnw_send_under(x, y, pnw_under(x, y, gi->glyph));
}

static void
pnw_raw_print(const char *str)
{
    if (str)
        pnb->message(str, ATR_NONE);
}

static void
pnw_raw_print_bold(const char *str)
{
    if (str)
        pnb->message(str, ATR_BOLD);
}

/* --- input -------------------------------------------------------------- */

static int
pnw_nh_poskey(coordxy *x, coordxy *y, int *mod)
{
    pnb_input in;

    pnw_report_player();
    pnb->map_flush();
    /* getpos() keeps its cursor in getposx/getposy, which are 0 (never a
       map column) whenever it is not running */
    if (pnb->wait_input(&in, gg.getposx != 0) == PNB_HANGUP)
        return pnw_hangup();
    if (in.key == 0) {
        *x = (coordxy) in.x;
        *y = (coordxy) in.y;
        *mod = in.button == 2 ? CLICK_2 : CLICK_1;
    }
    return in.key;
}

static int
pnw_nhgetch(void)
{
    pnb_input in;

    pnw_report_player();
    pnb->map_flush();
    do {
        if (pnb->wait_input(&in, 0) == PNB_HANGUP)
            return pnw_hangup();
    } while (in.key == 0); /* map clicks mean nothing here */
    return in.key;
}

static void
pnw_nhbell(void)
{
    pnb->bell();
}

static int
pnw_doprev_message(void)
{
    return 0; /* the Godot message log is scrollable */
}

static char
pnw_direction_key(const pnb_prompt_answer *a)
{
    if (a->dz > 0)
        return gc.Cmd.dirchars[DIR_DOWN];
    if (a->dz < 0)
        return gc.Cmd.dirchars[DIR_UP];
    if (!a->dx && !a->dy)
        return gc.Cmd.spkeys[NHKF_GETDIR_SELF];
    return gc.Cmd.dirchars[xytodir(sgn(a->dx), sgn(a->dy))];
}

static char
pnw_yn_function(const char *query, const char *resp, char def)
{
    pnb_prompt_answer a;
    boolean is_dir = !resp && query && strstri(query, "direction") != 0;
    char key;

    pnw_report_player();
    pnb->map_flush();
    for (;;) {
        if (pnb->wait_prompt(query ? query : "", resp ? resp : "",
                            (unsigned char) def, is_dir, &a) == PNB_HANGUP)
            return (char) pnw_hangup();
        key = a.has_direction ? pnw_direction_key(&a) : (char) a.key;
        if (!resp || !*resp)
            return key;
        if (key == '\033')
            return strchr(resp, 'q') ? 'q' : strchr(resp, 'n') ? 'n' : def;
        if (key == ' ' || key == '\n' || key == '\r')
            return def;
        if (strchr(resp, key))
            return key;
        /* anything else: ask again */
    }
}

static void
pnw_getlin(const char *query, char *bufp)
{
    int cancelled = 0;

    bufp[0] = '\0';
    pnb->map_flush();
    if (pnb->wait_text(PNB_TEXT_GETLIN, query ? query : "", bufp, BUFSZ,
                      &cancelled) == PNB_HANGUP) {
        (void) pnw_hangup();
        cancelled = 1;
    }
    if (cancelled)
        Strcpy(bufp, "\033");
}

static int
pnw_get_ext_cmd(void)
{
    char buf[BUFSZ];
    int cancelled = 0, i, match = -1, nmatch = 0;
    size_t len;

    buf[0] = '\0';
    if (pnb->wait_text(PNB_TEXT_EXTCMD, "#", buf, BUFSZ, &cancelled)
        == PNB_HANGUP) {
        (void) pnw_hangup();
        return -1;
    }
    if (cancelled || !*buf)
        return -1;
    len = strlen(buf);
    for (i = 0; extcmdlist[i].ef_txt; i++) {
        if (!strcmpi(extcmdlist[i].ef_txt, buf))
            return i;
        if (!strncmpi(extcmdlist[i].ef_txt, buf, len))
            match = i, nmatch++;
    }
    if (nmatch == 1)
        return match;
    pline("%s: unknown extended command.", buf);
    return -1;
}

static void
pnw_number_pad(int state UNUSED)
{
}

static void
pnw_delay_output(void)
{
}

/* --- status ------------------------------------------------------------- */

static void
pnw_status_update(int idx, genericptr_t ptr, int chg UNUSED, int percent,
                  int color, unsigned long *colormasks UNUSED)
{
    char buf[BUFSZ];

    if (idx == BL_FLUSH || idx == BL_RESET) {
        pnb->status_flush();
        return;
    }
    if (idx == BL_CONDITION) {
        unsigned long mask = ptr ? *(unsigned long *) ptr : 0UL;
        const char *names[CONDITION_COUNT];
        int i, n = 0;

        for (i = 0; i < CONDITION_COUNT; i++)
            if (mask & conditions[i].mask)
                names[n++] = conditions[i].text[0];
        pnb->conditions(names, n);
        return;
    }
    if (idx < 0 || idx >= MAXBLSTATS || !ptr)
        return;
    /* gold carries an encoded glyph for its symbol */
    decode_mixed(buf, (const char *) ptr);
    pnb->status(idx, pnw_field_names[idx], buf, color & 0x00FF, percent);
    /* level_desc is display text ("Dlvl:3", "Home 2", "Astral"); the plain
       depth and the dungeon's name go out with it. */
    if (idx == BL_LEVELDESC) {
        Sprintf(buf, "%d", depth(&u.uz));
        pnb->status(PNB_STATUS_DEPTH, "depth", buf, NO_COLOR, 0);
        pnb->status(PNB_STATUS_DUNGEON, "dungeon",
                    svd.dungeons[u.uz.dnum].dname, NO_COLOR, 0);
    }
}

/* --- inventory ---------------------------------------------------------- */

/* The slots an item is in, from its owornmask; names are the client's. A
   two-weapon secondary weapon is the "offhand", otherwise the "swap" one. */
static int
pnw_slot_names(struct obj *otmp, const char *names[])
{
    static const struct {
        long mask;
        const char *name;
    } slots[] = {
        { W_ARM, "body" },        { W_ARMU, "shirt" },
        { W_ARMC, "cloak" },      { W_ARMH, "helmet" },
        { W_ARMS, "shield" },     { W_ARMG, "gloves" },
        { W_ARMF, "boots" },      { W_WEP, "weapon" },
        { W_SWAPWEP, "swap" },    { W_QUIVER, "quiver" },
        { W_RINGL, "ring_left" }, { W_RINGR, "ring_right" },
        { W_AMUL, "amulet" },     { W_TOOL, "blindfold" },
        { W_SADDLE, "saddle" },
    };
    int i, n = 0;

    for (i = 0; i < SIZE(slots); i++) {
        if (!(otmp->owornmask & slots[i].mask))
            continue;
        names[n++] = (slots[i].mask == W_SWAPWEP && u.twoweap)
                         ? "offhand" : slots[i].name;
    }
    return n;
}

static void
pnw_update_inventory(int arg UNUSED)
{
    struct obj *otmp;
    const char *slots[16];

    if (!program_state.in_moveloop)
        return;
    pnb->inventory_begin();
    for (otmp = gi.invent; otmp; otmp = otmp->nobj) {
        int glyph = obj_to_glyph(otmp, rn2_on_display_rng);
        int nslots = pnw_slot_names(otmp, slots);

        pnb->inventory_item(otmp->invlet, doname(otmp), glyph,
                           pnw_tile_of(glyph), otmp->oclass, otmp->quan,
                           otmp->owornmask != 0L, slots, nslots);
    }
    pnb->inventory_end();
}

static win_request_info *
pnw_ctrl_nhwindow(winid window UNUSED, int request UNUSED,
                  win_request_info *wri UNUSED)
{
    return (win_request_info *) 0;
}

static void
pnw_putmsghistory(const char *msg UNUSED, boolean restoring UNUSED)
{
}

/* The name and wp_id must be "shim": that is the entry SHIM_GRAPHICS adds
   to NetHack's window-system table. */
struct window_procs shim_procs = {
    WPID(shim),
    (0 | WC_COLOR | WC_HILITE_PET | WC_INVERSE | WC_EIGHT_BIT_IN
     | WC_MOUSE_SUPPORT | WC_TILED_MAP),
    (0 | WC2_FLUSH_STATUS | WC2_RESET_STATUS | WC2_HILITE_STATUS
     | WC2_HITPOINTBAR | WC2_DARKGRAY | WC2_SUPPRESS_HIST),
    { 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 },
    pnw_init_nhwindows, pnw_player_selection, pnw_askname, pnw_get_nh_event,
    pnw_exit_nhwindows, pnw_suspend_nhwindows, pnw_resume_nhwindows,
    pnw_create_nhwindow, pnw_clear_nhwindow, pnw_display_nhwindow,
    pnw_destroy_nhwindow, pnw_curs, pnw_putstr, genl_putmixed,
    pnw_display_file, pnw_start_menu, pnw_add_menu, pnw_end_menu,
    pnw_select_menu, genl_message_menu, pnw_mark_synch, pnw_wait_synch,
#ifdef CLIPPING
    pnw_cliparound,
#endif
#ifdef POSITIONBAR
    pnw_update_positionbar,
#endif
    pnw_print_glyph, pnw_raw_print, pnw_raw_print_bold, pnw_nhgetch,
    pnw_nh_poskey, pnw_nhbell, pnw_doprev_message, pnw_yn_function,
    pnw_getlin, pnw_get_ext_cmd, pnw_number_pad, pnw_delay_output,
#ifdef CHANGE_COLOR
    0, 0,
#endif
    genl_outrip, genl_preference_update, genl_getmsghistory,
    pnw_putmsghistory, genl_status_init, genl_status_finish,
    genl_status_enablefield, pnw_status_update, genl_can_suspend_no,
    pnw_update_inventory, pnw_ctrl_nhwindow,
};

/* --- session entry and exit --------------------------------------------- */

/* NetHack ends a game by calling exit(); this file and the NetHack sources
   are compiled with exit defined as pnh_exit, which returns control to
   pnh_run() instead of ending the host process. Every frame between the
   two is NetHack (C) code, so unwinding with longjmp skips no destructors. */
static jmp_buf pnh_exit_jump;
static int pnh_exit_status;

int nhmain(int argc, char *argv[]);

void
pnh_exit(int status)
{
    pnh_exit_status = status;
    longjmp(pnh_exit_jump, 1);
}

#if defined(_WIN32)
#define PNH_EXPORT __declspec(dllexport)
#else
#define PNH_EXPORT __attribute__((visibility("default")))
#endif

PNH_EXPORT int pnh_run(const pnb_host *host, int argc, char **argv,
                       int *game_over, int *saved);
PNH_EXPORT const void *pnh_data_probe(void);

PNH_EXPORT const void *
pnh_data_probe(void)
{
    return pnw_windows;
}

PNH_EXPORT int
pnh_run(const pnb_host *host, int argc, char **argv, int *game_over,
        int *saved)
{
    pnb = host;
    pnh_exit_status = EXIT_SUCCESS;
    pnw_host_umask = umask(0);
    (void) umask(pnw_host_umask);
    if (!setjmp(pnh_exit_jump))
        (void) nhmain(argc, argv);
    (void) umask(pnw_host_umask);
    *game_over = program_state.gameover != 0;
    *saved = !*game_over && gs.SAVEF[0]
             && access(fqname(gs.SAVEF, SAVEPREFIX, 0), F_OK) == 0;
    return pnh_exit_status;
}
