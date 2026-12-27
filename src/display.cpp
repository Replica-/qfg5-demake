// Replaces DirectDraw for QfG5.exe. The game composes every frame in system memory and only uses
// DirectDraw to put it on screen, so a small in-memory stand-in is enough. It fixes the endless
// "surface lost, try again" loop on modern Windows, scales the picture to the monitor, and can run
// with no window at all, driven by a script (headless mode).
#include <intrin.h>
#include <windows.h>
#include <windowsx.h>
#include <ddraw.h>
#include <d3d9.h>
#include <mmsystem.h>
#include <share.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "shared.h"
#include "qfg4.h"

enum { GAME_W = 640, H = 480, MAX_W = 1120, SPARE = 64 };  // rows below the screen: an item in the hand may reach there
int g_w = GAME_W;  // width of the picture: more than the game's own 640 on a wide screen
static HWND g_wnd;
static WNDPROC g_gameProc;
static CRITICAL_SECTION g_lock;
static int g_outX, g_outY, g_outW = GAME_W, g_outH = H;  // where the picture sits in the window
static unsigned long g_frames;

struct Options { bool headless, skipIntro, fullscreen; int testW, testH; int filter, windowScale, maxFps; char script[MAX_PATH], shots[MAX_PATH]; };
static Options opt;

// ---- presenting ----------------------------------------------------------------------------
static IDirect3D9* g_d3d;
static IDirect3DDevice9* g_dev;
static IDirect3DSurface9 *g_upload, *g_small, *g_big, *g_fine;
static int g_bigW, g_bigH;

template <class T> static void drop(T*& p) { if (p) { p->Release(); p = 0; } }

static void closeDevice() {
    drop(g_fine); drop(g_big); drop(g_small); drop(g_upload); drop(g_dev);
}

static bool openDevice() {
    RECT c;
    GetClientRect(g_wnd, &c);
    if (!g_d3d) g_d3d = Direct3DCreate9(D3D_SDK_VERSION);
    if (!g_d3d || !c.right || !c.bottom) return false;
    D3DPRESENT_PARAMETERS pp = {0};
    pp.BackBufferWidth = c.right;
    pp.BackBufferHeight = c.bottom;
    pp.BackBufferFormat = D3DFMT_X8R8G8B8;
    pp.BackBufferCount = 1;
    pp.SwapEffect = D3DSWAPEFFECT_COPY;
    pp.hDeviceWindow = g_wnd;
    pp.Windowed = TRUE;
    pp.PresentationInterval = D3DPRESENT_INTERVAL_IMMEDIATE;
    // FPU_PRESERVE matters: the game's own maths relies on double precision.
    HRESULT hr = g_d3d->CreateDevice(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, g_wnd,
        D3DCREATE_HARDWARE_VERTEXPROCESSING | D3DCREATE_FPU_PRESERVE | D3DCREATE_NOWINDOWCHANGES, &pp, &g_dev);
    if (FAILED(hr)) {
        logf("Direct3D 9 device failed %08lx, using GDI", hr);
        return false;
    }
    // Sharp scaling: whole-number enlargement first, then a smooth reduction to the final size.
    int k = opt.filter == 1 ? min(4, (g_outH + H - 1) / H) : 1;
    if (k < 1) k = 1;
    g_bigW = g_w * k;
    g_bigH = H * k;
    bool ok = SUCCEEDED(g_dev->CreateOffscreenPlainSurface(g_w, H, D3DFMT_X8R8G8B8, D3DPOOL_SYSTEMMEM, &g_upload, 0)) &&
              SUCCEEDED(g_dev->CreateRenderTarget(g_w, H, D3DFMT_X8R8G8B8, D3DMULTISAMPLE_NONE, 0, FALSE, &g_small, 0)) &&
              SUCCEEDED(g_dev->CreateRenderTarget(g_bigW, g_bigH, D3DFMT_X8R8G8B8, D3DMULTISAMPLE_NONE, 0, FALSE, &g_big, 0)) &&
              SUCCEEDED(g_dev->CreateOffscreenPlainSurface(g_bigW, g_bigH, D3DFMT_X8R8G8B8, D3DPOOL_SYSTEMMEM, &g_fine, 0));
    if (!ok) closeDevice();
    fineRoomCovered(RECT{0, 0, g_w, H}, g_w);  // the new surfaces are empty
    return ok;
}

static DWORD rgb565(WORD p) {
    DWORD r = p >> 11, g = (p >> 5) & 63, b = p & 31;
    return (r << 3 | r >> 2) << 16 | (g << 2 | g >> 4) << 8 | (b << 3 | b >> 2);
}

static void layout() {
    RECT c;
    GetClientRect(g_wnd, &c);
    if (c.right * H >= c.bottom * g_w) {
        g_outH = c.bottom;
        g_outW = c.bottom * g_w / H;
    } else {
        g_outW = c.right;
        g_outH = c.right * H / g_w;
    }
    g_outX = (c.right - g_outW) / 2;
    g_outY = (c.bottom - g_outH) / 2;
}

// Each pixel k by k times. The graphics card's own enlargement is a pixel off in places, which showed as a rectangle
// round everybody who is drawn finer; so the whole picture is enlarged here.
static void enlarge(const WORD* px, DWORD* out, int pitch, int k) {
    for (int y = 0; y < H; y++) {
        DWORD *row = out + y * k * pitch, *d = row;
        for (int x = 0; x < g_w; x++) {
            const DWORD c = rgb565(px[y * g_w + x]);
            for (int i = 0; i < k; i++) *d++ = c;
        }
        for (int j = 1; j < k; j++) memcpy(row + j * pitch, row, g_w * k * 4);
    }
}

// The picture enlarged, and on it the painted hero in the monitor's own pixels.
static void presentFiner(const WORD* px) {
    const int k = g_bigH / H;
    D3DLOCKED_RECT lr;
    if (k < 2) return;
    LARGE_INTEGER f, a, b;
    QueryPerformanceCounter(&a);
    std::vector<RECT> places = qfg4::finer(px, g_w, H);
    if (FAILED(g_fine->LockRect(&lr, 0, 0))) return;
    const bool room = qfg4::hdSprites && fineRoom(px, g_w, H, (DWORD*)lr.pBits, lr.Pitch / 4, k);
    if (!room && !(qfg4::hdSprites && fineOverland(px, g_w, H, (DWORD*)lr.pBits, lr.Pitch / 4, k))) enlarge(px, (DWORD*)lr.pBits, lr.Pitch / 4, k);
    if (!places.empty()) qfg4::drawFiner(px, g_w, (DWORD*)lr.pBits, lr.Pitch / 4, k, true);
    g_fine->UnlockRect();
    if (room)
        for (const RECT& r : places) fineRoomCovered(r, g_w);
    else fineRoomCovered(RECT{0, 0, g_w, H}, g_w);
    g_dev->UpdateSurface(g_fine, 0, g_big, 0);
    QueryPerformanceCounter(&b);
    QueryPerformanceFrequency(&f);
    static int frames;
    static double ms;
    ms += (b.QuadPart - a.QuadPart) * 1000.0 / f.QuadPart;
    if (++frames == (opt.headless ? 20 : 200)) {
        if (opt.headless) logf("finer hero: %.1f ms a frame, %d times", ms / frames, k);
        frames = 0, ms = 0;
    }
}

static char g_backShot[MAX_PATH];  // set to capture the scaled picture of the next frame

