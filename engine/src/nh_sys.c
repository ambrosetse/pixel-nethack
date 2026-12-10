/* The terminal hooks NetHack's Unix code expects from sys/share/unixtty.c
 * and ioctl.c. Those files drive a real terminal (termios, curses); a Godot
 * app has none, so these are no-ops, except error(), which reports and ends
 * the session like the original.
 */

#include "hack.h"

void
gettty(void)
{
}

void
settty(const char *s)
{
    if (s)
        raw_print(s);
}

void
setftty(void)
{
}

void
intron(void)
{
}

void
introff(void)
{
}

void
getioctls(void)
{
}

void
setioctls(void)
{
}

int
dosuspend(void)
{
    return 0;
}

#ifdef __linux__
void
check_linux_console(void)
{
}

void
init_linux_cons(void)
{
}
#endif

ATTRNORETURN void
error(const char *s, ...)
{
    char buf[BUFSZ];
    va_list ap;

    va_start(ap, s);
    (void) vsnprintf(buf, sizeof buf, s, ap);
    va_end(ap);
    raw_print(buf);
    exit(EXIT_FAILURE); /* pnh_exit: ends the session, not the app */
}

unsigned long nh_os_random_seed(void);

/* NETHACK_SEED, a number, fixes the game's random seed, so a test can play
 * the same level and the same events every run; unset, the seed is the
 * system's, as in NetHack. */
unsigned long
sys_random_seed(void)
{
    const char *fixed = getenv("NETHACK_SEED");
    char *end;
    unsigned long seed;

    if (fixed && *fixed) {
        seed = strtoul(fixed, &end, 10);
        if (*end == '\0')
            return seed;
    }
    return nh_os_random_seed();
}
