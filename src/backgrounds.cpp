// Repainted rooms: backgrounds\<room picture number>.png beside this DLL replaces the game's own picture, in full colour.
#include "shared.h"
#include <objidl.h>
#include <algorithm>
using std::max;
using std::min;
#include <gdiplus.h>
#include <vector>

typedef unsigned char u8;
typedef unsigned short u16;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

// The room view holds a panorama: 16-bit pixels, column after column.
enum { VIEW_PANORAMA = 0x20, PAN_RESOURCE = 4, PAN_PIXELS = 8, PAN_PITCH = 0xC, PAN_HEIGHT = 0x10, PAN_WIDTH = 0x14, RES_NUMBER = 0x18 };

typedef void*(__fastcall* ViewFn)(void* self, void* edx, int a, int b);
static ViewFn origView;
static char g_folder[MAX_PATH];

// Moving things in a room (turning signs, water) are pictures that the game writes into the panorama together with a
// patch of the background they were made on. Where such a patch shows just the old background, the painting comes back.
typedef void*(__fastcall* RenderFn)(void* pan, void* edx);
static RenderFn origRender, origRefresh;
static void* g_pan;                      // the repainted panorama
static std::vector<u8> g_was, g_painted; // its pixels before and after

// A picture may be higher than the room's own: with rooms as high as the screen the extra rows above and below are
// seen as well. The game keeps counting rows from 0 to 399; its buffers get room for EXTRA rows before and after those,
// and the addresses it works with point past the first ones.
enum { ROWS = 400, EXTRA = 64, ENG_COPY = 0x9C, VIEW_DEPTH = 0x28, VIEW_TINTED = 0x130, VIEW_TINT = 0x118, VIEW_TINTS = 0x148 };
static const DWORD FOCAL = 0x566568;
static double g_focal;                   // the game's own focal length, for views 416 high
static bool g_high;                      // the room being shown has such a picture
static std::vector<u8> g_first, g_second, g_depth;  // the panorama, the game's working copy of it, the depths
static void* g_ownCopy;                  // the buffer the game uses for that copy
static u8* engine() { return *(u8**)0x5665B8; }

static int apart(u16 a, u16 b) {
    return abs((a >> 11) - (b >> 11)) + abs((a >> 6 & 31) - (b >> 6 & 31)) + abs((a & 31) - (b & 31));
}

// The patches' colours are a little off, so this goes by the average of the pixels around.
static bool showsOld(const u8* px, int pitch, int w, int h, int x, int y) {
    int sum = 0, n = 0;
    for (int i = max(0, x - 1); i <= min(w - 1, x + 1); i++)
        for (int j = max(0, y - 1); j <= min(h - 1, y + 1); j++, n++) {
            int o = i * pitch + j * 2;
            u16 now = *(u16*)(px + o);
            if (now != *(u16*)&g_painted[o]) sum += min(40, apart(now, *(u16*)&g_was[o]));
        }
    return sum <= 10 * n;
}

static void restorePainting(void* pan) {
    if (pan == g_pan && !g_painted.empty()) {
        int w = at<int>(pan, PAN_WIDTH), h = at<int>(pan, PAN_HEIGHT), pitch = at<int>(pan, PAN_PITCH);
        u8* px = at<u8*>(pan, PAN_PIXELS);
        static std::vector<int> restore;
        restore.clear();
        if (g_painted.size() == (size_t)w * pitch)
            for (int x = 0; x < w; x++) {
                u16* now = (u16*)(px + x * pitch);
                const u16* painted = (u16*)&g_painted[x * pitch];
                if (!memcmp(now, painted, h * 2)) continue;
                for (int y = 0; y < h; y++)
                    if (now[y] != painted[y] && showsOld(px, pitch, w, h, x, y)) restore.push_back(x * pitch + y * 2);
            }
        for (int o : restore) *(u16*)(px + o) = *(u16*)&g_painted[o];
    }
}

// The game draws a room anew when the camera moves (render) and otherwise copies the parts that changed (refresh).
static void* __fastcall hookRender(void* pan, void*) {
    restorePainting(pan);
    return origRender(pan, 0);
}

