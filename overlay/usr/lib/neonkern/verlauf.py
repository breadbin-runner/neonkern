"""Kopierverlauf: die letzten Texte und Bilder. Liegt nur im Arbeitsspeicher ($XDG_RUNTIME_DIR) und ist nach dem Abmelden weg."""
import time
from gi.repository import Gio
from nk import *

DIR = os.path.join(RUNTIME, "neonkern-verlauf")
MAX, MAX_IMAGES, MAX_TEXT = 20, 8, 200_000


class History:
    def __init__(self):
        os.makedirs(DIR, mode=0o700, exist_ok=True)
        try: self.items = [i for i in json.load(open(f"{DIR}/liste.json")) if i["kind"] == "text" or os.path.exists(i["file"])]
        except (OSError, ValueError): self.items = []
        self.clip, self.own, self.current = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD), 0, None
        self.clip.connect("owner-change", self.on_change)
        self.file = Gtk.Invisible(); self.file.connect("selection-get", self.on_file_wanted)

    def save(self):
        images = [i for i in self.items if i["kind"] == "image"]
        drop = self.items[MAX:] + images[MAX_IMAGES:]
        self.items = [i for i in self.items if i not in drop]
        for i in drop:
            if i["kind"] == "image" and os.path.exists(i["file"]): os.remove(i["file"])
        with open(f"{DIR}/liste.json", "w") as f: json.dump(self.items, f)

    def clear(self):
        for i in self.items:
            if i["kind"] == "image" and os.path.exists(i["file"]): os.remove(i["file"])
        self.items, self.current = [], None; self.save()

    def on_change(self, clip, e):
        if self.own: self.own -= 1; return
        if e.reason != Gdk.OwnerChange.NEW_OWNER:
            # Das Programm, aus dem kopiert wurde, ist beendet. Ohne uns wäre die Kopie jetzt weg.
            if self.current: self.put(self.current)
            return
        self.current = None
        clip.request_contents(Gdk.Atom.intern("TARGETS", False), self.on_targets)

    def on_targets(self, clip, sel, *_):
        ok, atoms = sel.get_targets(); names = {a.name() for a in atoms} if ok else set()
        if "x-special/gnome-copied-files" in names: clip.request_contents(Gdk.Atom.intern("x-special/gnome-copied-files", False), self.on_files)
        # Passwort-Tresore kennzeichnen Geheimnisse. Kopierte Dateien kann nur der Dateimanager selbst anbieten.
        if names & {"x-kde-passwordManagerHint", "x-special/gnome-copied-files", "text/uri-list"}: return
        if names & {"UTF8_STRING", "text/plain", "text/plain;charset=utf-8", "STRING"}: clip.request_text(lambda c, s, *_: s and s.strip() and len(s) <= MAX_TEXT and self.add_text(s))
        elif any(n.startswith("image/") for n in names): clip.request_image(lambda c, p, *_: p and self.add_image(p))

    def on_files(self, clip, sel, *_):
        """Eine einzelne kopierte Bilddatei auch als Bild anbieten, damit Strg + V im Browser klappt.
        Ohne text/uri-list, denn sobald der Browser einen Dateipfad sieht, gibt er das Bild nicht mehr heraus."""
        mode, *uris = (sel.get_data() or b"").decode().split() or [""]
        path = Gio.File.new_for_uri(uris[0]).get_path() if mode == "copy" and len(uris) == 1 else None
        if not path or not GdkPixbuf.Pixbuf.get_file_info(path)[0]: return
        self.path = path; self.offer = {"x-special/gnome-copied-files": sel.get_data(), "UTF8_STRING": path.encode(), "text/plain;charset=utf-8": path.encode(), "image/png": None}
        self.own += 1; Gtk.selection_clear_targets(self.file, Gdk.SELECTION_CLIPBOARD); Gtk.selection_owner_set(self.file, Gdk.SELECTION_CLIPBOARD, 0)
        for t in self.offer: Gtk.selection_add_target(self.file, Gdk.SELECTION_CLIPBOARD, Gdk.Atom.intern(t, False), 0)

    def on_file_wanted(self, _w, sel, *_):
        t = sel.get_target().name()
        if self.offer[t] is None: self.offer[t] = GdkPixbuf.Pixbuf.new_from_file(self.path).apply_embedded_orientation().save_to_bufferv("png", ["compression"], ["1"])[1]
        sel.set(sel.get_target(), 8, self.offer[t])

    def add(self, item):
        self.current = item
        if prefs["history"]: self.items.insert(0, item); self.save()

    def add_text(self, s):
        self.items = [i for i in self.items if i.get("text") != s]; self.add({"kind": "text", "text": s})

    def add_image(self, pixbuf):
        f = f"{DIR}/{time.strftime('%Y-%m-%d %H.%M.%S')}-{time.monotonic_ns() % 1000:03}.png"
        pixbuf.savev(f, "png", ["compression"], ["1"]); self.add({"kind": "image", "file": f, "size": [pixbuf.get_width(), pixbuf.get_height()]})

    def copy_image(self, pixbuf):
        """Neues Bild von Knips: anbieten und merken."""
        self.own += 1; self.clip.set_image(pixbuf); self.add_image(pixbuf)

    def put(self, item):
        self.own += 1; self.current = item
        if item["kind"] == "text": self.clip.set_text(item["text"], -1)
        else: self.clip.set_image(GdkPixbuf.Pixbuf.new_from_file(item["file"]))

    def pick(self, item):
        self.items.remove(item); self.items.insert(0, item); self.save(); self.put(item)

    def keep(self, item):
        """Bild dauerhaft in den Bilder-Ordner legen."""
        d = os.path.join(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES) or GLib.get_home_dir(), "Knips"); os.makedirs(d, exist_ok=True)
        f = os.path.join(d, "Knips " + os.path.basename(item["file"])[:19] + ".png")
        with open(item["file"], "rb") as a, open(f, "wb") as b: b.write(a.read())
        return f
