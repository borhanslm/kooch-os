#!/bin/bash
# sing-box (GPL-3.0, https://github.com/SagerNet/sing-box) for V2Ray links in Kooch's VPN window. Not in Debian, so the
# official release is taken, pinned to one version and checked against the fingerprint GitHub publishes for it.
#   sing-box.sh DEST_DIR      leaves DEST_DIR/sing-box and DEST_DIR/LICENSE
set -euo pipefail
VERSION=1.14.9
SHA256=24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33
name=sing-box-$VERSION-linux-amd64
cache=${KOOCH_CACHE:-/srv/kooch/cache}; mkdir -p "$cache" "$1"
f=$cache/$name.tar.gz
if [ ! -s "$f" ] || ! echo "$SHA256  $f" | sha256sum -c --status; then
  curl -fsSL -o "$f.part" "https://github.com/SagerNet/sing-box/releases/download/v$VERSION/$name.tar.gz"
  echo "$SHA256  $f.part" | sha256sum -c --status || { rm -f "$f.part"; echo "sing-box: wrong fingerprint" >&2; exit 1; }
  mv "$f.part" "$f"
fi
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
tar -xzf "$f" -C "$t"
install -m 755 "$t/$name/sing-box" "$1/sing-box"
install -m 644 "$t/$name/LICENSE" "$1/LICENSE"
printf 'sing-box %s, from https://github.com/SagerNet/sing-box/releases/tag/v%s (source code there)\n' "$VERSION" "$VERSION" > "$1/SOURCE"
