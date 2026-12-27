// Choosing a character as in Quest for Glory 3: three doorways with a hero in each, and then a page with his numbers.
// The game's own page is there all the time, unseen: ours shows its numbers and passes the clicks on to its buttons.
#include "shared.h"
#include "qfg4.h"

typedef unsigned char u8;
typedef unsigned short u16;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

// In the game's state object the open panel; in the page for new characters its rectangle and the class.
enum { H = 480, PANEL = 0xA0, ENG_ROOM = 0xBC, PAGE = 0x508F10, QUESTION = 0x50DA60, PAGE_RECT = 0x2C, PAGE_CLASS = 0x11C };
// Its numbers are controls of their own; the field for the name; which of the fourteen can be changed by the arrows.
enum { PAGE_POINTS = 0x68, PAGE_STATS = 0x80, PAGE_HEALTH = 0xB8, PAGE_NAME = 0x24, PAGE_CHOSEN = 0x118, NUMBER = 0x3C, NAME = 0xB0 };
enum { PIC_W = 856, HEROES = 3, FEET = 352 };
static const int g_doors[HEROES] = {198, 424, 652};  // the middle of each, in the picture
// On the game's page, in its 640 columns: the arrows beside the name of the class, and two of the buttons.
static const POINT g_next = {213, 302}, g_before = {123, 302}, g_import = {168, 383}, g_cancel = {324, 383};

enum Stage { CLOSED, DOORS, TURNING, SHEET };
static Stage g_stage;
static bool g_on;
static char g_file[MAX_PATH], g_sheetFile[MAX_PATH], g_buttonFile[MAX_PATH], g_folder[MAX_PATH];
static std::vector<u16> g_pic, g_dim, g_sheet;   // as the screen shows it, bright and dark; the page
static std::vector<DWORD> g_buttons;             // made by tools\buttons.py
static qfg4::View g_heroes;
static int g_hover = -1, g_cel[HEROES], g_wanted;
static DWORD g_moved, g_pressed;
static int g_pushed = -1;                        // the doorway or button the mouse went down on
static bool g_down;                              // the button was pressed here
enum { IMPORT = HEROES, BACK, CHOICES };
enum { CELL_W = 176, CELL_H = 40, BUTTONS = 13, FOR_POINTS = BUTTONS - 1 };

static void* page() {
    void *s = *(void**)0x567394, *e = *(void**)0x5665B8;
    void* p = s && e && !at<void*>(e, ENG_ROOM) ? at<void*>(s, PANEL) : 0;
    return p && at<DWORD>(p, 0) == PAGE ? p : 0;
}

// Which of the three stands for the class on the page. A paladin, who can only be imported, is class 3.
static int heroOf(void* p) {
    int c = at<int>(p, PAGE_CLASS);
    return c >= 0 && c < HEROES ? c : 0;
}

static u16 pack(int r, int g, int b) { return (u16)((min(r, 255) >> 3) << 11 | (min(g, 255) >> 2) << 5 | min(b, 255) >> 3); }

