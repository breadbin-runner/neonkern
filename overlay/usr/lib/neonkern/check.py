#!/usr/bin/python3
"""Systemcheck: Was läuft auf diesem PC? Den Bericht dazu kann man speichern oder kopieren.

check.py          Fenster
check.py --text   Bericht im Terminal, ohne die Prüfungen mit Rückfrage
check.py --gl     Name der 3D-Grafik. Läuft als eigener Prozess, weil kaputte Treiber dabei abstürzen können."""
from array import array
from concurrent.futures import ThreadPoolExecutor
import ctypes, glob, re, socket, sys, threading, time, wave
import pulsectl
from nk import *
from nk import out as OUT
import apply, quelle

OK, WARN, BAD, NONE = "ok", "warn", "bad", "none"
LOOK = {OK: ("circle-check", ACCENTS["green"][0], "In Ordnung"), WARN: ("circle-alert", ACCENTS["yellow"][0], "Hinweis"),
        BAD: ("x-circle", "#FF2A6D", "Problem"), NONE: ("info", DIM, "Info")}


def out(*cmd, **kw): return OUT(*cmd, env={**os.environ, "LC_ALL": "C.UTF-8"}, **kw)  # rfkill und ldd antworten sonst auf Deutsch


def read(path):
    try:
        with open(path, errors="replace") as f: return f.read().strip()
    except OSError: return ""


def driver(path): return os.path.basename(os.path.realpath(path + "/driver")) if os.path.exists(path + "/driver") else ""


def pci():
    """(Klasse, Hersteller, Name, Treiber) aller PCI-Geräte."""
    names = dict(l.split(" ", 1) for l in out("lspci", "-D").splitlines() if " " in l)
    return [(read(d + "/class")[2:6], read(d + "/vendor"), re.sub(r" \(rev \w+\)$", "", names.get(os.path.basename(d), "").partition(": ")[2]) or T("Unbekannt"), driver(d)) for d in sorted(glob.glob("/sys/bus/pci/devices/*"))]


def is_wlan(name): return bool(re.search(r"wi-?fi|wlan|wireless|802\.11", name, re.I)) and "bluetooth" not in name.lower()


def usb_free():
    """USB-Geräte, um die sich kein Treiber kümmert: (Name, ist es Bluetooth?)."""
    r = []
    for d in sorted(glob.glob("/sys/bus/usb/devices/[0-9]*")):
        parts = glob.glob(d + ":*")
        if ":" in d or not parts or any(driver(p) for p in parts): continue
        name = read(d + "/product") or f"{read(d + '/idVendor')}:{read(d + '/idProduct')}"
        r.append((name, "bluetooth" in name.lower() or not is_wlan(name) and "e0" in {read(p + "/bInterfaceClass") for p in parts}))
    return r


def blocked(kind):
    """Funk gesperrt: '' oder 'soft' (ausgeschaltet) oder 'hard' (Schalter am Gerät)."""
    rows = [l.split() for l in out("rfkill", "--noheadings", "--output", "TYPE,SOFT,HARD").splitlines()]
    return "hard" if any(r[0] == kind and r[2] == "blocked" for r in rows if len(r) > 2) else "soft" if any(r[0] == kind and r[1] == "blocked" for r in rows if len(r) > 2) else ""


def batteries(): return [d for d in sorted(glob.glob("/sys/class/power_supply/*")) if read(d + "/type") == "Battery" and read(d + "/scope") != "Device"]


# --- Prüfungen: jede gibt Zustand und einen Satz zurück -----------------------------------------

def graphics():
    names = ", ".join(n for c, _, n, _ in pci() if c.startswith("03")) or T("Unbekannt")
    gl = out(sys.executable, os.path.abspath(__file__), "--gl", timeout=20)
    if not gl.strip() or re.search("llvmpipe|softpipe|swrast", gl): return WARN, T("{}. Das Bild läuft ohne Hilfe der Grafikkarte, Videos können ruckeln.").format(names)
    return OK, names


def display():
    now = ", ".join(v[0].replace("x", " × ") for v in apply.screens().values() if v[0]) or T("Unbekannt")
    if out("brightnessctl", "-m", "-c", "backlight"): return OK, T("{}, Helligkeit regelbar").format(now)
    return (WARN, T("{}. Die Helligkeit lässt sich nicht regeln.").format(now)) if batteries() else (OK, now)


