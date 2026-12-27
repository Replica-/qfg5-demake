// battle.cpp - replaces the live fighting with a separate battle screen in the manner of Quest for Glory 3.
//
// When monsters go after the hero, the field is frozen and everyone who is attacking is taken into the
// battle. Hits are worked out with the engine's own attack and armour code, and the results are handed back
// through its own "take a hit" functions, so deaths, loot, experience and quest events happen as usual.
//
// The hero, the control panels and the backdrops are QFG3's; the monsters are the game's own models.
#include <windows.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <algorithm>
#include <map>
#include <utility>
#include <vector>
#include "qfg4.h"
#include "shared.h"

typedef unsigned char u8;
typedef unsigned short u16;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

// ---- engine layout -------------------------------------------------------------------------
static void* engine() { return *(void**)0x5665B8; }
static void* manager() { return *(void**)0x566540; }   // of monsters: +8 first one
static void* heroData() { return *(void**)0x568088; }  // +80 hero's stats
static void* inventory() { return *(void**)0x568054; }
enum { ENG_COLOR = 0x88, ENG_PITCH = 0x8C, ENG_ZBUF = 0xAC, ENG_VIEW = 0x120, ENG_HERO = 0x144 };
// Actors. The "character" part, which attack descriptions and targets refer to, starts at +10.
enum { ACT_NEXT = 0x08, ACT_CHAR = 0x10, ACT_KIND = 0x2C, ACT_MODEL = 0x30, ACT_YAW = 0x58, ACT_BRAIN = 0x280,
       ACT_SIDE = 0x35C, ACT_WEAPON = 0x3D4, ACT_TARGET = 0x4B4, ACT_STATS = 0x608 };
enum { BRAIN_STATE = 0x7C, STATE_DEAD = 0x8000, ACT_POS = 0x40, ACT_CELL = 0x80, ACT_ALERT = 0x2EC, ACT_AWARE = 0x5C8, CAN_AIM = 0x20 };
enum { ST_HPMAX = 0x48, ST_HP = 0x4C, ST_SP = 0x50, ST_MP = 0x54 };

bool heroDead() {
    void *d = heroData(), *stats = d ? at<void*>(d, 0x80) : 0;
    return stats && at<int>(stats, ST_HPMAX) > 0 && at<int>(stats, ST_HP) <= 0;
}
enum { STAT_STR, STAT_INT, STAT_AGI, STAT_VIT, STAT_LUCK, STAT_ATTACK = 6, STAT_DEFENCE, STAT_MAGIC };
enum { MDL_NUMBER = 0x08, MDL_SKELETON = 0x0C, MDL_ZBUF = 0x24, MDL_VIEW = 0x38, MDL_RECT = 0x3C, MDL_VISIBLE = 0x4C, MDL_HIDDEN = 0x50,
       MDL_CHANNEL = 0x88, MDL_CHILDREN = 0xA0, MDL_POS = 0x140, MDL_YAW = 0x158 };

template <class R> static R call0(void* o, int slot) {
    return ((R(__thiscall*)(void*))(*(void***)o)[slot / 4])(o);
}
template <class R> static R call1(void* o, int slot, int a) {
    return ((R(__thiscall*)(void*, int))(*(void***)o)[slot / 4])(o, a);
}
template <class R> static R call3(void* o, int slot, int a, int b, int c) {
    return ((R(__thiscall*)(void*, int, int, int))(*(void***)o)[slot / 4])(o, a, b, c);
}
template <class R> static R call2(void* o, int slot, int a, int b) {
    return ((R(__thiscall*)(void*, int, int))(*(void***)o)[slot / 4])(o, a, b);
}

struct Attack {
    int type, damage, skill, pad;
    double dx, dy;
    void* from;  // character
    int weapon;
    int more[8];
};

typedef int(__fastcall* TakeHitFn)(void* self, void* edx, Attack* a, int cause);
static TakeHitFn origHeroHit;
typedef void(__fastcall* MarkDirtyFn)(void* view, void* edx, const RECT* r);
static MarkDirtyFn origMarkDirty;

static struct { bool on, trace, everyone, frail, noWay, noBows, soon; int might, excluded[16], excludedCount; DWORD grace; double close; int health; DWORD delay; } cfg;
static bool g_drawing;       // our own model drawing must not touch the room's repaint list
static DWORD g_quietUntil;   // no battle before this, after running away
static DWORD g_firstSeen, g_lastSeen;  // since when, and until when, someone has been at him
static std::map<void*, DWORD> g_struck;  // monster -> when it last struck at him in the field
static std::map<void*, DWORD> g_seen;  // monster -> when it last went for the hero

static int stat(void* stats, int i) { return call1<int>(stats, 0x28, i); }
static int maxSp(void* s) { return (at<int>(s, 0x14) + at<int>(s, 0x10)) / 2; }
static int maxMp(void* s) { return at<int>(s, 0x28) ? (at<int>(s, 0x28) * 2 + at<int>(s, 0x0C)) / 3 : 0; }

static int rnd(int n) {
    static unsigned seed = GetTickCount();
    seed = seed * 214013 + 2531011;
    return n > 0 ? (int)((seed >> 16 & 0x7FFF) % n) : 0;
}

static bool excluded(int kind) {
    for (int i = 0; i < cfg.excludedCount; i++)
        if (cfg.excluded[i] == kind) return true;
    return false;
}

// ---- monster animations --------------------------------------------------------------------
// Made with tools/monsters.py: ready, attacks, hurt, dodge, death, walk or run, counted from the model's first animation.
struct Moves { int kind, ready, attack[4], hurt, dodge, death, walk; };
static const Moves g_moves[] = {
    {69, 9, {12, -1, -1, -1}, 8, 3, 1, 20},   {74, 8, {0, 12, -1, -1}, 6, 4, 2, 18},    {75, 8, {0, 11, -1, -1}, 6, 4, 2, 1},
    {76, 0, {0, 1, -1, -1}, 5, 2, 6, -1},     {79, 0, {3, 9, -1, -1}, 4, 6, 5, 0},     {80, 0, {1, 2, 12, 13}, 15, 6, 4, 3},
    {81, 9, {2, 3, -1, -1}, 8, 5, 4, 10},     {82, 9, {1, 12, -1, -1}, 7, 4, 3, 10},    {83, 6, {9, 10, 11, -1}, 8, 4, 0, 7},
    {84, 8, {0, 11, 12, -1}, 7, 5, 2, 1},    {85, 8, {1, 11, 12, -1}, 7, 4, 2, 0},    {86, 5, {4, 6, -1, -1}, 3, -1, 1, 0},
    {87, 5, {4, 6, -1, -1}, 3, -1, 1, 0},    {88, 5, {4, 6, -1, -1}, 3, -1, 1, 0},    {89, 7, {10, 11, -1, -1}, 6, 0, 4, 3},
    {90, 7, {10, 11, -1, -1}, 6, 0, 4, 3},   {91, 7, {10, 11, -1, -1}, 6, 0, 4, 3},   {92, 7, {10, 11, -1, -1}, 6, 0, 4, 3},
    {93, 7, {10, 11, -1, -1}, 6, 0, 4, 3},   {94, 7, {10, 11, -1, -1}, 6, 0, 4, 3},   {102, 6, {0, 7, -1, -1}, 5, 3, 2, 1},
    {95, 2, {4, 3, -1, -1}, 11, 7, 8, 0},    {96, 0, {2, 1, -1, -1}, 7, -1, 5, 0},     {97, 9, {6, 7, 8, -1}, 5, 3, 1, 10},
    {0, -1, {-1, -1, -1, -1}, -1, -1, -1, -1},  // anything else keeps the pose it had and lunges
};

// The attacks above that are spells or fiery breath and work from where the monster stands.
enum { ARCHER = 74, ARCHER_SHOOTS = 11, ARCHER_BOW = 17 };  // the invaders carry either sword and shield or a bow
static bool fromAfar(int kind, int anim) {
    switch (kind) {
    case 76: return anim == 0 || anim == 1;
    case 79: return anim == 9;
    case 81: return anim == 3;
    case 83: return anim >= 9 && anim <= 11;
    case 85: return anim == 12;
    }
    return false;
}

// ---- sounds --------------------------------------------------------------------------------
// From the game's lists of what happens at which frame of an animation: first number and how many.
struct Cries { int kind, hurt, hurtCount, death, deathCount, attack, attackCount; };
static const Cries g_cries[] = {
    {69, 60019, 2, 60355, 2, 0, 0},  {74, 60019, 2, 60355, 2, 0, 0},  {75, 60353, 2, 60355, 2, 0, 0},
    {79, 60652, 3, 60652, 2, 60268, 2}, {80, 60721, 4, 60724, 1, 60482, 4}, {81, 0, 0, 0, 0, 60482, 4},
    {82, 60721, 4, 60724, 1, 0, 0},  {83, 60556, 3, 60558, 1, 0, 0},  {84, 60553, 3, 60555, 1, 0, 0},
    {85, 60556, 3, 60558, 1, 0, 0},  {86, 60254, 4, 60257, 1, 0, 0},  {87, 60254, 4, 60257, 1, 0, 0},
    {88, 60254, 4, 60257, 1, 0, 0},  {89, 60382, 5, 60387, 2, 0, 0},  {90, 60360, 4, 60364, 1, 0, 0},
    {91, 60389, 4, 60393, 2, 0, 0},  {92, 60382, 5, 60387, 2, 0, 0},  {93, 60360, 4, 60364, 1, 0, 0},
    {94, 60389, 4, 60393, 2, 0, 0},  {95, 60725, 3, 60728, 1, 0, 0},  {96, 60725, 3, 60728, 1, 0, 0},
    {102, 60734, 2, 60738, 1, 0, 0},
    {10, 60277, 11, 60703, 1, 0, 0}, {20, 60225, 2, 60317, 1, 0, 0},  {25, 60284, 2, 60287, 1, 0, 0},  // the hero
    {0, 0, 0, 0, 0, 0, 0},
};
enum { SWISH = 60015, SWISHES = 4, ARROW_HITS = 60052, BOW = 60288 };
enum { SPELL_LANDS = 930, FIRE_CAST = 13, SPELL_CAST = 11 };  // QFG3's
static const int g_castSound[4] = {11, 942, 13, 943};

static int rnd(int n);
static void oneOf(int first, int count) { if (count) playGameSound(first + rnd(count)); }
static const Cries& cries(int kind) {
    const Cries* c = g_cries;
    while (c->kind && c->kind != kind) c++;
    return *c;
}

// The game's own table: what a weapon sounds like against flesh, armour, a shield, a metal or a wooden weapon.
enum { FLESH, ARMOUR, SHIELD, STEEL, WOOD };
static void impact(int weapon, int material) {
    int row = 6;
    for (const u16* p = (const u16*)0x5084E8; p[0]; p += 2)
        if (p[0] == (u16)(weapon + 0x7578)) {
            row = p[1];
            break;
        }
    if (row > 16) row = 6;
    playGameSound(((const u16*)0x556178)[(row * 5 + material) * 4 + rnd(4)]);
}

// A blade or an arrow turned aside. Most of what the table has for shields is a dull thud; these are its bright ones.
static void clang() {
    static const int ringing[] = {60001, 60003, 60010, 60008};
    playGameSound(ringing[rnd(4)]);
}

static bool onlyFromAfar(const Moves& m) {
    if (m.attack[0] < 0) return false;
    for (int a : m.attack)
        if (a >= 0 && !fromAfar(m.kind, a)) return false;
    return true;
}

static bool shootsFromAfar(const Moves& m) {
    for (int a : m.attack)
        if (fromAfar(m.kind, a)) return true;
    return false;
}

