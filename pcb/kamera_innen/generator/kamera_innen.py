#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Innenraum-Kameraplatine mit Display-Anschluss – Generator (Entwurf 1, 07.12.2026)

Kern = Kameraplatine Entwurf 2 (../../kamera/generator, nur importiert): IMX585-Modul -> MAX96717 -> USB-C oder Koax.
Dazu: USB 2.0 aus dem USB-C-Kabel -> ESP32-S3 -> universeller Display-Anschluss (SPI + Touch-I2C), LEDs,
Helligkeits- und Temperaturfühler, Lüfteranschluss. Siehe ../LIESMICH.md.

  schaltplan           -> Projektdatei, Bibliothekstabellen, Footprints, Symbole, Schaltplan
  pruefe-netzliste N   -> Netzlisten-Wächter
  bericht-erc J        -> ERC-Zusammenfassung (Abbruch bei Fehlern)

Normalerweise nicht direkt aufrufen, sondern ../bauen.sh benutzen.
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
KAMERA = HIER.parent.parent / "kamera" / "generator"
HAUPT = HIER.parent.parent / "hauptplatine" / "generator"
for _p in (KAMERA, HAUPT):                       # Reihenfolge danach: Hauptplatine, Kamera, dieser Ordner
    if str(_p) in sys.path:
        sys.path.remove(str(_p))
    sys.path.insert(0, str(_p))

import basis as B                    # noqa: E402
from basis import q, _symbol         # noqa: E402
import kamera as K                   # noqa: E402  (setzt B.* auf die Kameraplatine – wird unten umgestellt)

PROJ = HIER.parent
PROJEKT = "dashcam-kamera-innen"
TITEL = "Dashcam – Innenraum-Kameraplatine IMX585 / MAX96717 mit Display-Anschluss (ESP32-S3)"
STAND = "Entwurf 1"
DATUM = "2026-12-07"
DATUM_DE = "07.12.2026"
FP_LIB = "dashcam_kamera_innen"

K.PROJ, K.PROJEKT, K.TITEL, K.STAND, K.DATUM, K.DATUM_DE, K.FP_LIB = PROJ, PROJEKT, TITEL, STAND, DATUM, DATUM_DE, FP_LIB
B.PROJ, B.FP_LIB, B.PROJEKT = PROJ, FP_LIB, PROJEKT
B.MODELL_DIR = f"{FP_LIB}.3dshapes"
B.LCSC_DIR = f"{B.MODELL_DIR}/lcsc"

import teile_haupt as TH             # noqa: E402
import teile_kamera as TK            # noqa: E402
import teile_innen as TI             # noqa: E402


def bauteile():
    return TI.kern_anpassen(TK.bauteile()) + TI.bauteile_neu()


K.bauteile = bauteile

K.NETZKLASSEN = (  # Name, Bahn, Abstand, Muster
    ("Default", 0.15, 0.15, []),
    ("GND", 0.3, 0.13, ["GND"]),
    ("MIPI_100R", 0.2, 0.15, ["CSI_*"]),
    ("GMSL_100R", 0.2, 0.15, ["GMSL_*", "USBC_TX1_*", "KOAX_SIG", "KOAX_ABS"]),
    ("KOAX_50R", 0.36, 0.35, ["KOAX"]),
    ("USB_90R", 0.28, 0.15, ["USB_D*", "ESP_USB_D*"]),
    ("Leistung", 0.4, 0.15, ["VBUS*", "VIN_KAM", "POC_*", "3V3_KAM", "1V2_KAM", "1V8_KAM", "SW_*"]),
    # Bedienteil-Versorgung: Hauptströme laufen über feste Leitungen (routing_innen), der Rest sind Abzweige mit wenigen
    # mA bis 0,25 A. Mit 0,4 mm fand Freerouting quer durch die Display-Leitungen keinen Weg (07.12.2026).
    ("Leistung_UI", 0.25, 0.15, ["5V_UI", "3V3_UI", "3V3_DISP", "DISP_5V", "FAN_5V"]),
)
NETZKLASSEN = K.NETZKLASSEN

K.GRUPPEN = ["Buchse", "Versorgung", "Serialisierer", "Sensor", "Bedienung", "USB", "UI-Versorgung", "Mikrocontroller",
             "Display", "Anzeige", "Lüfter", "Mechanik", "Flags"]
