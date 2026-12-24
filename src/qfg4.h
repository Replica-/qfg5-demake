#pragma once
#include <vector>

// Sprites read from the player's own copy of Quest for Glory 4 (RESOURCE.MAP / RESOURCE.000).
namespace qfg4 {

struct Cel {
    int w, h, dx, dy;                 // dx, dy: displacement of the anchor (bottom centre)
    std::vector<unsigned char> px;    // palette indices; `skip` and shadow pixels are transparent
    unsigned char skip;
};
struct Loop {
    bool mirror;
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
const View* cleanView(int game, int number);  // without the sparkles and shadow around the figure
const View* swimView(double tilt);  // tilt: how far he will be raised, in radians; his head stays level
                         // the levitating hero from behind, without sparkles, for swimming
bool picture2(int number, int& w, int& h, std::vector<unsigned short>& px);  // one of QFG2's, 565, F81Fh = transparent

}  // namespace qfg4

// The same for Quest for Glory 3, whose battle art is used by the battle screen.
namespace qfg3 {

bool open(const char* folder);
bool picture(int number, qfg4::View& out);  // also becomes the palette of views that have none; drops loaded views
const qfg4::View* view(int number);

}  // namespace qfg3
