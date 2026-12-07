# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dashcam-Kamera-Adapterplatine – Teile (Entwurf 2, 06.12.2026: USB-C UND Koax, automatische Umschaltung).

Quellen: ../../../recherche/max96724_max96717.md, MAX96717 Datenblatt Rev 7 (Tab. 12 CFG1), ADI GMSL2-Leitfaden
(Koax-Abschluss, PoC), TI HD3SS3212 (RBIAS 1 k), TI TPS62933.

USB-C:  VBUS 5 V ─ TVS ─ Ferrit ─ Q3 (P-MOSFET als Diode) ─┐
Koax:   Mitte ─ 560 nH ─ 22 µH∥5k1 ─ POC_KAM ─ D2 (Si) ───┴─ VIN_KAM ─ TPS62933 → 3V3_KAM ─┬─ TLV62569 → 1V2_KAM
                                                                                          └─ AP2112K → 1V8_KAM
5 V an USB-C -> Q1/Q2: Umschalter auf USB-C, CFG1 = STP; sonst Umschalter auf Koax, CFG1 = Koax (beim Einschalten
gelatcht). Keine Lötbrücken: die Einbauposition ergibt sich aus der Buchse an der Hauptplatine.
"""
import basis as B
from basis import Teil
import teile_haupt as TH
from teile_haupt import SMD_TEILE, smd, Sammler, rechteck, C0402, C0603, C0805, R0402, P, PI, IN, OUT, BI

SMD_TEILE.update({
    "MAX96717": ("C7528388", "MAX96717GTJ/VY+T", "Analog Devices", 0.8),
    "AP2112K18": ("C176944", "AP2112K-1.8TRG1", "Diodes Inc.", 1.1),
    "FPC22": ("C597981", "FH12-22S-0.5SH(55)", "Hirose (HRS)", 2.0),
    "TVS5V": ("C46956403", "SMF5.0A", "", 1.1),
})

FP_MAX96717 = "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.1x3.1mm"
FP_FPC22 = "Connector_FFC-FPC:Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal"


def bauteile():
    T = []
    # ---------------- Buchsen: USB-C und FAKRA, automatische Umschaltung ----------------
    S = Sammler(T, "Buchse")
    T.append(Teil("J1", "Connector:USB_C_Receptacle", "Kabel zur Hauptplatine (USB-C)",
                  "Connector_USB:USB_C_Receptacle_Amphenol_12401610E4-2A",
                  {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
                   "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
                   "A2": "USBC_TX1_P", "A3": "USBC_TX1_N", "B2": None, "B3": None,
                   "A10": None, "A11": None, "B10": None, "B11": None,
                   "A5": None, "B5": None, "A6": None, "A7": None, "B6": None, "B7": None,
                   "A8": "KENNUNG", "B8": "KENNUNG", "SH": "GND"}, "Buchse",
                  bem="USB-C 24-pol. (Amphenol 12401610E4#2A), EIGENE BELEGUNG: GMSL2 + 5 V, kein USB",
                  beschr="TX1 = GMSL2 STP (kommt je nach Steckerlage an RX1 oder RX2 der Hauptplatine an); CC/D± offen",
                  **smd("USBC24")))
    T.append(Teil("J4", "Connector:Conn_Coaxial", "Kabel zur Hauptplatine (Koax)", f"{B.FP_LIB}:{TH.FP_FAKRA}",
                  {"1": "KOAX", "2": "GND"}, "Buchse",
                  bem="FAKRA-Randbuchse Kinghelm KH-FAKRA-Z-CB (Codierung Z), Kante genau an der Footprint-Linie",
                  beschr="GMSL2 Koax 50 Ω + Versorgung über das Koaxkabel (PoC 12 V von der Hauptplatine)", **smd("FAKRA")))
    S.R("R1", "10k", "KENNUNG", "GND", "Kennung USB-Kamera (mit 10 k Pull-up der Hauptplatine: 1,65 V); Einbauort = Buchse der Hauptplatine")
    # Umschalter: A = Serialisierer (über C1/C2), B = USB-C TX1, C = Koax. Polarität am Umschalter für ein
    # kreuzungsfreies Layout getauscht (A0p/B0p/C0p = N-Leitung): passiver Schalter, Paarzuordnung bleibt erhalten.
    S.C("C1", "100n", "GMSL_A_P", "GMSL_SIO_P", "Koppel-C SIOP (Datenblatt: 0,1 µF, < 500 mil vom Pin); Pad 1 zum Umschalter", "C100n0402", C0402)
    S.C("C2", "100n", "GMSL_A_N", "GMSL_SIO_N", "Koppel-C SION; Pad 1 zum Umschalter", "C100n0402", C0402)
    T.append(Teil("U5", f"{B.FP_LIB}:HD3SS3212", "HD3SS3212", f"{B.FP_LIB}:DHVQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
                  {"1": None, "2": "GND", "3": "GMSL_A_N", "4": "GMSL_A_P", "5": "GND", "6": "3V3_KAM",
                   "7": None, "8": None, "9": "MUX_SEL", "10": None, "11": "GND", "12": None, "13": None,
                   "14": "KOAX_SIG", "15": "KOAX_ABS", "16": None, "17": None, "18": "USBC_TX1_P",
                   "19": "USBC_TX1_N", "20": "GND", "21": "GND"}, "Buchse",
                  bem="2:1-Differenzschalter 8 GHz, DHVQFN-20; OEn = GND; SEL low = B (USB-C), high = C (Koax)",
                  beschr="Kabelwahl: 5 V an USB-C -> USB-C, sonst Koax (automatisch, ohne Löten)", **smd("HD3SS3212")))
    S.C("C15", "100n", "3V3_KAM", "GND", "HD3SS3212 VCC", "C100n0402", C0402)
    S.R("R23", "1k", "GMSL_A_P", "GND", "Vorspannung Umschalter (TI: Koppel-C beidseitig -> RBIAS 1 k)")
    S.R("R24", "1k", "GMSL_A_N", "GND", "Vorspannung Umschalter")
    # Koax (ADI GMSL2-Leitfaden): SIOP -> 100 nF -> Koax; SION -> 100 nF (C2) + 49,9 Ω -> GND
    S.C("C14", "100n", "KOAX", "KOAX_SIG", "Koax-Koppel-C 50 V (sperrt die 12-V-Versorgung des Kabels)", "C100n50V_0402", C0402)
    S.R("R8", "49R9", "KOAX_ABS", "GND", "Koax-Abschluss der SION-Seite (zusammen mit C2: 100 nF + 49,9 Ω)")
    # Versorgung über das Koaxkabel (PoC wie ADI-EVK): 560 nH an der Leitung, dann 22 µH ∥ 5,1 k
    S.L("L3", "560nH", "KOAX", "POC_L", "PoC-Drossel Leitungsseite 560 nH 0402 (300 mA)", "Inductor_SMD:L_0402_1005Metric", "L560n")
    S.L("L4", "22µH", "POC_L", "POC_KAM", "PoC-Drossel 22 µH 1210", "Inductor_SMD:L_1210_3225Metric", "L22u_POC")
    S.R("R3", "5k1", "POC_L", "POC_KAM", "Parallelwiderstand zur 22-µH-Drossel (glättet die Impedanz über 2 MHz … 3 GHz)")
    S.C("C12", "100n", "POC_KAM", "GND", "PoC-Abblockung 50 V", "C100n", C0603)
    S.C("C13", "10n", "POC_KAM", "GND", "PoC-Abblockung HF", "C10n", C0402)
    S.R("R2", "100k", "POC_KAM", "GND", "Ableitwiderstand PoC (Gate von Q3 definiert low ohne Koaxstrom)")
    T.append(Teil("D2", "Diode:1N4007", "M7", "Diode_SMD:D_SMA", {"1": "VIN_KAM", "2": "POC_KAM"}, "Buchse",
                  bem="Si-Gleichrichter 1 A SMA (Kathode = Pad 1); kein Schottky: dessen Sperrstrom würde bei Hitze "
                      "eine Koaxspeisung vortäuschen", beschr="Weiche: Koax-Speisung -> VIN_KAM", **smd("M7")))
    # USB-C-Speisung: TVS, Ferrit, P-MOSFET als verlustarme Diode (sperrt, sobald Koaxspeisung anliegt)
    T.append(Teil("D1", "Device:D_TVS", "SMF5.0A", "Diode_SMD:D_SOD-123F", {"1": "VBUS", "2": "GND"}, "Buchse",
                  bem="TVS 5 V unidirektional, SOD-123FL (Kathode = Pad 1)", beschr="Überspannungsschutz VBUS",
                  **smd("TVS5V")))
    S.FB("FB1", "VBUS", "VBUS_F", "Ferrit Eingang (hält Wandlerstörungen vom Kabel fern)")
    S.C("C3", "10u", "VBUS_F", "GND", "VBUS Puffer (nur 5 V)", "C10u", C0603)
    T.append(Teil("Q3", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23",
                  {"1": "POC_KAM", "2": "VIN_KAM", "3": "VBUS_F"}, "Buchse",
                  bem="P-MOSFET 30 V SOT-23 als Diode: Body-Diode VBUS_F -> VIN_KAM, Kanal leitet bei Gate = 0 V",
                  beschr="Weiche: USB-C-Speisung -> VIN_KAM; Gate an POC_KAM: liegt Koaxspeisung an, sperrt Q3 (Ugs ≥ 0)",
                  **smd("AO3401A")))
    # Erkennung: 5 V an USB-C -> Q1 zieht SEL auf low (B = USB-C), Q2 schaltet R14 zu (CFG1 = STP)
    S.R("R26", "10k", "VBUS", "VBUS_ERK", "Teiler VBUS-Erkennung oben (5 V -> 4,1 V am Gate)")
    S.R("R27", "47k", "VBUS_ERK", "GND", "Teiler unten; hält das Gate auch bei Sperrstrom von Q3 unter 0,3 V")
    S.NFET("Q1", "VBUS_ERK", "MUX_SEL", "SEL low bei 5 V an USB-C (Umschalter auf B = USB-C)")
    S.NFET("Q2", "VBUS_ERK", "CFG1_UNTEN", "CFG1-Unterteil R14 zuschalten bei 5 V an USB-C (STP), sonst offen (Koax)")
    S.R("R25", "100k", "3V3_KAM", "MUX_SEL", "SEL high ohne USB-C-Speisung (Umschalter auf C = Koax)")
    S.C("C4", "10u", "VIN_KAM", "GND", "VIN_KAM Puffer (bis 12 V)", "C10u25", C0805)

    # ---------------- Versorgung ----------------
    S = Sammler(T, "Versorgung")
    T.append(Teil("U2", "Regulator_Switching:TPS62933", "TPS62933", "Package_TO_SOT_SMD:SOT-583-8",
                  {"1": "GND", "2": None, "3": "VIN_KAM", "4": "GND", "5": "SW_3V3", "6": "BST_3V3", "7": "SS_3V3", "8": "FB_3V3"},
                  "Versorgung", bem="Buck 3,8–30 V, 3 A, SOT-583; RT an GND = 1,2 MHz, EN offen = ein",
                  beschr="3V3_KAM aus VIN_KAM (USB-C 4,3–5 V oder Koax ca. 11 V): Sensormodul, VDDIO, 1V2- und 1V8-Regler",
                  **smd("TPS62933")))
    S.C("C5", "10u", "VIN_KAM", "GND", "Buck-Eingang 25 V", "C10u25", C0805)
    S.C("C16", "100n", "VIN_KAM", "GND", "Buck-Eingang HF", "C100n", C0603)
    S.C("C17", "100n", "BST_3V3", "SW_3V3", "Bootstrap", "C100n0402", C0402)
    S.C("C18", "22n", "SS_3V3", "GND", "Soft-Start 3,2 ms", "C22n", C0402)
    S.L("L1", "2,2µH", "SW_3V3", "3V3_KAM", "Speicherdrossel 2,2 µH (1,2 MHz; Welligkeit 0,9 A bei 12 V)",
        "Inductor_SMD:L_1008_2520Metric", "L2u2")
    S.R("R4", "47k", "3V3_KAM", "FB_3V3", "FB oben: 0,8 V · (1 + 47/15) = 3,31 V")
    S.R("R5", "15k", "FB_3V3", "GND", "FB unten")
    S.C("C6", "22u", "3V3_KAM", "GND", "Buck-Ausgang", "C22u0805", "Capacitor_SMD:C_0805_2012Metric")
    S.C("C7", "22u", "3V3_KAM", "GND", "Buck-Ausgang", "C22u0805", "Capacitor_SMD:C_0805_2012Metric")
    T.append(Teil("U3", "Regulator_Switching:TLV62569DBV", "TLV62569", "Package_TO_SOT_SMD:SOT-23-5",
                  {"1": "3V3_KAM", "2": "GND", "3": "SW_1V2", "4": "3V3_KAM", "5": "FB_1V2"}, "Versorgung",
                  bem="Buck 2,5–5,5 V, 2 A, SOT-23-5", beschr="1V2_KAM aus 3V3_KAM: VDD 0,95–1,26 V (≥ 0,4 A bei 4 × 2,5 Gbit/s); "
                  "FB 0,6 V · (1 + 10/10) = 1,20 V", **smd("TLV62569")))
    S.L("L2", "2,2µH", "SW_1V2", "1V2_KAM", "Speicherdrossel 2,2 µH", "Inductor_SMD:L_1008_2520Metric", "L2u2")
    S.R("R6", "10k", "1V2_KAM", "FB_1V2", "FB oben")
    S.R("R7", "10k", "FB_1V2", "GND", "FB unten")
    S.C("C8", "10u", "3V3_KAM", "GND", "Buck-Eingang", "C10u", C0603)
    S.C("C9", "10u", "1V2_KAM", "GND", "Buck-Ausgang", "C10u", C0603)
    S.C("C10", "10u", "1V2_KAM", "GND", "Buck-Ausgang", "C10u", C0603)
    T.append(Teil("U4", "Regulator_Linear:AP2112K-1.8", "AP2112K-1.8", "Package_TO_SOT_SMD:SOT-23-5",
                  {"1": "3V3_KAM", "2": "GND", "3": "3V3_KAM", "4": None, "5": "1V8_KAM"}, "Versorgung",
                  bem="LDO 1,8 V 600 mA, SOT-23-5", beschr="1V8_KAM: VDD18 (53 mA)", **smd("AP2112K18")))
    S.C("C11", "1u", "1V8_KAM", "GND", "LDO-Ausgang", "C1u", C0603)

    # ---------------- Serialisierer ----------------
    S = Sammler(T, "Serialisierer")
    T.append(Teil("U1", f"{B.FP_LIB}:MAX96717", "MAX96717", FP_MAX96717,
                  {"1": "SER_PWDN_N", "2": None, "3": "SER_CFG0", "4": "SER_CFG1", "5": "SENSOR_SDA",
                   "6": "SENSOR_SCL", "7": None, "8": "SER_X1", "9": "SER_X2", "10": "SER_XRES", "11": "1V8_KAM",
                   "12": "GMSL_SIO_P", "13": "GMSL_SIO_N", "14": "SER_CAPVDD", "15": "1V2_KAM", "16": "3V3_KAM",
                   "17": "TASTER", "18": "LED",
                   # CSI: Netznamen = Sensor-Lanes. Für ein kreuzungsarmes Layout umgeordnet und JEDES Paar
                   # (auch der Takt) verpolt -> Register: phy1/phy2_lane_map (Ser-Lane 0←S3, 1←S2, 2←S0, 3←S1),
                   # phy1_pol_map = 0b011, phy2_pol_map = 0b111 (Datenblatt Abb. 27, MIPI_RX4/5). S3 läuft über L4.
                   "19": "CSI_D0_N", "20": "CSI_D0_P", "21": None, "22": None,
                   "23": "CSI_D1_N", "24": "CSI_D1_P", "25": "CSI_D3_N", "26": "CSI_D3_P", "27": "CSI_CLK_N",
                   "28": "CSI_CLK_P", "29": "CSI_D2_N", "30": "CSI_D2_P", "31": "SENSOR_EN", "32": None, "33": "GND"},
                  "Serialisierer",
                  bem="GMSL2-Serialisierer 6 Gbit/s, TQFN-SW-32 5×5 (T3255Y-8; EP-Maß PRÜFEN gegen 90-100067)",
                  beschr="CSI 4 Lanes (bis 2,5 Gbit/s/Lane, umgeordnet + verpolt, siehe Kommentar) -> GMSL2; I2C-Hauptport (MFP9/10) = Sensorbus, wird vom "
                         "MAX96724 über den Rückkanal bedient; MFP3 = Taster (Pin 17), MFP4 = LED (Pin 18): beide unten an der Ostseite, zur Taster/LED-Buchse an der Ostkante, MFP7 = Sensor-Enable (Reset: Eingang, 1 MΩ nach GND)",
                  **smd("MAX96717")))
    # Entkopplung (Tab. 3): VDD18, VDD, VDDIO je 10 nF + 100 nF + 10 µF; CAP_VDD 100 nF + 10 µF (Pflicht, nicht speisen)
    nr = 20
    for netz, klein in (("1V8_KAM", ("10n", "100n")), ("1V2_KAM", ("10n", "100n")), ("3V3_KAM", ("10n", "100n")),
                        ("SER_CAPVDD", ("100n",))):
        for w in klein:
            S.C(f"C{nr}", w, netz, "GND", f"{netz} HF direkt am Pin", "C10n" if w == "10n" else "C100n0402", C0402)
            nr += 1
        S.C(f"C{nr}", "10u", netz, "GND", f"{netz} Puffer", "C10u", C0603)
        nr += 1
    T.append(Teil("Y1", "Device:Crystal_GND24", "25 MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
                  {"1": "SER_X1", "2": "GND", "3": "SER_X2", "4": "GND"}, "Serialisierer",
                  bem="Quarz 25 MHz Grundton, ±200 ppm gesamt, CL 10 pF, 3225 4-Pad", beschr="Referenztakt MAX96717",
                  **smd("XTAL25")))
    S.C("C40", "12p", "SER_X1", "GND", "Lastkapazität (CL 10 pF; PRÜFEN)", "C12p", C0402)
    S.C("C41", "12p", "SER_X2", "GND", "Lastkapazität (PRÜFEN)", "C12p", C0402)
    S.R("R10", "402", "SER_XRES", "GND", "XRES 402 Ω ±1 % (Datenblatt)")
    S.R("R11", "68k1", "3V3_KAM", "SER_CFG0", "CFG0 oben (von VDDIO): 68,1 k")
    S.R("R12", "32k4", "SER_CFG0", "GND", "CFG0 unten: 32,4 k -> I2C, Quarz, Adresse 0x80 (7 Bit 0x40)")
    S.R("R13", "56k2", "3V3_KAM", "SER_CFG1", "CFG1 oben: 56,2 k (allein = 100 % = Koax)")
    S.R("R14", "44k2", "SER_CFG1", "CFG1_UNTEN", "CFG1 unten über Q2: mit USB-C-Speisung 44 % = STP 6 Gbit/s Pixel, ohne (Q2 offen) 100 % = Koax 6 Gbit/s Pixel (Tab. 12)")
    S.R("R15", "10k", "3V3_KAM", "SER_PWDN_N", "PWDNB: Freigabe nach dem Hochlaufen (RC ca. 1 ms)")
    S.C("C42", "100n", "SER_PWDN_N", "GND", "PWDNB-Verzögerung", "C100n0402", C0402)

    # ---------------- Sensor (FPC) ----------------
    S = Sammler(T, "Sensor")
    fpc = {"1": "GND", "2": "CSI_D0_N", "3": "CSI_D0_P", "4": "GND", "5": "CSI_D1_N", "6": "CSI_D1_P", "7": "GND",
           "8": "CSI_CLK_N", "9": "CSI_CLK_P", "10": "GND", "11": "CSI_D2_N", "12": "CSI_D2_P", "13": "GND",
           "14": "CSI_D3_N", "15": "CSI_D3_P", "16": "GND", "17": "SENSOR_EN", "18": "SENSOR_IO1", "19": "GND",
           "20": "SENSOR_SCL", "21": "SENSOR_SDA", "22": "3V3_KAM", "MP": "GND"}
    T.append(Teil("J2", "Connector_Generic_MountingPin:Conn_01x22_MountingPin", "IMX585-Modul", FP_FPC22, fpc, "Sensor",
                  bem="FPC 22-pol. 0,5 mm ZIF, Kontakte unten (wie Pi-CMIO); Pi-Kamerabelegung 4 Lanes (bestätigt, CMIO-Schaltplan)",
                  beschr="Sensormodul (Innomaker CAM-IMX585 oder StarlightEye V2): 3,3 V, I2C 3,3 V (0x1A), Pin 17 = CAM_EN", **smd("FPC22")))
    S.R("R16", "2k2", "3V3_KAM", "SENSOR_SCL", "Sensor-I2C Pull-up (falls das Modul keinen hat)")
    S.R("R17", "2k2", "3V3_KAM", "SENSOR_SDA", "Sensor-I2C Pull-up")
    S.R("R18", "100k", "SENSOR_EN", "GND", "Sensor aus, bis der Serialisierer MFP7 setzt")
    S.R("R19", "100k", "SENSOR_IO1", "GND", "FPC-Pin 18 (LED/GPIO des Moduls) definiert low")
    S.C("C43", "10u", "3V3_KAM", "GND", "Puffer am FPC-Stecker", "C10u", C0603)

    # ---------------- Taster + LED (Innenraum) ----------------
    S = Sammler(T, "Bedienung")
    T.append(Teil("J3", f"{B.FP_LIB}:Stecker_4", "Taster/LED", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
                  {"1": "TASTER_EXT", "2": "GND", "3": "LED_A", "4": "GND", "MP": "GND"}, "Bedienung",
                  bem="JST-SH 4-pol. (SM04B-SRSS-TB): Ereignistaste und LED am Gehäuse der Innenraumkamera",
                  beschr="1 Taster (nach GND), 2 GND, 3 LED-Anode (680 Ω eingebaut), 4 GND", **smd("JST4_SM")))
    S.R("R20", "10k", "3V3_KAM", "TASTER", "Taster Pull-up (MFP3 = GPIO3 als Eingang; Grundzustand hochohmig, 1 MΩ nach GND)")
    S.R("R21", "1k", "TASTER_EXT", "TASTER", "Schutzwiderstand Taster (ESD vom Gehäusekabel)")
    S.C("C44", "100n", "TASTER", "GND", "Taster entprellen", "C100n0402", C0402)
    S.R("R22", "680", "LED", "LED_A", "LED-Vorwiderstand (3,3 V, ca. 2 mA)")

    # ---------------- Mechanik, Flags ----------------
    for i in range(1, 5):
        T.append(Teil(f"H{i}", "Mechanical:MountingHole_Pad", "M2", "MountingHole:MountingHole_2.2mm_M2_Pad",
                      {"1": "GND"}, "Mechanik", in_bom=False, bem="Befestigung M2, Pad auf GND (Gehäuse)"))
    for i, net in enumerate(("GND", "VIN_KAM", "3V3_KAM", "1V2_KAM")):
        T.append(Teil(f"#FLG0{i + 1}", "power:PWR_FLAG", "PWR_FLAG", "", {"1": net}, "Flags", in_bom=False,
                      bem="ERC: Netz wird versorgt"))
    return T


def symbole():
    S = []
    S.append(rechteck("MAX96717", "U", FP_MAX96717, "GMSL2-Serialisierer 6 Gbit/s (Analog Devices MAX96717)",
                      [("11", "VDD18", PI), ("15", "VDD", PI), ("16", "VDDIO", PI), ("14", "CAP_VDD", P),
                       ("1", "PWDNB", IN), ("3", "MFP1/CFG0", BI), ("4", "MFP2/CFG1", BI), ("8", "X1/OSC", IN),
                       ("9", "X2", OUT), ("10", "XRES", P), ("7", "VREF", P), ("5", "MFP9/SDA", BI),
                       ("6", "MFP10/SCL", BI), ("2", "MFP0", BI), ("17", "MFP3", BI), ("18", "MFP4", BI),
                       ("21", "MFP5", BI), ("22", "MFP6", BI), ("31", "MFP7", BI), ("32", "MFP8", BI),
                       ("12", "SIOP", BI), ("13", "SION", BI), ("33", "EP/GND", PI)],
                      [("25", "D0P", IN), ("26", "D0N", IN), ("29", "D1P", IN), ("30", "D1N", IN),
                       ("19", "D2P", IN), ("20", "D2N", IN), ("23", "D3P", IN), ("24", "D3N", IN),
                       ("27", "CKP", IN), ("28", "CKN", IN)],
                      "https://www.analog.com/media/en/technical-documentation/data-sheets/max96717.pdf"))
    return S
