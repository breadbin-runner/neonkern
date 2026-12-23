#!/usr/bin/python3
"""Sucht Texte ohne englische Übersetzung in den Programmen von Neonkern. Aufruf: pruefe-texte.py [liste]"""
import ast, os, re, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlay/usr/lib/neonkern")
sys.path.insert(0, H); sys.dont_write_bytecode = True
from texte import EN, GLEICH
SHOW = {"T", "label", "text_button", "icon_button", "choice", "titlebar", "notify", "terminal", "Glitch", "say", "error", "show_tip", "step", "pick_file", "RuntimeError", "flash", "CutButton", "row", "set_text", "show_icon"}
seen, missing = set(), []
for f in ("nk.py", "shell.py", "settings.py", "installer.py", "install-backend", "knips.py", "c64.py", "paket.py", "live.py", "verlauf.py", "quelle.py", "check.py"):
    tree = ast.parse(open(f"{H}/{f}").read())
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    joined = {id(v) for n in ast.walk(tree) if isinstance(n, ast.JoinedStr) for v in n.values}
    for n in ast.walk(tree):
        if not isinstance(n, ast.Constant) or not isinstance(n.value, str) or id(n) in docs or id(n) in joined: continue
        s = n.value
        # Deutsche Sätze und Beschriftungen erkennen: Großbuchstabe am Anfang oder Umlaut, kein Fachkürzel
        if s in EN or s in GLEICH: seen.add(s); continue
        if re.search(r"[äöüßÄÖÜ„]", s) or re.fullmatch(r"[A-ZÄÖÜ]{4,}( [A-ZÄÖÜ0-9]+)*", s) or re.match(r"[A-Z][a-zäöüß]+( |$|\.|:)", s) or re.search(r"[a-zäöüß]{3,} [a-zäöüßA-Z]{2,}", s) and not re.search(r"[/=<{]|--|\\", s): missing.append((f, n.lineno, s))
for m in missing: print(*m, sep="  ")
print(len(seen), "übersetzt,", len(missing), "offen,", len(set(EN) - seen), "unbenutzt:", sorted(set(EN) - seen)[:12])
sys.exit(bool(missing))
