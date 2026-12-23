#!/bin/bash
# Neonkern und C64 Command ins Grundsystem installieren: 02-configure.sh ROOTFS C64-COMMAND.deb
set -e
R=${1:?rootfs}; C64=${2:?c64-command.deb}; H=$(dirname "$(readlink -f "$0")")
[ -e $R/usr/sbin/policy-rc.d ] || { printf '#!/bin/sh\nexit 101\n' > $R/usr/sbin/policy-rc.d; chmod +x $R/usr/sbin/policy-rc.d; }
sed -i 's/^ENABLED=.*/ENABLED=no/' $R/etc/ufw/ufw.conf  # sonst greifen die Pakete beim Einrichten in die Firewall des Baurechners
P=$(dirname "$(readlink -f $R)")/neonkern_$(cat "$H/VERSION")_all.deb  # liegt neben dem Grundsystem und kommt so auch in den Release
"$H/paket.sh" "$R" "$P"; cp "$P" $R/root/neonkern.deb; cp "$C64" $R/root/c64.deb
mkdir -p $R/run/systemd/resolve; cat /etc/resolv.conf > $R/run/systemd/resolve/stub-resolv.conf
chroot $R /bin/bash -e <<'C'
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
userdel -rf dev 2>/dev/null || true
sed -i 's/^# *\(de_DE.UTF-8\|en_US.UTF-8\)/\1/' /etc/locale.gen; locale-gen >/dev/null
printf 'LANG=de_DE.UTF-8\n' > /etc/default/locale
printf 'XKBMODEL="pc105"\nXKBLAYOUT="de"\nXKBVARIANT=""\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > /etc/default/keyboard
ln -sf /usr/share/zoneinfo/Europe/Berlin /etc/localtime; echo Europe/Berlin > /etc/timezone
echo neonkern > /etc/hostname; printf '127.0.0.1 localhost\n127.0.1.1 neonkern\n::1 localhost ip6-localhost ip6-loopback\n' > /etc/hosts
dpkg --force-all --purge neonkern 2>/dev/null || true  # beim erneuten Bauen wie eine Erstinstallation behandeln
apt-get update -q; apt-get install -y -q --reinstall /root/neonkern.deb /root/c64.deb; rm /root/neonkern.deb /root/c64.deb
sed -i 's/^ENABLED=.*/ENABLED=yes/' /etc/ufw/ufw.conf
id neon >/dev/null 2>&1 || useradd -m -s /bin/bash -c Neonkern -G sudo,adm,cdrom,plugdev,netdev,lpadmin,audio,video neon
passwd -d neon >/dev/null; passwd -l root >/dev/null
systemctl -q disable NetworkManager-wait-online.service e2scrub_reap.service 2>/dev/null || true
systemctl -q enable NetworkManager lightdm bluetooth ufw systemd-resolved systemd-timesyncd
systemctl -q set-default graphical.target
C
# Was nur auf dem Stick gilt. Der Installer entfernt genau diese Dateien wieder.
cp -a --no-preserve=ownership "$H/overlay-live/." "$R/"; chmod 440 $R/etc/sudoers.d/neon-live
(cd "$H/overlay-live"; find . -type f | cut -c3-; echo usr/share/neonkern/nur-stick) > $R/usr/share/neonkern/nur-stick
