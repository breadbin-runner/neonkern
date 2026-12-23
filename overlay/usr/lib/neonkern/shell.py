#!/usr/bin/python3
"""Neonkern-Oberfläche: Schreibtisch, Leiste, Startmenü, Mixer, WLAN, Tastenanzeige."""
from array import array
import glob, math, os, re, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nk import *
gi.require_version("Wnck", "3.0")
gi.require_version("GdkX11", "3.0")
from gi.repository import Gio, GdkX11, Wnck
import pulsectl
import apply, c64, knips, quelle
from live import Live
from verlauf import History

BAR = 40
C64 = "cyberpunk-c64-command"
APPS = [  # Desktop-Datei, Name im Menü, Symbol
    (C64, "C64 Command", None), ("org.gnome.Epiphany", "Internet", "globe"), ("thunar", "Dateien", "folder"),
    ("abiword", "Schreiben", "file-text"), ("org.gnumeric.gnumeric", "Tabellen", "table-2"),
    ("org.xfce.mousepad", "Notizen", "file-type"), ("galculator", "Rechner", "calculator"),
    ("mpv", "Musik & Video", "play"), ("org.xfce.ristretto", "Bilder", "image"),
    ("org.gnome.Evince", "PDF", "file"), ("neonkern-knips", "Knips", None),
    ("simple-scan", "Scannen", "scan"), ("system-config-printer", "Drucker", "printer"),
    ("blueman-manager", "Bluetooth", "bluetooth"), ("org.gnome.DiskUtility", "Laufwerke", "hard-drive"),
    ("xarchiver", "Archive", "archive"), ("xfce4-taskmanager", "Prozesse", "activity"),
    ("xfce4-terminal", "Terminal", "terminal"), ("neonkern-check", "Systemcheck", "stethoscope"), ("neonkern-einstellungen", "Einstellungen", "settings")]
HIDDEN = {"nm-applet", "nm-connection-editor", "blueman-adapters", "htop", "openbox", "picom", "neonkern-installieren", "neonkern-paket", "neonkern-c64", "xfce4-screenshooter",
          "org.xfce.mousepad-settings", "thunar-bulk-rename", "thunar-settings", "thunar-volman-settings",
          "xfce4-terminal-settings", "python3.12", "gcr-prompter", "gcr-viewer", "xdg-desktop-portal-gtk",
          "gnome-disk-image-mounter", "gnome-disk-image-writer", "org.gnome.Evince-previewer"}


def app_info(key):
    try: return Gio.DesktopAppInfo.new(key + ".desktop")
    except TypeError: return None


def launch(info):
    try: info.launch([], Gdk.Display.get_default().get_app_launch_context())
    except GLib.Error as e: notify("Start fehlgeschlagen", e.message)


def once(fn):
    """Symbole öffnen mit einem Klick. Den zweiten eines Doppelklicks übergehen, sonst öffnet sich alles zweimal."""
    last = [-9]
    def go():
        if time.monotonic() - last[0] > 1: last[0] = time.monotonic(); fn()
    return go


def background(fn, done=None):
    """fn in einem Thread, done(ergebnis) danach in der Oberfläche."""
    def work():
        try: r = fn()
        except Exception as e: print("Hintergrund:", e, file=sys.stderr); return
        if done: GLib.idle_add(lambda: (done(r), False)[1])
    threading.Thread(target=work, daemon=True).start()


class Frame(Gtk.Box):
    """Neonrahmen als Kasten innerhalb eines Fensters."""
    def __init__(self, **kw):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, **kw)
        self.connect("draw", self.on_draw)

    def on_draw(self, _, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        cut_path(cr, 0, 0, w, h, 16); cr.set_source_rgba(*rgb(INK), .82); cr.fill()
        cut_path(cr, .75, .75, w - 1.5, h - 1.5, 16); cr.set_line_width(1.5); cr.set_source_rgba(*rgb(prefs.color), .8); cr.stroke()


# --- Schreibtisch -------------------------------------------------------------------------------

class Desktop(Gtk.Window):
    def __init__(self, shell):
        super().__init__(type_hint=Gdk.WindowTypeHint.DESKTOP, decorated=False, skip_taskbar_hint=True, skip_pager_hint=True, title="Schreibtisch")
        self.get_style_context().add_class("nk")
        self.set_app_paintable(True)
        self.surface = None
        self.live = Live(self, self.covered, lambda: prefs["wallpaper"] and os.path.exists(prefs["wallpaper"]) and self.picture)
        self.connect("draw", self.on_draw)
        self.connect("delete-event", lambda *a: True)
        self.fixed = Gtk.Fixed(); self.add(self.fixed)
        icons = [("Dateien", "folder", lambda: launch(app_info("thunar"))), ("Internet", "globe", lambda: launch(app_info("org.gnome.Epiphany"))),
                 ("Einstellungen", "settings", lambda: run("neonkern-einstellungen"))]
        if app_info(C64): icons.insert(0, ("C64 Command", "joystick", lambda: launch(app_info(C64))))
        if LIVE: icons[:0] = [("Installieren", "download", lambda: run("neonkern-installieren")), *([("Systemcheck", "stethoscope", lambda: run("neonkern-check"))] if self.get_screen().get_height() > 640 else [])]
        col = vbox(spacing=10)
        for name, sym, fn in icons:
            special, name = sym == "download", T(name)
            b = CutButton(vbox(image(sym, 34, INK if special else None), label(name, "mono", x=.5), spacing=6), once(fn), style="on" if special else "raised", cut=12, w=104, h=84, name=name)
            if special: b.get_child().get_children()[1].set_markup(f'<span color="{INK}" weight="bold" size="9000">{name}</span>')
            else: b.get_child().get_children()[1].set_markup(f'<span color="{TEXT}" weight="bold" size="9000">{name}</span>')
            b.get_child().set_valign(Gtk.Align.CENTER)
            col.pack_start(b, False, False, 0)
            if sym == "joystick": self.fresh = text_button("Update", lambda: run("neonkern-c64"), "hot", h=22, size=10); self.fresh.set_no_show_all(True); col.pack_start(self.fresh, False, False, 0)
        self.icons, self.meter = col, SystemMeter()
        self.fixed.put(col, 24, 24); self.fixed.put(self.meter, 0, 0)
        screen = self.get_screen()
        for sig in ("size-changed", "monitors-changed"): screen.connect(sig, lambda *a: self.place())
        self.place()

    def place(self):
        screen = self.get_screen(); root = screen.get_root_window()
        w, h = root.get_width(), root.get_height()
        d = Gdk.Display.get_default(); mons = [d.get_monitor(i).get_geometry() for i in range(d.get_n_monitors())]
        m = (d.get_primary_monitor() or d.get_monitor(0)).get_geometry()
        self.move(0, 0); self.resize(w, h); self.set_size_request(w, h)
        self.fixed.move(self.icons, m.x + 24, m.y + 24)
        self.fixed.move(self.meter, m.x + m.width - 300 - 24, m.y + 24)
        self.meter.set_visible(m.width >= 760); self.meter.set_no_show_all(m.width < 760)
        self.surface = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); cr = cairo.Context(self.surface)
        for g in mons:
            try:
                if not prefs["wallpaper"]: raise OSError
                s = self.picture(g)
            except (OSError, GLib.Error): s = skyline(g.width, g.height)
            cr.set_source_surface(s, g.x, g.y); cr.paint()
        self.live.place(mons); self.queue_draw()

    def picture(self, g, lit=0):
        """Eigenes Hintergrundbild, formatfüllend. lit zeichnet so viele Segmente der Skyline darüber."""
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, g.width, g.height); cr = cairo.Context(s)
        p = GdkPixbuf.Pixbuf.new_from_file(prefs["wallpaper"]); k = max(g.width / p.get_width(), g.height / p.get_height())
        cr.save(); cr.translate((g.width - p.get_width() * k) / 2, (g.height - p.get_height() * k) / 2); cr.scale(k, k)
        Gdk.cairo_set_source_pixbuf(cr, p, 0, 0); cr.paint(); cr.restore()
        rows = city(g.width, g.height)[1]
        for j in range(lit):
            cr.set_source_rgba(*rgb(prefs.hot if j >= rows * .66 else prefs.color), .75)
            for x in range(0, g.width, PITCH): cr.rectangle(x + 3, g.height - (j + 1) * SEG, PITCH - 6, SEG - 5)
            cr.fill()
        return s

    def covered(self):
        """Verdecken große Fenster jeden Bildschirm? Dann braucht sich dahinter nichts zu bewegen."""
        full = [w.get_geometry() for w in Wnck.Screen.get_default().get_windows() if not w.is_minimized() and not w.is_skip_tasklist() and (w.is_maximized() or w.is_fullscreen())]
        return bool(full) and all(any(x <= m.x + m.width / 2 < x + b and y <= m.y + m.height / 2 < y + h for x, y, b, h in full) for m in self.live.monitors)

    def on_draw(self, _, cr):
        if not self.live.draw(cr): cr.set_source_surface(self.surface, 0, 0); cr.paint()


