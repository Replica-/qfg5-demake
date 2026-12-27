// qfg5_2d.dll - draws Quest for Glory 4 sprites in place of Quest for Glory 5's 3D models.
//
// The room backdrops are already 2D paintings; only characters and props are 3D. Each model is
// drawn by one engine function. For models listed in sprites.txt we let the engine draw, use the
// result to learn the depth and brightness, take it off the screen again and paint the sprite
// there instead. Everything not listed is left exactly as the game draws it.
//
// All addresses are for the GOG QfG5.exe (1,463,808 bytes, image base 0x400000).
#include <windows.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <map>
#include <unordered_map>
#include <vector>
#include "qfg4.h"
#include "shared.h"

typedef unsigned char u8;
typedef unsigned short u16;

template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

// ---- engine layout -------------------------------------------------------------------------
static const DWORD ADDR_ENGINE = 0x5665B8;     // pointer to the main engine object
static const DWORD ADDR_TRANSFORM = 0x482A90;  // model: animate, project, mark dirty rectangle
static const DWORD ADDR_DRAW = 0x482DA0;       // model: rasterise (recurses into attachments)
static const DWORD ADDR_MARKDIRTY = 0x49DC90;  // room view: add a dirty rectangle

enum { ENG_IS555 = 0x44, ENG_COLOR = 0x88, ENG_PITCH = 0x8C, ENG_ZBUF = 0xAC, ENG_VIEW = 0x120 };
enum {
    MDL_NUMBER = 0x08, MDL_SKELETON = 0x0C, MDL_VIEW = 0x38, MDL_RECT = 0x3C, MDL_VISIBLE = 0x4C,
    MDL_CHILDREN = 0xA0, MDL_POS = 0x140, MDL_YAW = 0x158
};
enum { SKEL_ANIM = 0x64, SKEL_BONE = 0x6C, SKEL_FRAME = 0x74, ANIM_NUMBER = 0x04, BONE_TIME = 0x88 };

// ---- settings ------------------------------------------------------------------------------
static struct { int log, trace; double height; } cfg;
bool g_enabled = false;
static bool g_ready;  // sprites are loaded
static char g_dir[MAX_PATH];
static FILE* g_log;

void logf(const char* fmt, ...) {
    if (!g_log) return;
    va_list a;
    va_start(a, fmt);
    vfprintf(g_log, fmt, a);
    va_end(a);
    fputc('\n', g_log);
    fflush(g_log);
}

// ---- which sprite for which animation ------------------------------------------------------
struct Rule {
    int game, view, views[8], loop[8], celFrom, celTo;  // views: that of each direction, view is the line's own
    bool flip[8], walk, centre, flat, clean, swim, blow, sit;
    double up;          // sprite pixels to raise it by, for somebody on a chair
    double tilt;        // lying flat: how far the head is raised, in radians
    double size, step;  // step: sprite pixels covered per frame of a walk
    int every;          // frames of QFG5 to one picture, for somebody who stays where he is; 0 = by the clock
};
static std::map<int, std::map<int, Rule>> g_rules;  // model -> animation (-1 = any other) -> sprite
struct Fit { double size, up; };
static std::map<int, Fit> g_fit;  // model -> what brings our picture to the size and place of the 3D figure
static bool g_have[5];                              // which of the older games could be opened
enum { RIGHT, LEFT, FRONT, BACK, FRONT_RIGHT, FRONT_LEFT, BACK_RIGHT, BACK_LEFT };

static bool g_people;  // returning characters as well as the hero
enum { HERO = 10 };

enum { ROOM = 100000 };  // rules for one room only are kept under animation + room * ROOM
int g_room;
DWORD g_cheerFrom, g_deadFrom;
enum { CHEERS = 1036, CHEER_LASTS = 3000, CHEER_FRAME = 140, DIES = 1001, DEATH_FRAME = 130 };

static bool parseRule(char* line, int lineNo) {
    char *ctx = 0, *f[4];
    for (int i = 0; i < 4; i++)
        if (!(f[i] = strtok_s(i ? 0 : line, " \t\r\n", &ctx))) return i == 0;
    if (!strcmp(f[0], "fit")) {
        double size = atof(f[2]) / 100;
        if (size < 0.2 || size > 5) return false;
        g_fit[atoi(f[1])] = {size, atof(f[3])};
        return true;
    }
    int model = atoi(f[0]), a0 = -1, a1 = -1, n = 0;
    if (*f[1] != '*' && sscanf_s(f[1], "%d-%d", &a0, &a1) == 1) a1 = a0;
    if (model != HERO && !g_people) return true;
    Rule r = {4, atoi(f[2])};
    if (f[2][1] == ':') r.game = f[2][0] == 'f' ? qfg4::FOLK : f[2][0] - '0', r.view = atoi(f[2] + 2);
    if (r.game != qfg4::FOLK && (r.game < 1 || r.game > 4)) return false;
    if (r.game != qfg4::FOLK && !g_have[r.game]) return true;  // that game is not installed: this one stays 3D
    r.celTo = 9999;
    r.size = 1;
    r.step = 4;
    int loop[8], views[8];
    bool flip[8];
    char* c2 = 0;
    for (char* p = strtok_s(f[3], ",", &c2); p && n < 8; p = strtok_s(0, ",", &c2), n++) {
        const char* slash = strchr(p, '/');
        views[n] = slash ? atoi(p) : r.view;
        loop[n] = atoi(slash ? slash + 1 : p);
        flip[n] = strchr(p, 'm') != 0;
    }
    static const u8 from2[8] = {0, 1, 0, 1, 0, 1, 0, 1}, from4[8] = {0, 1, 2, 3, 0, 1, 0, 1};
    if (n != 1 && n != 2 && n != 4 && n != 8) return false;
    for (int i = 0; i < 8; i++) {
        int k = n == 8 ? i : n == 4 ? from4[i] : n == 2 ? from2[i] : 0;
        r.views[i] = views[k];
        r.loop[i] = loop[k];
        r.flip[i] = flip[k];
    }
    while (char* o = strtok_s(0, " \t\r\n", &ctx)) {
        int x, y;
        if (!strcmp(o, "walk")) r.walk = true;
        else if (!strcmp(o, "centre")) r.centre = true;
        else if (!strcmp(o, "flat")) r.flat = r.centre = r.clean = true;
        else if (!strcmp(o, "swim")) r.swim = r.flat = r.centre = true;
        else if (!strcmp(o, "blow")) r.blow = true;
        else if (sscanf_s(o, "up=%d", &x) == 1) r.up = x;
        else if (sscanf_s(o, "tilt=%d", &x) == 1) r.tilt = x * 3.14159265358979 / 180;
        else if (sscanf_s(o, "room=%d", &x) == 1) a0 += x * ROOM, a1 += x * ROOM;
        else if (!strcmp(o, "clean")) r.clean = true;
        else if (!strcmp(o, "sit")) r.sit = true;
        else if (sscanf_s(o, "cels=%d-%d", &x, &y) == 2) r.celFrom = x, r.celTo = y;
        else if (sscanf_s(o, "size=%d", &x) == 1) r.size = x / 100.0;
        else if (sscanf_s(o, "every=%d", &x) == 1 && x > 0) r.every = x;
        else if (!strncmp(o, "step=", 5) && atof(o + 5) > 0) r.step = atof(o + 5);
        else logf("sprites.txt line %d: unknown option %s", lineNo, o);
    }
    if (a1 - a0 > 1000) return false;
    for (int a = a0; a <= a1; a++) g_rules[model][a] = r;
    return true;
}

