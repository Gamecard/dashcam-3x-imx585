# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Eingangsteil allein, fein aufgelöst (Entwurf 4, 06.12.2026): ISO 7637-2 Impulse 1 und 2a, Load Dump 101 V,
schnelle Spannungsstufen am Bordnetz und Eingangsfilter-Stabilität.

Modell: Quelle + Ri + Leitung -> KL30 (C2 100 nF; D2 SMBJ100A und D9 SMBJ20A gegeneinander in Reihe: positiv ab 111 V,
negativ ab −22…−26 V) -> Schalter Q1/Q7 (2 × 10,5 mΩ, eingeschaltet in beide Richtungen leitend, ausgeschaltet offen)
-> Messwiderstand R16 3 mΩ -> VIN_SCHUTZ (Keramik 14,3 µF, 2 × 22 µF Hybrid mit je 80 mΩ, D1 SMBJ40A in beide
Richtungen, Last). Abschalten: KL30 > 40 V oder < 4 V nach t_uv (typ. 2,7 µs, ungünstig 7,4 µs: Datenblatt tD(FAST)
2/6 µs bei 2,2 nF plus Gate-Ladung 2 × 33 nC an 60/30 mA); Überstrom vorwärts/rückwärts nach t_oc (8/18 µs).
Wieder ein nach 32 ms mit weicher Gate-Rampe. VIN-Pin: R5 470 Ω, D7 SMBJ58CA, Pin-Strom bei negativer Spannung
2,5 mA bei −40 V (Datenblatt-Maximum). VGS_rueck = Spannung zwischen Gate (= VIN-Pin) und Source-Knoten (KL30 + 0,4 V)
bei negativem Eingang; muss unter der Schwelle des FET (min. 2,3 V heiß) bleiben.
TVS als Vbr + Rd. Ausgabe: impulse.json."""
import os, json, subprocess, numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HIER, "lauf"), exist_ok=True); os.chdir(os.path.join(HIER, "lauf"))
UB = 13.5
BASIS = dict(
    ri=10.0, lq=0.5e-6, ub=UB,
    d2_vbr=111.0, d2_rd=10.5,            # SMBJ100A: Vbr 111–123 V, 162 V bei 3,7 A
    d9_vbr=24.5 * 1.05, d9_rd=0.43,      # SMBJ20A: Vbr 22,2–24,5 V (hier Maximum, heiß +5 %), 32,4 V bei 18,5 A
    ron=0.021, rs=0.003,
    c_ker=14.3e-6, n_hyb=2, c_hyb=22e-6, esr_hyb=0.08, l_hyb=4e-9,
    t_uv=2.7e-6, t_oc=8e-6, i_vor=0.040 / 0.003, i_rueck=0.042 / 0.003,   # LTC4368-1: +40…60 mV, −42…−58 mV
    p_last=9.0, last_cpl=False, r5=470.0,
    schutz=True,                          # False: Schalter bleibt immer ein (zum Messen des Rückstroms)
)
# Impulse 3a/3b (±150–220 V, 50 Ω, 0,15 µs) nicht gerechnet: je Impuls < 0,1 mJ, C2 und die TVS begrenzen KL30.
FAELLE = {  # Art, Us über UB, td (auf 10 %), Anstieg, Parameter
    "P1_typisch":            ("puls", -150, 2e-3, 1e-6, dict()),
    "P1_unguenstig":         ("puls", -150, 2e-3, 1e-6, dict(t_uv=7.4e-6, t_oc=18e-6)),
    "P1_unguenstig_ohne_Hybrid": ("puls", -150, 2e-3, 1e-6, dict(t_uv=7.4e-6, t_oc=18e-6, n_hyb=0)),
    "P2a_plus112V_2R_50us":  ("puls", 112, 50e-6, 1e-6, dict(ri=2.0, t_uv=7.4e-6, t_oc=18e-6)),
    "P2a_typisch":           ("puls", 112, 50e-6, 1e-6, dict(ri=2.0)),
    "LD_101V_0R5_400ms":     ("puls", 101 - UB, 0.4, 5e-3, dict(ri=0.5)),
    # Stufe am Bordnetz (Sicherungskasten) über 3 m Leitung: größter Rückstrom durch den Schalter (Schutz abgeschaltet)
    "Stufe_minus0V5":        ("stufe", -0.5, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False)),
    "Stufe_minus2V":         ("stufe", -2.0, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False)),
    "Stufe_minus6V":         ("stufe", -6.0, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False)),
    "Stufe_minus3V":         ("stufe", -3.0, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False)),
    "Stufe_minus2V_ohne_Hybrid": ("stufe", -2.0, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False, n_hyb=0)),
    "Stufe_minus0V5_ohne_Hybrid": ("stufe", -0.5, 0, 1e-6, dict(ri=0.08, lq=3e-6, schutz=False, n_hyb=0)),
    # Eingangsfilter mit dem Wandler als Konstantleistungslast (Lastsprung 50 -> 100 %): klingt die Schwingung ab?
    "Filter_6V_40W":             ("filter", 0, 0, 0, dict(ub=6.0, ri=0.08, lq=3e-6, p_last=40.0, last_cpl=True, schutz=False)),
    "Filter_6V_40W_ohne_Hybrid": ("filter", 0, 0, 0, dict(ub=6.0, ri=0.08, lq=3e-6, p_last=40.0, last_cpl=True, schutz=False, n_hyb=0)),
    "Filter_6V_25W_ohne_Hybrid": ("filter", 0, 0, 0, dict(ub=6.0, ri=0.08, lq=3e-6, p_last=25.0, last_cpl=True, schutz=False, n_hyb=0)),
    "Filter_8V_25W_ohne_Hybrid": ("filter", 0, 0, 0, dict(ub=8.0, ri=0.08, lq=3e-6, p_last=25.0, last_cpl=True, schutz=False, n_hyb=0)),
}


def netz(n, art, us, td, tr, P):
    ub = P["ub"]
    t0 = 1e-3
    if art == "puls":
        tau = td / np.log(10)
        pts = [(0, ub), (t0, ub), (t0 + tr, ub + us)]
        for k in np.concatenate([np.linspace(0.02, 1, 25), np.linspace(1.1, 4, 15)]):
            pts.append((t0 + tr + k * td, ub + us * np.exp(-k * td / tau)))
        tend = t0 + tr + 4 * td + (0.06 if td > 0.01 else 0.3e-3)
        step = 0.2e-6 if td < 0.01 else 2e-6
    elif art == "stufe":
        pts = [(0, ub), (t0, ub), (t0 + tr, ub + us), (1, ub + us)]
        tend, step = t0 + 1.0e-3, 0.1e-6
    else:
        pts = [(0, ub), (1, ub)]
        tend, step = t0 + 4e-3, 0.2e-6
    pw = " ".join(f"{a:.9g} {b:.6g}" for a, b in pts)
    i0 = P["p_last"] / ub * (0.5 if art == "filter" else 1.0)
    # Anfangszustand eingeschwungen; beim Impuls liegt die Quelle bis t0 um den Abfall an Ri höher (Prüfling sieht UB)
    v0 = ub - i0 * (P["ri"] + P["ron"] + P["rs"]) if art != "puls" else ub
    if art == "puls":
        pts[0] = (0, ub + i0 * (P["ri"] + P["ron"] + P["rs"])); pts[1] = (t0, pts[0][1])
        pw = " ".join(f"{a:.9g} {b:.6g}" for a, b in pts)
    hyb = "".join(f"Lh{k} vs h{k}a {P['l_hyb']}\nRh{k} h{k}a h{k}b {P['esr_hyb']}\nCh{k} h{k}b 0 {P['c_hyb']} IC={v0:.4f}\n"
                  for k in range(P["n_hyb"]))
    if P["last_cpl"]:
        # Wandler: Konstantleistung, Regler-Bandbreite 40 kHz; Sprung von 50 auf 100 % bei t0
        last = (f"Bpl pl 0 V = {P['p_last']}*((time>{t0}) ? 1.0 : 0.5)/max(v(vs),2.0)\nRpl pl il 1k\n"
                f"Cpl il 0 {1/(2*np.pi*40e3*1e3):.4g} IC={i0:.4f}\nBl vs 0 I = v(il)\n")
    elif art == "puls":
        # Last erst nach dem Start zuschalten wäre unnötig: Widerstand, Quelle liefert den Strom über Ri -> Ri bis t0 überbrücken
        last = f"Bl vs 0 I = (v(vs)>0) ? v(vs)/{ub**2/P['p_last']:.4g} : 0\n"
    else:
        last = f"Rl vs 0 {v0**2/P['p_last']:.4g}\n"
    sch = 1 if P["schutz"] else 0
    return tend, step, f"""* {n}