class SystemMeter(Frame):
    def __init__(self):
        super().__init__(spacing=10)
        self.set_size_request(300, -1)
        inner = vbox(label("SYSTEMPEGEL", "title"), spacing=10); inner.set_property("margin", 16)
        self.pack_start(inner, True, True, 0)
        self.rows = {}
        for k in ("Prozessor", "Speicher", "Platte"):
            v = label("–", "mono", x=1); bar = SegmentBar(k, limit=.85, height=12)
            inner.pack_start(vbox(hbox(label(k, "head", expand=True), v, expand=None), bar, spacing=4), False, False, 0)
            self.rows[k] = (bar, v)
        self.last = self.cpu()
        GLib.timeout_add_seconds(2, self.tick); self.tick()

    @staticmethod
    def cpu():
        f = [int(x) for x in open("/proc/stat").readline().split()[1:9]]
        return sum(f), f[3] + f[4]

    def tick(self):
        now = self.cpu(); dt = now[0] - self.last[0]
        busy = 1 - (now[1] - self.last[1]) / dt if dt else 0
        self.last = now
        mem = dict(re.findall(r"^(\w+):\s+(\d+)", open("/proc/meminfo").read(), re.M))
        total, avail = int(mem["MemTotal"]), int(mem["MemAvailable"])
        s = os.statvfs("/"); size = s.f_blocks * s.f_frsize; free = s.f_bavail * s.f_frsize
        gb = lambda b: num(b / 1e9)
        for k, v, t in (("Prozessor", busy, percent(busy)), ("Speicher", 1 - avail / total, f"{gb((total - avail) * 1024)} / {gb(total * 1024)} GB"),
                        ("Platte", 1 - free / size, T("{} GB frei").format(gb(free)))):
            self.rows[k][0].set(v); self.rows[k][1].set_text(t)
        return True


# --- Aufklappfenster ----------------------------------------------------------------------------

class Popup(NeonWindow):
    side = "right"
    def __init__(self):
        super().__init__(popup=True)
        self.closed = 0
        self.connect("focus-out-event", self.on_blur)
        self.connect("size-allocate", lambda w, a: self.anchor(a.width, a.height))
        self.connect("delete-event", lambda *a: (self.hide(), True)[1])

    def on_blur(self, *_):
        # Ein eigenes Kontextmenü nimmt den Fokus kurz weg, das Fenster bleibt dann offen.
        GLib.timeout_add(120, lambda: (not self.is_active() and not Gtk.grab_get_current() and self.dismiss(), False)[1])

    def dismiss(self):
        if self.get_visible(): self.closed = time.monotonic(); self.hide()

    def toggle(self):
        if self.get_visible() or time.monotonic() - self.closed < .3: self.dismiss(); return
        self.refresh(); self.inner.show_all()
        size = self.get_preferred_size()[1]; self.anchor(size.width, size.height)
        self.show(); self.present_with_time(Gdk.CURRENT_TIME)
        stamp = GdkX11.x11_get_server_time(self.get_window()); self.get_window().focus(stamp)

    def anchor(self, w, h):
        """Unten an der Leiste festhalten, auch wenn der Inhalt später wächst."""
        m = (Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)).get_geometry()
        gap = 8 - self.glow
        x = m.x + gap if self.side == "left" else m.x + m.width - w - gap
        self.move(x, m.y + m.height - BAR - h - gap)

    def refresh(self): pass