static void loadRules() {
    char path[MAX_PATH], line[512];
    sprintf_s(path, "%s\\sprites.txt", g_dir);
    FILE* f;
    if (fopen_s(&f, path, "r")) {
        logf("cannot open %s", path);
        return;
    }
    for (int n = 1; fgets(line, sizeof line, f); n++) {
        if (char* c = strchr(line, '#')) *c = 0;
        if (!parseRule(line, n)) logf("sprites.txt line %d: not understood", n);
    }
    fclose(f);
}

// ---- per-model state -----------------------------------------------------------------------
struct State {
    int side;    // swimming: 1 = head to the right, -1 = to the left
    double way[2];  // the last change of place
    double pos[3], light;
    double gone, clock;  // distance covered so far; the animation clock when last seen
    int sector, lastAnim;
    DWORD seen, moved, ticked;  // last time it was seen, changed place, and its animation clock ran
    bool haveSector;
};
static std::unordered_map<void*, State> g_state;

static State& stateFor(void* m) {
    DWORD now = GetTickCount() | 1;
    State& s = g_state[m];
    // Memory is reused between rooms, so forget a model that has not been updated for a while.
    if (!s.seen || now - s.seen > 1000) {
        memset(&s, 0, sizeof s);
        memcpy(s.pos, &at<double>(m, MDL_POS), sizeof s.pos);
        s.light = 1;
        s.side = 1;
        if (cfg.trace) logf("model %p number %d", m, at<int>(m, MDL_NUMBER));
    }
    s.seen = now;
    return s;
}

int g_heroAs = HERO;  // for tests: the hero is drawn with the sprites of this character

typedef void(__thiscall* MarkDirtyFn)(void* view, const RECT* r);
ModelFn origTransform, origDraw;

static void* engine() { return *(void**)ADDR_ENGINE; }

static void viewSize(int& w, int& h) {
    RECT v = at<RECT>(engine(), ENG_VIEW);
    w = v.right - v.left;
    h = v.bottom - v.top;
}

static void clampRect(RECT& r, int w, int h) {
    if (r.left < 0) r.left = 0;
    if (r.top < 0) r.top = 0;
    if (r.right > w) r.right = w;
    if (r.bottom > h) r.bottom = h;
}

// Screen rectangle of a model and everything attached to it (weapon, shield...).
static void unionRect(void* m, RECT& out, bool& any) {
    if (at<int>(m, MDL_VISIBLE)) {
        RECT r = at<RECT>(m, MDL_RECT);
        if (any) UnionRect(&out, &out, &r);
        else out = r;
        any = true;
    }
    for (u8* c = at<u8*>(m, MDL_CHILDREN); c; c = at<u8*>(c, 8)) unionRect(c + 0x10, out, any);
}

// ---- choosing and placing the sprite -------------------------------------------------------
struct Placed {
    const qfg4::View* view;
    const qfg4::Cel* cel;
    double left, top, sx, sy;  // screen position and size of one sprite pixel
    bool flip, flat;
    double hx, hy;  // lying flat: where the head points, to the right and up the screen
    int side;       // the same: -1 = mirrored, head to the left
    RECT rect;
};

int g_foeAs;

// A monster with paintings from every side; the invader has others when he holds a bow.
static const qfg4::FieldArt* fieldArt(void* m) {
    enum { INVADER = 74, BOW = 17 };
    const int who = at<int>(m, MDL_NUMBER);
    if (who < 60 || g_rules.count(who)) return 0;
    if (g_foeAs) return qfg4::fieldArt(g_foeAs);
    void* skel = at<void*>(m, MDL_SKELETON);
    return qfg4::fieldArt(who == INVADER && skel && showsPart(skel, BOW) ? who + 1000 : who);
}

static bool ours(void* m) { return g_rules.count(at<int>(m, MDL_NUMBER)) || fieldArt(m); }