static bool load() {
    int w, h;
    std::vector<DWORD> px;
    if (!loadPicture(g_file, w, h, px) || w != PIC_W || h != H) {
        logf("choosing a character: %s is missing or has the wrong size", g_file);
        return false;
    }
    // Rows of buttons, in the order of their numbers; at rest, under the mouse, pressed.
    if (!loadPicture(g_buttonFile, w, h, g_buttons) || w != CELL_W * 3 || h != CELL_H * BUTTONS) {
        logf("choosing a character: %s is missing or has the wrong size", g_buttonFile);
        return false;
    }
    w = PIC_W;
    int tw, th;
    std::vector<DWORD> tablet;
    if (g_w >= PIC_W && (!loadPicture(g_sheetFile, tw, th, tablet) || tw != PIC_W || th != H)) {
        logf("choosing a character: %s is missing or has the wrong size", g_sheetFile);
        tablet.clear();
    }
    qfg4::View pic;
    if (!qfg3::open(g_folder) || !qfg3::picture(140, pic)) return false;
    const qfg4::View* v = qfg3::view(140);  // in the colours of that picture
    if (!v || v->loops.size() < HEROES) return false;
    g_heroes = *v;
    static const int dither[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    g_pic.resize(g_w * H), g_dim.resize(g_w * H);
    if (!tablet.empty()) g_sheet.resize(g_w * H);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < g_w; x++) {
            int sx = x - (g_w - PIC_W) / 2, t = dither[y & 3][x & 3];
            if (sx < 0) sx = -1 - sx;  // a wider screen sees the sides mirrored
            if (sx >= PIC_W) sx = 2 * PIC_W - 1 - sx;
            const u8* s = (const u8*)&px[y * w + sx];
            g_pic[y * g_w + x] = pack(s[2] + t / 2, s[1] + t / 4, s[0] + t / 2);
            g_dim[y * g_w + x] = pack(s[2] * 2 / 5 + t / 2, s[1] * 2 / 5 + t / 4, s[0] * 2 / 5 + t / 2);
            if (tablet.empty()) continue;
            s = (const u8*)&tablet[y * w + sx];
            g_sheet[y * g_w + x] = pack(s[2] + t / 2, s[1] + t / 4, s[0] + t / 2);
        }
    return true;
}

// Heroes in the order of the game's classes: fighter, wizard, thief; the loops have the wizard first.
static const qfg4::Loop& poses(int hero) {
    static const int loops[HEROES] = {1, 0, 2};
    return g_heroes.loops[loops[hero]];
}

// How many frames of a hero's movement are shown. The wizard's last one is left out (the user's wish): his spell
// ends with the ball of light fading between his hands.
static int cels(int hero) {
    return (int)poses(hero).cels.size() - (hero == 1 ? 1 : 0);
}

// A hero whose feet are at `feet`: many of the pictures have empty rows below them, more in some than in others.
struct Figure {
    const qfg4::Loop& l;
    const qfg4::Cel& c;
    double sx, sy;
    int w, h, left, top;  // h: down to the soles
    Figure(int hero, int n, int x, int feet, double sx, double sy)
        : l(poses(hero)), c(l.cels[min(n, cels(hero) - 1)]), sx(sx), sy(sy) {
        int rows = c.h;
        while (rows > 1 && !row(rows - 1)) rows--;
        w = (int)(c.w * sx), h = (int)(rows * sy), left = x + (int)((c.dx - c.w / 2) * sx), top = feet - h;
    }
    bool row(int y) const {
        for (int x = 0; x < c.w; x++) {
            int p = c.px[y * c.w + x];
            if (p != c.skip && !g_heroes.clear[p]) return true;
        }
        return false;
    }
    int at(int i, int j) const {  // colour of a pixel on the screen, or -1
        if (i < 0 || j < 0 || i >= w || j >= h) return -1;
        int cx = min(c.w - 1, (int)(i / sx)), p = c.px[min(c.h - 1, (int)(j / sy)) * c.w + (l.mirror ? c.w - 1 - cx : cx)];
        return p == c.skip || g_heroes.clear[p] ? -1 : p;
    }
};

