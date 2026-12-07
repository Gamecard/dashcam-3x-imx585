#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Kamera-Adapterplatine: Layout (Entwurf 2, 06.12.2026)

  platzierung NETZLISTE   -> Platine mit Umriss, Bohrungen und platzierten Bauteilen (ohne Leitungen) + Prüfung
  bild PNG                -> Platzierungsbild (Courtyards, Luftlinien) der zuletzt erzeugten Platine

Koordinaten: Draufsicht auf die Bestückungsseite, x nach rechts, y nach unten, Ursprung linke obere Platinenecke.
Alle Bauteile oben. Nordkante: FPC-Buchse (Kabel zum IMX585-Modul), darunter der MAX96717. Südkante: links die
FAKRA-Koaxbuchse, daneben die USB-C-Buchse; dazwischen der Umschalter HD3SS3212 (Kabelwahl automatisch).
Westen: Sensor-Peripherie, Quarz, Taster/LED-Buchse, Koax-Speisefilter (PoC). Osten: Stromweiche USB-C/Koax,
3,3-V-Wandler (bis 30 V Eingang), 1,2-V-Wandler.
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / "hauptplatine" / "generator"))

import basis as B   # noqa: E402
import kamera as K  # noqa: E402

PROJ = K.PROJ
URSPRUNG = (50.0, 50.0)
BREITE, HOEHE = 42.0, 38.0
ECKENRADIUS = 1.5
BEFESTIGUNG = [(2.6, 2.6), (39.4, 2.6), (2.6, 35.4), (39.4, 35.4)]     # M2 (Gehäuse/Abstandsbolzen)
PASSERMARKEN = []                                                       # kleine Platine: JLC-Nutzen-Rand reicht

U1_XY = (18.0, 13.0)          # MAX96717
J2_XY = (17.0, 5.0)           # FPC, Drehung 180° (Kabel nach Norden)
U5_XY = (17.0, 23.2)          # HD3SS3212, Drehung 270°: A (zum MAX) nördlich, B (USB-C) und C (Koax) südlich
J1_XY = (23.0, 33.0)          # USB-C, Öffnung nach Süden (Front 0,2 mm über der Kante)
J4_XY = (12.5, HOEHE)         # FAKRA, Drehung 180°: Buchsenöffnung nach Süden, Platinenkante genau an der Footprint-Linie


