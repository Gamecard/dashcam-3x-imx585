#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Hauptplatine (Radxa CM5): Layout (Entwurf 5, 06.12.2026)

  platzierung NETZLISTE   -> Platine mit Umriss, Bohrungen und platzierten Bauteilen (ohne Leitungen) + Prüfung
  bild PNG                -> Platzierungsbild mit Luftlinien (zur Kontrolle)

Koordinaten: Draufsicht, x nach rechts, y nach unten, Ursprung = linke obere Ecke von Entwurf 4. Entwurf 5 ist um DY
nach Norden verlängert (Nordkante bei y = NORD < 0); alle Koordinaten von Entwurf 4 gelten unverändert. Alle Bauteile oben.
Grobaufteilung (116 × 120 mm):
  Nordkante (Gehäuseblende): je Kamera USB-C (J11–J13) und FAKRA-Koax (J14–J16) nebeneinander – umgeschaltet wird nur
  durch Umstecken (Weiche 2 U27–U29 + Firmware), danach Versorgung J1 (Micro-Fit) und Mikrofonbuchse J8
  darunter die USB-C-Blöcke (Weiche 1 U24–U26), PoC-Abgriffe der FAKRA-Buchsen, Koax- und A-Spuren nach Südwesten
  zu den Weichen 2 (Plätze der Weichen von Entwurf 4) und der Deserialisierer U30 (MAX96724, CSI-Port A nach Süden);
  PoC-Wandler 12 V (U37) und eFuses (U34–U36) in der Mitte
  Südwest: Radxa CM5 (Drehung 90°: U13B mit CSI/PCIe-A nach Norden, J1 mit PCIe-B nach Osten, U13A nach Süden)
  Ost: M.2-M (NVMe 2230/2242, Karte nach Osten) über M.2-E (WLAN 2230); Nordost: Stromversorgung, Wachhalter-µC
  Südost: GPS. Westkante: Service-USB-C, Tasten, Debug-UART.
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

import basis as B   # noqa: E402
import dashcam_haupt as K  # noqa: E402

PROJ = K.PROJ
DY = 26.0                     # Entwurf 5: Verlängerung nach Norden (USB-C + FAKRA je Kamera)
NORD = -DY                    # y der Nordkante
URSPRUNG = (50.0, 50.0 + DY)  # linke obere Platinenecke liegt in pcbnew bei (50, 50)
BREITE, HOEHE = 116.0, 94.0   # HOEHE = y der Südkante (Platinenhöhe HOEHE − NORD)
ECKENRADIUS = 2.0
CM_XY = (54.5, 88.5)          # Footprint-Ursprung des CM5 (Drehung 90°)
MAX_XY = (30.0, 37.0)         # MAX96724, Drehung 270° (Port A nach Süden)
J5_XY = (67.0, 57.0)          # M.2-M, Drehung 90° (Karte nach Osten)
J6_XY = (67.0, 81.0)          # M.2-E, Drehung 90°
KAM_X_ALT = (8.0, 21.0, 34.0)  # Entwurf 4: Weichen + A-Seite; dort sitzen jetzt die Weichen 2 (U27–U29)
# Nordkante: USB-C (Drehung 180°) und FAKRA (Drehung 0°) im Raster 12,3 mm – Stecker beider Arten passen gleichzeitig
# (USB-C-Umspritzung 12,35 breit, FAKRA-Stecker ~12, FAKRA-Buchsenkörper 8,7)
KAM_X = (8.0, 32.6, 57.2)       # J11–J13
FAKRA_X = (20.3, 44.9, 69.5)    # J14–J16
J1_X = 79.9                     # Micro-Fit: Steckergehäuse frei vom FAKRA-Stecker J16
J8_X = 99.0                     # Mikrofonbuchse
# Entwurf 6 (ESD): y der Koppel-C-Mitte und des ESD-Bausteins im USB-C-Block (relativ zur Nordkante), ESD an der Weiche 2
Y_KC, Y_ESD1, Y_ESD2 = 12.72, 15.35, 15.3
ROT_ESD = 90                    # USON-10: Kanäle 1/10 im Westen, Pinreihen im Norden und Süden
# Freizuhaltende Trassen der festen schnellen Leitungen (kleine Teile werden herausgeschoben)
SPERRZONEN = [
    (22.0, 47.2, 62.4, 53.0),     # PCIe-A-Trasse nördlich der U13B-Außenreihe
    (27.3, 41.2, 33.7, 48.6),     # CSI: L1-Stiche, Via-Raster und Takt-Diagonale südlich des MAX96724
    (54.5, 47.2, 62.4, 57.5),     # PCIe A vor J5 (TX-Kondensatoren ausgenommen, siehe positionen)
    (56.5, 68.0, 62.4, 83.0),     # PCIe B / USB_H0 zwischen J1 und J6
    (18.3, 33.62, 21.7, 34.4),    # Vias des Link-B-Abschlusses (routing_haupt.fest_link_b)
]


