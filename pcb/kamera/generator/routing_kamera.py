#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Kamera-Adapterplatine: Routing (Entwurf 2, 06.12.2026)

  vorbereiten NETZLISTE          -> Platine aus der Platzierung, feste schnelle Paare (CSI, GMSL), DSN für Freerouting
  freerouting JAR DSN SES UMG N  -> N Netzreihenfolgen, beste SES
  fertigstellen SES              -> SES einlesen, GND-Flächen auf allen Lagen, Leistungsflächen, Stitching, Nachbindung

Lagen (JLC04161H-7628, 1,6 mm): L1 Bauteile/Signale, L2 (In1) GND durchgehend, L3 (In2) GND, L4 Signale.
Schnelle Leitungen fest verlegt (gesperrt): GMSL2 (SIOP/SION -> 100 nF -> Vorspann-R -> Umschalter A; Umschalter B ->
USB-C A2/A3; Umschalter C -> 100 nF/50 V -> Koax 50 Ω (0,36 mm) mit PoC-Drossel -> FAKRA-Mitte, Gegenseite 49,9 Ω)
und 5 CSI-Paare FPC -> MAX96717 (Belegung umgeordnet + verpolt, siehe teile_kamera.py). Sensor-Lane 3 läuft über L4.
Unter dem FAKRA-Mittelpad ist die GND-Fläche auf L2 ausgespart (das 1,6 mm breite Pad hätte sonst ca. 20 Ω).
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / "hauptplatine" / "generator"))

import kamera as K             # noqa: E402
import layout_kamera as L      # noqa: E402
import routing_basis as RB     # noqa: E402

PROJ = K.PROJ
RB.URSPRUNG = L.URSPRUNG
RB.NETZKLASSEN = K.NETZKLASSEN
RB.FLAECHENNETZE = ("GND",)
RB.LEISTUNGSNETZE = ("VBUS", "VBUS_F", "VIN_KAM", "POC_KAM", "3V3_KAM", "1V2_KAM", "SW_3V3", "SW_1V2")
LEISTUNGS_VIA_NETZE = {"VBUS": {"J1", "D1", "FB1"}, "VIN_KAM": {"C4", "C5", "C16", "Q3", "D2"},
                       "3V3_KAM": {"C6", "C7", "C8"}, "1V2_KAM": {"C9", "C10"}}
AUSGANG_GND_TEILE = {"U2", "U3", "C3", "C4", "C5", "C16", "C6", "C7", "C8", "C9", "C10", "D1", "C12"}
W_KOAX = 0.36           # 50 Ω Mikrostreifen L1 über L2 (Prepreg 0,21 mm), Netzklasse KOAX_50R

W_PAAR = 0.2            # Bahnbreite der Paare (Abstand 0,3 mm im Pinraster 0,5 mm ≈ 100–105 Ω, kurz)
VIA_D, VIA_BOHR = 0.45, 0.25


def _V(x, y):
    return L._V(x, y)


