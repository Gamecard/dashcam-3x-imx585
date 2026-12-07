# SPDX-License-Identifier: GPL-3.0-or-later
"""GND-Flächeninseln: Union-Find über gefüllte Teilflächen aller Lagen, verbunden durch Vias, Pads (THT/SMD) und Bahnen.
Gibt alle Gruppen außer der größten mit Lage, Lage-Mittelpunkt (Layout-Koordinaten) und Fläche aus.
Aufruf: python3 gnd_inseln.py board.kicad_pcb ox oy"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); ox, oy = float(sys.argv[2]), float(sys.argv[3])
mm = pcbnew.ToMM
netz = "GND"
teile = []   # (lage, outline-index-poly)
for z in b.Zones():
    if z.GetNetname() != netz or z.GetIsRuleArea():
        continue
    for ly in z.GetLayerSet().Seq():
        ps = z.GetFilledPolysList(ly)
        for i in range(ps.OutlineCount()):
            sp = pcbnew.SHAPE_POLY_SET(); sp.AddOutline(ps.Outline(i))
            for h in range(ps.HoleCount(i)):
                sp.AddHole(ps.Hole(i, h))
            teile.append((ly, sp))
eltern = list(range(len(teile)))
def f(i):
    while eltern[i] != i:
        eltern[i] = eltern[eltern[i]]; i = eltern[i]
    return i
def u(a, c):
    ra, rc = f(a), f(c)
    if ra != rc: eltern[ra] = rc
def treffer(pt, lagen):
    return [k for k, (ly, sp) in enumerate(teile) if ly in lagen and sp.Contains(pt)]
cu = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
for t in b.GetTracks():
    if t.GetNetname() != netz:
        continue
    if t.GetClass() == "PCB_VIA":
        ks = treffer(pcbnew.VECTOR2I(t.GetPosition()), cu)
        for k in ks[1:]: u(ks[0], k)
    else:
        ka = treffer(pcbnew.VECTOR2I(t.GetStart()), [t.GetLayer()]); kb = treffer(pcbnew.VECTOR2I(t.GetEnd()), [t.GetLayer()])
        ks = ka + kb
        for k in ks[1:]: u(ks[0], k)
for p in b.GetPads():
    if p.GetNetname() != netz:
        continue
    lagen = [ly for ly in cu if p.IsOnLayer(ly)]
    ks = treffer(pcbnew.VECTOR2I(p.GetPosition()), lagen)
    for k in ks[1:]: u(ks[0], k)
gruppen = {}
for k in range(len(teile)):
    gruppen.setdefault(f(k), []).append(k)
haupt = max(gruppen.values(), key=lambda g: sum(teile[k][1].Area() for k in g))
for g in gruppen.values():
    if g is haupt:
        continue
    for k in g:
        ly, sp = teile[k]
        bb = sp.BBox()
        print(f"Insel {b.GetLayerName(ly)}: Mitte ({mm(bb.Centre().x) - ox:.2f}, {mm(bb.Centre().y) - oy:.2f}), "
              f"Größe {mm(bb.GetWidth()):.2f} × {mm(bb.GetHeight()):.2f} mm, Fläche {sp.Area() / 1e12:.3f} mm²")
print(len(teile), "Teilflächen,", len(gruppen), "Gruppen")
