"""Neue Versionen in GitHub-Releases finden, laden und prüfen. Gilt für C64 Command und für Neonkern selbst."""
import glob, hashlib, json, os, re, subprocess, tempfile, urllib.error, urllib.request

SOURCES = {  # Projekt auf GitHub, Dateiname des Pakets, Name des Pakets
    "c64": ("breadbin-runner/cyberpunk-c64-command-modern", r"Cyberpunk-C64-Command-Modern-[\w.-]+-Linux-x64\.deb", "cyberpunk-c64-command"),
    "neonkern": ("breadbin-runner/neonkern", r"neonkern_[\w.~-]+_all\.deb", "neonkern")}
AGENT = {"User-Agent": "Neonkern", "Accept": "application/vnd.github+json"}


def parse(v):
    """Version als vergleichbares Tupel. Eine Beta zählt weniger als die fertige Version."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)(?:\.(\d+))?(?:[-~]beta\.(\d+))?", v or "")
    return m and (int(m[1]), int(m[2]), int(m[3] or 0), int(m[4]) if m[4] else 10**6)


def pretty(v):
    m = parse(v)
    if not m: return v
    return f"{m[0]}.{m[1]}" + (f".{m[2]}" if m[2] else "") + (f" Beta {m[3]}" if m[3] < 10**6 else "")


def installed(key):
    """Installierte Version ohne Paketstand, zum Beispiel 4.0.0-beta.1, oder leer."""
    r = subprocess.run(["dpkg-query", "-W", "-f", "${db:Status-Abbrev}${Version}", SOURCES[key][2]], capture_output=True, text=True).stdout
    return r[3:].rsplit("-", 1)[0].replace("~", "-") if r.startswith("ii") else ""


def releases(key):
    """Veröffentlichte Versionen mit Linux-Paket, neueste zuerst. Ohne Netz: OSError."""
    repo, name, _ = SOURCES[key]
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/releases?per_page=50", headers=AGENT), timeout=15) as r: data = json.loads(r.read(4 << 20))
    except urllib.error.HTTPError as e:
        if e.code == 404: return []
        raise
    found = []
    for r in data:
        v = (r.get("tag_name") or "").removeprefix("v")
        if r.get("draft") or not r.get("published_at") or not parse(v): continue
        for a in r.get("assets", []):
            url = f"https://github.com/{repo}/releases/download/{r['tag_name']}/{a['name']}"
            if re.fullmatch(name, a["name"]) and a.get("state") == "uploaded" and a.get("browser_download_url") == url:
                found.append({"version": v, "url": url, "size": a["size"], "sha256": (a.get("digest") or "").removeprefix("sha256:"), "date": r["published_at"][:10]}); break
    return sorted(found, key=lambda x: parse(x["version"]), reverse=True)


def newer(key):
    """Neueste Version, wenn sie neuer ist als die installierte. Betas nur, wenn schon eine Beta läuft."""
    now = parse(installed(key))
    if not now: return None
    return next((r for r in releases(key) if parse(r["version"]) > now and (parse(r["version"])[3] == 10**6 or now[3] < 10**6)), None)


def deb_info(path):
    """Name, Version, Beschreibung und Größe eines Pakets oder None."""
    r = subprocess.run(["dpkg-deb", "-f", path, "Package", "Version", "Architecture", "Installed-Size", "Description"], capture_output=True, text=True)
    f = dict(re.findall(r"^([A-Z][\w-]+): (.*)$", r.stdout, re.M))
    return {**f, "path": path, "size": os.path.getsize(path)} if r.returncode == 0 and "Package" in f else None


def local(key):
    """Passende Pakete auf USB-Sticks und im Download-Ordner."""
    name = SOURCES[key][2]; found = []
    places = [f"/media/{os.environ.get('USER', '')}/*/", os.path.expanduser("~/Downloads/")]
    for f in sorted({f for p in places for f in glob.glob(p + "*.deb")}):
        d = deb_info(f)
        if d and d["Package"] == name: found.append({"version": d["Version"].rsplit("-", 1)[0].replace("~", "-"), "path": f, "size": d["size"], "usb": f.startswith("/media/")})
    return sorted(found, key=lambda x: parse(x["version"]) or (0,), reverse=True)


def sha(path):
    with open(path, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()


def download(r, progress):
    """Paket laden und prüfen. progress(anteil) meldet den Fortschritt. Gibt den Pfad zurück."""
    d = tempfile.mkdtemp(prefix="neonkern-", dir="/var/tmp"); path = os.path.join(d, r["url"].rsplit("/", 1)[1]); done = 0
    try:
        with urllib.request.urlopen(urllib.request.Request(r["url"], headers={"User-Agent": "Neonkern"}), timeout=30) as q, open(path, "wb") as f:
            while b := q.read(1 << 18):
                f.write(b); done += len(b); progress(min(done / r["size"], 1))
        if done != r["size"] or (r["sha256"] and sha(path) != r["sha256"]): raise OSError("Die Datei kam beschädigt an.")
        return path
    except BaseException:
        discard(path); raise


def discard(path):
    """Geladenes Paket wieder löschen. Eigene Dateien des Benutzers bleiben liegen."""
    d = os.path.dirname(path)
    if d.startswith("/var/tmp/neonkern-"):
        for f in glob.glob(d + "/*"): os.remove(f)
        os.rmdir(d)
