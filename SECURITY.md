# Sicherheitsprobleme melden

Schreib mögliche Schwachstellen bitte direkt an [breadbin-runner@proton.me](mailto:breadbin-runner@proton.me) und nicht in ein öffentliches Issue. Hilfreich sind die Version von Neonkern, die Schritte und die Auswirkung, die du beobachtet hast. Sende keine Passwörter, privaten Dateien oder ungefilterten Protokolle mit.

Lücken in Programmen von Ubuntu, zum Beispiel im Linux-Kern oder im Browser, schließt Ubuntu selbst. Diese Updates holt Neonkern täglich.

**So ist Neonkern gedacht**

- Auf dem Stick gibt es kein Passwort, damit du sofort loslegen kannst. Wer den Stick hat, kommt an alles, was darauf liegt.
- Nach dem Installieren schützt das Passwort, das du im Installer festlegst. Die Festplatte ist nicht verschlüsselt.
- Die Firewall ist eingeschaltet. Den Dateitausch lässt sie nur im Heimnetz zu, und nur solange du ihn einschaltest.
- Update-Pakete werden vor dem Installieren mit der Prüfsumme von GitHub verglichen.

## Reporting a security issue

Please write to [breadbin-runner@proton.me](mailto:breadbin-runner@proton.me) instead of opening a public issue. Include the version of Neonkern, the steps and the impact you have seen. Keep passwords, private files and unfiltered logs out of your report. Ubuntu fixes flaws in its own programs, and Neonkern fetches those updates every day.

The stick has no password by design, and neither the stick nor the hard disk is encrypted. The firewall is on. File sharing only works inside your home network and only while you have it turned on. Update packages are checked against the checksum from GitHub before they are installed.
