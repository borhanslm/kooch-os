#!/bin/bash
# Runs in Git Bash on Windows: signs a package and puts it where every KoochOS looks for updates. This is public at once.
#   publish.sh PACKAGE.deb     kooch-desktop or kooch-sing-box, a newer version than the one that is there
set -euo pipefail
folder=/f/kooch/kooch-updates; deb=$1
fields=$(MSYS_NO_PATHCONV=1 wsl.exe -d kooch-fast -u root -- dpkg-deb -f "$(echo "$deb" | sed 's#^/\(.\)/#/mnt/\1/#')" Package Version | tr -d '\r')
name=$(echo "$fields" | sed -n 's/^Package: //p')_$(echo "$fields" | sed -n 's/^Version: //p').deb
[ ! -e "$folder/$name" ] || { echo "$name is there already"; exit 1; }
git -C "$folder" pull -q --ff-only
cp "$deb" "$folder/$name"
MSYS_NO_PATHCONV=1 wsl.exe -d kooch-fast -u root -- bash -c '
  set -e; export GNUPGHOME=$(mktemp -d); trap "gpgconf --kill gpg-agent; rm -rf $GNUPGHOME" EXIT
  gpg --batch --quiet --import /mnt/f/kooch/signing-key/kooch-private.asc
  cd /mnt/f/kooch/kooch-updates; mkdir -p /srv/kooch/tmp/pub; rm -f /srv/kooch/tmp/pub/*
  # the three newest versions of every package stay
  for p in $(ls *.deb | sed "s/_.*//" | sort -u); do ls ${p}_*.deb | sort -V | head -n -3 | xargs -r rm -f; done
  bash /mnt/d/kooch-os/iso/package/repository.sh /srv/kooch/tmp/pub "KoochOS updates" *.deb
  cp /srv/kooch/tmp/pub/* .; gpgv --keyring ./kooch.gpg InRelease 2>&1 | tail -1'
git -C "$folder" add -A; git -C "$folder" commit -qm "$name"; git -C "$folder" push -q; echo "published $name"