def positionen():
    P = {}

    def reihe(refs, x0, y0, dx, dy, r=0):
        for i, ref in enumerate(refs):
            P[ref] = (round(x0 + i * dx, 3), round(y0 + i * dy, 3), r)

    # ---------------- Mechanik ----------------
    P["H1"], P["H2"], P["H3"], P["H4"] = (14.6, 25.3, 0), (112.0, NORD + 4.0, 0), (112.0, 90.0, 0), (4.0, 47.2, 0)
    P["FID1"], P["FID2"], P["FID3"] = (1.6, NORD + 23.0, 0), (113.5, 47.5, 0), (100.0, 92.3, 0)
    # ---------------- Modul ----------------
    P["U1"] = (CM_XY[0], CM_XY[1], 90)
    # ---------------- Kameras (Nordkante) ----------------
    # Weiche 1 (U24–U26) Drehung 90°: B/C nach Norden (B = Westpaar = RX2, C = Ostpaar = RX1), A nach Süden.
    # Der USB-C-Block von Entwurf 4 sitzt unverändert, nur an die neue Nordkante und auf KAM_X verschoben.
    # Weiche 2 (U27–U29) am Platz der Weiche von Entwurf 4: B = CAMk_A (USB-C-Zweig), C0p = Koax, C0n = 49,9 Ω,
    # A = CAMk_M -> Koppel-C -> MAX96724. Links: Kamera 1 -> A (Westseite), Kamera 2 -> C, Kamera 3 -> D; B abgeschlossen.
    for k, (xc, xa, fx) in enumerate(zip(KAM_X, KAM_X_ALT, FAKRA_X)):
        j, u, c0, r0 = ("J11", "J12", "J13")[k], ("U21", "U22", "U23")[k], (100, 120, 140)[k], (100, 120, 140)[k]
        w1, w2, m = f"U{24 + k}", f"U{27 + k}", 200 + 10 * k
        dy = NORD
        # Weiche 2 und ihre Nachbarn zuerst (feste Leitungen, routing_haupt.gmsl)
        xm2 = xa + 0.5
        P[w2] = (xm2, 18.2, 90)
        P[f"C{c0 + 8}"] = (xm2 - 1.25, 22.3, 270)         # A-Seite (CAMk_M) -> SIO, Pad 1 (Weiche) Nord
        P[f"C{c0 + 9}"] = (xm2 - 0.15, 22.3, 270)
        # Entwurf 6: ESD-Baustein (TPD4E05U06, Durchgangsführung) direkt über den C-Pins der Weiche 2: Kanal 1/10 über
        # Pin 15 (KOAX_SIG), Kanal 2/9 über Pin 14 (KOAX_ABS). Koppel-C, 1 kΩ und 49,9 Ω dafür nach Norden gerückt.
        # Westlich der Pins 19/18 läuft das A-Paar, nördlich die Koaxspur: 1 kΩ deshalb östlich am Koppel-C, die
        # abgeschlossene Seite (49,9 Ω) läuft nördlich am Baustein vorbei nach Osten.
        P[f"D{24 + k}"] = (xm2 + 1.25, Y_ESD2, ROT_ESD)
        P[f"C{m + 1}"] = (xm2 + 0.25, 13.14, 90)          # Koppel-C Koax über Kanal 1: Pad 1 (KOAX_SIG) Süd
        P[f"R{m + 4}"] = (xm2 + 1.65, 13.62, 0)           # 1 kΩ Vorspannung KOAX_SIG, Pad 1 West am Koppel-C
        P[f"R{m}"] = (xm2 + 3.3, 13.29, 90)               # 49,9 Ω, Pad 1 (KOAX_ABS) Süd
        P[f"C{m}"] = (xm2 + 2.6, 18.2, 90)                # Weiche 2 100 nF
        P[f"R{m + 3}"] = (xm2 + 2.6, 20.6, 90)            # KOAX_EIN-Pulldown (SEL Weiche 2 + EN eFuse)
        # USB-C-Block
        P[j] = (xc, 5.0 + dy, 180)
        xm = xc + 0.5
        P[w1] = (xm, 18.2 + dy, 90)
        # A-Seite (routing_haupt.gmsl): Vorspann-R mit Pad 1 auf der Spur
        P[f"R{r0 + 2}"] = (xm - 1.76, 20.62 + dy, 180)
        P[f"R{r0 + 3}"] = (xm + 0.36, 20.75 + dy, 0)
        # Entwurf 6: Koppel-C 1,08 mm nach Norden, dazwischen und der Weiche 1 der ESD-Baustein (TPD4E05U06,
        # Durchgangsführung): Kanäle 1/2 = B-Paar (RX2), 4/5 = C-Paar (RX1), Mitte über der Buchsenmitte.
        P[f"C{c0 + 5}"], P[f"C{c0 + 6}"] = (xc - 2.25, Y_KC + dy, 270), (xc - 1.15, Y_KC + dy, 270)   # RX2 -> B, Pad 1 Nord
        P[f"C{c0 + 3}"], P[f"C{c0 + 4}"] = (xc + 1.25, Y_KC + dy, 270), (xc + 2.35, Y_KC + dy, 270)   # RX1 -> C (Ost)
        P[f"D{21 + k}"] = (xc, Y_ESD1 + dy, ROT_ESD)
        P[u] = (xc - 5.0, 14.6 + dy, 90)                  # TPS2051C (VBUS-Schalter)
        P[f"C{c0}"] = (xc - 5.0, 18.6 + dy, 0)            # VBUS 10 µF
        P[f"C{c0 + 1}"] = (xc - 2.9, 17.0 + dy, 90)       # 5V 100 nF
        reihe([f"R{r0}", f"R{r0 + 1}", f"C{c0 + 2}"], xc + 4.8, 13.0 + dy, 0.0, 1.1)   # Kennung
        P[f"C{c0 + 7}"] = (xm + 2.6, 18.2 + dy, 90)       # Weiche 1 100 nF
        P[f"R{r0 + 4}"] = (xm + 2.6, 20.6 + dy, 90)       # SEL-Pulldown
        # FAKRA (Kante an der Footprint-Linie) und PoC-Abgriff östlich der Koaxleitung
        P[f"J{14 + k}"] = (fx, NORD, 0)
        P[f"L{9 + 2 * k}"] = (fx + 0.48, NORD + 12.0, 0)  # 560 nH: Pad 1 in der Koaxleitung
        P[f"R{m + 1}"] = (fx + 0.96, NORD + 14.4, 270)    # 5,1 kΩ parallel zur 22-µH-Drossel
        P[f"L{10 + 2 * k}"] = (fx + 3.3, NORD + 14.6, 270)
        reihe([f"C{m + 2}", f"C{m + 3}", f"R{m + 5}"], fx + 1.6, NORD + 17.6, 0.0, 1.1)
        P[f"H{8 + k}"] = (xc + 8.5, NORD + 23.5, 0)       # Befestigung zwischen USB-C und FAKRA
    # USB 2.0 der Innenraumkamera (J12): ESD südöstlich der Weiche 1, westlich davon laufen D+/D− auf L4 vorbei
    # (Stich-Vias an Pin 1/3, routing_haupt.usb_h1)
    P["D27"] = (KAM_X[1] + 2.9, NORD + 27.9, 0)
    # ---------------- Deserialisierer ----------------
    mx, my = MAX_XY
    P["U30"] = (mx, my, 270)
    P["Y2"] = (mx - 7.0, my - 7.2, 0)
    P["C190"], P["C191"] = (mx - 9.6, my - 7.2, 90), (mx - 4.6, my - 7.6, 90)
    reihe(["R154", "R155", "R156", "R157"], mx - 8.8, my + 5.6, 1.0, 0.0, 90)
    reihe(["R158", "R159", "R162"], mx - 8.8, my + 7.6, 1.0, 0.0, 90)
    reihe(["C193", "R161", "C192", "R160"], 18.9, 32.6, 1.0, 0.0, 90)      # Link-B-Abschluss (N West, P Ost: über L4 kreuzungsfrei)
    # VDD18 (Pin 7) und CAP_VDD (Pin 8) liegen zwischen Link C und D: Kondensatoren im Kanal nördlich davon
    P["C172"], P["C160"] = (29.45, 29.8, 90), (30.55, 29.8, 90)
    P["C173"], P["C161"] = (29.45, 28.5, 270), (30.55, 28.5, 270)
    P["C174"], P["C162"] = (28.9, 26.6, 270), (31.1, 26.6, 270)
    reihe(["C163", "C164", "C165"], mx - 6.6, my + 1.6, 0.0, 1.0, 0)
    reihe(["C166", "C167", "C168", "C169", "C170", "C171"], mx + 6.0, my - 4.4, 0.0, 1.3, 0)
    reihe(["C175", "C176"], mx - 6.6, my - 1.2, 0.0, -1.0, 0)
    P["C177"] = (mx - 6.6, my - 3.6, 0)         # CAPVDD 10 µF
    P["C178"] = (mx - 3.9, my + 5.3, 0)          # 1V2 an Pin 30, westlich der CSI-Stiche
    P["C179"] = (mx + 7.6, my + 7.6, 90)         # 1V2-Puffer, östlich der CSI-Trasse
    reihe(["C180", "C181"], mx + 4.2, my + 6.2, 1.0, 0.0, 90)
    # Regler 1V0 / 1V8 / 1V2 östlich
    P["U31"], P["L7"] = (41.5, 30.5, 0), (41.5, 34.0, 0)
    reihe(["C150", "C151", "C152", "R150", "R151"], 45.0, 29.0, 0.0, 1.2, 0)
    P["U32"], P["L8"] = (41.5, 38.5, 0), (41.5, 42.0, 0)
    reihe(["C153", "C154", "C155", "R152", "R153"], 45.0, 37.0, 0.0, 1.2, 0)
    P["U33"], P["C156"] = (41.0, 25.8, 0), (44.6, 25.8, 90)
    # ---------------- Audio (bei der Buchse; Gruppe von Entwurf 4 starr mit J8 verschoben) ----------------
    ax, ay = J8_X - 46.5, NORD
    P["J8"] = (J8_X, NORD + 8.0, 270)                           # PJ-327F: Gehäusemitte; Hülse endet an der Platinenkante
    P["U13"] = (53.0 + ax, 21.0 + ay, 0)
    reihe(["C80", "C81", "C82", "C78"], 49.2 + ax, 17.4 + ay, 0.0, 1.2, 0)
    reihe(["C83", "C89", "C84", "C79", "C85"], 56.8 + ax, 18.0 + ay, 0.0, 1.2, 0)
    reihe(["R80", "R81", "C86", "C87", "C88"], 50.0 + ax, 25.0 + ay, 1.4, 0.0, 90)
    P["R29"] = (48.6 + ax, 25.0 + ay, 90)                       # Ring-Speisung westlich von R80
    P["D8"] = (J8_X - 1.2, NORD + 16.1, 0)                      # ESD Mikrofonbuchse, südlich des Buchsenkörpers
    P["FB1"] = (53.0 + ax, 15.4 + ay, 0)
    # ---------------- Lüfter (nördlich der PCIe-A-Trasse y 46–51) ----------------
    P["J9"] = (52.0, 43.3, 0)
    P["Q4"], P["R90"], P["R91"], P["C90"] = (47.6, 39.6, 90), (49.6, 38.8, 90), (50.8, 38.8, 90), (60.6, 39.0, 90)
    P["Q5"], P["Q6"], P["R92"], P["R17"] = (50.0, 29.8, 0), (50.0, 32.7, 0), (53.0, 29.8, 90), (53.0, 32.4, 90)
    # ---------------- Westkante: Service-USB, Tasten, Debug ----------------
    # USB-C 24-pol. (USB 3.0): Steckgesicht nach Westen, A-Reihe x 10,02 / B-Reihe x 8,32; östlich davon die ESD-
    # Bausteine (Durchgangsführung, Leitungen waagerecht) und die TX-Koppelkondensatoren (routing_haupt.usb3)
    P["J4"] = (5.0, 38.0, 270)
    P["D5"], P["D6"] = (13.6, 35.75, 0), (13.6, 40.25, 0)
    P["C59"], P["C69"] = (16.4, 34.0, 180), (16.4, 34.95, 180)
    P["C58"], P["C57"] = (16.0, 41.0, 90), (16.95, 41.0, 90)
    P["D11"], P["U14"], P["C24"] = (12.65, 31.1, 90), (15.95, 31.0, 0), (18.0, 30.4, 90)
    reihe(["R62", "R63", "R65", "C25"], 2.6, 30.6, 1.3, 0.0, 90)
    P["SW1"], P["SW2"], P["SW3"] = (10.4, 47.2, 90), (16.1, 47.2, 90), (21.8, 47.2, 90)   # westlich der PCIe-A-Trasse
    P["J3"] = (56.0, 35.0, 0)
    # ---------------- Versorgung (Nordost) ----------------
    jx, jy = J1_X, NORD + 9.3
    P["J1"] = (jx, jy, 0)
    # Eingangsschutz (Entwurf 4) in Stromrichtung West -> Ost: Q1 (Drain West an KL30) | Q7 (Drain Ost) | R16 | D1 ->
    # VIN_SCHUTZ -> Hybrid-Kondensatoren C4/C13 (Plus-Pad West) und Wandler. Die Source-Pads von Q1 und Q7 stehen sich
    # gegenüber (LTC_SRC), U2 direkt südlich von Q7/R16.
    P["Q1"], P["Q7"] = (75.0, 5.6, 180), (82.6, 5.6, 0)
    P["R16"], P["D1"] = (88.6, 5.6, 0), (94.8, 5.6, 0)
    P["R18"], P["R19"] = (87.14, 7.95, 270), (90.06, 7.95, 270)   # Abgriffe SENSE/VOUT: Pad 1 direkt unter den Pads von R16
    P["C4"], P["C13"] = (103.75, 4.3, 0), (103.75, 11.55, 0)      # 2 × 22 µF Hybrid, Ø 6,3
    P["C3"] = (94.1, 13.35, 0)
    P["U2"] = (84.3, 12.4, 90)                                  # GATE/SENSE/VOUT nach Norden zu Q7/R16, VIN/UV/OV/RETRY nach Süden
    # KL30-Klemme direkt am Stecker: D2 (Kathode Nord an KL30), D9 (Kathode Nord an GND), Anoden im Süden verbunden (TVS_M)
    # (Lage zu J1 wie in Entwurf 4; KL30 läuft von dort zum Drain von Q1)
    P["D2"], P["D9"] = (jx + 3.5, jy + 5.5, 270), (jx + 8.3, jy + 5.5, 270)
    P["C2"] = (jx + 12.4, jy + 4.1, 270)
    # VIN-Pin: R5 und der Teiler-Kopf R6 hängen mit Pad 1 direkt unter der Drain-Fahne von Q1 (KL30)
    P["R5"], P["R6"] = (73.0, 11.6, 270), (75.3, 11.0, 270)
    P["R7"], P["R8"] = (77.6, 12.0, 0), (79.8, 12.0, 0)
    P["R9"], P["C1"] = (77.6, 13.2, 0), (79.8, 13.2, 180)
    P["C26"], P["R28"] = (78.3, 10.4, 180), (80.9, 10.4, 180)     # Gate-Glied zwischen den Gates und U2 Pin 10 (R28 Pad 1 Ost)
    P["D7"] = (78.2, 18.3, 180)                                 # Pad 1 (LTC_VIN) Ost, nahe U2 Pin 1
    # Spannungsmessung: Teiler für VIN_SCHUTZ zwischen D1 und C3, Teiler für KL15 unter den Eingangs-TVS
    reihe(["R1", "R2", "C5"], 97.8, 9.0, 0.0, 1.1, 0)
    P["R3"] = (jx + 7.0, jy + 10.4, 0)
    reihe(["R4", "C6"], jx + 9.6, jy + 10.4, 1.2, 0.0, 270)     # GND-Pads nach Süden (Fanout-Vias weg von TVS_M)
    # Dauerversorgung 3V3_AO am Ostrand: D3 an VIN_SCHUTZ (zwischen D1 und C3), D4/C7/C8 nördlich von U3
    P["D3"] = (93.6, 9.8, 180)
    P["D4"], P["C7"], P["C8"] = (112.0, 9.0, 180), (112.0, 11.2, 180), (111.6, 14.2, 0)   # AO_EIN an den Ost-Pads
    P["U3"] = (111.4, 21.0, 270)                                # Pins nach Norden: OUT (West) an C8, IN (Ost) an D4/C7
    # LT8645S um 90° gedreht: SW (Pins 12–16) nach Osten zur Drossel, VIN 21–23 / GND 17–19 nach Norden,
    # VIN 4–6 / GND 8–10 nach Süden (je ein 100-nF- und ein 4,7-µF-Eingangskondensator), RT/EN/SS/FB nach Westen
    P["U4"] = (88.0, 19.0, 90)
    P["C12"], P["C10"] = (88.6, 16.0, 0), (88.6, 13.9, 0)
    P["C9"], P["C11"] = (88.6, 22.0, 0), (88.6, 24.1, 0)
    reihe(["R10", "R11", "R12", "C14"], 83.4, 16.8, 0.0, 1.1, 0)
    P["C14"] = (83.4, 20.1, 180)   # GND-Pad nach Westen: dort passt sein festes Via (routing_haupt.fest_gnd), Ost-Seite ist zu eng
    reihe(["R15", "R14", "C15", "R13"], 83.4, 21.2, 0.0, 1.1, 0)
    P["Q2"] = (80.0, 26.0, 0)
    P["L1"] = (96.2, 19.0, 0)
    reihe(["C16", "C17", "C18", "C19"], 103.5, 17.0, 0.0, 2.6, 0)
    P["C20"] = (106.4, 26.0, 90)
    P["C23"] = (103.5, 37.5, 0)        # Superkondensator Ø 16 (25 F): Pad 1 = Ursprung, Körpermitte x 107,25
    P["U5"], P["L2"] = (91.7, 34.0, 0), (97.1, 33.6, 90)   # L2 östlich: LX/VCAP-Pins direkt gegenüber
    P["C21"], P["C22"] = (87.6, 32.5, 90), (97.1, 37.8, 0)      # C22 (VCAP) direkt unter dem VCAP-Pad von L2
    # ISET/FBS-Teiler direkt unter der linken Pinreihe von U5 (routing_haupt.fest_puffer)
    P["R20"], P["R22"], P["R21"] = (88.54, 37.2, 180), (90.06, 38.9, 0), (90.06, 40.0, 180)
    # FBCL/FBCH-Teiler direkt unter der rechten Pinreihe (R24 quer, R23/R25 darunter)
    P["R24"], P["R23"], P["R25"] = (93.89, 38.4, 0), (93.35, 39.9, 90), (94.45, 39.9, 270)
    reihe(["R26", "R27"], 94.1, 43.0, 1.1, 0.0, 90)
    # ---------------- PoC 12 V (TPS61175 aus 5V_SYS) und eFuses: Mitte, südlich der Koaxspuren ----------------
    # U37 um 180° gedreht: Ostreihe von Süd SW SW VIN EN SS SYNC AGND, Westreihe von Süd PGND PGND PGND NC FREQ FB COMP.
    # Schaltknoten (fest, routing_haupt.fest_poc): SW-Pins -> L15.2 (West-Pad) und -> D12-Anode (Süd); Kreis
    # SW -> D12 -> C234 -> PGND entlang der Südkante von U37. Ausgang nach Westen zu den eFuses.
    P["U37"] = (56.5, 12.8, 180)
    P["L15"] = (66.5, 12.3, 180)                                # Pad 2 (SW) West, Pad 1 (POC_VIN) Ost
    P["D12"] = (58.6, 17.6, 0)                                  # Kathode (POC_12V) West, Anode (SW) Ost
    reihe(["C234", "C235", "C236"], 53.8, 18.0, -2.5, 0.0, 90)  # POC_12V 3 × 22 µF, GND-Pad Nord (an PGND)
    P["F1"] = (66.2, 17.2, 0)                                   # 5V_SYS West (Vias in die In2-Fläche), POC_VIN Ost
    P["C230"], P["C231"] = (69.6, 17.2, 270), (71.2, 17.2, 270) # POC_VIN 10 µF, Pad 1 Nord (zu L15.1)
    P["C232"] = (59.4, 9.3, 0)                                  # 100 nF an 5V_SYS (VIN/EN)
    P["C233"] = (61.3, 11.4, 90)                                # Soft-Start, Pad 1 (SS) Süd
    P["R235"], P["C238"] = (53.6, 9.0, 180), (55.8, 9.0, 0)     # COMP: R zur C237, 47 pF
    P["C237"] = (51.3, 9.0, 180)
    P["R230"], P["R231"] = (51.3, 10.1, 0), (51.3, 11.2, 180)   # FB 180k/20k
    P["R232"] = (51.3, 12.3, 180)                               # FREQ 82k
    for k in range(3):                                          # eFuses TPS25961, OUT (Pin 1) NW, IN (Pin 6) NO
        P[f"U{34 + k}"] = (40.0 + 4.0 * k, 10.5, 0)
        P[f"C{204 + 10 * k}"] = (40.0 + 4.0 * k, 12.9, 0)
        P[f"R{202 + 10 * k}"] = (40.0 + 4.0 * k, 14.4, 0)
    reihe(["R236", "R237"], 46.0, 16.0, 0.0, 1.1, 0)            # OVLO-Teiler 100k/10k
    # ---------------- Wachhalter-µC, Beschleunigung ----------------
    P["U10"] = (72.0, 29.0, 0)
    reihe(["C50", "C51", "C52"], 66.0, 26.0, 0.0, 1.3, 0)
    P["Y1"], P["C53"], P["C54"] = (66.5, 33.5, 90), (64.5, 32.0, 90), (64.5, 35.0, 90)
    P["J2"] = (66.5, 41.5, 0)
    reihe(["R50", "R51", "R52", "R53", "R54", "R55", "R56", "R57"], 69.0, 22.0, 1.1, 0.0, 90)
    P["D10"], P["Q3"] = (78.5, 31.0, 90), (78.5, 35.5, 0)
    P["U11"] = (82.5, 32.0, 0)
    reihe(["C55", "C56", "R58", "R59", "R64"], 85.5, 30.5, 0.0, 1.3, 0)
    # ---------------- 3V3_M2 (TPS62933) nördlich der NVMe ----------------
    P["U6"], P["L3"] = (77.0, 41.0, 0), (82.0, 41.0, 0)
    # TPS62933-Datenblatt (Layout): Eingangskondensatoren direkt an VIN/GND (Pins 3/4, Westseite), Bootstrap direkt an
    # BST/SW (Pins 6/5, Ostseite), SS-Kondensator und FB-Teiler nördlich am Baustein. Bis 07.12.2026 saßen sie in einer
    # Reihe bei x 72, 4–6 mm entfernt und der Bootstrap auf der falschen Seite (kicad-happy DC-001).
    P["C31"], P["C30"] = (74.85, 41.5, 270), (73.1, 41.5, 270)     # 100 nF / 10 µF, Pad 1 (5V_SYS) oben
    P["C32"] = (79.0, 41.5, 270)                                    # Bootstrap, Pad 1 (BST) oben
    P["R30"], P["R31"] = (74.3, 38.9, 0), (76.2, 38.9, 0)              # FB-Teiler nordwestlich (FB = Pin 8)
    P["C33"] = (79.0, 39.5, 90)                                     # Soft-Start über C32, Pad 1 (SS) unten
    reihe(["C34", "C35", "C36"], 85.5, 38.0, 0.0, 2.6, 0)
    # ---------------- M.2 ----------------
    P["J5"] = (J5_XY[0], J5_XY[1], 90)
    P["H5"], P["H6"] = (J5_XY[0] + 1.5 + 40.25, J5_XY[1], 0), (J5_XY[0] + 1.5 + 28.25, J5_XY[1], 0)
    P["C60"], P["C61"] = (46.0, 50.2, 0), (46.0, 51.3, 0)    # im PCIe-A-Band (routing_haupt.X_KOND)
    reihe(["R70", "R71"], 74.5, 49.0, 0.0, 1.1, 0)
    reihe(["C62", "C63", "C64"], 74.5, 62.0, 0.0, 2.2, 0)
    P["J6"] = (J6_XY[0], J6_XY[1], 90)
    P["H7"] = (J6_XY[0] + 1.5 + 28.25, J6_XY[1], 0)
    P["C65"], P["C66"] = (60.1, 82.2, 0), (60.1, 81.0, 0)     # PCIe-B-TX vor J6 (routing_haupt.pcie_b)
    reihe(["R72", "R73", "R74", "R75"], 74.5, 72.0, 0.0, 1.1, 0)
    reihe(["C67", "C68"], 74.5, 88.0, 0.0, 2.2, 0)
    # 3V3_SYS unter der NVMe-Karte, 3V3_WLAN unter der WLAN-Karte
    P["U8"], P["L5"] = (82.0, 52.0, 0), (86.5, 52.0, 0)
    reihe(["C40", "C41", "C42", "R34", "R35"], 90.0, 50.0, 0.0, 1.5, 0)
    P["U7"], P["L4"] = (82.0, 79.0, 0), (86.5, 79.0, 0)
    reihe(["C37", "C38", "C39", "R32", "R33", "R36"], 90.0, 77.0, 0.0, 1.4, 0)
    # Eingangskondensator der TLV62569 direkt unter VIN (Pin 4) statt 7 mm entfernt hinter der Drossel (Datenblatt-
    # Layout; kicad-happy DC-001 07.12.2026). R34 bleibt, wo er war: an ihm beginnt die feste 3V3-Leitung zum GPS.
    P["C40"] = (83.9, 54.5, 0)
    P["C37"] = (83.9, 81.5, 0)
    # ---------------- GPS (Südost) ----------------
    P["U12"] = (106.5, 79.0, 0)
    reihe(["C70", "C71", "C72", "R77"], 100.0, 74.0, 0.0, 1.4, 0)
    P["J7"] = (105.0, 89.5, 0)
    reihe(["C73", "L6", "R76", "C74"], 100.0, 86.0, 0.0, 1.2, 0)
    return P


