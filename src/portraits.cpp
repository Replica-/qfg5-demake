// The faces shown while somebody speaks, taken from the older games. The game loads a face as picture 100000 + model
// with 15 frames, one per mouth shape. For those in portraits.txt it gets a picture made here in the same format.
#include <algorithm>
#include <map>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "shared.h"
#include "qfg4.h"

typedef unsigned char u8;
typedef unsigned short u16;

enum { FIRST = 100000, W = 80, H = 64, MOUTHS = 15, PALETTE = 8, LOOP = 520, HEAD = 28, NOTHING = 255 };

struct Face { int game, view, rest, x, y, w, h, face, mouths, mx, my, order[MOUTHS]; bool cut; };
static std::map<int, Face> g_faces;

enum { PAINTED = 5 };  // in place of a game's number
struct Picture { int w, h; std::vector<DWORD> px; };  // 0xAARRGGBB

// ---- reading the old faces -----------------------------------------------------------------
static void put(Picture& to, const qfg4::View& v, const qfg4::Loop& loop, const qfg4::Cel& c, int left, int top, bool mouth) {
    for (int y = 0; y < c.h; y++)
        for (int x = 0; x < c.w; x++) {
            int i = c.px[y * c.w + (loop.mirror ? c.w - 1 - x : x)], X = left + x, Y = top + y;
            if (i == c.skip || X < 0 || Y < 0 || X >= to.w || Y >= to.h) continue;
            DWORD p = 0xFF000000 | v.pal[i][0] << 16 | v.pal[i][1] << 8 | v.pal[i][2];
            DWORD& o = to.px[Y * to.w + X];
            if (mouth && p == 0xFF000000 && !o) continue;  // some mouths come with black around the face
            o = p;
        }
}

static Picture g_hero;  // his painted portrait, if there is one: portrait.png, its pixels 1.2 times as tall as wide like the others

static bool compose(const Face& f, int mouth, Picture& out) {
    if (f.game == PAINTED) return out = g_hero, true;
    if (f.game == 2) {
        std::vector<WORD> px;
        if (!qfg4::picture2(mouth && f.rest ? f.rest + mouth - 1 : f.view + mouth, out.w, out.h, px)) return false;
        out.px.resize(px.size());
        for (size_t i = 0; i < px.size(); i++) {
            int c = px[i];
            out.px[i] = c == 0xF81F ? 0 : 0xFF000000 | ((c >> 11) * 255 / 31) << 16 | ((c >> 5 & 63) * 255 / 63) << 8 | (c & 31) * 255 / 31;
        }
        return true;
    }
    const qfg4::View* v = qfg4::viewOf(f.game, f.view);
    if (!v || f.face >= (int)v->loops.size() || f.mouths >= (int)v->loops.size()) return false;
    const qfg4::Loop &face = v->loops[f.face], &mouths = v->loops[f.mouths];
    if (face.cels.empty() || mouth >= (int)mouths.cels.size()) return false;
    out.w = face.cels[0].w, out.h = face.cels[0].h;
    out.px.assign(out.w * out.h, 0);
    put(out, *v, face, face.cels[0], 0, 0, false);
    put(out, *v, mouths, mouths.cels[mouth], f.mx, f.my, true);
    return true;
}

// Takes away the plain colour behind the head, from the top corner of the shown part as far as it reaches.
static void cutOut(const Face& f, Picture& p) {
    int right = min(p.w, f.x + f.w), bottom = min(p.h, f.y + f.h);
    if (f.x >= right || f.y >= bottom) return;
    DWORD back = p.px[f.y * p.w + f.x];
    std::vector<int> todo;
    auto look = [&](int x, int y) {
        if (x < f.x || y < f.y || x >= right || y >= bottom) return;
        DWORD& c = p.px[y * p.w + x];
        if (!c) return;
        for (int s = 0; s < 24; s += 8)
            if (abs((int)(c >> s & 255) - (int)(back >> s & 255)) > 40) return;
        c = 0;
        todo.push_back(y * p.w + x);
    };
    look(f.x, f.y), look(right - 1, f.y);
    while (!todo.empty()) {
        int x = todo.back() % p.w, y = todo.back() / p.w;
        todo.pop_back();
        look(x - 1, y), look(x + 1, y), look(x, y - 1), look(x, y + 1);
    }
    for (int round = 0; round < 2; round++) {  // a blue background shines through at the edge of the hair
        std::vector<int> edge;
        for (int y = f.y; y < bottom; y++)
            for (int x = f.x; x < right; x++) {
                DWORD c = p.px[y * p.w + x];
                if (!c || (int)(c & 255) <= (int)(c >> 16 & 255) + 10) continue;
                if ((x > f.x && !p.px[y * p.w + x - 1]) || (x + 1 < right && !p.px[y * p.w + x + 1]) || (y > f.y && !p.px[(y - 1) * p.w + x])) edge.push_back(y * p.w + x);
            }
        for (int i : edge) p.px[i] = 0;
    }
}

