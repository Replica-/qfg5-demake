// Reads views, pictures and palettes of QFG4 (SCI32), QFG3 and QFG1 VGA (SCI1.1), and sprites of QFG2 VGA (AGS).
// tools/sci.py is the same thing in
// Python, for looking at sheets.
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <algorithm>
#include <map>
#include <string>
#include <memory>
#include <stdexcept>
#include "qfg4.h"
#include "shared.h"

typedef unsigned char u8;
typedef unsigned short u16;
typedef std::vector<u8> Bytes;

namespace qfg4 {

enum { VIEW = 0, PIC = 1, PALETTE = 11 };
struct Game {
    const char* name;
    bool sci32;
    std::map<int, DWORD> index;  // type << 16 | number -> offset in the volume
    FILE* vol;
    u8 basePal[256][3];
    std::map<int, std::unique_ptr<View>> views;
};
static Game g4 = {"Quest for Glory 4", true}, g3 = {"Quest for Glory 3", false};
// Characters from QFG3 have a copy of their own, because the battle screen changes the palette of the other.
static Game g1 = {"Quest for Glory 1", false}, g3people = {"Quest for Glory 3", false};
static FILE* g_sprites2;  // QFG2

static void need(const Bytes& d, size_t off, size_t n) {
    if (off > d.size() || n > d.size() - off) throw std::runtime_error("truncated resource");
}
static int rd8(const Bytes& d, size_t o) { need(d, o, 1); return d[o]; }
static int rd16(const Bytes& d, size_t o) { need(d, o, 2); return d[o] | d[o + 1] << 8; }
static DWORD rd32(const Bytes& d, size_t o) { need(d, o, 4); return rd16(d, o) | (DWORD)rd16(d, o + 2) << 16; }

// STACpack
static Bytes unpack(const Bytes& src, size_t size) {
    Bytes out;
    out.reserve(size);
    size_t pos = 0;
    DWORD acc = 0;
    int have = 0;
    auto get = [&](int n) {
        while (have < n) {
            if (pos >= src.size() + 4) throw std::runtime_error("compressed data ended early");
            acc = acc << 8 | (pos < src.size() ? src[pos] : 0);
            pos++;
            have += 8;
        }
        have -= n;
        return (int)(acc >> have & ((1u << n) - 1));
    };
    while (out.size() < size) {
        if (!get(1)) {
            out.push_back((u8)get(8));
            continue;
        }
        size_t off = get(1) ? get(7) : get(11) | 0x10000;
        if (!off) break;
        off &= 0xFFFF;
        int n = get(2);
        if (n < 3) n += 2;
        else if ((n = get(2)) < 3) n += 5;
        else {
            int k;
            n = 8;
            do n += k = get(4); while (k == 15);
        }
        if (!off || off > out.size()) throw std::runtime_error("bad back-reference");
        while (n-- && out.size() < size) out.push_back(out[out.size() - off]);
    }
    if (out.size() != size) throw std::runtime_error("short resource");
    return out;
}

// PKWARE DCL "implode"
struct Huffman {
    int count[16], symbol[256];
    Huffman(const u8* rep, int n) {
        u8 len[256];
        int total = 0, offs[16];
        memset(count, 0, sizeof count);
        memset(symbol, 0, sizeof symbol);
        for (int i = 0; i < n; i++)
            for (int k = (rep[i] >> 4) + 1; k-- && total < 256;) len[total++] = rep[i] & 15;
        for (int i = 0; i < total; i++) count[len[i]]++;
        offs[1] = 0;
        for (int i = 1; i < 15; i++) offs[i + 1] = offs[i] + count[i];
        for (int i = 0; i < total; i++)
            if (len[i]) symbol[offs[len[i]]++] = i;
    }
};

static Bytes explode(const Bytes& src, size_t size) {
    static const u8 litRep[] = {11, 124, 8, 7, 28, 7, 188, 13, 76, 4, 10, 8, 12, 10, 12, 10, 8, 23, 8, 9, 7, 6, 7, 8, 7, 6,
        55, 8, 23, 24, 12, 11, 7, 9, 11, 12, 6, 7, 22, 5, 7, 24, 6, 11, 9, 6, 7, 22, 7, 11, 38, 7, 9, 8, 25, 11, 8, 11, 9,
        12, 8, 12, 5, 38, 5, 38, 5, 11, 7, 5, 6, 21, 6, 10, 53, 8, 7, 24, 10, 27, 44, 253, 253, 253, 252, 252, 252, 13, 12,
        45, 12, 45, 12, 61, 12, 45, 44, 173};
    static const u8 lenRep[] = {2, 35, 36, 53, 38, 23}, distRep[] = {2, 20, 53, 230, 247, 151, 248};
    static const Huffman lits(litRep, sizeof litRep), lens(lenRep, sizeof lenRep), dists(distRep, sizeof distRep);
    static const short base[16] = {3, 2, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 40, 72, 136, 264};
    static const u8 extra[16] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8};
    Bytes out;
    out.reserve(size);
    size_t pos = 0;
    DWORD acc = 0;
    int have = 0;
    auto get = [&](int n) {
        while (have < n) {
            if (pos >= src.size() + 4) throw std::runtime_error("compressed data ended early");
            acc |= (DWORD)(pos < src.size() ? src[pos] : 0) << have;
            pos++;
            have += 8;
        }
        int v = acc & ((1u << n) - 1);
        acc >>= n;
        have -= n;
        return v;
    };
    auto decode = [&](const Huffman& h) {
        int code = 0, first = 0, index = 0;
        for (int n = 1; n < 14; n++) {
            code |= get(1) ^ 1;
            if (code < first + h.count[n]) return h.symbol[index + code - first];
            index += h.count[n];
            first = (first + h.count[n]) << 1;
            code <<= 1;
        }
        throw std::runtime_error("bad code");
    };
    int coded = get(8), dict = get(8);
    if (coded > 1 || dict < 4 || dict > 6) throw std::runtime_error("bad compressed header");
    while (out.size() < size) {
        if (!get(1)) {
            out.push_back((u8)(coded ? decode(lits) : get(8)));
            continue;
        }
        int k = decode(lens), n = base[k] + get(extra[k]);
        if (n == 519) break;
        int low = n == 2 ? 2 : dict;
        size_t dist = (decode(dists) << low);
        dist += get(low) + 1;
        if (dist > out.size()) throw std::runtime_error("bad back-reference");
        while (n-- && out.size() < size) out.push_back(out[out.size() - dist]);
    }
    if (out.size() != size) throw std::runtime_error("short resource");
    return out;
}

