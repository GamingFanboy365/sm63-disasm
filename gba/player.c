/* SM63 player movement engine: see player.h for scope, sources and coordinates.
 *
 * Conventions in this file:
 *   - Each block names the ActionScript it ports, as file:line. Lines without a file are
 *     src/as/frame_4/DoAction.as (_root.UnpausedCharEngine).
 *   - AS2 semantics are kept where the game depends on them: Math.max/min return NaN when an
 *     argument is NaN, `undefined++` is NaN, comparisons with NaN are false, Math.round(x) is
 *     floor(x + 0.5), every _x/_y write truncates toward zero to a twip (1/20 px).
 *   - "STUB" marks a part of the original left out for now (FLUDD, water, lava, ice, puddle,
 *     crush, damage, power-up caps, sounds). The surrounding structure is kept so that the
 *     part can be filled in at that place.
 *
 * The trigonometry and square root below follow FreeBSD msun / fdlibm:
 *   Copyright (C) 1993 by Sun Microsystems, Inc. All rights reserved.
 *   Developed at SunSoft, a Sun Microsystems, Inc. business.
 *   Permission to use, copy, modify, and distribute this software is freely granted,
 *   provided that this notice is preserved.
 */
#include "player.h"

/* ======================================================================================
 * Numbers (no libm)
 * ====================================================================================== */

typedef union {
    double d;
    uint64_t u;
} dbits;

static uint32_t hi_word(double x) { dbits v; v.d = x; return (uint32_t)(v.u >> 32); }
static uint32_t lo_word(double x) { dbits v; v.d = x; return (uint32_t)v.u; }
static double from_words(uint32_t hi, uint32_t lo)
{
    dbits v;
    v.u = ((uint64_t)hi << 32) | lo;
    return v.d;
}

static double as_nan(void) { return from_words(0x7ff80000u, 0); }
static int is_nan(double x) { return x != x; }
static double m_fabs(double x) { return from_words(hi_word(x) & 0x7fffffffu, lo_word(x)); }

static double m_trunc(double x)
{
    dbits v;
    int e;
    v.d = x;
    e = (int)((v.u >> 52) & 0x7ff) - 1023;
    if (e >= 52)
        return x; /* integral, inf or NaN */
    if (e < 0) {
        v.u &= 0x8000000000000000ull;
        return v.d;
    }
    v.u &= ~((1ull << (52 - e)) - 1);
    return v.d;
}
static double m_floor(double x) { double t = m_trunc(x); return t > x ? t - 1.0 : t; }
static double m_ceil(double x) { double t = m_trunc(x); return t < x ? t + 1.0 : t; }
/* Math.round */
static double as_round(double x) { return m_floor(x + 0.5); }
/* Math.max / Math.min: NaN if either argument is NaN */
static double amax(double a, double b) { return (is_nan(a) || is_nan(b)) ? as_nan() : (a > b ? a : b); }
static double amin(double a, double b) { return (is_nan(a) || is_nan(b)) ? as_nan() : (a < b ? a : b); }

/* ---- sqrt: fdlibm e_sqrt.c (bitwise, correctly rounded) ---- */
static double m_sqrt(double x)
{
    const uint32_t sign = 0x80000000u;
    int32_t ix0, s0, q, m, t, i;
    uint32_t r, t1, s1, ix1, q1;
    ix0 = (int32_t)hi_word(x);
    ix1 = lo_word(x);
    if ((ix0 & 0x7ff00000) == 0x7ff00000)
        return x * x + x;
    if (ix0 <= 0) {
        if (((ix0 & ~(int32_t)sign) | (int32_t)ix1) == 0)
            return x;
        else if (ix0 < 0)
            return as_nan();
    }
    m = ix0 >> 20;
    if (m == 0) {
        while (ix0 == 0) {
            m -= 21;
            ix0 |= (int32_t)(ix1 >> 11);
            ix1 <<= 21;
        }
        for (i = 0; (ix0 & 0x00100000) == 0; i++)
            ix0 <<= 1;
        m -= i - 1;
        ix0 |= (int32_t)(ix1 >> (32 - i));
        ix1 <<= i;
    }
    m -= 1023;
    ix0 = (ix0 & 0x000fffff) | 0x00100000;
    if (m & 1) {
        ix0 += ix0 + (int32_t)((ix1 & sign) >> 31);
        ix1 += ix1;
    }
    m >>= 1;
    ix0 += ix0 + (int32_t)((ix1 & sign) >> 31);
    ix1 += ix1;
    q = s0 = 0;
    q1 = s1 = 0;
    r = 0x00200000;
    while (r != 0) {
        t = s0 + (int32_t)r;
        if (t <= ix0) {
            s0 = t + (int32_t)r;
            ix0 -= t;
            q += (int32_t)r;
        }
        ix0 += ix0 + (int32_t)((ix1 & sign) >> 31);
        ix1 += ix1;
        r >>= 1;
    }
    r = sign;
    while (r != 0) {
        t1 = s1 + r;
        t = s0;
        if ((t < ix0) || ((t == ix0) && (t1 <= ix1))) {
            s1 = t1 + r;
            if (((t1 & sign) == sign) && (s1 & sign) == 0)
                s0 += 1;
            ix0 -= t;
            if (ix1 < t1)
                ix0 -= 1;
            ix1 -= t1;
            q1 += r;
        }
        ix0 += ix0 + (int32_t)((ix1 & sign) >> 31);
        ix1 += ix1;
        r >>= 1;
    }
    if ((ix0 | (int32_t)ix1) != 0) { /* round to nearest */
        if (q1 == 0xffffffffu) {
            q1 = 0;
            q += 1;
        } else
            q1 += (q1 & 1);
    }
    ix0 = (q >> 1) + 0x3fe00000;
    ix1 = q1 >> 1;
    if ((q & 1) == 1)
        ix1 |= sign;
    ix0 += (m << 20);
    return from_words((uint32_t)ix0, ix1);
}

/* ---- sin / cos: fdlibm k_sin.c, k_cos.c, medium-range e_rem_pio2.c ---- */
static double k_sin(double x, double y, int iy)
{
    const double S1 = -1.66666666666666324348e-01, S2 = 8.33333333332248946124e-03,
                 S3 = -1.98412698298579493134e-04, S4 = 2.75573137070700676789e-06,
                 S5 = -2.50507602534068634195e-08, S6 = 1.58969099521155010221e-10;
    double z, r, v;
    if ((hi_word(x) & 0x7fffffffu) < 0x3e400000u)
        return x;
    z = x * x;
    v = z * x;
    r = S2 + z * (S3 + z * (S4 + z * (S5 + z * S6)));
    if (iy == 0)
        return x + v * (S1 + z * r);
    return x - ((z * (0.5 * y - v * r) - y) - v * S1);
}

static double k_cos(double x, double y)
{
    const double C1 = 4.16666666666666019037e-02, C2 = -1.38888888888741095749e-03,
                 C3 = 2.48015872894767294178e-05, C4 = -2.75573143513906633035e-07,
                 C5 = 2.08757232129817482790e-09, C6 = -1.13596475577881948265e-11;
    double a, hz, z, r, qx;
    uint32_t ix = hi_word(x) & 0x7fffffffu;
    if (ix < 0x3e400000u)
        return 1.0;
    z = x * x;
    r = z * (C1 + z * (C2 + z * (C3 + z * (C4 + z * (C5 + z * C6)))));
    if (ix < 0x3FD33333u)
        return 1.0 - (0.5 * z - (z * r - x * y));
    if (ix > 0x3fe90000u)
        qx = 0.28125;
    else
        qx = from_words(ix - 0x00200000u, 0);
    hz = 0.5 * z - qx;
    a = 1.0 - qx;
    return a - (hz - (z * r - x * y));
}

/* x = n*pi/2 + y[0] + y[1]; valid for |x| < 2^19*pi/2, which covers every angle here. */
static int rem_pio2(double x, double *y)
{
    const double invpio2 = 6.36619772367581382433e-01, pio2_1 = 1.57079632673412561417e+00,
                 pio2_1t = 6.07710050650619224932e-11, pio2_2 = 6.07710050630396597660e-11,
                 pio2_2t = 2.02226624879595063154e-21, pio2_3 = 2.02226624871116645580e-21,
                 pio2_3t = 8.47842766036889956997e-32;
    double t = m_fabs(x), fn, r, w;
    int n, i, j;
    n = (int)(t * invpio2 + 0.5);
    fn = (double)n;
    r = t - fn * pio2_1;
    w = fn * pio2_1t;
    j = (int)((hi_word(t) >> 20) & 0x7ff);
    y[0] = r - w;
    i = j - (int)((hi_word(y[0]) >> 20) & 0x7ff);
    if (i > 16) {
        t = r;
        w = fn * pio2_2;
        r = t - w;
        w = fn * pio2_2t - ((t - r) - w);
        y[0] = r - w;
        i = j - (int)((hi_word(y[0]) >> 20) & 0x7ff);
        if (i > 49) {
            t = r;
            w = fn * pio2_3;
            r = t - w;
            w = fn * pio2_3t - ((t - r) - w);
            y[0] = r - w;
        }
    }
    y[1] = (r - y[0]) - w;
    if (x < 0) {
        y[0] = -y[0];
        y[1] = -y[1];
        return -n;
    }
    return n;
}

static double m_sin(double x)
{
    double y[2];
    uint32_t ix = hi_word(x) & 0x7fffffffu;
    if (ix <= 0x3fe921fbu)
        return k_sin(x, 0.0, 0);
    if (ix >= 0x7ff00000u)
        return as_nan();
    switch (rem_pio2(x, y) & 3) {
    case 0: return k_sin(y[0], y[1], 1);
    case 1: return k_cos(y[0], y[1]);
    case 2: return -k_sin(y[0], y[1], 1);
    default: return -k_cos(y[0], y[1]);
    }
}

static double m_cos(double x)
{
    double y[2];
    uint32_t ix = hi_word(x) & 0x7fffffffu;
    if (ix <= 0x3fe921fbu)
        return k_cos(x, 0.0);
    if (ix >= 0x7ff00000u)
        return as_nan();
    switch (rem_pio2(x, y) & 3) {
    case 0: return k_cos(y[0], y[1]);
    case 1: return -k_sin(y[0], y[1], 1);
    case 2: return -k_cos(y[0], y[1]);
    default: return k_sin(y[0], y[1], 1);
    }
}

/* ---- atan / atan2: fdlibm s_atan.c, e_atan2.c ---- */
static double m_atan(double x)
{
    static const double atanhi[] = {4.63647609000806093515e-01, 7.85398163397448278999e-01,
                                    9.82793723247329054082e-01, 1.57079632679489655800e+00};
    static const double atanlo[] = {2.26987774529616870924e-17, 3.06161699786838301793e-17,
                                    1.39033110312309984516e-17, 6.12323399573676603587e-17};
    static const double aT[] = {3.33333333333329318027e-01, -1.99999999998764832476e-01,
                                1.42857142725034663711e-01, -1.11111104054623557880e-01,
                                9.09088713343650656196e-02, -7.69187620504482999495e-02,
                                6.66107313738753120669e-02, -5.83357013379057348645e-02,
                                4.97687799461593236017e-02, -3.65315727442169155270e-02,
                                1.62858201153657823623e-02};
    double w, s1, s2, z;
    int id;
    uint32_t hx = hi_word(x), ix = hx & 0x7fffffffu;
    if (ix >= 0x44100000u) {
        if (is_nan(x))
            return x + x;
        return (hx & 0x80000000u) ? -atanhi[3] - atanlo[3] : atanhi[3] + atanlo[3];
    }
    if (ix < 0x3fdc0000u) {
        if (ix < 0x3e400000u)
            return x;
        id = -1;
    } else {
        x = m_fabs(x);
        if (ix < 0x3ff30000u) {
            if (ix < 0x3fe60000u) {
                id = 0;
                x = (2.0 * x - 1.0) / (2.0 + x);
            } else {
                id = 1;
                x = (x - 1.0) / (x + 1.0);
            }
        } else {
            if (ix < 0x40038000u) {
                id = 2;
                x = (x - 1.5) / (1.0 + 1.5 * x);
            } else {
                id = 3;
                x = -1.0 / x;
            }
        }
    }
    z = x * x;
    w = z * z;
    s1 = z * (aT[0] + w * (aT[2] + w * (aT[4] + w * (aT[6] + w * (aT[8] + w * aT[10])))));
    s2 = w * (aT[1] + w * (aT[3] + w * (aT[5] + w * (aT[7] + w * aT[9]))));
    if (id < 0)
        return x - x * (s1 + s2);
    z = atanhi[id] - ((x * (s1 + s2) - atanlo[id]) - x);
    return (hx & 0x80000000u) ? -z : z;
}

