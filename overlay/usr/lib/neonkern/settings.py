#!/usr/bin/python3
"""Neonkern-Einstellungen. Aufruf mit Seitennamen springt direkt dorthin, z. B. settings.py ton"""
import glob, re, sys, threading
from nk import *
import apply, live, quelle

VERSION = quelle.pretty(quelle.installed("neonkern")) or "?"
STORE = [  # Kennung in neonkern-paket, Name, Beschreibung, Prüfpaket
    ("firefox", "Firefox", "Der Browser direkt von Mozilla, mit eigenen Updates", "firefox-l10n-de"),
    ("claude", "Claude", "Die Claude-App für Linux (Beta), direkt von Anthropic. Braucht ein bezahltes Abo.", "claude-desktop"),
    ("claude-code", "Claude Code", "Claude im Terminal: prüft und repariert das System mit dir. Start mit dem Befehl claude.", "claude-code"),
    ("libreoffice", "LibreOffice", "Großes Büropaket, öffnet Word- und Excel-Dateien am besten", "libreoffice-writer"),
    ("vlc", "VLC", "Medienspieler mit Wiedergabelisten", "vlc-bin"),
    ("gimp", "GIMP", "Bildbearbeitung", "gimp"),
    ("claws-mail", "Claws Mail", "Schlankes E-Mail-Programm", "claws-mail"),
    ("audacious", "Audacious", "Musikspieler im Winamp-Stil", "audacious"),
    ("transmission", "Transmission", "Torrents laden", "transmission-gtk"),
    ("gufw", "Firewall-Oberfläche", "Regeln für die eingebaute Firewall", "gufw"),
    ("hplip", "HP-Drucker", "Treiber für ältere HP-Geräte", "hplip"),
    ("broadcom", "Broadcom-WLAN", "Treiber für alte Notebooks, deren WLAN nicht erkannt wird", "firmware-b43-installer"),
]


def reload_shell(): subprocess.Popen(["gapplication", "action", "de.neonkern.Shell", "reload"])


def light(): subprocess.Popen(["gapplication", "action", "de.neonkern.Shell", "prefs"])


def setting(key, after=None):
    def pick(v):
        prefs[key] = v; prefs.save()
        if after: after()
    return pick


def theme_changed():
    subprocess.run([sys.executable, "/usr/lib/neonkern/apply.py", "theme"], check=False); reload_shell()


def recolor():
    """Farbe wirkt überall sofort; dieses Fenster startet dafür kurz neu."""
    theme_changed(); os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), "aussehen"])


def knips_keys():
    import knips
    return knips.KEYS


