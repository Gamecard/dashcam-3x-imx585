# SPDX-License-Identifier: GPL-3.0-or-later
"""Liest die Hauptplatine (nur lesend): Kupferanteil je Lage auf 1-mm-Raster (kupfer.npz), Bauteilpositionen (teile.json).
Aufruf:  . pcb/hauptplatine/werkzeuge/umg.sh; python3 -I extrahieren.py   Koordinaten relativ zum Ursprung (KiCad minus 50 mm)."""
import pcbnew, numpy as np, json, os
from PIL import Image, ImageDraw
PCB = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', *'pcb/hauptplatine/dashcam-haupt.kicad_pcb'.split('/'))
HERE=os.path.dirname(os.path.abspath(__file__))
b=pcbnew.LoadBoard(PCB)
OX=OY=50.0; W,H=117,121; S=10   # Entwurf 5: 116 × 120 mm          # Raster 0,1 mm, Ausschnitt x,y = -0,5 .. 116,5 (nur ganze mm: Zelle i deckt x = i-0,5 .. i+0,5 -> hier einfach i .. i+1 ab 0)
LAY={'F.Cu':pcbnew.F_Cu,'In1.Cu':pcbnew.In1_Cu,'In2.Cu':pcbnew.In2_Cu,'B.Cu':pcbnew.B_Cu}
mm=1e-6
def px(x,y): return ((x*mm-OX)*S,(y*mm-OY)*S)
out={}
for name,lid in LAY.items():
    acc=np.zeros((H*S,W*S),np.uint8)
    for z in b.Zones():
        if not z.IsOnLayer(lid): continue
        ps=z.GetFilledPolysList(lid)
        for i in range(ps.OutlineCount()):
            im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im)
            o=ps.Outline(i); d.polygon([px(o.CPoint(k).x,o.CPoint(k).y) for k in range(o.PointCount())],fill=255)
            for h in range(ps.HoleCount(i)):
                hh=ps.Hole(i,h); d.polygon([px(hh.CPoint(k).x,hh.CPoint(k).y) for k in range(hh.PointCount())],fill=0)
            acc=np.maximum(acc,np.array(im))
    im=Image.fromarray(acc); d=ImageDraw.Draw(im)
    for t in b.GetTracks():
        if t.GetLayer()!=lid or type(t).__name__=='PCB_VIA': continue
        d.line([px(t.GetStart().x,t.GetStart().y),px(t.GetEnd().x,t.GetEnd().y)],fill=255,width=max(1,int(round(t.GetWidth()*mm*S))))
    for p in b.GetPads():
        if p.IsOnLayer(lid):
            bb=p.GetBoundingBox(); d.rectangle([px(bb.GetX(),bb.GetY()),px(bb.GetRight(),bb.GetBottom())],fill=255)
    a=np.array(im).astype(float)/255
    out[name]=a.reshape(H,S,W,S).mean(axis=(1,3)); print(name,'Kupferanteil im Mittel',round(out[name][:120,:116].mean(),3))
np.savez(os.path.join(HERE,'kupfer.npz'),**out)
T={}
for f in b.GetFootprints():
    r=f.GetReference(); bb=f.GetBoundingBox(False,False)
    T[r]=dict(x=f.GetPosition().x*mm-OX,y=f.GetPosition().y*mm-OY,wert=f.GetValue(),fp=f.GetFPIDAsString(),
              bb=[bb.GetX()*mm-OX,bb.GetY()*mm-OY,bb.GetRight()*mm-OX,bb.GetBottom()*mm-OY],seite=f.GetLayerName())
json.dump(T,open(os.path.join(HERE,'teile.json'),'w'),indent=0)
vias=[(t.GetPosition().x*mm-OX,t.GetPosition().y*mm-OY) for t in b.GetTracks() if type(t).__name__=='PCB_VIA']
json.dump(vias,open(os.path.join(HERE,'vias.json'),'w'))
print('Vias',len(vias))
