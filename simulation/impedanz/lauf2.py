# SPDX-License-Identifier: GPL-3.0-or-later
"""Ergänzung: bei fester Breite den Mittenabstand für den Sollwert suchen (Breite bleibt, Abstand wird enger/weiter)."""
import json
from multiprocessing import Pool
from feld import Z
J = [(0.20, c) for c in (0.32, 0.34, 0.36, 0.38)] + [(0.25, c) for c in (0.34, 0.36, 0.38, 0.40, 0.42)]
def f(a):
    w, c = a; return w, c, round(float(Z(w, round(c - w, 4), t=0.035, mask=0.015)[0]), 1)
if __name__ == "__main__":
    with Pool(9) as p: r = p.map(f, J)
    json.dump(r, open("lauf2.json", "w")); [print(x) for x in r]
