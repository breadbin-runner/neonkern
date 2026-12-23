<h1 align="center"><picture>
  <source media="(prefers-reduced-motion: reduce)" srcset=".github/images/neonkern.png">
  <img src=".github/images/neonkern-animated.png" width="100%" alt="Neonkern, C64 Command Edition">
</picture></h1>

<p align="center">
  <strong>Neonkern 1.3 Beta 2</strong><br>
  Das System für alle Rechner &nbsp;·&nbsp; One system for every computer
</p>

<p align="center">
  <a href="https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/Neonkern-1.3.0-beta.2.iso"><img src=".github/images/download-stick.png" width="256" alt="Download: USB-Abbild / USB image (.iso), 1.2 GB"></a>
  <a href="https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/neonkern_1.3.0-beta.2_all.deb"><img src=".github/images/download-update.png" width="256" alt="Download: Update für / for Neonkern 1.x (.deb)"></a>
  <a href="https://github.com/breadbin-runner/cyberpunk-c64-command-modern"><img src=".github/images/download-disk.png" width="256" alt="Cyberpunk C64 Command Modern: Windows, macOS, Linux"></a>
</p>

<p align="center">
  <a href="https://github.com/breadbin-runner/neonkern/releases/tag/v1.3.0-beta.2"><strong>Download 1.3 Beta 2</strong></a> &nbsp; / &nbsp;
  <a href="#deutsch"><strong>Deutsch</strong></a> &nbsp; / &nbsp;
  <a href="#english"><strong>English</strong></a> &nbsp; / &nbsp;
  <a href="https://github.com/breadbin-runner/neonkern/issues">Feedback</a>
</p>

## Deutsch

