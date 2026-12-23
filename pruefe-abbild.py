#!/usr/bin/python3
"""pruefe-abbild.py ABBILD.iso [BILDORDNER] : startet den Stick im virtuellen PC, mit UEFI und mit altem BIOS, und wartet, bis der Schreibtisch steht.
Braucht qemu-system-x86 und ovmf. Mit KVM dauert es wenige Minuten, ohne KVM deutlich länger."""
import json, os, shutil, socket, subprocess, sys, tempfile, time

iso, bilder = os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else ""


def bildschirm(sock, datei):
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(sock); f = s.makefile("rw"); f.readline()
        for c in ({"execute": "qmp_capabilities"}, {"execute": "screendump", "arguments": {"filename": datei}}):
            f.write(json.dumps(c) + "\n"); f.flush()
            while not {"return", "error"} & json.loads(f.readline()).keys(): pass
    d = open(datei, "rb").read(); kopf = d.split(b"\n", 3); w, h = map(int, kopf[1].split())
    return w, h, kopf[3]


def schreibtisch(w, h, d):
    """Die helle Linie über der Leiste läuft quer über den ganzen Bildschirm, 40 Punkte über dem unteren Rand."""
    return any(sum(d[(y * w + x) * 3 + 1] > 180 for x in range(0, w, 8)) > w // 8 * .8 for y in range(h - 44, h - 36))


for art in ("uefi", "bios"):
    with tempfile.TemporaryDirectory() as t:
        efi = ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd", "-drive", f"if=pflash,format=raw,file={shutil.copy('/usr/share/OVMF/OVMF_VARS_4M.fd', t)}"] if art == "uefi" else []
        p = subprocess.Popen(["qemu-system-x86_64", "-machine", "q35", *(["-accel", "kvm", "-cpu", "host"] if os.access("/dev/kvm", os.W_OK) else ["-cpu", "max"]), "-smp", "2", "-m", "2048", *efi, "-display", "none", "-vga", "std", "-snapshot",
                              "-device", "qemu-xhci", "-drive", f"if=none,id=s,format=raw,file={iso}", "-device", "usb-storage,drive=s,removable=on,bootindex=1", "-qmp", f"unix:{t}/qmp,server,nowait"])
        try:
            ende = time.time() + (300 if os.access("/dev/kvm", os.W_OK) else 1500); fertig = False
            while not fertig and time.time() < ende and p.poll() is None: time.sleep(5); fertig = schreibtisch(*bildschirm(f"{t}/qmp", f"{t}/bild.ppm"))
            if bilder: shutil.copy(f"{t}/bild.ppm", f"{bilder}/{art}.ppm")
            assert fertig, f"{art}: kein Schreibtisch"
            print(f"{art}: Schreibtisch da nach {time.time() - ende + (300 if os.access('/dev/kvm', os.W_OK) else 1500):.0f} s", flush=True)
        finally: p.kill(); p.wait()