static double m_atan2(double y, double x)
{
    const double pi_o_4 = 7.8539816339744827900E-01, pi_o_2 = 1.5707963267948965580E+00,
                 pi = 3.1415926535897931160E+00, pi_lo = 1.2246467991473531772E-16;
    double z;
    uint32_t hx = hi_word(x), lx = lo_word(x), hy = hi_word(y), ly = lo_word(y);
    uint32_t ix = hx & 0x7fffffffu, iy = hy & 0x7fffffffu;
    int m, k;
    if (is_nan(x) || is_nan(y))
        return x + y;
    if (hx == 0x3ff00000u && lx == 0)
        return m_atan(y);
    m = (int)(((hy >> 31) & 1) | ((hx >> 30) & 2));
    if ((iy | ly) == 0) {
        switch (m) {
        case 0:
        case 1: return y;
        case 2: return pi;
        default: return -pi;
        }
    }
    if ((ix | lx) == 0)
        return (hy & 0x80000000u) ? -pi_o_2 : pi_o_2;
    if (ix == 0x7ff00000u) {
        if (iy == 0x7ff00000u) {
            switch (m) {
            case 0: return pi_o_4;
            case 1: return -pi_o_4;
            case 2: return 3.0 * pi_o_4;
            default: return -3.0 * pi_o_4;
            }
        }
        switch (m) {
        case 0: return 0.0;
        case 1: return -0.0;
        case 2: return pi;
        default: return -pi;
        }
    }
    if (iy == 0x7ff00000u)
        return (hy & 0x80000000u) ? -pi_o_2 : pi_o_2;
    k = ((int)iy - (int)ix) >> 20;
    if (k > 60)
        z = pi_o_2 + 0.5 * pi_lo;
    else if ((hx & 0x80000000u) && k < -60)
        z = 0.0;
    else
        z = m_atan(m_fabs(y / x));
    switch (m) {
    case 0: return z;
    case 1: return -z;
    case 2: return pi - (z - pi_lo);
    default: return (z - pi_lo) - pi;
    }
}

/* _root.angleToRadians / radiansToAngle (src/as/frame_2/DoAction_2.as:1-10), same operation order */
static double rad(double a) { return a / 180 * 3.141592653589793; }
static double deg(double a) { return 57.29577951308232 * a; }

/* _root.groundFriction (src/as/frame_2/DoAction_2.as:11-30) */
static double gf(double a, double b, double c)
{
    double d = a > 0 ? 1 : -1;
    a = m_fabs(a);
    a -= b;
    if (a < 0)
        a = 0;
    a /= c;
    a *= d;
    return a;
}

/* A write to _x/_y: truncated toward zero to a twip (tools/research/avm1-order twips). */
static int32_t to_twips(double v, int32_t old)
{
    double t;
    if (is_nan(v))
        return old; /* not reached by the ported code */
    t = m_trunc(v * 20.0);
    if (t > 2147483647.0)
        t = 2147483647.0;
    if (t < -2147483647.0)
        t = -2147483647.0;
    return (int32_t)t;
}

/* A write to _rotation: kept as a double, normalised into [-180, 180] (as Ruffle does). */
static double norm_rot(double r)
{
    if (is_nan(r))
        return r;
    if (m_fabs(r) >= 360.0) {
        if (m_fabs(r) > 1e6)
            r -= 360.0 * m_trunc(r / 360.0);
        while (r >= 360.0)
            r -= 360.0;
        while (r <= -360.0)
            r += 360.0;
    }
    if (r < -180.0)
        r += 360.0;
    else if (r > 180.0)
        r -= 360.0;
    return r;
}

int rng_random(Rng *r, int n)
{
    /* seed = seed * 16807 % 2147483647, by Schrage's method (exact in 32 bits) */
    int32_t s = (int32_t)r->seed, hi = s / 127773, lo = s % 127773;
    int32_t t = 16807 * lo - 2836 * hi;
    if (t <= 0)
        t += 2147483647;
    r->seed = (uint32_t)t;
    return (int)m_floor((double)t / 2147483647.0 * n);
}

/* ======================================================================================
 * Tables from the SWF (generated from sprite 1732's timeline; see the report/README)
 * ====================================================================================== */

static const char *const af_names[AF_COUNT] = {
    "", "Dive", "diveflip", "backflip", "frontflip", "Spin", "Star", "NewStar", "hurt1", "hurt2",
    "hurt3", "land", "EJump", "Sleep", "Run", "Ground", "Lava", "SlingStar", "Shell", "Flying",
    "Sign", "Talk", "bosscinema", "Door", "FrontDoor", "FarDoor", "WarpPipe", "BigDoor",
    "Painting", "Squish", "grabbed", "DiveSpin", "JumpSpin", "Item", "Key", "UnlockDoor",
    "ExitPainting", "Fall", "Drown", "Faint", "Respawn", "none", "Pause"};

/* charClip frame of each attackFrame label (data/frame_labels.csv, owner 1732); 0 = no label,
 * so gotoAndStop leaves the clip where it is. Only the no-FLUDD labels: with FLUDD the engine
 * prefixes the nozzle letter (H, R, T) for the non-special states. */
static const uint8_t af_label_cf[AF_COUNT] = {
    0, 5, 6, 7, 8, 9, 12, 13, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78,
    79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 0};

const char *player_attack_name(int af)
{
    return (af >= 0 && af < AF_COUNT) ? af_names[af] : "";
}

/* Per charClip frame: the clip named `frame` (or at depth 1) as character id and the frame that
 * placed it (two frames share an instance when that frame is the same), and the transform of
 * the clip named `body` (sprite 921: x scale, y scale, x, y; none if has_body is 0). */
typedef struct {
    uint16_t sprite, place;
    uint8_t has_body;
    float bsx, bsy, btx, bty; /* exact in float: 16.16 scales, twip translations */
} ClipFrame;
static const ClipFrame clip_frames[95] = {
    {0, 0, 0, 0, 0, 0, 0},
#define B1 1, 0.483123779296875f, 0.615875244140625f, 3.35f, 6.75f
#define B5 1, 0.483123779296875f, 0.2654571533203125f, 3.4f, -1.2f
#define B62 1, 0.6242218017578125f, 0.3346405029296875f, -3.65f, -0.2f
#define B72 1, 0.35394287109375f, 0.3539581298828125f, 1.4f, 1.3f
#define B0 0, 0, 0, 0, 0
    {1093, 1, B1}, {1093, 1, B1}, {1096, 3, B1}, {1097, 4, B1}, {1103, 5, B5}, {1109, 6, B1},
    {1113, 7, B1}, {1118, 8, B1}, {1139, 9, B1}, {1144, 10, B1}, {1149, 11, B1}, {1155, 12, B0},
    {1157, 13, B0}, {1174, 14, B1}, {1174, 14, B1}, {1185, 16, B1}, {1188, 17, B1}, {1193, 18, B1},
    {1109, 19, B1}, {1113, 20, B1}, {1199, 21, B0}, {1215, 22, B1}, {1215, 22, B1}, {1217, 24, B1},
    {1220, 25, B1}, {1225, 26, B5}, {1231, 27, B1}, {1237, 28, B1}, {1241, 29, B1}, {1256, 30, B1},
    {1139, 31, B1}, {1259, 32, B1}, {1262, 33, B1}, {1268, 34, B0}, {1284, 35, B1}, {1284, 35, B1},
    {1287, 37, B1}, {1290, 38, B1}, {1297, 39, B5}, {1303, 40, B1}, {1309, 41, B1}, {1311, 42, B1},
    {1328, 43, B1}, {1139, 44, B1}, {1330, 45, B1}, {1332, 46, B1}, {1338, 47, B0}, {1355, 48, B1},
    {1355, 48, B1}, {1367, 50, B1}, {1370, 51, B1}, {1380, 52, B5}, {1386, 53, B1}, {1392, 54, B1},
    {1397, 55, B1}, {1414, 56, B1}, {1139, 57, B1}, {1416, 58, B1}, {1418, 59, B1}, {1424, 60, B0},
    {1436, 61, B1}, {1447, 62, B62}, {1455, 63, B62}, {1466, 64, B1}, {1470, 65, B0},
    {1475, 66, B62}, {1478, 67, B1}, {1480, 68, B1}, {1485, 69, B1}, {1501, 70, B1}, {1507, 71, B0},
    {1510, 72, B72}, {1512, 73, B0}, {1528, 74, B0}, {1529, 75, B0}, {1547, 76, B0}, {1567, 77, B0},
    {1568, 78, B0}, {1571, 79, B0}, {1572, 80, B0}, {1579, 81, B0}, {1580, 82, B0}, {1585, 83, B0},
    {1614, 84, B0}, {1637, 85, B0}, {1647, 86, B0}, {1648, 87, B0}, {1657, 88, B0},
    {1707, 89, B1}, {0, 0, B0}, {1717, 91, B0}, {1728, 92, B0}, {1731, 93, B0}, {0, 0, B0}
#undef B1
#undef B5
#undef B62
#undef B72
#undef B0
};

/* Frame counts (data/sprites.csv). */
static int sprite_nframes(int id)
{
    static const uint16_t t[][2] = {
        {1093, 82}, {1096, 1}, {1097, 1}, {1103, 10}, {1109, 9}, {1113, 22}, {1118, 30}, {1139, 79},
        {1144, 2}, {1149, 2}, {1155, 15}, {1157, 65}, {1174, 80}, {1185, 1}, {1188, 1}, {1193, 6},
        {1199, 92}, {1215, 80}, {1217, 1}, {1220, 1}, {1225, 8}, {1231, 9}, {1237, 22}, {1241, 27},
        {1256, 80}, {1259, 1}, {1262, 1}, {1268, 15}, {1284, 80}, {1287, 1}, {1290, 1}, {1297, 10},
        {1303, 9}, {1309, 22}, {1311, 27}, {1328, 80}, {1330, 1}, {1332, 1}, {1338, 15}, {1355, 80},
        {1367, 1}, {1370, 1}, {1380, 10}, {1386, 9}, {1392, 22}, {1397, 27}, {1414, 80}, {1416, 1},
        {1418, 1}, {1424, 15}, {1436, 107}, {1447, 81}, {1455, 70}, {1466, 1}, {1470, 21},
        {1475, 31}, {1478, 87}, {1480, 43}, {1485, 8}, {1501, 46}, {1507, 1}, {1510, 4}, {1512, 1},
        {1528, 123}, {1529, 385}, {1547, 42}, {1567, 42}, {1568, 36}, {1571, 47}, {1572, 100},
        {1579, 68}, {1580, 14}, {1585, 2}, {1614, 102}, {1637, 29}, {1647, 31}, {1648, 14},
        {1657, 84}, {1707, 255}, {1717, 109}, {1728, 32}, {1731, 45}, {1075, 978}, {1092, 37}};
    unsigned i;
    for (i = 0; i < sizeof t / sizeof t[0]; i++)
        if (t[i][0] == id)
            return t[i][1];
    return 1;
}

