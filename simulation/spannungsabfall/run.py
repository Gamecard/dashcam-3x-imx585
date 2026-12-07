# SPDX-License-Identifier: GPL-3.0-or-later
"""Spannungsabfall der Dashcam-Hauptplatine bei Spitzenlast (Widerstandsnetz aus data.pkl, Modell in model.py).
Importierbar (plot.py) oder direkt: python3 -I run.py  -> ergebnis.txt, ergebnis.json"""
import os, sys, math, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
from model import D, H, X0, Y0, NX, NY, TCU, RHO, via_r
LN=['F.Cu','In1.Cu','In2.Cu','B.Cu']
HERE=os.path.dirname(os.path.abspath(__file__))
LOG=[]
def P(*a):
    s=' '.join(str(x) for x in a); print(s); LOG.append(s)

def pn(net,ref,nums=None):
    r=[nd[0] for (rf,nm),nd in net.padnodes.items() if rf==ref and (nums is None or nm in nums)]
    assert r,(net.name,ref,nums); return r
def pxy(net,ref,nums=None):
    return [(p['x'],p['y']) for p in net.d['pads'] if p['ref']==ref and (nums is None or p['num'] in nums)]

# ---------------- Lastannahmen (Spitze, ERGEBNISSE.md 2.2) ----------------
# 5V_SYS-Eingangsströme der Folgewandler aus Ausgangsstrom und Wirkungsgrad (ANNAHME, wie in 2.2: 0,9 / 0,85)
I_U1=2.5                                  # CM5 12,5 W / 5 V
I_U6=2.5*3.31/(0.90*4.89)                 # 3V3_M2: SSD-Spitze 2,5 A
I_U7=1.0*3.30/(0.90*4.89)                 # 3V3_WLAN: 1,0 A
I_U8=0.25*3.32/(0.90*4.89)                # 3V3_SYS: 0,25 A
I_U31=0.75*1.0/(0.85*4.89)                # 1V0 MAX96724
I_U32=0.33*1.8/(0.85*4.89)                # 1V8 MAX96724
I_CAM=0.45                                # je Kamera (2,0 W Spitze am Kabelende 4,5-4,7 V), TPS2051C-Grenze 0,5 A
I_FAN=0.25
I_5V=I_U1+I_U6+I_U7+I_U8+I_U31+I_U32+3*I_CAM+I_FAN
I_KL30=3.6                                # 12,6 V, alle Spitzen gleichzeitig (2.2: 3,4-3,7 A); bei 9 V 5,1-5,6 A (Faktor 1,55 linear)
I_SYS=[('U12',['7','8'],0.05),('U33',None,0.08),('FB1',None,0.05),('U24',None,0.02),('U25',None,0.02),('U26',None,0.02)]  # ANNAHME, Summe 0,24 A

R={}; nets={}
def supply(name,srcs,loads,tag):
    net=model.Net(name); nets[tag]=net
    It=sum(I for _,_,I in loads)
    inj=[(n,It/len(srcs)) for _,n in srcs]+[(n,-I) for _,n,I in loads]
    net.solve(inj)
    vs=np.mean([np.mean([net.V(k) for k in n]) for _,n in srcs])
    res=[(nm,I,(vs-np.mean([net.V(k) for k in nodes]))*1e3) for nm,nodes,I in loads]
    P(tag,'Iterationen',net.it,'Restfehler %.1e'%net.res,'Bilanz',{k:round(v,3) for k,v in net.bal.items() if abs(v)>1e-6})
    for r in res: P('  %-16s %.3f A  %.1f mV'%r)
    R[tag]=dict(res=res,srcs=[s for s,_ in srcs],It=It); net.srcnodes=[k for _,n in srcs for k in n]; net.loadnodes=[k for _,n,_ in loads for k in n]
    return net