static void present(const WORD* px) {
    static bool noDevice;
    RECT dst = {g_outX, g_outY, g_outX + g_outW, g_outY + g_outH};
    if (!g_dev && !noDevice && !openDevice()) noDevice = true;
    if (g_dev) {
        D3DLOCKED_RECT lr;
        IDirect3DSurface9* back = 0;
        if (SUCCEEDED(g_upload->LockRect(&lr, 0, 0))) {
            for (int y = 0; y < H; y++) {
                DWORD* d = (DWORD*)((BYTE*)lr.pBits + y * lr.Pitch);
                for (int x = 0; x < g_w; x++) d[x] = rgb565(px[y * g_w + x]);
            }
            g_upload->UnlockRect();
        }
        D3DTEXTUREFILTERTYPE last = opt.filter == 0 ? D3DTEXF_POINT : D3DTEXF_LINEAR;
        g_dev->UpdateSurface(g_upload, 0, g_small, 0);
        g_dev->StretchRect(g_small, 0, g_big, 0, D3DTEXF_POINT);
        presentFiner(px);
        g_dev->GetBackBuffer(0, 0, D3DBACKBUFFER_TYPE_MONO, &back);
        if (back) {
            g_dev->ColorFill(back, 0, 0);
            g_dev->StretchRect(g_big, 0, back, &dst, last);
            if (g_backShot[0]) {
                D3DSURFACE_DESC sd;
                IDirect3DSurface9* mem = 0;
                back->GetDesc(&sd);
                HRESULT hr = g_dev->CreateOffscreenPlainSurface(sd.Width, sd.Height, sd.Format, D3DPOOL_SYSTEMMEM, &mem, 0);
                if (SUCCEEDED(hr)) hr = g_dev->GetRenderTargetData(back, mem);
                FILE* f = 0;
                if (SUCCEEDED(hr) && SUCCEEDED(mem->LockRect(&lr, 0, D3DLOCK_READONLY)) && !fopen_s(&f, g_backShot, "wb")) {
                    BITMAPFILEHEADER fh = {0x4D42, 54 + sd.Width * sd.Height * 4, 0, 0, 54};
                    BITMAPINFOHEADER ih = {40, (LONG)sd.Width, -(LONG)sd.Height, 1, 32, BI_RGB};
                    fwrite(&fh, sizeof fh, 1, f);
                    fwrite(&ih, sizeof ih, 1, f);
                    for (UINT y = 0; y < sd.Height; y++) fwrite((BYTE*)lr.pBits + y * lr.Pitch, sd.Width * 4, 1, f);
                    fclose(f);
                }
                logf("scaled capture %ux%u: %08lx", sd.Width, sd.Height, hr);
                drop(mem);
                g_backShot[0] = 0;
            }
            back->Release();
        }
        if (FAILED(g_dev->Present(0, 0, 0, 0))) closeDevice();  // reopened for the next frame
        return;
    }
    struct { BITMAPINFOHEADER h; DWORD mask[3]; } bi = {{40, g_w, -H, 1, 16, BI_BITFIELDS}, {0xF800, 0x7E0, 0x1F}};
    HDC dc = GetDC(g_wnd);
    SetStretchBltMode(dc, COLORONCOLOR);
    StretchDIBits(dc, dst.left, dst.top, g_outW, g_outH, 0, 0, g_w, H, px, (BITMAPINFO*)&bi, DIB_RGB_COLORS, SRCCOPY);
    ReleaseDC(g_wnd, dc);
}

// ---- the DirectDraw stand-in ---------------------------------------------------------------
struct Surface;
static WORD* g_front;  // pixels currently "on screen"
static WORD* g_lastShown;  // set while a battle's picture is the one on screen

static HRESULT __stdcall unsupported(void*) { return DDERR_UNSUPPORTED; }

static void fillFormat(DDPIXELFORMAT& f) {
    memset(&f, 0, sizeof f);
    f.dwSize = sizeof f;
    f.dwFlags = DDPF_RGB;
    f.dwRGBBitCount = 16;
    f.dwRBitMask = 0xF800;
    f.dwGBitMask = 0x7E0;
    f.dwBBitMask = 0x1F;
}

static DWORD g_frozenAt, g_frozen;  // the game's clock stands still during a battle
static DWORD WINAPI gameTickCount() { return (g_frozenAt ? g_frozenAt : GetTickCount()) - g_frozen; }

void freezeGame(bool on) {
    if (on) g_frozenAt = GetTickCount() | 1;
    else if (g_frozenAt) {
        g_frozen += GetTickCount() - g_frozenAt;
        g_frozenAt = 0;
        g_lastShown = 0;
    }
}

void hurryGame(int ms) { g_frozen -= ms; }

HWND gameWindow() { return g_wnd; }

// For films of a test game: 30 pictures a second in the file QFG5_RECORD names, each after the time of day it was shown.
static void record(const WORD* px) {
    static const char* path = getenv("QFG5_RECORD");
    static FILE* f = path ? fopen(path, "wb") : 0;
    static double last;
    if (!f || !px) return;
    FILETIME t;
    GetSystemTimePreciseAsFileTime(&t);
    double now = (((ULONGLONG)t.dwHighDateTime << 32 | t.dwLowDateTime) - 116444736000000000ULL) / 1e7;
    if (now - last < 0.031) return;
    last = now;
    fwrite(&now, sizeof now, 1, f);
    fwrite(px, 2, g_w * H, f);
}

static bool measuresShown();
static void drawMeasures(WORD* px);

// The game's menus are drawn once and then wait, sometimes before the game's state says which one it is. The choice of a
// character is laid over them, so while it is there, or should be, there is a frame every now and then all the same.
enum { REFRESH = 0x2F5 };
static bool g_choosing;
static DWORD g_lastFrame;

static void frameDone() {
    static UINT_PTR timer;
    if (!timer && g_wnd) timer = SetTimer(g_wnd, REFRESH, 40, 0);
    g_lastFrame = GetTickCount();
    static bool busy;
    if (!busy) {
        busy = true;
        bool shown = battleTick();  // may run a whole battle before it returns
        runTick();
        busy = false;
        if (shown) return;
    }
    static LARGE_INTEGER freq, next;
    g_frames++;
    static WORD* withBar;
    if (!g_frozenAt) {
        bool top = topbarShown(), low = measuresShown(), choosing = chooserShown(), title = !choosing && titleShown(), talking = !choosing && !title && talkShown(), bar = top || low || choosing || title || talking;
        if (bar) {
            if (!withBar) withBar = (WORD*)malloc(g_w * H * 2);
            EnterCriticalSection(&g_lock);
            memcpy(withBar, g_front, g_w * H * 2);
            if (talking) talkDraw(withBar);
            if (low) drawMeasures(withBar);
            if (top) topbarDraw(withBar);
            if (choosing) chooserDraw(withBar);
            if (title) titleDraw(withBar);
            LeaveCriticalSection(&g_lock);
        }
        g_choosing = choosing;
        if (bar || g_lastShown == withBar) g_lastShown = bar ? withBar : 0;
    }
    record(!g_frozenAt && g_lastShown ? g_lastShown : g_front);
    if (!opt.headless || opt.testW) present(!g_frozenAt && g_lastShown ? g_lastShown : g_front);
    qfg4::frameShown();
    if (opt.maxFps <= 0) return;
    LARGE_INTEGER now;
    if (!freq.QuadPart) QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&now);
    LONGLONG step = freq.QuadPart / opt.maxFps;
    if (next.QuadPart > now.QuadPart && next.QuadPart - now.QuadPart <= step) {
        DWORD ms = (DWORD)((next.QuadPart - now.QuadPart) * 1000 / freq.QuadPart);
        if (ms > 1) Sleep(ms - 1);
        do QueryPerformanceCounter(&now); while (now.QuadPart < next.QuadPart);
        next.QuadPart += step;
    } else {
        next.QuadPart = now.QuadPart + step;
    }
}

// Puts a picture of our own on screen; the game's own is still there afterwards.
void showPicture(const WORD* px) {
    EnterCriticalSection(&g_lock);
    static WORD* mine;
    if (!mine) mine = (WORD*)malloc(g_w * H * 2);
    WORD* game = g_front;
    memcpy(mine, px, g_w * H * 2);
    g_front = mine;
    LeaveCriticalSection(&g_lock);
    frameDone();
    EnterCriticalSection(&g_lock);
    g_lastShown = mine;
    g_front = game;
    LeaveCriticalSection(&g_lock);
}

void copyScreen(WORD* px) { memcpy(px, g_front, g_w * H * 2); }

void toGamePoint(LPARAM b, int& x, int& y) {
    x = max(0, min(g_w - 1, (GET_X_LPARAM(b) - g_outX) * g_w / max(1, g_outW)));
    y = max(0, min(H - 1, (GET_Y_LPARAM(b) - g_outY) * H / max(1, g_outH)));
}

struct Surface : IDirectDrawSurface {
    LONG refs;
    int w, h;
    WORD* px;
    Surface* back;
    bool primary;

