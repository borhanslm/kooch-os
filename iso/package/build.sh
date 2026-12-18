#!/bin/bash
# Makes the package "kooch-desktop" from the files of KoochOS itself, so that they can be updated like everything else.
#   build.sh ROOT VERSION OUT.deb     ROOT is the finished tree of build.sh; what goes into the package is moved out of it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$1; version=$2; out=$3
P=$(mktemp -d); trap 'rm -rf "$P"' EXIT
chmod 755 "$P"; mkdir "$P/DEBIAN"

# These belong to the installer, to the USB stick or to the person, never to an update.
stay='^\./(etc/calamares|usr/lib/calamares|usr/share/calamares|usr/lib/x86_64-linux-gnu/calamares|usr/lib/live|usr/share/kooch/installer|etc/default/keyboard)'
(cd "$root" && find . \( -type f -o -type l \) | grep -vE "$stay" > "$P/DEBIAN/list")
(cd "$root" && tar -cf - --owner=0 --group=0 -T "$P/DEBIAN/list") | tar -xf - -C "$P"
(cd "$root" && tr '\n' '\0' < "$P/DEBIAN/list" | xargs -0 rm -f && find . -type d -empty -delete)
rm "$P/DEBIAN/list"
printf '%s\n' "$version" > "$P/usr/share/kooch/version"
find "$P" -type d -exec chmod 755 {} +

news=$(python3 - "$here/news.json" <<'PY'
import json, sys
print(json.dumps(json.load(open(sys.argv[1], encoding='utf-8'))[:3], ensure_ascii=False, separators=(',', ':')))
PY
)
cat > "$P/DEBIAN/control" <<C
Package: kooch-desktop
Version: $version
Architecture: all
Maintainer: KoochOS
Section: metapackages
Priority: optional
Installed-Size: $(du -sk "$P/usr" "$P/etc" | awk '{s+=$1} END {print s}')
Depends: python3, python3-pyqt6, python3-gi, plasma-desktop, pciutils, mokutil, fwupd, libglib2.0-bin, libcanberra-pulse, libpipewire-0.3-common, plymouth, plymouth-themes, kooch-sing-box
Kooch-News: $news
Description: KoochOS itself: the desktop, its programs and its Persian words
 Menu, calendar, store, guide, go-back button, internet window and the look of KoochOS.
C
install -m 755 "$here/postinst" "$P/DEBIAN/postinst"
install -m 644 "$here/triggers" "$P/DEBIAN/triggers"
dpkg-deb --root-owner-group -Zxz --build "$P" "$out" > /dev/null
