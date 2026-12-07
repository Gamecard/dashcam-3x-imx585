#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Innenraum-Kameraplatine mit Display-Anschluss: Layout (Entwurf 1, 07.12.2026)

  platzierung NETZLISTE   -> Platine mit Umriss, Bohrungen und platzierten Bauteilen (ohne Leitungen) + Prüfung
  bild PNG                -> Platzierungsbild (Courtyards, Luftlinien)

Koordinaten wie bei der Kameraplatine (Ursprung linke obere Ecke, x nach rechts, y nach unten). Der Kern der
Kameraplatine Entwurf 2 liegt unverändert auf x 0…42 (layout_kamera.positionen(), importiert); die Platine ist nach
Osten auf 86 × 38 mm verlängert:
  x 42…60  Norden: Display-Stecker J10 (FFC, Kabel nach Norden) mit ESD-Bausteinen und Reihenwiderständen;
           Mitte: Versorgung des Bedienteils, Lüfterbuchse; Süden: Waveshare-Stecker J11 (Kabel nach Süden)
  x 60…86  ESP32-S3-Modul, Antenne an der Ostkante (Streifen x > 80,5 ohne Kupfer und Bauteile);
           nördlich davon LEDs, Licht- und Temperaturfühler, südlich BOOT-Taster und Prüfpunkte
Vor der Taster/LED-Buchse J3 (Öffnung nach Osten) bleibt x 42…47,5, y 11,5…18,2 frei für den Stecker.
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_innen as KI            # noqa: E402  (stellt kamera.K auf dieses Projekt um)
import basis as B                    # noqa: E402
import kamera as K                   # noqa: E402
import layout_kamera as L            # noqa: E402
import teile_innen as TI             # noqa: E402

PROJ = KI.PROJ
L.PROJ = PROJ
BREITE, HOEHE = 86.0, 38.0
L.BREITE, L.HOEHE = BREITE, HOEHE
URSPRUNG = L.URSPRUNG
ESP_XY = (73.74, 21.5)        # Modul-Ursprung; Drehung 270°: Antenne nach Osten, Modulkante = Platinenkante (x = 86)
ANTENNE_X = 80.49             # ab hier Sperrzone des Moduls (kein Kupfer, keine Bauteile)
J10_XY = (53.0, 5.0)          # FFC 24-pol., Drehung 180°: Kabel nach Norden; Pin n bei x = 58,75 − 0,5·(n − 1), y = 6,85
J11_XY = (52.0, 34.75)        # GH 15-pol. liegend, Kabel nach Süden
J12_XY = (65.6, 34.75)        # Lüfterbuchse (Pin 1), Südostecke
U9_XY = (31.2, 34.1)          # USBLC6 südöstlich der USB-C-Buchse
L.BEFESTIGUNG = [(2.6, 2.6), (77.6, 2.6), (2.6, 35.4), (77.6, 35.4)]
L.BESCHRIFTUNG = [("J1", "USB-C"), ("J2", "SENSOR"), ("J4", "KOAX", (7.45, 30.5, 90)), ("J3", "T/LED"),
                  ("J10", "DISPLAY"), ("J11", "DISPLAY WS 3,5"), ("SW1", "BOOT"),
                  ("TP1", "TX"), ("TP2", "RX"), ("TP4", "EN"),
                  ("D20", "R", (62.5, 8.3, 0)), ("D21", "G", (65.75, 8.3, 0)), ("D22", "B", (69.25, 8.3, 0))]
L.KENNUNG = ("DASHCAM KAMERA INNEN E1 12/2026\nKABEL: USB-C (MIT DISPLAY) ODER KOAX\nNUR EIN DISPLAY: J10 ODER J11\nLIZENZ: CERN-OHL-W V2", (30.0, 21.0))
# Gewollte Courtyard-Berührungen (Kupferabstände geprüft): ESD-Dioden direkt an den schnellen Leitungen
ERLAUBT = set()
L.MODELL_ERSATZ["JST_GH_SM15B-GHS-TB_1x15-1MP_P1.25mm_Horizontal"] = \
    f"${{KIPRJMOD}}/{KI.FP_LIB}.3dshapes/JST_GH_SM15B_echt.wrl"       # KiCad nennt ein STEP-Modell, die Datei fehlt
_kern = L.positionen


def tx1_diode(t, seite):
    """Lage einer ESD-Diode an der schrägen TX1-Leitung (45° von U5 Pin 18/19 nach J1 A2/A3): t = Weg ab dem Knick
    unter U5 [mm], seite = +1 Südwest (P-Leitung), −1 Nordost (N-Leitung). Pad 1 liegt um 0,1 mm nach außen versetzt
    auf der Leitung (Innenkante bündig), Pad 2 (GND) außen. Liefert (x, y, Drehung, Pad-2-Mitte)."""
    w = 0.70710678
    x0 = 18.25 if seite > 0 else 18.75
    y0 = 24.388 + 0.66
    px, py = x0 + t * w, y0 + t * w
    nx, ny = (-w, w) if seite > 0 else (w, -w)
    return (round(px + 0.45 * nx, 3), round(py + 0.45 * ny, 3), 225 if seite > 0 else 45,
            (round(px + 0.80 * nx, 3), round(py + 0.80 * ny, 3)))


