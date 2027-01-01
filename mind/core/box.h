#ifndef MIND_BOX_H
#define MIND_BOX_H

/* Call once, single-threaded, with anonymous pipes on stdin and stdout.
 * On failure the caller must immediately _exit. Setup is irreversible.
 * After success use read(0, ...), write(1, ...) and _exit only. */
int box_enter(void);

#endif
