// Somebody's face while he speaks, with his words in one box as in the older games. The game shows the face in a panel at
// the side of the screen and the words in a box of their own at the top. The panel can be moved (two numbers in the
// face's object), so it is put against the left of the words, and one frame is drawn round both.
#include <stdio.h>
#include <windows.h>
#include "shared.h"

template <class T> static T& at(void* p, int off) { return *(T*)((BYTE*)p + off); }

enum { H = 480, FACE_SLOTS = 4, FACES = 0x8C, FACE = 0x50AC58, FACE_X = 0x38, FACE_Y = 0x3C, PANEL_W = 80, PANEL_H = 88, GAME_H = 118,  // the game makes the panel 118 high, 30 of it empty below the name
      
       EDGE = 0x7BCF, INSIDE = 0x0042, RUN = 60 };  // the box's one-pixel edge (123,121,123) and what is inside it (0,8,16)
static bool g_on = true;

// The one who speaks, if it is one alone.
static void* face() {
    void *s = *(void**)0x567394, *one = 0;
    if (!s) return 0;
    for (int i = 0; i < FACE_SLOTS; i++) {
        void* f = at<void*>(s, FACES + 4 * i);
        if (!f) continue;
        if (one || IsBadReadPtr(f, 0x60) || at<DWORD>(f, 0) != FACE) return 0;
        one = f;
    }
    return one;
}

// Called once per game frame.
bool talkShown() { return g_on && face(); }

// The box with the words: the uppermost rectangle with that edge.
static bool words(const WORD* px, RECT& r) {
    int side = sideWidth();
    for (int y = 0; y < H / 2; y++)
        for (int x = side; x < g_w - side - RUN; x++) {
            if (px[y * g_w + x] != EDGE || (x > side && px[y * g_w + x - 1] == EDGE)) continue;
            int right = x, bottom = y;
            while (right + 1 < g_w - side && px[y * g_w + right + 1] == EDGE) right++;
            while (bottom + 1 < H && px[(bottom + 1) * g_w + x] == EDGE) bottom++;
            if (right - x < RUN || bottom - y < 12 || px[bottom * g_w + right] != EDGE || px[(bottom - 3) * g_w + right] != EDGE) continue;
            r.left = x, r.top = y, r.right = right + 1, r.bottom = bottom + 1;
            return true;
        }
    return false;
}

void talkDraw(WORD* px) {
    void* f = face();
    RECT r;
    if (!f || !words(px, r)) return;
    int side = sideWidth(), &fx = at<int>(f, FACE_X), &fy = at<int>(f, FACE_Y);
    int wantX = max(0L, r.left - side - PANEL_W), wantY = min((LONG)(H - PANEL_H), r.top);
    bool there = fx == wantX && fy == wantY;
    fx = wantX, fy = wantY;  // from the next frame on
    if (!there) return;
    // One box: the panel's rows below the words, and the words' rows below the panel, get the inside; the edge goes round both.
    RECT p = {side + fx, fy, side + fx + PANEL_W, fy + PANEL_H}, all = {p.left - 1, min(p.top, r.top), r.right, max(p.bottom + 1, r.bottom)};
    if (all.left < 0) all.left = 0;
    for (int y = all.top; y < all.bottom && y < H; y++)
        for (int x = all.left; x < all.right; x++) {
            bool edge = y == all.top || y == all.bottom - 1 || x == all.left || x == all.right - 1;
            bool inPanel = x >= p.left && x < p.right && y >= p.top && y < p.bottom, inWords = x >= r.left && x < r.right && y >= r.top && y < r.bottom;
            WORD& o = px[y * g_w + x];
            if (edge) o = EDGE;
            else if (!inPanel && !inWords) o = INSIDE;
            else if (inWords && (x == r.left || y == r.bottom - 1 || y == r.top || x == r.right - 1)) o = INSIDE;  // its own edge, now inside
        }
}

void installTalk(const char* ini) {
    g_on = GetPrivateProfileIntA("talk", "OneBox", 1, ini) != 0;
    if (!g_on) return;
    // The panel's height, wherever the game draws or clears it: "add register, 118".
    static const DWORD at[] = {0x46DDCE, 0x46DE41, 0x46DEEE, 0x46E716, 0x46E755, 0x46EFCB, 0x46F149};
    for (DWORD a : at)
        if (*(BYTE*)a != 0x83 || *(BYTE*)(a + 2) != GAME_H) return logf("talk: game code not recognised");
    const BYTE h = PANEL_H;
    for (DWORD a : at) writeCode(a + 2, &h, 1);
}
