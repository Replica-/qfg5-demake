// sound.cpp - sounds and music of the battle screen.
//
// Blows, cries, swishes and the music are QFG5's own and go through the game's sound code. The spells are read
// from the player's copy of Quest for Glory 3 (65535.MAP / RESOURCE.AUD).
#include <windows.h>
#include <intrin.h>
#include <mmsystem.h>
#include <stdio.h>
#include <string.h>
#include <algorithm>
#include <map>
#include <vector>
#include "shared.h"

typedef unsigned char u8;
typedef std::vector<u8> Bytes;
template <class T> static T& at(void* p, int off) { return *(T*)((u8*)p + off); }

static bool g_on = true, g_known = true, g_silent, g_trace;
static char g_folder[MAX_PATH];

// ---- the game's mixer ----------------------------------------------------------------------
// It has three kinds of sounds, each with a volume: 0 = effects, 1 = streamed (music, places), 2 = speech.
static void* mixer() { return *(void**)0x568828; }
enum { MIX_MASTER = 0x38, MIX_VOLUME = 0x40, EFFECTS = 0 };
static double volume(int kind) { return at<double>(mixer(), MIX_VOLUME + 8 * kind); }

void playGameSound(int number) {
    if (!g_on || !mixer() || !number) return;
    if (g_trace) logf("battle sound: QFG5 %d", number);
    void* s = ((void*(__cdecl*)(int))0x481C00)(0x28);
    if (!s) return;
    s = ((void*(__thiscall*)(void*, int, int))0x4C0DC0)(s, number, 0);  // deletes itself when it is over
    ((void(__thiscall*)(void*))(*(void***)s)[0x2C / 4])(s);
}

// ---- digital sounds of Quest for Glory 3 ---------------------------------------------------
struct Wave { int rate; std::vector<short> px; };
static std::map<int, Wave> g_waves;

// QFG3 has no recording of the thief's cue, only two notes for the music card: a glockenspiel, notes 94 and 95, a
// sixtieth of a second apart. That is the ring of his blade.
static void ringOfBlade(Wave& w) {
    w.rate = 22050;
    static const double note[2] = {1864.66, 1975.53}, part[3] = {1, 2.756, 5.404}, loud[3] = {1, 0.45, 0.12}, lasts[3] = {0.16, 0.07, 0.03};
    for (int i = 0; i < w.rate * 7 / 10; i++) {
        double s = 0;
        for (int n = 0; n < 2; n++) {
            double t = (double)i / w.rate - n / 60.0;
            for (int k = 0; k < 3 && t >= 0; k++)
                if (note[n] * part[k] < w.rate / 2) s += loud[k] * exp(-t / lasts[k]) * min(1.0, t * 2000) * sin(6.283185307 * note[n] * part[k] * t);
        }
        w.px.push_back((short)(s * 7000));
    }
}