def positionen():
    P = {}
    P["U1"] = (*U1_XY, 0)
    P["J2"] = (*J2_XY, 180)
    P["J1"] = (*J1_XY, 0)
    P["J4"] = (*J4_XY, 180)
    P["U5"] = (*U5_XY, 270)
    # GMSL-Koppel-C zwischen SIOP/SION (Pins 12/13) und dem Umschalter (Pad 2 nördlich zum MAX)
    P["C1"] = (17.15, 18.15, 90)
    P["C2"] = (18.85, 18.15, 90)
    # Entkopplung an der Unterseite des MAX (Pins 11 VDD18, 14 CAP_VDD, 15 VDD, 16 VDDIO)
    P["C20"] = (16.05, 18.15, 270)           # VDD18 10 nF
    P["C21"] = (15.0, 18.15, 270)            # VDD18 100 nF
    P["R10"] = (13.95, 18.15, 90)            # XRES
    P["C29"] = (19.95, 18.15, 270)           # CAP_VDD 100 nF
    P["C23"] = (21.0, 18.15, 270)            # VDD 10 nF
    P["C24"] = (22.05, 18.15, 270)           # VDD 100 nF
    P["C26"] = (23.1, 18.15, 270)            # VDDIO 10 nF
    P["C27"] = (24.15, 18.15, 270)           # VDDIO 100 nF
    P["C30"] = (22.7, 15.6, 0)             # CAP_VDD 10 µF
    P["C25"] = (25.5, 16.1, 90)              # VDD 10 µF
    P["C28"] = (27.0, 16.1, 90)              # VDDIO 10 µF
    # Umschalter: Vorspannwiderstände direkt in der A-Leitung (Pad 1 auf der Leitung), VCC-Kondensator und
    # SEL-Pull-up im Kanal westlich; Koax-Koppel-C und 49,9-Ω-Abschluss südlich, PoC-Drossel 560 nH an der Koaxleitung
    P["R23"] = (16.67, 19.75, 180)
    P["R24"] = (19.33, 19.75, 0)
    P["C15"] = (14.8, 20.75, 180)
    P["R25"] = (12.9, 21.35, 0)
    P["C14"] = (15.2, 25.75, 0)
    P["R8"] = (17.23, 25.75, 0)
    P["L3"] = (13.3, 25.75, 180)
    # Koax-Speisefilter (Westen): 22 µH ∥ 5,1 k, Abblockung
    P["L4"] = (10.7, 24.2, 90)
    P["R3"] = (8.6, 24.2, 90)
    P["C13"] = (12.85, 23.0, 270)
    P["C12"] = (10.0, 20.9, 180)
    # links: Straps, PWDNB, Sensor-I2C/Enable, Quarz, LDO 1,8 V
    # Spalten 0,5 mm westlich von E1: zwischen den Strap-Pads (bzw. ihren GND-Vias) und den U1-Westpins bleibt ein
    # Kanal für die Ausgänge von SDA/SCL/CFG (E2: 1. Lauf blieb dort hängen)
    for i, ref in enumerate(("R15", "C42", "R11", "R12", "R13", "R14")):
        P[ref] = (12.9, 9.0 + i * 1.08, 0)
    for i, ref in enumerate(("R16", "R17", "R18", "R19")):
        P[ref] = (10.1, 9.0 + i * 1.2, 0)
    P["C43"] = (8.1, 10.0, 90)
    P["U4"] = (5.4, 11.0, 90)
    P["C11"] = (2.4, 11.0, 90)
    P["C22"] = (6.8, 15.3, 90)             # VDD18 10 µF
    P["Y1"] = (11.1, 16.8, 180)
    P["C40"] = (12.4, 19.2, 0)
    P["C41"] = (9.9, 19.2, 0)
    # Ostrand: Taster/LED-Buchse (Öffnung nach Osten); Taster (MFP3, Pin 17) und LED (MFP4, Pin 18) liegen an der U1-Ostseite.
    # Darunter die Taster-Beschaltung, TASTER als Reihe auf y 20,2 (R21.2, R20.2, C44.1)
    P["J3"] = (38.6, 14.7, 90)
    P["R21"] = (36.5, 19.7, 270)           # Schutz-R, Pad 1 (TASTER_EXT) nach Norden zur Buchse
    P["R20"] = (38.0, 19.7, 270)
    P["C44"] = (39.5, 19.7, 90)
    P["R22"] = (24.4, 14.1, 0)
    # Umschalt-Transistoren in der freien Mitte unter dem Kondensatorband (nah an SEL/CFG1 und an R26/R27)
    P["Q1"] = (22.4, 21.2, 0)              # SEL auf low bei 5 V an USB-C
    P["Q2"] = (26.7, 20.6, 0)              # CFG1-Unterteil bei 5 V an USB-C
    # Kennung an der USB-C-Buchse
    P["R1"] = (23.75, 26.0, 90)
    # Osten unten: Stromweiche (VBUS: TVS, Ferrit, P-MOSFET; Koax: Si-Diode), Teiler der USB-C-Erkennung
    P["D1"] = (26.8, 24.6, 90)
    P["FB1"] = (30.1, 25.6, 0)
    P["C3"] = (32.4, 25.6, 90)
    P["Q3"] = (35.2, 25.6, 180)
    P["C4"] = (38.6, 25.6, 90)
    P["R2"] = (35.9, 27.95, 0)
    P["D2"] = (35.2, 30.4, 180)
    P["R26"] = (29.4, 28.5, 90)
    P["R27"] = (30.6, 28.5, 90)
    # Osten oben: 3,3-V-Wandler TPS62933 (VIN/GND östlich, SW/BST/SS/FB westlich), Drossel nach Westen
    P["U2"] = (33.0, 9.5, 180)
    P["C16"] = (35.15, 9.0, 90)
    P["C5"] = (37.0, 9.0, 90)
    P["C17"] = (31.1, 8.6, 90)
    P["C18"] = (31.1, 10.5, 270)
    P["L1"] = (28.5, 8.0, 180)
    P["R4"] = (32.6, 12.0, 180)
    P["R5"] = (32.6, 13.0, 0)
    P["C6"] = (27.6, 11.0, 0)
    P["C7"] = (27.6, 5.6, 0)
    # Mitte rechts: 1,2-V-Wandler aus 3V3_KAM
    P["U3"] = (29.9, 16.9, 0)
    P["C8"] = (30.3, 14.4, 0)
    P["R6"] = (34.6, 14.3, 90)
    P["R7"] = (33.6, 15.9, 0)
    P["L2"] = (33.8, 18.4, 90)             # 0,4 mm westlich: Platz für J3
    P["C9"] = (36.4, 22.3, 90)
    P["C10"] = (34.8, 22.3, 90)
    for i, (x, y) in enumerate(BEFESTIGUNG):
        P[f"H{i + 1}"] = (x, y, 0)
    return P


# =============================================================================
#  Platine anlegen
# =============================================================================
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
    W, H = BREITE, HOEHE
    for a, b in (((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))):
        linie(board, a, b, E)
    for (cx, cy), start in (((r, r), (0, r)), ((W - r, r), (W - r, 0)), ((W - r, H - r), (W, H - r)), ((r, H - r), (r, H))):
        bogen(board, (cx, cy), start, 90, E)


# KiCad liefert zu diesen Bibliotheks-Footprints kein eigenes 3D-Modell (Datei fehlt in Package_DFN_QFN.3dshapes) ->
# baugleiches Gehäuse mit anderem Wärmepad; von außen nicht zu unterscheiden (07.12.2026)
MODELL_ERSATZ = {
    "QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm":
        "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm.step",
}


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
        if name in MODELL_ERSATZ:
            for i in range(len(fp.Models())):
                fp.Models()[i].m_Filename = MODELL_ERSATZ[name]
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
    beschriften(board, fps)
    board.SynchronizeNetsAndNetClasses(True)
    return board, fps, netinfo, nets