// To 80x64, averaging; a pixel of the old games was 1.2 times as tall as wide. 0x8000 = nothing there.
static void shrink(const Face& f, const Picture& p, u16* out) {
    double k = min((double)W / f.w, H / (f.h * 1.2)), w = f.w * k, h = f.h * 1.2 * k, left = floor((W - w) / 2), top = H - h;
    enum { SUB = 6 };
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            int sum[3] = {0, 0, 0}, n = 0;
            for (int s = 0; s < SUB * SUB; s++) {
                double u = x + (s % SUB + 0.5) / SUB - left, v = y + (s / SUB + 0.5) / SUB - top;
                int X = f.x + (int)(u / k), Y = f.y + (int)(v / k / 1.2);
                if (u < 0 || v < 0 || u >= w || v >= h || X >= p.w || Y >= p.h) continue;
                DWORD c = p.px[Y * p.w + X];
                if (!c) continue;
                sum[0] += c >> 16 & 255, sum[1] += c >> 8 & 255, sum[2] += c & 255, n++;
            }
            out[y * W + x] = n * 2 < SUB * SUB ? 0x8000 : (u16)((sum[0] / n >> 3) << 10 | (sum[1] / n >> 3) << 5 | sum[2] / n >> 3);
        }
}

// ---- the game's format ---------------------------------------------------------------------
static void pack(const u8* row, std::vector<u8>& out) {
    for (int x = 0; x < W;) {
        int run = 1;
        while (x + run < W && run < 127 && row[x + run] == row[x]) run++;
        if (row[x] == NOTHING || run > 2) {  // what is not there must be a run
            out.push_back((u8)run), out.push_back(row[x]);
            x += run;
            continue;
        }
        int n = 0;
        while (x + n < W && n < 127 && row[x + n] != NOTHING && !(x + n + 2 < W && row[x + n] == row[x + n + 1] && row[x + n] == row[x + n + 2])) n++;
        out.push_back((u8)(256 - n));
        out.insert(out.end(), row + x, row + x + n);
        x += n;
    }
    out.push_back(0);
}

static bool build(const Face& f, const u8* original, std::vector<u8>& out) {
    int pictures = *(const int*)(original + LOOP + 4 + 16);  // the hero has a single picture, he never speaks aloud
    std::vector<u16> frames(pictures * W * H);
    for (int i = 0; i < pictures; i++) {
        Picture p;
        if (!compose(f, f.order[i], p)) return false;
        if (f.cut) cutOut(f, p);
        shrink(f, p, &frames[i * W * H]);
    }
    // The palette: the 255 commonest colours; the others take the nearest of them.
    std::map<u16, int> count;
    for (u16 c : frames)
        if (c != 0x8000) count[c]++;
    std::vector<std::pair<int, u16>> best;
    for (auto& c : count) best.push_back({-c.second, c.first});
    std::sort(best.begin(), best.end());
    int colours = min(255, (int)best.size());
    std::map<u16, u8> index;
    for (auto& b : best) {
        int nearest = 0, least = 1 << 30;
        for (int i = 0; i < colours && least; i++) {
            int r = (b.second >> 10) - (best[i].second >> 10), g = (b.second >> 5 & 31) - (best[i].second >> 5 & 31), l = (b.second & 31) - (best[i].second & 31);
            int d = r * r * 3 + g * g * 6 + l * l;
            if (d < least) least = d, nearest = i;
        }
        index[b.second] = (u8)nearest;
    }
    out.assign(original, original + LOOP + 4 + HEAD);  // headers, sizes, speed and the see-through blue, colour 255, stay
    for (int i = 0; i < colours; i++) *(u16*)&out[PALETTE + 2 * i] = best[i].second;
    *(DWORD*)&out[LOOP] = LOOP + 4;
    out.resize(LOOP + 4 + HEAD + 4 * pictures);
    for (int i = 0; i < pictures; i++) {
        *(DWORD*)&out[LOOP + 4 + HEAD + 4 * i] = (DWORD)out.size() - (LOOP + 4);
        for (int y = 0; y < H; y++) {
            u8 row[W];
            for (int x = 0; x < W; x++) {
                u16 c = frames[(i * H + y) * W + x];
                row[x] = c == 0x8000 ? NOTHING : index[c];
            }
            pack(row, out);
        }
    }
    return true;
}

