#!/bin/bash
# Runs in Git Bash on Windows: signs a package and puts it where every KoochOS looks for updates. This is public at once.
#   publish.sh PACKAGE.deb     a newer version than the one that is there
set -euo pipefail
folder=/f/kooch/kooch-updates; deb=$1; name=kooch-desktop_$(MSYS_NO_PATHCONV=1 wsl.exe -d kooch-fast -u root -- dpkg-deb -f "$(echo "$deb" | sed 's#^/\(.\)/#/mnt/\1/#')" Version | tr -d '\r').deb
[ ! -e "$folder/$name" ] || { echo "$name is there already"; exit 1; }
git -C "$folder" pull -q --ff-only
cp "$deb" "$folder/$name"
MSYS_NO_PATHCONV=1 wsl.exe -d kooch-fast -u root -- bash -c '
  set -e; export GNUPGHOME=$(mktemp -d); trap "gpgconf --kill gpg-agent; rm -rf $GNUPGHOME" EXIT
  gpg --batch --quiet --import /mnt/f/kooch/signing-key/kooch-private.asc
  cd /mnt/f/kooch/kooch-updates; mkdir -p /srv/kooch/tmp/pub; rm -f /srv/kooch/tmp/pub/*
  # the three newest versions stay
  ls kooch-desktop_*.deb | sort -V | head -n -3 | xargs -r rm -f
  bash /mnt/d/kooch-os/iso/package/repository.sh /srv/kooch/tmp/pub "KoochOS updates" kooch-desktop_*.deb
  cp /srv/kooch/tmp/pub/* .; gpgv --keyring ./kooch.gpg InRelease 2>&1 | tail -1'
git -C "$folder" add -A; git -C "$folder" commit -qm "$name"; git -C "$folder" push -q; echo "published $name"