    Surface(int w_, int h_) : refs(1), w(w_), h(h_), back(0), primary(false) { px = (WORD*)calloc(w * (h + SPARE), 2); }
    void describe(DDSURFACEDESC* d) {
        DWORD size = d->dwSize;
        memset(d, 0, sizeof *d);
        d->dwSize = size;
        d->dwFlags = DDSD_WIDTH | DDSD_HEIGHT | DDSD_PITCH | DDSD_PIXELFORMAT | DDSD_LPSURFACE | DDSD_CAPS;
        d->dwWidth = w;
        d->dwHeight = h;
        d->lPitch = w * 2;
        d->lpSurface = px;
        d->ddsCaps.dwCaps = primary ? DDSCAPS_PRIMARYSURFACE : DDSCAPS_OFFSCREENPLAIN;
        fillFormat(d->ddpfPixelFormat);
    }
    HRESULT copy(int dx, int dy, Surface* s, const RECT* r) {
        RECT a = {0, 0, s->w, s->h};
        if (r) a = *r;
        if (a.left < 0) { dx -= a.left; a.left = 0; }
        if (a.top < 0) { dy -= a.top; a.top = 0; }
        if (dx < 0) { a.left -= dx; dx = 0; }
        if (dy < 0) { a.top -= dy; dy = 0; }
        a.right = min(a.right, (LONG)min(s->w, a.left + w - dx));
        a.bottom = min(a.bottom, (LONG)min(s->h, a.top + h - dy));
        if (a.right <= a.left) return DD_OK;
        EnterCriticalSection(&g_lock);
        for (LONG y = a.top; y < a.bottom; y++)
            memmove(px + (dy + y - a.top) * w + dx, s->px + y * s->w + a.left, (a.right - a.left) * 2);
        LeaveCriticalSection(&g_lock);
        return DD_OK;
    }

    STDMETHODIMP QueryInterface(REFIID, void** o) { *o = 0; return E_NOINTERFACE; }
    STDMETHODIMP_(ULONG) AddRef() { return ++refs; }
    STDMETHODIMP_(ULONG) Release() { return refs > 0 ? --refs : 0; }  // kept: a few buffers for the process lifetime
    STDMETHODIMP AddAttachedSurface(IDirectDrawSurface*) { return DD_OK; }
    STDMETHODIMP AddOverlayDirtyRect(RECT*) { return DD_OK; }
    STDMETHODIMP Blt(RECT* d, IDirectDrawSurface* s, RECT* r, DWORD flags, DDBLTFX* fx) {
        if (s) copy(d ? d->left : 0, d ? d->top : 0, (Surface*)s, r);
        else if ((flags & DDBLT_COLORFILL) && fx) {
            RECT a = {0, 0, w, h}, all = a;
            if (d) IntersectRect(&a, d, &all);
            for (LONG y = a.top; y < a.bottom; y++)
                for (LONG x = a.left; x < a.right; x++) px[y * w + x] = (WORD)fx->dwFillColor;
        }
        if (primary) frameDone();
        return DD_OK;
    }
    STDMETHODIMP BltBatch(DDBLTBATCH*, DWORD, DWORD) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP BltFast(DWORD x, DWORD y, IDirectDrawSurface* s, RECT* r, DWORD) {
        copy(x, y, (Surface*)s, r);
        if (primary) frameDone();
        return DD_OK;
    }
    STDMETHODIMP DeleteAttachedSurface(DWORD, IDirectDrawSurface*) { return DD_OK; }
    STDMETHODIMP EnumAttachedSurfaces(void*, LPDDENUMSURFACESCALLBACK) { return DD_OK; }
    STDMETHODIMP EnumOverlayZOrders(DWORD, void*, LPDDENUMSURFACESCALLBACK) { return DD_OK; }
    STDMETHODIMP Flip(IDirectDrawSurface*, DWORD) {
        if (!back) return DDERR_NOTFLIPPABLE;
        // A real swap: the game repaints what changed over the last two frames and counts on it.
        EnterCriticalSection(&g_lock);
        WORD* t = px;
        px = back->px;
        back->px = t;
        g_front = px;
        LeaveCriticalSection(&g_lock);
        frameDone();
        return DD_OK;
    }
    STDMETHODIMP GetAttachedSurface(DDSCAPS*, IDirectDrawSurface** o) {
        *o = back;
        if (!back) return DDERR_NOTFOUND;
        back->AddRef();
        return DD_OK;
    }
    STDMETHODIMP GetBltStatus(DWORD) { return DD_OK; }
    STDMETHODIMP GetCaps(DDSCAPS* c) { c->dwCaps = primary ? DDSCAPS_PRIMARYSURFACE : DDSCAPS_OFFSCREENPLAIN; return DD_OK; }
    STDMETHODIMP GetClipper(IDirectDrawClipper**) { return DDERR_NOCLIPPERATTACHED; }
    STDMETHODIMP GetColorKey(DWORD, DDCOLORKEY*) { return DDERR_NOCOLORKEY; }
    STDMETHODIMP GetDC(HDC*) { logf("surface GetDC is not implemented"); return DDERR_UNSUPPORTED; }
    STDMETHODIMP GetFlipStatus(DWORD) { return DD_OK; }
    STDMETHODIMP GetOverlayPosition(LONG*, LONG*) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP GetPalette(IDirectDrawPalette**) { return DDERR_NOPALETTEATTACHED; }
    STDMETHODIMP GetPixelFormat(DDPIXELFORMAT* f) { fillFormat(*f); return DD_OK; }
    STDMETHODIMP GetSurfaceDesc(DDSURFACEDESC* d) { describe(d); return DD_OK; }
    STDMETHODIMP Initialize(IDirectDraw*, DDSURFACEDESC*) { return DDERR_ALREADYINITIALIZED; }
    STDMETHODIMP IsLost() { return DD_OK; }
    STDMETHODIMP Lock(RECT* r, DDSURFACEDESC* d, DWORD, HANDLE) {
        describe(d);
        if (r) d->lpSurface = px + r->top * w + r->left;
        return DD_OK;
    }
    STDMETHODIMP ReleaseDC(HDC) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP Restore() { return DD_OK; }
    STDMETHODIMP SetClipper(IDirectDrawClipper*) { return DD_OK; }
    STDMETHODIMP SetColorKey(DWORD, DDCOLORKEY*) { return DD_OK; }
    STDMETHODIMP SetOverlayPosition(LONG, LONG) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP SetPalette(IDirectDrawPalette*) { return DD_OK; }
    STDMETHODIMP Unlock(void*) { if (primary) frameDone(); return DD_OK; }
    STDMETHODIMP UpdateOverlay(RECT*, IDirectDrawSurface*, RECT*, DWORD, DDOVERLAYFX*) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP UpdateOverlayDisplay(DWORD) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP UpdateOverlayZOrder(DWORD, IDirectDrawSurface*) { return DDERR_UNSUPPORTED; }
};

enum { FOR_GAME = WM_APP + 0x2F5 };  // a mouse message of our own, w = which

static LRESULT CALLBACK windowProc(HWND w, UINT m, WPARAM a, LPARAM b) {
    if (m == FOR_GAME) return CallWindowProcA(g_gameProc, w, (UINT)a, a == WM_LBUTTONDOWN ? MK_LBUTTON : 0, b);
    if (m == WM_ACTIVATEAPP && opt.headless) a = TRUE;
    if (m >= WM_MOUSEFIRST && m <= WM_MBUTTONDBLCLK) {
        int x = (GET_X_LPARAM(b) - g_outX) * g_w / max(1, g_outW), y = (GET_Y_LPARAM(b) - g_outY) * H / max(1, g_outH);
        x = max(0, min(g_w - 1, x)), y = max(0, min(H - 1, y));
        b = MAKELPARAM(x, y);
        if (chooserMouse(m, x, y) || topbarMouse(m, x, y, a)) return 0;
    }
    if ((m == WM_KEYDOWN || m == WM_CHAR) && chooserKey(m, a)) return 0;
    if (m == WM_TIMER && a == REFRESH) {
        if (!g_frozenAt && (g_choosing || chooserWanted()) && GetTickCount() - g_lastFrame > 60) frameDone();
        return 0;
    }
    if (m == WM_ERASEBKGND) {
        RECT c;
        GetClientRect(w, &c);
        FillRect((HDC)a, &c, (HBRUSH)GetStockObject(BLACK_BRUSH));
        return 1;
    }
    if (m == WM_PAINT && g_front && (!opt.headless || opt.testW)) {
        PAINTSTRUCT ps;
        BeginPaint(w, &ps);
        EndPaint(w, &ps);
        present(g_lastShown ? g_lastShown : g_front);
        return 0;
    }
    return CallWindowProcA(g_gameProc, w, m, a, b);
}