/* ======================================================================================
 * Small accessors
 * ====================================================================================== */

#define KEY(k) ((keys & (k)) != 0)

static double cx(const Player *p) { return (double)p->char_tx / 20.0; }
static double cy(const Player *p) { return (double)p->char_ty / 20.0; }
static void set_cx(Player *p, double v) { p->char_tx = to_twips(v, p->char_tx); }
static void set_cy(Player *p, double v) { p->char_ty = to_twips(v, p->char_ty); }

double player_char_x(const Player *p) { return cx(p); }
double player_char_y(const Player *p) { return cy(p); }
double player_layer_x(const Player *p) { return (double)p->lay_tx / 20.0; }
double player_layer_y(const Player *p) { return (double)p->lay_ty / 20.0; }
double player_x(const Player *p) { return cx(p) - player_layer_x(p); }
double player_y(const Player *p) { return cy(p) - player_layer_y(p); }

/* Layer.hitTest(X*coursescale/100 + Course._x, Y*coursescale/100 + Course._y, true), with
 * (X, Y) in Course coordinates as the scripts compute them. Flash answers from the image last
 * drawn, so the layer position is the one of the last drawn frame (rlay). */
/* rlay / 20 as doubles, recomputed only when the drawn layer position changes (the GBA has
 * no floating-point hardware, and a division costs hundreds of cycles). Same values. */
static int32_t rl_tx = INT32_MIN, rl_ty = INT32_MIN;
static double rl_x, rl_y;
static void rlay_px(const Player *p)
{
    if (p->rlay_tx != rl_tx) {
        rl_tx = p->rlay_tx;
        rl_x = (double)rl_tx / 20.0;
    }
    if (p->rlay_ty != rl_ty) {
        rl_ty = p->rlay_ty;
        rl_y = (double)rl_ty / 20.0;
    }
}

static int hit(Player *p, const World *w, int kind, double X, double Y)
{
    double cs = p->course_scale_now;
    if (!p->drawn || !(cs != 0))
        return 0;
    rlay_px(p);
    if (cs == 100) {
        /* Fast path for the normal zoom: X * 100 / 100 skipped. (The round trip through the
         * stage, + 225 and - 225, is kept: it rounds like Flash's stage coordinates.) */
        p->hit_sx = X + 225;
        p->hit_sy = Y + 150;
        return world_hit(w, kind, (p->hit_sx - 225) - rl_x, (p->hit_sy - 150) - rl_y);
    }
    p->hit_sx = X * cs / 100 + 225;
    p->hit_sy = Y * cs / 100 + 150;
    return world_hit(w, kind, (p->hit_sx - 225) * 100 / cs - rl_x, (p->hit_sy - 150) * 100 / cs - rl_y);
}
/* hitTest at a stage point (camera code) */
static int hit_stage(Player *p, const World *w, int kind, double sx, double sy)
{
    double cs = p->course_scale_now;
    if (!p->drawn || !(cs != 0))
        return 0;
    p->hit_sx = sx;
    p->hit_sy = sy;
    rlay_px(p);
    if (cs == 100)
        return world_hit(w, kind, (sx - 225) - rl_x, (sy - 150) - rl_y);
    return world_hit(w, kind, (sx - 225) * 100 / cs - rl_x, (sy - 150) * 100 / cs - rl_y);
}
/* Platforms with the Vanish Cap rule: `Platforms.hitTest(...) && (!invisground.hitTest(...) ||
 * Invisible !== true)`. STUB (power-up caps): Invisible is never true, so invisground is not
 * tested. */
static int plat(Player *p, const World *w, double X, double Y)
{
    return hit(p, w, HIT_PLATFORMS, X, Y);
}
static int bplat(Player *p, const World *w, double X, double Y)
{
    return hit(p, w, HIT_BPLATFORMS, X, Y);
}

static int af_is(const Player *p, int af) { return p->attack_frame == af; }

/* ======================================================================================
 * charClip and its state child (timeline emulation)
 * ====================================================================================== */

enum {
    H_NONE, H_PLAY, H_1093, H_1103, H_1113A, H_1113B, H_1118, H_1139, H_SWIMPOSE, H_1447B,
    H_1447W, H_1447K, H_1466, H_1475, H_1478, H_1480A, H_1480B, H_1480C, H_1480D, H_1075
};

/* Frame scripts reached by gotoAndStop inside a handler run right after the handler returns
 * (player.md section 2.3); this queue holds them. */
typedef struct {
    int n;
    int frame[4];
} ScriptQueue;

static void child_script(Player *p, int frame);
static void sub_script(Player *p, int frame);

static void sub_remove(ChildClip *c)
{
    c->sub_sprite = 0;
    c->sub_frame = 0;
    c->sub_playing = 0;
}

/* Sprite 1093's frames 81 (Idle) and 82 (Idle2) place clips 1075 and 1092. */
static void sub_enter(Player *p, int frame1093, ScriptQueue *q)
{
    ChildClip *c = &p->child;
    int want = frame1093 == 81 ? 1075 : frame1093 == 82 ? 1092 : 0;
    if (want == c->sub_sprite)
        return;
    sub_remove(c);
    if (want) {
        c->sub_sprite = want;
        c->sub_frame = 1;
        c->sub_nframes = sprite_nframes(want);
        c->sub_playing = 1;
        c->sub_count = as_nan();
        if (q && q->n < 4)
            q->frame[q->n++] = -1; /* the new clip's frame 1 script, after the handler */
        else
            sub_script(p, 1);
    }
}

/* gotoAndStop on the state child, from one of its own scripts. */
static void child_goto(Player *p, int n, int play, ScriptQueue *q)
{
    ChildClip *c = &p->child;
    if (n < 1)
        n = 1;
    if (n > c->nframes)
        n = c->nframes;
    c->playing = (uint8_t)play;
    if (n == c->frame)
        return;
    c->frame = n;
    if (c->sprite == 1093)
        sub_enter(p, n, q);
    if (q->n < 4)
        q->frame[q->n++] = n;
}

static void run_queue(Player *p, ScriptQueue *q)
{
    int i;
    for (i = 0; i < q->n; i++) {
        if (q->frame[i] == -1)
            sub_script(p, 1);
        else
            child_script(p, q->frame[i]);
    }
    q->n = 0;
}

/* Replace charClip.frame by a new instance of the clip placed on charClip frame cf. */
static void child_create(Player *p, int cf)
{
    ChildClip *c = &p->child;
    const ClipFrame *f = &clip_frames[cf];
    c->sprite = f->sprite;
    c->place = f->place;
    c->frame = 1;
    c->nframes = sprite_nframes(f->sprite);
    c->playing = 1;
    c->handler = H_NONE;
    c->air = -1;
    c->flying = 0;
    c->v_frame = c->v_oldframe = c->v_count = c->v_count2 = as_nan();
    c->rotation = c->rotspeed = c->rot = c->rot2 = c->groundrot = as_nan();
    c->rot_prop = 0;
    sub_remove(c);
    p->child_gen++;
}

/* Grandchild scripts (inside sprite 1093). */
static void sub_script(Player *p, int frame)
{
    ChildClip *c = &p->child;
    if (c->sub_sprite == 1075) {
        if (frame == 978) { /* DefineSprite_1075/frame_978 */
            p->attack = 1;
            p->attack_frame = AF_SLEEP;
        }
        /* frames 385, 528, 635, 833, 908: voice clips. STUB (sounds). */
    } else if (c->sub_sprite == 1092) {
        if (frame == 3) /* DefineSprite_1092/frame_3 */
            c->sub_count = 0;
        else if (frame == 37) { /* frame_37 */
            c->sub_count++;
            if (c->sub_count < 12) {
                c->sub_frame = 4; /* gotoAndStop("repeat"); play() */
                c->sub_playing = 1;
            } else {
                p->attack = 1;
                p->attack_frame = AF_SLEEP;
            }
        }
    }
}

/* Frame scripts of the state child sprites (src/as/DefineSprite_<id>/frame_<n>/DoAction.as). */
static void child_script(Player *p, int frame)
{
    ChildClip *c = &p->child;
    switch (c->sprite) {
    case 1093:
        if (frame == 1) {
            c->v_frame = 1;
            c->handler = H_1093;
        }
        break;
    case 1103: case 1225: case 1297: case 1380: /* Dive (and its FLUDD copies) */
        if (frame == 1) {
            c->rotation = 0;
            c->rotspeed = 0;
            c->rot2 = 0;
            c->v_count = 0;
            c->handler = H_1103;
        } else if (frame == 3)
            c->playing = 0;
        else if (frame == 10)
            p->attack = 0;
        break;
    case 1109: /* diveflip */
        if (frame == 1)
            c->handler = H_PLAY;
        else if (frame == 9)
            p->attack = 0;
        break;
    case 1113: /* backflip */
        if (frame == 1)
            c->handler = H_PLAY;
        else if (frame == 4)
            c->handler = H_1113A;
        else if (frame == 15)
            c->handler = H_1113B;
        else if (frame == 22)
            p->attack = 0;
        break;
    case 1118: /* frontflip */
        if (frame == 1)
            c->handler = H_PLAY;
        else if (frame == 3)
            c->handler = H_1118;
        else if (frame == 10) {
            if (p->wingcap)
                p->attack_frame = AF_FLYING;
        } else if (frame == 30)
            p->attack = 0;
        break;
    case 1139: /* Spin */
        if (frame == 1) {
            c->v_frame = 1;
            c->handler = H_1139;
        }
        break;
    case 1144: case 1149: /* swim poses */
        if (frame == 1)
            c->handler = H_SWIMPOSE;
        break;
    case 1447: /* hurt2: wall bonk (DefineSprite_1447) */
        if (frame == 1)
            c->handler = H_PLAY; /* its handler only writes the child's own xspeed/yspeed */
        else if (frame == 2) {
            if (p->hitwall != 1) {
                p->hitwall = 0;
                c->frame = 13; /* gotoAndStop("afterwall"); play() */
                c->playing = 1;
            } else {
                p->hitwall = 0;
                c->handler = H_PLAY;
            }
        } else if (frame == 11) {
            p->yspeed = -4;
            p->xspeed = p->xscale > 0 ? 5 : -5;
            c->handler = H_PLAY;
        } else if (frame == 15) {
            c->playing = 0;
            c->handler = H_1447W;
        } else if (frame == 23) {
            c->playing = 0;
            if (p->char_hp > 0)
                c->handler = H_1447K;
            else {
                c->frame = 33; /* gotoAndStop("end"); play(): STUB (death sequence) */
                c->playing = 1;
                c->handler = H_NONE;
            }
        } else if (frame == 32)
            p->attack = 0;
        /* frames 33-81: death sequence. STUB (damage). */
        break;
    case 1466: /* land */
        if (frame == 1) {
            c->playing = 0;
            c->v_count = -1;
            c->v_count2 = p->landtime;
            c->handler = H_1466;
        }
        break;
    case 1475: /* Sleep */
        if (frame == 1)
            c->handler = H_PLAY;
        else if (frame == 11) {
            c->playing = 0;
            c->v_count = 0;
            c->handler = H_1475;
        } else if (frame == 31)
            p->attack = 0;
        break;
    case 1478: /* Run */
        if (frame == 1) {
            c->handler = H_PLAY;
            c->v_count = 1;
        } else if (frame == 7) {
            c->v_frame = 1;
            c->handler = H_1478;
        }
        break;
    case 1480: /* Ground pound */
        if (frame == 1)
            c->handler = H_1480A;
        else if (frame == 13) {
            p->yspeed = 8;
            c->handler = H_1480B;
        } else if (frame == 27) {
            c->playing = 0;
            c->handler = H_1480C;
        } else if (frame == 28)
            c->handler = H_1480D;
        else if (frame == 36)
            c->handler = H_PLAY;
        else if (frame == 43)
            p->attack = 0;
        break;
    default:
        /* Other states (hurt1/3, EJump, Lava, Flying, SlingStar, doors, ...) are out of scope:
         * their clips just play. STUB. */
        break;
    }
}