// The wizard's spell once his hands have come to rest: the ball of light between them swells and is gone (the user's
// wish). Up to there it is in his pictures (tools\hero\spellball.py); this goes on from the last of them, at the same
// point: 12.4 sprite pixels from his left, 18.9 from the top of that frame.
enum { BURST = 9 };
static int g_burst;  // steps since then
static void drawBurst(u16* out, const Figure& f) {
    if (&f.l != &poses(1) || &f.c != &f.l.cels[cels(1) - 1] || g_burst >= BURST) return;
    double t = g_burst / (double)(BURST - 1), rad = (4.6 + 8.5 * t) * f.sx, op = 0.95 * pow(1 - t, 0.8);
    double cx = f.left + (f.l.mirror ? f.c.w - 12.4 : 12.4) * f.sx, cy = f.top + 18.9 * f.sy;
    for (int y = max(0, (int)(cy - rad * 4.5)); y < min((int)H, (int)(cy + rad * 4.5) + 1); y++)
        for (int x = max(0, (int)(cx - rad * 4.5)); x < min(g_w, (int)(cx + rad * 4.5) + 1); x++) {
            double dx = x - cx, dy = y - cy, d = sqrt(dx * dx + dy * dy) / rad;
            double ball = exp(-pow(d / 0.8, 2.4)), ring = exp(-(d - 0.8) * (d - 0.8) / 0.07), halo = exp(-d * d / 3.6) * 0.9 * op;
            double ex = dx + rad * 0.25, ey = dy + rad * 0.3, core = exp(-(ex * ex + ey * ey) / (rad * rad * 0.2)) * (1 - t);
            double k = min(1.0, (ball * (1 - t) + ring * t) * op + core * op * 0.5);
            static const double blue[3] = {70, 150, 255}, white[3] = {235, 250, 255}, glow[3] = {40, 110, 255};
            u16& o = out[y * g_w + x];
            int c[3] = {(o >> 11) * 255 / 31, (o >> 5 & 63) * 255 / 63, (o & 31) * 255 / 31};
            for (int i = 0; i < 3; i++) {
                double col = blue[i] * (1 - core * 0.85) + white[i] * core * 0.85;
                c[i] = (int)min(255.0, c[i] * (1 - k) + col * k + halo * glow[i] * (1 - k));
            }
            o = pack(c[0], c[1], c[2]);
        }
}

static void drawHero(u16* out, const Figure& f) {
    struct Always { bool was = qfg4::hdSprites; Always() { qfg4::hdSprites = true; } ~Always() { qfg4::hdSprites = was; } } always;  // so large, the sprites have no eyes
    if (qfg4::painted(f.c)) {
        const double mx = qfg4::MARGIN * f.sx, my = qfg4::MARGIN * f.sy;
        RECT r = {max(0, (int)floor(f.left - mx)), max(0, (int)floor(f.top - my)), min(g_w, (int)(f.left + f.w + mx) + 1),
                  min((int)H, (int)(f.top + f.c.h * f.sy + my) + 1)};
        qfg4::draw(qfg4::Painting(f.c, f.l.mirror, f.left, f.top, f.sx, f.sy), out, g_w, r, 0, 0);
        drawBurst(out, f);
        return;
    }
    for (int j = max(0, -f.top); j < f.h && f.top + j < H; j++)
        for (int i = max(0, -f.left); i < f.w && f.left + i < g_w; i++) {
            int p = f.at(i, j);
            if (p >= 0) out[(f.top + j) * g_w + f.left + i] = pack(g_heroes.pal[p][0], g_heroes.pal[p][1], g_heroes.pal[p][2]);
        }
}

// His own outline laid on the floor, away from the light: back and to the right, as the columns throw theirs. Soft at the
// edge, and paler towards the head. `back`: where the floor ends.
static void drawShadow(u16* out, const Figure& f, int back) {
    const double FLAT = 0.27, SLANT = 0.62;
    int feet = f.top + f.h;
    for (int y = max(back, feet - (int)(f.h * FLAT)); y < feet + 4 && y < H; y++)
        for (int x = max(0, f.left - 8); x < min(g_w, f.left + f.w + (int)(f.h * FLAT * SLANT) + 8); x++) {
            int n = 0;
            for (int b = -1; b <= 1; b++)
                for (int a = -2; a <= 2; a++) {
                    double up = feet + 1 - y + b * 0.8;
                    n += f.at((int)(x + a - f.left - up * SLANT), f.h - 1 - (int)max(0.0, up / FLAT)) >= 0;
                }
            if (!n) continue;
            double dark = 0.72 * n / 15 * (1 - 0.35 * max(0, feet - y) / (f.h * FLAT));
            u16& p = out[y * g_w + x];
            p = pack((int)(((p >> 11) << 3) * (1 - dark)), (int)(((p >> 5 & 63) << 2) * (1 - dark)), (int)(((p & 31) << 3) * (1 - dark * 0.85)));
        }
}

enum { REST, LIT, PRESSED };

