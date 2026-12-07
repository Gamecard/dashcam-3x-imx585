# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Eigene 3D-Modelle (VRML) der Kamera-Trägerplatine – erkennbare Nachbauten nach Datenblattmaßen, keine Quader-
Platzhalter und keine Herstellermodelle (Nutzerwunsch). Koordinaten wie im Footprint: mm, x rechts, y nach unten,
z nach oben ab Leiterplattenoberfläche. KiCad-VRML: 1 Einheit = 2,54 mm, y nach oben.

Grundformen: Quader, Zylinder (senkrecht oder liegend), Kugel/Ellipsoid (Linsenkuppeln)."""
import math

import basis as B

# Farben (r, g, b)
GOLD = (0.83, 0.69, 0.22)
SILBER = (0.58, 0.58, 0.62)
ZINN = (0.5, 0.5, 0.53)
SCHWARZ = (0.06, 0.06, 0.07)
DUNKEL = (0.18, 0.18, 0.2)
ELFENBEIN = (0.93, 0.9, 0.8)
BEIGE = (0.86, 0.8, 0.62)
WEISS = (0.88, 0.88, 0.86)
LEITERPLATTE = (0.05, 0.3, 0.12)
BRAUN = (0.45, 0.28, 0.1)
KLAR_ROT = (0.8, 0.55, 0.55)
GLAS = (0.85, 0.9, 0.95)


def _u(v):
    return v / 2.54


class Netzbau:
    """Sammelt Punkte und Flächen eines Flächennetzes; jede Fläche wird so gedreht, dass ihre Normale in die
    gewünschte Richtung zeigt (KiCad blendet Rückseiten aus)."""
    def __init__(self):
        self.p, self.f = [], []

    def pkt(self, x, y, z):
        self.p.append((x, y, z))
        return len(self.p) - 1

    def fl(self, idx, normal):
        a, b_, c = (self.p[i] for i in idx[:3])
        u = (b_[0] - a[0], b_[1] - a[1], b_[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
            idx = idx[::-1]
        self.f.append(tuple(idx))


class Modell:
    def __init__(self, name, titel):
        self.name, self.titel = name, titel
        self.teile = []

    def _shape(self, geom, farbe, tr, leucht=0.0):
        """leucht: Eigenleuchten als Anteil der Farbe – für Innenflächen, die sonst im Schatten schwarz zulaufen."""
        e = f"emissiveColor {farbe[0] * leucht:.3f} {farbe[1] * leucht:.3f} {farbe[2] * leucht:.3f} " if leucht else ""
        return (f"Shape {{ appearance Appearance {{ material Material {{ diffuseColor {farbe[0]} {farbe[1]} {farbe[2]} {e}"
                f"specularColor 0.25 0.25 0.25 shininess 0.35 transparency {tr} }} }} geometry {geom} }}")

    def quader(self, cx, cy, z0, sx, sy, sz, farbe, tr=0.0):
        self.teile.append(f"Transform {{ translation {_u(cx):.4f} {_u(-cy):.4f} {_u(z0 + sz / 2):.4f} children [ "
                          f"{self._shape(f'Box {{ size {_u(sx):.4f} {_u(sy):.4f} {_u(sz):.4f} }}', farbe, tr)} ] }}")

    # KiCad stellt aus VRML nur Box und IndexedFaceSet dar; Cylinder/Sphere/Cone werden stillschweigend weggelassen
    # (06.12.2026 an der Klinkenbuchse bemerkt). Runde Körper deshalb als Flächennetz.
    def netz(self, punkte, flaechen, farbe, tr=0.0, leucht=0.0):
        """Flächennetz in Modellkoordinaten (x, y, z in mm; y bereits gespiegelt wie bei quader)."""
        pkt = ", ".join(f"{_u(x):.4f} {_u(y):.4f} {_u(z):.4f}" for x, y, z in punkte)
        idx = ", ".join(", ".join(str(i) for i in f) + ", -1" for f in flaechen)
        self.teile.append(self._shape(f"IndexedFaceSet {{ solid FALSE ccw TRUE coord Coordinate {{ point [ {pkt} ] }} "
                                      f"coordIndex [ {idx} ] }}", farbe, tr, leucht))

    def _walze(self, m, achse, r, l, farbe, tr=0.0, n=28):
        """Zylinder mit Mittelpunkt m (Modellkoordinaten), Achse 0/1/2 = x/y/z, Radius r, Länge l."""
        def p(u, v, w):                                   # (u, v) in der Kreisebene, w entlang der Achse; zyklisch vertauscht
            k = [0.0, 0.0, 0.0]
            k[achse], k[(achse + 1) % 3], k[(achse + 2) % 3] = w, u, v
            return (m[0] + k[0], m[1] + k[1], m[2] + k[2])
        pts = [p(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), -l / 2) for i in range(n)]
        pts += [p(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), l / 2) for i in range(n)]
        pts += [p(0, 0, -l / 2), p(0, 0, l / 2)]
        fl = []
        for i in range(n):
            j = (i + 1) % n
            fl += [(i, j, n + j, n + i), (2 * n + 1, n + i, n + j), (2 * n, j, i)]
        self.netz(pts, fl, farbe, tr)

    def zylinder(self, cx, cy, z0, r, h, farbe, tr=0.0):
        """senkrechter Zylinder (Achse z)."""
        self._walze((cx, -cy, z0 + h / 2), 2, r, h, farbe, tr)

    def zylinder_x(self, cx, cy, zm, r, l, farbe, tr=0.0):
        """liegender Zylinder (Achse x), Mitte auf Höhe zm."""
        self._walze((cx, -cy, zm), 0, r, l, farbe, tr)

    def zylinder_y(self, cx, cy, zm, r, l, farbe, tr=0.0):
        """liegender Zylinder (Achse y), Mitte auf Höhe zm."""
        self._walze((cx, -cy, zm), 1, r, l, farbe, tr)

    def kuppel(self, cx, cy, z0, rx, ry, h, farbe, tr=0.0, n=24, ringe=6):
        """Halbellipsoid (Linse) ab Höhe z0."""
        pts = []
        for a in range(ringe):
            w = (math.pi / 2) * a / ringe
            for i in range(n):
                t = 2 * math.pi * i / n
                pts.append((cx + rx * math.cos(w) * math.cos(t), -cy + ry * math.cos(w) * math.sin(t), z0 + h * math.sin(w)))
        pts.append((cx, -cy, z0 + h))
        fl = []
        for a in range(ringe - 1):
            for i in range(n):
                j = (i + 1) % n
                fl.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
        for i in range(n):
            fl.append(((ringe - 1) * n + i, (ringe - 1) * n + (i + 1) % n, ringe * n))
        self.netz(pts, fl, farbe, tr)

    def kontakte(self, xs, cy, z0, sx, sy, sz, farbe=GOLD):
        for x in xs:
            self.quader(x, cy, z0, sx, sy, sz, farbe)

    def schreiben(self):
        d = B.PROJ / B.MODELL_DIR
        d.mkdir(exist_ok=True)
        text = ["#VRML V2.0 utf8", f"# {self.titel} – eigener Nachbau (Maße laut Datenblatt), Kamera-Träger"] + self.teile
        (d / f"{self.name}.wrl").write_text("\n".join(text) + "\n", encoding="utf-8")
        return f"${{KIPRJMOD}}/{B.MODELL_DIR}/{self.name}.wrl"


# =============================================================================
#  Radxa CM4 + 3 × DF40 (im Modul-Footprint, Pi-CM4-Koordinaten: Ursprung Loch, Modul x −3,5…36,5 / y −51,5…3,5)
# =============================================================================
def _df40(M, cx, cy, laengs_x):
    """Hirose DF40C-100DS-0.4V(51) Buchse: Körper 22,6 × 3,38 × 1,0 (elfenbein), Mittelschlitz, 2 × 50 Kontakte."""
    L, Bq, H = 22.6, 3.38, 1.0
    sx, sy = (L, Bq) if laengs_x else (Bq, L)
    M.quader(cx, cy, 0, sx, sy, H, ELFENBEIN)
    sx2, sy2 = (L - 1.6, 1.0) if laengs_x else (1.0, L - 1.6)
    M.quader(cx, cy, H - 0.05, sx2, sy2, 0.06, DUNKEL)                     # Steckschlitz
    for k in range(50):
        t = -9.8 + 0.4 * k
        for s in (-1, 1):
            if laengs_x:
                M.quader(cx + t, cy + s * 1.54, 0, 0.2, 0.7, 0.12, GOLD)
                M.quader(cx + t, cy + s * 0.62, H - 0.04, 0.16, 0.25, 0.05, GOLD)
            else:
                M.quader(cx + s * 1.54, cy + t, 0, 0.7, 0.2, 0.12, GOLD)
                M.quader(cx + s * 0.62, cy + t, H - 0.04, 0.25, 0.16, 0.05, GOLD)


def modul_radxa(j1_mitte_x):
    """Radxa CM4: Leiterplatte 55 × 40 × 1,0 auf 1,5 mm Stapelhöhe, Bestückung nach Radxa-Bestückungsplan V1.20
    (Oberseite, um 180° gedreht: J1-Kante unten). Lagen der Chips ± 0,5 mm abgelesen."""
    M = Modell("RadxaCM4_Modul", "Radxa CM4 (RK3576) mit 3 × DF40C-100DS")
    _df40(M, -0.46, -21.5, False)
    _df40(M, 33.46, -21.5, False)
    _df40(M, j1_mitte_x, 0.0, True)
    z = 1.5                       # Unterkante Modul-Leiterplatte
    d = 1.0
    x0, y0, x1, y1 = -3.5, -51.5, 36.5, 3.5
    M.quader((x0 + x1) / 2, (y0 + y1) / 2, z, 40.0, 55.0 - 2 * 3.0, d, LEITERPLATTE)
    M.quader((x0 + x1) / 2, (y0 + y1) / 2, z, 40.0 - 2 * 3.0, 55.0, d, LEITERPLATTE)
    for cx, cy in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)):
        M.zylinder(cx, cy, z, 3.0, d, LEITERPLATTE)                         # runde Ecken
    for hx, hy in ((0, 0), (33, 0), (0, -48), (33, -48)):
        M.zylinder(hx, hy, z - 0.01, 1.3, d + 0.03, (0.02, 0.02, 0.02))     # Befestigungslöcher (dunkel)
        M.zylinder(hx, hy, z + d, 2.1, 0.03, ZINN)                          # Lötring

    def bauteil(u0, u1, v0, v1, h, farbe):
        """Rechteck im Radxa-Bestückungsplan (u nach rechts, v nach unten, Ursprung linke obere Ecke, J1 oben)."""
        xa, xb = 36.5 - u1, 36.5 - u0
        ya, yb = 3.5 - v1, 3.5 - v0
        M.quader((xa + xb) / 2, (ya + yb) / 2, z + d, xb - xa, yb - ya, h, farbe)
        return (xa + xb) / 2, (ya + yb) / 2
    top = z + d
    cx, cy = bauteil(11.5, 28.6, 19.5, 35.6, 1.1, (0.12, 0.25, 0.15))    # RK3576 (FCBGA, Substrat)
    M.quader(cx, cy, top + 1.1, 12.0, 11.0, 0.35, SILBER)                  # Deckel/Die
    bauteil(7.6, 19.9, 1.3, 14.3, 1.0, SCHWARZ)                            # Speicher (LPDDR4X)
    bauteil(27.7, 34.7, 6.6, 13.6, 0.9, SCHWARZ)                           # PMIC RK806
    bauteil(3.8, 8.8, 17.5, 23.4, 0.9, SCHWARZ)                            # USB-Hub
    bauteil(11.5, 28.5, 41.5, 53.5, 0.25, ZINN)                            # WLAN-Modul Rahmen
    bauteil(12.5, 27.5, 42.5, 52.5, 1.6, SILBER)                           # Abschirmblech
    ax, ay = bauteil(0.1, 2.8, 7.1, 9.8, 0.4, ZINN)                        # Antennenbuchse (u.FL-artig)
    M.zylinder(ax, ay, top + 0.4, 0.95, 0.85, GOLD)
    M.zylinder(ax, ay, top + 0.4, 0.55, 0.9, ELFENBEIN)
    bx, by = bauteil(35.2, 37.8, 41.5, 44.0, 1.0, SILBER)                  # Maskrom-Taster auf dem Modul
    M.zylinder(bx, by, top + 1.0, 0.6, 0.4, SCHWARZ)
    bauteil(21.5, 22.8, 1.3, 4.1, 0.5, (0.2, 0.8, 0.3))                    # LED
    bauteil(17.9, 20.3, 16.3, 17.7, 0.7, SILBER)                           # Quarz Y1100
    bauteil(32.8, 34.2, 32.0, 34.6, 0.7, SILBER)                           # Quarz Y1300
    for u, v, w, h in ((24.0, 7.0, 1.6, 0.8), (22.7, 16.0, 1.6, 0.8), (31.0, 22.0, 1.2, 1.0), (34.0, 19.0, 2.0, 1.2),
                       (36.0, 12.0, 2.0, 1.2), (5.0, 29.0, 2.0, 1.2), (5.5, 34.0, 2.0, 1.2), (8.0, 37.0, 1.6, 0.8)):
        bauteil(u, u + w, v, v + h, 0.5, (0.55, 0.45, 0.3))               # einige Kondensatoren/Drosseln
    return M.schreiben()


# =============================================================================
#  Stecker
# =============================================================================
def fh35c():
    """Hirose FH35C-31S-0.3SHW(50): Körper 11,2 × 3,0, H 0,9, schwarze Klappe hinten (−y), Kontakte 0,3 mm."""
    M = Modell("FH35C-31S_echt", "Hirose FH35C-31S-0.3SHW(50) FPC-Buchse")
    M.quader(0, -0.1, 0, 10.4, 2.6, 0.75, BEIGE)                           # Gehäuse
    M.quader(0, 1.05, 0.55, 10.4, 0.4, 0.2, (0.6, 0.55, 0.45))             # Kabelmund (Einführseite +y)
    M.quader(0, -1.2, 0.2, 11.0, 1.1, 0.7, SCHWARZ)                        # Klappe (hinten)
    for x in (-5.2, 5.2):
        M.quader(x, 1.0, 0, 0.4, 1.2, 0.6, ZINN)                           # Haltebleche
    for k in range(16):
        M.quader(-4.5 + 0.6 * k, 1.45, 0, 0.18, 0.7, 0.1, GOLD)
    for k in range(15):
        M.quader(-4.2 + 0.6 * k, -1.55, 0, 0.18, 0.5, 0.1, GOLD)
    return M.schreiben()


def m2_buchse(key="M"):
    """M.2-Buchse H4,2 (XKB X1302WVS / TE 2199230): schwarzer Körper 22 × 6,8, Kartenschlitz auf ~4 mm Höhe zur +y-Seite,
    Codiersteg (Key M: Pins 59–66, Key E: Pins 24–31), Kontakte in zwei Reihen, Haltebleche."""
    frei = range(59, 67) if key == "M" else range(24, 32)
    M = Modell(f"M2_{key}Key_H4.2", f"M.2-Buchse Key {key}, H 4,2")
    M.quader(0, 0.1, 0, 21.8, 6.0, 4.7, SCHWARZ)
    M.quader(0, 2.6, 3.45, 20.0, 1.2, 0.85, (0.02, 0.02, 0.02))           # Kartenschlitz (dunkel, offen nach +y)
    xk = -9.25 + (frei[0] + frei[-1] - 2) / 2 * 0.25
    M.quader(xk, 2.4, 3.3, 1.2, 1.6, 1.1, SCHWARZ)                         # Codiersteg
    for n in [n for n in range(1, 76) if n not in frei]:
        x = -9.25 + (n - 1) * 0.25
        y = -3.77 if n % 2 else 3.77
        M.quader(x, y, 0, 0.22, 1.2, 0.12, GOLD)
    for x in (-10.35, 10.35):
        M.quader(x, -3.0, 0, 0.9, 2.4, 1.6, ZINN)
    return M.schreiben()


def usb_c():
    """USB-C-Buchse 16-pol. (HRO TYPE-C-31-M-12): Blechmantel 8,94 × 7,35 × 3,26 mit runden Seiten, Mund bei +y."""
    M = Modell("USB-C_16P_HRO", "USB-C-Buchse TYPE-C-31-M-12")
    h, w, t = 3.26, 8.94, 7.35
    r = h / 2
    M.quader(0, 0, 0, w - h, t, h, SILBER)
    for x in (-(w - h) / 2, (w - h) / 2):
        M.zylinder_y(x, 0, r, r, t, SILBER)                              # runde Schmalseiten der Hülse
    M.quader(0, 3.62, 0.45, w - 1.2, 0.12, h - 0.9, SCHWARZ)              # Mund
    M.quader(0, 2.6, 1.35, 6.6, 2.0, 0.55, SCHWARZ)                        # Zunge
    for x in (-4.32, 4.32):
        M.quader(x, -3.13, -0.8, 0.6, 1.2, 1.2, SILBER)
        M.quader(x, 1.05, -0.8, 0.6, 1.6, 1.2, SILBER)
    for x in (-3.25, -2.45, -1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75, 2.45, 3.25):
        M.quader(x, -4.0, 0, 0.25, 0.9, 0.12, GOLD)
    return M.schreiben()


def microsd():
    """microSD-Halter Molex 104031-0811: Blechdeckel 12 × 11,5 × 1,42, Einschub bei −y (Fab-Linie bis −9,75 = Karte)."""
    M = Modell("microSD_Molex_104031", "microSD-Halter Molex 104031-0811")
    M.quader(0, 0, 0, 12.0, 11.5, 0.35, SCHWARZ)                           # Kunststoffboden
    M.quader(0, 0.3, 1.1, 12.0, 11.0, 0.3, SILBER)                         # Deckel
    for x in (-5.85, 5.85):
        M.quader(x, 0, 0.3, 0.3, 11.0, 0.85, SILBER)                       # Seitenwände
    M.quader(0, -5.6, 0.35, 11.0, 0.15, 0.75, (0.02, 0.02, 0.02))          # Einschuböffnung
    for k in range(8):
        M.quader(-3.1 + 1.1 * k, -5.45, 0, 0.6, 0.9, 0.1, GOLD)
    for x, y in ((-5.57, -5.33), (-2.24, 5.38), (3.73, 5.38), (5.75, -5.10)):
        M.quader(x, y, 0, 1.0, 1.0, 0.25, SILBER)
    return M.schreiben()


def taster():
    """SMD-Taster TS-1187A (5,1 × 5,1, H 1,5): schwarzer Sockel, Blechrahmen mit 4 Beinen, runder Stößel."""
    M = Modell("Taster_TS-1187A", "SMD-Taster XKB TS-1187A")
    M.quader(0, 0, 0, 5.1, 5.1, 0.6, SCHWARZ)
    M.quader(0, 0, 0.6, 5.1, 5.1, 0.25, SILBER)
    M.zylinder(0, 0, 0.85, 1.6, 0.65, SCHWARZ)
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.quader(sx * 3.0, sy * 1.875, 0, 1.0, 0.7, 0.15, SILBER)
            M.quader(sx * 2.7, sy * 1.875, 0, 0.6, 0.7, 0.6, SILBER)
    return M.schreiben()


# =============================================================================
#  Halbleiter, Sensoren, Drosseln, Mechanik
# =============================================================================
def ir_led():
    """IR-LED 3030 (Yongyu GT-IRB3030S): weißer Körper 3 × 3 × 0,8, klare Kuppel Ø 2,4, Anode = breites Pad (x < 0)."""
    M = Modell("LED_IR_3030_echt", "IR-LED 3030 850 nm")
    M.quader(0, 0, 0, 3.0, 3.0, 0.8, WEISS)
    M.zylinder(0, 0, 0.79, 1.25, 0.03, (0.55, 0.4, 0.4))                   # Reflektor
    M.kuppel(0, 0, 0.8, 1.2, 1.2, 1.3, KLAR_ROT, 0.25)
    M.quader(-0.61, 0, 0, 1.43, 2.26, 0.05, ZINN)
    M.quader(1.06, 0, 0, 0.48, 2.26, 0.05, ZINN)
    M.quader(1.3, -1.3, 0.8, 0.35, 0.35, 0.02, (0.2, 0.6, 0.2))           # Kathodenmarke
    return M.schreiben()


def ltr308():
    """LTR-308ALS-01: 2 × 2 × 0,7, durchscheinend grünlicher Körper, dunkles Fenster in der Mitte."""
    M = Modell("LTR-308ALS_echt", "LITE-ON LTR-308ALS-01")
    M.quader(0, 0, 0, 2.0, 2.0, 0.7, (0.55, 0.65, 0.5), 0.2)
    M.quader(0, 0, 0.45, 0.6, 0.6, 0.26, SCHWARZ)
    M.quader(-0.85, 0.85, 0.69, 0.2, 0.2, 0.02, WEISS)                     # Pin-1-Ecke
    return M.schreiben()


def qfn_rpw():
    """TI RPW (VQFN-HR-10, 2 × 2 × 1,0): schwarz, Anschlussflächen sichtbar, Pin-1-Punkt."""
    M = Modell("RPW0010A_echt", "VQFN-HR-10 2 × 2 (TPS25947)")
    M.quader(0, 0, 0, 2.0, 2.0, 0.95, SCHWARZ)
    for y in (-0.7, -0.225, 0.225, 0.7):
        for x in (-0.95, 0.95):
            M.quader(x, y, 0, 0.12, 0.22, 0.2, ZINN)
    M.zylinder(-0.6, -0.6, 0.95, 0.12, 0.02, WEISS)
    return M.schreiben()


def lqfn_6x4():
    """LQFN-32 6 × 4 × 0,94 (LT8645S): schwarzer Vergusskörper auf Substrat, Anschlussflächen an den Kanten, Pin-1-Fase."""
    M = Modell("LQFN-32_6x4_echt", "LQFN-32 6 × 4 (LT8645S)")
    M.quader(0, 0, 0, 4.0, 6.0, 0.24, (0.2, 0.25, 0.15))
    M.quader(0, 0, 0.24, 4.0, 6.0, 0.70, SCHWARZ)
    for i in range(10):
        for x in (-1.85, 1.85):
            M.quader(x, -2.25 + 0.5 * i, 0, 0.32, 0.25, 0.05, ZINN)
    for i in range(6):
        for y in (-2.85, 2.85):
            M.quader(-1.25 + 0.5 * i, y, 0, 0.25, 0.32, 0.05, ZINN)
    M.zylinder(-1.4, -2.4, 0.94, 0.15, 0.02, WEISS)
    return M.schreiben()


def wqfn14():
    """WQFN-14 2,5 × 2,5 × 0,75 (FUSB302B): schwarz, je Seite 3 bzw. 4 Anschlussflächen an den Kanten, Pin-1-Punkt."""
    M = Modell("WQFN-14_2.5x2.5_echt", "WQFN-14 2,5 × 2,5 (FUSB302B)")
    M.quader(0, 0, 0, 2.5, 2.5, 0.75, SCHWARZ)
    for y in (-0.5, 0.0, 0.5):
        for x in (-1.2, 1.2):
            M.quader(x, y, 0, 0.12, 0.25, 0.2, ZINN)
    for x in (-0.75, -0.25, 0.25, 0.75):
        for y in (-1.2, 1.2):
            M.quader(x, y, 0, 0.25, 0.12, 0.2, ZINN)
    M.zylinder(-0.8, -0.8, 0.75, 0.12, 0.02, WEISS)
    return M.schreiben()


def qfn(name, titel, bx, by, h, nx, ny, raster, bein=0.25):
    """QFN/DFN allgemein: schwarzer Körper bx × by × h, nx Anschlussflächen je Nord-/Südkante, ny je West-/Ostkante,
    Pin-1-Punkt oben links."""
    M = Modell(name, titel)
    M.quader(0, 0, 0, bx, by, h, SCHWARZ)
    for i in range(nx):
        for y in (-by / 2 + 0.06, by / 2 - 0.06):
            M.quader((i - (nx - 1) / 2) * raster, y, 0, bein, 0.12, 0.2, ZINN)
    for i in range(ny):
        for x in (-bx / 2 + 0.06, bx / 2 - 0.06):
            M.quader(x, (i - (ny - 1) / 2) * raster, 0, 0.12, bein, 0.2, ZINN)
    r = min(bx, by) * 0.06
    M.zylinder(-bx / 2 + 2.5 * r, -by / 2 + 2.5 * r, h, r, 0.02, WEISS)
    return M.schreiben()


def gps_max():
    """u-blox MAX-M10S: Modul 9,7 × 10,1 × 2,5, grüne Trägerplatine 0,8 mit Halbloch-Kontakten, Abschirmblech."""
    M = Modell("ublox_MAX_echt", "u-blox MAX-M10S")
    M.quader(0, 0, 0, 9.7, 10.1, 0.8, LEITERPLATTE)
    M.quader(0, 0, 0.8, 9.3, 9.7, 1.7, SILBER)
    M.quader(0, 0, 2.5, 6.0, 4.0, 0.01, WEISS)                             # Aufkleber
    for i in range(9):
        for x in (-4.85, 4.85):
            M.quader(x, -4.4 + 1.1 * i, 0, 0.3, 0.7, 0.8, GOLD)
    return M.schreiben()


def klinke():
    """3,5-mm-Klinkenbuchse HRO PJ-327F-5A (liegend, SMD), Maße laut Datenblatt: Gehäuse 12,0 × 6,5 × 5,0 (x −6…6),
    davor Hülse Ø 5 × 2 (Öffnung zur −x-Seite, Achse 2,5 über der Platine), fünf Lötfahnen an den Pads, oben das
    Fenster mit der Kontaktfeder. Die Bohrung Ø 3,6 ist echt hohl (9 mm tief): Hülse als Rohr, Gehäusefront mit Loch."""
    M = Modell("Klinke_PJ-327F_echt", "Klinkenbuchse PJ-327F-5A 3,5 mm")
    koerper, huelse, dunkel = (0.13, 0.13, 0.14), (0.24, 0.24, 0.26), (0.02, 0.02, 0.025)
    ra, ri, zm, n = 2.5, 1.79, 2.5, 48
    xv, xf, xt = -8.0, -6.0, -1.0                      # Hülsenvorderkante, Gehäusefront, sichtbarer Grund der Bohrung
    w = [2 * math.pi * i / n for i in range(n)]

    def kreis(N, x, r):
        return [N.pkt(x, r * math.cos(t), zm + r * math.sin(t)) for t in w]

    def radial(N, ring_a, ring_b, aussen):
        for i in range(n):
            j = (i + 1) % n
            t = (w[i] + w[j if j else i] ) / 2 if j else (w[i] + 2 * math.pi) / 2
            d = (0.0, math.cos(t), math.sin(t)) if aussen else (0.0, -math.cos(t), -math.sin(t))
            N.fl([ring_a[i], ring_a[j], ring_b[j], ring_b[i]], d)

    # Hülse außen + Stirnring
    N = Netzbau()
    a_v, a_h = kreis(N, xv, ra), kreis(N, xf, ra)
    radial(N, a_v, a_h, True)
    i_v = kreis(N, xv, ri)
    for i in range(n):
        j = (i + 1) % n
        N.fl([i_v[i], i_v[j], a_v[j], a_v[i]], (-1, 0, 0))
    M.netz(N.p, N.f, huelse)
    # Bohrung innen: Wand grau mit etwas Eigenleuchten (sonst läuft das Loch im Schatten schwarz zu und wirkt
    # verschlossen), Grund dunkel, davor die Kontaktfedern
    N = Netzbau()
    b_v, b_h = kreis(N, xv, ri), kreis(N, xt, ri)
    radial(N, b_v, b_h, False)
    M.netz(N.p, N.f, (0.30, 0.30, 0.32), leucht=0.45)
    N = Netzbau()
    g = kreis(N, xt, ri)
    mitte = N.pkt(xt, 0.0, zm)
    for i in range(n):
        N.fl([mitte, g[i], g[(i + 1) % n]], (-1, 0, 0))
    M.netz(N.p, N.f, (0.05, 0.05, 0.06), leucht=0.3)
    for dz in (-1.45, 1.25):                                             # Kontaktfedern unten und oben in der Bohrung
        M.teile.append(f"Transform {{ translation {_u(-3.4):.4f} 0 {_u(zm + dz + 0.1):.4f} children [ "
                       f"{M._shape(f'Box {{ size {_u(3.6):.4f} {_u(0.9):.4f} {_u(0.2):.4f} }}', (0.75, 0.75, 0.78), 0.0, 0.5)} ] }}")
    # Gehäuse: fünf Seiten als Flächen, Front mit Loch (Radius der Hülse)
    N = Netzbau()
    hy, hz = 3.25, 5.0
    e = {k: N.pkt(x, y, z) for k, (x, y, z) in {
        "vlu": (xf, -hy, 0), "vru": (xf, hy, 0), "vlo": (xf, -hy, hz), "vro": (xf, hy, hz),
        "hlu": (6.0, -hy, 0), "hru": (6.0, hy, 0), "hlo": (6.0, -hy, hz), "hro": (6.0, hy, hz)}.items()}
    N.fl([e["vlo"], e["vro"], e["hro"], e["hlo"]], (0, 0, 1))
    N.fl([e["vlu"], e["vru"], e["hru"], e["hlu"]], (0, 0, -1))
    N.fl([e["vlu"], e["vlo"], e["hlo"], e["hlu"]], (0, -1, 0))
    N.fl([e["vru"], e["vro"], e["hro"], e["hru"]], (0, 1, 0))
    N.fl([e["hlu"], e["hru"], e["hro"], e["hlo"]], (1, 0, 0))
    loch = kreis(N, xf, ra)
    rand = []
    for t in w:                                         # Punkt auf dem Rechteckrand in Richtung t (vom Achsmittelpunkt)
        c, s_ = math.cos(t), math.sin(t)
        d = min(hy / abs(c) if abs(c) > 1e-9 else 1e9, (hz / 2) / abs(s_) if abs(s_) > 1e-9 else 1e9)
        rand.append(N.pkt(xf, d * c, zm + d * s_))
    for i in range(n):
        j = (i + 1) % n
        N.fl([loch[i], loch[j], rand[j], rand[i]], (-1, 0, 0))
    M.netz(N.p, N.f, koerper)
    for x, y in ((-4.0, -3.55), (-0.7, -3.55), (3.8, -3.55), (-4.0, 3.55), (1.5, 3.55)):   # Lötfahnen
        s_ = 1 if y > 0 else -1
        M.quader(x, s_ * 4.0, 0, 1.0, 1.5, 0.25, SILBER)
        M.quader(x, s_ * 3.3, 0, 1.0, 0.2, 1.6, SILBER)
    M.quader(-0.5, 0.6, 5.0, 6.0, 1.4, 0.05, dunkel)                     # Fenster oben
    M.quader(-0.5, 0.6, 5.0, 5.2, 0.6, 0.06, SILBER)                     # Kontaktfeder im Fenster
    M.quader(-3.6, -1.9, 5.0, 1.2, 1.2, 0.05, dunkel)                    # kleines Fenster vorn
    M.quader(4.9, 2.1, 5.0, 2.0, 2.0, 0.25, huelse)                      # Stufe hinten (Kennzeichenfeld)
    return M.schreiben()


def fakra():
    """FAKRA-Randbuchse Kinghelm KH-FAKRA-Z-CB (flach, Codierung Z = wasserblau), Maße laut Zeichnung 7.03A0.00089X.
    Footprint-Koordinaten: y = Abstand von der Platinenkante ins Platineninnere, Kante bei y = 0, Steckgesicht bei
    y −11,45 (13,85 vor dem ersten Zapfen bei y 2,4). Koaxachse 0,3 über der Platine; das Kunststoffgehäuse
    (8,6 × 7,4, gefaste Ecken) steht vor der Kante und reicht 3,45 unter die Platinenoberfläche. Metallkörper auf
    der Platine 7,6 × 11,37 × 3,6 (y −0,37 … 11,0), vier Zapfen Ø 1,35 × 2,05 bei x ±3,0 / y 2,4 und 9,4.
    Steckgesicht hohl: Bohrung Ø 6,4 mit Innengehäuse, Außenleiterrohr und Mittelstift."""
    M = Modell("FAKRA_KH-Z-CB_echt", "FAKRA-Randbuchse Kinghelm KH-FAKRA-Z-CB")
    blau, blau_d = (0.10, 0.48, 0.62), (0.07, 0.33, 0.43)
    zm, n = 0.3, 40
    yv, yfl, yk = -11.45, -2.01, -0.63              # Steckgesicht, Flanschvorderseite, Flanschrückseite
    hx, hz0, hz1, fa = 4.3, zm - 3.75, zm + 3.70, 0.7   # Gehäuse halbe Breite, Unter-/Oberkante, Fase
    rb, tb = 3.2, 6.0                               # Bohrung Radius / Tiefe
    w = [2 * math.pi * i / n for i in range(n)]

    def ring(N, y, r):
        return [N.pkt(r * math.cos(t), -y, zm + r * math.sin(t)) for t in w]

    def mantel(N, a, b, aussen):
        for i in range(n):
            j = (i + 1) % n
            t = (w[i] + (w[j] if j else 2 * math.pi)) / 2
            d = (math.cos(t), 0.0, math.sin(t)) if aussen else (-math.cos(t), 0.0, -math.sin(t))
            N.fl([a[i], a[j], b[j], b[i]], d)

    def scheibe(N, r_ring, y, normal_y, r_innen=None):
        """Kreisscheibe (oder Kreisring) bei y; normal_y = +1 zeigt nach hinten (in die Platine), −1 zum Steckgesicht."""
        a = ring(N, y, r_ring)
        if r_innen is None:
            m = N.pkt(0.0, -y, zm)
            for i in range(n):
                N.fl([m, a[i], a[(i + 1) % n]], (0, -normal_y, 0))
        else:
            b = ring(N, y, r_innen)
            for i in range(n):
                j = (i + 1) % n
                N.fl([a[i], a[j], b[j], b[i]], (0, -normal_y, 0))

    # Gehäuse: Achteckprisma (Rechteck mit Fasen) von der Flanschvorderseite bis zum Steckgesicht, Front mit Bohrung
    umriss = [(-hx + fa, hz0), (hx - fa, hz0), (hx, hz0 + fa), (hx, hz1 - fa), (hx - fa, hz1), (-hx + fa, hz1),
              (-hx, hz1 - fa), (-hx, hz0 + fa)]
    N = Netzbau()
    vo = [N.pkt(x, -yv, z) for x, z in umriss]
    hi = [N.pkt(x, -yfl, z) for x, z in umriss]
    for i in range(8):
        j = (i + 1) % 8
        mx, mz = (umriss[i][0] + umriss[j][0]) / 2, (umriss[i][1] + umriss[j][1]) / 2 - zm
        N.fl([vo[i], vo[j], hi[j], hi[i]], (mx, 0, mz))
    loch = ring(N, yv, rb)
    rand = []
    for t in w:                                     # Strahl von der Achse bis zum Achteck
        c, s_ = math.cos(t), math.sin(t)
        best = 1e9
        for i in range(8):
            (x1, z1), (x2, z2) = umriss[i], umriss[(i + 1) % 8]
            z1, z2 = z1 - zm, z2 - zm
            dx, dz = x2 - x1, z2 - z1
            det = c * (-dz) - s_ * (-dx)
            if abs(det) < 1e-12:
                continue
            tt = (x1 * (-dz) - z1 * (-dx)) / det
            u = (c * z1 - s_ * x1) / det
            if tt > 0 and -1e-9 <= u <= 1 + 1e-9:
                best = min(best, tt)
        rand.append(N.pkt(best * c, -yv, zm + best * s_))
    for i in range(n):
        j = (i + 1) % n
        N.fl([loch[i], loch[j], rand[j], rand[i]], (0, 1, 0))
    M.netz(N.p, N.f, blau)
    # Bohrung: Wand (innen, leicht leuchtend, sonst wirkt sie zu), Grund dunkler
    N = Netzbau()
    mantel(N, ring(N, yv, rb), ring(N, yv + tb, rb), False)
    M.netz(N.p, N.f, blau_d, leucht=0.35)
    N = Netzbau()
    scheibe(N, rb, yv + tb, -1)
    M.netz(N.p, N.f, (0.04, 0.16, 0.21), leucht=0.2)
    # vier Codierstege in der Bohrung (Z: ringsum gleich)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        M.teile.append(f"Transform {{ translation {_u(2.85 * math.cos(t)):.4f} {_u(-(yv + tb / 2 + 0.6)):.4f} "
                       f"{_u(zm + 2.85 * math.sin(t)):.4f} rotation 0 1 0 {-t:.4f} children [ "
                       f"{M._shape(f'Box {{ size {_u(0.7):.4f} {_u(tb - 1.2):.4f} {_u(0.9):.4f} }}', blau, 0.0)} ] }}")
    # Innengehäuse (Kunststoff) und Außenleiterrohr (Zinn) mit offener Mündung, darin Isolierscheibe und Mittelstift
    N = Netzbau()
    ri_a = ring(N, yv + tb, 2.2)
    ri_v = ring(N, yv + 2.6, 2.2)
    mantel(N, ri_v, ri_a, True)
    scheibe(N, 2.2, yv + 2.6, -1, 1.65)
    M.netz(N.p, N.f, blau)
    N = Netzbau()
    ra_h, ra_v = ring(N, yv + 2.6, 1.65), ring(N, yv + 1.2, 1.65)
    mantel(N, ra_v, ra_h, True)
    scheibe(N, 1.65, yv + 1.2, -1, 1.25)
    M.netz(N.p, N.f, SILBER)
    N = Netzbau()
    mantel(N, ring(N, yv + 1.2, 1.25), ring(N, yv + 3.4, 1.25), False)
    M.netz(N.p, N.f, (0.45, 0.45, 0.48), leucht=0.4)
    N = Netzbau()
    scheibe(N, 1.25, yv + 3.4, -1)
    M.netz(N.p, N.f, WEISS, leucht=0.25)
    M._walze((0.0, -(yv + 2.6), zm), 1, 0.3, 1.6, GOLD)
    # Flansch und Rastnase (2,0 breit) mit Rampe
    M.quader(0.0, (yfl + yk) / 2, hz0, 2 * 4.35, yk - yfl, hz1 - hz0, blau)
    M.quader(0.0, (-6.91 + yfl) / 2, hz1, 2.0, yfl + 6.91, 0.92, blau)
    N = Netzbau()
    prof = [(-6.91, hz1 + 0.92), (-4.93, zm + 6.25), (-3.89, zm + 6.25), (-3.89, hz1 + 0.92)]
    li = [N.pkt(-1.0, -y, z) for y, z in prof]
    re = [N.pkt(1.0, -y, z) for y, z in prof]
    N.fl(li, (-1, 0, 0))
    N.fl(re, (1, 0, 0))
    for i in range(4):
        j = (i + 1) % 4
        (y1, z1), (y2, z2) = prof[i], prof[j]
        N.fl([li[i], li[j], re[j], re[i]], (0, (z2 - z1), (y2 - y1)) if i < 3 else (0, 0, -1))
    M.netz(N.p, N.f, blau)
    # Metallkörper auf der Platine mit Deckelfuge, Lötfahnen, Zapfen
    M.quader(0.0, (yk + 0.26 + 11.0) / 2, 0.0, 7.6, 11.0 - (yk + 0.26), 3.6, ZINN)
    M.quader(0.0, (yk + 0.26 + 11.0) / 2, 3.6, 6.6, 10.2, 0.04, (0.42, 0.42, 0.45))
    for x in (-3.95, 3.95):
        M.quader(x, 5.45, 0.0, 0.5, 10.1, 0.35, ZINN)
    M.quader(0.0, 1.6, 0.0, 0.6, 2.6, 0.12, GOLD)
    for x in (-3.0, 3.0):
        for y in (2.4, 9.4):
            M._walze((x, -y, -1.025), 2, 0.675, 2.05, ZINN, n=20)
    return M.schreiben()


def microfit4():
    """Molex Micro-Fit 3.0 43650-0400, liegende Stiftwanne 4-pol. (Raster 3,0): Wanne 15,65 breit, Steckgesicht zur
    −y-Seite (y −8,92), offen mit vier Stiften; Rastrampe oben; hinten treten die Stifte aus und biegen bei y 0 nach unten
    in die Platine. Maße der Grundfläche wie Footprint (Molex SD-43650-003), Höhe ca. 6,3 mm plus Rampe."""
    M = Modell("MicroFit_43650-0400_echt", "Molex Micro-Fit 3.0 43650-0400")
    k, innen = (0.12, 0.12, 0.13), (0.035, 0.035, 0.04)
    x0, x1, yv, yh, h = -3.325, 12.325, -8.92, -1.6, 6.3      # yv = Steckgesicht, yh = Gehäuserückseite
    xm, b = (x0 + x1) / 2, x1 - x0
    wand, tr = 0.9, yh - 2.2                                   # Trennwand zwischen Steckraum und Stiftträger bei y = tr
    M.quader(xm, (tr + yh) / 2, 0, b, yh - tr, h, k)                               # Stiftträger hinten
    M.quader(xm, (yv + tr) / 2, 0, b, tr - yv, wand, k)                            # Boden der Wanne
    M.quader(xm, (yv + tr) / 2, h - wand, b, tr - yv, wand, k)                     # Decke
    for x in (x0 + wand / 2, x1 - wand / 2):
        M.quader(x, (yv + tr) / 2, 0, wand, tr - yv, h, k)                         # Seitenwände
    M.quader(xm, tr - 0.03, wand, b - 2 * wand, 0.06, h - 2 * wand, innen)         # Rückwand des Steckraums (dunkel)
    for x in (1.5, 4.5, 7.5):
        M.quader(x, (yv + tr) / 2 + 0.6, wand, 0.5, tr - yv - 1.2, 0.7, k)         # Führungsrippen am Boden
    zs = h / 2
    for i in range(4):
        x = 3.0 * i
        M.quader(x, (yv + 1.3 + tr) / 2, zs - 0.45, 0.9, tr - yv - 1.3, 0.9, ZINN)  # Stift im Steckraum
        M.quader(x, (yh + 0.35) / 2, zs - 0.35, 0.7, 0.35 - yh, 0.7, ZINN)         # Stift tritt hinten aus
        M.quader(x, 0.0, -1.0, 0.7, 0.7, zs + 1.35, ZINN)                          # Abwinklung nach unten in die Platine
    M.quader(xm, yv + 2.6, h, 4.0, 3.6, 0.45, k)                                   # Rastrampe (zweistufig)
    M.quader(xm, yv + 3.6, h + 0.45, 4.0, 1.6, 0.4, k)
    for x in (x0 + 1.6, x1 - 1.6):
        M.quader(x, yv + 1.0, h, 1.2, 2.0, 0.3, k)                                 # Kodierstege neben der Rampe
    return M.schreiben()


def mutter():
    """SMD-Einlötmutter M2 (SMTWEM225STR): Ø 4,35 × 2,5, Bohrung M2."""
    M = Modell("Mutter_M2_SMD_echt", "SMD-Mutter M2")
    M.zylinder(0, 0, 0, 2.175, 2.5, ZINN)
    M.zylinder(0, 0, 0.3, 1.0, 2.25, (0.15, 0.15, 0.16))                   # Gewindebohrung
    M.zylinder(0, 0, 2.5, 1.4, 0.02, SILBER)
    return M.schreiben()


def drossel_7030():
    """Gussdrossel 7,3 × 6,6 × 3,0 (Chilisin MHCI06030): dunkelgrauer Körper, Anschlusslaschen an den Stirnseiten."""
    M = Modell("Drossel_7030", "Speicherdrossel 7,3 × 6,6 × 3,0")
    M.quader(0, 0, 0, 7.0, 6.6, 3.0, (0.22, 0.22, 0.24))
    for x in (-3.55, 3.55):
        M.quader(x, 0, 0, 0.3, 3.0, 1.8, SILBER)
        M.quader(x * 0.85, 0, 0, 1.4, 3.0, 0.1, SILBER)
    return M.schreiben()


def drossel_0650():
    """Gussdrossel FAUKU GSM0650 7,5 × 6,6 × 5,0: dunkelgrauer Körper, Anschlusslaschen an den Stirnseiten bis unter den
    Boden (Datenblatt: Lasche 3,0 breit)."""
    M = Modell("Drossel_GSM0650", "Speicherdrossel 7,5 × 6,6 × 5,0 (GSM0650)")
    M.quader(0, 0, 0, 7.2, 6.6, 5.0, (0.22, 0.22, 0.24))
    for x in (-3.65, 3.65):
        M.quader(x, 0, 0, 0.2, 3.0, 2.2, SILBER)
        M.quader(x * 0.86, 0, 0, 1.6, 3.0, 0.1, SILBER)
    return M.schreiben()


def mikrofon():
    """MEMS-Mikrofon LGA 3,5 × 2,65 × 0,98: Leiterplatten-Boden mit Metallkappe."""
    M = Modell("Mikrofon_LGA_3.5x2.65", "MEMS-Mikrofon MSM261 (LGA)")
    M.quader(0, 0, 0, 2.65, 3.5, 0.3, LEITERPLATTE)
    M.quader(0, 0, 0.3, 2.5, 3.35, 0.68, SILBER)
    return M.schreiben()


def erzeuge_alle(j1_mitte_x):
    """Schreibt alle Modelle; gibt {Footprint-Name: (Pfad, Versatz, Drehung)} für den Austausch auf der Platine zurück."""
    return {
        "modul": modul_radxa(j1_mitte_x),
        "Hirose_FH35C-31S-0.3SHW_1x31-2MP_P0.30mm_Horizontal": (fh35c(), (0, 0, 0), (0, 0, 0)),
        "LED_IR_3030_GT-IRB3030S": (ir_led(), (0, 0, 0), (0, 0, 0)),
        "LITEON_LTR-308ALS_2x2mm_P0.65mm": (ltr308(), (0, 0, 0), (0, 0, 0)),
        "Mutter_SMD_M2_D4.35_H2.5": (mutter(), (0, 0, 0), (0, 0, 0)),
        "Texas_RPW0010A_VQFN-HR-10_2x2mm": (qfn_rpw(), (0, 0, 0), (0, 0, 0)),
        "TE_M.2_M_2x38-1MP_P0.5mm": (m2_buchse(), (0, 0, 0), (0, 0, 0)),
        "USB_C_Receptacle_HRO_TYPE-C-31-M-12": (usb_c(), (0, 0, 0), (0, 0, 0)),
        "microSD_HC_Molex_104031-0811": (microsd(), (0, 0, 0), (0, 0, 0)),
        "SW_Push_1P1T_XKB_TS-1187A": (taster(), (0, 0, 0), (0, 0, 0)),
        "L_Bourns_SRP7028A_7.3x6.6mm": (drossel_7030(), (0, 0, 0), (0, 0, 0)),
        "Knowles_LGA-5_3.5x2.65mm": (mikrofon(), (0, 0, 0), (0, 0, 0)),
        "WQFN-14-1EP_2.5x2.5mm_P0.5mm_EP1.45x1.45mm": (wqfn14(), (0, 0, 0), (0, 0, 0)),
        # allgemeine KiCad-Bibliotheksmodelle (kein Herstellermodell) für Footprints ohne eigenes Modell
        "HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.3x2.3mm":
            ("${KICAD10_3DMODEL_DIR}/Package_SO.3dshapes/HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm.step", (0, 0, 0), (0, 0, 0)),
        "Texas_DSG0008A_WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm":
            ("${KICAD10_3DMODEL_DIR}/Package_SON.3dshapes/WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step", (0, 0, 0), (0, 0, 0)),
        "L_Bourns-SRN6028":
            ("${KICAD10_3DMODEL_DIR}/Inductor_SMD.3dshapes/L_Bourns_SRN6045TA.step", (0, 0, 0), (0, 0, 0)),
    }
