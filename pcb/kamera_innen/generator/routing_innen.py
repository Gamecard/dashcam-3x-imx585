#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Innenraum-Kameraplatine mit Display-Anschluss: Routing (Entwurf 1, 07.12.2026)

  vorbereiten NETZLISTE          -> Platine aus der Platzierung, feste Leitungen, DSN für Freerouting
  freerouting JAR DSN SES UMG N  -> N Netzreihenfolgen, beste SES
  fertigstellen SES              -> SES einlesen, GND-Flächen, Leistungsflächen, Stitching, Nachbindung

Der Kern (CSI, GMSL, Koax, Versorgung am MAX96717) kommt unverändert aus routing_kamera.feste_paare(). Hier dazu:
  - Kennung (SBU) neu geführt: Via und Querleitung 1,4 mm weiter nördlich, damit vor A6/A7 Platz für die USB-Vias ist
  - USB 2.0 (D+ an A6/B6, D− an A7/B7): D− verbindet A7 und B7 oben im Spalt zwischen den Padreihen, D+ läuft von B6
    über die Unterseite unter der Buchse nach Norden zu A6. Von dort als Paar auf der Unterseite zum USBLC6 (U9),
    weiter nach Osten bis x ≈ 42,5, dort nach Norden und bei y ≈ 9 nach Osten zu den 0-Ω-Widerständen an IO19/IO20.
    Full Speed (12 Mbit/s): Längen und
    Impedanz sind unkritisch, das Paar ist trotzdem fest verlegt (0,28 mm, Mittenabstand 0,45–0,65 mm).
  - VBUS: feste Brücke B9–B4 über die Unterseite (der Spalt zwischen den Padreihen gehört jetzt D−)
  - ESD-Dioden: D14/D15 schräg an der TX1-Leitung (Pad 1 auf der Leitung, Pad 2 mit eigenem GND-Via), D16 unter dem
    Koax-Koppelkondensator (Pad 2 in die Masselasche der FAKRA-Buchse)
  - Display-Stecker J10: Leitungen gerade durch die ESD-Bausteine D10–D12 (Durchgangsführung), GND-Vias unter dem
    Steckergehäuse, SPI-Takt über D13 zum Reihenwiderstand
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera_innen as KI          # noqa: E402
import layout_innen as LI          # noqa: E402
import kamera as K                 # noqa: E402
import layout_kamera as L          # noqa: E402
import routing_basis as RB         # noqa: E402
import routing_kamera as R         # noqa: E402

PROJ = KI.PROJ
R.PROJ = PROJ
RB.URSPRUNG = L.URSPRUNG
RB.NETZKLASSEN = K.NETZKLASSEN
# Keine Zusatzflächen für die Netze des Bedienteils: Sie laufen über die halbe Platine, ihre Flächen zerschnitten im
# ersten Lauf die GND-Fläche (10 GND-Stellen unverbunden). Die Hauptströme tragen feste Leitungen (siehe unten).
R.AUSGANG_GND_TEILE |= {"U7", "U8", "C100", "C101", "C102", "C105", "C107", "C104"}
R.FESTE_GND |= {"D13", "C108", "C103", "C109", "C110", "R101", "U7", "U8", "C100", "C114", "R140", "C106", "R127",
                 "R139", "R102", "R144", "C104", "C101", "C102", "C105"}
W_USB = 0.28
VIA_D, VIA_BOHR = R.VIA_D, R.VIA_BOHR
_kern = R.feste_paare
_pad_hindernisse = RB.pad_hindernisse
SCHRAEG = ("D14", "D15")            # um 45° gedrehte Dioden: Pads als vier kleine Quadrate statt der großen Hülle


