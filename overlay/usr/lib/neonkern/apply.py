#!/usr/bin/python3
"""Überträgt Akzentfarbe und Einstellungen auf GTK, Openbox, Symbole, Meldungen, Leuchten und Bildschirm.

apply.py session   beim Anmelden: alles schreiben, Tastatur/Bildschirm/Energie setzen
apply.py theme     nur Farben neu schreiben
apply.py system    beim Bau des Abbilds: Grundthema nach /usr/share schreiben
"""
import re, sys, time
from nk import *

HOME = GLib.get_home_dir()
SYMBOLS = {
    "places": {"folder": "folder", "folder-open": "folder-open", "inode-directory": "folder", "user-home": "house", "go-home": "house", "user-desktop": "monitor", "user-trash": "trash-2", "user-trash-full": "trash-2",
               "folder-documents": "file-text", "folder-download": "folder-down", "folder-music": "music", "folder-pictures": "image", "folder-videos": "film", "folder-publicshare": "folder-heart",
               "folder-templates": "file", "network-workgroup": "server", "network-server": "server", "folder-remote": "server", "folder-recent": "clock", "document-open-recent": "clock"},
    "devices": {"drive-harddisk": "hard-drive", "drive-harddisk-usb": "usb", "drive-removable-media": "usb", "media-removable": "usb", "drive-optical": "disc", "media-optical": "disc", "computer": "monitor",
                "printer": "printer", "scanner": "scan", "camera-photo": "camera", "phone": "smartphone", "audio-card": "speaker", "audio-headphones": "headphones", "media-flash": "usb"},
    "mimetypes": {"text-x-generic": "file-text", "text-plain": "file-text", "image-x-generic": "file-image", "audio-x-generic": "file-music", "video-x-generic": "file-video", "application-pdf": "file-text",
                  "package-x-generic": "file-archive", "application-x-executable": "file-cog", "text-x-script": "file-code", "x-office-document": "file-text", "x-office-spreadsheet": "table-2",
                  "text-html": "file-code", "application-x-cd-image": "disc", "font-x-generic": "file-type", "unknown": "file", "application-octet-stream": "file"},
    "apps": {"org.gnome.Epiphany": "globe", "org.xfce.thunar": "folder", "system-file-manager": "folder", "abiword": "file-text", "gnumeric": "table-2", "org.gnumeric.gnumeric": "table-2", "org.xfce.mousepad": "file-type",
             "galculator": "calculator", "mpv": "play", "org.xfce.ristretto": "image", "org.gnome.Evince": "file", "org.xfce.screenshooter": "camera", "org.gnome.SimpleScan": "scan", "blueman": "bluetooth",
             "org.gnome.DiskUtility": "hard-drive", "xarchiver": "archive", "org.xfce.taskmanager": "activity", "org.xfce.terminal": "terminal", "utilities-terminal": "terminal", "neonkern": "settings", "neonkern-check": "stethoscope", "neonkern-install": "download"},
}


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(content)


def colors(): return f"@define-color nk_accent {prefs.color};\n@define-color nk_hot {prefs.hot};\n"


def icons(base):
    dirs = []
    for ctx, table in SYMBOLS.items():
        dirs.append(ctx)
        for name, src in table.items():
            svg = open(f"{ICONS}/{src}.svg").read()
            svg = svg.replace('fill="none"', f'fill="{prefs.color}" fill-opacity=".14"', 1).replace("currentColor", prefs.color).replace('stroke-width="2"', 'stroke-width="1.6"')
            write(f"{base}/scalable/{ctx}/{name}.svg", svg)
    head = "[Icon Theme]\nName=Neonkern\nComment=Lucide-Symbole in Neon\nInherits=Adwaita,hicolor\nDirectories=" + ",".join(f"scalable/{d}" for d in dirs) + "\n"
    ctxname = {"places": "Places", "devices": "Devices", "mimetypes": "MimeTypes", "apps": "Applications"}
    write(f"{base}/index.theme", head + "".join(f"\n[scalable/{d}]\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable\nContext={ctxname[d]}\n" for d in dirs))


