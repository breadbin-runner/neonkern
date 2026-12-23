"""firmware.py PROGRAMM.exe STICK.iso : prüft den einmaligen Start gegen einen Ordner statt der Firmware (Testfassung, mcs -d:TEST)"""
import os, struct, subprocess, sys, tempfile
exe, iso = sys.argv[1:]

def lauf(eintraege, folge):
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as stick:
        for nr, name in eintraege.items(): open(f"{d}/Boot{nr:04X}", "wb").write(struct.pack("<IH", 1, 4) + (name + "\0").encode("utf-16le") + b"\x7f\xff\4\0")
        if folge: open(f"{d}/BootOrder", "wb").write(struct.pack(f"<{len(folge)}H", *folge))
        vorher = {f: open(f"{d}/{f}", "rb").read() for f in os.listdir(d)}
        subprocess.run(["mono", exe, "start"], env={**os.environ, "NEONKERN_FIRMWARE": d, "NEONKERN_MBR": iso, "NEONKERN_STICK": stick + "/"}, check=True)
        nachher = {f: open(f"{d}/{f}", "rb").read() for f in os.listdir(d)}
        return vorher, nachher, struct.unpack("<H", nachher["BootNext"])[0]

eigen = "Neonkern-Stick".encode("utf-16le")
wie_lenovo = {1: "EFI PXE 0 for IPv4", 3: "Windows Boot Manager", 4: "ubuntu", 0x2001: "EFI USB Device", 0x2002: "EFI DVD/CDROM"}
folge = [4, 3, 0x2001, 0x2002]
v, n, start = lauf(wie_lenovo, folge)
assert start == 0 and eigen in n["Boot0000"], "erste freie Nummer"
assert n["BootOrder"] == struct.pack("<5H", *folge, 0), "eigener Eintrag ganz hinten, sonst unverändert"
assert all(n[k] == v[k] for k in v if k != "BootOrder"), "fremde Einträge unberührt"

v, n, start = lauf({**wie_lenovo, 5: "Neonkern-Stick"}, [5, *folge])
assert start == 0 and "Boot0005" not in n and n["BootOrder"] == struct.pack("<5H", *folge, 0), "Rest vom letzten Mal verschwindet"

v, n, start = lauf({0: "UiApp", 1: "Windows Boot Manager", 2: ""}, [1, 0])
assert start == 3 and n["BootOrder"] == struct.pack("<3H", 1, 0, 3), "nicht lesbarer Eintrag gilt als belegt"
v, n, start = lauf({}, [])
assert start == 0 and "BootOrder" not in n, "ohne Reihenfolge keine anlegen"
print("alles richtig")