// Around the middle x, y of the picture.
static void drawButton(u16* out, int which, int state, int x, int y) {
    int left = x + (g_w - PIC_W) / 2 - CELL_W / 2, top = y - CELL_H / 2;
    for (int j = max(0, -top); j < CELL_H && top + j < H; j++)
        for (int i = max(0, -left); i < CELL_W && left + i < g_w; i++) {
            const u8* s = (const u8*)&g_buttons[(which * CELL_H + j) * CELL_W * 3 + state * CELL_W + i];
            int a = s[3];
            if (!a) continue;
            u16& p = out[(top + j) * g_w + left + i];
            int c[3] = {(p >> 11) << 3, (p >> 5 & 63) << 2, (p & 31) << 3};
            for (int k = 0; k < 3; k++) c[k] += (s[2 - k] - c[k]) * a / 255;
            p = pack(c[0], c[1], c[2]);
        }
}

static const char* const g_names[CHOICES] = {"Fighter", "Wizard", "Thief", "Import a Hero", "Main Menu"};

static RECT signPlace(int i) {  // in the picture
    int x = i < HEROES ? g_doors[i] : PIC_W / 2 + (i == IMPORT ? -88 : 88), y = i < HEROES ? 386 : 448;
    int w = i < HEROES ? 128 : 164, h = i < HEROES ? 34 : 30;
    RECT r = {x - w / 2, y - h / 2, x + w / 2, y + h / 2};
    return r;
}

// ---- the page with the numbers -------------------------------------------------------------
enum Align { LEFT_, MIDDLE, RIGHT_ };

static void write(u16* out, const char* t, int x, int middle, Align align, int size, DWORD rgb) {
    enum { W = 560, HIGH = 40 };
    static DWORD* px;
    static HDC dc;
    static HFONT fonts[40];
    if (!dc) {
        BITMAPINFO bi = {{sizeof(BITMAPINFOHEADER), W, -HIGH, 1, 32, BI_RGB}};
        dc = CreateCompatibleDC(0);
        HBITMAP bmp = CreateDIBSection(0, &bi, DIB_RGB_COLORS, (void**)&px, 0, 0);
        if (bmp) SelectObject(dc, bmp);
        SetBkMode(dc, TRANSPARENT);
        SetTextColor(dc, 0xFFFFFF);
    }
    if (!px) return;
    if (!fonts[size]) fonts[size] = CreateFontA(-size, 0, 0, 0, FW_BOLD, 0, 0, 0, ANSI_CHARSET, 0, 0, ANTIALIASED_QUALITY, 0, "Georgia");
    SelectObject(dc, fonts[size]);
    SIZE s;
    GetTextExtentPoint32A(dc, t, (int)strlen(t), &s);
    int w = min((int)s.cx + 2, (int)W), h = min((int)s.cy, (int)HIGH);
    memset(px, 0, W * HIGH * 4);
    TextOutA(dc, 0, 0, t, (int)strlen(t));
    GdiFlush();
    int left = x + (g_w - PIC_W) / 2 - (align == MIDDLE ? w / 2 : align == RIGHT_ ? w : 0), top = middle - h / 2;
    for (int j = 0; j < h; j++)
        for (int i = 0; i < w; i++) {
            int a = px[j * W + i] & 255;
            if (!a || left + i < 0 || left + i >= g_w || top + j < 0 || top + j >= H) continue;
            u16& p = out[(top + j) * g_w + left + i];
            int c[3] = {(p >> 11) << 3, (p >> 5 & 63) << 2, (p & 31) << 3};
            for (int k = 0; k < 3; k++) c[k] += ((int)(rgb >> (16 - 8 * k) & 255) - c[k]) * a / 255;
            p = pack(c[0], c[1], c[2]);
        }
}

// Behind the number that is chosen, or under the mouse: a strip of stone set into the tablet.
static void strip(u16* out, RECT r, bool chosen) {
    OffsetRect(&r, (g_w - PIC_W) / 2, 0);
    for (int y = max(0L, r.top); y < min((LONG)H, r.bottom); y++)
        for (int x = max(0L, r.left); x < min((LONG)g_w, r.right); x++) {
            bool upper = x == r.left || y == r.top, lower = x == r.right - 1 || y == r.bottom - 1;
            int l = 100 - 12 * (x - r.left) / (r.right - r.left);
            out[y * g_w + x] = !chosen ? pack(238, 220, 180) : upper ? pack(140, 92, 44) : lower ? pack(255, 244, 206)
                                                             : pack(230 * l / 100, 198 * l / 100, 138 * l / 100);
        }
}