# =============================================================================
#  Feste Paare
# =============================================================================
def feste_paare(Ku, pp):
    """pp(ref, pin) -> Padmitte (Platinenkoordinaten). Liefert {netz: (länge, vias)} für den Paar-Wächter."""
    wege = {}

    def zug(netz, pts, lage="F"):
        Ku.zug(pts, W_PAAR, netz, lage, gruppe=netz)
        l, v = wege.get(netz, (0.0, 0))
        wege[netz] = (l + RB.laenge(pts), v)

    def via(netz, p):
        Ku.via_setzen(p, netz, VIA_D, VIA_BOHR, gruppe=netz)
        l, v = wege.get(netz, (0.0, 0))
        wege[netz] = (l, v + 1)

    # GMSL2: SIOP/SION -> C1/C2 (Pad 2 Nord) ... C1/C2 Pad 1 (Süd) -> Vorspann-R R23/R24 (Pad 1 in der Leitung)
    # -> Umschalter A (Pins 4/3, Polarität am Umschalter getauscht); spiegelsymmetrisch
    for netz_ic, netz_a, pin, c, r, mx in (("GMSL_SIO_P", "GMSL_A_P", "12", "C1", "R23", "4"),
                                           ("GMSL_SIO_N", "GMSL_A_N", "13", "C2", "R24", "3")):
        s, k2, k1, rb, m = pp("U1", pin), pp(c, "2"), pp(c, "1"), pp(r, "1"), pp("U5", mx)
        zug(netz_ic, [s, (s[0], k2[1] - 0.75), (k2[0], k2[1] - 0.15), k2])
        d = abs(m[0] - k1[0])
        zug(netz_a, [k1, rb, (rb[0], m[1] - 0.56 - d), (m[0], m[1] - 0.56), m])
    # Umschalter B (Pins 18/19) -> USB-C A2/A3: erst senkrecht aus der Pinreihe, dann 45° nach Südosten
    for netz, mx, a in (("USBC_TX1_P", "18", "A2"), ("USBC_TX1_N", "19", "A3")):
        m, ab = pp("U5", mx), pp("J1", a)
        d = ab[0] - m[0]
        zug(netz, [m, (m[0], m[1] + 0.66), (ab[0], m[1] + 0.66 + d), ab])
    # Umschalter C: Pin 14 -> C14 (100 nF/50 V) -> Koax; Pin 15 -> R8 49,9 Ω (Abschluss der Gegenseite)
    m14, m15, c14b, r8a = pp("U5", "14"), pp("U5", "15"), pp("C14", "2"), pp("R8", "1")
    zug("KOAX_SIG", [m14, (m14[0], c14b[1] - 0.65), (c14b[0], c14b[1] - 0.08), c14b])
    zug("KOAX_ABS", [m15, r8a])
    # Koax: C14 Pad 1 -> PoC-Drossel L3 Pad 1 (in der Leitung) -> FAKRA-Mitte; 0,36 mm = 50 Ω
    c14a, l3a, fk = pp("C14", "1"), pp("L3", "1"), pp("J4", "1")
    knick = (l3a[0], l3a[1] + 0.6)
    Ku.zug([c14a, l3a, knick, (fk[0], knick[1] + knick[0] - fk[0]), fk], W_KOAX, "KOAX", "F", gruppe="KOAX")
    # PoC-Seite fest (Leitungsknoten klein halten): L3 Pad 2 -> L4 Pad 1 -> R3 Pad 1
    l3b, l4a, r3a = pp("L3", "2"), pp("L4", "1"), pp("R3", "1")
    Ku.zug([l3b, (l4a[0], l3b[1]), l4a, (r3a[0], l4a[1]), r3a], 0.4, "POC_L", "F")
    # CSI Takt: gerade (FPC 9/8 -> MAX 28/27)
    for netz, fpc, mx in (("CSI_CLK_P", "9", "28"), ("CSI_CLK_N", "8", "27")):
        a, b = pp("J2", fpc), pp("U1", mx)
        zug(netz, [a, b])
    # Lane 2 -> MAX D1 (Pins 30/29): 0,5 mm Versatz nach Osten
    for netz, fpc, mx in (("CSI_D2_P", "12", "30"), ("CSI_D2_N", "11", "29")):
        a, b = pp("J2", fpc), pp("U1", mx)
        ym = (a[1] + b[1]) / 2
        zug(netz, [a, (a[0], ym - 0.25), (b[0], ym + 0.25), b])
    # Lane 1 -> MAX D3 (Ostseite, Pins 24/23) und Lane 0 -> MAX D2 (Ostseite, Pins 20/19): beide gleich hinter dem
    # FPC um 1,25 mm nach Osten, dann nach Süden und nach Westen in die Pads; P (innen) jeweils mit Beulen abgeglichen
    y_j0, dx = 7.6, 1.25
    for (netz_p, netz_n, fp_p, fp_n, mx_p, mx_n) in (("CSI_D1_P", "CSI_D1_N", "6", "5", "24", "23"),
                                                    ("CSI_D0_P", "CSI_D0_N", "3", "2", "20", "19")):
        linien = {}
        for netz, fpc, mx in ((netz_p, fp_p, mx_p), (netz_n, fp_n, mx_n)):
            a, b = pp("J2", fpc), pp("U1", mx)
            x = a[0] + dx
            linien[netz] = [a, (a[0], y_j0), (x, y_j0 + dx), (x, b[1] - 0.25), (x - 0.25, b[1]), b]
        p_, n_ = linien[netz_p], linien[netz_n]
        d = RB.laenge(n_) - RB.laenge(p_)
        if d > 0.02:
            p_, _ = RB.beulen(p_, 2, p_[2][1] + 1.15, 1, d, -1, c=0.1, breite=0.3)
        zug(netz_p, p_)
        zug(netz_n, n_)
    # Lane 3 -> MAX D0 (Oberseite, Pins 26/25) über L4: an beiden Enden Via-Paare, N nördlich
    ap, an = pp("J2", "15"), pp("J2", "14")
    bp, bn = pp("U1", "26"), pp("U1", "25")
    vp1, vn1 = (ap[0], 9.1), (an[0], 8.4)
    vp2, vn2 = (bp[0] + 0.15, 9.45), (bn[0] + 0.4, 8.9)
    l1p_a, l1n_a = [ap, vp1], [an, vn1]
    l1p_b = [vp2, (bp[0], vp2[1] + 0.15), bp]
    l1n_b = [vn2, (vn2[0], 9.7), (bn[0], 10.05), bn]
    p4 = [vp1, (vp2[0] - 0.35, vp1[1]), vp2]
    n4 = [vn1, (vn2[0] - 0.5, vn1[1]), vn2]
    lp = RB.laenge(l1p_a) + RB.laenge(p4) + RB.laenge(l1p_b)
    ln = RB.laenge(l1n_a) + RB.laenge(n4) + RB.laenge(l1n_b)
    if ln > lp + 0.02:
        p4, _ = RB.beulen(p4, 0, vp1[0] + 1.0, 1, ln - lp, +1, c=0.1, breite=0.4)
    elif lp > ln + 0.02:
        n4, _ = RB.beulen(n4, 0, vn1[0] + 1.0, 1, lp - ln, -1, c=0.1, breite=0.4)
    for netz, l1a, l4, l1b, v1, v2 in (("CSI_D3_P", l1p_a, p4, l1p_b, vp1, vp2), ("CSI_D3_N", l1n_a, n4, l1n_b, vn1, vn2)):
        zug(netz, l1a)
        via(netz, v1)
        zug(netz, l4, "B")
        via(netz, v2)
        zug(netz, l1b)
    # ---- Versorgung direkt an den MAX-Pins (Kondensatoren gedreht: Netzpad nördlich) und VBUS der Buchse ----
    W_V = 0.25

    def v(netz, pts, w=W_V, lage="F"):
        Ku.zug(pts, w, netz, lage)
    p11, p14, p15, p16 = pp("U1", "11"), pp("U1", "14"), pp("U1", "15"), pp("U1", "16")
    c20, c21, c29, c23, c24, c26, c27 = (pp(r, "1") for r in ("C20", "C21", "C29", "C23", "C24", "C26", "C27"))
    y0 = p11[1]
    v("1V8_KAM", [p11, (p11[0], y0 + 0.71), (c20[0], y0 + 0.71 + p11[0] - c20[0]), c20, c21])
    v("SER_CAPVDD", [p14, (p14[0], y0 + 0.71), (c29[0], y0 + 0.71 + c29[0] - p14[0]), c29])
    d_vdd = c23[1] - (y0 + 0.51)
    v("1V2_KAM", [p15, (p15[0], y0 + 0.51), (p15[0] + d_vdd, c23[1]), c23, c24])
    v("3V3_KAM", [p16, (p16[0], y0 + 0.16), (p16[0] + 0.65, y0 + 0.16), (p16[0] + 1.65, y0 + 1.16),
                  (c26[0] - 0.5, y0 + 1.16), (c26[0], y0 + 1.66), c26, c27])
    # Umschalter: GND-Pins 5/11/20 ans Wärmepad (3 Vias), OEn (Pin 2) über ein Via; VCC (Pin 6) -> C15,
    # SEL (Pin 9) -> R25 (Pull-up, dort übernimmt der Autorouter); R23/R24 Pad 2 an GND-Vias
    u5 = {n: pp("U5", n) for n in ("2", "5", "6", "9", "11", "20", "21")}
    ep = u5["21"]
    v("GND", [u5["5"], (u5["5"][0], ep[1])], w=0.2)
    v("GND", [u5["11"], (ep[0] - 1.2, u5["11"][1])], w=0.2)
    v("GND", [u5["20"], (ep[0] + 1.2, u5["20"][1])], w=0.2)
    for dx_ in (-1.0, 0.0, 1.0):
        Ku.via_setzen((ep[0] + dx_, ep[1]), "GND", VIA_D, VIA_BOHR)
    p2, r24b, r23b = u5["2"], pp("R24", "2"), pp("R23", "2")
    via_oe = (p2[0] + 0.8, p2[1] - 1.06)
    v("GND", [p2, (p2[0], p2[1] - 0.26), (p2[0] + 0.5, p2[1] - 0.76), via_oe], w=0.2)
    v("GND", [r24b, (r24b[0], via_oe[1] - 0.26), via_oe], w=0.2)
    Ku.via_setzen(via_oe, "GND", VIA_D, VIA_BOHR)
    c20b = pp("C20", "2")
    via_r23 = (c20b[0] + 0.05, r23b[1] - 0.55)          # zwischen C20 Pad 2 und R23 Pad 2, für beide
    v("GND", [r23b, via_r23], w=0.2)
    v("GND", [c20b, via_r23], w=0.2)
    Ku.via_setzen(via_r23, "GND", VIA_D, VIA_BOHR)
    c15a, r25b = pp("C15", "1"), pp("R25", "2")
    v("3V3_KAM", [u5["6"], (u5["6"][0], c15a[1]), c15a], w=0.25)
    v("MUX_SEL", [u5["9"], (u5["9"][0], r25b[1]), r25b], w=0.2)
    # GND von J3 Pin 2 (zwischen den Signalpads 1 und 3) und R7 Pad 2 (zwischen R6, L2 und dem 1V2-Weg): nach dem
    # Routing ist dort kein Platz für ein Via neben dem Pad, und Vias im Pad sind seit 07.12.2026 gesperrt
    # (kicad-happy: Lot fließt ab) -> feste Vias westlich von J3.2 bzw. östlich von R7.2 vor dem Routing
    j32, r72 = pp("J3", "2"), pp("R7", "2")
    vj, vr = (j32[0] - 1.15, j32[1]), (r72[0] + 0.65, r72[1])
    v("GND", [j32, vj], w=0.25)
    Ku.via_setzen(vj, "GND", VIA_D, VIA_BOHR)
    v("GND", [r72, vr], w=0.2)
    Ku.via_setzen(vr, "GND", VIA_D, VIA_BOHR)
    # Taster (MFP3, Pin 17 = unterster Ostpin) sofort per Via nach unten; LED (MFP4, Pin 18) gerade nach Osten zu R22
    p17, p18, r22a = pp("U1", "17"), pp("U1", "18"), pp("R22", "1")
    vt = (p17[0] + 0.81, p17[1])
    v("TASTER", [p17, vt], w=0.2)
    Ku.via_setzen(vt, "TASTER", VIA_D, VIA_BOHR)
    v("LED", [p18, (r22a[0] - 0.45, p18[1]), r22a], w=0.2)
    # Kennung (SBU): A8 gerade nach Norden zu R1. B8 liegt hinter der A-Reihe, der Spalt zwischen den Reihen gehört den
    # VBUS-Brücken: B8 nach Süden auf ein Via, unten nach Norden, vor der A-Reihe wieder hoch zur A8-R1-Leitung
    b8, a8, r1a = pp("J1", "B8"), pp("J1", "A8"), pp("R1", "1")
    v("KENNUNG", [a8, r1a], w=0.2)
    vs, vn = (b8[0], b8[1] + 0.95), (b8[0], a8[1] - 0.95)
    v("KENNUNG", [b8, vs], w=0.2)
    v("KENNUNG", [vs, vn], w=0.2, lage="B")
    v("KENNUNG", [vn, (a8[0], vn[1])], w=0.2)
    Ku.via_setzen(vs, "KENNUNG", VIA_D, VIA_BOHR)
    Ku.via_setzen(vn, "KENNUNG", VIA_D, VIA_BOHR)
    # GND-Pins des FPC: zwischen den Paaren kommt keine Fläche hin -> je ein Via nördlich (unter dem Gehäuse)
    for pin in ("1", "4", "7", "10", "13", "16", "19"):
        g = pp("J2", pin)
        v("GND", [g, (g[0], 5.7)], w=0.2)
        Ku.via_setzen((g[0], 5.7), "GND", VIA_D, VIA_BOHR)
    # Wärmepad des MAX96717: 3 × 3 Vias
    ep = pp("U1", "33")
    for dx_ in (-0.9, 0.0, 0.9):
        for dy_ in (-0.9, 0.0, 0.9):
            Ku.via_setzen((ep[0] + dx_, ep[1] + dy_), "GND", VIA_D, VIA_BOHR)
    # Sensor-Enable: MFP7 (Pin 31, Nordseite) -> FPC-Pin 17, südlich unter dem Lane-3-Via durch
    m31, f17 = pp("U1", "31"), pp("J2", "17")
    v("SENSOR_EN", [m31, (m31[0], 9.75), (f17[0] + 0.2, 9.75), (f17[0] + 0.2, 7.9), (f17[0], 7.7), f17], w=0.2)
    # CAP_VDD-Pufferkondensator C30 (10 µF) über L4 an den Pin-14-Stich
    c30 = pp("C30", "1")
    k_a, k_b = (p14[0], y0 + 0.71), (p14[0], y0 + 1.06)
    k_c, k_d = (c30[0] + 0.375, c30[1] - 0.8), None   # nach Osten versetzt: 0,75 mm Bohrabstand zum Taster-Via
    v("SER_CAPVDD", [k_a, k_b])
    Ku.via_setzen(k_b, "SER_CAPVDD", VIA_D, VIA_BOHR)
    v("SER_CAPVDD", [k_b, (k_c[0] - (k_b[1] - k_c[1]), k_b[1]), k_c], lage="B")
    Ku.via_setzen(k_c, "SER_CAPVDD", VIA_D, VIA_BOHR)
    v("SER_CAPVDD", [k_c, c30])
    # 1V2: C25 (Puffer östlich der 3V3-Kondensatoren) unter dem Kondensatorband hindurch zu C23 (wie E1, dort vom
    # Autorouter; in E2 stehen Q1/Q2 südlich des Bandes, der Umweg ist zu)
    c25a, c23a = pp("C25", "1"), pp("C23", "1")
    w1, w2 = (c25a[0], c25a[1] + 1.225), (c23a[0] + 0.07, c23a[1] - 0.65)
    v("1V2_KAM", [c25a, w1], w=0.4)
    v("1V2_KAM", [w1, (w2[0] + (w1[1] - w2[1]), w1[1]), w2], w=0.4, lage="B")
    v("1V2_KAM", [w2, c23a], w=0.4)
    Ku.via_setzen(w1, "1V2_KAM", VIA_D, VIA_BOHR)
    Ku.via_setzen(w2, "1V2_KAM", VIA_D, VIA_BOHR)
    # VIN_KAM: von C4 unten unter J3 hindurch nach Norden zu C5 (oben verbauen J3, R20/R21/C44 und L2 den Weg)
    c4a, c5a = pp("C4", "1"), pp("C5", "1")
    vs_, vn_ = (c4a[0] + 1.7, c4a[1]), (c5a[0], c5a[1] + 1.45)
    v("VIN_KAM", [c4a, vs_], w=0.5)
    v("VIN_KAM", [vs_, (vs_[0], vn_[1] + (vs_[0] - vn_[0])), vn_], w=0.5, lage="B")
    v("VIN_KAM", [vn_, c5a], w=0.5)
    Ku.via_setzen(vs_, "VIN_KAM", VIA_D, VIA_BOHR)
    Ku.via_setzen(vn_, "VIN_KAM", VIA_D, VIA_BOHR)
    for a_, b_ in (("A4", "B9"), ("A9", "B4")):
        pa, pb = pp("J1", a_), pp("J1", b_)
        v("VBUS", [pa, (pa[0], pa[1] + 0.82), (pb[0], pa[1] + 0.82 + pa[0] - pb[0]), pb], w=0.2)
    return wege