n=model.Net('KL30')
supply('KL30',[('J1.1',pn(n,'J1',['1']))],[('Q1 Drain (Pin 5, LTC4368-Schalter)',pn(n,'Q1',['5']),I_KL30)],'KL30')   # seit Entwurf 4: Q1/Q2 Rücken an Rücken
n=model.Net('VIN_SCHUTZ')
supply('VIN_SCHUTZ',[('R16.2 (Messwiderstand)',pn(n,'R16',['2']))],[('U4 VIN (LT8645S)',pn(n,'U4'),I_KL30-0.01),('D3 (3V3_AO-ODER)',pn(n,'D3'),0.01)],'VIN_SCHUTZ')
n=model.Net('5V_SYS')
l5=[('U1 (6 Pins)',pn(n,'U1'),I_U1),('U6 (3V3_M2)',pn(n,'U6'),I_U6),('U7 (WLAN)',pn(n,'U7',['4']),I_U7),('U8 (3V3_SYS)',pn(n,'U8'),I_U8),
    ('U31 (1V0)',pn(n,'U31'),I_U31),('U32 (1V8)',pn(n,'U32'),I_U32),('U21 (Kamera 1)',pn(n,'U21'),I_CAM),('U22 (Kamera 2)',pn(n,'U22'),I_CAM),
    ('U23 (Kamera 3)',pn(n,'U23'),I_CAM),('Q5 (Lüfterschalter)',pn(n,'Q5'),I_FAN)]
supply('5V_SYS',[('L1.2',pn(n,'L1'))],l5,'5V_SYS')
n=model.Net('3V3_M2')
supply('3V3_M2',[('L3.2',pn(n,'L3'))],[('J5 (3V3-Pins)',pn(n,'J5'),2.5)],'3V3_M2')
n=model.Net('3V3_WLAN')
supply('3V3_WLAN',[('L4.2',pn(n,'L4'))],[('J6 (3V3-Pins)',pn(n,'J6'),1.0)],'3V3_WLAN')
n=model.Net('3V3_SYS')
ls=[]
refs_sys=sorted({p['ref'] for p in n.d['pads']})
for ref,nums,I in I_SYS: ls.append((ref+(' '+'+'.join(nums) if nums else ''),pn(n,ref,nums),I))
supply('3V3_SYS',[('L5.2',pn(n,'L5'))],ls,'3V3_SYS')
n=model.Net('VCAP')
supply('VCAP',[('C23 (Zelle)',pn(n,'C23')+pn(n,'C22'))],[('L2.1 (Spulenstrom)',pn(n,'L2'),2.5)],'VCAP')
for k in (1,2,3):
    n=model.Net('CAM%d_VBUS'%k)
    supply('CAM%d_VBUS'%k,[('U2%d.1'%k,pn(n,'U2%d'%k,['1']))],[('J1%d (A4/A9/B4/B9)'%k,pn(n,'J1%d'%k),I_CAM)],'CAM%d_VBUS'%k)

# ---------------- Entwurf 5b: Kameras über Koax (POC_12V aus 5V_SYS, Aufwärtswandler TPS61175) ----------------
# Statt der USB-Schalter U21–U23 zieht dann F1 den Wandler-Eingangsstrom aus 5V_SYS. Je Kamera 2 W am Kabelende ->
# 0,19 A an POC_12V (quasistatisch, ../koax/), Wandler-Wirkungsgrad 0,88 (ANNAHME) -> 1,64 A Eingang.
I_POC_AUS=[0.19,0.19,0.19]
I_POC_EIN=12.29*sum(I_POC_AUS)/(0.88*4.86)
n=model.Net('5V_SYS')
l5k=[x for x in l5 if not x[0].startswith('U2')]+[('F1 (Koax-Wandler)',pn(n,'F1',['1']),I_POC_EIN)]
supply('5V_SYS',[('L1.2',pn(n,'L1'))],l5k,'5V_SYS_KOAX')
n=model.Net('POC_VIN')
supply('POC_VIN',[('F1.2',pn(n,'F1',['2']))],[('L15.1 (Drossel)',pn(n,'L15'),I_POC_EIN)],'POC_VIN')
n=model.Net('POC_12V')
supply('POC_12V',[('D12.1 (Kathode)',pn(n,'D12',['1']))],
       [('U%d IN (Kamera %d)'%(34+k,k+1),pn(n,'U%d'%(34+k),['6']),I_POC_AUS[k]) for k in range(3)],'POC_12V')

# ---------------- GND-Rückleiter ----------------
g=model.Net('GND'); nets['GND']=g
gp={}
for p in g.d['pads']: gp.setdefault(p['ref'],[]).append(p)
gnodes=lambda ps:[g.padnodes[(p['ref'],p['num'])][0] for p in ps]
def gnd(ref,nums=None): return gnodes([p for p in gp[ref] if nums is None or p['num'] in nums])
def nearest(x,y,k,only=None,excl=()):
    c=[(math.hypot(p['x']-x,p['y']-y),p) for r,l in gp.items() if (only is None or r==only) and r not in excl for p in l]
    c.sort(key=lambda t:t[0]); return gnodes([p for _,p in c[:k]])