def pad_hindernisse(board):
    """Wie routing_basis.pad_hindernisse, aber die Pads schräg gesetzter Bauteile nicht als achsparallele Hülle
    (die reicht 0,19 mm über das Pad hinaus und meldet die Nachbarleitung des Paares fälschlich als zu nah)."""
    import math
    import pcbnew
    aus = _pad_hindernisse(board)
    ox, oy = RB.URSPRUNG
    for fp in board.GetFootprints():
        if fp.GetReference() not in SCHRAEG:
            continue
        w = math.radians(fp.GetOrientationDegrees())
        ax, ay = math.cos(w), -math.sin(w)               # Richtung Pad 1 -> Pad 2 (kurze Padseite); lange Seite quer dazu
        qx, qy = -ay, ax
        for p in fp.Pads():
            if not p.IsOnLayer(pcbnew.F_Cu):
                continue                                   # reine Pastenfenster
            bb = p.GetBoundingBox()
            r = (pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetTop()) - oy,
                 pcbnew.ToMM(bb.GetRight()) - ox, pcbnew.ToMM(bb.GetBottom()) - oy)
            netz = p.GetNetname()
            aus = [e for e in aus if not (e[2] == netz and all(abs(a - b) < 1e-6 for a, b in zip(e[0], r)))]
            cx, cy = pcbnew.ToMM(p.GetPosition().x) - ox, pcbnew.ToMM(p.GetPosition().y) - oy
            for k in (-0.21, -0.07, 0.07, 0.21):         # Halbseite 0,14: Ecke reicht 0,2 mm = halbe Padbreite
                mx, my = cx + k * qx, cy + k * qy
                aus.append(((mx - 0.14, my - 0.14, mx + 0.14, my + 0.14), {"F"}, netz))
    return aus


RB.pad_hindernisse = pad_hindernisse


