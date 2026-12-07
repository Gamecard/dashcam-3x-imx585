# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Szenarien Einschalten / Hochlauf / Einbruch / Last. Ergebnis: ergebnis.json + PNG je Szenario (Ordner lauf/)."""
import sys, os, json, numpy as np
from multiprocessing import Pool
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import modell
from modell import lauf, stufe, BASIS

os.makedirs(os.path.join(HIER, "lauf"), exist_ok=True)
os.chdir(os.path.join(HIER, "lauf"))

SPITZE = dict(pk0=0.60, pk1=0.65, s0=0.60, s1=0.62, w0=0.60, w1=0.64)   # alle Spitzen gleichzeitig (Worst Case)


def dip(v0, vlow, t0, dur, tend, e=1e-3, er=5e-3):
    return [(0, 0), (2e-3, 0), (3e-3, v0), (t0, v0), (t0 + e, vlow), (t0 + dur, vlow), (t0 + dur + er, v0), (tend, v0)]


def ausfall(v0, t0, tend):
    return [(0, 0), (2e-3, 0), (3e-3, v0), (t0, v0), (t0 + 20e-6, 0), (tend, 0)]


PARK = dict(p_run=2.0, t_run=0.5, p_cam=0.6, cams=(0.4, 0.45, 9), ssd_idle=0.10, i_sys33=0.12, g10r=0.25, g18r=0.12,
            fan=0.05, t_wl=9)
KALT = dict(cap0=0.0)   # Erstinbetriebnahme: Superkondensator leer
LAUF = {   # name: (tend, kwargs)
    "A_12v6_gestaffelt": (0.8, dict(pwl=stufe(12.6), **KALT, **SPITZE)),
    "A2_12v6_hart_gesteckt": (0.05, dict(pwl=stufe(12.6, tr=20e-6), **KALT)),
    "A3_12v6_Kondensator_voll": (0.05, dict(pwl=stufe(12.6), cap0=2.6)),
    "Bedarf_12v6": (0.8, dict(pwl=stufe(12.6), ilim5=15.0, **KALT, **SPITZE)),
    "Bedarf_9v_E": (0.8, dict(pwl=stufe(9.0), ilim5=15.0, p_cam=2.0, fan=0.25, **KALT, **SPITZE)),
    "B_12v6_gleichzeitig": (0.3, dict(pwl=stufe(12.6), **KALT, t_cm=0.02, cams=(0.02, 0.02, 0.02), t_wl=0.02, t_gm=0.02, t_run=0.04,
                                      pk0=0.10, pk1=0.15, s0=0.10, s1=0.12, w0=0.10, w1=0.14)),
    "C_9v_kaltstart": (0.8, dict(pwl=stufe(9.0), **KALT, **SPITZE)),
    "D_14v4_laden": (0.8, dict(pwl=stufe(14.4), **KALT, **SPITZE)),
    "E_9v_worst": (0.8, dict(pwl=stufe(9.0), **KALT, p_cam=2.0, fan=0.25, **SPITZE)),
    "E2_8v_worst": (0.8, dict(pwl=stufe(8.0), **KALT, p_cam=2.0, fan=0.25, **SPITZE)),
    "F1_einbruch_park_6v_100ms": (1.6, dict(pwl=dip(12.6, 6.0, 1.0, 0.1, 1.6), **PARK)),
    "F2_einbruch_park_6v_1s": (3.0, dict(pwl=dip(12.6, 6.0, 1.0, 1.0, 3.0), tmax=50e-6, tstep=100e-6, lin=True, **PARK)),
    "F3_einbruch_park_6v_3s": (5.5, dict(pwl=dip(12.6, 6.0, 1.0, 3.0, 5.5), tmax=50e-6, tstep=100e-6, lin=True, **PARK)),
    "F4_einbruch_fahrt_6v_100ms": (1.3, dict(pwl=dip(12.6, 6.0, 1.0, 0.1, 1.3))),
    "F6_einbruch_fahrt_6v_1s": (3.0, dict(pwl=dip(12.6, 6.0, 1.0, 1.0, 3.0), tmax=50e-6, tstep=100e-6, lin=True)),
    "F7_einbruch_fahrt_5v_100ms": (1.3, dict(pwl=dip(12.6, 5.0, 1.0, 0.1, 1.3))),
    "F8_einbruch_fahrt_4v5_100ms": (1.3, dict(pwl=dip(12.6, 4.5, 1.0, 0.1, 1.3))),
    "F5_einbruch_park_9v_1s": (3.0, dict(pwl=dip(12.6, 9.0, 1.0, 1.0, 3.0), tmax=50e-6, tstep=100e-6, lin=True, **PARK)),
}
LAUF_HALTE = {}  # unten: Ausfall KL30 mit reiner 5V_SYS-Last; D = Datenblattkurve MAX38888, M = altes Mittelstrom-Modell (2,0 A) zum Vergleich
for P in (1.0, 1.5, 2.0, 3.0, 3.5, 4.0):
    for csc in (25.0, 20.0):
        LAUF_HALTE[f"H_{P:.1f}W_{csc:.0f}F"] = (1.0 + 60.0, dict(pwl=ausfall(12.6, 1.0, 61.0), p_idle=P, p_run=P, t_cm=0.02, t_run=0.5,
            cams=(99, 99, 99), t_wl=99, t_gm=99, g10b=0.01, g10r=0, g18b=0.01, g18r=0, ssd_idle=0.01, i_sys33=0.01, fan=0.0, csc=csc, tmax=5e-6, tstep=2e-3, lin=True))