K.GRUPPEN_TITEL.update({
    "Buchse": "Buchsen USB-C (TX1 = GMSL2, D+/D− = USB 2.0, VBUS 5 V, SBU = Kennung) und FAKRA (Koax 50 Ω + 12 V); ESD-Dioden",
    "Bedienung": "Taster + LED über GMSL-GPIO (Option, JST-SH 4-pol.)",
    "USB": "USB 2.0 vom CM5 (über das Kamerakabel) zum ESP32-S3",
    "UI-Versorgung": "Bedienteil nur aus USB-C-VBUS: 5V_UI -> 3V3_UI (TLV62569), DISP_5V (TPS2051C, schaltbar)",
    "Mikrocontroller": "ESP32-S3-WROOM-1 (USB-Gerät: Bild, Touch, LEDs, Lüfter)",
    "Display": "Display-Anschluss: J10 universell (FFC 24-pol.) und J11 Waveshare 3,5″ (GH 15-pol.), ESD, Reihenwiderstände",
    "Anzeige": "Kontroll-LEDs (PWM), Helligkeitssensor, Temperaturfühler, 5-V-Messung",
    "Lüfter": "Lüfteranschluss 4-pol. (Option): 5 V schaltbar, PWM Open-Drain, Tacho",
})
ZUSATZ_SYM_LIBS = ["RF_Module"]
ZUSATZ_FP_LIBS = ["RF_Module"]


def erzeuge_symbole():
    inhalt = ['(kicad_symbol_lib (version 20251024) (generator "dashcam_generator") (generator_version "10.0")']
    for name, ref, fp, beschr, breite, hoehe, pins, ds in TH.symbole_ics(FP_LIB) + TK.symbole() + TI.symbole():
        inhalt += _symbol(name, ref, fp, beschr, breite, hoehe, pins, ds)
    inhalt.append(")")
    (PROJ / f"{FP_LIB}.kicad_sym").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


B.erzeuge_symbole = erzeuge_symbole
K.erzeuge_symbole = erzeuge_symbole


def erzeuge_projekt():
    """Projektdateien wie die Kameraplatine, dazu die Bibliothek RF_Module (ESP32-Modul)."""
    K.erzeuge_projekt()
    for datei, libs, ordner, endung in (("fp-lib-table", ZUSATZ_FP_LIBS, "KICAD10_FOOTPRINT_DIR", ".pretty"),
                                        ("sym-lib-table", ZUSATZ_SYM_LIBS, "KICAD10_SYMBOL_DIR", ".kicad_sym")):
        pfad = PROJ / datei
        zeilen = pfad.read_text(encoding="utf-8").rstrip().splitlines()
        assert zeilen[-1].strip() == ")"
        for lib in libs:
            if f'(name "{lib}")' not in "\n".join(zeilen):
                zeilen.insert(-1, f'  (lib (name "{lib}")(type "KiCad")(uri "${{{ordner}}}/{lib}{endung}")(options "")(descr ""))')
        pfad.write_text("\n".join(zeilen) + "\n", encoding="utf-8")


def schaltplan_lage(T, syms, rechts_max=800.0):
    """Wie kamera.schaltplan_lage, aber für Blatt A1."""
    def huelle(t):
        sym = syms[t.lib]
        x0 = y0 = x1 = y1 = 0.0
        for p, (px, py, pw) in sym.pins.items():
            ex, ey = B.rot(px, py, 0)
            d = B.richtung(int((pw + 180) % 360))
            net = t.pins.get(p)
            lg = (2.54 + 0.95 * len(net) + 3.5) if net else 2.54
            ax, ay = ex + d[0] * lg, ey + d[1] * lg
            x0, y0, x1, y1 = min(x0, ex, ax), min(y0, ey, ay), max(x1, ex, ax), max(y1, ey, ay)
        return x0 - 3.81, y0 - 8.89, x1 + 3.81, y1 + 3.81
    titel = []
    x_start = 25.4
    x, y, zeile_h = x_start, 63.5, 0.0
    for gr in K.GRUPPEN:
        teile = [t for t in T if t.gruppe == gr]
        if not teile:
            continue
        breite = sum(huelle(t)[2] - huelle(t)[0] for t in teile[:3])
        if x + max(min(breite, 120), len(K.GRUPPEN_TITEL.get(gr, gr)) * 2.4) > rechts_max:
            y += zeile_h + 7.62
            x, zeile_h = x_start, 0.0
        titel.append((K.GRUPPEN_TITEL.get(gr, gr), (x, y)))
        titel_ende = x + len(K.GRUPPEN_TITEL.get(gr, gr)) * 2.4
        zeile_start = y
        for t in teile:
            x0, y0, x1, y1 = huelle(t)
            w, h = x1 - x0, y1 - y0 + 6.35
            if x + w > rechts_max:
                y += zeile_h + 7.62
                x, zeile_h = x_start, 0.0
            t.sch = (round((x - x0) / 2.54) * 2.54, round((y + 6.35 - y0) / 2.54) * 2.54, 0)
            x += w
            zeile_h = max(zeile_h, h)
        x = (max(x, titel_ende) if y == zeile_start else x) + 10.16
    return titel, y + zeile_h


