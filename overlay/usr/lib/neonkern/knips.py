#!/usr/bin/python3
"""Knips für Neonkern: Rahmen aufziehen oder Fenster antippen, das Bild liegt in der Zwischenablage.

Nachbau von Knips 1.1 für den Mac. Die Aufnahme läuft in der Oberfläche (shell.py), allein gestartet zeigt die Datei das
Fenster mit den Einstellungen. Bilder landen nie auf der Festplatte."""
import sys
from nk import *
gi.require_version("Wnck", "3.0")
gi.require_version("GdkX11", "3.0")
gi.require_version("Keybinder", "3.0")
from gi.repository import GdkX11, Keybinder, Wnck

KEYS = [("Print", "Druck", "Auf manchen Notebooks heißt die Taste DruckS oder PrtSc."), ("F6", "F6", "Andere Programme bekommen F6 dann nicht mehr."),
        ("<Control><Shift>4", "Strg + Umschalt + 4", ""), ("<Control><Shift>s", "Strg + Umschalt + S", ""), ("", "Aus", "Die Kamera in der Leiste bleibt aktiv.")]
VEIL = (.076, .042, .33)
E = Gdk.EventMask


def landscape(cr, w, h):
    """Die Landschaft aus dem Knips-Symbol, wie in Artwork.swift."""
    p = lambda x, y: (x * w, y * h)
    sky = cairo.LinearGradient(*p(.52, -.07), *p(.46, .80))
    for i, c in enumerate(((.41, .42, .98), (.82, .68, 1), (1, .74, .60))): sky.add_color_stop_rgb(i / 2, *c)
    cr.set_source(sky); cr.rectangle(0, 0, w, h); cr.fill()
    sx, sy, r = .767 * w, .407 * h, .128 * h
    glow = cairo.RadialGradient(sx, sy, r, sx, sy, 3.9 * r); glow.add_color_stop_rgba(0, 1, .58, 0, .45); glow.add_color_stop_rgba(1, 1, .18, .33, .01)
    cr.set_source(glow); cr.rectangle(0, 0, w, h); cr.fill()
    cr.set_source_rgb(1, .933, .74); cr.arc(sx, sy, r, 0, 7); cr.fill()
    for start, (tx, ty), end, color in ((.70, (.97, .45), .58, (.54, .4, .90)), (.65, (.49, .46), .97, (.37, .30, .81)), (.67, (.64, .82), .56, (.23, .17, .60))):
        cr.move_to(*p(0, start)); cr.curve_to(*p(tx * .43, start), *p(tx * .77, ty), *p(tx, ty)); cr.curve_to(*p(tx + (1 - tx) * .3, ty), *p(1, end - .1), *p(1, end))
        cr.line_to(w, h); cr.line_to(0, h); cr.close_path(); cr.set_source_rgb(*color); cr.fill()
    x, y, a, b = .58 * w, .17 * h, .325 * w, .62 * h
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.rectangle(0, 0, w, h); cr.rectangle(x, y, a, b); cr.set_source_rgba(*VEIL, .38); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(1.25); cr.set_dash([4, 3]); cr.rectangle(x, y, a, b); cr.stroke(); cr.set_dash([])
    for i in (x, x + a):
        for j in (y, y + b): cr.rectangle(i - 2.5, j - 2.5, 5, 5)
    cr.fill()
    cr.translate(x + a - 1, y + b - 1); cr.move_to(0, 0)
    for q in ((0, 17), (4, 13.4), (6.6, 19.6), (9.4, 18.4), (6.8, 12.4), (12, 12.4)): cr.line_to(*q)
    cr.close_path(); cr.fill()


