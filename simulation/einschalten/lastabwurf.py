# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Load-Dump-Impulse (ISO 16750-2 Prüfung A/B, vereinfacht als Exponentialimpuls) und ISO 7637-2 Impulse 1/2a auf den Eingang.
Eingang seit Entwurf 4: D2 SMBJ100A + D9 SMBJ20A (positiv ab 111 V, negativ ab −22 V) -> LTC4368-1 mit Q1/Q7 BSC093N15NS5 Rücken an
Rücken (Abschalten über 40 V, Wiedereinschalten 32 ms nach Rückkehr) -> D1 SMBJ40A, 14 µF Keramik + 2 × 22 µF Hybrid -> LT8645S.
Die kurzen ISO-7637-2-Impulse rechnet impulse.py (fein aufgelöst, nur Eingangsteil). Ausgabe: lastabwurf.json + PNG."""
import sys, os, json, numpy as np
from multiprocessing import Pool
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from modell import lauf, BASIS
os.makedirs(os.path.join(HIER, "lauf"), exist_ok=True); os.chdir(os.path.join(HIER, "lauf"))
T0 = 0.5


def impuls(us, td, tend, tr=10e-3, ub=12.6):
    tau = td / np.log(10)          # td = Zeit bis auf 10 % des Spitzenwerts
    p = [(0, 0), (2e-3, 0), (3e-3, ub), (T0, ub), (T0 + tr, us)]
    for t in np.concatenate([np.linspace(0.002, 0.2, 20), np.linspace(0.25, 1.2, 20)]):
        p.append((T0 + tr + t * td / 0.4, ub + (us - ub) * np.exp(-t * td / 0.4 / tau)))
    p.append((tend, ub))
    return p


FAELLE = {"L1_87V_2R_400ms": (87, 2.0, 0.4), "L2_87V_0R5_40ms": (87, 0.5, 0.04), "L3_87V_4R_400ms": (87, 4.0, 0.4),
          "L4_35V_1R_400ms_PruefungB": (35, 1.0, 0.4), "L5_24V_Fremdstart": (24, 0.1, 0.4),
          "L6_101V_0R5_400ms_haerteste_Ecke": (101, 0.5, 0.4), "L7_79V_0R5_400ms": (79, 0.5, 0.4)}
# ISO 7637-2 (12-V-System): Impuls 1 -150 V / 10 Ω / 2 ms, Impuls 2a +112 V / 2 Ω / 50 µs (je Anstieg 1 µs)
KURZ = {"P1_minus150V_10R_2ms": (-150, 10.0, 2e-3), "P2a_112V_2R_50us": (112, 2.0, 50e-6)}


TK = 0.05   # Kurzimpulse 50 ms nach Einschalten (LT8645S läuft, CM5-Last noch nicht): spart Rechenzeit bei 0,5-µs-Schritten


def kurzimpuls(us, td, tend, ub=13.5):
    p = [(0, 0), (2e-3, 0), (3e-3, ub), (TK, ub), (TK + 1e-6, ub + us)]
    for k in np.linspace(0.05, 3, 30):
        p.append((TK + 1e-6 + k * td, ub + us * np.exp(-k * np.log(10))))
    p.append((tend, ub))
    return p


def eins(a):
    n, (us, ri, td) = a
    kurz = n in KURZ
    t0 = TK if kurz else T0       # Kurzimpulse: nur Abschaltphase (Wiedereinschalten zeigen L1–L7)
    tend = TK + 0.005 if kurz else T0 + 0.01 + td * 1.3 + 0.05
    pwl = kurzimpuls(us, td, tend) if kurz else impuls(us, td, tend)
    kw = dict(pwl=pwl, rs=ri, tmax=(0.5e-6 if kurz else 50e-6), tm0=(1.2 if kurz else 0), uv_aus=(-1.0 if kurz else 4.0),   # Kurzimpulse: Schalter ab t=0 ein (Einschaltvorgang zeigen L1–L7)
              cap0=2.6, p_run=2.0, p_cam=0.6, cams=(0.4, 9, 9), ssd_idle=0.1, fan=0.05, t_wl=9)
    t, v, r = lauf(n, tend, **kw)
    vs, kl = v["vsch"], v["kl"]
    m = t > t0 - 0.002
    it = np.maximum(0, vs - BASIS["tvs_vbr"]) / BASIS["tvs_rd"]
    ii = np.maximum(0, kl - BASIS["tin_vbr"]) / BASIS["tin_rd"]
    dt = np.diff(t, prepend=t[0])
    aus = m & (v["tm"] < 1)
    res = dict(Us=us, Ri=ri, td_s=td, KL_max_V=round(float(kl[m].max()), 1), KL_min_V=round(float(kl[m].min()), 1),
               VSCH_max_V=round(float(vs[m].max()), 2), VSCH_min_V=round(float(vs[m].min()), 2),
               E_D1_J=round(float(np.sum((vs * it * dt)[m])), 3), I_D1_max_A=round(float(it.max()), 2),
               E_D2_J=round(float(np.sum((np.abs(kl) * ii * dt)[m])), 3), I_D2_max_A=round(float(ii.max()), 2),
               Q1_VDS_max_V=round(float((kl - vs)[m].max()), 1), Q7_VDS_max_V=round(float((vs - kl)[m].max() + 0.7), 1),
               Schalter_aus_ms=round(float(np.sum(dt[aus]) * 1e3), 1),
               v5_min_V=round(float(v["v5"][m].min()), 3), v5_max_V=round(float(v["v5"][m].max()), 3))
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    ax[0].plot(t, v["kl"], label="KL30 (Platine)"); ax[0].plot(t, vs, label="VIN_SCHUTZ (hinter dem Schalter)"); ax[0].set_ylabel("Spannung [V]"); ax[0].legend(); ax[0].grid(alpha=.3)
    ax[1].plot(t, v["v5"], label="5V_SYS"); ax[1].plot(t, v["tm"], label="Schalter-Zeitglied (>1 = ein)"); ax[1].legend(); ax[1].grid(alpha=.3)
    for a_ in ax: a_.set_xlabel("Zeit [s]")
    fig.suptitle(n, fontsize=9); fig.tight_layout(); fig.savefig(f"{n}.png", dpi=90); plt.close(fig)
    return n, res


if __name__ == "__main__":
    with Pool(7) as p:
        out = dict(p.map(eins, list(FAELLE.items())))
    for k, v in out.items(): print(k, v)
    json.dump(out, open(os.path.join(HIER, "lastabwurf.json"), "w"), indent=1)
