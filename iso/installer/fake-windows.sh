# A disk that looks like a Windows computer, for testing "next to Windows".
# There is no Windows here: only the partitions, the boot files os-prober looks for, and some files to check afterwards.
# usage: win.sh uefi|bios <file>
set -e
kind=$1; D=$2
apt-get install -y -qq ntfs-3g dosfstools gdisk fdisk >/dev/null 2>&1
rm -f $D $D.vars; truncate -s 40G $D
if [ $kind = uefi ]; then
  sgdisk -Z $D >/dev/null 2>&1 || true
  sgdisk -n1:0:+100M -t1:ef00 -c1:"EFI system partition" -n2:0:+16M -t2:0c01 -c2:"Microsoft reserved partition" -n3:0:0 -t3:0700 -c3:"Basic data partition" $D >/dev/null
  big=3
else
  printf 'label: dos\nsize=100M, type=7, bootable\ntype=7\n' | sfdisk -q $D
  big=2
fi
L=$(losetup -fP --show $D); M=/srv/kooch/tmp/w; mkdir -p $M
mkntfs -Q -q -L Windows ${L}p$big
mount -t ntfs-3g ${L}p$big $M
mkdir -p $M/Windows/System32 $M/Users/Ali/Documents "$M/Program Files"
printf 'fake winload' > $M/Windows/System32/winload.exe; printf 'fake' > $M/Windows/System32/ntoskrnl.exe
head -c 300M /dev/urandom > $M/Users/Ali/Documents/photos.bin
echo 'متن مهم' > "$M/Users/Ali/Documents/نامه.txt"
(cd $M && find . -type f -exec sha256sum {} + | sort -k2) > $D.before
umount $M
if [ $kind = uefi ]; then
  mkfs.vfat -F32 ${L}p1 >/dev/null; mount ${L}p1 $M
  mkdir -p $M/EFI/Microsoft/Boot $M/EFI/Boot; printf 'MZ fake bootmgfw' > $M/EFI/Microsoft/Boot/bootmgfw.efi; cp $M/EFI/Microsoft/Boot/bootmgfw.efi $M/EFI/Boot/bootx64.efi
  printf 'BCD W\0i\0n\0d\0o\0w\0s\0 \0001\0000\0' > $M/EFI/Microsoft/Boot/BCD
else
  mkntfs -Q -q -L "System Reserved" ${L}p1; mount -t ntfs-3g ${L}p1 $M
  mkdir -p $M/Boot; printf 'BOOTMGR is compressed' > $M/bootmgr; printf 'W\0i\0n\0d\0o\0w\0s\0 \0001\0000\0' > $M/Boot/BCD
fi
umount $M; losetup -d $L
sfdisk -l $D | tail -5; cat $D.before | cut -c1-12,65-
