#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""JLC-Status (Basic / Preferred / Extended) aller LCSC-Nummern der Hauptplatine abfragen
(jlcsearch.tscircuit.com, nur die LCSC-Nummern werden gesendet) und in jlc_status.json ablegen; fertigung.py liest die Datei.
Aufruf: python3 jlc_status.py   (braucht Internet)"""
import json
import time
import urllib.request
from pathlib import Path

import dashcam_haupt as K

DATEI = Path(__file__).resolve().parent / "jlc_status.json"


def abfragen():
    T = K.bauteile()
    nummern = sorted({t.lcsc for t in T if t.lcsc and t.lcsc.startswith("C")})
    alt = json.loads(DATEI.read_text(encoding="utf-8")) if DATEI.exists() else {}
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
                  "preis": c.get("price")}
        time.sleep(0.2)
    DATEI.write_text(json.dumps(alt, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return alt


if __name__ == "__main__":
    s = abfragen()
    b = sum(1 for v in s.values() if v.get("basic"))
    print(f"{len(s)} Nummern: Basic {b}, Extended {len(s) - b}")
    for n, v in s.items():
        if v.get("nicht_gefunden"):
            print(" nicht gefunden:", n)
