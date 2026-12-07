#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# =============================================================================
#  Dashcam – Innenraum-Kameraplatine: Fertigungsdaten aus der verlegten Platine (Entwurf 1, 07.12.2026)
#  Ablauf gesamt:  ./bauen.sh (Schaltplan) -> werkzeuge/kette.sh 8 (Platzierung + Routing) -> ./fertigung.sh
#  Prüft zuerst die DRC (0 Fehler, 0 unverbunden, Schaltplan-Parität), dann Gerber/Bohrdaten (ZIP), JLC-BOM/CPL,
#  Schaltplan- und Lagen-PDF, 3D-Bilder. Ausgabe: ausgabe/fertigung/
# =============================================================================
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$(readlink -f "$0")")"
. werkzeuge/umg.sh
cd "$(dirname "$(readlink -f "$0")")"
P=dashcam-kamera-innen; A=ausgabe/fertigung; Z=zwischen
mkdir -p "$A" "$Z"
schritt() { echo; echo "== $*"; }

schritt "1/5 DRC"
kicad-cli pcb drc --schematic-parity --severity-all --format json -o "$Z/drc.json" "$P.kicad_pcb" >/dev/null 2>&1
kicad-cli pcb drc --schematic-parity --severity-all --format report -o "$A/drc-bericht.txt" "$P.kicad_pcb" >/dev/null 2>&1
python3 - "$Z/drc.json" <<'PY'
import json, sys, collections
d = json.load(open(sys.argv[1]))
fehler = [v for v in d["violations"] if v["severity"] == "error"]
warn = collections.Counter(v["type"] for v in d["violations"] if v["severity"] == "warning")
unv, par = len(d["unconnected_items"]), len(d.get("schematic_parity", []))
print(f"DRC: {len(fehler)} Fehler, {unv} unverbunden, {par} Paritätsabweichungen; Warnungen: {dict(warn)}")
# lib_footprint_mismatch: gewollt – an Nachbarn stoßende Druckstriche kleiner R/C sind entfernt (layout_kamera.py)
if fehler or unv or par:
    sys.exit("DRC nicht sauber – keine Fertigungsdaten.")
PY

schritt "2/5 Gerber + Bohrdaten (JLCPCB, 4 Lagen)"
rm -rf "$A/gerber" && mkdir -p "$A/gerber"
kicad-cli pcb export gerbers -o "$A/gerber/" \
  --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
  --no-x2 --no-netlist --subtract-soldermask --check-zones "$P.kicad_pcb" >/dev/null
kicad-cli pcb export drill -o "$A/gerber/" --format excellon --drill-origin absolute \
  --excellon-units mm --excellon-zeros-format decimal --excellon-oval-format alternate \
  --excellon-separate-th "$P.kicad_pcb" >/dev/null
python3 - "$A/gerber" "$A/${P}_gerber_jlcpcb.zip" <<'PY'
import sys, zipfile, pathlib
src, dst = pathlib.Path(sys.argv[1]), sys.argv[2]
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(src.iterdir()):
        z.write(f, f.name)
print("Gerber-ZIP:", dst, "(", len(list(src.iterdir())), "Dateien )")
PY

schritt "3/5 JLCPCB-Stückliste und Bestückungspositionen"
python3 generator/fertigung_innen.py jlc "$P.kicad_pcb" "$A" 2>&1 | grep -v "Debug: Adding"
python3 generator/fertigung_innen.py selbst "$A" 2>&1 | grep -v "Debug: Adding"

schritt "4/5 PDFs"
kicad-cli sch export pdf -o "$A/schaltplan.pdf" "$P.kicad_sch" >/dev/null
kicad-cli pcb export pdf -o "$A/platine_lagen.pdf" --mode-multipage \
  --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Silkscreen,F.Fab --common-layers Edge.Cuts \
  --include-border-title "$P.kicad_pcb" >/dev/null 2>&1 || true

schritt "5/5 3D-Bilder"
kicad-cli pcb render --side top --quality high --width 2600 --height 1300 --background opaque \
  -o "$A/render_oben.png" "$P.kicad_pcb" >/dev/null 2>&1 || true
kicad-cli pcb render --side bottom --quality high --width 2600 --height 1300 --background opaque \
  -o "$A/render_unten.png" "$P.kicad_pcb" >/dev/null 2>&1 || true
kicad-cli pcb render --side top --quality high --width 2000 --height 1500 --background opaque \
  --rotate '-40,0,20' --perspective -o "$A/render_schraeg.png" "$P.kicad_pcb" >/dev/null 2>&1 || true
chown -R pro:pro ausgabe 2>/dev/null || true
echo; echo "== FERTIG. Ausgaben in $A:"; ls -1 "$A"
