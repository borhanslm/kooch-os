#!/bin/bash
# ساختن صفحه‌ی «زبان کوچ» برای تنظیمات (روی دبیان ۱۳ با بسته‌های توسعه‌ی KDE) و گذاشتنش در جای نصب.
#   apt-get install cmake extra-cmake-modules g++ qt6-base-dev qt6-declarative-dev libkf6kcmutils-dev libkf6coreaddons-dev
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
b=$(mktemp -d); trap 'rm -rf "$b"' EXIT
cmake -S "$here" -B "$b" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr > /dev/null
cmake --build "$b" -j"$(nproc)" > /dev/null
dest="$here/../../config/includes.chroot_after_packages/usr/lib/x86_64-linux-gnu/qt6/plugins/plasma/kcms/systemsettings"
mkdir -p "$dest"
install -m 644 -s "$b"/bin/plasma/kcms/systemsettings/kcm_kooch_language.so "$dest/" 2>/dev/null || install -m 644 "$(find "$b" -name kcm_kooch_language.so | head -1)" "$dest/"
strip --strip-unneeded "$dest/kcm_kooch_language.so"
ls -la "$dest/kcm_kooch_language.so"