def cen(net,ref,nums=None): return np.mean(pxy(net,ref,nums),axis=0)
n5=nets['5V_SYS']; n3=nets['3V3_SYS']; nm2=nets['3V3_M2']; nw=nets['3V3_WLAN']
GL=[]   # (Name, GND-Knoten, I, Gruppe)
for nm,_,I in l5:
    ref=nm.split()[0]
    if ref in ('U21','U22','U23'): continue      # Kamerarückstrom läuft über die Kamerastecker J11-J13 (unten)
    if ref=='U1': GL.append((nm,nearest(*cen(n5,'U1'),14,only='U1'),I,'5V'))
    elif ref=='Q5': GL.append((nm,gnd('J9'),I,'5V'))
    else: GL.append((nm,nearest(*cen(n5,ref),2),I,'5V'))
GL.append(('J5 GND-Pins',nearest(*cen(nm2,'J5'),10,only='J5'),2.5,'M2'))
GL.append(('J6 GND-Pins',nearest(*cen(nw,'J6'),8,only='J6'),1.0,'WLAN'))
for ref,nums,I in I_SYS: GL.append((ref,nearest(*cen(n3,ref,nums),2),I,'SYS'))
for k in (1,2,3): GL.append(('J1%d GND (Kamera %d)'%(k,k),gnd('J1%d'%k),I_CAM,'5V'))   # Kamerarückstrom: Kabel -> Stecker -> Platine
GL.append(('U4 GND (Buck-Eingang)',gnd('U4'),I_KL30,'IN'))
sup={'5V':gnd('C16')+gnd('C17')+gnd('C18')+gnd('C19')+gnd('C20')+gnd('C21'),
     'M2':gnd('C34')+gnd('C35')+gnd('C36'),'WLAN':gnd('C38')+gnd('C39'),'SYS':gnd('C41')+gnd('C42'),'IN':gnd('J1')}
tot={k:sum(I for _,_,I,gr in GL if gr==k) for k in sup}
# J11-13: Kamerarückstrom ist bereits in 5V enthalten, die Kamerastecker-GND-Pins sind Lastpunkte, die Kamerazuleitung wird in CAMx_VBUS gerechnet
inj=[(nd,I) for _,nd,I,_ in GL]+[(nd,-tot[k]) for k,nd in sup.items()]
g.solve(inj); P('GND Iterationen',g.it,'Restfehler %.1e'%g.res)
vsrc={k:np.mean([g.V(x) for x in nd]) for k,nd in sup.items()}
gres=[]
for nm,nd,I,grp in GL:
    gres.append((nm,I,(np.mean([g.V(x) for x in nd])-vsrc[grp])*1e3,grp)); P('  GND %-24s %.3f A  %.1f mV  (Senke %s)'%(nm,I,gres[-1][2],grp))
R['GND']=dict(res=[(a,b,c) for a,b,c,_ in gres],It=sum(tot.values()))
g.srcnodes=[k for nd in sup.values() for k in nd]; g.loadnodes=[k for _,nd,_,_ in GL for k in nd]

# ---------------- Diagnose: Bahnen, Vias, Fläche ----------------
def dT_ipc(I,A_mm2,intern=False):
    A=A_mm2/(0.0254**2); k=0.024 if intern else 0.048
    return (I/(k*A**0.725))**(1/0.44)
