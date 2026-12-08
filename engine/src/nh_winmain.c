/* Windows entry point of the NetHack core library, used in place of
 * sys/windows/windmain.c.
 *
 * windmain.c starts NetHack's console or GUI window port, and it puts the
 * data files beside the executable and saves in the user profile. This app
 * runs NetHack inside Godot with its own window port, with every file in
 * the playground directory, which the game thread makes the working
 * directory before calling nhmain(). So this file follows the Unix entry
 * point (sys/unix/unixmain.c), as the other platforms use it, with the
 * Windows lock-file handling from windmain.c. NetHack's Windows system
 * layer (sys/windows/windsys.c) is used as is.
 *
 * Compiled with -Dexit=pnh_exit like the rest of the core.
 */

#include "win32api.h" /* must come before hack.h */

#include "hack.h"
#include "dlb.h"

#include <fcntl.h>
#include <io.h>
#include <process.h>
#include <sys/stat.h>

int nhmain(int argc, char *argv[]);

/* Globals windsys.c expects from windmain.c. */
char orgdir[PATHLEN];
int GUILaunched = 0;
boolean getreturn_enabled = FALSE;
int windows_startup_state = 0;
HANDLE hStdOut;
char default_window_sys[7] = "shim";

static void wd_message(void);

int
nhmain(int argc, char *argv[])
{
    char *dir = NULL;
    NHFILE *nhfp;
    boolean resuming = FALSE; /* assume new game */
    boolean plsel_once = FALSE;

    early_init(argc, argv);

    gh.hname = "NetHack";
    svh.hackpid = _getpid();

    choose_windows(DEFAULT_WINDOW_SYS);

    program_state.early_options = 1;
    /* handles --nethackrc=<file> */
    early_options(&argc, &argv, &dir);
    program_state.early_options = 0;

    initoptions();
    /* Saves go in the playground's save folder, as on Unix (NetHack on
       Windows otherwise writes them beside everything else). */
    if (!gf.fqn_prefix[SAVEPREFIX])
        gf.fqn_prefix[SAVEPREFIX] = dupstr("save/");

    u.uhp = 1; /* prevent RIP on early quits */
#if defined(HANGUPHANDLING)
    program_state.preserve_locks = 1;
#endif

    init_nhwindows(&argc, argv);

    /* wizard mode access is deferred until here */
    set_playmode();
    /* strip role,race,&c suffix; calls askname() if svp.plname[] is empty
       or holds a generic user name like "player" */
    plnamesuffix();

    dlb_init(); /* must be before newgame() */

    /*
     * Initialize the vision system.  This must be before mklev() on a
     * new game or before a level restore on a saved game.
     */
    vision_init();

    init_sound_disp_gamewindows();

 attempt_restore:
    if (*svp.plname) {
        (void) getlock();
#if defined(HANGUPHANDLING)
        program_state.preserve_locks = 0; /* after getlock() */
#endif
    }

    if (*svp.plname && (nhfp = restore_saved_game()) != 0) {
        if (ge.early_raw_messages)
            raw_print("Restoring save file...");
        else
            pline("Restoring save file...");
        mark_synch(); /* flush output */
        if (dorecover(nhfp)) {
            resuming = TRUE; /* not starting new game */
            wd_message();
            if (discover || wizard) {
                if (y_n("Do you want to keep the save file?") == 'n')
                    (void) delete_savefile();
            }
        }
        if (program_state.in_self_recover) {
            program_state.in_self_recover = FALSE;
        }
    }

    if (!resuming) {
        boolean neednewlock = (!*svp.plname);

        if (!iflags.renameinprogress || iflags.defer_plname || neednewlock) {
            if (!plsel_once)
                player_selection();
            plsel_once = TRUE;
            if (neednewlock && *svp.plname)
                goto attempt_restore;
            if (iflags.renameinprogress) {
                delete_levelfile(0); /* remove empty lock file */
                (void) getlock();
                goto attempt_restore;
            }
        }
        newgame();
        wd_message();
    }

    /* moveloop() never returns but isn't flagged NORETURN */
    moveloop(resuming);

    exit(EXIT_SUCCESS);
    /*NOTREACHED*/
    return 0;
}