PAARE = [("GMSL", ("GMSL_SIO_P", "GMSL_A_P", "USBC_TX1_P"), ("GMSL_SIO_N", "GMSL_A_N", "USBC_TX1_N")),
         ("CSI CLK", ("CSI_CLK_P",), ("CSI_CLK_N",)), ("CSI D0", ("CSI_D0_P",), ("CSI_D0_N",)),
         ("CSI D1", ("CSI_D1_P",), ("CSI_D1_N",)), ("CSI D2", ("CSI_D2_P",), ("CSI_D2_N",)),
         ("CSI D3", ("CSI_D3_P",), ("CSI_D3_N",))]


FESTE_GND = {"R12", "R14", "R18", "R19", "C6", "C8", "C42", "U2", "U3", "C21", "R10", "C15", "R8", "C13",
             "C18", "R5", "R1", "C44", "C41", "C12"}     # dort fand die Nachbindung nach dem Routing keinen Platz (C41, C12: seit der Via-Regel 07.12.2026)


def gnd_vias_setzen(Ku, board, pads):
    """Feste GND-Vias neben den GND-Pads kleiner Bauteile (vor dem Freerouting, sonst bleibt kein Platz):
    Kandidaten auf Ringen um das Pad, das erste freie Via + Stich wird genommen."""
    import math
    import pcbnew
    ox, oy = L.URSPRUNG
    n, ohne = 0, []
    sperre = RB.PadSperre(board)         # auch nicht an kleine Pads des eigenen Netzes (C21.2-Via berührte C20.2)
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in FESTE_GND:
            continue
        for p in fp.Pads():
            if p.GetNetname() != "GND" or p.GetDrillSize().x > 0:
                continue
            c = p.GetPosition()
            m = (pcbnew.ToMM(c.x) - ox, pcbnew.ToMM(c.y) - oy)
            bb = p.GetBoundingBox()
            halb = max(pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())) / 2
            ok = False
            for r_ in (halb + 0.35, halb + 0.55, halb + 0.8, halb + 1.1):
                for k in range(16):
                    w = 2 * math.pi * k / 16
                    q = (round(m[0] + r_ * math.cos(w), 3), round(m[1] + r_ * math.sin(w), 3))
                    if not (0.8 < q[0] < L.BREITE - 0.8 and 0.8 < q[1] < L.HOEHE - 0.8):
                        continue
                    if sperre.trifft(pcbnew.VECTOR2I(pcbnew.FromMM(q[0] + ox), pcbnew.FromMM(q[1] + oy)), VIA_D / 2 + 0.1):
                        continue
                    if Ku.frei("via", (q, VIA_D / 2, VIA_BOHR), "GND", "F", pads) and \
                            Ku.frei("bahn", (m, q, 0.25), "GND", "F", pads):
                        Ku.zug([m, q], 0.25, "GND", "F")
                        Ku.via_setzen(q, "GND", VIA_D, VIA_BOHR)
                        ok = True
                        break
                if ok:
                    break
            if ok:
                n += 1
            else:
                ohne.append(f"{ref}.{p.GetNumber()}")
    if ohne:
        print("  GND-Pads ohne festes Via:", ", ".join(ohne))
    return n


