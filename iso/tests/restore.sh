#!/bin/bash
# kooch-restore on a throw-away Btrfs image, in its own mount namespace.  Run as root in the build machine.
[ -z "$INNER" ] && exec env INNER=1 unshare -m --propagation private bash "$0"
set -e
SRC=$(cd "$(dirname "$0")/.." && pwd)
T=/srv/kooch/tmp/bt; mkdir -p $T/m; which btrfs >/dev/null || apt-get install -y btrfs-progs >/dev/null 2>&1
rm -f $T/img; truncate -s 2G $T/img; mkfs.btrfs -q $T/img; L=$(losetup -f --show $T/img); mount $L $T/m
cd $T/m; for s in @ @home @snapshots; do btrfs -q subvolume create $s; done; mkdir -p @/{etc,boot/grub,.snapshots,home,proc,run,dev,sys,usr,tmp}
echo "UUID=x / btrfs subvol=/@,defaults,noatime 0 0" > @/etc/fstab; echo 'PRETTY_NAME="Test"' > @/etc/os-release; echo k > @/boot/vmlinuz-6.1; echo i > @/boot/initrd.img-6.1; echo good > @/etc/thing; echo photo > @home/photo
cd /; umount $T/m; mount -o subvol=@ $L $T/m; mount -o subvol=@snapshots $L $T/m/.snapshots; mount -o subvol=@home $L $T/m/home
for d in usr dev proc sys; do mount --bind /$d $T/m/$d; done; for l in bin sbin lib lib64; do ln -sfn usr/$l $T/m/$l; done; mount -t tmpfs none $T/m/run
cp "$SRC"/config/includes.chroot_after_packages/usr/sbin/kooch-restore $T/m/tmp/kr; K="chroot $T/m python3 /tmp/kr"
echo "status: $($K status)"; A=$($K make manual); echo "made $A"; echo broken > $T/m/etc/thing; echo newphoto > $T/m/home/photo2
$K list; echo "--- menu"; cat $T/m/boot/grub/kooch-restore.cfg | head -8
$K back $A; echo "--- after back"; mkdir -p $T/top; mount -o subvolid=5 $L $T/top; ls $T/top $T/top/@snapshots; echo "system file: $(cat $T/top/@/etc/thing)"; echo "home: $(ls $T/top/@home)"; cat $T/top/@/etc/fstab; grep -h btrfs $T/top/@snapshots/*/etc/fstab; ls $T/top/@/etc
sync; losetup -d $L; rm -f $T/img
