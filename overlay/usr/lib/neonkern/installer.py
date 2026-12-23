#!/usr/bin/python3
"""Installationsassistent: Festplatte wählen, Konto anlegen, bestätigen, fertig."""
import re, sys, threading
from nk import *

BACKEND = ["sudo", "-n", "/usr/lib/neonkern/install-backend"]


def size(b): return f"{num(b / 1e12)} TB" if b >= 1e12 else f"{num(b / 1e9, 0)} GB"


def parts(s): return ", ".join(T(p) for p in s.split(", ")) if s else T("nichts")


class Installer(NeonWindow):
    def __init__(self):
        super().__init__()
        self.job, self.disk, self.busy = {}, None, False
        self.titlebar("NEONKERN INSTALLIEREN"); self.set_position(Gtk.WindowPosition.CENTER)
        self.connect("delete-event", lambda *a: self.busy); self.connect("destroy", Gtk.main_quit)
        self.body = vbox(spacing=12); self.body.set_size_request(520, 360)
        self.inner.pack_start(self.body, True, True, 0)
        self.pick_disk(); self.show_all()
        # Das Programm für Windows hat schon Platz geschaffen: gleich „Neben Windows“ vorschlagen
        if "neonkern.installieren=windows" in open("/proc/cmdline").read().split() and self.fits: self.disk = self.fits; self.job["mode"] = "beside"; self.pick_mode()

    def page(self, *kids, foot=()):
        for c in self.body.get_children(): self.body.remove(c)
        for k in kids: self.body.pack_start(k, False, False, 0)
        if foot: self.body.pack_end(hbox(*foot, homogeneous=True), False, False, 0)
        self.body.show_all()

    def pick_disk(self):
        try: disks = json.loads(subprocess.run([*BACKEND, "disks"], capture_output=True, text=True, check=True).stdout)
        except (subprocess.CalledProcessError, ValueError): disks = []
        self.fits = next((d for d in disks if "Windows" in d["content"] and not d["beside"]["why"]), None)
        buttons = {}
        def pick(d):
            self.disk = d; next_b.set_sensitive(True)
            for p, b in buttons.items(): b.restyle("on" if p == d["path"] else "raised")
        rows = []
        for d in disks:
            b = text_button(f"{d['model']}, {size(d['size'])}", lambda d=d: pick(d), icon_name="usb" if d["tran"] == "usb" else "hard-drive", x=0, h=38)
            b.set_sensitive(d["ok"]); buttons[d["path"]] = b
            note = "Zu klein, nötig sind 8 GB." if not d["ok"] else T("{}, jetzt darauf: {}").format(d["path"], parts(d["content"]))
            rows.append(vbox(b, label(note, "note"), spacing=4))
        if not rows: rows = [label("Keine Festplatte gefunden. Steht das BIOS auf RAID, stelle es auf AHCI um.", "hot", wrap=True)]
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True, max_content_height=220); sw.add(vbox(*rows, spacing=10))
        next_b = text_button("Weiter", self.pick_mode, "on", h=36); next_b.set_sensitive(False)
        self.page(label("1/4  Wohin?", "head"), sw, *([label("Im nächsten Schritt wählst du, ob Neonkern neben Windows kommt oder die ganze Festplatte belegt.", "note", wrap=True)] if any("Windows" in d["content"] for d in disks) else []),
                  foot=(text_button("Neu suchen", self.pick_disk, icon_name="refresh-cw", h=36), next_b))
        if self.disk and self.disk["path"] in buttons: pick(self.disk)

    def pick_mode(self):
        d, b = self.disk, self.disk["beside"]
        if self.job.get("mode") == "beside" and b["why"]: self.job.pop("mode")
        other = "Windows" if "Windows" in d["content"] else T("dem vorhandenen System")
        rows = {}
        def pick(m):
            self.job["mode"] = m; next_b.set_sensitive(True)
            for k, w in rows.items(): w.restyle("on" if k == m else "raised")
        rows["beside"] = text_button(T("Neben {} installieren").format(other), lambda: pick("beside"), icon_name="grid-2x2", x=0, h=42); rows["beside"].set_sensitive(not b["why"])
        rows["all"] = text_button("Ganze Festplatte löschen", lambda: pick("all"), icon_name="trash-2", x=0, h=42)
        next_b = text_button("Weiter", self.account, "on", h=36); next_b.set_sensitive(False)
        self.page(label("2/4  Wie?", "head"),
                  *([] if not d["content"] else [vbox(rows["beside"], label(b["why"] or T("Nutzt nur {} nicht zugeordneten Platz. Das vorhandene System und deine Dateien bleiben. Beim Einschalten wählst du das System aus.").format(size(b["free"])), *(["hot"] if b["why"] else ["note"]), wrap=True), spacing=5)]),
                  vbox(rows["all"], label(T("Löscht alles auf {}, {}. Jetzt darauf: {}.").format(d["model"], size(d["size"]), parts(d["content"])), "note", wrap=True), spacing=5),
                  foot=(text_button("Zurück", self.pick_disk, icon_name="chevron-left", h=36), next_b))
        if self.job.get("mode"): pick(self.job["mode"])

    def account(self):
        e = {k: Gtk.Entry(text=self.job.get(k, d), visibility=k not in ("password", "again"), activates_default=True) for k, d in (("user", ""), ("password", ""), ("again", ""), ("host", "neonkern"))}
        hint = label("", "hot", wrap=True); self.job.setdefault("autologin", False)
        def go():
            v = {k: x.get_text() for k, x in e.items()}
            v["user"] = v["user"].strip()
            err = (not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", v["user"]) and "Benutzername: nur Kleinbuchstaben, Ziffern, - und _, vorne ein Buchstabe." or v["user"] == "neon" and "Der Name neon ist für das Live-System reserviert."
                   or len(v["password"]) < 4 and "Das Passwort braucht mindestens 4 Zeichen." or v["password"] != v["again"] and "Die Passwörter stimmen nicht überein."
                   or not re.fullmatch(r"[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", v["host"]) and "Rechnername: nur Buchstaben, Ziffern und Bindestrich.")
            if err: hint.set_text(T(err)); return
            self.job.update(v); self.confirm()
        def field(k, name):
            l = label(name, "head"); l.set_size_request(170, -1); return hbox(l, e[k], expand=e[k])
        self.page(label("3/4  Wer?", "head"), field("user", "Benutzername"), field("password", "Passwort"), field("again", "Passwort nochmal"), field("host", "Name des Rechners"),
                  choice("Ohne Passwort anmelden", ON_OFF, self.job["autologin"], lambda v: self.job.update(autologin=v)), hint,
                  foot=(text_button("Zurück", self.pick_mode, icon_name="chevron-left", h=36), text_button("Weiter", go, "on", h=36)))
        e["user"].grab_focus()

    def confirm(self):
        d = self.disk
        def armed(on): go.set_sensitive(on)
        if self.job["mode"] == "beside":
            go = text_button("Installieren", self.start, "on", h=36); go.set_sensitive(False)
            lock = [label("Dein Windows ist mit BitLocker verschlüsselt. Es kann beim nächsten Start nach dem Wiederherstellungsschlüssel fragen. Du findest ihn unter aka.ms/myrecoverykey. Notiere ihn, bevor du weitermachst.", "hot", wrap=True)] if d["bitlocker"] else []
            self.job.setdefault("first", "windows")
            first = [choice("Beim Einschalten startet von selbst", [("windows", "Windows"), ("neonkern", "Neonkern")], self.job["first"], lambda v: self.job.update(first=v))] if "Windows" in d["content"] else []
            self.page(label("4/4  Sicher?", "head"), Glitch(size(d["beside"]["free"]), 40), label(T("freier Platz auf {} ({})").format(d["model"], d["path"]), "mono", wrap=True), *first,
                      label("Vorhandene Partitionen werden nicht verändert. Auf die EFI-Startpartition kommt nur ein zusätzlicher Ordner.", "note", wrap=True), *lock,
                      choice("Sind deine wichtigen Dateien gesichert und der Schlüssel notiert?" if lock else "Sind deine wichtigen Dateien gesichert?", [(True, "Ja"), (False, "Nein")], False, armed),
                      foot=(text_button("Zurück", self.account, icon_name="chevron-left", h=36), go))
            return
        go = text_button("Löschen und installieren", self.start, "hot", h=36); go.set_sensitive(False)
        self.page(label("4/4  Sicher?", "head"), Glitch(size(d["size"]), 40), label(f"{d['model']} ({d['path']})", "mono"),
                  label(T("Jetzt darauf: {}. Diese Festplatte wird komplett gelöscht. Das lässt sich nicht rückgängig machen.").format(parts(d["content"])), "hot", wrap=True),
                  choice("Alles auf dieser Festplatte löschen?", [(True, "Ja, löschen"), (False, "Nein")], False, armed),
                  foot=(text_button("Zurück", self.account, icon_name="chevron-left", h=36), go))

    def start(self):
        self.busy = True
        number, bar, msg = Glitch(percent(0), 56), SegmentBar("Fortschritt", height=26), label("Es geht los", "mono", wrap=True)
        self.page(label("Installation läuft", "head"), number, bar, msg, label("Bitte nicht ausschalten und den USB-Stick stecken lassen.", "note", wrap=True))
        def work():
            p = subprocess.Popen([*BACKEND, "run"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            p.stdin.write(json.dumps({"disk": self.disk["path"], "first": self.job.get("first", "neonkern"), "keyboard": prefs["keyboard"], **{k: self.job[k] for k in ("mode", "user", "password", "host", "autologin")}})); p.stdin.close()
            last = ""
            for line in p.stdout:
                last = line.strip()
                if m := re.match(r"(\d+) (.+)", last): GLib.idle_add(lambda n=int(m[1]), t=m[2]: (number.set_text(percent(n / 100)), bar.set(n / 100), msg.set_text(T(t)), False)[-1])
            GLib.idle_add(self.done, p.wait(), last)
        threading.Thread(target=work, daemon=True).start()

    def done(self, rc, last):
        self.busy = False; self.job["password"] = self.job["again"] = ""
        if rc:
            self.page(Glitch(T("FEHLER"), 40), label(last.removeprefix("FEHLER "), "hot", wrap=True), label("Oft hilft es, den Rechner neu zu starten und es noch einmal zu versuchen.", "note", wrap=True),
                      foot=(text_button("Nochmal von vorn", self.pick_disk, "on", h=36),))
        else:
            self.page(Glitch(T("FERTIG"), 48), label("Neonkern ist installiert. Starte neu und zieh den USB-Stick ab, sobald der Bildschirm schwarz wird.", wrap=True), *([label("Danach erscheint ein Menü, in dem du Neonkern oder Windows auswählst.", wrap=True)] if self.job["mode"] == "beside" else []),
                      foot=(text_button("Weiter ausprobieren", self.destroy, h=36), text_button("Neu starten", lambda: run("systemctl", "reboot"), "on", "rotate-cw", h=36)))


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css(); Gtk.Window.set_default_icon_name("neonkern-install")
    if not os.path.exists("/run/live/medium"):
        d = Gtk.MessageDialog(buttons=Gtk.ButtonsType.OK, text=T("Nur vom USB-Stick")); d.format_secondary_text(T("Die Installation läuft nur, wenn der Rechner vom Neonkern-Stick gestartet wurde.")); d.run(); sys.exit(1)
    Installer(); Gtk.main()
