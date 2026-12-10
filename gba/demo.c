/* Playable 1-1 demo: Mario (gba/player.c) on the course's collision masks (collide.c), drawn
 * with his state sprites (sprites.c) over the streamed scenery (scenery.c).
 *
 * Controls: D-pad Left/Right walk, A or D-pad Up jump (the original's Up/A/S/D), D-pad Down
 * (Down: crouch, ground pound, dive branch), B = the original's Z key, R = spin (X).
 * The engine runs on every other VBlank (about 29.9 ticks a second; the original runs at 32):
 * a stopgap until the timing decision in docs/port/README.md section 9.1.
 */
#include "gba.h"
#include "demo.h"
#include "scenery.h"
#include "sprites.h"
#include "collide.h"
#include "player.h"

static Player pl EWRAM_BSS;
static Rng rng;
static World world;

/* Debug block in EWRAM, read with tools/gba/retrorun.py mem:<address of demo_dbg>:16:
 *  0 ticks, 1-2 Char._x/_y (twips), 3-4 layer _x/_y (twips), 5 hit tests, 6 hits,
 *  7-8 last tested point x/y (1/20 px), 9 air, 10 state sprite, 11 its frame,
 *  12 CPU cycles the last engine tick took, 13 cycles of the scenery and sprite update after it
 *  (a video frame is 280,896 cycles), 14 ticks that took more than 2 frames,
 *  15 WAITCNT in use */
volatile s32 demo_dbg[16] EWRAM_BSS;
u16 demo_waitcnt;

static int hit_cb(const World *w, int kind, double x, double y)
{
    int h = collide_hit(kind, x, y);
    (void)w;
    demo_dbg[5]++;
    demo_dbg[6] += h != 0;
    demo_dbg[7] = (s32)(x * 20);
    demo_dbg[8] = (s32)(y * 20);
    return h;
}

static inline s32 floor_d(double v)
{
    s32 i = (s32)v;
    return (v < 0 && (double)i != v) ? i - 1 : i;
}

/* 1-1's two CameraOffsetTriggers (sprite 2307), as in tools/gba/host/refrun.c: a 100 x 100
 * box scaled by the placement; while Mario's body box overlaps it, the camera's X offset eases
 * towards -50 (speed 10), and back to 0 when he leaves. */
typedef struct {
    double x, y, sx, sy, amount, speed, count;
} CamTrigger;

static CamTrigger trig[2] = {
    {598.95, 113, 168, 220, -50, 10, 0},
    {0.05, 173, 100, 100, -50, 10, 0},
};
static double cam_x_var;

static void triggers_run(Player *p)
{
    double bx0 = 0, by0 = 0, bx1 = 0, by1 = 0;
    int i, have = player_body_box(p, &bx0, &by0, &bx1, &by1);
    for (i = 0; i < 2; i++) {
        CamTrigger *g = &trig[i];
        double lx = player_layer_x(p), ly = player_layer_y(p);
        double x0 = lx + g->x - 50 * g->sx / 100, x1 = lx + g->x + 50 * g->sx / 100;
        double y0 = ly + g->y - 50 * g->sy / 100, y1 = ly + g->y + 50 * g->sy / 100;
        int on = have && bx0 <= x1 && x0 <= bx1 && by0 <= y1 && y0 <= by1;
        double last = g->count, mag = g->amount < 0 ? -g->amount : g->amount;
        if (on)
            g->count += (mag - g->count) / g->speed;
        else
            g->count -= g->count / g->speed;
        cam_x_var -= g->count - last;          /* amount < 0 */
        p->cam_ychange = 50;
        p->cam_xchange = cam_x_var;
    }
}

/* Timers 2 and 3 cascaded: a free-running count of CPU cycles (debug block 12-13). */
#define REG_TM2CNT_L REG16(0x04000108)
#define REG_TM2CNT_H REG16(0x0400010A)
#define REG_TM3CNT_L REG16(0x0400010C)
#define REG_TM3CNT_H REG16(0x0400010E)

static u32 cycles(void)
{
    u16 hi = REG_TM3CNT_L, lo = REG_TM2CNT_L, hi2 = REG_TM3CNT_L;
    if (hi != hi2)
        lo = REG_TM2CNT_L, hi = hi2;
    return (u32)hi << 16 | lo;
}

static unsigned read_keys(void)
{
    u16 k = (u16)~REG_KEYINPUT;
    unsigned p = 0;
    if (k & KEY_LEFT)
        p |= PKEY_LEFT;
    if (k & KEY_RIGHT)
        p |= PKEY_RIGHT;
    if (k & (KEY_A | KEY_UP))
        p |= PKEY_UP;
    if (k & KEY_DOWN)
        p |= PKEY_DOWN;
    if (k & KEY_B)
        p |= PKEY_Z;
    if (k & KEY_R)
        p |= PKEY_SPIN;
    return p;
}

/* The view. The original's camera puts the stage centre (225, 150) at level point
 * (-layer x, -layer y) and eases it towards Mario, with a lead in the direction he runs.
 * Horizontally the GBA view is centred on that stage centre moved towards Mario by part of his
 * offset from it, which scales the offset to the narrower screen (120/225): he sits at the
 * same place relative to the screen as in the original, with the original's easing and lead. */