// Where to click here, and where the game's page has the same thing.
struct Control { RECT r; POINT game; const char* text; };
enum { STATS = 14, LESS = STATS, MORE, EARLIER, LATER, PLAY, IMPORT_, BACK_, CONTROLS };
static const char* const g_stats[STATS] = {"Strength", "Intelligence", "Agility", "Vitality", "Luck", "Magic", "Swimming",
                                           "Offense", "Defense", "Climbing", "Acrobatics", "Throwing", "Stealth", "Lock Picking"};
enum { ROW = 41, FIRST = 106 };

static Control control(int i) {
    if (i < STATS) {
        int x = i < 7 ? 32 : 558, y = FIRST + i % 7 * ROW;
        Control c = {{x, y - 17, x + 276, y + 17}, {i < 7 ? 335 : 424, 134 + i % 7 * 28}, g_stats[i]};
        return c;
    }
    static const Control rest[] = {
        {{338, 394, 370, 420}, {379, 253}, "-"},      {{498, 394, 530, 420}, {379, 182}, "+"},
        {{341, 80, 369, 110}, g_before, "<"},         {{495, 80, 523, 110}, g_next, ">"},
        {{372, 422, 496, 452}, {480, 383}, "Play"},   {{338, 453, 432, 479}, g_import, "Import"},
        {{436, 453, 530, 479}, g_cancel, "Back"},
    };
    return rest[i - STATS];
}

static int g_over = -1, g_held = -1;
static std::vector<u16> g_lastPage;  // as it was drawn last

static int controlAt(int x, int y) {
    POINT p = {x - (g_w - PIC_W) / 2, y};
    for (int i = 0; i < CONTROLS; i++) {
        RECT r = control(i).r;
        if (PtInRect(&r, p)) return i;
    }
    return -1;
}

static int number(void* p, int off) {
    void* c = at<void*>(p, off);
    return c ? at<int>(c, NUMBER) : 0;
}

static void drawPage(u16* out, void* p) {
    enum { INK = 0x3A2212, PALE = 0x9A8468, GOLD = 0xFFE28C, RED = 0xB0160E };
    char t[80];
    memcpy(out, g_sheet.data(), g_w * H * 2);
    int off = (g_w - PIC_W) / 2, hero = heroOf(p), chosen = at<int>(p, PAGE_CHOSEN);
    Figure f(hero, g_cel[hero], 428 + off, 374, 2.25, 2.7);
    drawShadow(out, f, 324);
    drawHero(out, f);
    void* field = at<void*>(p, PAGE_NAME);
    char name[40] = "";
    if (field) strncpy_s(name, (const char*)field + NAME, _TRUNCATE);
    sprintf_s(t, "Name:  %s%s", name, GetTickCount() / 500 % 2 ? "|" : "");
    write(out, t, 186, 25, LEFT_, 22, INK);
    write(out, at<int>(p, PAGE_CLASS) > 2 ? "Paladin" : g_names[hero], 432, 95, MIDDLE, 20, INK);
    for (int i = 0; i < STATS; i++) {
        Control c = control(i);
        int n = number(p, PAGE_STATS + 4 * i);
        if (i == chosen || i == g_over) strip(out, c.r, i == chosen);
        DWORD ink = i == chosen ? RED : n ? INK : PALE;
        int middle = (c.r.top + c.r.bottom) / 2;
        write(out, c.text, c.r.left + 14, middle, LEFT_, 21, ink);
        sprintf_s(t, "%d", n);
        write(out, t, c.r.right - 14, middle, RIGHT_, 21, ink);
    }
    static const struct { const char* name; int x, y; DWORD rgb; } sums[] = {
        {"Health", 32, 418, 0xA01810}, {"Stamina", 32, 452, 0x1E6A24}, {"Mana", 558, 418, 0x24389C}, {"Honor", 558, 452, 0x8A5A08}};
    for (int i = 0; i < 4; i++) {
        write(out, sums[i].name, sums[i].x + 14, sums[i].y, LEFT_, 21, INK);
        sprintf_s(t, "%d", number(p, PAGE_HEALTH + 4 * i));
        write(out, t, sums[i].x + 262, sums[i].y, RIGHT_, 21, sums[i].rgb);
    }
    drawButton(out, FOR_POINTS, REST, 434, 407);
    sprintf_s(t, "%d points", number(p, PAGE_POINTS));
    write(out, t, 434, 407, MIDDLE, 16, GOLD);
    for (int i = STATS; i < CONTROLS; i++) {
        RECT r = control(i).r;
        int state = i == g_held && i == g_over ? PRESSED : i == g_held || (g_held < 0 && i == g_over) ? LIT : REST;
        drawButton(out, CHOICES + i - STATS, state, (r.left + r.right) / 2, (r.top + r.bottom) / 2);
    }
}

