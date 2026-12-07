#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – Hauptplatine für das Radxa CM5 (RK3588S) – Generator (Entwurf 4, 06.12.2026)

Siehe ../../../KONZEPT.md. Rechenmodul Radxa CM5 auf 3 × Hirose DF40C-100DS-0.4V(51), drei Kamerabuchsen USB-C
(GMSL2, eigene Belegung) mit MAX96724 an CSI 4 Lanes, M.2-M (NVMe, PCIe-Lane A), M.2-E (WLAN, PCIe-Lane B + USB 2.0),
Bordnetz 12 V mit Verpolschutz, 5 V / 8 A, Superkondensator-Nachlauf, Wachhalter-µC, GPS, Beschleunigungssensor,
Audio-Codec für externes Mikrofon, Lüfter.

  schaltplan           -> Projektdatei, Bibliothekstabellen, Footprints, Symbole, Schaltplan
  pruefe-netzliste N   -> Netzlisten-Wächter (Soll-Belegung, Modul-Pins gegen die Radxa-Pinliste)
  bericht-erc J        -> ERC-Zusammenfassung (Abbruch bei Fehlern)

Normalerweise nicht direkt aufrufen, sondern ../bauen.sh benutzen.
"""
import json
import sys
from pathlib import Path

import basis as B
from basis import Teil, q, f, uid, _pin, _symbol, _fp_kopf, _linie, _rechteck, _modell, wrl_quader

HIER = Path(__file__).resolve().parent
PROJ = HIER.parent
PROJEKT = "dashcam-haupt"
TITEL = "Dashcam – Hauptplatine Radxa CM5"
STAND = "Entwurf 4"
DATUM = "2026-12-06"
DATUM_DE = "06.12.2026"
FP_LIB = "dashcam_haupt"
B.PROJ, B.FP_LIB, B.PROJEKT = PROJ, FP_LIB, PROJEKT
B.MODELL_DIR = "dashcam_haupt.3dshapes"
B.LCSC_DIR = f"{B.MODELL_DIR}/lcsc"

PINS_CM = json.loads((HIER / "radxa_cm5_pins.json").read_text(encoding="utf-8"))["pins"]
FP_CM = "RadxaCM5_3xDF40C-100DS-0.4V51"


def cm_pad(stecker, n):
    """Footprint-Padnummer: U13A 1–100, U13B 101–200, J1 n -> 300 + n."""
    return str(300 + int(n)) if stecker == "J1" else str(int(n))


# =============================================================================
#  Modul-Belegung (Netznamen auf der Trägerplatine). Quelle: recherche/radxa-cm5-schnittstelle.md
#  Pegel: U13A 35/36/38/39/46–50/54/34/47 = 1,8 V; 24/28/30/31/51/55/58/80/82/89/95/100/21 = 3,3 V (GPIO_VREF = 3,3 V)
# =============================================================================
CM_5V = [("U13A", p) for p in (77, 79, 81, 83, 85, 87)]
CM_SIGNALE = {
    # Versorgung / Bezug (VCC_SYSIN = 5V_SYS 4,9 V; U13B 106 5V_HDMI offen, weil Eingang ≥ 5 V-Zweig nicht nötig: kein HDMI)
    ("U13A", 84): "CM_3V3", ("U13A", 86): "CM_3V3", ("J1", 92): "CM_3V3",   # VCC_3V3_S3, 600 mA (Ausgang)
    ("U13A", 88): "CM_1V8", ("U13A", 90): "CM_1V8",                         # VCC_1V8_S0, 600 mA (Ausgang)
    ("U13A", 78): "CM_3V3",                                                 # GPIO_VREF: Bank VCCIO6 auf 3,3 V
    # Steuerung
    ("U13A", 92): "CM_RESET_N", ("U13A", 93): "CM_MASKROM", ("U13A", 99): "CM_PWRON_N",
    ("U13A", 55): "UART2_TX", ("U13A", 51): "UART2_RX",
    # USB 2.0 OTG0 (Service-Buchse), USB 2.0 Host 0 (M.2-E)
    ("U13B", 103): "USB_DM", ("U13B", 105): "USB_DP", ("J1", 97): "USB_VBUSDET",
    ("J1", 63): "USB_H0_DP", ("J1", 65): "USB_H0_DM",
    # USB 2.0 Host 1 -> D+/D− der Innenraum-Kamerabuchse J12 (Touch-Bildschirm an der Kameraplatine, Entwurf 6)
    ("J1", 45): "USB_H1_DP", ("J1", 47): "USB_H1_DM",
    # USB 3.0 OTG0 (TYPEC0, SuperSpeed beider Steckerlagen; Lagenwahl im USBDP-PHY nach FUSB302) -> Service-Buchse J4
    # TX-Paare mit vertauschter Polarität angeschlossen (kreuzungsfreie Führung; USB-3.0-Empfänger gleichen die
    # Lane-Polarität selbst aus, Pflicht laut Spezifikation): SSTX+ -> Buchse TX−, SSTX− -> Buchse TX+
    ("J1", 9): "USB3_RX1_P", ("J1", 11): "USB3_RX1_N", ("J1", 15): "USB3_TX1_N", ("J1", 17): "USB3_TX1_P",
    ("J1", 21): "USB3_RX2_P", ("J1", 23): "USB3_RX2_N", ("J1", 27): "USB3_TX2_N", ("J1", 29): "USB3_TX2_P",
    ("J1", 96): "USBC_INT_N",
    # PCIe-Lane A -> M.2-M (SSD)
    ("U13B", 122): "PCIE_A_TX_P", ("U13B", 124): "PCIE_A_TX_N", ("U13B", 116): "PCIE_A_RX_P", ("U13B", 118): "PCIE_A_RX_N",
    ("U13B", 110): "PCIE_A_CLK_P", ("U13B", 112): "PCIE_A_CLK_N", ("U13B", 109): "PCIE_A_PERST_N",
    ("U13B", 102): "PCIE_A_CLKREQ_N", ("U13A", 24): "PCIE_A_WAKE_N",
    # PCIe-Lane B -> M.2-E (WLAN); Steuerpins _M1 auf Bank VCCIO6 (3,3 V)
    ("J1", 51): "PCIE_B_TX_P", ("J1", 53): "PCIE_B_TX_N", ("J1", 57): "PCIE_B_RX_P", ("J1", 59): "PCIE_B_RX_N",
    ("J1", 39): "PCIE_B_CLK_P", ("J1", 41): "PCIE_B_CLK_N", ("U13A", 30): "PCIE_B_PERST_N",
    ("U13A", 100): "PCIE_B_CLKREQ_N", ("U13A", 28): "PCIE_B_WAKE_N", ("J1", 24): "WLAN_PWREN",
    # MIPI CSI 4 Lanes (MAX96724-Ausgang)
    ("U13B", 115): "CSI_D0_N", ("U13B", 117): "CSI_D0_P", ("U13B", 121): "CSI_D1_N", ("U13B", 123): "CSI_D1_P",
    ("U13B", 133): "CSI_D2_N", ("U13B", 135): "CSI_D2_P", ("U13B", 139): "CSI_D3_N", ("U13B", 141): "CSI_D3_P",
    ("U13B", 127): "CSI_CLK_N", ("U13B", 129): "CSI_CLK_P",
    # Kamerabus I2C8 (1,8 V): MAX96724 + Codec; Deserialisierer-Steuerung 1,8 V
    ("U13A", 35): "I2C8_SCL", ("U13A", 36): "I2C8_SDA", ("U13A", 47): "GMSL_PWDN_N", ("U13A", 38): "GMSL_LOCK",
    ("U13A", 39): "GMSL_ERRB", ("U13A", 37): "CAM_TASTER",
    # Umschalter Steckerlage (3,3 V, Bank VCCIO6)
    ("U13A", 31): "CAM1_SEL", ("U13A", 21): "CAM2_SEL", ("J1", 69): "CAM3_SEL",
    # Kabelwahl Koax/USB-C je Kamera (3,3 V, Bank VCCIO6): high = Umschalter 2 auf Koax + Koaxspeisung ein
    ("J1", 38): "CAM1_KOAX_EIN", ("J1", 40): "CAM2_KOAX_EIN", ("J1", 34): "CAM3_KOAX_EIN",
    # I2S0 (1,8 V) -> ES8388
    ("U13A", 50): "I2S_MCLK", ("U13A", 46): "I2S_SCLK", ("U13A", 48): "I2S_LRCK", ("U13A", 34): "I2S_SDO",
    ("U13A", 54): "I2S_SDI",
    # I2C7 (3,3 V, Pull-ups auf dem Modul) -> Wachhalter (Slave); Meldeleitungen
    ("U13A", 80): "I2C7_SCL", ("U13A", 82): "I2C7_SDA", ("U13A", 58): "MCU_IRQ_N", ("J1", 93): "CM_ALIVE",
    # GPS (UART5_M1, 3,3 V) + PPS
    ("J1", 8): "GPS_RXD", ("U13A", 95): "GPS_TXD", ("U13A", 89): "GPS_PPS",
    # Lüfter
    ("J1", 18): "LUEFTER_PWM", ("J1", 94): "LUEFTER_TACHO",
}


def cm_netze():
    """Pad -> Netz für das ganze Modul (GND-Pins aus der Pinliste, Rest offen)."""
    netze = {}
    for st, tab in PINS_CM.items():
        for p, (name, _fkt) in tab.items():
            n = "GND" if name == "GND" else None
            if (st, int(p)) in CM_5V:
                n = "5V_SYS"
            n = CM_SIGNALE.get((st, int(p)), n)
            netze[cm_pad(st, p)] = n
    for (st, p) in CM_SIGNALE:
        assert cm_pad(st, p) in netze, (st, p)
    return netze


# =============================================================================
#  Teile (LCSC-Nummern: recherche/teileauswahl.md, teile_strom.json, teile_anschluesse.json – Stand 01.12.2026)
# =============================================================================
HERSTELLER = "Hersteller (JLCPCB SMT)"
SMD_TEILE = {}            # Schlüssel -> (LCSC, MPN, Hersteller, Höhe mm); wird unten befüllt
BASIC_LCSC = set()


def smd(schluessel):
    lcsc, mpn, herst, h = SMD_TEILE[schluessel]
    return dict(bestueckung=HERSTELLER, lcsc=lcsc, mpn=mpn, hersteller=herst, hoehe=h)


import teile_haupt as TH   # noqa: E402
SMD_TEILE.update(TH.SMD_TEILE)
BASIC_LCSC |= TH.BASIC_LCSC


def bauteile():
    T = []
    T.append(Teil("U1", f"{FP_LIB}:RadxaCM5", "Radxa CM5 (RK3588S)", f"{FP_LIB}:{FP_CM}", cm_netze(), "Modul",
                  bem="3× Hirose DF40C-100DS-0.4V(51); Lage, Löcher und Pin 1 gegen Radxa-DXF/Bestückungsplan geprüft (05.12.2026)",
                  beschr="Radxa CM5 (RK3588S): U13A = Pads 1–100, U13B = 101–200, J1 = 301–400 (Pin-Namen Radxa-Pinout V2.21)",
                  **smd("DF40")))
    T += TH.bauteile_strom()
    T += TH.bauteile_wachhalter()
    T += TH.bauteile_peripherie()
    T += TH.bauteile_kamerabuchsen()
    if hasattr(TH, "bauteile_gmsl"):
        T += TH.bauteile_gmsl()
    return T


# =============================================================================
#  Symbole
# =============================================================================
def symbol_cm():
    pins = []
    for st, x0, winkel, basis_y in (("U13A", -45.72, 0, 0), ("U13B", 45.72, 180, 0), ("J1", -45.72, 0, 1)):
        tab = PINS_CM[st]
        for p in sorted(tab, key=int):
            name, _ = tab[p]
            pad = cm_pad(st, p)
            n = int(p) - (100 if st == "U13B" else 0)
            netz = cm_netze()[pad]
            art = "power_in" if name == "GND" or (st, int(p)) in CM_5V or (st, int(p)) == ("U13A", 78) else "bidirectional"
            if (st, int(p)) in (("U13A", 84), ("U13A", 88)):
                art = "power_out"
            elif (st, int(p)) in (("U13A", 86), ("U13A", 90), ("J1", 92)):
                art = "passive"
            if st == "J1":
                # J1 als zweite Spalte rechts neben J3B
                pins.append(_pin(art, 91.44, 127.0 - 2.54 * n, 180, f"J1.{p} {name}", pad))
            else:
                pins.append(_pin(art, x0, 127.0 - 2.54 * n, winkel, f"{st}.{p} {name}", pad))
    return pins


def erzeuge_symbole():
    from teile_haupt import symbole_ics
    inhalt = ['(kicad_symbol_lib (version 20251024) (generator "dashcam_generator") (generator_version "10.0")']
    inhalt += _symbol("RadxaCM5", "U", f"{FP_LIB}:{FP_CM}",
                      "Radxa CM5 (RK3588S) – drei DF40-Steckverbinder U13A/U13B/J1, Pin-Namen nach Radxa-Pinout V2.21",
                      86.36, 259.08, symbol_cm(), "https://docs.radxa.com/en/som/cm/cm5")
    for name, ref, fp, beschr, breite, hoehe, pins, ds in symbole_ics(FP_LIB):
        inhalt += _symbol(name, ref, fp, beschr, breite, hoehe, pins, ds)
    inhalt.append(")")
    (PROJ / f"{FP_LIB}.kicad_sym").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


B.erzeuge_symbole = erzeuge_symbole


# =============================================================================
#  Footprints
# =============================================================================
#  Modulfootprint im Pi-CM4-Koordinatensystem (wie die offiziellen CM-IO-Designdaten):
#  Ursprung = Befestigungsloch, Löcher (0|0) (33|0) (0|−48) (33|−48); J3A ungerade x = −2,00 / gerade x = +1,08,
#  J3B ungerade x = 31,92 / gerade x = 35,00, Pins 1/2 bzw. 101/102 bei y = −31,3, Raster 0,4 mm in +y.
#  J1 (Radxa-Zusatz, nicht im Pi-CM4): aus der Radxa-IO-Maßzeichnung/Bestückungsplan (Recherche, ± 0,1–0,3 mm):
#  Modulansicht X (55 mm) / Y (40 mm), Ursprung linke untere Ecke -> lokal x = Y − 3,5, y = X − 51,5.
#  J1-Mitte X = 51,5, Y = 19,9; ungerade Pins INNEN (zur Modulmitte, y = −1,54), gerade außen (y = +1,54),
#  Pin 1/2 bei Y = 10,1 (x = 6,67), Raster 0,4 mm in +x.
#  Geprüft 05.12.2026 gegen Radxa-Daten: Stecker-Mitten und Löcher aus radxa_cm5_io_board_v2200_2d_top.dxf
#  (A–B 34,06 mm, J1 auf der Lochlinie, Löcher 33,00 × 47,95), Pin 1 und Reihen aus der Beschriftung im
#  Bestückungsplan radxa_cm5_v2210_components_placement_map.pdf S. 2 (U13x/J1x-Pinnamen, Unteransicht gespiegelt).
#  U13A/U13B stimmen mit dem an einer früheren Trägerplatine erprobten Pi-CM5-Footprint überein; J1-Reihen waren vorher vertauscht.
J1_MITTE_Y = 19.9


def cm_pad_lokal(pad):
    n = int(pad)
    if n <= 100:
        k = (n - 1) // 2
        return (-2.025 if n % 2 else 1.055, round(-31.3 + 0.4 * k, 4))      # Radxa-DXF: Mitte −0,485
    if n <= 200:
        k = (n - 101) // 2
        return (32.03 if n % 2 else 35.11, round(-31.3 + 0.4 * k, 4))       # Radxa-DXF: Mitte 33,57 (03.12.)
    m = n - 300
    k = (m - 1) // 2
    x0 = (J1_MITTE_Y - 9.8) - 3.5 + 0.07                                  # Radxa-DXF: Pin 1 bei x 6,67
    return (round(x0 + 0.4 * k, 4), -1.54 if m % 2 else 1.54)


def erzeuge_cm(d):
    L = []
    mx0, my0, mx1, my1 = -3.5, -51.5, 36.5, 3.5
    L += _rechteck(mx0, my0, mx1, my1, "F.CrtYd", 0.05)
    L += _rechteck(mx0, my0, mx1, my1, "F.Fab", 0.1)
    for cx, cy, sxn, syn in ((mx0, my0, 1, 1), (mx1, my0, -1, 1), (mx1, my1, -1, -1), (mx0, my1, 1, -1)):
        L.append(_linie((cx, cy), (cx + 2 * sxn, cy), "F.SilkS"))
        L.append(_linie((cx, cy), (cx, cy + 2 * syn), "F.SilkS"))
    for x0, x1 in ((-2.625, 1.655), (31.43, 35.71)):
        L += _rechteck(x0, -32.05, x1, -10.95, "F.SilkS", 0.12)
    jx0 = (J1_MITTE_Y - 9.8) - 3.5 + 0.07
    L += _rechteck(jx0 - 0.75, -2.1, jx0 + 19.6 + 0.75, 2.1, "F.SilkS", 0.12)
    for x, y in ((-3.025, -31.3), (31.03, -31.3), (jx0 - 1.3, -1.54)):
        L.append(f'(fp_circle (center {f(x)} {f(y)}) (end {f(x + 0.2)} {f(y)}) (stroke (width 0.1) (type solid)) '
                 f'(fill yes) (layer "F.SilkS"))')
    L.append('(fp_text user "Radxa CM5" (at 16.5 -24 90) (layer "F.Fab") (effects (font (size 3 3) (thickness 0.3))))')
    for pad in [str(n) for n in range(1, 201)] + [str(n) for n in range(301, 401)]:
        x, y = cm_pad_lokal(pad)
        groesse = "0.7 0.2" if int(pad) <= 200 else "0.2 0.7"
        L.append(f'(pad "{pad}" smd rect (at {f(x)} {f(y)}) (size {groesse}) (layers "F.Cu" "F.Paste" "F.Mask"))')
    for hx, hy in ((0.07, 0), (33.07, 0), (0.07, -47.95), (33.07, -47.95)):   # Radxa-DXF: 33,00 × 47,95, +0,07 zu den Steckern
        L.append(f'(pad "" np_thru_hole circle (at {hx} {hy}) (size 2.7 2.7) (drill 2.7) (layers "*.Cu" "*.Mask"))')
    import modelle
    modul = modelle.modul_radxa(jx0 + 9.8)
    inhalt = _fp_kopf(FP_CM, "Radxa CM5 (RK3588S) auf 3× Hirose DF40C-100DS-0.4V(51) (1,5 mm), Pads 0,2 × 0,7 mm, "
                      "Raster 0,4 mm; Geometrie gegen Radxa-CM5-DXF und Bestückungsplan geprüft (05.12.2026); 4× NPTH Ø 2,7",
                      "Radxa CM5 RK3588S DF40", ref_y=5.0, wert_y=6.5) + L + \
        ['(embedded_fonts no)', _modell(modul), ")"]
    (d / f"{FP_CM}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


def erzeuge_footprints():
    from teile_haupt import footprints_eigen
    d = PROJ / f"{FP_LIB}.pretty"
    d.mkdir(exist_ok=True)
    erzeuge_cm(d)
    footprints_eigen(d)


# =============================================================================
#  Projektdateien (4 Lagen)
# =============================================================================
NETZKLASSEN = (  # Name, Bahn, Abstand, Muster
    ("Default", 0.15, 0.15, []),
    ("GND", 0.3, 0.13, ["GND"]),
    ("USB_90R", 0.28, 0.15, ["USB_D*", "USB_H0_D*", "USB_H1_D*", "USB3_*"]),
    ("PCIE_85R", 0.30, 0.15, ["PCIE_*_TX_*", "PCIE_*_RX_*", "PCIE_*_CLK_*", "M2?_TX_*"]),
    ("MIPI_100R", 0.25, 0.15, ["CSI_*"]),
    ("GMSL_100R", 0.25, 0.15, ["CAM?_RX?_*", "CAM?_[ABCM]_*", "GMSL_SIO*", "CAM?_KOAX_SIG", "CAM?_KOAX_ABS"]),
    ("KOAX_50R", 0.36, 0.35, ["CAM?_KOAX"]),                  # 50 Ω Mikrostreifen L1 über L2 (wie Kameraplatine)
    ("Eingang", 0.6, 0.15, ["VIN_SCHUTZ", "LTC_SENSE"]),
    ("Eingang_HV", 0.6, 0.3, ["KL30", "LTC_SRC", "TVS_M"]),      # bis 125 V (Impulse) / 101 V für 0,4 s (Load Dump)
    # 1V0_GMSL/1V8_GMSL (MAX96724 VDD bis ca. 0,7 A bei 0,95–1,05 V, VDD18 bis ca. 0,33 A) bis 07.12.2026 in Default:
    # 0,15 mm: 27 mV Abfall von L7 bis zum Kern bei 0,7 A (kicad-happy TW-001). Jetzt Leistung; verlegt wird sie wie alle
    # Leistungsnetze mit 0,3 mm (routing_haupt, DSN): 12,5 mV (simulation/spannungsabfall/bahn_abfall.py, 07.12.2026).
    ("Leistung", 0.4, 0.15, ["5V_SYS", "3V3_*", "VCAP", "SW_*", "PUF_LX", "CAM?_VBUS", "LUEFTER_5V", "POC_VIN", "POC_12V", "POC_SW",
                                  "CAM?_POC", "CAM?_POC_L", "1V0_GMSL", "1V8_GMSL"]),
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
                      "Capacitor_Tantalum_SMD", "Fuse"})
    zeilen = ["(fp_lib_table", "  (version 7)",
              f'  (lib (name "{FP_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{FP_LIB}.pretty")(options "")(descr "Projektbibliothek {TITEL}"))']
    for lib in fp_libs:
        zeilen.append(f'  (lib (name "{lib}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{lib}.pretty")(options "")(descr ""))')
    zeilen.append(")")
    (PROJ / "fp-lib-table").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    zeilen = ["(sym_lib_table", "  (version 7)"]
    for lib in ["Device", "Connector", "Connector_Generic", "Connector_Generic_MountingPin", "Jumper", "Mechanical",
                "Power_Protection", "power", "Diode", "Power_Management", "Transistor_FET", "Regulator_Switching",
                "Regulator_Linear", "Switch", "Sensor_Motion", "RF_GPS", "Audio", "MCU_ST_STM32G0", "Interface_USB"]:
        zeilen.append(f'  (lib (name "{lib}")(type "KiCad")(uri "${{KICAD10_SYMBOL_DIR}}/{lib}.kicad_sym")(options "")(descr ""))')
    zeilen.append(f'  (lib (name "{FP_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{FP_LIB}.kicad_sym")(options "")(descr "Projektsymbole"))')
    zeilen.append(")")
    (PROJ / "sym-lib-table").write_text("\n".join(zeilen) + "\n", encoding="utf-8")


# =============================================================================
#  Schaltplan (ein Blatt A0, Symbole gruppenweise, Verbindungen über globale Labels)
# =============================================================================
GRUPPEN = ["Modul", "Eingang", "3V3_AO", "5V", "Nachlauf", "3V3", "PoC", "Wachhalter", "Beschleunigung", "Bedienung",
           "GMSL", "Kamera 1", "Kamera 2", "Kamera 3", "M.2 SSD", "M.2 WLAN", "GPS", "Audio", "Lüfter", "Mechanik", "Flags"]
GRUPPEN_TITEL = {
    "Modul": "Radxa CM5 (RK3588S) – U13A / U13B / J1 (GPIO_VREF = 3,3 V; VCC_SYSIN = 5V_SYS 4,9 V)",
    "Eingang": "Bordnetz 12 V: TVS +111/−22 V, LTC4368-1 (Load Dump > 40 V trennen, Verpolung), TVS 40 V, 2 × 22 µF Hybrid, Spannungsmessung",
    "3V3_AO": "Dauerversorgung 3V3_AO (LM2936, 15 µA) aus VIN_SCHUTZ oder 5V_SYS (Dioden-ODER, hält im Nachlauf)",
    "5V": "5V_SYS 4,86 V / 8 A (LT8645S synchron, 940 kHz), abschaltbar durch den Wachhalter",
    "Nachlauf": "Nachlauf: MAX38888 + Superkondensator 2,7 V (hält 5V_SYS bei Ausfall auf 4,08 V)",
    "3V3": "3,3 V: SSD (TPS62933 3 A), WLAN und System (TLV62569 2 A)",
    "Wachhalter": "Wachhalter STM32G030K6 (immer an): Bordspannung, Zündung, Kameras, CM5 ein/aus",
    "Beschleunigung": "Beschleunigungssensor LIS3DH (I2C2 des Wachhalters, INT1 weckt)",
    "Bedienung": "Service: Taster, Debug-UART, USB-C OTG mit USB 3.0 (Maskrom-Flashen, Daten), FUSB302",
    "GMSL": "GMSL2-Deserialisierer MAX96724 (3 Kameras, 6 Gbit/s) -> CSI 4 Lanes",
    "Kamera 1": "Kamera 1 (Front): USB-C oder FAKRA-Koax (Kabel umstecken), Steckerlage- und Kabel-Umschalter, PoC-eFuse",
    "Kamera 2": "Kamera 2 (Innenraum): USB-C oder FAKRA-Koax (Kabel umstecken), Steckerlage- und Kabel-Umschalter, PoC-eFuse",
    "Kamera 3": "Kamera 3 (Heck): USB-C oder FAKRA-Koax (Kabel umstecken), Steckerlage- und Kabel-Umschalter, PoC-eFuse",
    "PoC": "Koaxspeisung POC_12V 12,3 V (TPS61175-Aufwärtswandler aus 5V_SYS, 1,17 MHz) für die FAKRA-Buchsen; OVLO 14,9 V",
    "M.2 SSD": "M.2 M-Key (NVMe, PCIe-Lane A)",
    "M.2 WLAN": "M.2 E-Key (WLAN/BT, PCIe-Lane B + USB 2.0 Host 0)",
    "GPS": "GPS u-blox MAX-M10S, aktive Antenne über U.FL",
    "Audio": "Audio-Codec ES8388, externes Elektret-Mikrofon (3,5 mm)",
    "Lüfter": "Lüfter 4-pol. (5 V schaltbar durch den Wachhalter, PWM Open-Drain, Tacho)",
    "Mechanik": "Befestigung, Passermarken",
    "Flags": "ERC-Markierungen",
}


def schaltplan_lage(T, syms):
    rechts_max = 1160.0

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
    for t in [t for t in T if t.gruppe == "Modul"]:
        x0, y0, x1, y1 = huelle(t)
        t.sch = (round((25.4 - x0) / 2.54) * 2.54, round((63.5 - y0) / 2.54) * 2.54, 0)
        titel.append((GRUPPEN_TITEL["Modul"], (25.4, 58.42)))
        x_start = 25.4 + (x1 - x0) + 12.7
    x, y, zeile_h = x_start, 58.42, 0.0
    for gr in GRUPPEN:
        teile = [t for t in T if t.gruppe == gr and gr != "Modul"]
        if not teile:
            continue
        breite = sum(huelle(t)[2] - huelle(t)[0] for t in teile[:3])
        if x + max(min(breite, 120), len(GRUPPEN_TITEL.get(gr, gr)) * 2.4) > rechts_max:
            y += zeile_h + 5.08
            x, zeile_h = x_start, 0.0
        titel.append((GRUPPEN_TITEL.get(gr, gr), (x, y)))
        titel_ende = x + len(GRUPPEN_TITEL.get(gr, gr)) * 2.4
        zeile_start = y
        for t in teile:
            x0, y0, x1, y1 = huelle(t)
            w, h = x1 - x0, y1 - y0 + 6.35
            if x + w > rechts_max:
                y += zeile_h + 5.08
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
    sp.text("Hauptplatine der Dashcam: Radxa CM5 (RK3588S), drei Kameras über USB-C-Kabel mit GMSL2 (eigene Belegung, KEIN USB), "
            "NVMe-SSD, WLAN-Karte, GPS, Beschleunigungssensor, Mikrofon, Lüfter (siehe KONZEPT.md).\n"
            "Bordnetz 12 V (Kl. 30 / Kl. 15) mit Verpolschutz; 5V_SYS 4,9 V versorgt das Modul direkt (VCC_SYSIN 3,6–5,2 V). "
            "Bei Stromausfall hält der MAX38888 5V_SYS aus dem Superkondensator auf 4,08 V, bis die Dateien geschlossen sind.\n"
            "Pegel: I2S0, I2C8, GMSL-Steuerung = 1,8 V; PCIe-Steuerung, I2C7, UART2/5, Lüfter, Umschalter = 3,3 V (GPIO_VREF = 3,3 V).",
            (25.4, 30.48), size=1.8, just="left top")
    teile = [sym.raw for sym in syms.values()]
    sym_inst = [B.symbol_instanz(t, syms[t.lib]) for t in T]
    tb = (f'(title_block (title {q(TITEL)}) (date {q(DATUM)}) (rev {q(STAND)}) '
          f'(comment 1 "Radxa CM5 (RK3588S) auf 3x DF40C-100DS-0.4V(51), 1,5 mm") '
          f'(comment 2 "12 V Bordnetz, LT8645S 8 A, MAX38888-Nachlauf, MAX96724 GMSL2") '
          f'(comment 3 "4 Lagen JLC04161H-7628, Impedanz: MIPI/GMSL 100 Ohm, PCIe 85 Ohm, USB 90 Ohm"))')
    inhalt = ["(kicad_sch (version 20250114) (generator \"eeschema\") (generator_version \"10.0\")",
              f"(uuid {q(B.ROOT_UUID)})", '(paper "A0")', tb,
              "(lib_symbols", *teile, ")", *sp.el, *sym_inst,
              '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
    (PROJ / f"{PROJEKT}.kicad_sch").write_text("\n".join(inhalt) + "\n", encoding="utf-8")
    if unten > 830:
        print(f"WARNUNG: Schaltplan reicht bis y = {unten:.0f} mm (A0 = 841 mm)")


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
        (netz_von("U1", "78") == "CM_3V3", "GPIO_VREF (U13A 78) muss auf CM_3V3 liegen"),
        (all(netz_von("U1", str(p)) == "5V_SYS" for p in (77, 79, 81, 83, 85, 87)), "VCC_SYSIN auf allen 6 Pins"),
        (not ({"KL30", "VIN_SCHUTZ", "KL15"} & {netz_von("U1", p) for p in [str(i) for i in range(1, 201)] + [str(i) for i in range(301, 401)]}),
         "Bordnetz darf nie direkt am Modul liegen"),
    ]
    for ok, text in regeln:
        if not ok:
            fehler.append("REGEL: " + text)
    # Modul-Signale gegen die Radxa-Pinliste
    zeilen = []
    for (st, p), netz in sorted(CM_SIGNALE.items(), key=lambda x: (x[0][0], x[0][1])):
        zeilen.append(f"{st:3s} {p:3d}  {PINS_CM[st][str(p)][0]:32s} {PINS_CM[st][str(p)][1]:14s} -> {netz}")
    (PROJ / "ausgabe").mkdir(exist_ok=True)
    (PROJ / "ausgabe" / "modul-pins.txt").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    print(f"Netze: {len(soll)} Soll, {len(nets)} in der Netzliste; Modul-Signale: {len(CM_SIGNALE)}")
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
