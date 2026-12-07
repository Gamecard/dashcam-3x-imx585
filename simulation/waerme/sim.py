# SPDX-License-Identifier: GPL-3.0-or-later
"""2D-Wärmemodell der Dashcam-Hauptplatine (1-mm-Raster, Kupfer aller 4 Lagen als Querleitwert, Wärmeabgabe an die Innenluft
über beide Flächen). Quellen = Bauteilverluste; Sperrschicht = Platinentemperatur am Ort + P * R_Gehäuse->Platine (ANNAHME).
Innenluft = Umgebung + P_gesamt * R_Gehäuse (ANNAHME). CM5 mit eigenem Kühlkörper + Lüfter (ANNAHME), SSD als Einzelknoten."""
import numpy as np, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
K=np.load(os.path.join(HERE,'kupfer.npz')); T=json.load(open(os.path.join(HERE,'teile.json'))); VIAS=json.load(open(os.path.join(HERE,'vias.json')))
NX,NY=116,120                                  # Entwurf 5: 116 × 120 mm (Nordstreifen 26 mm)
TC={'F.Cu':35e-6,'In1.Cu':15.2e-6,'In2.Cu':15.2e-6,'B.Cu':35e-6}
LAM_CU=390.; LAM_FR4=0.9; T_FR4=1.6e-3
kt=sum(K[l][:NY,:NX]*TC[l]*LAM_CU for l in TC)+T_FR4*LAM_FR4          # W/K je Quadrat
CM5=T['U1']['bb']
def cells(bb,pad=0.0):
    i0=max(0,int(np.floor(bb[0]-pad)));i1=min(NX,max(i0+1,int(np.ceil(bb[2]+pad))));j0=max(0,int(np.floor(bb[1]-pad)));j1=min(NY,max(j0+1,int(np.ceil(bb[3]+pad))))
    return i0,i1,j0,j1
def lap_diag(kt):
    gx=2*kt[:,1:]*kt[:,:-1]/(kt[:,1:]+kt[:,:-1]); gy=2*kt[1:,:]*kt[:-1,:]/(kt[1:,:]+kt[:-1,:])
    d=np.zeros_like(kt); d[:,1:]+=gx; d[:,:-1]+=gx; d[1:,:]+=gy; d[:-1,:]+=gy
    return gx,gy,d
GX,GY,DG=lap_diag(kt)
def Aop(Tm,g):
    out=(DG+g)*Tm
    out[:,:-1]-=GX*Tm[:,1:]; out[:,1:]-=GX*Tm[:,:-1]
    out[:-1,:]-=GY*Tm[1:,:]; out[1:,:]-=GY*Tm[:-1,:]
    return out
def solve(g,b,T0):
    x=np.full_like(b,T0); r=b-Aop(x,g); D=DG+g; z=r/D; p=z.copy(); rz=(r*z).sum()
    for it in range(20000):
        Ap=Aop(p,g); a=rz/(p*Ap).sum(); x+=a*p; r-=a*Ap
        if np.linalg.norm(r)<1e-10*np.linalg.norm(b): break
        z=r/D; rz2=(r*z).sum(); p=z+rz2/rz*p; rz=rz2
    return x
# ---------------- Verlustleistungen ----------------
def buck5(I,Vin=12.6):
    """LT8645S (synchron, 940 kHz) seit 05.12. abends: Schalter 36 / 25 mΩ (Datenblatt, 25 °C) × 1,2 warm, schnelle
    Flanken (Silent Switcher 2, 4 ns ANNAHME), 0,15 W Ansteuerung/Ruhe; L1 YSPI0730-2R2M 20 mΩ + 0,15 W Kern (ANNAHME).
    Abgleich mit der Datenblattkurve 12 V -> 5 V, 1 MHz: 4 A ≈ 1,0 W, 8 A ≈ 3,2 W Gesamtverlust."""
    Vo=4.86; D=Vo/Vin
    pic=1.2*(0.036*D+0.025*(1-D))*I*I+0.5*Vin*I*4e-9*0.94e6+0.15
    pl=0.020*I*I+0.15
    return dict(U4=pic,L1=pl)
