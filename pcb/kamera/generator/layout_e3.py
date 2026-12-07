#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – kleine Kameraplatine (Front/Heck): Layout Entwurf 3 (07.12.2026)

  platzierung NETZLISTE   -> Platine mit Umriss, Bohrungen und platzierten Bauteilen (ohne Leitungen) + Prüfung
  bild PNG                -> Platzierungsbild (Courtyards, Luftlinien)
  pads REF ...            -> Padlagen einzelner Bauteile

Der Kern (Entwurf 2) liegt unverändert auf x 0…42 (layout_kamera.positionen()). Die Platine ist nach Osten auf
54 × 38 mm verlängert; die östlichen Befestigungsbohrungen wandern mit an die neue Kante.
  Nordosten: Kontroll-LED D20 an der Nordkante mit den beiden Vorwiderständen
  Mitte:     vor der Taster/LED-Buchse J3 (Öffnung nach Osten) bleibt x 42…47,5, y 11,5…18,2 frei für den Stecker
  Südosten:  Lüfterschalter Q11/Q12/Q10 und die Lüfterbuchse J12 (Option, stehend, Stifte in Nord-Süd-Reihe)
ESD-Dioden D14/D15 schräg an der TX1-Leitung hinter der USB-C-Buchse, D16 unter dem Koax-Koppelkondensator (Lage wie
auf der Innenraumplatine).
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_e3 as KE               # noqa: E402  (stellt kamera.K auf Entwurf 3 um)
import kamera as K                   # noqa: E402
import layout_kamera as L            # noqa: E402

PROJ = K.PROJ
BREITE, HOEHE = 54.0, 38.0
L.BREITE, L.HOEHE = BREITE, HOEHE
URSPRUNG = L.URSPRUNG
L.BEFESTIGUNG = [(2.6, 2.6), (51.4, 2.6), (2.6, 35.4), (51.4, 35.4)]
L.BESCHRIFTUNG = [("J1", "USB-C"), ("J2", "SENSOR"), ("J4", "KOAX", (7.45, 30.5, 90)), ("J3", "T/LED"),
                  ("D20", "LED", (45.5, 6.6, 0)), ("J12", "FAN", (48.3, 19.9, 0))]
L.KENNUNG = ("DASHCAM KAMERA E3 12/2026\nKABEL: USB-C ODER KOAX\nUMSCHALTUNG AUTOMATISCH\nLIZENZ: CERN-OHL-W V2", (23.0, 21.0))
J12_XY = (50.2, 30.2)         # Pin 1 (GND) im Süden, Pin 4 (PWM) im Norden; Drehung 90°
_kern = L.positionen


def tx1_diode(t, seite):
    """Lage einer ESD-Diode an der schrägen TX1-Leitung (45° von U5 Pin 18/19 nach J1 A2/A3): t = Weg ab dem Knick
    unter U5 [mm], seite = +1 Südwest (P-Leitung), −1 Nordost (N-Leitung). Pad 1 liegt um 0,1 mm nach außen versetzt
    auf der Leitung (Innenkante bündig), Pad 2 (GND) außen. Wie layout_innen.tx1_diode."""
    w = 0.70710678
    x0 = 18.25 if seite > 0 else 18.75
    y0 = 24.388 + 0.66
    px, py = x0 + t * w, y0 + t * w
    nx, ny = (-w, w) if seite > 0 else (w, -w)
    return (round(px + 0.45 * nx, 3), round(py + 0.45 * ny, 3), 225 if seite > 0 else 45)


def positionen():
    P = _kern()
    for i, (x, y) in enumerate(L.BEFESTIGUNG):
        P[f"H{i + 1}"] = (x, y, 0)
    # ---- ESD-Dioden (Lage wie auf der Innenraumplatine)
    P["D14"] = tx1_diode(1.3, +1)
    P["D15"] = tx1_diode(2.35, -1)
    P["D16"] = (16.03, 26.88, 0)             # Pad 1 unter C14 Pad 2 (KOAX_SIG), Pad 2 an die FAKRA-Masse
    # ---- Kontroll-LED an der Nordkante (Kathode West), Vorwiderstände darunter
    P["D20"] = (45.5, 1.5, 0)
    P["R130"] = (44.5, 3.5, 0)               # hell
    P["R131"] = (46.6, 3.5, 0)               # dunkel
    P["R132"] = (45.5, 4.9, 0)               # Ableitwiderstand parallel zur LED
    # ---- Lüfter: Schalter in einer Spalte, Widerstände an der Naht, Buchse an der Ostkante
    P["J12"] = (*J12_XY, 90)
    P["Q11"], P["R143"] = (44.5, 22.6, 0), (41.3, 22.6, 90)
    P["Q12"], P["R144"] = (44.5, 26.3, 0), (41.3, 26.3, 90)
    P["Q10"], P["R140"] = (44.5, 30.0, 0), (41.3, 30.0, 90)
    P["C114"] = (46.9, 33.3, 0)
    return P


