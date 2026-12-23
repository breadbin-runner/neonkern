#!/usr/bin/python3
"""C64 Command laden und aktualisieren, so wie man früher geladen hat.

c64.py               Verzeichnis der Versionen auf GitHub, auf USB-Sticks und im Download-Ordner
c64.py DATEI.deb     dieses Paket laden"""
import random, sys, threading
from nk import *
import quelle

BLUE, LIGHT, WHITE = "#2E2C9B", "#706DEB", "#FFFFFF"
RASTER = ("#000000", "#FFFFFF", "#813338", "#75CEC8", "#8E3C97", "#56AC4D", "#2E2C9B", "#EDF171", "#8E5029", "#553800", "#C46C71", "#4A4A4A", "#7B7B7B", "#A9FF9F", "#706DEB", "#B2B2B2")
COLS, ROWS = 40, 25


class Screen(Gtk.DrawingArea):
    """Bildschirm mit 40 × 25 Zeichen, Rahmen und Ladestreifen."""
    def __init__(self, zoom=2):
        super().__init__()
        self.cell, self.edge = 8 * zoom, (28 * zoom, 18 * zoom)
        self.lines, self.queue, self.loading, self.choice, self.on_pick = [], [], None, None, None
        self.set_size_request(COLS * self.cell + 2 * self.edge[0], ROWS * self.cell + 2 * self.edge[1])
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK); self.connect("draw", self.on_draw); self.connect("button-press-event", self.on_click)
        self.blink = True; self.timer = GLib.timeout_add(330, self.tick); self.connect("destroy", lambda *a: GLib.source_remove(self.timer))

    def tick(self):
        self.blink = not self.blink; self.queue_draw(); return True

    def put(self, s="", tag=None):
        """Zeile ausgeben. tag macht sie auswählbar."""
        self.lines.append([s[:COLS], tag]); self.lines = self.lines[-ROWS + 1:]; self.queue_draw()

    def type(self, s, then):
        """Zeile tippen wie von Hand, danach weitermachen."""
        self.put("")
        def step(i=0):
            if i <= len(s) and self.lines: self.lines[-1][0] = s[:i]; self.queue_draw(); GLib.timeout_add(28, step, i + 1)
            else: then()
            return False
        step()

    def load(self, share):
        """share None beendet die Ladestreifen."""
        if share is not None and self.loading is None: self.stripes(); GLib.timeout_add(170, self.stripes)  # höchstens drei Blitze je Sekunde, das schont lichtempfindliche Augen
        self.loading = share; self.queue_draw()

    def stripes(self): self.seed = random.random(); self.queue_draw(); return self.loading is not None

    def on_click(self, _, e):
        i = int((e.y - self.edge[1]) // self.cell)
        if 0 <= i < len(self.lines) and self.lines[i][1] is not None and self.on_pick: self.on_pick(self.lines[i][1])
        return True

    def on_draw(self, _, cr):
        w, h, c = self.get_allocated_width(), self.get_allocated_height(), self.cell
        ex, ey = self.edge = int(w - COLS * c) // 2, int(h - ROWS * c) // 2
        cr.set_source_rgb(*rgb(LIGHT)); cr.paint()
        if self.loading is not None:
            y, dice = 0, random.Random(self.seed)
            while y < h: k = dice.randint(2, 11); cr.set_source_rgb(*rgb(dice.choice(RASTER))); cr.rectangle(0, y, w, k); cr.fill(); y += k
        cr.set_source_rgb(*rgb(BLUE)); cr.rectangle(ex, ey, COLS * c, ROWS * c); cr.fill()
        for i, (s, tag) in enumerate(self.lines):
            on = tag is not None and tag == self.choice
            if on: cr.set_source_rgb(*rgb(LIGHT)); cr.rectangle(ex, ey + i * c, COLS * c, c); cr.fill()
            for j, z in enumerate(s):
                if z != " ": text(cr, z, c, BLUE if on else WHITE if tag is not None else LIGHT, ex + j * c, ey + i * c, 400, family="Neonkern Pixel")
        if self.loading:
            cr.set_source_rgb(*rgb(LIGHT)); cr.rectangle(ex, ey + (ROWS - 1) * c, COLS * c * self.loading, c); cr.fill()
        elif self.blink and self.loading is None and len(self.lines) < ROWS: cr.set_source_rgb(*rgb(LIGHT)); cr.rectangle(ex, ey + len(self.lines) * c, c, c); cr.fill()


def banner(screen):
    kb = int(open("/proc/meminfo").readline().split()[1]); s = os.statvfs("/")
    for l in ("", "  **** NEONKERN C64 COMMAND EDITION ****", "", f" {round(kb / 1048576) or 1}G RAM SYSTEM  {s.f_bavail * s.f_frsize} BYTES FREE", "", "READY."): screen.put(l)


def running(): return subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", "^/opt/cyberpunk-c64-command/"], capture_output=True).returncode == 0


class Loader(NeonWindow):
    def __init__(self, path=None):
        super().__init__()
        self.titlebar("C64 COMMAND LADEN"); self.set_position(Gtk.WindowPosition.CENTER); self.connect("delete-event", lambda *a: self.busy); self.connect("destroy", Gtk.main_quit)
        g = (self.get_display().get_primary_monitor() or self.get_display().get_monitor(0)).get_geometry()
        self.screen, self.entries, self.busy, self.pick = Screen(2 if g.height >= 720 else 1.5), [], False, None
        self.screen.on_pick = self.select
        self.hint = label("", "mono", wrap=True); self.hint.set_size_request(-1, 34)
        self.go, self.again, self.quit = text_button("Laden", self.start, "on", "download", h=36), text_button("Neu suchen", self.search, icon_name="refresh-cw", h=36), text_button("Schließen", self.close, h=36)
        for w in (self.screen, self.hint, hbox(self.go, self.again, self.quit, homogeneous=True)): self.inner.pack_start(w, False, False, 0)
        self.connect("key-press-event", self.on_key); self.show_all(); self.go.set_sensitive(False)
        self.now = quelle.installed("c64"); banner(self.screen)
        if path: self.open_file(path)
        else: self.search()

    def say(self, s, hot=False):
        self.hint.set_text(T(s)); c = self.hint.get_style_context(); (c.add_class if hot else c.remove_class)("hot")

    def error(self, line, s):
        self.screen.load(None); self.screen.put(); self.screen.put(f"?{line}  ERROR"); self.screen.put("READY."); self.say(s, True); self.lock(False)

    def lock(self, busy):
        self.busy = busy; self.go.set_sensitive(not busy and self.pick is not None); self.again.set_sensitive(not busy); self.quit.set_sensitive(not busy)

    # --- Verzeichnis ---

    def search(self):
        self.entries, self.pick, self.screen.choice = [], None, None; self.lock(True); self.say("Sucht nach Versionen …")
        def work():
            files = quelle.local("c64")
            try: online = quelle.releases("c64")
            except (OSError, ValueError): online = None
            GLib.idle_add(self.found, files, online)
        self.screen.type('LOAD"$",8', lambda: (self.screen.put(), self.screen.put("SEARCHING FOR $"), threading.Thread(target=work, daemon=True).start()))

    def found(self, files, online):
        if not files and online is None: self.error("DEVICE NOT PRESENT", "GitHub ist nicht erreichbar. Besteht eine Internetverbindung?"); return
        if not files and not online: self.error("FILE NOT FOUND", "Auf GitHub liegt noch keine Version für Linux. Du kannst auch ein Paket vom USB-Stick laden."); return
        self.screen.put("LOADING"); self.screen.put("READY."); self.screen.type("LIST", lambda: self.list(files, online or []))

    def list(self, files, online):
        self.screen.put()
        def rows(title, code, items):
            if not items: return
            self.screen.put(f'0 "{title:<16}" {code}')
            for r in items[:7]:
                self.entries.append(r); name = '"' + quelle.pretty(r["version"]).upper() + '"'
                mark = "*" if r["version"] == self.now else "<" if (quelle.parse(r["version"]) or (0,)) > (quelle.parse(self.now) or (0,)) else ""
                self.screen.put(f'{round(r["size"] / 1e6):<5}{name:<19}PRG{mark}', len(self.entries) - 1)
        rows("C64 COMMAND", "64 2A", online); rows("USB UND DOWNLOADS" if LANG == "de" else "USB + DOWNLOADS", "64 2A", files)
        s = os.statvfs("/"); self.screen.put(f"{s.f_bavail * s.f_frsize // 10**6} BLOCKS FREE."); self.screen.put("READY.")  # ein Block ist hier 1 MB
        self.lock(False); self.select(0)

    def select(self, i):
        if self.busy or not self.entries: return
        self.pick = i % len(self.entries); self.screen.choice = self.pick; r = self.entries[self.pick]; self.screen.queue_draw(); self.go.set_sensitive(True)
        a, b = quelle.parse(r["version"]) or (0,), quelle.parse(self.now) or (0,)
        state = "ist schon installiert, Laden repariert sie" if a == b else "ist neuer als deine Version" if a > b else "ist älter als deine Version"
        self.say(T("Version {} ({} MB) {}.").format(quelle.pretty(r["version"]), num(r["size"] / 1e6, 0), T(state)))

    def open_file(self, path):
        d = quelle.deb_info(path)
        if not d or d["Package"] != quelle.SOURCES["c64"][2]: self.error("FILE TYPE MISMATCH", "Das ist kein Paket von C64 Command."); return
        self.list([{"version": d["Version"].rsplit("-", 1)[0].replace("~", "-"), "path": path, "size": d["size"]}], [])

    def on_key(self, _, e):
        if self.busy: return False
        k = e.keyval
        if k in (Gdk.KEY_Down, Gdk.KEY_Up) and self.pick is not None: self.select(self.pick + (1 if k == Gdk.KEY_Down else -1)); return True
        if k in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and self.pick is not None and self.go.get_sensitive(): self.go.clicked(); return True
        if k == Gdk.KEY_Escape: self.close(); return True
        return False

    # --- Laden ---

    def start(self):
        if running(): self.error("DEVICE BUSY", "C64 Command läuft noch. Schließe es und lade dann."); return
        r = self.entries[self.pick]; name = quelle.pretty(r["version"]).upper(); drive = 9 if "path" in r else 8
        self.lock(True); self.go.set_sensitive(False); self.say("Lädt …"); self.screen.choice = None
        def begin():
            self.screen.put(); self.screen.put(f"SEARCHING FOR {name}"); self.screen.put("LOADING"); self.screen.load(0)
            threading.Thread(target=self.work, args=(r,), daemon=True).start()
        self.screen.put(); self.screen.type(f'LOAD"{name}",{drive},1', begin)

    def work(self, r):
        path = r.get("path")
        try:
            if not path: path = quelle.download(r, lambda v: GLib.idle_add(self.screen.load, v))
            GLib.idle_add(lambda: (self.screen.load(None), self.screen.put("VERIFYING"), self.screen.put("OK"), self.screen.put("READY."), self.screen.put("RUN"), self.screen.load(0), self.say("Wird installiert. Eventuell fragt Neonkern nach deinem Passwort."), False)[-1])
            p = subprocess.run([*admin("paket"), path, quelle.sha(path)], capture_output=True, text=True)
            GLib.idle_add(self.done, p.returncode, p.stdout + p.stderr)
        except (OSError, ValueError) as e: print(e, file=sys.stderr); GLib.idle_add(self.error, "LOAD", "Das Laden ist abgebrochen. Prüfe die Internetverbindung und versuche es noch einmal.")
        finally:
            if path: quelle.discard(path)

    def done(self, rc, log):
        self.screen.load(None)
        if rc in (126, 127): self.error("BREAK", "Abgebrochen, es wurde nichts geändert."); return
        if rc: print(log, file=sys.stderr); self.error("LOAD", log.strip().splitlines()[-1] if log.strip() else "Die Installation ist fehlgeschlagen."); return
        self.now = quelle.installed("c64"); self.screen.put("READY."); self.lock(False); subprocess.Popen(["gapplication", "action", "de.neonkern.Shell", "c64-check"])
        self.say(T("C64 Command {} ist bereit.").format(quelle.pretty(self.now)))
        box = self.go.get_parent(); box.remove(self.go); self.go = text_button("RUN", lambda: (run("cyberpunk-c64-command"), self.close()), "on", "play", h=36)
        box.pack_start(self.go, True, True, 0); box.reorder_child(self.go, 0); self.go.show_all(); self.go.grab_focus()


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css(); Gtk.Window.set_default_icon_name("cyberpunk-c64-command")
    Loader(sys.argv[1] if len(sys.argv) > 1 else None); Gtk.main()