// ---- hook ----------------------------------------------------------------------------------
typedef u8*(__fastcall* LoadFn)(void* self, void* edx, int type, int number, int flag);
typedef void*(__cdecl* AllocFn)(size_t);
typedef void(__cdecl* FreeFn)(void*);

// The hero's round picture at the left of the bar: 64x64, uncompressed, the first two of its six frames are his.
// The strip behind the bar (640x64, packed) has an empty ring at RING, which gives the background.
enum { BADGE = 121006, STRIP = 121000, SIDE = 64, RING = 506, HERO_FACE = 10 };

static void badge(void* self, const Face& f, u8* d) {
    const DWORD* s = (const DWORD*)(d + LOOP + 4);
    if (*(DWORD*)(d + LOOP) != LOOP + 4 || s[2] != SIDE || s[3] != SIDE || s[4] < 2 || s[6] != 0) return;
    Picture p;
    if (!compose(f, f.order[0], p)) return;
    if (f.game != PAINTED) cutOut(f, p);
    u8* strip = ((LoadFn)0x4B68F0)(self, 0, 6, STRIP, 0);
    if (!strip) return;
    const u8* loop = strip + *(DWORD*)(strip + LOOP);
    const DWORD* q = (const DWORD*)loop;
    std::vector<u8> back(640 * SIDE);
    if (q[2] == 640 && q[3] == SIDE) {
        const u8* c = loop + q[7];
        for (int y = 0; y < SIDE; y++, c++)
            for (int x = 0; *c;) {
                int n = *c < 128 ? *c : 256 - *c;
                bool run = *c++ < 128;
                for (int i = 0; i < n; i++, x++)
                    if (x < 640) back[y * 640 + x] = c[run ? 0 : i];
                c += run ? 1 : n;
            }
    }
    const u16 *pal = (const u16*)(d + PALETTE), *from = (const u16*)(strip + PALETTE);
    const double tall = 50, bottom = 58, k = tall / (f.h * 1.2), left = 31.5 - f.w * k / 2, top = bottom - tall;
    enum { SUB = 6 };
    for (int y = 0; y < SIDE; y++)
        for (int x = 0; x < SIDE; x++) {
            if ((x - 31.5) * (x - 31.5) + (y - 31) * (y - 31) > 26.5 * 26.5) continue;  // the ring itself stays
            int b = from[back[y * 640 + RING + x]], sum[3] = {0, 0, 0};
            for (int i = 0; i < SUB * SUB; i++) {
                double u = (x + (i % SUB + 0.5) / SUB - left) / k, v = (y + (i / SUB + 0.5) / SUB - top) / k / 1.2;
                int X = f.x + (int)u, Y = f.y + (int)v;
                DWORD c = u < 0 || v < 0 || u >= f.w || v >= f.h || X >= p.w || Y >= p.h ? 0 : p.px[Y * p.w + X];
                for (int j = 0; j < 3; j++) sum[j] += c ? c >> (16 - 8 * j) & 255 : (b >> (10 - 5 * j) & 31) * 255 / 31;
            }
            int best = 0, least = 1 << 30;
            for (int i = 0; i < 256; i++) {
                int e[3];
                for (int j = 0; j < 3; j++) e[j] = sum[j] / (SUB * SUB) - (pal[i] >> (10 - 5 * j) & 31) * 255 / 31;
                int far2 = e[0] * e[0] * 3 + e[1] * e[1] * 6 + e[2] * e[2];
                if (far2 < least) least = far2, best = i;
            }
            for (int i = 0; i < 2; i++) d[LOOP + 4 + s[7 + i] + y * SIDE + x] = (u8)best;
        }
    ((FreeFn)0x481C20)(strip);
    logf("hero's picture in the bar replaced");
}

static void useHeroPortrait() {  // not while the DLL loads, when pictures cannot be read
    static bool tried;
    if (tried || !g_faces.count(HERO_FACE)) return;
    tried = true;
    if (!loadPicture(besideDll("portrait.png"), g_hero.w, g_hero.h, g_hero.px)) return;
    for (DWORD& c : g_hero.px) c = c >> 24 > 127 ? c | 0xFF000000 : 0;
    Face& f = g_faces[HERO_FACE];
    f.game = PAINTED, f.x = f.y = 0, f.w = g_hero.w, f.h = g_hero.h, f.cut = false;
}