def erzeuge_schaltplan(T):
    sp = B.Schaltplan()
    syms = {}
    for t in T:
        if t.lib not in syms:
            syms[t.lib] = B.LibSym(t.lib)
    titel, unten = schaltplan_lage(T, syms)
    for t in T:
        sym = syms[t.lib]
        for p in sym.pins:
            if p not in t.pins:
                raise RuntimeError(f"{t.ref}: Symbol-Pin {p} ohne Zuordnung (None = offen)")
            ende, aussen = B.pin_info(sym, t, p)
            net = t.pins.get(p)
            if net is None:
                sp.nc(ende)
                continue
            d = B.richtung(aussen)
            stub = (ende[0] + d[0] * 2.54, ende[1] + d[1] * 2.54)
            sp.draht(ende, stub)
            sp.label(net, stub, aussen)
        for p in t.pins:
            if p not in sym.pins and t.pins[p] is not None:
                raise RuntimeError(f"{t.ref}: Pin {p} hat ein Netz, existiert aber nicht im Symbol {t.lib}")
    for txt, (x, y) in titel:
        sp.text(txt, (x, y), size=2.54, bold=True)
    sp.text(f"{TITEL} – {STAND} – {DATUM_DE}", (25.4, 20.32), size=5.08, bold=True)
    sp.text("Innenraum-Kameraplatine der Dashcam: Kern wie die Kameraplatine Entwurf 2 (IMX585-Modul per 22-pol. FPC -> MAX96717 -> "
            "USB-C oder Koax zur Hauptplatine, Umschaltung automatisch).\n"
            "Neu: Über D+/D− des USB-C-Kabels kommt USB 2.0 vom CM5 (Host 1, Buchse „Kamera 2“ der Hauptplatine). Der ESP32-S3 "
            "ist das USB-Gerät: Er bekommt fertige JPEG-Bilder und Befehle und treibt Display (SPI), Touch (I2C), LEDs und Lüfter.\n"
            "Das Bedienteil (ESP32, Display, LEDs, Lüfter) hängt nur an VBUS der USB-C-Buchse (vor der Stromweiche): bei "
            "Koaxbetrieb ist es aus, die Kamera läuft wie bisher.\n"
            "Display: J10 = universeller FFC-Stecker 24-pol. (Kennwiderstand im Adapter wählt den Treiber), J11 = Waveshare 3,5″ "
            "mit 1:1-Kabel GH 15-pol. Nur EIN Display anschließen.\n"
            "ESD: PESD5V0F1BL (0,4 pF) an TX1 P/N und hinter dem Koax-Koppelkondensator; USBLC6-2 an D+/D−; TPD4E05U06 am Display-Stecker.",
            (25.4, 30.48), size=1.8, just="left top")
    teile = [sym.raw for sym in syms.values()]
    sym_inst = [B.symbol_instanz(t, syms[t.lib]) for t in T]
    tb = (f'(title_block (title {q(TITEL)}) (date {q(DATUM)}) (rev {q(STAND)}) '
          f'(comment 1 "IMX585-Modul -> MAX96717 GMSL2 6 Gbit/s -> USB-C oder Koax; USB 2.0 -> ESP32-S3 -> Display (SPI/I2C)") '
          f'(comment 2 "Bedienteil nur aus USB-C-VBUS: TLV62569 3,3 V, TPS2051C 5 V Display, LEDs, Luefter") '
          f'(comment 3 "4 Lagen, Impedanz: MIPI 100 Ohm, GMSL 100 Ohm, Koax 50 Ohm, USB 90 Ohm"))')
    inhalt = ["(kicad_sch (version 20250114) (generator \"eeschema\") (generator_version \"10.0\")",
              f"(uuid {q(B.ROOT_UUID)})", '(paper "A1")', tb,
              "(lib_symbols", *teile, ")", *sp.el, *sym_inst,
              '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
    (PROJ / f"{PROJEKT}.kicad_sch").write_text("\n".join(inhalt) + "\n", encoding="utf-8")
    if unten > 580:
        print(f"WARNUNG: Schaltplan reicht bis y = {unten:.0f} mm (A1 = 594 mm)")


def pruefe_netzliste(pfad):
    T = bauteile()
    soll, nc = B.soll_netze(T)
    comps, nets = B.lies_netzliste(pfad)
    fehler = []
    for name, knoten in soll.items():
        ist = nets.get(name)
        if ist != knoten:
            fehler.append(f"Netz {name}: fehlt {sorted(knoten - (ist or set()))} zuviel {sorted((ist or set()) - knoten)}")
    belegt = {k for kn in nets.values() for k in kn if len(kn) > 1}
    for ref, p in nc:
        if (ref, p) in belegt:
            fehler.append(f"{ref}.{p} soll offen sein, hängt aber an einem Netz")
    refs = {t.ref for t in T}
    for r in comps:
        if r not in refs:
            fehler.append(f"Bauteil {r} im Schaltplan, aber nicht in der Teileliste")

    def netz_von(ref, pin):
        for n, kn in nets.items():
            if (ref, pin) in kn:
                return n

    def offen(ref, pin):
        n = netz_von(ref, pin)
        return n is None or n.startswith("unconnected")
    regeln = [
        (netz_von("J1", "A2") == "USBC_TX1_P" and netz_von("J1", "A3") == "USBC_TX1_N", "GMSL2 muss auf TX1 (A2/A3) liegen"),
        (all(offen("J1", p) for p in ("A5", "B5")), "CC muss offen bleiben (kein Rd: ein Ladegerät liefert dann nichts)"),
        (netz_von("J1", "A6") == netz_von("J1", "B6") == "USB_DP" and netz_von("J1", "A7") == netz_von("J1", "B7") == "USB_DM",
         "USB 2.0: D+ an A6/B6, D− an A7/B7 (beide Steckerlagen)"),
        (netz_von("U6", "14") == "ESP_USB_DP" and netz_von("U6", "13") == "ESP_USB_DM", "ESP32-S3: IO20 = D+, IO19 = D−"),
        (netz_von("U9", "5") == "VBUS" and netz_von("FB10", "1") == "VBUS",
         "Bedienteil und USB-Schutz an VBUS der Buchse (vor der Stromweiche, nicht an VIN_KAM)"),
        (all(netz_von(r, p) != "VIN_KAM" and netz_von(r, p) != "3V3_KAM" for r, p in
             (("U6", "2"), ("U7", "4"), ("U8", "5"), ("J10", "4"), ("J11", "1"))),
         "Bedienteil darf nicht aus der Kameraversorgung gespeist werden (Koaxbetrieb)"),
        (all(offen("U6", p) for p in ("15", "16", "26", "28", "29", "30")),
         "Strapping-Pins IO3/IO46/IO45 und IO35–37 des ESP32-S3 bleiben offen"),
        (netz_von("U1", "16") == "3V3_KAM", "VDDIO = 3V3_KAM (Strap-Bezug)"),
        (netz_von("J4", "1") == "KOAX" and netz_von("C14", "1") == "KOAX" and netz_von("L3", "1") == "KOAX",
         "Koax-Mitte: Koppel-C C14 und PoC-Drossel L3 direkt an der Buchse"),
        (netz_von("D16", "1") == "KOAX_SIG", "Koax-ESD-Diode hinter dem Koppelkondensator (nicht an 12 V)"),
        (netz_von("R14", "2") == "CFG1_UNTEN" and netz_von("Q2", "3") == "CFG1_UNTEN", "CFG1-Unterteil nur über Q2"),
        (netz_von("U5", "9") == "MUX_SEL" and netz_von("Q1", "3") == "MUX_SEL", "Umschalter-SEL von der VBUS-Erkennung"),
        (netz_von("J11", "1") == "3V3_DISP" and netz_von("J10", "4") == "3V3_DISP" and netz_von("J10", "2") == "DISP_5V",
         "Display-Versorgung: 3V3_DISP und geschaltete DISP_5V"),
    ]
    for ok, text in regeln:
        if not ok:
            fehler.append("REGEL: " + text)
    print(f"Netze: {len(soll)} Soll, {len(nets)} in der Netzliste")
    if fehler:
        print("NETZLISTEN-PRÜFUNG FEHLGESCHLAGEN:")
        for x in fehler:
            print("  -", x)
        sys.exit(1)
    print("Netzliste stimmt mit der Soll-Belegung überein.")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "schaltplan":
        T = bauteile()
        erzeuge_projekt()
        K.erzeuge_footprints()
        import modelle_innen
        modelle_innen.gh15()
        erzeuge_symbole()
        erzeuge_schaltplan(T)
        print(f"Schaltplan: {len(T)} Teile")
    elif cmd == "pruefe-netzliste":
        pruefe_netzliste(sys.argv[2])
    elif cmd == "bericht-erc":
        B.bericht("erc", sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