enum Act { READY, ATTACK, SHOOT, HURT, DODGE, DYING, DEAD };
struct Foe {
    void *actor, *who, *stats, *model;
    const Moves* moves;
    int hp, hpMax, wasAnim, wasFrame;
    double wasFade, wasPos[3], wasYaw;
    int wasChannel, wasHidden;
    double x, y, dist;       // where its feet stand (640x480) and how far off it is drawn
    double lift;             // how far above the ground it hovers
    Act act;
    int anim;                // of ATTACK or SHOOT
    bool archer;             // holds a bow: never comes near
    bool ranged;             // that, or it has nothing but spells: comes near only when nobody is left to fight hand to hand
    double gap;              // how much farther off than arm's length it is in the field: it walks up, or he to it
    double came;             // the gap in the field when the fight began
    RECT wasRect;            // where it was drawn there
    double range;            // an archer walks up to here and shoots
    bool away;               // there is no way to it, so it shoots from the background
    double unit;             // painted: of the screen's pixels to one of its picture's, at distance 1 (0 = not painted)
    DWORD joins;             // has not noticed the fight before this
    double nearness, size;   // 0 = at its place, 1 = right in front of the hero; height at its place
    DWORD since, next;       // start of the present action, time of the next attack
    DWORD hitAt;             // when the hero last hit it
    bool struck, swished;
    RECT box;                // on screen
    Attack last;             // the blow that killed it
};

// ---- the scene -----------------------------------------------------------------------------
enum { W = 640, H = 480 };
static HDC g_dc;
static u16* g_px;  // column 0 of the scene; a wide picture goes on for sideWidth() columns at both ends
static std::vector<u16> g_backdrop, g_z;
static HFONT g_font;
static u16* picture() { return g_px - sideWidth(); }

static u16 pack(int r, int g, int b) { return (u16)((r >> 3) << 11 | (g >> 2) << 5 | b >> 3); }

enum { ARMED = 900 };  // + kind of weapon: views of our own
static const qfg4::View* viewOf(int n) { return n >= ARMED ? qfg4::armedView(n - ARMED) : qfg3::view(n); }
static const qfg4::Cel* cel(int view, int loop, int n, const qfg4::View** v = 0) {
    const qfg4::View* p = viewOf(view);
    if (v) *v = p;
    if (!p || loop >= (int)p->loops.size() || n < 0 || n >= (int)p->loops[loop].cels.size()) return 0;
    return &p->loops[loop].cels[n];
}

// Position in QFG3's 320x200 screen, top left corner; every pixel becomes 2 x 2.4.
static void blit(int view, int loop, int n, double x, double y, double scale = 1, int clipW = 9999, bool grey = false) {
    const qfg4::View* v;
    const qfg4::Cel* c = cel(view, loop, n, &v);
    if (!c) return;
    double sx = 2 * scale, sy = 2.4 * scale, left = x * 2, top = y * 2.4;
    bool mirror = v->loops[loop].mirror;
    if (qfg4::painted(*c)) {
        double mx = qfg4::MARGIN * sx, my = qfg4::MARGIN * sy;
        RECT r = {max(-sideWidth(), (int)floor(left - mx)), max(0, (int)floor(top - my)),
                  min(W + sideWidth(), (int)(left + c->w * sx + mx) + 1), min((int)H, (int)(top + c->h * sy + my) + 1)};
        qfg4::Painting p(*c, mirror, left, top, sx, sy);
        if (grey) p.light = 0.5;
        if ((view >= 23 && view <= 28) || (view >= ARMED && qfg4::heroPainted())) p.fade = 9;  // these are cut off at the thighs
        qfg4::draw(p, g_px, g_w, r, sideWidth(), 0);
        return;
    }
    if (c->px.empty()) return;
    for (int py = max(0, (int)ceil(top - 0.5)); py < H; py++) {
        int cy = (int)((py + 0.5 - top) / sy);
        if (cy >= c->h) break;
        for (int px = max(-sideWidth(), (int)ceil(left - 0.5)); px < W + sideWidth(); px++) {
            int cx = (int)((px + 0.5 - left) / sx);
            if (cx >= c->w || cx >= clipW) break;
            int i = c->px[cy * c->w + (mirror ? c->w - 1 - cx : cx)];
            if (i == c->skip) continue;
            const u8* p = v->pal[i];
            g_px[py * g_w + px] = grey ? pack(p[0] / 3 + 25, p[1] / 3 + 25, p[2] / 3 + 25) : pack(p[0], p[1], p[2]);
        }
    }
}

// The same, standing on the view's anchor (bottom centre).
static void stand(int view, int loop, int n, double x, double y, double scale = 1) {
    if (const qfg4::Cel* c = cel(view, loop, n)) blit(view, loop, n, x + (c->dx - c->w / 2) * scale, y + (c->dy - c->h) * scale, scale);
}

static void fill(int x0, int y0, int x1, int y1, u16 c) {
    for (int y = max(0, y0); y < min((int)H, y1); y++)
        for (int x = max(-sideWidth(), x0); x < min(W + sideWidth(), x1); x++) g_px[y * g_w + x] = c;
}

static void text(int x, int y, const char* s, COLORREF c) {
    SelectObject(g_dc, g_font);
    SetBkMode(g_dc, TRANSPARENT);
    SetTextAlign(g_dc, TA_CENTER);
    SetTextColor(g_dc, 0);
    TextOutA(g_dc, x + 2, y + 2, s, (int)strlen(s));
    SetTextColor(g_dc, c);
    TextOutA(g_dc, x, y, s, (int)strlen(s));
    GdiFlush();
}

// The sky takes its colours from the place the fight is in: the two that stand out most in the upper part of
// the picture, each as dark or light as the painting is there.
struct Tint { double low[3], high[3]; };
static Tint placeColours(const std::vector<u16>& field) {
    enum { N = 5 };
    double c[N][3], sum[N][3];
    int count[N];
    std::vector<int> px;  // r, g, b...
    for (int y = 4; y < 260; y += 3)
        for (int x = 0; x < g_w; x += 3) {
            u16 p = field[y * g_w + x];
            int r = (p >> 11) * 255 / 31, g = (p >> 5 & 63) * 255 / 63, b = (p & 31) * 255 / 31;
            if (r + g + b < 60) continue;  // black says nothing
            px.push_back(r), px.push_back(g), px.push_back(b);
        }
    size_t n = px.size() / 3;
    Tint t = {{60, 40, 110}, {150, 60, 60}};
    if (n < 200) return t;
    for (int i = 0; i < N; i++)
        for (int k = 0; k < 3; k++) c[i][k] = px[(n * (2 * i + 1) / (2 * N)) * 3 + k];
    for (int pass = 0; pass < 8; pass++) {
        memset(sum, 0, sizeof sum);
        memset(count, 0, sizeof count);
        for (size_t j = 0; j < n; j++) {
            int best = 0;
            double near2 = 1e9;
            for (int i = 0; i < N; i++) {
                double d = 0;
                for (int k = 0; k < 3; k++) d += (px[j * 3 + k] - c[i][k]) * (px[j * 3 + k] - c[i][k]);
                if (d < near2) near2 = d, best = i;
            }
            count[best]++;
            for (int k = 0; k < 3; k++) sum[best][k] += px[j * 3 + k];
        }
        for (int i = 0; i < N; i++)
            for (int k = 0; k < 3 && count[i]; k++) c[i][k] = sum[i][k] / count[i];
    }
    auto hue = [&](int i, int k) { return c[i][k] - (c[i][0] + c[i][1] + c[i][2]) / 3; };
    auto strength = [&](int i) { return (fabs(hue(i, 0)) + fabs(hue(i, 1)) + fabs(hue(i, 2))) / (30 + c[i][0] + c[i][1] + c[i][2]); };
    int first = 0, second = -1;
    auto score = [&](int i) { return sqrt((double)count[i] / n) * (0.12 + strength(i)); };
    for (int i = 1; i < N; i++)
        if (score(i) > score(first)) first = i;
    double best = -1;
    for (int i = 0; i < N; i++) {
        double apart = 0;
        for (int k = 0; k < 3; k++) apart += fabs(c[i][k] / (1 + c[i][0] + c[i][1] + c[i][2]) - c[first][k] / (1 + c[first][0] + c[first][1] + c[first][2]));
        if (i != first && count[i] && score(i) * (0.1 + apart) > best) best = score(i) * (0.1 + apart), second = i;
    }
    if (second < 0) second = first;
    double a = c[first][0] + c[first][1] + c[first][2], b = c[second][0] + c[second][1] + c[second][2];
    if (a > b) std::swap(first, second);
    for (int k = 0; k < 3; k++) t.low[k] = c[first][k], t.high[k] = c[second][k];
    for (double* q : {t.low, t.high}) {  // stronger than in the room, or a sky of rock would be grey
        double m = (q[0] + q[1] + q[2]) / 3;
        for (int k = 0; k < 3; k++) q[k] = max(0.0, m + (q[k] - m) * 1.7);
    }
    if (cfg.trace) logf("battle: colours of room %d: %.0f,%.0f,%.0f and %.0f,%.0f,%.0f", g_room, t.low[0], t.low[1], t.low[2], t.high[0], t.high[1], t.high[2]);
    return t;
}

static u16 tinted(const u8* p, const Tint& t) {
    double light = p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11, v = max(p[0], max(p[1], p[2])) / 255.0, share = min(1.0, v * 1.4), q[3], sum = 1;
    for (int k = 0; k < 3; k++) q[k] = t.low[k] + (t.high[k] - t.low[k]) * share;
    sum += q[0] * 0.3 + q[1] * 0.59 + q[2] * 0.11;
    double want = (light + v * 255) / 2;  // the paintings are red and blue, which look darker than they are
    for (int k = 0; k < 3; k++) q[k] = min(255.0, q[k] * want / sum);
    return pack((int)q[0], (int)q[1], (int)q[2]);
}

static bool prepareScreen(const std::vector<u16>& field) {
    if (!g_dc) {
        struct { BITMAPINFOHEADER h; DWORD mask[3]; } bi = {{40, g_w, -H, 1, 16, BI_BITFIELDS}, {0xF800, 0x7E0, 0x1F}};
        HBITMAP bmp = CreateDIBSection(0, (BITMAPINFO*)&bi, DIB_RGB_COLORS, (void**)&g_px, 0, 0);
        if (!bmp) return false;
        g_px += sideWidth();
        g_dc = CreateCompatibleDC(0);
        SelectObject(g_dc, bmp);
        SetViewportOrgEx(g_dc, sideWidth(), 0, 0);
        g_font = CreateFontA(-22, 0, 0, 0, FW_BOLD, 0, 0, 0, ANSI_CHARSET, 0, 0, NONANTIALIASED_QUALITY, 0, "Georgia");
    }
    static const int pics[] = {550, 555, 560};
    qfg4::View pic;
    if (!qfg3::picture(pics[rnd(3)], pic)) return false;
    const qfg4::Cel& c = pic.loops[0].cels[0];
    g_backdrop.resize(g_w * H);
    Tint tint = placeColours(field);
    u16 colours[256];
    for (int i = 0; i < 256; i++) colours[i] = tinted(pic.pal[i], tint);
    for (int y = 0; y < H; y++)
        for (int i = 0; i < g_w; i++) {
            int x = i - sideWidth();  // the painting is mirrored beyond its edges
            x = min(x < 0 ? -1 - x : x >= W ? 2 * W - 1 - x : x, W - 3);  // its last column is darker
            g_backdrop[y * g_w + i] = colours[c.px[min(c.h - 1, y * 5 / 12) * c.w + min(c.w - 1, x / 2)]];
        }
    return cel(23, 0, 0) && cel(24, 0, 0) && cel(550, 0, 0) && cel(552, 0, 0) && cel(553, 0, 1);
}

// ---- drawing a monster with the engine -----------------------------------------------------
static void setFrame(Foe& f, int anim, int frame) {
    void* skel = at<void*>(f.model, MDL_SKELETON);
    if (anim >= 0) ((void(__thiscall*)(void*, int))0x4DF850)(skel, anim);
    if (at<void*>(skel, 0x64) && frame >= 0) ((void(__thiscall*)(void*, int))0x4DF910)(skel, frame);
}

