#!/bin/bash
# Puts packages into a folder that apt can read, signed with the key of KoochOS.
#   repository.sh FOLDER KEY-ID PACKAGE.deb...     the private key must be in this machine's gpg
# The folder can then be copied to any web server as it is.
set -euo pipefail
out=$1; key=$2; shift 2
mkdir -p "$out"; cp "$@" "$out/"; cd "$out"
dpkg-scanpackages --multiversion . > Packages 2> /dev/null
gzip -9kf Packages
{ printf 'Origin: KoochOS\nLabel: KoochOS\nSuite: stable\nCodename: kooch\nArchitectures: amd64 all\nDate: %s\nSHA256:\n' "$(LC_ALL=C date -Ru)"
  for f in Packages Packages.gz; do printf ' %s %s %s\n' "$(sha256sum $f | cut -d' ' -f1)" "$(stat -c%s $f)" $f; done; } > Release
gpg --batch --yes -u "$key" --clearsign -o InRelease Release
gpg --batch --yes -u "$key" -abs -o Release.gpg Release
gpg --batch --yes --export "$key" > kooch.gpg
