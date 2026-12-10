/* SM63 player movement engine (Mario), ported from the decompiled ActionScript.
 *
 * Sources (all line numbers refer to these files):
 *   src/as/frame_4/DoAction.as     _root.UnpausedCharEngine (the engine, steps A-Y)
 *   src/as/frame_4/DoAction_2.as   _root.CharRotationCode (slope tilt)
 *   src/as/frame_4/DoAction_3.as   _root.FallSquish
 *   src/as/frame_3/DoAction.as     StartChar (initial values), CharCode (hitbox, camera)
 *   src/as/frame_2/DoAction_2.as   groundFriction, MoveAllPlats
 *   src/as/DefineSprite_<id>/      the state child sprites placed on charClip (sprite 1732)
 * The written analysis is docs/engine/player.md; the port spec is docs/port/README.md.
 *
 * Portable C99, freestanding: no libc, no libm, no allocation. Gameplay state is in doubles, as
 * in AS2, so the port can be diffed against the reference logs (tools/research/refruns).
 *
 * Coordinates. The original never moves a camera: it moves every course layer and the player
 * together (MoveAllPlats). This port keeps that model so that the twip truncation of every
 * _x/_y write (docs/port/README.md section 4) happens on the same numbers as in the original:
 *   char_tx/char_ty   Char._x/_y in Course coordinates, in twips (1/20 px)
 *   lay_tx/lay_ty     the course layers' _x/_y (Platforms._x/_y; all layers move together)
 * The level ("local") position, which renderers and the reference logs use, is
 *   x = Char._x - Platforms._x,  y = Char._y - Platforms._y      (player_x(), player_y())
 * The screen position of local point (x, y) is (225 + lay_x + x, 150 + lay_y + y) on the
 * 450 x 300 stage (coursescale 100).
 *
 * One call of player_step() is one original frame (1/32 s). Inside a frame the original runs
 * the state child sprite's handler and timeline first, then the engine (player.md section 2.3);
 * player_pre() and player_engine() expose the two halves for test harnesses.
 */
#ifndef SM63_PLAYER_H
#define SM63_PLAYER_H

#include <stdint.h>

/* Keys (the game's KeyUP/KeyDOWN/... wrappers, src/as/frame_2/DoAction_2.as:102-283). */
enum {
    PKEY_LEFT = 1 << 0,
    PKEY_RIGHT = 1 << 1,
    PKEY_UP = 1 << 2,    /* KeyUP: jump (Up, A, S, D) */
    PKEY_DOWN = 1 << 3,  /* KeyDOWN: dive / slide */
    PKEY_Z = 1 << 4,     /* KeyZ: ground pound */
    PKEY_SPACE = 1 << 5, /* KeySPACE: FLUDD (no FLUDD in this port yet) */
    PKEY_SPIN = 1 << 6,  /* KeySPIN: spin */
    PKEY_X = 1 << 7,     /* KeyX (unused by the engine) */
    PKEY_SHIFT = 1 << 8  /* KeySHIFT: change nozzle (no FLUDD yet) */
};

/* Collision layers, numbered as in the SM6C mask file (tools/gba/mkcollide.py). */
enum {
    HIT_PLATFORMS = 0,
    HIT_BPLATFORMS = 1,
    HIT_WATER = 2,
    HIT_LAVA = 3,
    HIT_ICE = 4,
    HIT_PUDDLE = 5,
    HIT_EDGE = 6,
    HIT_CAMEDGE = 7
};

/* MovieClip.hitTest(x, y, true) against a whole course layer, (x, y) in level (local)
 * coordinates. Return nonzero if solid. Kinds the platform does not have return 0. */
typedef struct World World;
struct World {
    int (*hit)(const World *w, int kind, double x, double y);
    const void *ctx;
};

static inline int world_hit(const World *w, int kind, double x, double y)
{
    return w->hit(w, kind, x, y);
}

/* The shared Park-Miller generator of the deterministic reference build
 * (tools/research/refruns/detbuild.py): seed = seed * 16807 % 2147483647,
 * random(n) = floor(seed / 2147483647 * n). */
typedef struct {
    uint32_t seed;
} Rng;
int rng_random(Rng *r, int n);