// The rows above and below in the working copy, in the light of the hour.
static void lightExtra(void* view, void* pan) {
    static double lit[3];
    static bool fresh;
    if (!pan || !g_high) {
        fresh = false;
        return;
    }
    bool tinted = at<int>(view, VIEW_TINTED) != 0;
    double now[3] = {1, 1, 1};
    if (tinted) memcpy(now, (u8*)view + VIEW_TINT, sizeof now);
    if (fresh && !memcmp(now, lit, sizeof lit)) return;
    fresh = true;
    memcpy(lit, now, sizeof lit);
    int w = at<int>(pan, PAN_WIDTH), h = at<int>(pan, PAN_HEIGHT), pitch = at<int>(pan, PAN_PITCH);
    const u16* tint = at<u16*>(view, VIEW_TINTS);
    for (int x = 0; x < w; x++) {
        const u16* s = (u16*)&g_first[x * pitch];
        u16* d = (u16*)&g_second[x * pitch];
        for (int y = 0; y < h + 2 * EXTRA; y++)
            if (y < EXTRA || y >= h + EXTRA) d[y] = tinted ? tint[s[y]] : s[y];
    }
}

static void* __fastcall hookRefresh(void* view, void*) {
    restorePainting(at<void*>(view, VIEW_PANORAMA));
    lightExtra(view, at<void*>(view, VIEW_PANORAMA));
    return origRefresh(view, 0);
}

// A picture file as rows of 0xAARRGGBB; false if there is none.
bool loadPicture(const char* file, int& w, int& h, std::vector<DWORD>& px) {
    wchar_t path[MAX_PATH];
    swprintf_s(path, L"%S", file);
    if (GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES) return false;
    static ULONG_PTR token;  // started here, because it must not be while DLLs are loading
    Gdiplus::GdiplusStartupInput in;
    if (!token && Gdiplus::GdiplusStartup(&token, &in, 0) != Gdiplus::Ok) return false;
    Gdiplus::Bitmap image(path);
    if (image.GetLastStatus() != Gdiplus::Ok) return false;
    w = image.GetWidth(), h = image.GetHeight();
    px.resize(w * h);
    Gdiplus::Rect all(0, 0, w, h);
    Gdiplus::BitmapData d;
    d.Width = w, d.Height = h, d.Stride = w * 4, d.PixelFormat = PixelFormat32bppARGB, d.Scan0 = px.data(), d.Reserved = 0;
    if (image.LockBits(&all, Gdiplus::ImageLockModeRead | Gdiplus::ImageLockModeUserInputBuf, PixelFormat32bppARGB, &d) != Gdiplus::Ok) return false;
    image.UnlockBits(&d);
    return true;
}

