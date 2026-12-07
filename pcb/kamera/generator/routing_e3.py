#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – kleine Kameraplatine (Front/Heck): Routing Entwurf 3 (07.12.2026)

  vorbereiten NETZLISTE          -> Platine aus der Platzierung, feste Leitungen, DSN für Freerouting
  freerouting JAR DSN SES UMG N  -> N Netzreihenfolgen, beste SES
  fertigstellen SES              -> SES einlesen, GND-Flächen, Leistungsflächen, Stitching, Nachbindung

Der Kern (CSI, GMSL, Koax, Versorgung am MAX96717, Kennung) kommt unverändert aus routing_kamera.feste_paare(). Dazu:
  - ESD-Dioden: D14/D15 schräg an der TX1-Leitung (Pad 1 auf der Leitung, Pad 2 mit eigenem GND-Via), D16 unter dem
    Koax-Koppelkondensator (Pad 2 in die Masselasche der FAKRA-Buchse) – wie auf der Innenraumplatine
  - MFP5/MFP6 (Pins 21/22, Kontroll-LED): Die Pins liegen zwischen den CSI-Paaren D1 und D0 eingeschlossen. Je ein
    kurzer Stich nach Osten auf ein Via in der Tasche zwischen den Paaren; von dort verlegt der Autorouter unten weiter.
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_e3 as KE             # noqa: E402
import layout_e3 as LE             # noqa: E402
import kamera as K                 # noqa: E402
import layout_kamera as L          # noqa: E402
import routing_basis as RB         # noqa: E402
import routing_kamera as R         # noqa: E402

RB.NETZKLASSEN = K.NETZKLASSEN
R.FESTE_GND |= {"R140", "R144", "C114", "J3"}     # J3: im 1. Lauf blieb die Masse an J3 Pin 4 als Insel übrig
VIA_D, VIA_BOHR = R.VIA_D, R.VIA_BOHR
_kern = R.feste_paare
_pad_hindernisse = RB.pad_hindernisse
SCHRAEG = ("D14", "D15")            # um 45° gedrehte Dioden: Pads als vier kleine Quadrate statt der großen Hülle


def pad_hindernisse(board):
    """Wie routing_basis.pad_hindernisse, aber die Pads schräg gesetzter Bauteile nicht als achsparallele Hülle
    (die reicht 0,19 mm über das Pad hinaus und meldet die Nachbarleitung des Paares fälschlich als zu nah).
    Wie routing_innen.pad_hindernisse."""
    import math
    import pcbnew
    aus = _pad_hindernisse(board)
    ox, oy = RB.URSPRUNG
    for fp in board.GetFootprints():
        if fp.GetReference() not in SCHRAEG:
            continue
        w = math.radians(fp.GetOrientationDegrees())
        ax, ay = math.cos(w), -math.sin(w)
        qx, qy = -ay, ax
        for p in fp.Pads():
            if not p.IsOnLayer(pcbnew.F_Cu):
                continue
            bb = p.GetBoundingBox()
            r = (pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetTop()) - oy,
                 pcbnew.ToMM(bb.GetRight()) - ox, pcbnew.ToMM(bb.GetBottom()) - oy)
            netz = p.GetNetname()
            aus = [e for e in aus if not (e[2] == netz and all(abs(a - b) < 1e-6 for a, b in zip(e[0], r)))]
            cx, cy = pcbnew.ToMM(p.GetPosition().x) - ox, pcbnew.ToMM(p.GetPosition().y) - oy
            for k in (-0.21, -0.07, 0.07, 0.21):
                mx, my = cx + k * qx, cy + k * qy
                aus.append(((mx - 0.14, my - 0.14, mx + 0.14, my + 0.14), {"F"}, netz))
    return aus


RB.pad_hindernisse = pad_hindernisse


def feste_paare(Ku, pp):
    wege = _kern(Ku, pp)

    def v(netz, pts, w=0.2, lage="F"):
        Ku.zug(pts, w, netz, lage)

    def via(netz, p):
        Ku.via_setzen(p, netz, VIA_D, VIA_BOHR)

    # ---------------- ESD-Dioden an TX1 (schräg) und am Koax ----------------
    w = 0.70710678
    for ref, netz, seite in (("D14", "USBC_TX1_P", +1), ("D15", "USBC_TX1_N", -1)):
        c1, c2 = pp(ref, "1"), pp(ref, "2")
        nx, ny = (-w, w) if seite > 0 else (w, -w)
        p0 = (round(c1[0] - 0.1 * nx, 4), round(c1[1] - 0.1 * ny, 4))            # Punkt auf der Leitung
        Ku.zug([p0, c1], R.W_PAAR, netz, "F")
        g = (round(c2[0] + 0.62 * nx, 3), round(c2[1] + 0.62 * ny, 3))
        v("GND", [c2, g], 0.25)
        via("GND", g)
    c14b, d16a, d16b = pp("C14", "2"), pp("D16", "1"), pp("D16", "2")
    v("KOAX_SIG", [c14b, d16a])
    v("GND", [d16b, (d16b[0], d16b[1] + 0.75)], 0.3)                               # in die Masselasche von J4
    # ---------------- MFP5/MFP6 aus der Tasche zwischen den CSI-Paaren D1 und D0 ----------------
    p21, p22 = pp("U1", "21"), pp("U1", "22")
    va, vb = (21.25, p21[1]), (22.0, p22[1])
    v("LED_DIM_N", [p21, va], 0.15)
    via("LED_DIM_N", va)
    v("LED_HELL_N", [p22, vb], 0.15)
    via("LED_HELL_N", vb)
    return wege


R.feste_paare = feste_paare

if __name__ == "__main__":
    R.main()