def _V(x, y):
    import pcbnew
    return pcbnew.VECTOR2I(pcbnew.FromMM(URSPRUNG[0] + x), pcbnew.FromMM(URSPRUNG[1] + y))


def linie(board, a, b, layer, w=0.1):
    import pcbnew
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(_V(*a))
    s.SetEnd(_V(*b))
    s.SetLayer(layer)
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)


def bogen(board, mitte, start, winkel, layer, w=0.1):
    import pcbnew
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(_V(*mitte))
    s.SetStart(_V(*start))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(winkel, pcbnew.DEGREES_T), True)
    s.SetLayer(layer)
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)


def umriss(board):
    import pcbnew
    E = pcbnew.Edge_Cuts
    r = ECKENRADIUS
    W, H, N = BREITE, HOEHE, NORD
    for a, b in (((r, N), (W - r, N)), ((W, N + r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, N + r))):
        linie(board, a, b, E)
    for (cx, cy), start in (((r, N + r), (0, N + r)), ((W - r, N + r), (W - r, N)), ((W - r, H - r), (W, H - r)),
                            ((r, H - r), (r, H))):
        bogen(board, (cx, cy), start, 90, E)


def platine_mit_bauteilen(netzliste, pfad):
    import pcbnew
    comps, nets = B.lies_netzliste(netzliste)
    teil = {t.ref: t for t in K.bauteile()}
    if Path(pfad).exists():
        Path(pfad).unlink()
    board = pcbnew.NewBoard(str(pfad))
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    netinfo = {}
    for name in nets:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni
    pin_netz = {k: name for name, kn in nets.items() for k in kn}
    pos = positionen()
    fehlend = [r for r, c in comps.items() if c["footprint"] and r not in pos]
    if fehlend:
        raise RuntimeError(f"ohne Platz: {sorted(fehlend)}")
    fps = {}
    for ref, c in comps.items():
        if not c["footprint"]:
            continue
        nick, name = c["footprint"].split(":")
        libpfad = str(PROJ / f"{K.FP_LIB}.pretty") if nick == K.FP_LIB else f"/usr/share/kicad/footprints/{nick}.pretty"
        fp = pcbnew.FootprintLoad(libpfad, name)
        if fp is None:
            raise RuntimeError(f"Footprint {c['footprint']} nicht gefunden")
        fp.SetFPID(pcbnew.LIB_ID(nick, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH(f"/{c['tstamp']}"))
        fp.SetSheetname("Root")
        fp.SetSheetfile(f"{K.PROJEKT}.kicad_sch")
        t = teil[ref]
        fp.GetField("Description").SetText(t.beschr)
        for feld, wert in (("Bemerkung", t.bem), ("Bestueckung", t.bestueckung), ("LCSC", t.lcsc),
                           ("MPN", t.mpn), ("Manufacturer", t.hersteller)):
            fp.SetField(feld, wert)
            fl = fp.GetField(feld)
            fl.SetLayer(pcbnew.F_Fab)
            fl.SetVisible(False)
        fp.SetExcludedFromBOM(not t.in_bom)
        x, y, r = pos[ref]
        board.Add(fp)
        fp.SetPosition(_V(x, y))
        fp.SetOrientationDegrees(r)
        for pad in fp.Pads():
            n = pin_netz.get((ref, pad.GetNumber()))
            if n:
                pad.SetNet(netinfo[n])
        fps[ref] = fp
    umriss(board)
    entzerren(fps)
    beschriften(board, fps)
    board.SynchronizeNetsAndNetClasses(True)
    return board, fps, netinfo, nets





def entzerren(fps, rand=0.6):
    """Kleine Teile (Courtyard < 30 mm²) bei Überlappung auf den nächsten freien Platz schieben (Spirale, 0,1 mm),
    große Teile bleiben fest. Reihenfolge = Reihenfolge in positionen(). Ausgabe: verschobene Teile."""
    import math
    import pcbnew
    from pcbnew import FromMM as mm, ToMM
    ox, oy = URSPRUNG

    def kasten(fp, dx=0.0, dy=0.0):
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        return (ToMM(bb.GetLeft()) - ox + dx, ToMM(bb.GetTop()) - oy + dy,
                ToMM(bb.GetRight()) - ox + dx, ToMM(bb.GetBottom()) - oy + dy)

    def schnitt(a, b):
        return a[0] < b[2] - 1e-3 and b[0] < a[2] - 1e-3 and a[1] < b[3] - 1e-3 and b[1] < a[3] - 1e-3

    reihenfolge = list(positionen())
    klein = [r for r in reihenfolge if r in fps and fps[r].GetCourtyard(pcbnew.F_CrtYd).OutlineCount()
             and (lambda k: (k[2] - k[0]) * (k[3] - k[1]))(kasten(fps[r])) < 30.0 and not r.startswith(("H", "FID"))]
    fest = [kasten(fps[r]) for r in reihenfolge if r in fps and r not in klein
            and fps[r].GetCourtyard(pcbnew.F_CrtYd).OutlineCount()]
    frei_von_sperre = {"C60", "C61", "C65", "C66"}
    klein_sperre = list(SPERRZONEN)
    kand = sorted({(round(i * 0.1, 2), round(j * 0.1, 2)) for i in range(-60, 61) for j in range(-60, 61)},
                  key=lambda d: (math.hypot(*d), d))
    belegt = list(fest)
    verschoben = []
    for r in klein:
        k0 = kasten(fps[r])
        for dx, dy in kand:
            k = (k0[0] + dx, k0[1] + dy, k0[2] + dx, k0[3] + dy)
            if k[0] < rand or k[1] < NORD + rand or k[2] > BREITE - rand or k[3] > HOEHE - rand:
                continue
            if not any(schnitt(k, b) for b in belegt) and \
                    (r in frei_von_sperre or not any(schnitt(k, z) for z in klein_sperre)):
                break
        else:
            raise RuntimeError(f"kein Platz für {r}")
        if dx or dy:
            fps[r].SetPosition(fps[r].GetPosition() + pcbnew.VECTOR2I(mm(dx), mm(dy)))
            verschoben.append(f"{r}({dx:+.1f},{dy:+.1f})")
        belegt.append(k)
    if verschoben:
        print(f"{len(verschoben)} kleine Teile verschoben:", " ".join(verschoben))


BESCHRIFTUNG = [("J11", "KAMERA 1"), ("J12", "KAMERA 2"), ("J13", "KAMERA 3"), ("J14", "KOAX 1"), ("J15", "KOAX 2"),
                ("J16", "KOAX 3"), ("J8", "MIC"), ("J1", "12 V", (77.8, NORD + 12.2)),
                ("J4", "SERVICE"), ("J3", "UART"), ("J2", "SWD"), ("J9", "LÜFTER"), ("J5", "NVMe"), ("J6", "WLAN"),
                ("J7", "GPS"), ("SW1", "RESET"), ("SW2", "MASKROM"), ("SW3", "EIN")]
KENNUNG = ("DASHCAM HAUPTPLATINE E6 12/2026\nLIZENZ: CERN-OHL-W V2", (60.0, 47.0))


def druckstriche_entfernen(fps):
    """Bestückungsdruck-Striche kleiner R/C und der Taster, die den Druck eines Nachbarn berühren, sowie Striche über
    die Platinenkante hinaus entfallen (Kupfer bleibt unberührt; KiCad meldet dafür lib_footprint_mismatch)."""
    import pcbnew
    from pcbnew import FromMM as mm
    ox, oy = URSPRUNG

    def kasten(g, d):
        bb = g.GetBoundingBox()
        return (bb.GetLeft() - mm(d), bb.GetTop() - mm(d), bb.GetRight() + mm(d), bb.GetBottom() + mm(d))
    alle = [(fp.GetReference(), g) for fp in fps.values() for g in fp.GraphicalItems()
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != "PCB_FIELD"]
    rand = (mm(ox + 0.15), mm(oy + NORD + 0.15), mm(ox + BREITE - 0.15), mm(oy + HOEHE - 0.15))
    weg = []
    for ref, g in alle:
        a = kasten(g, 0.0)
        if a[0] < rand[0] or a[1] < rand[1] or a[2] > rand[2] or a[3] > rand[3]:
            weg.append((ref, g))
            continue
        if not (ref[:1] in ("R", "C") or ref.startswith("SW")):
            continue
        a = kasten(g, 0.2)
        if any(r2 != ref and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
               for r2, h in alle for b in [kasten(h, 0.0)]):
            weg.append((ref, g))
    for ref, g in weg:
        fps[ref].Remove(g)
    if weg:
        print(f"{len(weg)} Druckstriche an Nachbarn/Kante entfernt.")
    druck_j8_kuerzen(fps)
    return len(weg)


def druck_j8_kuerzen(fps):
    """Die südliche Umrisslinie der Mikrofonbuchse J8 überlappte das Pin-1-Dreieck der ESD-Diode D8 (DRC silk_overlap,
    Entwurf 6, 07.12.2026 – dort zuerst von Hand an der Platine behoben). Die Linie beginnt deshalb erst 0,2 mm östlich
    des D8-Drucks."""
    import pcbnew
    from pcbnew import FromMM as mm
    if "J8" not in fps or "D8" not in fps:
        return 0
    d8 = [g.GetBoundingBox() for g in fps["D8"].GraphicalItems()
          if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_POLY]
    n = 0
    for g in fps["J8"].GraphicalItems():
        if g.GetLayer() != pcbnew.F_SilkS or g.GetClass() != "PCB_SHAPE" or g.GetShape() != pcbnew.SHAPE_T_SEGMENT:
            continue
        s, e = g.GetStart(), g.GetEnd()
        if s.y != e.y:
            continue
        for bb in d8:
            if bb.GetTop() - mm(0.2) <= s.y <= bb.GetBottom() + mm(0.2) and min(s.x, e.x) < bb.GetRight() + mm(0.2) < max(s.x, e.x):
                neu = pcbnew.VECTOR2I(bb.GetRight() + mm(0.2), s.y)
                if s.x < e.x:
                    g.SetStart(neu)
                else:
                    g.SetEnd(neu)
                n += 1
    return n


def beschriften(board, fps):
    """Referenzen/Werte auf F.Fab; Beschriftung auf F.SilkS an einer freien Stelle neben dem Bauteil."""
    import pcbnew
    from pcbnew import FromMM as mm, ToMM
    ox, oy = URSPRUNG
    for fp in fps.values():
        for feld in (fp.Reference(), fp.Value()):
            feld.SetLayer(pcbnew.F_Fab)
    druckstriche_entfernen(fps)
    pads = []
    for fp in fps.values():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            pads.append((ToMM(bb.GetLeft()) - ox - 0.2, ToMM(bb.GetTop()) - oy - 0.2,
                         ToMM(bb.GetRight()) - ox + 0.2, ToMM(bb.GetBottom()) - oy + 0.2))
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != "PCB_FIELD":
                bb = g.GetBoundingBox()
                pads.append((ToMM(bb.GetLeft()) - ox - 0.15, ToMM(bb.GetTop()) - oy - 0.15,
                             ToMM(bb.GetRight()) - ox + 0.15, ToMM(bb.GetBottom()) - oy + 0.15))
    belegt = []

    def frei(r):
        if r[0] < 0.6 or r[1] < NORD + 0.6 or r[2] > BREITE - 0.6 or r[3] > HOEHE - 0.6:
            return False
        return not any(r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] for q in pads + belegt)

    def text(s, x, y, h=0.8, w=0.12):
        tx = pcbnew.PCB_TEXT(board)
        tx.SetText(s)
        tx.SetLayer(pcbnew.F_SilkS)
        tx.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h)))
        tx.SetTextThickness(mm(w))
        tx.SetPosition(_V(x, y))
        tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        tx.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        board.Add(tx)
    s, (kx, ky) = KENNUNG
    tx = pcbnew.PCB_TEXT(board)                       # Platinenkennung auf der Rückseite (Vorderseite ist voll)
    tx.SetText(s)
    tx.SetLayer(pcbnew.B_SilkS)
    tx.SetMirrored(True)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    tx.SetTextThickness(mm(0.13))
    tx.SetPosition(_V(kx, ky - 13.0))
    tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    board.Add(tx)
    fehlend = []
    for ref, s, *fest in BESCHRIFTUNG:
        if fest:                                      # feste Stelle (dichte Umgebung)
            x, y = fest[0]
            text(s, x, y, 0.8, 0.12)
            continue
        c = fps[ref].GetCourtyard(pcbnew.F_CrtYd).BBox()
        x0, y0 = ToMM(c.GetLeft()) - ox, ToMM(c.GetTop()) - oy
        x1, y1 = ToMM(c.GetRight()) - ox, ToMM(c.GetBottom()) - oy
        bw, bh = 0.9 * len(s) * 0.8 + 0.3, 1.4
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        kand = [(xm, y0 - bh / 2 - 0.1), (xm, y1 + bh / 2 + 0.1), (x0 - bw / 2 - 0.1, ym), (x1 + bw / 2 + 0.1, ym)]
        kand += [(xm + dx, y0 - bh / 2 - 0.1 - dy) for dy in (0.0, 0.6) for dx in (-2, 2, -4, 4)]
        kand += [(xm + dx, y1 + bh / 2 + 0.1 + dy) for dy in (0.0, 0.6) for dx in (-2, 2, -4, 4)]
        kand += [(x, y) for x in (xm - 1, xm, xm + 1) for y in (ym - 0.8, ym, ym + 0.8)]       # auf dem Körper
        for (x, y) in kand:
            r = (x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2)
            if frei(r):
                text(s, x, y, 0.8, 0.12)
                belegt.append(r)
                break
        else:
            fehlend.append(ref)
    if fehlend:
        print("Beschriftung ohne freien Platz:", ", ".join(fehlend))