def small(Pout,eta,ic=0.6): l=Pout*(1/eta-1); return ic*l,(1-ic)*l
def verluste(sz):
    """sz: dict mit CM5 [W], SSD [A bei 3,31 V], WLAN [A], Kamera [W je], Anzahl Kameras, GMSL 1V0/1V8 [A], Sys [A], Lüfter [A]"""
    P={}; Pm=sz['ssd_A']*3.31; Pw=sz['wlan_A']*3.3; Ps=sz['sys_A']*3.32
    P['U6'],P['L3']=small(Pm,0.91 if sz['ssd_A']>1 else 0.85)
    P['U7'],P['L4']=small(Pw,0.90 if sz['wlan_A']>0.5 else 0.85)
    P['U8'],P['L5']=small(Ps,0.88)
    p1=sz['g10_A']*1.0; p2=sz['g18_A']*1.8; P['U31'],_=small(p1,0.85,1.0); P['U32'],_=small(p2,0.85,1.0)
    P['U33']=(3.32-1.2)*sz['g12_A']
    P['U30']=sz['max_W']                           # MAX96724 selbst (1V0/1V8 Verbrauch, ANNAHME)
    I5=sz['cm5_W']/5.0+Pm/(0.9*4.89)+Pw/(0.9*4.89)+Ps/(0.88*4.89)+p1/(0.85*4.89)+p2/(0.85*4.89)+sz['n_cam']*sz['cam_W']/4.7*1.0+sz['fan_A']
    if sz.get('koax'):
        bp=boost_poc(sz['n_cam'],sz['cam_W'])
        I5+=-sz['n_cam']*sz['cam_W']/4.7+(sz['n_cam']*sz['cam_W']*1.15+sum(v for k,v in bp.items() if k in('U37','L15','D12','F1')))/4.86
    vin=sz.get('vin',14.4); P.update(buck5(I5,vin)); sz['I5']=I5
    Pout5=4.86*I5; Pin=(Pout5+sum(P[k] for k in('U4','L1')))
    Iin=Pin/vin; P['Q1']=P['Q2']=0.0093*1.3*Iin**2; P['R16']=0.003*Iin**2;   # seit Entwurf 4: 2 × BSC093N15NS5 (9,3 mΩ, warm ×1,3) + Messwiderstand 3 mΩ
    P['U3']=sz.get('ao_A',0.02)*(vin-3.3); sz['Iin']=Iin
    P['U5']=0.1                                    # MAX38888 Laden der Zelle
    P['U2x']=sz['n_cam']*0.07*(sz['cam_W']/4.7)**2 # TPS2051C je Kamera (70 mΩ ANNAHME)
    if sz.get('koax'):                             # Entwurf 5b: Kameras über Koax, POC_12V aus 5V_SYS (TPS61175)
        P.update(boost_poc(sz['n_cam'], sz['cam_W']))
        P['U2x'] = 0.0
    return P
def boost_poc(n, cam_W):
    """TPS61175 (1,17 MHz) 4,86 V -> 12,29 V. Ausgang je Kamera cam_W × 1,15 (Kabel, Drosseln, eFuse, Diode; ../koax/).
    Schalter RDS(on) 0,13 Ω × 1,3 warm (Datenblatt typ.), Flanken je 10 ns (ANNAHME), 0,03 W Eigenbedarf;
    L15 47,5 mΩ + 0,05 W Kern (ANNAHME); D12 B340A-13-F 0,45 V (Datenblatt max. 0,50 V bei 3 A); F1 20 mΩ (ANNAHME); eFuses 0,25 Ω.
    Wärmewiderstand zur Platine: U37 ψJB 29,9 K/W (TPS61175 SLVS892F 6.4), D12 RθJT 25 K/W (Diodes B340A-13-F)."""
    Vi, Vo = 4.86, 12.29
    Po = n*cam_W*1.15; Io = Po/Vo
    Ii = Po/(0.88*Vi)
    for _ in range(30):
        D = 1-Vi/(Vo+0.45)
        pu = (Ii**2*D)*0.13*1.3 + 0.5*(Vo+0.45)*Ii*20e-9*1.17e6 + 0.03
        pl = Ii**2*0.0475 + 0.05; pd = Io*0.45; pf = Ii**2*0.020
        Ii = (Po+pu+pl+pd+pf)/Vi
    pe = n*(Io/max(n, 1))**2*0.25
    return dict(U37=pu, L15=pl, D12=pd, F1=pf, U34=pe/3, U35=pe/3, U36=pe/3)
