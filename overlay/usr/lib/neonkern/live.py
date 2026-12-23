"""Live-Hintergrund: Die Skyline schlägt im Takt der Musik aus.

cava zerlegt den Ton in Frequenzen. Es läuft nur, solange etwas spielt und der Schreibtisch zu sehen ist.
Gezeichnet werden nur die Säulen, die sich ändern."""
import threading, time
from nk import *

FPS = 25
CONFIG_TEXT = """[general]
framerate = {fps}
bars = {bars}
autosens = 1
[input]
method = pulse
source = auto
[output]
method = raw
raw_target = /dev/stdout
data_format = binary
bit_format = 8bit
channels = mono
[smoothing]
noise_reduction = 60
"""


def wanted():
    """Ohne eigene Wahl nur auf Rechnern, die auch das Leuchten der Fenster schaffen."""
    if prefs["live"] is not None: return prefs["live"]
    import apply
    return apply.glow_wanted()


class City:
    """Skyline eines Bildschirms: eine Fassung ganz dunkel, eine ganz hell. Je Säule wird das passende Stück gezeigt."""
    def __init__(self, g, picture):
        self.g = g; self.shape, self.rows = city(g.width, g.height); n = len(self.shape)
        self.dark, self.lit = (picture(g, 0), picture(g, self.rows)) if picture else (skyline(g.width, g.height, [0] * n), skyline(g.width, g.height, [self.rows] * n))
        self.tops, self.peaks = list(self.shape), list(self.shape)

    def rect(self, i, low, high): return self.g.x + i * PITCH, self.g.y + self.g.height - high * SEG, PITCH, (high - low) * SEG

    def step(self, want, redraw):
        """Einen Schritt auf want zu: schnell hinauf, langsam hinunter. True, solange sich etwas bewegt."""
        busy = False
        for i, now in enumerate(self.tops):
            to = min(want[i], self.rows)
            new = now + max(1, round((to - now) * .7)) if to > now else now - min(2, now - to)
            peak = max(new, self.peaks[i] - (1 if to < self.peaks[i] else 0))
            if new != now or peak != self.peaks[i]:
                redraw(*self.rect(i, min(new, now), max(new, now, peak, self.peaks[i]) + 1)); busy = True
            self.tops[i], self.peaks[i] = new, peak
        return busy

    def draw(self, cr):
        x0, y0, x1, y1 = cr.clip_extents(); g = self.g
        cr.save(); cr.rectangle(g.x, g.y, g.width, g.height); cr.clip()
        cr.set_source_surface(self.dark, g.x, g.y); cr.paint()
        for i in range(max(0, int((x0 - g.x) // PITCH)), min(len(self.tops), int((x1 - g.x) // PITCH) + 1)):
            cr.rectangle(*self.rect(i, 0, self.tops[i]))
            if self.peaks[i] > self.tops[i]: cr.rectangle(*self.rect(i, self.peaks[i] - 1, self.peaks[i]))
        cr.clip(); cr.set_source_surface(self.lit, g.x, g.y); cr.paint(); cr.restore()


class Live:
    def __init__(self, area, covered, picture):
        self.area, self.covered, self.picture = area, covered, picture
        self.cities, self.monitors, self.proc, self.playing, self.levels, self.clock = [], [], None, False, None, 0
        GLib.timeout_add_seconds(1, self.check)

    def place(self, monitors): self.monitors, self.cities = monitors, []; self.stop()

    def music(self, playing): self.playing = playing; self.check()

    def check(self):
        go = self.playing and wanted() and not self.covered()
        if go and not self.proc: self.start()
        elif not go and self.proc: self.stop()
        if not wanted() and self.cities: self.cities = []; self.area.queue_draw()
        return True

    def start(self):
        if not self.cities: self.cities = [City(g, self.picture()) for g in self.monitors]; self.area.queue_draw()
        self.bars = min(max(len(c.shape) for c in self.cities) // 2 + 1, 200)
        path = f"{RUNTIME}/neonkern-cava.conf"
        with open(path, "w") as f: f.write(CONFIG_TEXT.format(fps=FPS, bars=self.bars))
        try: self.proc = subprocess.Popen(["cava", "-p", path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        except OSError: return
        threading.Thread(target=self.listen, args=(self.proc,), daemon=True).start(); self.run()

    def stop(self):
        if self.proc: self.proc.kill(); self.proc.wait(); self.proc = None
        self.levels = None

    def listen(self, p):
        with p:
            while len(data := p.stdout.read(self.bars)) == self.bars: self.levels = data
        if self.proc is p: self.levels = None

    def run(self):
        if not self.clock: self.clock = GLib.timeout_add(1000 // FPS, self.frame)

    def frame(self):
        levels, busy = self.levels, False
        for c in self.cities:
            n = len(c.shape); band = lambda i: levels[int(abs(2 * i + 1 - n) / n * self.bars)] / 255
            # Bässe in der Mitte, Höhen außen. Der Umriss der Stadt gibt vor, wie weit eine Säule ausschlägt.
            want = [max(1, round((.4 + .6 * c.shape[i] / c.rows) * c.rows * band(i) ** .75 * 1.3)) for i in range(n)] if levels else c.shape
            busy |= c.step(want, self.area.queue_draw_area)
        if not busy and not self.proc: self.clock = 0; return False
        return True

    def draw(self, cr):
        for c in self.cities: c.draw(cr)
        return bool(self.cities)
