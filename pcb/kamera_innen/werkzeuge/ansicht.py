# SPDX-License-Identifier: GPL-3.0-or-later
"""Ausschnitt der verlegten Hauptplatine zeichnen (Generator-Koordinaten: x - 50, y - 76).
Aufruf: python3 ansicht.py board.kicad_pcb out.png x0 y0 x1 y1 [netz1,netz2,...]"""
import sys
import json
import pcbnew
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

pfad, png = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (float(v) for v in sys.argv[3:7])
hervor = set(sys.argv[7].split(",")) if len(sys.argv) > 7 and sys.argv[7] else set()
import os
OX, OY = float(os.environ.get("ANSICHT_OX", "50")), float(os.environ.get("ANSICHT_OY", "50"))
b = pcbnew.LoadBoard(pfad)
mm = pcbnew.ToMM


def g(p):
    return mm(p.x) - OX, mm(p.y) - OY


fig, ax = plt.subplots(figsize=(max(6, (x1 - x0) * 0.55), max(6, (y1 - y0) * 0.55)))
ax.set_xlim(x0, x1)
ax.set_ylim(y1, y0)
ax.set_aspect("equal")
farbe = {pcbnew.F_Cu: "#d62728", pcbnew.B_Cu: "#1f77b4", pcbnew.In1_Cu: "#2ca02c", pcbnew.In2_Cu: "#ff7f0e"}
for fp in b.GetFootprints():
    for p in fp.Pads():
        x, y = g(p.GetPosition())
        if not (x0 - 3 < x < x1 + 3 and y0 - 3 < y < y1 + 3):
            continue
        bb = p.GetBoundingBox()
        a, c = g(bb.GetOrigin()), g(bb.GetEnd())
        n = p.GetNetname()
        col = "#e8c547" if n in hervor else "#bbbbbb"
        ax.add_patch(Rectangle(a, c[0] - a[0], c[1] - a[1], color=col, alpha=0.8, zorder=1))
        if (c[0] - a[0]) > 0.5:
            ax.text(x, y, f"{fp.GetReference()}.{p.GetNumber()}\n{n[:12]}", fontsize=3, ha="center", va="center", zorder=5, clip_on=True)
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        x, y = g(t.GetPosition())
        if x0 - 1 < x < x1 + 1 and y0 - 1 < y < y1 + 1:
            hv = t.GetNetname() in hervor
            ax.add_patch(Circle((x, y), mm(t.GetWidth(pcbnew.F_Cu)) / 2, color="black" if hv else "#555555", zorder=4))
        continue
    s, e = g(t.GetStart()), g(t.GetEnd())
    if not (min(s[0], e[0]) < x1 and max(s[0], e[0]) > x0 and min(s[1], e[1]) < y1 and max(s[1], e[1]) > y0):
        continue
    col = farbe.get(t.GetLayer(), "gray")
    hv = t.GetNetname() in hervor
    ax.plot([s[0], e[0]], [s[1], e[1]], color=col, lw=mm(t.GetWidth()) * 72 / 25.4 * fig.dpi / 100 * 2.2,
            alpha=1.0 if hv else 0.45, solid_capstyle="round", zorder=3 if hv else 2)
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    if z.GetNetname() not in hervor:
        continue
    for ly in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu):
        if not z.IsOnLayer(ly):
            continue
        fp_ = z.GetFilledPolysList(ly)
        for i in range(fp_.OutlineCount()):
            o = fp_.Outline(i)
            pts = [g(o.CPoint(j)) for j in range(o.PointCount())]
            ax.add_patch(Polygon(pts, closed=True, fill=True, alpha=0.25, color=farbe[ly], zorder=0))
if len(sys.argv) > 8:
    d = json.load(open(sys.argv[8]))
    for u in d.get("unconnected_items", []):
        ps = [(i["pos"]["x"] - OX, i["pos"]["y"] - OY) for i in u["items"]]
        ax.plot([p[0] for p in ps], [p[1] for p in ps], "m--", lw=1.5, zorder=6)
    for v in d.get("violations", []):
        if v["severity"] == "error":
            for i in v["items"]:
                ax.plot(i["pos"]["x"] - OX, i["pos"]["y"] - OY, "mx", ms=12, mew=2, zorder=7)
ax.grid(True, lw=0.3, alpha=0.4)
fig.savefig(png, dpi=150, bbox_inches="tight")
print("ok", png)