def pruefe_platzierung(board, fps):
    """Courtyard-Überlappungen, Pads zu nah am Rand."""
    import pcbnew
    from pcbnew import FromMM as mm, ToMM
    ox, oy = URSPRUNG
    fehler = []
    liste = [(ref, fp.GetCourtyard(pcbnew.F_CrtYd)) for ref, fp in fps.items() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount()]
    for i in range(len(liste)):
        for j in range(i + 1, len(liste)):
            s = pcbnew.SHAPE_POLY_SET(liste[i][1])
            s.BooleanIntersection(liste[j][1])
            if s.OutlineCount() and s.Area() > mm(0.01) * mm(0.01):
                fehler.append(f"Courtyard {liste[i][0]} / {liste[j][0]}")
    for ref, fp in fps.items():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x0, y0 = ToMM(bb.GetLeft()) - ox, ToMM(bb.GetTop()) - oy
            x1, y1 = ToMM(bb.GetRight()) - ox, ToMM(bb.GetBottom()) - oy
            # FAKRA-Randbuchsen: Mittelpad laut Datenblatt 0,3 mm von der Kante (Kupfer-Randabstand der Regeln 0,2)
            if (x0 < 0.4 or y0 < NORD + 0.4 or x1 > BREITE - 0.4 or y1 > HOEHE - 0.4) and not ref.startswith("H") \
                    and ref not in ("J14", "J15", "J16"):
                fehler.append(f"Pad {ref}.{p.GetNumber()} am Rand")
                break
    return fehler