static void setFade(Foe& f, double v) {  // 0 = solid, 1 = gone; they fade in and out of the field
    ((void(__thiscall*)(void*, double))(*(void***)f.model)[0x40 / 4])(f.model, v);
}

static void setPose(Foe& f, int anim, double t) {
    setFrame(f, anim, -1);
    void* res = at<void*>(at<void*>(f.model, MDL_SKELETON), 0x64);
    void* data = res ? at<void*>(res, 0x1C) : 0;  // the ANM file: +1C number of frames
    int n = data ? at<int>(data, 0x1C) : 0;
    if (n > 0) setFrame(f, -1, max(0, min(n - 1, (int)(t * n))));
}

static void unionBox(void* m, RECT& out, bool& any) {
    if (at<int>(m, MDL_VISIBLE)) {
        RECT r = at<RECT>(m, MDL_RECT);
        if (any) UnionRect(&out, &out, &r);
        else out = r;
        any = true;
    }
    for (u8* c = at<u8*>(m, MDL_CHILDREN); c; c = at<u8*>(c, 8)) unionBox(c + 0x10, out, any);
}

// Every model, attachments included, has its own pointer to the depth buffer, which the transform leaves alone.
static void useDepth(void* m, void* z, std::vector<std::pair<void*, void*>>& was) {
    was.push_back(std::make_pair(m, at<void*>(m, MDL_ZBUF)));
    at<void*>(m, MDL_ZBUF) = z;
    for (u8* c = at<u8*>(m, MDL_CHILDREN); c; c = at<u8*>(c, 8)) useDepth(c + 0x10, z, was);
}

// Draws with a view of our own, looking slightly down. The engine keeps a second copy of the camera's
// position, so that stays where it is and only the direction changes.
static bool drawModel(Foe& f, double x, double y, double dist, int anim, double t, bool paint) {
    void *e = engine(), *mv = at<void*>(f.model, MDL_VIEW);
    if (!mv) return false;
    RECT v = at<RECT>(e, ENG_VIEW), wasView = v;
    OffsetRect(&v, -sideWidth(), 0);
    int vw = v.right - v.left, vh = v.bottom - v.top;
    double* mat = &at<double>(mv, 0x68);
    double* cam = (double*)(at<u8*>(mv, 0x14) + 0x78);
    double wasMat[9], focal = at<double>(mv, 0xB0);
    memcpy(wasMat, mat, sizeof wasMat);
    static const double c = cos(0.14), s = sin(0.14);
    const double m[9] = {1, 0, 0, 0, -s, c, 0, -c, -s};  // columns: world x, y, z in camera space
    memcpy(mat, m, sizeof m);
    double k = focal * (vw / 2), cx = (x - v.left - vw / 2) * dist / k, cy = (y - v.top - vh / 2) * dist / k;
    double* pos = &at<double>(f.model, MDL_POS);
    pos[0] = cam[0] + cx;
    pos[1] = cam[1] - s * cy + c * dist;
    pos[2] = cam[2] - c * cy - s * dist;
    at<double>(f.model, MDL_YAW) = atan2(-1.0, -0.55);
    at<int>(f.model, MDL_CHANNEL) = 0;
    at<int>(f.model, MDL_HIDDEN) = 0;

    void* wasColor = at<void*>(e, ENG_COLOR);
    void* wasZ = at<void*>(e, ENG_ZBUF);
    int wasPitch = at<int>(e, ENG_PITCH);
    at<void*>(e, ENG_COLOR) = g_px + v.left;  // the engine paints from the view's edge without adding it
    at<void*>(e, ENG_ZBUF) = g_z.data() + sideWidth();
    at<int>(e, ENG_PITCH) = g_w * 2;
    at<RECT>(e, ENG_VIEW) = v;
    std::vector<std::pair<void*, void*>> wasDepth;
    useDepth(f.model, (u8*)(g_z.data() + sideWidth()) + v.top * g_w * 2 + v.left * 2, wasDepth);
    g_drawing = true;
    setPose(f, anim, t);
    setFade(f, 0);
    origTransform(f.model, 0);
    bool any = false;
    unionBox(f.model, f.box, any);
    if (any && paint) origDraw(f.model, 0);
    OffsetRect(&f.box, v.left, v.top);
    g_drawing = false;
    for (auto& d : wasDepth) at<void*>(d.first, MDL_ZBUF) = d.second;
    at<void*>(e, ENG_COLOR) = wasColor;
    at<void*>(e, ENG_ZBUF) = wasZ;
    at<int>(e, ENG_PITCH) = wasPitch;
    at<RECT>(e, ENG_VIEW) = wasView;
    memcpy(mat, wasMat, sizeof wasMat);
    return any;
}

// ---- the battle ----------------------------------------------------------------------------
enum Move { IDLE, SWING, THRUST, PARRY, EVADE, BOLT, FROST, FLAME, LIGHTNING, FLEE, HIT, FALL };
struct Spell { int id, cost, power, loop, burst; };
static const Spell g_spells[4] = {            // by button: Force Bolt, Frostbite, Flame Dart, Lightning Ball
    {101503, 12, 24, 1, 4}, {101505, 40, 60, 2, 5}, {101504, 10, 28, 0, 3}, {101506, 15, 42, 2, 5}};
static const int g_moveTime[] = {0, 620, 560, 700, 650, 700, 700, 700, 700, 900, 350, 2300};

struct Button { RECT r; Move move; int view, loop; double x, y; };  // r in 640x480
static Button g_buttons[] = {
    {{0}, SWING, 550, 1, 0, 0},   {{0}, THRUST, 550, 2, 52, 0},   {{0}, EVADE, 550, 3, 0, 36},     {{0}, PARRY, 550, 4, 54, 36},
    {{0}, BOLT, 552, 1, 0, 0},    {{0}, FROST, 552, 2, 52, 0},    {{0}, FLAME, 552, 3, 0, 36},     {{0}, LIGHTNING, 552, 4, 54, 36},
    {{0}, FLEE, 552, 6, 60, 10},
};

struct Note { int x, y; DWORD born; char s[16]; COLORREF c; };

// An arrow or spell on its way to the hero.
struct Shot { int foe; DWORD born; double x, y; bool magic, fire, stopped; };
enum { STEP_IN = 450, SWING_TIME = 700, BLOW_LANDS = 860, SHOT_LEAVES = 650, SHOT_FLIES = 800, GUARD_FROM = 50, GUARD_TO = 450, SHOTS_APART = 1300 };
enum { NOTE_X = 205, NOTE_Y = 230, LOWER = 30, PANEL_X = 234, PANEL_Y = 134 };  // LOWER: the hero stands this much lower than in QFG3
static const double WALKS = 6;  // of the field's units in a second, as the invaders do there
static const double CLOSE = 0.95;  // how near two must be for a hand weapon to reach

struct Battle {
    std::vector<Foe> foes;
    void *hero, *who, *stats;
    int hp, hpMax, sp, spMax, mp, mpMax, blockSkill;
    bool shield, sword, knows[4];  // sword: draw him with one; QFG3 only has that with a shield
    int arms;                 // the kind of weapon he holds
    int target, killer, aim;  // aim: whom the present move is meant for
    bool chosen;              // by the player
    int front, blows;         // who stands within reach of him, sword to sword (-1 = nobody), and how often it has struck from there
    bool swap;                // it may let another one have its turn
    bool casting;             // the number pad works the spell panel instead of the weapon panel
    Move move, queued;
    DWORD since, now, lastFoeAttack, lastShot;
    bool landed, swished;
    Attack lastHit;
    std::vector<Note> notes;
    std::vector<Shot> shots;
    int mouseX, mouseY;
    enum { GOING, WON, LOST, FLED, QUIT } state;
    WPARAM quitCode;

    void note(int x, int y, COLORREF c, const char* fmt, int v = 0) {
        for (bool clear = false; !clear;) {  // not on top of another
            clear = true;
            for (Note& o : notes)
                if (abs(o.x - x) < 40 && abs(o.y - (int)(now - o.born) / 25 - y) < 22) y = o.y - (int)(now - o.born) / 25 - 22, clear = false;
        }
        Note n = {x, y, now, "", c};
        sprintf_s(n.s, fmt, v);
        notes.push_back(n);
    }

    bool fighters() {  // is anybody left who fights hand to hand?
        for (Foe& f : foes)
            if (here(f) && !f.ranged && !f.away) return true;
        return false;
    }

    // The hero can get at those who shoot only when they stand alone.
    bool reached(const Foe& f) { return f.ranged && !f.away && f.gap <= 0 && &f - &foes[0] == target && !fighters(); }

    bool walks(const Foe& f) {
        return f.act < DYING && !f.away && f.gap > (f.ranged && (&f - &foes[0] != target || fighters()) ? f.range : 0);
    }

    bool here(const Foe& f) { return f.act < DYING && (int)(now - f.joins) >= 0; }

    int alive() {
        int n = 0;
        for (Foe& f : foes) n += here(f);
        return n;
    }

    // Only such are left as there is no way to: it is up to him to leave, and nobody can stop him.
    bool stuck() {
        for (Foe& f : foes)
            if (here(f) && !f.away) return false;
        return alive() > 0;
    }

    void retarget() {
        bool guarded = fighters();  // the shooters are behind the others
        if (here(foes[target]) && !foes[target].away && (chosen || !guarded || !foes[target].ranged)) return;
        int best = -1;
        for (int i = 0; i < (int)foes.size(); i++)
            if (here(foes[i]) && !foes[i].away && (!guarded || !foes[i].ranged) && (best < 0 || foes[i].gap < foes[best].gap)) best = i;
        if (here(foes[target]) && (chosen || best < 0)) return;  // he may aim a spell at one out of reach
        chosen = false;
        if (best < 0)
            for (int i = 0; i < (int)foes.size(); i++)
                if (here(foes[i])) best = i;
        if (best >= 0) target = best;
    }

    bool canStepUp(const Foe& f) { return here(f) && !f.ranged && !f.away && f.gap <= 0; }

    void stepUp(int i) {
        if (cfg.trace) logf("battle: %d steps up in place of %d", i, front);
        front = i;
        blows = 0;
        swap = false;
    }

    // One of those who fight hand to hand stands within reach of the hero and stays there; only from there can it strike.
    // Between two blows it may change places with one that waits. Whom the player picks comes to the front.
    void line() {
        bool striking = move == SWING || move == THRUST || queued == SWING || queued == THRUST;
        if (front >= 0 && !canStepUp(foes[front])) front = -1;
        if (front < 0) {
            int best = -1;
            for (int i = 0; i < (int)foes.size(); i++)
                if (canStepUp(foes[i]) && (best < 0 || i == target || (best != target && (int)(foes[i].next - foes[best].next) < 0))) best = i;
            if (best >= 0) stepUp(best);
        } else if (foes[front].act != ATTACK) {
            if (target != front && chosen && canStepUp(foes[target])) stepUp(target);
            else if (swap && !striking) {
                std::vector<int> waiting;
                for (int i = 0; i < (int)foes.size(); i++)
                    if (i != front && canStepUp(foes[i]) && foes[i].act == READY) waiting.push_back(i);
                swap = false;
                if (!waiting.empty()) {
                    bool his = target == front;
                    stepUp(waiting[rnd((int)waiting.size())]);
                    if (his) target = front, chosen = false;
                }
            }
        }
        // He faces whoever is before him, unless he has chosen or is fighting somebody else.
        if (front >= 0 && target != front && !chosen && !striking && foes[target].nearness < CLOSE) target = front;
    }

    static void act(Foe& f, Act a, DWORD now) {
        f.act = a;
        f.since = now;
        f.struck = f.swished = false;
    }

    // --- the hero's side ---
    bool reaches(Move m) { return (m != SWING && m != THRUST) || foes[target].nearness >= CLOSE; }