/*
 * Vertically the GBA view doesn't follow the original: with a 160 px screen, a camera that
 * follows Mario up a basic jump (about 60 px) loses sight of the ground. So, as in Super Mario
 * World and the Super Mario Advance games, the view holds still while Mario is in the air and
 * only moves when he:
 *  - stands on ground: it eases (a quarter of the way each tick, at most 6 px) until his feet
 *    are at FOOT_Y, so landing on higher or lower ground moves it;
 *  - rises so far that his head would pass TOP_Y (double and triple jumps, springs);
 *  - falls below BOTTOM_Y (off a ledge, into a pit).
 * The view never leaves the area the original's own camera shows (its 300 px tall stage),
 * so level edges the original keeps hidden stay hidden. Owner's decision; the engine's camera,
 * which hit tests depend on, still runs unchanged underneath. (docs/port/README.md, 9.2)
 */
#define FOOT_Y   116                  /* screen row of Mario's feet when standing */
#define TOP_Y    50                   /* feet row above which the view moves up (head near 16) */
#define BOTTOM_Y 136                  /* feet row below which the view moves down */

static s32 view_y;                    /* level y at the screen centre */
static int view_set;

static s32 vertical_view(void)
{
    s32 feet = floor_d(player_y(&pl));
    s32 cy0 = floor_d(-player_layer_y(&pl)), want;
    if (!view_set) {
        view_y = feet - (FOOT_Y - 80);
        view_set = 1;
    }
    if (!pl.air) {
        s32 d = (feet - (FOOT_Y - 80)) - view_y, step = d / 4;
        if (step == 0)
            step = d > 0 ? 1 : d < 0 ? -1 : 0;
        if (step > 6)
            step = 6;
        if (step < -6)
            step = -6;
        view_y += step;
    }
    want = feet - (TOP_Y - 80);          /* rising past the top margin */
    if (view_y > want)
        view_y = want;
    want = feet - (BOTTOM_Y - 80);       /* falling past the bottom margin */
    if (view_y < want)
        view_y = want;
    if (view_y < cy0 - 70)               /* stay inside the original's view (150 - 80) */
        view_y = cy0 - 70;
    if (view_y > cy0 + 70)
        view_y = cy0 + 70;
    return view_y;
}

static void camera_and_draw(void)
{
    double cx0 = -player_layer_x(&pl);
    double offx = player_x(&pl) - cx0;
    s32 cam_x = floor_d(cx0 + offx * (1.0 - 120.0 / 225.0));
    s32 cam_y = vertical_view();
    s32 sx = 120 + floor_d(player_x(&pl)) - cam_x, sy = 80 + floor_d(player_y(&pl)) - cam_y;
    scenery_update(cam_x, cam_y);
    if (!sprites_show(player_anim_sprite(&pl), player_anim_frame(&pl), sx, sy, player_facing(&pl) < 0))
        sprites_hide();
}

void demo_init(const u8 *spr, const u8 *col)
{
    sprites_init(spr);
    collide_init(col);
    world.hit = hit_cb;
    world.ctx = 0;
    rng.seed = 12345;
    /* StartChar("1-1", 0, 0, ...): Char at (0, 0) facing with _root.CharXscale = 100 */
    player_init(&pl, 0, 0, 100, &rng);
    camera_and_draw();
}

void demo_run(void)
{
    u32 tick = 0, shown = vblank_count;
    REG_TM3CNT_H = 0;
    REG_TM2CNT_H = 0;
    REG_TM3CNT_L = 0;
    REG_TM2CNT_L = 0;
    REG_TM3CNT_H = 0x0084;            /* enable, cascade */
    REG_TM2CNT_H = 0x0080;            /* enable, 1 cycle */
#ifdef PROFILE
    profile_start();
#endif
    for (;;) {
        unsigned keys = read_keys();
        u32 c0 = cycles(), c1, c2;
        player_pre(&pl, keys, &world);
        if (tick >= 2)
            triggers_run(&pl);
        player_engine(&pl, keys, &world);
        c1 = cycles();
        camera_and_draw();
        c2 = cycles();
        demo_dbg[12] = (s32)(c1 - c0);      /* engine cycles (a frame is 280,896) */
        demo_dbg[13] = (s32)(c2 - c1);      /* scenery and sprite update cycles */
        demo_dbg[0] = (s32)++tick;
        demo_dbg[1] = pl.char_tx;
        demo_dbg[2] = pl.char_ty;
        demo_dbg[3] = pl.lay_tx;
        demo_dbg[4] = pl.lay_ty;
        demo_dbg[9] = pl.air;
        demo_dbg[15] = demo_waitcnt;
        demo_dbg[10] = player_anim_sprite(&pl);
        demo_dbg[11] = player_anim_frame(&pl);
        /* Show the tick 2 frames after the last one; a tick that takes longer than that
         * is shown at the next VBlank (debug block 14 counts those). */
        do
            vblank_intr_wait();
        while (vblank_count - shown < 2);
        scenery_present();
        sprites_present();
        if (vblank_count - shown > 2)
            demo_dbg[14]++;
        shown = vblank_count;
    }
}