static bool repaint(void* pan, int number) {
    int w = at<int>(pan, PAN_WIDTH), h = at<int>(pan, PAN_HEIGHT), pitch = at<int>(pan, PAN_PITCH);
    u8* px = at<u8*>(pan, PAN_PIXELS);
    char path[MAX_PATH];
    sprintf_s(path, "%s\\%d.png", g_folder, number);
    int iw, ih;
    std::vector<DWORD> image;
    if (!loadPicture(path, iw, ih, image)) return false;
    int above = (ih - h) / 2;
    if (iw != w || ih < h || (ih - h) % 2 || pitch < h * 2 || !px) {
        logf("background %d: does not fit the room (%d x %d, room %d x %d, pitch %d)", number, iw, ih, w, h, pitch);
        return false;
    }
    g_was.assign(px, px + w * pitch);
    // Ordered dither: 16-bit colour alone would show bands in painted skies.
    static const int dither[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    int extra = g_high ? min((int)EXTRA, above) : 0;
    for (int y = -extra; y < h + extra; y++) {
        const u8* s = (const u8*)&image[(y + above) * w];
        for (int x = 0; x < w; x++, s += 4) {
            int t = dither[y & 3][x & 3];
            int r = min(255, s[2] + t / 2), g = min(255, s[1] + t / 4), b = min(255, s[0] + t / 2);
            *(u16*)(px + x * pitch + y * 2) = (u16)((r >> 3) << 11 | (g >> 2) << 5 | b >> 3);
        }
    }
    g_painted.assign(px, px + w * pitch);
    g_pan = pan;
    return true;
}

// The width of this room's picture if it has at least the rows that a view as high as the screen shows, or 0.
static int highPicture(int number) {
    char path[MAX_PATH];
    sprintf_s(path, "%s\\%d.png", g_folder, number);
    FILE* f;
    if (fopen_s(&f, path, "rb")) return 0;
    u8 b[24] = {0};
    fread(b, 1, sizeof b, f);
    fclose(f);
    int iw = b[18] << 8 | b[19], ih = b[22] << 8 | b[23];
    return ih >= ROWS * 480 / 416 + 2 && ih % 2 == 0 ? iw : 0;
}

typedef void*(__fastcall* PanoramaFn)(void* self, void* edx, int number, void* screen, RECT* view, double focal);
typedef void(__fastcall* LeaveFn)(void* view, void* edx);
typedef void(__fastcall* TiltFn)(void* pan, void* edx, int by);
static PanoramaFn origPanorama;
static LeaveFn origLeave;
static TiltFn origTilt;

static void ownCopyBack() {
    if (g_ownCopy) at<void*>(engine(), ENG_COPY) = g_ownCopy;
    g_ownCopy = 0;
}

// For each column of the view the game keeps the first row to show and the rows from one pixel to the next (both times
// 65536). It fits the picture's 400 rows into the view whatever the focal length is, so for a higher picture they are
// spread about the middle: only then do people stand on the ground that is drawn.
enum { PAN_FIRST = 0x30, PAN_STEP = 0x34, PAN_VIEW_WIDTH = 0x54, PAN_VIEW_HEIGHT = 0x58 };
typedef void(__fastcall* RowsFn)(void* pan, void* edx);
static RowsFn origRows;
static void __fastcall hookRows(void* pan, void*) {
    origRows(pan, 0);
    if (!g_high) return;
    int *first = at<int*>(pan, PAN_FIRST), *step = at<int*>(pan, PAN_STEP), high = at<int>(pan, PAN_VIEW_HEIGHT);
    for (int x = 0; x < at<int>(pan, PAN_VIEW_WIDTH); x++) {
        int more = (int)(step[x] * (480 / 416.0 - 1));
        first[x] -= more * (high / 2);
        step[x] += more;
        // never past the picture's own extra rows, at the price of a hair's breadth at the sides
        int top = (1 - EXTRA) << 16;
        if (first[x] < top) first[x] = top, step[x] = (int)(((ROWS << 16) - 2.0 * top) / high);
    }
}

// The focal length follows the view's height. An ordinary room is enlarged until it fills the screen; one with a higher
// picture keeps its size and shows more.
static void* __fastcall hookPanorama(void* self, void*, int number, void* screen, RECT* view, double) {
    double& now = *(double*)FOCAL;
    if (!g_focal) g_focal = now;
    ownCopyBack();
    g_high = false;
    now = g_focal;
    int wide = view->right - view->left, high = view->bottom - view->top;
    int pw = g_tall ? highPicture(number) : 0;
    if (pw) now = g_focal * 416 / 480;
    void* pan = origPanorama(self, 0, number, screen, view, high * now / wide);
    int w = at<int>(pan, PAN_WIDTH), h = at<int>(pan, PAN_HEIGHT), pitch = at<int>(pan, PAN_PITCH) * 2;  // the caller doubles it, too
    g_high = pw == w && h == ROWS && pitch >= h * 2;
    if (!g_high) {
        now = g_focal;  // the view is set up once more before it is first shown
        return pan;
    }
    wide = (h + 2 * EXTRA) * 2;
    g_first.assign((w + 1) * wide, 0);
    g_second.assign((w + 1) * wide, 0);
    const u8* was = at<u8*>(pan, PAN_PIXELS);
    for (int x = 0; x < w; x++) memcpy(&g_first[x * wide + EXTRA * 2], was + x * pitch, h * 2);
    at<u8*>(pan, PAN_PIXELS) = &g_first[EXTRA * 2];
    at<int>(pan, PAN_PITCH) = wide / 2;
    g_ownCopy = at<void*>(engine(), ENG_COPY);
    at<u8*>(engine(), ENG_COPY) = &g_second[EXTRA * 2];
    if (origRows) hookRows(pan, 0);  // once more, now that it is known to be a high one
    return pan;
}

static void __fastcall hookLeave(void* view, void*) {
    ownCopyBack();
    origLeave(view, 0);
}

// The game keeps the view within its 400 rows, except here.
static void __fastcall hookTilt(void* pan, void*, int by) {
    if (g_high) at<int>(pan, 0x2C) = by;
    else origTilt(pan, 0, by);
}

// Below the picture the ground goes on towards the camera: its distance falls as rows get further from the horizon.
static void deepen(void* view) {
    u8*& px = at<u8*>(view, VIEW_DEPTH);
    int &pitch = at<int>(view, VIEW_DEPTH + 4), h = at<int>(view, VIEW_DEPTH + 8), w = at<int>(view, VIEW_DEPTH + 12);
    int wide = (h + 2 * EXTRA) * 2;
    g_depth.assign((w + 1) * wide, 0);
    for (int x = 0; x < w; x++) {
        u16* d = (u16*)&g_depth[x * wide] + EXTRA;
        memcpy(d, px + x * pitch, h * 2);
        for (int y = 1; y <= EXTRA; y++) {
            d[-y] = d[0];
            d[h - 1 + y] = (u16)(d[h - 1] * (h / 2 - 1) / (h / 2 - 1 + y));
        }
    }
    px = &g_depth[EXTRA * 2];
    pitch = wide;
}

static void* __fastcall hookView(void* self, void*, int a, int b) {
    g_pan = 0;
    g_high = false;
    lightExtra(0, 0);
    void* view = origView(self, 0, a, b);
    void* pan = view ? at<void*>(view, VIEW_PANORAMA) : 0;
    if (pan && g_high) deepen(view);
    void* res = pan ? at<void*>(pan, PAN_RESOURCE) : 0;
    g_room = res ? at<int>(res, RES_NUMBER) / 10 : 0;
    if (res) logf("room picture %d, %dx%d%s", at<int>(res, RES_NUMBER), at<int>(pan, PAN_WIDTH), at<int>(pan, PAN_HEIGHT),
                  repaint(pan, at<int>(res, RES_NUMBER)) ? ", repainted" : "");
    return view;
}

void installBackgrounds(const char* dir, const char* ini) {
    if (!GetPrivateProfileIntA("backgrounds", "Enabled", 1, ini)) return;
    static const u8 code[] = {0x55, 0x8B, 0xEC, 0x6A, 0xFF, 0x68, 0xA3, 0x1F, 0x50, 0x00};
    static const u8 render[] = {0x51, 0x56, 0x8B, 0xF1, 0x8B, 0x46, 0x5C};
    static const u8 refresh[] = {0x83, 0xEC, 0x20, 0x53, 0x55, 0x56, 0x8B, 0xF1};
    if (memcmp((void*)0x49C550, code, sizeof code) || memcmp((void*)0x49D560, refresh, sizeof refresh) || memcmp((void*)0x41C110, render, sizeof render)) {
        logf("backgrounds: game code not recognised");
        return;
    }
    sprintf_s(g_folder, "%s\\backgrounds", dir);
    origView = (ViewFn)detour(0x49C550, (void*)hookView, sizeof code);
    origRender = (RenderFn)detour(0x41C110, (void*)hookRender, sizeof render);
    origRefresh = (RenderFn)detour(0x49D560, (void*)hookRefresh, sizeof refresh);
    static const u8 panorama[] = {0x6A, 0xFF, 0x68, 0xBB, 0x61, 0x4F, 0x00}, leave[] = {0x6A, 0xFF, 0x68, 0x91, 0x20, 0x50, 0x00};
    static const u8 tilt[] = {0x8B, 0x41, 0x54, 0x56, 0xD1, 0xF8};
    if (memcmp((void*)0x41B770, panorama, sizeof panorama) || memcmp((void*)0x49CBC0, leave, sizeof leave) || memcmp((void*)0x41BA00, tilt, sizeof tilt)) {
        logf("backgrounds: no pictures higher than the room");
        return;
    }
    static const u8 rows[] = {0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF8};
    if (!memcmp((void*)0x41BEE0, rows, sizeof rows)) origRows = (RowsFn)detour(0x41BEE0, (void*)hookRows, sizeof rows);
    origPanorama = (PanoramaFn)detour(0x41B770, (void*)hookPanorama, sizeof panorama);
    origLeave = (LeaveFn)detour(0x49CBC0, (void*)hookLeave, sizeof leave);
    origTilt = (TiltFn)detour(0x41BA00, (void*)hookTilt, sizeof tilt);
}