static void
wd_message(void)
{
    if (discover)
        You("are in non-scoring explore/discovery mode.");
}

/* --- locking: the character's lock file, as in windmain.c ------------- */

static int
eraseoldlocks(void)
{
    int i;

    for (i = 1; i <= MAXDUNGEON * MAXLEVEL + 1; i++) {
        set_levelfile_name(gl.lock, i);
        (void) unlink(fqname(gl.lock, LEVELPREFIX, 0));
    }
    set_levelfile_name(gl.lock, 0);
    if (unlink(fqname(gl.lock, LEVELPREFIX, 0)))
        return 0;
    return 1;
}

/* Returns 1 when a lock was taken. A lock file left by an earlier game
   (the app was killed) is offered for recovery, as on Unix. */
int
getlock(void)
{
    char encoded[BUFSZ];
    const char *fq_lock;
    int fd, c;

    if (!lock_file(HLOCK, LOCKPREFIX, 10)) {
        wait_synch();
        error("%s", "Cannot lock the playground.");
    }

    /* Windows NetHack encodes the character name for file names rather
       than regularizing it; set_savefile_name() does the same. */
    (void) fname_encode(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_-.", '%',
        svp.plname, encoded, sizeof encoded);
    Snprintf(gl.lock, sizeof gl.lock, "%s", encoded);
    set_levelfile_name(gl.lock, 0);
    fq_lock = fqname(gl.lock, LEVELPREFIX, 0);

    if ((fd = open(fq_lock, 0)) == -1) {
        if (errno == ENOENT)
            goto gotlock;
        unlock_file(HLOCK);
        error("Cannot open %s", fq_lock);
    }
    (void) close(fd);

    unlock_file(HLOCK);
    c = yn_function(
        "Old game in progress. Destroy [y], Recover [r], or Cancel [n]?",
        "ynr", 'n', FALSE);
    if (c == 'r') {
        if (recover_savefile() && program_state.in_self_recover) {
            set_levelfile_name(gl.lock, 0);
            fq_lock = fqname(gl.lock, LEVELPREFIX, 0);
            goto gotlock;
        }
        error("Couldn't recover old game.");
    } else if (c == 'y') {
        if (eraseoldlocks())
            goto gotlock;
        error("Couldn't destroy old game.");
    }
    error("%s", "");

 gotlock:
    /* Binary: creat() opens in text mode on Windows, which turns a 0x0A
       byte of the pid into 0x0D 0x0A, and the checkpoint's pid check
       then ends the game as "a trickery". */
    fd = open(fq_lock, O_WRONLY | O_CREAT | O_TRUNC | O_BINARY, FCMASK);
    unlock_file(HLOCK);
    if (fd == -1)
        error("cannot creat lock file (%s).", fq_lock);
    if (write(fd, (genericptr_t) &svh.hackpid, sizeof svh.hackpid)
        != sizeof svh.hackpid)
        error("cannot write lock (%s)", fq_lock);
    if (close(fd) == -1)
        error("cannot close lock (%s)", fq_lock);
    return 1;
}

/* --- the rest of the port interface windmain.c provides ---------------- */

/* As the playground's sysconf allows on Unix (WIZARDS empty, EXPLORERS
   everyone): no wizard mode, explore mode for anyone. */
boolean
authorize_wizard_mode(void)
{
    return FALSE;
}

boolean
authorize_explore_mode(void)
{
    return TRUE;
}

boolean
file_newer(const char *a_path, const char *b_path)
{
    struct stat a_sb, b_sb;

    if (stat(a_path, &a_sb))
        return FALSE;
    if (stat(b_path, &b_sb))
        return TRUE;
    return difftime(a_sb.st_mtime, b_sb.st_mtime) > 0;
}

#ifdef PORT_HELP
void
port_help(void)
{
    display_file(PORT_HELP, TRUE);
}
#endif

/* windmain.c's terminal hooks: there is no console in this app. */
void
nethack_enter_consoletty(void)
{
}

void
consoletty_open(int mode UNUSED)
{
}

void
consoletty_exit(void)
{
}