static void placeWindow() {
    if (opt.headless) {
        ShowWindow(g_wnd, SW_HIDE);
        if (opt.testW) {  // the real presentation path, on a window parked outside the desktop
            SetWindowLongA(g_wnd, GWL_STYLE, WS_POPUP);
            SetWindowLongA(g_wnd, GWL_EXSTYLE, WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE);
            SetWindowPos(g_wnd, HWND_BOTTOM, -30000, -30000, opt.testW, opt.testH,
                         SWP_FRAMECHANGED | SWP_NOACTIVATE | SWP_SHOWWINDOW);
            layout();
            logf("test window, picture %dx%d at %d,%d", g_outW, g_outH, g_outX, g_outY);
        }
        PostMessageA(g_wnd, WM_ACTIVATEAPP, TRUE, 0);
        return;
    }
    MONITORINFO mi = {sizeof mi};
    GetMonitorInfoA(MonitorFromWindow(g_wnd, MONITOR_DEFAULTTOPRIMARY), &mi);
    RECT r = mi.rcMonitor;
    DWORD style = WS_POPUP | WS_VISIBLE;
    if (!opt.fullscreen) {
        style = WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX | WS_VISIBLE;
        int k = opt.windowScale;
        RECT c = {0, 0, g_w * k, H * k};
        AdjustWindowRect(&c, style, FALSE);
        int cw = c.right - c.left, ch = c.bottom - c.top;
        r.left += (r.right - r.left - cw) / 2;
        r.top += (r.bottom - r.top - ch) / 2;
        r.right = r.left + cw;
        r.bottom = r.top + ch;
    }
    SetWindowLongA(g_wnd, GWL_STYLE, style);
    SetWindowLongA(g_wnd, GWL_EXSTYLE, WS_EX_APPWINDOW);
    SetWindowPos(g_wnd, HWND_NOTOPMOST, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_FRAMECHANGED | SWP_SHOWWINDOW);
    SetForegroundWindow(g_wnd);
    layout();
    logf("window %ldx%ld, picture %dx%d", r.right - r.left, r.bottom - r.top, g_outW, g_outH);
}

struct Draw : IDirectDraw {
    STDMETHODIMP QueryInterface(REFIID, void** o) { *o = 0; return E_NOINTERFACE; }
    STDMETHODIMP_(ULONG) AddRef() { return 1; }
    STDMETHODIMP_(ULONG) Release() { return 0; }
    STDMETHODIMP Compact() { return DD_OK; }
    STDMETHODIMP CreateClipper(DWORD, IDirectDrawClipper**, IUnknown*) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP CreatePalette(DWORD, PALETTEENTRY*, IDirectDrawPalette**, IUnknown*) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP CreateSurface(DDSURFACEDESC* d, IDirectDrawSurface** o, IUnknown*) {
        bool prim = (d->dwFlags & DDSD_CAPS) && (d->ddsCaps.dwCaps & DDSCAPS_PRIMARYSURFACE);
        Surface* s = new Surface(prim || d->dwWidth == GAME_W ? g_w : d->dwWidth, prim ? H : d->dwHeight);
        s->primary = prim;
        if (prim) {
            s->back = new Surface(g_w, H);
            g_front = s->px;
        }
        logf("surface %dx%d%s", s->w, s->h, prim ? " (screen)" : "");
        *o = s;
        return DD_OK;
    }
    STDMETHODIMP DuplicateSurface(IDirectDrawSurface*, IDirectDrawSurface**) { return DDERR_UNSUPPORTED; }
    STDMETHODIMP EnumDisplayModes(DWORD, DDSURFACEDESC*, void*, LPDDENUMMODESCALLBACK) { return DD_OK; }
    STDMETHODIMP EnumSurfaces(DWORD, DDSURFACEDESC*, void*, LPDDENUMSURFACESCALLBACK) { return DD_OK; }
    STDMETHODIMP FlipToGDISurface() { return DD_OK; }
    STDMETHODIMP GetCaps(DDCAPS*, DDCAPS*) { return DD_OK; }
    STDMETHODIMP GetDisplayMode(DDSURFACEDESC* d) {
        Surface(g_w, H).describe(d);
        return DD_OK;
    }
    STDMETHODIMP GetFourCCCodes(DWORD* n, DWORD*) { if (n) *n = 0; return DD_OK; }
    STDMETHODIMP GetGDISurface(IDirectDrawSurface**) { return DDERR_NOTFOUND; }
    STDMETHODIMP GetMonitorFrequency(DWORD* f) { *f = 60; return DD_OK; }
    STDMETHODIMP GetScanLine(DWORD* l) { *l = 0; return DD_OK; }
    STDMETHODIMP GetVerticalBlankStatus(BOOL* b) { *b = TRUE; return DD_OK; }
    STDMETHODIMP Initialize(GUID*) { return DDERR_ALREADYINITIALIZED; }
    STDMETHODIMP RestoreDisplayMode() { return DD_OK; }
    STDMETHODIMP SetCooperativeLevel(HWND w, DWORD) {
        if (w && !g_wnd) {
            g_wnd = w;
            g_gameProc = (WNDPROC)SetWindowLongA(w, GWL_WNDPROC, (LONG)windowProc);
        }
        return DD_OK;
    }
    STDMETHODIMP SetDisplayMode(DWORD w, DWORD h, DWORD bpp) {
        logf("game asked for %lux%lux%lu", w, h, bpp);
        placeWindow();
        return DD_OK;
    }
    STDMETHODIMP WaitForVerticalBlank(DWORD, HANDLE) { return DD_OK; }
};

static HRESULT WINAPI myDirectDrawCreate(GUID*, IDirectDraw** o, IUnknown*) {
    static Draw draw;
    *o = &draw;
    logf("DirectDraw replaced");
    return DD_OK;
}

// ---- Windows calls the game makes ----------------------------------------------------------
static BYTE g_keys[256];

static LONG WINAPI mySetWindowLongA(HWND w, int i, LONG v) {
    return i == GWL_STYLE ? GetWindowLongA(w, i) : SetWindowLongA(w, i, v);  // we own the window style
}
static BOOL WINAPI hShowWindow(HWND w, int) { return ShowWindow(w, SW_HIDE); }
static HWND WINAPI hSetFocus(HWND w) { return w; }
static HWND WINAPI hSetCapture(HWND w) { return w; }
static BOOL WINAPI hSetForegroundWindow(HWND) { return TRUE; }
static SHORT WINAPI myGetAsyncKeyState(int k) {  // our own key presses, and the real ones unless headless
    return g_keys[k & 255] ? (SHORT)0x8000 : opt.headless ? 0 : GetAsyncKeyState(k);
}
static int WINAPI hMessageBoxA(HWND, LPCSTR t, LPCSTR c, UINT) {
    logf("message box: [%s] %s", c ? c : "", t ? t : "");
    return IDOK;
}
static INT_PTR WINAPI hDialogBoxParamA(HINSTANCE, LPCSTR id, HWND, DLGPROC, LPARAM) {
    logf("dialog %p suppressed", id);
    return 0;
}
// Headless runs must be silent. Buffers without "global focus" are only heard while their window
// has the focus, which a hidden window never does.
typedef HRESULT(WINAPI* CreateBufferFn)(void* self, DWORD* desc, void** out, void* outer);
static CreateBufferFn origCreateBuffer;
static HRESULT WINAPI hCreateSoundBuffer(void* self, DWORD* desc, void** out, void* outer) {
    desc[1] &= ~0xC000u;  // DSBCAPS_GLOBALFOCUS | DSBCAPS_STICKYFOCUS
    if (getenv("QFG5_TESTSOUND") && !(desc[1] & 1)) desc[1] |= 0x8000;  // to record one: heard all the same
    return origCreateBuffer(self, desc, out, outer);
}
static HRESULT WINAPI hDirectSoundCreate(GUID* dev, void** o, IUnknown* outer) {
    typedef HRESULT(WINAPI * Create)(GUID*, void**, IUnknown*);
    Create real = (Create)GetProcAddress(GetModuleHandleA("dsound.dll"), "DirectSoundCreate");
    HRESULT hr = real ? real(dev, o, outer) : E_FAIL;
    if (SUCCEEDED(hr) && !origCreateBuffer) {
        DWORD* slot = *(DWORD**)*o + 3;
        origCreateBuffer = (CreateBufferFn)*slot;
        void* fn = (void*)hCreateSoundBuffer;
        writeCode((DWORD)slot, &fn, 4);
    }
    logf("DirectSound %08lx", hr);
    return hr;
}

