# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dashcam – Innenraum-Kameraplatine mit Display-Anschluss – Teile (Entwurf 1, 07.12.2026).

Kern = Kameraplatine Entwurf 2 (teile_kamera.bauteile(), unverändert importiert): MAX96717, Sensor-FPC, USB-C + FAKRA,
Stromweiche, Regler. Neu auf dieser Platine (nur aus dem USB-C-5-V-Zweig gespeist, bei Koaxbetrieb aus):

  VBUS ─ FB10 ─ 5V_UI ─┬─ TLV62569 → 3V3_UI ─┬─ ESP32-S3-WROOM-1 (USB 2.0 Full Speed an D+/D− der USB-C-Buchse)
                       │                     └─ FB11 → 3V3_DISP → Display-Stecker
                       ├─ TPS2051C (EN vom ESP32) → DISP_5V → Display-Stecker (Hintergrundbeleuchtung)
                       ├─ LEDs rot/grün/blau (je 2N7002, PWM vom ESP32)
                       └─ AO3401A (FAN_EN) → FAN_5V → Lüfterbuchse (PWM Open-Drain, Tacho)

Quellen (07.12.2026 gelesen): Espressif „ESP32-S3-WROOM-1 & WROOM-1U Datasheet v1.8“ (Tab. 1-1 Temperatur, Tab. 3-1 Pins,
Tab. 4-1 Strapping, Abb. 9-1 Beschaltung, EN: 10 kΩ + 1 µF), Nexperia PESD5V0F1BL-Q (Cd 0,4 pF typ./0,55 max.,
VRWM 5,5 V, IEC 61000-4-2 10 kV Kontakt, SOD882), Everlight ALS-PT19-315C/L177/TR8 (Pad 1 Kollektor, Pad 2 Emitter,
Lötflächen 0,8 × 0,8 im Raster 1,5), Displaytech DT035CTFT-IPS-SHB V1.1, TI TPS20xxC (SLVSAU6I).
Belegung des Waveshare-Steckers: Händlertabelle „15-pin Connector“ (Wiki war nicht abrufbar) – siehe LIESMICH.
"""
import basis as B
from basis import Teil
import teile_haupt as TH
from teile_haupt import SMD_TEILE, smd, Sammler, rechteck, C0402, C0603, R0402, P

SMD_TEILE.update({
    "ESP32S3": ("C2913197", "ESP32-S3-WROOM-1-N4", "Espressif", 3.25),
    "FPC24": ("C202112", "FH12-24S-0.5SH(55)", "Hirose (HRS)", 2.0),
    "GH15": ("C265027", "SM15B-GHS-TB(LF)(SN)", "JST", 4.05),
    "ESD_0F4": ("C7508780", "PESD5V0F1BL-QYL", "Nexperia", 0.48),
    "LICHT": ("C146233", "ALS-PT19-315C/L177/TR8", "Everlight", 0.6),
    "NTC10k": ("C52205390", "MNTC0402X103F3950FTB 10 kΩ 1 % B 3950 0402", "MetalLions", 0.5),
    "LED_ROT": ("C84263", "NCD0603R1", "Foshan NationStar", 0.6),
    "LED_GRUEN": ("C84267", "NCD0603G1", "Foshan NationStar", 0.6),
    "LED_BLAU": ("C84266", "NCD0603B1", "Foshan NationStar", 0.6),
})

FP_ESP = "RF_Module:ESP32-S3-WROOM-1"
FP_FPC24 = "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal"
FP_GH15 = "Connector_JST:JST_GH_SM15B-GHS-TB_1x15-1MP_P1.25mm_Horizontal"
FP_ESD = "Diode_SMD:D_SOD-882"
LED0603 = "LED_SMD:LED_0603_1608Metric"
FP_TP = "TestPoint:TestPoint_Pad_D1.0mm"

# Display-Stecker J10 (FFC 24-pol., 0,5 mm). Stromstifte spiegelsymmetrisch: ein verkehrt gestecktes Kabel legt 5 V nur
# auf GND (TPS2051C begrenzt), nie auf einen Signaleingang.
J10_BELEGUNG = {1: "GND", 2: "DISP_5V", 3: "DISP_5V", 4: "3V3_DISP", 5: "GND", 6: "DISP_AUX1", 7: "DISP_TP_SCL", 8: "GND",
                9: "DISP_TP_SDA", 10: "DISP_ID", 11: "DISP_TP_INT", 12: "DISP_CS", 13: "GND", 14: "DISP_MOSI",
                15: "DISP_SCLK", 16: "DISP_MISO", 17: "DISP_DC", 18: "GND", 19: "DISP_RST", 20: "DISP_BL",
                21: "DISP_TP_RST", 22: "GND", 23: "GND", 24: "GND"}
# Die Reihenfolge folgt der Pinreihe des Moduls (IO48 … IO9 an der Westseite, IO8/IO18/IO17/IO16 an der Nordseite):
# so laufen die Leitungen vom Stecker über die Reihenwiderstände kreuzungsfrei zum ESP32-S3.
# Waveshare „3.5inch Capacitive Touch LCD“ (SKU 29318), 15-pol. GH1.25: 1 VCC, 2 3V3, 3 GND, 4 MISO, 5 MOSI, 6 SCLK,
# 7 SD_CS, 8 LCD_CS, 9 LCD_DC, 10 LCD_RST, 11 LCD_BL, 12 TP_SDA, 13 TP_SCL, 14 TP_INT, 15 TP_RST
J11_BELEGUNG = {1: "3V3_DISP", 2: "3V3_DISP", 3: "GND", 4: "DISP_MISO", 5: "DISP_MOSI", 6: "DISP_SCLK",
                7: "DISP_AUX1", 8: "DISP_CS", 9: "DISP_DC", 10: "DISP_RST", 11: "DISP_BL", 12: "DISP_TP_SDA",
                13: "DISP_TP_SCL", 14: "DISP_TP_INT", 15: "DISP_TP_RST"}
# ESP32-S3-WROOM-1 (Tab. 3-1): Modulpin -> Netz. Nicht genannte Pins bleiben offen.
ESP_PINS = {
    1: "GND", 2: "3V3_UI", 3: "ESP_EN", 40: "GND", 41: "GND",
    4: "LICHT",          # IO4  ADC1_CH3  Helligkeitssensor
    5: "NTC",            # IO5  ADC1_CH4  Temperaturfühler
    6: "MESS_5V",        # IO6  ADC1_CH5  5V_UI / 2
    7: "LED_R",          # IO7
    8: "LED_G",          # IO15
    9: "ESP_AUX1",       # IO16
    10: "ESP_TP_SCL",    # IO17
    11: "ESP_TP_SDA",    # IO18
    12: "ESP_ID",        # IO8  ADC1_CH7  Display-Kennung
    13: "ESP_USB_DM",    # IO19 USB D−
    14: "ESP_USB_DP",    # IO20 USB D+
    17: "ESP_TP_INT",    # IO9
    18: "ESP_CS",        # IO10 FSPICS0
    19: "ESP_MOSI",      # IO11 FSPID
    20: "ESP_SCLK",      # IO12 FSPICLK
    21: "ESP_MISO",      # IO13 FSPIQ
    22: "ESP_DC",        # IO14
    23: "ESP_RST",       # IO21
    24: "ESP_BL",        # IO47
    25: "ESP_TP_RST",    # IO48
    27: "ESP_BOOT",      # IO0  Strapping (Pull-up intern): low beim Reset = Download
    31: "FAN_EN",        # IO38
    32: "FAN_PWM",       # IO39
    33: "FAN_TACHO_E",   # IO40
    34: "DISP_EN",       # IO41
    35: "LED_B",         # IO42
    36: "ESP_RXD0",      # GPIO44
    37: "ESP_TXD0",      # GPIO43
    38: "DISP_FLT_N",    # IO2
}
ESP_GPIO = {4: "IO4", 5: "IO5", 6: "IO6", 7: "IO7", 8: "IO15", 9: "IO16", 10: "IO17", 11: "IO18", 12: "IO8",
            13: "IO19", 14: "IO20", 17: "IO9", 18: "IO10", 19: "IO11", 20: "IO12", 21: "IO13", 22: "IO14",
            23: "IO21", 24: "IO47", 25: "IO48", 27: "IO0", 31: "IO38", 32: "IO39", 33: "IO40", 34: "IO41",
            35: "IO42", 36: "IO44 (RXD0)", 37: "IO43 (TXD0)", 38: "IO2"}
# Reihenwiderstände 33 Ω: ESP-Netz -> Stecker-Netz
REIHE = [("R110", "TP_RST"), ("R111", "BL"), ("R112", "RST"), ("R113", "DC"), ("R114", "MISO"), ("R115", "SCLK"),
         ("R116", "MOSI"), ("R117", "CS"), ("R118", "TP_INT"), ("R119", "TP_SDA"), ("R120", "TP_SCL"), ("R121", "AUX1")]
# Platzreihenfolge von West nach Ost (R122 = 1 kΩ der Kennung steht mit in der Reihe)
REIHE_PLATZ = ["R110", "R111", "R112", "R113", "R114", "R115", "R116", "R117", "R118", "R122", "R119", "R120", "R121"]


def kern_anpassen(T):
    """Kameraplatine Entwurf 2 -> Innenraumplatine: USB 2.0 an D+/D− der Buchse."""
    j1 = next(t for t in T if t.ref == "J1")
    j1.pins.update({"A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM"})
    j1.bem = "USB-C 24-pol. (Amphenol 12401610E4#2A), EIGENE BELEGUNG: GMSL2 + 5 V + USB 2.0 (D+/D−) für den Bildschirm"
    j1.beschr = "TX1 = GMSL2 STP; D+/D− = USB 2.0 vom CM5 (Host 1) zum ESP32-S3; VBUS 5 V bis 1 A; SBU = Kennung"
    return T


def bauteile_neu():
    T = []
    # ---------------- ESD an den GMSL-Leitungen ----------------
    S = Sammler(T, "Buchse")
    for ref, netz, was in (("D14", "USBC_TX1_P", "USB-C TX1 P"), ("D15", "USBC_TX1_N", "USB-C TX1 N"),
                           ("D16", "KOAX_SIG", "Koax hinter dem Koppel-C (0 V Gleichspannung)")):
        T.append(Teil(ref, "Device:D_TVS", "PESD5V0F1BL", FP_ESD, {"1": netz, "2": "GND"}, "Buchse",
                      bem="ESD-Diode bidirektional 0,4 pF (max. 0,55), VRWM 5,5 V, 10 kV Kontakt, SOD882 1,0 × 0,6",
                      beschr=f"ESD-Schutz GMSL2: {was}", **smd("ESD_0F4")))
    # ---------------- USB 2.0 ----------------
    S = Sammler(T, "USB")
    T.append(Teil("U9", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
                  {"1": "USB_DM", "6": "USB_DM", "3": "USB_DP", "4": "USB_DP", "2": "GND", "5": "VBUS"}, "USB",
                  bem="ESD USB 2.0, SOT-23-6, Durchgangsführung (1↔6, 3↔4)", beschr="ESD-Schutz D+/D− an der USB-C-Buchse",
                  **smd("USBLC6")))
    S.R("R105", "0", "USB_DM", "ESP_USB_DM", "USB D− Reihenwiderstand (Espressif Abb. 9-1: 0 Ω, Platz für Abgleich)")
    S.R("R106", "0", "USB_DP", "ESP_USB_DP", "USB D+ Reihenwiderstand")
    # ---------------- Versorgung des Bedienteils (nur aus USB-C-VBUS) ----------------
    S = Sammler(T, "UI-Versorgung")
    S.FB("FB10", "VBUS", "5V_UI", "Ferrit: Bedienteil-Zweig vor der Stromweiche (bei Koaxbetrieb liegt hier nichts an)")
    S.C("C105", "22u", "5V_UI", "GND", "5V_UI Puffer", "C22u0805", "Capacitor_SMD:C_0805_2012Metric")
    T.append(Teil("U7", "Regulator_Switching:TLV62569DBV", "TLV62569", "Package_TO_SOT_SMD:SOT-23-5",
                  {"1": "5V_UI", "2": "GND", "3": "SW_UI", "4": "5V_UI", "5": "FB_UI"}, "UI-Versorgung",
                  bem="Buck 2,5–5,5 V, 2 A, SOT-23-5; EN an VIN",
                  beschr="3V3_UI aus 5V_UI: ESP32-S3 (ohne Funk ca. 0,1 A), Display-Logik, Fühler", **smd("TLV62569")))
    S.L("L10", "2,2µH", "SW_UI", "3V3_UI", "Speicherdrossel 2,2 µH", "Inductor_SMD:L_1008_2520Metric", "L2u2")
    S.R("R100", "68k", "3V3_UI", "FB_UI", "FB oben: 0,6 V · (1 + 68/15) = 3,32 V (wie Hauptplatine U8)")
    S.R("R101", "15k", "FB_UI", "GND", "FB unten")
    S.C("C100", "10u", "5V_UI", "GND", "TLV62569 Eingang", "C10u", C0603)
    S.C("C101", "10u", "3V3_UI", "GND", "TLV62569 Ausgang", "C10u", C0603)
    S.C("C102", "10u", "3V3_UI", "GND", "TLV62569 Ausgang", "C10u", C0603)
    T.append(Teil("U8", "Power_Management:TPS2051CDBV", "TPS2051C", "Package_TO_SOT_SMD:SOT-23-5",
                  {"1": "DISP_5V", "2": "GND", "3": "DISP_FLT_N", "4": "DISP_EN", "5": "5V_UI"}, "UI-Versorgung",
                  bem="Stromschalter 0,5 A mit Begrenzung (0,67–1,01 A), SOT-23-5, EN aktiv high",
                  beschr="5 V zum Display-Stecker: vom ESP32 schaltbar (Hitze-Abschaltung), kurzschlussfest", **smd("TPS2051C")))
    S.C("C103", "100n", "5V_UI", "GND", "Stromschalter Eingang", "C100n0402", C0402)
    S.C("C104", "10u", "DISP_5V", "GND", "DISP_5V Puffer", "C10u", C0603)
    S.R("R102", "100k", "DISP_EN", "GND", "Display-5-V aus, solange der ESP32 nichts tut")
    S.R("R103", "10k", "3V3_UI", "DISP_FLT_N", "FLT Pull-up (Open-Drain): low = Überstrom am Display")
    S.FB("FB11", "3V3_UI", "3V3_DISP", "Ferrit 3,3 V zum Display-Stecker")
    S.C("C106", "10u", "3V3_DISP", "GND", "3V3_DISP Puffer", "C10u", C0603)
    # ---------------- Mikrocontroller ----------------
    S = Sammler(T, "Mikrocontroller")
    pins = {str(n): None for n in range(1, 42)}
    pins.update({str(k): v for k, v in ESP_PINS.items()})
    T.append(Teil("U6", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N4", FP_ESP, pins, "Mikrocontroller",
                  bem="ESP32-S3-Modul, 4 MB Flash, kein PSRAM, −40…85 °C (H4 = 105 °C ist pin- und lötgleich, bei JLC nicht "
                      "geführt; R8-Varianten nur 65 °C, nicht einsetzen)",
                  beschr="USB 2.0 Full Speed (IO19/IO20): empfängt JPEG-Bilder und Befehle vom CM5; treibt Display (SPI), "
                         "Touch (I2C), LEDs, Lüfter; IO3/IO45/IO46 (Strapping) und IO35–37 (PSRAM-Varianten) offen",
                  **smd("ESP32S3")))
    S.C("C107", "22u", "3V3_UI", "GND", "Modul 3V3 Puffer (Abb. 9-1: 22 µF)", "C22u0805", "Capacitor_SMD:C_0805_2012Metric")
    S.C("C108", "100n", "3V3_UI", "GND", "Modul 3V3 HF", "C100n0402", C0402)
    S.R("R104", "10k", "3V3_UI", "ESP_EN", "EN Pull-up (Datenblatt: RC 10 kΩ + 1 µF)")
    S.C("C109", "1u", "ESP_EN", "GND", "EN-Verzögerung 10 ms", "C1u", C0603)
    S.TASTER("SW1", "ESP_BOOT", "BOOT: beim Einschalten/Reset halten -> ROM-Download über USB (Notweg)")
    for ref, netz, txt in (("TP1", "ESP_TXD0", "UART0 TX (Bootmeldungen, 115200 Bd; Masse an einer Befestigungsbohrung)"), ("TP2", "ESP_RXD0", "UART0 RX"),
                           ("TP4", "ESP_EN", "EN: kurz nach GND brücken = Reset des ESP32-S3")):
        T.append(Teil(ref, "Connector:TestPoint", netz, FP_TP, {"1": netz}, "Mikrocontroller", in_bom=False,
                      bem="Prüfpunkt Ø 1 mm", beschr=txt, bestueckung="–"))
    # ---------------- Display-Anschluss ----------------
    S = Sammler(T, "Display")
    p10 = {str(k): v for k, v in J10_BELEGUNG.items()}
    p10["MP"] = "GND"
    T.append(Teil("J10", "Connector_Generic_MountingPin:Conn_01x24_MountingPin", "Display (universell)", FP_FPC24, p10,
                  "Display", bem="FFC 24-pol. 0,5 mm ZIF, Kontakte unten (Hirose FH12-24S-0.5SH)",
                  beschr="Universeller Display-Anschluss: SPI, Touch-I2C, Hintergrundbeleuchtung, 3,3 V, 5 V geschaltet, "
                         "Kennung (Widerstand im Adapter nach GND)", **smd("FPC24")))
    p11 = {str(k): v for k, v in J11_BELEGUNG.items()}
    p11["MP"] = "GND"
    T.append(Teil("J11", "Connector_Generic_MountingPin:Conn_01x15_MountingPin", "Display Waveshare 3,5″", FP_GH15, p11,
                  "Display", bem="JST GH 1,25 mm 15-pol. liegend (SM15B-GHS-TB)",
                  beschr="Waveshare 3.5inch Capacitive Touch LCD (ST7796S + FT6336U) mit 1:1-Kabel GH 15-pol.; "
                         "VCC und 3V3 beide an 3,3 V (3,3-V-Logik)", **smd("GH15")))
    for ref, (a, b, c, d) in (("D10", tuple(J10_BELEGUNG[n] for n in (6, 7, 9, 10))),
                              ("D11", tuple(J10_BELEGUNG[n] for n in (11, 12, 14, 15))),
                              ("D12", tuple(J10_BELEGUNG[n] for n in (16, 17, 19, 20)))):
        T.append(Teil(ref, "Power_Protection:TPD4E05U06DQA", "TPD4E05U06", "Package_SON:USON-10_2.5x1.0mm_P0.5mm",
                      {"1": a, "10": a, "2": b, "9": b, "4": c, "7": c, "5": d, "6": d, "3": "GND", "8": "GND"}, "Display",
                      bem="ESD 4 Leitungen, 0,5 pF, USON-10 Durchgangsführung (1↔10, 2↔9, 4↔7, 5↔6)",
                      beschr="ESD-Schutz am Display-Stecker J10 (Leitungen laufen durch das Gehäuseraster)",
                      **smd("TPD4E05U06")))
    T.append(Teil("D13", "Device:D_TVS", "PESD5V0F1BL", FP_ESD, {"1": J10_BELEGUNG[21], "2": "GND"}, "Display",
                  bem="ESD-Diode bidirektional 0,4 pF, SOD882", beschr="ESD-Schutz Pin 21 (Touch-Reset) am Display-Stecker",
                  **smd("ESD_0F4")))
    for ref, sig in REIHE:
        S.R(ref, "33", f"ESP_{sig}", f"DISP_{sig}", f"Reihenwiderstand {sig} (Flanken/Schutz)")
    S.R("R122", "1k", "DISP_ID", "ESP_ID", "Schutzwiderstand Kennung -> ADC")
    S.R("R123", "10k", "3V3_UI", "DISP_ID", "Kennung Pull-up: offen (Waveshare-Kabel) = 3,3 V; Adapter: Widerstand nach GND")
    S.C("C110", "100n", "ESP_ID", "GND", "ADC-Filter Kennung", "C100n0402", C0402)
    S.R("R124", "4k7", "3V3_UI", "ESP_TP_SDA", "Touch-I2C Pull-up (am Modulpin)")
    S.R("R125", "4k7", "3V3_UI", "ESP_TP_SCL", "Touch-I2C Pull-up (am Modulpin)")
    S.R("R126", "10k", "3V3_UI", "ESP_TP_INT", "Touch-Interrupt Pull-up")
    S.R("R127", "100k", "DISP_BL", "GND", "Hintergrundbeleuchtung aus, solange der ESP32 nichts tut")
    # ---------------- Anzeige: LEDs, Helligkeit, Temperatur ----------------
    S = Sammler(T, "Anzeige")
    for i, (farbe, schl, sig) in enumerate((("rot", "LED_ROT", "LED_R"), ("grün", "LED_GRUEN", "LED_G"),
                                            ("blau", "LED_BLAU", "LED_B"))):
        T.append(Teil(f"D{20 + i}", "Device:LED", f"LED {farbe}", LED0603, {"1": f"{sig}_K", "2": "5V_UI"}, "Anzeige",
                      bem=f"LED 0603 {farbe}, Kathode = Pad 1", beschr=f"Kontroll-LED {farbe} (dimmbar über PWM)",
                      **smd(schl)))
        S.R(f"R{130 + i}", "680", f"{sig}_K", f"{sig}_D", f"LED {farbe} Vorwiderstand (5 V: rot ca. 4,4 mA, grün/blau ca. 3 mA)")
        S.NFET(f"Q{20 + i}", sig, f"{sig}_D", f"LED {farbe} schalten (PWM vom ESP32, high = an)")
        S.R(f"R{133 + i}", "100k", sig, "GND", f"LED {farbe} aus, solange der ESP32 nichts tut")
    T.append(Teil("Q23", f"{B.FP_LIB}:Lichtsensor", "ALS-PT19", LED0603, {"1": "3V3_UI", "2": "LICHT"}, "Anzeige",
                  bem="Umgebungslichtsensor (Fototransistor) 1,7 × 0,8 mm, Pad 1 = Kollektor; Lötflächen 0,88 × 0,95 im Raster "
                      "1,575 (Datenblatt 0,8 × 0,8 / 1,5)",
                  beschr="Helligkeit für das Abdunkeln von Display und LEDs: 100 lx ≈ 15 µA · 100 kΩ = 1,5 V", **smd("LICHT")))
    S.R("R136", "100k", "LICHT", "GND", "Arbeitswiderstand Lichtsensor (Sättigung ab ca. 200 lx = Tag)")
    S.C("C111", "100n", "LICHT", "GND", "ADC-Filter Licht", "C100n0402", C0402)
    T.append(Teil("RT1", "Device:Thermistor_NTC", "10k NTC", R0402, {"1": "NTC", "2": "GND"}, "Anzeige",
                  bem="NTC 10 kΩ 1 %, B 3950, 0402", beschr="Platinentemperatur für die Hitze-Abschaltung des Displays "
                  "(25 °C 1,65 V, 70 °C ca. 0,5 V)", **smd("NTC10k")))
    S.R("R137", "10k", "3V3_UI", "NTC", "Teiler NTC oben")
    S.C("C112", "100n", "NTC", "GND", "ADC-Filter NTC", "C100n0402", C0402)
    S.R("R138", "100k", "5V_UI", "MESS_5V", "5V_UI messen (oben): 5 V -> 2,5 V")
    S.R("R139", "100k", "MESS_5V", "GND", "5V_UI messen (unten)")
    S.C("C113", "100n", "MESS_5V", "GND", "ADC-Filter 5V_UI", "C100n0402", C0402)
    # ---------------- Lüfter (Option) ----------------
    S = Sammler(T, "Lüfter")
    T.append(Teil("J12", f"{B.FP_LIB}:Stecker_4_ohne_MP", "Lüfter 4-pol.", "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical",
                  {"1": "GND", "2": "FAN_5V", "3": "FAN_TACHO", "4": "FAN_PWM_OD"}, "Lüfter",
                  bem="PC-Lüfterbuchse 4-pol. 2,54 mm (Molex 47053-1000), Option",
                  beschr="Lüfter 5 V mit PWM und Tacho (Belegung wie PC: GND, +V, Tacho, PWM), z. B. Noctua NF-A4x10 5V PWM",
                  bestueckung="THT (JLC oder Hand)", lcsc=SMD_TEILE["LUEFTER4"][0], mpn="47053-1000", hersteller="Molex",
                  hoehe=11.0))
    S.NFET("Q10", "FAN_PWM", "FAN_PWM_OD", "PWM Open-Drain 25 kHz, invertiert (ESP32 high = Lüfter-PWM low)")
    S.R("R140", "100k", "FAN_PWM", "GND", "Gate aus beim Booten")
    S.R("R141", "10k", "3V3_UI", "FAN_TACHO", "Tacho Pull-up (Open-Collector im Lüfter)")
    S.R("R142", "1k", "FAN_TACHO", "FAN_TACHO_E", "Schutzwiderstand Tacho -> ESP32")
    S.C("C114", "10u", "FAN_5V", "GND", "Lüfter Puffer", "C10u", C0603)
    T.append(Teil("Q11", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23",
                  {"1": "FAN_G", "2": "5V_UI", "3": "FAN_5V"}, "Lüfter", bem="P-MOSFET 30 V SOT-23",
                  beschr="Lüfter-Versorgung (Gate low = an)", **smd("AO3401A")))
    S.R("R143", "100k", "5V_UI", "FAN_G", "P-FET aus, wenn Q12 sperrt")
    S.NFET("Q12", "FAN_EN", "FAN_G", "ESP32 schaltet den Lüfter (high = an)")
    S.R("R144", "100k", "FAN_EN", "GND", "Lüfter aus, solange der ESP32 nichts tut (leise)")
    for i, net in enumerate(("5V_UI", "3V3_UI", "VBUS", "3V3_DISP", "FAN_5V")):
        T.append(Teil(f"#FLG1{i}", "power:PWR_FLAG", "PWR_FLAG", "", {"1": net}, "Flags", in_bom=False,
                      bem="ERC: Netz wird versorgt"))
    return T


def symbole():
    return [rechteck("Lichtsensor", "Q", LED0603, "Umgebungslichtsensor, Fototransistor (Everlight ALS-PT19)",
                     [("1", "C", P)], [("2", "E", P)],
                     "https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/ALS-PT19-315C-L177-TR8_V8.pdf")]
