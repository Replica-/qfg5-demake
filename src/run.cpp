// Double click to run. The game drops the second click while the hero is still turning or changing pace, wants it
// within four pixels of the first, and takes a third one for a new single click. Here the wish to run is remembered
// and carried out as soon as he can.
// Also how he moves after a single click: walking, running or sneaking, chosen in the icon bar.
#include <math.h>
#include "shared.h"
#include <intrin.h>
#include <stdlib.h>

template <class T> static T& at(void* p, int off) { return *(T*)((BYTE*)p + off); }

// In the hero: what he is doing (100h-10Ch are the kinds of walking, 113h turning before one), "run to the clicked
// place", and how he moves at present.
enum { DOING = 0x288, RUN = 0x5A8, MOVES = 0x594, BODY = 0x10, RUNS = 4, REACH = 12 };
static void* hero() {
    BYTE* engine = *(BYTE**)0x5665B8;
    return engine ? at<void*>(engine, 0x144) : 0;
}
static bool walking() { int d = at<int>(hero(), DOING); return d >= 0x100 && d <= 0x10C; }
static bool runs() { return walking() && (at<int>(hero(), MOVES) & RUNS); }

// While a scene changes or a speech box opens he can be on his way and yet have no animation, for a moment. Telling him to
// move in another way then reads from address 0 (0x43AA9C): it has to wait.
static bool animated() {
    enum { MIND = 0x280, SKELETON = 0x18, ANIMATION = 0x20 };
    void *h = hero(), *mind = h ? at<void*>(h, MIND) : 0, *skeleton = mind ? at<void*>(mind, SKELETON) : 0;
    if (skeleton && at<void*>(skeleton, ANIMATION)) return true;
    static bool said;
    if (h && !said) said = true, logf("the hero has no animation just now: he is left alone");
    return false;
}

typedef void(__fastcall* ClickFn)(void* hero, void* edx, POINT* p, void* target);
static ClickFn origClick;
bool g_easyRun;
int g_pace = PACE_WALK;
static bool g_wish, g_chosen;    // chosen: the pace was picked just now and is still to be carried out
static DWORD g_since, g_calmAt;  // last time he was on his way; when a single click during a run makes him walk

static void __fastcall hookClick(void* h, void*, POINT* p, void* target) {
    if ((DWORD)_ReturnAddress() != 0x460E92) return origClick(h, 0, p, target);  // not the mouse
    if (!g_easyRun) {
        origClick(h, 0, p, target);
        if (g_pace == PACE_RUN) g_wish = true, g_calmAt = 0, g_since = GetTickCount();
        return;
    }
    static DWORD last;
    static POINT where;
    DWORD now = GetMessageTime();  // when the button went down, however long the frame took
    bool twice = last && now - last <= GetDoubleClickTime() && abs(p->x - where.x) <= REACH && abs(p->y - where.y) <= REACH;
    last = now | 1, where = *p;
    at<int>(*(void**)0x567394, 0x64) = twice;
    bool ran = runs();
    origClick(h, 0, p, target);
    if (getenv("QFG5_TRACE") && hero())
        logf("click at %ld %ld: to %.1f %.1f %.1f, he is at %.1f %.1f, doing %x", p->x, p->y, at<double>(hero(), 0x3B8), at<double>(hero(), 0x3C0),
             at<double>(hero(), 0x3C8), at<double>(hero(), 0x40), at<double>(hero(), 0x48), at<int>(hero(), DOING));
    if (twice || g_pace == PACE_RUN) g_wish = true, g_calmAt = 0;
    else if (ran) g_wish = true, g_calmAt = (GetTickCount() + GetDoubleClickTime()) | 1;  // perhaps the first of two
    else g_wish = false, g_calmAt = 0;
    g_since = GetTickCount();
}

bool sneaking();

// Running is faster than the game has it and costs more stamina. The game keeps his present speed, in its units per
// millisecond, and sets it anew whenever he starts to run; it takes stamina off a point or a few at a time.
static double g_speed = 1, g_cost = 1, g_walk = 1;  // walking is a little faster too

static void faster() {
    enum { MIND = 0x280, SPEED = 0xA0, STATS = 0x80, STAMINA = 0x50 };
    static const double RUN_SPEED = 0.015, WALK_SPEED = 0.0065;  // swimming is 0.013, sneaking 0.0035
    static void* whose;
    static int had;
    static double owed;
    void *h = hero(), *data = *(void**)0x568088, *stats = data ? at<void*>(data, STATS) : 0, *mind = h ? at<void*>(h, MIND) : 0;
    if (!stats || !mind) {
        whose = 0;
        return;
    }
    int has = at<int>(stats, STAMINA);
    if (runs()) {
        double& speed = at<double>(mind, SPEED);
        if (fabs(speed - RUN_SPEED) < 1e-6) speed = RUN_SPEED * g_speed;
        if (whose == stats && has < had && had - has <= 8) {  // more at once is something else, such as a blow
            owed += (had - has) * (g_cost - 1);
            int more = (int)owed;
            owed -= more;
            if (more) (*(void(__thiscall***)(void*, int))stats)[0x14 / 4](stats, max(0, has - more));
        }
    }
    else if (walking() && !sneaking()) {
        double& speed = at<double>(mind, SPEED);
        if (fabs(speed - WALK_SPEED) < 1e-6) speed = WALK_SPEED * g_walk;
    }
    whose = stats, had = at<int>(stats, STAMINA);
}