def diag(tag,net):
    d=net.d; inv=net.inv; x=net.x; out={}
    tc={}
    for a,b,Rr,ti in net.tr: tc[ti]=max(tc.get(ti,0),abs(x[inv[a]]-x[inv[b]])/Rr)
    rows=[]
    for ti,(L,x1,y1,x2,y2,w) in enumerate(d['tracks']):
        I=tc.get(ti,0); rows.append((dT_ipc(I,w*TCU[L]*1e3),I,LN[L],w,(x1+x2)/2,(y1+y2)/2,math.hypot(x2-x1,y2-y1)))
    rows.sort(reverse=True); out['bahnen']=rows[:5]
    vc={}
    for a,b,gg,k,i in net.extra:
        if k=='via': vc[i]=max(vc.get(i,0),abs(x[inv[a]]-x[inv[b]])*gg)
    vr=[]
    for i,I in sorted(vc.items(),key=lambda t:-t[1])[:5]:
        dr=d['vias'][i][2]; vr.append((dT_ipc(I,math.pi*(dr+0.018)*0.018),I,d['vias'][i][0],d['vias'][i][1],dr))
    out['vias']=vr; out['nvias']=len(d['vias']); out['vias_ab_1A']=sum(1 for I in vc.values() if I>=1.0)
    ex=[(p['x'],p['y']) for p in d['pads'] if (p['ref'],p['num']) in set((k_[0],k_[1]) for k_ in [])]
    net.J={}; best=[]
    ptsx=np.array([net.keys_pos[k][1] for k in net.srcnodes+net.loadnodes]) if False else None
    sl=[(p['x'],p['y']) for p in d['pads'] if any(net.padnodes.get((p['ref'],p['num']),[-9])[0]==k for k in net.srcnodes+net.loadnodes)]
    for L,f in net.F.items():
        ids=net.cellid[L]; Rs=RHO/TCU[L]
        Jx=np.zeros(f.shape);Jy=np.zeros(f.shape)
        a=ids[:,:-1];b=ids[:,1:];m=(a>=0)&(b>=0)
        I=np.zeros(a.shape);I[m]=(x[inv[a[m]]]-x[inv[b[m]]])*np.minimum(f[:,:-1],f[:,1:])[m]/Rs
        Jx[:,:-1]+=I/2;Jx[:,1:]+=I/2
        a=ids[:-1,:];b=ids[1:,:];m=(a>=0)&(b>=0)
        I=np.zeros(a.shape);I[m]=(x[inv[a[m]]]-x[inv[b[m]]])*np.minimum(f[:-1,:],f[1:,:])[m]/Rs
        Jy[:-1,:]+=I/2;Jy[1:,:]+=I/2
        J=np.hypot(Jx,Jy)/(H*np.maximum(f,0.1)); net.J[L]=J
        Jm=J.copy()
        for (px,py) in sl:   # 1,6 mm um Quellen/Lasten ausblenden (Punktstromeinspeisung)
            i=int((px-X0)/H); j=int((py-Y0)/H); Jm[max(0,j-4):j+5,max(0,i-4):i+5]=0
        Jm=np.where(f>=0.5,Jm,0)
        for kk in np.argsort(Jm.ravel())[::-1][:200]:
            j,i=divmod(kk,Jm.shape[1]); xx=X0+(i+.5)*H; yy=Y0+(j+.5)*H
            if all(math.hypot(xx-b_[3],yy-b_[4])>4 or b_[1]!=LN[L] for b_ in best): best.append((Jm[j,i],LN[L],f[j,i],xx,yy))
    best.sort(reverse=True); out['flaeche']=best[:4]
    return out
DG={}
for t,net in nets.items():
    DG[t]=diag(t,net)
    P('=====',t,'(Bahnen/Vias/Fläche)')
    P('  Vias im Netz',DG[t]['nvias'],' mit >= 1 A:',DG[t]['vias_ab_1A'])
    for r in DG[t]['bahnen'][:3]: P('  Bahn  I=%.2f A  dT=%.0f K (IPC-2221 außen)  %s  w=%.2f mm  Mitte (%.1f|%.1f)  Länge %.1f mm'%(r[1],r[0],r[2],r[3],r[4],r[5],r[6]))
    for r in DG[t]['vias'][:3]: P('  Via   I=%.2f A  dT=%.0f K  (%.1f|%.1f) Bohrung %.2f mm'%(r[1],r[0],r[2],r[3],r[4]))
    for r in DG[t]['flaeche'][:3]: P('  Fläche J=%.2f A/mm  %s  Füllgrad %.2f  (%.1f|%.1f)  dT=%.0f K (IPC-2221, 1 mm breiter Streifen, %s)'%(r+(dT_ipc(r[0],TCU[LN.index(r[1])]*1e3,intern=r[1] in('In1.Cu','In2.Cu')),'innen' if r[1] in('In1.Cu','In2.Cu') else 'außen')))
json.dump(dict(res={k:v['res'] for k,v in R.items()},It={k:v['It'] for k,v in R.items()},
               diag={k:{kk:vv for kk,vv in v.items()} for k,v in DG.items()}),open(os.path.join(HERE,'ergebnis.json'),'w'),indent=1,default=float)
if __name__=='__main__':
    open(os.path.join(HERE,'ergebnis.txt'),'w').write('\n'.join(LOG)+'\n')
