// Fixed screens, as in the older games: the view does not turn with the hero. It stands
// still until he comes to an edge of it and then shows the next piece of the room at once.
//
// The game turns the view in one place only: it works out the column of the panorama where the hero stands and sets the
// view's middle there (0x41B9B0). What is seen, where people stand and what a click means all follow from that number.
#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "shared.h"

typedef unsigned char u8;
template <class T> static T& at(void* p, int o) { return *(T*)((u8*)p + o); }

enum { PAN_RESOURCE = 4, PAN_ROUND = 0x1C, PAN_COLUMNS = 0x20, PAN_TURN = 0x28, PAN_OFF = 0x38, PAN_VIEW_WIDTH = 0x54, PAN_ZOOM = 0x88, RES_NUMBER = 0x18 };
enum { ENGINE_TURN_STEP = 0x114 };  // how far the view may turn in a frame

bool g_screens = true;
static bool g_all;                        // every room but the listed ones
static std::vector<int> g_rooms;
static double g_overlap = 0.18;           // what two neighbouring screens have in common
static const double EDGE = 0.07;         // so near an edge the next one comes; less than half of the above
static struct { void* pan; int number, count; double middle; } g_now;

static bool wanted(void* pan) {
    void* res = g_screens && pan ? at<void*>(pan, PAN_RESOURCE) : 0;
    if (!res) return false;
    for (int r : g_rooms)
        if (at<int>(res, RES_NUMBER) / 10 == r) return !g_all;
    return g_all;
}

// The game lets the view follow slowly; here it has to say at once where the hero is.
static int g_step;
void screensBefore(void* view) {
    void* engine = *(void**)0x5665B8;
    g_step = 0;
    if (wanted(at<void*>(view, 0x20))) g_step = at<int>(engine, ENGINE_TURN_STEP), at<int>(engine, ENGINE_TURN_STEP) = 0x7000;
    else g_now.pan = 0;
}
void screensAfter() {
    if (g_step) at<int>(*(void**)0x5665B8, ENGINE_TURN_STEP) = g_step;
    g_step = 0;
}

// Nor does it come closer when he walks away. (1.03 is the widest the game allows while the water moves.)
typedef void(__fastcall* ZoomFn)(void* pan, void* edx, double by);
static ZoomFn origZoom;
static const double ZOOM = 1.03;
static void __fastcall hookZoom(void* pan, void*, double by) {
    origZoom(pan, 0, g_step ? ZOOM : by);
}

typedef void(__fastcall* TurnFn)(void* pan, void* edx, int to);
static TurnFn origTurn;
static void __fastcall hookTurn(void* pan, void*, int to) {
    if (g_step && at<double>(pan, PAN_ZOOM) != ZOOM) origZoom(pan, 0, ZOOM);  // the game does not ask when it wants no change
    const int n = at<int>(pan, PAN_VIEW_WIDTH);
    const int* off = at<int*>(pan, PAN_OFF);
    if (!g_step || n < 2 || !off) return origTurn(pan, 0, to);
    const double C = 65536.0, lo = off[0] / C, hi = off[n - 1] / C, span = hi - lo, all = at<int>(pan, PAN_COLUMNS), step = span * (1 - g_overlap);
    const bool round = at<u8>(pan, PAN_ROUND) != 0;
    const double first = round ? 0 : -lo, range = round ? all : all - 1 - hi - first;
    if (range <= 0) return origTurn(pan, 0, to);
    const int count = (int)ceil(range / step) + (round ? 0 : 1);
    const double each = range / (round ? count : count - 1), hero = to / C;
    auto from = [&](double middle) {  // the hero's place on a screen
        double d = hero - middle;
        if (round) d -= all * floor(d / all + 0.5);
        return d;
    };
    const double d = from(g_now.middle);
    if (g_now.pan != pan || g_now.count != count || d < lo + span * EDGE || d > hi - span * EDGE) {
        int best = 0;
        for (int i = 1; i < count; i++)
            if (fabs(from(first + i * each)) < fabs(from(first + best * each))) best = i;
        if (getenv("QFG5_TRACE") && (g_now.pan != pan || best != g_now.number))
            logf("screen %d of %d, %.0f of %.0f columns%s, he is at %.0f%% of it", best + 1, count, span, all, round ? " all round" : "", (from(first + best * each) - lo) * 100 / span);
        g_now.pan = pan, g_now.count = count, g_now.number = best, g_now.middle = first + best * each;
    }
    origTurn(pan, 0, (int)(g_now.middle * C));
}

void installScreens(const char* ini) {
    char list[400];
    GetPrivateProfileStringA("screens", "Rooms", "all", list, sizeof list, ini);
    for (char* p = strtok(list, " ,;"); p; p = strtok(0, " ,;"))
        if (!_stricmp(p, "all")) g_all = true;
        else if (atoi(p)) g_rooms.push_back(abs(atoi(p)));
    if (!g_all && g_rooms.empty()) return;
    static const u8 turn[] = {0x8A, 0x41, 0x1C, 0x53, 0x56}, zoom[] = {0xDD, 0x44, 0x24, 0x04, 0xDC, 0x91, 0x90, 0x00, 0x00, 0x00};
    if (memcmp((void*)0x41B9B0, turn, sizeof turn) || memcmp((void*)0x41BCD0, zoom, sizeof zoom)) {
        logf("screens: this is another version of the game");
        return;
    }
    origTurn = (TurnFn)detour(0x41B9B0, (void*)hookTurn, sizeof turn);
    origZoom = (ZoomFn)detour(0x41BCD0, (void*)hookZoom, sizeof zoom);
}
