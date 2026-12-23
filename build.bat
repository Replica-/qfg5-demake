@echo off
setlocal
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul || exit /b 1
cd /d "%~dp0"
if not exist build mkdir build
if not exist dist mkdir dist
cl /nologo /O2 /MT /EHsc /W3 /D_CRT_SECURE_NO_WARNINGS /LD src\qfg5_2d.cpp src\qfg4.cpp src\display.cpp src\battle.cpp src\sound.cpp src\topbar.cpp src\run.cpp src\portraits.cpp src\backgrounds.cpp /Fobuild\ /Fedist\qfg5_2d.dll /link /IMPLIB:build\qfg5_2d.lib user32.lib gdi32.lib d3d9.lib winmm.lib gdiplus.lib || exit /b 1
cl /nologo /O2 /MT /W3 src\launcher.cpp /Fobuild\ /Fedist\qfg5-2d.exe /link /SUBSYSTEM:WINDOWS user32.lib || exit /b 1
if not exist dist\qfg5_2d.ini copy src\qfg5_2d.ini dist\ >nul
if not exist dist\sprites.txt copy src\sprites.txt dist\ >nul
if not exist dist\portraits.txt copy src\portraits.txt dist\ >nul
if not exist dist\topbar.png copy art\topbar.png dist\ >nul
if not exist dist\backgrounds xcopy /i /q art\backgrounds dist\backgrounds >nul
echo Built dist\qfg5-2d.exe
