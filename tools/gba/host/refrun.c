/* Host harness for gba/player.c: replays a reference-run spec (tools/research/refruns/specs)
 * against a collision mask (tools/gba/mkcollide.py) and prints the same REF log lines as the
 * Flash probe (tools/research/refruns/mkref.py), so compare.py can diff them.
 *
 * usage: refrun [options] <mask.col> <spec.json>
 *   -g          emulate Flash Player's screen-pixel grid: answer each hitTest from the mask pixel
 *               nearest to the 450x300 stage pixel the point falls in (the stage pixel grid
 *               moves with the camera's sub-pixel layer offset); default: mask pixel of the point
 *   -n          no CameraOffsetTrigger emulation (camera then follows CharCode alone)
 *   -s          also print a state line per tick (debugging)
 *   -a          also log the warm-up ticks (negative t)
 *
 * Timing (mkref.py): tick k of the probe is the k-th frame after StartChar; t = k - warmup.
 * In each tick the probe's `refwatch` handler sets the keys for that tick and logs Mario,
 * then the engine runs (_root.onEnterFrame is last). State child clips created after the
 * probe (every one after the first state change) run before refwatch, so they still see the
 * previous tick's keys and their effect is in the logged line.
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../../../gba/player.h"

/* ---------------- collision mask ---------------- */

typedef struct {
    int present;
    int32_t ox, oy; /* layer origin inside the image, twips */
    int w, h;
    uint32_t stride;
    const uint8_t *bits;
} Layer;

typedef struct {
    Layer layer[8];
    int grid;
    const Player *p;
} Ctx;

static uint8_t *read_file(const char *path, long *len)
{
    FILE *f = fopen(path, "rb");
    uint8_t *b;
    if (!f) {
        perror(path);
        exit(2);
    }
    fseek(f, 0, SEEK_END);
    *len = ftell(f);
    fseek(f, 0, SEEK_SET);
    b = malloc(*len + 1);
    if (fread(b, 1, *len, f) != (size_t)*len) {
        fprintf(stderr, "%s: short read\n", path);
        exit(2);
    }
    b[*len] = 0;
    fclose(f);
    return b;
}

static uint32_t le32(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }
static uint16_t le16(const uint8_t *p) { return (uint16_t)(p[0] | p[1] << 8); }

static void load_mask(Ctx *c, const char *path)
{
    long len, i;
    uint8_t *b = read_file(path, &len);
    int n;
    if (len < 8 || memcmp(b, "SM6C", 4) || le16(b + 4) != 1) {
        fprintf(stderr, "%s: not an SM6C v1 file\n", path);
        exit(2);
    }
    n = le16(b + 6);
    for (i = 0; i < n; i++) {
        const uint8_t *r = b + 8 + 24 * i;
        int k = r[0];
        Layer *L;
        if (k > 7)
            continue;
        L = &c->layer[k];
        L->present = 1;
        L->ox = (int32_t)le32(r + 4);
        L->oy = (int32_t)le32(r + 8);
        L->w = le16(r + 12);
        L->h = le16(r + 14);
        L->stride = le32(r + 16);
        L->bits = b + le32(r + 20);
    }
}

static int mask_hit(const World *w, int kind, double x, double y)
{
    const Ctx *c = w->ctx;
    const Layer *L;
    long px, py;
    if (kind < 0 || kind > 7 || !c->layer[kind].present)
        return 0;
    L = &c->layer[kind];
    if (c->grid) {
        /* Flash draws the layer at the stage pixel grid: the pixel containing the stage point
         * covers local [col - 225 - layer_x, +1). Use the mask pixel nearest to it. */
        double colx = floor(c->p->hit_sx), coly = floor(c->p->hit_sy);
        double lx = colx - 225 - c->p->rlay_tx / 20.0, ly = coly - 150 - c->p->rlay_ty / 20.0;
        px = (long)floor(lx + L->ox / 20.0 + 0.5);
        py = (long)floor(ly + L->oy / 20.0 + 0.5);
    } else {
        px = (long)floor(x + L->ox / 20.0);
        py = (long)floor(y + L->oy / 20.0);
    }
    if (px < 0 || py < 0 || px >= L->w || py >= L->h)
        return 0;
    return (L->bits[py * L->stride + (px >> 3)] >> (px & 7)) & 1;
}