static Bytes read(Game& g, int type, int num) {
    auto it = g.index.find(type << 16 | num);
    if (it == g.index.end()) throw std::runtime_error("not in the resource map");
    size_t hs = g.sci32 ? 13 : 9;
    Bytes head(hs);
    fseek(g.vol, it->second, SEEK_SET);
    if (fread(head.data(), 1, hs, g.vol) != hs || rd16(head, 1) != num) throw std::runtime_error("bad resource header");
    DWORD packed = g.sci32 ? rd32(head, 3) : rd16(head, 3), size = g.sci32 ? rd32(head, 7) : rd16(head, 5);
    int method = rd16(head, hs - 2);
    if (packed > 16 << 20 || size > 16 << 20) throw std::runtime_error("bad resource size");
    Bytes d(packed);
    if (fread(d.data(), 1, packed, g.vol) != packed) throw std::runtime_error("truncated volume");
    if (method == 0) return d;
    if (method == 32) return unpack(d, size);
    if (method >= 18 && method <= 20) return explode(d, size);
    throw std::runtime_error("unknown compression");
}

static void applyPalette(const Bytes& d, size_t base, u8 pal[256][3]) {
    size_t p = base + 13 + 2 * rd8(d, base + 10);
    int start = rd8(d, p + 10), count = rd16(d, p + 14);
    bool shared = rd8(d, p + 17) != 0;
    size_t q = p + 22;
    for (int i = 0; i < count && start + i < 256; i++) {
        bool used = true;
        if (!shared) used = rd8(d, q++) != 0;
        need(d, q, 3);
        if (used) memcpy(pal[start + i], &d[q], 3);
        q += 3;
    }
}

