#!/bin/sh
# Our own name, while still saying that this is Debian underneath. People see the first two parts of the version.
set -e
v=$(cut -d. -f1-2 /usr/share/kooch/version)
cat > /usr/lib/os-release.kooch <<O
PRETTY_NAME="KoochOS $v (test)"
NAME="KoochOS"
VERSION_ID="$v"
VERSION="$v (test)"
VERSION_CODENAME=trixie
DEBIAN_CODENAME=trixie
ID=kooch
ID_LIKE=debian
O
chmod 644 /usr/lib/os-release.kooch
mv /usr/lib/os-release.kooch /usr/lib/os-release
cp --remove-destination /usr/lib/os-release /etc/os-release
printf 'KoochOS %s \\n \\l\n\n' "$v" > /etc/issue
