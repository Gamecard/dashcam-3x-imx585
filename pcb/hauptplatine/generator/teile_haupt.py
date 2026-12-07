# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dashcam-Hauptplatine – Teile, Symbole, eigene Footprints (Entwurf 4, 06.12.2026).

Quellen: ../../../KONZEPT.md, ../../../TEILELISTE.md, ../../../recherche/*.md
Werte mit „PRÜFEN“ sind noch nicht gegen das Datenblatt abgeglichen (Liste: ../PRUEFLISTE.md).

Strom:  KL30 ─ TVS +111 V/−22 V ─ LTC4368-1 + 2 × N-FET 150 V (Verpolung, Load Dump: Abschalten > 40 V) ─ VIN_SCHUTZ ─┬─ TVS 40 V, 2 × 22 µF Hybrid
                                                      ├─ LT8645S → 5V_SYS (4,86 V / 8 A) ──┬─ CM5 (VCC_SYSIN 3,6–5,2 V)
                                                      │                                     ├─ MAX38888 + Superkondensator
                                                      │                                     ├─ TPS62933 → 3V3_M2 (SSD)
                                                      │                                     ├─ TLV62569 → 3V3_WLAN (EN = WLAN_PWREN)
                                                      │                                     ├─ TLV62569 → 3V3_SYS (GPS, Codec, Umschalter)
                                                      │                                     ├─ 3 × TPS2051C → Kamera-VBUS
                                                      │                                     └─ Lüfter
                                                      └─ LM2936-3,3 → 3V3_AO (Wachhalter-µC, Beschleunigungssensor, GPS-Backup)
"""
from basis import Teil, _pin, _fp_kopf, _linie, _rechteck, _modell, f, q
import basis as B

HERSTELLER = "Hersteller (JLCPCB SMT)"
# Schlüssel -> (LCSC, MPN, Hersteller, Bauhöhe mm). Lager/Preis: TEILELISTE.md (05.12.2026), vor Bestellung erneut prüfen.
SMD_TEILE = {
    # Stecker, Mechanik
    "DF40": ("C597931", "DF40C-100DS-0.4V(51)", "Hirose (HRS)", 1.5),
    "USBC24": ("C5119948", "12401610E4#2A", "Amphenol", 3.3),
    "USBC16": ("C165948", "TYPE-C-31-M-12", "Korean Hroparts Elec", 3.26),
    "M2": ("C30167366", "X1302WVS-67CM-LPV01", "XKB Connection", 4.2),
    "M2E": ("C3020019", "AS0BC21-S30BE-7H", "Foxconn", 3.0),
    "M2MUTTER": ("C49236518", "SMTWEM225STR", "yiyuanxny", 2.5),
    "JST4": ("C51940129", "XY-BM04B-SRSS-TB (Nachbau JST BM04B, stehend)", "XYECONN", 4.4),   # JST C160390: Lager 0 (06.12.2026)
    "JST4_SM": ("C160404", "SM04B-SRSS-TB(LF)(SN)", "JST", 2.95),
    "JST5": ("C160391", "BM05B-SRSS-TB(LF)(SN)", "JST", 4.25),
    "TASTER": ("C318884", "TS-1187A-B-A-B", "XKB Connection", 1.5),
    "MICROFIT4": ("C277684", "43650-0400", "Molex", 9.0),
    "LUEFTER4": ("C240840", "47053-1000", "Molex", 11.0),
    "UFL": ("C88373", "U.FL-R-SMT-1(10)", "Hirose (HRS)", 1.25),
    "KLINKE": ("C128989", "PJ-327F-5A", "Korean Hroparts Elec", 5.0),
    "FAKRA": ("C5365914", "KH-FAKRA-Z-CB (FAKRA-Randbuchse, Codierung Z)", "Kinghelm", 6.6),
    # ICs
    "LTC4368": ("C688391", "LTC4368HMS-1#PBF", "Analog Devices", 1.1),
    "LT8645S": ("C514430", "LT8645SEV#PBF", "Analog Devices", 0.94),
    "LM2936": ("C2872050", "LM2936MPX-3.3/NOPB", "Texas Instruments", 1.8),
    "MAX38888": ("C2931491", "MAX38888ATD+T", "Analog Devices", 0.8),
    "TPS62933": ("C3200405", "TPS62933DRLR", "Texas Instruments", 0.6),
    "TLV62569": ("C141836", "TLV62569DBVR", "Texas Instruments", 1.45),
    "TPS2051C": ("C129581", "TPS2051CDBVR", "Texas Instruments", 1.45),
    "TPS2065C": ("C353882", "TPS2065CDBVR", "Texas Instruments", 1.45),   # 1 A, gleiche Belegung (SLVSAU6I Tab. 5-2)
    "HD3SS3212": ("C544517", "HD3SS3212IRKSR", "Texas Instruments", 0.8),
    "TPS25961": ("C5571272", "TPS25961DRVR", "Texas Instruments", 0.8),
    "TPS61175": ("C43276", "TPS61175PWPR", "Texas Instruments", 1.2),
    "STM32G030K6": ("C529331", "STM32G030K6T6", "STMicroelectronics", 1.6),
    "LIS3DH": ("C15134", "LIS3DHTR", "STMicroelectronics", 1.0),
    "MAXM10S": ("C4153167", "MAX-M10S-00B", "u-blox", 2.5),
    "ES8388": ("C365736", "ES8388", "Everest Semiconductor", 0.9),
    "MAX96724": ("C27243025", "MAX96724GTN/VY+T", "Analog Devices", 0.8),
    "AP2112K12": ("C460310", "AP2112K-1.2TRG1", "Diodes Inc.", 1.1),
    "XTAL25": ("C20612972", "SX32Y025000BA1T001 25 MHz 10 pF", "Yangxing Tech", 0.8),
    "USBLC6": ("C7519", "USBLC6-2SC6", "STMicroelectronics", 1.45),
    "FUSB302": ("C132291", "FUSB302BMPX", "onsemi", 0.8),
    "TPD4E05U06": ("C138714", "TPD4E05U06DQAR", "Texas Instruments", 0.55),
    "2N7002": ("C8545", "2N7002", "Changjiang Electronics", 1.1),
    "TVS5V": ("C46956403", "SMF5.0A", "", 1.1),       # wie Kameraplatine D1 (teile_kamera trägt denselben Eintrag ein)
    # Dioden, LEDs, Quarze, Drosseln
    "TVS100A": ("C151249", "SMBJ100A", "Littelfuse", 2.4),
    "TVS20": ("C151257", "SMBJ20A", "Littelfuse", 2.4),
    "TVS40": ("C157525", "SMBJ40A", "Littelfuse", 2.4),
    "TVS58CA": ("C151267", "SMBJ58CA", "Littelfuse", 2.4),
    "NFET150": ("C454270", "BSC093N15NS5", "Infineon", 1.1),
    "RS3m": ("C601095", "HoLR1206-1W-3mR-1%-75ppm 3 mΩ 1 % 1 W 1206", "Milliohm", 0.6),
    "R1M4_0805": ("C407423", "0805W8F1404T5E 1,4 MΩ 1 % 0805 (150 V)", "UNI-ROYAL", 0.5),
    "R470_1206": ("C844431", "CRCW1206470RFKEAHP 470 Ω 1 % 1206 (0,75 W, pulsfest)", "Vishay", 0.6),
    "R220k_0805": ("C17556", "0805W8F2203T5E 220 kΩ 1 % 0805 (150 V)", "UNI-ROYAL", 0.5),
    "1N4148W": ("C81598", "1N4148W 75 V SOD-123", "Semtech", 1.1),
    "M7": ("C95872", "M7 (1N4007) 1 kV 1 A SMA, Sperrstrom gering", "MDD", 2.3),
    "B340A": ("C85098", "B340A-13-F Schottky 40 V 3 A SMA, TJ bis 150 °C, RθJT 25 K/W", "Diodes Incorporated", 2.3),
    "SICH4A": ("C136349", "JFC1206-1400FS Sicherung 4 A flink, 63 V, 1206", "JDTfuse", 0.6),
    "AO3401A": ("C15127", "AO3401A P-MOSFET 30 V SOT-23", "AOS", 1.1),
    "LEDGRUEN": ("C2297", "KT-0805G", "Hubei KENTO", 0.8),
    "XTAL32K": ("C7528807", "32,768 kHz 3215 CL 7 pF (Prüfliste Abschn. 9: ESR/LSEDRV beachten)", "", 0.9),
    "L2u2_14A": ("C351115", "YSPI0730-2R2M 2,2 µH Isat 14 A, 8,5 A, 20 mΩ, 7,1 × 6,6", "YJYCOIN", 3.0),
    "L1u": ("C19274346", "CYA0420-1.0UH (Isat 7 A; Land gegen Datenblatt prüfen)", "", 2.0),
    "L27n": ("C12669", "27 nH 0402 HF-Drossel (Murata LQG15)", "", 0.5),
    "L2u2": ("C19634045", "PNR252012-2R2M 2,2 µH, Isat 2,6 A, Irms 1,9 A, 120 mΩ, 2,5 × 2,0 × 1,2", "APV", 1.2),   # C97031 (WPN252010) bei LCSC entfallen (06.12.2026)
    "L2u2_4020": ("C54620130", "PNR4020-2R2M 2,2 µH, Isat 6,1 A, Irms 4,3 A, 48 mΩ, 4 × 4 × 2", "APV", 2.0),
    "FB120": ("C14709", "BLM18PG121SN1D", "Murata", 0.8),
    "L560n": ("C269831", "LQW15CNR56J10D 560 nH 0402 (300 mA, 0,71 Ω), PoC Leitungsseite", "Murata", 0.5),
    "L22u_POC": ("C20598931", "1210POC-223MRC 22 µH PoC-Drossel 1210", "Coilcraft", 2.4),
    "L10u_0650": ("C51933843", "GSM0650-100-M 10 µH, Isat 6,5 A, Irms 5,5 A, 47,5 mΩ, 7,5 × 6,6 × 5,0", "FAUKU", 5.0),
    # Kondensatoren
    "C100n0402": ("C1525", "CL05B104KO5NNNC 100 nF 16 V X7R 0402", "Samsung Electro-Mechanics", 0.5),
    "C100n": ("C14663", "CC0603KRX7R9BB104 100 nF 50 V X7R 0603", "YAGEO", 0.8),
    "C1u": ("C15849", "CL10A105KB8NNNC 1 µF 50 V X5R 0603", "Samsung Electro-Mechanics", 0.8),
    "C4u7": ("C19666", "CL10A475KO8NNNC 4,7 µF 16 V X5R 0603", "Samsung Electro-Mechanics", 0.8),
    "C10u": ("C19702", "CL10A106KP8NNNC 10 µF 10 V X5R 0603 (nur ≤ 5-V-Netze)", "Samsung Electro-Mechanics", 0.8),
    "C10u25": ("C15850", "CL21A106KAYNNNE 10 µF 25 V X5R 0805", "Samsung Electro-Mechanics", 1.25),
    "C22u0805": ("C45783", "CL21A226MAQNNNE 22 µF 25 V X5R 0805", "Samsung Electro-Mechanics", 1.25),
    "C22u1206": ("C12891", "CL31A226KAHNNNE 22 µF 25 V X5R 1206", "Samsung Electro-Mechanics", 1.6),
    "C4u7_100V": ("C6120041", "4,7 µF 100 V X7S 1210", "", 2.0),
    "C100n100V": ("C15725", "100 nF 100 V X7R 0603", "", 0.8),
    "C100n50V_0402": ("C307331", "CL05B104KB54PNC 100 nF 50 V X7R 0402 (Koax-Koppel-C, PoC 12 V)", "Samsung Electro-Mechanics", 0.5),
    "C4n7_100V": ("C12164", "0603B472K101NT 4,7 nF 100 V X7R 0603", "FH (Guangdong Fenghua)", 0.8),
    "C100n200V": ("C113894", "CC1206KKX7RABB104 100 nF 200 V X7R 1206", "YAGEO", 1.0),
    "C22u63V_hyb": ("C454662", "EEHZA1J220XP 22 µF 63 V Hybrid-Polymer Ø 6,3 × 7,7 (80 mΩ, 105 °C 10000 h)", "Panasonic", 7.9),
    "C22n": ("C1532", "0402B223K500NT 22 nF 50 V X7R 0402", "FH (Guangdong Fenghua)", 0.5),
    "C1n": ("C1523", "0402B102K500NT 1 nF 50 V X7R 0402", "FH (Guangdong Fenghua)", 0.5),
    "C10p": ("C32949", "10 pF C0G 0402", "", 0.5),
    "C4n7": ("C1538", "4,7 nF X7R 0402", "", 0.5),
    "C47p": ("C1567", "47 pF C0G 0402", "", 0.5),
    "C68p": ("C14441", "68 pF C0G 0402", "", 0.5),
    "C8p2": ("C1579", "8,2 pF C0G 0402", "", 0.5),
    "C10n_X7R": ("C15195", "10 nF X7R 0402", "", 0.5),
    "C47u_tant": ("C123253", "CA45-B010K476T 47 µF 10 V Tantal Gehäuse B", "", 2.1),
    "C12p": ("C1547", "0402CG120J500NT 12 pF C0G 0402", "FH", 0.5),
    "C10n": ("C15195", "10 nF X7R 0402", "", 0.5),
}
# Widerstände 0402 1 % (UNI-ROYAL 0402WGF…); bekannte LCSC-Nummern aus einem früheren Projekt, Rest PRÜFEN
for _w, _c in {"0": "C17168", "22": "C25092", "33": "C25105", "100": "C25076", "1k": "C11702", "2k2": "C25879",
               "3k3": "C25890", "4k7": "C25900", "5k1": "C25905", "6k8": "C25917", "10k": "C25744", "15k": "C25756",
               "20k": "C25765", "180k": "C25760", "22k": "C25768", "47k": "C25792", "100k": "C25741", "200k": "C25764", "220k": "C25767",
               "33k": "C25779", "68k": "C36871", "51k1": "C25904", "82k": "C4142", "243k": "C43249", "365k": "C27006", "470k": "C25790", "499k": "C25793", "1M": "C26083",
               "1M74": "C477225", "3M57": "C2766825", "10": "C25077", "402": "C41042", "49R9": "C25120", "294k": "C40836", "49k9": "C25897", "12k": "C25752", "44k2": "C25895", "56k2": "C54968", "68k1": "C11537", "32k4": "C26974", "680": "C25130", "150k": "C25755"}.items():
    SMD_TEILE[f"R{_w}"] = (_c, f"Widerstand {_w} 1 % 0402" + ("" if _c else " – LCSC-Nummer fehlt (PRÜFEN)"),
                           "UNI-ROYAL" if _c else "", 0.35)
BASIC_LCSC = {"C318884", "C2297", "C8545", "C1525", "C14663", "C15849", "C19666", "C19702", "C15850", "C45783", "C12891",
              "C1532", "C25744", "C25741", "C25900", "C25879", "C25765", "C25890", "C11702", "C25105", "C14709"}


def smd(schluessel):
    lcsc, mpn, herst, h = SMD_TEILE[schluessel]
    return dict(bestueckung=HERSTELLER, lcsc=lcsc, mpn=mpn, hersteller=herst, hoehe=h)


R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
FB0603 = "Inductor_SMD:L_0603_1608Metric"
LED0805 = "LED_SMD:LED_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"


class Sammler:
    """Hilfen zum Anlegen der Teile; hängt alles an die Liste T."""

    def __init__(self, T, gruppe):
        self.T, self.gr = T, gruppe

    def R(self, ref, wert, a, b, beschr, fp=R0402):
        self.T.append(Teil(ref, "Device:R", wert, fp, {"1": a, "2": b}, self.gr, beschr=beschr,
                           bem=f"Widerstand {wert} 1 % 0402", **smd(f"R{wert}")))

    def C(self, ref, wert, a, b, beschr, schl, fp):
        self.T.append(Teil(ref, "Device:C", wert, fp, {"1": a, "2": b}, self.gr, beschr=beschr,
                           bem=f"Kondensator {SMD_TEILE[schl][1]}", **smd(schl)))

    def L(self, ref, wert, a, b, beschr, fp, schl):
        self.T.append(Teil(ref, "Device:L", wert, fp, {"1": a, "2": b}, self.gr, beschr=beschr,
                           bem=f"Drossel {SMD_TEILE[schl][1]}", **smd(schl)))

    def FB(self, ref, a, b, beschr):
        self.T.append(Teil(ref, "Device:FerriteBead", "120R@100MHz", FB0603, {"1": a, "2": b}, self.gr, beschr=beschr,
                           bem="Ferrit 120 Ω @ 100 MHz, ≥ 2 A, 0603", **smd("FB120")))

    def LED(self, ref, anode, kathode, beschr):
        self.T.append(Teil(ref, "Device:LED", "LED grün", LED0805, {"1": kathode, "2": anode}, self.gr,
                           bem="LED 0805 grün, Kathode = Pad 1", beschr=beschr, **smd("LEDGRUEN")))

    def TASTER(self, ref, netz, beschr):
        self.T.append(Teil(ref, "Switch:SW_Push", "Taster", f"{B.FP_LIB}:SW_Push_1P1T_XKB_TS-1187A",
                           {"1": netz, "2": "GND"}, self.gr, bem="SMD-Taster 5,1 × 5,1 mm", beschr=beschr,
                           **smd("TASTER")))

    def NFET(self, ref, gate, drain, beschr, source="GND"):
        self.T.append(Teil(ref, "Transistor_FET:2N7002", "2N7002", SOT23, {"1": gate, "2": source, "3": drain}, self.gr,
                           bem="N-MOSFET SOT-23", beschr=beschr, **smd("2N7002")))


# =============================================================================
#  Strom
# =============================================================================
def bauteile_strom():
    T = []
    # ---------------- Bordnetz-Eingang ----------------
    S = Sammler(T, "Eingang")
    T.append(Teil("J1", f"{B.FP_LIB}:Stecker_4_ohne_MP", "Micro-Fit 4", f"{B.FP_LIB}:Molex_Micro-Fit_3.0_43650-0400_1x04_P3.00mm_Horizontal",
                  {"1": "KL30", "2": "KL15", "3": "GND", "4": "GND"}, "Eingang",
                  bem="Molex Micro-Fit 3.0, 4-pol. liegend, THT; Kabelbaum mit Sicherung 7,5 A (Kfz-Flachsicherung, träge Kennlinie) in KL30 (extern); Spitze bei 8 V Bordspannung 5,4 A",
                  beschr="Bordnetz: 1 = Dauerplus (Kl. 30), 2 = Zündung (Kl. 15), 3/4 = Masse (Kl. 31)",
                  bestueckung="THT (JLC oder Hand)", lcsc=SMD_TEILE["MICROFIT4"][0], mpn="43650-0400", hersteller="Molex",
                  hoehe=9.0))
    # Eingangsschutz (Entwurf 4, nach Prüfung gegen das LTC4368-Datenblatt am 06.12.2026):
    # ISO 16750-2 Prüfung A bis 101 V / 0,5 Ω / 400 ms ohne Energieaufnahme. Der LTC4368 trennt über 40 V und unter 4,0 V
    # (Teiler 1,4M/180k/20k) in 2–6 µs mit Q1/Q7 Rücken an Rücken und schaltet 32 ms nach Rückkehr ins Fenster wieder ein.
    # Variante -1 (Rückstromschwelle −50 mV): VIN_SCHUTZ hat keinen Speicher, den ein Rückstromschutz halten müsste; mit
    # der -2 (−3 mV = 0,2–1 A) trennt schon eine schnelle 0,5-V-Stufe im Bordnetz, und bis die FETs wieder leiten
    # (≈ 0,5 ms), ist VIN_SCHUTZ leer (Simulation Eingangsteil 06.12.).
    # KL30-Klemme unsymmetrisch aus zwei unidirektionalen TVS in Gegenreihe: positiv erst ab 111 V (leitet beim Load Dump
    # nicht), negativ ab 22–26 V. Nötig, weil bei negativem Eingang das Gate an den VIN-Pin gelegt wird: der Pin muss
    # KL30 folgen (kein Kondensator, kleiner Vorwiderstand) und KL30 selbst über −40 V bleiben (ISO 7637-2 Impuls 1).
    T.append(Teil("D2", "Device:D_TVS", "SMBJ100A", "Diode_SMD:D_SMB", {"1": "KL30", "2": "TVS_M"}, "Eingang",
                  bem="TVS 100 V unidirektional, SMB, 600 W (10/1000 µs); VBR 111–123 V, Klemmung 162 V bei 3,7 A; Kathode = Pad 1",
                  beschr="Positive Impulse (ISO 7637-2 2a/3b) ab 111 V; leitet beim Load Dump (≤ 101 V) nicht", **smd("TVS100A")))
    T.append(Teil("D9", "Device:D_TVS", "SMBJ20A", "Diode_SMD:D_SMB", {"1": "GND", "2": "TVS_M"}, "Eingang",
                  bem="TVS 20 V unidirektional, SMB, 600 W; VBR 22,2–24,5 V, Klemmung 32,4 V bei 18,5 A; Kathode = Pad 1",
                  beschr="Negative Impulse (ISO 7637-2 1/3a): hält KL30 über −40 V (LTC4368 VIN/GATE); sperrt bei Verpolung −14 V",
                  **smd("TVS20")))
    S.C("C2", "100n", "KL30", "GND", "Eingang HF (200 V: KL30 bis zur Klemmspannung von D2)", "C100n200V", C1206)
    T.append(Teil("U2", f"{B.FP_LIB}:LTC4368", "LTC4368-1", "Package_SO:MSOP-10_3x3mm_P0.5mm",
                  {"1": "LTC_VIN", "2": "LTC_UV", "3": "LTC_OV", "4": "LTC_RETRY", "5": "GND", "6": "LTC_SHDN",
                   "7": None, "8": "LTC_VOUT", "9": "LTC_SNS", "10": "LTC_GATE"}, "Eingang",
                  bem="Über-/Unterspannungs- und Verpolschutz-Regler 100 V / −40 V, Schutzschalter ±50 mV (-1); "
                      "H-Grade −40…125 °C",
                  beschr="Trennt KL30 bei > 40 V, < 4 V, Verpolung oder > 13 A (beide Richtungen)", **smd("LTC4368")))
    T.append(Teil("Q1", f"{B.FP_LIB}:NFET_TDSON8", "BSC093N15NS5", "Package_TO_SOT_SMD:TDSON-8-1",
                  {"1": "LTC_SRC", "2": "LTC_SRC", "3": "LTC_SRC", "4": "LTC_GATE", "5": "KL30"}, "Eingang",
                  bem="N-MOSFET 150 V, 9,3 mΩ, PG-TDSON-8; Pads 1–3 Source, 4 Gate, 5 Drain",
                  beschr="Eingangs-FET: sperrt Load Dump (Drain an KL30)", **smd("NFET150")))
    T.append(Teil("Q7", f"{B.FP_LIB}:NFET_TDSON8", "BSC093N15NS5", "Package_TO_SOT_SMD:TDSON-8-1",
                  {"1": "LTC_SRC", "2": "LTC_SRC", "3": "LTC_SRC", "4": "LTC_GATE", "5": "LTC_SENSE"}, "Eingang",
                  bem="N-MOSFET 150 V, 9,3 mΩ, PG-TDSON-8; Pads 1–3 Source, 4 Gate, 5 Drain",
                  beschr="Ausgangs-FET: sperrt Verpolung und negative Impulse (Drain zum Messwiderstand)", **smd("NFET150")))
    # Einschaltstrom: Das Gate lädt mit 35 µA (20–60 µA); als Sourcefolger bestimmt die Gate-Kapazität gegen Masse den
    # Anstieg von VIN_SCHUTZ. Ohne C26 wäre das nur die Rückwirkungskapazität der FETs (einige 10 pF) -> viele A in
    # 58 µF. Mit 4,7 nF: 7,4 V/ms, Ladestrom 0,25–0,75 A. R28 hält C26 von den schnellen Abschalt- und Verpolpfaden
    # fern (Datenblatt: 22 k).
    S.R("R28", "22k", "LTC_GATE", "LTC_CG", "Gate-Kondensator entkoppeln (schnelles Abschalten bleibt schnell)")
    S.C("C26", "4n7", "LTC_CG", "GND", "Einschaltstrom begrenzen: 35 µA / 4,7 nF = 7,4 V/ms", "C4n7_100V", C0603)
    # Schutzschalter: 3 mΩ -> vorwärts 40–60 mV = 13–20 A (größter Betriebsstrom 7,2 A bei 6 V / 40 W), rückwärts
    # 42–58 mV = 14–19 A. R18/R19 (0 Ω) greifen die Messspannung direkt an den Pads von R16 ab: SENSE/VOUT hängen so an
    # eigenen Netzen und nicht irgendwo an den Leistungsflächen (Datenblatt: „directly and solely to the sense resistor“).
    T.append(Teil("R16", "Device:R", "3m", "Resistor_SMD:R_1206_3216Metric", {"1": "LTC_SENSE", "2": "VIN_SCHUTZ"}, "Eingang",
                  bem=SMD_TEILE["RS3m"][1], beschr="Messwiderstand: Schutzschalter ±50 mV = 13–20 A",
                  **smd("RS3m")))
    S.R("R18", "0", "LTC_SENSE", "LTC_SNS", "Abgriff SENSE direkt am Pad 1 von R16")
    S.R("R19", "0", "VIN_SCHUTZ", "LTC_VOUT", "Abgriff VOUT direkt am Pad 2 von R16")
    # VIN-Pin (Schutzbereich −40…100 V): 470 Ω und D7 begrenzen positiv auf 65–72 V (Load Dump 101 V, Impuls 2a; SHDN
    # ≤ 80 V). Negativ folgt der Pin KL30: Sperrstrom ≤ 2,5 mA · 470 Ω = 1,2 V, minus ≈ 0,4 V am Source-Knoten -> VGS von
    # Q7 ≤ 0,8 V (Schwelle min. 3,0 V, heiß 2,3 V). Kein Kondensator am Pin (das Gate muss der Flanke folgen).
    T.append(Teil("R5", "Device:R", "470", "Resistor_SMD:R_1206_3216Metric", {"1": "KL30", "2": "LTC_VIN"}, "Eingang",
                  bem=SMD_TEILE["R470_1206"][1], beschr="Vorwiderstand VIN-Pin (Load Dump 101 V: 77 mA, 0,08 J)",
                  **smd("R470_1206")))
    T.append(Teil("D7", "Device:D_TVS", "SMBJ58CA", "Diode_SMD:D_SMB", {"1": "LTC_VIN", "2": "GND"}, "Eingang",
                  bem="TVS 58 V bidirektional SMB, 600 W (VBR 64,4–71,2 V)",
                  beschr="VIN-Pin positiv begrenzen (Load Dump: 5 W Spitze, 0,22 J); negativ nie erreicht (D9 hält KL30 über −40 V)",
                  **smd("TVS58CA")))
    S.R("R9", "100k", "LTC_VIN", "LTC_SHDN", "SHDN an VIN (immer an; begrenzt Strom bei negativem VIN auf < 0,4 mA)")
    T.append(Teil("R6", "Device:R", "1M4", "Resistor_SMD:R_0805_2012Metric", {"1": "KL30", "2": "LTC_UV"}, "Eingang",
                  bem=SMD_TEILE["R1M4_0805"][1], beschr="UV/OV-Teiler oben (bis 160 V, 0805 = 150 V Arbeitsspannung je Widerstand)",
                  **smd("R1M4_0805")))
    S.R("R7", "180k", "LTC_UV", "LTC_OV", "UV/OV-Teiler Mitte: UV fallend 0,5 V · 1600/200 = 4,0 V")
    S.R("R8", "20k", "LTC_OV", "GND", "UV/OV-Teiler unten: OV steigend 0,5 V · 1600/20 = 40 V")
    S.C("C1", "10n", "LTC_RETRY", "GND", "Wiederanlauf nach Überstrom: 5,5 ms/nF -> 55 ms", "C10n", C0402)
    # D1 hinter dem Schalter: letzte Grenze für VIN_SCHUTZ; VBR ≥ 44,4 V > OV-Schwelle 40 V, damit sie nie die
    # Abschaltung aushebelt (eine niedrigere TVS würde KL30 über die eingeschalteten FETs klemmen)
    T.append(Teil("D1", "Device:D_TVS", "SMBJ40A", "Diode_SMD:D_SMB", {"1": "VIN_SCHUTZ", "2": "GND"}, "Eingang",
                  bem="TVS 40 V unidirektional SMB, 600 W; VBR 44,4–49,1 V, Klemmung 64,5 V bei 9,3 A (< 65 V LT8645S)",
                  beschr="Überschwinger hinter dem Schalter", **smd("TVS40")))
    S.C("C3", "4u7", "VIN_SCHUTZ", "GND", "Sammelkondensator Eingang 100 V", "C4u7_100V", C1210)
    # Stützkondensatoren hinter dem Schalter (Datenblatt-Beispiel: 100 µF an VOUT). Zwei Aufgaben: (1) Bei einem schnellen
    # negativen Impuls fließt bis zum Abschalten (2–7 µs) Strom zurück; mit nur 14 µF würde VIN_SCHUTZ dabei unter 0 V
    # gezogen. (2) Dämpfung von Kabelinduktivität + Keramik gegen den Wandler als Konstantleistungslast: ohne sie
    # schwingt der Eingang bei 6 V ab ≈ 25 W (Simulation Eingangsteil 06.12.). Hybrid-Polymer: ESR auch bei −40 °C klein.
    for ref in ("C4", "C13"):
        S.C(ref, "22u", "VIN_SCHUTZ", "GND", "Stützkondensator hinter dem Schalter (Plus = Pad 1)", "C22u63V_hyb",
            "Capacitor_SMD:CP_Elec_6.3x7.7")
    # Spannungsmessung KL30 / KL15 für den Wachhalter (ADC 3,3 V): 220k/33k -> 18 V = 2,35 V
    S.R("R1", "220k", "VIN_SCHUTZ", "ADC_KL30", "Bordspannung messen (oben)")
    S.R("R2", "33k", "ADC_KL30", "GND", "Bordspannung messen (unten): 18 V -> 2,35 V")
    S.C("C5", "100n", "ADC_KL30", "GND", "ADC-Filter KL30", "C100n0402", C0402)
    T.append(Teil("R3", "Device:R", "220k", "Resistor_SMD:R_0805_2012Metric", {"1": "KL15", "2": "ADC_KL15"}, "Eingang",
                  bem=SMD_TEILE["R220k_0805"][1], beschr="Zündung messen (oben); KL15 sieht Load Dump und Impulse ungeschützt -> 0805 (150 V)",
                  **smd("R220k_0805")))
    S.R("R4", "33k", "ADC_KL15", "GND", "Zündung messen (unten)")
    S.C("C6", "100n", "ADC_KL15", "GND", "ADC-Filter KL15", "C100n0402", C0402)
    # ---------------- Dauerversorgung 3V3_AO ----------------
    S = Sammler(T, "3V3_AO")
    # Eingang über Dioden-ODER aus VIN_SCHUTZ und 5V_SYS: Nach KL30-Ausfall hält der MAX38888 5V_SYS (4,08 V), damit
    # bleibt 3V3_AO (Wachhalter, Pull-ups von BKUPB/RDY) bis zum Ende des Nachlaufs stehen (Einschalt-Simulation 2.3)
    for ref, quelle in (("D3", "VIN_SCHUTZ"), ("D4", "5V_SYS")):
        T.append(Teil(ref, "Device:D", "1N4148W", "Diode_SMD:D_SOD-123", {"1": "AO_EIN", "2": quelle}, "3V3_AO",
                      bem="Kleinsignaldiode 75 V SOD-123, Kathode = Pad 1",
                      beschr=f"Dioden-ODER 3V3_AO: Zweig aus {quelle} (sperrt bis 37 V gegen den anderen Zweig)", **smd("1N4148W")))
    T.append(Teil("U3", "Regulator_Linear:LM2936-3.3", "LM2936-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
                  {"1": "AO_EIN", "2": "GND", "3": "3V3_AO"}, "3V3_AO",
                  bem="LDO 40 V (Transienten 60 V), Ruhestrom 15 µA, SOT-223", beschr="3V3_AO: Wachhalter, Beschleunigungssensor, GPS-Backup",
                  **smd("LM2936")))
    S.C("C7", "100n", "AO_EIN", "GND", "LM2936 Eingang", "C100n100V", C0603)
    S.C("C8", "47u", "3V3_AO", "GND", "LM2936 Ausgang: ≥ 22 µF mit ESR 0,3–8 Ω (Datenblatt) -> Tantal", "C47u_tant",
        "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B")
    # ---------------- 5V_SYS (LT8645S, synchron 8 A) ----------------
    # Ersetzt TPS54560B + Schottky (Wärme-Simulation 05.12.: D2 152 °C bei Aufnahme, Lastspitze 7,2 A > 5 A).
    # BST und INTVCC bleiben offen (interne Kondensatoren), BIAS an VOUT, SYNC/MODE an GND = Burst Mode (Parkmodus).
    S = Sammler(T, "5V")
    T.append(Teil("U4", f"{B.FP_LIB}:LT8645S", "LT8645S", f"{B.FP_LIB}:LQFN-32_6x4mm_P0.5mm_LT8645S",
                  {"1": "5V_SYS", "2": None, "3": None, "4": "VIN_SCHUTZ", "5": "VIN_SCHUTZ", "6": "VIN_SCHUTZ", "7": None,
                   "8": "GND", "9": "GND", "10": "GND", "11": None, "12": "SW_5V", "13": "SW_5V", "14": "SW_5V",
                   "15": "SW_5V", "16": "SW_5V", "17": "GND", "18": "GND", "19": "GND", "20": None,
                   "21": "VIN_SCHUTZ", "22": "VIN_SCHUTZ", "23": "VIN_SCHUTZ", "24": None, "25": "EN_5V", "26": "RT_5V",
                   "27": None, "28": "GND", "29": "SS_5V", "30": "GND", "31": None, "32": "FB_5V", "33": "GND"}, "5V",
                  bem="Synchroner Buck 3,4–65 V, 8 A, Silent Switcher 2, LQFN-32 6 × 4 (ADI 05-08-1512)",
                  beschr="5V_SYS 4,86 V / 8 A, 940 kHz (unter 5,0 V wegen MAX38888-Grenze)", **smd("LT8645S")))
    S.C("C10", "4u7", "VIN_SCHUTZ", "GND", "Eingang an VIN 21–23 (Nordseite)", "C4u7_100V", C1210)
    S.C("C11", "4u7", "VIN_SCHUTZ", "GND", "Eingang an VIN 4–6 (Südseite)", "C4u7_100V", C1210)
    S.C("C12", "100n", "VIN_SCHUTZ", "GND", "Eingang HF direkt an VIN 21–23 / GND 17–19", "C100n100V", C0603)
    S.C("C9", "100n", "VIN_SCHUTZ", "GND", "Eingang HF direkt an VIN 4–6 / GND 8–10", "C100n100V", C0603)
    S.R("R10", "44k2", "RT_5V", "GND", "RT: 46,5 / (44,2 + 5,2) = 0,94 MHz (Datenblatt Gl. 3)")
    S.R("R11", "243k", "VIN_SCHUTZ", "EN_5V", "UVLO oben: Start 1,01 V · (1 + 243/68) = 4,62 V, Stopp 4,41 V (Streuung 4,14–4,69 V; Einbrüche bis ca. 5 V durchfahren)")
    S.R("R12", "68k", "EN_5V", "GND", "UVLO unten (vorher 49k9 = Stopp 5,64 V: Aufnahme brach bei 6-V-Einbruch zusammen, Simulation F4)")
    S.NFET("Q2", "5V_AUS", "EN_5V", "Wachhalter schaltet 5V_SYS ab (Tiefentladeschutz): Gate high = aus")
    S.R("R13", "100k", "5V_AUS", "GND", "Gate aus = 5 V an, solange der Wachhalter nichts tut")
    S.R("R14", "200k", "5V_SYS", "FB_5V", "FB oben: 0,97 V · (1 + 200/49,9) = 4,86 V")
    S.R("R15", "49k9", "FB_5V", "GND", "FB unten")
    S.C("C15", "10p", "5V_SYS", "FB_5V", "Phasenvorhalt (Datenblatt 2,2 pF an 1 M ≙ 10 pF an 200 k)", "C10p", C0402)
    S.C("C14", "10n", "SS_5V", "GND", "Soft-Start 0,97 V / 1,9 µA · 10 nF ≈ 5 ms", "C10n", C0402)
    S.L("L1", "2,2µH", "SW_5V", "5V_SYS", "Speicherdrossel 2,2 µH, Isat 14 A (Welligkeit 1,4 A bei 12 V)",
        f"{B.FP_LIB}:L_Bourns_SRP7028A_7.3x6.6mm", "L2u2_14A")
    for ref in ("C16", "C17", "C18", "C19"):
        S.C(ref, "22u", "5V_SYS", "GND", "Buck-Ausgang", "C22u1206", C1206)
    S.C("C20", "100n", "5V_SYS", "GND", "HF an den Modul-Versorgungspins", "C100n0402", C0402)
    # ---------------- Nachlauf MAX38888 + Superkondensator ----------------
    S = Sammler(T, "Nachlauf")
    T.append(Teil("U5", f"{B.FP_LIB}:MAX38888", "MAX38888", f"{B.FP_LIB}:TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm",
                  {"1": "5V_SYS", "2": None, "3": "PUFFER_AKTIV_N", "4": "PUFFER_VOLL", "5": "PUF_ISET", "6": "PUF_FBS",
                   "7": "GND", "8": "PUF_FBCL", "9": "PUF_FBCH", "10": "5V_SYS", "11": "VCAP", "12": "PUF_LX",
                   "13": None, "14": "GND", "15": "GND"}, "Nachlauf",
                  bem="Superkondensator-Backup 2,5 A, TDFN-14 3×3 (Footprint PRÜFEN gegen Maxim 90-0063)",
                  beschr="Lädt eine 2,7-V-Zelle (bis 2,6 V, 0,5 A) und hält 5V_SYS bei Ausfall auf 4,08 V",
                  **smd("MAX38888")))
    S.C("C21", "22u", "5V_SYS", "GND", "MAX38888 SYS", "C22u1206", C1206)
    S.C("C22", "22u", "VCAP", "GND", "MAX38888 CAP", "C22u1206", C1206)
    S.L("L2", "1µH", "VCAP", "PUF_LX", "Spule 1 µH, Isat ≥ 3,5 A", "Inductor_SMD:L_Cenker_CKCS4020", "L1u")
    S.R("R20", "20k", "PUF_ISET", "GND", "ISET 20 k: 2,5 A Entladen / 0,5 A Laden")
    S.R("R21", "3M57", "5V_SYS", "PUF_FBS", "FBS oben: Backup 0,5 V · (1 + 3,57 M/499 k) = 4,08 V; Laden ab 4,56 V")
    S.R("R22", "499k", "PUF_FBS", "GND", "FBS unten")
    S.R("R23", "1M74", "VCAP", "PUF_FBCL", "CAP-Teiler oben (VCAPMAX 2,61 V)")
    S.R("R24", "365k", "PUF_FBCL", "PUF_FBCH", "CAP-Teiler Mitte")
    S.R("R25", "499k", "PUF_FBCH", "GND", "CAP-Teiler unten")
    S.R("R26", "1M", "3V3_AO", "PUFFER_AKTIV_N", "BKUPB Pull-up (an 3V3_AO statt SYS: Pegel für den Wachhalter)")
    S.R("R27", "1M", "3V3_AO", "PUFFER_VOLL", "RDY Pull-up")
    T.append(Teil("C23", "Device:C_Polarized", "25F 2,7V", "Capacitor_THT:CP_Radial_D16.0mm_P7.50mm", {"1": "VCAP", "2": "GND"},
                  "Nachlauf", bem="Superkondensator 25 F / 2,7 V, 85 °C, radial Ø 16 × 26, RM 7,5 (z. B. Tecate TPL-25/16X26F "
                                  "oder Vishay MAL222551006E3; Höhe mit Sitz ca. 28 mm)",
                  beschr="Energiespeicher 25 F: bei ≤ 3 W Last ca. 10 s Nachlauf (MAX38888 liefert aus der Zelle höchstens ca. 3 W)",
                  bestueckung="Hand (THT)", hoehe=28.0))
    # ---------------- 3V3_M2 (SSD) ----------------
    S = Sammler(T, "3V3")
    T.append(Teil("U6", "Regulator_Switching:TPS62933", "TPS62933", "Package_TO_SOT_SMD:SOT-583-8",
                  {"1": None, "2": None, "3": "5V_SYS", "4": "GND", "5": "SW_M2", "6": "BST_M2", "7": "SS_M2", "8": "FB_M2"},
                  "3V3", bem="Buck 3,8–30 V, 3 A, SOT-583; RT offen = 500 kHz, EN offen = ein",
                  beschr="3V3_M2 3,31 V / 3 A für die SSD (läuft im Nachlauf bis 3,8 V Eingang)", **smd("TPS62933")))
    S.C("C30", "10u", "5V_SYS", "GND", "Buck-Eingang", "C10u25", C0805)
    S.C("C31", "100n", "5V_SYS", "GND", "Buck-Eingang HF", "C100n", C0603)
    S.C("C32", "100n", "BST_M2", "SW_M2", "Bootstrap", "C100n0402", C0402)
    S.C("C33", "22n", "SS_M2", "GND", "Soft-Start 3,2 ms", "C22n", C0402)
    S.L("L3", "2,2µH", "SW_M2", "3V3_M2", "Speicherdrossel 2,2 µH, 4 × 4 mm: 3 A Last + 1 A Welligkeit (500 kHz, 5 V -> 3,3 V)",
        "Inductor_SMD:L_Cenker_CKCS4020", "L2u2_4020")
    S.R("R30", "47k", "3V3_M2", "FB_M2", "FB oben: 0,8 V · (1 + 47/15) = 3,31 V")
    S.R("R31", "15k", "FB_M2", "GND", "FB unten")
    for ref in ("C34", "C35", "C36"):
        S.C(ref, "22u", "3V3_M2", "GND", "Buck-Ausgang", "C22u1206", C1206)
    # ---------------- 3V3_WLAN und 3V3_SYS (TLV62569) ----------------
    for ref, netz, sw, fb, en, l, r, c, beschr in (
            ("U7", "3V3_WLAN", "SW_WLAN", "FB_WLAN", "WLAN_PWREN", "L4", ("R32", "R33"), ("C37", "C38", "C39"),
             "3V3_WLAN 2 A für die M.2-E-Karte, EN = WIFI_PWR_EN (J1 24, 1,8 V reicht: EN-Schwelle 1,2 V)"),
            ("U8", "3V3_SYS", "SW_3V3", "FB_3V3", "5V_SYS", "L5", ("R34", "R35"), ("C40", "C41", "C42"),
             "3V3_SYS 2 A: GPS, Codec, Umschalter, Deserialisierer-Regler")):
        T.append(Teil(ref, "Regulator_Switching:TLV62569DBV", "TLV62569", "Package_TO_SOT_SMD:SOT-23-5",
                      {"1": en, "2": "GND", "3": sw, "4": "5V_SYS", "5": fb}, "3V3",
                      bem="Buck 2,5–5,5 V, 2 A, SOT-23-5", beschr=beschr, **smd("TLV62569")))
        S.L(l, "2,2µH", sw, netz, "Speicherdrossel 2,2 µH", "Inductor_SMD:L_1008_2520Metric", "L2u2")
        S.R(r[0], "68k", netz, fb, "FB oben: 0,6 V · (1 + 68/15) = 3,32 V (wie in einem früheren Entwurf)")
        S.R(r[1], "15k", fb, "GND", "FB unten")
        S.C(c[0], "10u", "5V_SYS", "GND", "TLV62569 Eingang", "C10u", C0603)
        S.C(c[1], "10u", netz, "GND", "TLV62569 Ausgang", "C10u", C0603)
        S.C(c[2], "10u", netz, "GND", "TLV62569 Ausgang", "C10u", C0603)
    S.R("R36", "100k", "WLAN_PWREN", "GND", "WLAN aus, solange der GPIO hochohmig ist")
    # ---------------- POC_12V: Koaxspeisung der drei Kameras (TPS61175, Aufwärtswandler aus 5V_SYS) ----------------
    # 12,29 V aus 5V_SYS: die Koaxkameras hängen damit wie die USB-C-Kameras an 5V_SYS (LT8645S + Superkondensator) und
    # überstehen dieselben Einbrüche. Simulation 07.12.2026 (simulation/koax/): mit dem Abwärtswandler aus VIN_SCHUTZ
    # (Entwurf 5 bis dahin) gingen die Koaxkameras unter 7,3–8,0 V Bordnetz aus (Anlassen, Start-Stopp).
    # Last 3 × 0,14–0,19 A (1,5–2 W je Kamera), je Kamera eFuse TPS25961 (ILIM 150 k). Grenze des Wandlers: Schalter
    # 3 A min. -> 1,0 A Ausgang bei 4,86 V, 0,85 A bei 4,08 V (Pufferbetrieb). Ein Aufwärtswandler leitet bei Kurzschluss
    # an POC_12V über Drossel und Diode durch: F1 schützt 5V_SYS (Kurzschlüsse am Kabel fangen die eFuses ab).
    # VIN/EN des Reglers direkt an 5V_SYS (nur Eigenbedarf, Via in die In2-Fläche); die Drossel hinter F1 (POC_VIN).
    S = Sammler(T, "PoC")
    T.append(Teil("F1", "Device:Fuse", "4A", "Fuse:Fuse_1206_3216Metric", {"1": "5V_SYS", "2": "POC_VIN"}, "PoC",
                  bem="SMD-Sicherung 4 A flink, 1206",
                  beschr="Schützt 5V_SYS bei Kurzschluss an POC_12V (Aufwärtswandler leitet über L15/D12 durch)",
                  **smd("SICH4A")))
    S.C("C230", "10u", "POC_VIN", "GND", "Drossel-Eingang", "C10u", C0603)
    S.C("C231", "10u", "POC_VIN", "GND", "Drossel-Eingang", "C10u", C0603)
    S.C("C232", "100n", "5V_SYS", "GND", "VIN/EN des Reglers (HF)", "C100n0402", C0402)
    T.append(Teil("U37", f"{B.FP_LIB}:TPS61175", "TPS61175", f"{B.FP_LIB}:{FP_PWP14}",
                  {"1": "POC_SW", "2": "POC_SW", "3": "5V_SYS", "4": "5V_SYS", "5": "POC_SS", "6": "GND", "7": "GND",
                   "8": "POC_COMP", "9": "POC_FB", "10": "POC_RT", "11": "GND", "12": "GND", "13": "GND", "14": "GND",
                   "15": "GND"}, "PoC",
                  bem="Aufwärtswandler 2,9–18 V, Schalter 40 V / 3 A, HTSSOP-14 (PWP0014K) mit Wärmepad",
                  beschr="POC_12V 12,29 V aus 5V_SYS für die Koaxspeisung der Kameras, 1,17 MHz", **smd("TPS61175")))
    S.L("L15", "10µH", "POC_VIN", "POC_SW", "Speicherdrossel 10 µH, Isat 6,5 A (Welligkeit 0,26 A bei 4,86 V)",
        f"{B.FP_LIB}:{FP_GSM0650}", "L10u_0650")
    # B340A statt SS34 (MDD, nur bis 125 °C): Wärmesimulation Spitze + Koax bei 60 °C ergab 128 °C an der SS34 (07.12.2026)
    T.append(Teil("D12", "Device:D_Schottky", "B340A", "Diode_SMD:D_SMA", {"1": "POC_12V", "2": "POC_SW"}, "PoC",
                  bem="Schottky 40 V 3 A SMA, TJ bis 150 °C, Kathode = Pad 1", beschr="Diode des Aufwärtswandlers POC_12V",
                  **smd("B340A")))
    for ref in ("C234", "C235", "C236"):
        S.C(ref, "22u", "POC_12V", "GND", "Wandler-Ausgang (25 V X5R: bei 12 V je ca. 9 µF)", "C22u1206", C1206)
    S.R("R230", "180k", "POC_12V", "POC_FB", "FB oben: 1,229 V · (1 + 180/20) = 12,29 V")
    S.R("R231", "20k", "POC_FB", "GND", "FB unten")
    S.R("R232", "82k", "POC_RT", "GND", "FREQ 82 k -> 1,17 MHz (Datenblatt: 80 k = 1,2 MHz)")
    S.C("C233", "100n", "POC_SS", "GND", "Soft-Start ca. 6,5 ms (Datenblatt Tabelle 3)", "C100n0402", C0402)
    # Kompensation (Spitzenstromregelung, Datenblatt 8.2.2.10, RSENSE 40 mΩ, GEA 340 µS): Durchtritt
    # fc = GEA·R3·R2/(R1+R2) · (1−D)/(2π·RSENSE·C2) ≈ 13 kHz (C2 ≈ 27 µF wirksam, D 0,62; lastunabhängig),
    # RHPZ ≥ 53 kHz bei 0,57 A (fc < RHPZ/3), Nullstelle 1,06 kHz ≈ fc/12, HF-Pol 0,5 MHz
    S.R("R235", "6k8", "POC_COMP", "POC_COMPR", "Kompensation R (fc ≈ 13 kHz)")
    S.C("C237", "22n", "POC_COMPR", "GND", "Kompensation C: Nullstelle 1,06 kHz", "C22n", C0402)
    S.C("C238", "47p", "POC_COMP", "GND", "Kompensation HF-Pol 0,5 MHz", "C47p", C0402)
    # Überspannungsabschaltung der eFuses (gemeinsam): OVLO 1,2–1,27 V steigend / 1,1–1,161 V fallend (TPS25961).
    # Teiler 1:12 -> aus über 14,9 V (14,4–15,5), wieder ein unter 13,6 V (≥ 12,96 V im ungünstigsten Fall) – über dem
    # höchsten Reglerausgang 12,77 V (VREF 1,254 V, 1 %-Widerstände), damit die eFuses nach einem Auslösen sicher
    # wieder einschalten (mit 100k/10k lag die Wiedereinschaltschwelle im ungünstigsten Fall bei 11,9 V).
    S.R("R236", "220k", "POC_12V", "POC_OV", "OVLO-Teiler oben: eFuses aus über 14,9 V, wieder ein unter 13,6 V")
    S.R("R237", "20k", "POC_OV", "GND", "OVLO-Teiler unten (bei 12,29 V: 1,02 V am Pin)")
    # ---------------- ERC-Markierungen ----------------
    for i, net in enumerate(("GND", "KL30", "VIN_SCHUTZ", "5V_SYS", "3V3_M2", "3V3_WLAN", "3V3_SYS", "VCAP", "AUDIO_3V3", "1V0_GMSL", "1V8_GMSL", "AO_EIN",
                            "POC_12V", "POC_VIN")):
        T.append(Teil(f"#FLG0{i + 1}", "power:PWR_FLAG", "PWR_FLAG", "", {"1": net}, "Flags", in_bom=False,
                      on_board=False, beschr=f"ERC: {net} wird versorgt", bestueckung="–"))
    return T


# =============================================================================
#  Wachhalter (STM32G030K6), Beschleunigungssensor, Bedienung
# =============================================================================
def bauteile_wachhalter():
    T = []
    S = Sammler(T, "Wachhalter")
    T.append(Teil("U10", "MCU_ST_STM32G0:STM32G030K6Tx", "STM32G030K6T6", "Package_QFP:LQFP-32_7x7mm_P0.8mm",
                  {"1": None, "2": "LSE_IN", "3": "LSE_OUT", "4": "3V3_AO", "5": "GND", "6": "MCU_NRST",
                   "7": "ACC_INT1", "8": "ADC_KL30", "9": "ADC_KL15", "10": "ADC_ID1", "11": "ADC_ID2", "12": "ADC_ID3",
                   "13": "CAM1_EN", "14": "CAM2_EN", "15": "CAM3_EN", "16": "CAM_FLT_N", "17": "5V_AUS", "18": "LUEFTER_EIN",
                   "19": None, "20": "MCU_PWRON", "21": None, "22": "ACC_SCL", "23": "ACC_SDA", "24": "MCU_SWDIO",
                   "25": "MCU_SWCLK", "26": "MCU_IRQ_N", "27": "CM_ALIVE", "28": "LED_MCU", "29": "PUFFER_AKTIV_N",
                   "30": "I2C7_SCL", "31": "I2C7_SDA", "32": "PUFFER_VOLL"}, "Wachhalter",
                  bem="Cortex-M0+, 32 KB, LQFP-32; immer an (3V3_AO, Stopmodus ca. 5 µA)",
                  beschr="Wachhalter: Bordspannung/Zündung messen, 5 V und CM5 schalten, Kameras erkennen und versorgen, "
                         "Beschleunigungssensor; I2C1 = Slave am CM5-I2C7, I2C2 = Beschleunigungssensor",
                  **smd("STM32G030K6")))
    S.C("C50", "100n", "3V3_AO", "GND", "µC VDD", "C100n0402", C0402)
    S.C("C51", "4u7", "3V3_AO", "GND", "µC VDD Puffer", "C4u7", C0603)
    S.C("C52", "100n", "MCU_NRST", "GND", "NRST", "C100n0402", C0402)
    T.append(Teil("Y1", "Device:Crystal", "32,768 kHz", "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
                  {"1": "LSE_IN", "2": "LSE_OUT"}, "Wachhalter", bem="Uhrenquarz 32,768 kHz 3215",
                  beschr="LSE: Uhrzeit läuft weiter, wenn der CM5 aus ist", **smd("XTAL32K")))
    S.C("C53", "8p2", "LSE_IN", "GND", "Lastkapazität LSE (CL 7 pF)", "C8p2", C0402)
    S.C("C54", "8p2", "LSE_OUT", "GND", "Lastkapazität LSE", "C8p2", C0402)
    T.append(Teil("J2", f"{B.FP_LIB}:Stecker_5", "SWD", "Connector_JST:JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical",
                  {"1": "3V3_AO", "2": "MCU_SWDIO", "3": "MCU_SWCLK", "4": "MCU_NRST", "5": "GND", "MP": "GND"},
                  "Wachhalter", bem="JST SH 1,0 mm 5-pol., stehend (Stecker von oben)", beschr="Programmierung Wachhalter (SWD: 3V3, DIO, CLK, NRST, GND)",
                  **smd("JST5")))
    S.R("R50", "100k", "CAM1_EN", "GND", "Kamera 1 aus beim Start")
    S.R("R51", "100k", "CAM2_EN", "GND", "Kamera 2 aus beim Start")
    S.R("R52", "100k", "CAM3_EN", "GND", "Kamera 3 aus beim Start")
    S.R("R53", "10k", "3V3_AO", "CAM_FLT_N", "Fehlermeldung der Kamera-Stromschalter (Open-Drain, verodert)")
    S.R("R54", "100k", "CM_ALIVE", "GND", "CM5 aus = low")
    S.R("R55", "10k", "CM_3V3", "MCU_IRQ_N", "Meldeleitung zum CM5 (Open-Drain, Pull-up an CM5-Seite)")
    S.R("R56", "1k", "LED_MCU", "LED_MCU_A", "Vorwiderstand Wachhalter-LED")
    S.LED("D10", "LED_MCU_A", "GND", "Wachhalter-LED (Diagnose)")
    S.NFET("Q3", "MCU_PWRON", "CM_PWRON_N", "Wachhalter drückt die Ein-Taste des CM5 (PWRON_L)")
    S.R("R57", "100k", "MCU_PWRON", "GND", "Gate aus beim Start")
    # Beschleunigungssensor an I2C2 des Wachhalters (immer an)
    S = Sammler(T, "Beschleunigung")
    T.append(Teil("U11", "Sensor_Motion:LIS3DH", "LIS3DH", "Package_LGA:LGA-16_3x3mm_P0.5mm_LayoutBorder3x5y",
                  {"1": "3V3_AO", "2": None, "3": None, "4": "ACC_SCL", "5": "GND", "6": "ACC_SDA", "7": "ACC_SDO",
                   "8": "3V3_AO", "9": None, "10": "GND", "11": "ACC_INT1", "12": "GND", "13": None, "14": "3V3_AO",
                   "15": None, "16": None}, "Beschleunigung",
                  bem="3-Achsen ±16 g, I2C-Adresse 0x18 (SDO = GND), CS = VDD_IO -> I2C",
                  beschr="Aufprall- und Parkrempler-Erkennung, INT1 weckt den Wachhalter", **smd("LIS3DH")))
    S.C("C55", "100n", "3V3_AO", "GND", "LIS3DH VDD", "C100n0402", C0402)
    S.C("C56", "10u", "3V3_AO", "GND", "LIS3DH VDD Puffer", "C10u", C0603)
    S.R("R58", "4k7", "3V3_AO", "ACC_SCL", "I2C2 Pull-up SCL")
    S.R("R64", "10k", "ACC_SDO", "GND", "SDO low = I2C-Adresse 0x18")
    S.R("R59", "4k7", "3V3_AO", "ACC_SDA", "I2C2 Pull-up SDA")
    # Bedienung am Hauptgerät (nur Service; Ereignistaste sitzt an der Innenraumkamera)
    S = Sammler(T, "Bedienung")
    S.TASTER("SW1", "CM_RESET_N", "Reset CM5 (RESET_L, U13A 92)")
    S.TASTER("SW2", "CM_MASKROM", "Maskrom: beim Einschalten halten -> USB-Download (U13A 93)")
    S.TASTER("SW3", "CM_PWRON_N", "Ein/Aus CM5 (PWRON_L, U13A 99)")
    T.append(Teil("J3", f"{B.FP_LIB}:Stecker_4", "JST SH 4", "Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical",
                  {"1": "GND", "2": "UART2_TX", "3": "UART2_RX", "4": None, "MP": "GND"}, "Bedienung",
                  bem="JST SH 1,0 mm 4-pol., stehend (Stecker von oben); 1 GND, 2 TX (Modul sendet), 3 RX, 4 frei",
                  beschr="Debug-Konsole CM5 UART2 (3,3 V, 1 500 000 Bd)", **smd("JST4")))
    T.append(Teil("J4", "Connector:USB_C_Receptacle", "USB-C Service", "Connector_USB:USB_C_Receptacle_Amphenol_12401610E4-2A",
                  {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "USB2_VBUS", "A9": "USB2_VBUS",
                   "B4": "USB2_VBUS", "B9": "USB2_VBUS", "A5": "USB2_CC2", "B5": "USB2_CC1", "A6": "USB_DP",
                   "B6": "USB_DP", "A7": "USB_DM", "B7": "USB_DM", "A8": None, "B8": None,
                   "A2": "USB3_TX2C_P", "A3": "USB3_TX2C_N", "B11": "USB3_RX2_P", "B10": "USB3_RX2_N",
                   "B2": "USB3_TX1C_P", "B3": "USB3_TX1C_N", "A11": "USB3_RX1_P", "A10": "USB3_RX1_N", "SH": "GND"},
                  "Bedienung", bem="USB-C 24-pol. (Amphenol 12401610E4#2A); VBUS nur zur Erkennung (Gerät wird nicht daraus versorgt)",
                  beschr="SERVICE: USB 3.0 OTG0 (5 Gbit/s, beide Steckerlagen) + USB 2.0 (Maskrom-Flashen)", **smd("USBC24")))
    # USB 3.0: TX-Koppelkondensatoren (Sender = CM5), ESD auf allen SuperSpeed-Leitungen an der Buchse
    for ref, l, pol in (("C57", "1", "P"), ("C58", "1", "N"), ("C59", "2", "P"), ("C69", "2", "N")):
        S.C(ref, "100n", f"USB3_TX{l}_{pol}", f"USB3_TX{l}C_{pol}", f"USB 3.0 TX{l} {pol}: Koppelkondensator 100 nF", "C100n0402", C0402)
    # Lagengruppe der Buchse A2/A3 + B10/B11 (CC1) -> CM5-Lane 2, A10/A11 + B2/B3 (CC2) -> Lane 1: so kreuzen sich die
    # Paare auf dem Weg zu J1 nicht. Ausgleich: CC1/CC2 der Buchse vertauscht an den FUSB302 (meldet die Lage passend).
    for ref, l in (("D5", "2"), ("D6", "1")):
        T.append(Teil(ref, "Power_Protection:TPD4E05U06DQA", "TPD4E05U06", "Package_SON:USON-10_2.5x1.0mm_P0.5mm",
                      {"1": f"USB3_TX{l}C_P", "10": f"USB3_TX{l}C_P", "2": f"USB3_TX{l}C_N", "9": f"USB3_TX{l}C_N",
                       "4": f"USB3_RX{l}_N", "7": f"USB3_RX{l}_N", "5": f"USB3_RX{l}_P", "6": f"USB3_RX{l}_P",
                       "3": "GND", "8": "GND"}, "Bedienung",
                      bem="ESD 4 Leitungen, 0,5 pF, USON-10 Durchgangsführung (1↔10, 2↔9, 4↔7, 5↔6)",
                      beschr=f"ESD USB 3.0 Lage {l} (TX{l} nach den Koppel-C, RX{l})", **smd("TPD4E05U06")))
    # Steckerlage und Rolle: FUSB302B an I2C7 (0x22), Interrupt an CC_INT0_L (J1 96, 3,3 V) wie auf der Radxa-IO-Platine.
    # Nach dem Einschalten liegen die Rd-Pull-downs an CC1/CC2 an (Switches0 = 0x03), auch im Maskrom-Modus ohne Treiber.
    T.append(Teil("U14", "Interface_USB:FUSB302BMPX", "FUSB302B", f"{B.FP_LIB}:WQFN-14-1EP_2.5x2.5mm_P0.5mm_EP1.45x1.45mm",
                  {"1": "USB2_CC2", "14": "USB2_CC2", "10": "USB2_CC1", "11": "USB2_CC1", "2": "USB2_VBUS", "3": "CM_3V3",
                   "4": "CM_3V3", "5": "USBC_INT_N", "6": "I2C7_SCL", "7": "I2C7_SDA", "8": "GND", "9": "GND", "15": "GND",
                   "12": None, "13": None}, "Bedienung",
                  bem="USB-C-Port-Controller, WQFN-14 2,5 × 2,5", beschr="Erkennt Steckerlage (für den USB-3.0-PHY) und Rolle",
                  **smd("FUSB302")))
    S.C("C24", "100n", "CM_3V3", "GND", "FUSB302 VDD", "C100n0402", C0402)
    S.C("C25", "1u", "CM_3V3", "GND", "FUSB302 VDD Puffer", "C1u", C0603)
    S.R("R65", "10k", "CM_3V3", "USBC_INT_N", "FUSB302 INT_N Pull-up (Open-Drain)")
    S.R("R62", "10k", "USB2_VBUS", "USB_VBUSDET", "VBUS-Erkennung 5 V · 20k/30k = 3,3 V (PRÜFEN: Modul hat 4,7 k Pull-up)")
    S.R("R63", "20k", "USB_VBUSDET", "GND", "VBUS-Erkennung unten")
    # ESD/Überspannung an VBUS der Service-Buchse (Entwurf 6): Die Buchse wird nur gespeist (Rechner, 5 V; ohne
    # PD-Aushandlung liefert auch ein PD-Netzteil nur 5 V). SMF5.0A: VRWM 5 V, wie Kameraplatine D1.
    T.append(Teil("D11", "Device:D_TVS", "SMF5.0A", "Diode_SMD:D_SOD-123F", {"1": "USB2_VBUS", "2": "GND"}, "Bedienung",
                  bem="TVS 5 V unidirektional, SOD-123FL (Kathode = Pad 1)", beschr="ESD/Überspannung VBUS der Service-Buchse",
                  **smd("TVS5V")))
    return T


# =============================================================================
#  M.2 (SSD an PCIe-Lane A, WLAN an PCIe-Lane B + USB 2.0), GPS, Audio, Lüfter
# =============================================================================
def m2m_belegung():
    p = {str(n): None for n in list(range(1, 59)) + list(range(67, 76))}
    for n in (2, 4, 12, 14, 16, 18, 70, 72, 74):
        p[str(n)] = "3V3_M2"
    for n in (3, 9, 15, 27, 33, 39, 45, 51, 57, 71, 73):
        p[str(n)] = "GND"
    p.update({"1": "GND", "21": "GND", "75": "GND",
              "41": "PCIE_A_RX_N", "43": "PCIE_A_RX_P", "47": "M2M_TX_N", "49": "M2M_TX_P",
              "53": "PCIE_A_CLK_N", "55": "PCIE_A_CLK_P", "50": "PCIE_A_PERST_N", "52": "PCIE_A_CLKREQ_N",
              "54": "PCIE_A_WAKE_N", "MP": "GND"})
    return p


def m2e_belegung():
    """M.2 Key E (Socket 1), geprüft gegen Radxa-CM5-IO-Schaltplan S. 7 (Prüfliste Abschn. 6)."""
    p = {str(n): None for n in list(range(1, 24)) + list(range(32, 76))}
    for n in (2, 4, 72, 74):
        p[str(n)] = "3V3_WLAN"
    for n in (1, 7, 18, 33, 39, 45, 51, 57, 63, 69, 75):
        p[str(n)] = "GND"
    p.update({"3": "USB_H0_DP", "5": "USB_H0_DM",
              "35": "M2E_TX_P", "37": "M2E_TX_N",              # PETp0/PETn0: SoC sendet -> 100 nF -> Karte (wie M-Key 47/49)
              "41": "PCIE_B_RX_P", "43": "PCIE_B_RX_N",        # PERp0/PERn0: Karte sendet -> SoC RX (Radxa-IO S. 7)
              "47": "PCIE_B_CLK_P", "49": "PCIE_B_CLK_N",
              "52": "PCIE_B_PERST_N", "53": "PCIE_B_CLKREQ_N", "55": "PCIE_B_WAKE_N",
              "54": "M2E_WDIS2_N", "56": "M2E_WDIS1_N", "MP": "GND"})
    return p


def bauteile_peripherie():
    T = []
    # ---------------- M.2 M-Key (SSD) ----------------
    S = Sammler(T, "M.2 SSD")
    T.append(Teil("J5", f"{B.FP_LIB}:M2_MKey", "M.2 M-Key H4.2", f"{B.FP_LIB}:TE_M.2_M_2x38-1MP_P0.5mm",
                  m2m_belegung(), "M.2 SSD", bem="M.2 Key M, 0,5 mm, H 4,2 mm (XKB X1302WVS, pad-gleich zu TE 2199230)",
                  beschr="NVMe-SSD 2230/2242 an PCIe-Lane A (PCIE20_0, U13B) – die von Radxa erprobte Lane", **smd("M2")))
    S.C("C60", "100n", "PCIE_A_TX_P", "M2M_TX_P", "PCIe-Koppelkondensator TX+", "C100n0402", C0402)
    S.C("C61", "100n", "PCIE_A_TX_N", "M2M_TX_N", "PCIe-Koppelkondensator TX−", "C100n0402", C0402)
    S.R("R70", "10k", "CM_3V3", "PCIE_A_CLKREQ_N", "CLKREQ# Pull-up")
    S.R("R71", "10k", "CM_3V3", "PCIE_A_WAKE_N", "WAKE# Pull-up")
    for ref in ("C62", "C63"):
        S.C(ref, "22u", "3V3_M2", "GND", "M.2 3,3 V Puffer", "C22u0805", C0805)
    S.C("C64", "100n", "3V3_M2", "GND", "M.2 3,3 V HF", "C100n0402", C0402)
    for ref, lage in (("H5", "2230"), ("H6", "2242")):
        T.append(Teil(ref, f"{B.FP_LIB}:Mutter_SMD", "M2-Mutter SMD", f"{B.FP_LIB}:Mutter_SMD_M2_D4.35_H2.5",
                      {"1": "GND"}, "M.2 SSD", bem="SMD-Einlötmutter M2, Ø 4,35, H 2,5", beschr=f"Befestigung SSD {lage}",
                      **smd("M2MUTTER")))
    # ---------------- M.2 E-Key (WLAN/BT) ----------------
    S = Sammler(T, "M.2 WLAN")
    T.append(Teil("J6", f"{B.FP_LIB}:M2_EKey", "M.2 E-Key", f"{B.FP_LIB}:TE_M.2_E_2x38-1MP_P0.5mm",
                  m2e_belegung(), "M.2 WLAN", bem="M.2 Key E, Foxconn AS0BC21-S30BE-7H (pad-gleich zu TE-Footprint)",
                  beschr="WLAN/BT-Karte 2230 an PCIe-Lane B (PCIE20_2, J1) + USB 2.0 Host 0 (Ausweg: USB-WLAN-Karte)",
                  **smd("M2E")))
    S.C("C65", "100n", "PCIE_B_TX_P", "M2E_TX_P", "PCIe-Koppelkondensator TX+", "C100n0402", C0402)
    S.C("C66", "100n", "PCIE_B_TX_N", "M2E_TX_N", "PCIe-Koppelkondensator TX−", "C100n0402", C0402)
    S.R("R72", "10k", "CM_3V3", "PCIE_B_CLKREQ_N", "CLKREQ# Pull-up")
    S.R("R73", "10k", "CM_3V3", "PCIE_B_WAKE_N", "WAKE# Pull-up")
    S.R("R74", "10k", "3V3_WLAN", "M2E_WDIS1_N", "W_DISABLE1# hoch = WLAN an")
    S.R("R75", "10k", "3V3_WLAN", "M2E_WDIS2_N", "W_DISABLE2# hoch = BT an")
    S.C("C67", "22u", "3V3_WLAN", "GND", "M.2-E 3,3 V Puffer", "C22u0805", C0805)
    S.C("C68", "100n", "3V3_WLAN", "GND", "M.2-E 3,3 V HF", "C100n0402", C0402)
    T.append(Teil("H7", f"{B.FP_LIB}:Mutter_SMD", "M2-Mutter SMD", f"{B.FP_LIB}:Mutter_SMD_M2_D4.35_H2.5",
                  {"1": "GND"}, "M.2 WLAN", bem="SMD-Einlötmutter M2 (Höhe an Foxconn-Buchse anpassen, PRÜFEN)",
                  beschr="Befestigung WLAN-Karte 2230", **smd("M2MUTTER")))
    # ---------------- GPS ----------------
    S = Sammler(T, "GPS")
    T.append(Teil("U12", "RF_GPS:MAX-M10S", "MAX-M10S", f"{B.FP_LIB}:ublox_MAX",
                  {"1": "GND", "2": "GPS_TXD", "3": "GPS_RXD", "4": "GPS_PPS", "5": None, "6": "3V3_AO", "7": "3V3_SYS",
                   "8": "3V3_SYS", "9": None, "10": "GND", "11": "GPS_RF", "12": "GND", "13": None, "14": "GPS_VCC_RF",
                   "15": None, "16": None, "17": None, "18": "GPS_SAFEBOOT_N"}, "GPS",
                  bem="u-blox M10, LCC-18; VIO_SEL offen = 3,3 V (PRÜFEN), V_BCKP an 3V3_AO (Warmstart)",
                  beschr="GPS: Ort, Geschwindigkeit, Uhrzeit, PPS; UART5_M1 (3,3 V)", **smd("MAXM10S")))
    S.C("C70", "100n", "3V3_SYS", "GND", "GPS VCC", "C100n0402", C0402)
    S.C("C71", "10u", "3V3_SYS", "GND", "GPS VCC Puffer", "C10u", C0603)
    S.C("C72", "100n", "3V3_AO", "GND", "GPS V_BCKP", "C100n0402", C0402)
    T.append(Teil("J7", f"{B.FP_LIB}:UFL", "U.FL", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical",
                  {"1": "GPS_ANT", "2": "GND"}, "GPS", bem="U.FL-Buchse 50 Ω", beschr="Aktive GPS-Antenne (Scheibe)",
                  **smd("UFL")))
    S.C("C73", "47p", "GPS_ANT", "GPS_RF", "HF-Koppelkondensator (PRÜFEN: u-blox-Integrationshandbuch)", "C47p", C0402)
    S.R("R76", "10", "GPS_VCC_RF", "GPS_ANT_V", "Antennenspeisung Schutzwiderstand; aktive Antenne für ca. 3 V wählen", )
    S.L("L6", "27nH", "GPS_ANT_V", "GPS_ANT", "Bias-T für die aktive Antenne (PRÜFEN: 27 nH u-blox-Empfehlung)",
        "Inductor_SMD:L_0402_1005Metric", "L27n")
    S.C("C74", "10n", "GPS_ANT_V", "GND", "Antennenspeisung Abblock (u-blox C14)", "C10n_X7R", C0402)
    S.R("R77", "10k", "3V3_SYS", "GPS_SAFEBOOT_N", "SAFEBOOT_N hoch (optional, Testpunkt für Firmware-Notfall)")
    # ---------------- Audio (ES8388, externes Elektret-Mikrofon) ----------------
    S = Sammler(T, "Audio")
    T.append(Teil("U13", "Audio:ES8388", "ES8388", f"{B.FP_LIB}:QFN-28-1EP_4x4mm_P0.45mm_EP2.6x2.6mm",
                  {"1": "I2S_MCLK", "2": "CM_1V8", "3": "CM_1V8", "4": "GND", "5": "I2S_SCLK", "6": "I2S_SDO",
                   "7": "I2S_LRCK", "8": "I2S_SDI", "9": None, "10": "ES_VREF", "11": None, "12": None, "13": "GND",
                   "14": None, "15": None, "16": "AUDIO_3V3", "17": "AUDIO_3V3", "18": "GND", "19": "ES_ADCVREF",
                   "20": "ES_VMID", "21": None, "22": None, "23": "MIC_R", "24": "MIC_L", "25": None, "26": "GND",
                   "27": "I2C8_SDA", "28": "I2C8_SCL", "29": "GND"}, "Audio",
                  bem="Audio-Codec, QFN-28 4×4; I2C-Adresse 0x10 (CE = GND); digital 1,8 V, analog 3,3 V",
                  beschr="Mikrofoneingang LIN1 (externes Elektret-Mikrofon), Ausgänge unbenutzt", **smd("ES8388")))
    S.FB("FB1", "3V3_SYS", "AUDIO_3V3", "Analogversorgung Codec")
    S.C("C80", "10u", "AUDIO_3V3", "GND", "Codec AVDD/HPVDD", "C10u", C0603)
    S.C("C81", "100n", "AUDIO_3V3", "GND", "Codec AVDD HF", "C100n0402", C0402)
    S.C("C82", "100n", "CM_1V8", "GND", "Codec DVDD/PVDD HF", "C100n0402", C0402)
    S.C("C83", "10u", "ES_VMID", "GND", "VMID 10 µF (Prüfliste Abschn. 4)", "C10u", C0603)
    S.C("C89", "100n", "ES_VMID", "GND", "VMID HF", "C100n0402", C0402)
    S.C("C84", "10u", "ES_ADCVREF", "GND", "ADCVREF 10 µF", "C10u", C0603)
    S.C("C79", "100n", "ES_ADCVREF", "GND", "ADCVREF HF", "C100n0402", C0402)
    S.C("C85", "10u", "ES_VREF", "GND", "VREF 10 µF", "C10u", C0603)
    S.C("C78", "10u", "CM_1V8", "GND", "Codec DVDD/PVDD Puffer", "C10u", C0603)
    # Klinkenbuchse PJ-327F-5A (Nutzerwahl 06.12.2026), Belegung laut Datenblatt: 1 = Schaft, 2 = Ring 2, 3 = Ring 1,
    # 4 = Spitze, 5 = Steckerkennung (liegt bei gestecktem Stecker am Schaft). Mikrofonstecker (zwei- oder dreipolig):
    # Spitze = Signal + Speisung, Ring 1 = eigene Speisung über R29, Ring 2 und Schaft = Masse.
    T.append(Teil("J8", f"{B.FP_LIB}:Klinke", "3,5-mm-Klinke", f"{B.FP_LIB}:Jack_3.5mm_KoreanHropartsElec_PJ-327F-5A_Horizontal",
                  {"1": "GND", "2": "GND", "3": "MIC_RING", "4": "MIC_BUCHSE", "5": None}, "Audio",
                  bem="Klinkenbuchse 3,5 mm SMD (PJ-327F-5A, vierpolig mit Steckerkennung); 1 Schaft, 2 Ring 2, 3 Ring 1, "
                      "4 Spitze, 5 Kennung (unbenutzt)",
                  beschr="Externes Elektret-Mikrofon mit Speisespannung (Plug-in-Power)", **smd("KLINKE")))
    S.R("R80", "2k2", "MIC_BIAS", "MIC_BUCHSE", "Speisespannung Elektret-Mikrofon (Spitze)")
    # Ring getrennt über eigenen Widerstand speisen (PC-Belegung): Mit Spitze und Ring direkt verbunden hätte ein
    # zweipoliger Mono-Stecker das Signal kurzgeschlossen (sein Schaft liegt auf dem Ring-Kontakt).
    S.R("R29", "2k2", "MIC_BIAS", "MIC_RING", "Speisespannung am Ring (dreipolige PC-Mikrofone); Mono-Stecker legt den Ring nur auf Masse")
    S.R("R81", "100", "AUDIO_3V3", "MIC_BIAS", "Siebung Mikrofonspeisung")
    S.C("C86", "10u", "MIC_BIAS", "GND", "Siebung Mikrofonspeisung", "C10u", C0603)
    S.C("C87", "1u", "MIC_BUCHSE", "MIC_L", "Koppelkondensator Mikrofon -> LIN1", "C1u", C0603)
    S.C("C88", "1u", "MIC_R", "GND", "RIN1 auf Wechselstrom-Masse (Mono)", "C1u", C0603)
    # ESD an der Mikrofonbuchse (Entwurf 6): Spitze und Ring an I/O1/I/O2, Klemmschiene (Pin 5) an MIC_BIAS (3,3 V, C86)
    T.append(Teil("D8", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
                  {"1": "MIC_BUCHSE", "6": None, "3": "MIC_RING", "4": None, "2": "GND", "5": "MIC_BIAS"}, "Audio",
                  bem="ESD Mikrofonbuchse, SOT-23-6, 3,5 pF (für Ton unkritisch)",
                  beschr="ESD Mikrofonbuchse J8: Spitze und Ring", **smd("USBLC6")))
    # ---------------- Lüfter ----------------
    S = Sammler(T, "Lüfter")
    T.append(Teil("J9", f"{B.FP_LIB}:Stecker_4_ohne_MP", "Lüfter 4-pol.", "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical",
                  {"1": "GND", "2": "LUEFTER_5V", "3": "LUEFTER_TACHO", "4": "LUEFTER_PWM_OD"}, "Lüfter",
                  bem="PC-Lüfterbuchse 4-pol. 2,54 mm (Molex 47053-1000; Footprint PRÜFEN gegen Molex-Zeichnung)",
                  beschr="Lüfter 5 V mit PWM und Tacho (Belegung wie PC: GND, +V, Tacho, PWM)",
                  bestueckung="THT (JLC oder Hand)", lcsc=SMD_TEILE["LUEFTER4"][0], mpn="47053-1000", hersteller="Molex",
                  hoehe=11.0))
    S.NFET("Q4", "LUEFTER_PWM", "LUEFTER_PWM_OD", "PWM Open-Drain (PWM11_M3, J1 18), invertiert")
    S.R("R90", "100k", "LUEFTER_PWM", "GND", "Gate aus beim Booten -> Lüfter voll (sicherer Zustand)")
    S.R("R91", "10k", "CM_3V3", "LUEFTER_TACHO", "Tacho Pull-up (Open-Collector im Lüfter)")
    S.C("C90", "10u", "LUEFTER_5V", "GND", "Lüfter Puffer", "C10u", C0603)
    # Lüfter abschaltbar: im Nachlauf zieht er sonst 0,25–1 W aus dem Superkondensator (Einschalt-Simulation 2.3)
    T.append(Teil("Q5", "Transistor_FET:AO3401A", "AO3401A", SOT23, {"1": "LUEFTER_G", "2": "5V_SYS", "3": "LUEFTER_5V"},
                  "Lüfter", bem="P-MOSFET 30 V SOT-23", beschr="Lüfter-Versorgung (Gate low = an)", **smd("AO3401A")))
    S.R("R92", "100k", "5V_SYS", "LUEFTER_G", "P-FET aus, wenn Q6 sperrt")
    S.NFET("Q6", "LUEFTER_EIN", "LUEFTER_G", "Wachhalter schaltet den Lüfter (high = an)")
    S.R("R17", "100k", "3V3_AO", "LUEFTER_EIN", "Lüfter an, solange der Wachhalter nichts tut (sicherer Zustand)")
    # ---------------- Mechanik ----------------
    # H1–H4 Ecken/Rand, H8–H10 im Nordstreifen zwischen USB-C- und FAKRA-Buchse jeder Kamera (Steckkräfte)
    for i in (1, 2, 3, 4, 8, 9, 10):
        T.append(Teil(f"H{i}", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3",
                      {}, "Mechanik", in_bom=False, bem="Befestigung Gehäuse M3", beschr="Befestigungsloch",
                      bestueckung="–"))
    for i in range(3):
        T.append(Teil(f"FID{i + 1}", "Mechanical:Fiducial", "Fiducial", "Fiducial:Fiducial_1mm_Mask2mm", {},
                      "Mechanik", in_bom=False, bem="Passermarke", beschr="Fiducial", bestueckung="–"))
    return T


# =============================================================================
#  Kamerabuchsen (3 × USB-C 24-pol. mit GMSL2, Umschalter für die Steckerlage)
# =============================================================================
def bauteile_kamerabuchsen():
    """Je Kamera zwei feste Buchsen, gewählt wird nur durch Umstecken des Kabels (kein Löten, keine Brücke):
    USB-C (eigene Belegung, kein USB!): VBUS = 5 V zur Kamera (über TPS2051C), SBU1+SBU2 = Kennung (Kamera: Widerstand
    nach GND; hier Pull-up 10 k an 3V3_AO -> ADC des Wachhalters), RX1- oder RX2-Paar = GMSL2 (je nach Steckerlage),
    Auswahl mit HD3SS3212 (SEL vom CM5). TX-Paare und CC offen (Ladegeräte liefern ohne Rd keine Spannung).
    D+/D−: nur an J12 (Kamera 2 = Innenraum) USB 2.0 Host 1 des CM5 für den Touch-Bildschirm der Innenraumkamera
    (Entwurf 6); an J11/J13 offen.
    ESD (Entwurf 6): je Buchse ein TPD4E05U06 (D21–D23) auf den vier GMSL-Leitungen zwischen Koppel-C und Weiche 1,
    je Koaxbuchse einer (D24–D26) zwischen 50-V-Koppel-C und Weiche 2 (dort 0 V Gleichspannung).
    FAKRA-Koax: GMSL2 50 Ω + 12 V PoC (eFuse TPS25961 aus POC_12V). Umschalter 2 (HD3SS3212) wählt zwischen dem
    USB-C-Zweig (B) und Koax (C); CAMk_KOAX_EIN vom CM5 schaltet Umschalter 2 und die Koaxspeisung gleichzeitig.
    Firmware: Kennung erkannt -> USB-C (KOAX_EIN low); sonst KOAX_EIN high + MAX96724-Link auf Koax (CXTP)."""
    T = []
    sel = {1: "CAM1_SEL", 2: "CAM2_SEL", 3: "CAM3_SEL"}
    for k in (1, 2, 3):
        gr = f"Kamera {k}"
        S = Sammler(T, gr)
        n = 100 + 20 * (k - 1)
        # J12 mit eigenem Symbol (alle 24 Stifte einzeln): im KiCad-Symbol liegen die vier VBUS-Stifte aufeinander
        T.append(Teil(f"J{10 + k}", f"{B.FP_LIB}:USBC_24" if k == 2 else "Connector:USB_C_Receptacle", f"Kamera {k}",
                      "Connector_USB:USB_C_Receptacle_Amphenol_12401610E4-2A",
                      {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND",
                       # J12: VBUS nur an A9/B4 (Westseite). A4/B9 liegen östlich der D+/D−-Stifte und wären nur über
                       # eine Kreuzung mit ihnen erreichbar; der Stecker verbindet alle vier VBUS-Stifte (2 × 1,25 A).
                       "A4": None if k == 2 else f"CAM{k}_VBUS", "A9": f"CAM{k}_VBUS", "B4": f"CAM{k}_VBUS",
                       "B9": None if k == 2 else f"CAM{k}_VBUS",
                       "A2": None, "A3": None, "B2": None, "B3": None, "A5": None, "B5": None,
                       "A6": "USB_H1_DP" if k == 2 else None, "A7": "USB_H1_DM" if k == 2 else None,
                       "B6": "USB_H1_DP" if k == 2 else None, "B7": "USB_H1_DM" if k == 2 else None,
                       "A8": f"CAM{k}_ID", "B8": f"CAM{k}_ID",
                       "B11": f"CAM{k}_RX1_P", "B10": f"CAM{k}_RX1_N", "A11": f"CAM{k}_RX2_P", "A10": f"CAM{k}_RX2_N",
                       "SH": "GND"}, gr,
                      bem="USB-C 24-pol. (Amphenol 12401610E4#2A), EIGENE BELEGUNG: GMSL2 + 5 V"
                          + (" + USB 2.0 (D+/D−) für den Bildschirm der Innenraumkamera" if k == 2 else ", kein USB"),
                      beschr=f"Kamera {k} ({('Front', 'Innenraum', 'Heck')[k - 1]}): vollwertiges USB-C-3.x-Kabel nötig",
                      **smd("USBC24")))
        # Kamera 2 (Innenraum) speist ab Entwurf 6 auch den Touch-Bildschirm: TPS2065C (1 A, Grenze 1,3/1,55/1,8 A)
        # statt TPS2051C (0,5 A, Grenze 0,67/0,85/1,01 A); gleiche Familie, gleiche Belegung (SLVSAU6I Tab. 5-2).
        typ, strom = ("TPS2065C", "1 A mit Begrenzung (1,3–1,8 A)") if k == 2 else ("TPS2051C", "0,5 A mit Begrenzung (typ. 1 A Kurzschluss)")
        T.append(Teil(f"U{20 + k}", "Power_Management:TPS2051CDBV", typ, "Package_TO_SOT_SMD:SOT-23-5",
                      {"1": f"CAM{k}_VBUS", "2": "GND", "3": "CAM_FLT_N", "4": f"CAM{k}_EN", "5": "5V_SYS"}, gr,
                      bem=f"Stromschalter {strom}, SOT-23-5",
                      beschr=f"Kamera-{k}-Versorgung: erst nach erkannter Kennung ein (Wachhalter)", **smd(typ)))
        S.C(f"C{n}", "10u", f"CAM{k}_VBUS", "GND", "Kamera-VBUS Puffer", "C10u", C0603)
        S.C(f"C{n + 1}", "100n", "5V_SYS", "GND", "Stromschalter Eingang", "C100n0402", C0402)
        S.R(f"R{n}", "10k", "3V3_AO", f"CAM{k}_ID", "Kennung: Pull-up (Kamera: Widerstand nach GND)")
        S.R(f"R{n + 1}", "1k", f"CAM{k}_ID", f"ADC_ID{k}", "Schutzwiderstand zum ADC")
        S.C(f"C{n + 2}", "100n", f"ADC_ID{k}", "GND", "ADC-Filter Kennung", "C100n0402", C0402)
        # GMSL2: Buchse -> 100 nF -> ESD -> HD3SS3212 (B = RX2 = Westpaar, C = RX1 = Ostpaar; so kreuzungsfrei im
        # Layout) -> A -> 100 nF -> MAX96724; Vorspannung 1 k nach GND. Koppel-C ab Entwurf 6 in 50 V: Bei einer
        # Entladung in den Buchsenstift fließt die Ladung durch den Kondensator in die ESD-Diode dahinter
        # (8 kV · 150 pF / 100 nF = 12 V, 15 kV Luft = 22,5 V zusätzlich zur Klemmspannung).
        for paar, port in (("RX1", "C"), ("RX2", "B")):
            for pol in ("P", "N"):
                S.C(f"C{n + 3 + ('RX1', 'RX2').index(paar) * 2 + ('P', 'N').index(pol)}", "100n",
                    f"CAM{k}_{paar}_{pol}", f"CAM{k}_{port}_{pol}", f"Koppel-C Buchse {paar}{pol} -> ESD -> Umschalter {port}",
                    "C100n50V_0402", C0402)
        # ESD der vier GMSL-Leitungen der USB-C-Buchse, Durchgangsführung direkt über den B/C-Pins der Weiche 1:
        # TPD4E05U06 (TI SLLSEG6: 0,5 pF typ. bei 2,5 V, VRWM 5,5 V, IEC 61000-4-2 ±12 kV Kontakt / ±15 kV Luft,
        # unidirektional; die Leitungen liegen kondensatorgekoppelt bei 0 V, Signalhub ±0,25 V).
        T.append(Teil(f"D{20 + k}", "Power_Protection:TPD4E05U06DQA", "TPD4E05U06", "Package_SON:USON-10_2.5x1.0mm_P0.5mm",
                      {"1": f"CAM{k}_B_P", "10": f"CAM{k}_B_P", "2": f"CAM{k}_B_N", "9": f"CAM{k}_B_N",
                       "4": f"CAM{k}_C_P", "7": f"CAM{k}_C_P", "5": f"CAM{k}_C_N", "6": f"CAM{k}_C_N",
                       "3": "GND", "8": "GND"}, gr,
                      bem="ESD 4 Leitungen, 0,5 pF, USON-10 Durchgangsführung (1↔10, 2↔9, 4↔7, 5↔6)",
                      beschr=f"ESD Kamera {k} USB-C: RX2 (B) und RX1 (C) hinter den Koppel-C", **smd("TPD4E05U06")))
        T.append(Teil(f"U{23 + k}", f"{B.FP_LIB}:HD3SS3212", "HD3SS3212", f"{B.FP_LIB}:DHVQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
                      {"1": None, "2": "GND", "3": f"CAM{k}_A_P", "4": f"CAM{k}_A_N", "5": "GND", "6": "3V3_SYS",
                       "7": None, "8": None, "9": sel[k], "10": None, "11": "GND", "12": None, "13": None,
                       "14": f"CAM{k}_C_N", "15": f"CAM{k}_C_P", "16": None, "17": None, "18": f"CAM{k}_B_N",
                       "19": f"CAM{k}_B_P", "20": "GND", "21": "GND"}, gr,
                      bem="2:1-Differenzschalter 8 GHz, DHVQFN-20 2,5×4,5; OEn = GND; SEL low = B (RX2), high = C (RX1)",
                      beschr=f"Steckerlage Kamera {k}: CM5 schaltet um, bis der MAX96724 Lock meldet", **smd("HD3SS3212")))
        S.C(f"C{n + 7}", "100n", "3V3_SYS", "GND", "HD3SS3212 VCC", "C100n0402", C0402)
        S.R(f"R{n + 2}", "1k", f"CAM{k}_A_P", "GND", "Vorspannung USB-C-Zweig (TI: Koppel-C beidseitig -> RBIAS 1 k)")
        S.R(f"R{n + 3}", "1k", f"CAM{k}_A_N", "GND", "Vorspannung USB-C-Zweig")
        S.R(f"R{n + 4}", "100k", sel[k], "GND", "SEL low beim Start = B = RX2")
        S.C(f"C{n + 8}", "100n", f"CAM{k}_M_P", f"GMSL_SIO{'ACD'[k - 1]}_P", "Koppel-C Umschalter 2 -> MAX96724 (Datenblatt: 0,1 µF)", "C100n0402", C0402)
        S.C(f"C{n + 9}", "100n", f"CAM{k}_M_N", f"GMSL_SIO{'ACD'[k - 1]}_N", "Koppel-C Umschalter 2 -> MAX96724", "C100n0402", C0402)
        # --- Umschalter 2: A = MAX96724 (über C(n+8/9)), B = USB-C-Zweig (Umschalter 1 A), C = Koax
        m = 200 + 10 * (k - 1)
        ein = f"CAM{k}_KOAX_EIN"
        T.append(Teil(f"U{26 + k}", f"{B.FP_LIB}:HD3SS3212", "HD3SS3212", f"{B.FP_LIB}:DHVQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
                      {"1": None, "2": "GND", "3": f"CAM{k}_M_P", "4": f"CAM{k}_M_N", "5": "GND", "6": "3V3_SYS",
                       "7": None, "8": None, "9": ein, "10": None, "11": "GND", "12": None, "13": None,
                       "14": f"CAM{k}_KOAX_ABS", "15": f"CAM{k}_KOAX_SIG", "16": None, "17": None, "18": f"CAM{k}_A_N",
                       "19": f"CAM{k}_A_P", "20": "GND", "21": "GND"}, gr,
                      bem="2:1-Differenzschalter 8 GHz, DHVQFN-20 2,5×4,5; OEn = GND; SEL low = B (USB-C), high = C (Koax)",
                      beschr=f"Kabelwahl Kamera {k}: USB-C oder Koax (SEL = CAM{k}_KOAX_EIN vom CM5)", **smd("HD3SS3212")))
        S.C(f"C{m}", "100n", "3V3_SYS", "GND", "Umschalter 2 VCC", "C100n0402", C0402)
        # Koax-Zweig: SIOP -> C(n+8) -> Umschalter -> 100 nF/50 V -> FAKRA-Mitte; SION -> C(n+9) -> Umschalter -> 49,9 Ω
        # (Datenblatt: unbenutzte Seite 100 nF + 49,9 Ω nach GND). Eigene 1-k-Vorspannung, weil Umschalter und
        # Koaxspeisung gleichzeitig schalten: Beim Abschalten ist der Zweig schon abgewählt, während die 12 V abklingen.
        S.R(f"R{m + 4}", "1k", f"CAM{k}_KOAX_SIG", "GND", "Vorspannung Koax-Zweig (hält den Knoten auf 0 V, auch abgewählt)")
        # ESD am Koax hinter dem 50-V-Koppel-C (KOAX_SIG liegt über 1 kΩ auf 0 V; auf der Buchsenseite stehen 12 V PoC).
        # Kanal 1 = Signal, Kanal 2 = abgeschlossene SION-Seite (gleiche Last an beiden Eingängen der Weiche),
        # Kanäle 4/5 unbenutzt an GND.
        T.append(Teil(f"D{23 + k}", "Power_Protection:TPD4E05U06DQA", "TPD4E05U06", "Package_SON:USON-10_2.5x1.0mm_P0.5mm",
                      {"1": f"CAM{k}_KOAX_SIG", "10": f"CAM{k}_KOAX_SIG", "2": f"CAM{k}_KOAX_ABS", "9": f"CAM{k}_KOAX_ABS",
                       "4": "GND", "7": "GND", "5": "GND", "6": "GND", "3": "GND", "8": "GND"}, gr,
                      bem="ESD, 0,5 pF, USON-10 Durchgangsführung; Kanäle 4/5 unbenutzt an GND",
                      beschr=f"ESD Kamera {k} Koax: hinter dem Koppel-C, direkt über den C-Pins der Weiche 2",
                      **smd("TPD4E05U06")))
        S.C(f"C{m + 1}", "100n", f"CAM{k}_KOAX_SIG", f"CAM{k}_KOAX", "Koax-Koppel-C 50 V (sperrt die 12-V-Speisung)", "C100n50V_0402", C0402)
        S.R(f"R{m}", "49R9", f"CAM{k}_KOAX_ABS", "GND", "Koax-Abschluss der SION-Seite (mit C(n+9): 100 nF + 49,9 Ω)")
        T.append(Teil(f"J{13 + k}", "Connector:Conn_Coaxial", f"Kamera {k} Koax", f"{B.FP_LIB}:{FP_FAKRA}",
                      {"1": f"CAM{k}_KOAX", "2": "GND"}, gr,
                      bem="FAKRA-Randbuchse Kinghelm KH-FAKRA-Z-CB (Codierung Z), Kante genau an der Footprint-Linie",
                      beschr=f"Kamera {k} über Koax 50 Ω (GMSL2 + 12 V PoC), wahlweise statt USB-C", **smd("FAKRA")))
        # PoC: 560 nH (Leitungsseite) + 22 µH ∥ 5,1 k wie auf der Kameraplatine
        S.L(f"L{7 + 2 * k}", "560nH", f"CAM{k}_KOAX", f"CAM{k}_POC_L", "PoC-Drossel Leitungsseite 560 nH 0402 (300 mA)",
            "Inductor_SMD:L_0402_1005Metric", "L560n")
        S.L(f"L{8 + 2 * k}", "22µH", f"CAM{k}_POC_L", f"CAM{k}_POC", "PoC-Drossel 22 µH 1210", "Inductor_SMD:L_1210_3225Metric",
            "L22u_POC")
        S.R(f"R{m + 1}", "5k1", f"CAM{k}_POC_L", f"CAM{k}_POC", "Parallelwiderstand zur 22-µH-Drossel (wie Kameraplatine)")
        S.C(f"C{m + 2}", "100n", f"CAM{k}_POC", "GND", "PoC-Abblockung 50 V", "C100n50V_0402", C0402)
        S.C(f"C{m + 3}", "10n", f"CAM{k}_POC", "GND", "PoC-Abblockung HF", "C10n", C0402)
        S.R(f"R{m + 5}", "100k", f"CAM{k}_POC", "GND", "Ableitwiderstand: Koaxbuchse nach dem Abschalten spannungsfrei")
        T.append(Teil(f"U{33 + k}", f"{B.FP_LIB}:TPS25961", "TPS25961", "Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
                      {"1": f"CAM{k}_POC", "2": "POC_OV", "3": f"CAM{k}_ILIM", "4": "GND", "5": ein, "6": "POC_12V",
                       "7": "GND"}, gr,
                      bem="eFuse 2,7–19 V, 106 mΩ, WSON-6 2 × 2; Anstieg 5,17 V/ms, Wiederanlauf nach Übertemperatur (110 ms)",
                      beschr=f"Koaxspeisung Kamera {k}: Grenze 0,52 A, Kurzschluss 5 µs, aus über 13,6 V (POC_OV)",
                      **smd("TPS25961")))
        S.C(f"C{m + 4}", "100n", "POC_12V", "GND", "eFuse-Eingang", "C100n", C0603)
        S.R(f"R{m + 2}", "150k", f"CAM{k}_ILIM", "GND",
            "ILIM 150 k -> 0,35 A (Datenblatt 100 k = 0,516 A, I ≈ 52/R[kΩ]); Kurzschluss einer Kamera bleibt im Rahmen "
            "des Aufwärtswandlers (3 A Schalterstrom)")
        S.R(f"R{m + 3}", "100k", ein, "GND", "Koax aus (USB-C-Zweig, keine Speisung), solange der CM5-GPIO hochohmig ist")
    # USB 2.0 Host 1 des CM5 (J1 45/47) an D+/D− von J12: Touch-Bildschirm der Innenraumkamera (Entwurf 6).
    # USBLC6-2SC6 (ST DS: 3,5 pF max., IEC 61000-4-2 Stufe 4, VRM 5,25 V): I/O1 = 1/6, I/O2 = 3/4, GND 2, VBUS 5.
    T.append(Teil("D27", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
                  {"1": "USB_H1_DP", "6": None, "3": "USB_H1_DM", "4": None, "2": "GND", "5": "5V_SYS"}, "Kamera 2",
                  bem="ESD USB 2.0, SOT-23-6; Leitungen über Stich-Vias an Pin 1/3 (Pin 6/4 intern verbunden, offen); "
                      "Klemmschiene Pin 5 an 5V_SYS",
                  beschr="ESD D+/D− der Innenraum-Kamerabuchse J12 (USB 2.0 für den Bildschirm)", **smd("USBLC6")))
    return T


# =============================================================================
#  GMSL2-Deserialisierer MAX96724 (Quelle: recherche/max96724_max96717.md, Datenblatt Rev 4)
# =============================================================================
def bauteile_gmsl():
    """3 Links (A = Kamera 1, C = Kamera 2, D = Kamera 3) STP 6 Gbit/s, Link B unbenutzt (50 Ω AC nach GND).
    CSI-Ausgang: alle 5 Paare im Layout P/N getauscht (Register MIPI_PHY5/6 pol_map: alle invertieren).
    CSI-Port A 4 Lanes D-PHY -> CM5. VDD 1,0 V (interner Regler umgangen), VDD18 1,8 V, VTERM 1,2 V, VDDIO = CM_1V8
    (Pegel des Kamerabusses I2C8). Straps: CFG0 R2 = 10 k (Adresse 0x4E / 7 Bit 0x27), CFG1 56,2k/44,2k = STP GMSL2 6 Gbit/s."""
    T = []
    S = Sammler(T, "GMSL")
    T.append(Teil("U30", f"{B.FP_LIB}:MAX96724", "MAX96724", f"{B.FP_LIB}:QFN-56-1EP_8x8mm_P0.5mm_EP5.6x5.6mm",
                  {"1": None, "2": None, "3": "CAM_TASTER", "4": "GMSL_CFG0", "5": "GMSL_SIOD_P", "6": "GMSL_SIOD_N",
                   "7": "1V8_GMSL", "8": "GMSL_CAPVDD", "9": "GMSL_SIOC_N", "10": "GMSL_SIOC_P", "11": "GMSL_PWDN_N",
                   "12": None, "13": "GMSL_LOCK", "14": "GMSL_ERRB", "15": "GMSL_X1", "16": "GMSL_X2", "17": "GMSL_XRES",
                   "18": "GMSL_SIOB_P", "19": "GMSL_SIOB_N", "20": "GMSL_CAPVDD", "21": "1V8_GMSL", "22": "GMSL_SIOA_N",
                   "23": "GMSL_SIOA_P", "24": "CM_1V8", "25": "GMSL_CFG1", "26": None, "27": None, "28": "I2C8_SDA",
                   "29": "I2C8_SCL", "30": "1V2_GMSL", "31": "CSI_D0_N", "32": "CSI_D0_P", "33": None, "34": None,
                   "35": "CSI_D1_N", "36": "CSI_D1_P", "37": "CSI_D2_N", "38": "CSI_D2_P", "39": "CSI_CLK_N",
                   "40": "CSI_CLK_P", "41": "CSI_D3_N", "42": "CSI_D3_P", **{str(n): None for n in range(43, 55)},
                   "55": "1V0_GMSL", "56": "1V0_GMSL", "57": "GND"}, "GMSL",
                  bem="GMSL2-Quad-Deserialisierer 6 Gbit/s, TQFN-SW-56 8×8 (T5688Y+6C; EP-Maß PRÜFEN gegen 90-100048)",
                  beschr="3 Kameras -> CSI-Port A (4 Lanes D-PHY, 2,5 Gbit/s/Lane) -> CM5; I2C 0x27 an I2C8 (1,8 V); "
                         "MFP2 = Taster der Innenraumkamera (Weiterleitung von Link C), LOCK = MFP4, ERRB = MFP5",
                  **smd("MAX96724")))
    # Versorgung: 1,0 V und 1,8 V aus 5V_SYS (TLV62569), 1,2 V aus 3V3_SYS (AP2112K)
    for ref, netz, sw, fb, l, r, c, wert in (
            ("U31", "1V0_GMSL", "SW_1V0", "FB_1V0", "L7", ("R150", "10k", "R151", "15k"), ("C150", "C151", "C152"),
             "VDD 1,0 V (0,95–1,05 V), bis 0,75 A: FB 0,6 V · (1 + 10/15) = 1,00 V"),
            ("U32", "1V8_GMSL", "SW_1V8G", "FB_1V8G", "L8", ("R152", "20k", "R153", "10k"), ("C153", "C154", "C155"),
             "VDD18 1,8 V, bis 0,33 A: FB 0,6 V · (1 + 20/10) = 1,80 V")):
        T.append(Teil(ref, "Regulator_Switching:TLV62569DBV", "TLV62569", "Package_TO_SOT_SMD:SOT-23-5",
                      {"1": "5V_SYS", "2": "GND", "3": sw, "4": "5V_SYS", "5": fb}, "GMSL",
                      bem="Buck 2,5–5,5 V, 2 A, SOT-23-5", beschr=wert, **smd("TLV62569")))
        S.L(l, "2,2µH", sw, netz, "Speicherdrossel 2,2 µH", "Inductor_SMD:L_1008_2520Metric", "L2u2")
        S.R(r[0], r[1], netz, fb, "FB oben")
        S.R(r[2], r[3], fb, "GND", "FB unten")
        S.C(c[0], "10u", "5V_SYS", "GND", "Buck-Eingang", "C10u", C0603)
        S.C(c[1], "10u", netz, "GND", "Buck-Ausgang", "C10u", C0603)
        S.C(c[2], "10u", netz, "GND", "Buck-Ausgang", "C10u", C0603)
    T.append(Teil("U33", "Regulator_Linear:AP2112K-1.2", "AP2112K-1.2", "Package_TO_SOT_SMD:SOT-23-5",
                  {"1": "3V3_SYS", "2": "GND", "3": "3V3_SYS", "4": None, "5": "1V2_GMSL"}, "GMSL",
                  bem="LDO 1,2 V 600 mA, SOT-23-5", beschr="VTERM 1,2 V (CSI-PHY, bis 70 mA)", **smd("AP2112K12")))
    S.C("C156", "1u", "3V3_SYS", "GND", "LDO-Eingang", "C1u", C0603)
    # Entkopplung direkt an den Pins (Datenblatt): VDD18 je 2×10 nF + 10 µF, VDD je 2×100 nF + 10 µF,
    # CAP_VDD je 2×100 nF + 10 µF (nicht speisen), VTERM 10 nF + 10 µF, VDDIO 10 nF + 10 µF
    nr = 160
    for netz, n_pins, kleine, wert_klein, schl_klein in (("1V8_GMSL", 2, 2, "10n", "C10n"), ("1V0_GMSL", 2, 2, "100n", "C100n0402"),
                                                         ("GMSL_CAPVDD", 2, 2, "100n", "C100n0402"), ("1V2_GMSL", 1, 1, "10n", "C10n"),
                                                         ("CM_1V8", 1, 1, "10n", "C10n")):
        for _ in range(n_pins):
            for _ in range(kleine):
                S.C(f"C{nr}", wert_klein, netz, "GND", f"{netz} HF direkt am Pin", schl_klein, C0402)
                nr += 1
            S.C(f"C{nr}", "10u", netz, "GND", f"{netz} Puffer", "C10u", C0603)
            nr += 1
    # Quarz 25 MHz
    T.append(Teil("Y2", "Device:Crystal_GND24", "25 MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
                  {"1": "GMSL_X1", "2": "GND", "3": "GMSL_X2", "4": "GND"}, "GMSL",
                  bem="Quarz 25 MHz Grundton, ±200 ppm gesamt, CL 10 pF, 3225 4-Pad",
                  beschr="Referenztakt MAX96724", **smd("XTAL25")))
    S.C("C190", "12p", "GMSL_X1", "GND", "Lastkapazität (CL 10 pF, Pin 3 pF + Leitung; PRÜFEN)", "C12p", C0402)
    S.C("C191", "12p", "GMSL_X2", "GND", "Lastkapazität (PRÜFEN)", "C12p", C0402)
    S.R("R154", "402", "GMSL_XRES", "GND", "XRES 402 Ω ±1 % (Datenblatt)")
    S.R("R155", "10k", "GMSL_CFG0", "GND", "CFG0: R1 offen, R2 10 k -> I2C-Adresse 0x4E (7 Bit 0x27)")
    S.R("R156", "56k2", "CM_1V8", "GMSL_CFG1", "CFG1 oben (von VDDIO): 56,2 k")
    S.R("R157", "44k2", "GMSL_CFG1", "GND", "CFG1 unten: 44,2 k -> STP, GMSL2, 6 Gbit/s")
    S.R("R158", "2k2", "CM_1V8", "I2C8_SCL", "I2C8 Pull-up (auf dem Modul unbestückt)")
    S.R("R159", "2k2", "CM_1V8", "I2C8_SDA", "I2C8 Pull-up")
    # Link B unbenutzt (Layout: Kameras an A/C/D kreuzungsarm): je 100 nF + 49,9 Ω nach GND
    for pol, rr, cc in (("P", "R160", "C192"), ("N", "R161", "C193")):
        S.C(cc, "100n", f"GMSL_SIOB_{pol}", f"GMSL_SIOB_{pol}_R", "Link B AC-Abschluss", "C100n0402", C0402)
        S.R(rr, "49R9", f"GMSL_SIOB_{pol}_R", "GND", "Link B Abschluss 50 Ω (Datenblatt S. 31)")
    S.R("R162", "10k", "CM_1V8", "CAM_TASTER", "Taster-Meldung Pull-up (Open-Drain/Push-Pull PRÜFEN)")
    return T


# =============================================================================
#  Eigene Symbole
# =============================================================================
P, PI, PO, BI, IN, OUT, OC = "passive", "power_in", "power_out", "bidirectional", "input", "output", "open_collector"


def rechteck(name, ref, fp, beschr, links, rechts, ds=""):
    n = max(len(links), len(rechts), 1)
    laengster = max([len(x[1]) for x in list(links) + list(rechts) if x] + [4])
    breite = max(10.16, round((laengster * 1.27 * 2 + 5.08) / 2.54) * 2.54)
    hoehe = (n + 1) * 2.54
    y0 = (n - 1) * 2.54 / 2
    pins = []
    for i, x in enumerate(links):
        if x:
            pins.append(_pin(x[2], -breite / 2 - 2.54, round(y0 - i * 2.54, 2), 0, x[1], x[0]))
    for i, x in enumerate(rechts):
        if x:
            pins.append(_pin(x[2], breite / 2 + 2.54, round(y0 - i * 2.54, 2), 180, x[1], x[0]))
    return (name, ref, fp, beschr, breite, hoehe, pins, ds)


def stecker(name, fp, beschr, pins_art):
    return rechteck(name, "J", fp, beschr, [(p, nm, art) for p, nm, art in pins_art], [])


def _m2_symbol(name, fp, beschr, namen, nummern):
    pins = [(str(n), namen.get(n, f"NC{n}"), P) for n in nummern] + [("MP", "MP", P)]
    ungerade = [x for x in pins if x[0] != "MP" and int(x[0]) % 2]
    gerade = [x for x in pins if x[0] == "MP" or int(x[0]) % 2 == 0]
    return rechteck(name, "J", fp, beschr, ungerade, gerade)


def symbole_ics(fp_lib):
    S = []
    m2m = {1: "CONFIG_3", 21: "CONFIG_0", 69: "CONFIG_1", 75: "CONFIG_2", 41: "PERn0", 43: "PERp0", 47: "PETn0",
           49: "PETp0", 50: "PERST#", 52: "CLKREQ#", 53: "REFCLKn", 54: "PEWAKE#", 55: "REFCLKp", 38: "DEVSLP",
           40: "SMB_CLK", 42: "SMB_DATA", 44: "ALERT#", 68: "SUSCLK", 10: "LED1#"}
    for n in (2, 4, 12, 14, 16, 18, 70, 72, 74):
        m2m[n] = "3V3"
    for n in (3, 9, 15, 27, 33, 39, 45, 51, 57, 71, 73):
        m2m[n] = "GND"
    S.append(_m2_symbol("M2_MKey", f"{B.FP_LIB}:TE_M.2_M_2x38-1MP_P0.5mm", "M.2 Key M (Socket 3)", m2m,
                        list(range(1, 59)) + list(range(67, 76))))
    m2e = {3: "USB_D+", 5: "USB_D-", 35: "PETp0", 37: "PETn0", 41: "PERp0", 43: "PERn0", 47: "REFCLKp0", 49: "REFCLKn0",
           50: "SUSCLK", 52: "PERST0#", 53: "CLKREQ0#", 54: "W_DISABLE2#", 55: "PEWAKE0#", 56: "W_DISABLE1#",
           6: "LED1#", 16: "LED2#", 58: "I2C_DATA", 60: "I2C_CLK", 62: "ALERT#"}
    for n in (2, 4, 72, 74):
        m2e[n] = "3V3"
    for n in (1, 7, 18, 33, 39, 45, 51, 57, 63, 69, 75):
        m2e[n] = "GND"
    S.append(_m2_symbol("M2_EKey", f"{B.FP_LIB}:TE_M.2_E_2x38-1MP_P0.5mm", "M.2 Key E (Socket 1)", m2e,
                        list(range(1, 24)) + list(range(32, 76))))
    S.append(rechteck("USBC_24", "J", "Connector_USB:USB_C_Receptacle_Amphenol_12401610E4-2A",
                      "USB-C-Buchse 24-pol., jeder Stift einzeln (für J12: VBUS nur an A9/B4)",
                      [(f"A{i}", {1: "GND", 4: "VBUS", 5: "CC1", 6: "D+", 7: "D-", 8: "SBU1", 9: "VBUS", 12: "GND"}.get(i, f"A{i}"), P)
                       for i in range(1, 13)],
                      [(f"B{i}", {1: "GND", 4: "VBUS", 5: "CC2", 6: "D+", 7: "D-", 8: "SBU2", 9: "VBUS", 12: "GND"}.get(i, f"B{i}"), P)
                       for i in range(1, 13)] + [("SH", "SHIELD", P)]))
    S.append(stecker("Stecker_4", "", "Stecker 4-pol.", [("1", "1", P), ("2", "2", P), ("3", "3", P), ("4", "4", P), ("MP", "MP", P)]))
    S.append(stecker("Stecker_4_ohne_MP", "", "Stecker 4-pol. ohne Haltelaschen", [("1", "1", P), ("2", "2", P), ("3", "3", P), ("4", "4", P)]))
    S.append(stecker("Stecker_5", "", "Stecker 5-pol.", [(str(i), str(i), P) for i in range(1, 6)] + [("MP", "MP", P)]))
    S.append(stecker("UFL", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", "U.FL-Buchse", [("1", "SIG", P), ("2", "GND", P)]))
    S.append(stecker("Klinke", f"{B.FP_LIB}:Jack_3.5mm_KoreanHropartsElec_PJ-327F-5A_Horizontal", "Klinkenbuchse 3,5 mm",
                     [("1", "S", P), ("2", "R2", P), ("3", "R1", P), ("4", "T", P), ("5", "DET", P)]))
    S.append(rechteck("NFET_TDSON8", "Q", "Package_TO_SOT_SMD:TDSON-8-1", "N-MOSFET PG-TDSON-8 (1–3 S, 4 G, 5 D)",
                      [("4", "G", IN), ("1", "S", P), ("2", "S", P), ("3", "S", P)], [("5", "D", P)]))
    S.append(rechteck("LTC4368", "U", "Package_SO:MSOP-10_3x3mm_P0.5mm",
                      "UV/OV- und Verpolschutz-Regler 100 V mit Schutzschalter in beide Richtungen (ADI LTC4368)",
                      [("1", "VIN", P), ("2", "UV", IN), ("3", "OV", IN), ("4", "RETRY", P), ("6", "SHDN", IN), ("5", "GND", PI)],
                      [("10", "GATE", OUT), ("9", "SENSE", IN), ("8", "VOUT", P), ("7", "FAULT", OC)],
                      "https://www.analog.com/media/en/technical-documentation/data-sheets/LTC4368.pdf"))
    S.append(rechteck("Mutter_SMD", "H", f"{fp_lib}:Mutter_SMD_M2_D4.35_H2.5", "SMD-Mutter M2", [("1", "GND", P)], []))
    S.append(rechteck("MAX38888", "U", f"{B.FP_LIB}:TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm",
                      "Superkondensator-Backup-Regler (Maxim MAX38888)",
                      [("1", "SYS", PI), ("10", "EN", IN), ("6", "FBS", IN), ("5", "ISET", P), ("3", "BKUPB", OC),
                       ("4", "RDY", OC), ("2", "NC", "no_connect")],
                      [("11", "CAP", P), ("12", "LX", P), ("8", "FBCL", IN), ("9", "FBCH", IN), ("7", "GND", PI),
                       ("14", "PGND", PI), ("15", "EP", P), ("13", "NC", "no_connect")],
                      "https://www.analog.com/media/en/technical-documentation/data-sheets/MAX38888.pdf"))
    S.append(rechteck("LT8645S", "U", f"{fp_lib}:LQFN-32_6x4mm_P0.5mm_LT8645S",
                      "Synchroner Abwärtswandler 65 V / 8 A, Silent Switcher 2 (ADI LT8645S)",
                      [("4", "VIN", PI), ("5", "VIN", PI), ("6", "VIN", PI), ("21", "VIN", PI), ("22", "VIN", PI),
                       ("23", "VIN", PI), ("25", "EN/UV", IN), ("26", "RT", P), ("28", "SYNC/MODE", IN), ("29", "TR/SS", P),
                       ("2", "INTVCC", P), ("27", "CLKOUT", OUT), ("3", "NC", "no_connect"), ("7", "NC", "no_connect"),
                       ("20", "NC", "no_connect"), ("24", "NC", "no_connect")],
                      [("12", "SW", P), ("13", "SW", P), ("14", "SW", P), ("15", "SW", P), ("16", "SW", P),
                       ("11", "BST", P), ("1", "BIAS", PI), ("32", "FB", IN), ("31", "PG", OC), ("8", "GND", PI),
                       ("9", "GND", PI), ("10", "GND", PI), ("17", "GND", PI), ("18", "GND", PI), ("19", "GND", PI),
                       ("30", "GND", PI), ("33", "EP", P)],
                      "https://www.analog.com/media/en/technical-documentation/data-sheets/LT8645S-8646S.pdf"))
    S.append(rechteck("HD3SS3212", "U", f"{B.FP_LIB}:DHVQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
                      "2:1-Differenzschalter 8 GHz (TI HD3SS3212)",
                      [("6", "VCC", PI), ("9", "SEL", IN), ("2", "OEn", IN), ("3", "A0p", BI), ("4", "A0n", BI),
                       ("7", "A1p", BI), ("8", "A1n", BI), ("1", "RSVD1", "no_connect"), ("10", "RSVD2", "no_connect")],
                      [("19", "B0p", BI), ("18", "B0n", BI), ("17", "B1p", BI), ("16", "B1n", BI), ("15", "C0p", BI),
                       ("14", "C0n", BI), ("13", "C1p", BI), ("12", "C1n", BI), ("5", "GND", PI), ("11", "GND", PI),
                       ("20", "GND", PI), ("21", "EP", P)],
                      "https://www.ti.com/lit/ds/symlink/hd3ss3212.pdf"))
    S.append(rechteck("TPS25961", "U", "Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
                      "eFuse 2,7–19 V, 106 mΩ, einstellbare Strombegrenzung, OVLO (TI TPS25961)",
                      [("6", "IN", PI), ("5", "EN/UVLO", IN), ("2", "OVLO", IN), ("3", "ILIM", P)],
                      [("1", "OUT", PO), ("4", "GND", PI), ("7", "PAD", P)],
                      "https://www.ti.com/lit/ds/symlink/tps25961.pdf"))
    S.append(rechteck("TPS61175", "U", f"{B.FP_LIB}:{FP_PWP14}",
                      "Aufwärtswandler 2,9–18 V, Schalter 40 V / 3 A, Spitzenstromregelung (TI TPS61175)",
                      [("3", "VIN", PI), ("4", "EN", IN), ("5", "SS", P), ("6", "SYNC", IN), ("10", "FREQ", P),
                       ("9", "FB", IN), ("8", "COMP", P)],
                      [("1", "SW", P), ("2", "SW", P), ("12", "PGND", PI), ("13", "PGND", PI), ("14", "PGND", PI),
                       ("7", "AGND", PI), ("11", "NC/GND", P), ("15", "PAD", P)],
                      "https://www.ti.com/lit/ds/symlink/tps61175.pdf"))
    S.append(rechteck("MAX96724", "U", f"{B.FP_LIB}:QFN-56-1EP_8x8mm_P0.5mm_EP5.6x5.6mm",
                      "GMSL2-Quad-Deserialisierer 6 Gbit/s (Analog Devices MAX96724)",
                      [("7", "VDD18", PI), ("21", "VDD18", PI), ("55", "VDD", PI), ("56", "VDD", PI), ("24", "VDDIO", PI),
                       ("30", "VTERM", PI), ("8", "CAP_VDD", P), ("20", "CAP_VDD", P), ("11", "PWDNB", IN),
                       ("4", "CFG0", IN), ("25", "CFG1/MFP6", BI), ("15", "X1/OSC", IN), ("16", "X2", OUT),
                       ("17", "XRES", P), ("28", "SDA", BI), ("29", "SCL", IN), ("26", "SDA1/MFP7", BI),
                       ("27", "SCL1/MFP8", BI), ("1", "MFP0", BI), ("2", "MFP1", BI), ("3", "MFP2", BI),
                       ("12", "MFP3", BI), ("13", "MFP4/LOCK", BI), ("14", "MFP5/ERRB", BI),
                       ("23", "SIOAP", BI), ("22", "SIOAN", BI), ("18", "SIOBP", BI), ("19", "SIOBN", BI),
                       ("10", "SIOCP", BI), ("9", "SIOCN", BI), ("5", "SIODP", BI), ("6", "SIODN", BI), ("57", "EP/GND", PI)],
                      [("31", "DA0P", OUT), ("32", "DA0N", OUT), ("35", "DA1P", OUT), ("36", "DA1N", OUT),
                       ("37", "DA2P", OUT), ("38", "DA2N", OUT), ("41", "DA3P", OUT), ("42", "DA3N", OUT),
                       ("39", "CKAP", OUT), ("40", "CKAN", OUT), ("33", "CKCP", OUT), ("34", "CKCN", OUT),
                       ("43", "DB0P", OUT), ("44", "DB0N", OUT), ("47", "DB1P", OUT), ("48", "DB1N", OUT),
                       ("49", "DB2P", OUT), ("50", "DB2N", OUT), ("53", "DB3P", OUT), ("54", "DB3N", OUT),
                       ("45", "CKBP", OUT), ("46", "CKBN", OUT), ("51", "CKFP", OUT), ("52", "CKFN", OUT)],
                      "https://www.analog.com/media/en/technical-documentation/data-sheets/max96724.pdf"))
    return S


# =============================================================================
#  Eigene Footprints
# =============================================================================
def fp_mutter(d):
    """SMD-Einlötmutter M2 (SMTWEM225STR): Körper Ø 4,35, H 2,5. Rundes Kupferpad Ø 5,0 (wie in einem früheren Entwurf)."""
    name = "Mutter_SMD_M2_D4.35_H2.5"
    L = ['(pad "1" smd circle (at 0 0) (size 5 5) (layers "F.Cu" "F.Paste" "F.Mask"))',
         '(fp_circle (center 0 0) (end 2.75 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))',
         '(fp_circle (center 0 0) (end 2.175 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))']
    import modelle
    m = modelle.mutter()
    inhalt = _fp_kopf(name, "SMD-Einlötmutter M2, Ø 4,35 × 2,5 mm (M.2-Befestigung)", "M2 nut SMT standoff",
                      ref_y=-3.4, wert_y=3.4) + L + ['(embedded_fonts no)', _modell(m), ")"]
    (d / f"{name}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


def fp_lt8645s(d):
    """LQFN-32 6 × 4 × 0,94 (ADI/LTC 05-08-1512 Rev B), Landemuster nach "Suggested PCB Layout" im Datenblatt.
    Ausrichtung wie die Draufsicht der Pinbelegung: lange Seite senkrecht, Pins 1–10 links von oben nach unten,
    11–16 unten, 17–26 rechts von unten nach oben, 27–32 oben von rechts nach links.
    Pads 0,25 × 0,70, Außenkante der Pinreihen 4,50 (10er-Seiten) bzw. 6,50 (6er-Seiten).
    Freiliegende GND-Flächen 33–38 (2 Spalten × 3 Reihen, 1,125 × 1,355 / 1,33, Spalt 0,20) alle als Pad 33,
    Eck-Stützpads ebenfalls Pad 33 (GND)."""
    name = "LQFN-32_6x4mm_P0.5mm_LT8645S"
    L = []
    pad = lambda n, x, y, sx, sy, lagen='"F.Cu" "F.Paste" "F.Mask"': L.append(
        f'(pad "{n}" smd roundrect (at {f(x)} {f(y)}) (size {f(sx)} {f(sy)}) (roundrect_rratio 0.2) (layers {lagen}))')
    for i in range(10):
        pad(1 + i, -1.90, -2.25 + 0.5 * i, 0.70, 0.25)
        pad(17 + i, 1.90, 2.25 - 0.5 * i, 0.70, 0.25)
    for i in range(6):
        pad(11 + i, -1.25 + 0.5 * i, 2.90, 0.25, 0.70)
        pad(27 + i, 1.25 - 0.5 * i, -2.90, 0.25, 0.70)
    for x in (-1.80, 1.80):
        for y in (-2.80, 2.80):
            pad(33, x, y, 0.40, 0.40)
    for x in (-0.6625, 0.6625):
        for y, sy in ((-1.5425, 1.355), (0.0, 1.33), (1.5425, 1.355)):
            pad(33, x, y, 1.125, sy, '"F.Cu" "F.Mask"')
            L.append(f'(pad "33" smd rect (at {f(x)} {f(y)}) (size {f(0.85)} {f(sy * 0.75)}) (layers "F.Paste"))')
    L += _rechteck(-2.0, -3.0, 2.0, 3.0, "F.Fab", 0.1)
    L += _rechteck(-2.5, -3.5, 2.5, 3.5, "F.CrtYd", 0.05)
    for a_, b_ in (((-2.12, -3.12), (-2.12, -2.6)), ((2.12, 3.12), (2.12, 2.6)), ((2.12, -3.12), (2.12, -2.6)),
                   ((-2.12, 3.12), (-2.12, 2.6))):
        L.append(_linie(a_, b_, "F.SilkS"))
    L.append('(fp_circle (center -2.45 -2.25) (end -2.33 -2.25) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.SilkS"))')
    import modelle
    m = modelle.lqfn_6x4()
    inhalt = _fp_kopf(name, "LQFN-32 6 × 4 × 0,94 mm, Raster 0,5 (LT8645S/LT8646S, ADI 05-08-1512 Rev B), 6 GND-Flächen",
                      "LQFN LT8645S Silent Switcher", ref_y=-4.2, wert_y=4.2) + L + ['(embedded_fonts no)', _modell(m), ")"]
    (d / f"{name}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


def fp_klinke(d):
    """Klinkenbuchse HRO PJ-327F-5A (liegend, SMD), Lötflächen nach Datenblatt (P.C.B Layout, Top View):
    Gehäuse 12,0 × 6,5, davor Hülse Ø 5 × 2. Ursprung = Gehäusemitte, Öffnung zur −x-Seite (Gehäusefront x = −6).
    Pads 1,6 × 2,7, Außenmaß über beide Reihen 9,8 -> Padmitte y = ±3,55. Ab Gehäusefront: Pad 5 und 1 bei 2,0, Pad 3
    bei 5,3, Pad 2 bei 7,5, Pad 4 bei 9,8; Zapfenlöcher Ø 1,6 bei 3,0 und 9,0 auf der Mittellinie."""
    name = "Jack_3.5mm_KoreanHropartsElec_PJ-327F-5A_Horizontal"
    f = -6.0
    pads = (("5", 2.0, -3.55), ("3", 5.3, -3.55), ("4", 9.8, -3.55), ("1", 2.0, 3.55), ("2", 7.5, 3.55))
    L = [f'(pad "{n}" smd rect (at {f + x:.2f} {y:.2f}) (size 1.6 2.7) (layers "F.Cu" "F.Paste" "F.Mask"))' for n, x, y in pads]
    L += [f'(pad "" np_thru_hole circle (at {f + x:.2f} 0) (size 1.6 1.6) (drill 1.6) (layers "*.Cu" "*.Mask"))' for x in (3.0, 9.0)]
    L += ['(fp_rect (start -6 -3.25) (end 6 3.25) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          '(fp_rect (start -8 -2.5) (end -6 2.5) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          '(fp_rect (start -8.25 -5.15) (end 6.25 5.15) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))',
          '(fp_line (start 6.15 -3.25) (end 6.15 3.25) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))']
    import modelle
    inhalt = _fp_kopf(name, "Klinkenbuchse 3,5 mm HRO PJ-327F-5A, vierpolig mit Steckerkennung, SMD liegend",
                      "audio jack 3.5mm TRRS", ref_y=-6.2, wert_y=6.2) + L + ['(embedded_fonts no)', _modell(modelle.klinke()), ")"]
    (d / f"{name}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


FP_FAKRA = "FAKRA_Kinghelm_KH-FAKRA-Z-CB_Kante"


def fp_fakra(d):
    """FAKRA-Randbuchse Kinghelm KH-FAKRA-Z-CB (C5365914), Landemuster nach Zeichnung 7.03A0.00089X (PCB LAYOUT):
    Ursprung auf der Platinenkante in der Koaxachse, +y ins Platineninnere (Drehung 0: Steckgesicht nach Norden).
    Mittelkontakt 1,6 × 3,0 und zwei Schirmstreifen 2,3 × 10,5 (Mitte x ±3,0) ab 0,1 hinter der Kante; Zapfenlöcher
    Ø 1,6 (durchkontaktiert) bei x ±3,0 / y 2,4 und 9,4. Die Pads beginnen hier 0,3 hinter der Kante (Regel
    Kupfer–Kante 0,2). Das Gehäuse steht 11,45 vor der Kante und reicht unter die Platine: Kante genau bei y = 0."""
    name = FP_FAKRA
    L = ['(pad "1" smd rect (at 0 1.7) (size 1.6 2.8) (layers "F.Cu" "F.Paste" "F.Mask"))']
    for x in (-3.0, 3.0):
        L.append(f'(pad "2" smd rect (at {x:.2f} 5.45) (size 2.3 10.3) (layers "F.Cu" "F.Paste" "F.Mask"))')
        for y in (2.4, 9.4):
            L.append(f'(pad "2" thru_hole circle (at {x:.2f} {y:.2f}) (size 2.3 2.3) (drill 1.6) (layers "*.Cu" "*.Mask"))')
    L += _rechteck(-3.8, -0.37, 3.8, 11.0, "F.Fab", 0.1)
    L += _rechteck(-4.3, -11.45, 4.3, -0.63, "F.Fab", 0.1)
    L.append(_linie((-4.6, 0.0), (4.6, 0.0), "F.Fab", 0.05))
    L += _rechteck(-4.65, -11.7, 4.65, 11.25, "F.CrtYd", 0.05)
    L.append(_linie((-4.0, 10.95), (-4.0, 11.15), "F.SilkS", 0.12))
    L.append(_linie((-4.0, 11.15), (4.0, 11.15), "F.SilkS", 0.12))
    L.append(_linie((4.0, 11.15), (4.0, 10.95), "F.SilkS", 0.12))
    import modelle
    inhalt = _fp_kopf(name, "FAKRA-Buchse Kinghelm KH-FAKRA-Z-CB, flach an der Platinenkante (Codierung Z), 50 Ω",
                      "FAKRA coax edge Kinghelm", attr="through_hole", ref_y=12.2, wert_y=13.4) + L + \
        ['(embedded_fonts no)', _modell(modelle.fakra()), ")"]
    (d / f"{name}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


FP_PWP14 = "Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.6x2.59mm_ThermalVias"
FP_GSM0650 = "L_FAUKU_GSM0650_7.5x6.6mm"


def fp_pwp0014k(d):
    """TI PWP0014K (TPS61175): KiCad-Footprint PWP0014J (Kupfer 3,4 × 5) mit Lötstopp-Öffnung 2,6 × 2,59 und Paste
    4 × 1,15 × 1,15 nach dem TI-Landemuster (freiliegendes Pad 1,89–2,59 × 1,9–2,6). Wärmevias 0,6/0,3 außerhalb der
    Öffnung (unter der Lötstoppmaske, kein Lotabfluss) bei y ±1,95 und GND-Fläche 2,7 × 4,9 auf B.Cu."""
    import os
    import re
    from pathlib import Path
    quelle = Path(os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints")) / "Package_SO.pretty" / \
        "Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.94x3.34mm.kicad_mod"
    text = quelle.read_text(encoding="utf-8")
    text = text.replace('(footprint "Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.94x3.34mm"',
                        f'(footprint "{FP_PWP14}"', 1)
    text = re.sub(r'\(descr "[^"]*"\)', '(descr "Texas HTSSOP-14 PowerPAD PWP0014K (TPS61175, https://www.ti.com/lit/ds/'
                  'symlink/tps61175.pdf): Lötstopp 2,6 x 2,59, Paste 4 x 1,15 x 1,15, 6 Wärmevias 0,6/0,3 unter der Maske")',
                  text, count=1)
    alt_maske = '(size 2.94 3.34)\n\t\t(layers "F.Mask")'
    assert text.count(alt_maske) == 1, "Lötstopp-Pad nicht gefunden"
    text = text.replace(alt_maske, '(size 2.6 2.59)\n\t\t(layers "F.Mask")')
    for x in ("-0.735", "0.735"):
        for y in ("-0.835", "0.835"):
            alt = f'(at {x} {y})\n\t\t(size 1.19 1.35)'
            assert text.count(alt) == 1, alt
            text = text.replace(alt, f'(at {"-" if x[0] == "-" else ""}0.65 {"-" if y[0] == "-" else ""}0.65)\n\t\t(size 1.15 1.15)')
    vias = [f'\t(pad "15" thru_hole circle (at {x} {y}) (size 0.6 0.6) (drill 0.3) (layers "*.Cu") (property pad_prop_heatsink) (remove_unused_layers no))'
            for x in (-1.1, 0, 1.1) for y in (-1.95, 1.95)]
    vias.append('\t(pad "15" smd rect (at 0 0) (size 2.7 4.9) (layers "B.Cu"))')
    i = text.find("\t(model ")
    assert i > 0
    text = text[:i] + "\n".join(vias) + "\n" + text[i:]
    (d / f"{FP_PWP14}.kicad_mod").write_text(text, encoding="utf-8")


def fp_drossel_0650(d):
    """FAUKU GSM0650 (7,5 max × 6,6 × 5,0): Landemuster laut Datenblatt F 8,4 / G 3,7 / I 3,5 -> Pads 2,35 × 3,5 bei x ±3,025."""
    import modelle
    name = FP_GSM0650
    L = [f'(pad "{n}" smd rect (at {x:.3f} 0) (size 2.35 3.5) (layers "F.Cu" "F.Paste" "F.Mask"))'
         for n, x in (("1", -3.025), ("2", 3.025))]
    L += _rechteck(-3.75, -3.3, 3.75, 3.3, "F.Fab", 0.1)
    L += _rechteck(-4.45, -3.55, 4.45, 3.55, "F.CrtYd", 0.05)
    for y in (-3.42, 3.42):
        L.append(_linie((-1.6, y), (1.6, y), "F.SilkS", 0.12))
    inhalt = _fp_kopf(name, "Gussdrossel FAUKU GSM0650 7,5 x 6,6 x 5,0 mm (LCSC C51933843)", "inductor molded GSM0650",
                      ref_y=-4.4, wert_y=4.4) + L + ['(embedded_fonts no)', _modell(modelle.drossel_0650()), ")"]
    (d / f"{name}.kicad_mod").write_text("\n".join(inhalt) + "\n", encoding="utf-8")


def fp_mit_modell(d, bib, name, modell):
    """KiCad-Bibliotheks-Footprint unverändert übernehmen, nur das 3D-Modell ersetzen (die Bibliothek hat keins)."""
    import os
    from pathlib import Path
    quelle = Path(os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints")) / f"{bib}.pretty" / f"{name}.kicad_mod"
    text = quelle.read_text(encoding="utf-8")
    i = text.find("(model ")
    text = (text[:i] if i >= 0 else text.rstrip()[:-1]).rstrip()     # Modellblock steht am Ende
    (d / f"{name}.kicad_mod").write_text(text + "\n\t" + _modell(modell) + "\n)\n", encoding="utf-8")


def footprints_eigen(d):
    import modelle
    fp_mutter(d)
    fp_lt8645s(d)
    fp_mit_modell(d, "Inductor_SMD", "L_Bourns_SRP7028A_7.3x6.6mm", modelle.drossel_7030())
    fp_pwp0014k(d)
    fp_drossel_0650(d)
    fp_mit_modell(d, "Package_DFN_QFN", "WQFN-14-1EP_2.5x2.5mm_P0.5mm_EP1.45x1.45mm", modelle.wqfn14())
    fp_mit_modell(d, "Connector_PCBEdge", "TE_M.2_M_2x38-1MP_P0.5mm", modelle.m2_buchse("M"))
    fp_mit_modell(d, "Connector_PCBEdge", "TE_M.2_E_2x38-1MP_P0.5mm", modelle.m2_buchse("E"))
    fp_mit_modell(d, "Button_Switch_SMD", "SW_Push_1P1T_XKB_TS-1187A", modelle.taster())
    fp_klinke(d)
    fp_fakra(d)
    fp_mit_modell(d, "Connector_Molex", "Molex_Micro-Fit_3.0_43650-0400_1x04_P3.00mm_Horizontal", modelle.microfit4())
    fp_mit_modell(d, "Package_DFN_QFN", "DHVQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm",
                  modelle.qfn("DHVQFN-20_2.5x4.5_echt", "DHVQFN-20 2,5 × 4,5 (HD3SS3212)", 2.5, 4.5, 0.85, 2, 8, 0.5))
    fp_mit_modell(d, "Package_DFN_QFN", "QFN-28-1EP_4x4mm_P0.45mm_EP2.6x2.6mm",
                  modelle.qfn("QFN-28_4x4_echt", "QFN-28 4 × 4 (ES8388)", 4.0, 4.0, 0.75, 7, 7, 0.45, 0.22))
    fp_mit_modell(d, "Package_DFN_QFN", "QFN-56-1EP_8x8mm_P0.5mm_EP5.6x5.6mm",
                  modelle.qfn("QFN-56_8x8_echt", "QFN-56 8 × 8 (MAX96724)", 8.0, 8.0, 0.75, 14, 14, 0.5))
    fp_mit_modell(d, "Package_DFN_QFN", "TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm",
                  modelle.qfn("TDFN-14_3x3_echt", "TDFN-14 3 × 3 (MAX38888)", 3.0, 3.0, 0.75, 0, 7, 0.4, 0.2))
    fp_mit_modell(d, "RF_GPS", "ublox_MAX", modelle.gps_max())
