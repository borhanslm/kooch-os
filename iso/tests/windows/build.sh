#!/bin/bash
# Builds the test program and its installer on the build machine: build.sh <folder>
set -e
cd "$(dirname "$0")"; out=${1:?}; mkdir -p "$out"
apt-get install -y -qq --no-install-recommends nsis gcc-mingw-w64-i686-win32 icoutils python3-pil > /dev/null
python3 - "$out" <<'P'
import sys; from PIL import Image, ImageDraw
i = Image.new('RGBA', (64, 64)); d = ImageDraw.Draw(i); d.rounded_rectangle((4, 4, 60, 60), 14, fill='#1fb795'); d.line((20, 24, 44, 24), 'white', 5); d.line((20, 36, 38, 36), 'white', 5); i.save(sys.argv[1] + '/notes.ico', sizes=[(64, 64), (32, 32), (16, 16)])
P
echo "1 ICON \"$out/notes.ico\"" | i686-w64-mingw32-windres -o "$out/icon.o"
i686-w64-mingw32-gcc -mwindows -O2 -s -o "$out/notes.exe" notes.c "$out/icon.o" -lshell32 -lole32
makensis -V1 -DOUT="$out" notes.nsi
ls -la "$out"