L.positionen = positionen
_platine = L.platine_mit_bauteilen
OHNE_DRUCK = ("D14", "D15", "D16")       # ESD-Dioden direkt an den Leitungen: Druck läge auf Nachbarpads
# Die drei ESD-Dioden sitzen zwangsläufig in fremden Courtyards (D14/D15 im Rand hinter der USB-C-Buchse – der
# Buchsenkörper beginnt erst hinter den Pads –, D16 neben dem Masse-Zinken der FAKRA-Buchse). Ihr eigener Courtyard
# entfällt deshalb (wie auf der Innenraumplatine); die Kupferabstände prüft die KiCad-DRC.
OHNE_COURTYARD = ("D14", "D15", "D16")


def platine_mit_bauteilen(netzliste, pfad):
    """Wie layout_kamera, danach Bestückungsdruck der ESD-Dioden entfernen (und Druckstriche von J4 über D16)."""
    import pcbnew
    board, fps, netinfo, nets = _platine(netzliste, pfad)
    d16 = [p.GetBoundingBox() for p in fps["D16"].Pads()]
    for bb in d16:
        bb.Inflate(pcbnew.FromMM(0.25))
    for ref, fp in fps.items():
        for g in list(fp.GraphicalItems()):
            if g.GetClass() == "PCB_FIELD":
                continue
            if ref in OHNE_DRUCK and g.GetLayer() == pcbnew.F_SilkS:
                fp.Remove(g)
            elif ref in OHNE_COURTYARD and g.GetLayer() == pcbnew.F_CrtYd:
                fp.Remove(g)
            elif ref == "J4" and g.GetLayer() == pcbnew.F_SilkS and any(g.GetBoundingBox().Intersects(bb) for bb in d16):
                fp.Remove(g)
    return board, fps, netinfo, nets


L.platine_mit_bauteilen = platine_mit_bauteilen
_pruefe = L.pruefe_platzierung


def pruefe_platzierung(board, fps):
    fehler = list(_pruefe(board, fps))
    import pcbnew
    ox, oy = URSPRUNG
    for ref, fp in fps.items():                       # nichts im Steckbereich vor J3
        if ref == "J3":
            continue
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox()
        x0, x1 = pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetRight()) - ox
        y0, y1 = pcbnew.ToMM(bb.GetTop()) - oy, pcbnew.ToMM(bb.GetBottom()) - oy
        if x0 < 47.5 and x1 > 42.0 and y0 < 18.2 and y1 > 11.5:
            fehler.append(f"{ref} im Steckbereich vor J3")
    return fehler


L.pruefe_platzierung = pruefe_platzierung


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "platzierung":
        L.platzierung(sys.argv[2])
    elif cmd == "bild":
        L.bild(sys.argv[2])
    elif cmd == "pads":
        import pcbnew
        board = pcbnew.LoadBoard(str(PROJ / f"{K.PROJEKT}.kicad_pcb"))
        ox, oy = URSPRUNG
        for fp in board.GetFootprints():
            if fp.GetReference() in sys.argv[2:]:
                for p in fp.Pads():
                    bb = p.GetBoundingBox()
                    print(f"{fp.GetReference()}.{p.GetNumber():3s} ({pcbnew.ToMM(p.GetPosition().x) - ox:.3f}, "
                          f"{pcbnew.ToMM(p.GetPosition().y) - oy:.3f}) x {pcbnew.ToMM(bb.GetLeft()) - ox:.2f}.."
                          f"{pcbnew.ToMM(bb.GetRight()) - ox:.2f} y {pcbnew.ToMM(bb.GetTop()) - oy:.2f}.."
                          f"{pcbnew.ToMM(bb.GetBottom()) - oy:.2f} {p.GetNetname()}")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
