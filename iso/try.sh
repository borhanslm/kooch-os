#!/bin/bash
# "Try Kooch": opens the newest ISO in a window on Windows (through WSLg), like a separate computer.
# It has its own virtual disk. While that is empty the USB image starts; after an installation the installed system does.
# Nothing here can reach the real disks of the computer.
set -u
OUT=${OUT:-/mnt/f/kooch/out}
HOME_DIR=${WORK:-/srv/kooch}/try
iso=$(ls -v "$OUT"/kooch-*-amd64.iso | tail -1)
mkdir -p "$HOME_DIR"
exec 9> "$HOME_DIR/lock"
flock -n 9 || exit 0   # already open
[ "${1:-}" = new ] && rm -f "$HOME_DIR"/disk.raw "$HOME_DIR"/vars.fd
[ -e "$HOME_DIR/disk.raw" ] || truncate -s 40G "$HOME_DIR/disk.raw"
[ -e "$HOME_DIR/vars.fd" ] || cp /usr/share/OVMF/OVMF_VARS_4M.fd "$HOME_DIR/vars.fd"
modprobe kvm_intel 2>/dev/null || modprobe kvm_amd 2>/dev/null
cores=$(($(nproc) / 2)); ((cores > 4)) && cores=4; ((cores < 1)) && cores=1
export DISPLAY=${DISPLAY:-:0} PULSE_SERVER=${PULSE_SERVER:-unix:/mnt/wslg/PulseServer}
exec qemu-system-x86_64 -name "KoochOS" -machine q35 -accel kvm -accel tcg -cpu max -m 4096 -smp "$cores" \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,file="$HOME_DIR/vars.fd" \
  -drive if=none,id=hd,file="$HOME_DIR/disk.raw",format=raw,discard=unmap -device virtio-blk-pci,drive=hd,bootindex=1 \
  -drive if=none,id=cd,file="$iso",format=raw,media=cdrom,readonly=on -device ide-cd,drive=cd,bootindex=2 \
  -monitor unix:"$HOME_DIR/mon",server,nowait -vga std -display gtk,zoom-to-fit=off,show-menubar=off -device qemu-xhci -device usb-tablet -nic user,model=virtio-net-pci \
  -audiodev pa,id=snd -device intel-hda -device hda-duplex,audiodev=snd > "$HOME_DIR/log" 2>&1