class StartMenu(Popup):
    side = "left"
    def __init__(self):
        super().__init__()
        self.titlebar("NEONKERN", close=False)
        self.search = Gtk.SearchEntry(placeholder_text=T("Programm suchen"))
        self.search.connect("search-changed", lambda *a: self.flow.invalidate_filter())
        self.search.connect("activate", lambda *a: self.launch_first())
        self.search.connect("stop-search", lambda *a: self.dismiss())
        self.flow = Gtk.FlowBox(homogeneous=True, max_children_per_line=4, min_children_per_line=4, column_spacing=6, row_spacing=6, selection_mode=Gtk.SelectionMode.NONE)
        self.flow.set_filter_func(lambda c: self.search.get_text().lower() in c.key)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True, max_content_height=432, min_content_height=200, width_request=468)
        sw.add(self.flow); self.scroll = sw
        name = GLib.get_real_name(); name = GLib.get_user_name() if name in ("", "Unknown") else name
        power = hbox(image("user", 16, DIM), label(name, "head", expand=True, ellipsize=True), spacing=6)
        for sym, tip, cmd in (("lock", "Sperren", ["dm-tool", "lock"]), ("moon", "Energie sparen", ["systemctl", "suspend"]), ("log-out", "Abmelden", ["openbox", "--exit"]),
                              *([("grid-2x2", "In Windows neu starten", ["pkexec", "/usr/lib/neonkern/windows-start"])] if os.path.exists("/etc/grub.d/15_windows") else []),
                              ("rotate-cw", "Neu starten", ["systemctl", "reboot"]), ("power", "Ausschalten", ["systemctl", "poweroff"])):
            power.pack_start(icon_button(sym, tip, lambda c=cmd: (self.dismiss(), run(*c)), "hot" if sym == "power" else "raised", w=36, h=30), False, False, 0)
        for w in (self.search, sw, power): self.inner.pack_start(w, False, False, 0)

    def refresh(self):
        m = (Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)).get_geometry()
        self.scroll.set_min_content_height(1); self.scroll.set_max_content_height(max(160, min(432, m.height - 270)))
        self.search.set_text("")
        for c in self.flow.get_children(): self.flow.remove(c)
        items, seen = [], set(HIDDEN)
        for key, name, sym in APPS:
            info = app_info(key); seen.add(key)
            if info: items.append((T(name), sym or info, info))
        extra = [i for i in Gio.AppInfo.get_all() if i.should_show() and i.get_id()[:-8] not in seen]
        items += [(i.get_name(), i, i) for i in sorted(extra, key=lambda i: i.get_name().lower())]
        for name, sym, info in items:
            if isinstance(sym, str): img = image(sym, 26)
            else:
                img = Gtk.Image.new_from_gicon(sym.get_icon() or Gio.ThemedIcon.new("application-x-executable"), Gtk.IconSize.DND); img.set_pixel_size(28)
            l = label("", x=.5, ellipsize=True); l.set_markup(f'<span size="8800">{GLib.markup_escape_text(name)}</span>'); l.set_max_width_chars(12)
            box = vbox(img, l, spacing=7); box.set_valign(Gtk.Align.CENTER)
            b = CutButton(box, lambda i=info: (self.dismiss(), launch(i)), cut=10, w=112, h=78, name=name, tip=info.get_description())
            c = Gtk.FlowBoxChild(can_focus=False); c.add(b); c.info = info
            c.key = f"{name} {info.get_name()} {info.get_description() or ''} {info.get_id()}".lower()
            self.flow.add(c)
        self.search.grab_focus()

    def launch_first(self):
        q = self.search.get_text().lower()
        for c in self.flow.get_children():
            if q in c.key: self.dismiss(); launch(c.info); return


# --- Ton ----------------------------------------------------------------------------------------