/* Air control used by several state sprites: xspeed -= min((xspeed - 5) / (20/3), 0) / div */
static void air_right(Player *p, double div)
{
    p->xspeed -= amin((p->xspeed - 5) / (20.0 / 3), 0) / div;
}
static void air_left(Player *p, double div)
{
    p->xspeed -= amax((p->xspeed + 5) / (20.0 / 3), 0) / div;
}

/* Sprite 1103 (Dive) onEnterFrame, DefineSprite_1103/frame_1/DoAction.as:5-216. The names
 * rotation, rot, rot2, rotspeed, air, groundrot, count are the sprite's own variables. */
static void handler_dive(Player *p, unsigned keys, const World *w)
{
    ChildClip *c = &p->child;
    double fx, fy, bx, by, speedslide;
    if (p->air) { /* :9-13 */
        c->rot2 = -deg(m_atan2(p->yspeed, -p->xspeed));
        c->rot2 += 10;
    }
    if (p->xscale < 0) { /* :14-18 */
        c->rot2 = -deg(m_atan2(p->yspeed, p->xspeed));
        c->rot2 -= 10;
    }
    if (!plat(p, w, cx(p), cy(p) + 5) && !bplat(p, w, cx(p), cy(p) + 3)) { /* :19-63 airborne */
        if (c->air == 0) {
            c->air = 1;
            if (c->groundrot < 0) /* :24-27 Math.sin of degrees, as written */
                p->yspeed -= m_sin(c->groundrot) * p->xspeed * 0.75;
            c->rot_prop = norm_rot(c->groundrot * (p->xscale / 100));
            c->rotation = c->groundrot * (p->xscale / 100);
        }
        if (c->rot > 0) {
            c->rot = c->rot2;
            if (c->rot < -90)
                c->rotation -= 360;
            c->rotspeed = (c->rot - c->rotation) / 10;
        } else {
            c->rot = c->rot2;
            if (c->rot > 90)
                c->rotation += 360;
            c->rotspeed = (c->rot - c->rotation) / 10;
        }
        if (c->rotation > 520)
            c->rotation -= 360;
        if (c->rotation < -520)
            c->rotation += 360;
        c->rotspeed = gf(c->rotspeed, 0.1, 1.15);
        c->rotspeed = amin(c->rotspeed, 15);
        c->rotspeed = amax(c->rotspeed, -15);
        c->rotation += c->rotspeed;
        c->rot_prop = norm_rot(c->rotation);
        c->air = 1;
    } else { /* :64-136 on ground: own slope probe and slope push */
        if (c->air == -1 || c->air == 1) {
            c->rotation = 0;
            c->rot_prop = 0;
            c->air = 0;
        }
        c->rotation = c->rot_prop * (p->xscale / 100);
        fx = cx(p) - m_cos(rad(c->rotation)) * 5;
        fy = cy(p) - m_sin(rad(c->rotation)) * 5;
        while (!plat(p, w, fx, fy) && !bplat(p, w, fx, fy) &&
               (plat(p, w, fx, fy + 25) || bplat(p, w, fx, fy + 15))) {
            fy += 0.5;
            c->v_count++;
            if (c->v_count > 50) /* `count` is reset on frame 1 here, so this cap is live */
                break;
        }
        while (plat(p, w, fx, fy) || bplat(p, w, fx, fy)) {
            fy -= 0.5;
            c->v_count++;
            if (c->v_count > 50)
                break;
        }
        bx = cx(p) + m_cos(rad(c->rotation)) * 5;
        by = cy(p) - m_sin(rad(c->rotation)) * 5;
        while (!plat(p, w, bx, by) && !bplat(p, w, bx, by) &&
               (plat(p, w, bx, by + 25) || bplat(p, w, bx, by + 15))) {
            by += 0.5;
            c->v_count++;
            if (c->v_count > 50)
                break;
        }
        while (plat(p, w, bx, by) || bplat(p, w, bx, by)) {
            by -= 0.5;
            c->v_count++;
            if (c->v_count > 50)
                break;
        }
        c->rotation = deg(m_atan2(by - fy, bx - fx));
        c->groundrot = c->rotation;
        c->rot_prop = norm_rot(c->rotation * (p->xscale / 100) * 0.9);
        speedslide = m_sin(rad(c->rotation));
        speedslide = amax(speedslide, -1);
        speedslide = amin(speedslide, 1);
        if (p->ice)
            p->xspeed += speedslide * 0.75;
        else if (p->puddle)
            p->xspeed += speedslide * 0.9;
        else
            p->xspeed += speedslide;
    }
    p->dive_rot = c->rot_prop; /* :137 */
    if (KEY(PKEY_RIGHT) && p->controll) /* :138-145, 1/8 air steering */
        p->xspeed -= amin((p->xspeed - 5) / (20.0 / 3), 0) / 8;
    if (KEY(PKEY_LEFT) && p->controll)
        p->xspeed -= amax((p->xspeed + 5) / (20.0 / 3), 0) / 8;
    /* :146-153 KeyTapRIGHT/LEFT: Wii mouse only, always false here. */
    /* :157-174 backflip */
    if (KEY(PKEY_UP) && !p->air && m_fabs(p->xspeed) < 5 &&
        ((p->xscale > 0 && KEY(PKEY_RIGHT)) || (p->xscale < 0 && KEY(PKEY_LEFT)))) {
        p->attack = 1;
        p->attack_frame = AF_BACKFLIP;
        p->xspeed *= 0.75;
        if (p->xscale < 0)
            p->xspeed -= (p->xspeed + 30) / 5;
        else
            p->xspeed -= (p->xspeed - 30) / 5;
        p->yspeed = amin(-p->jumpspeed - 2, p->yspeed);
    }
    /* :175-191 roll-out (diveflip). `Ice` here is the sprite's own, never-set variable. */
    if (c->frame > 2 && KEY(PKEY_UP) && !p->air && m_fabs(p->xspeed) > 3 && m_fabs(c->rotation) < 25 &&
        ((p->xscale > 0 && !KEY(PKEY_RIGHT)) || (p->xscale < 0 && !KEY(PKEY_LEFT)))) {
        p->attack = 1;
        p->attack_frame = AF_DIVEFLIP;
        if (p->xscale < 0)
            p->xspeed -= (p->xspeed - 15) / 5;
        else
            p->xspeed -= (p->xspeed + 15) / 5;
        p->yspeed = amin(-p->jumpspeed / 1.5, p->yspeed);
    }
    /* :192-206 get up */
    if ((p->ice && m_fabs(c->rotation) <= 3) || m_fabs(c->rotation) <= 15) {
        if (KEY(PKEY_UP) && !p->air && m_fabs(p->xspeed) < 3)
            c->playing = 1;
        if (!p->air && m_fabs(p->xspeed) < 1 && !KEY(PKEY_DOWN))
            c->playing = 1;
    }
    if (p->water && p->air && !p->metal)
        c->playing = 1;
    c->v_count++; /* :207-215 WingCap glide: STUB (power-up caps), WingCap is never true */
}

/* Sprite 1478 (Run), frame 7 onEnterFrame (DefineSprite_1478/frame_7/DoAction.as) */
static void handler_run(Player *p, unsigned keys, ScriptQueue *q)
{
    ChildClip *c = &p->child;
    if (!p->air) {
        if (KEY(PKEY_RIGHT) && p->xscale == -100) {
            if (p->ice)
                p->xspeed += 1.2 * 1.5 / 5;
            else if (p->puddle)
                p->xspeed += 1.2 * 1.5 / 2.2;
            else
                p->xspeed += 1.2 * 1.5;
        }
        if (KEY(PKEY_LEFT) && p->xscale == 100) {
            if (p->ice)
                p->xspeed -= 1.2 * 1.5 / 5;
            else if (p->puddle)
                p->xspeed -= 1.2 * 1.5 / 2.2;
            else
                p->xspeed -= 1.2 * 1.5;
            p->xscale = 100;
        }
        if ((KEY(PKEY_RIGHT) && p->xscale == 100) || (KEY(PKEY_LEFT) && p->xscale == -100) ||
            (!KEY(PKEY_RIGHT) && p->xscale == -100) || (!KEY(PKEY_LEFT) && p->xscale == 100) ||
            KEY(PKEY_UP) || KEY(PKEY_DOWN) || KEY(PKEY_SPACE))
            p->attack = 0;
    }
    c->v_oldframe = c->v_frame;
    if (p->air) {
        c->v_frame += as_round(p->xspeed / c->v_count) - 1.5 * p->xscale / 100;
        c->v_count += 0.2;
        if (c->v_count > 3)
            p->attack = 0;
    } else {
        c->v_frame += as_round(p->xspeed * 0.7) - 1.5 * p->xscale / 100;
        c->v_count = 1;
    }
    /* step sounds: STUB (sounds) */
    if (p->ice) {
        c->v_frame -= p->xspeed / 2;
        if (KEY(PKEY_RIGHT))
            c->v_frame += 5;
        if (KEY(PKEY_LEFT))
            c->v_frame -= 5;
    }
    if (c->v_frame >= 80)
        c->v_frame = 1;
    if (c->v_frame <= 0)
        c->v_frame = 80;
    child_goto(p, (int)(as_round(c->v_frame) + 7), 0, q);
}

/* Sprite 1139 (Spin) onEnterFrame. `_parent.speed` is charClip.speed. */
static void handler_spin(Player *p, unsigned keys, ScriptQueue *q)
{
    ChildClip *c = &p->child;
    double s;
    c->v_frame += amin(as_round(amax(p->clip_speed, 5)), 10);
    while (c->v_frame >= 41)
        c->v_frame -= 40;
    if (p->clip_speed > 10)
        child_goto(p, (int)c->v_frame, 0, q);
    else
        child_goto(p, (int)(c->v_frame + 40), 0, q);
    if (KEY(PKEY_DOWN) && !p->water && p->air) {
        p->clip_speed = amax(10, p->clip_speed + 1);
        p->yspeed += m_sqrt((p->clip_speed + 1) / 50) / 5;
    }
    if (p->clip_speed > 7)
        p->clip_speed = gf(p->clip_speed, 0.5, 1.1);
    else
        p->clip_speed = gf(p->clip_speed, 0.1, 1.03);
    if (p->water)
        p->clip_speed = gf(p->clip_speed, 0.3, 1.1);
    p->clip_speed = amax(p->clip_speed, 1);
    s = p->clip_speed;
    if ((s <= 5 && !p->air) || (s <= 3 && p->air)) {
        if (af_is(p, AF_SPIN) && p->attack) {
            p->attack = 0;
            p->attack_frame = AF_EMPTY;
        }
    }
    if (p->air) {
        if (!KEY(PKEY_DOWN)) {
            if (s > 7)
                p->yspeed = gf(p->yspeed, 0.3, 1.05);
            else
                p->yspeed = gf(p->yspeed, 0.1, 1.03);
            p->yspeed -= m_sqrt((s + 1) / 30) / 3;
        }
        if (p->water)
            p->yspeed -= m_sqrt((s + 1) / 20) / 2;
    }
    if (KEY(PKEY_RIGHT) && p->controll)
        air_right(p, 1.5);
    if (KEY(PKEY_LEFT) && p->controll)
        air_left(p, 1.5);
}

