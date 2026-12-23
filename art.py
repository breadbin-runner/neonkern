"""Bilder für Start, Anmeldung und GRUB erzeugen (läuft im Grundsystem)."""
import sys; sys.path.insert(0, "/usr/lib/neonkern")
from nk import *
S = "/usr/share/neonkern"; P = "/usr/share/plymouth/themes/neonkern"
EDITION = "C64 COMMAND EDITION"
def png(path, w, h, fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); fn(cairo.Context(s)); s.write_to_png(path)
def rect(color, a=1): return lambda cr: (cr.set_source_rgba(*rgb(color), a), cr.paint())
skyline(1920, 1080).write_to_png(S + "/hintergrund.png")
png(S + "/logo.png", 96, 96, lambda cr: logo(cr, 0, 0, 96))
def boot(cr):
    logo(cr, 80, 0, 160)
    w, _ = text(cr, "NEONKERN", 40, "#00E5FF", 400, 0)  # Breite messen, außerhalb des Bildes
    x = (320 - w) / 2
    text(cr, "NEONKERN", 40, prefs.hot, x + 3, 178, alpha=.8); text(cr, "NEONKERN", 40, prefs.color, x, 178, alpha=.8); text(cr, "NEONKERN", 40, TEXT, x + 1.5, 178)
    w, _ = text(cr, EDITION, 13, prefs.color, 400, 0); text(cr, EDITION, 13, prefs.color, (320 - w) / 2, 230)
png(P + "/logo.png", 320, 252, boot)
png(P + "/an.png", 10, 18, rect(prefs.color)); png(P + "/aus.png", 10, 18, rect(prefs.color, .16))
def grub(cr):
    cr.set_source_surface(skyline(1024, 768), 0, 0); cr.paint()
    cr.set_source_rgba(*rgb(INK), .80); cr.paint()
    logo(cr, 143, 120, 84)
    for c, dx in ((prefs.hot, 4), (prefs.color, 0), (TEXT, 2)): text(cr, "NEONKERN", 56, c, 250 + dx, 116, alpha=1 if c == TEXT else .8)
    text(cr, EDITION, 20, prefs.color, 254, 184)
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1024, 768); grub(cairo.Context(s)); s.write_to_png(S + "/grub/background.png")
png(S + "/grub/sel_c.png", 8, 8, rect(prefs.color))