    void order(Move m) {
        if (state != GOING || move == HIT || move == FALL) {
            queued = m;
            return;
        }
        if (move != IDLE) {
            if (now - since > (DWORD)g_moveTime[move] / 2) queued = m;
            return;
        }
        if (!reaches(m) && front >= 0 && foes[target].ranged) {  // the one before him, not the archer behind it
            target = front;
            chosen = false;
        }
        if (!reaches(m) && (foes[target].away || (foes[target].ranged && fighters()))) {
            queued = IDLE;
            return;
        }
        if (!reaches(m)) {  // struck as soon as they stand face to face, see step()
            queued = m;
            return;
        }
        if (m >= BOLT && m <= LIGHTNING) {
            const Spell& s = g_spells[m - BOLT];
            if (!knows[m - BOLT] || mp < s.cost) {
                note(NOTE_X, NOTE_Y - 20, RGB(150, 190, 255), knows[m - BOLT] ? "No mana" : "Not known");
                return;
            }
            mp -= s.cost;
        } else {
            static const int cost[] = {0, 5, 4, 2, 3};
            if (m < BOLT) sp = max(0, sp - cost[m]);
        }
        move = m;
        queued = IDLE;
        aim = target;
        since = now;
        landed = swished = false;
        if (cfg.trace) logf("battle: move %d at enemy %d, nearness %.2f", m, target, foes[target].nearness);
    }

    void pick(int step) {  // the next enemy, or the one before
        int n = (int)foes.size();
        for (int i = 1; i <= n; i++) {
            int k = ((target + i * step) % n + n) % n;
            if (here(foes[k])) {
                target = k;
                chosen = true;
                return;
            }
        }
    }

    // The number pad as in Quest for Glory 3 (its script 56): the corners are those of the panel in use, the middle
    // changes panels, or runs away from it all if he knows no magic. 8 and 2, unused there, change enemies.
    void pad(int digit) {
        bool magic = knows[0] || knows[1] || knows[2] || knows[3];
        switch (digit) {
        case 7: order(casting ? BOLT : SWING); break;
        case 9: order(casting ? FROST : THRUST); break;
        case 1: order(casting ? FLAME : EVADE); break;
        case 3: order(casting ? LIGHTNING : PARRY); break;
        case 5: case 0:
            if (magic) casting = !casting;
            else order(FLEE);
            break;
        case 6: if (casting) order(FLEE); break;
        case 8: pick(1); break;
        case 2: pick(-1); break;
        }
    }

    void heroStrikes() {
        Foe& f = foes[aim];
        if (f.act >= DYING) return;
        bool magic = move >= BOLT;
        Attack a;
        memset(&a, 0, sizeof a);
        a.from = who;
        a.dx = cos(f.wasYaw);  // the way it faced: a glancing blow does a quarter
        a.dy = sin(f.wasYaw);
        int chance;
        if (magic) {
            const Spell& s = g_spells[move - BOLT];
            a.type = move == FLAME ? 2 : 4;
            a.skill = 10000;
            a.weapon = s.id;
            a.damage = s.power + (stat(stats, STAT_MAGIC) + stat(stats, STAT_INT)) / 30;
            chance = 90;
        } else {
            void* weapon = at<void*>(inventory(), 0x10);  // the one in his hand
            a.type = 1;
            a.weapon = weapon ? at<int>(weapon, 0x14) : 0;
            call2<void>(stats, 0x40, (int)&a, (int)f.who);
            if (move == THRUST) a.damage = a.damage * 5 / 4;
            if (!sp) a.damage = (a.damage + 1) / 2;  // worn out
            chance = 78 + (stat(stats, STAT_ATTACK) + stat(stats, STAT_AGI) - stat(f.stats, STAT_DEFENCE) - stat(f.stats, STAT_AGI)) / 12;
            if (move == THRUST) chance -= 12;
            chance = max(35, min(95, chance));
        }
        int x = (f.box.left + f.box.right) / 2, y = f.box.top + 20, kind = at<int>(f.actor, ACT_KIND);
        if (magic) playSound3(SPELL_LANDS);
        if (rnd(100) >= chance) {
            note(x, y, RGB(230, 230, 230), "Miss");
            if (f.act == READY) act(f, DODGE, now);
            return;
        }
        Attack blow = a;
        call1<int>(f.stats, 0x48, (int)&a);  // armour, resistances, protection
        if (cfg.trace) logf("battle: hero hits %d for %d (before armour %d)", at<int>(f.actor, ACT_KIND), a.damage, blow.damage);
        if (!magic) impact(a.weapon, kind == 0x1F || kind == 0x45 || kind == 0x4B || kind == 0x66 ? ARMOUR : FLESH);
        if (a.damage <= 0) {
            note(x, y, RGB(230, 230, 230), "No effect");
            return;
        }
        a.damage *= cfg.might;
        f.hp -= a.damage;
        f.last = blow;
        f.hitAt = now;
        note(x, y, RGB(255, 210, 80), "%d", a.damage);
        const Cries& cry = cries(at<int>(f.model, MDL_NUMBER));
        if (f.hp <= 0) oneOf(cry.death, cry.deathCount);
        else oneOf(cry.hurt, cry.hurtCount);
        if (f.hp <= 0) {
            f.hp = 0;
            act(f, DYING, now);
            retarget();
        } else if (f.act != ATTACK || a.damage * 2 > f.hpMax) {  // a blow it has begun is only stopped by a heavy one
            act(f, HURT, now);
        }
    }

    // --- the monsters' side ---
    void foeStrikes(Foe& f, int index, int type = 1) {
        bool parrying = move == PARRY && now - since > 60, evading = move == EVADE && now - since > 60;
        if (state != GOING) return;
        if (type != 1) parrying = evading = false;  // shots are a matter of timing, see fly()
        if (parrying && rnd(100) < (shield ? 92 : 75)) {
            note(NOTE_X, NOTE_Y, RGB(160, 220, 255), "Parry");
            clang();
            if (cfg.trace) logf("battle: parried");
            return;
        }
        if (evading && rnd(100) < 85) {
            note(NOTE_X, NOTE_Y, RGB(160, 220, 255), "Dodge");
            return;
        }
        int chance = 72 + (stat(f.stats, STAT_ATTACK) + stat(f.stats, STAT_AGI) - stat(stats, STAT_DEFENCE) - stat(stats, STAT_AGI)) / 12;
        if (rnd(100) >= max(30, min(92, chance))) {
            note(NOTE_X, NOTE_Y, RGB(230, 230, 230), "Miss");
            return;
        }
        Attack a;
        memset(&a, 0, sizeof a);
        a.type = type;
        a.from = f.who;
        a.weapon = at<int>(f.actor, ACT_WEAPON);
        a.dx = -cos(at<double>(hero, ACT_YAW));
        a.dy = -sin(at<double>(hero, ACT_YAW));
        call2<void>(f.stats, 0x40, (int)&a, (int)who);
        a.type = type;
        Attack blow = a;
        call1<int>(stats, 0x48, (int)&a);
        if (cfg.trace) logf("battle: %d hits hero for %d (before armour %d)", at<int>(f.actor, ACT_KIND), a.damage, blow.damage);
        if (type == 1) {
            int worn = at<int>(hero, 0x578);  // his armour, as the game tells mail from leather
            impact(at<int>(f.actor, ACT_WEAPON), worn == 0x18AF0 || worn == 0x18AF1 ? ARMOUR : FLESH);
        } else if (type == 0x80) oneOf(ARROW_HITS, 3);
        else playSound3(SPELL_LANDS);
        if (a.damage <= 0) return;
        if (cfg.frail) a.damage *= 20;
        hp -= a.damage;
        lastHit = blow;
        const Cries& cry = cries(at<int>(at<void*>(hero, ACT_MODEL), MDL_NUMBER));
        if (hp <= 0) oneOf(cry.death, cry.deathCount);
        else oneOf(cry.hurt, cry.hurtCount);
        killer = index;
        note(NOTE_X, NOTE_Y - 20, RGB(255, 90, 70), "%d", a.damage);
        if (hp <= 0) {
            hp = 0;
            state = LOST;
            move = FALL;
            since = now;
        } else if (move == IDLE || a.damage * 6 > hpMax) {
            move = HIT;
            since = now;
        }
    }

    // Shots are stopped by a parry or dodge begun shortly before they arrive; too early is no use.
    void fly() {
        for (size_t i = 0; i < shots.size();) {
            Shot& s = shots[i];
            DWORD age = now - s.born, guard = now - since;
            if (s.stopped ? age > SHOT_FLIES + 350u : age >= SHOT_FLIES) {
                bool timed = guard >= GUARD_FROM && guard <= GUARD_TO;
                if (!s.stopped && state == GOING && timed && (move == PARRY || move == EVADE)) {
                    if (move == PARRY) clang();
                    note(NOTE_X, NOTE_Y, RGB(160, 220, 255), move == EVADE ? "Dodge" : shield ? "Blocked" : "Parry");
                    if (cfg.trace) logf("battle: shot stopped, guard was up %lu ms", guard);
                    if (move == PARRY) {
                        s.stopped = true;  // glances off
                        i++;
                        continue;
                    }
                } else if (!s.stopped) {
                    if (cfg.trace) logf("battle: shot arrives, move %d for %lu ms", move, guard);
                    foeStrikes(foes[s.foe], s.foe, s.fire ? 2 : s.magic ? 4 : 0x80);
                }
                shots.erase(shots.begin() + i);
            } else i++;
        }
    }

    void step() {
        fly();
        retarget();
        line();
        // hero
        DWORD t = now - since;
        if (move != IDLE && move != FALL) {
            bool spell = move >= BOLT && move <= LIGHTNING;
            if (!swished && t > (DWORD)g_moveTime[move] * (spell ? 45 : 20) / 100) {
                swished = true;
                if (spell) playSound3(g_castSound[move - BOLT]);
                else if (move == SWING || move == THRUST) oneOf(SWISH, SWISHES);
            }
            if (!landed && move <= LIGHTNING && t > (DWORD)g_moveTime[move] * (move >= BOLT ? 85 : 50) / 100) {
                landed = true;
                if (move == SWING || move == THRUST || move >= BOLT) heroStrikes();
            }
            if (t > (DWORD)g_moveTime[move]) {
                if (move == FLEE) {
                    if (stuck() || rnd(100) < 60 + stat(stats, STAT_AGI) / 12) state = FLED;
                    else note(NOTE_X, NOTE_Y, RGB(230, 230, 230), "Cut off");
                }
                move = IDLE;
                if (queued != IDLE && state == GOING) {
                    Move q = queued;
                    queued = IDLE;
                    order(q);
                }
            }
        }
        if (move == IDLE && queued != IDLE && state == GOING && reaches(queued)) order(queued);
        // monsters: one blow at a time, faster when there are more of them
        static DWORD before;
        DWORD dt = min(now - before, 100ul);
        before = now;
        bool busy = false;
        for (Foe& f : foes) busy = busy || f.act == ATTACK;
        for (int i = 0; i < (int)foes.size(); i++) {
            Foe& f = foes[i];
            DWORD a = now - f.since;
            if (f.act < DYING && !here(f)) continue;
            // Hand to hand fighters walk up. Archers stay where they can shoot from until he goes for one of them.
            if (walks(f)) {
                f.gap = max(0.0, f.gap - WALKS * dt / 1000);
                if (!f.gap && cfg.trace) logf("battle: %d has %s", i, f.ranged ? "been reached" : "arrived");
            }
            // The one at the front stands before him, or when those are all beaten the shooter he goes for.
            double want = i == front || reached(f) ? 1 : 0, step = dt / (double)STEP_IN;
            if (f.ranged && !f.away && f.gap < f.range && fighters()) f.gap = min(f.range, f.gap + WALKS * dt / 1000);  // another fighter has come: back again
            if (f.act < DYING) f.nearness = want > f.nearness ? min(want, f.nearness + step) : max(want, f.nearness - step);
            if (f.act == READY && state == GOING && now > f.next && now - lastShot > SHOTS_APART && f.archer && f.gap <= f.range) {
                lastShot = now;
                f.anim = ARCHER_SHOOTS;
                act(f, SHOOT, now);
            } else if (f.act == READY && !f.archer && (f.gap <= (f.ranged ? f.range : 0) || f.away) && !busy && state == GOING && now > f.next && now - lastFoeAttack > 500) {
                int n = 0;
                while (n < 4 && f.moves->attack[n] >= 0) n++;
                f.anim = n ? f.moves->attack[rnd(n)] : -1;
                bool afar = fromAfar(f.moves->kind, f.anim);
                if (f.away && !afar) continue;
                if (!afar && (i != front || f.nearness < 1)) continue;  // out of reach
                if (afar) lastShot = now;
                act(f, afar ? SHOOT : ATTACK, now);
                busy = !afar;
            } else if (f.act == SHOOT) {
                if (!f.struck && a > SHOT_LEAVES) {
                    f.struck = true;
                    if (f.archer) oneOf(BOW, 2);
                    else playSound3(f.moves->kind == 81 ? FIRE_CAST : SPELL_CAST);
                    Shot s = {i, now, (f.box.left + f.box.right) / 2.0, f.box.top + (f.box.bottom - f.box.top) * 0.3,
                              !f.archer, f.moves->kind == 81, false};
                    shots.push_back(s);
                }
                if (a > 1100) {
                    act(f, READY, now);
                    f.next = now + 1800 + rnd(1800);
                }
            } else if (f.act == ATTACK) {
                if (!f.swished && a > BLOW_LANDS - 170) {
                    f.swished = true;
                    const Cries& cry = cries(f.moves->kind);
                    if (cry.attackCount) oneOf(cry.attack, cry.attackCount);
                    else oneOf(SWISH, SWISHES);
                }
                if (!f.struck && a > BLOW_LANDS && f.nearness >= CLOSE) {
                    f.struck = true;
                    if (cfg.trace) logf("battle: enemy %d strikes, nearness %.2f", i, f.nearness);
                    foeStrikes(f, i);
                }
                if (a > STEP_IN + SWING_TIME + 100u) {
                    act(f, READY, now);
                    lastFoeAttack = now;
                    f.next = now + 900 + rnd(1400);
                    blows++;
                    swap = rnd(100) < 60 && (!chosen || blows > 2);
                }
            } else if ((f.act == HURT && a > 450) || (f.act == DODGE && a > 450)) {
                act(f, READY, now);
                if (i == front && (int)(f.next - now) > 60) f.next = now + 60;  // strikes back
            } else if (f.act == DYING && a > 1300) {
                act(f, DEAD, now);
            }
        }
        if (state == GOING && !alive()) {
            state = WON;
            bool left = false;
            for (Foe& f : foes) left = left || here(f);
            if (!left) victoryMusic();
        }
    }