/* Sprite 1480 (Ground pound) frames 13 and 27 onEnterFrame (the same body; frame 27 stops). */
static void handler_ground_fall(Player *p, unsigned keys, ScriptQueue *q, int from27)
{
    ChildClip *c = &p->child;
    if (from27)
        c->playing = 0;
    p->yspeed += p->gravity / 2;
    if (p->yspeed < 3)
        p->yspeed += p->gravity / 2;
    p->xspeed *= 0.95;
    if (KEY(PKEY_RIGHT) && p->controll)
        p->xspeed -= amin((p->xspeed - 5) / 20, 0);
    if (KEY(PKEY_LEFT) && p->controll)
        p->xspeed -= amax((p->xspeed + 5) / 20, 0);
    /* KeyTapRIGHT/LEFT: Wii only. */
    if ((p->water && !p->metal) || p->yspeed < 1)
        child_goto(p, 36, 1, q); /* gotoAndStop("end"); play() */
    if (!p->air)
        child_goto(p, 28, 1, q); /* gotoAndStop("hit"); play() */
    if (!from27)
        c->playing = 1;
}

static void child_handler(Player *p, unsigned keys, const World *w, ScriptQueue *q)
{
    ChildClip *c = &p->child;
    if (p->pause_game) {
        if (c->handler != H_NONE && c->handler != H_1447W && c->handler != H_1447K)
            c->playing = 0;
        return;
    }
    switch (c->handler) {
    case H_PLAY:
        c->playing = 1;
        break;
    case H_1093: /* DefineSprite_1093/frame_1/DoAction.as */
        c->v_oldframe = c->v_frame;
        c->v_frame += p->xspeed;
        if (m_fabs(p->xspeed) < 1)
            c->v_count++; /* undefined++ is NaN: a fresh clip standing still goes Idle at once */
        else
            c->v_count = 0;
        /* footstep sound: STUB (sounds) */
        if (p->ice) {
            c->v_frame -= p->xspeed / 2;
            if (KEY(PKEY_RIGHT))
                c->v_frame += 3;
            if (KEY(PKEY_LEFT))
                c->v_frame -= 3;
        }
        if (c->v_count < 92)
            child_goto(p, (int)as_round(c->v_frame), 0, q);
        else if (p->char_hp <= 3)
            child_goto(p, 82, 0, q); /* "Idle2" */
        else
            child_goto(p, 81, 0, q); /* "Idle" */
        if (c->v_frame >= 80)
            c->v_frame = 1;
        if (c->v_frame <= 0)
            c->v_frame = 80;
        break;
    case H_1103:
        handler_dive(p, keys, w);
        break;
    case H_1113A: /* DefineSprite_1113/frame_4 */
    case H_1113B: /* frame_15 */
    case H_1118:  /* DefineSprite_1118/frame_3 */
        c->playing = 1;
        if (c->handler == H_1113B) {
            if (KEY(PKEY_DOWN) && !p->water) {
                p->doublejump = 0;
                p->attack = 1;
                p->attack_frame = AF_DIVE;
                p->yspeed += 3;
                if (p->xscale < 0)
                    p->xspeed -= (p->xspeed - 35) / 5;
                else
                    p->xspeed -= (p->xspeed + 35) / 5;
            }
            if (KEY(PKEY_Z) && (!p->water || p->metal)) {
                p->attack = 1;
                p->attack_frame = AF_GROUND;
                p->xspeed = 0;
                p->yspeed = 0;
            }
            if (!p->air && p->yspeed > -3)
                p->attack = 0;
        } else if (c->handler == H_1118) {
            if (KEY(PKEY_DOWN) && !p->water) {
                p->doublejump = 0;
                p->attack = 1;
                if (p->wingcap)
                    p->attack_frame = AF_FLYING;
                else {
                    p->attack_frame = AF_DIVE;
                    p->yspeed += 3;
                    if (p->xscale < 0)
                        p->xspeed -= (p->xspeed - 35) / 5;
                    else
                        p->xspeed -= (p->xspeed + 35) / 5;
                    /* "Mario-Dive" sound: STUB (sounds) */
                }
            }
            if (!p->air && p->yspeed > -3)
                p->attack = 0;
            if (KEY(PKEY_Z) && (!p->water || p->metal)) {
                p->attack = 1;
                p->attack_frame = AF_GROUND;
                p->xspeed = 0;
                p->yspeed = 0;
            }
        }
        if (KEY(PKEY_RIGHT) && p->controll)
            air_right(p, 1.5);
        if (KEY(PKEY_LEFT) && p->controll)
            air_left(p, 1.5);
        break;
    case H_1139:
        handler_spin(p, keys, q);
        break;
    case H_SWIMPOSE: /* 1144/1149: tests charClip.yspeed, which is never set */
        child_goto(p, 2, 0, q);
        break;
    case H_1447W: /* DefineSprite_1447/frame_15: wait for the ground */
        if (!p->air || p->water) {
            c->playing = 1;
            c->handler = H_PLAY;
        }
        c->playing = 0;
        break;
    case H_1447K: /* frame_23: wait for a key */
        c->playing = 0;
        if (KEY(PKEY_UP) || KEY(PKEY_RIGHT) || KEY(PKEY_LEFT) || KEY(PKEY_DOWN) || KEY(PKEY_SPACE)) {
            c->playing = 1;
            c->handler = H_PLAY;
        }
        break;
    case H_1466: /* DefineSprite_1466/frame_1: `count++ > count2` compares the old count */
        {
            double old = c->v_count;
            c->v_count = old + 1;
            if (old > c->v_count2 || p->air)
                p->attack = 0;
            /* `_root.KeyUp()` is undefined (case), so the re-jump branch never runs. */
        }
        break;
    case H_1475: /* DefineSprite_1475/frame_11 */
        c->v_count++;
        if (c->v_count >= 54.4)
            c->v_count = 0; /* snores: STUB (sounds) */
        c->playing = 0;
        if (KEY(PKEY_UP) || KEY(PKEY_RIGHT) || KEY(PKEY_LEFT) || KEY(PKEY_DOWN) || KEY(PKEY_SPACE)) {
            c->playing = 1;
            c->handler = H_PLAY;
        }
        break;
    case H_1478:
        handler_run(p, keys, q);
        break;
    case H_1480A: /* DefineSprite_1480/frame_1 */
        p->yspeed = -p->gravity;
        p->xspeed = 0;
        c->playing = 1;
        break;
    case H_1480B:
        handler_ground_fall(p, keys, q, 0);
        break;
    case H_1480C:
        handler_ground_fall(p, keys, q, 1);
        break;
    case H_1480D: /* frame_28 */
        p->xspeed *= 0.8;
        c->playing = 1;
        break;
    default:
        break;
    }
}

/* The state child's part of a frame: timelines advance, then (newest clip first) each clip's
 * onEnterFrame runs followed by the script of the frame it advanced to. */
void player_pre(Player *p, unsigned keys, const World *w)
{
    ChildClip *c = &p->child;
    ScriptQueue q;
    int adv = 0, sub_adv = 0;
    q.n = 0;
    if (!c->sprite)
        return;
    if (c->playing && c->nframes > 1) {
        c->frame = c->frame >= c->nframes ? 1 : c->frame + 1;
        adv = c->frame;
        if (c->sprite == 1093)
            sub_enter(p, c->frame, 0);
    }
    if (c->sub_sprite && c->sub_playing && c->sub_nframes > 1) {
        c->sub_frame = c->sub_frame >= c->sub_nframes ? 1 : c->sub_frame + 1;
        sub_adv = c->sub_frame;
    }
    /* grandchild (1075 / 1092: their handler is `play()` unless paused) */
    if (c->sub_sprite) {
        if (!p->pause_game)
            c->sub_playing = 1;
        if (sub_adv)
            sub_script(p, sub_adv);
    }
    child_handler(p, keys, w, &q);
    run_queue(p, &q);
    if (adv)
        child_script(p, adv);
}

/* charClip.gotoAndStop from the engine: the display list changes now, the frame scripts run
 * after CharCode returns (player.md section 2.3, item 4). */
static void clip_goto(Player *p, int cf)
{
    const ClipFrame *f;
    if (cf < 1 || cf > 94 || cf == p->cf)
        return;
    p->cf = cf;
    p->pending_cf = cf;
    f = &clip_frames[cf];
    if (f->sprite != p->child.sprite || f->place != p->child.place) {
        if (f->sprite)
            child_create(p, cf);
        else {
            p->child.sprite = 0;
            p->child.place = 0;
            sub_remove(&p->child);
            p->child_gen++;
        }
    } else
        p->pending_cf = -cf; /* same child instance: only charClip's own script */
}

/* charClip (sprite 1732) frame scripts, then the new child's frame 1 script. */
static void run_clip_scripts(Player *p)
{
    int cf = p->pending_cf, newchild = cf > 0;
    if (!cf)
        return;
    if (cf < 0)
        cf = -cf;
    p->pending_cf = 0;
    switch (cf) {
    case 9: case 31: case 44: case 57: /* DefineSprite_1732_Mario/frame_9 etc.: spin start */
        p->clip_speed = 15;
        if (p->air && p->yspeed > -3 && p->metal == 0) {
            p->yspeed *= 0.5;
            p->yspeed -= 5;
        }
        break;
    case 70:
        p->clip_speed = 0;
        break;
    case 84:
        p->clip_speed = 10;
        break;
    case 90: /* Fall: music stop, scream, LifeLost after the sound or 160 frames. STUB. */
        break;
    default:
        break;
    }
    if (newchild && p->child.sprite)
        child_script(p, 1);
}

/* ======================================================================================
 * The engine
 * ====================================================================================== */

static void fall_squish(Player *p)
{
    /* _root.FallSquish (src/as/frame_4/DoAction_3.as) */
    double hurtfall = 0;
    int nohurt = 0;
    if ((!p->attack || af_is(p, AF_LAND)) && p->fallingyspeed >= 14.5 && p->yspeed > 10)
        hurtfall = as_round((p->fallingyspeed - 14.5) * 3);
    else if (p->fallingyspeed >= 21 && p->yspeed > 10 && af_is(p, AF_GROUND))
        hurtfall = as_round((p->fallingyspeed - 23) / 2);
    else
        nohurt = 1;
    if (p->fallingyspeed >= 15 && p->yspeed > 10 && p->hurtfallcount > 3 && !nohurt) {
        /* STUB (damage): CharHP -= clamp(hurtfall, 1, 4); attack = true; attackFrame = "Squish" */
        (void)hurtfall;
    }
    p->fallingyspeed = 0;
}

/* _root.HitWall (src/as/frame_3/DoAction_3.as:1269-1297) */
static void hit_wall(Player *p)
{
    if (!p->attack || !af_is(p, AF_HURT2)) {
        p->hitwall = 1;
        p->attack = 1;
        p->attack_frame = AF_HURT2;
        p->xscale = p->xspeed > 0 ? -100 : 100;
        p->xspeed = 0;
        p->yspeed = 0;
        /* "Mario-Squish": STUB (sounds) */
    }
}

static int bonk(const Player *p)
{
    /* :1132 */
    double ax = m_fabs(p->xspeed);
    return (ax > 11 && (!p->attack || af_is(p, AF_RUN) || af_is(p, AF_FLYING))) ||
           (p->attack && (af_is(p, AF_RUN) || af_is(p, AF_FLYING)) && ax > 5) ||
           (p->attack && af_is(p, AF_LAVA) && ax > 4 && !p->air && !p->water) ||
           (p->attack && af_is(p, AF_FLYING) && ax > 3 && !p->air && !p->water);
}

