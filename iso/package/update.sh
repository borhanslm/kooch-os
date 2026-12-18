#!/bin/bash
# A newer package without a whole new image: the last package, with today's files of this repository on top.
#   update.sh OLD.deb NEW.deb     (runs as root on Debian; the theme and the words of the installer need a full build)
set -euo pipefail
src=$(cd "$(dirname "$0")/.." && pwd); D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
dpkg-deb -x "$1" "$D"
cp -r "$src"/config/includes.chroot_after_packages/. "$D/"; cp -r "$src"/l10n/*.py "$src"/l10n/*.txt "$src"/l10n/qm "$D/usr/share/kooch/l10n/"; cp "$src/package/identity.sh" "$D/usr/share/kooch/"
find "$D" -name __pycache__ -prune -exec rm -rf {} +
find "$D" -type f -exec chmod 644 {} +; chmod 755 "$D"/usr/bin/* "$D"/usr/sbin/* "$D"/etc/grub.d/* "$D"/etc/initramfs-tools/hooks/*
bash "$src/package/build.sh" "$D" "$(sed -n 's/^VERSION=//p' "$src/build.sh").$(date +%Y%m%d.%H%M)" "$2"