for P in (2.0, 3.0, 4.0):
    LAUF_HALTE[f"HM_{P:.1f}W_25F"] = (31.0, dict(pwl=ausfall(12.6, 1.0, 31.0), p_idle=P, p_run=P, t_cm=0.02, t_run=0.5, puf_kurve=0,
        cams=(99, 99, 99), t_wl=99, t_gm=99, g10b=0.01, g10r=0, g18b=0.01, g18r=0, ssd_idle=0.01, i_sys33=0.01, fan=0.0, csc=25.0, tmax=5e-6, tstep=2e-3, lin=True))


LAUF["G1_ausfall_mcu_versorgung"] = (1.3, dict(pwl=ausfall(12.6, 1.0, 1.3), **PARK))
for P in (2.0, 3.0, 4.0):   # Empfindlichkeit: Mittelstrom nur 1,25 A statt 2,0 A (Spitze 2,5 A / 2, pessimistische Lesart der Recherche)
    LAUF_HALTE[f"HL_{P:.0f}W_25F"] = (31.0, dict(pwl=ausfall(12.6, 1.0, 31.0), p_idle=P, p_run=P, t_cm=0.02, t_run=0.5,
        cams=(99, 99, 99), t_wl=99, t_gm=99, g10b=0.01, g10r=0, g18b=0.01, g18r=0, ssd_idle=0.01, i_sys33=0.01, fan=0.0, csc=25.0, ilim_puf=1.25, tmax=5e-6, tstep=2e-3, lin=True))


def first(t, m):
    return float(t[m][0]) if m.any() else None


def messen(name, t, v):
    r = {}
    ib = v["ibus"]
    r["Spitze_Eingangsstrom_A"] = float(ib.max())
    s = t < 0.012
    r["Spitze_Eingangsstrom_vor_12ms_A"] = float(ib[s].max())
    r["VSCH_max_V"] = float(v["vsch"].max())
    for k, th, lab in (("v5", 4.5, "t_5V_SYS>4,5V"), ("vm2", 3.0, "t_3V3_M2>3,0V"), ("v33", 3.0, "t_3V3_SYS>3,0V"), ("v10", 0.95, "t_1V0>0,95V"),
                       ("v18", 1.7, "t_1V8>1,7V"), ("vwl", 3.0, "t_3V3_WLAN>3,0V"), ("cv1", 4.5, "t_CAM1_VBUS>4,5V"), ("cv2", 4.5, "t_CAM2_VBUS>4,5V"),
                       ("cv3", 4.5, "t_CAM3_VBUS>4,5V")):
        x = first(t, v[k] > th)
        r[lab + "_ms"] = None if x is None else round(x * 1e3, 2)
    r["Vcap_Ende_V"] = float(v["cs"][-1])
    r["v5_min_V"] = float(v["v5"][t > 0.046].min()) if name.startswith(("A", "B", "C", "D", "E", "Bedarf")) else float(v["v5"][t > 0.9].min())
    return r


