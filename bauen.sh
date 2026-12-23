#!/bin/bash
# Baut das komplette USB-Abbild: bauen.sh [ORDNER [STUFE [C64-COMMAND.deb]]]. Braucht Ubuntu oder Debian mit root und rund 12 GB Platz.
#   apt install debootstrap xorriso squashfs-tools grub-common mtools dosfstools mono-mcs binutils-mingw-w64-x86-64 imagemagick git wget
set -e
[ "$(id -u)" = 0 ] || { echo "Bitte mit sudo starten."; exit 1; }
H=$(dirname "$(readlink -f "$0")"); W=$(readlink -m "${1:-$H/arbeit}"); V=$(cat "$H/VERSION"); C64=$3; mkdir -p "$W"
if [ -z "$C64" ]; then  # das veröffentlichte Paket, genau in der geprüften Fassung
  { read -r url; read -r sha; } < "$H/c64-command.txt"; C64=$W/c64-command.deb
  echo "$sha  $C64" | sha256sum -c --quiet 2>/dev/null || { wget -nv -O "$C64" "$url"; echo "$sha  $C64" | sha256sum -c --quiet; }
fi
[ -d "$W/rootfs/usr" ] || debootstrap --variant=minbase --components=main,restricted,universe,multiverse --include=ca-certificates,gnupg noble "$W/rootfs" http://archive.ubuntu.com/ubuntu
"$H/01-packages.sh" "$W/rootfs"
"$H/02-configure.sh" "$W/rootfs" "$C64"
"$H/windows/bauen.sh" "$W/stick"
"$H/03-iso.sh" "$W/rootfs" "$W/Neonkern-$V.iso" "${2:-19}" "$W/stick"