def feste_paare(Ku, pp):
    wege = _kern(Ku, pp)

    def v(netz, pts, w=0.2, lage="F"):
        Ku.zug(pts, w, netz, lage)

    def via(netz, p):
        Ku.via_setzen(p, netz, VIA_D, VIA_BOHR)

    # ---------------- Kennung (SBU) neu: Querleitung auf der Höhe von R1 Pad 1 ----------------
    Ku.seg = [s for s in Ku.seg if s["netz"] != "KENNUNG"]
    Ku.via = [x for x in Ku.via if x["netz"] != "KENNUNG"]
    a8, b8, r1a = pp("J1", "A8"), pp("J1", "B8"), pp("R1", "1")
    ks, kn = (b8[0], b8[1] + 0.95), (b8[0], r1a[1])
    v("KENNUNG", [a8, r1a])
    v("KENNUNG", [b8, ks])
    v("KENNUNG", [ks, kn], lage="B")
    v("KENNUNG", [kn, r1a])
    via("KENNUNG", ks)
    via("KENNUNG", kn)
    # ---------------- USB 2.0 an der Buchse ----------------
    a6, a7, b6, b7 = pp("J1", "A6"), pp("J1", "A7"), pp("J1", "B6"), pp("J1", "B7")
    dm, dp = "USB_DM", "USB_DP"
    v(dm, [a7, (a7[0], a7[1] + 0.52), (b7[0], b7[1] - 0.43), b7])                 # D−: A7–B7 im Spalt
    vm1 = (a7[0], a7[1] - 1.38)
    v(dm, [a7, vm1])
    via(dm, vm1)
    sp = (b6[0], ks[1])
    v(dp, [b6, sp])
    via(dp, sp)
    vp1 = (a6[0] - 0.27, vm1[1])                                                   # 0,75 mm vom D−-Via (Bohrabstand)
    kn_p = (b6[0], a7[1] - 0.455)                                                  # Abzweig auf der Unterseite
    v(dp, [sp, kn_p, (vp1[0], kn_p[1] - (kn_p[0] - vp1[0])), vp1], lage="B")
    v(dp, [a6, (a6[0], a6[1] - 0.78), (vp1[0], a6[1] - 1.03), vp1])
    via(dp, vp1)
    # ---------------- Paar auf der Unterseite zum USBLC6 (U9) ----------------
    u1, u3, u4, u6 = pp("U9", "1"), pp("U9", "3"), pp("U9", "4"), pp("U9", "6")
    y_m, y_p = kn_p[1] - 0.45, kn_p[1]                                             # D− nördlich, D+ südlich
    xm, xp = 28.95, 28.3                                                           # Abstieg östlich der Buchse
    vm2, vp2 = (xm, u1[1]), (xp, u3[1])
    v(dm, [vm1, (vm1[0] + (y_m - vm1[1]), y_m), (xm - 0.45, y_m), (xm, y_m + 0.45), vm2], W_USB, "B")
    v(dp, [kn_p, (xp - 0.45, y_p), (xp, y_p + 0.45), vp2], W_USB, "B")
    via(dm, vm2)
    via(dp, vp2)
    v(dm, [vm2, u1], W_USB)
    v(dp, [vp2, u3], W_USB)
    u2 = pp("U9", "2")                                      # GND des USBLC6: eigenes Via direkt am Pin (kicad-happy ES-002)
    gu = (u2[0] - 1.16, u2[1])
    v("GND", [u2, gu], 0.3)
    via("GND", gu)
    # ---------------- vom USBLC6 zu R105/R106: Unterseite, x ≈ 42,5 nach Norden, dann y ≈ 9 nach Osten ----------------
    # Der Weg läuft an der Naht zwischen Kern und Verlängerung (dort kreuzen nur 5V_UI und die UART-Prüfpunkte) und
    # nördlich zwischen Display-Stecker und ESD-Bausteinen (dort liegen oben nur feste Stiche). Zwischen Bedienteil und
    # Modul bleibt die Unterseite frei. (Erster Versuch unter J11 und dem Modul hindurch: 37 Verbindungen unverlegt.)
    vm3, vp3 = (u6[0] + 1.26, u6[1]), (u4[0] + 1.26, u4[1])
    v(dm, [u6, vm3], W_USB)
    v(dp, [u4, vp3], W_USB)
    via(dm, vm3)
    via(dp, vp3)
    r5a, r5b, r6a, r6b = pp("R105", "1"), pp("R105", "2"), pp("R106", "1"), pp("R106", "2")
    e13, e14 = pp("U6", "13"), pp("U6", "14")
    ym_, yp_ = (u6[1] + u4[1]) / 2 - 0.225, (u6[1] + u4[1]) / 2 + 0.225
    xn_m, xn_p = 42.3, 42.75                                                       # Aufstieg: D− westlich, D+ östlich
    vm4, vp4 = (r5a[0], r5a[1] - 0.99), (r6a[0], r6a[1] - 0.99)
    yq_p, yq_m = vp4[1], vp4[1] - 0.65                                             # Querlauf: D+ südlich, D− nördlich
    dq = ym_ - vm3[1]
    v(dm, [vm3, (vm3[0] + dq, ym_), (xn_m - 0.45, ym_), (xn_m, ym_ - 0.45), (xn_m, yq_m + 0.45), (xn_m + 0.45, yq_m),
           (vm4[0] - 0.45, yq_m), (vm4[0], yq_m + 0.45), vm4], W_USB, "B")
    dq = vp3[1] - yp_
    v(dp, [vp3, (vp3[0] + dq, yp_), (xn_p - 0.45, yp_), (xn_p, yp_ - 0.45), (xn_p, yq_p + 0.45), (xn_p + 0.45, yq_p),
           vp4], W_USB, "B")
    via(dm, vm4)
    via(dp, vp4)
    v(dm, [vm4, r5a], W_USB)
    v(dp, [vp4, r6a], W_USB)
    v("ESP_USB_DM", [r5b, e13], W_USB)
    v("ESP_USB_DP", [r6b, e14], W_USB)
    # ---------------- VBUS-Brücke B9–B4 über die Unterseite ----------------
    b9, b4 = pp("J1", "B9"), pp("J1", "B4")
    q9, q4 = (b9[0], b9[1] + 1.92), (b4[0], b9[1] + 1.92)
    v("VBUS", [b9, q9], 0.25)
    v("VBUS", [q9, q4], 0.5, "B")
    v("VBUS", [q4, b4], 0.25)
    via("VBUS", q9)
    via("VBUS", q4)
    # ---------------- ESD-Dioden an TX1 (schräg) und am Koax ----------------
    w = 0.70710678
    for ref, netz, t, seite in (("D14", "USBC_TX1_P", 0.95, +1), ("D15", "USBC_TX1_N", 2.35, -1)):
        c1, c2 = pp(ref, "1"), pp(ref, "2")
        nx, ny = (-w, w) if seite > 0 else (w, -w)
        p0 = (round(c1[0] - 0.1 * nx, 4), round(c1[1] - 0.1 * ny, 4))            # Punkt auf der Leitung
        Ku.zug([p0, c1], R.W_PAAR, netz, "F")
        g = (round(c2[0] + 0.62 * nx, 3), round(c2[1] + 0.62 * ny, 3)) if seite > 0 else \
            (round(c2[0] + 0.2, 3), round(c2[1] - 0.75, 3))                       # D15: 0,75 mm Bohrabstand zum Kennungs-Via
        v("GND", [c2, g], 0.25)
        via("GND", g)
    c14b, d16a, d16b = pp("C14", "2"), pp("D16", "1"), pp("D16", "2")
    v("KOAX_SIG", [c14b, d16a])
    v("GND", [d16b, (d16b[0], d16b[1] + 0.75)], 0.3)                               # in die Masselasche von J4
    # ---------------- Display-Stecker J10 ----------------
    def pin(n):
        return pp("J10", str(n))
    for ref, erster in (("D10", 6), ("D11", 11), ("D12", 16)):
        for k, (pa, pb) in enumerate((("1", "10"), ("2", "9"), ("3", "8"), ("4", "7"), ("5", "6"))):
            j = pin(erster + k)
            a, b = pp(ref, pa), pp(ref, pb)
            if abs(a[0] - j[0]) > 0.01 or abs(b[0] - j[0]) > 0.01:
                raise RuntimeError(f"{ref}: Pad {pa}/{pb} liegt nicht unter J10 Pin {erster + k}")
            nord, sued = (a, b) if a[1] < b[1] else (b, a)
            netz = TI_J10[erster + k]
            v(netz, [j, nord, sued])
            if netz == "GND" and ref != "D11":
                g = (sued[0], sued[1] + 0.75)
                v("GND", [sued, g])
                via("GND", g)
    for n in (1, 5, 8, 13, 18, 22, 24):                                            # GND unter dem Steckergehäuse
        g = pin(n)
        v("GND", [g, (g[0], 5.7)])
        via("GND", (g[0], 5.7))
    v("GND", [pin(22), pin(23), pin(24)])
    j11g = pp("J11", "3")                                                          # GND-Stift von J11: eigenes Via
    v("GND", [j11g, (j11g[0], j11g[1] - 1.6)], 0.25)                               # (sonst bleibt dort eine GND-Insel)
    via("GND", (j11g[0], j11g[1] - 1.6))
    v("DISP_5V", [pin(2), pin(3)])
    d13, r110 = pp("D13", "1"), pp("R110", "2")
    v(TI_J10[21], [pin(21), d13, (d13[0], 12.6), (r110[0], 12.6 + (d13[0] - r110[0])), r110])
    # ---------------- Modul: Abblockung, EN und kurze Stiche an der Nordseite ----------------
    r104a, r104b = pp("R104", "1"), pp("R104", "2")
    v("3V3_UI", [pp("C108", "1"), r104a, pp("U6", "2")], 0.3)
    c107 = pp("C107", "1")
    v("3V3_UI", [c107, (c107[0] - (r104a[1] - c107[1]), r104a[1]), r104a], 0.4)
    v("ESP_EN", [pp("C109", "1"), r104b, pp("U6", "3")])
    c109, tp4 = pp("C109", "1"), pp("TP4", "1")
    xw = c109[0] - 0.725                                   # Gasse zwischen C109 und C111/R136 (je 0,2 mm Abstand)
    v("ESP_EN", [c109, (xw, c109[1]), (xw, tp4[1] + 0.8), (xw + 0.8, tp4[1]), tp4], 0.15)
    for ref, n in (("C110", "12"), ("C113", "6"), ("C112", "5"), ("C111", "4")):
        v(Ku_netz(pp, ref), [pp(ref, "1"), pp("U6", n)])
    # Fühlerspalten: GND-Via zwischen oberer Reihe (RT1, R136: GND Süd) und unterer Reihe (C112, C111: GND Nord),
    # Signal westlich an der Spalte vorbei nach unten zum Kondensator am Modulpin
    for unten, oben in (("C113", None), ("C112", "RT1"), ("C111", "R136")):
        g2 = pp(unten, "2")
        gv = (g2[0], g2[1] - 0.89)
        v("GND", [g2, gv])
        via("GND", gv)
        if oben:
            o1, o2, u1_ = pp(oben, "1"), pp(oben, "2"), pp(unten, "1")
            v("GND", [o2, gv])
            xs = o1[0] - 0.635
            v(Ku_netz(pp, unten), [o1, (xs, o1[1] + 0.635), (xs, u1_[1] - 0.635), u1_], 0.15)
    v("NTC", [pp("R137", "2"), pp("RT1", "1")])
    q23, r137 = pp("Q23", "1"), pp("R137", "1")
    v("3V3_UI", [q23, (q23[0], r137[1] - 0.3), r137])
    r124, r125 = pp("R124", "1"), pp("R125", "1")
    v("ESP_TP_SDA", [pp("R124", "2"), pp("U6", "11")])
    v("ESP_TP_SCL", [pp("R125", "2"), pp("U6", "10")])
    # ---------------- 5V_UI: Schiene der Reihe A, unter U7 hindurch zu EN, C103 und U8 ----------------
    fb, c105, c100, u7_4, u7_1 = pp("FB10", "2"), pp("C105", "1"), pp("C100", "1"), pp("U7", "4"), pp("U7", "1")
    c103, u8_5 = pp("C103", "1"), pp("U8", "5")
    xu, yk = (u7_4[0] + u7_1[0]) / 2, c103[1] - 0.84
    v("5V_UI", [fb, c105, c100, u7_4, (u7_4[0], u7_4[1] - 0.7), (xu, u7_4[1] - 0.7)], 0.5)
    v("5V_UI", [(xu, u7_4[1] - 0.7), (xu, yk), (c103[0], yk), c103, (u8_5[0] + 0.26, c103[1]), u8_5], 0.3)
    v("5V_UI", [u7_1, (u7_1[0], yk - (u7_1[0] - c103[0])), (c103[0], yk)], 0.3)
    # Lüfterschalter: Via unter der Schiene, Unterseite nach Süden, oben Q11 Source – R143
    v5 = (xu, u7_4[1] - 0.7)
    via("5V_UI", v5)
    q11s, r143 = pp("Q11", "2"), pp("R143", "1")
    yl = q11s[1] + 0.55
    vf = (q11s[0] + 1.64, yl)
    v("5V_UI", [q11s, (q11s[0] + 0.55, yl), vf, (r143[0] - (yl - r143[1]), yl), r143], 0.4)
    via("5V_UI", vf)
    v("5V_UI", [v5, (v5[0] - 0.6, v5[1] + 0.6), (v5[0] - 0.6, vf[1] - (v5[0] - 0.6 - vf[0])), vf], 0.4, "B")
    # LEDs (zusammen 12 mA): oben an der Naht nach Norden, an der Nordkante nach Osten, Stich zu jeder LED-Anode
    xl, yn = 41.75, 0.62
    led_a = [pp(f"D{20 + i}", "2") for i in range(3)]
    v("5V_UI", [fb, (xl, fb[1] - (xl - fb[0])), (xl, yn + 0.45), (xl + 0.45, yn), (led_a[0][0], yn), (led_a[1][0], yn),
                (led_a[2][0], yn)], 0.3)
    for i in range(3):
        sig = ("LED_R", "LED_G", "LED_B")[i]
        led_k, r1, r2, qd = pp(f"D{20 + i}", "1"), pp(f"R{130 + i}", "1"), pp(f"R{130 + i}", "2"), pp(f"Q{20 + i}", "3")
        v("5V_UI", [led_a[i], (led_a[i][0], yn)], 0.3)
        v(f"{sig}_K", [led_k, r1])
        v(f"{sig}_D", [r2, (r2[0], r2[1] + 0.5), (qd[0] + 0.15, qd[1] - 0.6), qd])
    # ---------------- 3V3_UI: Wandlerausgang, unter dem Modul zum 3V3-Pin, Abzweig zu den I2C-Pull-ups ----------------
    l10, c101, c102, fb11 = pp("L10", "2"), pp("C101", "1"), pp("C102", "1"), pp("FB11", "1")
    v3 = (fb11[0] + 1.0, fb11[1])
    v("3V3_UI", [l10, (l10[0] + (c101[1] - l10[1]), c101[1]), c101, c102, fb11, v3], 0.5)
    via("3V3_UI", v3)
    p2 = pp("U6", "2")
    v3b = (p2[0], p2[1] + 1.85)
    xp = (r124[0] + r125[0]) / 2
    ys = 17.37                                              # nördlich an den Wärme-Vias unter dem Modul vorbei (y ≥ 18,3)
    xa = 64.0
    yz = v3[1] - (xp - xa)                                  # Abzweigpunkt zu den Pull-ups auf der Schräge
    v("3V3_UI", [v3, (xa, v3[1]), (xp, yz), (xa + v3[1] - ys, ys), (p2[0] - (ys - v3b[1]), ys), v3b], 0.5, "B")
    via("3V3_UI", v3b)
    v("3V3_UI", [v3b, p2], 0.4)
    vp = (xp, r124[1] - 0.84)
    v("3V3_UI", [r124, (xp, r124[1]), r125], 0.3)
    v("3V3_UI", [(xp, r124[1]), vp], 0.3)
    via("3V3_UI", vp)
    v("3V3_UI", [(xp, yz), vp], 0.3, "B")
    # ---------------- Kern: VIN_KAM von C4 gerade zur Koax-Diode D2 (fand im ersten Lauf keinen Weg) ----------------
    c4, d2 = pp("C4", "1"), pp("D2", "1")
    v("VIN_KAM", [c4, (c4[0], d2[1] - (c4[0] - d2[0])), d2], 0.5)
    return wege


