// The icon bar of Quest for Glory 3 and 4: drops down when the mouse touches the top of the screen.
// Quest for Glory 5 knows two cursors (hand and eye) and has a key for every panel; the icons use those.
#include "shared.h"
#include "qfg4.h"

typedef unsigned char u8;
typedef unsigned short u16;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

// In the game's state object: which cursor is chosen, the one shown over a room (0 elsewhere), the open panel.
enum { H = 480, TOUCH = 3, CURSOR = 0x70, ROOM_CURSOR = 0x78, PANEL = 0xA0, EYE = 0, HAND = 1 };
static void* state() { return *(void**)0x567394; }

enum What { SELECT, KEY, PACE };
struct Icon { int view, loop; What what; int arg; };
static const Icon g_icons[] = {
    {930, 0, SELECT, HAND},  // walk; the hand walks, uses and talks, whichever fits what is clicked
    {930, 1, SELECT, EYE},
    {930, 2, SELECT, HAND},
    {930, 3, SELECT, HAND},
    {931, 1, PACE, 0},       // opens the choice of walk, run and sneak
    {930, 5, KEY, 'I'},
    {930, 11, KEY, 'S'},     // spells
    {931, 5, KEY, 'C'},      // the hero
    {930, 10, KEY, VK_ESCAPE},
};
enum { COUNT = sizeof g_icons / sizeof *g_icons, MOVES = 4, SPELLS = 6 };

static bool g_on, g_down, g_spells;

// The choice under the sneak icon, in the order of PACE_WALK, PACE_RUN, PACE_SNEAK.
static const char* const g_paces[] = {"Walk", "Run", "Sneak"};
enum { PACES = 3, MENU_W = 96, ROW = 28, EDGE = 4, MENU_H = PACES * ROW + 2 * EDGE, SLACK = 6 };
static bool g_menu;
static int g_menuHover = -1;
static int g_held;  // key pressed for the player; the game only notices one that stays down for a frame
static DWORD g_heldSince;
static int g_style, g_hover = -1, g_picked = 0, g_left, g_height, g_x[COUNT + 1];

// Style 1: one picture of the whole bar, topbar.png beside this DLL, made by tools\barsheet.py.
enum { ROMAN = 1, CAP = 28, CELL = 60, DISC_Y = 29, DISC = 27 };  // width of the ends and of an icon in it; medallions' centre and radius
static char g_file[MAX_PATH];
static std::vector<DWORD> g_sheet;
static int g_sheetW, g_sheetH;

static const qfg4::View* view(int n) { return g_style == 3 ? qfg3::view(n) : qfg4::view(n); }

static const qfg4::Cel* cel(int v, int loop, int n) {
    const qfg4::View* p = view(v);
    return p && loop < (int)p->loops.size() && n < (int)p->loops[loop].cels.size() ? &p->loops[loop].cels[n] : 0;
}

static u16 pack(int r, int g, int b) { return (u16)((min(r, 255) >> 3) << 11 | (min(g, 255) >> 2) << 5 | min(b, 255) >> 3); }

// light: percent. Every pixel of the 320x200 art becomes 2 x 2.4.
static void blit(u16* out, int v, int loop, int n, int left, int light) {
    const qfg4::View* p = view(v);
    const qfg4::Cel* c = cel(v, loop, n);
    if (!c) return;
    for (int y = 0; y < H; y++) {
        int cy = (int)((y + 0.5) / 2.4);
        if (cy >= c->h) break;
        for (int x = max(0, left); x < g_w; x++) {
            int cx = (x - left) / 2;
            if (cx >= c->w) break;
            int i = c->px[cy * c->w + (p->loops[loop].mirror ? c->w - 1 - cx : cx)];
            if (i == c->skip || p->clear[i]) continue;
            out[y * g_w + x] = pack(p->pal[i][0] * light / 100, p->pal[i][1] * light / 100, p->pal[i][2] * light / 100);
        }
    }
}

