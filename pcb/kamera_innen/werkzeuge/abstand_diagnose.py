#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Feste Leitungen der Innenraum-Kameraplatine: zu jedem Abstandsbefund das störende Pad/Segment/Via mit Abstand nennen.
Aufruf (nach werkzeuge/umg.sh): python3 werkzeuge/abstand_diagnose.py ausgabe/dashcam-kamera-innen.net"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "generator"))
import routing_innen as RI      # noqa: E402
import pcbnew                   # noqa: E402
R, RB, L, K = RI.R, RI.RB, RI.L, RI.K
board, fps, netinfo, nets = L.platine_mit_bauteilen(sys.argv[1], Path(__import__("tempfile").gettempdir()) / "diag.kicad_pcb")
ox, oy = L.URSPRUNG


def pp(ref, pin):
    q = fps[ref].FindPadByNumber(pin).GetPosition()
    return (round(pcbnew.ToMM(q.x) - ox, 4), round(pcbnew.ToMM(q.y) - oy, 4))


Ku = RB.Kupfer()
R.feste_paare(Ku, pp)
pads = RB.pad_hindernisse(board)
ka = RB.klassen_abstand
for i, s in enumerate(Ku.seg):
    a, b, w, n, ly = s["a"], s["b"], s["w"], s["netz"], s["lage"]
    for pr, lg, pn in pads:
        if pn != n and ly in lg:
            d = RB._rs(a, b, pr) - w / 2
            if d < max(0.15, ka(n), ka(pn)) - 0.001:
                print(f"Bahn {n} {ly} {a}-{b}: Pad {pn} {tuple(round(x, 2) for x in pr)} Abstand {d:.3f}")
    for j, o in enumerate(Ku.seg):
        if j != i and o["netz"] != n and o["lage"] == ly:
            d = RB._ss(a, b, o["a"], o["b"]) - w / 2 - o["w"] / 2
            if d < max(0.15, ka(n), ka(o["netz"])) - 0.001 and i < j:
                print(f"Bahn {n} {ly} {a}-{b}: Bahn {o['netz']} {o['a']}-{o['b']} Abstand {d:.3f}")
    for o in Ku.via:
        if o["netz"] != n:
            d = RB._ps(o["p"], a, b) - w / 2 - o["d"] / 2
            if d < max(0.15, ka(n), ka(o["netz"])) - 0.001:
                print(f"Bahn {n} {ly} {a}-{b}: Via {o['netz']} {o['p']} Abstand {d:.3f}")
for i, v in enumerate(Ku.via):
    for pr, lg, pn in pads:
        if pn != v["netz"]:
            d = RB._rp(v["p"], pr) - v["d"] / 2
            if d < max(0.15, ka(v["netz"]), ka(pn)) - 0.001:
                print(f"Via {v['netz']} {v['p']}: Pad {pn} {tuple(round(x, 2) for x in pr)} Abstand {d:.3f}")
    for j, o in enumerate(Ku.via):
        if j > i:
            d = RB._pp(v["p"], o["p"])
            if (o["netz"] != v["netz"] and d < v["d"] / 2 + o["d"] / 2 + 0.149) or d < v["bohr"] / 2 + o["bohr"] / 2 + 0.25:
                print(f"Via {v['netz']} {v['p']}: Via {o['netz']} {o['p']} Mittenabstand {d:.3f}")
print("fertig:", len(Ku.seg), "Segmente,", len(Ku.via), "Vias")