static void backToDoors() {
    g_stage = DOORS;
    g_hover = -1, g_wanted = -1;
}

static void pageMouse(UINT m, int x, int y) {
    g_over = controlAt(x, y);
    if (m == WM_LBUTTONDBLCLK) m = WM_LBUTTONDOWN;
    if (m == WM_LBUTTONDOWN) {
        g_held = g_over;
        if (g_held < 0 || g_held == BACK_) return;
        POINT to = control(g_held).game;
        gameMouse(WM_MOUSEMOVE, to.x, to.y);
        gameMouse(WM_LBUTTONDOWN, to.x, to.y);
    } else if (m == WM_LBUTTONUP && g_held >= 0) {
        int was = g_held;
        g_held = -1;
        if (was == BACK_) {
            if (g_over == BACK_) backToDoors();
            return;
        }
        POINT to = control(was).game;
        if (g_over != was) to.x = 320, to.y = 110;  // let go beside it: nothing is pressed
        gameMouse(WM_MOUSEMOVE, to.x, to.y);
        gameMouse(WM_LBUTTONUP, to.x, to.y);
    }
}

static int choiceAt(int x, int y) {
    x -= (g_w - PIC_W) / 2;
    for (int i = 0; i < CHOICES; i++) {
        RECT r = signPlace(i);
        POINT p = {x, y};
        if (PtInRect(&r, p)) return i;
        int door = x - g_doors[i % HEROES];
        if (i < HEROES && y >= 130 && y < r.bottom && abs(door) < 72) return i;
    }
    return -1;
}

static void press(POINT p) {
    gameMouse(WM_MOUSEMOVE, p.x, p.y);
    gameMouse(WM_LBUTTONDOWN, p.x, p.y);
    g_pressed = GetTickCount();
    g_down = true;
}

static POINT g_button;

static void choose(int i) {
    if (i < 0 || g_stage != DOORS) return;
    g_wanted = i;
    g_stage = TURNING;
    g_pressed = 0, g_down = false;
    logf("character: %s", g_names[i]);
}

// While the doors are still shown the game's page is turned to the class that was chosen, or its button pressed.
static void turn(void* p) {
    DWORD now = GetTickCount();
    if (g_down) {
        if (now - g_pressed < 80) return;
        gameMouse(WM_LBUTTONUP, g_button.x, g_button.y);
        g_down = false, g_pressed = now;
        return;
    }
    if (g_wanted >= HEROES) {
        if (g_pressed) {  // done; the page goes, or something is opened over it
            if (now - g_pressed > 150) g_stage = SHEET;
            return;
        }
        g_button = g_wanted == IMPORT ? g_import : g_cancel;
        return press(g_button);
    }
    int by = at<int>(p, PAGE_CLASS) >= HEROES ? 1 : (g_wanted - at<int>(p, PAGE_CLASS) + HEROES) % HEROES;
    bool still = g_cel[g_wanted] + 1 < cels(g_wanted);  // his movement is seen to the end
    if (!by) {
        if (!still && now - g_pressed > 150) g_stage = SHEET;
    } else if (now - g_pressed > 150) press(g_button = by == 1 ? g_next : g_before);
}

