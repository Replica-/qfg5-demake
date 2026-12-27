// Repainted rooms: backgrounds\<room picture number>.png beside this DLL replaces the game's own picture, in full colour.
#include "shared.h"
#include <objidl.h>
#include <algorithm>
using std::max;
using std::min;
#include <gdiplus.h>
#include <vector>
#include <thread>
#include <emmintrin.h>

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
// seen as well. The game keeps counting rows from 0 to 399; its buffers get room for g_extra rows before and after those,
// and the addresses it works with point past the first ones.
enum { ROWS = 400, ENG_COPY = 0x9C, VIEW_DEPTH = 0x28, VIEW_TINTED = 0x130, VIEW_TINT = 0x118, VIEW_TINTS = 0x148 };
static const DWORD FOCAL = 0x566568;
static int g_extra = 64;                 // rows it has above and as many below: 64, or 120 in rooms where he may walk up to the camera
static double g_back = 1;                // how much further back the view stands in those (tools\widenrooms.py)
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

static void lookedAt(void* pan);
static bool use(void* pan);

// The game draws a room anew when the camera moves (render) and otherwise copies the parts that changed (refresh).
static void* __fastcall hookRender(void* pan, void*) {
    use(pan);
    restorePainting(pan);
    void* r = origRender(pan, 0);
    lookedAt(pan);
    return r;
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
        for (int y = 0; y < h + 2 * g_extra; y++)
            if (y < g_extra || y >= h + g_extra) d[y] = tinted ? tint[s[y]] : s[y];
    }
}

