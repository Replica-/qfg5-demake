#pragma once
#include <windows.h>
#include <vector>

extern bool g_enabled;  // 2D sprites on or off
void logf(const char* fmt, ...);
const char* besideDll(const char* name);  // the full path of a file next to this DLL; valid until the next call
bool writeCode(DWORD addr, const void* bytes, int n);
void makeBranch(BYTE* out, BYTE op, DWORD from, const void* to);
// Redirects a function whose first n bytes are whole, position-independent instructions.
void* detour(DWORD addr, void* hook, int n);
extern int g_heroAs;    // for tests
extern int g_foeAs;     // for tests: every monster in the rooms is shown as this one; 0 = as itself
void installDisplay(const char* dir, const char* ini);

extern int g_w;
extern bool g_tall;                     // rooms fill the screen's height; the game's bar at the bottom is gone
inline int sideWidth() { return (g_w - 640) / 2; }  // what a wide picture has on each side of the game's own 640 columns
                         // width of the game's screen; the height is always 480
// display.cpp, for the battle screen
void freezeGame(bool on);               // stops the game's clock
void hurryGame(int ms);                 // puts the game's clock forward
void showPicture(const WORD* px);       // g_w x 480, 565 on screen, paced like a game frame
void copyScreen(WORD* px);              // what the game last showed
void toGamePoint(LPARAM b, int& x, int& y);
HWND gameWindow();
void pressKey(int vk, bool down);
void gameMouse(UINT m, int x, int y);   // a mouse message for the game alone, in its own 640 columns
void rightClick();                      // in the middle of the game's screen

// the engine's own model functions, past our sprite hooks
typedef void(__fastcall* ModelFn)(void* model, void* edx);
extern ModelFn origTransform, origDraw;

void wholeScreen(bool on);              // what is drawn next counts its columns from the screen's left edge

// overland.cpp
void installOverland(const char* dir, const char* ini);
bool overlandShown();                   // the map of Marete fills the screen
extern int g_mapX, g_mapY;              // for tests: he goes to this place of it
void overlandGone();
bool fineOverland(const WORD* px, int width, int height, DWORD* out, int pitch, int k);

// screens.cpp: rooms where the view stands still and changes when he comes to its edge
void installScreens(const char* ini);
extern bool g_screens;
void screensBefore(void* view);         // around the game's drawing of a room
void screensAfter();

// sound.cpp
void installSound(const char* ini);
void soundTick();                       // once per frame of the battle
void playGameSound(int number);         // one of QFG5's
void playSound3(int number);            // one of QFG3's
enum { HERO_FIGHTER = 946, HERO_FLAME, HERO_WIZARD, HERO_THIEF };  // what it plays as it presents the three classes
void combatMusic();                     // the game's, for as long as the fight lasts
void victoryMusic();                    // and its ending

// battle.cpp
void installBattle(const char* dir, const char* ini);
bool battleTick();                      // called once per game frame; true = it has shown a picture instead of the game's

extern DWORD g_cheerFrom;  // when the hero began to celebrate in the field; 0 = he does not (qfg5_2d.cpp)
extern DWORD g_deadFrom;   // when he began to fall down dead there; 0 = alive
bool heroDead();
bool showsPart(void* skel, int part);    // that part of a model is not hidden
extern int g_room;  // number of the room being shown (qfg5_2d.cpp)

// weapons.cpp
enum { WITH_NOTHING, WITH_DAGGER, WITH_SWORD, WITH_SPEAR = 6, WITH_TRIDENT, WITH_AXE, WITH_STAFF };  // from 6: also the number of his pictures
void installWeapons(const char* ini);
int weaponKind(int item);
bool suitsHero(int item);               // a weapon or shield, for his class
bool goesWithShield(int item);
int weaponOut();                        // the item in his hand, 0 = none

// topbar.cpp
void topbarNote(const char* text);      // a few words under the bar for some seconds

// qfg5_2d.cpp
void nextLook(int look);                // which painting of the hero is seen (F8)

// portraits.cpp
void installPortraits(const char* dir, const char* ini);

// boxes.cpp
void installBoxes(const char* dir, const char* ini);

// run.cpp
void installRun(const char* ini);
extern bool g_easyRun;
enum { PACE_WALK, PACE_RUN, PACE_SNEAK };
extern int g_pace;                      // how the hero moves after a single click
void choosePace(int pace);
bool sneaking();
void runTick();                         // called once per game frame

// backgrounds.cpp
bool fineRoom(const WORD* px, int width, int height, DWORD* out, int pitch, int k);  // the room from its painting (backgrounds.cpp)
const DWORD* fineRoomAt(int x, int y, WORD colour);
int fineRoomPitch();
void fineRoomCovered(const RECT& r, int width);
bool loadPicture(const char* file, int& w, int& h, std::vector<DWORD>& px);
void installBackgrounds(const char* dir, const char* ini);

// topbar.cpp
void installTopbar(const char* dir, const char* ini);
bool topbarShown();
void topbarDraw(WORD* px);
enum { SLOTS = 9, SLOT = 40 };          // the game's quick slots for things to use, and their size
const WORD* slotPicture(int i);         // rows are g_w apart; 0 = nothing in that slot, or the game shows it itself (display.cpp)
bool topbarOn();                        // there is one, and it shows the time
bool topbarMouse(UINT m, int x, int y, WPARAM buttons);

// talk.cpp
void installTalk(const char* ini);
bool talkShown();                       // called once per game frame: somebody speaks
void talkDraw(WORD* px);

// title.cpp
void installTitle(const char* dir, const char* ini);
bool titleShown();                      // called once per game frame: the main menu is open
void titleDraw(WORD* px);

// chooser.cpp
void installChooser(const char* dir, const char* ini);
bool chooserWanted();                   // the game's page for new characters is open
bool chooserShown();                    // called once per game frame
void chooserDraw(WORD* px);
bool chooserMouse(UINT m, int x, int y);  // these two: true = the game should not see it
bool chooserKey(UINT m, WPARAM key);
