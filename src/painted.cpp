// The hero painted in full colour: a picture for each of his sprites, several of its pixels to one of the sprite's.
// hero\<game>-<view>-<loop>-<cel>.png beside this DLL covers the sprite and MARGIN of its pixels all round it.
// Without the file the sprite itself is drawn.
#include "shared.h"
#include <math.h>
#include <list>
#include <map>
#include <memory>
#include "qfg4.h"

namespace qfg4 {

struct Art { int w, h; std::vector<DWORD> px; };

bool hdSprites = true;

// Pictures of what the old games do not have: these are there in the sprites' pixels too. Other weapons, and Katrina from
// the front without her hood.
static bool added(const Cel& c) { return c.art >> 24 >= WITH_SPEAR || c.art >> 12 == (4 << 12 | 292); }

static const Art* art(const Cel& c) {
    static std::map<int, Art> all;  // w = 0: there is none
    if (!c.art) return 0;
    const bool coarse = added(c) && !hdSprites;
    const int key = c.art | coarse << 30;
    auto it = all.find(key);
    if (it == all.end()) {
        it = all.emplace(key, Art()).first;
        Art& a = it->second;
        char name[64];
        sprintf_s(name, "hero\\%d-%d-%d-%d%s.png", c.art >> 24, c.art >> 12 & 4095, c.art >> 6 & 63, c.art & 63, coarse ? "p" : "");
        if (!loadPicture(besideDll(name), a.w, a.h, a.px)) a.w = 0;
    }
    return it->second.w ? &it->second : 0;
}

// A townsman of Quest for Glory 5 who was in none of the older games: nothing but paintings, hero\10-<number>-<loop>-<cel>.png.
// PER_PIXEL of their pixels go to one of a sprite's, which is 1.2 times as tall as wide.
const View* folkView(int number) {
    static std::map<int, std::unique_ptr<View>> all;
    auto it = all.find(number);
    if (it != all.end()) return it->second.get();
    const double PER_PIXEL = 8.4;
    std::unique_ptr<View> v(new View());
    memset(v->pal, 0, sizeof v->pal);
    memset(v->clear, 0, sizeof v->clear);
    for (int l = 0; l < 64; l++) {
        Loop loop;
        loop.mirror = false;
        for (int c = 0; c < 64; c++) {
            char name[64];
            unsigned char b[24];
            sprintf_s(name, "hero\\%d-%d-%d-%d.png", FOLK, number, l, c);
            FILE* f = fopen(besideDll(name), "rb");
            if (!f) break;
            const bool ok = fread(b, 1, sizeof b, f) == sizeof b;  // a PNG starts with its size
            fclose(f);
            if (!ok) break;
            Cel cel;
            cel.w = (int)((b[18] << 8 | b[19]) / PER_PIXEL + 0.5) - 2 * MARGIN, cel.h = (int)((b[22] << 8 | b[23]) / PER_PIXEL / 1.2 + 0.5) - 2 * MARGIN;
            if (cel.w < 1 || cel.h < 1) break;
            cel.dx = cel.dy = 0, cel.skip = 0;
            cel.px.assign(cel.w * cel.h, 0);
            cel.art = FOLK << 24 | number << 12 | l << 6 | c;
            loop.cels.push_back(std::move(cel));
        }
        if (loop.cels.empty()) break;
        v->loops.push_back(std::move(loop));
    }
    if (v->loops.empty()) logf("no paintings of %d", number), v.reset();
    return (all[number] = std::move(v)).get();
}

bool painted(const Cel& c) { return (hdSprites || added(c)) && art(c) != 0; }

// The colour round x, y (in the sprite's pixels, unmirrored) over du by dv of them. Alpha is 0..255, the colours are
// multiplied by it already.
static bool sample(const Painting& p, double x, double y, double du, double dv, int out[4]) {
    const Art* a = (const Art*)p.art;
    double kx = a->w / (double)(p.w + 2 * MARGIN), ky = a->h / (double)(p.h + 2 * MARGIN);
    int sum[4] = {0, 0, 0, 0};
    const int n = max(2, min(4, (int)ceil(max(du * kx, dv * ky) - 0.2)));
    for (int j = 0; j < n; j++) {
        int Y = (int)floor((y + ((j + 0.5) / n - 0.5) * dv + MARGIN) * ky);
        if (Y < 0 || Y >= a->h) continue;
        for (int i = 0; i < n; i++) {
            int X = (int)floor((x + ((i + 0.5) / n - 0.5) * du + MARGIN) * kx);
            if (X < 0 || X >= a->w) continue;
            DWORD c = a->px[Y * a->w + X];
            int alpha = c >> 24;
            if (!alpha) continue;
            for (int k = 0; k < 3; k++) sum[k] += (int)(c >> (16 - 8 * k) & 255) * alpha / 255;
            sum[3] += alpha;
        }
    }
    for (int k = 0; k < 4; k++) out[k] = sum[k] / (n * n);
    return out[3] > 0;
}

Painting::Painting(const Cel& c, bool mirror, double left, double top, double sx, double sy)
    : art(qfg4::art(c)), w(c.w), h(c.h), mirror(mirror), left(left), top(top), sx(sx), sy(sy) {}

// Where the legs end in a battle: not in a line, and along the picture instead of with him.
static double ragged(double x) {
    auto knot = [](int i) { return ((unsigned)i * 2654435761u ^ (unsigned)i * 40503u) % 1000 / 999.0; };
    double sum = 0;
    for (double size : {13.0, 5.0, 2.2}) {
        double u = x / size, i = floor(u), f = u - i;
        f = f * f * (3 - 2 * f);
        sum += (knot((int)i + 7000) * (1 - f) + knot((int)i + 7001) * f) * (size > 10 ? 0.5 : size > 4 ? 0.3 : 0.2);
    }
    return sum;
}

bool Painting::at(double x, double y, double size, int out[4]) const {
    double fx = x - left, fy = y - top;
    if (flat) {
        const double w2 = w * sx / 2, h2 = h * sy / 2, right = (fx - w2) * side, away = h2 - fy;
        fx = w2 + right * hy - away * hx, fy = h2 - right * hx - away * hy;
    }
    fx /= sx, fy /= sy;
    if (!sample(*this, mirror ? w - fx : fx, fy, size / sx, size / sy, out)) return false;
    double bright = light;
    if (fade > 0 && fy > h - fade * 1.5) {
        const double up = h - fy - ragged(x) * fade * 0.5;  // above the ragged edge
        const double a = max(0.0, min(1.0, up / (fade * 0.25))), b = max(0.0, min(1.0, (up - fade * 0.12) / (fade * 0.8)));
        bright *= b * b * (3 - 2 * b) * a;
        out[3] = (int)(out[3] * a);
    }
    for (int k = 0; k < 3; k++) out[k] = (int)(out[k] * bright);
    return out[3] > 0;
}

// ---- finer than the game's picture ---------------------------------------------------------
// The game's picture is 480 rows high, far fewer than a monitor has and than the paintings are made for. So what was
// drawn is remembered with what was under it, and when the picture has been enlarged for the monitor the paintings are
// laid on it once more in the monitor's own pixels: wherever the small picture still shows what was drawn there, and so
// nothing has come in front.
struct Drawn {
    Painting p;
    RECT r;  // in the whole picture
    std::vector<WORD> under, now;
    unsigned frame;
};
static std::list<Drawn> g_drawn;
static unsigned g_frame;

void draw(const Painting& p, WORD* px, int pitch, RECT r, int ox, int oy, bool is555, WORD* depth, WORD z) {
    if (r.left >= r.right || r.top >= r.bottom) return;
    g_drawn.remove_if([](const Drawn& d) { return d.frame != g_frame; });
    g_drawn.push_back(Drawn{p, {r.left + ox, r.top + oy, r.right + ox, r.bottom + oy}, {}, {}, g_frame});
    Drawn& d = g_drawn.back();
    const int w = r.right - r.left, h = r.bottom - r.top;
    d.under.resize(w * h), d.now.resize(w * h);
    for (int y = r.top; y < r.bottom; y++) {
        WORD *row = px + y * pitch, *zp = depth ? depth + y * pitch : 0;
        for (int x = r.left; x < r.right; x++) {
            const int o = row[x], i = (y - r.top) * w + x - r.left;
            d.under[i] = d.now[i] = (WORD)o;
            int q[4];
            if (zp && z > zp[x]) {
                d.now[i] = (WORD)~o;  // behind something: never the same as what is shown
                continue;
            }
            if (!p.at(x + 0.5, y + 0.5, 1, q)) continue;
            int rest = 255 - q[3], R, G, B = (o & 31) * 255 / 31;
            if (is555) R = (o >> 10 & 31) * 255 / 31, G = (o >> 5 & 31) * 255 / 31;
            else R = (o >> 11) * 255 / 31, G = (o >> 5 & 63) * 255 / 63;
            R = min(255, q[0] + R * rest / 255), G = min(255, q[1] + G * rest / 255), B = min(255, q[2] + B * rest / 255);
            d.now[i] = row[x] = (WORD)(is555 ? (R >> 3) << 10 | (G >> 3) << 5 | B >> 3 : (R >> 3) << 11 | (G >> 2) << 5 | B >> 3);
            if (zp && q[3] > 127) zp[x] = z;
        }
    }
    d.p.left += ox, d.p.top += oy;
    if (is555) g_drawn.pop_back();
}

void frameShown() { g_frame++; }

std::vector<RECT> finer(const WORD* px, int width, int height) {
    std::vector<RECT> all;
    if (!hdSprites) g_drawn.clear();
    g_drawn.remove_if([&](const Drawn& d) {  // gone from the picture, or nearly
        if (d.r.left < 0 || d.r.top < 0 || d.r.right > width || d.r.bottom > height) return true;
        int w = d.r.right - d.r.left, set = 0, same = 0;
        for (int i = 0; i < (int)d.now.size(); i++) {
            if (d.now[i] == d.under[i] || d.now[i] == (WORD)~d.under[i]) continue;
            set++, same += d.now[i] == px[(d.r.top + i / w) * width + d.r.left + i % w];
        }
        return same * 4 < set || !set;
    });
    for (auto& d : g_drawn) all.push_back(d.r);
    return all;
}

void drawFiner(const WORD* px, int width, DWORD* out, int pitch, int k) {
    auto wide = [](WORD c) { DWORD r = c >> 11, g = c >> 5 & 63, b = c & 31; return (r << 3 | r >> 2) << 16 | (g << 2 | g >> 4) << 8 | (b << 3 | b >> 2); };
    for (auto& d : g_drawn)
        for (int y = d.r.top; y < d.r.bottom; y++)
            for (int x = d.r.left; x < d.r.right; x++) {
                DWORD c = wide(px[y * width + x]);
                for (int j = 0; j < k; j++)
                    for (int i = 0; i < k; i++) out[(y * k + j) * pitch + x * k + i] = c;
            }
    for (auto& d : g_drawn) {
        const int w = d.r.right - d.r.left;
        for (int y = d.r.top; y < d.r.bottom; y++)
            for (int x = d.r.left; x < d.r.right; x++) {
                const int n = (y - d.r.top) * w + x - d.r.left;
                if (px[y * width + x] != d.now[n]) continue;
                DWORD o = wide(d.under[n]);
                for (int j = 0; j < k; j++)
                    for (int i = 0; i < k; i++) {
                        int q[4] = {0, 0, 0, 0};
                        d.p.at(x + (i + 0.5) / k, y + (j + 0.5) / k, 1.0 / k, q);
                        const int rest = 255 - q[3];
                        DWORD c = 0;
                        for (int s = 0; s < 3; s++) c = c << 8 | min(255, q[s] + (int)(o >> (16 - 8 * s) & 255) * rest / 255);
                        out[(y * k + j) * pitch + x * k + i] = c;
                    }
            }
    }
}

}  // namespace qfg4
