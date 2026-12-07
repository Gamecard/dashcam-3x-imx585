#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Innenraum-Kameraplatine – Fertigungsdaten JLCPCB (Entwurf 1, 07.12.2026)

  jlc PLATINE ZIELORDNER   -> jlcpcb_bom.csv + jlcpcb_cpl.csv (nutzt die Routinen der Kameraplatine, ../../kamera/generator/fertigung.py)
  status                   -> JLC-Status (Basic / Preferred / Extended) und Lager je LCSC-Nummer nach jlc_status.json
                              (jlcsearch.tscircuit.com, es werden nur die LCSC-Nummern gesendet)
  selbst ZIELORDNER        -> selbst_bestuecken.csv (THT und nicht von JLC bestückte Teile)
"""
import csv
import importlib.util
import json
import sys
import time
import urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_innen as KI      # noqa: E402
import kamera as K             # noqa: E402
import teile_haupt as TH       # noqa: E402

STATUS = HIER / "jlc_status.json"
_spec = importlib.util.spec_from_file_location("fertigung_kamera", KI.KAMERA / "fertigung.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
F.STATUS = STATUS


def status():
    T = K.bauteile()
    nummern = sorted({t.lcsc for t in T if t.lcsc and t.lcsc.startswith("C")})
    alt = json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}
    for n in nummern:
        url = f"https://jlcsearch.tscircuit.com/components/list.json?search={n}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pcb-generator"}), timeout=20) as r:
                d = json.load(r)
        except Exception as e:
            print(f"{n}: Fehler {e}")
            continue
        treffer = [c for c in d.get("components", []) if f"C{c['lcsc']}" == n]
        if not treffer:
            print(f"{n}: nicht gefunden")
            alt[n] = {"nicht_gefunden": True}
            continue
        c = treffer[0]
        alt[n] = {"mfr": c.get("mfr"), "basic": bool(c.get("is_basic")), "preferred": bool(c.get("is_preferred")),
                  "lager": c.get("stock"), "preis": c.get("price")}
        time.sleep(0.2)
    STATUS.write_text(json.dumps(alt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    b = sum(1 for n in nummern if alt.get(n, {}).get("basic"))
    p = sum(1 for n in nummern if alt.get(n, {}).get("preferred") and not alt.get(n, {}).get("basic"))
    print(f"{len(nummern)} LCSC-Nummern: {b} Basic, {p} Preferred, {len(nummern) - b - p} Extended")
    for n in nummern:
        s = alt.get(n, {})
        if s.get("nicht_gefunden"):
            print("  nicht gefunden:", n)
        elif isinstance(s.get("lager"), int) and s["lager"] < 50:
            print(f"  Lager knapp: {n} {s.get('mfr')} ({s['lager']})")


def selbst(ziel):
    T = K.bauteile()
    zeilen = [(t.ref, t.wert, t.mpn, t.lcsc, t.bestueckung, t.bem) for t in T
              if t.fp and t.in_bom and t.bestueckung != TH.HERSTELLER]
    with open(Path(ziel) / "selbst_bestuecken.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Referenz", "Wert", "MPN", "LCSC", "Bestückung", "Bemerkung"])
        w.writerows(zeilen)
    print(f"Selbst zu bestücken: {', '.join(z[0] for z in zeilen) or '–'}")


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "jlc":
        F.jlc(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 2 and sys.argv[1] == "status":
        status()
    elif len(sys.argv) >= 3 and sys.argv[1] == "selbst":
        selbst(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