    // --- picture ---
    void drawFoe(Foe& f) {
        if (f.act == DEAD || (f.act < DYING && !here(f))) {
            SetRectEmpty(&f.box);
            return;
        }
        double a = (now - f.since) / 1000.0, x = f.x, y = f.y, d = f.dist, t = 0;
        int anim = f.moves->ready;
        double off = 1 + f.gap / 18;  // farther off: smaller, and nearer to the horizon
        x = 540 + (x - 540) / pow(off, 0.3);
        y = 205 + (y - 205) / off;
        d *= off;
        // Whoever fights hand to hand comes right up to the hero, face to face as in QFG3: a little larger, to his right.
        double n = f.nearness * f.nearness * (3 - 2 * f.nearness);
        x += (340 - x) * n;
        y += (388 - f.lift * 1.4 - y) * n;
        d /= 1 + (max(1.0, min(1.6, 240 / max(1.0, f.size))) - 1) * n;
        if (f.act == READY && walks(f) && f.moves->walk >= 0) anim = f.moves->walk, t = fmod(now / 850.0, 1.0);
        else if (f.act == READY) t = fmod((now - f.since + (DWORD)(&f - &foes[0]) * 370) / 1600.0, 1.0);
        else if (f.act == ATTACK) {
            if (a * 1000 >= STEP_IN - 80) anim = f.anim, t = min(1.0, (a * 1000 - STEP_IN + 80) / SWING_TIME);
        } else if (f.act == SHOOT) {
            anim = f.anim;
            t = a / 1.1;
        } else if (f.act == HURT) anim = f.moves->hurt, t = a / 0.45;
        else if (f.act == DODGE) anim = f.moves->dodge, t = a / 0.45;
        else if (f.act == DYING) anim = f.moves->death, t = a / 1.1;
        if (f.act == ATTACK && anim < 0) x -= 45 * sin(max(0.0, min(1.0, (a * 1000 - STEP_IN) / SWING_TIME)) * 3.14159);
        if (f.act == DODGE && anim < 0) x += 30 * sin(min(1.0, a / 0.45) * 3.14159);
        if (f.act == HURT && anim < 0) y -= 12 * sin(min(1.0, a / 0.45) * 3.14159);
        if (anim < 0) anim = f.moves->ready;
        // A painted monster: the engine only says where it would have been, the picture of that frame goes there.
        const qfg4::FoeArt* art = qfg4::hdSprites && f.unit > 0 ? qfg4::foeArt(at<int>(f.model, MDL_NUMBER) + f.archer * 1000) : 0;
        const qfg4::Cel* pic = 0;
        if (art && anim < (int)art->view->loops.size() && !art->view->loops[anim].cels.empty()) {
            const auto& cels = art->view->loops[anim].cels;
            pic = &cels[max(0, min((int)cels.size() - 1, (int)(t * cels.size())))];
        }
        if (!drawModel(f, x, y, d, anim, t, !pic)) return;
        if (pic) {
            const int i = (pic->art >> 6 & 63) * 64 + (pic->art & 63);
            const double k = f.unit / d, sx = 8 * k, sy = 9.6 * k;  // k: of the screen's pixels to one of the picture's
            const double left = x - art->at[i * 2] * k + qfg4::MARGIN * sx, top = y - art->at[i * 2 + 1] * k + qfg4::MARGIN * sy;
            RECT r = {max(-sideWidth(), (int)floor(left - qfg4::MARGIN * sx)), max(0, (int)floor(top - qfg4::MARGIN * sy)),
                      min(W + sideWidth(), (int)(left + (pic->w + qfg4::MARGIN) * sx) + 1), min((int)H, (int)(top + (pic->h + qfg4::MARGIN) * sy) + 1)};
            qfg4::Painting p(*pic, false, left, top, sx, sy);
            qfg4::draw(p, g_px, g_w, r, sideWidth(), 0);
        }
        if (f.hitAt && f.act < DYING && now - f.hitAt < 300) stand(553, 2 + (now & 1), min(3, (int)((now - f.hitAt) * 0.014)), (f.box.left + f.box.right) / 4.0, (f.box.top * 2 + f.box.bottom) / 7.2, 1.5);
        if (foes.size() > 1 && f.act < DYING) {
            int cx = (f.box.left + f.box.right) / 2, top = max(4, (int)f.box.top - 12);
            int half = max(10, (int)(25 / off));
            fill(cx - half - 1, top - 1, cx + half + 1, top + (off > 1.5 ? 4 : 6), 0);
            fill(cx - half, top, cx - half + 2 * half * f.hp / max(1, f.hpMax), top + (off > 1.5 ? 3 : 5), pack(255, 60, 50));
            if (&f - &foes[0] == target)
                for (int i = 0; i < 8; i++) fill(cx - i, top - 6 - i, cx + i + 1, top - 5 - i, pack(255, 220, 80));
        }
    }

    static void dot(double x, double y, double r, u16 c) {
        fill((int)(x - r), (int)(y - r), (int)(x + r + 1), (int)(y + r + 1), c);
    }

    void drawShot(const Shot& s) {
        double p = (now - s.born) / (double)SHOT_FLIES, tx = 215, ty = 235 + LOWER, dx = tx - s.x, dy = ty - s.y, x, y, size;
        if (s.stopped) {  // up and away
            double q = (p - 1) * SHOT_FLIES / 350;
            x = tx + 130 * q, y = ty - 190 * q + 60 * q * q, dx = cos(q * 9), dy = sin(q * 9), size = 1 - 0.5 * q;
        } else x = s.x + dx * p, y = s.y + dy * p - 30 * sin(p * 3.14159), size = 0.3 + 0.7 * p;
        if (s.magic) return stand(22, s.fire ? 0 : 2, s.fire ? now / 70 % 3 : 0, x / 2, y / 2.4 + 10, 0.6 + size);
        double n = max(1.0, sqrt(dx * dx + dy * dy)), len = 75 * size;
        if (s.stopped) n = 1;
        dx /= n, dy /= n;
        for (double k = 0; k <= len; k += 1) {
            bool head = k < len * 0.16, tail = k > len * 0.78;
            dot(x - dx * k, y - dy * k, head ? size * 5 * k / (len * 0.16) : tail ? size * 2.8 : size * 1.4,
                head ? pack(210, 215, 225) : tail ? pack(235, 230, 215) : pack(150, 100, 50));
        }
    }

    void drawHero() {
        int view = sword ? 23 : 24, loop = 0, n = 0;
        double x = 100, y = 149 + LOWER / 2.4, t =  // where QFG3 has him, but lower
             move == IDLE ? 0 : min(0.999, (now - since) / (double)max(1, g_moveTime[move]));
        switch (move) {
        case SWING: loop = 1; break;
        case THRUST: loop = 2; break;
        case EVADE: view = sword ? 26 : 27; loop = 0; x -= 18 * sin(t * 3.14159); y += 14 * sin(t * 3.14159); break;
        case PARRY: view = sword ? 26 : 27; loop = 1; break;
        case BOLT: case FROST: case FLAME: case LIGHTNING: view = 28; break;
        case FLEE: x -= 110 * t; break;
        case HIT: x -= 10 * sin(t * 3.14159); y += 5 * sin(t * 3.14159); break;
        case FALL: {
            // Struck, and then he goes to his knees and falls on his face. QFG3's large hero has no legs, so this is the one
            // who dies in the rooms, as large as the other and with his feet as far down.
            enum { REELS = 14, LIES = 80 };  // percent of the time
            int p = (int)(t * 100);
            if (p < REELS) {
                x -= 10 * sin(t * 100 / REELS * 1.5708), y += 6 * sin(t * 100 / REELS * 1.5708);
                break;
            }
            const qfg4::View* v = qfg3::view(43);
            if (!v || v->loops[0].cels.empty()) return;
            int cels = (int)v->loops[0].cels.size();
            stand(43, 0, min(cels - 1, (p - REELS) * cels / (LIES - REELS)), 88, 190, 1.95);
            return;
        }
        default:
            if (state == WON) view = sword ? 26 : 27, loop = 1, t = 0.2;  // his sword held up high
            else y += now / 500 & 1;
            break;
        }
        if (view != 28 && qfg4::armedView(arms)) {  // QFG3 has him with sword or dagger only
            view = ARMED + arms;
            if (arms != WITH_AXE) x -= 20;  // the long ones need room
            loop = move == SWING ? 1 : move == THRUST ? 2 : move == EVADE ? 3 : move == PARRY || state == WON ? 4 : 0;
        }
        const qfg4::View* v = viewOf(view);
        if (!v) return;
        n = (int)(t * v->loops[loop].cels.size());
        stand(view, loop, n, x, y);
        if (move >= BOLT && move <= LIGHTNING) {
            const Spell& s = g_spells[move - BOLT];
            Foe& f = foes[aim];
            double p = (t - 0.5) / 0.35, tx = (f.box.left + f.box.right) / 4.0, ty = (f.box.top * 2 + f.box.bottom) / 7.2;
            if (p > 0 && p < 1) stand(22, s.loop, now / 70 % (s.loop == 0 ? 3 : 1), 140 + (tx - 140) * p, 75 + LOWER / 2.4 + (ty - 75 - LOWER / 2.4) * p, 1.6 - p * 0.6);
            else if (p >= 1) stand(22, s.burst, min(4, (int)((t - 0.85) / 0.15 * 4)), tx, ty, 1.5);
        }
        if (move == HIT && t < 0.7) stand(553, 3, (int)(t * 5), 114, 87 + LOWER / 2.4, 2);
    }

