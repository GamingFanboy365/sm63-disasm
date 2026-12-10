#ifndef SM63_DEMO_H
#define SM63_DEMO_H
#include "gba.h"

extern u16 demo_waitcnt;          /* WAITCNT chosen by main.c's cart timing test */

void demo_init(const u8 *sprites, const u8 *collision);
void demo_run(void);              /* never returns */

#endif