static void drawSheet(u16* out) {
    for (int y = 0; y < min(g_sheetH, (int)H); y++)
        for (int x = 0; x < g_sheetW; x++) {
            int sx = g_left - CAP + x, i = x < CAP ? -1 : (x - CAP) / CELL;
            DWORD p = g_sheet[y * g_sheetW + x], a = p >> 24;
            if (!a || sx < 0 || sx >= g_w) continue;
            int dx = x - CAP - i * CELL - CELL / 2, dy = y - DISC_Y;  // only the medallion lights up
            int light = i < 0 || i >= COUNT || dx * dx + dy * dy > DISC * DISC ? 100 : i == SPELLS && !g_spells ? 45 : i == g_hover || (i == MOVES && g_menu) ? 145 : i == g_picked ? 118 : 88;
            u16& o = out[y * g_w + sx];
            int c[3], under[3] = {(o >> 11) * 255 / 31, (o >> 5 & 63) * 255 / 63, (o & 31) * 255 / 31};
            for (int k = 0; k < 3; k++) c[k] = (min(255, (int)(p >> (16 - 8 * k) & 255) * light / 100) * (int)a + under[k] * (255 - (int)a)) / 255;
            o = pack(c[0], c[1], c[2]);
        }
}

static int menuLeft() { return g_left + (g_x[MOVES] + g_x[MOVES + 1] - MENU_W) / 2; }

static int paceAt(int x, int y) {
    x -= menuLeft(), y -= g_height + EDGE;
    return g_menu && x >= 0 && x < MENU_W && y >= 0 && y < PACES * ROW ? y / ROW : -1;
}

// White words on black, once; how white a pixel is says how much of it is covered.
static const DWORD* menuWords() {
    static DWORD* px;
    if (px) return px;
    BITMAPINFO bi = {{sizeof(BITMAPINFOHEADER), MENU_W, -MENU_H, 1, 32, BI_RGB}};
    HDC dc = CreateCompatibleDC(0);
    HBITMAP bmp = CreateDIBSection(0, &bi, DIB_RGB_COLORS, (void**)&px, 0, 0);
    if (!bmp) {
        DeleteDC(dc);
        return px = 0;
    }
    HFONT font = CreateFontA(-18, 0, 0, 0, FW_BOLD, 0, 0, 0, ANSI_CHARSET, 0, 0, ANTIALIASED_QUALITY, 0, "Georgia");
    HGDIOBJ was = SelectObject(dc, bmp), wasFont = SelectObject(dc, font);
    SetBkMode(dc, TRANSPARENT);
    SetTextColor(dc, 0xFFFFFF);
    for (int i = 0; i < PACES; i++) {
        RECT r = {0, EDGE + i * ROW, MENU_W, EDGE + (i + 1) * ROW};
        DrawTextA(dc, g_paces[i], -1, &r, DT_CENTER | DT_VCENTER | DT_SINGLELINE);
    }
    GdiFlush();
    SelectObject(dc, was), SelectObject(dc, wasFont);
    DeleteObject(font), DeleteDC(dc);  // the bitmap stays
    return px;
}

// Red with a gold rim, like the frieze of the Roman bar. The pace in use lies on gold.
static void drawMenu(u16* out) {
    const DWORD* words = menuWords();
    if (!words) return;
    for (int y = 0; y < MENU_H; y++)
        for (int x = 0; x < MENU_W; x++) {
            int sx = menuLeft() + x, sy = g_height + y;
            if (sx < 0 || sx >= g_w || sy >= H) continue;
            int rim = min(min(x, y), min(MENU_W - 1 - x, MENU_H - 1 - y));
            int row = y < EDGE ? -1 : (y - EDGE) / ROW;
            bool used = row == g_pace, over = row == g_menuHover;
            int c[3] = {122, 24, 20}, ink[3] = {255, 226, 140};
            if (rim < 3) c[0] = rim == 1 ? 255 : 205, c[1] = rim == 1 ? 226 : 158, c[2] = rim == 1 ? 140 : 62;
            else if (rim >= EDGE && row >= 0 && row < PACES) {
                if (used) c[0] = 205, c[1] = 158, c[2] = 62, ink[0] = 70, ink[1] = 12, ink[2] = 10;
                if (over) for (int& v : c) v = min(255, v * 135 / 100 + 10);
            }
            int a = words[y * MENU_W + x] & 255;
            for (int k = 0; k < 3; k++) c[k] += (ink[k] - c[k]) * a / 255;
            out[sy * g_w + sx] = pack(c[0], c[1], c[2]);
        }
}