def wifi():
    devs = [os.path.dirname(d) for d in glob.glob("/sys/class/net/*/phy80211")]
    if not devs:
        cards = [(v, n) for c, v, n, _ in pci() if c == "0280" or c == "0200" and is_wlan(n)] + [("", n) for n, _ in usb_free() if is_wlan(n)]
        if not cards: return NONE, T("Kein WLAN-Gerät gefunden.")
        return BAD, T("Dieses WLAN-Gerät läuft nicht: {}.").format(cards[0][1]) + (" " + T("Hol dir in den Einstellungen unter „Programme“ den Treiber „Broadcom-WLAN“.") if cards[0][0] == "0x14e4" else "")
    lock = blocked("wlan")
    if lock == "hard": return WARN, T("Ein Schalter oder eine Taste am PC sperrt das WLAN.")
    if lock or out("nmcli", "radio", "wifi").strip() == "disabled": return WARN, T("WLAN ist ausgeschaltet.")
    nets = {l for l in out("nmcli", "-t", "-f", "SSID", "device", "wifi", "list", timeout=25).splitlines() if l}
    return (OK, T("Netze in Reichweite: {}, Treiber {}").format(len(nets), driver(devs[0] + "/device"))) if nets else (WARN, T("Das WLAN-Gerät läuft, sieht aber keine Netze."))


def cable():
    devs = [d for d in glob.glob("/sys/class/net/*") if read(d + "/type") == "1" and os.path.exists(d + "/device") and not os.path.exists(d + "/phy80211")]
    lost = [n for c, _, n, d in pci() if c == "0200" and not d and not is_wlan(n)]
    if lost: return BAD, T("Dieser Netzwerkanschluss läuft nicht: {}.").format(lost[0])
    if not devs: return NONE, T("Kein Anschluss gefunden.")
    return (OK, T("Verbunden")) if any(read(d + "/carrier") == "1" for d in devs) else (NONE, T("Kein Kabel angeschlossen."))


def internet():
    try: socket.create_connection(("github.com", 443), 6).close()
    except OSError: return WARN, T("Keine Verbindung ins Internet.")
    return OK, T("Verbunden")


def bluetooth():
    if blocked("bluetooth"): return NONE, T("Bluetooth ist ausgeschaltet.")  # Manche Notebooks trennen das Gerät dabei ganz
    if glob.glob("/sys/class/bluetooth/hci*"): return (OK, T("Bereit")) if out("bluetoothctl", "list") else (BAD, T("Das Bluetooth-Gerät startet nicht."))
    lost = [n for n, bt in usb_free() if bt]
    return (BAD, T("Dieses Bluetooth-Gerät läuft nicht: {}.").format(lost[0])) if lost else (NONE, T("Kein Bluetooth-Gerät gefunden."))


def pulse(fn):
    try:
        with pulsectl.Pulse("neonkern-check") as p: return fn(p)
    except pulsectl.PulseError: return None


def title(x): return "Bluetooth" if x.name.startswith("bluez") else x.description  # Kopfhörer heißen oft wie ihr Besitzer


def sound():
    r = pulse(lambda p: ([s for s in p.sink_list() if s.name != "auto_null"], p.server_info().default_sink_name))
    if r is None: return BAD, T("Der Tondienst läuft nicht.")
    if not r[0]: return (BAD if any(c in ("0401", "0403") for c, *_ in pci()) else NONE), T("Keine Tonausgabe gefunden.")
    s = next((s for s in r[0] if s.name == r[1]), r[0][0])
    return (WARN, T("{} ist stumm geschaltet.").format(title(s))) if s.mute or s.volume.value_flat < .05 else (OK, title(s))


def microphone():
    s = pulse(lambda p: [s for s in p.source_list() if not s.name.endswith(".monitor")])
    return (OK, title(s[0])) if s else (NONE, T("Kein Mikrofon gefunden."))


def cameras(): return [d for d in sorted(glob.glob("/sys/class/video4linux/video*")) if read(d + "/index") == "0"]


def camera():
    c = cameras(); return (OK, read(c[0] + "/name")) if c else (NONE, T("Keine Kamera gefunden."))