def platzierung(netzliste):
    pfad = PROJ / f"{K.PROJEKT}.kicad_pcb"
    board, fps, _, _ = platine_mit_bauteilen(netzliste, pfad)
    board.Save(str(pfad))
    fehler = pruefe_platzierung(board, fps)
    for x in fehler:
        print("  -", x)
    print(f"Platzierung: {len(fps)} Bauteile, {len(fehler)} Befunde")
    return fehler


def bild(png):
    """Platzierungsbild: Courtyards, Pads, Luftlinien (je Netz kürzester Spannbaum, ohne GND)."""
    import math
    import pcbnew
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    board = pcbnew.LoadBoard(str(PROJ / f"{K.PROJEKT}.kicad_pcb"))
    ox, oy = URSPRUNG
    T = pcbnew.ToMM
    fig, ax = plt.subplots(figsize=(BREITE / 6, (HOEHE - NORD) / 6), dpi=110)
    ax.add_patch(Rectangle((0, NORD), BREITE, HOEHE - NORD, fill=False, lw=1.2, ec="k"))
    netze = {}
    for fp in board.GetFootprints():
        c = fp.GetCourtyard(pcbnew.F_CrtYd)
        if c.OutlineCount():
            bb = c.BBox()
            ax.add_patch(Rectangle((T(bb.GetLeft()) - ox, T(bb.GetTop()) - oy), T(bb.GetWidth()), T(bb.GetHeight()),
                                   fill=False, lw=0.4, ec="0.5"))
            ax.text(T(fp.GetPosition().x) - ox, T(fp.GetPosition().y) - oy, fp.GetReference(), fontsize=3.2,
                    ha="center", va="center", color="b")
        for p in fp.Pads():
            q = (T(p.GetPosition().x) - ox, T(p.GetPosition().y) - oy)
            ax.plot(*q, ".", ms=0.6, color="orange")
            n = p.GetNetname()
            if n and n != "GND":
                netze.setdefault(n, []).append(q)
    for n, pts in netze.items():
        pts = list(dict.fromkeys(pts))
        if len(pts) < 2:
            continue
        drin, rest = [pts[0]], pts[1:]
        while rest:
            d, a, b = min((math.dist(a, b), a, b) for a in drin for b in rest)
            farbe = "r" if any(s in n for s in ("CSI", "PCIE", "GMSL", "_A_", "_M_", "KOAX", "_RX", "_B_", "_C_", "M2", "USB")) else "g"
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.25, color=farbe)
            drin.append(b)
            rest.remove(b)
    ax.set_xlim(-1, BREITE + 1)
    ax.set_ylim(HOEHE + 1, NORD - 1)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, int(BREITE) + 1, 10))
    ax.set_yticks(range(int(NORD), int(HOEHE) + 1, 10))
    ax.grid(lw=0.2)
    ax.tick_params(labelsize=5)
    fig.savefig(png, bbox_inches="tight")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "platzierung":
        platzierung(sys.argv[2])
    elif cmd == "bild":
        bild(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