    static void bar(double x, double y, int v, int vmax) {
        fill((int)(x * 2), (int)(y * 2.4), (int)((x + 47) * 2), (int)((y + 9) * 2.4 + 1), 0);
        if (vmax > 0 && v > 0) blit(553, 1, 0, x, y, 1, max(1, 47 * min(v, vmax) / vmax));
    }

    std::vector<int> byNearness() {  // the farthest first
        std::vector<int> v;
        for (int i = 0; i < (int)foes.size(); i++) v.push_back(i);
        std::stable_sort(v.begin(), v.end(), [&](int a, int b) { return foes[a].nearness - foes[a].gap < foes[b].nearness - foes[b].gap; });
        return v;
    }

    void draw() {
        memcpy(picture(), g_backdrop.data(), g_w * H * 2);
        g_z.assign(g_w * H, 0xFFFF);
        for (int i : byNearness()) drawFoe(foes[i]);
        drawHero();
        for (Shot& s : shots) drawShot(s);
        blit(553, 0, 1, 4, 4);
        bar(30, 19, hp, hpMax);  // the panels' slots: 47 x 9, open in the art
        bar(30, 30, sp, spMax);
        bar(30, 41, mp, mpMax);
        blit(553, 0, 0, 232, 4);
        bar(259, 19, foes[target].hp, foes[target].hpMax);
        // One panel at a time as in QFG3, which leaves the room to the fighters.
        blit(casting ? 552 : 550, 0, 0, PANEL_X, PANEL_Y);
        blit(casting ? 552 : 550, 5, 0, PANEL_X + 2, PANEL_Y + 11);
        if (casting) blit(551, 7, move >= BOLT && move <= LIGHTNING, PANEL_X + 23, PANEL_Y + 2);
        else {
            blit(550, 6, 0, PANEL_X + 60, PANEL_Y + 10);
            blit(550, 7, move >= SWING && move <= EVADE, PANEL_X + 23, PANEL_Y + 2);
        }
        for (Button& b : g_buttons) {
            if (!shown(b)) continue;
            const qfg4::Cel* c = cel(b.view, b.loop, 0);
            if (!c) continue;
            double x = PANEL_X + b.x, y = PANEL_Y + b.y;
            RECT r = {(int)(x * 2), (int)(y * 2.4), (int)((x + c->w) * 2), (int)((y + c->h) * 2.4)};
            b.r = r;
            bool can = !(b.move >= BOLT && b.move <= LIGHTNING) || (knows[b.move - BOLT] && mp >= g_spells[b.move - BOLT].cost);
            POINT p = {mouseX, mouseY};
            blit(b.view, b.loop, move == b.move ? 2 : can && button(mouseX, mouseY) == &b ? 1 : 0, x, y, 1, 9999, !can);
        }
        for (size_t i = 0; i < notes.size();) {
            DWORD age = now - notes[i].born;
            if (age > 900) notes.erase(notes.begin() + i);
            else {
                text(notes[i].x, notes[i].y - (int)age / 25, notes[i].s, notes[i].c);
                i++;
            }
        }
        for (int i = 0; i < 14; i++) fill(mouseX, mouseY + i, mouseX + max(1, i * 2 / 3) + 1, mouseY + i + 1, i > 11 ? 0 : 0xFFFF);
    }

    bool shown(const Button& b) { return (b.view == 552) == casting; }

    // The corner buttons are triangles whose boxes overlap the middle, so test their pixels.
    Button* button(int x, int y) {
        for (Button& b : g_buttons) {
            if (!shown(b)) continue;
            const qfg4::Cel* c = cel(b.view, b.loop, 0);
            int cx = (int)((x - b.r.left) / 2.0), cy = (int)((y - b.r.top) / 2.4);
            if (c && x >= b.r.left && y >= b.r.top && cx < c->w && cy < c->h && c->px[cy * c->w + cx] != c->skip) return &b;
        }
        return 0;
    }

    void click(int x, int y) {
        if (Button* b = button(x, y)) return order(b->move);
        const qfg4::Cel* c = cel(casting ? 552 : 550, 0, 0);
        if (c && x >= PANEL_X * 2 && x < (PANEL_X + c->w) * 2 && y >= PANEL_Y * 2.4 && y < (PANEL_Y + c->h) * 2.4) return pad(5);  // the middle
        POINT p = {x, y};
        std::vector<int> v = byNearness();
        for (int k = (int)v.size() - 1; k >= 0; k--)
            if (here(foes[v[k]]) && PtInRect(&foes[v[k]].box, p)) {
                if (target != v[k]) chosen = true;
                target = v[k];
                return order(SWING);
            }
    }

    void key(WPARAM k, bool grey) {  // grey: the arrows and such beside the number pad, which send the same keys without Num Lock
        if (k >= VK_NUMPAD0 && k <= VK_NUMPAD9) return pad((int)k - VK_NUMPAD0);
        static const int unlocked[] = {VK_INSERT, VK_END, VK_DOWN, VK_NEXT, VK_LEFT, VK_CLEAR, VK_RIGHT, VK_HOME, VK_UP, VK_PRIOR};
        for (int i = 0; i < 10 && !grey; i++)
            if (k == (WPARAM)unlocked[i]) return pad(i);
        static const char keys[] = "12345678F";
        if (const char* p = k > 32 && k < 127 ? strchr(keys, (char)k) : 0) return order(g_buttons[p - keys].move);
        if (k == VK_SPACE || k == VK_RIGHT) order(SWING);
        else if (k == VK_UP) order(THRUST);
        else if (k == VK_DOWN) order(EVADE);
        else if (k == VK_LEFT) order(PARRY);
        else if (k == VK_ESCAPE) order(FLEE);
        else if (k == VK_TAB) pick(1);
    }

    void pump() {
        MSG m;
        while (PeekMessageA(&m, 0, 0, 0, PM_REMOVE)) {
            if (m.message == WM_QUIT) {
                state = QUIT;
                quitCode = m.wParam;
                return;
            }
            bool ours = m.hwnd == gameWindow();
            if (ours && m.message >= WM_MOUSEFIRST && m.message <= WM_MOUSELAST) {
                toGamePoint(m.lParam, mouseX, mouseY);
                mouseX -= sideWidth();
                if (m.message == WM_LBUTTONDOWN || m.message == WM_LBUTTONDBLCLK) click(mouseX, mouseY);
                if (m.message == WM_RBUTTONDOWN) order(PARRY);
            } else if (ours && m.message == WM_KEYDOWN) {
                if (!(m.lParam & 0x40000000)) key(m.wParam, (m.lParam & 0x01000000) != 0);
            } else if (ours && (m.message == WM_KEYUP || m.message == WM_CHAR)) {
            } else {
                TranslateMessage(&m);
                DispatchMessageA(&m);
            }
        }
    }
};

static bool fit(void* m) {
    void* stats = at<void*>(m, ACT_STATS);
    void* brain = at<void*>(m, ACT_BRAIN);
    return stats && brain && at<void*>(m, ACT_MODEL) && !at<int>(m, ACT_SIDE) &&
           at<int>(brain, BRAIN_STATE) != STATE_DEAD && at<int>(stats, ST_HP) > 0;
}

static void fade(const std::vector<u16>& from, const std::vector<u16>& to) {
    std::vector<u16> out(g_w * H);
    for (int i = 1; i <= 16; i++) {  // a dissolve in blocks, as SCI games did
        for (int y = 0; y < H; y++)
            for (int x = 0; x < g_w; x++) {
                unsigned h = (unsigned)(x / 8 * 73 + y / 8 * 151) * 2654435761u >> 28;
                out[y * g_w + x] = (int)h < i ? to[y * g_w + x] : from[y * g_w + x];
            }
        showPicture(out.data());
    }
}

enum { MOST = 8 };
static void placeFoes(Battle& b) {
    static const double spots[MOST][2] = {{400, 300}, {545, 302}, {445, 275}, {610, 285}, {495, 262}, {580, 262}, {650, 300}, {530, 250}};
    for (size_t i = 0; i < b.foes.size(); i++) {
        Foe& f = b.foes[i];
        f.x = b.foes.size() == 1 ? 430 : spots[i][0];
        f.y = b.foes.size() == 1 ? 310 : spots[i][1];
        f.dist = 40;
        // Models differ a lot in size, so step back or closer until it fits the space.
        double want = (b.foes.size() == 1 ? 235 : 205 - (300 - f.y) * 1.3) * 0.8;
        f.size = want;
        double ground = f.y;
        for (int k = 0; k < 9; k++) {
            if (!drawModel(f, f.x, f.y, f.dist, f.moves->ready, 0, false)) break;
            double h = max(f.box.bottom - f.box.top, (f.box.right - f.box.left) * 3 / 4);
            if (h < 1) break;
            if (cfg.trace) {
                double* q = &at<double>(f.model, MDL_POS);
                RECT v = at<RECT>(engine(), ENG_VIEW);
                logf("battle: fit x %.0f y %.0f dist %.1f box %ld,%ld,%ld,%ld pos %.1f %.1f %.1f focal %.3f view %ld,%ld,%ld,%ld scale %.2f", f.x, f.y, f.dist,
                     f.box.left, f.box.top, f.box.right, f.box.bottom, q[0], q[1], q[2], at<double>(at<void*>(f.model, MDL_VIEW), 0xB0),
                     v.left, v.top, v.right, v.bottom, at<double>(f.model, 0x170));
            }
            // Flying ones reach below the spot they are placed by; the buttons would hide them.
            double low = f.box.bottom - ground;
            if (low > 12) f.y -= low;
            f.dist = max(8.0, min(400.0, f.dist * h / want));
        }
        f.lift = ground - f.y;
        f.unit = 0;
        const qfg4::FoeArt* art = qfg4::foeArt(at<int>(f.model, MDL_NUMBER) + f.archer * 1000);  // the archer has paintings of his own, 1000 higher
        if (art && drawModel(f, f.x, f.y, f.dist, f.moves->ready, 0, false)) f.unit = (f.box.bottom - f.box.top) * f.dist / art->ready;
        if (cfg.trace) logf("battle: model %d painted %d, unit %.3f", at<int>(f.model, MDL_NUMBER), art != 0, f.unit);
    }
}

// Draws his best hand weapon if he has none out that suits him, a sword if there is a shield on his arm. The shield
// comes off for any other. A bow, which takes both hands, is put back afterwards.
struct ItemInfo { short type, flags, power, more[7]; };
enum { ITEM_WEAPON = 2, ITEM_SHIELD = 3, FLAG_MELEE = 1, FLAG_THROWN = 2, INV_WEAPON = 0x10, INV_ARM = 0x14 };
static const ItemInfo& itemInfo(int id) { return ((const ItemInfo*)0x50ACA8)[id - 0x18AED]; }

static void drawWeapon() {
    void* inv = inventory();
    auto putAway = [&](int slot) { call1<void>(inv, 0x08, (int)at<void*>(inv, slot)); };
    void* arm = at<void*>(inv, INV_ARM);
    if (arm && itemInfo(at<int>(arm, 0x14)).type == ITEM_SHIELD && !suitsHero(at<int>(arm, 0x14))) putAway(INV_ARM), arm = 0;
    const bool shield = arm && itemInfo(at<int>(arm, 0x14)).type == ITEM_SHIELD;
    if (void* out = at<void*>(inv, INV_WEAPON)) {
        if (suitsHero(at<int>(out, 0x14))) {
            if (shield && !goesWithShield(at<int>(out, 0x14))) putAway(INV_ARM);
            return;
        }
        putAway(INV_WEAPON);
    }
    void* best = 0;
    int power = 0;
    for (int id = 0x18AED; id < 0x18B80; id++) {
        const ItemInfo& i = itemInfo(id);
        const int worth = i.power + (shield && goesWithShield(id) ? 1000 : 0);
        if (i.type != ITEM_WEAPON || !(i.flags & FLAG_MELEE) || worth <= power || !suitsHero(id)) continue;
        if (void* item = call2<void*>(inv, 0x18, id, 0)) best = item, power = worth;
    }
    if (best) call2<void>(inv, 0x00, (int)best, 1);
    logf("battle: weapon %d drawn", best ? at<int>(best, 0x14) : 0);
}

