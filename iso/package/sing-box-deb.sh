#!/bin/bash
# The package kooch-sing-box: the official sing-box (vendor/sing-box.sh) where Kooch's VPN window finds it.
# A package of its own, so the 30 MB are downloaded once and not with every update of kooch-desktop.
#   sing-box-deb.sh OUT.deb
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
P=$(mktemp -d); trap 'rm -rf "$P"' EXIT; chmod 755 "$P"
bash "$here/../vendor/sing-box.sh" "$P/usr/lib/kooch/sing-box"
version=$(sed -n 's/^VERSION=//p' "$here/../vendor/sing-box.sh")-1
mkdir -p "$P/DEBIAN" "$P/usr/share/doc/kooch-sing-box"
cp "$P/usr/lib/kooch/sing-box/LICENSE" "$P/usr/share/doc/kooch-sing-box/copyright"
cat > "$P/DEBIAN/control" <<CONTROL
Package: kooch-sing-box
Version: $version
Architecture: amd64
Maintainer: KoochOS <updates@kooch.invalid>
Section: net
Priority: optional
Homepage: https://github.com/SagerNet/sing-box
Description: sing-box for the VPN window of KoochOS
 The official sing-box release, used by KoochOS to connect through V2Ray links
 (vless, vmess, trojan, shadowsocks, hysteria2). Source code: the homepage.
CONTROL
find "$P" -type d -exec chmod 755 {} +
dpkg-deb --root-owner-group -Zxz -b "$P" "$1" >/dev/null
echo "$1: $(dpkg-deb -f "$1" Version), $(du -h "$1" | cut -f1)"