static const Wave* wave3(int number) {
    auto it = g_waves.find(number);
    if (it != g_waves.end()) return it->second.px.empty() ? 0 : &it->second;
    Wave& w = g_waves[number];
    w.rate = 0;
    if (number == HERO_THIEF) return ringOfBlade(w), &w;
    char path[MAX_PATH];
    FILE* f;
    sprintf_s(path, "%s\\65535.MAP", g_folder);
    if (fopen_s(&f, path, "rb")) return 0;
    u8 e[6];
    long where = -1;
    fseek(f, 2, SEEK_SET);
    while (where < 0 && fread(e, 1, 6, f) == 6 && *(WORD*)e != 0xFFFF)
        if (*(WORD*)e == number) where = *(long*)(e + 2);
    fclose(f);
    sprintf_s(path, "%s\\RESOURCE.AUD", g_folder);
    if (where < 0 || fopen_s(&f, path, "rb")) return 0;
    u8 h[13];  // 8D 0B "SOL" 0, rate, flags, size
    fseek(f, where, SEEK_SET);
    if (fread(h, 1, 13, f) == 13 && !memcmp(h + 2, "SOL", 3)) {
        DWORD size = *(DWORD*)(h + 9);
        Bytes d(size < 1 << 20 ? size : 0);
        if (!d.empty()) d.resize(fread(d.data(), 1, d.size(), f));
        w.rate = *(WORD*)(h + 6);
        if (h[8] & 1) {  // differences, two to a byte
            static const int step[16] = {0, 1, 2, 3, 6, 10, 15, 21, -21, -15, -10, -6, -3, -2, -1, 0};
            u8 v = 0x80;
            for (u8 b : d)
                for (int k = 4; k >= 0; k -= 4) v = (u8)(v + step[b >> k & 15]), w.px.push_back((short)((v - 128) * 256));
        } else
            for (u8 b : d) w.px.push_back((short)((b - 128) * 256));
        for (size_t i = 0, n = w.px.size(); i < 200 && i < n; i++) w.px[n - 1 - i] = (short)(w.px[n - 1 - i] * (int)i / 200);  // no click at the end
    }
    fclose(f);
    return w.px.empty() ? 0 : &w;
}

struct Voice { HWAVEOUT out; WAVEHDR head; std::vector<short> px; };
static std::vector<Voice*> g_voices;

static void reap(bool all) {
    for (size_t i = 0; i < g_voices.size();) {
        Voice* v = g_voices[i];
        if (all || v->head.dwFlags & WHDR_DONE) {
            waveOutReset(v->out);
            waveOutUnprepareHeader(v->out, &v->head, sizeof v->head);
            waveOutClose(v->out);
            delete v;
            g_voices.erase(g_voices.begin() + i);
        } else i++;
    }
}

void playSound3(int number) {
    if (!g_on || !mixer()) return;
    const Wave* w = wave3(number);
    if (g_trace) logf("battle sound: QFG3 %d, %d samples", number, w ? (int)w->px.size() : -1);
    reap(false);
    double vol = volume(EFFECTS) * at<double>(mixer(), MIX_MASTER);
    if (!w || g_silent || vol <= 0 || g_voices.size() > 8) return;
    Voice* v = new Voice();
    v->px = w->px;
    for (short& s : v->px) s = (short)(s * min(1.0, vol));
    WAVEFORMATEX f = {WAVE_FORMAT_PCM, 1, (DWORD)w->rate, (DWORD)w->rate * 2, 2, 16, 0};
    if (waveOutOpen(&v->out, WAVE_MAPPER, &f, 0, 0, CALLBACK_NULL)) {
        delete v;
        return;
    }
    v->head.lpData = (LPSTR)v->px.data();
    v->head.dwBufferLength = (DWORD)v->px.size() * 2;
    waveOutPrepareHeader(v->out, &v->head, sizeof v->head);
    waveOutWrite(v->out, &v->head, sizeof v->head);
    g_voices.push_back(v);
}

// ---- music -----------------------------------------------------------------------------------
// The game has five combat tunes, each with an ending for a victory. Its monster manager starts and ends them, but
// it rests while the battle screen is up, so what it has planned is played from here.
enum { MAN_FIRST = 0x08, MAN_TUNE = 0x30, MAN_SPECIAL = 0x38, MAN_DELAY = 0x3C, MAN_NEXT = 0x40, MAN_PLAYING = 0x48 };
static DWORD g_endingAt;

static void* streamed(int number) {
    void* s = ((void*(__cdecl*)(int))0x481C00)(0x28);
    return s ? ((void*(__thiscall*)(void*, int, int))0x4C0DC0)(s, number, 1) : 0;
}
static void start(void* s) { ((void(__thiscall*)(void*))(*(void***)s)[0x2C / 4])(s); }

