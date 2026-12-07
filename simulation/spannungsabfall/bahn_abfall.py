# SPDX-License-Identifier: GPL-3.0-or-later
"""Gleichstrom-Abfall eines Netzes nur über Bahnen/Vias/Pads (ohne Flächen; für Netze ohne Kupferflächen wie
1V0_GMSL/1V8_GMSL, die run.py nicht rechnet; Umgebung: pcb/hauptplatine/werkzeuge/umg.sh): Knotennetz, Quelle = Pads von QUELLE,
Senken = Pads von SENKE mit Gesamtstrom I gleich verteilt. Aufruf: netz_abfall.py board NETZ QUELLE SENKE I"""
import sys, math
import numpy as np, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); netz, quelle, senke, I = sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
mm = pcbnew.ToMM
RHO = 1.72e-8
DICKE = {pcbnew.F_Cu: 35e-6, pcbnew.In1_Cu: 15.2e-6, pcbnew.In2_Cu: 15.2e-6, pcbnew.B_Cu: 35e-6}
knoten, kanten = {}, []
def k(ly, x, y):
    key = (ly, round(x, 3) if not isinstance(x, str) else x, round(y, 3))
    if key not in knoten:
        knoten[key] = len(knoten)
    return knoten[key]
laenge = {}
segs = [t for t in b.GetTracks() if t.GetNetname() == netz]
for t in segs:
    if t.GetClass() == "PCB_TRACK":
        a, e = t.GetStart(), t.GetEnd(); ly = t.GetLayer()
        L = math.hypot(mm(e.x - a.x), mm(e.y - a.y)) * 1e-3; w = mm(t.GetWidth()) * 1e-3
        if L > 0:
            kanten.append((k(ly, mm(a.x), mm(a.y)), k(ly, mm(e.x), mm(e.y)), RHO * L / (w * DICKE[ly])))
            laenge[(b.GetLayerName(ly), round(mm(t.GetWidth()), 3))] = laenge.get((b.GetLayerName(ly), round(mm(t.GetWidth()), 3)), 0) + L * 1e3
vias = [t for t in segs if t.GetClass() == "PCB_VIA"]
R_VIA = RHO * 1.6e-3 / (math.pi * 0.25e-3 * 20e-6)      # 0,25-mm-Bohrung, 20 µm Hülse (ANNAHME)
# Endpunkte, die in einem Pad oder Via liegen, mit diesem verbinden
pads_q, pads_s = [], []
pad_knoten = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() != netz:
            continue
        pk = k("pad", fp.GetReference() + "." + p.GetNumber(), 0)
        pad_knoten[pk] = p
        if fp.GetReference() == quelle:
            pads_q.append(pk)
        if fp.GetReference() == senke:
            pads_s.append(pk)
for (ly, x, y), i in list(knoten.items()):
    if ly == "pad":
        continue
    pt = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for pk, p in pad_knoten.items():
        if p.IsOnLayer(ly) and p.GetEffectivePolygon(ly).Collide(pt, pcbnew.FromMM(0.01)):
            kanten.append((i, pk, 1e-6))
    for v in vias:
        if math.hypot(mm(v.GetPosition().x) - x, mm(v.GetPosition().y) - y) < mm(v.GetWidth(ly)) / 2:
            vk = k("via", mm(v.GetPosition().x), mm(v.GetPosition().y))
            kanten.append((i, vk, R_VIA / 2))
n = len(knoten)
G = np.zeros((n, n))
for a, e, r in kanten:
    g = 1 / r; G[a, a] += g; G[e, e] += g; G[a, e] -= g; G[e, a] -= g
J = np.zeros(n)
for s in pads_s:
    J[s] -= I / len(pads_s)
# Quelle: alle Quellpads auf 0 V (Dirichlet)
frei = [i for i in range(n) if i not in pads_q]
V = np.zeros(n)
Gf = G[np.ix_(frei, frei)] + np.eye(len(frei)) * 1e-12
V[frei] = np.linalg.solve(Gf, J[frei])
namen = {v: kk for kk, v in knoten.items()}
print(f"{netz}: Quelle {quelle} ({len(pads_q)} Pads), Senke {senke} ({len(pads_s)} Pads), {I} A; Vias {len(vias)}")
print("  Bahnlänge je Lage/Breite [mm]:", {f"{a} {w}": round(L, 1) for (a, w), L in sorted(laenge.items())})
for s in pads_s:
    print(f"  {namen[s][1]:10s} {-V[s] * 1e3:6.1f} mV")
print(f"  größter Abfall {-min(V[s] for s in pads_s) * 1e3:.1f} mV")
