#!/bin/bash
# Runs in Git Bash on Windows: signs a package and puts it where every KoochOS looks for updates. This is public at once.
#   publish.sh PACKAGE.deb     kooch-desktop or kooch-sing-box, a newer version than the one that is there
set -euo pipefail
folder=${KOOCH_UPDATES:?Set KOOCH_UPDATES to the updates checkout}
key=${KOOCH_SIGNING_KEY:?Set KOOCH_SIGNING_KEY to the private key file}
distro=${KOOCH_DISTRO:-Debian}
deb=${1:?Expected a .deb file}
src=$(cd "$(dirname "$0")" && pwd)
wsl_run() { MSYS_NO_PATHCONV=1 wsl.exe -d "$distro" -u root -- "$@"; }
linux_path() { wsl_run wslpath -a -u "$(cygpath -aw "$1")" | tr -d '\r'; }
[[ -d "$folder/.git" && -f "$key" && -f "$deb" ]] || exit 1
[[ -z $(git -C "$folder" status --porcelain) ]] || { echo "Use a clean checkout"; exit 1; }
fields=$(wsl_run dpkg-deb -f "$(linux_path "$deb")" Package Version | tr -d '\r')
name=$(echo "$fields" | sed -n 's/^Package: //p')_$(echo "$fields" | sed -n 's/^Version: //p').deb
[ ! -e "$folder/$name" ] || { echo "$name is there already"; exit 1; }
git -C "$folder" pull -q --ff-only
cp "$deb" "$folder/$name"
wsl_run bash -c '
  set -eo pipefail; GNUPGHOME=$(mktemp -d); export GNUPGHOME; trap "gpgconf --kill gpg-agent; rm -rf $GNUPGHOME" EXIT
  gpg --batch --quiet --import "$1"
  cd "$2"; mkdir "$GNUPGHOME/pub"
  # the three newest versions of every package stay
  for p in $(ls *.deb | sed "s/_.*//" | sort -u); do ls ${p}_*.deb | sort -V | head -n -3 | xargs -r rm -f; done
  bash "$3" "$GNUPGHOME/pub" "KoochOS updates" *.deb
  cp "$GNUPGHOME"/pub/* .; gpgv --keyring ./kooch.gpg InRelease 2>&1 | tail -1' _ "$(linux_path "$key")" "$(linux_path "$folder")" "$(linux_path "$src/repository.sh")"
git -C "$folder" add -A; git -C "$folder" commit -qm "$name"; git -C "$folder" push -q; echo "published $name"
