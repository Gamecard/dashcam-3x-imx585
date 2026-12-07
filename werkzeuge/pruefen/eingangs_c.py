# SPDX-License-Identifier: GPL-3.0-or-later
"""Abstand VIN-Pin -> nächstes Kondensator-Pad am selben Netz (Mitte zu Mitte) für alle Schaltregler einer Platine.
Aufruf: python3 eingangs_c.py board REF=VIN-Pins ..., Hauptplatine 5b: U6=3 U7=4 U8=4 U31=4 U32=4 U4=4,5,6,21,22,23 U37=3,4"""
import sys, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
regler = dict(a.split("=") for a in sys.argv[2:])   # REF=VIN-Pinnummern (Komma)
fps = {f.GetReference(): f for f in b.GetFootprints()}
caps = [p for f in b.GetFootprints() if f.GetReference().startswith("C") for p in f.Pads()]
for ref, pins in regler.items():
    f = fps.get(ref)
    if not f:
        print(ref, "fehlt"); continue
    for pn in pins.split(","):
        pad = [p for p in f.Pads() if p.GetNumber() == pn][0]
        net = pad.GetNetname()
        best = None
        for cp in caps:
            if cp.GetNetname() != net:
                continue
            fp = cp.GetParentFootprint()
            # nur Kondensatoren, deren anderes Pad an GND liegt
            if not any(q.GetNetname() == "GND" for q in fp.Pads()):
                continue
            pa, pb = pad.GetPosition(), cp.GetPosition()
            d = math.hypot(pa.x - pb.x, pa.y - pb.y) / 1e6
            if best is None or d < best[0]:
                best = (d, fp.GetReference(), fp.GetValue())
        print(f"{ref:5s} Pin {pn:3s} {net:12s} nächster C: {best[1]:5s} {best[2]:6s} Mitte-Mitte {best[0]:.1f} mm" if best else f"{ref} {pn} {net} kein C")