static bool placeFoe(void* m, State& s, Placed& p, const qfg4::FieldArt& art) {
    enum { MDL_SCALE = 0x170 };
    if (!qfg4::hdSprites) return false;
    void *skel = at<void*>(m, MDL_SKELETON), *mv = at<void*>(m, MDL_VIEW);
    void* anim = skel ? at<void*>(skel, SKEL_ANIM) : 0;
    if (!mv || !anim) return false;
    const DWORD now = GetTickCount();
    const int frame = at<int>(skel, SKEL_FRAME);
    if (frame != s.clock) s.clock = frame, s.ticked = now;
    const bool moving = now - s.moved < 150, ticking = now - s.ticked < 250;
    auto move = art.moves.find(at<int>(anim, ANIM_NUMBER) % 100);
    const bool own = move != art.moves.end() && !g_foeAs;
    if (!own) move = art.moves.find(moving ? art.walk : art.ready);  // turning, dodging and such
    if (move == art.moves.end()) return false;

    double* cam = (double*)(at<u8*>(mv, 0x14) + 0x78);
    double *pos = &at<double>(m, MDL_POS), *mat = &at<double>(mv, 0x68);
    double d[3] = {pos[0] - cam[0], pos[1] - cam[1], pos[2] - cam[2]}, c[3];
    for (int i = 0; i < 3; i++) c[i] = mat[i] * d[0] + mat[i + 3] * d[1] + mat[i + 6] * d[2];
    if (c[2] < 5) return false;
    int w, h;
    viewSize(w, h);
    const double k = at<double>(mv, 0xB0) * (w / 2) / c[2], ax = w / 2 + c[0] * k, ay = h / 2 + c[1] * k;
    if (fabs(ax) > 5000 || fabs(ay) > 5000) return false;

    double rel = (at<double>(m, MDL_YAW) - atan2(d[1], d[0])) / 0.78539816339744831, off = rel - s.sector;
    off -= 8 * floor(off / 8 + 0.5);
    if (!s.haveSector || fabs(off) > 0.6) s.sector = (int)floor(rel + 0.5) & 7, s.haveSector = true;
    static const u8 side[8] = {4, 3, 2, 1, 0, 1, 2, 3};
    const int loop = move->second.loop + side[s.sector];
    if (loop >= (int)art.view.loops.size() || art.view.loops[loop].cels.empty()) return false;
    const auto& cels = art.view.loops[loop].cels;
    const int n = (int)cels.size();
    int cel = own ? frame * n / max(1, move->second.frames) : 0;
    if (moving && (!own || !ticking)) cel = (int)fmod(s.gone * 1.2, n);  // the clock stands still: never slide along
    else if (!own) cel = now / 200 % n;
    cel = max(0, min(n - 1, cel));

    const double f = k * at<double>(m, MDL_SCALE) / art.unit;  // of the screen's pixels to one of the picture's
    const int i = loop * 64 + cel;
    p.view = &art.view, p.cel = &cels[cel];
    p.flip = s.sector > 4, p.flat = false, p.hx = 0, p.hy = 1, p.side = 1;
    p.sx = 8 * f, p.sy = 9.6 * f;
    const double wide = (p.cel->w + 2 * qfg4::MARGIN) * 8, gx = p.flip ? wide - art.at[i * 2] : art.at[i * 2];
    p.left = ax - gx * f + qfg4::MARGIN * p.sx;
    p.top = ay - art.at[i * 2 + 1] * f + qfg4::MARGIN * p.sy;
    p.rect = {(int)floor(p.left - qfg4::MARGIN * p.sx), (int)floor(p.top - qfg4::MARGIN * p.sy), (int)ceil(p.left + (p.cel->w + qfg4::MARGIN) * p.sx),
              (int)ceil(p.top + (p.cel->h + qfg4::MARGIN) * p.sy)};
    clampRect(p.rect, w, h);
    if (cfg.trace) {
        static std::map<std::vector<int>, int> seen;
        std::vector<int> key = {g_room, at<int>(anim, ANIM_NUMBER), s.sector, moving, ticking};
        if (++seen[key] == 3)
            logf("foe room %d anim %d%s sector %d moving %d ticking %d frame %d cel %d time %.2f scale %.3f up %.2f %.2f %.2f light %.2f of %d ours %ld %ld %ld %ld", g_room, key[1], own ? "" : " (none)", s.sector,
                 moving, ticking, frame, cel, at<void*>(skel, SKEL_BONE) ? at<double>(at<void*>(skel, SKEL_BONE), BONE_TIME) : -1, at<double>(m, MDL_SCALE), mat[6], mat[7], mat[8], s.light, art.bright,
                 p.rect.left, p.rect.top, p.rect.right, p.rect.bottom);
    }
    return p.rect.left < p.rect.right && p.rect.top < p.rect.bottom;
}