def positionen():
    P = _kern()
    for i, (x, y) in enumerate(L.BEFESTIGUNG):
        P[f"H{i + 1}"] = (x, y, 0)
    # ---- Kern: Kennwiderstand nach Norden (Platz für die USB-Vias vor der Buchse), ESD-Dioden
    P["R1"] = (23.75, 25.0, 90)
    P["D14"] = tx1_diode(1.3, +1)[:3]        # 0,4 mm Padabstand zu R8; hinter der Buchse (Körper beginnt bei y ≈ 28)
    P["D15"] = tx1_diode(2.35, -1)[:3]
    P["D16"] = (16.03, 26.88, 0)             # Pad 1 unter C14 Pad 2 (KOAX_SIG), Pad 2 an die FAKRA-Masse
    P["U9"] = (*U9_XY, 0)
    # ---- Mikrocontroller
    ex, ey = ESP_XY
    P["U6"] = (ex, ey, 270)
    # Reihe direkt nördlich der Modulpins (Pin n der Nordseite bei x = 79,0 − 1,27·(n − 1), y = 12,75)
    P["R106"] = (62.49, 10.7, 270)           # D+ (Pin 14), Pad 1 (Kabelseite) Nord
    P["R105"] = (63.76, 10.7, 270)           # D− (Pin 13)
    P["C110"] = (65.03, 10.7, 90)            # ADC-Filter Kennung (Pin 12), Pad 1 Süd
    P["C113"] = (72.65, 10.7, 90)            # 5-V-Messung (Pin 6)
    P["C112"] = (73.92, 10.7, 90)            # NTC (Pin 5)
    P["C111"] = (75.19, 10.7, 90)            # Licht (Pin 4)
    P["R104"] = (77.095, 11.25, 180)         # EN Pull-up quer über Pin 3 (EN, Pad 2 West) und Pin 2 (3V3, Pad 1 Ost)
    P["C108"] = (77.73, 9.8, 90)             # 3V3 100 nF (Pin 2), Pad 1 Süd
    P["C107"] = (79.3, 9.6, 90)              # 3V3 22 µF
    # obere Reihe: Signal Nord, GND Süd; zwischen den Reihen je Spalte ein GND-Via (y = 9,3) für beide GND-Pads
    P["RT1"] = (73.92, 7.7, 270)
    P["R136"] = (75.19, 7.7, 270)
    P["R137"] = (73.92, 5.6, 270)            # 3V3 Nord, NTC Süd
    P["R139"] = (52.2, 16.5, 0)              # Teiler 5V_UI unten (beim Bedienteil, nur MESS_5V läuft zum Modul)
    P["C109"] = (76.46, 9.25, 90)            # EN 1 µF, Pad 1 Süd
    P["TP4"] = (78.4, 6.2, 0)                # EN
    P["TP1"], P["TP2"] = (41.15, 24.0, 0), (41.15, 28.4, 0)   # UART0 TX, RX (westlich der Bedienteil-Versorgung)
    # ---- Display-Stecker, ESD, Reihenwiderstände
    P["J10"] = (*J10_XY, 180)
    P["D10"] = (55.25, 9.0, 270)             # Pins 6–10
    P["D12"] = (50.25, 9.0, 270)             # Pins 16–20
    P["D11"] = (52.75, 11.3, 270)            # Pins 11–15
    P["D13"] = (48.4, 10.6, 180)             # Pin 21: Pad 1 Ost auf der Leitung, Pad 2 (GND) West
    for i, ref in enumerate(TI.REIHE_PLATZ):
        P[ref] = (48.1 + 0.95 * i, 14.6, 270 if ref == "R122" else 90)   # Steckerseite Nord, ESP32-Seite Süd
    P["R123"] = (60.6, 8.6, 0)               # Kennung Pull-up
    P["R124"], P["R125"] = (66.3, 10.7, 270), (67.57, 10.7, 270)       # Touch-I2C Pull-ups an Pin 11 / 10
    P["R127"], P["R126"] = (50.0, 16.5, 0), (58.6, 16.5, 0)
    P["J11"] = (*J11_XY, 0)
    # ---- Versorgung des Bedienteils (Reihe A y ≈ 20, Reihe B y ≈ 25)
    P["FB10"] = (40.9, 20.2, 90)
    P["C105"] = (43.4, 20.35, 270)           # 5-V-Pads der Reihe A nach Norden (feste Schiene y ≈ 19,4)
    P["C100"] = (45.5, 20.45, 270)
    P["U7"] = (48.6, 20.35, 180)             # VIN/FB westlich, SW/GND/EN östlich
    P["L10"] = (52.8, 19.8, 0)
    P["C101"], P["C102"] = (55.7, 20.08, 90), (57.3, 20.08, 90)
    P["FB11"] = (58.95, 20.08, 90)
    P["C106"] = (58.5, 17.78, 0)
    P["R100"], P["R101"] = (43.4, 22.6, 0), (45.5, 22.6, 0)
    P["U8"] = (46.5, 24.9, 0)
    P["C104"] = (43.2, 25.1, 90)
    P["C103"], P["R102"] = (49.4, 24.2, 270), (49.4, 26.1, 90)
    P["R103"], P["R138"] = (50.6, 24.2, 90), (50.6, 26.1, 90)
    P["R141"], P["R142"] = (51.7, 24.2, 90), (51.7, 26.1, 90)
    P["SW1"] = (56.3, 24.45, 0)
    # ---- Lüfter: Schalter in Reihe C (y ≈ 29), Buchse im Südosten
    P["J12"] = (*J12_XY, 0)
    P["C114"] = (43.05, 29.1, 90)
    P["Q11"], P["R143"] = (45.9, 29.1, 0), (48.4, 29.1, 90)
    P["Q12"], P["R144"] = (51.3, 29.1, 0), (53.9, 29.1, 90)
    P["Q10"], P["R140"] = (56.6, 29.1, 0), (59.3, 29.1, 90)
    # ---- Anzeige: LEDs an der Nordkante, Fühler im Nordosten
    for i in range(3):
        x = 63.9 + 3.5 * i
        P[f"D{20 + i}"] = (x, 1.5, 0)
        P[f"R{130 + i}"] = (x, 3.0, 0)
        P[f"Q{20 + i}"] = (x, 5.6, 90)
        P[f"R{133 + i}"] = (x, 8.3, 0)
    P["Q23"] = (73.8, 2.2, 90)               # Pad 1,0 mm von der Kante (kicad-happy PM-002: vorher 0,6 mm)
    return P