/* Char.attackFrame. AF_EMPTY is "". The names are the charClip (sprite 1732) labels. */
typedef enum {
    AF_EMPTY, AF_DIVE, AF_DIVEFLIP, AF_BACKFLIP, AF_FRONTFLIP, AF_SPIN, AF_STAR, AF_NEWSTAR,
    AF_HURT1, AF_HURT2, AF_HURT3, AF_LAND, AF_EJUMP, AF_SLEEP, AF_RUN, AF_GROUND, AF_LAVA,
    AF_SLINGSTAR, AF_SHELL, AF_FLYING, AF_SIGN, AF_TALK, AF_BOSSCINEMA, AF_DOOR, AF_FRONTDOOR,
    AF_FARDOOR, AF_WARPPIPE, AF_BIGDOOR, AF_PAINTING, AF_SQUISH, AF_GRABBED, AF_DIVESPIN,
    AF_JUMPSPIN, AF_ITEM, AF_KEY, AF_UNLOCKDOOR, AF_EXITPAINTING, AF_FALL, AF_DROWN, AF_FAINT,
    AF_RESPAWN, AF_NONE, /* "none" */
    AF_PAUSE,            /* "Pause": tested by the engine, has no label */
    AF_COUNT
} AttackFrame;
const char *player_attack_name(int af);

/* charClip.frame, the state child sprite, with the variables its scripts use. */
typedef struct {
    int sprite;      /* character id (e.g. 1093 stand/walk, 1103 Dive, 1478 Run); 0 none */
    int place;       /* charClip frame that placed this instance (identity across gotos) */
    int frame;       /* _currentframe, 1-based */
    int nframes;
    uint8_t playing;
    uint8_t handler; /* which onEnterFrame is installed (internal) */
    int8_t air;      /* sprite 1103's own `air`: -1 undefined, 0 false, 1 true */
    uint8_t flying;
    double v_frame, v_oldframe, v_count, v_count2;   /* the sprite's `frame`, `count`, ... */
    double rotation, rotspeed, rot, rot2, groundrot; /* sprite 1103 */
    double rot_prop;                                 /* the child's own _rotation */
    /* Grandchild inside sprite 1093's Idle (81: sprite 1075) / Idle2 (82: sprite 1092). */
    int sub_sprite, sub_frame, sub_nframes;
    uint8_t sub_playing;
    double sub_count;
} ChildClip;

typedef struct {
    /* ---- Char clip ---- */
    int32_t char_tx, char_ty; /* Char._x/_y, Course coordinates, twips */
    int32_t lay_tx, lay_ty;   /* course layers' _x/_y, twips */
    int32_t rlay_tx, rlay_ty; /* layer position at the last drawn frame (hitTest sees this) */
    double xscale;            /* Char._xscale: -100 facing right, +100 facing left */
    double yscale;            /* Char._yscale (crush squash; crush is stubbed, stays 100) */
    double rotation_prop;     /* Char._rotation (body tilt), degrees */
    double frame_alpha;       /* charClip.frame._alpha (blink) */

    /* ---- Char variables (StartChar, player.md section 3.1) ---- */
    double xspeed, yspeed;
    uint8_t air, water, ice, puddle, attack, lockon, squish, swimup, fallingsfx, icedive;
    uint8_t can_change_fludd, change_fludd, hitwall;
    int attack_frame;         /* AttackFrame */
    int frame;                /* Char.frame: 1 stand, 2 walk, 3 rise, 4 fall, 5 "swim1", 6 "swim2" */
    double tall, wide;
    double blink, stun_time;
    double doublejump, doublejumpcount;
    int runtap;               /* 0 "", 1 "R", 2 "L", 3 "Right", 4 "Left" */
    double runcount;
    int spincount;            /* 0, 'R', 'L' */
    double spinattackcounter, spinattackcount;
    double divewaitcount, fallcount, hurtfallcount, fallingyspeed, landtime;
    double swimupcount, underwatercount, abovewatercount;
    double rotation, groundrot, speedslide; /* CharRotationCode scratch (Char vars) */

    /* ---- _root globals the engine uses ---- */
    uint8_t controll, playpause, pause_game, metal, invincible, invisible, wingcap;
    double jump_press;        /* _root.JumpPress (starts as false = 0) */
    uint8_t last_jump_press;
    double jumpspeed, gravity;
    double char_hp, water_hp, power, water_amount;
    double power_timer, anti_squish, dive_rot;
    /* Camera (CharCode, src/as/frame_3/DoAction.as:314-436). Level objects such as the
     * CameraOffsetTrigger (sprite 2307) write cam_ychange/cam_xchange before the engine. */
    double cam_ychange, cam_xchange, camspeed, max_camspeed;
    double camera_zoom, camera_zoom2, coursescale, coursescale2, maxzoomin, maxzoomout;
    double course_scale_now;  /* Course._xscale as set at the start of CharCode */

    /* ---- charClip (sprite 1732) ---- */
    int cf;                   /* charClip._currentframe, 1..94 (frame labels: data/frame_labels.csv) */
    double clip_speed;        /* charClip.speed (spin) */
    ChildClip child;          /* charClip.frame */
    int pending_cf;           /* charClip goto made by the engine; scripts run after CharCode */
    unsigned child_gen;       /* times the state child was recreated (0 = the one from init) */

    Rng *rng;
    unsigned keys;            /* keys seen by the engine this frame */
    double hit_sx, hit_sy;    /* stage point of the hitTest in progress (for World callbacks
                                 that emulate Flash's screen-pixel grid) */
    uint8_t drawn;            /* Course has been drawn at nonzero scale (hitTest sees nothing
                                 before that) */
} Player;