class Audio:
    """Verbindung zum Tonserver; meldet Änderungen und liest Pegel, solange der Mixer offen ist."""
    def __init__(self, changed):
        self.changed, self.pulse, self.levels, self.meters = changed, None, {}, {}
        self.lock = threading.Lock()
        threading.Thread(target=self.watch, daemon=True).start()

    def watch(self):
        while True:
            try:
                with pulsectl.Pulse("neonkern-ereignisse") as p:
                    with self.lock: self.pulse = pulsectl.Pulse("neonkern")
                    GLib.idle_add(self.changed)
                    p.event_mask_set("sink", "sink_input", "server")
                    dirty = []
                    def ev(e): dirty.append(1); raise pulsectl.PulseLoopStop
                    p.event_callback_set(ev)
                    while True:
                        p.event_listen(timeout=60)
                        if dirty: dirty.clear(); GLib.idle_add(self.changed); time.sleep(.05)
            except Exception:  # Tonserver startet noch oder wurde neu gestartet
                self.pulse = None; time.sleep(2)

    def call(self, fn, default=None):
        with self.lock:
            if not self.pulse: return default
            try: return fn(self.pulse)
            except pulsectl.PulseError: return default

    def sink(self): return self.call(lambda p: p.get_sink_by_name("@DEFAULT_SINK@"))
    def sinks(self): return self.call(lambda p: p.sink_list(), [])
    def apps(self):
        return [i for i in self.call(lambda p: p.sink_input_list(), []) if i.proplist.get("application.name") or i.proplist.get("media.name")]
    def volume(self, obj, v): self.call(lambda p: p.volume_set_all_chans(obj, v))
    def mute(self, obj, m): self.call(lambda p: p.mute(obj, m))

    def meter(self, apps):
        """Für jede spielende App läuft ein eigener Mithörprozess; stürzt der ab, bleibt die Oberfläche stehen."""
        want = {a.index for a in apps if not a.corked}
        for i in set(self.meters) - want: self.meters.pop(i).kill()
        for i in want - set(self.meters):
            p = subprocess.Popen(["parec", "--raw", f"--monitor-stream={i}", "--format=s16le", "--rate=8000", "--channels=1", "--latency-msec=40", "--client-name=neonkern-pegel"],
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.meters[i] = p; threading.Thread(target=self.listen, args=(i, p), daemon=True).start()

    def listen(self, i, p):
        with p:
            while len(data := p.stdout.read(640)) == 640:
                a = array("h", data); self.levels[i] = max(max(a), -min(a)) / 32768
        self.levels.pop(i, None)


class LevelBar(Gtk.DrawingArea):
    def __init__(self, level):
        super().__init__(); self.level, self.shown = level, 0
        self.set_size_request(-1, 3); self.connect("draw", self.on_draw)
        self.add_tick_callback(lambda *a: (self.queue_draw(), True)[1])
    def on_draw(self, _, cr):
        v = self.level(); db = min(max((20 * math.log10(v) + 48) / 48, 0), 1) if v > 0 else 0
        self.shown = max(db, self.shown - .04)
        w = self.get_allocated_width()
        cr.set_source_rgb(*rgb(RAISED)); cr.rectangle(0, 0, w, 3); cr.fill()
        cr.set_source_rgb(*rgb(prefs.color)); cr.rectangle(0, 0, w * self.shown, 3); cr.fill()


class Mixer(Popup):
    def __init__(self, audio):
        super().__init__()
        self.audio = audio; self.inner.set_size_request(360, -1)
        self.titlebar("NEONPEGEL", icon_button("settings", "Ton-Einstellungen", lambda: (self.dismiss(), run("neonkern-einstellungen", "ton"))), close=False)
        self.number = Glitch("–", 40)
        self.mute = icon_button("volume-2", "Stummschalten", self.toggle_mute)
        self.master = SegmentBar("Gesamtlautstärke", height=26, on_change=self.set_master)
        self.mute.set_valign(Gtk.Align.CENTER)
        gap = Gtk.Box()
        self.inner.pack_start(vbox(hbox(self.number, gap, self.mute, expand=gap), self.master), False, False, 0)
        self.outputs, self.apps = vbox(spacing=2), vbox(spacing=14)
        self.inner.pack_start(vbox(label("Ausgabe", "head"), self.outputs, spacing=4), False, False, 0)
        self.inner.pack_start(vbox(label("Apps", "head"), self.apps, spacing=8), False, False, 0)
        self.rows, self.sig = {}, None
        self.connect("hide", lambda *a: audio.meter([]))

    def toggle_mute(self):
        s = self.audio.sink()
        if s: self.audio.mute(s, not s.mute)

    def set_master(self, v):
        s = self.audio.sink()
        if s: self.audio.volume(s, v); self.number.set_text(percent(v))

    def refresh(self):
        s, sinks, apps = self.audio.sink(), self.audio.sinks(), self.audio.apps()
        self.number.set_text(T("KEIN TON") if not s else T("STUMM") if s.mute else percent(s.volume.value_flat))
        self.master.set(min(s.volume.value_flat, 1) if s else 0, bool(s and not s.mute))
        self.mute.show_icon(*(("volume-x", "hot", "Ton an") if s and s.mute else ("volume-2", "raised", "Stummschalten")))
        sig = (s and s.name, [x.name for x in sinks], [(a.index, a.sink) for a in apps])
        if sig != self.sig:
            self.sig = sig
            for box in (self.outputs, self.apps):
                for c in box.get_children(): box.remove(c)
            for x in sinks:
                b = text_button(x.description, lambda x=x: self.audio.call(lambda p: p.sink_default_set(x)), "on" if s and x.name == s.name else "flat", "speaker", h=28, x=0)
                self.outputs.pack_start(b, False, False, 0)
            self.rows = {}
            for a in apps: self.apps.pack_start(self.row(a, sinks), False, False, 0)
            if not apps: self.apps.pack_start(label("Kein Signal. Sobald eine App Ton abspielt, taucht sie hier auf.", "note", wrap=True), False, False, 0)
            self.inner.show_all()
        for a in apps:
            bar, val, mute = self.rows[a.index]; v = a.volume.value_flat
            bar.set(v, not a.mute); val.set_text(T("STUMM") if a.mute else percent(v))
            c = val.get_style_context(); (c.add_class if a.mute or v > 1.005 else c.remove_class)("hot")
            mute.show_icon(*(("volume-x", "hot", "Ton an") if a.mute else ("volume-2", "raised", "Stummschalten")))
        self.audio.meter(apps if prefs["meters"] else [])

    def row(self, a, sinks):
        find = lambda: next((x for x in self.audio.apps() if x.index == a.index), None)
        name = a.proplist.get("application.name") or a.proplist.get("media.name")
        val = label("", "mono", "on", x=1)
        def change(v):
            x = find()
            if x: self.audio.volume(x, 1 if abs(v - 1) < .03 else v)  # rastet bei 100 % ein
        def toggle():
            x = find()
            if x: self.audio.mute(x, not x.mute)
        bar = SegmentBar(name, top=prefs["boost"], on_change=change)
        mute = icon_button("volume-2", "Stummschalten", toggle); mute.set_valign(Gtk.Align.CENTER)
        head = hbox(label(name, "mono", expand=True, ellipsize=True), spacing=6)
        if len(sinks) > 1:
            def pick():
                menu = Gtk.Menu()
                for x in sinks:
                    it = Gtk.CheckMenuItem(label=x.description, draw_as_radio=True, active=x.index == a.sink)
                    it.connect("activate", lambda _, x=x: self.audio.call(lambda p: p.sink_input_move(a.index, x.index))); menu.append(it)
                menu.show_all(); menu.popup_at_widget(route, Gdk.Gravity.SOUTH_EAST, Gdk.Gravity.NORTH_EAST, None)
            route = icon_button("speaker", T("Ausgabegerät für {}").format(name), pick, "flat", w=24, h=20, size=13); head.pack_start(route, False, False, 0)
        head.pack_start(val, False, False, 0)
        body = vbox(head, bar, spacing=5)
        if prefs["meters"]: body.pack_start(LevelBar(lambda: 0 if bar.enabled is False else self.audio.levels.get(a.index, 0)), False, False, 0)
        self.rows[a.index] = (bar, val, mute)
        return hbox(image("app-window", 24), body, mute, spacing=10, expand=body)


class HUD(NeonWindow):
    """Anzeige beim Tastendruck."""
    def __init__(self):
        super().__init__(cut=16, popup=True)
        self.set_accept_focus(False); self.set_type_hint(Gdk.WindowTypeHint.NOTIFICATION)
        self.icon, self.name, self.number, self.bar, self.timer = Gtk.Image(), label("", "head", ellipsize=True, expand=True), Glitch("100 %", 28), SegmentBar("Anzeige", height=16), 0
        self.inner.set_size_request(324, -1); self.inner.set_spacing(8)
        self.inner.pack_start(hbox(self.icon, self.name, self.number, spacing=10, expand=self.name), False, False, 0)
        self.inner.pack_start(self.bar, False, False, 0); self.inner.show_all()

    def flash(self, sym, name, value, muted=False):
        self.icon.set_from_pixbuf(icon(sym, 22, prefs.hot if muted else None)); self.name.set_text(T(name))
        self.number.set_text(T("STUMM") if muted else percent(value)); self.bar.set(value, not muted)
        m = (Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)).get_geometry()
        w = self.get_preferred_size()[1].width
        self.move(m.x + (m.width - w) // 2, m.y + 40); self.show()
        if self.timer: GLib.source_remove(self.timer)
        self.timer = GLib.timeout_add(1500, self.end)

    def end(self): self.timer = 0; self.hide(); return False


# --- Netzwerk -----------------------------------------------------------------------------------

def nm_split(line): return [re.sub(r"\\(.)", r"\1", p) for p in re.split(r"(?<!\\):", line)]


def net_state():
    """(symbol, text, wlan_vorhanden, wlan_an)"""
    devs = [nm_split(l) for l in out("nmcli", "-t", "-f", "TYPE,STATE,CONNECTION", "device").splitlines()]
    wifi_on = out("nmcli", "radio", "wifi").strip() == "enabled"
    has_wifi = any(d[0] == "wifi" for d in devs)
    for kind, sym in (("ethernet", "ethernet-port"), ("wifi", "wifi")):
        for d in devs:
            if d[0] == kind and d[1].startswith("connected"): return sym, d[2], has_wifi, wifi_on
    if any(d[1].startswith("connecting") for d in devs): return "wifi-low", T("Verbindet …"), has_wifi, wifi_on
    return "wifi-off", T("Nicht verbunden"), has_wifi, wifi_on


class Network(Popup):
    def __init__(self):
        super().__init__()
        self.inner.set_size_request(340, -1)
        self.radio = icon_button("wifi", "WLAN aus", self.toggle_radio)
        self.titlebar("NETZWERK", icon_button("refresh-cw", "Neu suchen", lambda: self.scan(True)), self.radio, close=False)
        self.state, self.list = label("", "mono"), vbox(spacing=4)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True, max_content_height=300); sw.add(self.list)
        self.entry_box = vbox(spacing=8)
        for w in (self.state, sw, self.entry_box, text_button("Erweiterte Verbindungen", lambda: (self.dismiss(), run("nm-connection-editor")), icon_name="settings")):
            self.inner.pack_start(w, False, False, 0)
        self.wifi_on, self.joining, self.shown, self.since = True, None, None, 0

    def clear(self, box):
        for c in box.get_children(): box.remove(c)

    def refresh(self): 
        self.clear(self.entry_box); self.state.set_text(T("Sucht …")); self.shown = None; self.since = time.monotonic(); self.scan(False)
        # Solange das Fenster offen ist, tauchen neue Netze von selbst auf
        if not getattr(self, "timer", 0): self.timer = GLib.timeout_add_seconds(4, self.again)

    def again(self):
        if not self.get_visible(): self.timer = 0; return False
        self.scan(False); return True

    def update(self, st):
        self.state.set_text(T("Verbindet mit {} …").format(self.joining) if self.joining else st[1]); self.wifi_on = st[3]
        self.radio.set_no_show_all(not st[2]); self.radio.set_visible(st[2])
        self.radio.show_icon(*(("wifi", "on", "WLAN ausschalten") if st[3] else ("wifi-off", "raised", "WLAN einschalten")))

    def toggle_radio(self):
        background(lambda: out("nmcli", "radio", "wifi", "off" if self.wifi_on else "on"), lambda _: self.scan(True))

    def scan(self, fresh):
        def work():
            best = {}
            for l in out("nmcli", "-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "device", "wifi", "list", "--rescan", "yes" if fresh else "auto", timeout=25).splitlines():
                if len(f := nm_split(l)) < 4: continue
                use, sig, sec, ssid = f[:4]
                if ssid and (ssid not in best or use == "*" or int(sig) > best[ssid][1] and best[ssid][0] != "*"): best[ssid] = (use, int(sig), sec)
            known = {nm_split(l)[0] for l in out("nmcli", "-t", "-f", "NAME", "connection").splitlines()}
            return net_state(), sorted(best.items(), key=lambda x: (x[1][0] != "*", -x[1][1])), known
        def show(r):
            st, nets, known = r
            self.update(st)
            searching = not nets and st[2] and st[3] and time.monotonic() - self.since < 25
            now = (nets, known, st[2], searching)
            if now == self.shown: return
            self.shown = now; self.clear(self.list)
            for ssid, (use, sig, sec) in nets:
                sym = "wifi" if sig > 66 else "wifi-high" if sig > 40 else "wifi-low"
                b = text_button(ssid + ("" if sec else "  " + T("(offen)")), lambda s=ssid, c=sec, u=use: self.pick(s, c, s in known, u == "*"), "on" if use == "*" else "raised", sym, x=0)
                self.list.pack_start(b, False, False, 0)
            if not nets: self.list.pack_start(label("Sucht nach WLAN-Netzen …" if searching else "WLAN ist ausgeschaltet." if st[2] and not st[3] else "Keine WLAN-Netze gefunden." if st[2] else "Kein WLAN-Gerät erkannt. Netzwerkkabel funktioniert ohne Einrichtung.", "note", wrap=True), False, False, 0)
            self.list.show_all()
        if fresh: self.state.set_text(T("Sucht …"))
        background(work, show)

    def pick(self, ssid, sec, known, active):
        self.clear(self.entry_box)
        if active: background(lambda: out("nmcli", "connection", "down", ssid), lambda _: self.scan(False)); return
        if known: self.connect_to(["nmcli", "connection", "up", "id", ssid], None, ssid, sec); return
        if not sec: self.connect_to(["nmcli", "device", "wifi", "connect", ssid], None, ssid, sec); return
        self.ask(ssid)

    def ask(self, ssid, hint=None):
        self.clear(self.entry_box)
        e = Gtk.Entry(visibility=False, placeholder_text=T("WLAN-Passwort"), show_emoji_icon=False)
        go = lambda *_: len(e.get_text()) >= 8 and self.connect_to(["nmcli", "--ask", "device", "wifi", "connect", ssid], e.get_text(), ssid, "WPA")
        e.connect("activate", go)
        eye = icon_button("shield", "Passwort zeigen", lambda: e.set_visibility(not e.get_visibility()), h=30)
        for w in (label(hint or T("Passwort für {}").format(ssid), *(["hot"] if hint else ["head"]), wrap=True), hbox(e, eye, expand=e), text_button("Verbinden", go, "on")):
            self.entry_box.pack_start(w, False, False, 0)
        self.entry_box.show_all(); e.grab_focus()

    def connect_to(self, cmd, password, ssid, sec):
        self.clear(self.entry_box); self.joining = ssid; self.state.set_text(T("Verbindet mit {} …").format(ssid))
        def work():
            try: r = subprocess.run(cmd, input=password + "\n" if password else "", capture_output=True, text=True, timeout=100)
            except subprocess.TimeoutExpired: return 1
            if r.returncode and password: out("nmcli", "connection", "delete", "id", ssid)  # falsches Passwort nicht merken
            return r.returncode
        def done(rc):
            self.joining = None; self.scan(False)
            if rc and sec: self.ask(ssid, "Verbindung fehlgeschlagen. Stimmt das Passwort?")
        background(work, done)


# --- Kopierverlauf ------------------------------------------------------------------------------

class Clips(Popup):
    def __init__(self, history):
        super().__init__()
        self.history, self.list = history, vbox(spacing=6); self.inner.set_size_request(340, -1)
        self.titlebar("KOPIERVERLAUF", icon_button("trash-2", "Verlauf leeren", lambda: (history.clear(), self.refresh(), self.inner.show_all())), close=False)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, propagate_natural_height=True, max_content_height=420); sw.add(self.list)
        for w in (sw, label("Anklicken, dann mit Strg + V einfügen.", "note", wrap=True)): self.inner.pack_start(w, False, False, 0)

    def refresh(self):
        for c in self.list.get_children(): self.list.remove(c)
        for i in self.history.items: self.list.pack_start(self.row(i), False, False, 0)
        if not self.history.items: self.list.pack_start(label("Noch nichts kopiert. Texte und Bilder von Knips tauchen hier auf.", "note", wrap=True), False, False, 0)

    def row(self, i):
        pick = lambda: (self.history.pick(i), self.dismiss())
        if i["kind"] == "text":
            b = CutButton(None, pick, h=34, name=i["text"][:60]); l = label(" ".join(i["text"].split())[:200], ellipsize=True); l.set_max_width_chars(30)
            box = hbox(image("file-text", 16), l, expand=l, spacing=10); box.set_margin_start(10); box.set_margin_end(10); b.add(box); return b
        p = GdkPixbuf.Pixbuf.new_from_file_at_scale(i["file"], 150, 90, True); size = f"{i['size'][0]} × {i['size'][1]}"
        b = CutButton(None, pick, h=p.get_height() + 16, cut=10, name=size); box = hbox(Gtk.Image.new_from_pixbuf(p), label(size, "mono"), spacing=12); box.set_margin_start(8); b.add(box)
        def keep(): f = self.history.keep(i); self.dismiss(); notify("Gespeichert", f)
        s = icon_button("save", "Im Ordner Bilder speichern", keep, h=30); s.set_valign(Gtk.Align.CENTER); return hbox(b, s, expand=b)


