#!/bin/bash
# Stellt PowerShell für Tests: Nachbau vor das übergebene Skript setzen und ausführen. Braucht pwsh im Pfad oder in PWSH.
S="${@: -1}"; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; T=$(mktemp --suffix=.ps1); trap 'rm -f "$T"' EXIT
printf '. "%s"\n%s\n' "$(dirname "$(readlink -f "$0")")/nachbau.ps1" "$S" > "$T"
"${PWSH:-pwsh}" -NoProfile -NonInteractive -File "$T"