def fenster(t, v, a, b):
    m = (t >= a) & (t <= b)
    return dict(I_max=float(v["ibus"][m].max()), I_min=float(v["ibus"][m].min()), io5_max=float(v["io5"][m].max()),
                v5_min=float(v["v5"][m].min()), vsch_min=float(v["vsch"][m].min()), vm2_min=float(v["vm2"][m].min()),
                v33_min=float(v["v33"][m].min()), vwl_min=float(v["vwl"][m].min()), cn1_min=float(v["cn1"][m].min()),
                cn3_min=float(v["cn3"][m].min()), v10_min=float(v["v10"][m].min()), v18_min=float(v["v18"][m].min()))


def bild(name, t, v, fen):
    fig, ax = plt.subplots(3, len(fen), figsize=(6.5 * len(fen), 9), squeeze=False)
    for j, (a, b) in enumerate(fen):
        m = (t >= a) & (t <= b); x = t[m] * 1e3
        A = ax[0][j]; A.plot(x, v["kl"][m], label="KL30 (Platine)"); A.plot(x, v["vsch"][m], label="VIN_SCHUTZ"); A.set_ylabel("Spannung [V]"); A.legend(fontsize=8)
        A = ax[1][j]
        for k, l in (("v5", "5V_SYS"), ("vm2", "3V3_M2"), ("v33", "3V3_SYS"), ("vwl", "3V3_WLAN"), ("cv1", "CAM1_VBUS"), ("cn3", "Kamera 3 am Kabelende")):
            A.plot(x, v[k][m], label=l, lw=1.0)
        A.set_ylabel("Spannung [V]"); A.legend(fontsize=7, ncol=2)
        A = ax[2][j]; A.plot(x, v["ibus"][m], label="Eingangsstrom KL30"); A.plot(x, v["io5"][m], "--", label="LT8645S Ausgangsstrom")
        A.plot(x, v["ipuf"][m], ":", label="MAX38888 Ausgangsstrom"); A.set_ylabel("Strom [A]"); A.set_xlabel("Zeit [ms]"); A.legend(fontsize=7)
        for r in ax[:, j]: r.grid(alpha=.3)
        ax[0][j].set_title(f"{name} ({a*1e3:.0f}–{b*1e3:.0f} ms)", fontsize=9)
    fig.tight_layout(); fig.savefig(f"{name}.png", dpi=95); plt.close(fig)


def eins(a):
    name, (tend, kw) = a
    t, v, r = lauf(name, tend, **kw)
    res = messen(name, t, v)
    fen = [(0, 0.03), (0.0, tend)] if name.startswith(("A", "B", "C", "D", "E")) else [(0.9, min(tend, 2.0)), (0.0, tend)]
    if name.startswith(("A_", "C", "D", "E", "Bedarf")):
        res["Spitzenfenster"] = fenster(t, v, 0.605, 0.65)
        res["Aufnahme_vor_Spitze"] = fenster(t, v, 0.54, 0.595)
        fen = [(0, 0.03), (0.38, 0.56), (0.58, 0.7)]
    if name.startswith(("A2", "A3")):
        fen = [(0, 0.03), (0.0, tend)]
    if name.startswith("B_"):
        res["Spitzenfenster"] = fenster(t, v, 0.105, 0.15)
        fen = [(0, 0.03), (0.0, 0.3)]
    if name.startswith("G1") and t[-1] > 1.01:
        mm = t > 1.0
        for lab, th in (("VSCH<6,92V", 6.92), ("VSCH<5,5V", 5.5), ("VSCH<4,0V", 4.0), ("VSCH<3,0V", 3.0), ("VSCH<1,0V", 1.0)):
            x = first(t[mm] - 1.0, v["vsch"][mm] < th)
            res["t_" + lab + "_ms"] = None if x is None else round(x * 1e3, 2)
        res["v5_min_nach_Ausfall"] = float(v["v5"][mm].min())
        fen = [(0.995, 1.05), (0.995, 1.3)]
    if name.startswith("F") and t[-1] < 1.2:
        res["abgebrochen_bei_s"] = float(t[-1])
    elif name.startswith("F"):
        d = float(name.split("_")[-1].replace("ms", "e-3").replace("s", "")) if name.endswith("ms") else float(name.split("_")[-1][:-1])
        w = (t > 1.0) & (t < 1.0 + d + 0.3)
        res["v5_min_Einbruch_V"] = float(v["v5"][w].min())
        res["vcap_vor_V"] = float(v["cs"][np.argmin(abs(t - 0.99))]); res["vcap_nach_V"] = float(v["cs"][w][-1]) if False else float(v["cs"][np.argmin(abs(t - (1.0 + d + 0.3)))])
        res["vcap_min_V"] = float(v["cs"][w].min())
        res["t_v5_unter_3V6_ms"] = float(np.sum(np.diff(t, prepend=t[0])[w & (v["v5"] < 3.6)]) * 1e3)
        res["CM5_unter_3V3_(Modell-Brownout)"] = bool(v["mo"][w].min() < 0.5)
        res["pr_max"] = float(v["pr"][w].max())
        res["Ibus_waehrend"] = float(v["ibus"][(t > 1.0 + 0.01) & (t < 1.0 + d)].max())
        res["VSCH_Neustart_V"] = float(v["vsch"][t > 1.0 + d + 0.02].min())
        fen = [(0.95, 1.0 + 0.05), (0.0, tend)]
    bild(name, t, v, fen)
    return name, res