def pruefen(Ku, pads):
    """Jedes feste Segment/Via gegen Pads fremder Netze und das übrige feste Kupfer (Netzklassen-Abstände)."""
    fehler = []
    seg, via = list(Ku.seg), list(Ku.via)
    for i, s in enumerate(seg):
        Ku.seg = seg[:i] + seg[i + 1:]
        if not Ku.frei("bahn", (s["a"], s["b"], s["w"]), s["netz"], s["lage"], pads):
            fehler.append(f"{s['netz']} {s['lage']} {s['a']}–{s['b']}")
    Ku.seg = seg
    for i, v in enumerate(via):
        Ku.via = via[:i] + via[i + 1:]
        if not Ku.frei("via", (v["p"], v["d"] / 2, v["bohr"]), v["netz"], "F", pads):
            fehler.append(f"Via {v['netz']} {v['p']}")
    Ku.via = via
    return fehler


def vorbereiten(netzliste):
    import pcbnew
    pfad = PROJ / f"{K.PROJEKT}.kicad_pcb"
    board, fps, netinfo, nets = L.platine_mit_bauteilen(netzliste, pfad)
    fehler = L.pruefe_platzierung(board, fps)
    if fehler:
        raise RuntimeError("Platzierung nicht sauber: " + "; ".join(fehler))
    ox, oy = L.URSPRUNG

    def pp(ref, pin):
        q = fps[ref].FindPadByNumber(pin).GetPosition()
        return (round(pcbnew.ToMM(q.x) - ox, 4), round(pcbnew.ToMM(q.y) - oy, 4))
    Ku = RB.Kupfer()
    wege = feste_paare(Ku, pp)
    fehler = pruefen(Ku, RB.pad_hindernisse(board))
    for f in fehler[:20]:
        print("  Abstand:", f)
    zeilen, schlecht = [], []
    for name, p_netze, n_netze in PAARE:
        lp = sum(wege[n][0] + wege[n][1] * RB.VIA_LAENGE for n in p_netze)
        ln = sum(wege[n][0] + wege[n][1] * RB.VIA_LAENGE for n in n_netze)
        zeilen.append(f"{name:8s} P {lp:6.2f} mm  N {ln:6.2f} mm  Δ {lp - ln:+.2f} mm")
        if abs(lp - ln) > (0.15 if name == "GMSL" else 0.3):
            schlecht.append(f"{name} {lp - ln:+.2f} mm")
    langs = {name: max(sum(wege[n][0] + wege[n][1] * RB.VIA_LAENGE for n in p) for p in (pn, nn))
             for name, pn, nn in PAARE if name.startswith("CSI")}
    zeilen.append(f"CSI-Versatz zum Takt höchstens {max(abs(v - langs['CSI CLK']) for v in langs.values()):.2f} mm")
    print("Paare:\n  " + "\n  ".join(zeilen))
    if fehler or schlecht:
        raise RuntimeError(f"Feste Paare: {len(fehler)} Abstandsfehler, Längen: {schlecht}")
    n_gnd = gnd_vias_setzen(Ku, board, RB.pad_hindernisse(board))
    print(f"{n_gnd} feste GND-Vias an kleinen Bauteilen.")
    Ku.setzen(board, netinfo)
    board.BuildConnectivity()
    n_teil = RB.fest_aufteilen(board)
    pcbnew.SaveBoard(str(pfad), board)
    print(f"{n_teil} feste Bahnen geteilt; {len(Ku.seg)} feste Segmente, {len(Ku.via)} feste Vias.")
    (PROJ / "zwischen").mkdir(exist_ok=True)
    dsn = PROJ / "zwischen" / f"{K.PROJEKT}.dsn"
    if not pcbnew.ExportSpecctraDSN(board, str(dsn)):
        raise RuntimeError("DSN-Export fehlgeschlagen")
    dsn_anpassen(dsn)
    print("Platine platziert, DSN exportiert.")