static int dying(const Player *p)
{
    return p->attack && (af_is(p, AF_FALL) || af_is(p, AF_RESPAWN) || af_is(p, AF_FAINT) ||
                         af_is(p, AF_DROWN) || af_is(p, AF_PAUSE));
}

/* _root.CharRotationCode (src/as/frame_4/DoAction_2.as). The refinement loops' `count > 50`
 * cap never fires (Char.count is NaN, player.md section 10 item 8), so it is left out. */
static void probe_point(Player *p, const World *w, double sgn, double *px, double *py)
{
    double x = cx(p) + sgn * m_cos(rad(p->rotation)) * 5;
    double y = cy(p) - m_sin(rad(p->rotation)) * 5 + 15;
    int hitplatform = 0, i = 0;
    while (i < 9) {
        if (!hitplatform && i <= 8)
            y -= 5;
        while (!plat(p, w, x, y) && !bplat(p, w, x, y) && (plat(p, w, x, y + 7) || bplat(p, w, x, y + 7))) {
            y++;
            hitplatform = 1;
        }
        while (plat(p, w, x, y) || bplat(p, w, x, y)) {
            y--;
            hitplatform = 1;
        }
        if (hitplatform)
            break;
        if (i >= 8) {
            x = cx(p) + sgn * m_cos(rad(p->rotation)) * 5;
            y = cy(p) - m_sin(rad(p->rotation)) * 5;
        }
        i++;
    }
    *px = x;
    *py = y;
}

static void char_rotation_code(Player *p, const World *w)
{
    double fx, fy, bx, by;
    p->rotation = p->rotation_prop;
    probe_point(p, w, -1, &fx, &fy); /* front: x - cos*5 */
    probe_point(p, w, +1, &bx, &by); /* back: x + cos*5 */
    p->rotation = deg(m_atan2(by - fy, bx - fx));
    p->groundrot = p->rotation;
    p->speedslide = m_sin(rad(p->rotation));
    p->speedslide = amax(p->speedslide, -0.5);
    p->speedslide = amin(p->speedslide, 0.5);
    if (p->ice)
        p->xspeed += p->speedslide * 0.3;
    else if (p->puddle)
        p->xspeed += p->speedslide * 0.1;
    p->rotation_prop = norm_rot(p->rotation_prop + (p->rotation / 2 - p->rotation_prop) / 2);
    if (m_fabs(p->rotation) > 25 && p->ice) {
        if (p->icedive) {
            p->attack = 1;
            p->attack_frame = AF_DIVE;
        }
        p->icedive = 1;
    } else
        p->icedive = 0;
}

/* One collision sub-step (:1008-1181) */
static void substep(Player *p, const World *w, double repeats)
{
    unsigned keys = p->keys;
    double X, Y;
    /* :1010-1031 Water probe (x, y - tall/4). STUB (water): never wet. */
    p->water = 0;
    /* :1032-1071 feet */
    if (plat(p, w, cx(p), cy(p)) || bplat(p, w, cx(p), cy(p))) {
        p->air = 0;
        if (p->yspeed < 16) {
            p->landtime = as_round(p->fallcount / 8) - 2;
            if (KEY(PKEY_UP)) {
                p->landtime -= 3;
                if ((KEY(PKEY_RIGHT) || KEY(PKEY_LEFT)) && p->landtime >= 1) {
                    p->landtime -= 2;
                    p->landtime = amax(p->landtime, 1);
                }
            }
            p->landtime -= amin(m_fabs(p->xspeed / 1.5), 3);
            if (p->yspeed > 3 && p->landtime > 0 && !p->attack) {
                p->landtime = amax(p->landtime, 1);
                p->landtime = amin(p->landtime, 3);
                p->attack = 1;
                p->attack_frame = AF_LAND;
            }
            if (p->yspeed > 3 && p->landtime < 1 && !p->attack && KEY(PKEY_UP)) {
                p->landtime = 1;
                p->attack = 1;
                p->attack_frame = AF_LAND;
            }
        }
        p->fallcount = 0;
        p->hurtfallcount--;
        p->hurtfallcount = amax(p->hurtfallcount, 0);
        fall_squish(p);
        p->yspeed = amin(0, p->yspeed);
    } else
        p->air = 1;
    /* :1072-1085 step up / embed: 1 px per iteration */
    for (;;) {
        X = cx(p);
        Y = cy(p) - 3;
        if (!((plat(p, w, X, Y) && !(p->squish && (p->yscale < 70 || (p->attack && af_is(p, AF_SQUISH))))) ||
              (bplat(p, w, X, Y) && p->yspeed >= -3)))
            break;
        set_cy(p, cy(p) - 1);
        if (!(p->attack && af_is(p, AF_DIVE)))
            p->xspeed *= 0.98;
        else
            p->xspeed *= 0.997;
        fall_squish(p);
        p->yspeed = amin(0, p->yspeed);
    }
    if (p->water)
        p->lockon = 0;
    /* :1090-1118 downhill snapping */
    if (p->lockon) {
        while (plat(p, w, cx(p), cy(p) + 5) && !plat(p, w, cx(p), cy(p) - 1)) {
            set_cy(p, cy(p) + 1);
            if (!(p->attack && af_is(p, AF_DIVE)))
                p->xspeed *= 0.98;
            else
                p->xspeed *= 0.998;
            p->frame = 2;
        }
        while (bplat(p, w, cx(p), cy(p) + 5) && !bplat(p, w, cx(p), cy(p) - 1) && p->yspeed >= -3) {
            set_cy(p, cy(p) + 1);
            if (!(p->attack && af_is(p, AF_DIVE)))
                p->xspeed *= 0.98;
            else
                p->xspeed *= 0.998;
            p->frame = 2;
        }
    }
    /* :1119-1129 push out of walls */
    if (!(p->squish && (p->yscale < 70 || (p->attack && af_is(p, AF_SQUISH))))) {
        while (plat(p, w, cx(p) + p->wide - 1, cy(p) - p->tall * p->yscale / 200))
            set_cx(p, cx(p) - 1);
        while (plat(p, w, cx(p) - p->wide + 1, cy(p) - p->tall * p->yscale / 200))
            set_cx(p, cx(p) + 1);
    }
    /* :1130-1161 walls */
    if (plat(p, w, cx(p) + p->wide, cy(p) - p->tall * p->yscale / 200)) {
        if (bonk(p))
            hit_wall(p);
        else if (KEY(PKEY_RIGHT)) {
            p->xspeed = amin(p->xspeed, -p->xspeed * 0.5);
            p->xspeed = gf(p->xspeed, 3, 1);
        } else
            p->xspeed = amin(p->xspeed - 1, -p->xspeed * 0.5);
    }
    if (plat(p, w, cx(p) - p->wide, cy(p) - p->tall * p->yscale / 200)) {
        if (bonk(p))
            hit_wall(p);
        else if (KEY(PKEY_LEFT)) {
            p->xspeed = amin(p->xspeed, -p->xspeed * 0.5); /* min, as written (not max) */
            p->xspeed = gf(p->xspeed, 3, 1);
        } else
            p->xspeed = amax(p->xspeed + 1, -p->xspeed * 0.5);
    }
    /* :1162-1166 ceiling */
    if (plat(p, w, cx(p), cy(p) - p->tall + 1)) {
        fall_squish(p);
        p->yspeed = amax(p->yspeed, -3);
    }
    /* :1167-1173 head inside a ceiling: push down */
    if (!p->squish || p->yspeed < -1) {
        while (plat(p, w, cx(p), cy(p) - p->tall * p->yscale / 100))
            set_cy(p, cy(p) + 1);
    }
    /* :1174-1178 death pit */
    if (hit(p, w, HIT_EDGE, cx(p), cy(p) - p->tall / 2) && !dying(p) && !p->playpause) {
        p->attack = 1;
        p->attack_frame = AF_FALL;
    }
    /* :1179-1180 move */
    set_cx(p, cx(p) + p->xspeed / repeats);
    set_cy(p, cy(p) + p->yspeed / repeats);
}

static int special_state(int af)
{
    switch (af) {
    case AF_FALL: case AF_RESPAWN: case AF_FAINT: case AF_DROWN: case AF_PAUSE: case AF_SQUISH:
    case AF_SIGN: case AF_ITEM: case AF_KEY: case AF_DOOR: case AF_FARDOOR: case AF_FRONTDOOR:
    case AF_BIGDOOR: case AF_PAINTING: case AF_DIVESPIN: case AF_GRABBED: case AF_WARPPIPE:
    case AF_LAVA: case AF_HURT1: case AF_HURT2: case AF_HURT3: case AF_LAND: case AF_EJUMP:
    case AF_BOSSCINEMA: case AF_TALK: case AF_UNLOCKDOOR: case AF_RUN: case AF_SLINGSTAR:
    case AF_GROUND: case AF_FLYING:
        return 1;
    default:
        return 0;
    }
}

static int keeps_velocity(int af)
{
    switch (af) {
    case AF_LAVA: case AF_HURT1: case AF_HURT2: case AF_HURT3: case AF_LAND: case AF_EJUMP:
    case AF_RUN: case AF_SLINGSTAR: case AF_GROUND: case AF_FLYING:
        return 1;
    default:
        return 0;
    }
}

