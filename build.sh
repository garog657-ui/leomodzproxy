#!/usr/bin/env bash
# Build payload.cpp with MinGW-w64 cross compiler
x86_64-w64-mingw32-g++ -O2 -std=c++17 -mwindows payload.cpp -o payload.exe \
  -lwinhttp -lgdiplus -luser32 -ladvapi32 -lshell32
echo "[OK] payload.exe built"
