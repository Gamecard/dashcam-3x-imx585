# SPDX-License-Identifier: GPL-3.0-or-later
"""Liest die Kameraplatine Front/Heck (pcb/kamera) (nur lesend): Kupferanteil je Lage auf 1-mm-Raster (kupfer.npz), Bauteile (teile.json).
Aufruf:  . pcb/hauptplatine/werkzeuge/umg.sh; python3 -I extrahieren.py   Koordinaten relativ zur Platinenecke (KiCad minus 50 mm)."""
import pcbnew, numpy as np, json, os
from PIL import Image, ImageDraw
PCB = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', *'pcb/kamera/dashcam-kamera.kicad_pcb'.split('/'))
HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(PCB)
OX = OY = 50.0; W, H = 54, 38; S = 10
LAY = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'B.Cu': pcbnew.B_Cu}
mm = 1e-6
def px(x, y): return ((x * mm - OX) * S, (y * mm - OY) * S)
out = {}
for name, lid in LAY.items():
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for z in b.Zones():
        if not z.IsOnLayer(lid) or z.GetIsRuleArea(): continue
        ps = z.GetFilledPolysList(lid)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i); d.polygon([px(o.CPoint(k).x, o.CPoint(k).y) for k in range(o.PointCount())], fill=255)
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h); d.polygon([px(hh.CPoint(k).x, hh.CPoint(k).y) for k in range(hh.PointCount())], fill=0)
    for t in b.GetTracks():
        if t.GetLayer() != lid or type(t).__name__ == 'PCB_VIA': continue
        d.line([px(t.GetStart().x, t.GetStart().y), px(t.GetEnd().x, t.GetEnd().y)], fill=255, width=max(1, int(round(t.GetWidth() * mm * S))))
    for p in b.GetPads():
        if p.IsOnLayer(lid):
            bb = p.GetBoundingBox(); d.rectangle([px(bb.GetX(), bb.GetY()), px(bb.GetRight(), bb.GetBottom())], fill=255)
    a = np.array(im).astype(float) / 255
    out[name] = a.reshape(H, S, W, S).mean(axis=(1, 3)); print(name, 'Kupferanteil im Mittel', round(out[name].mean(), 3))
np.savez(os.path.join(HERE, 'kupfer.npz'), **out)
T = {}
for f in b.GetFootprints():
    bb = f.GetBoundingBox(False, False)
    T[f.GetReference()] = dict(x=f.GetPosition().x * mm - OX, y=f.GetPosition().y * mm - OY, wert=f.GetValue(),
                               bb=[bb.GetX() * mm - OX, bb.GetY() * mm - OY, bb.GetRight() * mm - OX, bb.GetBottom() * mm - OY])
json.dump(T, open(os.path.join(HERE, 'teile.json'), 'w'), indent=0)
