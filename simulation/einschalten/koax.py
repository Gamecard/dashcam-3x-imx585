# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Koax-Betrieb mit POC_12V aus 5V_SYS (Aufwärtswandler) gegen USB-C: Belastung von 5V_SYS (LT8645S, 8 A) und Verhalten
bei Einbrüchen. Die Koaxkameras gehen als gleichwertige Konstantleistung an 5V_SYS ein (modell.koax_last).
Die Variante „POC_12V aus VIN_SCHUTZ mit Abwärtswandler“ (Entwurf 5) ist quasistatisch erledigt (../koax/).
Ergebnis: koax.json + Bilder lauf/U_*.png, lauf/KS_*.png"""
import sys, os, json
from multiprocessing import Pool
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from modell import lauf, stufe

os.makedirs(os.path.join(HIER, "lauf"), exist_ok=True)
os.chdir(os.path.join(HIER, "lauf"))

SPITZE = dict(pk0=0.60, pk1=0.65, s0=0.60, s1=0.62, w0=0.60, w1=0.64)


def dip(v0, vlow, t0, dur, tend, e=1e-3, er=5e-3):
    return [(0, 0), (2e-3, 0), (3e-3, v0), (t0, v0), (t0 + e, vlow), (t0 + dur, vlow), (t0 + dur + er, v0), (tend, v0)]


LANG = dict(tmax=50e-6, tstep=100e-6, lin=True)
LAUF = {}
for art, kw in (("U", {}), ("KS", dict(koax="boost"))):
    LAUF[f"{art}_A_12v6"] = (0.8, dict(pwl=stufe(12.6), cap0=0.0, **SPITZE, **kw))
    LAUF[f"{art}_Bedarf_12v6"] = (0.8, dict(pwl=stufe(12.6), ilim5=15.0, cap0=0.0, **SPITZE, **kw))
    LAUF[f"{art}_Bedarf_9v_E"] = (0.8, dict(pwl=stufe(9.0), ilim5=15.0, p_cam=2.0, fan=0.25, cap0=0.0, **SPITZE, **kw))
    LAUF[f"{art}_E_9v_worst"] = (0.8, dict(pwl=stufe(9.0), p_cam=2.0, fan=0.25, **SPITZE, **kw))
    LAUF[f"{art}_F4_6v_100ms"] = (1.3, dict(pwl=dip(12.6, 6.0, 1.0, 0.1, 1.3), **kw))
    LAUF[f"{art}_F6_6v_1s"] = (3.0, dict(pwl=dip(12.6, 6.0, 1.0, 1.0, 3.0), **LANG, **kw))
    LAUF[f"{art}_F7_5v_100ms"] = (1.3, dict(pwl=dip(12.6, 5.0, 1.0, 0.1, 1.3), **kw))
    LAUF[f"{art}_F9_8v_1s"] = (3.0, dict(pwl=dip(12.6, 8.0, 1.0, 1.0, 3.0), **LANG, **kw))
    LAUF[f"{art}_F10_7v_1s"] = (3.0, dict(pwl=dip(12.6, 7.0, 1.0, 1.0, 3.0), **LANG, **kw))


def fenster(t, x, a, b):
    m = (t >= a) & (t <= b)
    return x[m]


def eins(name):
    try:
        return _eins(name)
    except Exception as e:                       # ein Lauf ohne Daten soll die übrigen nicht verwerfen
        return dict(name=name, fehler=repr(e)[:200])


def _eins(name):
    tend, kw = LAUF[name]
    t, v, r = lauf(name, tend, **kw)
    koax = kw.get("koax")
    res = dict(name=name, art=koax or "usb", t_ende=float(t[-1]))
    # Kamera-Eingang: USB-C -> cn (Kabelende vor dem Kamera-Eingang), Koax -> cn = VIN_KAM hinter der Diode
    if name.split("_")[1].startswith("F"):
        dur = 0.1 if "100ms" in name else 1.0
        a, b = 1.0, 1.0 + dur + 0.3
    else:
        a, b = 0.55, tend
    res["v5_min"] = float(fenster(t, v["v5"], a, b).min())
    if not koax:
        res["cam1_min"] = float(fenster(t, v["cn1"], a, b).min())
        res["cam3_min"] = float(fenster(t, v["cn3"], a, b).min())
        res["cam_aus"] = bool(min(res["cam1_min"], res["cam3_min"]) < 3.8)
    else:
        res["cam_aus"] = bool(fenster(t, v["v5"], a, b).min() < 2.7)     # Aufwärtswandler aus
    res["i_ein_max"] = float(fenster(t, v["ibus"], a, b).max())
    res["i5_max"] = float(fenster(t, v["io5"], a, b).max())
    res["cm5_neustart"] = bool(fenster(t, v["mo"], a, b).min() < 0.5)
    # Bild
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)
    ax[0].plot(t, v["kl"], label="KL30 (Stecker)")
    ax[0].plot(t, v["vsch"], label="VIN_SCHUTZ")
    ax[0].set_ylabel("V"); ax[0].legend(fontsize=8, loc="lower left"); ax[0].grid(alpha=0.3)
    ax[1].plot(t, v["v5"], label="5V_SYS")
    if not koax:
        ax[1].plot(t, v["cn1"], label="Kamera 1 Eingang (2 m)")
        ax[1].plot(t, v["cn3"], label="Kamera 3 Eingang (5 m)")
        ax[1].axhline(3.8, color="r", ls="--", lw=0.8, label="Kamera aus (TPS62933)")
    else:
        ax[1].axhline(2.7, color="r", ls="--", lw=0.8, label="Aufwärtswandler aus")
    a2 = ax[1].twinx()
    a2.plot(t, v["io5"], color="0.5", lw=0.8)
    a2.set_ylabel("Strom LT8645S (A)", color="0.4")
    ax[1].set_ylabel("V"); ax[1].set_xlabel("s"); ax[1].legend(fontsize=8, loc="lower left"); ax[1].grid(alpha=0.3)
    titel = {"usb": "Kameras über USB-C (5V_SYS, TPS2051C)", "boost": "Koax: POC_12V aus 5V_SYS (Aufwärtswandler)"}[res["art"]]
    fig.suptitle(f"{name}: {titel}", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{name}.png", dpi=110)
    plt.close(fig)
    return res


if __name__ == "__main__":
    namen = sys.argv[1:] or list(LAUF)
    with Pool(min(8, len(namen))) as p:
        erg = p.map(eins, namen)
    alt = {}
    pfad = os.path.join(HIER, "koax.json")
    if os.path.exists(pfad):
        alt = json.load(open(pfad))
    for r in erg:
        alt[r["name"]] = r
    json.dump(alt, open(pfad, "w"), indent=1, ensure_ascii=False)
    for r in erg:
        if "fehler" in r:
            print(f"{r['name']:22s} FEHLER {r['fehler']}")
            continue
        print(f"{r['name']:22s} 5V min {r['v5_min']:.2f}  Kamera1 min {r.get('cam1_min', float('nan')):.2f}  "
              f"Kamera3 min {r.get('cam3_min', float('nan')):.2f}  {'AUS' if r['cam_aus'] else 'läuft':5s}  "
              f"Eingang max {r['i_ein_max']:.2f} A  5V-Strom max {r['i5_max']:.2f} A  CM5-Neustart {r['cm5_neustart']}")