Vq q 0 PWL({pw})
Rs q q1 {P['ri']}
Lc q1 kl {P['lq']} IC={i0:.4f}
C2 kl 0 100n IC={v0:.4f}
* D2 (SMBJ100A) + D9 (SMBJ20A) gegeneinander: positiv Vbr(D2) + 1 V, negativ Vbr(D9) + 1 V
Btv kl 0 I = (v(kl)>{P['d2_vbr']+1}) ? (v(kl)-{P['d2_vbr']+1})/{P['d2_rd']} : ((v(kl)<-{P['d9_vbr']+1}) ? (v(kl)+{P['d9_vbr']+1})/{P['d9_rd']} : 0)
* Schalter + Messwiderstand; Strom positiv von KL30 nach VIN_SCHUTZ
Bq kl sn I = (v(kl)-v(sn))/{P['ron']}*pwr(min(1,max(0,(v(tm)-1)/0.2)),3)*min(1,max(0,(1-v(za))*20))*min(1,max(0,(1-v(zb))*20))
Vis sn sm 0
Rsh sm vs {P['rs']}
* Fehler mit Laufzeit: Zeitglied läuft, solange die Bedingung anliegt, und schaltet nach t_uv bzw. t_oc ab
Cza za 0 1n IC=0
Bfa fa 0 V = {sch}*min(1, max(0,(v(kl)-40)/0.1) + max(0,(4-v(kl))/0.1))
Bza 0 za I = v(fa)*1e-9/{P['t_uv']}*min(1,max(0,(1.5-v(za))/0.05)) - (1-v(fa))*v(za)*1e-2
Czb zb 0 1n IC=0
Bfb fb 0 V = {sch}*min(1, max(0,(i(Vis)-{P['i_vor']})/0.2) + max(0,(-{P['i_rueck']}-i(Vis))/0.2))
Bzb 0 zb I = v(fb)*1e-9/{P['t_oc']}*min(1,max(0,(1.5-v(zb))/0.05)) - (1-v(fb))*v(zb)*1e-2
Baus aus 0 V = ((v(za)>1) || (v(zb)>1) || (v(tm)<0.99)) ? 1 : 0
Ctm tm 0 1u IC=1.25
Btm 0 tm I = ((v(za)>1) || (v(zb)>1)) ? -v(tm)*2 : 1e-6/0.032*min(1,max(0,(1.25-v(tm))/0.02))
* VIN_SCHUTZ
Cker vs 0 {P['c_ker']} IC={v0:.4f}
{hyb}{last}Bd1 vs 0 I = (v(vs)>44.4) ? (v(vs)-44.4)/1.66 : ((v(vs)<-0.75) ? (v(vs)+0.75)/0.03 : 0)
* VIN-Pin: R5, D7 SMBJ58CA (Vbr 64,4 V, Rd 3,5 Ω), Pin-Strom
R5 kl pin {P['r5']}
Cpin pin 0 150p IC={v0:.4f}
Bpin pin 0 I = (v(pin)>0) ? v(pin)/400k : v(pin)/16k
Bd7 pin 0 I = (abs(v(pin))>64.4) ? sgn(v(pin))*(abs(v(pin))-64.4)/3.5 : 0
.options method=gear reltol=1e-4 abstol=1e-9
.tran {step:.3g} {tend:.6g} 0 {step:.3g} uic
.control
run
set wr_vecnames
wrdata {n}.dat v(kl) v(vs) v(pin) i(Vis) v(aus)
.endc
.end
"""


def vgs_rueck(t, pin, kl):
    """Gate (= VIN-Pin) gegen Source-Knoten (KL30 + 0,4 V) bei negativem Eingang, über 2 µs gemittelt (die Flanke selbst
    überträgt die Gate-Kapazität von 5 nF, das Modell kennt sie nicht)."""
    tg = np.arange(t[0], t[-1], 0.2e-6)
    d = np.interp(tg, t, pin - kl - 0.4)
    k = np.interp(tg, t, kl)
    d = np.convolve(d, np.ones(10) / 10, mode="same")
    return round(float(d[k < -1].max()), 2) if (k < -1).any() else 0.0


if __name__ == "__main__":
    out = {}
    for n, (art, us, td, tr, kw) in FAELLE.items():
        P = dict(BASIS); P.update(kw)
        tend, step, txt = netz(n, art, us, td, tr, P)
        open(f"{n}.cir", "w").write(txt)
        r = subprocess.run(["ngspice", "-b", f"{n}.cir"], capture_output=True, text=True)
        if not os.path.exists(f"{n}.dat"):
            print(n, "FEHLER", r.stdout[-600:], r.stderr[-600:]); continue
        d = np.loadtxt(f"{n}.dat", skiprows=1); os.remove(f"{n}.dat")
        m = d[:, 0] > 0.9e-3
        t, kl, vs, pin, iq, aus = d[m, 0], d[m, 1], d[m, 3], d[m, 5], d[m, 7], d[m, 9]
        dt = np.diff(t, prepend=t[0])
        itv = np.where(kl > P["d2_vbr"] + 1, (kl - P["d2_vbr"] - 1) / P["d2_rd"],
                       np.where(kl < -(P["d9_vbr"] + 1), (kl + P["d9_vbr"] + 1) / P["d9_rd"], 0))
        i1 = np.where(vs > 44.4, (vs - 44.4) / 1.66, np.where(vs < -0.75, (vs + 0.75) / 0.03, 0))
        i7 = np.where(np.abs(pin) > 64.4, np.sign(pin) * (np.abs(pin) - 64.4) / 3.5, 0)
        c_uf = round((P["c_ker"] + P["n_hyb"] * P["c_hyb"]) * 1e6, 1)
        e = dict(Art=art, Ende_s=round(float(t[-1]), 6), C_uF=c_uf)
        if art == "filter":
            # Schwingung nach dem Lastsprung: Spitze-Spitze im ersten und im letzten Millisekunden-Fenster
            a = (t > 1.0e-3) & (t < 2.0e-3); b = t > t[-1] - 1.0e-3
            e.update(Ub=P["ub"], P_W=P["p_last"], Zin_Ohm=round(P["ub"] ** 2 / P["p_last"], 2),
                     Schwingung_Anfang_Vss=round(float(np.ptp(vs[a])), 3), Schwingung_Ende_Vss=round(float(np.ptp(vs[b])), 3),
                     VIN_SCHUTZ_min_V=round(float(vs.min()), 2), stabil=bool(np.ptp(vs[b]) < 0.5 * np.ptp(vs[a])))
        elif art == "stufe":
            e.update(Stufe_V=us, Last_A=round(P["p_last"] / P["ub"], 2),
                     Rueckstrom_max_A=round(float(-iq.min()), 2), Dauer_Rueckstrom_us=round(float(np.sum(dt[iq < -0.2]) * 1e6), 1),
                     loest_Variante_2_aus=bool(-iq.min() > 0.2 and np.sum(dt[iq < -0.2]) > 3e-6),
                     loest_Variante_1_aus=bool(-iq.min() > P["i_rueck"]))
        else:
            neg = kl < -1
            e.update(Us=us + UB if n.startswith("LD") else us, Ri=P["ri"], td_s=td, t_aus_us=round(P["t_uv"] * 1e6, 1),
                     KL30_max_V=round(float(kl.max()), 1), KL30_min_V=round(float(kl.min()), 1),
                     VIN_SCHUTZ_max_V=round(float(vs.max()), 2), VIN_SCHUTZ_min_V=round(float(vs.min()), 2),
                     Q1_VDS_max_V=round(float((kl - vs).max()), 1), Q7_VDS_max_V=round(float((vs - kl).max()), 1),
                     VIN_Pin_max_V=round(float(pin.max()), 1), VIN_Pin_min_V=round(float(pin.min()), 1),
                     VGS_rueck_max_V=vgs_rueck(t, pin, kl),
                     Strom_Schalter_max_A=round(float(iq.max()), 1), Strom_Schalter_min_A=round(float(iq.min()), 1),
                     E_TVS_KL30_J=round(float(np.sum(np.abs(kl * itv) * dt)), 4), I_TVS_KL30_max_A=round(float(np.abs(itv).max()), 2),
                     E_D1_J=round(float(np.sum(np.abs(vs * i1) * dt)), 5), I_D1_max_A=round(float(np.abs(i1).max()), 2),
                     E_D7_J=round(float(np.sum(np.abs(pin * i7) * dt)), 4), P_D7_max_W=round(float(np.abs(pin * i7).max()), 2),
                     E_R5_J=round(float(np.sum((kl - pin) ** 2 / P["r5"] * dt)), 4), P_R5_max_W=round(float(((kl - pin) ** 2 / P["r5"]).max()), 2),
                     Schalter_aus_ms=round(float(np.sum(dt[aus > 0.5]) * 1e3), 3))
        out[n] = e
        print(n, e)
    json.dump(out, open(os.path.join(HIER, "impulse.json"), "w"), indent=1)