bool showsPart(void* skel, int part) {
    for (void* n = at<void*>(skel, 0x6C); n; n = at<void*>(n, 8))
        if (at<int>(at<void*>(n, 0x70), 0x10) == part) return at<int>(n, 0x80) > 0;
    return false;
}

// Someone in the field who is in the fight or may come to it.
struct Comer { void* actor; double gap; bool away, aware, sees; };

// Between two actors, less the arm's length they fight at.
static double distance(void* a, void* b) {
    double* p = &at<double>(a, ACT_POS);
    double* q = &at<double>(b, ACT_POS);
    return max(0.0, sqrt((p[0] - q[0]) * (p[0] - q[0]) + (p[1] - q[1]) * (p[1] - q[1]) + (p[2] - q[2]) * (p[2] - q[2])) - 2.5);
}

// The game's own search for a way, with the numbers it uses for monsters.
static bool wayBetween(void* a, void* b) {
    void* floor = *(void**)0x5680B0;
    if (!floor) return true;
    return ((int(__thiscall*)(void*, int, int, double, double, double, int))0x493300)(floor, at<int>(a, ACT_CELL), at<int>(b, ACT_CELL), 6, 1.5, 3, 1) >= 0;
}

// Whoever ran up to the hero falls there and not where it stood when the fight began. Still on the side it came from,
// and on ground the game accepts: its own function finds the spot and the part of the floor for a position.
static void bringCloser(Foe& f, void* hero, int others) {  // others: how many lie there already
    double off = f.gap + 4.5 + 1.5 * others, *p = &at<double>(f.actor, ACT_POS), *h = &at<double>(hero, ACT_POS), was[3] = {p[0], p[1], p[2]};
    if (f.away || f.came + 2.5 <= off + 0.5) return;
    int cell = at<int>(f.actor, ACT_CELL);
    double from = atan2(was[1] - h[1], was[0] - h[0]) + (others % 2 ? 0.45 : -0.45) * (others + 1) / 2;
    static const double turns[] = {0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4, 3.1};
    for (double turn : turns) {
        p[0] = h[0] + off * cos(from + turn);
        p[1] = h[1] + off * sin(from + turn);
        p[2] = h[2];
        ((void(__thiscall*)(void*))0x424E90)(f.who);
        if (at<int>(f.actor, ACT_CELL) < 0 || distance(f.actor, hero) > off + 1 || !wayBetween(f.actor, hero)) continue;
        for (int i = 0; i < 3; i++) (&at<double>(f.model, MDL_POS))[i] += p[i] - was[i];
        if (cfg.trace) logf("battle: %d falls at %.0f instead of %.0f", at<int>(f.actor, ACT_KIND), distance(f.actor, hero), f.came);
        return;
    }
    memcpy(p, was, sizeof was);
    at<int>(f.actor, ACT_CELL) = cell;
}

// After the fight whoever fell in it falls in the field too. That happens behind the last picture of the battle, with
// the game's clock running fast, so that they lie there already when the field comes back.
static struct {
    bool on;
    std::vector<u16> scene;
    std::vector<void*> dying;  // actors
    DWORD since;
    int state, frames;
    Attack lastHit;
} g_after;

static bool lies(void* actor) {
    void* skel = at<void*>(at<void*>(actor, ACT_MODEL), MDL_SKELETON);
    void* res = skel ? at<void*>(skel, 0x64) : 0;
    void* data = res ? at<void*>(res, 0x1C) : 0;  // the ANM file: +8 name, +1C number of frames
    if (!data) return true;
    const char* name = (const char*)data + 8;
    return (!strncmp(name, "DEATH", 5) || !strncmp(name, "DETH", 4)) && at<int>(skel, 0x74) >= at<int>(data, 0x1C) - 2;
}

static void finishFight();

static bool afterFight() {
    DWORD now = GetTickCount();
    bool done = true;
    for (void* d : g_after.dying)
        for (void* m = at<void*>(manager(), 8); m; m = at<void*>(m, ACT_NEXT))
            if (m == d && at<void*>(m, ACT_MODEL)) done = done && lies(m);
    if ((!done || g_after.frames < 3) && now - g_after.since < 2500) {
        g_after.frames++;
        hurryGame(50);
        showPicture(g_after.scene.data());
        return true;
    }
    if (cfg.trace) logf("battle: %s after %lu ms and %d frames", done ? "all lie" : "not all lie", now - g_after.since, g_after.frames);
    std::vector<u16> field(g_w * H);
    copyScreen(field.data());
    freezeGame(true);
    fade(g_after.scene, field);
    freezeGame(false);
    finishFight();
    return false;
}

static void fight(std::vector<Comer>& comers, void* hero) {
    void* wasArm = at<void*>(inventory(), INV_ARM);
    drawWeapon();
    Battle b;
    b.hero = hero;
    b.who = (u8*)hero + ACT_CHAR;
    b.stats = at<void*>(heroData(), 0x80);
    b.hp = at<int>(b.stats, ST_HP) * cfg.health / 100;  // more than in the field, and back to the same share of it afterwards
    b.hpMax = max(1, at<int>(b.stats, ST_HPMAX) * cfg.health / 100);
    b.sp = at<int>(b.stats, ST_SP);
    b.spMax = maxSp(b.stats);
    b.mp = at<int>(b.stats, ST_MP);
    b.mpMax = maxMp(b.stats);
    int startMp = b.mp;
    void* arm = at<void*>(inventory(), INV_ARM);
    b.shield = arm && itemInfo(at<int>(arm, 0x14)).type == ITEM_SHIELD;
    b.arms = weaponKind(weaponOut());
    b.sword = b.shield || b.arms == WITH_SWORD;
    for (int i = 0; i < 4; i++) {
        b.knows[i] = call2<void*>(inventory(), 0x18, g_spells[i].id, 0) != 0;
        logf("battle: spell %d %s", g_spells[i].id, b.knows[i] ? "known" : "not known");
    }
    std::vector<u16> field(g_w * H), scene(g_w * H);
    copyScreen(field.data());
    if (!prepareScreen(field)) {
        logf("battle: QFG3's battle art is missing, leaving the fight to the game");
        cfg.on = false;
        return;
    }
    freezeGame(true);
    b.now = b.since = b.lastFoeAttack = b.lastShot = GetTickCount();
    b.target = b.killer = b.aim = 0;
    b.front = -1;
    b.blows = 0;
    b.swap = false;
    b.casting = b.chosen = false;
    b.move = b.queued = IDLE;
    b.landed = b.swished = false;
    b.state = Battle::GOING;
    b.mouseX = 320;
    b.mouseY = 240;
    g_z.assign(g_w * H, 0xFFFF);
    for (Comer& c : comers) {
        void* m = c.actor;
        Foe f;
        memset(&f, 0, sizeof f);
        f.actor = m;
        f.who = (u8*)m + ACT_CHAR;
        f.stats = at<void*>(m, ACT_STATS);
        f.model = at<void*>(m, ACT_MODEL);
        void* skel = at<void*>(f.model, MDL_SKELETON);
        if (!skel || !at<void*>(skel, 0x64) || !at<void*>(skel, 0x6C)) continue;
        for (f.moves = g_moves; f.moves->kind && f.moves->kind != at<int>(f.model, MDL_NUMBER);) f.moves++;
        f.hp = at<int>(f.stats, ST_HP);
        f.hpMax = max(f.hp, at<int>(f.stats, ST_HPMAX));
        f.wasAnim = at<int>(at<void*>(skel, 0x64), 4) - at<int>(at<void*>(at<void*>(skel, 0x60), 0x18), 0x24);
        f.wasFade = at<double>(at<void*>(skel, 0x6C), 0x88);
        f.wasFrame = at<int>(skel, 0x74);
        memcpy(f.wasPos, &at<double>(f.model, MDL_POS), sizeof f.wasPos);
        f.wasYaw = at<double>(f.model, MDL_YAW);
        f.wasChannel = at<int>(f.model, MDL_CHANNEL);
        f.wasHidden = at<int>(f.model, MDL_HIDDEN);
        f.next = b.now + 1200 + rnd(1200);
        f.since = b.now;
        f.archer = !cfg.noBows && f.moves->kind == ARCHER && showsPart(skel, ARCHER_BOW);
        f.ranged = f.archer || onlyFromAfar(*f.moves);
        f.gap = c.gap <= cfg.close ? 0 : c.gap;
        f.came = c.gap;
        f.wasRect = at<RECT>(f.model, MDL_RECT);
        bool shoots = f.archer || shootsFromAfar(*f.moves);
        f.away = shoots && f.gap > 0 && (c.away || cfg.noWay);
        f.joins = c.aware ? b.now : b.now + 2000 + rnd(6000);
        if (c.away && !shoots && f.gap > 0) continue;  // cannot get to him
        if (f.archer && f.away && !c.sees && !cfg.noWay) continue;  // has no clear shot, and cannot get to one
        f.range = f.away || (c.sees && f.gap < 40) ? f.gap : min(f.gap, 28.0);
        b.foes.push_back(f);
        logf("battle: monster %d at %.0f%s%s, model %d, health %d/%d%s", at<int>(m, ACT_KIND), c.gap, f.away ? ", no way to it" : "",
             c.aware ? "" : ", not aware yet", at<int>(f.model, MDL_NUMBER), f.hp, f.hpMax,
             f.archer ? " (archer)" : "");
    }
    bool any = false;
    for (Foe& f : b.foes) any = any || !f.away;
    if (cfg.trace) logf("battle: hero begins with %d of %d", b.hp, b.hpMax);
    if (any) {
        combatMusic();
        placeFoes(b);
        b.draw();
        memcpy(scene.data(), picture(), g_w * H * 2);
        fade(field, scene);
        DWORD start = GetTickCount(), over = 0;
        for (Foe& f : b.foes) f.next += start - b.now, f.joins += start - b.now, f.since = start;
        b.since = b.lastFoeAttack = b.lastShot = start;
        while (b.state != Battle::QUIT) {
            b.now = GetTickCount();
            b.pump();
            b.step();
            soundTick();
            b.draw();
            if (b.state == Battle::WON) text(330, 90, "Victory", RGB(255, 220, 90));
            showPicture(picture());
            if (b.state != Battle::GOING) {
                if (!over) over = b.now;
                if (b.now - over > (b.state == Battle::FLED ? 0u : b.state == Battle::WON ? 2300u : 2900u)) break;
            }
        }
        memcpy(scene.data(), picture(), g_w * H * 2);
        for (Foe& f : b.foes) {
            setFrame(f, f.wasAnim, f.wasFrame);
            setFade(f, f.wasFade);
            memcpy(&at<double>(f.model, MDL_POS), f.wasPos, sizeof f.wasPos);
            at<double>(f.model, MDL_YAW) = f.wasYaw;
            at<int>(f.model, MDL_CHANNEL) = f.wasChannel;
            at<int>(f.model, MDL_HIDDEN) = f.wasHidden;
            at<RECT>(f.model, MDL_RECT) = f.wasRect;  // the room is repaired there when it moves
        }
    }
    int beaten = 0;
    for (Foe& f : b.foes) beaten += f.hp <= 0;
    if (any && !beaten && b.state != Battle::QUIT) fade(scene, field);
    freezeGame(false);
    b.hp = min((b.hp * 100 + cfg.health - 1) / cfg.health, at<int>(b.stats, ST_HP));
    if (wasArm && !at<void*>(inventory(), INV_ARM) && itemInfo(at<int>(wasArm, 0x14)).type != ITEM_SHIELD) call2<void>(inventory(), 0x00, (int)wasArm, 1);
    static const char* const names[] = {"going", "won", "lost", "fled", "quit"};
    logf("battle: %s, hero health %d stamina %d mana %d", names[b.state], b.hp, b.sp, b.mp);

    // Hand the outcome back to the game.
    int fallen = 0;
    g_after.dying.clear();
    call1<void>(b.stats, 0x14, b.sp);
    if (b.mp != startMp) call2<void>(b.stats, 0x0C, b.mp, 0);
    for (Foe& f : b.foes) {
        if (f.hp > 0) {
            call1<void>(f.stats, 0x04, f.hp);
            continue;
        }
        bringCloser(f, hero, fallen++);
        g_after.dying.push_back(f.actor);
        call1<void>(f.stats, 0x04, 1);
        for (int i = 0; i < 5 && at<int>(f.stats, ST_HP) > 0; i++) {
            Attack a = f.last;
            a.damage = max(a.damage, 40);
            call2<int>(f.who, 0xA8, (int)&a, 0);
        }
        logf("battle: monster %d %s", at<int>(f.actor, ACT_KIND), at<int>(f.stats, ST_HP) > 0 ? "survived in the field" : "killed");
    }
    call1<void>(b.stats, 0x04, b.state == Battle::LOST ? 1 : b.hp);
    if (b.state == Battle::QUIT) PostQuitMessage((int)b.quitCode);
    g_after.state = b.state;
    g_after.lastHit = b.lastHit;
    if (any && beaten && b.state != Battle::QUIT) {
        g_after.scene.swap(scene);
        g_after.since = GetTickCount();
        g_after.frames = 0;
        g_after.on = true;
        if (b.state == Battle::WON) g_cheerFrom = GetTickCount();  // so that he does when the field comes into view
    } else {
        finishFight();
    }
}