def battery():
    b = batteries()
    if not b: return NONE, T("Kein Akku gefunden.")
    left = T("Geladen zu {}").format(", ".join(percent(int(read(d + "/capacity") or 0) / 100) for d in b))
    sizes = [(int(read(f"{d}/{k}_full") or 0), int(read(f"{d}/{k}_full_design") or 0)) for d in b for k in ("energy", "charge")]
    health = min((a / full for a, full in sizes if a and full), default=None)
    if health is None: return OK, left
    return OK if health >= .6 else WARN, T("{}. Der Akku fasst noch {} der ursprünglichen Menge.").format(left, percent(min(health, 1)))


def memory():
    gb = int(re.search(r"MemTotal:\s+(\d+)", read("/proc/meminfo"))[1]) / 1e6
    return (OK, f"{num(gb)} GB") if gb > 1.8 else (WARN, T("{} GB. Zum Surfen ist das knapp, öffne nur wenige Seiten.").format(num(gb)))


def disk():
    drives = [d for d in out("udisksctl", "dump", timeout=20).split("\n/org/freedesktop/UDisks2/") if "UDisks2.Drive:" in d and not re.search(r"ConnectionBus: +usb|MediaRemovable: +true|\n    Size: +0\n", d)]
    model = lambda d: re.search(r"\n    Model: *(.*)", d)[1].strip() or T("Festplatte")
    sick = [d for d in drives if re.search(r"SmartFailing: +true|SmartNumBadSectors: +[1-9]|SmartCriticalWarning: +\S", d)]
    if sick: return BAD, T("{} meldet Fehler. Sichere deine Dateien bald.").format(model(sick[0]))
    if LIVE: return (OK, ", ".join(f"{model(d)}, {num(int(re.search(r'Size: +(\d+)', d)[1]) / 1e9, 0)} GB" for d in drives)) if drives else (BAD, T("Keine Festplatte gefunden. Steht das BIOS auf RAID, stelle es auf AHCI um."))
    s = os.statvfs("/"); free = s.f_bavail * s.f_frsize / 1e9
    return (OK, T("{} GB frei").format(num(free))) if free > 2 else (WARN, T("Nur noch {} GB frei.").format(num(free)))


def drivers():
    # Netzwerk und WLAN haben eigene Zeilen. Brücken, Sensoren und Ähnliches stehen nur im Bericht, sie laufen oft ganz ohne Treiber.
    lost = [n for c, _, n, d in pci() if not d and (c[:2] == "04" or c in ("0104", "0300", "0302", "0805", "0c03"))]
    return (WARN, T("Ohne Treiber: {}.").format(", ".join(lost))) if lost else (OK, T("Alle wichtigen Geräte haben einen Treiber."))


def services():
    bad = [l.split()[0] for who in ([], ["--user"]) for l in out("systemctl", *who, "--failed", "--plain", "--no-legend").splitlines() if l]
    return (WARN, T("Nicht gestartet: {}.").format(", ".join(bad))) if bad else (OK, T("Alle laufen."))


def command():
    v = quelle.installed("c64")
    if not v: return NONE, T("C64 Command ist nicht installiert.")
    lost = re.findall(r"(\S+) => not found", out("ldd", "/opt/cyberpunk-c64-command/cyberpunk-c64-command"))
    return (BAD, T("Es fehlt: {}.").format(", ".join(lost))) if lost else (OK, T("Version {}").format(quelle.pretty(v)))


def ultimate():
    """Der C64 Ultimate antwortet auf UDP-Port 64 mit Modell und Firmware, genau so sucht ihn C64 Command."""
    token = os.urandom(8).hex(); goals = {"255.255.255.255", *re.findall(r" brd ([\d.]+)", out("ip", "-4", "-o", "addr"))}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1); s.settimeout(.7)
        for _ in range(3):
            for g in goals:
                try: s.sendto(b"json" + token.encode(), (g, 64))
                except OSError: pass
            try:
                while True:
                    d = json.loads(s.recv(2048))
                    if d.get("your_string") == token and re.search("ultimate|u64", str(d.get("product")), re.I):
                        name, version = str(d["product"]), str(d.get("firmware_version")); return OK, name if version in name else f"{name}, Firmware {version}"
            except (OSError, ValueError, AttributeError): pass
    return NONE, T("Keiner im Heimnetz gefunden. Er muss eingeschaltet und im selben Netz sein.")


