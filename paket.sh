#!/bin/bash
# Paket „neonkern“ bauen: paket.sh ROOTFS ZIEL.deb
# Bilder, Symbole und GRUB-Schriften entstehen im Grundsystem, denn dort liegen Schriften und Bibliotheken.
set -e
R=${1:?rootfs}; OUT=$(readlink -m "${2:?ziel.deb}"); H=$(dirname "$(readlink -f "$0")"); V=$(cat "$H/VERSION"); S=$(PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$H/overlay/usr/lib/neonkern" python3 -c "import quelle, sys; print(quelle.pretty(sys.argv[1]))" $V); DV=${V/-/"~"}; D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
cp -a --no-preserve=ownership "$H/overlay/." "$R/"; cp "$H/art.py" "$R/root/art.py"
for m in proc sys dev dev/pts; do mountpoint -q $R/$m || mount --bind /$m $R/$m; done
chroot "$R" env LC_ALL=C.UTF-8 sh -e <<'C'
fc-cache -f
/usr/lib/neonkern/apply.py system
python3 /root/art.py; rm /root/art.py
F=$(fc-match -f '%{file}' 'JetBrains Mono:bold')
for s in 14 16 18; do grub-mkfont -s $s -o /usr/share/neonkern/grub/jb$s.pf2 "$F"; done
sed 's/Startet in %d Sekunden/Starts in %d seconds/' /usr/share/neonkern/grub/theme.txt > /usr/share/neonkern/grub/theme-en.txt
rm -rf /usr/lib/neonkern/__pycache__; python3 -m compileall -q --invalidation-mode checked-hash /usr/lib/neonkern
C
cp -a --no-preserve=ownership "$H/overlay/." "$D/"
for d in lib/neonkern share/neonkern share/plymouth/themes/neonkern share/icons/Neonkern share/themes/Neonkern; do mkdir -p "$D/usr/$d"; cp -a --no-preserve=ownership "$R/usr/$d/." "$D/usr/$d/"; done
rm -f "$D/usr/share/icons/Neonkern/icon-theme.cache"
# Was nur auf den Stick gehört, liegt beim erneuten Bauen schon im Grundsystem. Im Paket würde das nächste Update es vom Stick löschen.
(cd "$H/overlay-live"; find . -type f) | (cd "$D"; xargs rm -f usr/share/neonkern/nur-stick)
chmod -R u=rwX,go=rX "$D"; mkdir "$D/DEBIAN"
install -D -m 644 "$H/COPYRIGHT" "$D/usr/share/doc/neonkern/copyright"
cat > "$D/DEBIAN/control" <<S
Package: neonkern
Version: $DV
Architecture: all
Protected: yes
Maintainer: Breadbin Runner <breadbin-runner@users.noreply.github.com>
Installed-Size: $(du -sk "$D" | cut -f1)
Depends: $(sed '/^#/d' "$H/abhaengig.txt" | tr -s ' \n' '\n' | paste -sd, | sed 's/,/, /g')
Conflicts: xfce4-screenshooter
Section: x11
Priority: optional
Description: Neonkern desktop
 Desktop, settings, installer and look of Neonkern, a compact system for
 every computer. Cyberpunk C64 Command Edition.
S
cat > "$D/DEBIAN/preinst" <<'S'
#!/bin/sh
set -e
# Der Name des Systems soll Updates von Ubuntu überstehen
case "$1" in install|upgrade) dpkg-divert --package neonkern --quiet --rename --divert /etc/os-release.ubuntu --add /etc/os-release ;; esac
S
cat > "$D/DEBIAN/postinst" <<S
#!/bin/sh
set -e
[ "\$1" = configure ] || exit 0
cp -r /usr/share/neonkern/etc/. /etc/  # Vorgaben für Dateien, die anderen Paketen gehören
cat > /etc/os-release <<E
PRETTY_NAME="Neonkern $S"
NAME="Neonkern"
VERSION_ID="${V%%-*}"
VERSION="$S"
VERSION_CODENAME=noble
ID=neonkern
ID_LIKE="ubuntu debian"
UBUNTU_CODENAME=noble
LOGO=neonkern
HOME_URL="https://github.com/breadbin-runner/neonkern"
SUPPORT_URL="https://github.com/breadbin-runner/neonkern#hilfe"
BUG_REPORT_URL="https://github.com/breadbin-runner/neonkern/issues"
E
printf 'Neonkern $S \\\\n \\\\l\n\n' > /etc/issue
t=/usr/share/plymouth/themes/neonkern/neonkern.plymouth
update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth \$t 200 >/dev/null
update-alternatives --set default.plymouth \$t >/dev/null
gtk-update-icon-cache -qf /usr/share/icons/Neonkern
# Der Dateitausch bleibt aus, bis man ihn in den Einstellungen einschaltet
[ -n "\$2" ] || for u in smbd nmbd samba-ad-dc wsdd-server; do systemctl -q disable --now \$u 2>/dev/null || true; done
systemctl -q disable --now motd-news.timer 2>/dev/null || true  # holt sonst täglich Nachrichten von Ubuntu
update-initramfs -u
[ ! -e /boot/grub/grub.cfg ] || update-grub
S
chmod 755 "$D"/DEBIAN/p*inst; dpkg-deb --root-owner-group -Zxz -b "$D" "$OUT"