static void finishFight() {
    g_after.on = false;
    g_cheerFrom = g_after.state == Battle::WON ? GetTickCount() : 0;
    if (g_after.state == Battle::LOST) g_deadFrom = max(1ul, GetTickCount() - 10000);  // he has fallen already
    void* hero = at<void*>(engine(), ENG_HERO);
    void* stats = at<void*>(heroData(), 0x80);
    if (g_after.state == Battle::LOST && hero)
        for (int i = 0; i < 5 && at<int>(stats, ST_HP) > 0; i++) {
            Attack a = g_after.lastHit;
            a.damage = max(a.damage, 40);
            origHeroHit((u8*)hero + ACT_CHAR, 0, &a, 0x39);
        }
    g_quietUntil = GetTickCount() + (g_after.state == Battle::FLED ? cfg.grace : 1000);
}

enum { HEARS = 45, FARTHEST = 80 };  // how far off the noise of a fight is heard, and who is too far away to matter

static bool holdsBow(void* actor) {
    void *model = at<void*>(actor, ACT_MODEL), *skel = model ? at<void*>(model, MDL_SKELETON) : 0;
    return skel && !cfg.noBows && at<int>(model, MDL_NUMBER) == ARCHER && showsPart(skel, ARCHER_BOW);
}

bool battleTick() {
    void *e = engine(), *man = manager();
    if (!cfg.on || !e || !man || !heroData() || !inventory()) return g_after.on = false;
    if (g_after.on) return afterFight();
    void* hero = at<void*>(e, ENG_HERO);
    void* stats = hero ? at<void*>(heroData(), 0x80) : 0;
    if (!stats || at<int>(stats, ST_HP) <= 0) {
        g_firstSeen = 0;
        return false;
    }
    if (const char* give = getenv("QFG5_GIVE")) {  // for tests: puts these items into his pack and his hand, one after the other
        static bool given;
        if (!given) {
            given = true;
            for (const char* p = give; p; p = strchr(p, ',') ? strchr(p, ',') + 1 : 0) {
                if (!call2<void*>(inventory(), 0x18, atoi(p), 0)) call3<void>(inventory(), 0x10, atoi(p), 1, 0);
                if (void* item = call2<void*>(inventory(), 0x18, atoi(p), 0)) call2<void>(inventory(), 0x00, (int)item, 1);
                void* arm = at<void*>(inventory(), 0x14);
                logf("given %d, out %d arm %d", atoi(p), weaponOut(), arm ? at<int>(arm, 0x14) : 0);
            }
        }
    }
    if (const char* blow = getenv("QFG5_BLOW")) {  // for tests: strikes like this every two seconds (12 = under water)
        static DWORD last = GetTickCount() + 6000;
        if ((int)(GetTickCount() - last) > 2000) {
            last = GetTickCount();
            int msg[4] = {12, atoi(blow), 0, 0x4B0520};
            call2<void>((u8*)hero + ACT_CHAR, 0x70, (int)msg, 0);
        }
    }
    // A fight begins when someone who fights hand to hand has reached him, and a moment later. Archers do not begin one.
    // Whoever else has noticed him, or may, comes along.
    std::vector<Comer> comers;
    std::map<void*, DWORD> seen;
    DWORD now = GetTickCount();
    bool begin = false;
    static DWORD told;
    bool tell = cfg.trace && now - told > 250;  // for tests: where to find whom
    if (tell) told = now;
    for (void* m = at<void*>(man, 8); m; m = at<void*>(m, ACT_NEXT)) {
        if (!fit(m) || excluded(at<int>(m, ACT_KIND))) continue;
        bool attacks = at<void*>(m, ACT_TARGET) == (u8*)hero + ACT_CHAR;
        auto before = g_seen.find(m);
        if (attacks) seen[m] = now;
        else if (before != g_seen.end() && now - before->second < 5000) seen[m] = before->second;  // they take turns
        bool aware = attacks || seen.count(m) || at<int>(m, ACT_AWARE) & ~1;
        double gap = distance(m, hero);
        if (tell && !holdsBow(m)) {
            RECT r = at<RECT>(at<void*>(m, ACT_MODEL), MDL_RECT), v = at<RECT>(engine(), ENG_VIEW);
            logf("fighter at %ld %ld gap %.0f", (r.left + r.right) / 2 + v.left - sideWidth(), r.bottom + v.top - 8, gap);
        }
        auto struck = g_struck.find(m);
        if (aware && !holdsBow(m) && (gap <= (cfg.soon ? 60 : cfg.close) || (struck != g_struck.end() && now - struck->second < 1500))) begin = true;
        if (!aware && (at<int>(m, ACT_ALERT) < 4 || gap > HEARS)) continue;
        if (at<int>(at<void*>(m, ACT_MODEL), MDL_HIDDEN) || gap > FARTHEST) continue;
        Comer c = {m, cfg.everyone ? 0 : gap, false, aware || cfg.everyone, (at<int>(m, ACT_AWARE) & CAN_AIM) == CAN_AIM};
        comers.push_back(c);
    }
    g_seen.swap(seen);
    if (begin) g_lastSeen = now;
    if ((int)(now - g_quietUntil) < 0 || now - g_lastSeen > 1000) {  // got away from them
        g_firstSeen = 0;
        return false;
    }
    if (!g_firstSeen) {
        g_firstSeen = now | 1;
        if (cfg.trace) logf("battle: reached, begins in %lu ms", cfg.delay);
    }
    if (!begin || now - g_firstSeen < cfg.delay) return false;
    g_firstSeen = 0;
    g_seen.clear();
    g_struck.clear();
    std::stable_sort(comers.begin(), comers.end(), [](const Comer& a, const Comer& b) { return a.aware != b.aware ? a.aware : a.gap < b.gap; });
    if (comers.size() > MOST) comers.resize(MOST);
    for (Comer& c : comers) c.away = !cfg.everyone && !wayBetween(c.actor, hero);
    fight(comers, hero);
    if (g_after.on) showPicture(g_after.scene.data());
    return g_after.on;
}

// No live fighting hand to hand: a blow that lands before the battle screen opens, or just after he ran, does
// nothing. What is shot at him from farther off does.
static int __fastcall hookHeroHit(void* self, void*, Attack* a, int cause) {
    void* man = manager();
    if (g_after.on) return at<int>(at<void*>(self, 0x578), ST_HP);  // the field is not to be seen yet
    if (cfg.on && man && a && a->from)
        for (void* m = at<void*>(man, 8); m; m = at<void*>(m, ACT_NEXT))
            if ((u8*)m + ACT_CHAR == a->from && !excluded(at<int>(m, ACT_KIND)) &&
                (at<int>(m, ACT_SIDE) || (!holdsBow(m) && distance(m, engine() ? at<void*>(engine(), ENG_HERO) : m) <= cfg.close + 7))) {
                if (!at<int>(m, ACT_SIDE)) g_struck[m] = GetTickCount();
                return at<int>(at<void*>(self, 0x578), ST_HP);
            }
    g_cheerFrom = 0;
    return origHeroHit(self, 0, a, cause);
}

static void __fastcall hookMarkDirty(void* view, void*, const RECT* r) {
    if (!g_drawing) origMarkDirty(view, 0, r);
}

void installBattle(const char*, const char* ini) {
    char folder[MAX_PATH], list[200];
    if (!GetPrivateProfileIntA("battle", "Enabled", 1, ini)) return;
    GetPrivateProfileStringA("battle", "QFG3Folder", "D:\\Games\\Quest for Glory 3", folder, MAX_PATH, ini);
    GetPrivateProfileStringA("battle", "LiveMonsters", "77,100,114", list, sizeof list, ini);
    char* ctx = 0;
    for (char* p = strtok_s(list, ", ", &ctx); p && cfg.excludedCount < 16; p = strtok_s(0, ", ", &ctx))
        cfg.excluded[cfg.excludedCount++] = atoi(p);
    cfg.grace = 1000 * GetPrivateProfileIntA("battle", "FleeSeconds", 8, ini);
    cfg.close = max(1, min(40, (int)GetPrivateProfileIntA("battle", "CloseDistance", 2, ini)));
    cfg.health = max(100, min(1000, (int)GetPrivateProfileIntA("battle", "HeroHealth", 200, ini)));
    char delay[16];
    GetPrivateProfileStringA("battle", "StartDelay", "0", delay, sizeof delay, ini);
    cfg.delay = (DWORD)(1000 * max(0.0, min(20.0, atof(delay))));
    cfg.trace = getenv("QFG5_TRACE") != 0;
    const char* might = getenv("QFG5_MIGHT");  // for tests: the hero hits this many times as hard
    cfg.frail = getenv("QFG5_FRAIL") != 0;  // for tests: the hero is soon dead
    cfg.everyone = getenv("QFG5_EVERYONE") != 0;  // for tests: one attacker brings all the others in the room
    cfg.noWay = getenv("QFG5_NOWAY") != 0;  // for tests: archers farther off cannot be reached
    cfg.soon = getenv("QFG5_SOON") != 0;  // for tests: a fight begins from far off
    cfg.noBows = getenv("QFG5_NOBOWS") != 0;  // for tests: archers fight hand to hand
    cfg.might = might ? max(1, atoi(might)) : 1;
    static const u8 heroCode[] = {0x83, 0xEC, 0x10, 0x53, 0x8B, 0x5C, 0x24, 0x18};
    static const u8 floorCode[] = {0x53, 0x56, 0x8B, 0xF1, 0x57};
    static const u8 dirtyCode[] = {0x8B, 0x44, 0x24, 0x04, 0x53, 0x57};
    if (memcmp((void*)0x42D860, heroCode, 8) || memcmp((void*)0x49DC90, dirtyCode, 6) || memcmp((void*)0x424E90, floorCode, 5)) {
        logf("battle: game code not recognised");
        return;
    }
    if (!origTransform || !origDraw || !qfg3::open(folder)) {
        logf("battle: fights stay as the game does them");
        return;
    }
    origHeroHit = (TakeHitFn)detour(0x42D860, (void*)hookHeroHit, 8);
    origMarkDirty = (MarkDirtyFn)detour(0x49DC90, (void*)hookMarkDirty, 6);
    cfg.on = origHeroHit && origMarkDirty;
    logf("battle screen %s", cfg.on ? "ready" : "not installed");
}