static void* __fastcall hookRefresh(void* view, void*) {
    use(at<void*>(view, VIEW_PANORAMA));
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

// ---- the room in the monitor's own pixels --------------------------------------------------
// The game's picture is 480 rows high. So the plain room it has just drawn is remembered with the way it was looked at,
// and the same view is taken from the painting itself, k by k pixels to one of the game's. It is shown wherever the
// finished picture still has the plain room. hd\\<number>.png may hold the painting in a multiple of its size.
enum { PAN_FIRST = 0x30, PAN_STEP = 0x34, PAN_VIEW_WIDTH = 0x54, PAN_VIEW_HEIGHT = 0x58,
       PAN_TURN = 0x28, PAN_TILT = 0x2C, PAN_OFF = 0x38, PAN_TARGET = 0x40, PAN_LEFT = 0x44, PAN_TOP = 0x48, PAN_WAVES = 0x5C, PAN_ROUND = 0x20, PAN_LENS = 0x80 };
static bool g_fineRooms = true;
static std::vector<DWORD> g_image;       // the painting
static int g_imageW, g_imageH, g_times;  // how many of its pixels to one of the room's
static struct {
    bool there, fresh;  // something is remembered; and drawn already
    int left, top, w, h, turn, tilt, k, width;
    std::vector<int> first, step, off, texel;  // texel: which of the panorama's pixels each of the picture's shows
    std::vector<WORD> plain;
    std::vector<DWORD> fine;
    std::vector<DWORD> shown;  // what each pixel of the enlarged picture was made from, so that only changes are drawn
    double light[3];
} g_look;
static void* g_seenView;

template <class F> static void shared(int n, F f) {  // rows 0 to n-1, on several processors
    static const int many = max(1, min(12, (int)std::thread::hardware_concurrency() * 3 / 4));
    std::vector<std::thread> all;
    for (int i = 1; i < many; i++) all.emplace_back([=] { f(n * i / many, n * (i + 1) / many); });
    f(0, n / many);
    for (auto& t : all) t.join();
}

static void lookedAt(void* pan) {
    g_look.there = false;
    if (!g_fineRooms || pan != g_pan || g_image.empty() || at<int>(pan, PAN_WAVES)) return;
    auto& l = g_look;
    const int w = at<int>(pan, PAN_VIEW_WIDTH), h = at<int>(pan, PAN_VIEW_HEIGHT);
    u8** target = at<u8**>(pan, PAN_TARGET);
    const int pitch = ((int*)target)[1];
    if (!target || !*target || w <= 0 || h <= 0 || pitch < w * 2) return;
    // Looked at as before, the painting need not be drawn again.
    const int was[] = {l.turn, l.tilt, l.w, l.h};
    const double lit[3] = {l.light[0], l.light[1], l.light[2]};
    const std::vector<int> step = l.step;
    l.left = at<int>(pan, PAN_LEFT), l.top = at<int>(pan, PAN_TOP), l.w = w, l.h = h;
    l.turn = at<int>(pan, PAN_TURN), l.tilt = at<int>(pan, PAN_TILT);
    l.first.assign(at<int*>(pan, PAN_FIRST), at<int*>(pan, PAN_FIRST) + w);
    l.step.assign(at<int*>(pan, PAN_STEP), at<int*>(pan, PAN_STEP) + w);
    l.off.assign(at<int*>(pan, PAN_OFF), at<int*>(pan, PAN_OFF) + w);
    l.plain.resize(w * h);
    for (int y = 0; y < h; y++) memcpy(&l.plain[y * w], *target + (l.top + y) * pitch + l.left * 2, w * 2);
    for (double& c : l.light) c = 1;
    if (g_seenView && at<int>(g_seenView, VIEW_TINTED)) memcpy(l.light, (u8*)g_seenView + VIEW_TINT, sizeof l.light);
    l.there = true;
    if (was[0] != l.turn || was[1] != l.tilt || was[2] != w || was[3] != h || memcmp(lit, l.light, sizeof lit) || step != l.step) l.fresh = false;
}

static void takeView(int k) {
    auto& l = g_look;
    const int round = at<int>(g_pan, PAN_ROUND), s = g_times, iw = g_imageW, ih = g_imageH, above = (ih / s - ROWS) / 2;
    const int panPitch = at<int>(g_pan, PAN_PITCH);
    l.k = k, l.width = l.w * k;
    l.fine.resize(l.w * k * l.h * k), l.texel.resize(l.w * l.h);
    int light[3];
    const bool lit = l.light[0] != 1 || l.light[1] != 1 || l.light[2] != 1;
    LARGE_INTEGER hz, t0, t1;
    QueryPerformanceCounter(&t0);
    for (int c = 0; c < 3; c++) light[c] = (int)(l.light[c] * 256 + 0.5);
    // Column after column, as the game keeps its panorama.
    shared(l.w, [&](int from, int to) {
        for (int x = from; x < to; x++) {
            const int column = (((round << 16) - l.turn - 0x10000 - l.off[x]) >> 16);
            const int c = (column % round + round) % round;
            for (int y = 0; y < l.h; y++) {
                const int row = (l.first[x] + l.tilt + l.step[x] * y) >> 16;
                l.texel[x * l.h + y] = row < 0 || row >= ROWS ? -1 : c * panPitch + row * 2;
            }
        }
    });
    shared(l.h, [&, k](int from, int to) {
        std::vector<int> u(l.w * k), fx(l.w * k), a(l.w * k), b(l.w * k);  // for each column: where in the painting, first row and step
        for (int i = 0; i < l.w * k; i++) {
            const double p = (i + 0.5) / k - 0.5;
            const int x = max(0, min(l.w - 2, (int)floor(p)));
            const double f = p - x;
            auto mix = [&](const std::vector<int>& v) { return v[x] + (v[x + 1] - (double)v[x]) * f; };
            double at = ((round - 1.0) * 65536 - l.turn - mix(l.off)) / 65536 * s - 0.5;
            at -= floor(at / iw) * iw;
            u[i] = min(iw - 1, (int)at), fx[i] = (int)((at - u[i]) * 256);
            a[i] = (int)((mix(l.first) + l.tilt) / 256), b[i] = (int)(mix(l.step) / 256 * 256);
        }
        for (int j = from * k; j < to * k; j++) {
            DWORD* out = &l.fine[j * l.width];
            const __m128i lights = _mm_set_epi16(0, 0, 0, 0, 0, (short)(light[0] / 2), (short)(light[1] / 2), (short)(light[2] / 2));  // of 256, for blue, green, red
            const int half = 2 * j + 1 - k;  // twice k times the row
            for (int i = 0; i < l.w * k; i++) {
                int v = (int)((a[i] + (long long)b[i] * half / (2 * k) / 256 + above * 256) * s) - 128;
                v = max(0, min((ih - 1) * 256 - 1, v));
                const int y = v >> 8, fy = v & 255, x1 = u[i] + 1 == iw ? 0 : u[i] + 1;
                const DWORD *r0 = &g_image[y * iw], *r1 = r0 + iw;
                const DWORD p = r0[u[i]], q = r0[x1], r = r1[u[i]], t = r1[x1];
                // between the four pixels round the place, all colours at once
                const __m128i none = _mm_setzero_si128();
                const __m128i up = _mm_unpacklo_epi8(_mm_unpacklo_epi32(_mm_cvtsi32_si128(p), _mm_cvtsi32_si128(q)), none);
                const __m128i down = _mm_unpacklo_epi8(_mm_unpacklo_epi32(_mm_cvtsi32_si128(r), _mm_cvtsi32_si128(t)), none);
                __m128i m = _mm_srli_epi16(_mm_add_epi16(_mm_mullo_epi16(up, _mm_set1_epi16((short)(256 - fy))), _mm_mullo_epi16(down, _mm_set1_epi16((short)fy))), 8);
                m = _mm_add_epi16(_mm_mullo_epi16(m, _mm_set1_epi16((short)(256 - fx[i]))), _mm_mullo_epi16(_mm_srli_si128(m, 8), _mm_set1_epi16((short)fx[i])));
                if (lit) m = _mm_slli_epi16(_mm_mulhi_epu16(m, lights), 1);
                else m = _mm_srli_epi16(m, 8);
                out[i] = _mm_cvtsi128_si32(_mm_packus_epi16(m, none)) & 0xFFFFFF;
            }
        }
    });
    l.fresh = true;
    l.shown.clear();
    QueryPerformanceCounter(&t1), QueryPerformanceFrequency(&hz);
    static int views;
    static double ms;
    ms += (t1.QuadPart - t0.QuadPart) * 1000.0 / hz.QuadPart;
    if (++views == 20) {
        if (getenv("QFG5_TRACE")) logf("fine room: %.1f ms a view", ms / views);
        views = 0, ms = 0;
    }
}

// Whether the panorama still has the painting where pixel n (counted down the columns) of the view looks: moving water and signs are the game's own.
static bool fineAt(const u8* now, int n) {
    const int o = g_look.texel[n];
    return o < 0 || o + 2 > (int)g_painted.size() || *(u16*)(now + o) == *(u16*)&g_painted[o];
}

// The whole picture k times as large, with the room taken from the painting. False if no such room is on screen.
bool fineRoom(const WORD* px, int width, int height, DWORD* out, int pitch, int k) {
    auto& l = g_look;
    if (!l.there || !g_pan || l.left < 0 || l.top < 0 || l.left + l.w > width || l.top + l.h > height) return false;
    int same = 0, asked = 0;
    for (int y = 3; y < l.h; y += 8)
        for (int x = 3; x < l.w; x += 8) asked++, same += px[(l.top + y) * width + l.left + x] == l.plain[y * l.w + x];
    if (same * 5 < asked) return false;
    if (!l.fresh || l.k != k) takeView(k);
    const u8* now = at<u8*>(g_pan, PAN_PIXELS);
    if (l.shown.size() != (size_t)width * height) l.shown.assign(width * height, ~0u);
    static std::vector<u8> still;
    still.resize(l.w * l.h);
    shared(l.w, [&](int from, int to) {
        for (int x = from; x < to; x++)
            for (int y = 0; y < l.h; y++) still[y * l.w + x] = fineAt(now, x * l.h + y);
    });
    shared(height, [&, k](int from, int to) {
        for (int y = from; y < to; y++) {
            const int ly = y - l.top;
            int run = 0;  // pixels of the room before x that are still to be copied
            auto copy = [&](int x) {
                for (int j = 0; run && j < k; j++)
                    memcpy(out + (y * k + j) * pitch + (x - run) * k, &l.fine[(ly * k + j) * l.width + (x - run - l.left) * k], run * k * 4);
                run = 0;
            };
            for (int x = 0; x < width; x++) {
                const WORD p = px[y * width + x];
                const int lx = x - l.left, n = ly * l.w + lx;
                const bool room = lx >= 0 && ly >= 0 && lx < l.w && ly < l.h && p == l.plain[n] && still[n];
                DWORD& made = l.shown[y * width + x];
                const bool old = made == (p | (DWORD)room << 16);
                if (room && !old) {
                    made = p | 1 << 16, run++;
                    continue;
                }
                copy(x);
                if (old) continue;
                made = p;
                const DWORD r = p >> 11, g = p >> 5 & 63, b = p & 31, c = (r << 3 | r >> 2) << 16 | (g << 2 | g >> 4) << 8 | (b << 3 | b >> 2);
                DWORD* o = out + y * k * pitch + x * k;
                for (int j = 0; j < k; j++)
                    for (int i = 0; i < k; i++) o[j * pitch + i] = c;
            }
            copy(width);
        }
    });
    return true;
}

// Somebody is drawn over this part of the enlarged picture.
void fineRoomCovered(const RECT& r, int width) {
    auto& s = g_look.shown;
    for (int y = r.top; y < r.bottom; y++)
        for (int x = r.left; x < r.right; x++)
            if ((size_t)(y * width + x) < s.size()) s[y * width + x] = ~0u;
}

// The painting's pixels at x, y of the picture if that colour is the plain room there; the rows are fineRoomPitch() apart.
const DWORD* fineRoomAt(int x, int y, WORD colour) {
    auto& l = g_look;
    x -= l.left, y -= l.top;
    if (!l.there || !l.fresh || x < 0 || y < 0 || x >= l.w || y >= l.h) return 0;
    const int n = y * l.w + x;
    return colour == l.plain[n] && fineAt(at<u8*>(g_pan, PAN_PIXELS), x * l.h + y) ? &l.fine[y * l.k * l.width + x * l.k] : 0;
}
int fineRoomPitch() { return g_look.width; }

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
    int extra = g_high ? min(g_extra, above) : 0;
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
    g_image.swap(image), g_imageW = iw, g_imageH = ih, g_times = 1;
    sprintf_s(path, "%s\\hd\\%d.png", g_folder, number);
    int bw, bh;
    if (loadPicture(path, bw, bh, image) && bw % iw == 0 && bh == ih * (bw / iw)) g_image.swap(image), g_imageW = bw, g_imageH = bh, g_times = bw / iw;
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
    if (ih < ROWS * 480 / 416 + 2 || ih % 2) return 0;
    // 528 rows are what the view needs; what a picture has beyond them lets it stand back.
    g_extra = max(64, (ih - ROWS) / 2);
    g_back = max(1.0, (ROWS + 2 * g_extra) / 528.0);
    return iw;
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

// Some places are two pictures in memory at once (the harbour and the smithy, 2100 and 2101), and either may be on screen.
// Everything above belongs to one of them, g_key; that of the others waits here until the game turns to them.
struct Kept {
    void *key = 0, *view = 0, *pan = 0;
    int extra = 64, w = 0, h = 0, times = 1;
    double back = 1;
    bool high = false;
    std::vector<u8> was, painted, first, second, depth;
    std::vector<DWORD> image;
    decltype(g_look) look = {};
};
static std::vector<Kept> g_kept;
static void* g_key;

static void exchange(Kept& k) {
    std::swap(k.key, g_key), std::swap(k.view, g_seenView), std::swap(k.pan, g_pan);
    std::swap(k.extra, g_extra), std::swap(k.w, g_imageW), std::swap(k.h, g_imageH), std::swap(k.times, g_times);
    std::swap(k.back, g_back), std::swap(k.high, g_high);
    k.was.swap(g_was), k.painted.swap(g_painted), k.first.swap(g_first), k.second.swap(g_second), k.depth.swap(g_depth);
    k.image.swap(g_image);
    std::swap(k.look, g_look);
}

// Puts the present room aside; nothing is there then.
static void park() {
    if (!g_key) return;
    ownCopyBack();
    lightExtra(0, 0);
    Kept k;
    exchange(k);
    g_kept.push_back(std::move(k));
}

// Turns to the room of this panorama. False if it is not known.
static bool use(void* pan) {
    if (!pan) return false;
    if (pan == g_key) return true;
    for (size_t i = 0; i < g_kept.size(); i++) {
        if (g_kept[i].key != pan) continue;
        ownCopyBack();
        lightExtra(0, 0);
        exchange(g_kept[i]);
        if (!g_kept[i].key) g_kept.erase(g_kept.begin() + i);
        if (g_high) {
            g_ownCopy = at<void*>(engine(), ENG_COPY);
            at<u8*>(engine(), ENG_COPY) = &g_second[g_extra * 2];
        }
        *(double*)FOCAL = g_high ? g_focal * 416 / 480 / g_back : g_focal;
        g_look.shown.clear();
        return true;
    }
    return false;
}

// For each column of the view the game keeps the first row to show and the rows from one pixel to the next (both times
// 65536). It fits the picture's 400 rows into the view whatever the focal length is, so for a higher picture they are
// spread about the middle: only then do people stand on the ground that is drawn.
typedef void(__fastcall* RowsFn)(void* pan, void* edx);
static RowsFn origRows;
static void __fastcall hookRows(void* pan, void*) {
    bool known = use(pan);
    // The game sets the lens once more when all pictures of a place are loaded, and would give the first one the last one's.
    if (known && g_high) at<double>(pan, PAN_LENS) = *(double*)FOCAL * at<int>(pan, PAN_VIEW_HEIGHT) / at<int>(pan, PAN_VIEW_WIDTH);
    origRows(pan, 0);
    if (!known || !g_high) return;
    int *first = at<int*>(pan, PAN_FIRST), *step = at<int*>(pan, PAN_STEP), high = at<int>(pan, PAN_VIEW_HEIGHT);
    for (int x = 0; x < at<int>(pan, PAN_VIEW_WIDTH); x++) {
        int more = (int)(step[x] * (480 / 416.0 * g_back - 1));
        first[x] -= more * (high / 2);
        step[x] += more;
        // never past the picture's own extra rows, at the price of a hair's breadth at the sides
        int top = (1 - g_extra) << 16;
        if (first[x] < top) first[x] = top, step[x] = (int)(((ROWS << 16) - 2.0 * top) / high);
    }
}

// The focal length follows the view's height. An ordinary room is enlarged until it fills the screen; one with a higher
// picture keeps its size and shows more.
static void* __fastcall hookPanorama(void* self, void*, int number, void* screen, RECT* view, double) {
    double& now = *(double*)FOCAL;
    if (!g_focal) g_focal = now;
    park();
    ownCopyBack();
    g_high = false;
    now = g_focal;
    int wide = view->right - view->left, high = view->bottom - view->top;
    int pw = g_tall ? highPicture(number) : 0;
    if (pw) now = g_focal * 416 / 480 / g_back;
    void* pan = origPanorama(self, 0, number, screen, view, high * now / wide);
    int w = at<int>(pan, PAN_WIDTH), h = at<int>(pan, PAN_HEIGHT), pitch = at<int>(pan, PAN_PITCH) * 2;  // the caller doubles it, too
    g_high = pw == w && h == ROWS && pitch >= h * 2;
    for (size_t i = g_kept.size(); i--;)
        if (g_kept[i].key == pan) g_kept.erase(g_kept.begin() + i);
    g_key = pan;
    if (!g_high) {
        now = g_focal;  // the view is set up once more before it is first shown
        return pan;
    }
    wide = (h + 2 * g_extra) * 2;
    g_first.assign((w + 1) * wide, 0);
    g_second.assign((w + 1) * wide, 0);
    const u8* was = at<u8*>(pan, PAN_PIXELS);
    for (int x = 0; x < w; x++) memcpy(&g_first[x * wide + g_extra * 2], was + x * pitch, h * 2);
    at<u8*>(pan, PAN_PIXELS) = &g_first[g_extra * 2];
    at<int>(pan, PAN_PITCH) = wide / 2;
    g_ownCopy = at<void*>(engine(), ENG_COPY);
    at<u8*>(engine(), ENG_COPY) = &g_second[g_extra * 2];
    if (origRows) hookRows(pan, 0);  // once more, now that it is known to be a high one
    return pan;
}

static void __fastcall hookLeave(void* view, void*) {
    if (use(at<void*>(view, VIEW_PANORAMA))) {
        g_look.there = false, g_seenView = 0, g_pan = 0, g_key = 0;
        ownCopyBack();
    }
    origLeave(view, 0);
}

// The game keeps the view within its 400 rows, except here.
static void __fastcall hookTilt(void* pan, void*, int by) {
    if (use(pan) && g_high) at<int>(pan, 0x2C) = by;
    else origTilt(pan, 0, by);
}

// Below the picture the ground goes on towards the camera: its distance falls as rows get further from the horizon.
static void deepen(void* view) {
    u8*& px = at<u8*>(view, VIEW_DEPTH);
    int &pitch = at<int>(view, VIEW_DEPTH + 4), h = at<int>(view, VIEW_DEPTH + 8), w = at<int>(view, VIEW_DEPTH + 12);
    int wide = (h + 2 * g_extra) * 2;
    g_depth.assign((w + 1) * wide, 0);
    for (int x = 0; x < w; x++) {
        u16* d = (u16*)&g_depth[x * wide] + g_extra;
        memcpy(d, px + x * pitch, h * 2);
        for (int y = 1; y <= g_extra; y++) {
            d[-y] = d[0];
            d[h - 1 + y] = (u16)(d[h - 1] * (h / 2 - 1) / (h / 2 - 1 + y));
        }
    }
    px = &g_depth[g_extra * 2];
    pitch = wide;
}

static void* __fastcall hookView(void* self, void*, int a, int b) {
    park();
    g_pan = 0;
    g_look.there = g_look.fresh = false;
    g_image.clear();
    g_high = false;
    lightExtra(0, 0);
    void* view = origView(self, 0, a, b);
    g_seenView = view;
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
    g_fineRooms = GetPrivateProfileIntA("backgrounds", "Fine", 1, ini) != 0;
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