class Selection(Gtk.Window):
    """Eingefrorener Bildschirm zum Auswählen. Meldet (x, y, b, h, Fensternummer oder None) oder None bei Abbruch."""
    def __init__(self, shot, mode, done):
        super().__init__(type=Gtk.WindowType.POPUP, title="Knips")
        self.w, self.h, self.mode, self.done = shot.get_width(), shot.get_height(), mode, done
        self.surface = Gdk.cairo_surface_create_from_pixbuf(shot, 1, None)
        self.start, self.box, self.tries = None, None, 0
        self.windows = [(w.get_xid(), tuple(w.get_geometry())) for w in reversed(Wnck.Screen.get_default().get_windows_stacked())
                        if not w.is_minimized() and w.get_window_type() not in (Wnck.WindowType.DESKTOP, Wnck.WindowType.DOCK)]
        self.set_app_paintable(True); self.get_style_context().add_class("nk"); self.set_default_size(self.w, self.h); self.move(0, 0)
        self.add_events(E.BUTTON_PRESS_MASK | E.BUTTON_RELEASE_MASK | E.POINTER_MOTION_MASK | E.KEY_PRESS_MASK)
        for sig, fn in (("draw", self.on_draw), ("button-press-event", self.on_press), ("button-release-event", self.on_release), ("motion-notify-event", self.on_motion), ("key-press-event", self.on_key)): self.connect(sig, fn)
        self.show(); self.grab()

    def grab(self):
        """Solange die Taste gedrückt ist, gehört die Tastatur noch dem Kurzbefehl. Dann kurz warten."""
        d = self.get_display(); cursor = Gdk.Cursor.new_from_name(d, "crosshair")
        ok = d.get_default_seat().grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, cursor, None, None, None) == Gdk.GrabStatus.SUCCESS
        self.tries += 1
        if ok: self.point(*d.get_default_seat().get_pointer().get_position()[1:])
        elif self.tries < 40: GLib.timeout_add(50, self.grab)
        else: self.end(None)
        return False

    def end(self, result):
        self.get_display().get_default_seat().ungrab(); self.destroy(); self.done(result)

    def set_box(self, box):
        """Nur den Bereich neu zeichnen, der sich ändert."""
        for b in (self.box, box):
            if b: self.queue_draw_area(b[0] - 70, b[1] - 40, b[2] + 140, b[3] + 80)
        self.box = box

    def point(self, x, y):
        if self.mode == "window":
            hit = next((g for _, g in self.windows if g[0] <= x < g[0] + g[2] and g[1] <= y < g[1] + g[3]), None)
            if hit: a, b = max(hit[0], 0), max(hit[1], 0); hit = (a, b, min(hit[0] + hit[2], self.w) - a, min(hit[1] + hit[3], self.h) - b)
            if hit != self.box: self.set_box(hit)
        elif self.start:
            (a, b), x, y = self.start, min(max(x, 0), self.w), min(max(y, 0), self.h)
            self.set_box((round(min(a, x)), round(min(b, y)), round(abs(x - a)), round(abs(y - b))))

    def on_press(self, _, e):
        if e.button != 1: self.end(None)
        elif self.mode == "window": self.point(e.x, e.y)
        else: self.start = (e.x, e.y)
        return True

    def on_release(self, _, e):
        if e.button != 1: return True
        if self.mode == "window":
            xid = next((i for i, g in self.windows if g[0] <= e.x < g[0] + g[2] and g[1] <= e.y < g[1] + g[3]), None)
            if self.box: self.end((*self.box, xid))
        elif self.start:
            self.point(e.x, e.y); box = self.box
            self.end((*box, None) if box and box[2] > 3 and box[3] > 3 else None)
        return True

    def on_motion(self, _, e): self.point(e.x, e.y); return True

    def on_key(self, _, e):
        if e.keyval == Gdk.KEY_Escape: self.end(None)
        elif e.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter): self.end((0, 0, self.w, self.h, None))
        elif e.keyval == Gdk.KEY_space and not self.start:
            self.mode = "area" if self.mode == "window" else "window"; self.set_box(None); self.queue_draw()
            self.point(*self.get_display().get_default_seat().get_pointer().get_position()[1:])
        return True

    def on_draw(self, _, cr):
        cr.set_source_surface(self.surface, 0, 0); cr.paint()
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.rectangle(0, 0, self.w, self.h)
        if self.box: cr.rectangle(*self.box)
        cr.set_source_rgba(*VEIL, .5); cr.fill()
        m = self.get_display().get_primary_monitor() or self.get_display().get_monitor(0); m = m.get_geometry()
        hint = T("Fenster anklicken  ·  Leertaste: Rahmen  ·  Esc: Abbrechen") if self.mode == "window" else T("Rahmen ziehen  ·  Leertaste: Fenster  ·  Eingabe: alles  ·  Esc: Abbrechen")
        if not self.start: self.tag(cr, hint, m.x + m.width / 2, m.y + 28)
        if not self.box: return
        x, y, w, h = self.box; k = min(18, w / 3, h / 3)
        cr.set_source_rgba(1, 1, 1, .85); cr.set_line_width(1); cr.set_dash([4, 3]); cr.rectangle(x + .5, y + .5, w - 1, h - 1); cr.stroke(); cr.set_dash([])
        cr.set_source_rgb(*rgb(prefs.color)); cr.set_line_width(3)
        for i, dx in ((x, 1), (x + w, -1)):
            for j, dy in ((y, 1), (y + h, -1)): cr.move_to(i + k * dx, j); cr.line_to(i, j); cr.line_to(i, j + k * dy)
        cr.stroke()
        below = y + h + 34 < self.h
        self.tag(cr, f"{w} × {h}", min(max(x + w / 2, 60), self.w - 60), y + h + 18 if below else y + 20)

    def tag(self, cr, s, x, y):
        w, h = text(cr, s, 12, INK, -9999, -9999)
        cut_path(cr, x - w / 2 - 10, y - h / 2 - 4, w + 20, h + 8, 6); cr.set_source_rgba(*rgb(INK), .92); cr.fill()
        text(cr, s, 12, prefs.color, x - w / 2, y - h / 2)


def grab_screen():
    root = Gdk.get_default_root_window()
    return Gdk.pixbuf_get_from_window(root, 0, 0, root.get_width(), root.get_height())


