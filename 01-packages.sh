#!/bin/bash
# Pakete ins Grundsystem installieren
set -e
R=${1:?rootfs}; H=$(dirname "$(readlink -f "$0")")
# Beim erneuten Bauen stört, was nur auf den Stick gehört, zum Beispiel die Sperre für neue Kerne
[ ! -e $R/usr/share/neonkern/nur-stick ] || (cd $R; xargs rm -f < usr/share/neonkern/nur-stick)
cat > $R/etc/apt/sources.list <<S
deb http://archive.ubuntu.com/ubuntu noble main restricted universe multiverse
deb http://archive.ubuntu.com/ubuntu noble-updates main restricted universe multiverse
deb http://archive.ubuntu.com/ubuntu noble-security main restricted universe multiverse
S
rm -f $R/etc/apt/sources.list.d/ubuntu.sources
cat > $R/etc/apt/apt.conf.d/80neonkern <<S
APT::Install-Recommends "false";
Acquire::Languages "de","en";
S
printf 'Package: snapd\nPin: release *\nPin-Priority: -10\n' > $R/etc/apt/preferences.d/kein-snap
install -D -m 644 $H/overlay/etc/dpkg/dpkg.cfg.d/neonkern $R/etc/dpkg/dpkg.cfg.d/neonkern
# Das Grundsystem kam vor dieser Liste, deshalb hier einmal von Hand
rm -rf $R/etc/legal $R/etc/lsb-release $R/etc/update-motd.d $R/usr/share/pixmaps/ubuntu-logo*
printf '#!/bin/sh\nexit 101\n' > $R/usr/sbin/policy-rc.d; chmod +x $R/usr/sbin/policy-rc.d
for m in proc sys dev dev/pts; do mountpoint -q $R/$m || mount --bind /$m $R/$m; done
mkdir -p $R/run/systemd/resolve; cat /etc/resolv.conf > $R/run/systemd/resolve/stub-resolv.conf
[ -L $R/etc/resolv.conf ] || cp -L /etc/resolv.conf $R/etc/resolv.conf
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
chroot $R bash -c "echo 'keyboard-configuration keyboard-configuration/layoutcode string de' | debconf-set-selections
apt-get update -q && apt-get -y -q dist-upgrade && apt-get install -y -q $(tr '\n' ' ' < $H/packages.txt)"
