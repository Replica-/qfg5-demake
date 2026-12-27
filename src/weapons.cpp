// Which weapons suit the hero, and the pictures of him with those QFG3 did not have.
//   fighter, paladin   swords (with a shield if he likes), axes, spears, the trident
//   thief, wizard      daggers; the wizard his staff
// Only a sword goes with a shield. Whatever is taken up last stays; what does not go with it is put away.
#include "shared.h"
#include <map>
#include <memory>
#include "qfg4.h"

typedef unsigned char u8;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

enum { ITEMS = 0x18AED, LAST_ITEM = 0x18B80, ITEM_ID = 0x14, SLOT_WEAPON = 0x10, SLOT_ARM = 0x14, TYPE_WEAPON = 2, TYPE_SHIELD = 3 };
enum { FIGHTER = 1, WIZARD = 2, THIEF = 4, PALADIN = 8, HERO_STATS = 0x80, STATS_CLASS = 0x160 };

static int typeOf(int id) { return id >= ITEMS && id < LAST_ITEM ? *(short*)(0x50ACA8 + 20 * (id - ITEMS)) : 0; }

int weaponKind(int id) {
    switch (id) {
    case 101110: case 101111: case 101112: case 101113: return WITH_DAGGER;  // plain, magic, poisoned, Slasher
    case 101117: case 101118: case 101119: case 101120: case 101235: return WITH_SPEAR;  // plain, throwing, magic, Wurmbane, barbed
    case 101121: case 101122: case 101123: case 101124: case 101125: return WITH_SWORD;  // plain, magic, paladin's, Ice Diamond, Dragon Slayer
    case 101126: return WITH_TRIDENT;
    case 101127: case 101128: case 101214: return WITH_AXE;  // magic, minotaur's, fine
    case 101237: return WITH_STAFF;
    }
    return WITH_NOTHING;
}

static int heroClass() {
    void *d = *(void**)0x568088, *stats = d ? at<void*>(d, HERO_STATS) : 0;
    return stats ? at<int>(stats, STATS_CLASS) : 0;
}

bool suitsHero(int id) {
    const int c = heroClass(), kind = weaponKind(id);
    if (c != FIGHTER && c != WIZARD && c != THIEF && c != PALADIN) return true;
    const bool strong = c == FIGHTER || c == PALADIN;
    if (typeOf(id) == TYPE_SHIELD) return strong;
    if (kind == WITH_STAFF) return c == WIZARD;
    if (kind == WITH_DAGGER) return !strong;
    return kind == WITH_NOTHING || strong;
}

bool goesWithShield(int id) { return weaponKind(id) == WITH_SWORD || weaponKind(id) == WITH_NOTHING; }

int weaponOut() {
    void *inv = *(void**)0x568054, *w = inv ? at<void*>(inv, SLOT_WEAPON) : 0;
    return w ? at<int>(w, ITEM_ID) : 0;
}

typedef void(__fastcall* EquipFn)(void* inv, void*, void* item, int show);
static EquipFn origEquip;
static void __fastcall hookEquip(void* inv, void*, void* item, int show) {
    const int id = item ? at<int>(item, ITEM_ID) : 0, type = typeOf(id);
    auto putAway = [&](int slot) { ((void(__thiscall*)(void*, void*))(*(void***)inv)[2])(inv, at<void*>(inv, slot)); };
    if ((type == TYPE_WEAPON || type == TYPE_SHIELD) && !suitsHero(id)) {
        const int c = heroClass();
        char s[80];
        sprintf_s(s, "%s is not for a %s.", type == TYPE_SHIELD ? "A shield" : "This weapon", c == WIZARD ? "wizard" : c == THIEF ? "thief" : c == PALADIN ? "paladin" : "fighter");
        topbarNote(s);
        logf("weapons: %d refused, class %d", id, c);
        return;
    }
    void *arm = at<void*>(inv, SLOT_ARM), *out = at<void*>(inv, SLOT_WEAPON);
    if (type == TYPE_WEAPON && !goesWithShield(id) && arm && typeOf(at<int>(arm, ITEM_ID)) == TYPE_SHIELD) putAway(SLOT_ARM);
    if (type == TYPE_SHIELD && out && !goesWithShield(at<int>(out, ITEM_ID))) putAway(SLOT_WEAPON);
    origEquip(inv, 0, item, show);
}