// Pixels are run lengths plus literals. SCI32 has a table of where each row starts; SCI1.1 just runs on.
static void readCel(const Bytes& d, size_t c, bool sci32, Cel& cel) {
    cel.w = rd16(d, c);
    cel.h = rd16(d, c + 2);
    cel.dx = (short)rd16(d, c + 4);
    cel.dy = (short)rd16(d, c + 6);
    cel.skip = (u8)rd8(d, c + 8);
    if (cel.w > 2048 || cel.h > 2048) throw std::runtime_error("bad cel size");
    cel.px.assign(cel.w * cel.h, cel.skip);
    size_t data = rd32(d, c + 24), lit = rd32(d, c + 28), rows = sci32 ? rd32(d, c + 32) : 0;
    if (rd8(d, c + 9) == 0) {
        need(d, data, cel.px.size());
        if (!cel.px.empty()) memcpy(cel.px.data(), &d[data], cel.px.size());
        return;
    }
    size_t r = data, s = lit;
    for (int y = 0; y < cel.h; y++) {
        if (sci32) {
            r = data + rd32(d, rows + 4 * y);
            s = lit + rd32(d, rows + 4 * (y + cel.h));
        }
        for (int x = 0; x < cel.w;) {
            int op = rd8(d, r++), n = op & 0x80 ? op & 0x3F : op;
            if (!n) break;
            for (int k = 0; k < n; k++) {
                int b = op & 0x80 ? (op & 0x40 ? cel.skip : rd8(d, s)) : rd8(d, s++);
                if (x < cel.w) cel.px[y * cel.w + x++] = (u8)b;
            }
            if ((op & 0xC0) == 0x80) s++;
        }
    }
}

static std::unique_ptr<View> parse(const Game& g, const Bytes& d) {
    std::unique_ptr<View> v(new View);
    memcpy(v->pal, g.basePal, sizeof v->pal);
    size_t head = rd16(d, 0) + 2, loops = rd8(d, 2), loopSize = rd8(d, 12), celSize = rd8(d, 13);
    if (DWORD po = rd32(d, 8)) applyPalette(d, po, v->pal);
    for (int i = 0; i < 256; i++) {
        const u8* c = v->pal[i];
        v->clear[i] = g.sci32 && c[0] < 40 && c[1] > 200 && c[2] > 150 && c[2] < 230;
    }
    for (size_t ln = 0; ln < loops; ln++) {
        size_t lp = head + loopSize * ln;
        Loop loop;
        loop.mirror = false;
        if (rd8(d, lp) != 0xFF) {
            loop.mirror = rd8(d, lp + 1) != 0;
            loop.source = (int)rd8(d, lp);
            lp = head + loopSize * rd8(d, lp);
        }
        int cels = rd8(d, lp + 2);
        size_t first = rd32(d, lp + 12);
        for (int cn = 0; cn < cels; cn++) {
            Cel cel;
            readCel(d, first + celSize * cn, g.sci32, cel);
            loop.cels.push_back(std::move(cel));
        }
        v->loops.push_back(std::move(loop));
    }
    return v;
}

static bool openGame(Game& g, const char* folder) {
    char path[MAX_PATH];
    FILE* f;
    sprintf_s(path, "%s\\RESOURCE.MAP", folder);
    if (fopen_s(&f, path, "rb")) {
        logf("%s not found: cannot open %s", g.name, path);
        return false;
    }
    Bytes m(1 << 20);
    m.resize(fread(m.data(), 1, m.size(), f));
    fclose(f);
    sprintf_s(path, "%s\\RESOURCE.000", folder);
    if (fopen_s(&g.vol, path, "rb")) {
        logf("%s: cannot open %s", g.name, path);
        return false;
    }
    try {
        // Number, then the offset: 32 bits, or 24 bits counting words. QFG1 has long entries but short headers.
        bool wide = g.sci32 || &g == &g1;
        int step = wide ? 6 : 5;
        for (size_t p = 0; rd8(m, p) != 0xFF; p += 3)
            for (size_t q = rd16(m, p + 1), end = rd16(m, p + 4); q < end; q += step)
                g.index[(rd8(m, p) & 0x7F) << 16 | rd16(m, q)] =
                    wide ? rd32(m, q + 2) : (rd16(m, q + 2) | (DWORD)rd8(m, q + 4) << 16) << 1;
        applyPalette(read(g, PALETTE, 999), 0, g.basePal);
    } catch (const std::exception& e) {
        logf("%s: %s", g.name, e.what());
        return false;
    }
    return true;
}