// The game may ask something over its page, for example whether to begin with points left.
static void* question() {
    void *s = *(void**)0x567394, *e = *(void**)0x5665B8;
    void* p = g_stage == SHEET && !g_lastPage.empty() && s && e && !at<void*>(e, ENG_ROOM) ? at<void*>(s, PANEL) : 0;
    return p && at<DWORD>(p, 0) == QUESTION ? p : 0;
}

bool chooserWanted() { return g_on && page(); }

// Called once per game frame.
bool chooserShown() {
    if (!g_on) return false;
    void* p = page();
    if (!p) {
        // Importing opens a panel over the page, which is there again afterwards; anything else ends it.
        void *s = *(void**)0x567394, *top = s ? at<void*>(s, PANEL) : 0;
        static DWORD told;
        if (top && g_stage != CLOSED && told != at<DWORD>(top, 0)) logf("character: panel %lx", told = at<DWORD>(top, 0));
        if (!top || (g_stage != CLOSED && g_wanted == BACK)) g_stage = CLOSED;
        return question() != 0;
    }
    if (g_stage == CLOSED) {
        if (g_pic.empty() && !load()) return g_on = false;
        g_stage = DOORS;
        g_hover = -1, g_wanted = -1;
        memset(g_cel, 0, sizeof g_cel);
    }
    if (g_stage == TURNING) turn(p);
    static const DWORD pace = getenv("QFG5_CHOOSERPACE") ? atoi(getenv("QFG5_CHOOSERPACE")) : 90;  // slower for tests, to see each step
    if (GetTickCount() - g_moved > pace) {  // whom the mouse is on shows what he can do; the others go back to rest
        g_moved = GetTickCount();
        int who = g_stage == DOORS ? g_hover : g_stage == TURNING ? g_wanted : heroOf(p);
        // As in QFG3: the fighter and the wizard are heard as they begin, the wizard's flame and the thief's blade when they are done.
        static const int begins[HEROES] = {HERO_FIGHTER, HERO_WIZARD, 0}, ends[HEROES] = {0, HERO_FLAME, HERO_THIEF};
        static int heard = -1;
        bool hero = who >= 0 && who < HEROES;
        if (who != heard && hero && begins[who]) playSound3(begins[who]);
        heard = who;
        g_burst = who == 1 && g_cel[1] == cels(1) - 1 ? min(g_burst + 1, (int)BURST) : 0;
        if (hero && ends[who] && g_cel[who] + 2 == cels(who)) playSound3(ends[who]);
        for (int i = 0; i < HEROES; i++) {
            if (i == who) g_cel[i] = min(g_cel[i] + 1, cels(i) - 1);
            else if (g_cel[i]) g_cel[i]--;
        }
    }
    return true;
}