def keyboard(): return NONE, T("Tippe diese Zeichen ab: {}").format(letters())


def letters():
    layout = (re.search(r"layout:\s+(\w+)", out("setxkbmap", "-query")) or [0, "de"])[1]
    return {"de": "zyäöüß@", "at": "zyäöüß@", "ch": "zyäöü@"}.get(layout, "zy@#'")


CHECKS = [("Grafik", graphics), ("Bildschirm", display), ("WLAN", wifi), ("Netzwerkkabel", cable), ("Internet", internet), ("Bluetooth", bluetooth), ("Ton", sound), ("Mikrofon", microphone),
          ("Kamera", camera), ("Tastatur", keyboard), ("Akku", battery), ("Speicher", memory), ("Platte", disk), ("Treiber", drivers), ("Systemdienste", services), ("C64 Command", command), ("C64 Ultimate", ultimate)]


def check(fn):
    try: return fn()
    except Exception as e: print(fn.__name__, repr(e), file=sys.stderr); return WARN, T("Das ließ sich nicht prüfen.") + f" ({type(e).__name__})"


# --- Bericht --------------------------------------------------------------------------------------

def clean(s):
    """Namen, Adressen und Kennungen aus dem Bericht nehmen. Er landet oft öffentlich auf GitHub."""
    names = {GLib.get_user_name(), GLib.get_real_name(), os.uname().nodename, *(re.sub(r"\\(.)", r"\1", l) for l in out("nmcli", "-t", "-f", "NAME", "connection").splitlines()),
             *(l for l in out("nmcli", "-t", "-e", "no", "-f", "SSID", "device", "wifi", "list", "--rescan", "no").splitlines())} - {"", "Unknown", "neon", "neonkern", "Neonkern", "lo"}
    for n in sorted(names, key=len, reverse=True): s = re.sub(rf"(?<!\w){re.escape(n)}(?!\w)", "***", s)
    for p in (r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b", r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b", r"\b(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}\b", r"(?<![\w:])[0-9a-f:]*::[0-9a-f:]*", r"\b\d{1,3}(?:\.\d{1,3}){3}\b", r"(?<=serialnumber: )\S+"): s = re.sub(p, "***", s, flags=re.I)
    return s


