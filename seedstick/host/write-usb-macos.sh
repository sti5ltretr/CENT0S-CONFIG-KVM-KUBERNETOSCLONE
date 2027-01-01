#!/bin/sh
# Write a verified Alpine ISO to a USB disk the owner names, for booting a PC.
# Apple silicon Macs do not boot this ISO. Use diskutil list first.
set -eu
if [ "$#" -ne 2 ]; then
  echo "usage: $0 /path/to/alpine.iso /dev/diskN" >&2
  echo "List disks first with: diskutil list" >&2
  exit 1
fi
ISO=$1
DEV=$2
if [ ! -f "$ISO" ]; then
  echo "ISO not found: $ISO" >&2
  exit 1
fi
echo "This will erase $DEV and write $ISO"
diskutil list "$DEV"
printf "Type the device path again to confirm: "
read -r CONFIRM
if [ "$CONFIRM" != "$DEV" ]; then
  echo "confirmation did not match; nothing was written" >&2
  exit 1
fi
diskutil unmountDisk "$DEV"
RAW=$(printf "%s" "$DEV" | sed 's#/dev/disk#/dev/rdisk#')
sudo dd if="$ISO" of="$RAW" bs=4m
sync
diskutil eject "$DEV"
echo "wrote $ISO to $DEV"
