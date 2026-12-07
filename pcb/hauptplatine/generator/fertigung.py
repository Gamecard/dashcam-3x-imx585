#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Hauptplatine – Fertigungsdaten JLCPCB (Entwurf 1, 05.12.2026)

  jlc PLATINE ZIELORDNER   -> jlcpcb_bom.csv + jlcpcb_cpl.csv (alle vom Hersteller bestückten Teile)

Koordinaten wie KiCads Positionsexport (Seitenursprung, y nach oben = negativ), passend zu den Gerbern mit absolutem
Ursprung. THT-Teile (Stecker, Superkondensator) und das CM5-Modul stehen nicht in der Bestückung (eigene Liste unten).
Drehungen: KiCad-Drehung unverändert; JLC zeigt jedes Teil in der Vorschau – Pin 1 dort prüfen (Notiz in der BOM).
"""
import csv
import json
import re
import sys
from pathlib import Path

import dashcam_haupt as K
import teile_haupt as TH

STATUS = Path(__file__).with_name("jlc_status.json")


def _sortkey(ref):
    m = re.match(r"([A-Za-z]+)(\d+)(.*)", ref)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else (ref, 0, "")


def jlc(platine, ziel):
    import pcbnew
    T = K.bauteile()
    teile = {t.ref: t for t in T if t.bestueckung == TH.HERSTELLER and not t.dnp and t.on_board}
    rest = sorted((t for t in T if t.on_board and not t.dnp and t.bestueckung not in (TH.HERSTELLER, "–")),
                  key=lambda t: _sortkey(t.ref))
    status = json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}
    board = pcbnew.LoadBoard(str(platine))
    T_ = pcbnew.ToMM
    cpl = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in teile:
            continue
        lage = "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom"
        rot = fp.GetOrientationDegrees() % 360
        q = fp.GetPosition()
        cpl.append((ref, T_(q.x), -T_(q.y), lage, rot))
    fehlt = sorted(set(teile) - {r for r, *_ in cpl}, key=_sortkey)
    if fehlt:
        raise RuntimeError(f"Bestückte Teile fehlen auf der Platine: {fehlt}")
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    with open(ziel / "jlcpcb_cpl.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref, x, y, lage, r in sorted(cpl, key=lambda z: _sortkey(z[0])):
            w.writerow([ref, f"{x:.4f}mm", f"{y:.4f}mm", lage, f"{r:.0f}"])
    gruppen = {}
    for t in teile.values():
        refs, wert = [t.ref], t.wert
        gruppen.setdefault((wert, t.fp.split(":")[-1], t.lcsc, t.mpn, t.hersteller), []).extend(refs)
    n_basic = n_ext = 0
    with open(ziel / "jlcpcb_bom.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "MPN", "Manufacturer", "Quantity", "Notes"])
        for (wert, fp, lcsc, mpn, herst), refs in sorted(gruppen.items(),
                                                          key=lambda kv: _sortkey(sorted(kv[1], key=_sortkey)[0])):
            refs = sorted(refs, key=_sortkey)
            s = status.get(lcsc, {})
            if not lcsc:
                notiz = "LCSC-Nr. offen"
            elif not s:
                notiz = "Basic/Extended ungeprüft"
            elif s.get("basic"):
                notiz, n_basic = "Basic", n_basic + 1
            else:
                notiz, n_ext = ("Extended (Preferred)" if s.get("preferred") else "Extended"), n_ext + 1
            if refs[0].startswith(("U", "D", "Q", "J", "SW")):
                notiz += "; Pin 1/Drehung in der JLC-Vorschau prüfen"
            w.writerow([wert, ",".join(refs), fp, lcsc, mpn, herst, len(refs), notiz])
    with open(ziel / "selbst_bestuecken.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Designator", "Wert", "Footprint", "Bestückung", "LCSC", "MPN", "Hersteller"])
        for t in rest:
            w.writerow([t.ref, t.wert, t.fp.split(":")[-1], t.bestueckung, t.lcsc, t.mpn, t.hersteller])
    print(f"Nicht von JLC SMT bestückt: {len(rest)} Teile -> {ziel}/selbst_bestuecken.csv")
    print(f"JLCPCB: {len(cpl)} Positionen, {len(gruppen)} Stücklistenzeilen ({n_basic} Basic, {n_ext} Extended) "
          f"-> {ziel}/jlcpcb_bom.csv, jlcpcb_cpl.csv")


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "jlc":
        jlc(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
