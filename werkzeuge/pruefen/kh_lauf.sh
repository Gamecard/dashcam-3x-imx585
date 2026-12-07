#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# kicad-happy (https://github.com/aklofas/kicad-happy, benutzt in Stand 6b9767e) für eine Platine.
# Aufruf: werkzeuge/pruefen/kh_lauf.sh <kamera|haupt> <platinenordner> <basisname>
#   z. B. werkzeuge/pruefen/kh_lauf.sh haupt pcb/hauptplatine dashcam-haupt   (vorher fertigung.sh: Gerber werden mitgeprüft)
# Ergebnis: simulation/kicad_happy/<name>/<Zeitstempel>/, Übersicht zusammenfassung.txt; Einzelbefunde mit kh_befunde.py.
# Hinweis: Bei unverändertem Schaltplan überschreibt analyze_schematic den letzten Lauf, sonst legt es einen neuen an –
# die schematic.json im neuesten Ordner ist also immer aktuell. Dauer ca. 2 min (Hauptplatine).
W=$(cd "$(dirname "$0")" && pwd); D=$(cd "$W/../.." && pwd)
KH_REPO=${KH_REPO:-$HOME/.cache/kicad-happy}
if [ ! -d "$KH_REPO/skills" ]; then
    git clone -q https://github.com/aklofas/kicad-happy "$KH_REPO" && git -C "$KH_REPO" checkout -q 6b9767e || exit 1
fi
KH=$KH_REPO/skills
N=$1; P=$(cd "$D" && cd "$2" && pwd) || exit 1; B=$3
A=$D/simulation/kicad_happy/$N
mkdir -p "$A"
cd "$(mktemp -d)" || exit 1
nice python3 $KH/kicad/scripts/analyze_schematic.py $P/$B.kicad_sch --analysis-dir $A > $A/log_sch.txt 2>&1
R=$(ls -d $A/20* | sort | tail -1)
echo "Lauf: $R"
nice python3 $KH/kicad/scripts/analyze_pcb.py $P/$B.kicad_pcb --full --schematic $R/schematic.json --analysis-dir $A > $A/log_pcb.txt 2>&1
nice python3 $KH/kicad/scripts/cross_analysis.py --analysis-dir $A > $A/log_cross.txt 2>&1
nice python3 $KH/kicad/scripts/analyze_thermal.py --analysis-dir $A > $A/log_therm.txt 2>&1
nice python3 $KH/emc/scripts/analyze_emc.py --analysis-dir $A > $A/log_emc.txt 2>&1
nice timeout 1500 python3 $KH/spice/scripts/simulate_subcircuits.py --analysis-dir $A --offline > $A/log_spice.txt 2>&1
nice python3 $KH/kicad/scripts/analyze_gerbers.py $P/ausgabe/fertigung/gerber --analysis-dir $A > $A/log_gerb.txt 2>&1
nice python3 $KH/kicad/scripts/summarize_findings.py $A --top 0 > $A/zusammenfassung.txt 2>&1
for f in $A/log_*.txt; do echo "== $(basename $f): $(tail -1 $f | cut -c1-200)"; done
head -40 $A/zusammenfassung.txt