static bool patchImport(const char* dll, const char* name, void* fn) {
    BYTE* b = (BYTE*)GetModuleHandleA(0);
    IMAGE_NT_HEADERS* nt = (IMAGE_NT_HEADERS*)(b + ((IMAGE_DOS_HEADER*)b)->e_lfanew);
    IMAGE_IMPORT_DESCRIPTOR* d = (IMAGE_IMPORT_DESCRIPTOR*)(b + nt->OptionalHeader.DataDirectory[1].VirtualAddress);
    for (; d->Name; d++) {
        if (_stricmp((char*)b + d->Name, dll) || !d->OriginalFirstThunk) continue;
        DWORD* names = (DWORD*)(b + d->OriginalFirstThunk);
        DWORD* slots = (DWORD*)(b + d->FirstThunk);
        for (; *names; names++, slots++)
            if (!(*names & 0x80000000) && !strcmp((char*)b + *names + 2, name)) return writeCode((DWORD)slots, &fn, 4);
    }
    logf("import %s!%s not found", dll, name);
    return false;
}

// ---- save games in headless mode -----------------------------------------------------------
// The game autosaves as it runs. A test must never touch the player's saves, so every save file
// name is pointed at a folder of our own.
static char g_saveDir[MAX_PATH];
static const char* testSave(const char* path, char* out) {
    size_t n = path ? strlen(path) : 0;
    if (n < 4 || _stricmp(path + n - 4, ".qg5")) return path;
    const char* base = path;
    for (const char* c = path; *c; c++)
        if (*c == '\\' || *c == '/' || *c == ':') base = c + 1;
    sprintf_s(out, MAX_PATH, "%s\\%s", g_saveDir, base);
    return out;
}
static HANDLE WINAPI hCreateFileA(LPCSTR p, DWORD a, DWORD sh, LPSECURITY_ATTRIBUTES sa, DWORD c, DWORD f, HANDLE t) {
    char b[MAX_PATH];
    return CreateFileA(testSave(p, b), a, sh, sa, c, f, t);
}
static BOOL WINAPI hDeleteFileA(LPCSTR p) {
    char b[MAX_PATH];
    return DeleteFileA(testSave(p, b));
}
static HANDLE WINAPI hFindFirstFileA(LPCSTR p, LPWIN32_FIND_DATAA d) {
    char b[MAX_PATH];
    return FindFirstFileA(testSave(p, b), d);
}

// ---- movies --------------------------------------------------------------------------------
struct MacRect { short top, left, bottom, right; };
typedef void(__cdecl* SetMovieBoxFn)(void* movie, const MacRect* r);

// QuickTime plays straight into the window, so its rectangle has to be scaled like the picture.
static void __cdecl scaledMovieBox(void* movie, const MacRect* r) {
    MacRect s;
    s.left = (short)(g_outX + (r->left + sideWidth()) * g_outW / g_w);
    s.right = (short)(g_outX + (r->right + sideWidth()) * g_outW / g_w);
    s.top = (short)(g_outY + r->top * g_outH / H);
    s.bottom = (short)(g_outY + r->bottom * g_outH / H);
    logf("movie box %d,%d-%d,%d", s.left, s.top, s.right, s.bottom);
    ((SetMovieBoxFn)0x4EBCB0)(movie, &s);
}

typedef bool(__fastcall* PlayMovieFn)(void* self, void* edx, int number, void* done, int flag);
static PlayMovieFn origPlayMovie;
static bool __fastcall hookPlayMovie(void* self, void*, int number, void* done, int flag) {
    logf("movie %d requested", number);
    if (number <= 3 && opt.skipIntro) return false;  // the game then goes straight to its menu
    return origPlayMovie(self, 0, number, done, flag);
}

// ---- headless control ----------------------------------------------------------------------
static void saveShot(const char* name) {
    char path[MAX_PATH];
    sprintf_s(path, "%s\\%s.bmp", opt.shots, name);
    static WORD copy[MAX_W * H];
    static BYTE out[MAX_W * H * 3];
    const DWORD size = g_w * H * 3;
    EnterCriticalSection(&g_lock);
    if (g_front) memcpy(copy, g_lastShown ? g_lastShown : g_front, g_w * H * 2);
    LeaveCriticalSection(&g_lock);
    for (int i = 0; i < g_w * H; i++) {
        DWORD c = rgb565(copy[i]);
        out[i * 3] = (BYTE)c;
        out[i * 3 + 1] = (BYTE)(c >> 8);
        out[i * 3 + 2] = (BYTE)(c >> 16);
    }
    BITMAPFILEHEADER fh = {0x4D42, 54 + size, 0, 0, 54};
    BITMAPINFOHEADER ih = {40, g_w, -H, 1, 24, BI_RGB, size};
    FILE* f;
    if (fopen_s(&f, path, "wb")) return;
    fwrite(&fh, sizeof fh, 1, f);
    fwrite(&ih, sizeof ih, 1, f);
    fwrite(out, size, 1, f);
    fclose(f);
    logf("shot %s at frame %lu", name, g_frames);
}

// In the interface's 640 columns; those of a wide picture go from below 0 to beyond 640.
static LPARAM scriptPoint(int x, int y) {
    return MAKELPARAM(g_outX + ((x + sideWidth()) * g_outW + g_outW / 2) / g_w, g_outY + (y * g_outH + g_outH / 2) / H);
}

void gameMouse(UINT m, int x, int y) { PostMessageA(g_wnd, FOR_GAME, m, MAKELPARAM(x + sideWidth(), y)); }

void rightClick() {
    PostMessageA(g_wnd, WM_RBUTTONDOWN, MK_RBUTTON, scriptPoint(320, H / 2));
    PostMessageA(g_wnd, WM_RBUTTONUP, 0, scriptPoint(320, H / 2));
}

void pressKey(int vk, bool down) {
    g_keys[vk & 255] = down;
    LPARAM grey = (vk >= VK_PRIOR && vk <= VK_DOWN) || vk == VK_INSERT || vk == VK_DELETE ? 0x01000000 : 0;  // not on the number pad
    PostMessageA(g_wnd, down ? WM_KEYDOWN : WM_KEYUP, vk, (down ? 1 : 0xC0000001) | grey);
}

