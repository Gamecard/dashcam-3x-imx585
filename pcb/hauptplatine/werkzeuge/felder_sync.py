# SPDX-License-Identifier: GPL-3.0-or-later
# Aufruf: python3 werkzeuge/felder_sync.py ausgabe/<projekt>.net <projekt>.kicad_pcb  (KiCad-Umgebung aus umg.sh)
"""Felder der Footprints (LCSC, MPN, Hersteller, Bemerkung, Wert) aus der Netzliste in die Platine übernehmen – ohne Layoutänderung."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from netzliste_lesen import lese
import pcbnew
netz, pcb = sys.argv[1], sys.argv[2]
teile, _ = lese(netz)
b = pcbnew.LoadBoard(pcb)
n = 0
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r not in teile:
        continue
    t = teile[r]
    if fp.GetValue() != t['value']:
        fp.SetValue(t['value']); n += 1
    for k, v in t['felder'].items():
        if not fp.HasField(k):
            continue
        if fp.GetFieldText(k) != v:
            fp.SetField(k, v); n += 1
pcbnew.SaveBoard(pcb, b)
print(n, "Felder aktualisiert")
