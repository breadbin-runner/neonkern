#!/bin/bash
# Bootfähiges USB-Abbild bauen (BIOS, UEFI 64 Bit mit Secure Boot, UEFI 32 Bit): 03-iso.sh ROOTFS ZIEL.iso [STUFE] [ORDNER]
# ORDNER: zusätzliche Dateien für den Bereich NEONKERN, den auch Windows und Mac sehen
set -e; shopt -s extglob
R=$(readlink -f ${1:?rootfs}); OUT=$(readlink -m ${2:?ziel.iso}); W=$(dirname $R)/iso; LEVEL=${3:-19}; H=$(dirname "$(readlink -f "$0")")
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
rm -rf $W; mkdir -p $W/{live,.disk,boot/grub/{i386-pc,x86_64-efi,i386-efi,fonts,theme},EFI/BOOT}
# Aufräumen
chroot $R apt-get clean
rm -rf $R/var/lib/apt/lists/* $R/var/cache/debconf/*-old $R/var/log/*.log $R/var/log/apt $R/tmp/* $R/root/.cache $R/usr/lib/firmware/nvidia/*/gsp $R/usr/share/man/* $R/usr/share/help/!(C|de) 2>/dev/null || true
# Was beim Bauen nur einmal entstanden ist, darf nicht auf jedem PC gleich sein. Das Zertifikat legt ssl-cert.service beim ersten Start neu an.
rm -f $R/etc/ssl/private/ssl-cert-snakeoil.key $R/etc/ssl/certs/ssl-cert-snakeoil.pem $R/etc/.resolv.conf.systemd-resolved.bak $R/etc/{passwd,group,shadow,gshadow,subuid,subgid}- $R/var/lib/dpkg/{status,diversions,statoverride}-old
chroot $R find -L /etc/ssl/certs -type l -delete
: > $R/etc/machine-id; rm -f $R/var/lib/dbus/machine-id $R/usr/sbin/policy-rc.d
V=$(ls $R/usr/lib/modules | sort -V | tail -1)  # nur der neueste Kern kommt aufs Abbild
for alt in $(ls $R/usr/lib/modules | grep -vxF "$V"); do chroot $R apt-get purge -y -q "linux-*-$alt"; done
chroot $R update-initramfs -u -k $V
cp $R/boot/vmlinuz-$V $W/live/vmlinuz; cp $R/boot/initrd.img-$V $W/live/initrd.img; cp $R/boot/memtest86+x64.bin $R/boot/memtest86+x64.efi $W/boot/
umount -l $R/dev/pts $R/dev $R/sys $R/proc 2>/dev/null || true
rm -f $W/live/filesystem.squashfs
mksquashfs $R $W/live/filesystem.squashfs -noappend -comp zstd -Xcompression-level $LEVEL -b 1M -no-progress -wildcards -e 'boot/vmlinuz*' 'boot/initrd*' 'boot/memtest*' 'proc/*' 'sys/*' 'dev/*' 'run/*' 'tmp/*' | grep -E 'size|Filesystem'
echo "Neonkern $(cat $H/VERSION)" > $W/.disk/info
cp $R/usr/share/neonkern/grub/* $W/boot/grub/theme/
cp $H/startmenue.cfg $W/boot/grub/grub.cfg; grub-script-check $W/boot/grub/grub.cfg
G=$R/usr/lib/grub
cp $G/i386-pc/*.{mod,lst} $W/boot/grub/i386-pc/; cp $G/x86_64-efi/*.{mod,lst} $W/boot/grub/x86_64-efi/; cp $G/i386-efi/*.{mod,lst} $W/boot/grub/i386-efi/
grub-mkimage -d $G/i386-pc -O i386-pc-eltorito -p /boot/grub -o $W/boot/grub/i386-pc/eltorito.img biosdisk iso9660 part_msdos search
# UEFI: signierter Shim und GRUB von Ubuntu, dazu eine unsignierte 32-Bit-Fassung für frühe Tablets und Macs
cp $R/usr/lib/shim/shimx64.efi.signed.latest $W/EFI/BOOT/BOOTX64.EFI
cp $R/usr/lib/shim/mmx64.efi $W/EFI/BOOT/mmx64.efi
cp $G/x86_64-efi-signed/gcdx64.efi.signed $W/EFI/BOOT/grubx64.efi
printf 'search --file --set=root /.disk/info\nset prefix=($root)/boot/grub\nconfigfile $prefix/grub.cfg\n' > $W/../embed.cfg
grub-mkimage -d $G/i386-efi -O i386-efi -c $W/../embed.cfg -p /boot/grub -o $W/EFI/BOOT/BOOTIA32.EFI part_msdos part_gpt fat iso9660 search search_fs_file configfile normal linux all_video gfxterm gfxmenu png font echo test boot regexp
# Aufteilung wie bei Ubuntu mit GPT. Der Startbereich ist ein gewöhnliches FAT-Laufwerk, das auch Windows und Mac zeigen.
# Das Abbild selbst können beide nicht lesen. Als Linux-Partition bieten sie es nicht zum Formatieren an.
rm -f $W/../efi.img; truncate -s 20M $W/../efi.img; mkfs.vfat -F 16 -n NEONKERN $W/../efi.img >/dev/null
mcopy -s -i $W/../efi.img $W/EFI ::/; [ -z "$4" ] || mcopy -s -i $W/../efi.img "$4"/* ::/
cat $G/i386-pc/boot_hybrid.img > $W/../mbr.img
xorriso -as mkisofs -quiet -r -V NEONKERN_SYSTEM -J -joliet-long -o $OUT \
  --grub2-mbr $W/../mbr.img --protective-msdos-label -partition_cyl_align off -partition_offset 16 --mbr-force-bootable -no-pad \
  -iso_mbr_part_type af3dc60f838472478e793d69d8477de4 -append_partition 2 a2a0d0ebe5b9334487c068b6b72699c7 $W/../efi.img -appended_part_as_gpt \
  -c boot.catalog -b boot/grub/i386-pc/eltorito.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot $W
ls -la $W/live $OUT
