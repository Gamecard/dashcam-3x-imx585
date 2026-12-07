# SPDX-License-Identifier: GPL-3.0-or-later
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim, numpy as np, json, os, io
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim import *
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=[]
def pr(*a):
    s=' '.join(str(x) for x in a); print(s); OUT.append(s)
cols=['SoC','U4','L1','U6','L3','U7','U8','U31','U32','U30','Q1','U37','L15','D12','SSD','Platine_max']
pr('Temperaturen in °C (Sperrschicht bzw. Bauteil mit ANNAHME-Wärmewiderstand zur Platine, SoC = Gehäuse-Innenluft + Kühlkörper)')
pr('%-46s'%'Szenario'+' '.join('%6s'%c[:6] for c in cols)+'  Pges   Tinnen  I5V  IKL30  Platine_Mittel')
S={}
for nm,sz in SZ.items():
    P,Tb,r,Pssd,s=run(sz); S[nm]=(P,Tb,r,Pssd,s)
    pr('%-46s'%nm+' '.join('%6.0f'%r[c] if c in r else '     –' for c in cols)+'  %4.1f  %5.0f  %4.1f %4.1f  %5.0f'%(r['P_gesamt'],r['Innenluft'],r['I5'],r['Iin'],r['Platine_mittel']))
pr('')
pr('Verlustleistungen [W] je Szenario A und B:')
for nm in list(SZ)[:2]+[k for k in SZ if 'Koax' in k]:
    P=S[nm][0]; pr(nm,{k:round(v,2) for k,v in P.items()},'CM5',S[nm][4]['cm5_W'],'SSD',round(S[nm][3],2),'Wirkungsgrad 5V-Stufe %.0f %%'%(100*4.86*S[nm][2]['I5']/(4.86*S[nm][2]['I5']+P['U4']+P['L1'])))
pr('')
pr('Empfindlichkeit Szenario A (SoC, U4, L1, SSD, Platine_max):')
for lbl,kw in [('Gehäuse 0 K/W (Platine in freier 60-°C-Luft)',dict(Rg=0.0)),('Gehäuse 2 K/W',dict(Rg=2.0)),('Gehäuse 3 K/W',dict(Rg=3.0)),('h Platine 6',dict(h=6.0)),('h Platine 20',dict(h=20.0)),
               ('Kühlkörper CM5 4 K/W',dict(Rhs=4.0)),('Kühlkörper CM5 1,5 K/W',dict(Rhs=1.5)),('SSD ohne Luftstrom (hssd 8)',dict(hssd=8.0))]:
    r=run(dict(SZ['A Aufnahme, 60 °C'],**kw))[2]; pr('  %-48s'%lbl,' '.join('%s %3.0f'%(c,r[c]) for c in ('SoC','U4','L1','SSD','Platine_max'))+'  Tinnen %.0f'%r['Innenluft'])
open(os.path.join(HERE,'ergebnis.txt'),'w').write('\n'.join(OUT)+'\n')
json.dump({k:{kk:float(vv) for kk,vv in v[2].items()} for k,v in S.items()},open(os.path.join(HERE,'ergebnis.json'),'w'),indent=1)
def karte(nm,fn):
    P,Tb,r,Pssd,s=S[nm]
    fig,ax=plt.subplots(figsize=(13,10.5))
    im=ax.imshow(Tb,origin='upper',extent=[0,NX,NY,0],cmap='inferno',vmin=Tb.min(),vmax=max(Tb.max(),r['U4']*0+Tb.max()))
    cb=fig.colorbar(im,ax=ax,label='Platinentemperatur (Mittel über die Dicke) [°C]',shrink=.8)
    b=T['U1']['bb']; ax.add_patch(plt.Rectangle((b[0],b[1]),b[2]-b[0],b[3]-b[1],fill=False,ec='cyan',ls='--')); ax.text(b[0]+1,b[1]+3,'CM5 (Umriss, SoC %.0f °C mit Kühlkörper)'%r['SoC'],color='cyan',fontsize=9)
    for k in ('U4','L1','U6','L3','U7','U8','U30','Q1')+(('U37','L15','D12') if 'U37' in r else ()):
        x=(T[k]['bb'][0]+T[k]['bb'][2])/2; y=(T[k]['bb'][1]+T[k]['bb'][3])/2
        ax.plot(x,y,'o',mfc='none',mec='w',ms=5); ax.annotate('%s %.0f°'%(k,r[k]),(x,y),(x+1.5,y-1.5),color='w',fontsize=8)
    b=T['J5']['bb']; ax.annotate('SSD %.0f° (J5)'%r['SSD'],((b[0]+b[2])/2,(b[1]+b[3])/2),color='lime',fontsize=9)
    ax.set_title('Hauptplatine, Draufsicht, Koordinaten relativ zum Ursprung [mm]\n%s: Innenluft %.0f °C, Platine max %.0f °C, Verlust im Gerät %.1f W (Zahlen = Sperrschicht/Bauteil)'%(nm,r['Innenluft'],Tb.max(),r['P_gesamt']))
    ax.set_xlabel('x [mm]'); ax.set_ylabel('y [mm]'); fig.savefig(os.path.join(HERE,fn),dpi=100,bbox_inches='tight'); plt.close(fig)
karte('A Aufnahme, 60 °C','waermekarte_aufnahme_60C.png'); karte('L Spitze, Kameras über Koax, beide Pads, 60 °C','waermekarte_spitze_koax_60C.png'); karte('B Spitze (alles zugleich), 60 °C','waermekarte_spitze_60C.png'); karte('D Aufnahme, Lüfter ausgefallen, 60 °C','waermekarte_luefterausfall_60C.png')