BESCHRIFTUNG = [("J1", "USB-C"), ("J2", "SENSOR"), ("J4", "KOAX", (7.45, 30.5, 90)), ("J3", "T/LED", (40.3, 22.3, 90))]
KENNUNG = ("DASHCAM KAMERA E2 12/2026\nKABEL: USB-C ODER KOAX\nUMSCHALTUNG AUTOMATISCH", (23.0, 21.0))


def beschriften(board, fps):
    """Referenzen/Werte auf F.Fab; Beschriftung auf F.SilkS an einer freien Stelle neben dem Bauteil."""
    import pcbnew
    from pcbnew import FromMM as mm, ToMM
    ox, oy = URSPRUNG
    for fp in fps.values():
        for feld in (fp.Reference(), fp.Value()):
            feld.SetLayer(pcbnew.F_Fab)
    # Bestückungsdruck-Striche kleiner R/C, die den Druck eines Nachbarn berühren, entfallen (Kupfer bleibt unberührt)
    def kasten(g, d):
        bb = g.GetBoundingBox()
        return (bb.GetLeft() - mm(d), bb.GetTop() - mm(d), bb.GetRight() + mm(d), bb.GetBottom() + mm(d))
    alle = [(fp.GetReference(), g) for fp in fps.values() for g in fp.GraphicalItems()
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != "PCB_FIELD"]
    weg = []
    for ref, g in alle:
        if ref[:1] not in ("R", "C"):
            continue
        a = kasten(g, 0.2)
        if any(r2 != ref and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
               for r2, h in alle for b in [kasten(h, 0.0)]):
            weg.append((ref, g))
    for ref, g in weg:
        fps[ref].Remove(g)
    if weg:
        print(f"{len(weg)} Druckstriche an Nachbarn entfernt.")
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
        if r[0] < 0.6 or r[1] < 0.6 or r[2] > BREITE - 0.6 or r[3] > HOEHE - 0.6:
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
        return tx
    s, (kx, ky) = KENNUNG
    tx = pcbnew.PCB_TEXT(board)                       # Platinenkennung auf der Rückseite (Vorderseite ist voll)
    tx.SetText(s)
    tx.SetLayer(pcbnew.B_SilkS)
    tx.SetMirrored(True)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    tx.SetTextThickness(mm(0.13))
    tx.SetPosition(_V(kx, ky))
    tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    board.Add(tx)
    fehlend = []
    for eintrag in BESCHRIFTUNG:
        ref, s = eintrag[:2]
        if len(eintrag) > 2:                       # feste Stelle (Randbuchsen: Courtyard ragt über die Kante)
            x, y, w_ = eintrag[2]
            text(s, x, y, 0.8, 0.12).SetTextAngleDegrees(w_)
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
            if (x0 < 0.4 or y0 < 0.4 or x1 > BREITE - 0.4 or y1 > HOEHE - 0.4) and not ref.startswith("H") \
                    and ref != "J4":                # FAKRA-Randbuchse: Pads laut Datenblatt 0,3 mm von der Kante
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
    fig, ax = plt.subplots(figsize=(BREITE / 3.2, HOEHE / 3.2), dpi=120)
    ax.add_patch(Rectangle((0, 0), BREITE, HOEHE, fill=False, lw=1.2, ec="k"))
    netze = {}
    for fp in board.GetFootprints():
        c = fp.GetCourtyard(pcbnew.F_CrtYd)
        if c.OutlineCount():
            bb = c.BBox()
            ax.add_patch(Rectangle((T(bb.GetLeft()) - ox, T(bb.GetTop()) - oy), T(bb.GetWidth()), T(bb.GetHeight()),
                                   fill=False, lw=0.5, ec="0.5"))
            ax.text(T(fp.GetPosition().x) - ox, T(fp.GetPosition().y) - oy, fp.GetReference(), fontsize=5,
                    ha="center", va="center", color="b")
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            ax.add_patch(Rectangle((T(bb.GetLeft()) - ox, T(bb.GetTop()) - oy), T(bb.GetWidth()), T(bb.GetHeight()),
                                   fill=True, lw=0, fc="orange", alpha=0.6))
            q = (T(p.GetPosition().x) - ox, T(p.GetPosition().y) - oy)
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
            farbe = "r" if any(s in n for s in ("CSI", "GMSL", "USBC", "KOAX")) else ("m" if any(
                s in n for s in ("VBUS", "VIN", "POC", "3V3", "1V2", "1V8", "SW_")) else "g")
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.4, color=farbe)
            drin.append(b)
            rest.remove(b)
    ax.set_xlim(-1, BREITE + 1)
    ax.set_ylim(HOEHE + 1, -1)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, int(BREITE) + 1, 2))
    ax.set_yticks(range(0, int(HOEHE) + 1, 2))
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
