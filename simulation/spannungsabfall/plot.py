# SPDX-License-Identifier: GPL-3.0-or-later
"""Bilder je Netz: Spannungsabfall gegen die Quelle je Lage [mV] und Flächenstromdichte [A/mm]. Startet run.py (Rechnung) selbst."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import run
from run import nets, LN, H, X0, Y0, NX, NY, HERE, R
TIT={'KL30':'KL30 (J1 Pin 1 → Q1), 3,6 A (12,6 V, Spitze)','VIN_SCHUTZ':'VIN_SCHUTZ (Q1 Pin 5 → Buck U4), 3,6 A',
 '5V_SYS':'5V_SYS (L1 Pin 2 → Verbraucher), Summe 7,2 A Spitze','3V3_M2':'3V3_M2 (L3 → M.2-M-Key J5), 2,5 A Spitze',
 '3V3_WLAN':'3V3_WLAN (L4 → M.2-E-Key J6), 1,0 A Spitze','3V3_SYS':'3V3_SYS (L5 → Kleinlasten), 0,24 A',
 'VCAP':'VCAP (Zelle C23 → L2), 2,5 A Spulenstrom','CAM1_VBUS':'CAM1_VBUS (U21 → J11), 0,45 A',
 'CAM2_VBUS':'CAM2_VBUS (U22 → J12), 0,45 A','CAM3_VBUS':'CAM3_VBUS (U23 → J13), 0,45 A',
 'GND':'GND-Rückleiter, alle Lasten gleichzeitig, Anstieg gegenüber dem Regler-GND',
 '5V_SYS_KOAX':'5V_SYS mit Kameras über Koax (F1 → Aufwärtswandler 1,64 A statt U21–U23)',
 'POC_VIN':'POC_VIN (F1 → Drossel L15), 1,64 A','POC_12V':'POC_12V (D12 → eFuses U34–U36), 3 × 0,19 A'}
FN={'5V_SYS':'IR_5V_SYS','3V3_M2':'IR_3V3_M2','3V3_WLAN':'IR_3V3_WLAN','3V3_SYS':'IR_3V3_SYS','KL30':'IR_KL30','VIN_SCHUTZ':'IR_VIN_SCHUTZ',
    'VCAP':'IR_VCAP','CAM1_VBUS':'IR_CAM1_VBUS','CAM2_VBUS':'IR_CAM2_VBUS','CAM3_VBUS':'IR_CAM3_VBUS','GND':'IR_GND',
    '5V_SYS_KOAX':'IR_5V_SYS_KOAX','POC_VIN':'IR_POC_VIN','POC_12V':'IR_POC_12V'}
def draw(tag):
    net=nets[tag]; x=net.x; inv=net.inv; gnd=tag=='GND'
    vs=np.mean([net.V(k) for k in net.srcnodes])
    val=lambda v:((v-vs) if gnd else (vs-v))*1e3
    Ls=sorted(net.F.keys()|{t[0] for t in net.d['tracks']})
    fig,ax=plt.subplots(1,len(Ls)+1,figsize=(6.2*(len(Ls)+1),6.4),squeeze=False); ax=ax[0]
    ext=[X0,X0+NX*H,Y0+NY*H,Y0]
    pos={v:k for k,v in net.keys.items()}
    allv=[]
    for L in Ls:
        if L in net.F:
            ids=net.cellid[L]; m=ids>=0; allv.append(val(x[inv[ids[m]]]))
    vmax=max(np.percentile(np.concatenate(allv),99.9) if allv else 0,1e-6)
    xs=[p['x'] for p in net.d['pads']]+[t[1] for t in net.d['tracks']]; ys=[p['y'] for p in net.d['pads']]+[t[2] for t in net.d['tracks']]
    for L in net.F:
        jj,ii=np.nonzero(net.cellid[L]>=0); xs+= [X0+ii.min()*H,X0+(ii.max()+1)*H]; ys+=[Y0+jj.min()*H,Y0+(jj.max()+1)*H]
    xl=(min(xs)-3,max(xs)+3); yl=(max(ys)+3,min(ys)-3)
    for k,L in enumerate(Ls):
        a=ax[k]; mp=None
        if L in net.F:
            ids=net.cellid[L]; arr=np.full(ids.shape,np.nan); m=ids>=0; arr[m]=val(x[inv[ids[m]]])
            mp=a.imshow(arr,extent=ext,cmap='turbo',vmin=0,vmax=vmax,interpolation='nearest')
        segs=[];cols=[]
        for aa,bb,Rr,ti in net.tr:
            if net.d['tracks'][ti][0]!=L: continue
            pa=pos[aa]; pb=pos[bb]; segs.append([(pa[1]*.005,pa[2]*.005),(pb[1]*.005,pb[2]*.005)]); cols.append(val((x[inv[aa]]+x[inv[bb]])/2))
        if segs:
            lc=LineCollection(segs,array=np.array(cols),cmap='turbo',linewidths=1.6); lc.set_clim(0,vmax); a.add_collection(lc); mp=mp or lc
        a.plot([v[0] for v in net.d['vias']],[v[1] for v in net.d['vias']],'k.',ms=2)
        for p in net.d['pads']:
            if L in p['layers']: a.plot(p['x'],p['y'],'s',mfc='none',mec='w',ms=2.5,mew=.4)
        a.set_title('%s: Abfall gegen %s [mV]'%(LN[L],'Regler-GND' if gnd else 'Quelle'),fontsize=9)
        a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.set_facecolor('#dddddd'); a.set_xlabel('x [mm]'); a.set_ylabel('y [mm]')
        if mp is not None: plt.colorbar(mp,ax=a,fraction=0.04)
    a=ax[-1]; Jm=None
    for L,J in net.J.items(): Jm=J if Jm is None else np.maximum(Jm,J)
    a.imshow(np.where(Jm>0,Jm,np.nan),extent=ext,cmap='inferno',vmin=0,vmax=max(0.5,np.nanpercentile(Jm[Jm>0],99.5)))
    a.plot([v[0] for v in net.d['vias']],[v[1] for v in net.d['vias']],'c.',ms=2)
    a.set_title('Flächenstromdichte, Maximum über die Lagen [A/mm] (Vias cyan)',fontsize=9)
    a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.set_facecolor('#bbbbbb'); plt.colorbar(a.images[0],ax=a,fraction=0.04)
    fig.suptitle(TIT[tag]+', 20 °C. Koordinaten relativ zum Platinenursprung',fontsize=11); fig.tight_layout()
    fig.savefig(os.path.join(HERE,FN[tag]+'.png'),dpi=100); plt.close(fig)
for t in nets: draw(t)
print('Bilder geschrieben')
