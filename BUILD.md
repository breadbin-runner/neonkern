# Neonkern selbst bauen

[English](#build-neonkern-yourself)

Du brauchst Ubuntu oder Debian mit root-Rechten, eine Internetverbindung und rund 12 GB freien Platz. Am besten nimmst du dafür einen virtuellen PC, denn das Skript bindet Ordner ein und installiert Pakete in ein eigenes Grundsystem.

```sh
sudo apt install debootstrap xorriso squashfs-tools grub-common mtools dosfstools mono-mcs binutils-mingw-w64-x86-64 imagemagick git wget
sudo ./bauen.sh
```

Danach liegen im Ordner `arbeit` das Abbild `Neonkern-VERSION.iso` und das Paket `neonkern_VERSION_all.deb`. Mit `sudo ./bauen.sh /anderer/ordner 6` baust du woanders und packst schneller, dafür wird das Abbild etwas größer. Eine eigene Fassung von C64 Command gibst du als dritten Wert mit.

## So ist es aufgebaut

| Datei | Aufgabe |
| --- | --- |
| `bauen.sh` | ruft alle Schritte der Reihe nach auf |
| `01-packages.sh`, `packages.txt` | holt Programme und Treiber aus den Paketquellen von Ubuntu 24.04 |
| `02-configure.sh`, `paket.sh` | baut das Paket `neonkern` und installiert es zusammen mit C64 Command |
| `03-iso.sh`, `startmenue.cfg` | packt das System und macht das Abbild startfähig: altes BIOS, UEFI mit Secure Boot und UEFI mit 32 Bit |
| `04-quellen.sh` | holt den Quellcode aller Pakete im Abbild |
| `c64-command.txt` | Adresse und Prüfsumme des eingebauten C64 Command |
| `overlay/` | Inhalt des Pakets `neonkern`, darunter die Oberfläche in `usr/lib/neonkern` |
| `overlay-live/` | was nur auf dem Stick gilt, zum Beispiel das Einrichten für den portablen Betrieb |
| `windows/` | `Neonkern.exe` (C#) und die Kurzanleitung für den Stick |

Die Oberfläche ist in Python mit GTK 3 geschrieben: `shell.py` zeichnet Schreibtisch und Leiste, `settings.py` die Einstellungen, `c64.py` den Lader, `knips.py` das Bildschirmfoto, `live.py` den Hintergrund. `installer.py` ist das Fenster des Installers, `install-backend` die Arbeit dahinter. Alles, was besondere Rechte braucht, läuft über `admin`.

## Prüfen

| Befehl | Was er prüft |
| --- | --- |
| `python3 pruefe-texte.py` | findet deutsche Texte ohne englische Übersetzung |
| `sudo python3 pruefe-abbild.py arbeit/Neonkern-*.iso` | startet das Abbild in zwei virtuellen PCs, einmal mit UEFI und einmal mit altem BIOS. Braucht `qemu-system-x86` und `ovmf`. |
| `windows/test/firmware.py` | prüft mit einer Testfassung von `Neonkern.exe`, ob der einmalige Start vom Stick die Firmware richtig einstellt |
| `windows/test/ps.sh`, `nachbau.ps1` | spielen Windows, damit sich die PowerShell-Schritte ohne echten PC testen lassen |

## Neue Ausgabe

1. Versionsnummer in `VERSION` ändern und `CHANGELOG.md` ergänzen. Die Links in `README.md` zeigen auf die Version.
2. Auf GitHub eine Version mit dem Namen `v` plus Versionsnummer veröffentlichen, zum Beispiel `v1.3.0-beta.2`. Eine Beta wird als **Pre-release** markiert.
3. GitHub baut das Abbild, startet es zur Probe in zwei virtuellen PCs und hängt es mit Update-Paket, Quellcode und Prüfsummen an die Version.

Installierte Systeme finden die neue Version von selbst. Eine Beta wird nur dort angeboten, wo schon eine Beta läuft.

---

# Build Neonkern yourself

You need Ubuntu or Debian with root access, an internet connection and about 12 GB of free space. A virtual PC is the best place for it, because the script mounts folders and installs packages into a base system of its own.

```sh
sudo apt install debootstrap xorriso squashfs-tools grub-common mtools dosfstools mono-mcs binutils-mingw-w64-x86-64 imagemagick git wget
sudo ./bauen.sh
```

The folder `arbeit` then contains the image `Neonkern-VERSION.iso` and the package `neonkern_VERSION_all.deb`. `sudo ./bauen.sh /other/folder 6` builds somewhere else and packs faster, but the image gets a little bigger. A third value lets you use your own build of C64 Command.

The names of files and the comments in the code are German. The table above lists every step: `01` to `04` install the packages, build the `neonkern` package, make the image and collect the source code. The desktop is written in Python with GTK 3 and lives in `overlay/usr/lib/neonkern`. `Neonkern.exe` in `windows/` is written in C#.

To release a new version, change `VERSION` and publish a GitHub release named `v` plus that version. GitHub then builds the image, starts it in two virtual PCs and attaches it together with the update package, the source code and the checksums.