// The game's own modes: sneaking, and what it makes of standing and sneaking on certain ground. Running ends sneaking.
enum { KEYS = 0x598, KEY_AHEAD = 1, KEY_SNEAK = 0x4000, BUSY = 0x58C, MAY_NOT = 0x5A0, PLAIN = 0, SNEAKING = 7, PLAIN2 = 0xB, SNEAKING2 = 0xC };
static int mode() {
    void* mind = hero() ? at<void*>(hero(), 0x280) : 0;
    return mind ? at<int>(mind, 0x7C) : -1;
}
static void setMode(int m) {  // what the game does for its sneak key
    void* body = (BYTE*)hero() + BODY;
    (*(void(__thiscall***)(void*, int))body)[0xE4 / 4](body, m);
}
bool sneaking() { return mode() == SNEAKING || mode() == SNEAKING2; }

static bool steerable() {  // the same questions the game asks before it takes a click
    int (*mayNot)() = at<int (*)()>(hero(), MAY_NOT);
    return at<int>(hero(), BUSY) <= 0 && (!mayNot || !mayNot());
}

void choosePace(int pace) { g_pace = pace, g_chosen = true; }

// Puts him back to sneaking after a run or a change of rooms, and keeps up with the game's sneak key.
static void keepPace() {
    static bool wasKey;
    static DWORD upright;  // since when he has not been sneaking though he should
    int m = mode();
    if (m < 0) return;
    bool key = (at<int>(hero(), KEYS) & KEY_SNEAK) != 0, pressed = key && !wasKey;
    DWORD now = GetTickCount();
    wasKey = key;
    if (pressed && (g_wish || runs())) choosePace(PACE_SNEAK);
    if (g_chosen) {
        g_chosen = false;
        g_wish = g_pace == PACE_RUN && walking();
        g_calmAt = 0, g_since = now;
        at<int>(hero(), RUN) = 0;
        if (g_pace != PACE_SNEAK && sneaking()) setMode(PLAIN);
        upright = 0;
        return;
    }
    if (sneaking()) {  // also by the key, or in a saved game
        g_pace = PACE_SNEAK, upright = 0;
        return;
    }
    if (g_pace != PACE_SNEAK) return;
    if (pressed) {
        g_pace = PACE_WALK;
        return;
    }
    if (g_wish || runs() || (m != PLAIN && m != PLAIN2)) upright = 0;
    else if (!upright) upright = now | 1;
    else if (now - upright > 150 && steerable()) {  // by then a press of the key would have been noticed
        at<int>(hero(), RUN) = 0;
        setMode(SNEAKING);
    }
}

// Moving with the arrow keys is another matter: there the game's own option to always run does it, switched on for no
// longer than it takes to move the hero, so that the player's setting stays as it is.
typedef void(__fastcall* MoveFn)(void* body, void* edx);
static MoveFn origMove;
static void __fastcall hookMove(void* body, void*) {
    enum { ALWAYS_RUN = 0xD8 };
    void* options = *(void**)0x5687A4;
    bool mine = g_pace == PACE_RUN && options && hero() && body == (BYTE*)hero() + BODY && (at<int>(hero(), KEYS) & KEY_AHEAD);
    if (!mine) return origMove(body, 0);
    int was = at<int>(options, ALWAYS_RUN);
    at<int>(options, ALWAYS_RUN) = 1;
    origMove(body, 0);
    at<int>(options, ALWAYS_RUN) = was;
}

// Called once per game frame.
void runTick() {
    faster();
    if (!hero() || !animated()) return;
    keepPace();
    if (!g_wish) return;
    DWORD now = GetTickCount();
    if (g_calmAt && (int)(now - g_calmAt) >= 0) {
        g_wish = false, g_calmAt = 0;
        at<int>(hero(), RUN) = 0;
        return;
    }
    if (!walking()) {
        if (at<int>(hero(), DOING) != 0x113 && now - g_since > 400) g_wish = false;  // arrived
        return;
    }
    g_since = now;
    at<int>(hero(), RUN) = 1;
    if (!runs()) {
        void* body = (BYTE*)hero() + BODY;
        (*(void(__thiscall***)(void*, int))body)[0x6C / 4](body, 2);  // what the game does while the run key is held
    }
}

void installRun(const char* ini) {
    g_speed = max(50, min(200, (int)GetPrivateProfileIntA("controls", "RunSpeed", 157, ini))) / 100.0;
    g_walk = max(50, min(200, (int)GetPrivateProfileIntA("controls", "WalkSpeed", 121, ini))) / 100.0;
    g_cost = max(100, min(500, (int)GetPrivateProfileIntA("controls", "RunStamina", 150, ini))) / 100.0;
    static const BYTE code[] = {0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF8};
    g_easyRun = GetPrivateProfileIntA("controls", "EasyRun", 1, ini) != 0;
    if (memcmp((void*)0x4585F0, code, 6)) return logf("click code not recognised");
    origClick = (ClickFn)detour(0x4585F0, (void*)hookClick, 6);
    if (memcmp((void*)0x4AFD80, code, 6)) return logf("movement code not recognised");
    origMove = (MoveFn)detour(0x4AFD80, (void*)hookMove, 6);
}
