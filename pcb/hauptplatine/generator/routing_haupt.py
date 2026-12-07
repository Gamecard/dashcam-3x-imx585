#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Hauptplatine: Routing (Entwurf 5, 06.12.2026)

  vorbereiten NETZLISTE          -> Platine aus der Platzierung, feste schnelle Leitungen, DSN für Freerouting
  test NETZLISTE PNG [x0 y0 x1 y1] -> nur Platzierung + feste Leitungen + Prüfung, Bild eines Ausschnitts
  freerouting JAR DSN SES UMG N  -> N Netzreihenfolgen, beste SES
  fertigstellen SES              -> SES einlesen, Flächen (GND alle Lagen, 5V_SYS-Insel In2), Stitching, Nachbindung

Lagen (JLC04161H-7628, 1,6 mm): L1 Bauteile/Signale (Bezug In1 = GND), L2 (In1) GND durchgehend, L3 (In2) GND mit
5V_SYS-Insel unter dem Modul (Strom zu U13A 77–87), L4 Signale (Bezug In2).

Fest verlegt (gesperrt, vor dem Freerouting):
  CSI   CM5 U13B Innenreihe -> Vias in der Reihenlücke -> L4 nach Norden -> Via-Raster (Pinraster, versetzt) südlich
        des MAX96724 -> L1 zu den Pins. Takt kreuzt D2: Takt steigt bei y≈47 auf L1 und läuft über D2 hinweg.
        P/N an allen Paaren im Netz getauscht (MAX96724 pol_map) – siehe teile_haupt.py.
  PCIe A  U13B Außenreihe -> L1 Nord -> Ost (y 48,6/49,6/50,6) -> J5; RX taucht vor J5 auf L4 (kreuzt TX), TX über C60/C61.
  Kameras USB-C-Buchse -> Weiche 1 -> A-Paar (L1, Spurlage Y_A) -> Weiche 2 B; FAKRA-Mitte -> Koaxspur 50 Ω (L1, Y_K)
        -> Koppel-C -> Weiche 2 C; Weiche 2 A -> Koppel-C -> MAX96724 wie in Entwurf 4.
