@echo off
REM Build payload.cpp on Windows
REM Run from "x64 Native Tools Command Prompt for VS"
cl /EHsc /std:c++17 /O2 payload.cpp winhttp.lib gdiplus.lib user32.lib advapi32.lib shell32.lib
if %errorlevel%==0 (
    echo [OK] payload.exe built
) else (
    echo [FAIL] build failed
)