RPKG=dict(U4=8,L1=20,U6=50,L3=25,U7=50,L4=30,U8=50,L5=30,U31=50,U32=50,U33=60,U30=6,Q1=5,Q2=5,R16=20,U3=20,U5=40,U37=30,L15=25,D12=25,F1=40)   # U37/D12 aus dem Datenblatt (s. boost_poc), L15/F1 ANNAHME
# ---------------- Szenarien ----------------
BASE=dict(cm5_W=8.0,ssd_A=0.9,wlan_A=0.35,cam_W=1.5,n_cam=3,g10_A=0.75,g18_A=0.33,g12_A=0.1,sys_A=0.25,fan_A=0.2,max_W=0.9,
          Tamb=60.0,h=12.0,Rhs=2.5,fhs=0.85,hssd=25.0,Rg=1.0,vin=14.4)   # Motor läuft: Lichtmaschine 14,4 V
SZ={
 'A Aufnahme, 60 °C':dict(BASE),
 'B Spitze (alles zugleich), 60 °C':dict(BASE,cm5_W=12.5,ssd_A=2.5,wlan_A=1.0,cam_W=2.0,fan_A=0.25,max_W=1.0),
 'C Parkmodus, 60 °C':dict(BASE,cm5_W=2.0,ssd_A=0.1,wlan_A=0.0,cam_W=0.6,n_cam=2,g10_A=0.3,g18_A=0.15,fan_A=0.05,max_W=0.5,sys_A=0.15,vin=12.6),   # Motor aus: Batterie 12,6 V
 'D Aufnahme, Lüfter ausgefallen, 60 °C':dict(BASE,h=5.0,Rhs=8.0,hssd=8.0),
 'E Spitze, 60 °C, Gehäuse 2 K/W':dict(BASE,cm5_W=12.5,ssd_A=2.5,wlan_A=1.0,cam_W=2.0,fan_A=0.25,max_W=1.0,Rg=2.0),
 'F Aufnahme, 40 °C':dict(BASE,Tamb=40.0),
 'G Aufnahme, 60 °C, Pad 0,4 W/K unter Buck-Stufe':dict(BASE,pad_W_K=0.4,pad_bb=(84,38,101,53)),
 'H Spitze, 60 °C, Pad 0,4 W/K unter Buck-Stufe':dict(BASE,cm5_W=12.5,ssd_A=2.5,wlan_A=1.0,cam_W=2.0,fan_A=0.25,max_W=1.0,pad_W_K=0.4,pad_bb=(84,38,101,53)),
 'I Aufnahme, 60 °C, beide Pads (Buck + 3V3_M2)':dict(BASE,pad_W_K=0.4,pad_bb=(84,38,101,53),pad2_W_K=0.13,pad2_bb=(73.5,63.8,85,71)),
 'J Spitze, 60 °C, beide Pads (Buck + 3V3_M2)':dict(BASE,cm5_W=12.5,ssd_A=2.5,wlan_A=1.0,cam_W=2.0,fan_A=0.25,max_W=1.0,pad_W_K=0.4,pad_bb=(84,38,101,53),pad2_W_K=0.13,pad2_bb=(73.5,63.8,85,71)),
 'K Aufnahme, Kameras über Koax, beide Pads, 60 °C':dict(BASE,koax=True,pad_W_K=0.4,pad_bb=(84,38,101,53),pad2_W_K=0.13,pad2_bb=(73.5,63.8,85,71)),
 'L Spitze, Kameras über Koax, beide Pads, 60 °C':dict(BASE,koax=True,cm5_W=12.5,ssd_A=2.5,wlan_A=1.0,cam_W=2.0,fan_A=0.25,max_W=1.0,pad_W_K=0.4,pad_bb=(84,38,101,53),pad2_W_K=0.13,pad2_bb=(73.5,63.8,85,71)),
}
def run(s):
    s=dict(s); P=verluste(s)
    Pcm5=s['cm5_W']; Pssd=s['ssd_A']*3.31*0.9    # SSD: ca. 90 % der Aufnahme als Wärme (ANNAHME)
    Ptot=sum(P.values())-P['U2x']+Pcm5+Pssd      # Kamera-Eigenverlust liegt in den Kameraköpfen, nicht im Gerät
    Tin=s['Tamb']+Ptot*s['Rg']
    A=1e-6; g=np.full((NY,NX),2*s['h']*A)
    i0,i1,j0,j1=cells(CM5); g[j0:j1,i0:i1]=s['h']*A*(1+0.5)       # unter dem Modul nur halbe Fläche frei
    if s.get('pad_W_K',0)>0:   # Wärmeleitpad Platine -> Gehäusewand (Wandtemperatur = Innenluft), ANNAHME
        a,b_,c,d=cells(s['pad_bb']); g[c:d,a:b_]+=s['pad_W_K']/((b_-a)*(d-c))
    if s.get('pad2_W_K',0)>0:  # zweites Pad unter U6/L3, gleicher Leitwert je Fläche (0,4 W/K auf 255 mm² -> 0,13 W/K auf 83 mm²)
        a,b_,c,d=cells(s['pad2_bb']); g[c:d,a:b_]+=s['pad2_W_K']/((b_-a)*(d-c))
    src=np.zeros((NY,NX))
    def put(ref,Pw):
        a,b_,c,d=cells(T[ref]['bb']); src[c:d,a:b_]+=Pw/((b_-a)*(d-c))
    for k,v in P.items():
        if k in T: put(k,v)
    put('U1',(1-s['fhs'])*Pcm5)
    # SSD-Knoten
    Gc=0.15; Gair=s['hssd']*3.5e-3; a,b_,c,d=cells(T['J5']['bb']); ncell=(b_-a)*(d-c)
    Tssd=Tin+20
    for _ in range(40):
        s2=src.copy(); s2[c:d,a:b_]+=Gc*Tssd/ncell; gg=g.copy(); gg[c:d,a:b_]+=Gc/ncell
        Tb=solve(gg,s2+g*Tin,Tin+10)
        Tcs=Tb[c:d,a:b_].mean(); Tn=(Pssd+Gc*Tcs+Gair*Tin)/(Gc+Gair)
        if abs(Tn-Tssd)<0.01: break
        Tssd=Tn
    # (Rückwirkung SSD->Platine: Wärme Gc*(Tssd-Tcs) wird eingespeist, oben als Quelle Gc*Tssd, Senke über gg)
    res={'Innenluft':Tin,'P_gesamt':Ptot,'I5':s['I5'],'Iin':s['Iin'],'SSD':Tssd+0.0}
    for k in P:
        if k in T and k!='U2x':
            a,b_,c,d=cells(T[k]['bb']); res[k]=Tb[c:d,a:b_].mean()+P[k]*RPKG.get(k,30)
    res['SoC']=Tin+s['fhs']*Pcm5*s['Rhs']
    res['Platine_max']=Tb.max(); res['Platine_mittel']=Tb.mean()
    return P,Tb,res,Pssd,s