void chooserDraw(WORD* px) {
    void* p = page();
    if (!p) {
        if (!(p = question())) return;
        RECT q = at<RECT>(p, PAGE_RECT);
        OffsetRect(&q, sideWidth(), 0);
        // Once it is answered the game clears the screen and loads for some seconds: then the page is shown without a hole.
        int seen = 0, all = 0;  // a mouse pointer may be left
        for (int y = max(0L, q.top); y < min((LONG)H, q.bottom); y++)
            for (int x = max(0L, q.left); x < min((LONG)g_w, q.right); x++) all++, seen += (px[y * g_w + x] & 0xE71C) != 0;
        bool gone = seen < all / 20;
        for (int y = 0; y < H; y++)
            for (int x = 0; x < g_w; x++)
                if (gone || y < q.top || y >= q.bottom || x < q.left || x >= q.right) px[y * g_w + x] = g_lastPage[y * g_w + x];
        return;
    }
    if (g_stage != SHEET) {
        memcpy(px, g_pic.data(), g_w * H * 2);
        int off = (g_w - PIC_W) / 2, lit = g_stage == DOORS ? g_hover : g_wanted;
        for (int i = 0; i < HEROES; i++) {
            Figure f(i, g_cel[i], g_doors[i] + off, FEET, 2.25, 2.7);
            drawShadow(px, f, 290);
            drawHero(px, f);
        }
        for (int i = 0; i < CHOICES; i++) {
            RECT r = signPlace(i);
            drawButton(px, i, i != lit ? REST : g_stage == TURNING || g_pushed == i ? PRESSED : LIT, (r.left + r.right) / 2, (r.top + r.bottom) / 2);
        }
        return;
    }
    if (!g_sheet.empty()) {
        drawPage(px, p);
        g_lastPage.assign(px, px + g_w * H);
        return;
    }
    // A screen that is not wide enough for our page: the game's, on the dark picture.
    RECT r = at<RECT>(p, PAGE_RECT);
    OffsetRect(&r, sideWidth(), 0);
    for (int y = 0; y < H; y++)
        for (int x = 0; x < g_w; x++)
            if (y < r.top || y >= r.bottom || x < r.left || x >= r.right) px[y * g_w + x] = g_dim[y * g_w + x];
    // In the page's frame, the hero in his doorway instead of the game's model.
    enum { LEFT = 48, TOP = 52, WIDE = 80, HIGH = 155 };
    int hero = heroOf(p), door = g_doors[hero] + (g_w - PIC_W) / 2 - WIDE / 2;
    static std::vector<u16> box;
    box.assign(g_w * H, 0);
    for (int y = 0; y < HIGH; y++)
        for (int x = 0; x < WIDE; x++) box[(r.top + TOP + y) * g_w + r.left + LEFT + x] = g_pic[(FEET + 14 - HIGH + y) * g_w + door + x];
    Figure f(hero, g_cel[hero], r.left + LEFT + WIDE / 2, r.top + TOP + HIGH - 8, 1.25, 1.5);
    drawShadow(box.data(), f, r.top + TOP);
    drawHero(box.data(), f);
    for (int y = r.top + TOP; y < r.top + TOP + HIGH; y++) memcpy(px + y * g_w + r.left + LEFT, &box[y * g_w + r.left + LEFT], WIDE * 2);
}

// True if the game should not see it. x and y in the wide picture.
bool chooserMouse(UINT m, int x, int y) {
    if (g_stage == CLOSED || !page()) return false;
    if (g_stage == SHEET && !g_sheet.empty()) {
        pageMouse(m, x, y);
        return true;
    }
    if (g_stage == SHEET) {
        static bool taken;
        bool on = abs(x - sideWidth() - g_cancel.x) < 42 && abs(y - g_cancel.y) < 13;
        if ((m == WM_LBUTTONDOWN || m == WM_LBUTTONDBLCLK) && on) return taken = true;
        if (m != WM_LBUTTONUP || !taken) return false;
        taken = false;
        if (on) backToDoors();
        return true;
    }
    if (g_stage == DOORS) {
        g_hover = choiceAt(x, y);
        if (m == WM_LBUTTONDOWN || m == WM_LBUTTONDBLCLK) g_pushed = g_hover;
        if (m == WM_LBUTTONUP) {
            if (g_pushed == g_hover) choose(g_hover);
            g_pushed = -1;
        }
    }
    return true;
}

bool chooserKey(UINT m, WPARAM key) {
    if (g_stage == CLOSED || !page()) return false;
    if (g_stage == SHEET) {
        if (m != WM_KEYDOWN || key != VK_ESCAPE) return false;
        backToDoors();
        return true;
    }
    if (m == WM_KEYDOWN && g_stage == DOORS) {
        if (key == VK_ESCAPE) choose(BACK);
        else if (key == VK_RETURN) choose(g_hover);
        else if (key >= '1' && key < '1' + HEROES) choose((int)key - '1');
        else if (key == VK_RIGHT) g_hover = (g_hover + 1) % HEROES;
        else if (key == VK_LEFT) g_hover = (max(g_hover, 0) + HEROES - 1) % HEROES;
    }
    return true;
}

void installChooser(const char* dir, const char* ini) {
    sprintf_s(g_file, "%s\\chooser.png", dir);
    sprintf_s(g_sheetFile, "%s\\sheet.png", dir);
    sprintf_s(g_buttonFile, "%s\\buttons.png", dir);
    GetPrivateProfileStringA("battle", "QFG3Folder", "", g_folder, MAX_PATH, ini);
    g_on = g_folder[0] && GetPrivateProfileIntA("chooser", "Enabled", 1, ini) != 0;
}