"""
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

import dashcam_haupt as K      # noqa: E402
import layout_haupt as L       # noqa: E402
import routing_basis as RB     # noqa: E402

PROJ = K.PROJ
RB.URSPRUNG = L.URSPRUNG
RB.NETZKLASSEN = K.NETZKLASSEN
RB.FLAECHENNETZE = ("GND",)
RB.LEISTUNGSNETZE = ("5V_SYS", "KL30", "LTC_SRC", "LTC_SENSE", "TVS_M", "VIN_SCHUTZ", "3V3_M2", "3V3_WLAN", "3V3_SYS", "VCAP", "CAM1_VBUS",
                     "CAM2_VBUS", "CAM3_VBUS", "POC_VIN", "POC_12V", "CAM1_POC", "CAM2_POC", "CAM3_POC")
# In2: überwiegend 5V_SYS (Strom zum CM5 und zu allen Reglern). GND bleibt nur unter den L4-Hochgeschwindigkeitsstrecken
# (Bezugsebene): Kamera-RX1 unter den Buchsen und das FAKRA-Mittelpad (Nordstreifen), GMSL-A-Seite + CSI,
# PCIe A RX + PCIe B/USB_H0. Nordstreifen (Entwurf 5): GND | 5V-Streifen (TPS2051C) | 3V3-Streifen (Weichen 1),
# 3V3 über einen Arm an der Westkante mit dem Streifen unter den Weichen 2 verbunden.
N_ = L.NORD
# 3V3-Streifen im Nordblock (Weichen 1) reicht nach Osten bis unter FB1 (Audio-3V3, Ausbuchtung nach Norden für dessen
# Fanout-Via). Der 5V-Streifen der TPS2051C hängt dann nur noch bei x 106,5–116 am 5V-Hauptgebiet (≤ 1,5 A, ca. 20 mV).
XB0, XB1, YB = 102.9, 106.5, -10.6
GND_IN2 = [[(0, N_), (L.BREITE, N_), (L.BREITE, N_ + 13.0), (0, N_ + 13.0)],
           [(2.5, N_ + 22.9), (37.0, N_ + 22.9), (37.0, 18.6), (2.5, 18.6)],
           [(0, 22.9), (37.0, 22.9), (37.0, 58.5), (0, 58.5)],
           [(52.0, 45.0), (67.0, 45.0), (67.0, 94.0), (52.0, 94.0)]]
# 3V3_SYS in In2: Streifen unter den Weichen 2 (y 18,6–22,9; Ausbuchtung zu U33/C156) und unter den Weichen 1 im
# Nordblock, Korridor x 84,3–87 vom Regler (U8/L5, Ausgang x 84,3–92,5 / y 51–55) nach Norden (östlich davon liegen
# die 5V-Pads von Puffer und Buck). Kein 3V3-Block am GPS: er zwang den 5V-Strom zum CM5 auf einen Umweg über den
# Ostrand (Spannungsabfall-Simulation 05.12.: 79 mV, Engstelle bei x 92–106 / y 80–86); GPS-3V3 (~25 mA) läuft außen.
V33_IN2 = [(0, N_ + 18.6), (XB0, N_ + 18.6), (XB0, YB), (XB1, YB), (XB1, N_ + 22.9), (2.5, N_ + 22.9), (2.5, 18.6),
           (85.2, 18.6), (85.2, 22.9), (87.0, 22.9), (87.0, 51.0), (92.5, 51.0),
           (92.5, 55.0), (84.3, 55.0), (84.3, 22.9), (47.0, 22.9), (47.0, 27.5), (37.0, 27.5), (37.0, 22.9), (0, 22.9)]
INSEL_5V = [(0, N_ + 13.0), (L.BREITE, N_ + 13.0), (L.BREITE, 94.0), (67.0, 94.0), (67.0, 45.0), (52.0, 45.0),
            (52.0, 94.0), (0, 94.0), (0, 58.5), (37.0, 58.5), (37.0, 27.5), (47.0, 27.5), (47.0, 22.9), (84.3, 22.9),
            (84.3, 55.0), (92.5, 55.0), (92.5, 51.0), (87.0, 51.0), (87.0, 22.9), (85.2, 22.9), (85.2, 18.6),
            (37.0, 18.6), (37.0, N_ + 22.9), (XB1, N_ + 22.9), (XB1, YB), (XB0, YB), (XB0, N_ + 18.6), (0, N_ + 18.6)]
# Auflage für ein Wärmeleitpad zum Gehäuse unter der 5V-Stufe (U4/L1/Eingangs- und Ausgangskondensatoren, Wärme-
# Simulation 05.12.): auf B.Cu keine Bahnen, damit dort eine geschlossene GND-Fläche liegt (Vias erlaubt, abgedeckt).
WAERMEPAD = (84.0, 12.0, 101.0, 27.0)          # 5V-Buck U4/L1
WAERMEPAD_M2 = (73.5, 37.8, 85.0, 45.0)        # 3V3_M2-Buck U6/L3 (Wärmesimulation: heißester Punkt mit Pad)
IN2_NETZE = {"5V_SYS": INSEL_5V, "3V3_SYS": V33_IN2}
LEISTUNGS_VIA_NETZE = {"5V_SYS": {"L1", "C16", "C17", "C18", "C19", "C20", "U6", "U7", "U8", "U5", "U31", "U32", "F1"},
                       "3V3_M2": {"L3", "C34", "J5"}, "3V3_WLAN": {"L4", "J6"}, "3V3_SYS": {"L5"},
                       "VIN_SCHUTZ": {"U4", "C3", "D1", "C4", "C13"},
                       "POC_12V": {"D12", "C234", "C235", "C236"}, "POC_VIN": {"L15", "C230", "C231"}}
AUSGANG_GND_TEILE = {"U3", "U4", "U5", "U6", "U7", "U8", "U31", "U32", "U33", "C16", "C17", "C18", "C19", "C20",
                     "U37", "C230", "C231", "C232", "C234", "C235", "C236"}

VIA_D, VIA_BOHR = 0.45, 0.25
W_MIPI, A_MIPI = 0.25, 0.45      # Bahn, Mittenabstand im Paar (100 Ω laut simulation/impedanz)
W_PCIE, A_PCIE = 0.30, 0.45      # 85 Ω (simulation/impedanz: 0,304 mm)
W_GMSL, A_GMSL = 0.25, 0.45
W_KOAX = 0.36                    # 50 Ω Mikrostreifen über In1 (JLC04161H-7628, h 0,21, εr 4,4)
# Spurlagen im Nordstreifen (y der Waagerechten): A = Weiche 1 -> Weiche 2 (Paar), K = FAKRA -> Koppel-C. Nord -> Süd
# K1 < A2 < K2 < A3 < K3, alles auf L1 und kreuzungsfrei (Enden liegen oben wie unten in derselben Reihenfolge);
# A1 hat keine Waagerechte (Weiche 1 und 2 von Kamera 1 übereinander). K1 unter den Befestigungslöchern H8–H10.
Y_A = {1: L.NORD + 23.5, 2: L.NORD + 28.5, 3: L.NORD + 31.5}
Y_K = {1: L.NORD + 27.0, 2: L.NORD + 30.0, 3: L.NORD + 33.0}


class Wege:
    """Feste Leitungen mit Längenbuchhaltung je Netz."""
    def __init__(self, Ku):
        self.Ku = Ku
        self.l = {}

    def zug(self, netz, pts, w, lage="F"):
        self.Ku.zug(pts, w, netz, lage, gruppe=netz)
        l, v = self.l.get(netz, (0.0, 0))
        self.l[netz] = (l + RB.laenge(pts), v)

    def via(self, netz, p):
        self.Ku.via_setzen(p, netz, VIA_D, VIA_BOHR, gruppe=netz)
        l, v = self.l.get(netz, (0.0, 0))
        self.l[netz] = (l, v + 1)

    def netz_von(self, ref, pin):
        return self.netze(ref, pin)

    def laenge(self, netz):
        l, v = self.l.get(netz, (0.0, 0))
        return l + v * RB.VIA_LAENGE


def paar(W, n_p, n_n, mitte, w, a, lage, p_rechts):
    """Paar entlang einer Mittellinie: p_rechts = P rechts der Laufrichtung (y nach unten)."""
    d = a / 2
    W.zug(n_p, RB.versatz(mitte, d if p_rechts else -d), w, lage)
    W.zug(n_n, RB.versatz(mitte, -d if p_rechts else d), w, lage)


# =============================================================================
#  CSI: CM5 (U13B Innenreihe) -> MAX96724 Port A (Südseite)
#  CM5 west->ost: D0 D1 CLK D2 D3; MAX west->ost: D0 (CKC frei) D1 D2 CLK D3 -> Takt kreuzt D2 auf L1.
# =============================================================================
CSI = [  # Spur, CM5 N, CM5 P, MAX N, MAX P   (MAX-Pins nach dem P/N-Tausch)
    ("D0", "115", "117", "31", "32"),
    ("D1", "121", "123", "35", "36"),
    ("CLK", "127", "129", "39", "40"),
    ("D2", "133", "135", "37", "38"),
    ("D3", "139", "141", "41", "42"),
]
Y_VN, Y_VP = 42.1, 43.0          # Via-Raster südlich des MAX (N-Reihe näher am Chip), Raster 1,0 je Reihe
Y_LUECKE_N, Y_LUECKE_P = 55.45, 54.4   # Vias in der Lücke zwischen den U13B-Reihen
Y_L4 = 53.8                      # ab hier laufen die Paare auf L4 mit 0,45 Mittenabstand nach Norden
# 45°-Versätze auf L4: Linie x + y = c (nach Norden steigt x); je Spur (c_N, c_P, Ziel-x N)
VERSATZ = {"D3": 84.4, "D2": 83.05, "D1": 73.0, "D0": 71.65}
D_C = 0.45 * 2 ** 0.5            # c-Abstand zweier paralleler 45°-Linien im Mittenabstand 0,45


def csi(W, pp):
    for spur, cn, cp, mn, mp in CSI:
        n_n, n_p = f"CSI_{spur}_N", f"CSI_{spur}_P"
        (xn, yi), (xp, _) = pp("U1", cn), pp("U1", cp)
        (mxn, my), (mxp, _) = pp("U30", mn), pp("U30", mp)
        # L1 in der Reihenlücke: N gerade nach Norden, P 0,25 nach Osten versetzt (weg vom N-Via)
        vn, vp = (xn, Y_LUECKE_N), (xp + 0.25, Y_LUECKE_P)
        W.zug(n_n, [(xn, yi), vn], W_MIPI)
        W.zug(n_p, [(xp, yi), (xp, 55.85), (xp + 0.25, 55.6), vp], W_MIPI)
        W.via(n_n, vn)
        W.via(n_p, vp)
        ln, lp = xn + 0.2, xp + 0.25                      # Spuren auf L4
        n_pts = [vn, (xn, Y_L4 + 0.2), (ln, Y_L4)]
        p_pts = [vp, (lp, Y_L4)]
        if spur == "CLK":
            # L4 gerade bis vor das PCIe-Band, Vias, L1 nach Osten über D2 hinweg, dann nach Norden zu den Pins
            v2n, v2p = (ln, 46.3), (lp + 0.2, 47.1)
            W.zug(n_n, n_pts + [v2n], W_MIPI, "B")
            W.zug(n_p, p_pts + [(lp, v2p[1] + 0.2), v2p], W_MIPI, "B")
            W.via(n_n, v2n)
            W.via(n_p, v2p)
            c_n = mxn + 46.3 - 0.3                       # 45°-Ecke (x - y = konst. nach Nordost)
            W.zug(n_n, [v2n, (mxn - 0.3, 46.3), (mxn, 46.0), (mxn, my)], W_MIPI)
            y_p = 46.75
            ecke = 0.3 + D_C - 0.45                      # Außenbahn: Ecke so, dass die Diagonalen parallel laufen
            W.zug(n_p, [v2p, (v2p[0] + 0.35, y_p), (mxp - ecke - 0.45 + 0.45, y_p), (mxp, y_p - ecke - 0.0),
                        (mxp, my)], W_MIPI)
            del c_n
            continue
        c_n = VERSATZ[spur]
        c_p = c_n + D_C
        W.zug(n_n, n_pts + [(ln, c_n - ln), (mxn, c_n - mxn), (mxn, Y_VN)], W_MIPI, "B")
        W.zug(n_p, p_pts + [(lp, c_p - lp), (mxp, c_p - mxp), (mxp, Y_VP)], W_MIPI, "B")
        W.via(n_n, (mxn, Y_VN))
        W.via(n_p, (mxp, Y_VP))
        W.zug(n_n, [(mxn, Y_VN), (mxn, my)], W_MIPI)
        W.zug(n_p, [(mxp, Y_VP), (mxp, my)], W_MIPI)


# =============================================================================
#  PCIe A: CM5 (U13B Außenreihe) -> J5 (M.2-M). CM5 west->ost CLK RX TX, J5 nord->süd CLK TX RX:
#  RX taucht bei x 52,8 auf L4, läuft schräg unter TX durch und kommt vor J5 wieder auf L1.
#  TX-Koppelkondensatoren C60/C61 nebeneinander im Band (Spuren dort auf 1,1 mm gespreizt).
# =============================================================================
Y_PCIE = {"CLK": 48.3, "RX": 49.3, "TX": 50.75}
X_KOND = 46.0


def pcie_a(W, pp, pn, extra=None):
    """extra: {Paar: Zusatzlänge der N-Bahn} – Beulen nach Osten im senkrechten Abgang (P liegt außen in der
    Rechtskurve zum Band und wird sonst ~0,75 mm länger)."""
    d = A_PCIE / 2
    extra = extra or {}
    for name, pin_p, pin_n in (("CLK", "110", "112"), ("RX", "116", "118"), ("TX", "122", "124")):
        n_p, n_n = f"PCIE_A_{name}_P", f"PCIE_A_{name}_N"
        (xp, yo), (xn, _) = pp("U1", pin_p), pp("U1", pin_n)
        xc, yk = (xp + xn) / 2, Y_PCIE[name]
        y_b = yk + 0.4                                   # Ende des Abgangs (Beginn der Kurve)
        W.zug(n_p, [(xp, yo), (xp, yo - 0.55), (xc - d, yo - 0.8), (xc - d, y_b + 0.4)], W_PCIE)
        n_stub = [(xn, yo), (xn, yo - 0.55), (xc + d, yo - 0.8), (xc + d, y_b + 0.4)]
        if extra.get(name, 0) > 0.02 and name == "CLK":
            anz = 2
            n_stub, _ = RB.beulen(n_stub, 2, yo - 1.0, anz, extra[name], +1)
        W.zug(n_n, n_stub, W_PCIE)
        start = [(xc, y_b + 0.4), (xc, y_b), (xc + 0.4, yk)]
        if name == "CLK":
            yj = (pp("J5", "55")[1] + pp("J5", "53")[1]) / 2
            x_d = 60.0 - (yj - yk)
            paar(W, n_p, n_n, start + [(x_d, yk), (60.0, yj), (62.0, yj)], W_PCIE, A_PCIE, "F", p_rechts=False)
            W.zug(n_p, [(62.0, yj - d), pp("J5", "55")], W_PCIE)
            W.zug(n_n, [(62.0, yj + d), pp("J5", "53")], W_PCIE)
        elif name == "RX":
            mitte = start + [(52.4, yk)]
            lp_, ln_ = RB.versatz(mitte, -d), RB.versatz(mitte, d)
            if extra.get(name, 0) > 0.02:                # Ausgleich im Band (Süd), östlich der GND-Leitung
                ln_, _ = RB.beulen(ln_, len(ln_) - 2, 36.5, 3, extra[name], +1)
            W.zug(n_p, lp_, W_PCIE)
            W.zug(n_n, ln_, W_PCIE)
            vp, vn = (53.4, yk - d), (52.8, yk + d + 0.225)
            W.zug(n_p, [(52.4, yk - d), vp], W_PCIE)
            W.zug(n_n, [(52.4, yk + d), (vn[0] - 0.225, yk + d), vn], W_PCIE)
            W.via(n_p, vp)
            W.via(n_n, vn)
            (_, jyp), (_, jyn) = pp("J5", "43"), pp("J5", "41")
            c_p = 60.4 - jyp                             # Diagonale x - y = c (nach Südost)
            c_n = c_p - D_C
            ep, en = (61.0, jyp), (c_n + jyn, jyn)
            W.zug(n_p, [vp, (c_p + vp[1], vp[1]), (60.4, jyp), ep], W_PCIE, "B")
            W.zug(n_n, [vn, (c_n + vn[1], vn[1]), en], W_PCIE, "B")
            W.via(n_p, ep)
            W.via(n_n, en)
            W.zug(n_p, [ep, pp("J5", "43")], W_PCIE)
            W.zug(n_n, [en, pp("J5", "41")], W_PCIE)
        else:
            # TX bis vor die Kondensatoren, Spreizung auf 1,1 mm, hinter den Kondensatoren M2M_TX_* zu J5 49/47
            k0, k1 = X_KOND - 1.6, X_KOND + 1.6
            mitte = start + [(k0, yk)]
            W.zug(n_p, RB.versatz(mitte, -d), W_PCIE)
            n_lane = RB.versatz(mitte, d)
            if extra.get(name, 0) > 0.02:                # Abgang zu kurz: Beule nach Süden im Band
                n_lane, _ = RB.beulen(n_lane, len(n_lane) - 2, 34.0, 1, extra[name], +1)
            W.zug(n_n, n_lane, W_PCIE)
            a_p, b_p = pn("C60", n_p), pn("C60", "M2M_TX_P")
            a_n, b_n = pn("C61", n_n), pn("C61", "M2M_TX_N")
            W.zug(n_p, [(k0, yk - d), (k0 + 0.325, a_p[1]), a_p], W_PCIE)
            W.zug(n_n, [(k0, yk + d), (k0 + 0.325, a_n[1]), a_n], W_PCIE)
            yj = (pp("J5", "49")[1] + pp("J5", "47")[1]) / 2
            x_d = 59.8 - (yj - yk)
            W.zug("M2M_TX_P", [b_p, (k1 - 0.325, b_p[1]), (k1, yk - d)], W_PCIE)
            W.zug("M2M_TX_N", [b_n, (k1 - 0.325, b_n[1]), (k1, yk + d)], W_PCIE)
            paar(W, "M2M_TX_P", "M2M_TX_N", [(k1, yk), (x_d, yk), (59.8, yj), (62.0, yj)], W_PCIE, A_PCIE, "F",
                 p_rechts=False)
            W.zug("M2M_TX_P", [(62.0, yj - d), pp("J5", "49")], W_PCIE)
            W.zug("M2M_TX_N", [(62.0, yj + d), pp("J5", "47")], W_PCIE)


# =============================================================================
#  PCIe B + USB_H0: CM5 J1 Innenreihe -> J6 (M.2-E). J1 nord->süd USB RX TX CLK, J6 nord->süd CLK RX TX USB.
#  Alle vier Paare: Vias in der Lücke zwischen den J1-Reihen, L4 unter der Außenreihe durch. RX/TX bleiben auf L4
#  (TX über C65/C66 vor J6), CLK steigt hinter der Außenreihe auf L1 und kreuzt RX/TX. USB läuft auf L4 östlich
#  unter J6 herum; die dabei gedrehte Paarlage wird am Ende aufgelöst (DM steigt östlich von J6 auf L1).
# =============================================================================
W_USB, A_USB = 0.28, 0.45


def pcie_b(W, pp, pn, extra=None):
    """extra: {"TX"/"USB": P − N}: Beulen in N (TX: nach Osten im Südlauf, USB: nach Osten im Südlauf)."""
    extra = extra or {}
    xi = pp("U1", "365")[0]
    xw, xe, x0 = xi + 0.84, xi + 2.24, xi + 3.64          # Via-Spalten in der Reihenlücke, Ende der Spreizung
    paare = {"USB": ("365", "363", "USB_H0_DM", "USB_H0_DP", W_USB, A_USB),
             "RX": ("359", "357", "PCIE_B_RX_N", "PCIE_B_RX_P", W_PCIE, A_PCIE),
             "TX": ("353", "351", "PCIE_B_TX_N", "PCIE_B_TX_P", W_PCIE, A_PCIE),
             "CLK": ("341", "339", "PCIE_B_CLK_N", "PCIE_B_CLK_P", W_PCIE, A_PCIE)}
    mitte = {}
    for name, (pin_n, pin_p, n_n, n_p, w, a) in paare.items():
        pad_n, pad_p = pp("U1", pin_n), pp("U1", pin_p)
        vn, vp = (xw, pad_n[1] - 0.15), (xe, pad_p[1] + 0.15)
        W.zug(n_n, [pad_n, (xi + 0.55, pad_n[1]), (xi + 0.7, vn[1]), vn], w)
        W.zug(n_p, [pad_p, (xi + 0.55, pad_p[1]), (xi + 0.7, vp[1]), vp], w)
        W.via(n_n, vn)
        W.via(n_p, vp)
        yc = (pad_n[1] + pad_p[1]) / 2
        if name == "CLK":                              # CLK läuft gespreizt weiter zu den Vias (kein Stummel)
            W.zug(n_n, [vn, (x0, vn[1])], w, "B")
            W.zug(n_p, [vp, (x0, vp[1])], w, "B")
        else:
            W.zug(n_n, [vn, (x0, vn[1]), (x0 + 0.125, yc - a / 2)], w, "B")
            W.zug(n_p, [vp, (x0, vp[1]), (x0 + 0.125, yc + a / 2)], w, "B")
        mitte[name] = (x0 + 0.125, yc)
    d = A_PCIE / 2
    # --- RX: L4 Ost, Süd (x 59,8), Ost bei y 80 -> Vias vor J6
    s = mitte["RX"]
    jn, jp = pp("J6", "43"), pp("J6", "41")
    yj = (jn[1] + jp[1]) / 2
    m = [s, (59.4, s[1]), (59.8, s[1] + 0.4), (59.8, yj - 0.4), (60.2, yj), (61.0, yj)]
    ln, lp = RB.versatz(m, -d), RB.versatz(m, d)
    vn, vp = (61.3, yj - 0.4), (61.9, jp[1])
    W.zug("PCIE_B_RX_N", ln + [(61.0 + 0.175, vn[1]), vn], W_PCIE, "B")
    W.zug("PCIE_B_RX_P", lp + [vp], W_PCIE, "B")
    W.via("PCIE_B_RX_N", vn)
    W.via("PCIE_B_RX_P", vp)
    W.zug("PCIE_B_RX_N", [vn, (vn[0] + 0.15, jn[1]), jn], W_PCIE)
    W.zug("PCIE_B_RX_P", [vp, jp], W_PCIE)
    # --- TX: L4 Ost, Süd (x 58,6) -> Vias -> C66/C65 -> J6 35/37
    s = mitte["TX"]
    m = [s, (58.2, s[1]), (58.6, s[1] + 0.4), (58.6, 80.3)]
    ln, lp = RB.versatz(m, -d), RB.versatz(m, d)
    kn_a, kn_b = pn("C66", "PCIE_B_TX_N"), pn("C66", "M2E_TX_N")
    kp_a, kp_b = pn("C65", "PCIE_B_TX_P"), pn("C65", "M2E_TX_P")
    vn, vp = (ln[-1][0], kn_a[1]), (lp[-1][0] - 0.15, kp_a[1])
    if extra.get("TX", 0) > 0.02:
        ln, _ = RB.beulen(ln, 2, s[1] + 1.0, 3, extra["TX"], +1)
    W.zug("PCIE_B_TX_N", ln + [vn], W_PCIE, "B")
    W.zug("PCIE_B_TX_P", lp + [(vp[0], lp[-1][1] + 0.15), vp], W_PCIE, "B")
    W.via("PCIE_B_TX_N", vn)
    W.via("PCIE_B_TX_P", vp)
    W.zug("PCIE_B_TX_N", [vn, kn_a], W_PCIE)
    W.zug("PCIE_B_TX_P", [vp, kp_a], W_PCIE)
    jn, jp = pp("J6", "37"), pp("J6", "35")
    W.zug("M2E_TX_N", [kn_b, (kn_b[0] + 0.32, kn_b[1]), (kn_b[0] + 0.32 + jn[1] - kn_b[1], jn[1]), jn], W_PCIE)
    W.zug("M2E_TX_P", [kp_b, (kp_b[0] + 0.32, kp_b[1]), (kp_b[0] + 0.32 + kp_b[1] - jp[1], jp[1]), jp], W_PCIE)
    # --- CLK: L4 bis hinter die Außenreihe, Vias, L1 über TX/RX hinweg zu J6 47/49
    s = mitte["CLK"]
    vn, vp = (xi + 3.84, s[1] - 0.35), (xi + 4.54, s[1] + 0.35)
    pad_n, pad_p = pp("U1", "341"), pp("U1", "339")
    # (L4-Stück der Spreizung endet bei x0; bis zu den Vias verlängern)
    W.zug("PCIE_B_CLK_N", [(x0, pad_n[1] - 0.15), vn], W_PCIE, "B")
    W.zug("PCIE_B_CLK_P", [(x0, pad_p[1] + 0.15), vp], W_PCIE, "B")
    W.via("PCIE_B_CLK_N", vn)
    W.via("PCIE_B_CLK_P", vp)
    jn, jp = pp("J6", "49"), pp("J6", "47")
    yj = (jn[1] + jp[1]) / 2
    xa = 58.5
    W.zug("PCIE_B_CLK_N", [vn, (xa, vn[1])], W_PCIE)
    W.zug("PCIE_B_CLK_P", [vp, (vp[0] + 0.25, s[1] + d), (xa, s[1] + d)], W_PCIE)
    m = [(xa, s[1]), (60.4, s[1]), (61.2, s[1] + 0.8), (61.2, yj - 1.0), (62.2, yj), (62.4, yj)]
    ln, lp = RB.versatz(m, -d), RB.versatz(m, d)
    W.zug("PCIE_B_CLK_N", [(xa, vn[1]), (xa + 0.1, s[1] - d)] + ln[1:] + [jn], W_PCIE)
    W.zug("PCIE_B_CLK_P", lp + [jp], W_PCIE)
    # --- USB_H0: L4 Ost bis östlich von J6, Süd, dann DP West zum Via vor J6, DM steigt östlich auf L1
    s = mitte["USB"]
    du = A_USB / 2
    jm, jd = pp("J6", "5"), pp("J6", "3")
    xs = 65.675
    m = [s, (xs - 0.4, s[1]), (xs, s[1] + 0.4), (xs, 89.0)]
    lm, ld = RB.versatz(m, -du), RB.versatz(m, du)    # DM links (Nord bzw. Ost), DP rechts
    vd, vm = (62.0, 89.4), (lm[-1][0], jd[1])
    if extra.get("USB", 0) > 0.02:
        lm, _ = RB.beulen(lm, 2, s[1] + 2.0, 2, extra["USB"], +1)
    W.zug("USB_H0_DP", ld + [(ld[-1][0], 89.05), (ld[-1][0] - 0.35, vd[1]), vd], W_USB, "B")
    W.zug("USB_H0_DM", lm + [vm], W_USB, "B")
    W.via("USB_H0_DP", vd)
    W.via("USB_H0_DM", vm)
    W.zug("USB_H0_DM", [vm, (vm[0] - 0.5, jm[1]), jm], W_USB)
    W.zug("USB_H0_DP", [vd, (vd[0] + 0.35, jd[1]), jd], W_USB)


# =============================================================================
#  GMSL: USB-C-Buchse -> 100 nF -> HD3SS3212 (B = RX2, C = RX1) -> A -> 1 k Vorspannung -> 100 nF -> MAX96724
#  Kamera 1 -> Link A (Westseite), 2 -> C, 3 -> D (Nordseite). A-Seite ab den Koppel-C auf L4, Vias direkt an den
#  MAX-Pins (VDD18/CAP_VDD zwischen C und D bleiben auf L1 frei). Link D braucht eine P/N-Kreuzung: sie liegt am
#  L1->L4-Übergang hinter den Koppel-C von Kamera 3 (P läuft auf L1 über die N-Spur auf L4 hinweg).
# =============================================================================
def _ab(a, b, quer_zuerst=False):
    """45°-Übergang von a nach b: erst senkrecht, dann schräg (Polylinie ohne a)."""
    dx = b[0] - a[0]
    return [(a[0], b[1] - abs(dx)), b] if abs(dx) > 1e-6 else [b]


def _spur(a, y_h, e, c=0.8):
    """Mittellinie: senkrecht von a auf y_h, waagerecht bis über e, senkrecht nach e (45°-Fasen c)."""
    d = abs(e[0] - a[0])
    if d < 1e-6:
        return [a, e]
    s = 1 if e[0] > a[0] else -1
    if d < 2 * c:
        return [a, (a[0], y_h - d / 2), (e[0], y_h + d / 2), e]
    return [a, (a[0], y_h - c), (a[0] + s * c, y_h), (e[0] - s * c, y_h), (e[0], y_h + c), e]


def gmsl(W, pp, pn, extra=None):
    """extra: {k: (rx1, sio)} = Länge P − N je Abschnitt (RX1-Buchse->Koppel-C; Weiche-1-A + Weiche-2-A + SIO bis zum
    MAX): > 0 -> Beulen in N, < 0 -> Beulen in P."""
    d = A_GMSL / 2
    extra = extra or {}
    for k in (1, 2, 3):
        e_rx1, e_sio = extra.get(k, (0.0, 0.0))
        n, m = 80 + 20 * k, 190 + 10 * k
        J, U, U2, L_ = f"J1{k}", f"U{23 + k}", f"U{26 + k}", "ACD"[k - 1]
        dy = L.NORD                                   # Buchsenblock liegt um NORD weiter nördlich (x folgt den Pads)
        c = f"CAM{k}"
        # --- RX2 (Außenreihe) -> C(n+5)/C(n+6) -> Weiche B
        rp, rn = pn(J, f"{c}_RX2_P"), pn(J, f"{c}_RX2_N")
        k5a, k5b = pn(f"C{n + 5}", f"{c}_RX2_P"), pn(f"C{n + 5}", f"{c}_B_P")
        k6a, k6b = pn(f"C{n + 6}", f"{c}_RX2_N"), pn(f"C{n + 6}", f"{c}_B_N")
        bp, bn = pn(U, f"{c}_B_P"), pn(U, f"{c}_B_N")
        W.zug(f"{c}_RX2_P", [rp] + _ab(rp, (k5a[0], k5a[1] - 0.5)) + [k5a], W_GMSL)
        W.zug(f"{c}_RX2_N", [rn] + _ab(rn, (k6a[0], k6a[1] - 0.5)) + [k6a], W_GMSL)
        # Entwurf 6: Koppel-C -> ESD-Baustein D2k (Durchgangsführung Nordpin -> Südpin) -> Weiche 1
        D = f"D{20 + k}"

        def durch(netz, kpad, pin_s, pin_n, ziel):
            n_, s_ = pp(D, pin_n), pp(D, pin_s)
            ye = n_[1] - 0.415                              # Schräge endet 0,14 mm über dem Nordpad
            ys = ye - abs(n_[0] - kpad[0])
            pts = ([kpad] if abs(ys - kpad[1]) < 1e-3 else [kpad, (kpad[0], ys)]) + [(n_[0], ye), n_, s_]
            yj = s_[1] + 0.315                              # Versatz 0,25 mm zwischen Südpad und Weichenpin
            pts += [(s_[0], yj), (ziel[0], yj + abs(ziel[0] - s_[0])), ziel]
            W.zug(netz, pts, W_GMSL)
        durch(f"{c}_B_P", k5b, "1", "10", bp)
        durch(f"{c}_B_N", k6b, "2", "9", bn)
        # Masse des Bausteins: Pin 8 – Pin 3 unter dem Gehäuse, Via nördlich zwischen den Kondensatorpaaren
        g8, g3 = pp(D, "8"), pp(D, "3")
        vg = (g8[0], k5b[1] - 0.2)
        W.zug("GND", [g3, g8, vg], 0.2)
        W.via("GND", vg)
        # --- RX1 (Innenreihe): Vias unter dem Buchsenkörper, dabei P/N getauscht (P nach Westen) -> L4 -> C(n+3/4)
        r1p, r1n = pn(J, f"{c}_RX1_P"), pn(J, f"{c}_RX1_N")
        k3a, k3b = pn(f"C{n + 3}", f"{c}_RX1_P"), pn(f"C{n + 3}", f"{c}_C_P")
        k4a, k4b = pn(f"C{n + 4}", f"{c}_RX1_N"), pn(f"C{n + 4}", f"{c}_C_N")
        cp, cn = pn(U, f"{c}_C_P"), pn(U, f"{c}_C_N")
        vn1, vp1 = (r1n[0], 7.35 + dy), (r1n[0] - 0.6, 6.6 + dy)
        W.zug(f"{c}_RX1_N", [r1n, vn1], W_GMSL)
        W.zug(f"{c}_RX1_P", [r1p, (r1p[0], vp1[1]), vp1], W_GMSL)
        W.via(f"{c}_RX1_N", vn1)
        W.via(f"{c}_RX1_P", vp1)
        up, un = (k3a[0], k3a[1] - 0.87), (k4a[0], k4a[1] - 0.87)
        yb = up[1] - 0.6
        W.zug(f"{c}_RX1_P", [vp1, (vp1[0], yb)] + _ab((vp1[0], yb), (up[0], yb + abs(up[0] - vp1[0])))
              + [up], W_GMSL, "B")
        n_b = [vn1, (vn1[0], yb)] + _ab((vn1[0], yb), (un[0], yb + abs(un[0] - vn1[0]))) + [un]
        if e_rx1 > 0.02:                                 # P-Umweg unter der Buchse: N nach Osten ausbeulen
            n_b, _ = RB.beulen(n_b, 0, 7.6 + dy, 2, e_rx1, +1, c=0.2, breite=0.3)
        W.zug(f"{c}_RX1_N", n_b, W_GMSL, "B")
        W.via(f"{c}_RX1_P", up)
        W.via(f"{c}_RX1_N", un)
        W.zug(f"{c}_RX1_P", [up, k3a], W_GMSL)
        W.zug(f"{c}_RX1_N", [un, k4a], W_GMSL)
        durch(f"{c}_C_P", k3b, "4", "7", cp)
        durch(f"{c}_C_N", k4b, "5", "6", cn)
        # --- Weiche 1 A -> Vorspann-R (Pad auf der Spur) -> Paar nach Süden/Westen (Y_A) -> Weiche 2 B
        ap, an = pn(U, f"{c}_A_P"), pn(U, f"{c}_A_N")
        ra = pn(f"R{n + 3}", f"{c}_A_N")
        y1 = an[1] + 0.512
        n0 = (ap[0] + A_GMSL, ra[1] + 0.45 + (ra[0] - ap[0] - A_GMSL))        # N zurück auf 0,45 Mittenabstand
        p0 = (ap[0], n0[1])
        W.zug(f"{c}_A_P", [ap, p0], W_GMSL)
        W.zug(f"{c}_A_N", [an, (an[0], y1), (ra[0], y1 + ra[0] - an[0]), (ra[0], ra[1] + 0.45), n0], W_GMSL)
        b2p, b2n = pn(U2, f"{c}_A_P"), pn(U2, f"{c}_A_N")
        ende = ((b2p[0] + b2n[0]) / 2, b2p[1] - 1.0)
        mitte = _spur((ap[0] + d, p0[1]), Y_A[k], ende)
        W.zug(f"{c}_A_P", RB.versatz(mitte, d) + [b2p], W_GMSL)
        W.zug(f"{c}_A_N", RB.versatz(mitte, -d) + [b2n], W_GMSL)
        # --- FAKRA-Mitte -> (über das Pad der PoC-Drossel) -> Koaxspur (Y_K) -> Koppel-C Pad 2
        fk = pp(f"J{13 + k}", "1")
        ck = pn(f"C{m + 1}", f"{c}_KOAX")
        W.zug(f"{c}_KOAX", _spur(fk, Y_K[k], ck, 1.0), W_KOAX)
        # Weiche 2 C: C0p (Pin 15) senkrecht in den Koppel-C, Abzweig 1 kΩ; C0n (Pin 14) -> 49,9 Ω
        # Entwurf 6: ESD-Baustein D(23+k) in Durchgangsführung über den C-Pins: Kanal 1/10 = Signal, 2/9 = SION-Seite
        s15, s14 = pp(U2, "15"), pp(U2, "14")
        DK = f"D{23 + k}"
        c1, r4, r0_ = pn(f"C{m + 1}", f"{c}_KOAX_SIG"), pn(f"R{m + 4}", f"{c}_KOAX_SIG"), pn(f"R{m}", f"{c}_KOAX_ABS")
        W.zug(f"{c}_KOAX_SIG", [c1, pp(DK, "10"), pp(DK, "1"), s15], 0.2)
        W.zug(f"{c}_KOAX_SIG", [c1, r4], 0.2)                     # 1 kΩ direkt östlich am Koppel-C
        a9 = pp(DK, "9")
        y_ab = a9[1] - 0.625                                      # zwischen den Nordpads und dem 1-kΩ-Widerstand
        W.zug(f"{c}_KOAX_ABS", [s14, pp(DK, "2"), a9, (a9[0], y_ab + 0.1), (a9[0] + 0.1, y_ab), (r0_[0] - 0.1, y_ab),
                                (r0_[0], y_ab - 0.1), r0_], 0.2)
        # Masse: Pins 3–5 / 8–6 verbunden, Via östlich des Bausteins
        for a_, b_ in (("3", "8"), ("4", "7"), ("5", "6"), ("3", "5"), ("8", "6")):
            W.zug("GND", [pp(DK, a_), pp(DK, b_)], 0.2)
        vgk = (pp(DK, "5")[0] + 0.7, (pp(DK, "5")[1] + pp(DK, "6")[1]) / 2)
        W.zug("GND", [pp(DK, "5"), (vgk[0] - 0.3, pp(DK, "5")[1]), vgk], 0.2)
        W.via("GND", vgk)
        # PoC-Abgriff fest (Knoten klein): 560-nH-Pad 2 -> 5,1 kΩ Pad 1, Abzweig -> 22-µH-Drossel Pad 1
        l7b = pn(f"L{7 + 2 * k}", f"{c}_POC_L")
        r1a, l8a = pn(f"R{m + 1}", f"{c}_POC_L"), pn(f"L{8 + 2 * k}", f"{c}_POC_L")
        W.zug(f"{c}_POC_L", [l7b, (l7b[0], r1a[1]), r1a], 0.3)
        W.zug(f"{c}_POC_L", [(l7b[0], l8a[1]), l8a], 0.3)
        # --- Weiche 2 A (CAMk_M) -> C(n+8)/C(n+9) wie Entwurf 4
        ap, an = pn(U2, f"{c}_M_P"), pn(U2, f"{c}_M_N")
        k8a, k8b = pn(f"C{n + 8}", f"{c}_M_P"), pn(f"C{n + 8}", f"GMSL_SIO{L_}_P")
        k9a, k9b = pn(f"C{n + 9}", f"{c}_M_N"), pn(f"C{n + 9}", f"GMSL_SIO{L_}_N")
        W.zug(f"{c}_M_P", [ap, (k8a[0], ap[1] + 0.3), k8a] if abs(ap[0] - k8a[0]) > 1e-3 else [ap, k8a], W_GMSL)
        W.zug(f"{c}_M_N", [an, (an[0], 19.9), (k9a[0], 19.9 + abs(k9a[0] - an[0])), k9a], W_GMSL)
        np_, nn_ = f"GMSL_SIO{L_}_P", f"GMSL_SIO{L_}_N"
        if k < 3:
            v_p, v_n = (k8b[0], 23.55), (k9b[0], 23.55)
            W.zug(np_, [k8b, v_p], W_GMSL)
            W.zug(nn_, [k9b, v_n], W_GMSL)
            W.via(np_, v_p)
            W.via(nn_, v_n)
            y0 = 23.6 + (v_n[0] - v_p[0] - A_GMSL)
            W.zug(np_, [v_p, (v_p[0], y0)], W_GMSL, "B")
            W.zug(nn_, [v_n, (v_n[0], 23.6), (v_p[0] + A_GMSL, y0)], W_GMSL, "B")
            s = (v_p[0] + d, y0)
            p_rechts = True
        else:
            v_n, v_p = (k9b[0], 23.55), (k9b[0] + 0.6, 24.4)
            W.zug(nn_, [k9b, v_n], W_GMSL)
            W.zug(np_, [k8b, (k8b[0], v_p[1]), v_p], W_GMSL)
            W.via(np_, v_p)
            W.via(nn_, v_n)
            y0 = 24.75
            W.zug(nn_, [v_n, (v_n[0], y0)], W_GMSL, "B")
            W.zug(np_, [v_p, (v_p[0], 24.6), (v_n[0] + A_GMSL, y0)], W_GMSL, "B")
            s = (v_n[0] + d, y0)
            p_rechts = False
        # --- L4 zum MAX96724, Vias an den Pins
        if L_ == "A":
            mpn, mpp = pp("U30", "22"), pp("U30", "23")           # N 37,25 / P 37,75 (Westseite)
            ym = (mpn[1] + mpp[1]) / 2
            x1 = s[0] + (ym - 25.0)
            mitte = [s, (s[0], 25.0), (x1, ym), (24.4, ym)]
            ev_n, ev_p = (mpn[0] - 0.76, mpn[1]), (mpn[0] - 1.36, mpp[1])
        else:
            mpp, mpn = (pp("U30", "10"), pp("U30", "9")) if L_ == "C" else (pp("U30", "5"), pp("U30", "6"))
            xm_ = (mpp[0] + mpn[0]) / 2
            if L_ == "C":
                mitte = [s, (s[0], 24.5), (s[0] + 2.0, 26.5), (xm_ - 2.0, 26.5), (xm_, 28.5), (xm_, 30.4)]
            else:
                y_d = 26.6
                mitte = [s, (s[0], y_d), (xm_, y_d + (s[0] - xm_)), (xm_, 30.4)]
            ev_p, ev_n = (mpp[0], 31.0), (mpn[0], 31.9)
        lp = RB.versatz(mitte, d if p_rechts else -d)
        ln = RB.versatz(mitte, -d if p_rechts else d)
        if abs(e_sio) > 0.02:
            # Segment, Start, Ausbeulrichtung (N/P) je Link: A/C waagerecht (N nördlich), D erstes senkrechtes Stück
            seg, s0, seite_n = {"A": (2, mitte[2][0] + 0.5, -1), "C": (2, mitte[2][0] + 0.5, -1),
                                "D": (0, mitte[0][1] + 0.1, -1)}[L_]
            if e_sio > 0:
                ln, _ = RB.beulen(ln, seg, s0, 1, e_sio, seite_n)
            else:
                lp, _ = RB.beulen(lp, seg, s0, 1, -e_sio, -seite_n)
        W.zug(np_, lp + [ev_p], W_GMSL, "B")
        W.zug(nn_, ln + [ev_n], W_GMSL, "B")
        W.via(np_, ev_p)
        W.via(nn_, ev_n)
        W.zug(np_, [ev_p, mpp], W_GMSL)
        W.zug(nn_, [ev_n, mpn], W_GMSL)


# =============================================================================
#  5V_SYS an U13A 77–87: L1-Steg südlich der Pins, Vias in die In2-Insel
# =============================================================================
def fest_5v(W, pp):
    xb, yb = pp("U4", "1")                          # LT8645S BIAS -> Via in die 5V-Aussparung von In2 (x 85,2–87)
    W.zug("5V_SYS", [(xb, yb), (xb, yb + 0.75)], 0.25)
    W.via("5V_SYS", (xb, yb + 0.75))
    pins = [pp("U1", str(n)) for n in range(77, 88, 2)]
    y_steg = 91.65
    for x, y in pins:
        W.zug("5V_SYS", [(x, y), (x, y_steg)], 0.2)
    x0, x1 = 38.1, 40.2
    W.zug("5V_SYS", [(x0, y_steg), (x1, y_steg)], 0.7)
    for x in (38.1, 38.8, 39.5, 40.2):
        W.zug("5V_SYS", [(x, y_steg), (x, 92.6)], 0.5)
        W.via("5V_SYS", (x, 92.6))


# =============================================================================
#  GND der CM5-Steckerreihen, die nach dem Routing nicht mehr erreichbar wären
# =============================================================================
def fest_gnd(W, pp):
    # U13B Innenreihe: Vias südlich (unter dem Modul ist L1 frei)
    for n in range(101, 201, 2):
        x, y = pp("U1", str(n))
        if W.netz_von("U1", str(n)) == "GND":
            W.zug("GND", [(x, y), (x, y + 0.98)], 0.2)
            W.via("GND", (x, y + 0.98))
    # U13A Südreihe (ungerade Pins, Rand): GND-Vias direkt südlich, sonst zerschneiden die Abgänge die F-Fläche
    for n in range(1, 101, 2):
        x, y = pp("U1", str(n))
        if W.netz_von("U1", str(n)) == "GND":
            W.zug("GND", [(x, y), (x, y + 0.9)], 0.2)
            W.via("GND", (x, y + 0.9))
    # U13B Außenreihe zwischen den PCIe-A-Abgängen
    x, y = pp("U1", "108")                                  # westlich von CLK_P
    W.zug("GND", [(x, y), (x, y - 0.9), (x - 0.45, y - 1.35)], 0.2)
    W.via("GND", (x - 0.7, y - 1.5))
    W.zug("GND", [(x - 0.45, y - 1.35), (x - 0.7, y - 1.5)], 0.2)
    x, y = pp("U1", "114")                                  # zwischen CLK und RX: Via in der Reihenlücke
    W.zug("GND", [(x, y), (x, y + 0.56), (x - 0.2, y + 0.76), (x - 0.25, y + 0.96)], 0.2)
    W.via("GND", (x - 0.25, y + 0.96))
    x, y = pp("U1", "120")                                  # zwischen RX und TX: Leitung im Band nach Osten
    yv = (Y_PCIE["RX"] + Y_PCIE["TX"]) / 2 - 0.0
    W.zug("GND", [(x, y), (x, yv), (35.0, yv)], 0.2)
    W.via("GND", (35.0, yv))
    # Außenreihe ab Pin 126 (x 28–42,4): GND-Sammelschiene nördlich der Reihe; Vias erst östlich der CSI-L4-Bahnen
    yb = 52.55
    xs = [pp("U1", str(n))[0] for n in range(126, 201, 2) if W.netz_von("U1", str(n)) == "GND"]
    for x in xs:
        W.zug("GND", [(x, pp("U1", "126")[1]), (x, yb)], 0.2)
    W.zug("GND", [(xs[0], yb), (xs[-1], yb)], 0.2)
    for x in xs:
        if x >= 35.0:
            W.via("GND", (x, yb))
    # Dritter Stecker (U1 301–400), ungerade Reihe x 52,96: Die GND-Pins 313–331 liegen zwischen den USB3-Paaren, die nach
    # Westen abgehen; seit Vias kleine Pads nicht mehr berühren dürfen (07.12.2026), passt dort kein Via -> kurzer Stich
    # nach Osten in die Lücke zwischen den Steckerreihen (unter dem Modul). Pin 337: nach Westen (östlich läuft PCIE_B_CLK_P).
    for n in (313, 319, 325, 331, 337):
        if W.netz_von("U1", str(n)) != "GND":
            continue
        x, y = pp("U1", str(n))
        v = (x - 0.76, y) if n == 337 else (x + 0.79, y)
        W.zug("GND", [(x, y), v], 0.2)
        W.via("GND", v)
    # C14.2 (Sanftanlauf LT8645S) liegt zwischen R12, R15 und den U4-Pins; dort passt seit der Via-Regel kein Via, und die
    # Leitungen SS_5V/FB_5V schlossen die Kupferinsel um das Pad ein. C14 ist um 180° gedreht (layout_haupt): GND-Pad im
    # Westen mit festem Via 0,72 mm westlich, SS_5V-Pad im Osten direkt am Gang zu U4.29.
    x, y = pp("C14", "2")
    W.zug("GND", [(x, y), (x - 0.72, y)], 0.25)
    W.via("GND", (x - 0.72, y))


def fest_puffer(W, pp):
    """MAX38888 (U5), rechte Pinreihe 0,4 mm: LX und VCAP waagrecht in die Pads von L2, 5V_SYS (Pin 10) und die
    Rückkopplungen FBCH/FBCL (9/8) gestaffelt nach Süden; 5V-Via unter L2 in die In2-Fläche."""
    x, y12 = pp("U5", "12")
    lx = pp("L2", "2")
    vc = pp("L2", "1")
    rand = vc[0] - 1.85 + 0.2                       # 0,2 mm in die Pads (3,7 mm breit nach Drehung)
    W.zug("PUF_LX", [(x, y12), (rand - 0.6, y12), (rand, y12 - 0.6)], 0.22)
    y11 = pp("U5", "11")[1]
    W.zug("VCAP", [(x, y11), (rand, y11)], 0.22)
    y10 = pp("U5", "10")[1]
    xs = x + 1.3
    W.zug("5V_SYS", [(x, y10), (xs, y10), (xs, y10 + 1.6), (xs + 0.4, y10 + 2.0), (xs + 0.8, y10 + 2.0)], 0.2)
    W.via("5V_SYS", (xs + 0.8, y10 + 2.0))           # unter L2, damit FBCH/FBCL frei nach Süden laufen
    x4, y4 = pp("U5", "4")                          # PUFFER_VOLL: festes Via (Freerouting zwängte es an der ISET-Ecke vorbei)
    v4 = (x4 - 1.0, y4 - 0.1)                       # zwischen C21 (5V-Pad bis x 88,5) und der Pinreihe
    W.zug("PUFFER_VOLL", [(x4, y4), (v4[0] + 0.1, y4), v4], 0.15)
    W.via("PUFFER_VOLL", v4)
    x7, y7 = pp("U5", "7")                          # GND-Pin 7 direkt ins Wärmepad
    ep = pp("U5", "15")
    W.zug("GND", [(x7, y7), (ep[0] - 0.6, y7), (ep[0] - 0.4, y7 - 0.2)], 0.2)
    x5, y5 = pp("U5", "5")                          # ISET -> R20.1, FBS -> R22.1 -> R21.2 (linke Reihe, nach Süden)
    ri = pp("R20", "1")
    W.zug("PUF_ISET", [(x5, y5), (ri[0], y5), ri], 0.15)
    x6, y6 = pp("U5", "6")
    rf, rf2 = pp("R22", "1"), pp("R21", "2")
    W.zug("PUF_FBS", [(x6, y6), (rf[0], y6), rf, rf2], 0.15)
    for pin, dx, ziele in (("9", 0.9, (("R24", "2"), ("R25", "1"))), ("8", 0.5, (("R24", "1"), ("R23", "2")))):
        _, y = pp("U5", pin)
        W.zug(W.netz_von("U5", pin), [(x, y), (x + dx, y), (x + dx, y + 1.4)] + [pp(*z) for z in ziele], 0.15)


def fest_eingang(W, pp):
    """Eingangsteil: Strompfade nicht dem Autorouter überlassen.
    TVS_M: Anoden von D2/D9 breit verbunden (ISO 7637-2 Impuls 1: bis 12 A).
    VIN_SCHUTZ: R16 -> D1 -> nördlich um D1 herum zu den Hybrid-Kondensatoren C4/C13; von D1 über D3 nach Süden und auf
    y 11,15 nach Westen zu C10 (Nordgruppe des LT8645S, VIN 21–23) und zu C3; von dort über Vias auf B.Cu westlich am
    Wärmepad vorbei zur Südgruppe (C11/C9, VIN 4–6); Abzweig zum EN-Teiler R11.
    Abgriffe: LTC_SNS (R18) und LTC_VOUT (R19) als getrennte dünne Leitungen zu U2 Pin 9/8, nördlich der Versorgung."""
    W.zug("TVS_M", [pp("D2", "2"), pp("D9", "2")], 1.6)
    v = "VIN_SCHUTZ"
    r16, d1, d3 = pp("R16", "2"), pp("D1", "1"), pp("D3", "2")
    c4, c13, c3, c10, c11 = pp("C4", "1"), pp("C13", "1"), pp("C3", "1"), pp("C10", "1"), pp("C11", "1")
    W.zug(v, [r16, d1], 1.5)
    W.zug(v, [d1, (d1[0], 3.0), (c4[0] - 1.05, 3.0), (c4[0], c4[1] - 0.25)], 1.2)
    xk = c4[0] - 0.85                                         # senkrecht durch die Plus-Pads beider Hybrid-Kondensatoren
    W.zug(v, [(xk, c4[1]), (xk, c13[1])], 1.2)
    xs = d3[0] + 0.05
    W.zug(v, [(xs, d1[1] + 0.4), (xs, d3[1])], 0.8)
    yq = 11.15                                                # Querleitung zwischen D3 und den GND-Pads von C10/C3
    xv = 86.1
    W.zug(v, [(xs, d3[1]), (xs, yq), (xv, yq)], 0.8)
    W.zug(v, [(c10[0], yq), (c10[0], c10[1])], 0.8)
    W.zug(v, [(xs, yq), (c3[0], c3[1] - 1.35), c3], 0.8)
    for x in (xv, xv + 0.6):
        W.via(v, (x, yq))
    xb, ys = 83.4, 27.5                                       # B.Cu: westlich und südlich der Wärmepad-Sperrfläche (x ≥ 84, y 12–27)
    W.zug(v, [(xv + 0.6, yq), (xb, yq), (xb, ys), (c11[0] + 0.3, ys)], 1.0, "B")
    for x in (c11[0] - 0.3, c11[0] + 0.3):
        W.via(v, (x, ys))
    W.zug(v, [(c11[0] - 0.3, ys), (c11[0] + 0.3, ys)], 0.6)
    W.zug(v, [(c11[0], ys), (c11[0], c11[1])], 0.8)
    r11 = pp("R11", "1")                                      # EN-Teiler: Stich nach Westen, Via auf die B-Leitung
    W.zug(v, [r11, (r11[0] - 0.64, r11[1])], 0.25)
    W.via(v, (r11[0] - 0.64, r11[1]))
    W.zug(v, [(r11[0] - 0.64, r11[1]), (xb, r11[1])], 0.4, "B")
    r1 = pp("R1", "1")                                        # Messteiler: nördlich um das eigene Pad 2 herum zur Kondensatorleitung
    W.zug(v, [r1, (r1[0], r1[1] - 0.8), (xk, r1[1] - 0.8)], 0.3)
    # Abgriffe des Messwiderstands
    s2, o2 = pp("R18", "2"), pp("R19", "2")
    u9, u8 = pp("U2", "9"), pp("U2", "8")
    W.zug("LTC_SNS", [s2, (u9[0] + 0.3, s2[1]), (u9[0], s2[1] + 0.3), u9], 0.15)
    yo = 9.1
    W.zug("LTC_VOUT", [o2, (o2[0] - (yo - o2[1]), yo), (u8[0] + 0.3, yo), (u8[0], yo + 0.3), u8], 0.15)


def fest_weichen_3v3(W, pp):
    """HD3SS3212 Pin 6 (3V3_SYS) liegt zwischen GND-Pins: Stich nach Süden, Via in den 3V3-Streifen der In2.
    Weiche 1 (Buchsenblock): zwischen den Pads des Vorspann-R hindurch; Weiche 2 (Platz von Entwurf 4, dort ohne R):
    dieselbe Führung."""
    def stich(x, y, xg, ya):
        W.zug("3V3_SYS", [(x, y), (x, y + 0.7), (xg, y + 0.7 + abs(xg - x)), (xg, ya + 0.65), (xg + 0.3, ya + 1.05)], 0.15)
        W.via("3V3_SYS", (xg + 0.3, ya + 1.05))
    for k in (1, 2, 3):
        x, y = pp(f"U{23 + k}", "6")
        r = f"R{83 + 20 * k}"                         # R103/R123/R143 (Vorspannung A_N)
        xa, ya = pp(r, "1")
        xb, _ = pp(r, "2")
        stich(x, y, (xa + xb) / 2, ya)
        x, y = pp(f"U{26 + k}", "6")
        stich(x, y, x + 0.11, y + 1.362)


def fest_gps_3v3(W, pp):
    """3V3_SYS zum GPS (U12, ~25 mA): Via am FB-Teiler R34 (3V3-Block der In2) -> L4 diagonal -> Via bei C71 ->
    C70/C71/R77 auf L1; L4 weiter -> Via vor U12 Pin 7/8. Geometrie wie die Freerouting-Lösung von Entwurf 4."""
    r34, c70, c71, r77 = pp("R34", "1"), pp("C70", "1"), pp("C71", "1"), pp("R77", "1")
    u7, u8 = pp("U12", "7"), pp("U12", "8")
    v1 = (r34[0] - 0.62, r34[1])
    v2 = (c71[0] - 0.18, c71[1] + 1.33)
    v3 = (u7[0] - 1.32, (u7[1] + u8[1]) / 2)
    W.zug("3V3_SYS", [r34, v1], 0.2)
    W.via("3V3_SYS", v1)
    W.zug("3V3_SYS", [v1, (v2[0], v1[1] + (v2[0] - v1[0])), v2], 0.3, "B")
    W.via("3V3_SYS", v2)
    W.zug("3V3_SYS", [v2, (v2[0], c71[1] + 0.18), c71, (c71[0], c70[1] + (c70[0] - c71[0])), c70], 0.3)
    W.zug("3V3_SYS", [v2, (r77[0] + (r77[1] - v2[1]), v2[1]), r77], 0.3)
    W.zug("3V3_SYS", [v2, (v2[0] + 0.35, v2[1]), (v3[0], v2[1] + (v3[0] - v2[0] - 0.35)), v3], 0.3, "B")
    W.via("3V3_SYS", v3)
    W.zug("3V3_SYS", [v3, (u7[0], v3[1]), u7], 0.3)
    W.zug("3V3_SYS", [(u7[0], v3[1]), u8], 0.3)


def fest_wandler(W, pp):
    """Heiße Schleifen der Abwärtswandler kurz und fest (Datenblatt-Layouts TPS62933/TLV62569; kicad-happy DC-001):
    U6 VIN/GND (Pins 3/4) -> C31 (100 nF) -> C30 (10 µF), BST/SW (Pins 6/5) -> C32 -> L3, FB -> R31/R30 und
    R30 -> C34 (Ausgang; SS verlegt Freerouting); U7/U8 VIN (Pin 4) -> C37/C40 direkt darunter. Die Pads bekommen danach wie alle GND/5V-Pads
    ihre Fanout-Vias. Dazu die Rückführungen von U7/U8 und die SSD-Zuleitung (siehe unten, 07.12.2026)."""
    p3, p4, p5, p6 = pp("U6", "3"), pp("U6", "4"), pp("U6", "5"), pp("U6", "6")
    p8 = pp("U6", "8")
    a1, a2, b1, b2 = pp("C31", "1"), pp("C31", "2"), pp("C30", "1"), pp("C30", "2")
    W.zug("5V_SYS", [p3, (a1[0] + 0.55, p3[1]), (a1[0], a1[1] + 0.05), (b1[0], a1[1] + 0.05)], 0.3)
    W.zug("GND", [p4, (a2[0] + 0.55, p4[1]), (a2[0], a2[1] - 0.05), (b2[0], a2[1] - 0.05)], 0.3)
    k1, k2, l1 = pp("C32", "1"), pp("C32", "2"), pp("L3", "1")
    W.zug("BST_M2", [p6, (k1[0], p6[1])], 0.25)
    W.zug("SW_M2", [p5, (l1[0] - 0.75, p5[1])], 0.36)
    f1, f2, r1, c34 = pp("R31", "1"), pp("R30", "2"), pp("R30", "1"), pp("C34", "1")
    W.zug("FB_M2", [p8, (p8[0], f1[1] + 0.7), (f1[0], f1[1] + 0.7), f1, f2], 0.15)
    W.zug("3V3_M2", [r1, (r1[0], r1[1] - 0.75), (c34[0] - 0.2, r1[1] - 0.75)], 0.2)
    for u, c in (("U8", "C40"), ("U7", "C37")):
        q4, c1 = pp(u, "4"), pp(c, "1")
        W.zug("5V_SYS", [q4, (q4[0], c1[1])], 0.4)
    # Rückführungen von U8/U7: nördlich um die Drossel (ca. 1 mm Abstand zum Schaltpad), dann zwischen den Pads des
    # Ausgangskondensators C41/C38 (ruhiger Knoten) zum Teiler. Freerouting hatte FB_3V3 zwischen den Drosselpads
    # hindurch und FB_WLAN 0,2 mm am Schaltpad entlang gelegt (07.12.2026); TLV62569-Datenblatt: FB vom SW-Knoten fernhalten.
    for u, l_, c, oben, unten in (("U8", "L5", "C41", ("R34", "2"), ("R35", "1")), ("U7", "L4", "C38", ("R32", "2"), ("R33", "1"))):
        f5, l1, ca, cb = pp(u, "5"), pp(l_, "1"), pp(c, "1"), pp(c, "2")
        ro, ru = pp(*oben), pp(*unten)
        xm, yn = (ca[0] + cb[0]) / 2, l1[1] - 2.2
        netz = "FB_3V3" if u == "U8" else "FB_WLAN"
        if u == "U8":                                   # Teiler unter C42: oberer Widerstand R34 zuerst, R35 schräg daneben
            W.zug(netz, [f5, (f5[0], yn), (xm, yn), (xm, ro[1] - 0.4), ro], 0.2)
            W.zug(netz, [ru, ro], 0.2)
        else:                                           # R32 (oben) seitlich anbinden, R33 am Ende
            W.zug(netz, [f5, (f5[0], yn), (xm, yn), (xm, ru[1] - 0.6), ru], 0.2)
            W.zug(netz, [(xm, ro[1]), ro], 0.2)
    # SSD-Zuleitung 3V3_M2: von C36 südlich am Wandler vorbei zu J5 Pins 74/72/70 (0,8 mm, danach Leistungsfläche).
    # Ohne sie schloss Freerouting J5 an R30 an, und der SSD-Strom floss über die 0,2-mm-Messleitung R30–C34
    # (Spannungsabfall-Simulation 07.12.2026: 0,77 A in der Messleitung, 17 mV bis J5).
    c36, j74, j70 = pp("C36", "1"), pp("J5", "74"), pp("J5", "70")
    yz = c36[1] + 1.8
    W.zug("3V3_M2", [c36, (c36[0], yz), (j74[0] + 1.525, yz), (j74[0] + 0.625, yz + 0.9),
                     (j74[0] + 0.625, (j74[1] + j70[1]) / 2)], 0.8)


def fest_poc(W, pp):
    """PoC-Aufwärtswandler U37 (TPS61175, um 180° gedreht): Schaltknoten SW (Pins 1/2) 0,9 mm breit und kurz zum
    West-Pad von L15 und zur Anode von D12 (Süd); VIN/EN (Pins 3/4) zusammen über ein Via in die 5V_SYS-Fläche von In2;
    SS zu C233, SYNC und AGND zu dessen GND-Pad (Freerouting fände in der Gasse zwischen U37 und L15 keinen sauberen Weg)."""
    p1, p2 = pp("U37", "1"), pp("U37", "2")
    yb = (p1[1] + p2[1]) / 2
    l2, d2 = pp("L15", "2"), pp("D12", "2")
    W.zug("POC_SW", [(p1[0], yb), (l2[0], yb), (l2[0], l2[1] + 0.9)], 0.9)
    W.zug("POC_SW", [(d2[0] + 0.3, yb), (d2[0] + 0.3, d2[1])], 0.9)
    p3, p4 = pp("U37", "3"), pp("U37", "4")
    xs = p3[0] + 1.15
    yv = (p3[1] + p4[1]) / 2
    W.zug("5V_SYS", [p3, (xs, p3[1]), (xs, p4[1]), p4], 0.2)
    W.zug("5V_SYS", [(xs, yv), (xs + 0.6, yv)], 0.25)
    W.via("5V_SYS", (xs + 0.6, yv))
    p5, p6, p7 = pp("U37", "5"), pp("U37", "6"), pp("U37", "7")
    c1, c2 = pp("C233", "1"), pp("C233", "2")
    W.zug("POC_SS", [p5, (c1[0] - 0.6, p5[1]), c1], 0.2)
    W.zug("GND", [p6, (p6[0] + 1.1, p6[1]), (p6[0] + 1.1, p7[1])], 0.2)
    W.zug("GND", [p7, (c2[0], p7[1]), c2], 0.25)


def fest_link_b(W, pp):
    """Abschluss des unbenutzten Links B (C192/R160, C193/R161): über L4, P zum östlichen, N zum westlichen Paar."""
    xp, yp = pp("U30", "18")
    xn, yn = pp("U30", "19")
    cp, cn = pp("C192", "1"), pp("C193", "1")
    vp, vn = (xp - 1.11, yp - 0.25), (xp - 0.71, yn)
    W.zug("GMSL_SIOB_P", [(xp, yp), (vp[0] + 0.25, yp), vp], 0.15)
    W.zug("GMSL_SIOB_N", [(xn, yn), vn], 0.15)
    W.via("GMSL_SIOB_P", vp)
    W.via("GMSL_SIOB_N", vn)
    kp, kn = (cp[0], cp[1] + 0.77), (cn[0], cn[1] + 0.77)
    W.zug("GMSL_SIOB_P", [vp, (kp[0] + vp[1] - kp[1], vp[1]), kp], 0.2, "B")
    W.zug("GMSL_SIOB_N", [vn, (kn[0] + 1.1, vn[1]), (kn[0], vn[1] - 1.1), kn], 0.2, "B")
    for k, c, n in ((kp, cp, "GMSL_SIOB_P"), (kn, cn, "GMSL_SIOB_N")):
        W.via(n, k)
        W.zug(n, [k, c], 0.2)


# =============================================================================
#  USB 3.0 Service: J4 (Westkante) -> ESD D5/D6 (Durchgang) -> TX-Koppel-C -> Spalten nach Süden -> unter dem
#  Modul schräg nach Südost -> J1 Westreihe (Pins 9–29). Gruppe Nord (A2/A3 + B10/B11) = Lane 2, Süd = Lane 1.
#  B-Reihe der Buchse über Vias unter dem Buchsenkörper (wie die Kamerabuchsen). Die Süd-Paare queren die
#  Tastenreihe auf L1 zwischen den SW2-Pads, die Nord-Paare auf L4. TX kommt mit vertauschter Polarität an J1.
# =============================================================================
U3_T = 20.0                                   # Länge der 45°-Diagonale unter dem Modul
U3_Y0 = 53.4                                  # ab hier gemeinsame Führung (Spalte -> Diagonale -> Zeile)
U3_SPALTE = {"TX2": 18.075, "RX2": 16.825, "TX1": 15.625, "RX1": 14.625}


def _beulen_schraeg(pts, i, s0, n, extra, seite):
    """Wie RB.beulen, aber für ein 45°-Segment nach Südost (Drehung um −45°, s0 = Abstand vom Segmentanfang)."""
    r = math.sqrt(0.5)
    u = [((x + y) * r, (y - x) * r) for x, y in pts]
    v = (u[i][1] + u[i + 1][1]) / 2
    u[i], u[i + 1] = (u[i][0], v), (u[i + 1][0], v)
    neu, h = RB.beulen(u, i, u[i][0] + s0, n, extra, seite)
    return [(round((a - b) * r, 4), round((a + b) * r, 4)) for a, b in neu], h


def usb3(W, pp, pn):
    w, ws = W_USB, 0.25
    d = A_USB / 2
    L = {}            # netz -> [(lage, punkte)]
    V = {}

    def add(n, pts, lage="F"):
        L.setdefault(n, []).append((lage, pts))

    def via(n, p):
        V.setdefault(n, []).append(p)

    j = lambda pin: pp("J4", pin)
    # --- B-Reihe -> Vias unter dem Buchsenkörper -> L4 -> Vias vor den ESD
    for n_aussen, pin_a, n_innen, pin_i, nach, ziel_a, ziel_i in (
            ("USB3_RX2_P", "B11", "USB3_RX2_N", "B10", +1, (12.5, 36.9), (12.0, 36.05)),
            ("USB3_TX1C_P", "B2", "USB3_TX1C_N", "B3", -1, (12.5, 39.1), (12.0, 39.95))):
        pa, pi = j(pin_a), j(pin_i)
        va, vi = (pa[0] - 1.72, pa[1] + nach * 1.1), (pi[0] - 0.97, pi[1])
        add(n_aussen, [pa, (va[0], pa[1]), va])
        add(n_innen, [pi, vi])
        via(n_aussen, va)
        via(n_innen, vi)
        for n, v, z in ((n_aussen, va, ziel_a), (n_innen, vi, ziel_i)):
            dy = z[1] - v[1]
            add(n, [v, (z[0] - abs(dy), v[1]), z], "B")
            via(n, z)
    # --- Vias / A-Reihe -> ESD -> Koppel-C / Spalten
    d5, d6 = (lambda q: pp("D5", q)), (lambda q: pp("D6", q))
    add("USB3_RX2_N", [(12.0, 36.05), (12.2, 36.25), d5("4"), d5("7"), (14.4, 36.25), (14.55, 36.4), (16.75, 36.4),
                       (17.05, 36.7), (17.05, 38.5), (17.15, 38.6)])
    add("USB3_RX2_P", [(12.5, 36.9), (12.65, 36.75), d5("5"), d5("6"), (14.4, 36.75), (14.55, 36.9), (16.3, 36.9),
                       (16.6, 37.2), (16.6, 37.9), (16.5, 38.0)])
    add("USB3_TX1C_P", [(12.5, 39.1), (12.65, 39.25), d6("1"), d6("10"), (14.4, 39.25), (14.55, 39.1), (16.475, 39.1),
                        (16.95, 39.575), pn("C57", "USB3_TX1C_P")])
    add("USB3_TX1C_N", [(12.0, 39.95), (12.2, 39.75), d6("2"), d6("9"), (14.4, 39.75), (14.55, 39.6), (15.6, 39.6),
                        (16.0, 40.0), pn("C58", "USB3_TX1C_N")])
    add("USB3_TX2C_P", [j("A2"), (10.6, j("A2")[1]), (11.6, j("A2")[1] - 1.0), d5("1"), d5("10"), (14.4, 34.75),
                        (15.15, 34.0), pn("C59", "USB3_TX2C_P")])
    add("USB3_TX2C_N", [j("A3"), (10.6, j("A3")[1]), (11.6, j("A3")[1] - 1.0), d5("2"), d5("9"), (14.4, 35.25),
                        (14.7, 34.95), pn("C69", "USB3_TX2C_N")])
    # Süd-Paare auf L1 zwischen den SW2-Pads, danach gestaffelt nach Westen (45° parallel, 0,45 Abstand)
    add("USB3_RX1_N", [j("A10"), (10.6, j("A10")[1]), (11.6, j("A10")[1] + 1.0), d6("4"), d6("7"), (14.4, 40.75),
                       (14.55, 40.9), (14.95, 40.9), (15.35, 41.3), (15.35, 51.486), (14.85, 51.986), (14.85, U3_Y0)])
    add("USB3_RX1_P", [j("A11"), (10.6, j("A11")[1]), (11.6, j("A11")[1] + 1.0), d6("5"), d6("6"), (14.4, 41.25),
                       (14.9, 41.75), (14.9, 51.3), (14.4, 51.8), (14.4, U3_Y0)])
    c = pn("C58", "USB3_TX1_N")
    add("USB3_TX1_N", [c, (c[0], 41.75), (15.85, 41.9), (15.85, 51.672), (15.4, 52.122), (15.4, U3_Y0)])
    c = pn("C57", "USB3_TX1_P")
    add("USB3_TX1_P", [c, (c[0], 41.6), (16.3, 42.25), (16.3, 51.858), (15.85, 52.308), (15.85, U3_Y0)])
    c = pn("C59", "USB3_TX2_P")
    add("USB3_TX2_P", [c, (17.9, c[1]), (18.3, c[1] + 0.4), (18.3, 38.7), (18.4, 38.8)])
    c = pn("C69", "USB3_TX2_N")
    add("USB3_TX2_N", [c, (17.6, c[1]), (17.85, c[1] + 0.25), (17.85, 39.3), (17.75, 39.4)])
    # Nord-Paare auf L4 unter der Tastenreihe
    for n, oben, x, unten in (("USB3_RX2_P", (16.5, 38.0), 16.6, (16.5, 52.4)),
                              ("USB3_RX2_N", (17.15, 38.6), 17.05, (17.15, 53.0)),
                              ("USB3_TX2_N", (17.75, 39.4), 17.85, (17.75, 52.4)),
                              ("USB3_TX2_P", (18.4, 38.8), 18.3, (18.4, 53.0))):
        via(n, oben)
        add(n, [oben, (x, oben[1] + 0.1), (x, unten[1] - 0.1), unten], "B")
        via(n, unten)
        add(n, [unten, (x, unten[1] + 0.1), (x, U3_Y0)])
    # --- gemeinsam: Spalte -> Diagonale -> Zeile -> J1 (Westreihe); die westliche Bahn endet südlich
    paare = {"TX2": ("USB3_TX2_N", "USB3_TX2_P", "327", "329"), "RX2": ("USB3_RX2_P", "USB3_RX2_N", "321", "323"),
             "TX1": ("USB3_TX1_N", "USB3_TX1_P", "315", "317"), "RX1": ("USB3_RX1_P", "USB3_RX1_N", "309", "311")}
    for name, (n_w, n_o, pin_s, pin_n) in paare.items():
        ps, pnn = pp("U1", pin_s), pp("U1", pin_n)
        yr = (ps[1] + pnn[1]) / 2
        xc = U3_SPALTE[name]
        mitte = [(xc, U3_Y0), (xc, yr - U3_T), (xc + U3_T, yr), (ps[0] - 1.0, yr)]
        add(n_w, RB.versatz(mitte, d) + [(ps[0] - 0.45, ps[1]), ps])
        add(n_o, RB.versatz(mitte, -d) + [(pnn[0] - 0.45, pnn[1]), pnn])

    # --- Längenabgleich je Paar (Bahn + Koppel-C-Abschnitt + Vias): Beulen auf der Diagonale, nach außen
    def lg(n):
        netze = {n, n.replace("_TX1_", "_TX1C_").replace("_TX2_", "_TX2C_")}
        return sum(RB.laenge(p) for m in netze for _, p in L.get(m, [])) + \
            sum(len(V.get(m, [])) for m in netze) * RB.VIA_LAENGE
    for name, (n_w, n_o, _, _) in paare.items():
        diff = lg(n_w) - lg(n_o)
        kurz, seite = (n_o, -1) if diff > 0 else (n_w, +1)
        if abs(diff) > 0.03:
            lage, pts = L[kurz][-1]
            nb = 1 if abs(diff) < 0.6 else (2 if abs(diff) < 1.4 else 4)
            neu, _ = _beulen_schraeg(pts, 1, 3.0, nb, abs(diff), seite)
            L[kurz][-1] = (lage, neu)
    for n, teile in L.items():
        for lage, pts in teile:
            stummel = lage == "F" and len(pts) <= 3 and n.startswith(("USB3_RX2", "USB3_TX1C"))
            W.zug(n, pts, ws if stummel else w, lage)
    for n, ps_ in V.items():
        for p in ps_:
            W.via(n, p)
    # ESD-Masse: Pin 3 – Pin 8 unter dem Gehäuse, Via östlich zwischen den aufgespreizten Paaren
    for ref, v in (("D5", (15.3, 35.7)), ("D6", (14.75, 40.25))):
        W.zug("GND", [pp(ref, "3"), pp(ref, "8"), v], 0.2)
        W.via("GND", v)

# =============================================================================
#  USB 2.0 Host 1 (CM5 J1 45/47) -> D+/D− der Innenraum-Kamerabuchse J12 (Entwurf 6: Touch-Bildschirm der Kamera)
#  Paar 0,28 / 0,45 auf L4 (90 Ω wie USB_H0). An J12 liegen D+ und D− in beiden Stiftreihen (A6/B6, A7/B7); weil die
#  Reihen gegenläufig nummeriert sind, braucht jede Leitung zwei Vias: südlich der A-Reihe (dort beginnt das Paar)
#  und nördlich der B-Reihe unter dem Buchsenkörper, verbunden auf L4. D− läuft auf L1 nördlich um das D+-Via herum,
#  damit sich die beiden L4-Verbindungen nicht kreuzen. Offener Zweig je Steckerlage ca. 5–7 mm (USB 2.0: unkritisch).
#  Verlauf: Buchse -> zwischen Masse-Via des ESD-Bausteins D22 hindurch -> unter Weiche 1 (westlich des Wärmepad-Vias)
#  -> Stich-Vias zum USBLC6 D27 -> L4 diagonal unter den eFuses hindurch nach x 47/49 -> südwärts bis hinter das
#  PCIe-A-Band -> Lagenwechsel -> L1 unter dem Modul nach Süden -> von Westen in die J1-Pads 347/345.
#  Bezugslage auf L4 ist In2 (wechselt zwischen GND-, 5V- und 3V3-Gebiet; für 480 Mbit/s hingenommen, siehe UEBERGABE),
#  auf L1 die durchgehende GND-Lage In1.
# =============================================================================
def usb_h1(W, pp, pn, extra=0.0):
    """extra = Länge D+ − D− des L4-Hauptwegs: Beulen in die kürzere Leitung (auf dem Lauf bei x 39)."""
    w, d = W_USB, A_USB / 2
    DP, DM = "USB_H1_DP", "USB_H1_DM"
    a6, a7, b6, b7 = pp("J12", "A6"), pp("J12", "A7"), pp("J12", "B6"), pp("J12", "B7")
    xc, ya = (a6[0] + a7[0]) / 2, a6[1]
    pw_, pe_ = (xc - 0.4, ya + 1.23), (xc + 0.4, ya + 1.23)          # Vias südlich der A-Reihe: D− West, D+ Ost
    W.zug(DM, [a7, (a7[0], ya + 0.78), (pw_[0], ya + 0.93), pw_], w)
    W.zug(DP, [a6, (a6[0], ya + 0.78), (pe_[0], ya + 0.93), pe_], w)
    n1 = (b6[0], b6[1] - 1.07)                                        # D+ nördlich von B6
    n2 = (b6[0] - 0.9, b6[1] - 2.02)                                  # D− westlich davon, B7 läuft außen herum
    W.zug(DP, [b6, n1], w)
    W.zug(DM, [b7, (b7[0], n2[1] + 0.4), (b7[0] - 0.4, n2[1]), n2], w)
    W.zug(DP, [pe_, (pe_[0], pe_[1] - 0.85), (n1[0], pe_[1] - 1.25), n1], w, "B")
    W.zug(DM, [pw_, (pw_[0], pw_[1] - 0.35), (pw_[0] - 0.3, pw_[1] - 0.65), (pw_[0] - 0.3, n2[1] + 0.4),
               (n2[0], n2[1] + 0.2), n2], w, "B")
    for n, v in ((DM, pw_), (DP, pe_), (DP, n1), (DM, n2)):
        W.via(n, v)
    # --- L4-Hauptweg: um das Masse-Via von D22 herum, dann Paar mit Mitte xc − 0,5 unter der Weiche 1
    vgy = pn("C125", "CAM2_B_P")[1] - 0.2
    v3 = pp("U25", "6")                                               # 3V3-Via der Weiche 1 liegt südöstlich davon
    y_j = v3[1] + 3.0                                                 # Versatz nach Osten erst südlich des 3V3-Vias
    d27_1, d27_3, d27_2 = pp("D27", "1"), pp("D27", "3"), pp("D27", "2")
    xm, xp = xc + 0.25, xc + 0.85                                     # D− / D+ an den Stich-Vias (Abstand 0,6)
    dm = [pw_, (pw_[0], pw_[1] + 0.3), (xc - 0.6, pw_[1] + 0.5), (xc - 0.6, vgy + 0.55), (xc - 0.725, vgy + 0.675),
          (xc - 0.725, y_j), (xm, y_j + 0.975), (xm, d27_3[1] + 0.4), (xm + 0.075, d27_3[1] + 0.475)]
    dp = [pe_, (pe_[0], pe_[1] + 0.3), (xc + 0.6, pe_[1] + 0.5), (xc + 0.6, vgy + 0.55), (xc - 0.275, vgy + 1.425),
          (xc - 0.275, y_j - 0.3), (xp, y_j + 0.825), (xp, d27_3[1] + 0.4), (xp - 0.075, d27_3[1] + 0.475)]
    # Stich-Vias zum USBLC6 (Pin 1 = D+, Pin 3 = D−), Masse-Via unter dessen Gehäuse
    vdp, vdm = (xp, d27_1[1]), (xm, d27_3[1])
    W.zug(DP, [vdp, d27_1], 0.25)
    W.zug(DM, [vdm, d27_3], 0.25)
    W.via(DP, vdp)
    W.via(DM, vdm)
    vg = (pp("D27", "5")[0] / 2 + d27_2[0] / 2, d27_2[1])
    W.zug("GND", [d27_2, vg], 0.25)
    W.via("GND", vg)
    # --- gemeinsamer Lauf als Paar: L4 diagonal nach Südosten, bei x 49 nach Süden (dort kreuzen auf L4 die wenigsten
    # Leitungen, gezählt am Stand 5b: 12 statt 27 auf dem ersten Weg über x 39 / 46,5), unter dem PCIe-A-Band hindurch.
    # Südlich davon auf L1 weiter (unter dem Modul; dort laufen die I2S- und PCIe-Steuerleitungen auf L4 quer) und von
    # Westen in die J1-Pads 347/345. Beim Lagenwechsel tauschen die Leitungen die Seite (D+ läuft auf L4 östlich um
    # das D−-Via herum), damit sie ohne Kreuzung an den Pads ankommen (D− = Pin 47 nördlich, D+ = Pin 45 südlich).
    pad_p, pad_m = pp("U1", "345"), pp("U1", "347")
    y0 = d27_3[1] + 0.475
    xl, yv = 49.0, 52.3                                               # Lauf nach Süden; Lagenwechsel südlich des PCIe-A-Bands
    mitte = [(xc + 0.55, y0), (xc + 0.55, y0 + 0.275), (47.0, y0 + 0.275 + 47.0 - xc - 0.55), (47.0, 23.0),
             (xl, 23.0 + xl - 47.0), (xl, yv)]
    lp, lm = RB.versatz(mitte, -d), RB.versatz(mitte, d)             # D+ links der Laufrichtung (Ost)
    if extra > 0.05:
        lm, _ = RB.beulen(lm, 4, 28.0, 1 if extra < 1.2 else 2, extra, -1)
    elif extra < -0.05:
        lp, _ = RB.beulen(lp, 4, 28.0, 1 if extra > -1.2 else 2, -extra, +1)
    vm, vp = (xl - d, yv), (xl - 0.9, yv + 1.6)
    dm += lm[1:]
    dp += lp[1:-1] + [(xl + d, yv - 0.6), (xl + 0.5, yv - 0.325), (xl + 0.5, yv + 0.2), vp]
    W.zug(DP, dp, w, "B")
    W.zug(DM, dm, w, "B")
    W.via(DP, vp)
    W.via(DM, vm)
    ye = (pad_p[1] + pad_m[1]) / 2
    xt = pad_m[0] - 1.56                                              # Ende der Schräge vor den Pads
    xf = xl - 0.45                                                    # Paarmitte auf L1 (D− Ost über seinem Via, D+ West)
    mf = [(xf, yv + 2.2), (xf, ye - (xt - xf)), (xt, ye), (pad_m[0] - 0.66, ye)]
    fm, fp = RB.versatz(mf, -d), RB.versatz(mf, d)
    f_m = [vm] + fm + [pad_m]
    f_p = [vp, (vp[0], yv + 1.9), (xf - d, yv + 2.125)] + fp + [pad_p]
    W.zug(DM, f_m, w)
    W.zug(DP, f_p, w)
    # Masse der Nachbarpins 349/343: Via nach Nordwesten bzw. Südwesten (östlich liegen die Abgänge von PCIe B, westlich
    # jetzt das USB-Paar)
    for pin, sy in (("349", -1), ("343", +1)):
        if W.netz_von("U1", pin) == "GND":
            x, y = pp("U1", pin)
            v = (x - 0.96, y + sy * 0.33)
            W.zug("GND", [(x, y), (x - 0.5, y), v], 0.2)
            W.via("GND", v)
    W.usb_h1 = (RB.laenge(dp) + RB.laenge(f_p), RB.laenge(dm) + RB.laenge(f_m))


# =============================================================================
def feste_leitungen(Ku, pp, pn, netze):
    # 1. Durchgang ohne Ausgleich, Längen messen; 2. Durchgang mit Beulen in den N-Bahnen
    probe = Wege(RB.Kupfer())
    pcie_a(probe, pp, pn)
    extra = {}
    for g in ("CLK", "RX", "TX"):
        p = sum(probe.laenge(n) for n in (f"PCIE_A_{g}_P", "M2M_TX_P" if g == "TX" else ""))
        n = sum(probe.laenge(n) for n in (f"PCIE_A_{g}_N", "M2M_TX_N" if g == "TX" else ""))
        extra[g] = p - n
    probe = Wege(RB.Kupfer())
    gmsl(probe, pp, pn)
    g_extra = {}
    for k in (1, 2, 3):
        c, L_ = f"CAM{k}", "ACD"[k - 1]
        rx1 = sum(probe.laenge(f"{x}_P") - probe.laenge(f"{x}_N") for x in (f"{c}_RX1", f"{c}_C"))
        sio = sum(probe.laenge(f"{x}_P") - probe.laenge(f"{x}_N") for x in (f"{c}_A", f"{c}_M", f"GMSL_SIO{L_}"))
        g_extra[k] = (rx1, sio)
    probe = Wege(RB.Kupfer())
    pcie_b(probe, pp, pn)
    b_extra = {"TX": sum(probe.laenge(x + "_P") - probe.laenge(x + "_N") for x in ("PCIE_B_TX", "M2E_TX")),
               "USB": probe.laenge("USB_H0_DP") - probe.laenge("USB_H0_DM")}
    probe = Wege(RB.Kupfer())
    probe.netze = netze
    usb_h1(probe, pp, pn)
    u_extra = probe.usb_h1[0] - probe.usb_h1[1]
    W = Wege(Ku)
    W.netze = netze
    csi(W, pp)
    pcie_a(W, pp, pn, extra)
    gmsl(W, pp, pn, g_extra)
    pcie_b(W, pp, pn, b_extra)
    fest_5v(W, pp)
    fest_gnd(W, pp)
    fest_puffer(W, pp)
    fest_eingang(W, pp)
    fest_weichen_3v3(W, pp)
    fest_gps_3v3(W, pp)
    fest_link_b(W, pp)
    fest_poc(W, pp)
    fest_wandler(W, pp)
    usb3(W, pp, pn)
    usb_h1(W, pp, pn, u_extra)
    return W


def _hindernis(Ku, art, geo, netz, lage, pads):
    """Erstes Hindernis eines Elements (für die Fehlermeldung) oder None."""
    from routing_basis import _rp, _ps, _rs, _ss, _pp, klassen_abstand
    ab = lambda n: max(0.15, klassen_abstand(netz), klassen_abstand(n)) - 0.001   # noqa: E731
    if art == "via":
        p, r, bohr = geo
        for pr, ly, pn in pads:
            if pn != netz and _rp(p, pr) < r + ab(pn):
                return f"Pad {pn}"
        for s in Ku.seg:
            if s["netz"] != netz and _ps(p, s["a"], s["b"]) < r + s["w"] / 2 + ab(s["netz"]):
                return f"Bahn {s['netz']} {s['lage']} {s['a']}"
        for v in Ku.via:
            if v["netz"] != netz and (_pp(p, v["p"]) < r + v["d"] / 2 + ab(v["netz"]) or
                                      _pp(p, v["p"]) < bohr / 2 + v["bohr"] / 2 + 0.5 + 1e-3):
                return f"Via {v['netz']} {v['p']}"
        return None
    a, b, w = geo
    for pr, ly, pn in pads:
        if pn != netz and lage in ly and _rs(a, b, pr) < w / 2 + ab(pn):
            return f"Pad {pn} {tuple(round(v, 2) for v in pr)}"
    for s in Ku.seg:
        if s["netz"] != netz and s["lage"] == lage and _ss(a, b, s["a"], s["b"]) < w / 2 + s["w"] / 2 + ab(s["netz"]):
            return f"Bahn {s['netz']} {s['a']}–{s['b']}"
    for v in Ku.via:
        if v["netz"] != netz and _ps(v["p"], a, b) < w / 2 + v["d"] / 2 + ab(v["netz"]):
            return f"Via {v['netz']} {v['p']}"
    return None


def pruefen(Ku, pads):
    fehler = []
    for s in Ku.seg:
        h = _hindernis(Ku, "bahn", (s["a"], s["b"], s["w"]), s["netz"], s["lage"], pads)
        if h:
            fehler.append(f"{s['netz']} {s['lage']} {s['a']}–{s['b']}  <-> {h}")
    for v in Ku.via:
        h = _hindernis(Ku, "via", (v["p"], v["d"] / 2, v["bohr"]), v["netz"], "F", pads)
        if h:
            fehler.append(f"Via {v['netz']} {v['p']}  <-> {h}")
    return fehler


def bericht(W):
    zeilen = []
    gruppen = [("CSI " + s, f"CSI_{s}_P", f"CSI_{s}_N") for s, *_ in CSI]
    gruppen += [(f"PCIe A {g}", f"PCIE_A_{g}_P", f"PCIE_A_{g}_N") for g in ("CLK", "RX")]
    gruppen += [("PCIe A TX", ("PCIE_A_TX_P", "M2M_TX_P"), ("PCIE_A_TX_N", "M2M_TX_N"))]
    gruppen += [(f"PCIe B {g}", f"PCIE_B_{g}_P", f"PCIE_B_{g}_N") for g in ("CLK", "RX")]
    gruppen += [("PCIe B TX", ("PCIE_B_TX_P", "M2E_TX_P"), ("PCIE_B_TX_N", "M2E_TX_N")),
                ("USB_H0", "USB_H0_DP", "USB_H0_DM")]
    gruppen += [(f"USB3 {g}", (f"USB3_{g}_P", f"USB3_{g[:2]}{g[2]}C_P" if g[:2] == "TX" else ""),
                 (f"USB3_{g}_N", f"USB3_{g[:2]}{g[2]}C_N" if g[:2] == "TX" else "")) for g in ("TX1", "RX1", "TX2", "RX2")]
    for k in (1, 2, 3):
        c, L_ = f"CAM{k}", "ACD"[k - 1]
        for t in ("RX2", "B", "RX1", "C", "A", "M"):
            gruppen.append((f"K{k} {t}", f"{c}_{t}_P", f"{c}_{t}_N"))
        gruppen.append((f"K{k} SIO{L_}", f"GMSL_SIO{L_}_P", f"GMSL_SIO{L_}_N"))
    werte = {}
    for k in (1, 2, 3):
        zeilen.append(f"K{k} Koax       {W.laenge(f'CAM{k}_KOAX'):6.2f} mm (FAKRA -> Koppel-C)")
    for name, p, n in gruppen:
        lp = sum(W.laenge(x) for x in (p if isinstance(p, tuple) else (p,)))
        ln = sum(W.laenge(x) for x in (n if isinstance(n, tuple) else (n,)))
        werte[name] = (lp, ln)
        zeilen.append(f"{name:12s} P {lp:6.2f}  N {ln:6.2f}  Δ {lp - ln:+.2f}")
    if hasattr(W, "usb_h1"):
        zeilen.append(f"USB_H1 (J1 -> J12 A-Reihe, {W.usb_h1[0]:.1f} mm)  D+ {W.usb_h1[0]:6.2f}  D− {W.usb_h1[1]:6.2f}  "
                      f"Δ {W.usb_h1[0] - W.usb_h1[1]:+.2f}")
    t = max(werte["CSI CLK"])
    zeilen.append("CSI-Versatz zum Takt: " + ", ".join(f"{k[4:]} {max(v) - t:+.2f}" for k, v in werte.items()
                                                     if k.startswith("CSI") and k != "CSI CLK"))
    return zeilen


def _aufbauen(netzliste, pfad=None):
    import pcbnew
    pfad = pfad or PROJ / f"{K.PROJEKT}.kicad_pcb"
    board, fps, netinfo, nets = L.platine_mit_bauteilen(netzliste, pfad)
    fehler = L.pruefe_platzierung(board, fps)
    if fehler:
        raise RuntimeError("Platzierung nicht sauber: " + "; ".join(fehler))
    ox, oy = L.URSPRUNG

    def pp(ref, pin):
        q = fps[ref].FindPadByNumber(pin).GetPosition()
        return (round(pcbnew.ToMM(q.x) - ox, 4), round(pcbnew.ToMM(q.y) - oy, 4))
    def pn(ref, netz):
        for p in fps[ref].Pads():
            if p.GetNetname() == netz:
                q = p.GetPosition()
                return (round(pcbnew.ToMM(q.x) - ox, 4), round(pcbnew.ToMM(q.y) - oy, 4))
        raise KeyError(f"{ref}: kein Pad an {netz}")
    def netz(ref, pin):
        return fps[ref].FindPadByNumber(pin).GetNetname()
    Ku = RB.Kupfer()
    W = feste_leitungen(Ku, pp, pn, netz)
    pads = RB.pad_hindernisse(board)
    n_eng = einschnueren(Ku, pads)
    if n_eng:
        print(f"{n_eng} Paarsegmente an Engstellen auf Fächerbreite verschmälert.")
    fehler = pruefen(Ku, pads)
    return board, fps, netinfo, Ku, W, fehler, pfad


# Fächerbreite der Paare an Engstellen (Pinreihen 0,4 mm, Via-Raster): die bis 05.12. geprüften Breiten
ENG = {W_MIPI: 0.20, W_PCIE: 0.25, W_USB: 0.25}
PAAR_PRAEFIX = ("CSI_", "CAM", "GMSL_", "PCIE_", "M2M_", "M2E_", "USB_", "USB3_")


def einschnueren(Ku, pads):
    """Paarsegmente, die mit Sollbreite (Impedanz) gegen Nachbarn verstoßen, auf die Fächerbreite setzen –
    kurze Engstellen an Pins und Vias (Neckdown); wiederholt, bis sich nichts mehr ändert."""
    n = 0
    for _ in range(6):
        neu = 0
        for s in Ku.seg:
            if not s["netz"].startswith(PAAR_PRAEFIX) or s["w"] not in ENG:
                continue
            if _hindernis(Ku, "bahn", (s["a"], s["b"], s["w"]), s["netz"], s["lage"], pads):
                s["w"] = ENG[s["w"]]
                neu += 1
        n += neu
        if not neu:
            break
    return n


def bild(board, Ku, png, fenster, fehler=()):
    import pcbnew
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    ox, oy = L.URSPRUNG
    T = pcbnew.ToMM
    x0, y0, x1, y1 = fenster
    fig, ax = plt.subplots(figsize=((x1 - x0) / 2.2, (y1 - y0) / 2.2), dpi=120)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            l, t = T(bb.GetLeft()) - ox, T(bb.GetTop()) - oy
            if l > x1 or t > y1 or l + T(bb.GetWidth()) < x0 or t + T(bb.GetHeight()) < y0:
                continue
            farbe = "0.75" if p.GetNetname() == "GND" else ("#e8c870" if p.IsOnLayer(pcbnew.F_Cu) else "#9ad")
            ax.add_patch(Rectangle((l, t), T(bb.GetWidth()), T(bb.GetHeight()), color=farbe, lw=0))
            if p.GetNetname() and p.GetNetname() != "GND" and T(bb.GetWidth()) < 3:
                ax.text(l + T(bb.GetWidth()) / 2, t + T(bb.GetHeight()) / 2, p.GetNetname()[-6:], fontsize=2.2,
                        ha="center", va="center", rotation=90 if bb.GetHeight() > bb.GetWidth() else 0)
    for s in Ku.seg:
        ax.plot([s["a"][0], s["b"][0]], [s["a"][1], s["b"][1]], lw=s["w"] * 72 / 2.2 * 1.0 * (1 / 1),
                color="r" if s["lage"] == "F" else "b", alpha=0.65, solid_capstyle="round")
    for v in Ku.via:
        ax.add_patch(Circle(v["p"], v["d"] / 2, color="g", alpha=0.8))
    for f in fehler:
        pass
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    ax.grid(lw=0.2)
    ax.tick_params(labelsize=5)
    fig.savefig(png, bbox_inches="tight")


def test(netzliste, png, fenster):
    (PROJ / "zwischen").mkdir(exist_ok=True)        # nie die verlegte Platine überschreiben
    board, fps, netinfo, Ku, W, fehler, _ = _aufbauen(netzliste, PROJ / "zwischen" / "test.kicad_pcb")
    for f in fehler[:40]:
        print("  Abstand:", f)
    print(f"{len(fehler)} Abstandsfehler; {len(Ku.seg)} Segmente, {len(Ku.via)} Vias")
    print("  " + "\n  ".join(bericht(W)))
    bild(board, Ku, png, fenster, fehler)


def _V(x, y):
    import pcbnew
    ox, oy = L.URSPRUNG
    return pcbnew.VECTOR2I(pcbnew.FromMM(ox + x), pcbnew.FromMM(oy + y))


def flaechen_fanout(board):
    """Vor dem Routing: jedes GND- und 5V_SYS-SMD-Pad ohne eigenes Via bekommt einen kurzen Stich + Via (0,45/0,25)
    in seine Innenlage (GND: In1, 5V_SYS: In2 in der 5V-Insel). Gesperrt, damit Freerouting drumherum verlegt;
    ohne das blieben in dichten Ecken GND-Inseln übrig, die nachträglich kein Via mehr unterbekommen."""
    import math
    import pcbnew
    from pcbnew import FromMM as mm
    ox, oy = L.URSPRUNG
    insel = {}
    for netz, pts in IN2_NETZE.items():
        sp = pcbnew.SHAPE_POLY_SET()
        sp.NewOutline()
        for x, y in pts:
            v_ = _V(x, y)
            sp.Append(v_.x, v_.y)
        sp.Deflate(mm(0.5), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
        insel[netz] = sp
    pads = [p_ for fp in board.GetFootprints() for p_ in fp.Pads()]
    spuren = list(board.GetTracks())
    bohr = RB._bohrungen(board)
    hs = [(z.Outline()) for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    r_via = VIA_D / 2
    sperre = RB.PadSperre(board)                    # kein Via an kleinen SMD-Pads, auch nicht des eigenen Netzes

    def frei(netz, ly, pad, c, v_):
        x, y = pcbnew.ToMM(v_.x) - ox, pcbnew.ToMM(v_.y) - oy
        if not (0.8 < x < L.BREITE - 0.8 and L.NORD + 0.8 < y < L.HOEHE - 0.8):
            return False
        if netz in insel and not insel[netz].Contains(v_):
            return False
        if any(z.Contains(v_) for z in hs):
            return False
        if sperre.trifft(v_, r_via + 0.1):
            return False
        if any(math.hypot(pcbnew.ToMM(v_.x - q.x), pcbnew.ToMM(v_.y - q.y)) < VIA_BOHR / 2 + r + 0.5 for q, r in bohr):
            return False
        for p_ in pads:
            if p_.GetNetname() != netz and p_.HitTest(v_, mm(r_via + 0.17)):
                return False
        for t in spuren:
            if t.GetNetname() != netz and t.HitTest(v_, mm(r_via + 0.17)):
                return False
        n_ = 10
        for i in range(1, n_):                                 # Stich 0,2 mm auf der Padlage
            q_ = pcbnew.VECTOR2I(int(c.x + (v_.x - c.x) * i / n_), int(c.y + (v_.y - c.y) * i / n_))
            for p_ in pads:
                if p_.GetNetname() != netz and p_.IsOnLayer(ly) and p_.HitTest(q_, mm(0.1 + 0.17)):
                    return False
            for t in spuren:
                if t.GetNetname() != netz and t.IsOnLayer(ly) and t.HitTest(q_, mm(0.1 + 0.17)):
                    return False
        return True
    n = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            netz = pad.GetNetname()
            if netz not in ("GND", *IN2_NETZE) or pad.GetDrillSize().x > 0:
                continue
            ly = pcbnew.B_Cu if pad.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu
            c = pad.GetPosition()
            if any(t.GetClass() == "PCB_VIA" and t.GetNetname() == netz and
                   (pad.HitTest(t.GetPosition(), mm(0.6))) for t in spuren):
                continue
            # Richtung bevorzugt weg vom Bauteilmittelpunkt (nach außen), dann alle 16 Richtungen
            m = fp.GetPosition()
            w0 = math.atan2(c.y - m.y, c.x - m.x) if (c.x, c.y) != (m.x, m.y) else 0.0
            sx, sy = pcbnew.ToMM(pad.GetBoundingBox().GetWidth()) / 2, pcbnew.ToMM(pad.GetBoundingBox().GetHeight()) / 2
            gefunden = None
            for zus in (0.35, 0.5, 0.7, 0.9, 1.2):
                for k in range(16):
                    w = w0 + (k + 1) // 2 * (1 if k % 2 else -1) * math.pi / 8
                    d = abs(sx * math.cos(w)) + abs(sy * math.sin(w))   # grob bis zum Padrand
                    d = min(d, math.hypot(sx, sy)) + zus
                    v_ = pcbnew.VECTOR2I(int(c.x + mm(d * math.cos(w))), int(c.y + mm(d * math.sin(w))))
                    if frei(netz, ly, pad, c, v_):
                        gefunden = v_
                        break
                if gefunden:
                    break
            if gefunden is None:
                continue
            net = board.FindNet(netz)
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(c)
            t.SetEnd(gefunden)
            t.SetWidth(mm(0.2 if min(sx, sy) < 0.3 else 0.3))
            t.SetLayer(ly)
            t.SetNet(net)
            t.SetLocked(True)
            board.Add(t)
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(gefunden)
            v.SetWidth(mm(VIA_D))
            v.SetDrill(mm(VIA_BOHR))
            v.SetNet(net)
            v.SetLocked(True)
            board.Add(v)
            spuren += [t, v]
            bohr.append((gefunden, VIA_BOHR / 2))
            n += 1
    return n


def vorbereiten(netzliste):
    import pcbnew
    board, fps, netinfo, Ku, W, fehler, pfad = _aufbauen(netzliste)
    for f in fehler[:30]:
        print("  Abstand:", f)
    print("Paare:\n  " + "\n  ".join(bericht(W)))
    if fehler:
        raise RuntimeError(f"Feste Leitungen: {len(fehler)} Abstandsfehler")
    Ku.setzen(board, netinfo)
    n_fan = flaechen_fanout(board)
    print(f"{n_fan} GND/5V-Fanout-Vias vor dem Routing.")
    print("Wärmepad-Vias vor dem Routing:", pad_vias(board, tvs=False, sperren=True))
    board.BuildConnectivity()
    n_teil = RB.fest_aufteilen(board)
    pcbnew.SaveBoard(str(pfad), board)
    print(f"{n_teil} feste Bahnen geteilt; {len(Ku.seg)} feste Segmente, {len(Ku.via)} feste Vias.")
    (PROJ / "zwischen").mkdir(exist_ok=True)
    dsn = PROJ / "zwischen" / f"{K.PROJEKT}.dsn"
    if not pcbnew.ExportSpecctraDSN(board, str(dsn)):
        raise RuntimeError("DSN-Export fehlgeschlagen")
    dsn_anpassen(dsn, board)
    print("Platine platziert, DSN exportiert.")


def dsn_anpassen(dsn, board):
    """GND nicht an Freerouting (Flächen + Vias); In1 = GND-Ebene, In2 = GND + 5V_SYS-Insel; Freerouting nur auf
    L1/L4; Randstreifen und NPTH-Zapfen gesperrt."""
    import re
    import pcbnew
    text = Path(dsn).read_text(encoding="utf-8")
    for netz in RB.FLAECHENNETZE:
        i = text.find(f"(net {netz}\n")
        if i < 0:
            raise RuntimeError(f"Netz {netz} nicht im DSN")
        tiefe = 0
        for j in range(i, len(text)):
            if text[j] == "(":
                tiefe += 1
            elif text[j] == ")":
                tiefe -= 1
                if tiefe == 0:
                    break
        text = text[:i] + f"(net {netz}\n    )" + text[j + 1:]
    for lage in ("In1", "In2"):
        text = re.sub(rf"\(layer {lage}\.Cu\s*\(type signal\)", f"(layer {lage}.Cu\n      (type power)", text)
    ox, oy = L.URSPRUNG

    def r(x0, y0, x1, y1, lage="signal"):
        return (f'    (keepout "" (rect {lage} {(ox + x0) * 1000:.1f} {-(oy + y1) * 1000:.1f} '
                f'{(ox + x1) * 1000:.1f} {-(oy + y0) * 1000:.1f}))\n')
    W_, H_, N_, b = L.BREITE, L.HOEHE, L.NORD, 0.35
    band = r(0, N_, W_, N_ + b) + r(0, H_ - b, W_, H_) + r(0, N_, b, H_) + r(W_ - b, N_, W_, H_)
    for fx in L.FAKRA_X:                                  # unter dem FAKRA-Metallkörper nur die (feste) Koaxleitung
        band += r(fx - 3.8, N_, fx + 3.8, N_ + 11.0, "F.Cu")
    for fp in board.GetFootprints():
        for p_ in fp.Pads():
            if p_.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                c = p_.GetPosition()
                x, y = pcbnew.ToMM(c.x) - ox, pcbnew.ToMM(c.y) - oy
                h = pcbnew.ToMM(max(p_.GetDrillSize().x, p_.GetDrillSize().y)) / 2 + 0.45
                band += r(x - h, y - h, x + h, y + h)
    for x0, y0, x1, y1 in (WAERMEPAD, WAERMEPAD_M2):
        band += (f'    (wire_keepout "" (rect B.Cu {(ox + x0) * 1000:.1f} {-(oy + y1) * 1000:.1f} '
                 f'{(ox + x1) * 1000:.1f} {-(oy + y0) * 1000:.1f}))\n')
    k = text.find("    (via ")
    text = text[:k] + band + text[k:]

    def poly(pts):
        return " ".join(f"{(ox + x) * 1000:.1f} {-(oy + y) * 1000:.1f}" for x, y in pts)
    rahmen = poly(((0, N_), (W_, N_), (W_, H_), (0, H_)))
    k = text.find("    (boundary")
    text = (text[:k] + f"    (plane GND (polygon In1.Cu 0  {rahmen}))\n"
            + "".join(f"    (plane GND (polygon In2.Cu 0  {poly(g)}))\n" for g in GND_IN2)
            + "".join(f"    (plane {n} (polygon In2.Cu 0  {poly(pts)}))\n" for n, pts in IN2_NETZE.items()) + text[k:])

    # Leistungsnetze schmaler routen (Flächen verbreitern sie danach, routing_basis.leistungsflaechen)
    for name, w_neu in (("Leistung", 300), ("Eingang", 500)):
        text = re.sub(rf"(\(class {name} .*?\(width )\d+", lambda m: m.group(1) + str(w_neu), text, count=1, flags=re.S)

    def klasse(m):
        return m.group(0).replace("(circuit\n", "(circuit\n        (use_layer F.Cu B.Cu)\n", 1)
    text = re.sub(r"\(class (\S+) .*?\(circuit\n", klasse, text, flags=re.S)
    Path(dsn).write_text(text, encoding="utf-8")


def waermepad(board):
    """Sperrfläche (keine Bahnen) auf B.Cu und Kennzeichnung im Bestückungsdruck unten für das Wärmeleitpad."""
    import pcbnew
    for z in [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == "Waermepad"]:
        board.Remove(z)
    for k, (x0, y0, x1, y1) in enumerate((WAERMEPAD, WAERMEPAD_M2)):
        _waermepad_eins(board, x0, y0, x1, y1, "WÄRMEPAD → GEHÄUSE" if k == 0 else "WÄRMEPAD")


def koax_aussparung(board):
    """Unter dem FAKRA-Mittelpad (1,6 mm breit, über In1 sonst ~20 Ω) ist die GND-Fläche auf In1 ausgespart; Bezug ist
    dort die GND-Fläche auf In2 (wie auf der Kameraplatine)."""
    import pcbnew
    for z in [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == "KOAX_AUSSPARUNG"]:
        board.Remove(z)
    ox, oy = L.URSPRUNG
    for ref in ("J14", "J15", "J16"):
        fk = board.FindFootprintByReference(ref).FindPadByNumber("1").GetBoundingBox()
        x0, y0 = pcbnew.ToMM(fk.GetLeft()) - ox - 0.35, L.NORD
        x1, y1 = pcbnew.ToMM(fk.GetRight()) - ox + 0.35, pcbnew.ToMM(fk.GetBottom()) - oy + 0.35
        ra = pcbnew.ZONE(board)
        ra.SetIsRuleArea(True)
        ra.SetZoneName("KOAX_AUSSPARUNG")
        ra.SetLayer(pcbnew.In1_Cu)
        ra.SetDoNotAllowZoneFills(True)
        ra.SetDoNotAllowTracks(False)
        ra.SetDoNotAllowVias(True)
        ra.SetDoNotAllowPads(False)
        ra.SetDoNotAllowFootprints(False)
        ol = ra.Outline()
        ol.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            q = _V(x, y)
            ol.Append(q.x, q.y)
        board.Add(ra)


def _waermepad_eins(board, x0, y0, x1, y1, text):
    import pcbnew
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetZoneName("Waermepad")
    z.SetLayer(pcbnew.B_Cu)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowZoneFills(False)
    z.SetDoNotAllowFootprints(False)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        v = _V(x, y)
        ol.Append(v.x, v.y)
    board.Add(z)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L.linie(board, a, b, pcbnew.B_SilkS, 0.15)
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(pcbnew.B_SilkS)
    t.SetMirrored(True)
    t.SetPosition(_V((x0 + x1) / 2, y1 - 1.6))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
    t.SetTextThickness(pcbnew.FromMM(0.15))
    board.Add(t)


def _zone(board, netz, lage, punkte, prio, name, voll=False):
    import pcbnew
    from pcbnew import FromMM as mm
    z = pcbnew.ZONE(board)
    z.SetLayer(lage)
    z.SetNetCode(board.FindNet(netz).GetNetCode())
    z.SetZoneName(name)
    z.SetAssignedPriority(prio)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in punkte:
        v = _V(x, y)
        ol.Append(v.x, v.y)
    z.SetLocalClearance(mm(0.2))
    z.SetMinThickness(mm(0.2))
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if voll else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


# Wärmepad-Vias und Masse-Vias an den Eingangs-TVS (07.12.2026, kicad-happy TV-001/ES-002): Das Stitching meidet seit der
# Via-Regel alle SMD-Pads, dadurch blieb unter dem MAX96724 (ca. 1 W) nur 1 Via. Die Vias sitzen wie bei KiCads
# „ThermalVias“-Footprints in den Lücken zwischen den Pastenfenstern (Lot läuft nicht in die Bohrungen): U30 3 × 3,
# U13 und die HD3SS3212 je 1 in der Mitte.
PAD_VIAS = ("U30", "U13", "U24", "U25", "U26", "U27", "U28", "U29")
TVS_VIAS = {"D1": 3, "D9": 3}


def pad_vias(board, tvs=True, sperren=False):
    """Setzt Vias in die Wärmepads aus PAD_VIAS und (tvs=True) neben die GND-Pads der TVS-Dioden aus TVS_VIAS.
    Die Wärmepad-Vias setzt vorbereiten() schon vor dem Routing (sperren=True, im DSN geschützt): Nach dem Routing hatte
    der Autorouter die Plätze unter U30 mit B.Cu-Leitungen belegt (07.12.2026, Kette e5g: 2 statt 7 Vias). Jedes Via wird gegen
    fremdes Kupfer aller Lagen (Bahnen, Vias, Pads), andere SMD-Pads (0,1 mm Luft), Bohrungen (Mitte > 0,9 mm + Radius) und
    Via-Sperrflächen geprüft; was nicht passt, entfällt. Die TVS-Vias müssen in der gefüllten F.Cu-GND-Fläche liegen.
    Rückgabe: {Bauteil: Anzahl}."""
    import math
    import pcbnew
    from pcbnew import FromMM as mm, ToMM
    gnd = board.FindNet("GND")
    r = VIA_D / 2
    bohr = RB._bohrungen(board)
    kupfer = [p_ for fp in board.GetFootprints() for p_ in fp.Pads()      # ohne reine Pasten-/Lötstoppfenster
              if p_.GetDrillSize().x > 0 or p_.IsOnLayer(pcbnew.F_Cu) or p_.IsOnLayer(pcbnew.B_Cu)]
    fremd = [t for t in board.GetTracks() if t.GetNetname() != "GND"] + [p_ for p_ in kupfer if p_.GetNetname() != "GND"]
    smd = [p_ for p_ in kupfer if p_.GetDrillSize().x == 0]
    kennung = lambda p_: (p_.GetParentFootprint().GetReference(), p_.GetNumber())   # noqa: E731 (SWIG-Objekte sind nie identisch)
    regeln = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    f_gnd = [z.GetFilledPolysList(pcbnew.F_Cu) for z in board.Zones()
             if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.GetLayer() == pcbnew.F_Cu]

    def pad_beruehrt(pt, ausser=None):
        for p_ in smd:
            if abs(ToMM(p_.GetPosition().x - pt.x)) > 6 or abs(ToMM(p_.GetPosition().y - pt.y)) > 6:
                continue
            if ausser is not None and kennung(p_) == ausser:
                continue
            ly = pcbnew.F_Cu if p_.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            if p_.GetEffectivePolygon(ly).Collide(pt, mm(r + 0.1)):
                return True
        return False

    def frei(pt, ausser=None):
        return (all(math.hypot(ToMM(pt.x - q.x), ToMM(pt.y - q.y)) > 0.9 + rb for q, rb in bohr)
                and not any(it.HitTest(pt, mm(r + 0.2)) for it in fremd)
                and not any(z.Outline().Contains(pt) for z in regeln)
                and not pad_beruehrt(pt, ausser))

    def setzen(pt):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt)
        v.SetWidth(mm(VIA_D))
        v.SetDrill(mm(VIA_BOHR))
        v.SetNet(gnd)
        if sperren:
            v.SetLocked(True)
        board.Add(v)
        bohr.append((pt, VIA_BOHR / 2))

    erg = {}
    for ref in PAD_VIAS:
        fp = board.FindFootprintByReference(ref)
        ep = max((p_ for p_ in kupfer if p_.GetParentFootprint().GetReference() == ref and p_.GetNetname() == "GND"
                  and p_.GetDrillSize().x == 0), key=lambda p_: p_.GetSize(pcbnew.F_Cu).x * p_.GetSize(pcbnew.F_Cu).y)
        poly = ep.GetEffectivePolygon(pcbnew.F_Cu)
        c = ep.GetPosition()
        fenster = [p_ for p_ in fp.Pads() if p_.GetNumber() == "" and p_.IsOnLayer(pcbnew.F_Paste)
                   and not p_.IsOnLayer(pcbnew.F_Cu)]
        xs = sorted({round(ToMM(p_.GetPosition().x - c.x), 3) for p_ in fenster})
        ys = sorted({round(ToMM(p_.GetPosition().y - c.y), 3) for p_ in fenster})
        mx = [(a_ + b_) / 2 for a_, b_ in zip(xs, xs[1:])] or xs or [0.0]
        my = [(a_ + b_) / 2 for a_, b_ in zip(ys, ys[1:])] or ys or [0.0]
        n = 0
        for gx in mx:
            for gy in my:
                pt = pcbnew.VECTOR2I(c.x + mm(gx), c.y + mm(gy))
                rand = [pcbnew.VECTOR2I(pt.x + mm((r + 0.05) * math.cos(k * math.pi / 4)),
                                        pt.y + mm((r + 0.05) * math.sin(k * math.pi / 4))) for k in range(8)]
                if all(poly.Contains(q) for q in rand) and frei(pt, ausser=kennung(ep)):
                    setzen(pt)
                    n += 1
        erg[ref] = n
    for ref, anzahl in (TVS_VIAS.items() if tvs else ()):
        fp = board.FindFootprintByReference(ref)
        n = 0
        for pad in [p_ for p_ in fp.Pads() if p_.GetNetname() == "GND"]:
            poly = pad.GetEffectivePolygon(pcbnew.F_Cu)
            c = pad.GetPosition()
            kand = []
            for k in range(16):
                a_ = k * math.pi / 8
                for rho in [0.4 + 0.1 * m for m in range(30)]:
                    pt = pcbnew.VECTOR2I(c.x + mm(rho * math.cos(a_)), c.y + mm(rho * math.sin(a_)))
                    if not poly.Collide(pt, mm(r + 0.15)):
                        kand.append((rho, pt))
                        break
            for rho, pt in sorted(kand, key=lambda e: e[0]):
                if n >= anzahl:
                    break
                if any(fl.Contains(pt) for fl in f_gnd) and frei(pt):
                    setzen(pt)
                    n += 1
        erg[ref] = n
    return erg


def fertigstellen(ses):
    import math
    import pcbnew
    from pcbnew import FromMM as mm
    pfad = PROJ / f"{K.PROJEKT}.kicad_pcb"
    board = pcbnew.LoadBoard(str(pfad))
    if ses and ses != "-":
        ses = RB.ses_vias_bereinigen(board, ses)
        if not pcbnew.ImportSpecctraSES(board, str(ses)):
            raise RuntimeError("SES-Import fehlgeschlagen")
        RB.loch_abstand_bohrungen(board)
    RB.stummel_kuerzen(board)
    for t in board.GetTracks():                       # Freerouting-Neckdown nicht unter 0,09 mm (JLC-Minimum 4 Lagen)
        if t.GetClass() == "PCB_TRACK" and t.GetWidth() < mm(0.09):
            t.SetWidth(mm(0.09))
    for z in [z for z in board.Zones() if not z.GetIsRuleArea()]:
        board.Remove(z)
    n_l = RB.leistungsflaechen(board)
    W_, H_, N_ = L.BREITE, L.HOEHE, L.NORD
    rahmen = ((0, N_), (W_, N_), (W_, H_), (0, H_))
    for lage in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu):
        _zone(board, "GND", lage, rahmen, 0, f"GND_{board.GetLayerName(lage)}", voll=True)
    for i, g in enumerate(GND_IN2):
        _zone(board, "GND", pcbnew.In2_Cu, g, 0, f"GND_In2_{i + 1}", voll=True)
    for n, pts in IN2_NETZE.items():
        _zone(board, n, pcbnew.In2_Cu, pts, 1, f"{n}_In2", voll=True)
    waermepad(board)
    koax_aussparung(board)
    ds = board.GetDesignSettings()
    ds.m_TentViasFront = True
    ds.m_TentViasBack = True
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    netze = {k: set(v) for k, v in LEISTUNGS_VIA_NETZE.items()}
    for n in IN2_NETZE:                                                        # jedes Pad an die In2-Fläche
        netze.setdefault(n, set()).update(fp.GetReference() for fp in board.GetFootprints()
                                          for p_ in fp.Pads() if p_.GetNetname() == n)
    n_lv = RB.leistungs_vias(board, netze, AUSGANG_GND_TEILE)
    if n_lv:
        filler.Fill(board.Zones())
    flaechen = {}
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
            poly = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetLayer()))
            poly.Deflate(mm(0.4), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
            flaechen[z.GetLayer()] = poly
    bohr = RB._bohrungen(board)
    sperre = RB.PadSperre(board, gross=1e6)               # Stitching-Vias an keinem SMD-Pad, auch nicht in großen (FAKRA-Laschen; kicad-happy VP-001, 07.12.2026)
    gnd = board.FindNet("GND")
    n_vias = 0
    y = N_ + 1.2
    while y < H_ - 0.8:                                   # Stitching-Raster 2,5 mm
        x = 1.2
        while x < W_ - 0.8:
            pt = _V(x, y)
            frei = all(math.hypot(pcbnew.ToMM(pt.x - q.x), pcbnew.ToMM(pt.y - q.y)) > 0.9 + r for q, r in bohr)
            if frei and all(flaechen[ly].Contains(pt) for ly in flaechen) and not sperre.trifft(pt, VIA_D / 2 + 0.1):
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pt)
                v.SetWidth(mm(VIA_D))
                v.SetDrill(mm(VIA_BOHR))
                v.SetNet(gnd)
                board.Add(v)
                bohr.append((pt, VIA_BOHR / 2))
                n_vias += 1
            x += 2.5
        y += 2.5
    n_wp = pad_vias(board)
    filler.Fill(board.Zones())
    n_pad = n_frag = 0
    for _ in range(3):
        n_neu = RB.gnd_pads_nachbinden(board) + sum(RB.pads_nachbinden(board, n, pcbnew.In2_Cu) for n in IN2_NETZE)
        n_pad += n_neu
        if n_neu:
            filler.Fill(board.Zones())
        n_f = RB.gnd_fragmente_verbinden(board) + sum(RB.fragmente_verbinden(board, n, pcbnew.In2_Cu) for n in IN2_NETZE)
        n_frag += n_f
        if not (n_neu or n_f):
            break
        filler.Fill(board.Zones())
    RB.loch_abstand_bohrungen(board)
    import routing_kamera_hilfe as RH
    n_lose = RH.lose_enden_entfernen(board)
    if n_lose:
        filler.Fill(board.Zones())
    board.BuildConnectivity()
    pcbnew.SaveBoard(str(pfad), board)
    RB.stapel_eintragen(pfad)
    spuren = list(board.GetTracks())
    vias = [t for t in spuren if t.GetClass() == "PCB_VIA"]
    print(f"Wärmepad-/TVS-Vias: {n_wp}")
    print(f"{n_l} Leistungsflächen, {n_lv} Leistungs-Vias, {n_vias} Stitching-Vias, {n_pad} GND-Pad-Anbindungen, "
          f"{n_frag} Fragment-Vias, {n_lose} lose Stücke entfernt. Fertig: {len(spuren) - len(vias)} Segmente, "
          f"{len(vias)} Vias.")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "test":
        fenster = tuple(float(v) for v in sys.argv[4:8]) if len(sys.argv) >= 8 else (0, L.NORD, L.BREITE, L.HOEHE)
        test(sys.argv[2], sys.argv[3], fenster)
    elif cmd == "vorbereiten":
        vorbereiten(sys.argv[2])
    elif cmd == "freerouting":
        jar, dsn, ses, umg, n = sys.argv[2:7]
        RB.freerouting_varianten(jar, dsn, ses, umg, int(n), parallel=min(int(n), 8))
    elif cmd == "fertigstellen":
        fertigstellen(sys.argv[2])
    elif cmd == "pad_vias":                              # nur diese Stufe auf der fertigen Platine nachholen
        import pcbnew
        pfad = PROJ / f"{K.PROJEKT}.kicad_pcb"
        board = pcbnew.LoadBoard(str(pfad))
        print("Wärmepad-/TVS-Vias:", pad_vias(board))
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
        pcbnew.SaveBoard(str(pfad), board)
        RB.stapel_eintragen(pfad)
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
