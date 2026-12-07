# SPDX-License-Identifier: GPL-3.0-or-later
"""Bahnlänge je Lage und Vias für Netze. Aufruf: netze_laenge.py board NETZ1 NETZ2 ..."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
for n in sys.argv[2:]:
    L = {}
    v = 0
    for t in b.GetTracks():
        if t.GetNetname() != n:
            continue
        if t.GetClass() == "PCB_VIA":
            v += 1
        else:
            ly = b.GetLayerName(t.GetLayer())
            L[ly] = L.get(ly, 0) + pcbnew.ToMM(t.GetLength())
    print(f"{n:12s} Vias {v}  " + "  ".join(f"{k} {x:.1f} mm" for k, x in sorted(L.items())) + f"  gesamt {sum(L.values()):.1f} mm")