static u8* __fastcall hookLoad(void* self, void*, int type, int number, int flag) {
    u8* d = ((LoadFn)0x4B68F0)(self, 0, type, number, flag);
    if (number == BADGE || number == FIRST + HERO_FACE) useHeroPortrait();
    if (d && g_enabled && number == BADGE && g_faces.count(HERO_FACE)) badge(self, g_faces[HERO_FACE], d);
    auto f = g_faces.find(number - FIRST);
    if (!d || !g_enabled || f == g_faces.end()) return d;
    const DWORD* s = (const DWORD*)(d + *(DWORD*)(d + LOOP));
    if (*(DWORD*)(d + LOOP) != LOOP + 4 || s[2] != W || s[3] != H || (s[4] != MOUTHS && s[4] != 1)) return d;
    static std::map<int, std::vector<u8>> made;  // empty: could not be made
    if (!made.count(number)) {
        if (!build(f->second, d, made[number])) made[number].clear();
        logf("face %d %s", number - FIRST, made[number].empty() ? "not available" : "replaced");
    }
    if (const char* folder = getenv("QFG5_FACES")) {  // for tests: writes them all, to be looked at with tools\gra.py
        for (auto& g : g_faces) {
            std::vector<u8> all;
            char path[MAX_PATH];
            sprintf_s(path, "%s\\%d.gra", folder, g.first);
            FILE* o;
            if (!build(g.second, d, all)) logf("face %d cannot be made", g.first);
            else if (!fopen_s(&o, path, "wb")) fwrite(all.data(), 1, all.size(), o), fclose(o);
        }
    }
    const std::vector<u8>& m = made[number];
    u8* p = m.empty() ? 0 : (u8*)((AllocFn)0x481C00)(m.size());
    if (!p) return d;
    memcpy(p, m.data(), m.size());
    ((FreeFn)0x481C20)(d);
    return p;
}

void installPortraits(const char* dir, const char* ini) {
    if (!GetPrivateProfileIntA("sprites", "Portraits", 1, ini)) return;
    char path[MAX_PATH], line[300];
    sprintf_s(path, "%s\\portraits.txt", dir);
    FILE* f;
    if (fopen_s(&f, path, "r")) return logf("cannot open %s", path);
    for (int n = 1; fgets(line, sizeof line, f); n++) {
        if (char* c = strchr(line, '#')) *c = 0;
        char who[20], view[30], face[8], mouths[8], place[20], order[80];
        int got = sscanf(line, "%19s %29s", who, view);
        if (got < 1) continue;
        Face a = {};
        a.cut = strstr(line, " cut") != 0;
        int last = 0, from = 0;
        bool ok = sscanf(line, "%*s %*s %d,%d,%d,%d %7s %7s %19s %79s", &a.x, &a.y, &a.w, &a.h, face, mouths, place, order) == 8 &&
                  sscanf(view, "%d:%d+%d", &a.game, &a.view, &a.rest) >= 2 && a.game >= 1 && a.game <= 4 && a.w > 0 && a.h > 0 && a.x >= 0 && a.y >= 0;
        if (ok && a.game != 2) ok = sscanf(place, "%d,%d", &a.mx, &a.my) == 2, a.face = abs(atoi(face)), a.mouths = abs(atoi(mouths));
        char* p = order;
        for (int i = 0; ok && i < MOUTHS; i++) {
            a.order[i] = (int)strtol(p, &p, 10);
            ok = a.order[i] >= 0 && (*p == ',' || i == MOUTHS - 1);
            p++;
        }
        int k = sscanf(who, "%d-%d", &from, &last);
        if (!ok || k < 1) {
            logf("portraits.txt line %d: not understood", n);
            continue;
        }
        for (int m = from; m <= (k == 2 ? last : from); m++) g_faces[m] = a;
    }
    fclose(f);
    static const u8 code[] = {0xE8, 0x8F, 0x44, 0x05, 0x00};  // call 4B68F0h
    if (memcmp((void*)0x46245C, code, 5)) return logf("portraits: game code not recognised");
    u8 call[5];
    makeBranch(call, 0xE8, 0x46245C, (void*)hookLoad);
    writeCode(0x46245C, call, 5);
}