static void runCommand(char* line) {
    char cmd[32] = "", arg[300] = "";
    int x = 0, y = 0;
    if (sscanf_s(line, "%31s %299[^\r\n]", cmd, (unsigned)sizeof cmd, arg, (unsigned)sizeof arg) < 1 || cmd[0] == '#') return;
    sscanf_s(arg, "%d %d", &x, &y);
    logf("> %s %s", cmd, arg);
    if (!strcmp(cmd, "wait")) Sleep(x);
    else if (!strcmp(cmd, "move")) PostMessageA(g_wnd, WM_MOUSEMOVE, 0, scriptPoint(x, y));
    else if (!strcmp(cmd, "click") || !strcmp(cmd, "rclick")) {
        bool r = cmd[0] == 'r';
        LPARAM p = scriptPoint(x, y);
        PostMessageA(g_wnd, WM_MOUSEMOVE, 0, p);
        Sleep(120);
        PostMessageA(g_wnd, r ? WM_RBUTTONDOWN : WM_LBUTTONDOWN, r ? MK_RBUTTON : MK_LBUTTON, p);
        Sleep(120);
        PostMessageA(g_wnd, r ? WM_RBUTTONUP : WM_LBUTTONUP, 0, p);
    } else if (!strcmp(cmd, "drag")) {  // x y to x y; the button stays down when only one place is given
        int toX = -1, toY = 0;
        sscanf_s(arg, "%*d %*d %d %d", &toX, &toY);
        PostMessageA(g_wnd, WM_MOUSEMOVE, 0, scriptPoint(x, y));
        Sleep(120);
        PostMessageA(g_wnd, WM_LBUTTONDOWN, MK_LBUTTON, scriptPoint(x, y));
        for (int i = 1; i <= 10 && toX >= 0; i++) {
            Sleep(40);
            PostMessageA(g_wnd, WM_MOUSEMOVE, MK_LBUTTON, scriptPoint(x + (toX - x) * i / 10, y + (toY - y) * i / 10));
        }
        Sleep(120);
        if (toX >= 0) PostMessageA(g_wnd, WM_LBUTTONUP, 0, scriptPoint(toX, toY));
    } else if (!strcmp(cmd, "dclick")) {  // x y, milliseconds between the two clicks, how far apart
        int gap = 200, apart = 0;
        sscanf_s(arg, "%*d %*d %d %d", &gap, &apart);
        for (int i = 0; i < 2; i++) {
            LPARAM p = scriptPoint(x + i * apart, y);
            PostMessageA(g_wnd, WM_MOUSEMOVE, 0, p);
            PostMessageA(g_wnd, WM_LBUTTONDOWN, MK_LBUTTON, p);
            Sleep(40);
            PostMessageA(g_wnd, WM_LBUTTONUP, 0, p);
            if (!i) Sleep(max(0, gap - 40));
        }
    } else if (!strcmp(cmd, "pace")) {  // how the hero moves over the next x milliseconds: s(tands), t(urns), w(alks), (s)n(eaks), R(uns)
        char out[200];
        int n = 0;
        for (DWORD t = GetTickCount(); GetTickCount() - t < (DWORD)x && n < 199; Sleep(50)) {
            BYTE *e = *(BYTE**)0x5665B8, *h = e ? *(BYTE**)(e + 0x144) : 0;
            int doing = h ? *(int*)(h + 0x288) : 0;
            out[n++] = doing == 0x113 ? 't' : doing < 0x100 || doing > 0x10C ? 's' : *(int*)(h + 0x594) & 4 ? 'R' : sneaking() ? 'n' : 'w';
        }
        out[n] = 0;
        logf("pace %s", out);
    } else if (!strcmp(cmd, "key")) {  // virtual-key number, e.g. 13 = Enter, 27 = Escape
        pressKey(x, true);
        Sleep(100);
        pressKey(x, false);
    } else if (!strcmp(cmd, "type")) {
        for (char* c = arg; *c; c++) {
            PostMessageA(g_wnd, WM_CHAR, (BYTE)*c, 1);
            Sleep(40);
        }
    } else if (!strcmp(cmd, "screens")) g_screens = x != 0;  // as F9 does
    else if (!strcmp(cmd, "hd")) qfg4::hdSprites = atoi(arg) != 0;  // as F12 does
    else if (!strcmp(cmd, "look")) nextLook(x);  // as F8 does: 0 painted, 1 the sprite
    else if (!strcmp(cmd, "note")) topbarNote(arg);
    else if (!strcmp(cmd, "hour")) {  // the game's clock: 0 to 23
        void* hero = *(void**)0x568088;
        if (hero) *(double*)((BYTE*)hero + 0xF8) = x % 24 * 3600.0;
    }
    else if (!strcmp(cmd, "shot")) saveShot(arg);
    else if (!strcmp(cmd, "bigshot")) {
        char p[MAX_PATH];
        sprintf_s(p, "%s\\%s.bmp", opt.shots, arg);
        strcpy_s(g_backShot, p);
        InvalidateRect(g_wnd, 0, FALSE);
        for (int i = 0; i < 40 && g_backShot[0]; i++) Sleep(50);
    }
    else if (!strcmp(cmd, "room")) {  // room number and entrance: what the game's doors ask of the engine
        BYTE* e = *(BYTE**)0x5665B8;
        *(int*)(e + 0xCC) = 0;
        *(int*)(e + 0xD0) = x;
        *(int*)(e + 0xD4) = 0;  // which picture of the room; one left from a room with more of them crashes the game
        *(int*)(e + 0xD8) = y;
        *(int*)(e + 0xC4) = 1;
    }
    else if (!strcmp(cmd, "as")) g_heroAs = x;  // 10 = himself
    else if (!strcmp(cmd, "map")) g_mapY = y, g_mapX = x;  // 0 0 = which places he could walk to
    else if (!strcmp(cmd, "foe")) g_foeAs = x;  // 0 = themselves
    else if (!strcmp(cmd, "2d")) g_enabled = x != 0;
    else if (!strcmp(cmd, "easyrun")) g_easyRun = x != 0;
    else if (!strcmp(cmd, "quit")) {
        logf("quit after %lu frames", g_frames);
        TerminateProcess(GetCurrentProcess(), 0);
    } else logf("unknown command");
}

// Follows the script file, so commands can also be appended while the game runs.
static DWORD WINAPI scriptThread(void*) {
    while (!g_front) Sleep(50);
    long pos = 0;
    for (;;) {
        char line[400];
        bool got = false;
        FILE* f = _fsopen(opt.script, "rb", _SH_DENYNO);
        if (f) {
            fseek(f, pos, SEEK_SET);
            if (fgets(line, sizeof line, f) && strchr(line, '\n')) {
                pos = ftell(f);
                got = true;
            }
            fclose(f);
        }
        if (got) runCommand(line);
        else Sleep(100);
    }
}

// The interface keeps the game's own 640 columns and stands in the middle of a wide picture: everything but a room
// gets a screen address that starts further right, and mouse positions counted from there.
typedef void(__fastcall* ScreenFn)(void* self, void* edx);
typedef int(__fastcall* PointFn)(void* self, void* edx, void* p);
struct ScreenLock { BYTE* px; int unused[3], count; };
static ScreenFn origLock, origUnlock, origClear, origCursor;
static PointFn origChanged, origDown, origUp, origMove, origDarken;
static BYTE* g_screen;  // the true address while the screen is locked

static int g_inRoom;    // a room is being drawn

static BYTE* g_sheet;
static int g_inBar;

static BYTE* addressFor() {
    if (g_inBar) return g_sheet;
    return g_screen + (g_inRoom ? 0 : sideWidth() * 2);
}

static void __fastcall hookLock(ScreenLock* l, void*) {
    origLock(l, 0);
    if (l->count == 1) g_screen = l->px;
    l->px = addressFor();
}

// The map seen from above also starts at the screen's left edge.
void wholeScreen(bool on) {
    g_inRoom += on ? 1 : -1;
    if (g_screen) ((ScreenLock*)(*(BYTE**)0x5665B8 + 0x88))->px = addressFor();
}

// The address is also read between two locks.
static void __fastcall hookUnlock(ScreenLock* l, void*) {
    origUnlock(l, 0);
    l->px = addressFor();
}

// ---- rooms as high as the screen -----------------------------------------------------------
// The game's own bar at the bottom is drawn on a sheet of our own instead of the screen. Its portrait and its measures
// of health, stamina and mana are laid over the room from there; the rest of what it did is in the bar at the top.
bool g_tall;
static bool g_barDrawn;

static bool barHidden() {  // not with the game's small view, which has a frame of its own
    BYTE* e = *(BYTE**)0x5665B8;
    return g_tall && e && *(int*)(e + 0x120) <= 0;  // hookCursor moves it to the left for a while
}

struct IntoSheet {
    bool on;
    ScreenLock* l;
    IntoSheet(bool want) : on(want && barHidden()), l(0) {
        if (!on) return;
        l = (ScreenLock*)(*(BYTE**)0x5665B8 + 0x88);
        g_inBar++;
        g_barDrawn = true;
        l->px = addressFor();
    }
    ~IntoSheet() {
        if (!on) return;
        g_inBar--;
        l->px = addressFor();
    }
};

static ScreenFn origBar, origMeasures, origSlots, origKeepUnder, origPutBack;
typedef int(__fastcall* SpriteFn)(void* self, void* edx, int always);
static SpriteFn origSprite;

static void __fastcall hookBar(void* self, void*) { IntoSheet s(true); origBar(self, 0); }
static void __fastcall hookMeasures(void* self, void*) { IntoSheet s(true); origMeasures(self, 0); }
static void __fastcall hookSlots(void* self, void*) { IntoSheet s(true); origSlots(self, 0); }

// The pictures the bar is made of also move by themselves.
static bool ofBar(void* sprite) {
    BYTE* state = *(BYTE**)0x567394;
    if (!state || !sprite) return false;
    for (int o = 0xC; o <= 0x2C; o += 4)
        if (*(void**)(state + o) == sprite) return true;
    return false;
}
static int __fastcall hookSprite(void* self, void*, int always) { IntoSheet s(ofBar(self)); return origSprite(self, 0, always); }
static void __fastcall hookKeepUnder(void* self, void*) { IntoSheet s(ofBar(self)); origKeepUnder(self, 0); }
static void __fastcall hookPutBack(void* self, void*) { IntoSheet s(ofBar(self)); origPutBack(self, 0); }

static bool measuresShown() {
    BYTE *e = *(BYTE**)0x5665B8, *state = *(BYTE**)0x567394;
    return g_barDrawn && barHidden() && state && *(void**)(e + 0xBC);
}

const WORD* slotPicture(int i) {
    BYTE* state = *(BYTE**)0x567394;
    if (!g_barDrawn || !barHidden() || !state || !((void**)(state + 0xC7C))[i]) return 0;
    int x = *(int*)(state + 0xC6C) + i * SLOT, y = *(int*)(state + 0xC70);
    return x >= 0 && y >= 0 && x + SLOT <= g_w && y + SLOT <= H ? (WORD*)g_sheet + y * g_w + x : 0;
}

