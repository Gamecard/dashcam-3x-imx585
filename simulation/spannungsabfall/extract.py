# SPDX-License-Identifier: GPL-3.0-or-later
"""Liest die Hauptplatine (nur lesend) und schreibt data.pkl (Bahnen, Vias, Pads, gefüllte Flächen).
Aufruf:  . pcb/hauptplatine/werkzeuge/umg.sh; python3 -I extract.py   (ohne cd, Pfade absolut)
Koordinaten relativ zum Platinenursprung (KiCad-x/y minus 50 mm)."""
import pcbnew, pickle, os
PCB = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', *'pcb/hauptplatine/dashcam-haupt.kicad_pcb'.split('/'))
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data.pkl')
b=pcbnew.LoadBoard(PCB)
LI={pcbnew.F_Cu:0,pcbnew.In1_Cu:1,pcbnew.In2_Cu:2,pcbnew.B_Cu:3}
NETS=['KL30','VIN_SCHUTZ','5V_SYS','3V3_SYS','3V3_M2','3V3_WLAN','VCAP','CAM1_VBUS','CAM2_VBUS','CAM3_VBUS','GND','POC_VIN','POC_12V']
mm=1e-6; OX=OY=50.0
D={n:{'tracks':[],'vias':[],'pads':[],'zones':[]} for n in NETS}
for t in b.GetTracks():
    n=t.GetNetname()
    if n not in D: continue
    if type(t).__name__=='PCB_VIA':
        p=t.GetPosition(); D[n]['vias'].append((p.x*mm-OX,p.y*mm-OY,t.GetDrillValue()*mm,t.GetWidth(pcbnew.F_Cu)*mm))
    else:
        s,e=t.GetStart(),t.GetEnd()
        D[n]['tracks'].append((LI[t.GetLayer()],s.x*mm-OX,s.y*mm-OY,e.x*mm-OX,e.y*mm-OY,t.GetWidth()*mm))
for p in b.GetPads():
    n=p.GetNetname()
    if n not in D: continue
    bb=p.GetBoundingBox(); pos=p.GetPosition()
    ls=[LI[l] for l in p.GetLayerSet().Seq() if l in LI]
    D[n]['pads'].append(dict(ref=p.GetParentFootprint().GetReference(),num=p.GetNumber(),x=pos.x*mm-OX,y=pos.y*mm-OY,
      bb=(bb.GetX()*mm-OX,bb.GetY()*mm-OY,bb.GetRight()*mm-OX,bb.GetBottom()*mm-OY),layers=ls,attr=int(p.GetAttribute()),
      drill=p.GetDrillSize().x*mm))
for z in b.Zones():
    n=z.GetNetname()
    if n not in D: continue
    for l in z.GetLayerSet().Seq():
        ps=z.GetFilledPolysList(l); polys=[]
        for i in range(ps.OutlineCount()):
            o=ps.Outline(i); out=[(o.CPoint(k).x*mm-OX,o.CPoint(k).y*mm-OY) for k in range(o.PointCount())]
            holes=[]
            for h in range(ps.HoleCount(i)):
                hh=ps.Hole(i,h); holes.append([(hh.CPoint(k).x*mm-OX,hh.CPoint(k).y*mm-OY) for k in range(hh.PointCount())])
            polys.append((out,holes))
        D[n]['zones'].append((LI[l],polys,z.GetPadConnection()))
FP={f.GetReference():(f.GetPosition().x*mm-OX,f.GetPosition().y*mm-OY,f.GetValue()) for f in b.GetFootprints()}
D['_fp']=FP
pickle.dump(D,open(OUT,'wb'))
for n in NETS: print(n,len(D[n]['tracks']),len(D[n]['vias']),len(D[n]['pads']),[(z[0],len(z[1])) for z in D[n]['zones']])