// The hero has the same poses in QFG3 and QFG4, but QFG4 left him fewer colours, and its brown waistcoat became pink.
// So he is QFG3's wherever that game has the pose, in the blue trousers of QFG4 instead of green ones; and the poses that
// only QFG4 has get QFG3's brown back.
static bool heroOfQfg3(int number) {
    static const int views[] = {0, 1, 2, 4, 5, 6, 7, 11, 14, 15, 20, 31, 33, 35, 38, 40, 43, 140, 385};
    return (number >= 23 && number <= 28) || std::find(std::begin(views), std::end(views), number) != std::end(views);
}

static bool heroOfQfg4(int number) {
    static const int views[] = {5, 16, 17, 22, 47, 48, 49, 53, 54, 56};
    return std::find(std::begin(views), std::end(views), number) != std::end(views);
}

static void blueTrousers(View& v) {
    for (int i = 0; i < 256; i++) {
        u8* c = v.pal[i];
        if (c[1] < c[0] || c[0] * 5 <= c[2] * 6) continue;  // not green
        int g = c[1] * 21 / 20;
        c[0] = (u8)(g * 19 / 25), c[1] = (u8)min(g, 255), c[2] = (u8)min(g * 27 / 25, 255);
    }
}

static void brownWaistcoat(View& v) {
    for (int i = 0; i < 256; i++) {
        u8* c = v.pal[i];
        if (c[0] <= 140 || c[0] * 10 < c[1] * 17 || c[1] <= c[2] || c[2] * 5 <= c[0] * 2) continue;  // not that pink
        c[0] = (u8)(c[0] * 7 / 10), c[1] = (u8)(c[1] * 4 / 5), c[2] = (u8)(c[2] * 4 / 5);
    }
}

// What the paintings of a view's pictures are called (painted.cpp).
static void nameArt(View& v, int game, int number) {
    if (number > 4095) return;
    for (size_t l = 0; l < v.loops.size() && l < 64; l++)
        for (size_t c = 0; c < v.loops[l].cels.size() && c < 64; c++)
            v.loops[l].cels[c].art = game << 24 | number << 12 | (v.loops[l].source < 0 ? (int)l : v.loops[l].source) << 6 | (int)c;
}

static const View* getView(Game& g, int number) {
    auto it = g.views.find(number);
    if (it != g.views.end()) return it->second.get();
    std::unique_ptr<View>& v = g.views[number];
    try {
        v = parse(g, read(g, VIEW, number));
        if ((&g == &g3 || &g == &g3people) && heroOfQfg3(number)) blueTrousers(*v);
        if (&g == &g4 && heroOfQfg4(number)) brownWaistcoat(*v);
        if (&g == &g3 && number == 43)  // dying on the battle screen, whose floor is black as his boots are
            for (u8* c : v->pal)
                if (max(c[0], max(c[1], c[2])) < 48) c[0] = (u8)(38 + c[0] / 3), c[1] = (u8)(38 + c[1] / 3), c[2] = (u8)(44 + c[2] / 3);
        const int game = &g == &g4 ? 4 : &g == &g3 || &g == &g3people ? 3 : &g == &g1 ? 1 : 0;
        if (game) nameArt(*v, game, number);
    } catch (const std::exception& e) {
        logf("%s view %d: %s", g.name, number, e.what());
        v.reset();
    }
    return v.get();
}

bool open(const char* folder) { return openGame(g4, folder); }
const View* view(int number) { return getView(g4, number); }

// QFG2 VGA keeps all its pictures in one list. These are the walks used here; a view is made of runs of pictures.
struct Run { int view, loop, first, count; };
static const Run RUNS[] = {
    {189, 0, 3882, 6}, {189, 1, 3888, 8}, {189, 2, 3896, 6},  // Ugarte: front, left, back
    {203, 0, 4582, 5},                                        // Nawar
};

