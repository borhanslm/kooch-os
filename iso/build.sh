#!/bin/bash
# Runs as root on Debian 13 (see README.md). Results go to $OUT, scratch files to $WORK (about 10 GB, ext4).
set -euo pipefail

SRC=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-/mnt/f/kooch/out}
WORK=${WORK:-/srv/kooch}
VERSION=0.9
export TMPDIR=$WORK/tmp
mkdir -p "$OUT" "$WORK/lb" "$TMPDIR"

# Downloaded packages in cache/ survive between builds; everything else starts clean.
cd "$WORK/lb"
# A failed build can leave /dev or /proc mounted inside chroot: unmount first, never delete across mounts.
awk -v d="$WORK/lb/" 'index($2, d) == 1 {print $2}' /proc/mounts | sort -r | xargs -r -n1 umount
rm -rf --one-file-system config auto local chroot binary .build
# Left behind when the power goes out during a build.
find cache -maxdepth 2 -name '.lock' -delete 2>/dev/null || true
rm -f .lock

lb config noauto \
  --distribution trixie \
  --archive-areas "main contrib non-free-firmware" \
  --mirror-bootstrap http://deb.debian.org/debian/ \
  --mirror-binary http://deb.debian.org/debian/ \
  --architectures amd64 \
  --linux-flavours amd64 \
  --apt-recommends false \
  --debian-installer none \
  --firmware-chroot false \
  --memtest none \
  --binary-images iso-hybrid \
  --bootloaders grub-pc,grub-efi \
  --chroot-squashfs-compression-type zstd \
  --iso-application "KoochOS" \
  --iso-volume "KOOCH_${VERSION/./_}" \
  --image-name kooch \
  --bootappend-live "boot=live components quiet splash loglevel=3 vt.global_cursor_default=0 username=kooch user-fullname=Kooch hostname=kooch locales=fa_IR.UTF-8 keyboard-layouts=us,ir keyboard-options=grp:alt_shift_toggle,lv3:ralt_alt timezone=Asia/Tehran"

