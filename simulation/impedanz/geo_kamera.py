# SPDX-License-Identifier: GPL-3.0-or-later
"""Liest (nur lesend) die fertig geroutete Kameraplatine und zählt die Länge der Paare je Breite/Spalt und die
Bezugsfläche (In1 = GND) unter den Leiterbahnen. Aufruf: python3 geo_kamera.py [platine.kicad_pcb]"""
import pcbnew, collections, math, sys
pfad = sys.argv[1] if len(sys.argv) > 1 else __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", *"pcb/kamera/dashcam-kamera.kicad_pcb".split("/"))
b = pcbnew.LoadBoard(pfad)
mm = pcbnew.ToMM
nets = ("GMSL", "USBC_TX1", "CSI")
segs = collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass() != "PCB_TRACK": continue
    n = t.GetNetname()
    if any(k in n for k in nets): segs[n].append(t)
def partner(n):
    for a, c in (("_P", "_N"), ("_N", "_P"), ("P", "N"), ("N", "P")):
        if n.endswith(a): return n[:-len(a)] + c
def dist(p, a, c):
    ax, ay = a; cx, cy = c; px, py = p; dx, dy = cx-ax, cy-ay; L = dx*dx+dy*dy
    u = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L)); return math.hypot(px-ax-u*dx, py-ay-u*dy)
res = collections.defaultdict(float); ref = collections.defaultdict(float)
zones = [z for z in b.Zones() if b.GetLayerName(z.GetLayer()) in ("In1.Cu", "In2.Cu")]
for n, ts in segs.items():
    p = partner(n)
    if p not in segs: continue
    grp = "CSI" if n.startswith("CSI") else "GMSL/USB-C-TX"
    for t in ts:
        a = (mm(t.GetStart().x), mm(t.GetStart().y)); c = (mm(t.GetEnd().x), mm(t.GetEnd().y)); L = math.hypot(c[0]-a[0], c[1]-a[1])
        if L < 0.05: continue
        m = ((a[0]+c[0])/2, (a[1]+c[1])/2); w = mm(t.GetWidth()); lay = b.GetLayerName(t.GetLayer())
        d = min([dist(m, (mm(u.GetStart().x), mm(u.GetStart().y)), (mm(u.GetEnd().x), mm(u.GetEnd().y))) for u in segs[p] if u.GetLayer() == t.GetLayer()] or [99])
        res[(grp, lay, w, round(d, 2) if d < 1.5 else None)] += L
        rl = "In1.Cu" if lay == "F.Cu" else "In2.Cu"
        nn = sorted({z.GetNetname() for z in zones if b.GetLayerName(z.GetLayer()) == rl and
                     z.HitTestFilledArea(z.GetLayer(), pcbnew.VECTOR2I(pcbnew.FromMM(m[0]), pcbnew.FromMM(m[1])))})
        ref[(grp, lay, ",".join(nn) or "KEINE")] += L
print("Gruppe, Lage, Breite, Mittenabstand -> Länge mm")
for k, v in sorted(res.items(), key=lambda x: (x[0][0], x[0][1], -x[1])):
    if v > 1.0: print(k, round(v, 1))
print("Bezugsfläche (Nachbarlage) unter den Paaren:")
for k, v in sorted(ref.items()): print(k, round(v, 1))