# --- C64-Modus ----------------------------------------------------------------------------------

class C64Mode(Gtk.Window):
    """Startet nach dem Anmelden direkt C64 Command im Vollbild. Bis es da ist, lädt der C64."""
    def __init__(self):
        super().__init__(type=Gtk.WindowType.POPUP); self.get_style_context().add_class("nk")
        g = (Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)).get_geometry()
        self.screen = c64.Screen(max(1, min((g.width - 80) / 376, (g.height - 40) / 236) // .5 * .5)); self.add(self.screen); self.move(g.x, g.y); self.resize(g.width, g.height)
        self.screen.set_hexpand(True); self.show_all(); c64.banner(self.screen)
        self.wnck = Wnck.Screen.get_default(); self.sig = self.wnck.connect("window-opened", self.opened); self.end = GLib.timeout_add_seconds(40, self.close_up)
        def go(): self.screen.put(); self.screen.put("SEARCHING FOR C64 COMMAND"); self.screen.put("LOADING"); self.screen.load(0); launch(app_info(C64))
        GLib.timeout_add(500, lambda: (self.screen.type('LOAD"C64 COMMAND",8,1', go), False)[1])

    def opened(self, _, w):
        if "c64" in (w.get_class_group_name() or "").lower(): xid = w.get_xid(); GLib.timeout_add(900, lambda: (self.full(xid), False)[1])

    def full(self, xid):
        w = Wnck.Window.get(xid)
        if w: w.activate(GdkX11.x11_get_server_time(Gdk.get_default_root_window())); w.set_fullscreen(True)
        GLib.timeout_add(500, lambda: (self.close_up(), False)[1])

    def close_up(self):
        if self.sig: self.wnck.disconnect(self.sig); self.sig = 0; self.screen.load(None); self.destroy()
        return False


# --- Leiste -------------------------------------------------------------------------------------

class Bar(Gtk.Window):
    def __init__(self, shell):
        super().__init__(type_hint=Gdk.WindowTypeHint.DOCK, decorated=False, skip_taskbar_hint=True, title="Leiste")
        self.get_style_context().add_class("nk"); self.set_app_paintable(True); self.connect("draw", self.on_draw)
        self.shell = shell
        mark = Gtk.DrawingArea(); mark.set_size_request(20, 20); mark.connect("draw", lambda w, cr: logo(cr, 0, (w.get_allocated_height() - 20) / 2, 20))
        cap = Gtk.Label(); cap.set_markup(f'<span font_family="{MONO}" weight="heavy" size="10000" color="{prefs.color}">START</span>')
        inner = hbox(mark, cap, spacing=8); inner.set_margin_start(12); inner.set_margin_end(14)
        start = CutButton(inner, shell.menu.toggle, cut=8, h=30, name="Startmenü")
        self.tasks = Gtk.Box(spacing=4)
        self.cam = icon_button("camera", "Knips: Bereich auswählen. Rechtsklick öffnet das Menü.", shell.camera.take, "flat", w=32, h=30); self.cam.connect("button-press-event", self.cam_menu)
        self.clips = icon_button("clipboard-list", "Kopierverlauf", shell.clips.toggle, "flat", w=32, h=30)
        self.usb = icon_button("usb", "USB-Laufwerke öffnen oder auswerfen", self.usb_menu, "flat", w=32, h=30)
        self.boot = boot_disk(); self.volumes = Gio.VolumeMonitor.get(); self.volumes.connect("volume-added", self.usb_added)
        for s in ("mount-added", "mount-removed"): self.volumes.connect(s, lambda *a: self.extras())
        self.net = icon_button("wifi-off", "Netzwerk", shell.network.toggle, "flat", w=32, h=30)
        self.vol_icon = icon_button("volume-2", "Ton", shell.mixer.toggle, "flat", w=32, h=30)
        self.vol = SegmentBar("Lautstärke", height=12, on_change=shell.mixer.set_master); self.vol.set_size_request(80, 12); self.vol.set_valign(Gtk.Align.CENTER)
        self.bat_icon, self.bat = Gtk.Image(), label("", "mono")
        self.clock = Gtk.Label(); self.bat_warned = False
        clock_btn = CutButton(self.clock, self.calendar, style="flat", h=30, name="Kalender")
        for w in (self.cam, self.clips, self.usb): w.set_no_show_all(True)
        self.extras()
        row = hbox(start, self.tasks, self.usb, self.cam, self.clips, self.net, self.vol_icon, self.vol, self.bat_icon, self.bat, clock_btn, expand=self.tasks, spacing=6)
        row.set_property("margin", 5); row.set_margin_top(6); self.add(row)
        self.cal = Popup(); self.cal.inner.pack_start(Gtk.Calendar(), False, False, 0)
        self.wnck = Wnck.Screen.get_default(); self.wnck.force_update()
        self.known = set()
        self.wnck.connect("window-closed", lambda _, w: self.known.discard(w.get_xid()))
        for s in ("window-opened", "window-closed", "active-window-changed"): self.wnck.connect(s, lambda *a: self.queue_tasks())
        self.pending = 0; self.queue_tasks()
        self.get_screen().connect("monitors-changed", lambda *a: self.place()); self.get_screen().connect("size-changed", lambda *a: self.place())
        self.place(); self.tick(); GLib.timeout_add_seconds(5, self.tick); self.battery(); GLib.timeout_add_seconds(30, self.battery)

    def calendar(self): self.cal.toggle()

    def extras(self):
        """Kamera und Kopierverlauf nur zeigen, wenn sie eingeschaltet sind, das USB-Symbol nur mit Laufwerk."""
        for w, on in ((self.cam, prefs["knips_icon"]), (self.clips, prefs["history"]), (self.usb, bool(self.usb_mounts()))): w.get_child().show(); w.set_visible(on)

    def popup(self, b, items, e=None):
        """Menü über einem Knopf. items: (Name, Aufruf), None trennt."""
        menu = Gtk.Menu()
        for i in items:
            it = Gtk.MenuItem(label=T(i[0])) if i else Gtk.SeparatorMenuItem(); menu.append(it)
            if i: it.connect("activate", lambda _, fn=i[1]: fn())
        menu.attach_to_widget(b); menu.show_all(); menu.popup_at_widget(b, Gdk.Gravity.NORTH_WEST, Gdk.Gravity.SOUTH_WEST, e); return True

    def cam_menu(self, b, e):
        sh = self.shell
        return e.button == 3 and self.popup(b, [("Bereich auswählen", sh.camera.take), ("Fenster auswählen", lambda: sh.camera.take("window")), ("Ganzer Bildschirm", lambda: sh.camera.take("screen")), None, ("Kopierverlauf", sh.clips.toggle), ("Einstellungen …", lambda: run("neonkern-knips"))], e)

    def usb_mounts(self):
        """Eingebundene USB-Laufwerke. Der Stick, von dem Neonkern gerade läuft, zählt nicht."""
        return [m for m in self.volumes.get_mounts() if (d := m.get_drive()) and d.is_removable() and not m.is_shadowed() and d.get_identifier("unix-device") != self.boot]

    def usb_added(self, _, v):
        """Frisch eingesteckte Laufwerke gleich einbinden."""
        if not v.should_automount() or v.get_mount(): return
        def done(v, r):
            try: v.mount_finish(r)
            except GLib.Error as e:
                if not v.get_mount(): notify(T("{} lässt sich nicht lesen").format(v.get_name()), e.message)
                return
            notify(T("{} ist bereit").format(v.get_name()), "Öffnen und Auswerfen geht über das USB-Symbol in der Leiste.")
        v.mount(Gio.MountMountFlags.NONE, Gtk.MountOperation(), None, done)

    def usb_eject(self, m):
        name, way = m.get_name(), "eject" if m.can_eject() else "unmount"
        def done(m, r):
            try: getattr(m, way + "_with_operation_finish")(r); notify(T("{} ist sicher").format(name), "Du kannst das Laufwerk jetzt abziehen.")
            except GLib.Error as e: notify(T("{} wird noch benutzt").format(name), e.message)
        getattr(m, way + "_with_operation")(Gio.MountUnmountFlags.NONE, Gtk.MountOperation(), None, done)

    def usb_menu(self):
        items = []
        for m in self.usb_mounts(): items += [None] * bool(items) + [(T("{} öffnen").format(m.get_name()), lambda p=m.get_root().get_path(): run("thunar", p)), (T("{} auswerfen").format(m.get_name()), lambda m=m: self.usb_eject(m))]
        if items: self.popup(self.usb, items)

    def snapped(self):
        """Häkchen statt Kamera: Das Bild liegt in der Zwischenablage."""
        self.cam.show_icon("circle-check", "on", "Kopiert. Mit Strg + V einfügen."); GLib.timeout_add(1400, lambda: (self.cam.show_icon("camera", "flat", "Knips: Bereich auswählen. Rechtsklick öffnet das Menü."), False)[1])

    def place(self):
        d = Gdk.Display.get_default(); m = (d.get_primary_monitor() or d.get_monitor(0)).get_geometry()
        self.set_size_request(m.width, BAR); self.resize(m.width, BAR); self.move(m.x, m.y + m.height - BAR)

    def on_draw(self, _, cr):
        w = self.get_allocated_width()
        cr.set_source_rgb(*rgb(INK)); cr.paint()
        if prefs["scanlines"]: scanlines(cr, w, BAR)
        cr.set_source_rgb(*rgb(prefs.color)); cr.rectangle(0, 0, w, 1.5); cr.fill()

    def tick(self):
        self.clock.set_markup(f'<span font_family="{MONO}" weight="heavy" size="11500" color="{TEXT}">{time.strftime("%H:%M")}</span>'
                              f'<span font_family="{MONO}" weight="medium" size="9000" color="{DIM}">  {time.strftime("%d.%m." if LANG == "de" else "%d %b")}</span>')
        return True

    def battery(self):
        for d in glob.glob("/sys/class/power_supply/*"):
            try:
                if open(d + "/type").read().strip() != "Battery" or (os.path.exists(d + "/scope") and open(d + "/scope").read().strip() == "Device"): continue
                cap, st = int(open(d + "/capacity").read()), open(d + "/status").read().strip()
            except (OSError, ValueError): continue
            low = cap <= 12 and st == "Discharging"
            self.bat_icon.set_from_pixbuf(icon("battery-charging" if st == "Charging" else "battery-low" if cap < 35 else "battery-full", 18, prefs.hot if low else None))
            self.bat.set_text(percent(cap / 100))
            if low and not self.bat_warned: notify("Akku fast leer", T("Noch {}. Bitte Netzteil anschließen.").format(percent(cap / 100)))
            self.bat_warned = low
            return True
        for w in (self.bat_icon, self.bat): w.set_no_show_all(True); w.hide()
        return True

    def queue_tasks(self):
        if not self.pending: self.pending = GLib.timeout_add(60, self.show_tasks)

    def show_tasks(self):
        self.pending = 0
        for c in self.tasks.get_children(): self.tasks.remove(c)
        active = self.wnck.get_active_window()
        for w in self.wnck.get_windows():
            if w.is_skip_tasklist(): continue
            # Nur die Nummer merken: libwnck stürzt ab, wenn Python geschlossene Fenster festhält
            xid = w.get_xid()
            if xid not in self.known: self.known.add(xid); w.connect("name-changed", lambda *a: self.queue_tasks())
            on = w == active and not w.is_minimized()
            def click(xid=xid, on=on):
                w = Wnck.Window.get(xid)
                if w: w.minimize() if on else w.activate(GdkX11.x11_get_server_time(self.get_window()))
            b = text_button(w.get_name(), click, "on" if on else "raised", h=30, size=11, tip=w.get_name(), x=0); b.set_size_request(60, 30)
            b.get_child().get_children()[-1].set_max_width_chars(20)
            def press(b, e, xid=xid):
                w = Wnck.Window.get(xid) if e.button in (2, 3) else None
                if w and e.button == 2: w.close(e.time)
                elif w: menu = Wnck.ActionMenu.new(w); menu.attach_to_widget(b); menu.popup_at_pointer(e)
                return e.button in (2, 3)
            b.connect("button-press-event", press)
            self.tasks.pack_start(b, False, True, 0)
        self.tasks.show_all(); return False


# --- Zusammenbau --------------------------------------------------------------------------------

class Shell(Gtk.Application):
    def __init__(self): super().__init__(application_id="de.neonkern.Shell")

    def do_startup(self):
        Gtk.Application.do_startup(self); load_css()
        self.audio = Audio(self.audio_changed)
        self.history, self.camera = History(), knips.Camera(self.snapped)
        self.menu, self.mixer, self.network, self.hud, self.clips = StartMenu(), Mixer(self.audio), Network(), HUD(), Clips(self.history)
        self.desktop, self.bar = Desktop(self), Bar(self)
        for w in (self.desktop, self.bar): self.add_window(w); w.show_all()
        self.camera.bind(); self.kelvin = None; self.night(); GLib.timeout_add_seconds(60, self.night)
        for f in (self.c64_check, self.nk_check): f(); GLib.timeout_add_seconds(6 * 3600, f)
        if prefs["c64_mode"] and app_info(C64) and not os.path.exists(f"{RUNTIME}/neonkern-c64-modus"): open(f"{RUNTIME}/neonkern-c64-modus", "w").close(); C64Mode()
        for name, fn in {"knips": self.camera.take, "knips-window": lambda: self.camera.take("window"), "history": self.clips.toggle, "prefs": self.new_prefs, "c64-check": self.c64_check,
                         "menu": self.menu.toggle, "mixer": self.mixer.toggle, "network": self.network.toggle, "vol-up": lambda: self.key_volume(1), "vol-down": lambda: self.key_volume(-1),
                         "mute": lambda: self.key_volume(0), "bright-up": lambda: self.key_light(1), "bright-down": lambda: self.key_light(-1),
                         "reload": lambda: self.audio.meter([]) or self.desktop.live.stop() or os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])}.items():
            a = Gio.SimpleAction.new(name, None); a.connect("activate", lambda *_, fn=fn: fn()); self.add_action(a)
        self.net_wait = 0; threading.Thread(target=self.watch_net, daemon=True).start(); self.net_changed()

    def do_activate(self): pass

    def new_prefs(self):
        """Geänderte Einstellungen übernehmen, die ohne Neustart der Oberfläche auskommen."""
        prefs.load(); self.camera.bind(); self.bar.extras(); self.night(); self.desktop.live.check()

    def snapped(self, pixbuf):
        self.history.copy_image(pixbuf)
        if prefs["knips_icon"]: self.bar.snapped()
        else: notify("Kopiert", "Mit Strg + V fügst du das Bild ein.")

    def night(self):
        k = apply.night_kelvin()
        if self.kelvin is None or abs(k - self.kelvin) > 40: self.kelvin = k; apply.night(k)
        return True

    def c64_check(self):
        """Nach einer neuen Version von C64 Command sehen und sie auf dem Schreibtisch anbieten."""
        if not app_info(C64) or not hasattr(self.desktop, "fresh"): return True
        def show(r):
            self.desktop.fresh.set_visible(bool(r))
            if r and prefs["c64_seen"] != r["version"]:
                prefs["c64_seen"] = r["version"]; prefs.save(); notify("Neue Version von C64 Command", T("Version {} ist da. Klicke auf dem Schreibtisch auf „Update“.").format(quelle.pretty(r["version"])))
        if prefs["c64_check"]: background(lambda: quelle.newer("c64"), show)
        else: show(None)
        return True

    def nk_check(self):
        """Eine neue Version von Neonkern einmal melden. Laden kann man sie in den Einstellungen."""
        def show(r):
            if r and prefs["nk_seen"] != r["version"]:
                prefs["nk_seen"] = r["version"]; prefs.save(); notify(T("Neonkern {} ist da.").format(quelle.pretty(r["version"])), "Laden kannst du die neue Version in den Einstellungen unter „Updates“.")
        if prefs["nk_check"] and (not LIVE or PORTABLE): background(lambda: quelle.newer("neonkern"), show)
        return True

    def audio_changed(self):
        s = self.audio.sink()
        self.bar.vol.set(min(s.volume.value_flat, 1) if s else 0, bool(s and not s.mute))
        self.bar.vol_icon.show_icon("volume-x" if not s or s.mute else "volume-2", "flat")
        self.desktop.live.music(any(not a.corked and not a.mute for a in self.audio.apps()))
        if self.mixer.get_visible(): self.mixer.refresh()

    def key_volume(self, d):
        s = self.audio.sink()
        if not s: return
        if d: v = min(max(round(s.volume.value_flat + d * prefs["step"] / 100, 2), 0), 1); m = False; self.audio.volume(s, v)
        else: v, m = s.volume.value_flat, not s.mute
        if m != bool(s.mute): self.audio.mute(s, m)
        self.hud.flash("volume-x" if m else "volume-2", s.description, min(v, 1), m)

    def key_light(self, d):
        r = out("brightnessctl", "-m", "-c", "backlight", "set", f"5%{'+' if d > 0 else '-'}", "-n", "1").split(",")
        if len(r) > 3: self.hud.flash("sun", "Helligkeit", int(r[3].rstrip("%")) / 100)

    def watch_net(self):
        while True:
            try:
                with subprocess.Popen(["nmcli", "monitor"], stdout=subprocess.PIPE, text=True) as p:
                    for _ in p.stdout: GLib.idle_add(self.net_changed)
            except OSError: pass
            time.sleep(5)

    def net_changed(self):
        if self.net_wait: return False
        def go():
            self.net_wait = 0
            def show(st):
                self.bar.net.show_icon(st[0], "flat", T("Netzwerk: {}").format(st[1]))
                if self.network.get_visible(): self.network.update(st)
            background(net_state, show); return False
        self.net_wait = GLib.timeout_add(400, go); return False


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern")
    Shell().run([])
