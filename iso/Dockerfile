# Build tools for the ISO, on Debian 13. Everything comes from the official Debian mirror.
FROM node:24-bookworm-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN rm -f /etc/apt/sources.list /etc/apt/sources.list.d/* \
 && printf 'deb http://deb.debian.org/debian trixie main contrib non-free-firmware\ndeb http://deb.debian.org/debian-security trixie-security main contrib non-free-firmware\ndeb-src http://deb.debian.org/debian trixie main\n' > /etc/apt/sources.list \
 && apt-get update && apt-get -y full-upgrade \
 && apt-get install -y --no-install-recommends live-build debootstrap ca-certificates squashfs-tools xorriso \
      mtools dosfstools grub-pc-bin grub-efi-amd64-bin grub-common isolinux syslinux-common cpio file \
      qemu-system-x86 qemu-utils ovmf netpbm zstd kmod libglib2.0-bin python3-pil \
      dpkg-dev qt6-l10n-tools qemu-system-gui ntfs-3g gdisk fdisk
# Needed to build one module of the installer engine with installer/disk-view.patch
RUN apt-get build-dep -y calamares && apt-get install -y ninja-build patch
