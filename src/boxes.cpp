// The game's message boxes and their buttons, in the style of the new-game screens: boxes.png, made by tools\boxes.py.
// The game draws each of them from a picture of fixed size, so it is enough to give it other pictures as it loads them.
#include <algorithm>
#include <map>
#include <stdio.h>
#include <string.h>
#include "shared.h"

typedef unsigned char u8;
typedef unsigned short u16;
typedef u8*(__fastcall* LoadFn)(void* self, void* edx, int type, int number, int* size);
typedef void*(__cdecl* AllocFn)(size_t);
typedef void(__cdecl* FreeFn)(void*);

enum { PICTURE = 6, PALETTE = 8, LOOP = 520, HEAD = 28, COLOURS = 254, WIDE = 340, HIGH = 180 + 142 + 3 * 30 + 3 * 60 + 3 * 30 + 3 * 28 + 245 };
struct Piece { int number, top, w, h, frames; };  // where it is in boxes.png
static const Piece g_pieces[] = {{120042, 0, 340, 180, 1}, {120015, 766, 280, 245, 1}, {120000, 592, 88, 30, 3}, {120001, 682, 152, 28, 3},
                                 {100200, 0, 340, 180, 1}, {100101, 180, 340, 142, 1}, {100201, 180, 340, 142, 1}, {120061, 322, 108, 30, 3}, {120047, 412, 172, 60, 3}};
static char g_file[MAX_PATH];
static LoadFn origLoad;

static bool build(const Piece& p, const u8* original, std::vector<u8>& out) {
    static std::vector<DWORD> px;
    static bool tried;
    int w = 0, h = 0;
    if (!tried) {
        tried = true;
        if (!loadPicture(g_file, w, h, px) || w != WIDE || h != HIGH) {
            logf("message boxes: %s is missing or has the wrong size", g_file);
            px.clear();
        }
    }
    if (px.empty()) return false;
    static const int dither[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    std::vector<int> all(p.w * p.h * p.frames);  // 5 bits each of red, green, blue
    std::map<int, int> count;
    for (int y = 0; y < p.h * p.frames; y++)
        for (int x = 0; x < p.w; x++) {
            DWORD c = px[(p.top + y) * WIDE + x];
            int t = dither[y & 3][x & 3] / 2;
            auto five = [&](int shift) { return min(31, (int)((c >> shift & 255) + t) >> 3); };
            int v = five(16) << 10 | five(8) << 5 | five(0);
            all[y * p.w + x] = v;
            count[v]++;
        }
    // The palette: the commonest colours, from 1 on; the others take the nearest of them.
    std::vector<std::pair<int, int>> best;
    for (auto& c : count) best.push_back({-c.second, c.first});
    std::sort(best.begin(), best.end());
    int colours = min((int)COLOURS, (int)best.size());
    std::map<int, u8> index;
    for (auto& b : best) {
        int nearest = 0, least = 1 << 30;
        for (int i = 0; i < colours && least; i++) {
            int c = best[i].second, r = (b.second >> 10) - (c >> 10), g = (b.second >> 5 & 31) - (c >> 5 & 31), l = (b.second & 31) - (c & 31);
            int d = r * r * 3 + g * g * 6 + l * l;
            if (d < least) least = d, nearest = i;
        }
        index[b.second] = (u8)(nearest + 1);
    }
    out.assign(original, original + LOOP + 4 + HEAD);
    *(DWORD*)&out[0] = 0;  // drawing mode: solid, a byte for each pixel (2, that of the boxes, is packed and see-through)
    for (int i = 0; i < colours; i++) *(u16*)&out[PALETTE + 2 * (i + 1)] = (u16)best[i].second;
    out.resize(LOOP + 4 + HEAD + 4 * p.frames);
    for (int i = 0; i < p.frames; i++) {
        DWORD at = (DWORD)out.size() - (LOOP + 4);
        memcpy(&out[LOOP + 4 + HEAD + 4 * i], &at, 4);
        for (int k = 0; k < p.w * p.h; k++) out.push_back(index[all[i * p.w * p.h + k]]);
    }
    return true;
}

static u8* __fastcall hookLoad(void* self, void*, int type, int number, int* size) {
    u8* d = origLoad(self, 0, type, number, size);
    if (!d || type != PICTURE) return d;
    static const bool tell = getenv("QFG5_PICS") != 0;  // for finding out which picture is what
    if (tell) { const DWORD* s = (const DWORD*)(d + LOOP + 4); logf("picture %d: %lu x %lu, %lu frames, mode %lu", number, s[2], s[3], s[4], *(DWORD*)d); }
    for (const Piece& p : g_pieces) {
        if (p.number != number) continue;
        const DWORD* s = (const DWORD*)(d + LOOP + 4);
        if (*(DWORD*)(d + LOOP) != LOOP + 4 || s[2] != (DWORD)p.w || s[3] != (DWORD)p.h || s[4] != (DWORD)p.frames) return d;
        static std::map<int, std::vector<u8>> made;  // empty: could not be made
        if (!made.count(number)) {
            if (!build(p, d, made[number])) made[number].clear();
            logf("message box picture %d (mode %u) %s", number, *(DWORD*)d, made[number].empty() ? "not available" : "replaced");
        }
        const std::vector<u8>& m = made[number];
        u8* n = m.empty() ? 0 : (u8*)((AllocFn)0x481C00)(m.size());
        if (!n) return d;
        memcpy(n, m.data(), m.size());
        ((FreeFn)0x481C20)(d);
        if (size) *size = (int)m.size();
        return n;
    }
    return d;
}

void installBoxes(const char* dir, const char* ini) {
    if (!GetPrivateProfileIntA("sprites", "Boxes", 1, ini)) return;
    sprintf_s(g_file, "%s\\boxes.png", dir);
    static const u8 code[] = {0x6A, 0xFF, 0x68, 0x3B, 0x40, 0x50, 0x00};  // push -1; push 50403Bh
    if (memcmp((void*)0x4B68F0, code, sizeof code)) return logf("message boxes: game code not recognised");
    origLoad = (LoadFn)detour(0x4B68F0, (void*)hookLoad, sizeof code);
}