def openbox_theme(base):
    a = prefs.color
    write(f"{base}/openbox-3/themerc", f"""border.width: 1
padding.width: 8
padding.height: 6
window.client.padding.width: 0
window.handle.width: 0
menu.border.width: 1
menu.overlap.x: 0
osd.border.width: 1
window.active.border.color: {a}
window.inactive.border.color: #3A2C5C
window.active.title.separator.color: {a}
window.inactive.title.separator.color: #3A2C5C
window.*.title.bg: Flat Solid
window.active.title.bg.color: {RAISED}
window.inactive.title.bg.color: {INK}
window.*.label.bg: Parentrelative
window.active.label.text.color: {a}
window.inactive.label.text.color: {DIM}
window.label.text.justify: left
window.*.button.*.bg: Parentrelative
window.active.button.*.image.color: {a}
window.inactive.button.*.image.color: {DIM}
window.active.button.hover.image.color: {prefs.hot}
window.active.button.pressed.image.color: {TEXT}
window.active.button.disabled.image.color: #3A2C5C
menu.border.color: {a}
menu.title.bg: Flat Solid
menu.title.bg.color: {RAISED}
menu.title.text.color: {a}
menu.items.bg: Flat Solid
menu.items.bg.color: {INK}
menu.items.text.color: {TEXT}
menu.items.disabled.text.color: {DIM}
menu.items.active.bg: Flat Solid
menu.items.active.bg.color: {a}
menu.items.active.text.color: {INK}
menu.separator.color: #3A2C5C
osd.border.color: {a}
osd.bg: Flat Solid
osd.bg.color: {INK}
osd.label.bg: Parentrelative
osd.active.label.text.color: {a}
osd.inactive.label.text.color: {DIM}
osd.hilight.bg: Flat Solid
osd.hilight.bg.color: {a}
osd.unhilight.bg: Flat Solid
osd.unhilight.bg.color: {RAISED}
""")
    X = {"close": "c3 e7 7e 3c 3c 7e e7 c3", "max": "ff ff 81 81 81 81 81 ff", "max_toggled": "fc 84 bf a1 e1 21 21 3f", "iconify": "00 00 00 00 00 00 ff ff"}
    for n, rows in X.items():
        write(f"{base}/openbox-3/{n}.xbm", f"#define {n}_width 8\n#define {n}_height 8\nstatic unsigned char {n}_bits[] = {{ {', '.join('0x' + r for r in rows.split())} }};\n")


def user_theme():
    c = GLib.get_user_config_dir()
    write(f"{c}/gtk-3.0/gtk.css", "/* von Neonkern erzeugt */\n" + colors())
    dark = {"window": INK, "view": "#120B22", "headerbar": RAISED, "sidebar": "#120B22", "secondary_sidebar": "#120B22", "card": RAISED, "dialog": INK, "popover": RAISED, "thumbnail": RAISED, "overview": INK}
    write(f"{c}/gtk-4.0/gtk.css", "/* von Neonkern erzeugt */\n" + "".join(f"@define-color {k}_bg_color {v};\n@define-color {k}_fg_color {TEXT};\n" for k, v in dark.items())
          + f"@define-color accent_bg_color {prefs.color};\n@define-color accent_fg_color {INK};\n@define-color accent_color {prefs.color};\n"
          + f'headerbar {{ border-bottom: 1px solid {prefs.color}; }}\nbutton, entry, .card, popover > contents {{ border-radius: 0; }}\n* {{ font-family: "Inter"; }}\n')
    icons(os.path.join(GLib.get_user_data_dir(), "icons/Neonkern"))
    openbox_theme(f"{HOME}/.themes/Neonkern")
    write(f"{c}/neonkern-picom.conf", f"""backend = "xrender"; vsync = false; fading = false; detect-client-opacity = true;
shadow = true; shadow-radius = 14; shadow-offset-x = -14; shadow-offset-y = -14; shadow-opacity = 0.5; shadow-color = "{prefs.color}";
shadow-exclude = [ "class_g = 'neonkern'", "class_g = 'Neonkern'", "_GTK_FRAME_EXTENTS@:c", "window_type = 'dock'", "window_type = 'desktop'", "window_type = 'menu'", "window_type = 'dropdown_menu'", "window_type = 'popup_menu'", "window_type = 'tooltip'", "window_type = 'dnd'" ];
""")
    write(f"{c}/dunst/dunstrc", f"""[global]
origin = top-right
offset = 24x24
width = 340
frame_width = 2
frame_color = "{prefs.color}"
font = Inter 10
padding = 14
horizontal_padding = 16
gap_size = 8
corner_radius = 0
icon_theme = Neonkern, Adwaita
enable_recursive_icon_lookup = true
format = "<b>%s</b>\\n%b"
[urgency_low]
background = "{INK}"
foreground = "{DIM}"
[urgency_normal]
background = "{INK}"
foreground = "{TEXT}"
timeout = 6
[urgency_critical]
background = "{INK}"
foreground = "{TEXT}"
frame_color = "{prefs.hot}"
""")