class Camera:
    """Aufnahme in der laufenden Oberfläche. copied(pixbuf) bekommt das fertige Bild."""
    def __init__(self, copied):
        self.copied, self.busy, self.key = copied, False, ""
        Keybinder.init()

    def bind(self):
        if self.key: Keybinder.unbind(self.key); self.key = ""
        if prefs["knips_key"] and Keybinder.bind(prefs["knips_key"], lambda *a: self.take()): self.key = prefs["knips_key"]

    def take(self, mode="area"):
        if self.busy: return
        self.busy = True
        # Menüs schließen sich erst, dann wird das Bild eingefroren
        GLib.timeout_add(150, self.freeze, mode)

    def freeze(self, mode):
        self.shot = grab_screen()
        if mode == "screen": self.finish((0, 0, self.shot.get_width(), self.shot.get_height(), None))
        else: Selection(self.shot, mode, self.finish)
        return False

    def finish(self, box):
        shot, self.shot = self.shot, None
        if not box: self.busy = False; return
        *box, xid = box
        w = Wnck.Window.get(xid) if xid else None
        if w and Wnck.Screen.get_default().get_active_window() != w:
            # Teilweise verdeckt: erst nach vorn holen, dann neu aufnehmen
            w.activate(GdkX11.x11_get_server_time(Gdk.get_default_root_window()))
            GLib.timeout_add(300, lambda: (self.copy(grab_screen(), box), False)[1])
        else: self.copy(shot, box)

    def copy(self, shot, box):
        self.busy = False; self.copied(shot.new_subpixbuf(*box).copy())


# --- Fenster „Knips“ ----------------------------------------------------------------------------

def shell(action): subprocess.Popen(["gapplication", "action", "de.neonkern.Shell", action])


class Panel(NeonWindow):
    def __init__(self):
        super().__init__()
        Keybinder.init()
        self.titlebar("KNIPS"); self.set_position(Gtk.WindowPosition.CENTER); self.connect("destroy", Gtk.main_quit)
        self.inner.set_size_request(430, -1)
        art = Gtk.DrawingArea(); art.set_size_request(-1, 126); art.connect("draw", self.on_art)
        self.keys = Gtk.ComboBoxText()
        for k, name, _ in KEYS: self.keys.append(k or "-", T(name))
        self.tip = label("", "note", wrap=True)
        self.keys.set_active_id(prefs["knips_key"] or "-"); self.show_tip(); self.keys.connect("changed", self.pick_key)
        def row(sym, name, w):
            w.set_valign(Gtk.Align.CENTER); return hbox(image(sym, 18), label(name, expand=True), w, spacing=10)
        def switch(key):
            c = choice(None, ON_OFF, prefs[key], lambda v: (self.set(key, v))); c.set_size_request(130, -1); return c
        for w in (art, label("Klicke in der Leiste auf die Kamera und ziehe einen Rahmen auf. Mit Strg + V fügst du das Bild ein, zum Beispiel in einen Chat.", wrap=True),
                  vbox(row("keyboard", "Kurzbefehl", self.keys), self.tip, spacing=4), row("camera", "Kamera in der Leiste", switch("knips_icon")),
                  vbox(row("clipboard-list", "Kopierverlauf", switch("history")), label("Windows + V zeigt deine letzten Kopien und Bilder. Sie liegen nur im Arbeitsspeicher und sind nach dem Abmelden weg.", "note", wrap=True), spacing=4),
                  hbox(text_button("Bereich auswählen", lambda: self.start("knips"), "on", "scan", h=40), text_button("Fenster auswählen", lambda: self.start("knips-window"), icon_name="app-window", h=40), homogeneous=True),
                  label("Knips schreibt keine Bilder auf die Festplatte und sendet nichts ins Netz.", "note", wrap=True)):
            self.inner.pack_start(w, False, False, 0)
        self.show_all()

    def on_art(self, w, cr):
        a, b = w.get_allocated_width(), w.get_allocated_height()
        cut_path(cr, 0, 0, a, b, 14); cr.clip(); cr.save(); landscape(cr, a, b); cr.restore()
        Gdk.cairo_set_source_pixbuf(cr, icon("camera", 30, "#FFFFFF"), 24, b / 2 - 15); cr.paint()
        text(cr, "Knips", 32, "#FFFFFF", 66, b / 2 - 21)

    def set(self, key, value): prefs[key] = value; prefs.save(); shell("prefs")

    def show_tip(self, warning=None):
        self.tip.set_text(T(warning or next(t for k, _, t in KEYS if k == prefs["knips_key"])))
        self.tip.set_visible(bool(self.tip.get_text())); self.tip.set_no_show_all(not self.tip.get_text())
        c = self.tip.get_style_context(); (c.add_class if warning else c.remove_class)("hot")

    def pick_key(self, combo):
        key = combo.get_active_id().replace("-", "")
        if key == prefs["knips_key"]: return
        if key and not Keybinder.bind(key, lambda *a: None):
            combo.set_active_id(prefs["knips_key"] or "-"); self.show_tip("Diese Taste gehört schon einem anderen Programm. Wähle eine andere oder nutze die Kamera."); return
        if key: Keybinder.unbind(key)
        self.set("knips_key", key); self.show_tip()

    def start(self, action): self.iconify(); GLib.timeout_add(250, lambda: (shell(action), False)[1])


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css(); Gtk.Window.set_default_icon_name("knips")
    Panel(); Gtk.main()