static bool place(void* m, State& s, Placed& p) {
    if (const qfg4::FieldArt* art = fieldArt(m)) return placeFoe(m, s, p, *art);
    int who = at<int>(m, MDL_NUMBER);
    auto rules = g_rules.find(who == HERO ? g_heroAs : who);
    void* skel = at<void*>(m, MDL_SKELETON);
    void* mv = at<void*>(m, MDL_VIEW);
    if (rules == g_rules.end() || !skel || !mv) return false;
    void *anim = at<void*>(skel, SKEL_ANIM), *bone = at<void*>(skel, SKEL_BONE);
    int number = anim ? at<int>(anim, ANIM_NUMBER) : -1;
    double t = bone ? at<double>(bone, BONE_TIME) : 0;
    if (number != s.lastAnim) {
        s.lastAnim = number;
        if (cfg.trace) logf("model %d animation %d", at<int>(m, MDL_NUMBER), number);
    }
    DWORD now = GetTickCount();
    if (t != s.clock) s.clock = t, s.ticked = now;
    bool moving = now - s.moved < 150, ticking = now - s.ticked < 150;
    auto rule = rules->second.find(number + g_room * ROOM);
    if (rule == rules->second.end() || !g_room) rule = rules->second.find(-1 + g_room * ROOM);
    if (rule == rules->second.end() || !g_room) rule = rules->second.find(number);
    if (rule != rules->second.end() && rule->second.walk && !moving) rule = rules->second.end();
    if (rule != rules->second.end() && !rule->second.walk && !rule->second.centre && !rule->second.sit && moving && !ticking)
        rule = rules->second.end();  // a pose held while covering ground, such as walking with a weapon out
    if (rule == rules->second.end() && moving)  // turning on the move, for instance: never slide along standing
        for (rule = rules->second.begin(); rule != rules->second.end() && !rule->second.walk;) ++rule;
    if (rule == rules->second.end()) rule = rules->second.find(-1);
    if (rule == rules->second.end()) return false;
    bool cheering = false;
    if (who == HERO && g_cheerFrom) {  // a won battle: the flourish with the sword, then both arms up
        auto cheer = rules->second.find(CHEERS);
        if (moving || now - g_cheerFrom > CHEER_LASTS || cheer == rules->second.end()) g_cheerFrom = 0;
        else rule = cheer, cheering = true;
    }
    // Without health he goes to his knees and falls on his face, whatever the game has him do until its last screen comes.
    bool dying = false;
    if (who == HERO && !heroDead()) g_deadFrom = 0;
    else if (who == HERO && !rule->second.swim) {
        auto death = rules->second.find(DIES);
        if (!g_deadFrom) g_deadFrom = now;
        if (death != rules->second.end()) rule = death, dying = true, cheering = false;
    }
    const Rule& r = rule->second;

    // Camera space position of the feet; the matrix is column-major.
    double* cam = (double*)(at<u8*>(mv, 0x14) + 0x78);
    double* pos = &at<double>(m, MDL_POS);
    double* mat = &at<double>(mv, 0x68);
    double d[3] = {pos[0] - cam[0], pos[1] - cam[1], pos[2] - cam[2]}, c[3];
    for (int i = 0; i < 3; i++) c[i] = mat[i] * d[0] + mat[i + 3] * d[1] + mat[i + 6] * d[2];
    if (c[2] < 5) return false;
    int w, h;
    viewSize(w, h);
    double k = at<double>(mv, 0xB0) * (w / 2) / c[2];
    double ax = floor(w / 2 + c[0] * k), ay = floor(h / 2 + c[1] * k);
    if (fabs(ax) > 5000 || fabs(ay) > 5000) return false;

    // Yaw is the heading. Counted anticlockwise in eighths from "walking away from the camera",
    // with some hysteresis so the picture does not flicker between two directions.
    double rel = (at<double>(m, MDL_YAW) - atan2(d[1], d[0])) / 0.78539816339744831;
    double off = rel - s.sector;
    off -= 8 * floor(off / 8 + 0.5);
    if (!s.haveSector || fabs(off) > 0.6) {
        s.sector = (int)floor(rel + 0.5) & 7;
        s.haveSector = true;
    }
    static const u8 facing[8] = {BACK, BACK_LEFT, LEFT, FRONT_LEFT, FRONT, FRONT_RIGHT, RIGHT, BACK_RIGHT};
    int dir = facing[s.sector];

    p.view = r.swim ? qfg4::swimView(r.tilt) : r.clean ? qfg4::cleanView(r.game, r.views[dir]) : qfg4::viewOf(r.game, r.views[dir]);
    const qfg4::View* blow = r.blow ? qfg4::swimBlow(r.tilt, weaponKind(weaponOut())) : 0;
    if (blow) p.view = blow;
    p.flat = r.flat;
    // Always across the screen, level unless tilted, head to the side he is going; straight up or down keeps the side he
    // had. On the move the way he goes decides, since he turns more slowly than he sets off. To the left is the mirror image.
    double side = -sin(s.sector * 0.78539816339744831), way = hypot(s.way[0], s.way[1]);
    if (moving && way > 0) side = (mat[0] * s.way[0] + mat[3] * s.way[1]) / way;
    if (fabs(side) > 0.1) s.side = side < 0 ? -1 : 1;
    p.side = s.side;
    p.hx = cos(r.tilt), p.hy = sin(r.tilt);
    if (!p.view || r.loop[dir] < 0 || r.loop[dir] >= (int)p.view->loops.size()) return false;
    const qfg4::Loop& loop = p.view->loops[r.loop[dir]];
    int last = min(r.celTo, (int)loop.cels.size() - 1), cels = last - r.celFrom + 1;
    if (cels <= 0) return false;
    // A standing hero is this many pixels tall in each game. Their 320x200 pixels were 1.2 times as tall as wide.
    static const double heroPixels[5] = {0, 48, 48, 55, 55};
    const double tall = r.game == qfg4::FOLK ? 55 : heroPixels[r.game];
    // The old figures stand a little above their spot, and the lens of QFG5 shows its own a little below theirs.
    static const double LOWER = 1.5;
    auto fit = g_fit.find(who);
    const double size = r.size * (fit == g_fit.end() ? 1 : fit->second.size), up = r.up - LOWER + (fit == g_fit.end() ? 0 : fit->second.up);
    // The old games showed the next frame of a walk with every step, so feet stay where they are put down.
    // Quest for Glory 5 often stops a model's clock while it moves, which must not freeze the legs.
    int frame = max(0, min(cels - 1, (int)(t * cels)));
    // Those who stay where they are have no running clock, but the number of the frame, which may run backwards too.
    if (r.every) frame = max(0, min(cels - 1, at<int>(skel, SKEL_FRAME) / r.every));
    else
    if (r.walk || (moving && !ticking && !r.sit))
        frame = (int)fmod(s.gone * tall * 1.2 / (cfg.height * size) / r.step, cels);
    else if (r.centre && !ticking)  // afloat: keep the arms going
        frame = now / 150 % cels;
    if (r.swim && !blow) frame = now / (cels == qfg4::STROKE ? 110 : 170) % cels;  // an even stroke, whatever the game's own clock does
    if (cheering) frame = (now - g_cheerFrom) / CHEER_FRAME, frame = frame < cels ? frame : 0;
    if (dying) frame = min(cels - 1, (int)((now - g_deadFrom) / DEATH_FRAME));
    p.cel = &loop.cels[r.celFrom + frame];
    p.flip = loop.mirror != r.flip[dir];
    if (cfg.trace > 2 && who == HERO)
        logf("pose %lu anim %d time %.3f moved %lu view %d loop %d cel %d at %.2f %.2f", now, number, t,
             now - s.moved, r.views[dir], r.loop[dir], (int)(p.cel - &loop.cels[0]), at<double>(m, MDL_POS), at<double>(m, MDL_POS + 8));

    p.sy = cfg.height * k / tall * size;
    p.sx = p.sy / 1.2;
    double ox = p.cel->w / 2 - p.cel->dx;
    if (p.flip) ox = p.cel->w - ox;
    p.left = ax - ox * p.sx;
    p.top = ay - (p.cel->h - p.cel->dy + up) * p.sy;
    if (r.centre) {
        RECT b;
        bool any = false;
        unionRect(m, b, any);
        if (any) {
            p.left = (b.left + b.right - p.cel->w * p.sx) / 2;
            p.top = (b.top + b.bottom - p.cel->h * p.sy) / 2;
        }
    }
    const double edge = qfg4::painted(*p.cel) ? qfg4::MARGIN : 0;
    if (r.flat) {  // the picture turned about its middle
        double w2 = p.cel->w * p.sx / 2, h2 = p.cel->h * p.sy / 2, cx = p.left + w2, cy = p.top + h2;
        w2 += edge * p.sx, h2 += edge * p.sy;
        double rx = fabs(p.hy) * w2 + fabs(p.hx) * h2, ry = fabs(p.hx) * w2 + fabs(p.hy) * h2;
        p.rect = {(int)floor(cx - rx), (int)floor(cy - ry), (int)ceil(cx + rx), (int)ceil(cy + ry)};
        clampRect(p.rect, w, h);
        return p.rect.left < p.rect.right && p.rect.top < p.rect.bottom;
    }
    p.rect.left = (int)floor(p.left - edge * p.sx);
    p.rect.top = (int)floor(p.top - edge * p.sy);
    p.rect.right = (int)ceil(p.left + (p.cel->w + edge) * p.sx);
    p.rect.bottom = (int)ceil(p.top + (p.cel->h + edge) * p.sy);
    clampRect(p.rect, w, h);
    return p.rect.left < p.rect.right && p.rect.top < p.rect.bottom;
}