class Settings(NeonWindow):
    def __init__(self, start):
        super().__init__()
        self.titlebar("EINSTELLUNGEN"); self.set_position(Gtk.WindowPosition.CENTER); self.connect("destroy", Gtk.main_quit)
        self.nav, self.stack, self.tabs = vbox(spacing=4), Gtk.Stack(), {}
        self.nav.set_size_request(170, -1)
        for key, name, sym, build in (("aussehen", "Aussehen", "palette", self.look), ("bildschirm", "Bildschirm", "monitor", self.screen), ("ton", "Ton", "volume-2", self.sound),
                                      ("tastatur", "Sprache", "languages", self.keys), ("konto", "Konto", "user", self.account), ("c64", "C64 Command", "joystick", self.c64),
                                      ("dateitausch", "Dateitausch", "share-2", self.share), ("programme", "Programme", "package", self.store),
                                      ("updates", "Updates", "refresh-cw", self.updates), ("system", "System", "info", self.system)):
            b = text_button(name, lambda k=key: self.show_tab(k), icon_name=sym, x=0, h=34); self.nav.pack_start(b, False, False, 0)
            sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); page = build(); page.set_margin_end(10); sw.add(page)
            self.stack.add_named(sw, key); self.tabs[key] = b
        self.stack.set_size_request(490, 440)
        self.inner.pack_start(hbox(self.nav, self.stack, spacing=20, expand=self.stack), True, True, 0)
        self.show_all(); self.show_tab(start if start in self.tabs else "aussehen")

    def show_tab(self, key):
        self.stack.set_visible_child_name(key)
        for k, b in self.tabs.items(): b.restyle("on" if k == key else "raised")

    def look(self):
        def pick_image():
            f = Gtk.FileFilter(); f.set_name(T("Bilder")); f.add_pixbuf_formats()
            if name := self.pick_file("Hintergrundbild wählen", f): setting("wallpaper", reload_shell)(name)
        return vbox(
            choice("Farbe", [(k, v[1]) for k, v in ACCENTS.items()], prefs["accent"], setting("accent", recolor)),
            choice("Scanlines", ON_OFF, prefs["scanlines"], setting("scanlines", lambda: (reload_shell(), self.queue_draw()))),
            choice("Leuchtende Fensterränder", ON_OFF, apply.glow_wanted(), setting("glow", lambda: (apply.restart_picom(), GLib.timeout_add(600, lambda: (reload_shell(), False)[1])))),
            label("Auf sehr schwachen PCs läuft es ohne Leuchten flüssiger.", "note", wrap=True),
            choice("Live-Hintergrund zur Musik", ON_OFF, live.wanted(), setting("live", light)),
            label("Die Skyline schlägt im Takt aus, sobald Musik läuft. Hinter großen Fenstern macht sie Pause.", "note", wrap=True),
            Gtk.Separator(), label("Hintergrund", "head"),
            hbox(text_button("Pegel-Skyline", lambda: setting("wallpaper", reload_shell)(""), icon_name="activity"), text_button("Eigenes Bild …", pick_image, icon_name="image"), homogeneous=True), spacing=12)

    def pick_file(self, title, flt):
        d = Gtk.FileChooserDialog(title=T(title), transient_for=self, action=Gtk.FileChooserAction.OPEN)
        d.add_buttons(T("Abbrechen"), Gtk.ResponseType.CANCEL, T("Öffnen"), Gtk.ResponseType.OK); d.add_filter(flt)
        name = d.get_filename() if d.run() == Gtk.ResponseType.OK else None
        d.destroy(); return name

    def screen(self):
        box = vbox(spacing=12)
        def set_mode(name):
            def pick(mode):
                old = dict(prefs["outputs"]); prefs["outputs"] = {**old, name: mode}; apply.display()
                if self.confirm_mode(): prefs.save()
                else:
                    prefs["outputs"] = old; apply.display()
                    if name not in old: subprocess.run(["xrandr", "--output", name, "--auto"], check=False)
            return pick
        found = apply.screens()
        for name, (now, modes, _) in found.items():
            combo = Gtk.ComboBoxText()
            for m in modes: combo.append(m, m.replace("x", " × "))
            if now: combo.set_active_id(now)
            combo.connect("changed", lambda c, p=set_mode(name): p(c.get_active_id()))
            box.pack_start(vbox(label(T("Auflösung {}").format(name), "head"), combo, spacing=5), False, False, 0)
        if not found: box.pack_start(label("Der Grafiktreiber bietet hier keine Auswahl an.", "note", wrap=True), False, False, 0)
        if len(found) > 1:
            box.pack_start(choice("Zweiter Bildschirm", [("extend", "Erweitern"), ("mirror", "Spiegeln"), ("single", "Aus")], prefs["layout"], setting("layout", apply.display)), False, False, 0)
        r = out("brightnessctl", "-m", "-c", "backlight").split(",")
        if len(r) > 3:
            bar = SegmentBar("Helligkeit", int(r[3].rstrip("%")) / 100, height=16, on_change=lambda v: run("brightnessctl", "-q", "-c", "backlight", "set", f"{max(round(v * 100), 3)}%"))
            box.pack_start(vbox(label("Helligkeit", "head"), bar, spacing=5), False, False, 0)
        box.pack_start(choice("Nachtlicht", [("off", "Aus"), ("evening", "Abends"), ("on", "Immer")], prefs["night"], setting("night", light)), False, False, 0)
        box.pack_start(choice("Wärme des Nachtlichts", [(1, "Leicht"), (2, "Mittel"), (3, "Stark")], prefs["warmth"], setting("warmth", light)), False, False, 0)
        box.pack_start(label("Abends heißt: ab 20 Uhr wird das Bild wärmer, morgens um 7 Uhr ist es wieder normal.", "note", wrap=True), False, False, 0)
        box.pack_start(choice("Bildschirm aus nach", [(5, "5 Min."), (10, "10 Min."), (30, "30 Min."), (0, "Nie")], prefs["blank"], setting("blank", apply.session_settings)), False, False, 0)
        return box

    def confirm_mode(self):
        """Ohne Bestätigung nach 12 Sekunden zurück, falls der Bildschirm schwarz bleibt."""
        d = Gtk.MessageDialog(transient_for=self, modal=True, buttons=Gtk.ButtonsType.YES_NO, text=T("Auflösung behalten?"))
        d.format_secondary_text(T("Ohne Antwort stellt Neonkern in 12 Sekunden die alte Auflösung wieder her."))
        t = GLib.timeout_add_seconds(12, lambda: (d.response(Gtk.ResponseType.NO), False)[1])
        r = d.run(); d.destroy()
        if r == Gtk.ResponseType.YES: GLib.source_remove(t)
        return r == Gtk.ResponseType.YES

    def sound(self):
        return vbox(choice("Schrittweite der Lautstärketasten", [(1, "1 %"), (2, "2 %"), (5, "5 %"), (10, "10 %")], prefs["step"], setting("step", reload_shell)),
                    choice("Maximum pro App", [(1.0, "100 %"), (1.5, "150 %"), (2.0, "200 %")], prefs["boost"], setting("boost", reload_shell)),
                    choice("Live-Pegel im Mixer", ON_OFF, prefs["meters"], setting("meters", reload_shell)),
                    label("Den Mixer mit Reglern pro App öffnest du über das Lautsprecher-Symbol unten rechts.", "note", wrap=True), spacing=12)

    def keys(self):
        now = prefs["keyboard"] or (re.search(r"layout:\s+(\w+)", out("setxkbmap", "-query")) or [0, "de"])[1]
        keys = [("Windows-Taste", "Startmenü"), ("Alt + Tab", "Fenster wechseln"), ("Alt + F4", "Fenster schließen"), ("Windows + E", "Dateien"), ("Windows + ← / →", "Fenster halbieren"), ("Windows + ↑", "Maximieren"),
                ("Windows + D", "Schreibtisch zeigen"), ("Windows + L", "Sperren"), ("Windows + T", "Terminal"), ("Windows + V", "Kopierverlauf"), (next(n for k, n, _ in knips_keys() if k == prefs["knips_key"]) if prefs["knips_key"] else "Windows + Umschalt + S", "Knips, Bildschirmfoto")]
        rows = [hbox(label(k, "mono"), label(v, "note", x=1, expand=True)) for k, v in keys]
        for r in rows: r.get_children()[0].set_size_request(190, -1); r.get_children()[1].set_xalign(0)
        # Der Hinweis erscheint gleich in der neuen Sprache
        hint, leave = ("The new language applies the next time you log in.", "Log out now") if LANG == "de" else ("Die neue Sprache gilt ab der nächsten Anmeldung.", "Jetzt abmelden")
        note = vbox(label(hint, "note", wrap=True), text_button(leave, lambda: run("openbox", "--exit"), icon_name="log-out"), spacing=6); note.set_no_show_all(True)
        def language(l):
            ok = subprocess.run(admin("locale", l)).returncode == 0
            if not ok: notify("Nicht geändert", "Die Sprache wurde nicht umgestellt.")
            for c in note.get_children(): c.show_all()
            note.set_visible(ok and l != LANG)
        saved = "en" if re.search(r"^LANG=\"?en", out("cat", "/etc/default/locale"), re.M) else "de"
        return vbox(choice("Sprache  /  Language", [("de", "Deutsch"), ("en", "English")], saved, language), note,
                    choice("Tastaturbelegung", [("de", "Deutsch"), ("at", "Österreich"), ("ch", "Schweiz"), ("gb", "UK"), ("us", "US")], now, setting("keyboard", lambda: (apply.session_settings(), subprocess.Popen(admin("tastatur", prefs["keyboard"]))))), Gtk.Separator(), label("Tastenkürzel", "head"), *rows, spacing=10)

    def account(self):
        user = GLib.get_user_name(); auto = f"autologin-user={user}\n" in out("cat", "/etc/lightdm/lightdm.conf.d/60-autologin.conf")
        def login(on):
            if subprocess.run(admin("autologin", user if on else "-")).returncode: notify("Nicht geändert", "Die Anmeldung wurde nicht umgestellt.")
        zone = out("cat", "/etc/timezone").strip()
        zones = Gtk.ComboBoxText()
        for z in out("timedatectl", "list-timezones").split(): zones.append(z, z.replace("_", " "))
        zones.set_active_id(zone); zones.connect("changed", lambda c: subprocess.Popen(admin("timezone", c.get_active_id())))
        return vbox(hbox(image("user", 28), label(user, "mono"), spacing=12),
                    text_button("Passwort ändern", lambda: terminal("Passwort ändern", "passwd"), icon_name="lock"),
                    choice("Ohne Passwort anmelden", ON_OFF, auto, login), Gtk.Separator(),
                    vbox(label("Zeitzone", "head"), zones, spacing=5), spacing=12)

    def store(self):
        have = set(re.findall(r"^(\S+) ii", out("dpkg-query", "-W", "-f", "${Package} ${db:Status-Abbrev}\n"), re.M))
        rows = []
        for key, name, what, probe in STORE:
            ok = probe in have
            b = text_button("Installiert" if ok else "Holen", lambda k=key, n=name: terminal(T("{} installieren").format(n), f"sudo /usr/lib/neonkern/admin install {k}"), "raised", "check" if ok else "download")
            b.set_sensitive(not ok); b.set_valign(Gtk.Align.CENTER); b.set_size_request(130, 30)
            t = vbox(label(name, "mono"), label(what, "note", wrap=True), spacing=2); rows.append(hbox(t, b, expand=t, spacing=12))
        return vbox(label("Braucht Internet. Neue Programme erscheinen von selbst im Startmenü.", "note", wrap=True), *([label("Vom Stick gestartet sind sie nach dem Ausschalten wieder weg.", "note", wrap=True)] if LIVE and not PORTABLE else []), *rows, spacing=12)

    def c64(self):
        now = quelle.installed("c64")
        if not now: return vbox(label("C64 Command ist nicht installiert.", wrap=True), text_button("C64 Command laden", lambda: run("neonkern-c64"), "on", "download", h=36), spacing=12)
        return vbox(hbox(image("joystick", 34), vbox(label("Cyberpunk C64 Command Modern", "mono"), label(T("Version {}").format(quelle.pretty(now)), "note"), spacing=2), spacing=14),
                    hbox(text_button("Starten", lambda: run("cyberpunk-c64-command"), "on", "play", h=36), text_button("Neue Version laden", lambda: run("neonkern-c64"), icon_name="download", h=36), homogeneous=True),
                    label("Neue Versionen kommen von GitHub, vom USB-Stick oder aus dem Download-Ordner. Auch ältere lassen sich wieder laden.", "note", wrap=True),
                    choice("Täglich nach neuen Versionen sehen", ON_OFF, prefs["c64_check"], setting("c64_check", lambda: subprocess.Popen(["gapplication", "action", "de.neonkern.Shell", "c64-check"]))), Gtk.Separator(),
                    choice("C64-Modus: nach dem Anmelden direkt C64 Command starten", ON_OFF, prefs["c64_mode"], setting("c64_mode")),
                    label("Der Rechner startet dann wie eine Konsole ins Vollbild. Schließt du C64 Command, erscheint der Schreibtisch.", "note", wrap=True), spacing=12)

    def share(self, *_):
        page = vbox(spacing=12); self.fill_share(page); return page

    def fill_share(self, page, error=""):
        for c in page.get_children(): page.remove(c)
        user, host = GLib.get_user_name(), os.uname().nodename; folder = next((l.split("= ", 1)[1].strip() for l in out("cat", "/etc/samba/smb.conf").splitlines() if l.startswith("path = " + GLib.get_home_dir())), "")
        on = bool(folder) and out("systemctl", "is-active", "smbd").strip() == "active"; name = os.path.basename(folder)
        pw = Gtk.Entry(visibility=False, placeholder_text=T("Passwort für den Zugriff"))
        def call(args, text=""):
            page.set_sensitive(False)
            def work():
                p = subprocess.run(admin(*args), input=text + "\n", capture_output=True, text=True); print(p.stderr, file=sys.stderr)
                GLib.idle_add(lambda: (page.set_sensitive(True), self.fill_share(page, "" if p.returncode == 0 else T("Das hat nicht geklappt. Es wurde nichts geändert.") if p.returncode in (126, 127) else (p.stdout.strip() or T("Das hat nicht geklappt."))), False)[-1])
            threading.Thread(target=work, daemon=True).start()
        def turn_on(*_):
            if len(pw.get_text()) < 4: self.fill_share(page, T("Das Passwort braucht mindestens 4 Zeichen.")); return
            call(("freigabe", "an", user), pw.get_text())
        pw.connect("activate", turn_on)
        kids = [label("Ein Ordner, den Mac und Windows-PC in deinem Heimnetz sehen. Von außerhalb ist er nicht erreichbar.", wrap=True)]
        if on:
            kids += [text_button(T("Ordner „{}“ öffnen").format(name), lambda: run("thunar", folder), "on", "folder-open", h=36)]
            for k, v in (("Mac", T("Finder, Netzwerk, {}").format(host)), ("Windows", f"\\\\{host}\\{name}"), ("Benutzer", user)):
                a = label(k, "head"); a.set_size_request(90, -1); kids.append(hbox(a, label(v, "mono", wrap=True, expand=True)))
            kids += [Gtk.Separator(), hbox(pw, text_button("Passwort ändern", turn_on, icon_name="lock"), expand=pw), text_button("Freigabe ausschalten", lambda: call(("freigabe", "aus")), "raised", "x")]
        else: kids += [hbox(pw, text_button("Einschalten", turn_on, "on", "share-2"), expand=pw), label("Das Passwort gibst du am Mac oder PC beim ersten Verbinden ein. Es darf ein anderes sein als dein Passwort für Neonkern.", "note", wrap=True)]
        if error: kids.append(label(error, "hot", wrap=True))
        kids += [Gtk.Separator(), text_button("Andere Rechner im Netz zeigen", lambda: run("thunar", "network:///"), icon_name="server")]
        for k in kids: page.pack_start(k, False, False, 0)
        page.show_all()

    def updates(self):
        if LIVE and not PORTABLE: return vbox(label("Neonkern läuft gerade vom Stick. Updates würden nur im Arbeitsspeicher landen und wären nach dem Ausschalten weg. Installiere Neonkern zuerst auf die Festplatte.", "note", wrap=True),
                             text_button("Neonkern installieren", lambda: run("neonkern-installieren"), "on", "download", h=36), spacing=14)
        state, bar = label(T("Installiert ist Neonkern {}.").format(VERSION), wrap=True), SegmentBar("Fortschritt", height=16); bar.set_no_show_all(True)
        def fetch(r):
            self.fresh.set_sensitive(False); bar.show(); state.set_text(T("Lädt …"))
            def work():
                path = None
                try: path = quelle.download(r, lambda v: GLib.idle_add(bar.set, v)); p = subprocess.run([*admin("paket"), path, quelle.sha(path)], capture_output=True, text=True); rc = p.returncode; print(p.stdout, p.stderr, file=sys.stderr)
                except OSError as e: print(e, file=sys.stderr); rc = 1
                finally:
                    if path: quelle.discard(path)
                GLib.idle_add(done, rc)
            def done(rc): bar.hide(); self.fresh.set_sensitive(True); state.set_text(T("Das hat nicht geklappt. Es wurde nichts geändert." if rc else "Fertig. Die neue Version gilt nach dem nächsten Anmelden."))
            threading.Thread(target=work, daemon=True).start()
        def look():
            state.set_text(T("Sucht …"))
            def work():
                try: r = quelle.newer("neonkern"); t = None if r else "Du hast die neueste Version."
                except (OSError, ValueError): r, t = None, "GitHub ist nicht erreichbar. Besteht eine Internetverbindung?"
                def show():
                    state.set_text(T(t) if t else T("Neonkern {} ist da.").format(quelle.pretty(r["version"])))
                    if r:
                        box = self.fresh.get_parent(); box.remove(self.fresh); self.fresh = text_button("Laden und installieren", lambda: fetch(r), "on", "download", h=36); box.pack_start(self.fresh, True, True, 0); box.reorder_child(self.fresh, 0); box.show_all()
                GLib.idle_add(show)
            threading.Thread(target=work, daemon=True).start()
        def choose():
            f = Gtk.FileFilter(); f.set_name(T("Pakete (.deb)")); f.add_pattern("*.deb")
            if name := self.pick_file("Paket öffnen", f): run("neonkern-paket", name)
        self.fresh = text_button("Nach neuer Version suchen", look, icon_name="search", h=36)
        return vbox(label("Programme und Sicherheit", "head"), label("Sicherheitsupdates holt Neonkern täglich von selbst, sobald eine Internetverbindung besteht. Alle übrigen Updates startest du hier.", "note", wrap=True),
                    text_button("Jetzt aktualisieren", lambda: terminal("Neonkern aktualisieren", "sudo /usr/lib/neonkern/admin update"), "on", "refresh-cw", h=36), Gtk.Separator(),
                    label("Neonkern selbst", "head"), state, bar, hbox(self.fresh, text_button("Paket öffnen …", choose, icon_name="package", h=36), homogeneous=True),
                    choice("Täglich nach neuen Versionen sehen", ON_OFF, prefs["nk_check"], setting("nk_check")), spacing=12)

    def system(self):
        cpu = (re.search(r"model name\s+: (.+)", open("/proc/cpuinfo").read()) or [0, "Unbekannt"])[1]
        ram = int(re.search(r"MemTotal:\s+(\d+)", open("/proc/meminfo").read())[1]) / 1e6
        gpu = [l.split(": ", 1)[1] for l in out("lspci").splitlines() if "VGA" in l or "3D controller" in l] or ["Unbekannt"]
        s = os.statvfs("/")
        rows = [("Version", f"Neonkern {VERSION}"), ("Kernel", os.uname().release), ("Prozessor", re.sub(r"\s+", " ", cpu)), ("Speicher", f"{num(ram)} GB"), ("Grafik", gpu[0]),
                ("Platte", T("{} GB, {} GB frei").format(num(s.f_blocks * s.f_frsize / 1e9, 0), num(s.f_bavail * s.f_frsize / 1e9, 0))), ("Startart", "UEFI" if os.path.exists("/sys/firmware/efi") else "BIOS")]
        g = Gtk.DrawingArea(); g.set_size_request(76, 76); g.connect("draw", lambda w, cr: logo(cr, 0, 0, 72))
        lines = []
        for k, v in rows:
            a, b = label(k, "head"), label(v, "mono", wrap=True, expand=True); a.set_size_request(96, -1); a.set_yalign(0); b.set_max_width_chars(36); lines.append(hbox(a, b))
        extra = []
        if os.path.exists("/etc/grub.d/15_windows"):
            found = re.findall(r"^GRUB_DEFAULT=(.*)$", "\n".join(open(f).read() for f in sorted(glob.glob("/etc/default/grub.d/*.cfg"))), re.M)
            def pick(v):
                if subprocess.run(admin("startsystem", v)).returncode: notify("Nicht geändert", "Die Startauswahl wurde nicht umgestellt.")
            extra = [Gtk.Separator(), choice("Beim Einschalten startet von selbst", [("neonkern", "Neonkern"), ("windows", "Windows")], "windows" if found and "Windows" in found[-1] else "neonkern", pick)]
        return vbox(hbox(g, vbox(Glitch("NEONKERN", 34), label("System für alle Rechner", "mono"), label("Cyberpunk C64 Command Edition", "on"), spacing=2), spacing=18), Gtk.Separator(), *lines, *extra,
                    label("Freie Software ohne Gewähr, gebaut aus Paketen von Ubuntu 24.04. Unabhängiges Fanprojekt, ohne Verbindung zu Commodore, Ultimate oder Canonical.", "note", wrap=True),
                    text_button("Systemcheck: Läuft hier alles?", lambda: run("neonkern-check"), "on", "stethoscope", h=36), hbox(text_button("Laufwerke verwalten", lambda: run("gnome-disks"), icon_name="hard-drive"), text_button("Lizenzen", lambda: run("mousepad", "/usr/share/doc/neonkern/copyright"), icon_name="file-text"), homogeneous=True), spacing=10)


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css()
    Gtk.Window.set_default_icon_name("neonkern")
    Settings(sys.argv[1] if len(sys.argv) > 1 else "aussehen"); Gtk.main()