void installWeapons(const char* ini) {
    static const u8 code[] = {0x53, 0x56, 0x57, 0x8B, 0x7C, 0x24, 0x10};
    if (!GetPrivateProfileIntA("battle", "ClassWeapons", 1, ini)) return;
    if (memcmp((void*)0x474910, code, sizeof code)) return logf("weapons: game code not recognised");
    origEquip = (EquipFn)detour(0x474910, (void*)hookEquip, sizeof code);
}

namespace qfg4 {

// The poses of tools/hero/armposes.py, in its order: view, loop and cel of QFG3 that each is made from and stands like.
static const u8 POSES[][3] = {{24, 0, 0}, {24, 1, 0}, {24, 1, 1}, {24, 1, 2}, {24, 1, 3}, {24, 1, 4}, {24, 1, 6}, {24, 2, 0},
                              {24, 2, 1}, {24, 2, 4}, {27, 0, 0}, {27, 0, 1}, {27, 0, 2}, {27, 1, 0}, {27, 1, 1}, {27, 1, 2}};
// Ready, swing, thrust, evade, parry (its second frame is also how he holds it when he has won).
static const std::vector<int> LONG[] = {{0}, {0, 1, 2, 4, 5, 2, 1, 0}, {7, 8, 11, 9, 9, 11, 7, 7}, {10, 11, 12, 12, 11, 10}, {10, 15, 15, 15, 15, 10}};
static const std::vector<int> SHORT[] = {{0}, {0, 1, 2, 3, 4, 6, 6, 0}, {7, 8, 8, 9, 9, 6, 7, 7}, {10, 11, 12, 12, 11, 10}, {13, 14, 15, 15, 14, 10}};

const View* armedView(int kind) {
    static std::map<int, std::unique_ptr<View>> all;
    if (kind < WITH_SPEAR) return 0;
    std::unique_ptr<View>& v = all[kind];
    if (!v) {
        v.reset(new View());
        memset(v->pal, 0, sizeof v->pal);
        memset(v->clear, 0, sizeof v->clear);
        for (const std::vector<int>& poses : kind == WITH_AXE ? SHORT : LONG) {
            Loop loop;
            loop.mirror = false;
            for (int n : poses) {
                const View* from = qfg3::view(POSES[n][0]);
                Cel c;
                c.w = 240, c.h = 140, c.skip = 0;
                const Cel& s = from->loops[POSES[n][1]].cels[POSES[n][2]];
                c.dx = s.dx, c.dy = s.dy, c.art = kind << 24 | n;
                loop.cels.push_back(c);
            }
            v->loops.push_back(loop);
        }
    }
    for (const Loop& l : v->loops)
        for (const Cel& c : l.cels)
            if (!painted(c)) return 0;
    return v.get();
}

const View* swimBlow(double tilt, int kind) {
    static std::map<int, std::unique_ptr<View>> all;
    const int loop = kind == WITH_SPEAR ? 1 : kind == WITH_TRIDENT ? 2 : kind == WITH_DAGGER ? 3 : 0, degrees = (int)(tilt * 57.2958 + 0.5);
    if (!loop || !heroPainted()) return 0;
    std::unique_ptr<View>& v = all[degrees * 4 + loop];
    if (!v) {
        v.reset(new View());
        memset(v->pal, 0, sizeof v->pal);
        memset(v->clear, 0, sizeof v->clear);
        Loop l;
        l.mirror = false;
        for (int n : {0, 0, 1, 2, 2, 1}) {
            Cel c;
            c.w = 80, c.h = 146, c.dx = c.dy = 0, c.skip = 0;  // his own 82 and 32 at either end for the weapon
            c.art = 5 << 24 | degrees << 12 | loop << 6 | n;
            l.cels.push_back(c);
        }
        v->loops.assign(1, l);
    }
    for (const Cel& c : v->loops[0].cels)
        if (!painted(c)) return 0;
    return v.get();
}

}  // namespace qfg4