// For the townspeople: who is to be seen in which room, doing what, and from which side.
static void noteSeen(void* m) {
    int who = at<int>(m, MDL_NUMBER);
    void *mv = at<void*>(m, MDL_VIEW), *skel = at<void*>(m, MDL_SKELETON), *anim = skel ? at<void*>(skel, SKEL_ANIM) : 0;
    if (who < 30 || who > 115 || !mv || !anim || !at<int>(m, MDL_VISIBLE)) return;
    double* cam = (double*)(at<u8*>(mv, 0x14) + 0x78);
    double* pos = &at<double>(m, MDL_POS);
    double turn = (at<double>(m, MDL_YAW) - atan2(pos[1] - cam[1], pos[0] - cam[0])) * 57.29577951308232;
    turn -= 360 * floor(turn / 360);  // 0 = walking away from the camera, anticlockwise
    static std::map<std::vector<int>, int> seen;
    std::vector<int> key = {g_room, who, at<int>(anim, ANIM_NUMBER), (int)(turn / 15 + 0.5) % 24};
    if (++seen[key] == 3) {
        RECT r = at<RECT>(m, MDL_RECT);
        logf("seen room %d model %d animation %d turn %.0f rect %ld %ld %ld %ld", key[0], who, key[2], turn, r.left, r.top, r.right, r.bottom);
    }
}

// For tests: the pixels of the 3D figure (with what he carries), the game's own box around him, and the pixels of our picture.
static RECT g_solid;
static void noteFit(void* m, State& s, const Placed& p) {
    static std::map<std::vector<int>, int> seen;
    void *skel = at<void*>(m, MDL_SKELETON), *anim = at<void*>(skel, SKEL_ANIM);
    if (!at<int>(m, MDL_VISIBLE) || !anim) return;
    std::vector<int> key = {g_room, at<int>(m, MDL_NUMBER), at<int>(anim, ANIM_NUMBER), s.sector, qfg4::hdSprites + 2 * qfg4::heroLook, at<int>(skel, SKEL_FRAME) / 4};
    if (++seen[key] != 3) return;
    RECT a = g_solid, b, c = {99999, 99999, -99999, -99999};
    bool any = false;
    unionRect(m, b, any);
    qfg4::Painting art(*p.cel, p.flip, p.left, p.top, p.sx, p.sy);
    art.flat = p.flat, art.hx = p.hx, art.hy = p.hy, art.side = p.side;
    bool has = qfg4::painted(*p.cel);
    for (int y = (int)p.top - 20; y < p.top + p.cel->h * p.sy + 20; y++)
        for (int x = (int)p.left - 20; x < p.left + p.cel->w * p.sx + 20; x++) {
            int out[4] = {0, 0, 0, 0}, i = (int)floor((x + 0.5 - p.left) / p.sx), j = (int)floor((y + 0.5 - p.top) / p.sy);
            if (has) art.at(x, y, 1, out);
            else if (i >= 0 && j >= 0 && i < p.cel->w && j < p.cel->h) {
                int q = p.cel->px[j * p.cel->w + (p.flip ? p.cel->w - 1 - i : i)];
                out[3] = q == p.cel->skip || p.view->clear[q] ? 0 : 255;
            }
            if (out[3] > 127) c.left = min(c.left, (LONG)x), c.right = max(c.right, (LONG)x + 1), c.top = min(c.top, (LONG)y), c.bottom = max(c.bottom, (LONG)y + 1);
        }
    logf("fit room %d model %d anim %d sector %d hd %d frame %d scale %.3f foot %.0f %.0f model %ld %ld %ld %ld all %ld %ld %ld %ld ours %ld %ld %ld %ld cel %d", key[0], key[1], key[2], key[3], key[4],
         at<int>(skel, SKEL_FRAME), p.sy, p.left, p.top, a.left, a.top, a.right, a.bottom, b.left, b.top, b.right, b.bottom, c.left, c.top, c.right, c.bottom, p.cel->art);
}

