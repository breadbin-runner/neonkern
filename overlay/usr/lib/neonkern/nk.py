"""Neonkern: gemeinsame Farben, Einstellungen und Bedienelemente (Vorlage: Neonpegel/UI.swift)."""
import json, math, os, subprocess
import cairo, gi
gi.require_version("Gtk", "3.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, Pango, PangoCairo
from texte import LANG, T, num

INK, RAISED, TEXT, DIM = "#0B0714", "#1A1030", "#EDE6FF", "#9A8CC0"
ACCENTS = {"cyan": ("#00E5FF", "Cyan"), "magenta": ("#FF2A8A", "Magenta"), "yellow": ("#FCEE0A", "Gelb"),
           "green": ("#39FF7A", "Grün"), "violet": ("#B47CFF", "Violett")}
MONO = "JetBrains Mono"
ICONS = "/usr/share/neonkern/icons"
CONFIG = os.path.join(GLib.get_user_config_dir(), "neonkern.json")
DEFAULTS = {"accent": "cyan", "scanlines": True, "glow": None, "wallpaper": "", "live": None, "step": 5, "boost": 1.5,
            "meters": True, "keyboard": "", "blank": 10, "lock": True, "outputs": {}, "layout": "extend", "night": "off", "warmth": 2,
            "knips_key": "Print", "knips_icon": True, "history": True, "c64_mode": False, "c64_check": True, "c64_seen": "", "nk_check": True, "nk_seen": ""}
RUNTIME = GLib.get_user_runtime_dir()


class Prefs(dict):
    def __init__(self): super().__init__(); self.load()

    def load(self):
        self.update(DEFAULTS)
        try:
            with open(CONFIG) as f:
                self.update({k: v for k, v in json.load(f).items() if k in DEFAULTS})
        except (OSError, ValueError):
            pass
        if self["accent"] not in ACCENTS:
            self["accent"] = "cyan"

    def save(self):
        os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
        with open(CONFIG + ".neu", "w") as f:
            json.dump(self, f, indent=1)
        os.replace(CONFIG + ".neu", CONFIG)

    @property
    def color(self): return ACCENTS[self["accent"]][0]
    @property
    def hot(self): return "#FCEE0A" if self["accent"] == "magenta" else "#FF2A6D"


prefs = Prefs()


def rgb(hexcode): return tuple(int(hexcode[i:i + 2], 16) / 255 for i in (1, 3, 5))


def percent(v): return f"{round(v * 100)} %" if LANG == "de" else f"{round(v * 100)}%"


def cut_path(cr, x, y, w, h, cut):
    """Rechteck mit abgeschnittener Ecke oben rechts und unten links."""
    cut = min(cut, w / 2, h / 2)
    cr.new_path()
    cr.move_to(x, y); cr.line_to(x + w - cut, y); cr.line_to(x + w, y + cut)
    cr.line_to(x + w, y + h); cr.line_to(x + cut, y + h); cr.line_to(x, y + h - cut)
    cr.close_path()


def scanlines(cr, w, h, alpha=0.22):
    cr.set_source_rgba(0, 0, 0, alpha)
    for y in range(0, int(h), 3):
        cr.rectangle(0, y, w, 1)
    cr.fill()


_icons = {}


def icon(name, size=18, color=None):
    """Lucide-Symbol in der gewünschten Farbe als Pixbuf."""
    color = color or prefs.color
    key = (name, size, color)
    if key not in _icons:
        with open(f"{ICONS}/{name}.svg") as f:
            svg = f.read().replace("currentColor", color)
        loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
        loader.set_size(size, size)
        loader.write(svg.encode()); loader.close()
        _icons[key] = loader.get_pixbuf()
    return _icons[key]


def image(name, size=18, color=None): return Gtk.Image.new_from_pixbuf(icon(name, size, color))


def run(*cmd, **kw):
    """Programm abgekoppelt starten."""
    try:
        return subprocess.Popen(cmd, start_new_session=True, stdin=subprocess.DEVNULL, **kw)
    except OSError as e:
        notify("Start fehlgeschlagen", f"{cmd[0]}: {e.strerror}")


LIVE = os.path.exists("/run/live/medium")
PORTABLE = LIVE and os.path.isdir("/run/live/persistence")  # Stick, der sich alles merkt


def boot_disk():
    """Laufwerk, von dem das System auf dem Stick läuft, sonst leer."""
    src = out("findmnt", "-no", "SOURCE", "/run/live/medium").strip() if LIVE else ""
    return "/dev/" + out("lsblk", "-ndo", "PKNAME", src).strip() if src.startswith("/dev/") else ""


def admin(*args):
    """Aufruf für Aufgaben mit Administratorrechten. Das System auf dem Stick hat kein Passwort."""
    return [*(["sudo", "-n"] if LIVE else ["pkexec"]), "/usr/lib/neonkern/admin", *args]


def notify(title, body=""):
    subprocess.Popen(["notify-send", "-a", "Neonkern", T(title), T(body)])


def out(*cmd, **kw):
    """Ausgabe eines Befehls, bei Fehlern leer."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=kw.pop("timeout", 5), **kw).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def terminal(title, script):
    """Befehl sichtbar im Terminal ausführen, Fenster bleibt am Ende offen."""
    run("xfce4-terminal", "--title", T(title), "--geometry", "96x28", "-x", "bash", "-c",
        script + f'\necho; read -rsp "{T("Fertig. Eingabetaste schließt das Fenster.")}" _')


# --- Bedienelemente ---------------------------------------------------------------------------

def css_text():
    a, h = prefs.color, prefs.hot
    return f"""
@define-color nk_accent {a}; @define-color nk_hot {h};
.nk, .nk * {{ font-family: "Inter"; color: {TEXT}; text-shadow: none; -gtk-icon-shadow: none; }}
window.nk {{ background: transparent; }}
.nk .mono, .nk .mono * {{ font-family: "{MONO}"; }}
.nk .title {{ font-family: "{MONO}"; font-weight: 800; font-size: 17px; color: {a}; }}
.nk .head {{ font-family: "{MONO}"; font-weight: 600; font-size: 12px; color: {DIM}; }}
.nk .note {{ font-size: 12px; color: {DIM}; }}
.nk .on {{ color: {a}; font-weight: 700; }}
.nk .hot {{ color: {h}; }}
.nk scrolledwindow, .nk viewport, .nk flowbox, .nk flowboxchild, .nk stack, .nk list, .nk row {{ background: transparent; border: none; box-shadow: none; }}
.nk flowboxchild {{ padding: 0; }}
.nk separator {{ background: alpha({DIM}, .35); min-height: 1px; }}
.nk scrollbar {{ background: transparent; border: none; }}
.nk scrollbar slider {{ background: alpha({a}, .5); border-radius: 0; min-width: 4px; border: none; }}
"""


_provider = Gtk.CssProvider()


def load_css():
    _provider.load_from_data(css_text().encode())
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), _provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)


def label(text, *classes, x=0, wrap=False, ellipsize=False, expand=False):
    l = Gtk.Label(label=T(text), xalign=x)
    for c in classes: l.get_style_context().add_class(c)
    if wrap: l.set_line_wrap(True); l.set_max_width_chars(20)
    if ellipsize: l.set_ellipsize(Pango.EllipsizeMode.END)
    if expand: l.set_hexpand(True)
    return l


def hbox(*kids, spacing=8, expand=None, homogeneous=False):
    b = Gtk.Box(spacing=spacing, homogeneous=homogeneous)
    for k in kids: b.pack_start(k, homogeneous or k is expand, True, 0)
    return b


def vbox(*kids, spacing=8, expand=None):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)
    for k in kids: b.pack_start(k, k is expand, True, 0)
    return b


def text(cr, s, size, color, x, y, weight=800, alpha=1, family=MONO):
    lay = PangoCairo.create_layout(cr)
    o = cairo.FontOptions(); o.set_antialias(cairo.ANTIALIAS_GRAY); PangoCairo.context_set_font_options(lay.get_context(), o)
    d = Pango.FontDescription(family); d.set_absolute_size(size * Pango.SCALE); d.set_weight(weight)
    lay.set_font_description(d); lay.set_text(s, -1)
    cr.set_source_rgba(*rgb(color), alpha); cr.move_to(x, y)
    PangoCairo.show_layout(cr, lay)
    return lay.get_pixel_size()


class Glitch(Gtk.DrawingArea):
    """Zahl mit Farbversatz wie auf einem schlecht justierten Röhrenmonitor."""
    def __init__(self, value="", size=40):
        super().__init__()
        self.value, self.size = value, size
        self.connect("draw", self.on_draw)
        self.set_text(value)

    def set_text(self, value):
        self.value = value
        lay = self.create_pango_layout(value)
        d = Pango.FontDescription(MONO); d.set_absolute_size(self.size * Pango.SCALE); d.set_weight(800)
        lay.set_font_description(d)
        w, h = lay.get_pixel_size()
        self.set_size_request(w + round(self.size * .1), h)
        self.get_accessible().set_name(value)
        self.queue_draw()

    def on_draw(self, _, cr):
        o = self.size * .035
        text(cr, self.value, self.size, prefs.hot, 2 * o, 0, alpha=.8)
        text(cr, self.value, self.size, prefs.color, 0, 0, alpha=.8)
        text(cr, self.value, self.size, TEXT, o, 0)


class SegmentBar(Gtk.DrawingArea):
    """Segmentregler. Ohne on_change reine Anzeige. Maus, Mausrad und Pfeiltasten."""
    def __init__(self, name, value=0, top=1.0, limit=1.0, height=14, on_change=None):
        super().__init__(can_focus=on_change is not None)
        self.value, self.top, self.limit, self.enabled, self.on_change = value, top, limit, True, on_change
        self.set_size_request(80, height)
        self.get_accessible().set_name(name)
        self.connect("draw", self.on_draw)
        if on_change:
            E = Gdk.EventMask
            self.add_events(E.BUTTON_PRESS_MASK | E.BUTTON1_MOTION_MASK | E.SCROLL_MASK | E.KEY_PRESS_MASK)
            self.connect("button-press-event", lambda w, e: (w.grab_focus(), self.drag(e)))
            self.connect("motion-notify-event", lambda w, e: self.drag(e))
            self.connect("scroll-event", self.on_scroll)
            self.connect("key-press-event", self.on_key)
            self.connect("focus-in-event", lambda *a: self.queue_draw())
            self.connect("focus-out-event", lambda *a: self.queue_draw())

    def set(self, value, enabled=True):
        if (value, enabled) != (self.value, self.enabled):
            self.value, self.enabled = value, enabled
            self.queue_draw()

    def emit_value(self, v):
        if not self.enabled: return
        self.value = min(max(v, 0), self.top)
        self.queue_draw(); self.on_change(self.value)

    def drag(self, e):
        self.emit_value(e.x / max(self.get_allocated_width(), 1) * self.top)
        return True

    def on_scroll(self, _, e):
        d = {Gdk.ScrollDirection.UP: 1, Gdk.ScrollDirection.DOWN: -1}.get(e.direction, 0)
        if d: self.emit_value(round(self.value + d * prefs["step"] / 100, 2))
        return True

    def on_key(self, _, e):
        d = {Gdk.KEY_Right: 1, Gdk.KEY_Up: 1, Gdk.KEY_Left: -1, Gdk.KEY_Down: -1}.get(e.keyval)
        if d is None: return False
        self.emit_value(round(self.value + d * prefs["step"] / 100, 2))
        return True

    def on_draw(self, _, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        n = max(w // 8, 10); pitch = w / n
        for i in range(n):
            pos = (i + .5) / n * self.top
            hot = pos > 1 if self.top > 1 else pos > self.limit
            color = (prefs.hot if hot else prefs.color) if self.enabled else DIM
            cr.set_source_rgba(*rgb(color), 1 if pos <= self.value else (.28 if hot else .16))
            cr.rectangle(i * pitch, 0, pitch - 2, h); cr.fill()
        if self.top > 1:
            cr.set_source_rgb(*rgb(TEXT)); cr.rectangle(w / self.top - 1.5, 0, 2, h); cr.fill()
        if self.has_focus():
            cr.set_source_rgba(*rgb(TEXT), .7); cr.set_line_width(1); cr.rectangle(.5, .5, w - 1, h - 1); cr.stroke()


class CutButton(Gtk.Button):
    """Knopf mit abgeschnittenen Ecken. style: raised | on | hot | flat"""
    def __init__(self, child=None, on_click=None, tip=None, style="raised", cut=6, w=-1, h=28, name=None):
        super().__init__()
        tip, name = tip and T(tip), name and T(name)
        self.set_relief(Gtk.ReliefStyle.NONE)
        self.look, self.cut = style, cut
        self.set_app_paintable(True)
        self.set_size_request(w, h)
        self.connect("draw", self.on_draw)
        for ev in ("enter-notify-event", "leave-notify-event"):
            self.connect_after(ev, lambda *a: (self.queue_draw(), False)[1])
        if child is not None: self.add(child)
        if on_click: self.connect("clicked", lambda *_: on_click())
        if tip: self.set_tooltip_text(tip)
        if name or tip: self.get_accessible().set_name(name or tip)

    def set_look(self, style):
        if style != self.look: self.look = style; self.queue_draw()

    def on_draw(self, _, cr):
        w, h = self.get_allocated_width(), self.get_allocated_height()
        hover = bool(self.get_state_flags() & Gtk.StateFlags.PRELIGHT)
        fill = {"on": prefs.color, "hot": prefs.hot}.get(self.look, RAISED)
        if self.look != "flat" or hover:
            cut_path(cr, 0, 0, w, h, self.cut); cr.set_source_rgba(*rgb(fill), 1 if self.get_sensitive() else .4); cr.fill()
        if hover or self.has_visible_focus():
            cut_path(cr, .5, .5, w - 1, h - 1, self.cut); cr.set_line_width(1)
            cr.set_source_rgba(*rgb(TEXT if self.look in ("on", "hot") else prefs.color), .9); cr.stroke()
        if self.get_child(): self.propagate_draw(self.get_child(), cr)
        return True


def text_button(caption, on_click, style="raised", icon_name=None, h=30, size=12, tip=None, x=.5):
    caption = T(caption)
    b = CutButton(None, on_click, tip, style, h=h, name=caption)
    def fill(s):
        if b.get_child(): b.remove(b.get_child())
        color = INK if s in ("on", "hot") else TEXT
        l = Gtk.Label(xalign=x)
        l.set_markup(f'<span font_family="{MONO}" weight="bold" size="{int(size * 768)}" color="{color}">{GLib.markup_escape_text(caption)}</span>')
        l.set_ellipsize(Pango.EllipsizeMode.END) if x == 0 else None
        kids = [l]
        if icon_name: kids.insert(0, image(icon_name, 16, INK if s in ("on", "hot") else prefs.color))
        box = hbox(*kids, expand=l if x == 0 else None)
        box.set_halign(Gtk.Align.CENTER if x == .5 else Gtk.Align.FILL)
        box.set_margin_start(12); box.set_margin_end(12)
        b.add(box); box.show_all()
    fill(style)
    b.restyle = lambda s: (b.set_look(s), fill(s))
    return b


def icon_button(name, tip, on_click, style="raised", w=30, h=26, size=16):
    b = CutButton(None, on_click, tip, style, w=w, h=h)
    b.current = None
    def show(n, s="raised", t=None):
        if (n, s, prefs.color) == b.current: return
        b.current = (n, s, prefs.color)
        if b.get_child(): b.remove(b.get_child())
        img = image(n, size, INK if s in ("on", "hot") else prefs.color)
        b.add(img); img.show(); b.set_look(s)
        if t: b.set_tooltip_text(T(t)); b.get_accessible().set_name(T(t))
    b.show_icon = show
    show(name, style)
    return b


def choice(title, options, current, on_pick):
    """Auswahl aus wenigen festen Werten."""
    buttons = {}
    def pick(v):
        for k, b in buttons.items(): b.restyle("on" if k == v else "raised")
        on_pick(v)
    for v, name in options:
        buttons[v] = text_button(name, lambda v=v: pick(v), "on" if v == current else "raised", h=28)
    row = hbox(*buttons.values(), spacing=4, homogeneous=True)
    return vbox(label(title, "head"), row, spacing=5) if title else row


ON_OFF = [(True, "An"), (False, "Aus")]


class NeonWindow(Gtk.Window):
    """Randloses Fenster im Neonpegel-Rahmen. Mit Compositor inklusive Leuchten, sonst nur ausgeschnitten."""
    def __init__(self, cut=18, pad=18, popup=False):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.cut = cut
        self.set_decorated(False)
        self.set_resizable(False)
        self.get_style_context().add_class("nk")
        screen = self.get_screen()
        self.glow = 14 if screen.is_composited() and screen.get_rgba_visual() else 0
        if self.glow: self.set_visual(screen.get_rgba_visual())
        self.set_app_paintable(True)
        self.inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, margin=pad + self.glow)
        self.add(self.inner)
        self.connect("draw", self.on_back)
        self.connect_after("draw", self.on_front)
        self.connect("size-allocate", self.on_size)
        if popup:
            self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
            self.set_skip_taskbar_hint(True); self.set_skip_pager_hint(True); self.set_keep_above(True)
            self.connect("key-press-event", lambda w, e: e.keyval == Gdk.KEY_Escape and (self.hide(), True)[1])

    def shape(self, cr, inset=0.0):
        g = self.glow
        cut_path(cr, g + inset, g + inset, self.get_allocated_width() - 2 * (g + inset),
                 self.get_allocated_height() - 2 * (g + inset), self.cut)

    def on_size(self, _, a):
        if self.glow or not self.get_window(): return
        s = cairo.ImageSurface(cairo.FORMAT_A1, a.width, a.height); cr = cairo.Context(s)
        cr.set_antialias(cairo.ANTIALIAS_NONE); self.shape(cr); cr.fill()
        self.get_window().shape_combine_region(Gdk.cairo_region_create_from_surface(s), 0, 0)

    def on_back(self, _, cr):
        if self.glow:
            cr.save(); cr.set_operator(cairo.OPERATOR_SOURCE); cr.set_source_rgba(0, 0, 0, 0); cr.paint(); cr.restore()
            for i in range(self.glow, 0, -1):  # von außen nach innen dichter
                self.shape(cr, -i / 2); cr.set_line_width(i)
                cr.set_source_rgba(*rgb(prefs.color), .05 * (1 - i / (self.glow + 1))); cr.stroke()
        self.shape(cr); cr.set_source_rgba(*rgb(INK), .96 if self.glow else 1); cr.fill()

    def on_front(self, _, cr):
        if prefs["scanlines"]:
            cr.save(); self.shape(cr); cr.clip()
            scanlines(cr, self.get_allocated_width(), self.get_allocated_height()); cr.restore()
        self.shape(cr, .75); cr.set_line_width(1.5); cr.set_source_rgb(*rgb(prefs.color)); cr.stroke()

    def titlebar(self, title, *buttons, close=True):
        """Titelzeile, an der sich das Fenster verschieben lässt."""
        title = T(title)
        grip = Gtk.EventBox(visible_window=False); grip.add(label(title, "title"))
        grip.connect("button-press-event", lambda w, e: self.begin_move_drag(e.button, int(e.x_root), int(e.y_root), e.time))
        kids = [grip, *buttons]
        if close: kids.append(icon_button("x", "Schließen", self.close))
        bar = hbox(*kids, expand=grip); bar.set_margin_end(8)
        self.inner.pack_start(bar, False, False, 0)
        self.set_title(title)
        return bar


PITCH, SEG = 30, 19  # Raster der Skyline: Breite einer Säule, Höhe eines Segments


def city(w, h):
    """Umriss der Skyline: Segmente je Säule und mögliche Segmente."""
    n, rows = math.ceil(w / PITCH), int(h * .52 // SEG)
    def top(i):
        t = i / max(n - 1, 1)
        env = .34 + .30 * math.sin(t * math.pi) + .16 * math.sin(t * 11.3 + 1.1) + .10 * math.sin(t * 29.7 + 2.0) + .08 * math.sin(i * 2.399)
        return max(1, min(rows, round(env * rows)))
    return [top(i) for i in range(n)], rows


def skyline(w, h, tops=None):
    """Hintergrundbild: das Pegel-Motiv aus dem Neonpegel-Symbol als Skyline. tops ersetzt den Umriss."""
    shape, rows = city(w, h); tops = tops or shape
    def bars(cr, k, lit_only):
        for i, top in enumerate(tops):
            for j in range(rows):
                lit = j < top; hot = lit and j >= rows * .66
                if lit_only and not lit: continue
                a = (.95 if hot else .30 + .62 * j / rows) if lit else .045
                cr.set_source_rgba(*rgb(prefs.hot if hot else prefs.color), a)
                cr.rectangle((i * PITCH + 3) * k, (h - (j + 1) * SEG) * k, (PITCH - 6) * k, (SEG - 5) * k); cr.fill()
    base = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); cr = cairo.Context(base)
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *rgb("#07040D")); g.add_color_stop_rgb(.55, *rgb(INK)); g.add_color_stop_rgb(1, *rgb("#1C0F35"))
    cr.set_source(g); cr.paint()
    # Leuchten: klein zeichnen, groß und weich darüberlegen
    k = 1 / 24
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, math.ceil(w * k), math.ceil(h * k)); bars(cairo.Context(small), k, True)
    cr.save(); cr.scale(1 / k, 1 / k); cr.set_source_surface(small, 0, 0); cr.get_source().set_filter(cairo.FILTER_BILINEAR); cr.paint_with_alpha(.38); cr.restore()
    bars(cr, 1, False)
    fade = cairo.LinearGradient(0, h * .72, 0, h)
    fade.add_color_stop_rgba(0, *rgb(INK), 0); fade.add_color_stop_rgba(1, *rgb(INK), .72)
    cr.set_source(fade); cr.rectangle(0, 0, w, h); cr.fill()
    scanlines(cr, w, h, .16)
    return base


def logo(cr, x, y, size):
    """Pegel-Symbol, 7 Spalten."""
    cols = [2, 4, 6, 8, 7, 5, 3]; p = size / 7.6; q = size / 8.4
    for i, c in enumerate(cols):
        for j in range(c):
            cr.set_source_rgb(*rgb(prefs.hot if j > 5 else prefs.color))
            cr.rectangle(x + i * p, y + size - (j + 1) * q, p * .76, q * .74); cr.fill()