def glow_wanted():
    if prefs["glow"] is not None: return prefs["glow"]
    kb = int(re.search(r"MemTotal:\s+(\d+)", open("/proc/meminfo").read())[1])
    return kb > 1_800_000 and (os.cpu_count() or 1) > 1  # auf sehr schwachen PCs lieber flüssig als leuchtend


def screens():
    """{Ausgang: (aktuelle Auflösung oder None, [Auflösungen], primär)}"""
    r, name = {}, None
    for l in out("xrandr", "--query").splitlines():
        m = re.match(r"(\S+) connected( primary)?", l)
        if m: name = m[1]; r[name] = [None, [], bool(m[2])]
        elif re.match(r"\S", l): name = None
        elif name and (m := re.match(r"\s+(\d+x\d+)i?\s+(.*)", l)):
            if m[1] not in r[name][1]: r[name][1].append(m[1])
            if "*" in m[2]: r[name][0] = m[1]
    return r


def display():
    found = screens(); names = sorted(found, key=lambda n: not found[n][2]); cmd = ["xrandr"]
    saved = {n: r for n, r in prefs["outputs"].items() if n in found and r in found[n][1]}
    if not saved and len(names) < 2: return
    for i, n in enumerate(names):
        cmd += ["--output", n]
        if i and prefs["layout"] == "single": cmd += ["--off"]; continue
        cmd += ["--mode", saved[n]] if n in saved else ["--auto"]
        if i: cmd += ["--same-as" if prefs["layout"] == "mirror" else "--right-of", names[0]]
        else: cmd += ["--primary"]
    subprocess.run(cmd, check=False)


def session_settings():
    if prefs["keyboard"]: subprocess.run(["setxkbmap", prefs["keyboard"]], check=False)
    s = prefs["blank"] * 60
    subprocess.run(["xset", "s", str(s), str(s)], check=False)
    subprocess.run(["xset", *(["dpms", str(s), str(s), str(s)] if s else ["-dpms"])], check=False)


def browser():
    """Der Browser liest eigenes JavaScript nur aus dem Benutzerordner."""
    js = os.path.join(GLib.get_user_data_dir(), "epiphany/user-javascript.js")
    if not os.path.lexists(js): os.makedirs(os.path.dirname(js), exist_ok=True); os.symlink("/usr/share/neonkern/einfuegen.js", js)


def night_kelvin():
    """Farbtemperatur für jetzt. Abends ab 20 Uhr weich wärmer, morgens bis 7 Uhr wieder normal."""
    t = time.localtime(); m = t.tm_hour * 60 + t.tm_min
    f = {"off": 0, "on": 1}.get(prefs["night"])
    if f is None: f = min((m - 1200) / 30, 1) if m >= 1200 else 1 if m < 390 else max((420 - m) / 30, 0)
    return round(6500 - f * (6500 - {1: 5000, 2: 4200, 3: 3400}[prefs["warmth"]]))


def night(k): subprocess.run(["xsct", str(k) if k < 6500 else "0"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def restart_picom():
    subprocess.run(["pkill", "-x", "picom"], check=False)
    if glow_wanted(): run("picom", "--config", os.path.join(GLib.get_user_config_dir(), "neonkern-picom.conf"), stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "theme"
    if mode == "system":
        icons("/usr/share/icons/Neonkern"); openbox_theme("/usr/share/themes/Neonkern")
    elif mode == "session":
        user_theme(); browser(); display(); session_settings(); restart_picom()
    else:
        user_theme(); restart_picom()
        subprocess.run(["pkill", "-x", "dunst"], check=False)
        subprocess.run(["openbox", "--reconfigure"], check=False)
