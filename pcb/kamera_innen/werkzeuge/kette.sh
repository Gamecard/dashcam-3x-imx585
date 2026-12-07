#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Innenraum-Kameraplatine: Schaltplan -> Platzierung + feste Paare -> Freerouting (N Varianten) -> Flächen -> DRC
set -e
cd "$(dirname "$(readlink -f "$0")")/.."
./bauen.sh >/dev/null 2>&1
. werkzeuge/umg.sh
N=${1:-8}
python3 generator/routing_innen.py vorbereiten ausgabe/dashcam-kamera-innen.net 2>&1 | grep -v Debug | tail -3
echo "== Freerouting ($N Varianten)"
python3 generator/routing_innen.py freerouting $JAR zwischen/dashcam-kamera-innen.dsn zwischen/dashcam-kamera-innen.ses zwischen/umgebung $N 2>&1 | tail -3
cp dashcam-kamera-innen.kicad_pcb zwischen/vorlage.kicad_pcb
for seed in $(head -8 zwischen/kandidaten.txt); do
  cp zwischen/vorlage.kicad_pcb dashcam-kamera-innen.kicad_pcb
  python3 generator/routing_innen.py fertigstellen zwischen/variante$seed.ses 2>&1 | grep -v Debug | tail -1
  kicad-cli pcb drc --schematic-parity --severity-all --format json -o zwischen/drc.json dashcam-kamera-innen.kicad_pcb >/dev/null 2>&1
  n=$(python3 -c "import json;d=json.load(open('zwischen/drc.json'));print(len(d['unconnected_items'])+sum(1 for v in d['violations'] if v['severity']=='error' and v['type']!='silk_overlap'))")
  echo "Variante $seed: $n offene Punkte/Kupferfehler"
  [ "$n" = "0" ] && break
done
kicad-cli pcb drc --schematic-parity --severity-all --format report -o ausgabe/drc-bericht.txt dashcam-kamera-innen.kicad_pcb >/dev/null 2>&1
python3 - zwischen/drc.json <<'PY'
import json, sys, collections
d = json.load(open(sys.argv[1]))
f = collections.Counter(v["type"] for v in d["violations"] if v["severity"] == "error")
w = collections.Counter(v["type"] for v in d["violations"] if v["severity"] == "warning")
print(f"DRC: Fehler {dict(f)}; unverbunden {len(d['unconnected_items'])}; Parität {len(d.get('schematic_parity', []))}; Warnungen {dict(w)}")
PY