// Under the bar at the left: what lies ready in the game's quick slots. A click uses it, like the keys 1 to 9.
enum { TRAY_EDGE = 3 };
static int g_slotHover = -1;
static bool trayShown() {
    if (g_menu) return false;
    for (int i = 0; i < SLOTS; i++) if (slotPicture(i)) return true;
    return false;
}
static int trayPlace(int i) {  // the empty ones are left out
    int n = 0;
    for (int k = 0; k < i; k++) n += slotPicture(k) != 0;
    return g_left + TRAY_EDGE + n * (SLOT + TRAY_EDGE);
}
static int slotAt(int x, int y) {
    if (!trayShown() || y < g_height || y >= g_height + SLOT + TRAY_EDGE) return -1;
    for (int i = 0; i < SLOTS; i++)
        if (slotPicture(i) && x >= trayPlace(i) && x < trayPlace(i) + SLOT) return i;
    return -1;
}
static void drawTray(u16* out) {
    if (!trayShown()) return;
    int right = trayPlace(SLOTS);
    for (int y = g_height; y < g_height + SLOT + TRAY_EDGE; y++)
        for (int x = g_left; x < right; x++) out[y * g_w + x] = pack(205, 158, 62);
    for (int i = 0; i < SLOTS; i++) {
        const WORD* s = slotPicture(i);
        for (int y = 0; s && y < SLOT; y++)
            for (int x = 0; x < SLOT; x++) {
                int p = s[y * g_w + x], light = i == g_slotHover ? 150 : 100;
                out[(g_height + y) * g_w + trayPlace(i) + x] = pack((p >> 11) * 255 / 31 * light / 100, (p >> 5 & 63) * 255 / 63 * light / 100, (p & 31) * 255 / 31 * light / 100);
            }
    }
}

// The time and the day, on a small sign that hangs from the right end of the bar.
enum { SIGN_W = 136, SIGN_H = 24 };
static void drawTime(u16* out) {
    void* hero = *(void**)0x568088;
    if (!hero) return;
    int t = (int)at<double>(hero, 0xF8), hour = t / 3600, day = at<int>(hero, 0x104);
    char text[40];
    sprintf_s(text, "%d:%02d %s   Day %d", hour % 12 ? hour % 12 : 12, t / 60 % 60, hour % 24 < 12 ? "AM" : "PM", day);
    static DWORD* px;
    static HDC dc;
    static char last[40];
    if (!dc) {
        BITMAPINFO bi = {{sizeof(BITMAPINFOHEADER), SIGN_W, -SIGN_H, 1, 32, BI_RGB}};
        dc = CreateCompatibleDC(0);
        HBITMAP bmp = CreateDIBSection(0, &bi, DIB_RGB_COLORS, (void**)&px, 0, 0);
        if (bmp) SelectObject(dc, bmp);
        SelectObject(dc, CreateFontA(-14, 0, 0, 0, FW_BOLD, 0, 0, 0, ANSI_CHARSET, 0, 0, ANTIALIASED_QUALITY, 0, "Georgia"));
        SetBkMode(dc, TRANSPARENT);
        SetTextColor(dc, 0xFFFFFF);
    }
    if (!px) return;
    if (strcmp(text, last)) {
        strcpy_s(last, text);
        memset(px, 0, SIGN_W * SIGN_H * 4);
        RECT r = {0, 0, SIGN_W, SIGN_H};
        DrawTextA(dc, text, -1, &r, DT_CENTER | DT_VCENTER | DT_SINGLELINE);
        GdiFlush();
    }
    int left = g_left + g_x[COUNT] - SIGN_W;
    for (int y = 0; y < SIGN_H; y++)
        for (int x = 0; x < SIGN_W; x++) {
            int sx = left + x, rim = min(min(x, y + 3), min(SIGN_W - 1 - x, SIGN_H - 1 - y));  // open at the top, where it joins the bar
            if (sx < 0 || sx >= g_w) continue;
            int c[3] = {122, 24, 20}, ink[3] = {255, 226, 140}, a = px[y * SIGN_W + x] & 255;
            if (rim < 2) c[0] = rim ? 255 : 205, c[1] = rim ? 226 : 158, c[2] = rim ? 140 : 62;
            for (int k = 0; k < 3; k++) c[k] += (ink[k] - c[k]) * a / 255;
            out[(g_height + y) * g_w + sx] = pack(c[0], c[1], c[2]);
        }
}