import teile_innen as TI           # noqa: E402
TI_J10 = TI.J10_BELEGUNG
_NETZ_VON = {"C110": "ESP_ID", "C113": "MESS_5V", "C112": "NTC", "C111": "LICHT"}


def Ku_netz(pp, ref):
    return _NETZ_VON[ref]


R.feste_paare = feste_paare
_dsn = R.dsn_anpassen


def dsn_anpassen(dsn):
    """Zusätzliche Sperren für Freerouting: Antennenstreifen (alle Lagen), der Raum vor A6/A7 mit den USB-Vias und
    das Feld der Display-Stiche (jeweils L1; dort liegen nur feste Leitungen)."""
    _dsn(dsn)
    text = Path(dsn).read_text(encoding="utf-8")
    ox, oy = L.URSPRUNG

    def r(x0, y0, x1, y1, lage="signal"):
        return (f'    (keepout "" (rect {lage} {(ox + x0) * 1000:.1f} {-(oy + y1) * 1000:.1f} '
                f'{(ox + x1) * 1000:.1f} {-(oy + y0) * 1000:.1f}))\n')
    band = r(LI.ANTENNE_X, 0, L.BREITE, L.HOEHE, "F.Cu") + r(LI.ANTENNE_X, 0, L.BREITE, L.HOEHE, "B.Cu")
    band += r(21.55, 25.15, 24.1, 27.5, "F.Cu")
    band += r(48.3, 7.55, 56.6, 8.45, "F.Cu")
    k = text.find("    (via ")
    text = text[:k] + band + text[k:]
    # Leistungsklasse im DSN mit 0,3 mm (wie auf der Hauptplatine): Mit 0,4 mm und ohne Einschnüren verlegte Freerouting
    # 3V3_KAM und VBUS gar nicht mehr (07.12.2026: 19–25 Verbindungen offen, mit 0,3 mm noch 1).
    assert text.count("(width 400)") == 1
    text = text.replace("(width 400)", "(width 300)")
    Path(dsn).write_text(text, encoding="utf-8")


