#pragma once
#include <windows.h>
#include <map>
#include <vector>

// Sprites read from the player's own copy of Quest for Glory 4 (RESOURCE.MAP / RESOURCE.000).
namespace qfg4 {

struct Cel {
    int w, h, dx, dy;                 // dx, dy: displacement of the anchor (bottom centre)
    std::vector<unsigned char> px;    // palette indices; `skip` and shadow pixels are transparent
    unsigned char skip;
    int art = 0;                      // game, view, loop and cel of a hero's sprite, which may have a painting (painted.cpp)
};
struct Loop {
    bool mirror;
    int source = -1;                  // the loop whose cels these are, when not its own
    std::vector<Cel> cels;
};
struct View {
    unsigned char pal[256][3];
    bool clear[256];                  // colours not to draw: the cyan the game used for shadows
    std::vector<Loop> loops;
};

bool open(const char* folder);
const View* view(int number);         // loaded on first use; null if missing or unreadable

// Characters from the other games: 1 (VGA version), 2 (the VGA remake) or 3.
bool openOther(int game, const char* folder);
const View* viewOf(int game, int number);
enum { FOLK = 10 };                    // "game" of the townspeople who only exist as paintings
const View* folkView(int number);
enum { FOE = 11 };                     // monsters in battle: hero\11-<model>-<animation>-<frame>.png, drawn by tools/townspeople/foe.py
struct FoeArt { const View* view = 0; double ready = 0; std::vector<double> at; };  // ready: height of the first ready frame; at: ground point of loop * 64 + cel, x and y, in the picture's pixels
const FoeArt* foeArt(int number);      // null if there is none
enum { FIELD = 12 };                   // monsters in the rooms, from five sides: hero\12-<model>-<loop>-<cel>.png (tools/townspeople/field.py)
struct FieldMove { int frames, loop; };  // frames of QFG5's own; the first of its five loops: front, front-left, left, back-left, back
struct FieldArt { View view; double unit; int bright, ready, walk; std::map<int, FieldMove> moves; std::vector<double> at; };  // unit: pixels to one of the model's
const FieldArt* fieldArt(int number);  // null if there is none
const View* cleanView(int game, int number);  // without the sparkles and shadow around the figure
enum { STROKE = 12 };                  // frames of the painted swimming
const View* swimView(double tilt);  // tilt: how far he will be raised, in radians; his head stays level
                         // the levitating hero from behind, without sparkles, for swimming
const View* armedView(int kind);  // fighting with a spear, trident, axe or staff; loops: ready, swing, thrust, evade, parry
const View* swimBlow(double tilt, int kind);  // a thrust while swimming
enum { MARGIN = 3 };                   // a painting reaches this many of the sprite's pixels past it on every side
extern bool hdSprites;                 // the painted hero; false = the old sprites everywhere
enum { LOOK_PAINTED, LOOK_SPRITE, LOOKS };
bool heroPainted();                    // he is seen in one of his paintings
extern int heroLook;                   // the hero painted (hero\d\*.png) or as his own sprite, whatever the others are. F8 switches
bool painted(const Cel& c);
struct Painting {                      // one of them on the screen; left, top and the size of a sprite's pixel are of the sprite
    const void* art;
    int w, h;
    bool mirror;
    double left, top, sx, sy, light = 1;
    bool flat = false;                // lying: where the head points, to the right and up the screen, and -1 = to the left
    double hx = 0, hy = 1;
    int side = 1;
    double fade = 0;                  // the lowest rows, in his pixels, that go to black and then to nothing
    Painting(const Cel& c, bool mirror, double left, double top, double sx, double sy);
    bool at(double x, double y, double size, int out[4]) const;  // the colour of a square this large; false = nothing
};
// Lays it on a picture, within r of it. ox, oy: where the picture's first pixel is on the screen. With a depth buffer, z is
// how near he stands.
void draw(const Painting& p, WORD* px, int pitch, RECT r, int ox, int oy, bool is555 = false, WORD* depth = 0, WORD z = 0);
void frameShown();                     // what is drawn from now on belongs to the next frame
std::vector<RECT> finer(const WORD* px, int width, int height);  // the places in this picture that drawFiner improves
void drawFiner(const WORD* px, int width, DWORD* out, int pitch, int k, bool based);  // draws those k times larger
bool picture2(int number, int& w, int& h, std::vector<unsigned short>& px);  // one of QFG2's, 565, F81Fh = transparent

}  // namespace qfg4

// The same for Quest for Glory 3, whose battle art is used by the battle screen.
namespace qfg3 {

bool open(const char* folder);
bool picture(int number, qfg4::View& out);  // also becomes the palette of views that have none; drops loaded views
const qfg4::View* view(int number);

}  // namespace qfg3
