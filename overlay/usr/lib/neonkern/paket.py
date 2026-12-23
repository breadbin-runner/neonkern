#!/usr/bin/python3
"""Paketdatei (.deb) per Doppelklick installieren."""
import sys, threading
from nk import *
import quelle


class Paket(NeonWindow):
    def __init__(self, d):
        super().__init__()
        self.d, self.busy = d, False
        self.titlebar("PAKET INSTALLIEREN"); self.set_position(Gtk.WindowPosition.CENTER); self.connect("delete-event", lambda *a: self.busy); self.connect("destroy", Gtk.main_quit)
        self.inner.set_size_request(460, -1)
        now = out("dpkg-query", "-W", "-f", "${Version}", d["Package"]).strip()
        rows = [("Version", d["Version"] + (T(", bisher {}").format(now) if now and now != d["Version"] else T(", schon installiert") if now else "")), ("Größe", f"{num(int(d.get('Installed-Size', 0)) / 1000)} MB")]
        lines = []
        for k, v in rows:
            a = label(k, "head"); a.set_size_request(80, -1); lines.append(hbox(a, label(v, "mono", wrap=True, expand=True)))
        self.msg = label("Installiere nur Pakete aus Quellen, denen du vertraust. Sie bekommen vollen Zugriff auf das System.", "note", wrap=True)
        self.go, self.no = text_button("Installieren", self.start, "on", "download", h=36), text_button("Abbrechen", self.close, h=36)
        about = vbox(label(d["Package"], "title", ellipsize=True), label(d.get("Description", ""), wrap=True), spacing=2)
        for w in (hbox(image("package", 34), about, spacing=14, expand=about), *lines, self.msg, hbox(self.no, self.go, homogeneous=True)): self.inner.pack_start(w, False, False, 0)
        self.show_all(); self.go.grab_focus()

    def start(self):
        self.busy = True; self.go.set_sensitive(False); self.no.set_sensitive(False); self.msg.set_text(T("Wird installiert …"))
        def work():
            p = subprocess.run([*admin("paket"), self.d["path"], quelle.sha(self.d["path"])], capture_output=True, text=True)
            GLib.idle_add(self.done, p.returncode, (p.stdout + p.stderr).strip())
        threading.Thread(target=work, daemon=True).start()

    def done(self, rc, log):
        self.busy = False; self.no.set_sensitive(True)
        if rc in (126, 127): self.msg.set_text(T("Abgebrochen, es wurde nichts geändert.")); self.go.set_sensitive(True); return
        if rc: print(log, file=sys.stderr); self.msg.set_text("\n".join(log.splitlines()[-3:]) or T("Die Installation ist fehlgeschlagen.")); self.msg.get_style_context().add_class("hot"); return
        self.msg.set_text(T("Fertig. Neue Programme findest du im Startmenü.")); box = self.go.get_parent()
        for c in box.get_children(): box.remove(c)
        box.pack_start(text_button("Schließen", self.close, "on", "check", h=36), True, True, 0); box.show_all()


if __name__ == "__main__":
    GLib.set_prgname("neonkern"); Gdk.set_program_class("neonkern"); load_css(); Gtk.Window.set_default_icon_name("neonkern")
    d = quelle.deb_info(sys.argv[1]) if len(sys.argv) > 1 else None
    if not d:
        m = Gtk.MessageDialog(buttons=Gtk.ButtonsType.OK, text=T("Das ist kein lesbares Paket.")); m.format_secondary_text(T("Vielleicht wurde der Download abgebrochen. Lade die Datei noch einmal.")); m.run(); sys.exit(1)
    if d["Package"] == quelle.SOURCES["c64"][2]: os.execv(sys.executable, [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "c64.py"), d["path"]])
    Paket(d); Gtk.main()