/* StartChar for Mario at level position (x, y) with the layers at (0, 0) (all course
 * layers attached at the same place). facing: _root.CharXscale (+100 left, -100 right). */
void player_init(Player *p, double x, double y, double facing, Rng *rng);

/* One frame: state child phase, then CharCode (engine + camera), then the frame scripts the
 * engine's charClip.gotoAndStop reached. */
void player_step(Player *p, unsigned keys, const World *w);

/* The two halves of player_step, for harnesses that need to observe the state between them
 * (the reference probe logs there). player_pre runs the state child sprite's timeline and
 * onEnterFrame; player_engine runs CharCode and the deferred frame scripts. */
void player_pre(Player *p, unsigned keys, const World *w);
void player_engine(Player *p, unsigned keys, const World *w);

/* Renderer / log accessors. */
double player_x(const Player *p);       /* Char._x - Platforms._x */
double player_y(const Player *p);
double player_char_x(const Player *p);  /* Char._x (Course coordinates) */
double player_char_y(const Player *p);
double player_layer_x(const Player *p); /* Platforms._x */
double player_layer_y(const Player *p);
/* Bounding box of charClip.body in Course coordinates (what object scripts hitTest against,
 * e.g. CameraOffsetTrigger). Returns 0 if the current charClip frame has no body clip. */
int player_body_box(const Player *p, double *xmin, double *ymin, double *xmax, double *ymax);

/* What a renderer draws, all read-only views of the state above:
 *   facing        sign of Char._xscale: -1 faces right, +1 faces left (art faces left)
 *   rotation      Char._rotation in degrees (body tilt on slopes, in flips)
 *   cf            charClip._currentframe (sprite 1732)
 *   anim_sprite   the state child sprite shown on that frame (charClip.frame), e.g. 1093
 *                 stand/walk, 1103 Dive, 1118 frontflip, 1478 Run; 0 if the frame has none
 *   anim_frame    that child's _currentframe (1-based)
 *   anim_rotation the child's own _rotation (sprite 1103 tilts itself; 0 for most)
 *   anim_sub_*    grandchild inside 1093's Idle/Idle2 frames (1075 / 1092), 0 if none */
static inline int player_facing(const Player *p) { return p->xscale < 0 ? -1 : 1; }
static inline double player_rotation(const Player *p) { return p->rotation_prop; }
static inline int player_cf(const Player *p) { return p->cf; }
static inline int player_anim_sprite(const Player *p) { return p->child.sprite; }
static inline int player_anim_frame(const Player *p) { return p->child.frame; }
static inline double player_anim_rotation(const Player *p) { return p->child.rot_prop; }
static inline int player_anim_sub_sprite(const Player *p) { return p->child.sub_sprite; }
static inline int player_anim_sub_frame(const Player *p) { return p->child.sub_frame; }

#endif