// A few words under the middle of the bar.
static char g_note[80];
static DWORD g_noteFrom;  // when it was first seen
void topbarNote(const char* text) { strcpy_s(g_note, text), g_noteFrom = 0; }
static void drawNote(u16* out) {
    enum { NOTE_W = 330, NOTE_H = 30, SHOWN = 3500 };
    if (!g_note[0]) return;
    if (!g_noteFrom) g_noteFrom = GetTickCount() | 1;
    if (GetTickCount() - g_noteFrom > SHOWN) {
        g_note[0] = 0;
        return;
    }
    BITMAPINFO bi = {{sizeof(BITMAPINFOHEADER), NOTE_W, -NOTE_H, 1, 32, BI_RGB}};
    DWORD* px = 0;
    HDC dc = CreateCompatibleDC(0);
    HBITMAP bmp = CreateDIBSection(0, &bi, DIB_RGB_COLORS, (void**)&px, 0, 0);
    HFONT font = CreateFontA(-17, 0, 0, 0, FW_BOLD, 0, 0, 0, ANSI_CHARSET, 0, 0, ANTIALIASED_QUALITY, 0, "Georgia");
    if (bmp && font) {
        HGDIOBJ was = SelectObject(dc, bmp), wasFont = SelectObject(dc, font);
        SetBkMode(dc, TRANSPARENT);
        SetTextColor(dc, 0xFFFFFF);
        RECT r = {0, 0, NOTE_W, NOTE_H};
        DrawTextA(dc, g_note, -1, &r, DT_CENTER | DT_VCENTER | DT_SINGLELINE);
        GdiFlush();
        for (int y = 0; y < NOTE_H; y++)
            for (int x = 0; x < NOTE_W; x++) {
                int sx = (g_w - NOTE_W) / 2 + x, sy = (g_down ? g_height + 44 : 12) + y, rim = min(min(x, y), min(NOTE_W - 1 - x, NOTE_H - 1 - y));
                if (sx < 0 || sx >= g_w || sy >= H) continue;
                int c[3] = {122, 24, 20}, ink[3] = {255, 226, 140}, a = px[y * NOTE_W + x] & 255;
                if (rim < 2) c[0] = rim ? 255 : 205, c[1] = rim ? 226 : 158, c[2] = rim ? 140 : 62;
                for (int k = 0; k < 3; k++) c[k] += (ink[k] - c[k]) * a / 255;
                out[sy * g_w + sx] = pack(c[0], c[1], c[2]);
            }
        SelectObject(dc, was), SelectObject(dc, wasFont);
    }
    if (font) DeleteObject(font);
    if (bmp) DeleteObject(bmp);
    DeleteDC(dc);
}

bool topbarOn() { return g_on; }

static bool knowsSpells() {
    void *inv = *(void**)0x568054, *hero = *(void**)0x568088;
    if (hero && at<int>(hero, 0x90)) return true;  // a paladin's abilities
    for (int id = 0x18C7C; inv && id <= 0x18C98; id++)
        if ((*(void*(__thiscall***)(void*, int, int))inv)[0x18 / 4](inv, id, 0)) return true;
    return false;
}

static bool inRoom() { return state() && at<int>(state(), ROOM_CURSOR) && !at<void*>(state(), PANEL); }

static bool layoutBar() {
    if (g_style == ROMAN) {
        if (g_sheet.empty() && (!loadPicture(g_file, g_sheetW, g_sheetH, g_sheet) || g_sheetW != CAP * 2 + CELL * COUNT)) {
            logf("top bar: %s is missing or has the wrong size, using QFG4's icons", g_file);
            g_style = 4;
            return layoutBar();
        }
        for (int i = 0; i <= COUNT; i++) g_x[i] = i * CELL;
        g_left = (g_w - CELL * COUNT) / 2;
        g_height = g_sheetH;
        return true;
    }
    int w = 0;
    g_height = 0;
    for (int i = 0; i < COUNT; i++) {
        const qfg4::Cel* c = cel(g_icons[i].view, g_icons[i].loop, 0);
        if (!c) return false;
        g_x[i] = w;
        w += c->w * 2;
        g_height = max(g_height, (int)(c->h * 2.4));
    }
    g_x[COUNT] = w;
    g_left = (g_w - w) / 2;
    return true;
}