// In the inventory and among the spells things are dragged to the slots, so there they stay where they were.
static bool slotsShown() {
    BYTE* state = *(BYTE**)0x567394;
    void* panel = state && barHidden() ? *(void**)(state + 0x88) : 0;
    if (!panel) return false;
    int kind = (*(int(__thiscall***)(void*))panel)[2](panel);
    static int last = -1;
    if (kind != last) logf("panel of kind %d", last = kind);
    return kind == 3 || kind == 5 || kind == 6;
}

// While they are shown, the mouse must find them below the room as before.
struct SlotsFree {
    int* bottom;
    SlotsFree() : bottom(slotsShown() ? (int*)(*(BYTE**)0x5665B8 + 0x12C) : 0) { if (bottom) *bottom = 416; }
    ~SlotsFree() { if (bottom) *bottom = H; }
};

static void drawSlots(WORD* px) {
    BYTE* state = *(BYTE**)0x567394;
    int left = *(int*)(state + 0xC6C), top = *(int*)(state + 0xC70);
    if (left < 1 || top < 1 || top + SLOT >= H) return;
    for (int y = -1; y <= SLOT; y++)
        for (int x = -1; x <= SLOTS * SLOT; x++) {
            bool rim = y < 0 || y == SLOT || x < 0 || x % SLOT == 0;
            px[(top + y) * g_w + left + x + sideWidth()] = rim ? 0x7B4B : ((WORD*)g_sheet)[(top + y) * g_w + left + x];
        }
}

static void drawMeasures(WORD* px) {
    if (slotsShown()) drawSlots(px);
    // On the sheet the round portrait has its middle at 34, 448; the measures stand to the right of it on dark stones,
    // which are left out: only what is bright or coloured is shown, with a black edge so that it reads on any ground.
    enum { TOP = 416, HIGH = H - TOP, RING = 32, TEXT = 66, WIDE = 137, MARGIN = 6 };
    const WORD* s = (WORD*)g_sheet + TOP * g_w;
    static bool solid[HIGH][WIDE];
    for (int y = 0; y < HIGH; y++)
        for (int x = 0; x < WIDE; x++) {
            DWORD c = rgb565(s[y * g_w + x]);
            int r = c >> 16, g = c >> 8 & 255, b = c & 255;
            solid[y][x] = x >= TEXT && max(r, max(g, b)) > 110;
        }
    for (int y = 0; y < HIGH; y++)
        for (int x = 0; x < WIDE; x++) {
            int dx = x - 34, dy = y - 32;
            bool shown = dx * dx + dy * dy <= RING * RING || solid[y][x], edge = false;
            for (int j = max(0, y - 1); !shown && j <= min((int)HIGH - 1, y + 1); j++)
                for (int i = max(0, x - 1); i <= min((int)WIDE - 1, x + 1); i++) edge = edge || solid[j][i];
            if (shown || edge) px[(TOP + y - MARGIN) * g_w + x + MARGIN] = shown ? s[y * g_w + x] : 0;
        }
}

static void heighten(const char* ini) {
    if (!GetPrivateProfileIntA("display", "FullHeight", 1, ini) || !GetPrivateProfileIntA("topbar", "Enabled", 1, ini)) return;
    static const DWORD places[] = {0x41E9B9, 0x461E1D, 0x4CFFED};  // the height of the view's rectangle
    static const BYTE bar[] = {0x6A, 0xFF, 0x68, 0x10, 0xD7, 0x4F, 0x00}, slots[] = {0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF8};
    static const BYTE sprite[] = {0x83, 0xEC, 0x10, 0x53, 0x55, 0x56}, keep[] = {0x83, 0xEC, 0x08, 0x53, 0x55, 0x56};
    static const BYTE back[] = {0x8B, 0x51, 0x54, 0x83, 0xEC, 0x08}, measures[] = {0x64, 0xA1, 0, 0, 0, 0};
    bool known = !memcmp((void*)0x46F8F0, bar, sizeof bar) && !memcmp((void*)0x473E40, slots, sizeof slots) &&
                 !memcmp((void*)0x4628E0, sprite, sizeof sprite) && !memcmp((void*)0x462640, keep, sizeof keep) &&
                 !memcmp((void*)0x4626D0, back, sizeof back) && !memcmp((void*)0x46FF20, measures, sizeof measures);
    for (DWORD at : places) known = known && *(int*)at == 416;
    if (!known) {
        logf("full height: game code not recognised");
        return;
    }
    const int high = H;
    for (DWORD at : places) writeCode(at, &high, 4);
    g_sheet = (BYTE*)calloc(g_w * (H + SPARE), 2);
    origBar = (ScreenFn)detour(0x46F8F0, (void*)hookBar, 7);
    origMeasures = (ScreenFn)detour(0x46FF20, (void*)hookMeasures, 6);
    origSlots = (ScreenFn)detour(0x473E40, (void*)hookSlots, 6);
    origSprite = (SpriteFn)detour(0x4628E0, (void*)hookSprite, 6);
    origKeepUnder = (ScreenFn)detour(0x462640, (void*)hookKeepUnder, 6);
    origPutBack = (ScreenFn)detour(0x4626D0, (void*)hookPutBack, 6);
    g_tall = true;
}

// The bar at the bottom is 640 wide; its little stones, lighter towards the bottom, go on to the edges of the screen.
static void pavement() {
    enum { TOP = 417, STEP_X = 9, STEP_Y = 8, STONE = 7 };
    for (int y = TOP; y < H; y++)
        for (int i = 0; i < 2 * sideWidth(); i++) {
            int x = i < sideWidth() ? i : i + GAME_W, row = (y - TOP) / STEP_Y, v = (y - TOP) % STEP_Y;
            int at = x + (row * 5) % STEP_X, col = at / STEP_X, u = at % STEP_X;
            unsigned h = (unsigned)(col * 73 + row * 151 + 7) * 2654435761u;
            int left = h >> 30 & 1, up = h >> 29 & 1, c = 0;  // stones are not quite in line
            u -= left, v -= up;
            if (u >= 0 && v >= 0 && u < STONE && v < STONE - 1 && row < 8) {
                c = 14 + row * 5 + (int)(h >> 26 & 7);
                if (!u || !v) c += 10;
                if (u == STONE - 1 || v == STONE - 2) c -= 8;
            }
            ((WORD*)g_screen)[y * g_w + x] = (WORD)((c >> 3) << 11 | (c >> 2) << 5 | c >> 3);
        }
}

typedef int(__fastcall* RoomFn)(void* self, void* edx);
static RoomFn origRoom;
static int __fastcall hookRoom(void* self, void*) {
    ScreenLock* l = (ScreenLock*)(*(BYTE**)0x5665B8 + 0x88);
    overlandGone();
    g_inRoom++;
    if (g_screen) l->px = g_screen;
    screensBefore(self);
    int r = origRoom(self, 0);
    screensAfter();
    g_inRoom--;
    if (g_screen) {
        l->px = addressFor();
        if (!barHidden()) pavement();
    }
    return r;
}

static void __fastcall hookClear(void* engine, void*) {
    ScreenLock* l = (ScreenLock*)((BYTE*)engine + 0x88);
    hookLock(l, 0);
    memset(g_screen, 0, g_w * H * 2);
    hookUnlock(l, 0);
    origClear(engine, 0);
}

// The game copies only what changed to the screen; with two ways of counting columns it is simply everything.
static int __fastcall hookChanged(void* engine, void*, void*) {
    if (g_screen && !*(void**)((BYTE*)engine + 0xBC) && !overlandShown())  // no room, so a menu: nothing of the last room beside it
        for (int y = 0; y < H; y++) {
            WORD* row = (WORD*)g_screen + y * g_w;
            memset(row, 0, sideWidth() * 2);
            memset(row + GAME_W + sideWidth(), 0, sideWidth() * 2);
        }
    RECT all = {0, 0, g_w, H};
    return origChanged(engine, 0, &all);
}

static int shifted(PointFn f, void* self, void* p) {
    SlotsFree s;
    POINT q = *(POINT*)p;
    q.x -= sideWidth();
    return f(self, 0, &q);
}
static int __fastcall hookDown(void* self, void*, void* p) {
    // Left of the interface the position is negative. The game then asks whether that is in the room's rectangle, which
    // counts from the edge of the picture, and must be told so or the click is lost.
    int by = ((POINT*)p)->x < sideWidth() ? sideWidth() : 0;
    RECT& view = *(RECT*)(*(BYTE**)0x5665B8 + 0x120);
    view.left -= by, view.right -= by;
    int r = shifted(origDown, self, p);
    view.left += by, view.right += by;
    return r;
}
static int __fastcall hookUp(void* self, void*, void* p) { return shifted(origUp, self, p); }
static int __fastcall hookMove(void* self, void*, void* p) { return shifted(origMove, self, p); }

