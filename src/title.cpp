// The main menu with a painted picture behind it: title.png (856x480, made by tools\title.py, the game's own lettering
// laid on). The game goes on drawing its menu; all of it but the four buttons is covered.
#include <stdio.h>
#include <vector>
#include <windows.h>
#include "shared.h"

template <class T> static T& at(void* p, int off) { return *(T*)((BYTE*)p + off); }

enum { FIRE_X = 246, FIRE_Y = 72, FIRE_W = 364, FIRE_H = 84, FIRE_COLS = 5, FIRE_FRAMES = 60, FIRE_MS = 40 };  // title_fire.png, made by tools\title\fire.py
enum { H = 480, PIC_W = 856, PANEL = 0xA0, ENG_ROOM = 0xBC, BUTTON_LEFT = 350, BUTTON_RIGHT = 506 };
static const int g_rows[][2] = {{234, 264}, {268, 298}, {302, 332}, {336, 366}};  // the buttons, in the game's own 640 columns + the side
static char g_file[MAX_PATH];
static std::vector<WORD> g_pic, g_fire;  // g_fire: all frames of the burning lettering, one after the other
static bool g_on;
static DWORD g_menu;  // what the main menu's panel is, once known: the first panel without a room

static void* panel() {
    void *s = *(void**)0x567394, *e = *(void**)0x5665B8;
    return s && e && !at<void*>(e, ENG_ROOM) ? at<void*>(s, PANEL) : 0;
}

static WORD to565(DWORD c) { return (WORD)((c >> 19 & 31) << 11 | (c >> 10 & 63) << 5 | (c >> 3 & 31)); }

static void loadFire() {
    int w, h;
    std::vector<DWORD> px;
    if (!loadPicture(besideDll("title_fire.png"), w, h, px) || w != FIRE_W * FIRE_COLS || h != FIRE_H * (FIRE_FRAMES / FIRE_COLS)) {
        logf("title: no title_fire.png, the fire stands still");
        return;
    }
    for (int n = 0; n < FIRE_FRAMES; n++)
        for (int y = 0; y < FIRE_H; y++)
            for (int x = 0; x < FIRE_W; x++) g_fire.push_back(to565(px[(n / FIRE_COLS * FIRE_H + y) * w + n % FIRE_COLS * FIRE_W + x]));
}

static bool load() {
    int w, h;
    std::vector<DWORD> px;
    if (!loadPicture(g_file, w, h, px) || w != PIC_W || h != H) {
        logf("title: %s is missing or has the wrong size", g_file);
        return false;
    }
    int left = (PIC_W - g_w) / 2;  // a narrower screen shows the middle
    if (left < 0) return false;
    g_pic.resize(g_w * H);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < g_w; x++) g_pic[y * g_w + x] = to565(px[y * PIC_W + x + left]);
    loadFire();
    return true;
}

// Called once per game frame.
bool titleShown() {
    if (!g_on) return false;
    void* p = panel();
    if (!p) return false;
    DWORD kind = at<DWORD>(p, 0);
    if (!g_menu) {
        logf("title: main menu is panel %lx", g_menu = kind);
        if (!load()) g_on = false;
    }
    return g_on && kind == g_menu;
}

void titleDraw(WORD* px) {
    int side = sideWidth();
    for (int y = 0; y < H; y++) {
        bool row = false;
        for (auto& r : g_rows) row |= y >= r[0] && y < r[1];
        for (int x = 0; x < g_w; x++)
            if (!row || x < side + BUTTON_LEFT - 108 || x >= side + BUTTON_RIGHT - 108) px[y * g_w + x] = g_pic[y * g_w + x];
    }
    if (g_fire.empty()) return;
    const WORD* f = &g_fire[GetTickCount() / FIRE_MS % FIRE_FRAMES * (FIRE_W * FIRE_H)];
    const int left = FIRE_X - (PIC_W - g_w) / 2, from = max(0, -left), to = min((int)FIRE_W, g_w - left);
    for (int y = 0; y < FIRE_H && from < to; y++) memcpy(px + (FIRE_Y + y) * g_w + left + from, f + y * FIRE_W + from, (to - from) * 2);
}

void installTitle(const char* dir, const char* ini) {
    sprintf_s(g_file, "%s\\title.png", dir);
    g_on = GetPrivateProfileIntA("title", "Enabled", 1, ini) != 0 && GetFileAttributesA(g_file) != INVALID_FILE_ATTRIBUTES;
}