def dsn_anpassen(dsn):
    """GND nicht an Freerouting (Flächen + Vias), In1/In2 = GND-Ebenen, Freerouting nur auf L1/L4, Randstreifen
    gesperrt; Bereich der festen CSI-Paare auf L1 gesperrt."""
    import re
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
    W, H, b = L.BREITE, L.HOEHE, 0.35
    band = r(0, 0, W, b) + r(0, H - b, W, H) + r(0, 0, b, H) + r(W - b, 0, W, H)
    band += r(15.0, 7.5, 23.4, 10.1, "F.Cu")             # zwischen FPC und MAX: nur die festen Paare
    band += r(17.3, 18.9, 18.7, 21.5, "F.Cu")            # zwischen den GMSL-A-Leitungen
    band += r(13.9, 24.9, 21.5, 27.4, "F.Cu")            # Koaxknoten, 49,9-Ω-Abschluss, USB-Paar
    fx, fy = L.J4_XY
    band += r(fx - 3.8, fy - 11.0, fx + 3.8, fy, "F.Cu")  # unter dem FAKRA-Metallkörper nur die Koaxleitung
    jx, jy = L.J1_XY
    for hx in (-3.6, 3.6):                                 # NPTH-Zapfen der USB-C-Buchse (+0,45 mm)
        band += r(jx + hx - 0.8, jy - 4.36 - 0.8, jx + hx + 0.8, jy - 4.36 + 0.8)
    k = text.find("    (via ")
    text = text[:k] + band + text[k:]
    rahmen = " ".join(f"{(ox + x) * 1000:.1f} {-(oy + y) * 1000:.1f}" for x, y in ((0, 0), (W, 0), (W, H), (0, H)))
    k = text.find("    (boundary")
    text = text[:k] + f"    (plane GND (polygon In1.Cu 0  {rahmen}))\n    (plane GND (polygon In2.Cu 0  {rahmen}))\n" + text[k:]

    def klasse(m):
        return m.group(0).replace("(circuit\n", "(circuit\n        (use_layer F.Cu B.Cu)\n", 1)
    text = re.sub(r"\(class (\S+) .*?\(circuit\n", klasse, text, flags=re.S)
    Path(dsn).write_text(text, encoding="utf-8")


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
    for z in [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == "KOAX_AUSSPARUNG"]:
        board.Remove(z)
    fk = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J4").FindPadByNumber("1").GetBoundingBox()
    ox, oy = L.URSPRUNG
    x0, y0 = pcbnew.ToMM(fk.GetLeft()) - ox - 0.35, pcbnew.ToMM(fk.GetTop()) - oy - 0.35
    x1, y1 = pcbnew.ToMM(fk.GetRight()) - ox + 0.35, L.HOEHE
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
    alte = [z for z in board.Zones() if not z.GetIsRuleArea()]
    for z in alte:
        board.Remove(z)
    n_l = RB.leistungsflaechen(board)
    W, H = L.BREITE, L.HOEHE
    rahmen = ((0, 0), (W, 0), (W, H), (0, H))
    for lage in RB._lagen():
        _zone(board, "GND", lage, rahmen, 0, f"GND_{board.GetLayerName(lage)}", voll=True)
    ds = board.GetDesignSettings()
    ds.m_TentViasFront = True
    ds.m_TentViasBack = True
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    n_lv = RB.leistungs_vias(board, LEISTUNGS_VIA_NETZE, AUSGANG_GND_TEILE)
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
    y = 1.2
    while y < H - 0.8:                                    # Stitching-Raster 2 mm (kleine Platine, 6-Gbit/s-Paar)
        x = 1.2
        while x < W - 0.8:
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
            x += 2.0
        y += 2.0
    filler.Fill(board.Zones())
    n_pad = n_frag = 0
    for _ in range(3):
        n_neu = RB.gnd_pads_nachbinden(board)
        n_pad += n_neu
        if n_neu:
            filler.Fill(board.Zones())
        n_f = RB.gnd_fragmente_verbinden(board)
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
    print(f"{n_l} Leistungsflächen, {n_lv} Leistungs-Vias, {n_vias} Stitching-Vias, {n_pad} GND-Pad-Anbindungen, "
          f"{n_frag} Fragment-Vias, {n_lose} lose Stücke entfernt. Fertig: {len(spuren) - len(vias)} Segmente, {len(vias)} Vias.")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "vorbereiten":
        vorbereiten(sys.argv[2])
    elif cmd == "freerouting":
        jar, dsn, ses, umg, n = sys.argv[2:7]
        RB.freerouting_varianten(jar, dsn, ses, umg, int(n), parallel=min(int(n), 8))
    elif cmd == "fertigstellen":
        fertigstellen(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
