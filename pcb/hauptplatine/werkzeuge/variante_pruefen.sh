#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Aufruf: var.sh <seed> -> stellt Variante fertig, DRC, druckt Einzelpunkte
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.."
. werkzeuge/umg.sh
export KT_NECKDOWN=true
seed=$1
cp zwischen/vorlage.kicad_pcb dashcam-haupt.kicad_pcb
python3 generator/routing_haupt.py fertigstellen zwischen/variante$seed.ses 2>&1 | grep -v Debug | tail -1
kicad-cli pcb drc --schematic-parity --severity-all --format json -o zwischen/drc_$seed.json dashcam-haupt.kicad_pcb >/dev/null 2>&1
python3 - zwischen/drc_$seed.json $seed <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
n = 0
for u in d['unconnected_items']:
    n += 1
    print('  UNV', ' | '.join(f"{i.get('description','')[:70]} @({i['pos']['x']-50:.2f},{i['pos']['y']-76:.2f})" for i in u.get('items', [])))
for v in d['violations']:
    if v['severity'] == 'error' and v['type'] != 'silk_overlap':
        n += 1
        print('  ERR', v['type'], v.get('description','')[:60], ' | '.join(f"{i.get('description','')[:60]} @({i['pos']['x']-50:.2f},{i['pos']['y']-76:.2f})" for i in v.get('items', [])))
print(f"Variante {sys.argv[2]}: {n} offene Punkte; Parität {len(d.get('schematic_parity', []))}")
PY