static int iconAt(int x, int y) {
    if (y >= g_height) return -1;
    for (int i = 0; i < COUNT; i++)
        if (x >= g_left + g_x[i] && x < g_left + g_x[i + 1]) return i;
    return -1;
}

static void choose(int i) {
    const Icon& c = g_icons[i];
    if (c.what == KEY) {
        pressKey(c.arg, true);
        g_held = c.arg, g_heldSince = GetTickCount();
        return;
    }
    g_picked = i;
    if (at<int>(state(), CURSOR) != c.arg) rightClick();  // the game's own way of changing between the two
}

// Called once per game frame.
bool topbarShown() {
    if (g_held && GetTickCount() - g_heldSince > 80) {
        pressKey(g_held, false);
        g_held = 0;
    }
    if (g_down && !inRoom()) g_down = false;
    return g_down || (g_note[0] && state());  // a note is shown without the bar too, on the inventory page for one
}

void topbarDraw(WORD* px) {
    if (!g_down) return drawNote(px);
    int cursor = at<int>(state(), CURSOR);
    if (g_icons[g_picked].arg != cursor) g_picked = cursor == EYE ? 1 : 0;
    drawTime(px);
    drawTray(px);
    drawNote(px);
    if (g_menu) drawMenu(px);
    if (g_style == ROMAN) return drawSheet(px);
    for (int i = 0; i < COUNT; i++) {
        bool dead = i == SPELLS && !g_spells;
        blit(px, g_icons[i].view, g_icons[i].loop, i == g_picked, g_left + g_x[i], dead ? 45 : i == g_hover || (i == MOVES && g_menu) ? 150 : i == g_picked ? 125 : 100);
    }
}

// True if the bar takes the message and the game should not see it.
bool topbarMouse(UINT m, int x, int y, WPARAM buttons) {
    if (!g_on) return false;
    if (!g_down) {
        if (m != WM_MOUSEMOVE || y >= TOUCH || (buttons & (MK_LBUTTON | MK_RBUTTON)) || !inRoom()) return false;
        if (!layoutBar()) {
            g_on = false;
            logf("top bar: icons are missing");
            return false;
        }
        g_spells = knowsSpells();
        g_down = true;
        g_menu = false;
    }
    bool beside = g_menu && y >= g_height && (x < menuLeft() - 3 * SLACK || x >= menuLeft() + MENU_W + 3 * SLACK);
    bool tray = trayShown() && x >= g_left - SLACK && x < trayPlace(SLOTS) + SLACK;
    if (beside || y >= g_height + (g_menu ? MENU_H : tray ? SLOT + TRAY_EDGE : 0) + SLACK) {
        g_down = false;
        return false;
    }
    g_hover = iconAt(x, y);
    g_slotHover = slotAt(x, y);
    if (g_hover == SPELLS && !g_spells) g_hover = -1;
    g_menuHover = paceAt(x, y);
    if (m == WM_LBUTTONUP && g_slotHover >= 0) {
        g_down = false;
        pressKey(g_held = '1' + g_slotHover, true);
        g_heldSince = GetTickCount();
    } else if (m == WM_LBUTTONUP && g_menuHover >= 0) {
        g_down = false;
        choosePace(g_menuHover);
    } else if (m == WM_LBUTTONUP && g_hover >= 0 && g_icons[g_hover].what == PACE) {
        g_menu = !g_menu;
    } else if (m == WM_LBUTTONUP && g_hover >= 0) {
        g_down = false;
        choose(g_hover);
    }
    return true;
}

void installTopbar(const char* dir, const char* ini) {
    sprintf_s(g_file, "%s\\topbar.png", dir);
    g_style = GetPrivateProfileIntA("topbar", "Style", ROMAN, ini);
    g_on = GetPrivateProfileIntA("topbar", "Enabled", 1, ini) != 0;
    if (g_on) logf("top bar ready, style %d", g_style);
}
