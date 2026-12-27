// The map of Marete seen from above: as wide as the screen, painted anew (map.jpg, tools\paintmap.py), and with a way found
// round coasts and mountains when the player clicks somewhere. The game itself walks straight at the place that was clicked.
#include "shared.h"
#include "qfg4.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <queue>
#include <thread>

typedef unsigned char u8;
typedef unsigned short u16;
template <class T> static T& at(void* p, int o) { return *(T*)((u8*)p + o); }

// The state of the map: its hero, and within it the scrolling picture.
enum { STATE_ICONS = 0x64, STATE_ON = 0x6C, STATE_HERO = 0x7C, STATE_PICTURE = 0x84, STATE_AREAS = 0x23C, STATE_LEAVING = 0x454 };
enum { PIC_WIDTH = 4, PIC_HEIGHT = 8, PIC_X = 0x20, PIC_Y = 0x24, PIC_VIEW_W = 0x28, PIC_VIEW_H = 0x2C, PIC_LEFT = 0x30, PIC_SEEN = 0x4C };
// Somebody on it.
enum { WHO_X = 0x90, WHO_Y = 0x98, WHO_GOAL_X = 0xC0, WHO_GOAL_Y = 0xC8, WHO_WALKS = 0x104 };

static void* state() { return *(void**)0x569198; }

bool overlandShown() {
    void* s = state();
    return s && at<int>(s, STATE_ON) && at<int>(s, STATE_PICTURE + PIC_LEFT) == 0;
}

// ---- the picture ---------------------------------------------------------------------------
static char g_file[MAX_PATH];
static std::vector<DWORD> g_image;
static int g_imageW, g_imageH, g_times;  // how many of its pixels to one of the game's map
static bool g_missing;

enum { CELL = 8 };  // what has been seen is kept in cells of so many pixels, so that its edge can be soft
static struct {
    bool there;
    int x, y, w, h;
    std::vector<WORD> plain;     // as it was drawn, to know later what stands in front of it
    std::vector<u8> light;       // of 255, for each corner of the cells
    int lightW;
    int k, fineX, fineY;
    std::vector<u8> fineLight;
    std::vector<DWORD> fine;
} g_view;

template <class F> static void shared(int n, F f) {  // rows 0 to n-1, on several processors
    static const int many = max(1, min(12, (int)std::thread::hardware_concurrency() * 3 / 4));
    std::vector<std::thread> all;
    for (int i = 1; i < many; i++) all.emplace_back([=] { f(n * i / many, n * (i + 1) / many); });
    f(0, n / many);
    for (auto& t : all) t.join();
}

static bool imageReady(void* pic) {
    if (!g_image.empty()) return true;
    if (g_missing) return false;
    const int w = at<int>(pic, PIC_WIDTH), h = at<int>(pic, PIC_HEIGHT);
    if (loadPicture(g_file, g_imageW, g_imageH, g_image) && g_imageW % w == 0 && g_imageH == h * (g_imageW / w)) {
        g_times = g_imageW / w;
        return true;
    }
    logf("map: no picture that fits in %s", g_file);
    g_image.clear(), g_image.shrink_to_fit();
    g_missing = true;
    return false;
}

struct Spot { double x, y; };
static struct {                // where he has walked since he came onto the map
    std::vector<Spot> dots;
    Spot last;                 // the last place of him that was looked at
    double left;               // how far still to the next dot
    DWORD moved;
    bool on;
} g_trail;

void overlandGone() {  // a room is shown: the picture is large
    g_trail.dots.clear(), g_trail.on = false;
    if (g_image.empty()) return;
    g_image.clear(), g_image.shrink_to_fit();
    g_view.fine.clear(), g_view.fine.shrink_to_fit();
    g_view.there = false;
}

typedef short*(__fastcall* SeenFn)(void* self, void* edx, int row, int* spans);