static void __fastcall hookTransform(void* m, void*) {
    origTransform(m, 0);
    if (cfg.trace) noteSeen(m);
    if (!g_ready || !at<void*>(m, MDL_VIEW) || !ours(m)) return;
    State& s = stateFor(m);
    double* pos = &at<double>(m, MDL_POS);
    double way = hypot(pos[0] - s.pos[0], pos[1] - s.pos[1]);
    if (way > 0.002) s.moved = GetTickCount(), s.way[0] = pos[0] - s.pos[0], s.way[1] = pos[1] - s.pos[1];
    if (way < 5) s.gone += way;  // more is being put somewhere else
    memcpy(s.pos, pos, sizeof s.pos);
    Placed p;
    // The sprite can reach past the model, so have the backdrop repainted there as well.
    if (g_enabled && place(m, s, p)) {
        ((MarkDirtyFn)ADDR_MARKDIRTY)(at<void*>(m, MDL_VIEW), &p.rect);
    }
}

// ---- drawing -------------------------------------------------------------------------------
static std::vector<u16> g_oldColor, g_oldZ;
static int g_depth;

static void __fastcall hookDraw(void* m, void*) {
    RECT r;
    bool any = false;
    Placed p;
    if (!g_ready || !g_enabled || g_depth || !at<void*>(m, MDL_VIEW) || !ours(m)) {
        origDraw(m, 0);
        return;
    }
    unionRect(m, r, any);
    int w, h;
    viewSize(w, h);
    if (any) {
        InflateRect(&r, 2, 2);
        clampRect(r, w, h);
    }
    void* e = engine();
    int pitch = at<int>(e, ENG_PITCH);
    u8* zbuf = at<u8*>(e, ENG_ZBUF);
    u8* color = at<u8*>(e, ENG_COLOR);
    State& s = stateFor(m);
    if (!any || r.left >= r.right || r.top >= r.bottom || !color || !zbuf || !place(m, s, p)) {
        origDraw(m, 0);
        return;
    }
    RECT v = at<RECT>(e, ENG_VIEW);
    color += v.top * pitch + v.left * 2;
    bool is555 = at<int>(e, ENG_IS555) != 0;
    int rw = r.right - r.left, rh = r.bottom - r.top;

    g_oldColor.resize(rw * rh);
    g_oldZ.resize(rw * rh);
    for (int y = 0; y < rh; y++) {
        memcpy(&g_oldColor[y * rw], color + (r.top + y) * pitch + r.left * 2, rw * 2);
        memcpy(&g_oldZ[y * rw], zbuf + (r.top + y) * pitch + r.left * 2, rw * 2);
    }
    if (cfg.trace) {
        g_solid = {99999, 99999, -99999, -99999};
        for (int y = 0; y < rh; y++) memset(zbuf + (r.top + y) * pitch + r.left * 2, 0xFF, rw * 2);  // nothing in front of him
        g_depth++;
        origDraw(m, 0);
        g_depth--;
        for (int y = 0; y < rh; y++) {
            u16* zp = (u16*)(zbuf + (r.top + y) * pitch) + r.left;
            for (int x = 0; x < rw; x++)
                if (zp[x] != 0xFFFF)
                    g_solid.left = min(g_solid.left, r.left + x), g_solid.right = max(g_solid.right, r.left + x + 1), g_solid.top = min(g_solid.top, r.top + y),
                    g_solid.bottom = max(g_solid.bottom, r.top + y + 1);
            memcpy(color + (r.top + y) * pitch + r.left * 2, &g_oldColor[y * rw], rw * 2);
            memcpy(zp, &g_oldZ[y * rw], rw * 2);
        }
        noteFit(m, s, p);
    }
    g_depth++;
    origDraw(m, 0);
    g_depth--;

    // Take the model off again, noting how near and how bright it was. Pixels whose depth did not
    // change are its shadow, which stays.
    u16 z = 0xFFFF;
    int touched = 0, histogram[32] = {0};
    for (int y = 0; y < rh; y++) {
        u16* cp = (u16*)(color + (r.top + y) * pitch) + r.left;
        u16* zp = (u16*)(zbuf + (r.top + y) * pitch) + r.left;
        for (int x = 0; x < rw; x++) {
            if (zp[x] == g_oldZ[y * rw + x]) continue;
            int c = cp[x], R = is555 ? (c >> 10) & 31 : c >> 11, G = is555 ? (c >> 5) & 31 : (c >> 6) & 31;
            histogram[max(R, max(G, c & 31))]++;
            if (zp[x] < z) z = zp[x];
            cp[x] = g_oldColor[y * rw + x];
            zp[x] = g_oldZ[y * rw + x];
            touched++;
        }
    }
    if (!touched) return;  // completely hidden behind scenery

    // Follow the scene's brightness (fades, dark rooms) through the model's lightest parts.
    if (touched > 60) {
        int level = 31, count = 0;
        while (level > 0 && (count += histogram[level]) < touched / 20) level--;
        s.light = min(1.0, level / 17.0);
        static DWORD last;
        if (cfg.trace > 1 && GetTickCount() - last > 500) {
            last = GetTickCount();
            logf("light level %d anchor sprite %ld,%ld,%ld,%ld model %ld,%ld,%ld,%ld scale %.2f z %d", level,
                 p.rect.left, p.rect.top, p.rect.right, p.rect.bottom, r.left, r.top, r.right, r.bottom, p.sy, z);
        }
    }
    u16 ramp[256];
    for (int i = 0; i < 256; i++) {
        int R = (int)(p.view->pal[i][0] * s.light), G = (int)(p.view->pal[i][1] * s.light);
        int B = (int)(p.view->pal[i][2] * s.light);
        ramp[i] = (u16)(is555 ? (R >> 3) << 10 | (G >> 3) << 5 | B >> 3 : (R >> 3) << 11 | (G >> 2) << 5 | B >> 3);
    }
    if (qfg4::painted(*p.cel)) {
        qfg4::Painting q(*p.cel, p.flip, p.left, p.top, p.sx, p.sy);
        q.light = s.light, q.flat = p.flat, q.hx = p.hx, q.hy = p.hy, q.side = p.side;
        qfg4::draw(q, (WORD*)color, pitch / 2, p.rect, v.left, v.top, is555, (WORD*)zbuf, z);
        return;
    }
    for (int y = p.rect.top; y < p.rect.bottom; y++) {
        int sy = (int)((y + 0.5 - p.top) / p.sy);
        if (!p.flat && (y + 0.5 < p.top || sy >= p.cel->h)) continue;
        u16* cp = (u16*)(color + y * pitch);
        u16* zp = (u16*)(zbuf + y * pitch);
        for (int x = p.rect.left; x < p.rect.right; x++) {
            double fx = (x + 0.5 - p.left) / p.sx;
            if (p.flat) {
                double w2 = p.cel->w * p.sx / 2, h2 = p.cel->h * p.sy / 2;
                double right = (x + 0.5 - p.left - w2) * p.side, away = p.top + h2 - y - 0.5;
                fx = (w2 + right * p.hy - away * p.hx) / p.sx;
                double fy = (h2 - right * p.hx - away * p.hy) / p.sy;
                if (fy < 0 || fy >= p.cel->h) continue;
                sy = (int)fy;
            }
            int sx = (int)fx;
            if (fx < 0 || sx >= p.cel->w || z > zp[x]) continue;
            int c = p.cel->px[sy * p.cel->w + (p.flip ? p.cel->w - 1 - sx : sx)];
            if (c == p.cel->skip || p.view->clear[c]) continue;
            cp[x] = ramp[c];
            zp[x] = z;
        }
    }
}

