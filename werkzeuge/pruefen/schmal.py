# SPDX-License-Identifier: GPL-3.0-or-later
"""Schmale Abschnitte von Leistungsnetzen und Passmarken-Abstand zum Rand."""
import sys, math, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
OX, OY = 50.0, 76.0
for netz in ("1V0_GMSL", "1V8_GMSL", "5V_SYS", "3V3_M2", "3V3_SYS", "3V3_WLAN"):
    segs = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == netz]
    zonen = [z for z in b.Zones() if z.GetNetname() == netz and not z.GetIsRuleArea()]
    lagen = sorted({b.GetLayerName(ly) for z in zonen for ly in z.GetLayerSet().Seq()})
    sch = collections.defaultdict(float)
    for t in segs:
        w = round(t.GetWidth() / 1e6, 3)
        sch[w] += t.GetLength() / 1e6
    print(f"{netz:9s} Flächen auf {lagen}; Bahnlänge je Breite: " + ", ".join(f"{w} mm: {l:.1f} mm" for w, l in sorted(sch.items())))
kante = b.GetBoardEdgesBoundingBox()
for f in b.GetFootprints():
    if f.GetReference().startswith("FID"):
        p = f.GetPosition()
        pad = list(f.Pads())[0]
        r = pad.GetSize(pcbnew.F_Cu).x / 2e6 if hasattr(pad, "GetSize") else 0
        d = min(p.x - kante.GetLeft(), kante.GetRight() - p.x, p.y - kante.GetTop(), kante.GetBottom() - p.y) / 1e6
        print(f.GetReference(), f"Mitte {p.x/1e6-OX:.2f},{p.y/1e6-OY:.2f}; Kupfer Ø {2*r:.2f}; Kupferrand bis Platinenrand {d - r:.2f} mm")
