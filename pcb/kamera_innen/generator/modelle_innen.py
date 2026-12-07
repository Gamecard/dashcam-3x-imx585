# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Eigene 3D-Modelle der Innenraum-Kameraplatine (KiCad liefert dazu keins). Nur Box-Körper (KiCad-VRML)."""
import modelle as MO


def gh15():
    """JST GH SM15B-GHS-TB, liegende Stiftwanne 15-pol., Raster 1,25: Wanne 22,0 breit (Datenblatt B), Körper im
    Footprint y −1,65…2,5, Steckgesicht zur +y-Seite; Höhe ca. 4,2 (gesteckt 4,35 laut Datenblatt). Lötfahnen hinten,
    Haltebleche seitlich."""
    M = MO.Modell("JST_GH_SM15B_echt", "JST GH SM15B-GHS-TB")
    k, innen = (0.93, 0.90, 0.80), (0.25, 0.24, 0.22)
    b, y0, y1, h, w = 22.0, -1.65, 2.5, 4.2, 0.6
    ym, t = (y0 + y1) / 2, y1 - y0
    M.quader(0, y0 + 0.5, 0, b, 1.0, h, k)                         # Rückwand mit Stiftträger
    M.quader(0, ym, 0, b, t, w, k)                                 # Boden
    M.quader(0, ym, h - w, b, t, w, k)                             # Decke
    for x in (-b / 2 + w / 2, b / 2 - w / 2):
        M.quader(x, ym, 0, w, t, h, k)                             # Seitenwände
    M.quader(0, y0 + 1.03, w, b - 2 * w, 0.06, h - 2 * w, innen)   # dunkler Grund des Steckraums
    M.quader(0, y1 - 0.9, h, 7.0, 1.2, 0.25, k)                    # Rastnase oben
    for i in range(15):
        x = -8.75 + 1.25 * i
        M.quader(x, (y0 + 1.0 + y1 - 0.6) / 2, 1.9, 0.3, y1 - y0 - 1.6, 0.3, MO.ZINN)   # Stift im Steckraum
        M.quader(x, y0 - 0.55, 0, 0.35, 1.3, 0.25, MO.ZINN)        # Lötfahne hinten
    for x in (-10.6, 10.6):
        M.quader(x, 1.35, 0, 0.5, 2.6, 1.6, MO.ZINN)               # Halteblech
    return M.schreiben()