// ---- installation --------------------------------------------------------------------------
// Says in the log where the game crashed: the address, registers and what may be return addresses.
static LONG CALLBACK onCrash(EXCEPTION_POINTERS* x) {
    static int told;
    const EXCEPTION_RECORD& e = *x->ExceptionRecord;
    const CONTEXT& c = *x->ContextRecord;
    if (e.ExceptionCode != EXCEPTION_ACCESS_VIOLATION || c.Eip < 0x401000 || c.Eip > 0x510000 || told++ > 2) return EXCEPTION_CONTINUE_SEARCH;
    logf("crash at %08lx touching %08lx; eax %lx ebx %lx ecx %lx edx %lx esi %lx edi %lx ebp %lx", c.Eip, (DWORD)e.ExceptionInformation[1],
         c.Eax, c.Ebx, c.Ecx, c.Edx, c.Esi, c.Edi, c.Ebp);
    DWORD* sp = (DWORD*)c.Esp;
    char line[400] = "";
    for (int i = 0, n = 0; i < 300 && n < 16 && !IsBadReadPtr(sp + i, 4); i++)
        if (sp[i] > 0x401000 && sp[i] < 0x507000) sprintf_s(line + strlen(line), sizeof line - strlen(line), " %lx", sp[i]), n++;
    logf("called from:%s", line);
    return EXCEPTION_CONTINUE_SEARCH;
}

bool writeCode(DWORD addr, const void* bytes, int n) {
    DWORD old;
    if (!VirtualProtect((void*)addr, n, PAGE_EXECUTE_READWRITE, &old)) return false;
    memcpy((void*)addr, bytes, n);
    VirtualProtect((void*)addr, n, old, &old);
    FlushInstructionCache(GetCurrentProcess(), (void*)addr, n);
    return true;
}

void makeBranch(u8* out, u8 op, DWORD from, const void* to) {
    out[0] = op;
    *(DWORD*)(out + 1) = (DWORD)to - (from + 5);
}

void* detour(DWORD addr, void* hook, int n) {
    u8* t = (u8*)VirtualAlloc(0, 32, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!t) return 0;
    memcpy(t, (void*)addr, n);
    makeBranch(t + n, 0xE9, (DWORD)t + n, (void*)(addr + n));
    u8 p[16];
    memset(p, 0x90, sizeof p);
    makeBranch(p, 0xE9, addr, hook);
    return writeCode(addr, p, n) ? t : 0;
}

// Which painting of the hero is seen; kept for the next time.
void nextLook(int look) {
    static const char* const names[] = {"painted", "original sprite"};
    qfg4::heroLook = max(0, min(qfg4::LOOKS - 1, look));
    char n[4];
    sprintf_s(n, "%d", qfg4::heroLook);
    WritePrivateProfileStringA("sprites", "HeroSprite", n, besideDll("qfg5_2d.ini"));
    char say[64];
    sprintf_s(say, "Hero: %s", names[qfg4::heroLook]);
    topbarNote(say);
    logf("%s", say);
}

