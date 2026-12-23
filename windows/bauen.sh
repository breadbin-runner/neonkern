#!/bin/bash
# Programm für Windows und Begleittexte bauen: windows/bauen.sh ZIELORDNER. Der Inhalt kommt auf den Bereich NEONKERN des Sticks.
# Braucht mono-mcs, binutils-mingw-w64-x86-64, imagemagick, git
set -e
Z=$(readlink -m "${1:?ordner}"); H=$(dirname "$(readlink -f "$0")"); V=$(cat "$H/../VERSION"); F=${V%%-*}.0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p "$Z"
convert "$H/neonkern.png" -define icon:auto-resize=256,64,48,32,16 "$T/neonkern.ico"
cat > "$T/app.rc" <<S
1 24 "$H/app.manifest"
1 ICON "$T/neonkern.ico"
1 VERSIONINFO
FILEVERSION ${F//./,}
PRODUCTVERSION ${F//./,}
{ BLOCK "StringFileInfo" { BLOCK "040704b0" { VALUE "FileDescription", "Neonkern" VALUE "ProductName", "Neonkern" VALUE "FileVersion", "$V" VALUE "ProductVersion", "$V" VALUE "LegalCopyright", "Breadbin Runner, GPL-2.0-or-later" } } BLOCK "VarFileInfo" { VALUE "Translation", 0x407, 1200 } }
S
x86_64-w64-mingw32-windres --preprocessor=cat "$T/app.rc" -O res -o "$T/app.res"
# Gegen die Schnittstelle von .NET Framework 4.5 bauen, die jedes Windows ab 10 mitbringt. Mono kennt mehr,
# und ein Aufruf, den es unter Windows nicht gibt, fiele erst dort auf.
N=${NET45:-$H/../arbeit/net45}; [ -e "$N/v4.5/mscorlib.dll" ] || { git init -q "$N"; git -C "$N" sparse-checkout set v4.5; git -C "$N" fetch -q --depth 1 --filter=blob:none https://github.com/mono/reference-assemblies 02349172cfa5732cdf2c6c5aa5d1dd2315213b70; git -C "$N" checkout -q FETCH_HEAD; }
N=$N/v4.5; mcs -nostdlib -noconfig -optimize -target:winexe -win32res:"$T/app.res" -r:"$N/mscorlib.dll" -r:"$N/System.dll" -r:"$N/System.Core.dll" -r:"$N/System.Windows.Forms.dll" -r:"$N/System.Drawing.dll" -out:"$Z/Neonkern.exe" "$H/Neonkern.cs"
for f in LIESMICH README; do sed "s/@V@/$V/; s/\$/\r/" "$H/$f.txt" > "$Z/$f.txt"; done; sed -i '1s/^/\xEF\xBB\xBF/' "$Z/LIESMICH.txt"
printf '[autorun]\r\nlabel=NEONKERN\r\nicon=Neonkern.exe\r\n' > "$Z/autorun.inf"
