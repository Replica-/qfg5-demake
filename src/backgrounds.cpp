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

static void* __fastcall hookRefresh(void* view, void*) {
    restorePainting(at<void*>(view, VIEW_PANORAMA));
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
    if (iw != w || ih != h || pitch < h * 2 || !px) {
        logf("background %d: does not fit the room (%d x %d, room %d x %d, pitch %d)", number, iw, ih, w, h, pitch);
        return false;
    }
    g_was.assign(px, px + w * pitch);
    // Ordered dither: 16-bit colour alone would show bands in painted skies.
    static const int dither[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    for (int y = 0; y < h; y++) {
        const u8* s = (const u8*)&image[y * w];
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

static void* __fastcall hookView(void* self, void*, int a, int b) {
    g_pan = 0;
    void* view = origView(self, 0, a, b);
    void* pan = view ? at<void*>(view, VIEW_PANORAMA) : 0;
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
}