static int __fastcall hookDarken(void* self, void*, void* r) {
    RECT q = *(RECT*)r;
    if (q.right - q.left == g_w) OffsetRect(&q, -sideWidth(), 0);
    return origDarken(self, 0, &q);
}

// The cursor's own code compares the mouse with the room's rectangle.
static void __fastcall hookCursor(void* self, void*) {
    RECT& view = *(RECT*)(*(BYTE**)0x5665B8 + 0x120);
    view.left -= sideWidth(), view.right -= sideWidth();
    SlotsFree s;
    if (topbarOn()) *(int*)((BYTE*)self + 0xCA8) = 0;  // the clock over the room, drawn along with the cursor
    origCursor(self, 0);
    view.left += sideWidth(), view.right += sideWidth();
}

static void centreInterface() {
    origRoom = (RoomFn)detour(0x49E250, (void*)hookRoom, 7);
    origLock = (ScreenFn)detour(0x41E8D0, (void*)hookLock, 6);
    origUnlock = (ScreenFn)detour(0x41E940, (void*)hookUnlock, 7);
    origClear = (ScreenFn)detour(0x43EC90, (void*)hookClear, 7);
    origChanged = (PointFn)detour(0x43EF20, (void*)hookChanged, 6);
    origDown = (PointFn)detour(0x4713D0, (void*)hookDown, 6);
    origUp = (PointFn)detour(0x471CB0, (void*)hookUp, 7);
    origMove = (PointFn)detour(0x471D00, (void*)hookMove, 6);
    origDarken = (PointFn)detour(0x456590, (void*)hookDarken, 7);
    origCursor = (ScreenFn)detour(0x472230, (void*)hookCursor, 6);
    // It also draws a clock, and takes a view that does not start at 0 for the game's small one, which always has it.
    static const BYTE framed[] = {0x0F, 0x85, 0xE7, 0x02, 0x00, 0x00}, never[] = {0x90, 0xE9};
    if (!memcmp((void*)0x472AC3, framed, sizeof framed)) writeCode(0x472AC3, never, sizeof never);
}

// A wider view of the rooms. The engine derives its camera and the panorama from the view's rectangle and the
// focal length from its height alone, so a wider rectangle simply shows more of the room.
static bool widen(const char* ini) {
    int sw = GetSystemMetrics(SM_CXSCREEN), sh = GetSystemMetrics(SM_CYSCREEN);
    if (opt.headless || !opt.fullscreen) sw = 16, sh = 9;
    if (opt.testW) sw = opt.testW, sh = opt.testH;
    if (!GetPrivateProfileIntA("display", "Widescreen", 1, ini)) return true;
    int w = min((int)MAX_W, (H * sw / max(1, sh) + 4) & ~7);  // the engine clears its column tables eight at a time
    if (w <= GAME_W) return true;
    // The number at each address, what it is now and what it becomes. A room's view ends with two tables, the top
    // and the bottom of what changed in each screen column: 640 shorts each, from 158h and from 658h.
    const int top = 0x158, bottom = top + 2 * w;
    const struct { DWORD at; int was, now; } places[] = {
        {0x41E9AF, GAME_W, w}, {0x461E13, GAME_W, w}, {0x4CFFE6, GAME_W, w},  // the view's rectangle
        {0x41F880, GAME_W, w},                                                // the screen's width
        {0x43EC03, GAME_W, w}, {0x43ED60, GAME_W, w}, {0x43EEB3, GAME_W, w},  // whole-screen copies
        {0x49EED5, 0xB58, bottom + 2 * w + 16},                               // size of the view object
        {0x49DCAE, 0x658, bottom}, {0x49DDB5, 0x658, bottom}, {0x49DF6F, 0x658, bottom}, {0x49E6F5, 0x654, bottom - 4},
        {0x49DCBD, -0x500, -2 * w}, {0x49DDCD, -0x500, -2 * w}, {0x49DF87, -0x500, -2 * w}, {0x49DCDE, -0x502, -2 * w - 2},
        {0x472358, -0x260, -(0x260 + (w - GAME_W) / 2)}, {0x47236B, -0x260, -(0x260 + (w - GAME_W) / 2)},  // furthest right for an item in the hand
    };
    for (auto& p : places)
        if (*(int*)p.at != p.was) {
            logf("widescreen: game code not recognised at %lx", p.at);
            return false;
        }
    for (auto& p : places) writeCode(p.at, &p.now, 4);
    g_w = w;
    logf("widescreen, %d wide", g_w);
    return true;
}

void installDisplay(const char* dir, const char* ini) {
    InitializeCriticalSection(&g_lock);
    char v[MAX_PATH];
    opt.headless = GetEnvironmentVariableA("QFG5_HEADLESS", v, sizeof v) && v[0] == '1';
    if (opt.headless && GetEnvironmentVariableA("QFG5_TESTSIZE", v, sizeof v)) sscanf_s(v, "%dx%d", &opt.testW, &opt.testH);
    opt.skipIntro = opt.headless || GetPrivateProfileIntA("display", "SkipIntro", 0, ini) != 0;
    opt.fullscreen = GetPrivateProfileIntA("display", "Fullscreen", 1, ini) != 0;
    opt.windowScale = max(1, min(8, (int)GetPrivateProfileIntA("display", "WindowScale", 2, ini)));
    opt.filter = max(0, min(2, (int)GetPrivateProfileIntA("display", "Filter", 1, ini)));
    opt.maxFps = max(0, min(240, (int)GetPrivateProfileIntA("display", "MaxFps", 60, ini)));
    if (!GetPrivateProfileIntA("display", "Replace", 1, ini) && !opt.headless) return;

    if (widen(ini)) {
        heighten(ini);
        if (g_w > GAME_W || g_tall) centreInterface();
    }
    timeBeginPeriod(1);
    patchImport("DDRAW.dll", "DirectDrawCreate", (void*)myDirectDrawCreate);
    patchImport("USER32.dll", "SetWindowLongA", (void*)mySetWindowLongA);
    patchImport("KERNEL32.dll", "GetTickCount", (void*)gameTickCount);
    patchImport("USER32.dll", "GetAsyncKeyState", (void*)myGetAsyncKeyState);
    if (opt.headless) {
        patchImport("USER32.dll", "ShowWindow", (void*)hShowWindow);
        patchImport("USER32.dll", "SetFocus", (void*)hSetFocus);
        patchImport("USER32.dll", "SetCapture", (void*)hSetCapture);
        patchImport("USER32.dll", "SetForegroundWindow", (void*)hSetForegroundWindow);
        patchImport("USER32.dll", "MessageBoxA", (void*)hMessageBoxA);
        patchImport("USER32.dll", "DialogBoxParamA", (void*)hDialogBoxParamA);
        patchImport("DSOUND.dll", "DirectSoundCreate", (void*)hDirectSoundCreate);
    }
    if (opt.headless) {
        sprintf_s(g_saveDir, "%s\\test-saves", dir);
        CreateDirectoryA(g_saveDir, 0);
        // Refuse to run a test rather than risk the player's saves.
        if (!patchImport("KERNEL32.dll", "CreateFileA", (void*)hCreateFileA) ||
            !patchImport("KERNEL32.dll", "DeleteFileA", (void*)hDeleteFileA) ||
            !patchImport("KERNEL32.dll", "FindFirstFileA", (void*)hFindFirstFileA)) {
            logf("cannot redirect saves: stopping");
            TerminateProcess(GetCurrentProcess(), 1);
        }
    }
    BYTE call[5];
    static const BYTE movieCode[] = {0xE8, 0x37, 0x81, 0x05, 0x00};  // call 4EBCB0h
    if (!memcmp((void*)0x493B74, movieCode, 5)) {
        makeBranch(call, 0xE8, 0x493B74, (void*)scaledMovieBox);
        writeCode(0x493B74, call, 5);
    } else logf("movie code not recognised");
    // push -1 / push 500C16h: 7 position-independent bytes
    origPlayMovie = (PlayMovieFn)detour(0x493830, (void*)hookPlayMovie, 7);

    if (GetEnvironmentVariableA("QFG5_SCRIPT", opt.script, MAX_PATH)) {
        sprintf_s(opt.shots, "%s\\shots", dir);
        CreateDirectoryA(opt.shots, 0);
        CloseHandle(CreateThread(0, 0, scriptThread, 0, 0, 0));
    }
    logf("display layer ready%s", opt.headless ? " (headless)" : "");
}