static DWORD WINAPI hotkeyThread(void*) {
    bool was = false, wasHd = false, wasF9 = false, wasF8 = false;
    for (;;) {
        Sleep(30);
        bool down = (GetAsyncKeyState(VK_F11) & 0x8000) != 0;
        if (down && !was) {
            DWORD pid = 0;
            GetWindowThreadProcessId(GetForegroundWindow(), &pid);
            if (pid == GetCurrentProcessId()) {
                g_enabled = !g_enabled;
                logf("QFG4 sprites %s", g_enabled ? "on" : "off");
            }
        }
        was = down;
        down = (GetAsyncKeyState(VK_F9) & 0x8000) != 0;
        if (down && !wasF9) {
            DWORD pid = 0;
            GetWindowThreadProcessId(GetForegroundWindow(), &pid);
            if (pid == GetCurrentProcessId()) g_screens = !g_screens;
        }
        wasF9 = down;
        down = (GetAsyncKeyState(VK_F8) & 0x8000) != 0;
        if (down && !wasF8) {
            DWORD pid = 0;
            GetWindowThreadProcessId(GetForegroundWindow(), &pid);
            if (pid == GetCurrentProcessId()) nextLook((qfg4::heroLook + 1) % qfg4::LOOKS);
        }
        wasF8 = down;
        down = (GetAsyncKeyState(VK_F12) & 0x8000) != 0;
        if (down && !wasHd) {
            DWORD pid = 0;
            GetWindowThreadProcessId(GetForegroundWindow(), &pid);
            if (pid == GetCurrentProcessId()) {
                qfg4::hdSprites = !qfg4::hdSprites;
                WritePrivateProfileStringA("sprites", "HdSprites", qfg4::hdSprites ? "1" : "0", besideDll("qfg5_2d.ini"));  // for the next time too
                logf("HD sprites %d", qfg4::hdSprites);
            }
        }
        wasHd = down;
    }
}

static bool knownGame() {
    static const u8 prologue[] = {0x64, 0xA1, 0, 0, 0, 0};
    if ((DWORD)GetModuleHandleA(0) == 0x400000 && !memcmp((void*)ADDR_TRANSFORM, prologue, 6) &&
        !memcmp((void*)ADDR_DRAW, prologue, 6))
        return true;
    logf("unrecognised QfG5.exe: nothing patched");
    return false;
}

static void installSprites(const char* ini) {
    char folder[MAX_PATH];
    GetPrivateProfileStringA("sprites", "QFG4Folder", "D:\\Games\\Quest for Glory 4", folder, MAX_PATH, ini);
    g_enabled = GetPrivateProfileIntA("sprites", "Enabled", 1, ini) != 0;
    qfg4::hdSprites = GetPrivateProfileIntA("sprites", "HdSprites", 1, ini) != 0;
    qfg4::heroLook = max(0, min(qfg4::LOOKS - 1, (int)GetPrivateProfileIntA("sprites", "HeroSprite", 0, ini)));
    g_have[4] = qfg4::open(folder);
    if (g_have[4] && GetPrivateProfileIntA("sprites", "Characters", 1, ini)) {
        static const char* const where[4] = {0, "D:\\Games\\Quest for Glory (VGA)", "D:\\Games\\Quest for glory 2",
                                             "D:\\Games\\Quest for Glory 3"};
        for (int i = 1; i <= 3; i++) {
            char key[16];
            sprintf_s(key, "QFG%dFolder", i);
            GetPrivateProfileStringA(i == 3 ? "battle" : "sprites", key, where[i], folder, MAX_PATH, ini);
            g_have[i] = qfg4::openOther(i, folder);
        }
    }
    g_people = g_have[4] && GetPrivateProfileIntA("sprites", "Characters", 1, ini) != 0;
    loadRules();
    // Both functions begin with the 6-byte "mov eax, fs:[0]", which can be moved as it stands.
    origTransform = (ModelFn)detour(ADDR_TRANSFORM, (void*)hookTransform, 6);
    origDraw = (ModelFn)detour(ADDR_DRAW, (void*)hookDraw, 6);
    if (g_rules.empty() || !g_have[4]) {
        logf("the game will run with its own 3D characters");
        return;
    }
    g_ready = origTransform && origDraw;
    logf(g_ready ? "QFG4 sprites ready" : "hook installation failed");
}

const char* besideDll(const char* name) {
    static char path[MAX_PATH * 2];
    sprintf_s(path, "%s\\%s", g_dir, name);
    return path;
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, void*) {
    if (reason != DLL_PROCESS_ATTACH) return TRUE;
    DisableThreadLibraryCalls(inst);
    GetModuleFileNameA(inst, g_dir, MAX_PATH);
    *strrchr(g_dir, '\\') = 0;
    char ini[MAX_PATH], path[MAX_PATH];
    sprintf_s(ini, "%s\\qfg5_2d.ini", g_dir);
    cfg.log = GetPrivateProfileIntA("debug", "Log", 1, ini);
    cfg.trace = GetPrivateProfileIntA("debug", "Trace", 0, ini);
    if (getenv("QFG5_TRACE")) cfg.trace = atoi(getenv("QFG5_TRACE"));
    cfg.height = GetPrivateProfileIntA("sprites", "HeroHeight", 65, ini) / 10.0;
    if (cfg.log) {
        sprintf_s(path, "%s\\qfg5_2d.log", g_dir);
        g_log = _fsopen(path, "w", _SH_DENYNO);
    }
    if (!knownGame()) return TRUE;
    installSprites(ini);
    AddVectoredExceptionHandler(1, onCrash);
    installDisplay(g_dir, ini);
    installSound(ini);
    installBattle(g_dir, ini);
    installWeapons(ini);
    installTopbar(g_dir, ini);
    installChooser(g_dir, ini);
    installTitle(g_dir, ini);
    installTalk(ini);
    installRun(ini);
    installPortraits(g_dir, ini);
    installBoxes(g_dir, ini);
    installBackgrounds(g_dir, ini);
    installOverland(g_dir, ini);
    installScreens(ini);
    CloseHandle(CreateThread(0, 0, hotkeyThread, 0, 0, 0));
    return TRUE;
}
