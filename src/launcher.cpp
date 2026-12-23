// Starts QfG5.exe and loads qfg5_2d.dll into it. The game folder is never modified.
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fail(const char* what) {
    char msg[400];
    sprintf_s(msg, "%s (error %lu)", what, GetLastError());
    if (!GetEnvironmentVariableA("QFG5_HEADLESS", 0, 0)) MessageBoxA(0, msg, "QFG5 2D", MB_ICONERROR);
    return 1;
}

// Usage: qfg5-2d.exe [--headless script.txt] [--script script.txt]
int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int) {
    char dir[MAX_PATH], ini[MAX_PATH], dll[MAX_PATH], game[MAX_PATH], exe[MAX_PATH];
    GetModuleFileNameA(0, dir, MAX_PATH);
    *strrchr(dir, '\\') = 0;
    sprintf_s(ini, "%s\\qfg5_2d.ini", dir);
    sprintf_s(dll, "%s\\qfg5_2d.dll", dir);
    GetPrivateProfileStringA("launcher", "GameFolder", "D:\\Games\\qfg5\\Quest for Glory 5", game, MAX_PATH, ini);
    sprintf_s(exe, "%s\\QfG5.exe", game);
    if (GetFileAttributesA(dll) == INVALID_FILE_ATTRIBUTES) return fail("qfg5_2d.dll is missing");
    if (GetFileAttributesA(exe) == INVALID_FILE_ATTRIBUTES)
        return fail("QfG5.exe not found: set GameFolder in qfg5_2d.ini");

    for (int i = 1; i < __argc; i++) {
        bool headless = !strcmp(__argv[i], "--headless");
        if (headless) SetEnvironmentVariableA("QFG5_HEADLESS", "1");
        if ((headless || !strcmp(__argv[i], "--script")) && i + 1 < __argc) {
            char full[MAX_PATH];
            GetFullPathNameA(__argv[++i], MAX_PATH, full, 0);
            SetEnvironmentVariableA("QFG5_SCRIPT", full);
        }
    }

    STARTUPINFOA si = {sizeof si};
    PROCESS_INFORMATION pi;
    if (!CreateProcessA(exe, 0, 0, 0, FALSE, CREATE_SUSPENDED, 0, game, &si, &pi)) return fail("Could not start the game");

    // kernel32 is at the same address in every 32-bit process of a session.
    void* mem = VirtualAllocEx(pi.hProcess, 0, MAX_PATH, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    HANDLE t = 0;
    DWORD loaded = 0;
    if (mem && WriteProcessMemory(pi.hProcess, mem, dll, strlen(dll) + 1, 0))
        t = CreateRemoteThread(pi.hProcess, 0, 0,
                               (LPTHREAD_START_ROUTINE)GetProcAddress(GetModuleHandleA("kernel32"), "LoadLibraryA"),
                               mem, 0, 0);
    if (t) {
        WaitForSingleObject(t, 15000);
        GetExitCodeThread(t, &loaded);
    }
    if (!loaded || loaded == STILL_ACTIVE) {
        int rc = fail("Could not load qfg5_2d.dll into the game");
        TerminateProcess(pi.hProcess, 1);
        return rc;
    }
    ResumeThread(pi.hThread);
    return 0;
}