def report(results):
    dmi = lambda *k: " ".join(dict.fromkeys(filter(None, (read("/sys/class/dmi/id/" + x) for x in k)))) or "?"
    uefi = os.path.exists("/sys/firmware/efi"); secure = glob.glob("/sys/firmware/efi/efivars/SecureBoot-*")
    try: locked = bool(secure) and open(secure[0], "rb").read()[-1] == 1
    except OSError: locked = False
    how = T("vom Stick, portabel" if PORTABLE else "vom Stick, zum Ausprobieren" if LIVE else "installiert neben Windows" if os.path.exists("/etc/grub.d/15_windows") else "installiert")
    log = lambda *k: out("journalctl", "-k", "-b", "-o", "cat", "--no-pager", *k, timeout=20, errors="replace")
    kernel = [l for l in dict.fromkeys(log("-p", "4").splitlines()) if re.search("firmware|fail|error|timeout|unsupported|warning:|bug:|rip:|ubsan:", l, re.I)]; pm = log()
    try: own = re.findall(r"^Traceback.*?^\S[^\n]*$", open(GLib.get_home_dir() + "/.xsession-errors", errors="replace").read(), re.M | re.S)[-3:]
    except OSError: own = []
    parts = [("PCI", out("lspci", "-nnk")), ("USB", out("lsusb", errors="replace") + "".join(f"no driver: {n}\n" for n, _ in usb_free())), ("OpenGL", out(sys.executable, os.path.abspath(__file__), "--gl", timeout=20)), ("Displays", "\n".join(f"{k}: {v[0]}" for k, v in apply.screens().items())),
             ("Network", "\n".join(f"{os.path.basename(d)}: {driver(d + '/device')}" for d in sorted(glob.glob("/sys/class/net/*")) if os.path.exists(d + "/device")) + "\n" + out("rfkill")),
             ("Input", "\n".join(re.findall(r'^N: Name="(.*)"$', read("/proc/bus/input/devices"), re.M))), ("Sound", read("/proc/asound/cards") + "\n" + "\n".join(f"{title(s)}, {percent(s.volume.value_flat)}{', muted' if s.mute else ''}" for s in pulse(lambda p: p.sink_list()) or [])),
             ("Boot", out("systemd-analyze", "time") + read("/proc/cmdline") + f"\nmem_sleep: {read('/sys/power/mem_sleep')}, slept {pm.count('PM: suspend entry')}, woke {pm.count('PM: suspend exit')}"), ("Kernel messages", "\n".join(kernel[-80:])), ("Neonkern errors", "\n\n".join(own))]
    head = [f"{T('Neonkern Systemcheck')}, {time.strftime('%Y-%m-%d %H:%M')}", "", f"Neonkern: {quelle.pretty(quelle.installed('neonkern')) or '?'}, {how}", f"PC: {dmi('sys_vendor', 'product_name', 'product_version')}",
            f"BIOS: {dmi('bios_version', 'bios_date')}, {'UEFI' if uefi else 'BIOS'}{', Secure Boot' if locked else ''}", f"CPU: {os.cpu_count()} x {(re.search(r'model name\s+: (.+)', read('/proc/cpuinfo')) or [0, '?'])[1]}", f"Kernel: {os.uname().release}", ""]
    marks = {OK: "OK", WARN: T("Hinweis"), BAD: "Problem", NONE: "--"}
    return clean("\n".join(head + [f"[{marks[s]}] {T(n)}: {t}" for n, (s, t) in results.items()] + [f"\n--- {k} ---\n{v.strip()}" for k, v in parts if v.strip()]) + "\n")


# --- Fenster --------------------------------------------------------------------------------------