static bool readSprite(int number, int& w, int& h, std::vector<u16>& px) {
    u8 b[12];
    FILE* f = g_sprites2;
    static std::vector<long> starts;  // of the pictures passed so far
    if (!f || number < 0) return false;
    if (starts.empty()) {
        // "CLIB" and 3 bytes, then version, " Sprite File ", compression, id, number of the last picture
        fseek(f, 7 + 2 + 13, SEEK_SET);
        if (fread(b, 1, 7, f) != 7 || b[0] != 1) return false;
        starts.push_back(ftell(f));
    }
    int from = min(number, (int)starts.size() - 1);
    fseek(f, starts[from], SEEK_SET);
    for (int i = from;; i++) {
        if (i == (int)starts.size()) starts.push_back(ftell(f));
        if (fread(b, 1, 2, f) != 2) return false;
        int depth = b[0] | b[1] << 8;
        if (!depth) {
            if (i == number) return false;
            continue;
        }
        if (fread(b, 1, 8, f) != 8) return false;
        w = b[0] | b[1] << 8;
        h = b[2] | b[3] << 8;
        DWORD size = b[4] | b[5] << 8 | b[6] << 16 | (DWORD)b[7] << 24;
        if (i < number) {
            if (fseek(f, size, SEEK_CUR)) return false;
            continue;
        }
        if ((depth != 2 && depth != 4) || w > 1024 || h > 1024 || size > 4 << 20) return false;
        Bytes d(size);
        if (fread(d.data(), 1, size, f) != size) return false;
        px.clear();
        for (size_t p = 0; p < size && px.size() < (size_t)w * h;) {
            int c = (signed char)d[p++];
            if (c == -128) c = 0;
            int n = c < 0 ? 1 - c : c + 1;
            if (p + (c < 0 ? 1 : n) * depth > size) return false;
            for (int k = 0; k < n; k++) {
                size_t at = p + (c < 0 ? 0 : depth * k);  // 565, or blue, green, red and a byte that is not used
                px.push_back(depth == 2 ? (u16)rd16(d, at) : (u16)((d[at + 2] >> 3) << 11 | (d[at + 1] >> 2) << 5 | d[at] >> 3));
            }
            p += c < 0 ? depth : depth * n;
        }
        return px.size() == (size_t)w * h;
    }
}

static const View* view2(int number) {
    static std::map<int, std::unique_ptr<View>> views;
    auto it = views.find(number);
    if (it != views.end()) return it->second.get();
    std::unique_ptr<View> v(new View);
    memset(v->pal, 0, sizeof v->pal);
    memset(v->clear, 0, sizeof v->clear);
    std::map<u16, int> colours;  // 0 is transparent
    try {
        for (const Run& r : RUNS) {
            if (r.view != number) continue;
            Loop loop;
            loop.mirror = false;
            for (int i = 0; i < r.count; i++) {
                Cel cel;
                std::vector<u16> px;
                if (!readSprite(r.first + i, cel.w, cel.h, px)) throw std::runtime_error("picture not readable");
                cel.dx = cel.dy = 0;
                cel.skip = 0;
                for (u16 c : px) {
                    int k = 0;
                    if (c != 0xF81F) {
                        auto at = colours.find(c);
                        if (at == colours.end()) {
                            if (colours.size() >= 255) throw std::runtime_error("too many colours");
                            k = (int)colours.size() + 1;
                            colours[c] = k;
                            v->pal[k][0] = (u8)((c >> 11) * 255 / 31);
                            v->pal[k][1] = (u8)((c >> 5 & 63) * 255 / 63);
                            v->pal[k][2] = (u8)((c & 31) * 255 / 31);
                        } else k = at->second;
                    }
                    cel.px.push_back((u8)k);
                }
                loop.cels.push_back(std::move(cel));
            }
            v->loops.push_back(std::move(loop));
        }
        nameArt(*v, 2, number);
    } catch (const std::exception& e) {
        logf("Quest for Glory 2 view %d: %s", number, e.what());
        v.reset();
    }
    return (views[number] = std::move(v)).get();
}

bool picture2(int number, int& w, int& h, std::vector<unsigned short>& px) { return readSprite(number, w, h, px); }