**Neonkern** ist ein kompaktes Betriebssystem für PCs mit 64-Bit-Prozessor, auch für ältere. Es startet vom USB-Stick, leuchtet wie eine Pegelanzeige bei Nacht und hat [Cyberpunk C64 Command Modern](https://github.com/breadbin-runner/cyberpunk-c64-command-modern) fest eingebaut. Zum Kennenlernen musst du nichts installieren: Stick einstecken, starten, ausprobieren.

> [!WARNING]
> **Sichere deine Dateien, bevor du Neonkern installierst.** Beim Beschreiben wird der USB-Stick komplett gelöscht. Wählst du im Installer **Ganze Festplatte löschen**, ist danach alles auf dieser Festplatte weg. Neonkern ist eine Beta. Bisher lief es auf einem echten Notebook und in virtuellen PCs.

**Los geht’s** · [Drei Wege](#drei-wege) · [Stick beschreiben](#stick-beschreiben) · [Vom Stick starten](#vom-stick-starten) · [Neben Windows installieren](#neben-windows-installieren)<br>
**Mehr erfahren** · [Rundgang](#rundgang) · [Updates](#updates) · [Hilfe](#hilfe) · [Datenschutz](#datenschutz) · [Lizenzen und Quellcode](#lizenzen-und-quellcode)

### Drei Wege

| | Ausprobieren | Portabel | Installieren |
| --- | --- | --- | --- |
| **Neonkern läuft** | vom Stick | vom Stick | von der Festplatte |
| **Neonkern merkt sich** | nichts | Programme, WLAN, Einstellungen und Dateien | alles |
| **Dein Windows** | bleibt, wie es ist | bleibt, wie es ist | bleibt daneben oder wird gelöscht, du entscheidest |
| **USB-Stick** | ab 2 GB | ab 8 GB | ab 2 GB |
| **Festplatte** | nicht nötig | nicht nötig | ab 8 GB, neben Windows ab 20 GB |

**Fang mit „Ausprobieren“ an.** Der **Systemcheck** auf dem Schreibtisch zeigt dir gleich, ob Bild, Ton und WLAN an deinem PC funktionieren. Neonkern schreibt dabei nichts auf die Festplatte. Im Dateimanager kommst du trotzdem an die Laufwerke des PCs heran. Was du dort löschst, ist wirklich gelöscht.

<p align="center">
  <a href=".github/images/de-check.png"><img src=".github/images/de-check.png" width="388" alt="Der Systemcheck mit grünen Häkchen für Grafik, Bildschirm, WLAN, Ton und weitere Geräte"></a>
</p>

Der PC braucht einen 64-Bit-Prozessor von Intel oder AMD und mindestens 1 GB Arbeitsspeicher. Zum Surfen und für C64 Command sollten es 2 GB sein. Auf PCs mit ARM-Prozessor und auf Macs mit Apple-Chip läuft Neonkern nicht.

### Stick beschreiben

1. Lade [Neonkern-1.3.0-beta.2.iso](https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/Neonkern-1.3.0-beta.2.iso) (1,2 GB) und vergleiche die Datei mit [SHA256SUMS.txt](https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/SHA256SUMS.txt).
2. Schreib das Abbild mit einem dieser Programme auf einen USB-Stick. **Dabei wird der Stick gelöscht.**

| Dein Computer | Programm | So geht es |
| --- | --- | --- |
| Windows, Mac, Linux | [balenaEtcher](https://etcher.balena.io) | Abbild wählen, Stick wählen, starten. **Unsere Empfehlung.** |
| Windows | [Rufus](https://rufus.ie/de/) | Fragt Rufus nach dem Modus, nimm **DD**. Im anderen Modus fehlt der Platz für den portablen Betrieb. |
| Windows, Mac, Linux | [Raspberry Pi Imager](https://www.raspberrypi.com/software/) | Wähle in der Liste der Systeme ganz unten ein eigenes Abbild. |
| Linux und Neonkern | **Laufwerke** (GNOME Disks) | Stick auswählen, dann im Menü **Laufwerksabbild wiederherstellen …** |

Geprüft ist Neonkern bisher mit balenaEtcher. Klappt es bei dir mit einem anderen Programm, freuen wir uns über eine kurze [Rückmeldung](https://github.com/breadbin-runner/neonkern/issues). Die ISO nur zu entpacken oder auf den Stick zu kopieren reicht nicht. Ist der Stick fertig, zeigen Windows und Mac darauf das kleine Laufwerk **NEONKERN** mit dem Programm für Windows und einer Kurzanleitung.

### Vom Stick starten

**Mit einer Taste.** Schalte den PC ein und drück sofort mehrmals die Taste für sein Startmenü. Wähle dort den USB-Stick.

| Acer | Asus | Dell | Fujitsu | HP | Lenovo | MSI | Toshiba | Mac mit Intel-Chip |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| F12 | Esc oder F8 | F12 | F12 | F9 | F12 | F11 | F12 | Wahltaste |

**Aus Windows heraus.** Öffne auf dem Laufwerk **NEONKERN** das Programm `Neonkern.exe` und klicke auf **Einmal vom Stick starten**. Beim ersten Mal warnt Windows, weil das Programm nicht signiert ist. Klicke auf **Weitere Informationen** und dann auf **Trotzdem ausführen**.

<p align="center">
  <a href=".github/images/de-stick.png"><img src=".github/images/de-stick.png" width="388" alt="Startmenü des Sticks mit den Punkten Ausprobieren, Portabel starten und Neonkern installieren"></a>
  <a href=".github/images/de-start.png"><img src=".github/images/de-start.png" width="388" alt="Schreibtisch von Neonkern mit geöffnetem Startmenü und allen Programmen"></a>
</p>

**Portabel** richtet den Stick beim ersten Start ein. Dabei entsteht auch das Laufwerk **DATEN**, auf das Windows, Mac und Neonkern zugreifen können. Von da an startet der Stick von selbst portabel. Fahr Neonkern herunter, bevor du ihn abziehst. Der Stick hat kein Passwort und ist nicht verschlüsselt, also pass gut auf ihn auf.

### Neben Windows installieren

Das geht mit Windows 10 und 11 auf PCs, die per UEFI starten. Das sind die meisten ab etwa 2012.

1. **Sichern.** Kopiere wichtige Dateien auf ein anderes Laufwerk. Ist C: verschlüsselt, notiere den BitLocker-Schlüssel von [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey).
2. **Platz machen.** Öffne `Neonkern.exe` auf dem Stick und wähle **Neben Windows installieren**. Das Programm prüft den PC, verkleinert C:, schaltet den Schnellstart aus und startet einmal vom Stick. BitLocker macht für zwei Neustarts Pause.
3. **Installieren.** Der Installer öffnet sich von selbst. Wähle die Festplatte und **Neben Windows installieren**, danach Benutzername und Passwort.
4. **Fertig.** Beim Einschalten erscheint ein Menü mit Neonkern und Windows. Unter **Einstellungen → System** legst du fest, welches von selbst startet.

<p align="center">
  <a href=".github/images/de-windows.png"><img src=".github/images/de-windows.png" width="388" alt="Der Installer mit der Auswahl zwischen Neben Windows installieren und Ganze Festplatte löschen"></a>
</p>

**Neonkern allein auf dem PC.** Starte vom Stick, klicke auf **Installieren** und wähle **Ganze Festplatte löschen**. Das geht auch auf alten PCs mit BIOS.

### Rundgang

**Der Hintergrund spielt mit.** Läuft Musik, schlagen die Pegel auf dem Schreibtisch im Takt aus. Du hast fünf Neonfarben zur Auswahl, und C64 Command übernimmt sie gleich mit.

<p align="center">
  <a href=".github/images/de-schreibtisch.png"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset=".github/images/de-schreibtisch.png">
    <img src=".github/images/de-farben.png" width="780" alt="Neonkern mit C64 Command in den Farben Cyan, Magenta, Gelb, Grün und Violett">
  </picture></a>
</p>

**C64 Command ist eingebaut.** Ein Klick auf dem Schreibtisch, und du steuerst deinen C64 Ultimate. Neue Versionen lädt ein C64-Bildschirm von GitHub, vom USB-Stick oder aus dem Download-Ordner, auch ältere. Im **C64-Modus** startet die App nach dem Anmelden gleich im Vollbild.

<p align="center">
  <a href=".github/images/de-c64.png"><img src=".github/images/de-c64.png" width="388" alt="Livebild mit Command OS in Cyberpunk C64 Command Modern"></a>
  <a href=".github/images/de-lader.png"><img src=".github/images/de-lader.png" width="388" alt="Der C64-Ladebildschirm lädt eine neue Version von C64 Command"></a>
</p>

**Alles für den Alltag.** Browser, Textverarbeitung, Tabellen, Notizen, PDF, Bilder, Musik, Videos, Drucker und Scanner sind dabei. Unter **Einstellungen → Programme** holst du mit einem Klick zum Beispiel Firefox, LibreOffice, VLC oder GIMP dazu.

**Knips.** Die Taste **Druck** friert den Bildschirm ein. Zieh einen Rahmen, und das Bild liegt in der Zwischenablage. **Windows + V** zeigt die letzten Texte und Bilder.

<p align="center">
  <a href=".github/images/de-knips.png"><img src=".github/images/de-knips.png" width="388" alt="Knips mit einem aufgezogenen Rahmen über dem Livebild"></a>
  <a href=".github/images/de-dateitausch.png"><img src=".github/images/de-dateitausch.png" width="388" alt="Einstellungen mit dem Ordner zum Dateitausch im Heimnetz"></a>
</p>

**Dateitausch und Nachtlicht.** Gib einen Ordner frei, den Mac und Windows-PC in deinem Heimnetz sehen. Abends wird das Bild auf Wunsch wärmer. Das ganze System spricht Deutsch und Englisch.

### Updates

| Was | Woher | So geht es |
| --- | --- | --- |
| **Sicherheitsupdates** | Ubuntu | kommen täglich von selbst |
| **Alle übrigen Programme** | Ubuntu | **Einstellungen → Updates → Jetzt aktualisieren** |
| **Neonkern** | diese Seite | Neonkern meldet eine neue Version. Du lädst sie unter **Einstellungen → Updates**. |
| **C64 Command** | [eigene Seite](https://github.com/breadbin-runner/cyberpunk-c64-command-modern/releases) | Auf dem Schreibtisch erscheint der Knopf **Update**. |

Deine Dateien und Einstellungen bleiben dabei erhalten. Ein neues Abbild brauchst du nur, wenn du einen Stick neu beschreibst. Auf einem portablen Stick bleibt der Linux-Kern bis dahin der alte, denn er gehört zum Abbild.

### Hilfe

**Öffne zuerst den Systemcheck.** Du findest ihn im Startmenü. Er prüft Grafik, WLAN, Ton, Bluetooth, Akku, Kamera, Festplatte und Treiber und sagt dir, was zu tun ist.

<details>
<summary><strong>Der PC zeigt den Stick im Startmenü nicht an</strong></summary>

Fahr Windows mit gedrückter Umschalttaste herunter, steck den Stick in einen anderen Anschluss und schalte den PC wieder ein. Hilft das nicht, erlaube in den UEFI-Einstellungen das Starten von USB. Am einfachsten geht es meist mit `Neonkern.exe` unter Windows.
</details>

<details>
<summary><strong>Es erscheint „Secure Boot Violation“</strong></summary>

Schalte in den UEFI-Einstellungen **Allow Microsoft 3rd Party UEFI CA** ein. Secure Boot kann dabei anbleiben.
</details>

<details>
<summary><strong>Der Bildschirm bleibt schwarz</strong></summary>

Wähle im Startmenü des Sticks **Weitere Startarten** und dann **Sichere Grafik**.
</details>

<details>
<summary><strong>Das WLAN wird nicht erkannt</strong></summary>

Manche alte Notebooks haben einen Broadcom-Chip, dessen Treiber wir nicht mitliefern dürfen. Verbinde den PC mit einem Netzwerkkabel und hol dir unter **Einstellungen → Programme** den Eintrag **Broadcom-WLAN**.
</details>

<details>
<summary><strong>„Neben Windows installieren“ lässt sich nicht anklicken</strong></summary>

Dann ist auf der Festplatte kein Platz frei. Starte Windows, öffne `Neonkern.exe` auf dem Stick und wähle dort **Neben Windows installieren**. Das Programm macht den Platz frei. Unter dem Knopf im Installer steht außerdem, was genau fehlt.
</details>

<details>
<summary><strong>Ich möchte Neonkern neben Windows wieder entfernen</strong></summary>

1. Sichere deine Dateien aus Neonkern und starte Windows.
2. Klicke mit der rechten Maustaste auf den Startknopf und öffne **Terminal (Administrator)**, unter Windows 10 **Windows PowerShell (Administrator)**. Gib `bcdboot C:\Windows /l de-de` ein. Damit startet der PC wieder von selbst Windows.
3. Starte den PC neu. Erscheint gleich Windows ohne das Menü von Neonkern, geht es weiter. Sonst wähle in den UEFI-Einstellungen **Windows Boot Manager** als erstes Startgerät.
4. Öffne die **Datenträgerverwaltung**. Die Partition von Neonkern hat keinen Laufwerksbuchstaben und ist so groß wie der Platz, den du bei der Installation gewählt hast. Lösche nur diese Partition und keine andere.
5. Klicke mit der rechten Maustaste auf C: und wähle **Volume erweitern**.
</details>

Nichts davon hilft? Klicke im Systemcheck auf **Bericht kopieren** und füge den Text in deine [Fehlermeldung auf GitHub](https://github.com/breadbin-runner/neonkern/issues/new/choose) ein. Er beschreibt deinen PC, aber Namen, Netzwerke, Adressen und Seriennummern stehen nicht darin. Oder schreib an [breadbin-runner@proton.me](mailto:breadbin-runner@proton.me).

### Datenschutz

Neonkern zählt nichts, sammelt nichts und braucht kein Konto. Von sich aus nimmt es nur zu diesen Servern Kontakt auf:

| Server | Wofür | Ausschalten |
| --- | --- | --- |
| `archive.ubuntu.com` | Sicherheitsupdates, einmal am Tag | nicht vorgesehen |
| `api.github.com` | Suche nach neuen Versionen von Neonkern und C64 Command, beim Anmelden und danach alle sechs Stunden | **Einstellungen → Updates** und **C64 Command** |
| `ntp.ubuntu.com` | Uhrzeit | nicht vorgesehen |

Der Browser und C64 Command bauen eigene Verbindungen auf, sobald du sie öffnest. Der Installationszähler von C64 Command ist ausgeschaltet, bis du ihn selbst einschaltest. Beim Dateitausch und bei der Druckersuche ist dein PC im Heimnetz unter seinem Namen sichtbar. Der Systemcheck probiert, ob `github.com` erreichbar ist, und sucht im Heimnetz nach einem C64 Ultimate. Seinen Bericht verschickt er nicht.

### Lizenzen und Quellcode

Der eigene Code von Neonkern ist freie Software unter [GPL-2.0-or-later](LICENSE). Das System besteht aus unveränderten Paketen von Ubuntu 24.04, für die jeweils ihre eigene Lizenz gilt. Den passenden Quellcode dieser Pakete legen wir bei [jeder Ausgabe](https://github.com/breadbin-runner/neonkern/releases) neben das Abbild. Einige Pakete enthalten Firmware der Hersteller für WLAN, Grafik, Ton und Prozessoren. Für sie gibt es keinen Quellcode. Alles Weitere steht in [COPYRIGHT](COPYRIGHT).

**Neonkern ist ein unabhängiges Fanprojekt.** Es stammt nicht von Canonical, Commodore, Ultimate oder Microsoft und wird von ihnen auch nicht unterstützt. Mit KDE neon hat es nichts zu tun. Alle Marken gehören ihren Inhabern. Neonkern kommt ohne Gewähr.

**Mit Hilfe von KI gemacht.** Idee, Gestaltung und Tests am echten PC kommen von Breadbin Runner. Den Code hat Claude geschrieben. Das Vorbild für Knips, eine Mac-App, ist mit Codex entstanden.

Du willst es selbst bauen? [BUILD.md](BUILD.md) erklärt die Schritte. Was sich geändert hat, steht im [Änderungsprotokoll](CHANGELOG.md).

[Zum Anfang](#deutsch) · [English ↓](#english)

---

## English

**Neonkern** is a compact operating system for PCs with a 64-bit processor, including older ones. It starts from a USB stick, glows like a level meter at night and has [Cyberpunk C64 Command Modern](https://github.com/breadbin-runner/cyberpunk-c64-command-modern) built in. You don't have to install anything to get to know it: plug in the stick, start the PC, try it out.

> [!WARNING]
> **Back up your files before you install Neonkern.** Writing the image erases the whole USB stick. If you choose **Erase the whole disk** in the installer, everything on that disk is gone. Neonkern is a beta. So far it has run on one real notebook and in virtual PCs.

**Get started** · [Three ways](#three-ways) · [Write the stick](#write-the-stick) · [Start from the stick](#start-from-the-stick) · [Install next to Windows](#install-next-to-windows)<br>
**Learn more** · [Tour](#tour) · [Updates](#updates-1) · [Help](#help) · [Privacy](#privacy) · [Licences and source code](#licences-and-source-code)

### Three ways

| | Try it out | Portable | Install |
| --- | --- | --- | --- |
| **Neonkern runs** | from the stick | from the stick | from the hard disk |
| **Neonkern remembers** | nothing | programs, Wi-Fi, settings and files | everything |
| **Your Windows** | stays as it is | stays as it is | stays next to it or is erased, you decide |
| **USB stick** | 2 GB or more | 8 GB or more | 2 GB or more |
| **Hard disk** | not needed | not needed | 8 GB or more, 20 GB next to Windows |

**Start with “Try it out”.** The **System check** on the desktop shows you right away whether picture, sound and Wi-Fi work on your PC. Neonkern does not write anything to the hard disk. You can still reach the drives of the PC in the file manager, so anything you delete there is really deleted.

<p align="center">
  <a href=".github/images/en-check.png"><img src=".github/images/en-check.png" width="388" alt="The System check with green ticks for graphics, display, Wi-Fi, sound and other devices"></a>
</p>

Your PC needs a 64-bit Intel or AMD processor and at least 1 GB of memory. For browsing the web and for C64 Command it should have 2 GB. Neonkern does not run on PCs with ARM processors or on Macs with Apple silicon.

### Write the stick

1. Download [Neonkern-1.3.0-beta.2.iso](https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/Neonkern-1.3.0-beta.2.iso) (1.2 GB) and check it against [SHA256SUMS.txt](https://github.com/breadbin-runner/neonkern/releases/download/v1.3.0-beta.2/SHA256SUMS.txt).
2. Write the image to a USB stick with one of these programs. **This erases the stick.**

| Your computer | Program | How it works |
| --- | --- | --- |
| Windows, Mac, Linux | [balenaEtcher](https://etcher.balena.io) | Pick the image, pick the stick, start. **Our recommendation.** |
| Windows | [Rufus](https://rufus.ie/en/) | When Rufus asks for the mode, choose **DD**. The other mode leaves no room for portable use. |
| Windows, Mac, Linux | [Raspberry Pi Imager](https://www.raspberrypi.com/software/) | Choose a custom image at the very end of the list of systems. |
| Linux and Neonkern | **Drives** (GNOME Disks) | Select the stick, then **Restore Disk Image…** in the menu |

So far we have tested Neonkern with balenaEtcher. If another program works for you, please [let us know](https://github.com/breadbin-runner/neonkern/issues). Unpacking the ISO or copying it to the stick is not enough. Once the stick is ready, Windows and Mac show a small drive called **NEONKERN** with the program for Windows and a short guide.

### Start from the stick

**With a key.** Turn the PC on and press the key for its boot menu several times right away. Choose the USB stick there.

| Acer | Asus | Dell | Fujitsu | HP | Lenovo | MSI | Toshiba | Mac with Intel chip |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| F12 | Esc or F8 | F12 | F12 | F9 | F12 | F11 | F12 | Option |

**From Windows.** Open `Neonkern.exe` on the drive **NEONKERN** and click **Start from the stick once**. Windows shows a warning the first time because the program is not signed. Click **More info**, then **Run anyway**.

The menu starts in German. Choose **English** at the bottom, and Neonkern starts in English too.

<p align="center">
  <a href=".github/images/en-stick.png"><img src=".github/images/en-stick.png" width="388" alt="Start menu of the stick with Try it out, Start portable and Install Neonkern"></a>
  <a href=".github/images/en-start.png"><img src=".github/images/en-start.png" width="388" alt="Neonkern desktop with the open start menu and all programs"></a>
</p>

**Portable** sets up the stick the first time you use it. This also creates the drive **DATA**, which Windows, Mac and Neonkern can all use. From then on the stick starts portable by itself. Shut Neonkern down before you unplug it. The stick has no password and is not encrypted, so take good care of it.

### Install next to Windows

This works with Windows 10 and 11 on PCs that start through UEFI. That is most of them from about 2012 on.

1. **Back up.** Copy important files to another drive. If C: is encrypted, write down the BitLocker key from [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey).
2. **Make room.** Open `Neonkern.exe` on the stick and choose **Install next to Windows**. The program checks the PC, shrinks C:, turns off fast startup and starts from the stick once. BitLocker pauses for two restarts.
3. **Install.** The installer opens by itself. Choose the disk and **Install next to Windows**, then a user name and a password.
4. **Done.** A menu with Neonkern and Windows appears when you turn the PC on. In **Settings → System** you choose which one starts by itself.

<p align="center">
  <a href=".github/images/en-windows.png"><img src=".github/images/en-windows.png" width="388" alt="The installer with the choice between Install next to Windows and Erase the whole disk"></a>
</p>

**Neonkern alone on the PC.** Start from the stick, click **Install** and choose **Erase the whole disk**. This also works on old PCs with a BIOS.

### Tour

**The background plays along.** When music is playing, the level meters on the desktop move to the beat. You can choose from five neon colours, and C64 Command follows your choice.

<p align="center">
  <a href=".github/images/en-schreibtisch.png"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset=".github/images/en-schreibtisch.png">
    <img src=".github/images/en-farben.png" width="780" alt="Neonkern with C64 Command in cyan, magenta, yellow, green and violet">
  </picture></a>
</p>

**C64 Command is built in.** One click on the desktop and you control your C64 Ultimate. A C64 screen loads new versions from GitHub, from a USB stick or from your Downloads folder, and older ones too. In **C64 mode** the app starts full screen right after you log in.

<p align="center">
  <a href=".github/images/en-c64.png"><img src=".github/images/en-c64.png" width="388" alt="Live video with Command OS in Cyberpunk C64 Command Modern"></a>
  <a href=".github/images/en-lader.png"><img src=".github/images/en-lader.png" width="388" alt="The C64 loading screen fetches a new version of C64 Command"></a>
</p>

**Everything for every day.** A browser, word processor, spreadsheets, notes, PDF, pictures, music, video, printing and scanning are included. **Settings → Programs** adds Firefox, LibreOffice, VLC, GIMP and more with one click.

**Knips.** The **Print Screen** key freezes the screen. Drag a frame and the picture is in your clipboard. **Windows + V** shows the texts and pictures you copied last.

<p align="center">
  <a href=".github/images/en-knips.png"><img src=".github/images/en-knips.png" width="388" alt="Knips with a frame drawn over the live video"></a>
  <a href=".github/images/en-dateitausch.png"><img src=".github/images/en-dateitausch.png" width="388" alt="Settings with the folder for sharing files on the home network"></a>
</p>

**File sharing and night light.** Share a folder that Macs and Windows PCs on your home network can see. If you like, the picture gets warmer in the evening. The whole system speaks German and English.

### Updates

| What | From | How it works |
| --- | --- | --- |
| **Security updates** | Ubuntu | arrive by themselves every day |
| **All other programs** | Ubuntu | **Settings → Updates → Update now** |
| **Neonkern** | this page | Neonkern tells you about a new version. You download it in **Settings → Updates**. |
| **C64 Command** | [its own page](https://github.com/breadbin-runner/cyberpunk-c64-command-modern/releases) | An **Update** button appears on the desktop. |

Your files and settings stay where they are. You only need a new image when you write a stick again. Until then a portable stick keeps its Linux kernel, because the kernel is part of the image.

### Help

**Open the System check first.** You find it in the start menu. It looks at graphics, Wi-Fi, sound, Bluetooth, battery, camera, hard disk and drivers and tells you what to do.

<details>
<summary><strong>The boot menu of the PC does not show the stick</strong></summary>

Hold down Shift while you shut Windows down, plug the stick into another port and turn the PC on again. If that does not help, allow starting from USB in the UEFI settings. The easiest way is usually `Neonkern.exe` in Windows.
</details>

<details>
<summary><strong>The PC reports a “Secure Boot Violation”</strong></summary>

Turn on **Allow Microsoft 3rd Party UEFI CA** in the UEFI settings. Secure Boot can stay on.
</details>

<details>
<summary><strong>The screen stays black</strong></summary>

Choose **More ways to start** and then **Safe graphics** in the menu of the stick.
</details>

<details>
<summary><strong>Wi-Fi is not detected</strong></summary>

Some old notebooks have a Broadcom chip whose driver we are not allowed to include. Connect the PC with a network cable and get **Broadcom Wi-Fi** in **Settings → Programs**.
</details>

<details>
<summary><strong>“Install next to Windows” cannot be clicked</strong></summary>

Then there is no free room on the disk. Start Windows, open `Neonkern.exe` on the stick and choose **Install next to Windows** there. The program makes room. The installer also tells you below the button what exactly is missing.
</details>

<details>
<summary><strong>I want to remove Neonkern from a PC with Windows</strong></summary>

1. Back up your files from Neonkern and start Windows.
2. Right-click the Start button and open **Terminal (Admin)**, or **Windows PowerShell (Admin)** in Windows 10. Type `bcdboot C:\Windows`. After that the PC starts Windows by itself again.
3. Restart the PC. If Windows appears without the Neonkern menu, go on. Otherwise make **Windows Boot Manager** the first boot device in the UEFI settings.
4. Open **Disk Management**. The Neonkern partition has no drive letter and is as big as the room you chose for it. Delete this partition only, and no other.
5. Right-click C: and choose **Extend Volume**.
</details>

Still stuck? Click **Copy report** in the System check and paste the text into your [report on GitHub](https://github.com/breadbin-runner/neonkern/issues/new/choose). It describes your PC but leaves out names, networks, addresses and serial numbers. Or write to [breadbin-runner@proton.me](mailto:breadbin-runner@proton.me).

### Privacy

Neonkern does not count, does not collect and does not need an account. By itself it only contacts these servers:

| Server | What for | Turn off |
| --- | --- | --- |
| `archive.ubuntu.com` | security updates, once a day | not available |
| `api.github.com` | looks for new versions of Neonkern and C64 Command when you log in and every six hours after that | **Settings → Updates** and **C64 Command** |
| `ntp.ubuntu.com` | time of day | not available |

The browser and C64 Command make their own connections once you open them. The installation counter of C64 Command is off until you turn it on. With file sharing and printer search, your PC is visible by its name on your home network. The System check tries to reach `github.com` and looks for a C64 Ultimate on your home network. It does not send its report anywhere.

### Licences and source code

Neonkern's own code is free software under [GPL-2.0-or-later](LICENSE). The system consists of unmodified packages from Ubuntu 24.04, and each of them has its own licence. We publish the matching source code of these packages next to the image with [every release](https://github.com/breadbin-runner/neonkern/releases). Some packages contain firmware from the manufacturers for Wi-Fi, graphics, sound and processors. There is no source code for it. You will find the details in [COPYRIGHT](COPYRIGHT).

**Neonkern is an independent fan project.** It is not made or endorsed by Canonical, Commodore, Ultimate or Microsoft. It has nothing to do with KDE neon. All trademarks belong to their owners. Neonkern comes without any warranty.

**Made with the help of AI.** Idea, design and testing on a real PC come from Breadbin Runner. Claude wrote the code. The Mac app that Knips is modelled on was made with Codex.

Want to build it yourself? [BUILD.md](BUILD.md) explains the steps. The [changelog](CHANGELOG.md) lists what has changed.

[Back to top](#english) · [Deutsch ↑](#deutsch)