/* _root.UnpausedCharEngine, steps A-Y (player.md section 2.2) */
static void unpaused_char_engine(Player *p, const World *w)
{
    unsigned keys = p->keys;
    double repeats, i;

    /* A :5-8 */
    if (p->playpause)
        p->controll = 0;
    /* B :9-40 blink and stun */
    p->blink = as_round(p->blink);
    p->blink = amax(p->blink, 0);
    p->stun_time = as_round(p->stun_time);
    p->stun_time = amax(p->stun_time, 0);
    if (p->stun_time > 0) {
        p->stun_time--;
        if (p->water)
            p->stun_time -= 3;
        else
            p->controll = 0;
    }
    if (p->blink > 0) {
        p->blink--;
        p->frame_alpha = (p->blink / 3 == as_round(p->blink / 3)) ? 20 : 70;
    } else
        p->frame_alpha = 100;
    /* C :41-48 */
    p->lockon = p->yspeed > -3;
    /* D :49-68 nozzle switch (CanSwitchFludd is true) */
    if (!KEY(PKEY_SHIFT))
        p->can_change_fludd = 1;
    if (KEY(PKEY_SHIFT) && p->can_change_fludd) {
        p->change_fludd = 1;
        p->can_change_fludd = 0;
    } else
        p->change_fludd = 0;
    /* if (attack == false) _root.ChangeFludd(): STUB (FLUDD), no nozzle is unlocked */
    /* E :69-85 newstar (STUB: objects); Star state */
    if (af_is(p, AF_STAR)) {
        p->camera_zoom = 100;
        if (p->yspeed > 7)
            p->yspeed *= 0.95;
    }
    /* :81-84 `!_root.Fluddpow == ""` is always false (player.md section 10 item 3): dead code */
    /* F :86-94 jump buffer */
    if (!p->last_jump_press && KEY(PKEY_UP))
        p->jump_press = 7;
    else
        p->jump_press = p->jump_press - 1;
    p->last_jump_press = KEY(PKEY_UP);

    if (p->air) {
        /* G :95-289 air */
        if (p->water) {
            /* :97-113 swimming gravity. STUB (water) */
        } else {
            p->yspeed += p->gravity;
            if (p->power_timer != 0 && p->wingcap && p->yspeed > 3) {
                p->yspeed -= p->gravity / 6;
                p->fallingyspeed = gf(p->yspeed, p->gravity / 4.5, 1.07);
            } else
                p->fallingyspeed = gf(p->yspeed, p->gravity / 5, 1.05);
            if (p->yspeed > 0) {
                if (!p->attack && p->yspeed > 7) {
                    p->fallcount++;
                    /* Hover resets the fall counters: STUB (FLUDD) */
                    if (p->fallingyspeed >= 15 && p->air && p->yspeed > 15 && p->fallingsfx != 1) {
                        p->hurtfallcount++;
                        p->hurtfallcount = amin(p->hurtfallcount, 7);
                        if (p->hurtfallcount >= 5)
                            p->fallingsfx = 1; /* "Mario-Fall": STUB (sounds) */
                    }
                } else
                    p->fallcount = as_round(p->fallcount / 2);
                p->yspeed = gf(p->yspeed, p->gravity / 5, 1.05);
            } else {
                p->fallcount = 0;
                p->hurtfallcount--;
                p->hurtfallcount = amax(p->hurtfallcount, 0);
            }
        }
        p->yspeed = gf(p->yspeed, 0, 1.001);
        p->xspeed = gf(p->xspeed, 0, 1.001);
        if (!p->attack) {
            if (!p->water)
                p->frame = p->yspeed > 2 ? 4 : 3;
            if ((!KEY(PKEY_DOWN) && !KEY(PKEY_Z)) || !p->air)
                p->divewaitcount -= 3;
            p->divewaitcount -= 1;
            if (KEY(PKEY_Z) && (!p->water || p->metal) && p->divewaitcount <= 0 &&
                !plat(p, w, cx(p), cy(p) + 5) && !bplat(p, w, cx(p), cy(p) + 5)) {
                p->yspeed = 0;
                p->xspeed = 0;
                p->attack = 1;
                p->attack_frame = AF_GROUND;
            }
            if (KEY(PKEY_DOWN) && (!p->water || p->metal) && p->divewaitcount <= 0) {
                p->attack = 1;
                if (p->xscale < 0)
                    p->xspeed -= (p->xspeed - 35) / 5;
                else
                    p->xspeed -= (p->xspeed + 35) / 5;
                if (p->wingcap) {
                    p->attack_frame = AF_FLYING;
                    p->yspeed *= 0.5;
                } else {
                    p->attack_frame = AF_DIVE;
                    p->yspeed += 3;
                    /* "Mario-Dive" (Luigi picks a voice with random(2)): STUB (sounds) */
                }
            }
            if (KEY(PKEY_RIGHT) && p->controll) {
                p->xspeed -= amin((p->xspeed - 5) / (20.0 / 3), 0);
                p->xscale = -100;
                /* Hover lean: STUB (FLUDD) */
            }
            if (KEY(PKEY_LEFT) && p->controll) {
                p->xspeed -= amax((p->xspeed + 5) / (20.0 / 3), 0);
                p->xscale = 100;
            }
            /* :218-253 KeyTapRIGHT/LEFT: Wii mouse only, always false off the Wii */
        }
        /* :275-286 jump out of the water surface. STUB (water) */
        p->runcount = 0;
        p->runtap = 0;
    } else {
        /* G' :290-616 ground */
        p->fallingsfx = 0;
        p->doublejumpcount--;
        p->doublejumpcount = amax(p->doublejumpcount, 0);
        if (p->doublejumpcount == 0)
            p->doublejump = 0;
        /* :299-314 Ice / Puddle probes at (x, y + 3). STUB (ice, puddle): never set. */
        p->ice = 0;
        p->puddle = 0;
        if (p->frame == 3 || p->frame == 4)
            p->frame = 1;
        fall_squish(p);
        p->yspeed = amin(0, p->yspeed);
        if (!p->puddle && !p->ice && !(af_is(p, AF_DIVE) && p->attack)) {
            if (p->stun_time == 0)
                p->xspeed = gf(p->xspeed, 0.3, 1.15);
            else
                p->xspeed = gf(p->xspeed, 0.15, 1.075);
        } else {
            if (af_is(p, AF_DIVE) && p->attack && !p->ice && !p->puddle) {
                if (p->stun_time == 0)
                    p->xspeed = gf(p->xspeed, 0.2, 1.05);
                else
                    p->xspeed = gf(p->xspeed, 0.1, 1.025);
            }
            if (p->attack && af_is(p, AF_DIVE) && !p->ice && p->puddle) {
                if (p->stun_time == 0)
                    p->xspeed = gf(p->xspeed, 0.1, 1.015);
            }
            if (!(p->attack && af_is(p, AF_DIVE)) && p->puddle) {
                if (p->stun_time == 0)
                    p->xspeed = gf(p->xspeed, 0.15, 1.07);
                else
                    p->xspeed = gf(p->xspeed, 0.075, 1.035);
            }
            if (p->attack && af_is(p, AF_DIVE) && p->ice) {
                if (p->stun_time == 0)
                    p->xspeed = gf(p->xspeed, 0.04, 1.007);
                else
                    p->xspeed = gf(p->xspeed, 0.02, 1.0035);
            }
            if (!(p->attack && af_is(p, AF_DIVE)) && p->ice) {
                if (p->stun_time == 0)
                    p->xspeed = gf(p->xspeed, 0.05, 1.01);
                else
                    p->xspeed = gf(p->xspeed, 0.025, 1.005);
            }
        }
        /* :386-390 Puddle refill (STUB: FLUDD); Power = TotalPower */
        p->power = 100;
        /* :391-433 run detection (double tap) */
        p->runcount--;
        if (p->runcount <= 0 || is_nan(p->runcount)) {
            p->runcount = 0;
            p->runtap = 0;
        }
        if (!p->attack && p->controll && p->spinattackcounter <= 1) {
            if (p->runtap == 0) {
                if (KEY(PKEY_RIGHT)) {
                    p->runcount = 9;
                    p->runtap = 1;
                }
                if (KEY(PKEY_LEFT)) {
                    p->runcount = 9;
                    p->runtap = 2;
                }
            } else {
                if (!KEY(PKEY_RIGHT) && p->runtap == 1)
                    p->runtap = 3;
                if (!KEY(PKEY_LEFT) && p->runtap == 2)
                    p->runtap = 4;
                if (KEY(PKEY_RIGHT) && p->runtap == 3) {
                    p->attack = 1;
                    p->attack_frame = AF_RUN;
                }
                if (KEY(PKEY_LEFT) && p->runtap == 4) {
                    p->attack = 1;
                    p->attack_frame = AF_RUN;
                }
            }
        }
        /* :434-509 walking, slide start */
        if (!p->attack && p->controll) {
            if (KEY(PKEY_RIGHT)) {
                p->frame = 2;
                if (p->ice)
                    p->xspeed += 1.2 / 5;
                else if (p->puddle)
                    p->xspeed += 1.2 / 2.2;
                else
                    p->xspeed += 1.2;
                p->xscale = -100;
            }
            if (KEY(PKEY_LEFT)) {
                p->frame = 2;
                if (p->ice)
                    p->xspeed -= 1.2 / 5;
                else if (p->puddle)
                    p->xspeed -= 1.2 / 2.2;
                else
                    p->xspeed -= 1.2;
                p->xscale = 100;
            }
            /* KeyTapRIGHT/LEFT: Wii only */
            if (KEY(PKEY_DOWN)) {
                p->attack = 1;
                p->attack_frame = AF_DIVE;
            }
        }
        /* :510-513 `attackFrame !== "Land"`: the state is "land", so any attack clears it */
        if (p->attack)
            p->doublejump = 0;
        /* :514-615 jumps */
        if (!p->attack) {
            /* :516-522 Metal Mario underwater jump. STUB (water, caps) */
            if (KEY(PKEY_UP) && p->jump_press > 0 && p->controll && !p->squish && p->yspeed >= -3 && !p->water) {
                p->attack = 0;
                p->lockon = 0;
                /* puddle splash sound: STUB */
                if (p->doublejump == 0) {
                    p->yspeed = amin(-p->jumpspeed, p->yspeed);
                    p->doublejumpcount = 9;
                    (void)rng_random(p->rng, 2); /* "Mario Jump-1" or "-1b": keeps the seed in step */
                } else if (p->doublejump == 1) {
                    p->yspeed = amin(-p->jumpspeed - 2.5, p->yspeed);
                    p->doublejumpcount = 9;
                } else if (m_fabs(p->xspeed) > 3) {
                    p->attack = 1;
                    p->attack_frame = AF_FRONTFLIP;
                    p->yspeed = amin(-p->jumpspeed - 5, p->yspeed);
                    if (p->xscale < 0)
                        p->xspeed -= (p->xspeed - 15) / 5;
                    else
                        p->xspeed -= (p->xspeed + 15) / 5;
                    p->doublejumpcount = 0;
                    p->doublejump = -1;
                }
                if (p->doublejump >= 3)
                    p->doublejump = 0;
                p->doublejump++;
                p->frame = 3;
            }
        }
    }
    /* H :617-663 spin input */
    p->spinattackcount--;
    if (p->spinattackcount <= 0) {
        p->spinattackcount = 0;
        p->spincount = 0;
        p->spinattackcounter = 0;
    }
    if (KEY(PKEY_RIGHT) && !KEY(PKEY_LEFT)) {
        if (p->spincount != 'R') {
            if (p->spinattackcounter < 1 || p->spinattackcount > 0) {
                p->spinattackcounter++;
                p->spinattackcount = 15 - p->spinattackcounter * 3;
            }
        }
        p->spincount = 'R';
    }
    if (KEY(PKEY_LEFT) && !KEY(PKEY_RIGHT)) {
        if (p->spincount != 'L') {
            if (p->spinattackcounter < 1 || p->spinattackcount > 0) {
                p->spinattackcounter++;
                p->spinattackcount = 11 - p->spinattackcounter;
            }
        }
        p->spincount = 'L';
    }
    if ((KEY(PKEY_SPIN) || p->spinattackcounter >= 4) && !p->attack && p->yspeed > -3) {
        p->attack_frame = AF_SPIN;
        p->attack = 1;
        p->spinattackcount = 0;
        p->spincount = 0;
        p->spinattackcounter = 0;
    }
    if (p->spinattackcounter >= 3 && (af_is(p, AF_SPIN) || af_is(p, AF_DIVESPIN) || af_is(p, AF_SLINGSTAR)) && p->attack) {
        p->clip_speed *= 0.8;
        p->clip_speed += 15;
        p->spinattackcount = 0;
        p->spincount = 0;
        p->spinattackcounter = 0;
    }
    /* I :664-671 rocket `waterblast`: STUB (FLUDD) */
    /* J :672-698 swim animation frames: only in water. STUB (water) */
    /* K :699-830 Up/Down in the air; swim strokes, Hover, Turbo (STUB: water, FLUDD) */
    if (!p->attack && p->controll && !p->playpause) {
        if (KEY(PKEY_UP) && (p->air || (p->water && !p->playpause)))
            p->yspeed -= 0.1;
        if (KEY(PKEY_DOWN))
            p->yspeed += 0.1;
    }
    /* L :831-841 */
    if ((p->frame == 5 || p->frame == 6) && !p->water)
        p->frame = p->air ? 4 : 1;
    /* M :842-895 breath. STUB (water): the dry branch only */
    p->underwatercount = 0;
    p->abovewatercount++;
    if (p->abovewatercount > 8) {
        p->abovewatercount = 0;
        p->water_hp += 1;
        p->water_hp = amin(p->water_hp, 8);
    }
    /* N :896-943 FLUDD while diving or front-flipping: STUB (FLUDD) */
    /* O :944-963 lava: STUB (lava) */
    /* P :964-991 crush: STUB (crush). Squish stays false and _yscale 100. */
    p->anti_squish = amax(p->anti_squish, 0);
    /* Q :992-999 */
    if (p->playpause && p->water)
        p->yspeed = 0;
    if (!KEY(PKEY_SPACE)) /* Fluddpow !== "H" */
        p->power += 1;

    /* R :1000-1182 collision and integration */
    repeats = m_ceil((m_fabs(p->yspeed) + m_fabs(p->xspeed)) / 5);
    if (is_nan(repeats))
        repeats = 0;
    repeats = amin(repeats, 50);
    repeats = amax(repeats, 1);
    for (i = 1; i <= repeats; i++)
        substep(p, w, repeats);

    /* S :1183-1199 tilt */
    if (!p->air)
        char_rotation_code(p, w);
    else {
        p->icedive = 0;
        if (!p->attack || !af_is(p, AF_SLINGSTAR))
            p->rotation_prop = norm_rot(gf(p->rotation_prop, 3, 1.3));
    }
    if (!p->attack || !af_is(p, AF_SLINGSTAR)) {
        p->rotation_prop = norm_rot(amax(p->rotation_prop, -30));
        p->rotation_prop = norm_rot(amin(p->rotation_prop, 30));
    }
    /* T :1200-1205 */
    if (p->char_hp <= 0 && !(p->attack && (dying(p) || af_is(p, AF_NONE) || af_is(p, AF_HURT1) ||
                                           af_is(p, AF_HURT2) || af_is(p, AF_HURT3))) && !p->playpause) {
        p->attack = 1;
        p->attack_frame = AF_FAINT;
        p->yscale = 100;
    }
    /* U :1206-1286 Vanish Cap ground, power-up colours of Char: STUB (caps) */
    p->jumpspeed = 10; /* _root.Mariojumpspeed */
    /* V :1287-1298 step sound, W :1299-1315 power-up timer: STUB */

    /* X :1316-1339 animation selection */
    if ((special_state(p->attack_frame) && p->attack) || p->playpause || af_is(p, AF_NONE)) {
        if ((!keeps_velocity(p->attack_frame) && p->attack) || p->playpause || af_is(p, AF_NONE)) {
            p->yspeed = -p->gravity;
            if (p->water)
                p->yspeed = 0;
            p->xspeed = 0;
        }
        if (!p->playpause || af_is(p, AF_BOSSCINEMA) || af_is(p, AF_TALK) || af_is(p, AF_UNLOCKDOOR))
            clip_goto(p, af_label_cf[p->attack_frame]);
    } else if (!p->attack) {
        /* gotoAndStop(Fluddpow + frame): "1".."4" are frame numbers, swim1/swim2 labels */
        clip_goto(p, p->frame <= 4 ? p->frame : p->frame == 5 ? 10 : 11);
    } else
        clip_goto(p, af_label_cf[p->attack_frame]); /* Fluddpow + attackFrame */
    /* Y :1340 _root.CharXscale = Char._xscale (kept in p->xscale) */
}

