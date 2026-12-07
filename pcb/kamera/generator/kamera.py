#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Kamera-Adapterplatine (3× gleich) – Generator (Entwurf 2, 06.12.2026: USB-C und Koax)

IMX585-Sensormodul (22-pol. FPC, Raspberry-Pi-Belegung, 4 Lanes) -> MAX96717 (GMSL2, STP 6 Gbit/s) -> USB-C-Buchse
(eigene Belegung, KEIN USB: TX1-Paar = GMSL2, VBUS = 5 V, SBU = Kennung) oder FAKRA-Koax (GMSL2 + 12 V PoC),
Umschaltung automatisch. Siehe ../../../KONZEPT.md.

  schaltplan           -> Projektdatei, Bibliothekstabellen, Footprints, Symbole, Schaltplan
  pruefe-netzliste N   -> Netzlisten-Wächter
  bericht-erc J        -> ERC-Zusammenfassung (Abbruch bei Fehlern)

Normalerweise nicht direkt aufrufen, sondern ../bauen.sh benutzen. Teile, Symbole und Hilfen kommen aus
../../hauptplatine/generator (basis.py, teile_haupt.py) – gemeinsame Teileliste für beide Platinen.
"""
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent.parent / "hauptplatine" / "generator"))

import basis as B   # noqa: E402
from basis import Teil, q, _symbol   # noqa: E402

PROJ = HIER.parent
PROJEKT = "dashcam-kamera"
TITEL = "Dashcam – Kamera-Adapterplatine IMX585 / MAX96717"
STAND = "Entwurf 2"
DATUM = "2026-12-06"
DATUM_DE = "06.12.2026"
FP_LIB = "dashcam_kamera"
B.PROJ, B.FP_LIB, B.PROJEKT = PROJ, FP_LIB, PROJEKT
B.MODELL_DIR = "dashcam_kamera.3dshapes"
B.LCSC_DIR = f"{B.MODELL_DIR}/lcsc"

import teile_haupt as TH   # noqa: E402
import teile_kamera as TK   # noqa: E402


def bauteile():
    return TK.bauteile()


def erzeuge_symbole():
    inhalt = ['(kicad_symbol_lib (version 20251024) (generator "dashcam_generator") (generator_version "10.0")']
    for name, ref, fp, beschr, breite, hoehe, pins, ds in TH.symbole_ics(FP_LIB) + TK.symbole():
        inhalt += _symbol(name, ref, fp, beschr, breite, hoehe, pins, ds)
    inhalt.append(")")
    (PROJ / f"{FP_LIB}.kicad_sym").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


B.erzeuge_symbole = erzeuge_symbole


def erzeuge_footprints():
    d = PROJ / f"{FP_LIB}.pretty"
    d.mkdir(exist_ok=True)
    TH.footprints_eigen(d)


# =============================================================================
#  Projektdateien (4 Lagen geplant)
# =============================================================================
NETZKLASSEN = (  # Name, Bahn, Abstand, Muster
    ("Default", 0.15, 0.15, []),
    ("GND", 0.3, 0.13, ["GND"]),
    ("MIPI_100R", 0.2, 0.15, ["CSI_*"]),
    ("GMSL_100R", 0.2, 0.15, ["GMSL_*", "USBC_TX1_*", "KOAX_SIG", "KOAX_ABS"]),
    ("KOAX_50R", 0.36, 0.35, ["KOAX"]),                  # Abstand 0,35: Masse daneben ändert die 50 Ω kaum
    ("Leistung", 0.4, 0.15, ["VBUS*", "VIN_KAM", "POC_*", "3V3_KAM", "1V2_KAM", "1V8_KAM", "SW_*"]),
)


def erzeuge_projekt():
    p = json.loads(Path("/usr/share/kicad/template/RaspberryPi-HAT/RaspberryPi-HAT.kicad_pro").read_text())
    p["meta"]["filename"] = f"{PROJEKT}.kicad_pro"
    p["sheets"] = [[B.ROOT_UUID, "Root"]]
    p["text_variables"] = {}
    p["boards"] = []
    ds = p["board"]["design_settings"]
    ds["rules"].update({
        "min_clearance": 0.1, "min_track_width": 0.09, "min_via_diameter": 0.45,
        "min_through_hole_diameter": 0.2, "min_via_annular_width": 0.1,
        "min_copper_edge_clearance": 0.2, "min_hole_clearance": 0.2, "min_hole_to_hole": 0.25,
        "min_text_height": 0.8, "min_text_thickness": 0.12, "min_silk_clearance": 0.15,
        "min_connection": 0.09,
    })
    ds["track_widths"] = [0.0, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0]
    ds["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.45, "drill": 0.25},
                            {"diameter": 0.6, "drill": 0.3}]
    ds["defaults"]["silk_text_size_h"] = 1.0
    ds["defaults"]["silk_text_size_v"] = 1.0
    ds["defaults"]["silk_text_thickness"] = 0.15
    basis = dict(p["net_settings"]["classes"][0])
    klassen, muster = [], []
    for i, (name, tw, cl, mu) in enumerate(NETZKLASSEN):
        k = dict(basis)
        k.update({"name": name, "track_width": tw, "clearance": cl, "via_diameter": 0.45, "via_drill": 0.25,
                  "priority": 2147483647 if name == "Default" else i})
        klassen.append(k)
        muster += [{"netclass": name, "pattern": m} for m in mu]
    p["net_settings"]["classes"] = klassen
    p["net_settings"]["netclass_patterns"] = muster
    p["net_settings"]["netclass_assignments"] = None
    sch = p["schematic"]
    sch["bom_export_filename"] = "ausgabe/stueckliste.csv"
    sch["legacy_lib_dir"] = ""
    sch["legacy_lib_list"] = []
    sch["plot_directory"] = "ausgabe/"
    (PROJ / f"{PROJEKT}.kicad_pro").write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    fp_libs = sorted({"Resistor_SMD", "Capacitor_SMD", "Inductor_SMD", "LED_SMD", "Diode_SMD", "TestPoint",
                      "MountingHole", "Jumper", "Fiducial", "Package_SO", "Package_TO_SOT_SMD", "Package_TO_SOT_THT",
                      "Package_SON", "Package_DFN_QFN", "Connector_USB", "Connector_JST", "Connector_FFC-FPC",
                      "Button_Switch_SMD", "Connector_PCBEdge", "Connector_Molex", "Connector_Audio", "Connector_Coaxial",
                      "Package_QFP", "Package_LGA", "RF_GPS", "Crystal", "Capacitor_THT",
                      "Capacitor_Tantalum_SMD"})
    zeilen = ["(fp_lib_table", "  (version 7)",
              f'  (lib (name "{FP_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{FP_LIB}.pretty")(options "")(descr "Projektbibliothek {TITEL}"))']
    for lib in fp_libs:
        zeilen.append(f'  (lib (name "{lib}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{lib}.pretty")(options "")(descr ""))')
    zeilen.append(")")
    (PROJ / "fp-lib-table").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    zeilen = ["(sym_lib_table", "  (version 7)"]
    for lib in ["Device", "Connector", "Connector_Generic", "Connector_Generic_MountingPin", "Jumper", "Mechanical",
                "Power_Protection", "power", "Diode", "Power_Management", "Transistor_FET", "Regulator_Switching",
                "Regulator_Linear", "Switch", "Sensor_Motion", "RF_GPS", "Audio", "MCU_ST_STM32G0"]:
        zeilen.append(f'  (lib (name "{lib}")(type "KiCad")(uri "${{KICAD10_SYMBOL_DIR}}/{lib}.kicad_sym")(options "")(descr ""))')
    zeilen.append(f'  (lib (name "{FP_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{FP_LIB}.kicad_sym")(options "")(descr "Projektsymbole"))')
    zeilen.append(")")
    (PROJ / "sym-lib-table").write_text("\n".join(zeilen) + "\n", encoding="utf-8")


# =============================================================================
#  Schaltplan (ein Blatt A0, Symbole gruppenweise, Verbindungen über globale Labels)
# =============================================================================
GRUPPEN = ["Buchse", "Versorgung", "Serialisierer", "Sensor", "Bedienung", "Mechanik", "Flags"]
GRUPPEN_TITEL = {
    "Buchse": "Buchsen USB-C (TX1 = GMSL2 STP, VBUS 5 V, SBU = Kennung 10 k) und FAKRA (Koax 50 Ω + 12 V); Umschaltung automatisch",
    "Versorgung": "VIN_KAM (USB-C oder Koax) -> 3V3_KAM (Sensor, VDDIO) -> 1V2_KAM (VDD), 1V8_KAM (VDD18)",
    "Serialisierer": "GMSL2-Serialisierer MAX96717 (6 Gbit/s, Pixel-Modus, Quarz 25 MHz)",
    "Sensor": "IMX585-Sensormodul: 22-pol. FPC (Raspberry-Pi-Belegung), MIPI 4 Lanes, I2C 3,3 V",
    "Bedienung": "Taster + LED (nur Innenraumkamera bestückt anschließen; JST-SH 4-pol.)",
    "Mechanik": "Befestigung",
    "Flags": "ERC-Markierungen",
}


def schaltplan_lage(T, syms):
    rechts_max = 560.0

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
    x, y, zeile_h = x_start, 58.42, 0.0
    for gr in GRUPPEN:
        teile = [t for t in T if t.gruppe == gr and gr != "Modul"]
        if not teile:
            continue
        breite = sum(huelle(t)[2] - huelle(t)[0] for t in teile[:3])
        if x + max(min(breite, 120), len(GRUPPEN_TITEL.get(gr, gr)) * 2.4) > rechts_max:
            y += zeile_h + 7.62
            x, zeile_h = x_start, 0.0
        titel.append((GRUPPEN_TITEL.get(gr, gr), (x, y)))
        titel_ende = x + len(GRUPPEN_TITEL.get(gr, gr)) * 2.4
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
    sp.text("Kamera-Adapterplatine der Dashcam (3× gleich): gekauftes IMX585-Modul per 22-pol. FPC -> MAX96717 -> USB-C-Kabel "
            "zur Hauptplatine (MAX96724). Rohbild RAW10, Bildverarbeitung im RK3588S.\n"
            "USB-C mit EIGENER BELEGUNG: nur TX1-Paar (GMSL2, 100 nF gekoppelt), VBUS 5 V, SBU1+SBU2 = Kennwiderstand. "
            "Die Hauptplatine schaltet VBUS erst nach erkannter Kennung ein. Vollwertiges USB-C-3.x-Kabel nötig.\n"
            "Koax: FAKRA-Buchse J4, SIOP -> 100 nF -> Koax, SION -> 100 nF + 49,9 Ω; Speisung 12 V über das Koaxkabel (PoC). "
            "Umschaltung ohne Löten: 5 V an USB-C -> Umschalter U5 auf USB-C und CFG1 = STP, sonst Koax.\n"
            "Kennung: fester 10 k an SBU (USB-Kamera erkannt); welche Kamera es ist, folgt aus der Buchse an der Hauptplatine.\n"
            "Straps: CFG0 68k1/32k4 = I2C, Quarz, Adresse 0x80 (7 Bit 0x40); CFG1 56k2/44k2 (über Q2) = STP 6 Gbit/s Pixel, "
            "56k2 allein = Koax 6 Gbit/s Pixel. "
            "VDDIO = 3,3 V (Sensor-I2C 3,3 V).",
            (25.4, 30.48), size=1.8, just="left top")
    teile = [sym.raw for sym in syms.values()]
    sym_inst = [B.symbol_instanz(t, syms[t.lib]) for t in T]
    tb = (f'(title_block (title {q(TITEL)}) (date {q(DATUM)}) (rev {q(STAND)}) '
          f'(comment 1 "IMX585-Modul (22-pol. FPC) -> MAX96717 GMSL2 6 Gbit/s -> USB-C (eigene Belegung)") '
          f'(comment 2 "5 V ueber USB-C oder 12 V ueber Koax, TPS62933 3,3 V, TLV62569 1,2 V, AP2112K 1,8 V") '
          f'(comment 3 "4 Lagen, Impedanz: MIPI 100 Ohm, GMSL 100 Ohm, Koax 50 Ohm"))')
    inhalt = ["(kicad_sch (version 20250114) (generator \"eeschema\") (generator_version \"10.0\")",
              f"(uuid {q(B.ROOT_UUID)})", '(paper "A2")', tb,
              "(lib_symbols", *teile, ")", *sp.el, *sym_inst,
              '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
    (PROJ / f"{PROJEKT}.kicad_sch").write_text("\n".join(inhalt) + "\n", encoding="utf-8")
    if unten > 410:
        print(f"WARNUNG: Schaltplan reicht bis y = {unten:.0f} mm (A2 = 420 mm)")


# =============================================================================
#  Netzliste prüfen
# =============================================================================
def pruefe_netzliste(pfad):
    T = bauteile()
    soll, nc = B.soll_netze(T)
    comps, nets = B.lies_netzliste(pfad)
    fehler = []
    for name, knoten in soll.items():
        ist = nets.get(name)
        if ist != knoten:
            fehlt = knoten - (ist or set())
            zuviel = (ist or set()) - knoten
            fehler.append(f"Netz {name}: fehlt {sorted(fehlt)} zuviel {sorted(zuviel)}")
    belegt = {k for kn in nets.values() for k in kn if len(kn) > 1}
    for ref, p in nc:
        if (ref, p) in belegt:
            fehler.append(f"{ref}.{p} soll offen sein, hängt aber an einem Netz")
    refs = {t.ref for t in T}
    for r in comps:
        if r not in refs:
            fehler.append(f"Bauteil {r} im Schaltplan, aber nicht in der Teileliste")
    # Sicherheitsregeln
    def netz_von(ref, pin):
        for n, kn in nets.items():
            if (ref, pin) in kn:
                return n
    regeln = [
        (netz_von("J1", "A2") == "USBC_TX1_P" and netz_von("J1", "A3") == "USBC_TX1_N", "GMSL2 muss auf TX1 (A2/A3) liegen"),
        (all(netz_von("J1", p) is None or netz_von("J1", p).startswith("unconnected") for p in ("A5", "B5", "A6", "A7", "B6", "B7")),
         "CC und D+/D− müssen offen bleiben (kein USB)"),
        (netz_von("U1", "16") == "3V3_KAM", "VDDIO = 3V3_KAM (Strap-Bezug)"),
        (netz_von("J4", "1") == "KOAX" and netz_von("C14", "1") == "KOAX" and netz_von("L3", "1") == "KOAX",
         "Koax-Mitte: Koppel-C C14 und PoC-Drossel L3 direkt an der Buchse"),
        (netz_von("R14", "2") == "CFG1_UNTEN" and netz_von("Q2", "3") == "CFG1_UNTEN", "CFG1-Unterteil nur über Q2"),
        (netz_von("U5", "9") == "MUX_SEL" and netz_von("Q1", "3") == "MUX_SEL", "Umschalter-SEL von der VBUS-Erkennung"),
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
        erzeuge_footprints()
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