R.dsn_anpassen = dsn_anpassen


def antennenzone(board):
    """Eigene Sperrfläche für alle Kupferlagen im Antennenstreifen (keine Füllung, keine Bahnen, keine Vias)."""
    import pcbnew
    for z in [z for z in board.Zones() if z.GetIsRuleArea() and z.GetZoneName() == "ANTENNE"]:
        board.Remove(z)
    ra = pcbnew.ZONE(board)
    ra.SetIsRuleArea(True)
    ra.SetZoneName("ANTENNE")
    ls = pcbnew.LSET()
    for ly in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        ls.AddLayer(ly)
    ra.SetLayerSet(ls)
    ra.SetDoNotAllowZoneFills(True)
    ra.SetDoNotAllowTracks(True)
    ra.SetDoNotAllowVias(True)
    ra.SetDoNotAllowPads(False)
    ra.SetDoNotAllowFootprints(False)
    ol = ra.Outline()
    ol.NewOutline()
    for x, y in ((LI.ANTENNE_X, 0), (L.BREITE, 0), (L.BREITE, L.HOEHE), (LI.ANTENNE_X, L.HOEHE)):
        q = L._V(x, y)
        ol.Append(q.x, q.y)
    board.Add(ra)


def fertigstellen(ses):
    import pcbnew
    pfad = PROJ / f"{K.PROJEKT}.kicad_pcb"
    board = pcbnew.LoadBoard(str(pfad))
    antennenzone(board)
    pcbnew.SaveBoard(str(pfad), board)
    R.fertigstellen(ses)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "vorbereiten":
        R.vorbereiten(sys.argv[2])
    elif cmd == "freerouting":
        jar, dsn, ses, umg, n = sys.argv[2:7]
        RB.freerouting_varianten(jar, dsn, ses, umg, int(n), parallel=min(int(n), 4))
    elif cmd == "fertigstellen":
        fertigstellen(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