/* _root.MoveAllPlats (src/as/frame_2/DoAction_2.as:63-101): layers and Char together */
static void move_all_plats(Player *p, double yamount, double xamount)
{
    xamount = as_round(xamount * 10) / 10;
    yamount = as_round(yamount * 10) / 10;
    if (m_fabs(yamount) > 0.1 || m_fabs(xamount) > 0.1) {
        p->lay_ty = to_twips((double)p->lay_ty / 20.0 + yamount, p->lay_ty);
        p->lay_tx = to_twips((double)p->lay_tx / 20.0 + xamount, p->lay_tx);
        set_cy(p, cy(p) + yamount);
        set_cx(p, cx(p) + xamount);
    }
}

/* CharCode's camera (src/as/frame_3/DoAction.as:314-436), with Camcenter == Char */
static void camera(Player *p, const World *w)
{
    double camy, camx;
    int count;
    camy = (-cy(p) + p->cam_ychange) / p->camspeed;
    camx = (-cx(p) + p->cam_xchange) / p->camspeed;
    if (p->air)
        p->cam_ychange = (80 - p->cam_ychange) / 10;
    else
        p->cam_ychange = (50 - p->cam_ychange) / 10;
    p->cam_xchange = -p->cam_xchange / 10;
    camy -= p->yspeed / 4;
    camx -= p->xspeed / 4;
    /* Turbo lead (STUB: FLUDD), Flying lead, Lava: */
    if (p->attack && af_is(p, AF_FLYING)) {
        camx -= p->xspeed * 1.5 - p->xscale / 40;
        camy -= p->yspeed * 1.5;
    }
    if (p->attack && af_is(p, AF_LAVA))
        camy = 0; /* (-_root._Y) / 500, _root._y is 0 */
    camy = amax(-p->max_camspeed, camy);
    camy = amin(p->max_camspeed, camy);
    camx = amax(-p->max_camspeed, camx);
    camx = amin(p->max_camspeed, camx);
    p->camera_zoom = amin(p->maxzoomin, p->camera_zoom);
    p->camera_zoom = amax(p->maxzoomout, p->camera_zoom);
    p->camera_zoom2 += as_round(p->camera_zoom - p->camera_zoom2) / 20;
    p->coursescale2 = gf(p->coursescale2, 3, 1.01);
    p->coursescale = p->coursescale2 + p->camera_zoom2;
    if (p->camspeed > 1) {
        if (hit_stage(p, w, HIT_CAMEDGE, 225, 300 - amin(camy, 0) + 1))
            camy = amax(-1, camy);
        if (hit_stage(p, w, HIT_CAMEDGE, 225, -amax(camy, 0) - 1) && p->camspeed > 1)
            camy = amin(1, camy);
        if (hit_stage(p, w, HIT_CAMEDGE, 450 - amin(camx, 0) + 1, 150))
            camx = amax(-1, camx);
        if (hit_stage(p, w, HIT_CAMEDGE, -amax(camx, 0) - 1, 150))
            camx = amin(1, camx);
        count = 0;
        while (hit_stage(p, w, HIT_CAMEDGE, 225, 300 - count))
            if (++count > 50)
                break;
        move_all_plats(p, count, 0);
        count = 0;
        while (hit_stage(p, w, HIT_CAMEDGE, 225, count))
            if (++count > 50)
                break;
        move_all_plats(p, -count, 0);
        count = 0;
        while (hit_stage(p, w, HIT_CAMEDGE, 450 - count, 150))
            if (++count > 50)
                break;
        move_all_plats(p, 0, count);
        count = 0;
        while (hit_stage(p, w, HIT_CAMEDGE, count, 150))
            if (++count > 50)
                break;
        move_all_plats(p, 0, -count);
    }
    /* nullCam is never set by the player */
    if (m_fabs(camy) < 1)
        camy = 0;
    if (m_fabs(camx) < 1)
        camx = 0;
    move_all_plats(p, camy, camx);
    p->camspeed = 10;
    p->max_camspeed = 1200;
}

/* CharCode (src/as/frame_3/DoAction.as:215-437) and the scripts its gotos reached */
void player_engine(Player *p, unsigned keys, const World *w)
{
    p->keys = keys;
    /* :217-261 sound, Power/WaterAmount clamps, coins and HP: STUB (FLUDD, HUD, damage) */
    p->power = amax(amin(p->power, 100), 0);
    p->course_scale_now = p->coursescale; /* Course._xscale = _yscale = coursescale */
    /* :262-308 hitbox (Mario, no FLUDD: tall 34; 40 with FLUDD) */
    p->tall = 34;
    if (p->attack && af_is(p, AF_DIVE)) {
        p->tall = 25;
        p->wide = 8;
    } else
        p->wide = 10;
    if (!p->pause_game) {
        unpaused_char_engine(p, w);
        p->controll = 1;
    }
    camera(p, w);
    run_clip_scripts(p);
    /* The frame is drawn: later hitTests see this layer position and scale. */
    p->rlay_tx = p->lay_tx;
    p->rlay_ty = p->lay_ty;
    p->drawn = p->course_scale_now != 0;
}

void player_step(Player *p, unsigned keys, const World *w)
{
    player_pre(p, keys, w);
    player_engine(p, keys, w);
}

/* StartChar (src/as/frame_3/DoAction.as:1-212) for Mario, layers at (0, 0) */
void player_init(Player *p, double x, double y, double facing, Rng *rng)
{
    unsigned char *b = (unsigned char *)p;
    unsigned n;
    for (n = 0; n < sizeof *p; n++)
        b[n] = 0;
    p->rng = rng;
    p->char_tx = to_twips(x, 0);
    p->char_ty = to_twips(y, 0);
    p->xscale = facing;
    p->yscale = 100;
    p->frame_alpha = 100;
    p->tall = 35;
    p->wide = 10;
    p->air = 1;
    p->frame = 1;
    p->lockon = 1;
    p->attack_frame = AF_EMPTY;
    p->can_change_fludd = 1;
    p->divewaitcount = 7;
    /* never initialised by StartChar: undefined */
    p->runcount = as_nan();
    p->fallingyspeed = as_nan();
    p->rotation = p->groundrot = p->speedslide = as_nan();
    /* _root */
    p->controll = 1;
    p->jump_press = 0; /* false */
    p->jumpspeed = 10;
    p->gravity = 1;
    p->char_hp = 8;
    p->water_hp = 8;
    p->power = 100;
    p->water_amount = 0;
    p->camera_zoom = 100;
    p->camera_zoom2 = 100;
    p->coursescale2 = 0; /* f - 100 with f = 100: the Course is drawn at scale 0 on frame 1 */
    p->coursescale = 0;
    p->cam_ychange = 50;
    p->cam_xchange = 0;
    p->camspeed = as_nan(); /* first set at the end of the first CharCode */
    p->max_camspeed = as_nan();
    p->maxzoomin = 200;
    p->maxzoomout = 50;
    p->clip_speed = as_nan();
    /* charClip at frame 1 with its child 1093; the child's frame 1 script runs now */
    p->cf = 1;
    child_create(p, 1);
    p->child_gen = 0;
    child_script(p, 1);
}

int player_body_box(const Player *p, double *xmin, double *ymin, double *xmax, double *ymax)
{
    /* sprite 921 frame 1: shape 84 (x -250..250, y -199.95..-140.25) at scale
     * (0.113006591796875, 0.9463958740234375), y + 132.75 */
    const double sx0 = -250 * 0.113006591796875, sx1 = 250 * 0.113006591796875;
    const double sy0 = -199.95 * 0.9463958740234375 + 132.75, sy1 = -140.25 * 0.9463958740234375 + 132.75;
    const ClipFrame *f;
    double r, cs, sn, ax, ay, X, Y, px[4], py[4];
    int i;
    if (p->cf < 1 || p->cf > 94)
        return 0;
    f = &clip_frames[p->cf];
    if (!f->has_body)
        return 0;
    px[0] = sx0; py[0] = sy0;
    px[1] = sx1; py[1] = sy0;
    px[2] = sx0; py[2] = sy1;
    px[3] = sx1; py[3] = sy1;
    r = rad(p->rotation_prop);
    cs = m_cos(r);
    sn = m_sin(r);
    for (i = 0; i < 4; i++) {
        /* body in charClip, charClip in Char (y scale 1.00115966796875, y - 3) */
        X = px[i] * f->bsx + f->btx;
        Y = (py[i] * f->bsy + f->bty) * 1.00115966796875 - 3;
        /* Char: scale, rotation, translation */
        ax = X * p->xscale / 100;
        ay = Y * p->yscale / 100;
        X = ax * cs - ay * sn + cx(p);
        Y = ax * sn + ay * cs + cy(p);
        if (i == 0 || X < *xmin) *xmin = X;
        if (i == 0 || X > *xmax) *xmax = X;
        if (i == 0 || Y < *ymin) *ymin = Y;
        if (i == 0 || Y > *ymax) *ymax = Y;
    }
    return 1;
}
