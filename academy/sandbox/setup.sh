#!/bin/bash
set -euo pipefail
useradd -m -s /bin/bash learner
rm -f /home/learner/.bash* /home/learner/.profile
if ! command -v sudo >/dev/null; then
  passwd -d root >/dev/null
  install -m 755 /opt/kooch/sudo-shim /usr/local/bin/sudo
else
  echo 'learner ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/learner
fi

# A small offline package repository, so apt is practised for real without a network.
repo=/opt/kooch/repo
mkdir -p "$repo"
make_pkg() { # name, description, script body
  local dir; dir=$(mktemp -d)
  chmod 755 "$dir"
  mkdir -p "$dir/DEBIAN" "$dir/usr/bin"
  printf 'Package: %s\nVersion: 1.0\nArchitecture: all\nMaintainer: Kooch Academy <academy@localhost>\nDescription: %s\n' "$1" "$2" > "$dir/DEBIAN/control"
  printf '#!/bin/bash\n%s\n' "$3" > "$dir/usr/bin/$1"
  chmod 755 "$dir/usr/bin/$1"
  dpkg-deb --root-owner-group -b "$dir" "$repo/$1_1.0_all.deb" >/dev/null
  rm -rf "$dir"
}
make_pkg salam "friendly greeting for practice" 'echo "سلام! این برنامه را خودت نصب کردی."'
make_pkg saat "shows the current time" 'date +%H:%M'
for deb in "$repo"/*.deb; do
  dpkg-deb -f "$deb"
  printf 'Filename: ./%s\nSize: %s\nSHA256: %s\n\n' "$(basename "$deb")" "$(stat -c %s "$deb")" "$(sha256sum "$deb" | cut -d' ' -f1)"
done > "$repo/Packages"
# A Release file tells apt exactly which index exists, so "apt update" prints no confusing errors.
printf 'Suite: kooch\nSHA256:\n %s %s Packages\n' "$(sha256sum "$repo/Packages" | cut -d' ' -f1)" "$(stat -c %s "$repo/Packages")" > "$repo/Release"
rm -f /etc/apt/apt.conf.d/70debconf
rm -rf /etc/apt/sources.list /etc/apt/sources.list.d/* /var/lib/apt/lists/*
echo "deb [trusted=yes] file:$repo ./" > /etc/apt/sources.list.d/kooch.list
echo 'Apt::Cmd::Disable-Script-Warning "true";' > /etc/apt/apt.conf.d/99kooch
