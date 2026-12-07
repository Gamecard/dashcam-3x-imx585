# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Verhaltensmodell der Dashcam-Hauptplatine (Stromversorgung) -> ngspice-Netzliste + Lauf.

Alle Bauteilwerte aus pcb/hauptplatine/generator/teile_haupt.py (nicht aus KONZEPT.md/TEILELISTE.md, die abweichen).
Gemittelte Modelle (keine Schaltperiode): Regler = Strombegrenzung, Regelbandbreite, Soft-Start, UVLO, Wirkungsgrad.
Mit „ANNAHME“ markierte Werte stehen nicht im Code und sind nicht gegen das Datenblatt geprüft.
"""
import subprocess, os, numpy as np

# ---------------- Werte aus dem Code ----------------
# U4 LT8645S (seit 05.12. abends, vorher TPS54560B): R14/R15 200k/49k9 (Vref 0,97 V) -> 4,86 V;
# EN/UV 1,00 V steigend / 0,96 V fallend, R11/R12 243k/68k -> Start 4,57 V / Stopp 4,39 V
V5SET = 0.97 * (1 + 200 / 49.9)
UV5_R, UV5_F = 1.01 * (1 + 243 / 68.0), 0.965 * (1 + 243 / 68.0)   # Datenblatt: EN steigend 1,01 V (0,95–1,07), Hysterese 45 mV
# U5 MAX38888: R21/R22 3M57/499k, R23/R24/R25 1M74/365k/499k, R20 20k (ISET)
VBK = 0.5 * (1 + 3570 / 499)            # Backup-Regelspannung 4,08 V
VCHG = 0.56 * (1 + 3570 / 499)          # Laden erst darüber 4,57 V
VCMAX = 0.5 * (1 + (1740 + 365 + 499) / 499)   # 2,61 V
VPRE_IN = 0.475 / ((365 + 499) / (1740 + 365 + 499))   # Preserve (Abschaltung) 1,43 V
VPRE_OUT = 0.5 / ((365 + 499) / (1740 + 365 + 499))    # Wiederfreigabe 1,51 V
# U6 TPS62933 3V3_M2: R30/R31 47k/15k; C33 22n -> Soft-Start 3,2 ms (wie in einem früheren Entwurf)
VM2SET = 0.8 * (1 + 47 / 15)
TSS_M2 = 0.8 * 22e-9 / 5.5e-6
# TLV62569 (U7 WLAN, U8 3V3_SYS: 68k/15k; U31 1V0: 10k/15k; U32 1V8: 20k/10k; Vref 0,6 V)
V33SET = 0.6 * (1 + 68 / 15)
V10SET = 0.6 * (1 + 10 / 15)
V18SET = 0.6 * (1 + 20 / 10)

BASIS = dict(
    pwl=None, tend=1.0,
    rs=0.08, lc=3e-6, ron_fet=24.0e-3,         # ANNAHME: Batterie + 3 m Kabelbaum + Sicherung 0,08 Ω, 3 µH; Schalter: 2 × BSC093N15NS5 (je max. 10,5 mΩ bei 8 V) + Messwiderstand 3 mΩ
    ov_ein=40.0, uv_aus=4.0, t_ein=0.032,       # LTC4368-1: OV steigend 40 V, UV fallend 4,0 V (Teiler 1,4M/180k/20k), Wiedereinschalten nach 32 ms (22–45 ms)
    tin_vbr=112.0, tin_rd=10.5, tin_neg=23.2, tin_rdn=0.43,   # D2 SMBJ100A + D9 SMBJ20A gegeneinander vor dem Schalter: positiv ab 111 V + 1 V (Rd ≈ 10,5 Ω), negativ ab 22,2 V + 1 V (Rd ≈ 0,43 Ω)
    c_hyb=44e-6, esr_hyb=0.04,                  # C4/C13: 2 × 22 µF Hybrid-Polymer (je 80 mΩ) hinter dem Schalter
    tvs_vbr=44.4, tvs_rd=1.66,                  # D1 SMBJ40A hinter dem Schalter: Vbr 44,4–49,1 V (hier Minimum), Klemmung 64,5 V bei 9,3 A -> Rd ≈ 1,66 Ω
    ilim5=9.5, tss5=5.0e-3, eta5=0.93,          # LT8645S: untere Schalter-Stromgrenze 8,5–13,5 A (Mittelwert-Grenze ANNAHME 9,5 A), Soft-Start C14 10 nF ≈ 5 ms, Wirkungsgrad Datenblattkurve
    puf_kurve=1,                                # MAX38888 Backup: max. ISYS über VCAP aus Datenblatt-Kurve toc12 (VSYS 4,2 V, 3 % Regelung, abgelesen: 1,5 V 0,10 A / 2,0 V 0,45 A / 2,5 V 0,83 A)
    csc=25.0, esr=0.03, ilim_puf=2.0, ichg=0.4, eta_puf=0.90, cap0=2.6,   # 25 F Ø 16 (Tecate TPL-25/16X26F: 28 mΩ bei 1 kHz), ANNAHME: Mittel-Entladestrom 2,0 A (Spitze 2,5 A minus halbe Welligkeit), Laden 0,4 A
    t_cm=0.25, p_idle=3.0, p_run=8.0, t_run=0.5, pk0=9, pk1=9, p_peak=12.5,   # CM5: Boot 3 W, Aufnahme 8 W, Spitze 12,5 W (2,5 A)
    cams=(0.40, 0.45, 0.50), p_cam=1.5, rcab=(0.35, 0.35, 0.80), ilim_cam=1.0, # Kameras je 1,5 W; Kabel 2/2/5 m
    ssd_idle=0.30, ssd_pk=2.5, s0=9, s1=9,        # SSD 3,3 V: Ruhe 0,3 A, Spitze 2,5 A im Fenster s0..s1
    t_wl=0.55, wl_idle=0.35, wl_pk=1.0, w0=9, w1=9,   # WLAN 3,3 V
    t_gm=0.30, g10b=0.10, g10r=0.65, g18b=0.05, g18r=0.28, fan=0.20, i_sys33=0.25, i_ao=0.005,
    kamera_ein=True, nur_cm5_p=None,
    # Koax-Betrieb: koax=None -> Kameras über USB-C (TPS2051C). koax="boost" -> alle drei Kameras über Koax, POC_12V aus
    # 5V_SYS mit Aufwärtswandler (Wirkungsgrad eta_poc). Die Koax-Strecke (eFuse 0,106 Ω, PoC-Drosseln 2 × (0,71 + 0,76) Ω,
    # Kabel rcoax, Diode M7) wird quasistatisch gerechnet (siehe ../koax/speisung_quasistatisch.py: Kamera-C überbrückt nur
    # ca. 0,2 ms) und geht als gleichwertige Konstantleistung an 5V_SYS ein. Die Variante „POC_12V aus VIN_SCHUTZ mit
    # Abwärtswandler“ (Entwurf 5) braucht kein Zeitmodell: unter KL30 7,3–8 V gibt es keinen Arbeitspunkt (Kameras aus).
    koax=None, rcoax=(0.7, 0.7, 1.75), eta_poc=0.88,
)


def koax_last(P, k):
    """Leistung, die Kamera k über Koax an POC_12V (12,29 V) zieht: i · (12,29 − i·R − Vd(i)) = p_cam (stabile Lösung)."""
    import math
    # Entwurf 5b: TPS61175 180k/20k -> 12,29 V; eFuse ILIM 150 k, RON ≈ 0,25 Ω (Datenblatt: 195 mΩ bei 100 k, 367 mΩ
    # bei 250 k; ANNAHME interpoliert); PoC-Drosseln beider Platinen 2 × (0,71 + 0,76) Ω
    v, r = 1.229 * (1 + 180 / 20), 0.25 + 2 * (0.71 + 0.76) + P["rcoax"][k]
    i = P["p_cam"] / v
    for _ in range(100):
        vd = 1.9 * 0.02585 * math.log(1 + i / 2e-9) + 0.08 * i
        i = P["p_cam"] / (v - i * r - vd)
    return v * i


def koax_teil(P):
    """Netzliste: drei Kameras über Koax als Konstantleistung an 5V_SYS (Aufwärtswandler, aus unter 2,7 V)."""
    c = P["cams"]
    s = "\n* ---- Kameras über Koax: POC_12V aus 5V_SYS (Aufwärtswandler), gleichwertige Last je Kamera\n"
    s += "* Knoten der USB-Kameras (für die gemeinsame Ausgabe) ohne Funktion auf 0 V\n"
    s += "".join(f"Rleer_{n} {n} 0 1k\n" for n in ("cv1", "cv2", "cv3", "cn1", "cn3"))
    for k in range(3):
        pk = koax_last(P, k) / P["eta_poc"]
        s += (f"Bkx{k+1} v5 0 I = {pk:.4f}/max(v(v5),2)*min(1,max(0,(time-{c[k]+2e-3:.6g})/200u))*"
              f"min(1,max(0,(v(v5)-2.7)/0.2))\n")
    return s


def netz(name, **kw):
    P = dict(BASIS); P.update(kw)
    pw = " ".join(f"{t:.7g} {v:.7g}" for t, v in P["pwl"])
    c = P["cams"]
    cam = ""
    for k in range(3 if not P.get("koax") else 0):
        cam += f"""