// Keeps the largest connected shape of every picture, after wearing off what hangs on it by a pixel or two.
const View* cleanView(int game, int number) {
    static std::map<int, std::unique_ptr<View>> views;
    std::unique_ptr<View>& made = views[game << 16 | number];
    const View* from = viewOf(game, number);
    if (made || !from) return made.get();
    made.reset(new View(*from));
    for (Loop& loop : made->loops)
        for (Cel& c : loop.cels) {
            std::vector<int> part(c.w * c.h);  // 0 empty, -1 not seen yet, else which shape
            for (int i = 0; i < c.w * c.h; i++) part[i] = c.px[i] == c.skip || made->clear[c.px[i]] ? 0 : -1;
            auto around = [&](int i, auto each) {
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++) {
                        int x = i % c.w + dx, y = i / c.w + dy;
                        if ((dx || dy) && x >= 0 && y >= 0 && x < c.w && y < c.h && part[y * c.w + x]) each(y * c.w + x);
                    }
            };
            for (int round = 0; round < 3; round++) {
                std::vector<int> loose;
                for (int i = 0; i < c.w * c.h; i++) {
                    int n = 0;
                    if (part[i]) around(i, [&](int) { n++; });
                    if (part[i] && n < 4) loose.push_back(i);
                }
                for (int i : loose) part[i] = 0;
            }
            int shapes = 0, best = 0, size = 0;
            for (int i = 0; i < c.w * c.h; i++) {
                if (part[i] != -1) continue;
                std::vector<int> todo(1, i);
                part[i] = ++shapes;
                for (size_t k = 0; k < todo.size(); k++)
                    around(todo[k], [&](int j) { if (part[j] == -1) part[j] = shapes, todo.push_back(j); });
                if ((int)todo.size() > size) size = (int)todo.size(), best = shapes;
            }
            for (int i = 0; i < c.w * c.h; i++)
                if (part[i] != best) c.px[i] = c.skip;
            // Sparkles in front of the figure: lone yellow dots, which take the colour beside them.
            auto yellow = [&](int i) { const u8* p = made->pal[c.px[i]]; return p[0] > 170 && p[1] > 110 && p[2] + 60 < p[0]; };
            std::vector<unsigned char> was = c.px;
            for (int i = 0; i < c.w * c.h; i++) {
                if (part[i] != best || !yellow(i)) continue;
                int same = 0, other = -1;
                around(i, [&](int j) { if (part[j] == best) yellow(j) ? (void)same++ : (void)(other = j); });
                if (same <= 2 && other >= 0) was[i] = c.px[other];
            }
            c.px = was;
        }
    return made.get();
}

