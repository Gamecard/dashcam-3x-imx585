#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dashcam – kleine Kameraplatine – Fertigungsdaten JLCPCB, Entwurf 3 (07.12.2026)

  jlc PLATINE ZIELORDNER   -> jlcpcb_bom.csv + jlcpcb_cpl.csv (Routinen aus fertigung.py, Teileliste Entwurf 3)
  selbst ZIELORDNER        -> selbst_bestuecken.csv (THT und nicht von JLC bestückte Teile: Lüfterbuchse J12)
"""
import csv
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_e3 as KE         # noqa: E402
import kamera as K             # noqa: E402
import teile_haupt as TH       # noqa: E402
import importlib.util          # noqa: E402

# fertigung.py dieses Ordners ausdrücklich laden: „import fertigung“ fände zuerst die gleichnamige Datei der Hauptplatine
_spec = importlib.util.spec_from_file_location("fertigung_kamera", HIER / "fertigung.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def selbst(ziel):
    T = K.bauteile()
    zeilen = [(t.ref, t.wert, t.mpn, t.lcsc, t.bestueckung, t.bem) for t in T
              if t.fp and t.in_bom and t.bestueckung != TH.HERSTELLER]
    with open(Path(ziel) / "selbst_bestuecken.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Referenz", "Wert", "MPN", "LCSC", "Bestückung", "Bemerkung"])
        w.writerows(zeilen)
    print(f"Selbst zu bestücken: {', '.join(z[0] for z in zeilen) or '–'}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "jlc":
        F.jlc(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == "selbst":
        selbst(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)
