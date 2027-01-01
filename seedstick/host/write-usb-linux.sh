#!/bin/sh
# Write a verified Alpine ISO to a USB device the owner names.
# This erases the named device. It never picks a disk by itself.
set -eu
if [ "$#" -ne 2 ]; then
  echo "usage: $0 /path/to/alpine.iso /dev/sdX" >&2
  echo "List disks first with: lsblk -o NAME,SIZE,MODEL,TRAN" >&2
  exit 1
fi
ISO=$1
DEV=$2
if [ ! -f "$ISO" ]; then
  echo "ISO not found: $ISO" >&2
  exit 1
fi
if [ ! -b "$DEV" ]; then
  echo "not a block device: $DEV" >&2
  exit 1
fi
echo "This will erase $DEV and write $ISO"
lsblk -o NAME,SIZE,MODEL,TRAN "$DEV" || true
printf "Type the device path again to confirm: "
read -r CONFIRM
if [ "$CONFIRM" != "$DEV" ]; then
  echo "confirmation did not match; nothing was written" >&2
  exit 1
fi
if [ "$(id -u)" -ne 0 ]; then
  echo "re-run with sudo after you have confirmed the device" >&2
  exit 1
fi
dd if="$ISO" of="$DEV" bs=4M status=progress conv=fsync
sync
echo "wrote $ISO to $DEV"
echo "Boot that USB on a PC. Apple silicon Macs cannot boot this ISO; use the Mac steps in the guide."