cp -r "$SRC"/config/. config/
chmod +x config/hooks/normal/*.hook.chroot
# live-build deletes every compiled Python file and every icon cache to make the image smaller. Then every Python
# program (Kooch's windows, the installer, Python itself) is compiled again at each start, because a person cannot
# write next to system files, and GTK programs look through every icon. Both cost seconds on a slow laptop.
rm -f config/hooks/normal/9000-remove-gnome-icon-cache.hook.chroot config/hooks/normal/9010-remove-python-pyc.hook.chroot
root=config/includes.chroot_after_packages

# Look and layout, generated from iso/theme. Colours start from Debian's arc-theme package.
T=$TMPDIR/theme
rm -rf "$T"
mkdir -p "$T/res" "$T/out"
cd "$T"
apt-get download arc-theme
dpkg-deb -x arc-theme_*.deb arc
(apt-get download fonts-vazirmatn && dpkg-deb -x fonts-vazirmatn_*.deb font)
grub-mkfont -s 19 -o vazir.pf2 $(find font -name Vazirmatn-Medium.ttf | head -1)
cp arc/usr/share/doc/arc-theme/copyright arc/usr/share/themes/Arc-Dark/
gres=$(readlink -f arc/usr/share/themes/Arc-Dark/gtk-3.0/gtk.gresource)
for p in $(gresource list "$gres"); do
  gresource extract "$gres" "$p" > "res/$(basename "$(dirname "$p")")__$(basename "$p")"
done
python3 -W ignore "$SRC/theme/build_theme.py" arc/usr/share/themes/Arc-Dark res out
cd "$WORK/lb"
mkdir -p $root/usr/share/backgrounds/kooch $root/usr/share/kooch/l10n
cp -r "$T/out/usr" $root/
cp "$SRC/theme/dawn.jpg" "$SRC/theme/day.jpg" $root/usr/share/backgrounds/kooch/
cp -r "$SRC"/l10n/*.py "$SRC"/l10n/*.txt "$SRC"/l10n/qm $root/usr/share/kooch/l10n/
cp "$SRC/package/identity.sh" $root/usr/share/kooch/
cp "$T/out/boot-splash.png" config/bootloaders/grub-pc/splash.png
cp "$T/out/select_c.png" "$T/vazir.pf2" config/bootloaders/grub-pc/live-theme/
# Boot menu of the installed computer: the same picture and colours as the USB stick.
mkdir -p $root/usr/share/grub/themes/kooch
cp "$T/out/boot-splash.png" $root/usr/share/grub/themes/kooch/splash.png
cp "$T/out/select_c.png" "$T/vazir.pf2" $root/usr/share/grub/themes/kooch/
sed 's#"../splash.png"#"splash.png"#' config/bootloaders/grub-pc/live-theme/theme.txt > $root/usr/share/grub/themes/kooch/theme.txt

# Plain Persian and English words for the installer pages that belong to the engine.
# The sentences come from the source of the same Calamares version that gets installed.
I=$TMPDIR/calamares
rm -rf "$I"
mkdir -p "$I/ts" $root/usr/share/calamares/lang
(cd "$I" && apt-get source --download-only calamares && dpkg-source -x calamares_*.dsc src)
python3 "$SRC/installer/words.py" "$I/src/lang" "$I/ts"
LC_ALL=C.UTF-8 /usr/lib/qt6/bin/lrelease -silent "$I"/ts/calamares_fa.ts "$I"/ts/calamares_en.ts
cp "$I"/ts/*.qm $root/usr/share/calamares/lang/

# The disk picture in the installer is painted by the engine, so that one module is built with our patch.
# Rebuilt only when the patch or the Calamares version changes.
# boot-layout.patch: the unencrypted /boot of partition.conf is made only when the disk is encrypted.
key=$(cat "$SRC/installer/disk-view.patch" "$SRC/installer/boot-layout.patch" "$I"/calamares_*.dsc | sha256sum | cut -c1-16)
module=$WORK/engine-$key.so
if [ ! -s "$module" ]; then
  (cd "$I/src" && patch -p1 < "$SRC/installer/disk-view.patch" && patch -p1 < "$SRC/installer/boot-layout.patch")
  cmake -S "$I/src" -B "$I/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_SYSCONFDIR=/etc -DWITH_QT6=ON
  ninja -C "$I/build" calamares_viewmodule_partition
  strip -o "$module" "$I/build/src/modules/partition/libcalamares_viewmodule_partition.so"
fi
mkdir -p $root/usr/lib/x86_64-linux-gnu/calamares/modules/partition
cp "$module" $root/usr/lib/x86_64-linux-gnu/calamares/modules/partition/libcalamares_viewmodule_partition.so

find $root -type f -exec chmod 644 {} +
chmod 755 $root/usr/bin/* $root/usr/sbin/* $root/etc/grub.d/* $root/etc/initramfs-tools/hooks/*
find $root -type d -exec chmod 755 {} +

# Where KoochOS itself gets its updates. The folder iso/repository holds kooch.sources and kooch.gpg once there is such a place.
if [ -s "$SRC/repository/kooch.sources" ]; then
  install -Dm644 "$SRC/repository/kooch.sources" $root/etc/apt/sources.list.d/kooch.sources
  install -Dm644 "$SRC/repository/kooch.gpg" $root/usr/share/keyrings/kooch.gpg
fi
# Everything of our own becomes one package, so an installed computer can get a newer one. The last hook installs it.
bash "$SRC/package/build.sh" "$PWD/$root" "$VERSION.$(date +%Y%m%d.%H%M)" "$TMPDIR/kooch-desktop.deb"
mkdir -p $root/usr/share/kooch && cp "$TMPDIR/kooch-desktop.deb" $root/usr/share/kooch/
# sing-box comes in a package of its own (package/sing-box-deb.sh); kooch-desktop depends on it.
bash "$SRC/package/sing-box-deb.sh" $root/usr/share/kooch/kooch-sing-box.deb
cp "$TMPDIR/kooch-desktop.deb" "$OUT/"

# Every package waits until it is really written to the disk, which takes most of the time of a build. While building,
# nothing has to survive a power cut, so inside the image those waits are skipped. The last hook takes this away again.
apt-get install -y -qq --no-install-recommends libeatmydata1 > /dev/null
pre=config/includes.chroot_before_packages
mkdir -p $pre/usr/lib/x86_64-linux-gnu $pre/etc
cp -L /usr/lib/x86_64-linux-gnu/libeatmydata.so* $pre/usr/lib/x86_64-linux-gnu/ 2>/dev/null
mv "$(ls $pre/usr/lib/x86_64-linux-gnu/libeatmydata.so* | head -1)" $pre/usr/lib/x86_64-linux-gnu/libeatmydata-build.so
rm -f $pre/usr/lib/x86_64-linux-gnu/libeatmydata.so*
echo /usr/lib/x86_64-linux-gnu/libeatmydata-build.so > $pre/etc/ld.so.preload

lb build

name=kooch-$VERSION-amd64
cp kooch-amd64.hybrid.iso "$OUT/$name.iso"
cp chroot.packages.live "$OUT/packages.txt"
(cd "$OUT" && sha256sum "$name.iso" > "$name.iso.sha256")
du -sh --apparent-size chroot | cut -f1 > "$OUT/installed-size.txt"
ls -lh "$OUT"