class Check(NeonWindow):
    def __init__(self):
        super().__init__()
        self.titlebar("SYSTEMCHECK"); self.set_position(Gtk.WindowPosition.CENTER); self.connect("destroy", Gtk.main_quit)
        self.sum, self.bar, self.rows, self.results, self.busy = Glitch("", 30), SegmentBar("Fortschritt", height=12), {}, {}, False
        col = self.col = vbox(spacing=14); col.set_margin_end(12)
        for name, _ in CHECKS:
            img, text, extra = Gtk.Image(), label("", "note", wrap=True), hbox(spacing=6); extra.set_valign(Gtk.Align.CENTER)
            text.set_max_width_chars(46); body = vbox(label(name, "mono"), text, spacing=2); self.rows[name] = (img, text, extra)
            img.set_valign(Gtk.Align.START); img.set_size_request(24, 24); col.pack_start(hbox(img, body, extra, spacing=12, expand=body), False, False, 0)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); sw.add(col)
        d = Gdk.Display.get_default(); g = (d.get_primary_monitor() or d.get_monitor(0)).get_geometry(); sw.set_size_request(600, max(180, min(g.height - 330, 470)))
        self.foot = hbox(text_button("Neu prüfen", self.start, icon_name="refresh-cw", h=36), text_button("Bericht kopieren", self.copy, icon_name="clipboard-list", h=36), text_button("Bericht speichern", self.save, "on", "save", h=36), homogeneous=True)
        self.note = label("", "note", wrap=True)
        for w in (vbox(self.sum, self.bar, spacing=6), sw, self.note, self.foot): self.inner.pack_start(w, False, False, 0)
        self.buttons(); self.show_all(); self.start()

    def start(self):
        if self.busy: return
        self.busy = True; self.results = {}; self.foot.set_sensitive(False); self.buttons()
        self.note.set_text(T("Der Bericht beschreibt deinen PC. Namen, Netzwerke, Adressen und Seriennummern stehen nicht darin."))
        for img, text, _ in self.rows.values(): img.set_from_pixbuf(icon("clock", 20, DIM)); text.set_text(T("Prüft …"))
        self.sum.set_text(T("PRÜFT …")); self.bar.set(0); self.bar.show()
        def work():
            with ThreadPoolExecutor(6) as pool:
                for name, fn in CHECKS: pool.submit(lambda n=name, f=fn: GLib.idle_add(self.put, n, *check(f)))
        threading.Thread(target=work, daemon=True).start()

    def put(self, name, state, text):
        """Ergebnis eintragen. Gilt auch für die Prüfungen mit Rückfrage."""
        img, line, _ = self.rows[name]; sym, color, word = LOOK[state]
        self.results[name] = (state, text); img.set_from_pixbuf(icon(sym, 20, color)); img.get_accessible().set_name(T(word)); line.set_text(text)
        self.bar.set(len(self.results) / len(CHECKS))
        if len(self.results) == len(CHECKS): self.done()
        return False

    def done(self):
        if self.busy:
            self.busy, self.auto = False, dict(self.results); self.foot.set_sensitive(True); self.bar.hide()
            # Was Aufmerksamkeit braucht, steht oben
            for i, (name, _) in enumerate(sorted(CHECKS, key=lambda c: {BAD: 0, WARN: 1}.get(self.auto[c[0]][0], 2))): self.col.reorder_child(self.rows[name][0].get_parent(), i)
        bad, warn = (sum(s == x for s, _ in self.results.values()) for x in (BAD, WARN))
        self.sum.set_text(", ".join(filter(None, (bad and (T("1 PROBLEM") if bad == 1 else T("{} PROBLEME").format(bad)), warn and (T("1 HINWEIS") if warn == 1 else T("{} HINWEISE").format(warn))))) or T("ALLES LÄUFT"))
        here = lambda n: self.auto[n][0] != NONE
        for name, ok, w in (("Ton", here("Ton"), lambda: self.ask("Ton", "Testton", tone, "Links und rechts gehört?", "Der Testton war nicht richtig zu hören. Wähle im Mixer unten rechts eine andere Ausgabe.")),
                            ("Kamera", here("Kamera"), lambda: self.ask("Kamera", "Bild zeigen", lambda: run("mpv", "--profile=low-latency", "--geometry=640x480", "--title=" + T("Kamera"), "av://v4l2:/dev/" + os.path.basename(cameras()[0])), "Siehst du dich?", "Die Kamera zeigt kein Bild.")),
                            ("Tastatur", True, self.type_box), ("Bluetooth", blocked("bluetooth") == "soft", lambda: text_button("Einschalten", self.radio, icon_name="bluetooth")), ("C64 Command", here("C64 Command"), lambda: text_button("Starten", self.launch, icon_name="play"))):
            box = self.rows[name][2]
            if ok and not box.get_children(): box.pack_start(w(), False, False, 0); box.show_all()

    def buttons(self, name=None):
        """Knöpfe einer Zeile oder aller Zeilen entfernen."""
        for n, (_, _, box) in self.rows.items():
            for c in box.get_children() if name in (None, n) else (): box.remove(c)

    def ask(self, name, caption, action, question, bad):
        """Knopf für eine Prüfung, die nur der Mensch davor beurteilen kann."""
        box = self.rows[name][2]
        def answer(yes):
            self.buttons(name); self.put(name, *((OK, self.auto[name][1] + ", " + T("von dir geprüft")) if yes else (BAD, T(bad))))
        def go():
            action(); self.buttons(name)
            for w in (label(question, "note"), text_button("Ja", lambda: answer(True), "on"), text_button("Nein", lambda: answer(False))): box.pack_start(w, False, False, 0)
            box.show_all()
        return text_button(caption, go, icon_name="play")

    def radio(self):
        """Bluetooth einschalten. Der Zustand bleibt über Neustarts erhalten."""
        self.rows["Bluetooth"][2].set_sensitive(False); run("rfkill", "unblock", "bluetooth")
        GLib.timeout_add(4000, lambda: (self.rows["Bluetooth"][2].set_sensitive(True), self.buttons("Bluetooth"), self.put("Bluetooth", *check(bluetooth)))[-1])

    def type_box(self):
        want, e = letters(), Gtk.Entry(width_chars=12, show_emoji_icon=False)
        e.connect("changed", lambda *_: e.get_text() == want and self.put("Tastatur", OK, T("Alle Zeichen stimmen.")))
        e.connect("activate", lambda *_: e.get_text() != want and self.put("Tastatur", WARN, T("Getippt: {}, erwartet: {}. Die Belegung änderst du in den Einstellungen unter „Sprache“.").format(e.get_text()[:20], want)))
        return e

    def launch(self):
        """C64 Command starten und warten, bis sein Fenster da ist."""
        gi.require_version("Wnck", "3.0")
        from gi.repository import Wnck
        begin, screen, box = time.monotonic(), Wnck.Screen.get_default(), self.rows["C64 Command"][2]; screen.force_update()
        is_c64 = lambda w: "c64" in (w.get_class_group_name() or "").lower()
        def done(state, text):
            if self.wait: screen.disconnect(self.wait[0]); GLib.source_remove(self.wait[1]); self.wait = None
            self.buttons("C64 Command"); self.put("C64 Command", state, text)
        self.wait = None; v = self.auto["C64 Command"][1]
        if any(is_c64(w) for w in screen.get_windows()): done(OK, v + ", " + T("läuft gerade")); return
        self.wait = (screen.connect("window-opened", lambda _, w: is_c64(w) and done(OK, v + ", " + T("startet in {} Sekunden").format(num(time.monotonic() - begin)))),
                     GLib.timeout_add_seconds(60, lambda: (done(BAD, T("C64 Command hat sich nach 60 Sekunden nicht gezeigt.")), False)[1]))
        box.get_children()[0].set_sensitive(False); run("cyberpunk-c64-command")

    def make(self, then):
        self.foot.set_sensitive(False); results = {n: self.results[n] for n, _ in CHECKS}
        def work(): s = report(results); GLib.idle_add(lambda: (self.foot.set_sensitive(True), then(s), False)[-1])
        threading.Thread(target=work, daemon=True).start()

    def copy(self): self.make(lambda s: (Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(s, -1), self.note.set_text(T("Der Bericht ist kopiert. Mit Strg + V fügst du ihn in eine Nachricht ein."))))

    def save(self):
        def write(s):
            d = Gtk.FileChooserDialog(title=T("Bericht speichern"), transient_for=self, action=Gtk.FileChooserAction.SAVE, do_overwrite_confirmation=True)
            d.add_buttons(T("Abbrechen"), Gtk.ResponseType.CANCEL, T("Speichern"), Gtk.ResponseType.OK)
            d.set_current_folder(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOCUMENTS) or GLib.get_home_dir()); d.set_current_name("Neonkern-Systemcheck.txt")
            path = d.get_filename() if d.run() == Gtk.ResponseType.OK else None; d.destroy()
            if not path: return
            try:
                with open(path, "w") as f: f.write(s)
            except OSError as e: self.note.set_text(T("Das hat nicht geklappt.") + f" ({e.strerror})"); return
            self.note.set_text(T("Gespeichert: {}").format(path) + ("\n" + T("Liegt die Datei nicht auf einem anderen USB-Laufwerk, ist sie nach dem Ausschalten weg.") if LIVE and not PORTABLE and not path.startswith("/media/") else ""))
        self.make(write)


