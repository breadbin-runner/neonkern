#!/bin/bash
# Quellcode aller Pakete im Abbild holen: 04-quellen.sh ROOTFS ORDNER
# Ergebnis: Neonkern-VERSION-packages.txt und Neonkern-VERSION-source-1.tar, -2.tar ... mit je höchstens 1,9 GB, denn mehr als 2 GB nimmt GitHub nicht an.
# Gleich nach dem Bauen aufrufen. Ubuntu behält auf dem Server nur die neueste Fassung.
set -e
R=$(readlink -f "${1:?rootfs}"); Z=$(readlink -m "${2:?ordner}"); Q=$R/tmp/quellen; N="$Z/Neonkern-$(cat "$(dirname "$(readlink -f "$0")")/VERSION")"; mkdir -p "$Z" $Q/{lists/partial,cache/archives/partial,src}
trap 'umount $R/proc 2>/dev/null; rm -rf $Q' EXIT; mountpoint -q $R/proc || mount -t proc proc $R/proc
mkdir -p $R/run/systemd/resolve; cat /etc/resolv.conf > $R/run/systemd/resolve/stub-resolv.conf
sed 's/^deb /deb-src /' $R/etc/apt/sources.list > $Q/sources.list; chmod -R a+rwX $Q
chroot $R dpkg-query -W -f='${Package}\t${Version}\t${source:Package}\t${source:Version}\n' > "$N-packages.txt"
cut -f3,4 "$N-packages.txt" | sort -u | awk -F'\t' '$1 != "neonkern" && $1 != "cyberpunk-c64-command" {print $1 "=" $2}' > $Q/liste
chroot $R bash -e <<'C'
cd /tmp/quellen/src; printf 'Dir::Etc::sourcelist "/tmp/quellen/sources.list";\nDir::Etc::sourceparts "-";\nDir::State::lists "/tmp/quellen/lists";\nDir::Cache "/tmp/quellen/cache";\nAcquire::Retries "5";\n' > ../apt.conf
export APT_CONFIG=/tmp/quellen/apt.conf; apt-get update -q; xargs -a ../liste -n 50 apt-get source -q --download-only --only-source
C
python3 - $Q "$N" <<'P'
import collections, os, sys, tarfile
q, ziel = sys.argv[1:]; teile = collections.defaultdict(list)
for f in sorted(os.listdir(q + "/src")): teile[f.split("_")[0]].append(f)
fehlt = {l.split("=")[0] for l in open(q + "/liste")} - set(teile)
if fehlt: sys.exit(f"Ohne Quellcode: {sorted(fehlt)}")
n, voll, t = 0, 9e9, None
def root(i): i.uid = i.gid = 0; i.uname = i.gname = "root"; return i
for name, dateien in teile.items():
    size = sum(os.path.getsize(f"{q}/src/{f}") + 1024 for f in dateien)
    if voll + size > 1.9e9:
        if t: t.close()
        n += 1; voll = 0; t = tarfile.open(f"{ziel}-source-{n}.tar", "w")
    voll += size
    for f in dateien: t.add(f"{q}/src/{f}", f"source/{f}", filter=root)
t.close(); print(len(teile), "Quellpakete in", n, "Archiven")
P