static void takeLight(void* pic) {
    auto& v = g_view;
    void* seen = at<void*>(pic, PIC_SEEN);
    const int left = v.x / CELL - 3, top = v.y / CELL - 3, w = v.w / CELL + 8, h = v.h / CELL + 8;
    static std::vector<int> a, b;
    a.assign(w * h, 0), b.assign(w * h, 0);
    for (int j = 0; j < h; j++) {
        const int row = max(0, min(at<int>(pic, PIC_HEIGHT) - 1, (top + j) * CELL));
        int n = 0;
        const short* s = ((SeenFn)0x4DD4A0)(seen, 0, row, &n);
        for (int q = 0; s && q < n; q++, s += 2)
            for (int i = 0; i < w; i++) {
                const int x = max(0, min(at<int>(pic, PIC_WIDTH) - 1, (left + i) * CELL));
                if (x >= s[0] && x < s[1]) a[j * w + i] = 255;
            }
    }
    for (int j = 0; j < h; j++)
        for (int i = 0; i < w; i++) {
            int t = 0;
            for (int d = -2; d <= 2; d++) t += a[j * w + max(0, min(w - 1, i + d))];
            b[j * w + i] = t / 5;
        }
    v.light.resize(w * h), v.lightW = w;
    for (int j = 0; j < h; j++)
        for (int i = 0; i < w; i++) {
            int t = 0;
            for (int d = -2; d <= 2; d++) t += b[max(0, min(h - 1, j + d)) * w + i];
            v.light[j * w + i] = (u8)(150 + t / 5 * 105 / 255);  // what he has not seen yet is darker
        }
}

// The light along one row; both counted in k-ths of the game's pixels.
static void lightRow(int y, int k, int count, int* out) {
    const auto& v = g_view;
    const int c = CELL * k, sy = (v.y - (v.y / CELL - 3) * CELL) * k + y, j = sy / c, fy = sy % c;
    const u8 *p = &v.light[j * v.lightW], *q = p + v.lightW;
    const int sx = (v.x - (v.x / CELL - 3) * CELL) * k;
    for (int x = 0; x < count;) {
        const int i = (sx + x) / c, from = (sx + x) % c, n = min(count - x, c - from);
        const int l = (p[i] * (c - fy) + q[i] * fy) * 256 / c, r = (p[i + 1] * (c - fy) + q[i + 1] * fy) * 256 / c;
        for (int t = 0; t < n; t++) out[x + t] = (l + (r - l) * (from + t) / c) >> 8;
        x += n;
    }
}