def halte(a):
    name, (tend, kw) = a
    t, v, r = lauf(name, tend, **kw)
    m = t > 1.0
    tt = t[m] - 1.0; v5 = v["v5"][m]
    res = dict(P=kw["p_run"], C=kw["csc"], ilim_puf=kw.get("ilim_puf", 2.0))
    for th in (4.0, 3.6, 3.3):
        x = first(tt, v5 < th)
        res[f"t_unter_{th}V_s"] = None if x is None else round(x, 3)
    res["t_v5_unter_4V5_s"] = first(tt, v5 < 4.5)
    res["v5_nach_1s"] = float(np.interp(1.0, tt, v5))
    res["vcap_nach_1s"] = float(np.interp(1.0, tt, v["cs"][m]))
    res["vcap_Ende"] = float(v["cs"][-1])
    res["i_puf_max"] = float(v["ipuf"][m].max())
    res["Preserve"] = first(tt, v["pr"][m] > 0.5)
    res["vcap_bei_3V6_V"] = None if res["t_unter_3.6V_s"] is None else float(np.interp(res["t_unter_3.6V_s"], tt, v["cs"][m]))
    # Energie aus dem Kondensator (ideal, ohne ESR): 0,5*C*(Vcap_vor^2 - Vcap_bei_3V6^2)
    return name, res, (tt[::5].tolist(), v5[::5].tolist(), v["cs"][m][::5].tolist())


if __name__ == "__main__":
    nur = sys.argv[1:]
    pfad = os.path.join(HIER, 'ergebnis_' + os.environ.get('TAG', 'alle') + '.json')
    out = {}
    hs = {}
    with Pool(12) as p:
        jobs = [(k, w) for k, w in LAUF.items() if not nur or any(k.startswith(x) for x in nur)]
        for n, r in p.map(eins, jobs):
            out[n] = r; print(n, json.dumps(r)[:900], flush=True)
        json.dump(out, open(pfad, 'w'), indent=1, default=float)
        hj = [(k, w) for k, w in LAUF_HALTE.items() if not nur or any(k.startswith(x) for x in nur)]
        for n, r, kurve in p.map(halte, hj):
            out[n] = r; hs[n] = kurve; print(n, json.dumps(r), flush=True)
    json.dump(out, open(pfad, "w"), indent=1, default=float)
    if hs:
        fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
        for n, (tt, v5, vc) in hs.items():
            if n.startswith("H_") and n.endswith("_25F"):
                ax[0].plot(tt, v5, label=n[2:-4]); ax[1].plot(tt, vc, label=n[2:-4])
        ax[0].axhline(3.6, color="r", ls=":"); ax[0].text(0.1, 3.65, "CM5 min 3,6 V", color="r", fontsize=8)
        ax[0].set_xlim(0, 60); ax[0].set_ylim(0, 5.2); ax[0].set_xlabel("Zeit nach KL30-Ausfall [s]"); ax[0].set_ylabel("5V_SYS [V]")
        ax[1].set_xlim(0, 60); ax[1].set_xlabel("Zeit nach KL30-Ausfall [s]"); ax[1].set_ylabel("Spannung Superkondensator (innen) [V]")
        ax[0].legend(title="Last an 5V_SYS, 25 F"); ax[1].legend(title="Last an 5V_SYS, 25 F")
        for a in ax: a.grid(alpha=.3)
        fig.tight_layout(); fig.savefig(os.path.join(HIER, "lauf", "halten_verlauf.png"), dpi=95)