/* ---------------- spec ---------------- */

typedef struct {
    char name[64], course[32], player[16];
    long seed, warmup, world;
    int nseg;
    long seg_end[512];
    unsigned seg_keys[512];
    char seg_letters[512][12];
    long total;
} Spec;

static const char *json_find(const char *js, const char *key)
{
    char pat[64];
    const char *p;
    snprintf(pat, sizeof pat, "\"%s\"", key);
    p = strstr(js, pat);
    if (!p)
        return 0;
    p = strchr(p + strlen(pat), ':');
    if (!p)
        return 0;
    p++;
    while (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r')
        p++;
    return p;
}

static void json_str(const char *js, const char *key, char *out, size_t n)
{
    const char *p = json_find(js, key);
    size_t i = 0;
    out[0] = 0;
    if (!p || *p != '"')
        return;
    p++;
    while (*p && *p != '"' && i + 1 < n)
        out[i++] = *p++;
    out[i] = 0;
}

static long json_num(const char *js, const char *key, long def)
{
    const char *p = json_find(js, key);
    return p ? strtol(p, 0, 10) : def;
}

static void load_spec(Spec *s, const char *path)
{
    long len;
    char *js = (char *)read_file(path, &len), *keys;
    const char *p;
    memset(s, 0, sizeof *s);
    json_str(js, "name", s->name, sizeof s->name);
    json_str(js, "course", s->course, sizeof s->course);
    json_str(js, "player", s->player, sizeof s->player);
    s->seed = json_num(js, "seed", 12345);
    s->warmup = json_num(js, "warmup", 60);
    s->world = json_num(js, "world", 8);
    p = json_find(js, "keys");
    if (!p || *p != '"') {
        fprintf(stderr, "%s: no keys\n", path);
        exit(2);
    }
    keys = malloc(strlen(p) + 1);
    strcpy(keys, p + 1);
    *strchr(keys, '"') = 0;
    for (p = strtok(keys, " "); p; p = strtok(0, " ")) {
        char *colon;
        long n = strtol(p, &colon, 10);
        unsigned k = 0;
        const char *q;
        if (*colon != ':' || s->nseg >= 512) {
            fprintf(stderr, "bad key token %s\n", p);
            exit(2);
        }
        for (q = colon + 1; *q; q++) {
            switch (*q) {
            case 'L': k |= PKEY_LEFT; break;
            case 'R': k |= PKEY_RIGHT; break;
            case 'U': k |= PKEY_UP; break;
            case 'D': k |= PKEY_DOWN; break;
            case 'Z': k |= PKEY_Z; break;
            case 'P': k |= PKEY_SPACE; break;
            case 'N': k |= PKEY_SPIN; break;
            case 'X': k |= PKEY_X; break;
            case 'H': k |= PKEY_SHIFT; break;
            default: fprintf(stderr, "bad key letter %c\n", *q); exit(2);
            }
        }
        s->total += n;
        s->seg_end[s->nseg] = s->total;
        s->seg_keys[s->nseg] = k;
        snprintf(s->seg_letters[s->nseg], sizeof s->seg_letters[0], "%s", colon + 1);
        s->nseg++;
    }
}

/* ---------------- AS2 Number to String ---------------- */

static void as_num(double v, char *out)
{
    char tmp[40], dig[20];
    int e, nd = 0, i, o = 0;
    const char *p;
    if (v != v) {
        strcpy(out, "NaN");
        return;
    }
    if (isinf(v)) {
        strcpy(out, v > 0 ? "Infinity" : "-Infinity");
        return;
    }
    if (v == 0) {
        strcpy(out, "0");
        return;
    }
    snprintf(tmp, sizeof tmp, "%.14e", v);
    p = tmp;
    if (*p == '-')
        out[o++] = *p++;
    for (; *p && *p != 'e'; p++)
        if (*p >= '0' && *p <= '9')
            dig[nd++] = *p;
    e = atoi(p + 1);
    while (nd > 1 && dig[nd - 1] == '0')
        nd--;
    if (e < -5 || e >= 15) {
        out[o++] = dig[0];
        if (nd > 1) {
            out[o++] = '.';
            for (i = 1; i < nd; i++)
                out[o++] = dig[i];
        }
        o += sprintf(out + o, "e%c%d", e < 0 ? '-' : '+', e < 0 ? -e : e);
        return;
    }
    if (e < 0) {
        out[o++] = '0';
        out[o++] = '.';
        for (i = 0; i < -e - 1; i++)
            out[o++] = '0';
        for (i = 0; i < nd; i++)
            out[o++] = dig[i];
    } else {
        for (i = 0; i <= e; i++)
            out[o++] = i < nd ? dig[i] : '0';
        if (nd > e + 1) {
            out[o++] = '.';
            for (i = e + 1; i < nd; i++)
                out[o++] = dig[i];
        }
    }
    out[o] = 0;
}

/* ---------------- CameraOffsetTrigger (sprite 2307) ----------------
 * Level objects, not the player, but they set the camera offsets the player's camera code
 * reads every frame, so the twip rounding of Mario's position depends on them. 1-1 places two
 * on BackGFX frame 3 (data/level_objects.csv); BackGFX reaches frame 3 on the second frame
 * after StartChar, so they exist from tick 1 and their handlers run from tick 2. Each one:
 *   Trigger = this.hitTest(_root.Course.Char.charClip.body)   (bounding boxes)
 *   count += (|amount| - count) / speed  if Trigger, else count -= count / speed
 *   Cam<t>changeVar += or -= the change of count
 *   _root.CamYchange = CamYchangeVar + 50; _root.CamXchange = CamXchangeVar
 * The shape (2306) is 100 x 100 px centred on the clip. */
typedef struct {
    double x, y, sx, sy, amount, speed, count;
    char t;
} CamTrigger;

static int ntrig;
static CamTrigger trig[8];
static double cam_x_var, cam_y_var;

static void triggers_init(const char *course)
{
    ntrig = 0;
    if (!strcmp(course, "1-1")) {
        /* x, y, xscale, yscale, t, amount, speed; amount is negated for t == "X" */
        CamTrigger a = {0.05, 173, 100, 100, -50, 10, 0, 'X'};
        CamTrigger b = {598.95, 113, 168, 220, -50, 10, 0, 'X'};
        trig[ntrig++] = b; /* the newer clip (higher depth) runs first; the order is immaterial */
        trig[ntrig++] = a;
    }
}

static void triggers_run(Player *p)
{
    int i, have;
    double bx0 = 0, by0 = 0, bx1 = 0, by1 = 0;
    have = player_body_box(p, &bx0, &by0, &bx1, &by1);
    for (i = 0; i < ntrig; i++) {
        CamTrigger *g = &trig[i];
        double lx = player_layer_x(p), ly = player_layer_y(p);
        double x0 = lx + g->x - 50 * g->sx / 100, x1 = lx + g->x + 50 * g->sx / 100;
        double y0 = ly + g->y - 50 * g->sy / 100, y1 = ly + g->y + 50 * g->sy / 100;
        int on = have && bx0 <= x1 && x0 <= bx1 && by0 <= y1 && y0 <= by1;
        double last = g->count, *var = g->t == 'X' ? &cam_x_var : &cam_y_var;
        if (on)
            g->count += (fabs(g->amount) - g->count) / g->speed;
        else
            g->count -= g->count / g->speed;
        if (g->amount > 0)
            *var += g->count - last;
        else if (g->amount < 0)
            *var -= g->count - last;
        p->cam_ychange = cam_y_var + 50;
        p->cam_xchange = cam_x_var;
    }
}

/* ---------------- main ---------------- */

static void log_line(const Player *p, long t, const char *letters)
{
    char x[40], y[40], xs[40], ys[40], dj[40], rot[40], hp[40];
    as_num(player_x(p), x);
    as_num(player_y(p), y);
    as_num(p->xspeed, xs);
    as_num(p->yspeed, ys);
    as_num(p->doublejump, dj);
    as_num(p->rotation_prop, rot);
    as_num(p->char_hp, hp);
    printf("REF t=%ld k=%s x=%s y=%s xs=%s ys=%s air=%s at=%s/%s dj=%s rot=%s hp=%s cf=%d\n", t, letters, x, y,
           xs, ys, p->air ? "true" : "false", p->attack ? "true" : "false", player_attack_name(p->attack_frame), dj,
           rot, hp, p->cf);
}

int main(int argc, char **argv)
{
    static Ctx ctx;
    static Spec spec;
    static Player pl;
    Rng rng;
    World w;
    int ai = 1, use_trig = 1, state = 0, all = 0;
    long tick, seg = 0;
    unsigned refk = 0;
    const char *letters = "";
    while (ai < argc && argv[ai][0] == '-') {
        if (!strcmp(argv[ai], "-g"))
            ctx.grid = 1;
        else if (!strcmp(argv[ai], "-n"))
            use_trig = 0;
        else if (!strcmp(argv[ai], "-s"))
            state = 1;
        else if (!strcmp(argv[ai], "-a"))
            all = 1; /* also log the warm-up ticks (negative t) */
        else {
            fprintf(stderr, "unknown option %s\n", argv[ai]);
            return 2;
        }
        ai++;
    }
    if (argc - ai != 2) {
        fprintf(stderr, "usage: refrun [-g] [-n] [-s] [-a] <mask.col> <spec.json>\n");
        return 2;
    }
    load_mask(&ctx, argv[ai]);
    load_spec(&spec, argv[ai + 1]);
    if (strcmp(spec.player, "Mario")) {
        fprintf(stderr, "only Mario is ported\n");
        return 2;
    }
    ctx.p = &pl;
    w.hit = mask_hit;
    w.ctx = &ctx;
    rng.seed = (uint32_t)spec.seed;
    if (use_trig)
        triggers_init(spec.course);
    /* StartChar("1-1",0,0,0,0,100,...): Char at (0, 0); _root.CharXscale is 100 at boot */
    player_init(&pl, 0, 0, 100, &rng);
    printf("REF begin name=%s course=%s player=%s seed=%ld ticks=%ld\n", spec.name, spec.course, spec.player,
           spec.seed, spec.total);
    printf("REFQ quality=MEDIUM stage=450x300 player=port-host%s\n", ctx.grid ? "-grid" : "");
    for (tick = 0; tick < spec.warmup + spec.total; tick++) {
        long t = tick - spec.warmup;
        unsigned newk = 0;
        const char *newl = "";
        int child_first = pl.child_gen != 0; /* state child newer than the probe clip */
        if (t >= 0) {
            while (t >= spec.seg_end[seg])
                seg++;
            newk = spec.seg_keys[seg];
            newl = spec.seg_letters[seg];
        }
        if (child_first)
            player_pre(&pl, refk, &w);
        refk = newk;
        letters = newl;
        if (t >= 0 || all)
            log_line(&pl, t, letters);
        if (t >= 0 && spec.world > 0 && t % spec.world == 0)
            printf("REFS t=%ld seed=%u\n", t, rng.seed); /* REFW's seed; no world hash here */
        if ((t >= 0 || all) && state)
            printf("  S cx=%.4f cy=%.4f lx=%.4f ly=%.4f camx=%.4f camy=%.4f child=%d/%d sub=%d/%d lockon=%d fc=%g seed=%u\n",
                   player_char_x(&pl), player_char_y(&pl), player_layer_x(&pl), player_layer_y(&pl), pl.cam_xchange,
                   pl.cam_ychange, pl.child.sprite, pl.child.frame, pl.child.sub_sprite, pl.child.sub_frame,
                   pl.lockon, pl.fallcount, rng.seed);
        if (!child_first)
            player_pre(&pl, refk, &w);
        if (tick >= 2)
            triggers_run(&pl);
        player_engine(&pl, refk, &w);
    }
    (void)letters;
    return 0;
}