L.positionen = positionen
_platine = L.platine_mit_bauteilen
OHNE_DRUCK = ("D14", "D15", "D16")       # ESD-Dioden direkt an den Leitungen: Druck läge auf Nachbarpads
# Die drei ESD-Dioden sitzen zwangsläufig in fremden Courtyards (D14/D15 im Rand hinter der USB-C-Buchse – der
# Buchsenkörper beginnt erst hinter den Pads –, D16 neben dem Masse-Zinken der FAKRA-Buchse). Ihr eigener Courtyard
# entfällt deshalb; die Kupferabstände prüfen abstand_diagnose.py und die KiCad-DRC, die Lage das Ansichtsbild.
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
            elif ref == "U6" and g.GetLayer() == pcbnew.F_SilkS and \
                    pcbnew.ToMM(g.GetBoundingBox().GetRight()) - URSPRUNG[0] > BREITE - 0.3:
                fp.Remove(g)                               # Antennenumriss des Moduls ragt über die Platinenkante
    return board, fps, netinfo, nets


L.platine_mit_bauteilen = platine_mit_bauteilen
_pruefe = L.pruefe_platzierung


def pruefe_platzierung(board, fps):
    fehler = []
    for f in _pruefe(board, fps):
        if f.startswith("Courtyard "):
            a, b = f[len("Courtyard "):].split(" / ")
            if frozenset((a, b)) in ERLAUBT:
                continue
        fehler.append(f)
    import pcbnew
    ox, oy = URSPRUNG
    for ref, fp in fps.items():                       # nichts in der Antennenzone, nichts vor J3
        if ref == "U6":
            continue
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox()
        x0, x1 = pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetRight()) - ox
        y0, y1 = pcbnew.ToMM(bb.GetTop()) - oy, pcbnew.ToMM(bb.GetBottom()) - oy
        if x1 > ANTENNE_X:
            fehler.append(f"{ref} in der Antennenzone")
        if ref != "J3" and x0 < 47.5 and x1 > 42.0 and y0 < 18.2 and y1 > 11.5:
            fehler.append(f"{ref} im Steckbereich vor J3")
    return fehler


L.pruefe_platzierung = pruefe_platzierung


def platzierung(netzliste):
    return L.platzierung(netzliste)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "platzierung":
        platzierung(sys.argv[2])
    elif cmd == "bild":
        L.bild(sys.argv[2])
    elif cmd == "pads":                                  # Padlagen einzelner Bauteile ausgeben (Hilfe beim Verlegen)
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