* ---- Kamera {k+1}: TPS2051C (Ron 0,09 Ω, Grenze {P['ilim_cam']} A, Anstieg 0,5 ms), Kabel, Kamera = Konstantleistung + Eingangs-C
Ven{k+1} enc{k+1} 0 PWL(0 0 {c[k]:.6g} 0 {c[k]+0.5e-3:.6g} 1)
Bsw{k+1} v5 cv{k+1} I = v(enc{k+1})*{P['ilim_cam']}*tanh(max(0,v(v5)-v(cv{k+1}))/0.09/{P['ilim_cam']})
Xcv{k+1} cv{k+1} cb C0=10u vk=4.2
Rcab{k+1} cv{k+1} cn{k+1} {P['rcab'][k]}
Xcc{k+1} cn{k+1} cb C0=24u vk=4.2
Bcam{k+1} cn{k+1} 0 I = {P['p_cam']}/max(v(cn{k+1}),1.0)*min(1,max(0,(time-{c[k]+2e-3})/200u))*min(1,max(0,(v(cn{k+1})-2.8)/0.4))
Rlc{k+1} cn{k+1} 0 10Meg
"""
    return f"""* {name}
.options method=gear reltol=1e-2 trtol=10 abstol=1e-9 vntol=1e-5 itl4=200 gmin=1e-10
* ---- Kondensator mit DC-Bias-Abschlag C0/(1+(V/vk)^2)
.subckt cb n C0=1u vk=10
C1 n 0 q = '{{C0}}*{{vk}}*atan(v(n)/{{vk}})'
.ends
* ---- Buck (gemittelt): UVLO, EN, Soft-Start, Tastgradgrenze, Stromgrenze, Regelbandbreite fc, Wirkungsgrad
.subckt buck vin vout en io vset=5 tss=3.2m ilim=3.6 rd=0.16 dmax=0.98 eta=0.92 uvr=3.7 uvf=3.4 cout=50u fc=40k iq=1m
BS  ls 0 I = -1n*1e5*( ((v(vin)>{{uvr}} && v(en)>1.21)?1:0)*(1-v(ls)) - ((v(vin)<{{uvf}} || v(en)<1.1)?1:0)*v(ls) )
Cls ls 0 1n
BSS ss 0 I = -1u*( v(ls)>0.5 ? (v(ss)<{{vset}}+0.4 ? {{vset}}/{{tss}} : 0) : -1e5*v(ss) )
Css ss 0 1u
Bvt vt 0 V = min(min(v(ss),{{vset}}), {{dmax}}*v(vin)-v(iof)*{{rd}}) - v(vout)
Bii ii 0 I = -1u*( v(ls)>0.5 ? ( ((v(io)>={{ilim}} && v(vt)>0) || (v(io)<=0 && v(vt)<0)) ? 0 : 6.2832*{{fc}}*{{cout}}*6.2832*4k*v(vt) ) : -1e5*v(ii) )
Cii ii 0 1u
Bio io 0 V = v(ls)>0.5 ? max(0,min({{ilim}}, 6.2832*{{fc}}*{{cout}}*v(vt) + v(ii))) : 0
Rio io iof 1k
Cio iof 0 1n
Bo  0 vout I = v(io)
Bi  vin 0 I = v(ls)>0.5 ? ({{iq}} + v(vout)*v(io)/({{eta}}*max(v(vin),2))) : 0
.ends
* ---- MAX38888 Superkondensator-Backup (gemittelt): Backup-Regelung auf VBK, Mittelstromgrenze an der Kondensatorseite,
*      Preserve-Abschaltung (Latch), Laden mit festem Mittelstrom bis VCMAX. Kondensator mit ESR.
.subckt puf sys cap csv=10 esr=0.09 ilim={P['ilim_puf']} ichg={P['ichg']} eta={P['eta_puf']} cap0={P['cap0']}
Csc cs 0 {{csv}} ic={{cap0}}
Resr cs cap {{esr}}
Cp cap 0 22u
BPR pr 0 I = -1n*1e5*( ((v(cap)<{VPRE_IN:.4f})?1:0)*(1-v(pr)) - ((v(cap)>{VPRE_OUT:.4f})?1:0)*v(pr) )
Cpr pr 0 1n
Bio io 0 V = (1-v(pr))*min(max(0,30*({VBK:.4f}-v(sys))), {P['puf_kurve']} > 0.5 ? pwl(v(cap), 0,0, 1.2,0, 1.5,0.10, 2.0,0.45, 2.5,0.83, 2.7,0.98, 4,1.5) : {{eta}}*{{ilim}}*max(v(cap),0.3)/max(v(sys),2))
Rio io iof 1k
Cio iof 0 1n
Bout sys 0 I = -v(iof)
Bcp  cap 0 I = v(iof)*max(v(sys),2)/({{eta}}*max(v(cap),0.3)) - (v(sys)>{VCHG:.4f} ? {{ichg}}*min(1,max(0,({VCMAX:.4f}-v(cs))/0.03)) : 0)
Bchs sys 0 I = (v(sys)>{VCHG:.4f} ? v(cap)*{{ichg}}*min(1,max(0,({VCMAX:.4f}-v(cs))/0.03))/({{eta}}*max(v(sys),3)) : 0)
.ends
* ---- Quelle: Bordnetz + Kabelbaum + Sicherung
Vq q 0 PWL({pw})
Rs q q1 {P['rs']}
Lc q1 q2 {P['lc']}
Rd q2 q3 10m
Vi q3 kl 0
Cn kl 0 100n
* ---- D2 SMBJ100A + D9 SMBJ20A am Eingang (unsymmetrisch, stückweise Vbr + Rd)
Btin kl 0 I = (v(kl)>{P['tin_vbr']}) ? (v(kl)-{P['tin_vbr']})/{P['tin_rd']} : ((v(kl)<-{P['tin_neg']}) ? (v(kl)+{P['tin_neg']})/{P['tin_rdn']} : 0)
* ---- U2 LTC4368-1 + Q1/Q7 Rücken an Rücken: OV/UV schaltet in µs ab, Wiedereinschalten erst nach 32 ms gültigem Fenster;
*      eingeschaltet leitet der Schalter in beide Richtungen (Rückstromschwelle der -1: 14–19 A, hier nicht nachgebildet)
Bflt flt 0 V = ((v(kl)>{P['ov_ein']}) || (v(kl)<{P['uv_aus']})) ? 1 : 0
Ctm tm 0 1u IC={P.get('tm0', 0)}
Btm 0 tm I = (v(flt)>0.5) ? -v(tm)*0.1 : ((v(tm)<1.2) ? 1e-6/{P['t_ein']} : 0)
*      Gate-Anstieg 35 µA in ca. 7 nF -> Einschalten weich über einige ms (hier Leitwert-Rampe über 6,4 ms, kubisch)
Bq kl vsch I = (v(flt)<0.5) ? (v(kl)-v(vsch))/{P['ron_fet']}*pwr(min(1,max(0,(v(tm)-1)/0.2)),3) : 0
* ---- TVS D1 SMBJ40A (stückweise: Vbr + Rd) und Sammelkondensatoren C3/C10/C11 4,7 µF 100 V X7S 1210
Btvs vsch 0 I = (v(vsch)>{P['tvs_vbr']}) ? (v(vsch)-{P['tvs_vbr']})/{P['tvs_rd']} : 0
Xcin vsch cb C0=14.1u vk=25
Xcin2 vsch cb C0=0.4u vk=60
Rhy vsch hy {P['esr_hyb']}
Chy hy 0 {P['c_hyb']}
* ---- U3 LM2936 / Wachhalter: Dauerverbrauch am Eingang (ANNAHME)
Bao vsch 0 I = {P['i_ao']}*min(1,max(0,v(vsch)/2))
* ---- U4 LT8645S -> 5V_SYS
Ven5 en5 0 3.3
Xu4 vsch v5 en5 io5 buck vset={V5SET:.4f} tss={P['tss5']} ilim={P['ilim5']} rd=0.06 dmax=0.99 eta={P['eta5']} uvr={UV5_R:.3f} uvf={UV5_F:.3f} cout=88u fc=60k iq=0.1m
Xc16 v5 cb C0=88u vk=8
Xcs v5 cb C0=100u vk=8
* ---- U5 MAX38888 + C23 Superkondensator
Xu5 v5 cap puf csv={P['csc']} esr={P['esr']}
* ---- U6 TPS62933 -> 3V3_M2 (EN offen = immer ein), SSD
Xu6 v5 vm2 en5 io2 buck vset={VM2SET:.4f} tss={TSS_M2} ilim=3.6 rd=0.16 dmax=0.98 eta=0.92 uvr=3.7 uvf=3.4 cout=66u fc=50k
Xc34 vm2 cb C0=66u vk=10
Cssd vm2 0 30u
Bssd vm2 0 I = ({P['ssd_idle']} + {P['ssd_pk']}*min(1,max(0,(time-{P['s0']})/50u))*min(1,max(0,({P['s1']}-time)/50u)))*min(1,max(0,(v(vm2)-2.7)/0.2))
* ---- U8 TLV62569 -> 3V3_SYS (EN an 5V_SYS)
Xu8 v5 v33 v5 io3 buck vset={V33SET:.4f} tss=0.8m ilim=2.5 rd=0.2 dmax=0.98 eta=0.90 uvr=2.5 uvf=2.2 cout=20u fc=50k iq=0.05m
Xc40 v33 cb C0=20u vk=4.2
Bs33 v33 0 I = {P['i_sys33']}*min(1,max(0,v(v33)/2.5))
* ---- U31 1V0_GMSL / U32 1V8_GMSL (EN an 5V_SYS), MAX96724 ab t_gm aktiv
Xu31 v5 v10 v5 io10 buck vset={V10SET:.4f} tss=0.8m ilim=2.5 rd=0.2 dmax=0.98 eta=0.88 uvr=2.5 uvf=2.2 cout=20u fc=50k iq=0.05m
Xc150 v10 cb C0=20u vk=4.2
Bg10 v10 0 I = ({P['g10b']} + {P['g10r']}*min(1,max(0,(time-{P['t_gm']})/50u)))*min(1,max(0,v(v10)/0.8))
Xu32 v5 v18 v5 io18 buck vset={V18SET:.4f} tss=0.8m ilim=2.5 rd=0.2 dmax=0.98 eta=0.90 uvr=2.5 uvf=2.2 cout=20u fc=50k iq=0.05m
Xc153 v18 cb C0=20u vk=4.2
Bg18 v18 0 I = ({P['g18b']} + {P['g18r']}*min(1,max(0,(time-{P['t_gm']})/50u)))*min(1,max(0,v(v18)/1.5))
* ---- U7 TLV62569 -> 3V3_WLAN (EN = WLAN_PWREN vom CM5), M.2-E-Karte
Bwen wen 0 V = time>{P['t_wl']} ? 3.3 : 0
Xu7 v5 vwl wen io7 buck vset={V33SET:.4f} tss=0.8m ilim=2.5 rd=0.2 dmax=0.98 eta=0.90 uvr=2.5 uvf=2.2 cout=20u fc=50k iq=0.05m
Xc37 vwl cb C0=20u vk=4.2
Bwl vwl 0 I = ({P['wl_idle']} + {P['wl_pk']}*min(1,max(0,(time-{P['w0']})/50u))*min(1,max(0,({P['w1']}-time)/50u)))*min(1,max(0,v(vwl)/2.5))*min(1,max(0,(time-{P['t_wl']+0.002})/50u))
* ---- Lüfter (J9, direkt an 5V_SYS, nicht schaltbar)
Bfan v5 0 I = {P['fan']}*min(1,max(0,v(v5)-1))
* ---- CM5 (Konstantleistung, Start-Latch; Abschaltung unter 3,3 V = Brown-out)
Bmo mo 0 I = -1n*1e5*( ((time>{P['t_cm']} && v(v5)>4.0)?1:0)*(1-v(mo)) - (v(v5)<3.3?1:0)*v(mo) )
Cmo mo 0 1n
Bpm v5 0 I = (v(mo)>0.5 ? ( {P['p_idle']} + ({P['p_run']}-{P['p_idle']})*min(1,max(0,(time-{P['t_run']})/50u)) + ({P['p_peak']}-{P['p_run']})*min(1,max(0,(time-{P['pk0']})/50u))*min(1,max(0,({P['pk1']}-time)/50u)) )/max(v(v5),2) : 0)*min(1,max(0,v(v5)-1))
{cam}
{koax_teil(P) if P.get("koax") else ""}
.ic v(xu5.cs)={P['cap0']}
Rl1 kl 0 1Meg
Rl2 vsch 0 1Meg
Rl3 v5 0 1Meg
Rl4 v33 0 1Meg
Rl5 vm2 0 1Meg
Rl6 q2 0 10Meg
Rl7 q1 0 10Meg
Rl8 cap 0 10Meg
Rl9 v10 0 1Meg
Rl10 v18 0 1Meg
Rl11 vwl 0 1Meg
.tran {P.get('tstep', 10e-6)} {P['tend']} 0 {P.get('tmax', 5e-6)} uic
.control
run
{'linearize' if P.get('lin') else ''}
set wr_vecnames
wrdata {name}.dat v(kl) v(vsch) v(tm) v(v5) v(v33) v(vm2) v(v10) v(v18) v(vwl) v(cv1) v(cv2) v(cv3) v(cn1) v(cn3) v(xu5.cs) v(cap) v(mo) i(Vi) v(io5) v(xu5.iof) v(xu5.pr)
.endc
.end
"""


SP = "kl vsch tm v5 v33 vm2 v10 v18 vwl cv1 cv2 cv3 cn1 cn3 cs cap mo ibus io5 ipuf pr".split()


OPTS = ["", "itl4=500 itl1=1000 itl2=300 cshunt=1e-15 rshunt=1e12", "METHOD_TRAP"]


def lauf(name, tend, **kw):
    """Lauf mit Rückfall auf andere Solver-Optionen, falls ngspice den Zeitschritt verliert (passiert bei harten Lastsprüngen)."""
    for opt in OPTS:
        txt = netz(name, tend=tend, **kw)
        if opt == "METHOD_TRAP":
            txt = txt.replace("method=gear", "method=trap")
        elif opt:
            txt = txt.replace("itl4=200", opt)
        open(f"{name}.cir", "w").write(txt)
        r = subprocess.run(["ngspice", "-b", f"{name}.cir"], capture_output=True, text=True)
        open(f"{name}.log", "w").write(r.stdout + r.stderr)
        if "too small" not in (r.stdout + r.stderr) and os.path.exists(f"{name}.dat"):
            break
    d = np.loadtxt(f"{name}.dat", skiprows=1)
    t = d[:, 0]
    if t[-1] < 0.999 * tend:
        print("WARNUNG: Lauf", name, "endet bei", t[-1], "statt", tend)
    v = {k: d[:, 2 * i + 1] for i, k in enumerate(SP)}
    os.remove(f"{name}.dat")
    return t, v, r


def stufe(v0, t0=2e-3, tr=1e-3, tend=2.0):
    return [(0, 0), (t0, 0), (t0 + tr, v0), (tend, v0)]
