# SPDX-License-Identifier: GPL-3.0-or-later
"""Differenzielle Impedanz der Dashcam-Leitungspaare (Außenlage, Bezug Nachbarlage, Lötstopplack).
Stackup JLC04161H-7628: Prepreg 0,2104 mm, εr 4,4. Eingabe als Breite / MITTENABSTAND (Abstand zwischen den Leiterachsen),
der Feldlöser (feld.py) rechnet mit dem Spalt s = Mittenabstand - Breite.
Ausgabe: lauf.json (Ist-Werte, Streuung über Kupferdicke/Lötstopplack, Kurven für Sollbreite)."""
import json, numpy as np
from multiprocessing import Pool
from feld import Z

IST = [  # Name, Breite, Mittenabstand, Platine
    ("Haupt MIPI-CSI", 0.20, 0.45, "Haupt"), ("Haupt GMSL2", 0.20, 0.45, "Haupt"),
    ("Haupt PCIe", 0.25, 0.45, "Haupt"), ("Haupt USB", 0.25, 0.45, "Haupt"),
    ("Kamera MIPI/GMSL2 (kamera.py/routing_kamera.py: W 0,20, Spalt 0,30)", 0.20, 0.50, "Kamera"),
    ("Kamera Netzklasse (kamera.py NETZKLASSEN: 0,20 / Spalt 0,15)", 0.20, 0.35, "Kamera"),
]
VAR = [(0.035, 0.015), (0.035, 0.0), (0.045, 0.015), (0.045, 0.0)]   # Kupferdicke, Lötstopplack über Kupfer


def f(a):
    kind, w, c, t, m = a
    z, ee = Z(w, round(c - w, 4), t=t, mask=m)
    return a, float(z), float(ee) ** 2


if __name__ == "__main__":
    jobs = [("ist", w, c, t, m) for _, w, c, _ in IST for t, m in VAR]
    W = [round(x, 2) for x in np.arange(0.10, 0.381, 0.02)]
    jobs += [("kurve", w, c, 0.035, 0.015) for c in (0.45, 0.50) for w in W]
    with Pool(16) as p:
        res = p.map(f, jobs)
    out = {"ist": {}, "kurve": {}}
    for (kind, w, c, t, m), z, ee in res:
        if kind == "ist":
            out["ist"].setdefault(f"{w}/{c}", {})[f"{t}/{m}"] = (round(z, 1), round(ee, 2))
        else:
            out["kurve"].setdefault(str(c), []).append((w, round(z, 2)))
    json.dump(out, open("lauf.json", "w"), indent=1)
    for k, v in out["ist"].items():
        print(k, v)
    for c, v in out["kurve"].items():
        print(c, v)