def tone():
    """Kurze Tonfolge wie vom C64, erst links, dann rechts."""
    rate, a = 44100, array("h")
    for side in (0, 1):
        for i in range(24):  # Arpeggio über einen Dur-Akkord
            f = 440 * 2 ** ((0, 4, 7, 12)[i % 4] / 12)
            for n in range(rate // 25):
                v = int((9000 if (n * f / rate) % 1 < .4 else -9000) * (1 - i / 30)); a.extend((v, 0) if side == 0 else (0, v))
        a.extend([0] * (rate // 2))
    path = RUNTIME + "/neonkern-testton.wav"
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate); w.writeframes(a.tobytes())
    run("paplay", path)


if __name__ == "__main__":
    if "--gl" in sys.argv:
        w = Gtk.Window(type=Gtk.WindowType.POPUP); w.realize(); c = w.get_window().create_gl_context(); c.realize(); c.make_current()
        name = ctypes.CDLL("libGL.so.1").glGetString; name.restype = ctypes.c_char_p; print(name(0x1F01).decode())
    elif "--text" in sys.argv: print(report({n: check(f) for n, f in CHECKS if f is not keyboard}))
    else:
        GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css(); Gtk.Window.set_default_icon_name("neonkern-check")
        Check(); Gtk.main()