static void paintView(void* pic) {
    auto& v = g_view;
    v.x = at<int>(pic, PIC_X), v.y = at<int>(pic, PIC_Y), v.w = at<int>(pic, PIC_VIEW_W), v.h = at<int>(pic, PIC_VIEW_H);
    takeLight(pic);
    void* lock = *(u8**)0x5665B8 + 0x88;
    typedef void(__fastcall * LockFn)(void*, void*);
    ((LockFn)0x41E8D0)(lock, 0);
    u8* screen = at<u8*>(lock, 0);
    const int pitch = at<int>(lock, 4), s = g_times;
    v.plain.resize(v.w * v.h);
    static const int dither[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    shared(v.h, [&](int from, int to) {
        std::vector<int> light(v.w);
        for (int y = from; y < to; y++) {
            lightRow(y, 1, v.w, light.data());
            WORD* d = &v.plain[y * v.w];
            for (int x = 0; x < v.w; x++) {
                int sum[3] = {0, 0, 0};
                for (int j = 0; j < s; j++) {
                    const u8* p = (const u8*)&g_image[((v.y + y) * s + j) * g_imageW + (v.x + x) * s];
                    for (int i = 0; i < s; i++, p += 4) sum[0] += p[0], sum[1] += p[1], sum[2] += p[2];
                }
                const int t = dither[(v.y + y) & 3][(v.x + x) & 3];
                const int b = min(255, sum[0] / (s * s) * light[x] / 255 + t / 2), g = min(255, sum[1] / (s * s) * light[x] / 255 + t / 4),
                          r = min(255, sum[2] / (s * s) * light[x] / 255 + t / 2);
                d[x] = (WORD)((r >> 3) << 11 | (g >> 2) << 5 | b >> 3);
            }
            memcpy(screen + y * pitch, d, v.w * 2);
        }
    });
    ((LockFn)0x41E940)(lock, 0);
    v.there = true;
}

// As on QFG3's travel maps: he is three pixels, one above the other, and at every second step a red pixel stays behind for good
// (its view 151; the dot is loop 8). A pixel there is PIXEL of ours, as the screen is that much wider.
enum { PIXEL = 3, DOTS = 2 * PIXEL };
static bool g_tiny = true;

static void blocks(const WORD* colours, int count, int x, int y) {  // y is the lowest row of the lowest
    void* lock = *(u8**)0x5665B8 + 0x88;
    u8* screen = at<u8*>(lock, 0);
    const int pitch = at<int>(lock, 4);
    for (int j = 0; j < count * PIXEL; j++)
        for (int i = 0; i < PIXEL; i++) {
            const int px = x - PIXEL / 2 + i, py = y - count * PIXEL + 1 + j;
            if (px >= 0 && py >= 0 && px < g_view.w && py < g_view.h) ((WORD*)(screen + py * pitch))[px] = colours[j / PIXEL];
        }
}

enum : DWORD { RED = 0xFF4B43 };
static WORD in16(DWORD c) { return (WORD)((c >> 19 & 31) << 11 | (c >> 10 & 63) << 5 | (c >> 3 & 31)); }

static void drawTrail(void* who) {
    auto& t = g_trail;
    const Spot here = {at<double>(who, WHO_X), at<double>(who, WHO_Y)};
    const double far_ = t.on ? hypot(here.x - t.last.x, here.y - t.last.y) : 1e9;
    if (far_ > 80) t.last = here, t.left = DOTS, t.on = true;  // he has just come, or was put somewhere else
    else if (far_ > 0.01) {
        double gone = t.left;
        for (; gone <= far_; gone += DOTS)
            t.dots.push_back({t.last.x + (here.x - t.last.x) * gone / far_, t.last.y + (here.y - t.last.y) * gone / far_});
        t.left = gone - far_, t.last = here, t.moved = GetTickCount();
    }
    typedef void(__fastcall * LockFn)(void*, void*);
    void* lock = *(u8**)0x5665B8 + 0x88;
    ((LockFn)0x41E8D0)(lock, 0);
    const WORD red = in16(RED);
    for (const Spot& d : t.dots) blocks(&red, 1, (int)d.x - g_view.x, (int)d.y - g_view.y + PIXEL / 2);
    ((LockFn)0x41E940)(lock, 0);
}

typedef void(__fastcall* WhoFn)(void* who, void* edx);
static WhoFn origWho;

static void __fastcall hookWho(void* who, void*) {
    if (!g_tiny || !g_view.there || !qfg4::hdSprites || who != at<void*>(state(), STATE_HERO)) return origWho(who, 0);
    static const DWORD cels[4][3] = {{0xB3B3B3, 0x8F9737, 0x000000}, {0xDBDBDB, 0x8F9737, 0x1B4B63}, {0xB3B3B3, 0xB7B743, 0x27678B}, {0xDBDBDB, 0x6B732B, 0x000000}};
    const DWORD now = GetTickCount();
    const DWORD* c = cels[now - g_trail.moved < 200 ? now / 110 % 4 : 0];
    const WORD px[3] = {in16(c[0]), in16(c[1]), in16(c[2])};
    typedef void(__fastcall * LockFn)(void*, void*);
    void* lock = *(u8**)0x5665B8 + 0x88;
    ((LockFn)0x41E8D0)(lock, 0);
    blocks(px, 3, (int)at<double>(who, WHO_X) - g_view.x, (int)at<double>(who, WHO_Y) - g_view.y + PIXEL / 2);
    ((LockFn)0x41E940)(lock, 0);
}

static void takeFine(int k) {
    auto& v = g_view;
    v.k = k, v.fineX = v.x, v.fineY = v.y, v.fineLight = v.light;
    v.fine.resize(v.w * k * v.h * k);
    const int s = g_times, w = v.w * k;
    std::vector<int> u(w), fx(w);
    auto place = [&](int from, int i, int size, int& whole, int& part) {  // which pixels of the painting
        const int p = max(0, min((size - 1) * 256 - 1, (from * s * 2 * k + (2 * i + 1) * s - k) * 128 / k));
        whole = p >> 8, part = p & 255;
    };
    for (int i = 0; i < w; i++) place(v.x, i, g_imageW, u[i], fx[i]);
    shared(v.h * k, [&, k, s, w](int from, int to) {
        std::vector<int> light(w);
        for (int j = from; j < to; j++) {
            int y, fy;
            place(v.y, j, g_imageH, y, fy);
            lightRow(j, k, w, light.data());
            const DWORD *r0 = &g_image[y * g_imageW], *r1 = r0 + g_imageW;
            DWORD* out = &v.fine[j * w];
            for (int i = 0; i < w; i++) {
                const DWORD p = r0[u[i]], q = r0[u[i] + 1], r = r1[u[i]], t = r1[u[i] + 1];
                const int a = (256 - fx[i]) * (256 - fy) >> 8, b = fx[i] * (256 - fy) >> 8, c = (256 - fx[i]) * fy >> 8, d = 256 - a - b - c;
                DWORD rb = ((p & 0xFF00FF) * a + (q & 0xFF00FF) * b + (r & 0xFF00FF) * c + (t & 0xFF00FF) * d) >> 8 & 0xFF00FF;
                DWORD g = ((p >> 8 & 255) * a + (q >> 8 & 255) * b + (r >> 8 & 255) * c + (t >> 8 & 255) * d) >> 8;
                const int l = light[i] + 1;
                out[i] = (rb * l >> 8 & 0xFF00FF) | (g * l & 0xFF00);
            }
        }
    });
}

// The whole picture k times as large with the map from the painting itself; false if the map is not on the screen.
bool fineOverland(const WORD* px, int width, int height, DWORD* out, int pitch, int k) {
    auto& v = g_view;
    if (!v.there || g_image.empty() || !overlandShown() || v.w != width || v.h > height) return false;
    int same = 0, asked = 0;
    for (int y = 3; y < v.h; y += 8)
        for (int x = 3; x < v.w; x += 8) asked++, same += px[y * width + x] == v.plain[y * v.w + x];
    if (same * 5 < asked) return false;
    if (v.fine.empty() || v.k != k || v.fineX != v.x || v.fineY != v.y || v.fineLight != v.light) takeFine(k);
    shared(height, [&, k](int from, int to) {
        for (int y = from; y < to; y++) {
            if (y < v.h)
                for (int j = 0; j < k; j++) memcpy(out + (y * k + j) * pitch, &v.fine[(y * k + j) * width * k], width * k * 4);
            for (int x = 0; x < width; x++) {
                const WORD p = px[y * width + x];
                if (y < v.h && p == v.plain[y * width + x]) continue;
                const DWORD r = p >> 11, g = p >> 5 & 63, b = p & 31, c = (r << 3 | r >> 2) << 16 | (g << 2 | g >> 4) << 8 | (b << 3 | b >> 2);
                DWORD* o = out + y * k * pitch + x * k;
                for (int j = 0; j < k; j++)
                    for (int i = 0; i < k; i++) o[j * pitch + i] = c;
            }
        }
    });
    return true;
}

static int g_inside;      // the map's own routine is running
static bool g_unshifted;  // and draws from the screen's left edge

typedef void(__fastcall* FrameFn)(void* self, void* edx);
typedef int(__fastcall* DrawFn)(void* pic, void* edx, int x, int y, int up, int flag);
static FrameFn origFrame;
static DrawFn origPicture;

static void __fastcall hookFrame(void* self, void*) {
    g_inside++;
    origFrame(self, 0);
    g_inside--;
    if (g_unshifted) wholeScreen(false), g_unshifted = false;
}

// Icons and people are drawn after it by the same routine, so for them too the columns are counted from the screen's edge.
static int __fastcall hookDraw(void* pic, void*, int x, int y, int up, int flag) {
    const bool full = at<int>(pic, PIC_LEFT) == 0;  // not the game's small view, which stands in a frame of its own
    if (full && !g_unshifted) wholeScreen(true), g_unshifted = true;
    int r = origPicture(pic, 0, x, y, up, flag);
    g_view.there = false;
    if (full && qfg4::hdSprites && imageReady(pic)) {
        paintView(pic);
        void* hero = at<void*>(state(), STATE_HERO);
        if (g_tiny && hero) drawTrail(hero);
    }
    if (!g_inside && g_unshifted) wholeScreen(false), g_unshifted = false;
    return r;
}

// ---- finding the way -----------------------------------------------------------------------
enum { STEP = 8, MAX_W = 2304 / STEP, MAX_H = 1600 / STEP };
static struct {
    void* who;
    std::vector<Spot> way;
    size_t next;
    double x, y;       // where he was
    DWORD moved;       // and when he last got on
} g_route;

// The game's own question whether he may stand there: it knows coasts, mountains, and whether he can fly or swim now.
static bool allowed(void* who, int x, int y) {
    typedef int(__fastcall * AllowedFn)(void*, void*, int, int, int);
    return (((AllowedFn)0x481020)(who, 0, x, y, 0xFFFF) & 0xFF) != 0;
}

// He enters a place as soon as he sets foot on it, so the way to one must not lead over another.
// The places are the areas of kind 1 whose number a shown icon has.
struct Place {
    int x0, y0, x1, y1;
    bool has(double x, double y, int more) const { return x >= x0 - more && x <= x1 + more && y >= y0 - more && y <= y1 + more; }
};
static bool placeOf(void* area, Place* q) {
    const int n = at<short>(area, 0x1C);
    const short* p = at<short*>(area, 0x20);
    if (n < 3 || !p) return false;
    *q = {9999, 9999, 0, 0};
    for (int i = 0; i < n; i++)
        q->x0 = min(q->x0, (int)p[2 * i]), q->x1 = max(q->x1, (int)p[2 * i]), q->y0 = min(q->y0, (int)p[2 * i + 1]), q->y1 = max(q->y1, (int)p[2 * i + 1]);
    return true;
}
static std::vector<Place> placesBetween(Spot a, Spot b) {
    std::vector<Place> all;
    for (void* r = at<void*>(state(), STATE_AREAS); r; r = at<void*>(r, 8)) {
        Place q;
        if (!(at<short>(r, 0x28) & 1) || !placeOf(r, &q)) continue;
        bool shown = false;
        for (void* i = at<void*>(state(), STATE_ICONS); i && !shown; i = at<void*>(i, 8)) shown = at<int>(i, 0x24) == at<short>(r, 0x24) && at<u8>(i, 0x30);
        if (!shown) continue;
        if (!q.has(a.x, a.y, STEP) && !q.has(b.x, b.y, STEP)) all.push_back(q);
    }
    return all;
}

struct Ground {
    std::vector<Place> places;
    void* who;
    std::vector<signed char> known;
    int asked;
    Ground(void* w) : who(w), known(MAX_W * MAX_H, -1), asked(0) {}
    bool free(int cx, int cy) {
        if (cx < 0 || cy < 0 || cx >= MAX_W || cy >= MAX_H) return false;
        signed char& k = known[cy * MAX_W + cx];
        if (k < 0) {
            const int x = cx * STEP + STEP / 2, y = cy * STEP + STEP / 2;
            k = allowed(who, x, y), asked++;
            for (const Place& p : places)
                if (p.has(x, y, STEP / 2)) k = 0;
        }
        return k > 0;
    }
    bool open(Spot a, Spot b) {  // straight from one to the other
        const double dx = b.x - a.x, dy = b.y - a.y;
        const int n = max(1, (int)(sqrt(dx * dx + dy * dy) / 3));
        for (int i = 0; i <= n; i++)
            if (!free((int)(a.x + dx * i / n) / STEP, (int)(a.y + dy * i / n) / STEP)) return false;
        return true;
    }
};

// The way from a to b, or to the place nearest to b that can be reached.
static std::vector<Spot> findWay(void* who, Spot a, Spot b, int* asked = 0, bool round = true) {
    Ground g(who);
    if (round) g.places = placesBetween(a, b);
    std::vector<Spot> way;
    std::vector<float> cost(MAX_W * MAX_H, 1e9f);
    std::vector<int> from(MAX_W * MAX_H, -1);
    typedef std::pair<float, int> Entry;
    std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> open;
    auto left = [&](int n) { return (float)hypot(n % MAX_W * STEP + STEP / 2 - b.x, n / MAX_W * STEP + STEP / 2 - b.y); };
    const int sx = (int)a.x / STEP, sy = (int)a.y / STEP;
    for (int j = -2; j <= 2; j++)  // he may stand at the very edge of a cell that counts as blocked
        for (int i = -2; i <= 2; i++)
            if (g.free(sx + i, sy + j)) {
                const int n = (sy + j) * MAX_W + sx + i;
                cost[n] = (float)hypot(i, j) * STEP;
                open.push(Entry(cost[n] + left(n), n));
            }
    const int bx = (int)b.x / STEP, by = (int)b.y / STEP, goal = g.free(bx, by) ? by * MAX_W + bx : -1;
    int best = -1;
    while (!open.empty()) {
        const Entry e = open.top();
        open.pop();
        const int n = e.second, x = n % MAX_W, y = n / MAX_W;
        if (e.first > cost[n] + left(n) + 0.01f) continue;
        if (best < 0 || left(n) < left(best)) best = n;
        if (n == goal) break;
        for (int j = -1; j <= 1; j++)
            for (int i = -1; i <= 1; i++) {
                if ((!i && !j) || !g.free(x + i, y + j)) continue;
                if (i && j && (!g.free(x + i, y) || !g.free(x, y + j))) continue;  // not between two corners
                const int m = n + j * MAX_W + i;
                const bool edge = !g.free(x + i - 1, y + j) || !g.free(x + i + 1, y + j) || !g.free(x + i, y + j - 1) || !g.free(x + i, y + j + 1);
                const float c = cost[n] + (i && j ? 1.4142f : 1) * STEP * (edge ? 1.6f : 1);
                if (c < cost[m] - 0.01f) cost[m] = c, from[m] = n, open.push(Entry(c + left(m), m));
            }
    }
    if (asked) *asked = g.asked;
    if (best != goal && !g.places.empty()) return findWay(who, a, b, asked, false);  // only over another place, if at all
    if (best < 0) return way;
    std::vector<Spot> cells;
    for (int n = best; n >= 0; n = from[n]) cells.push_back({n % MAX_W * STEP + STEP / 2.0, n / MAX_W * STEP + STEP / 2.0});
    std::reverse(cells.begin(), cells.end());
    if (best == goal && allowed(who, (int)b.x, (int)b.y)) cells.back() = b;
    // Only the corners of it.
    Spot here = a;
    for (size_t i = 0; i < cells.size();) {
        size_t last = i;
        for (size_t j = i + 1; j < cells.size(); j++)
            if (g.open(here, cells[j])) last = j;
            else if (j > last + 60) break;
        way.push_back(here = cells[last]);
        i = last + 1;
    }
    return way;
}

typedef int(__fastcall* SendFn)(void* who, void* edx, double x, double y, int a, int b);
static SendFn origSend;
static FrameFn origMove;

static int sendAlong(void* who, double x, double y, int a, int b) {
    g_route.who = 0;
    LARGE_INTEGER hz, t0, t1;
    QueryPerformanceCounter(&t0);
    int asked = 0;
    const Spot here = {at<double>(who, WHO_X), at<double>(who, WHO_Y)};
    std::vector<Spot> way = findWay(who, here, {x, y}, &asked);
    QueryPerformanceCounter(&t1), QueryPerformanceFrequency(&hz);
    if (getenv("QFG5_TRACE"))
        logf("map: from %d,%d to %d,%d by %d places, the last %d,%d (%d asked, %.1f ms)", (int)here.x, (int)here.y, (int)x, (int)y, (int)way.size(),
             way.empty() ? 0 : (int)way.back().x, way.empty() ? 0 : (int)way.back().y, asked, (t1.QuadPart - t0.QuadPart) * 1000.0 / hz.QuadPart);
    if (way.empty()) return origSend(who, 0, x, y, a, b);
    int r = origSend(who, 0, way[0].x, way[0].y, a, b);
    if (at<double>(who, WHO_GOAL_X) == way[0].x && at<double>(who, WHO_GOAL_Y) == way[0].y)
        g_route.who = who, g_route.way.swap(way), g_route.next = 1, g_route.moved = GetTickCount(), g_route.x = here.x, g_route.y = here.y;
    return r;
}

static int __fastcall hookSend(void* who, void*, double x, double y, int a, int b) {
    if ((DWORD)_ReturnAddress() != 0x4D2A4D) return origSend(who, 0, x, y, a, b);  // only the player's click
    return sendAlong(who, x, y, a, b);
}

// For tests: the hero goes to this place of the map, wherever the view is; and which of the icons he could walk to.
int g_mapX = -1, g_mapY;
static void test(void* who) {
    static DWORD said;
    if (getenv("QFG5_TRACE") && who == at<void*>(state(), STATE_HERO) && at<int>(who, WHO_WALKS) == 1 && GetTickCount() - said > 1000) {
        said = GetTickCount();
        logf("map: walks at %.0f,%.0f, %.0f minutes, ground %d, safe for %d", at<double>(who, WHO_X), at<double>(who, WHO_Y),
             at<double>(*(void**)0x568088, 0xF8) / 60, at<int>(state(), 0x29C), at<int>(state(), 0x298));
    }
    if (g_mapX < 0 || who != at<void*>(state(), STATE_HERO)) return;
    const int x = g_mapX, y = g_mapY;
    g_mapX = -1;
    if (!x && y == 1) {  // nobody attacks him for so many of the game's minutes
        at<int>(state(), 0x298) = 100000;
        at<int>(*(void**)0x568088, 0xA8) |= 4;  // and the one meeting at 1408,1220 is over
        return;
    }
    if (x || y) {
        sendAlong(who, x, y, 1, 0);
        return;
    }
    const Spot here = {at<double>(who, WHO_X), at<double>(who, WHO_Y)};
    logf("map: he is at %d,%d", (int)here.x, (int)here.y);
    for (void* r = at<void*>(state(), STATE_AREAS); r; r = at<void*>(r, 8)) {
        const int n = at<short>(r, 0x1C);
        const short* p = at<short*>(r, 0x20);
        int x0 = 9999, y0 = 9999, x1 = 0, y1 = 0;
        for (int i = 0; i < n && p; i++) x0 = min(x0, p[2 * i]), x1 = max(x1, p[2 * i]), y0 = min(y0, p[2 * i + 1]), y1 = max(y1, p[2 * i + 1]);
        logf("map: region %d kind %x flags %x, %d points, %d,%d to %d,%d", at<short>(r, 0x24), at<short>(r, 0x26), at<short>(r, 0x28), n, x0, y0, x1, y1);
    }
    for (void* i = at<void*>(state(), STATE_ICONS); i; i = at<void*>(i, 8)) {
        const Spot to = {at<int>(i, 0x18) + 16.0, at<int>(i, 0x1C) + 16.0};
        std::vector<Spot> way = findWay(who, here, to);
        logf("map: icon %d room %d %s at %d,%d: %d corners, ends %.0f away", at<int>(i, 0x24), at<int>(i, 0x28), at<u8>(i, 0x30) ? "shown" : "hidden", (int)to.x, (int)to.y,
             (int)way.size(), way.empty() ? -1.0 : hypot(way.back().x - to.x, way.back().y - to.y));
    }
}

// The place he came out of does not let him in again before he has left it; but the areas have slanted edges, and he
// could step out and at once in again. So it counts as not yet left until he is well away, unless he wants to go back.
static void leaving(void* who) {
    static Place from;
    static short id;
    short& now = at<short>(state(), STATE_LEAVING);
    if (now && now != id) {
        id = 0;
        for (void* r = at<void*>(state(), STATE_AREAS); r; r = at<void*>(r, 8))
            if (at<short>(r, 0x24) == now && at<short>(r, 0x28) & 1 && placeOf(r, &from)) id = now;
        return;
    }
    if (now || !id) return;
    const double x = at<double>(who, WHO_X), y = at<double>(who, WHO_Y);
    const Spot to = g_route.who == who && !g_route.way.empty() ? g_route.way.back() : Spot{at<double>(who, WHO_GOAL_X), at<double>(who, WHO_GOAL_Y)};
    if (from.has(x, y, STEP) && !from.has(to.x, to.y, 0)) now = id;
    else id = 0;
}

static void __fastcall hookMove(void* who, void*) {
    test(who);
    if (who == at<void*>(state(), STATE_HERO)) leaving(who);
    auto& t = g_route;
    if (t.who == who) {
        const Spot goal = t.way[t.next - 1];
        double &gx = at<double>(who, WHO_GOAL_X), &gy = at<double>(who, WHO_GOAL_Y);
        const double x = at<double>(who, WHO_X), y = at<double>(who, WHO_Y);
        if (hypot(x - t.x, y - t.y) > 1.5) t.x = x, t.y = y, t.moved = GetTickCount();
        if (at<int>(who, WHO_WALKS) != 1 || gx != goal.x || gy != goal.y) t.who = 0;  // there, or sent somewhere else
        else if (GetTickCount() - t.moved > 1500) gx = x, gy = y, t.who = 0;            // stuck: the game stops him there
        else if (hypot(x - goal.x, y - goal.y) < 7 && t.next < t.way.size()) {
            gx = t.way[t.next].x, gy = t.way[t.next].y;
            t.next++;
        }
    }
    origMove(who, 0);
}

void installOverland(const char* dir, const char* ini) {
    static const u8 frame[] = {0x6A, 0xFF, 0x68, 0x9C, 0x56, 0x50, 0x00}, draw[] = {0x6A, 0xFF, 0x68, 0x98, 0x66, 0x50, 0x00};
    static const u8 send[] = {0x66, 0x83, 0xB9, 0xDC, 0x00, 0x00, 0x00, 0x00}, move[] = {0x83, 0xEC, 0x0C, 0x53, 0x55, 0x56};
    static const u8 who[] = {0x6A, 0xFF, 0x68, 0x62, 0xF4, 0x4F, 0x00};
    if (memcmp((void*)0x4CFED0, frame, sizeof frame) || memcmp((void*)0x4DCBF0, draw, sizeof draw) || memcmp((void*)0x481350, send, sizeof send) ||
        memcmp((void*)0x480AE0, move, sizeof move) || memcmp((void*)0x480700, who, sizeof who)) {
        logf("map: game code not recognised");
        return;
    }
    sprintf_s(g_file, "%s\\map.jpg", dir);
    g_missing = !GetPrivateProfileIntA("map", "Painted", 1, ini);
    origFrame = (FrameFn)detour(0x4CFED0, (void*)hookFrame, sizeof frame);
    origPicture = (DrawFn)detour(0x4DCBF0, (void*)hookDraw, sizeof draw);
    g_tiny = GetPrivateProfileIntA("map", "Trail", 1, ini) != 0;
    origWho = (WhoFn)detour(0x480700, (void*)hookWho, sizeof who);
    if (GetPrivateProfileIntA("map", "FindWay", 1, ini)) {
        origSend = (SendFn)detour(0x481350, (void*)hookSend, sizeof send);
        origMove = (FrameFn)detour(0x480AE0, (void*)hookMove, sizeof move);
    }
}