// The levitating hero seen from behind (QFG4 view 17), arms going out and up and back again. The pictures are put on
// sheets of one size with the head always in the same place, so that he does not jump about when they are turned.
// They will lie with the top to the right, so the head is replaced by one seen from the side which is upright then.
const View* swimView(double tilt) {
    static std::map<int, std::unique_ptr<View>> all;  // by tilt, in hundredths, painted or not
    int key = (int)(tilt * 100 + 0.5) * 2 + hdSprites;
    bool tried = all.count(key) != 0;
    std::unique_ptr<View>& made = all[key];
    enum { FROM = 2, FIRST = 1, LAST = 5, W = 80, H = 82, ABOVE = 16, HEAD = 7, BACK = 2 };  // ABOVE: room above the head for the arms
    if (tried) return made.get();
    // Painted, he does the breaststroke of Quest for Glory 5's own hero, seen from the side: files 5-<tilt>-0-<frame>.
    Loop stroke;
    stroke.mirror = false;
    for (int n = 0; n < STROKE; n++) {
        Cel c;
        c.w = W, c.h = H, c.dx = c.dy = 0, c.skip = 0;
        c.px.assign(W * H, 0);
        c.art = 5 << 24 | (int)(tilt * 57.2958 + 0.5) << 12 | n;
        if (painted(c)) stroke.cels.push_back(c);
    }
    if (stroke.cels.size() == STROKE) {
        made.reset(new View());
        memset(made->pal, 0, sizeof made->pal);
        memset(made->clear, 0, sizeof made->clear);
        made->loops.assign(1, stroke);
        return made.get();
    }
    const View *v = cleanView(4, 17), *side = view(5);
    if (!v || (int)v->loops.size() <= FROM || v->loops[FROM].cels.size() <= LAST || !side || side->loops[0].cels.empty()) return 0;
    const Cel& face = side->loops[0].cels[0];  // he stands facing right
    auto nearest = [&](const u8* want) {
        int best = 0, least = 1 << 30;
        for (int i = 0; i < 256; i++) {
            int d = 0;
            for (int k = 0; k < 3; k++) d += (v->pal[i][k] - want[k]) * (v->pal[i][k] - want[k]);
            if (d < least && !v->clear[i]) best = i, least = d;
        }
        return best;
    };
    Loop loop;
    loop.mirror = false;
    for (int n = FIRST; n <= LAST; n++) {
        const Cel& s = v->loops[FROM].cels[n];
        std::vector<int> xs;  // where the hair is
        int top = s.h;
        for (int i = 0; i < s.w * s.h && i / s.w < 40; i++) {
            const u8* p = v->pal[s.px[i]];
            bool brown = p[0] > 150 && p[1] > 100 && p[2] < 60, blond = p[0] > 235 && p[1] > 200 && p[2] < 150;
            if (s.px[i] == s.skip || !(brown || blond)) continue;  // not the hands, which are over his head at times
            xs.push_back(i % s.w);
            top = min(top, i / s.w);
        }
        if (xs.empty()) return 0;
        std::sort(xs.begin(), xs.end());
        int left = xs[xs.size() / 2];
        Cel c = s;
        c.w = W, c.h = H, c.dx = c.dy = 0;
        c.px.assign(W * H, (u8)c.skip);
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                int X = x - W / 2 + left, Y = y - ABOVE + top;
                if (X >= 0 && Y >= 0 && X < s.w && Y < s.h) c.px[y * W + x] = s.px[Y * s.w + X];
            }
        for (int y = ABOVE - 2; y < ABOVE + HEAD; y++)
            for (int x = W / 2 - 6; x < W / 2 + 7; x++) {
                const u8* p = v->pal[c.px[y * W + x]];
                if (p[0] > p[2] + 50) c.px[y * W + x] = (u8)c.skip;  // hair and skin, not the sleeves
            }
        // Pixels are 1.2 times as tall as wide, which turning swaps. Down in the face is to the right here, forwards is up.
        // If the body will be raised, the neck bends the other way, about the middle of its end.
        const double sine = sin(tilt), cosine = cos(tilt), middle = HEAD * 0.6;
        for (int y = ABOVE - 6; y < ABOVE + HEAD + 3; y++)
            for (int x = W / 2 - 9; x < W / 2 + 10; x++) {
                double ahead = (ABOVE + HEAD + 0.5 - y) * 1.2, down = x + 0.5 - (W / 2 - 5) - middle;
                int fx = BACK + (int)floor(ahead * cosine + down * sine), fy = (int)floor((down * cosine - ahead * sine + middle) / 1.2);
                if (fx < BACK || fx >= min(BACK + 14, face.w) || fy < 0 || fy >= HEAD) continue;
                int i = face.px[fy * face.w + fx];
                if (i != face.skip && !side->clear[i]) c.px[y * W + x] = (u8)nearest(side->pal[i]);
            }
        loop.cels.push_back(c);
    }
    for (int n = LAST - FIRST - 1; n > 0; n--) loop.cels.push_back(Cel(loop.cels[n]));
    made.reset(new View(*v));
    made->loops.assign(1, loop);
    return made.get();
}

bool openOther(int game, const char* folder) {
    if (game == 1) return openGame(g1, folder);
    if (game == 3) return openGame(g3people, folder);
    char path[MAX_PATH];
    sprintf_s(path, "%s\\Qfg2vga.001", folder);
    if (!fopen_s(&g_sprites2, path, "rb")) return true;
    logf("Quest for Glory 2 not found: cannot open %s", path);
    return false;
}

const View* viewOf(int game, int number) {
    return game == FOLK ? folkView(number) : game == 4 ? view(number) : game == 2 ? view2(number) : getView(game == 1 ? g1 : g3people, number);
}

}  // namespace qfg4

namespace qfg3 {

bool open(const char* folder) { return qfg4::g3.vol || qfg4::openGame(qfg4::g3, folder); }
const qfg4::View* view(int number) { return qfg4::getView(qfg4::g3, number); }

bool picture(int number, qfg4::View& out) {
    using namespace qfg4;
    try {
        Bytes d = read(g3, PIC, number);
        Cel cel;
        readCel(d, rd32(d, 32), false, cel);
        applyPalette(read(g3, PALETTE, 999), 0, g3.basePal);
        if (DWORD po = rd32(d, 28)) applyPalette(d, po, g3.basePal);
        memcpy(out.pal, g3.basePal, sizeof out.pal);
        out.loops.assign(1, Loop());
        out.loops[0].cels.push_back(std::move(cel));
        g3.views.clear();  // views without a palette of their own take the picture's
        return true;
    } catch (const std::exception& e) {
        logf("Quest for Glory 3 picture %d: %s", number, e.what());
        return false;
    }
}

}  // namespace qfg3