void combatMusic() {
    void* man = *(void**)0x566540;
    g_endingAt = 0;
    if (!g_known || !man || !mixer() || at<int>(man, MAN_SPECIAL)) return;  // some places have music of their own for it
    if (at<int>(man, MAN_TUNE) < 0) ((void(__thiscall*)(void*, int))0x41DEC0)(man, 1000);  // picks one, fades the place's music
    int next = at<int>(man, MAN_NEXT);
    if (at<int>(man, MAN_TUNE) < 0 || at<int>(man, MAN_DELAY) <= 0 || next <= 0 || at<void*>(man, MAN_PLAYING)) return;
    at<int>(man, MAN_DELAY) = 0;
    void* s = streamed(next);
    if (!s) return;
    at<void*>(man, MAN_PLAYING) = s;
    ((void(__thiscall*)(void*, int))(*(void***)s)[0x40 / 4])(s, -1);  // again and again
    start(s);
    if (g_trace) logf("combat music %d", next);
}

void victoryMusic() {
    void* man = *(void**)0x566540;
    if (!g_known || !man || !mixer() || at<int>(man, MAN_SPECIAL) || at<int>(man, MAN_TUNE) < 0) return;
    void* first = at<void*>(man, MAN_FIRST);
    at<void*>(man, MAN_FIRST) = 0;  // it plays no ending while it finds a monster alive, and the beaten ones still are there
    ((void(__thiscall*)(void*))0x41DF90)(man);
    at<void*>(man, MAN_FIRST) = first;
    at<int>(man, MAN_DELAY) = 0;
    g_endingAt = GetTickCount() + 500 | 1;
}

static void playEnding() {
    void* man = *(void**)0x566540;
    g_endingAt = 0;
    int next = man ? at<int>(man, MAN_NEXT) : 0;
    void* s = next > 0 ? streamed(next) : 0;
    if (!s) return;
    void* events = (u8*)s + 0x10;  // when it is over, the game's own function brings back the music of the place
    ((void(__thiscall*)(void*, void*, int))(*(void***)events)[1])(events, (void*)0x41E0C0, 0);
    start(s);
    if (g_trace) logf("victory music %d", next);
}

void soundTick() {  // the game does this once per frame; sounds that are over are cleared away here
    if (!g_known || !mixer()) return;
    if (g_endingAt && (int)(GetTickCount() - g_endingAt) >= 0) playEnding();
    ((void(__thiscall*)(void*))0x4C09C0)(mixer());
    reap(false);
}

// ---- for finding out which sounds the game uses --------------------------------------------
typedef void*(__fastcall* SoundFn)(void* self, void* edx, int number, int streamed);
static SoundFn origSound;
static void* __fastcall hookSound(void* self, void*, int number, int streamed) {
    logf("sound %d%s from %p", number, streamed ? " streamed" : "", _ReturnAddress());
    return origSound(self, 0, number, streamed);
}

void installSound(const char* ini) {
    char v[8];
    g_silent = GetEnvironmentVariableA("QFG5_HEADLESS", v, sizeof v) && v[0] == '1' && !getenv("QFG5_TESTSOUND");
    g_on = GetPrivateProfileIntA("battle", "Sound", 1, ini) != 0;
    GetPrivateProfileStringA("battle", "QFG3Folder", "D:\\Games\\Quest for Glory 3", g_folder, MAX_PATH, ini);
    g_trace = getenv("QFG5_TRACE") != 0;
    static const u8 code[] = {0x6A, 0xFF, 0x68}, begin[] = {0x56, 0x8B, 0xF1, 0x57}, end[] = {0xA1, 0xB8, 0x65, 0x56, 0x00}, tick[] = {0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF8};
    if (memcmp((void*)0x4C0DC0, code, 3) || memcmp((void*)0x41DEC0, begin, 4) || memcmp((void*)0x41DF90, end, 5) || memcmp((void*)0x4C09C0, tick, 6)) {
        logf("battle sound: game code not recognised");
        g_on = g_known = false;
    } else if (g_trace) origSound = (SoundFn)detour(0x4C0DC0, (void*)hookSound, 7);
}
