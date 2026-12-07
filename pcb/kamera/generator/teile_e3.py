# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dashcam – kleine Kameraplatine (Front/Heck) – Ergänzungen für Entwurf 3 (07.12.2026).

Kern = Entwurf 2 (teile_kamera.bauteile(), unverändert – die Innenraumplatine pcb/kamera_innen baut auf demselben Kern auf).
Neu in Entwurf 3:
  - ESD-Dioden PESD5V0F1BL (0,4 pF) an TX1 P/N der USB-C-Buchse und hinter dem Koax-Koppelkondensator (wie kamera_innen)
  - Kontroll-LED rot auf der Platine, in zwei Stufen dimmbar (ohne Mikrocontroller):
        3V3_KAM ─ LED ─┬─ 680 Ω ─ MFP6 (ODO6, Pin 22)   „hell“  ca. 2,2 mA
                       └─ 6,8 kΩ ─ MFP5 (ODO5, Pin 21)   „dunkel“ ca. 0,2 mA
    (100 kΩ parallel zur LED gegen Glimmen über die internen 1-MΩ-Pulldowns)
    Beide Pins sind Open-Drain-Ausgänge (Datenblatt Rev. 7: VOL 0,4 V bei 4 mA) und nach dem Einschalten hochohmig
    (LED aus). Die Firmware zieht sie über die Register des MAX96717 auf low; ein PWM-Signal über den GMSL-GPIO-Tunnel
    geht zusätzlich. Die LED hängt an 3V3_KAM und leuchtet auch im Koaxbetrieb.
  - Lüfteranschluss (Option, Buchse unbestückt), nur aus VBUS der USB-C-Buchse (bei Koaxbetrieb aus):
        VBUS_F ─ AO3401A (Gate über 2N7002 von MFP0 = FAN_EN, Pin 2; Grundzustand low = aus) ─ FAN_5V ─ J12 Pin 2
        MFP8 (Pin 32, Grundzustand high) ─ 2N7002 ─ PWM-Stift (Open-Drain, invertiert): Grundzustand = PWM low = langsam
    Tacho (J12 Pin 3) ist nicht angeschlossen – am MAX96717 ist kein Pin mehr frei.
"""
import basis as B
from basis import Teil
from teile_haupt import SMD_TEILE, smd, Sammler, C0603

SMD_TEILE.update({
    "ESD_0F4": ("C7508780", "PESD5V0F1BL-QYL", "Nexperia", 0.48),
    "LED_ROT": ("C84263", "NCD0603R1", "Foshan NationStar", 0.6),
})
FP_ESD = "Diode_SMD:D_SOD-882"
LED0603 = "LED_SMD:LED_0603_1608Metric"
# MAX96717: Pin -> Netz (Datenblatt Rev. 7, Tab. 13 „MFP Pin Function Map“)
MFP_NEU = {"2": "FAN_EN",          # MFP0 GPIO0, Grundzustand hochohmig mit 1 MΩ nach GND
           "21": "LED_DIM_N",      # MFP5 ODO5_GPI5, Open-Drain, Grundzustand hochohmig
           "22": "LED_HELL_N",     # MFP6 ODO6_GPI6, Open-Drain, Grundzustand hochohmig
           "32": "FAN_PWM"}        # MFP8 GPIO8, Grundzustand high (Treiber an)


def kern_anpassen(T):
    u1 = next(t for t in T if t.ref == "U1")
    for pin, netz in MFP_NEU.items():
        assert u1.pins[pin] is None, f"U1 Pin {pin} ist schon belegt"
        u1.pins[pin] = netz
    u1.beschr += ("; Entwurf 3: MFP5/MFP6 (Open-Drain) = Kontroll-LED dunkel/hell, MFP0 = Lüfter ein, "
                  "MFP8 = Lüfter-PWM (invertiert, Grundzustand langsam)")
    return T


def bauteile_neu():
    T = []
    # ---------------- ESD an den GMSL-Leitungen (wie kamera_innen) ----------------
    for ref, netz, was in (("D14", "USBC_TX1_P", "USB-C TX1 P"), ("D15", "USBC_TX1_N", "USB-C TX1 N"),
                           ("D16", "KOAX_SIG", "Koax hinter dem Koppel-C (0 V Gleichspannung)")):
        T.append(Teil(ref, "Device:D_TVS", "PESD5V0F1BL", FP_ESD, {"1": netz, "2": "GND"}, "Buchse",
                      bem="ESD-Diode bidirektional 0,4 pF (max. 0,55), VRWM 5,5 V, 10 kV Kontakt, SOD882 1,0 × 0,6",
                      beschr=f"ESD-Schutz GMSL2: {was}", **smd("ESD_0F4")))
    # ---------------- Kontroll-LED, zweistufig dimmbar ----------------
    S = Sammler(T, "Anzeige")
    T.append(Teil("D20", "Device:LED", "LED rot", LED0603, {"1": "LED_K", "2": "3V3_KAM"}, "Anzeige",
                  bem="LED 0603 rot, Kathode = Pad 1", beschr="Kontroll-LED auf der Platine (hell / dunkel / aus über MFP6 / MFP5)",
                  **smd("LED_ROT")))
    S.R("R130", "680", "LED_K", "LED_HELL_N", "LED hell: (3,3 V − 1,8 V) / 680 Ω ≈ 2,2 mA in MFP6 (Open-Drain)")
    S.R("R131", "6k8", "LED_K", "LED_DIM_N", "LED dunkel: ≈ 0,2 mA in MFP5 (Open-Drain)")
    # Im Grundzustand hängen MFP5/MFP6 über je 1 MΩ an GND (Datenblatt Tab. 13): ca. 3,5 µA flössen durch die LED, sie
    # könnte im Dunkeln schwach glimmen. 100 kΩ parallel zur LED nehmen diesen Strom auf (0,35 V, LED bleibt dunkel).
    S.R("R132", "100k", "3V3_KAM", "LED_K", "Ableitwiderstand parallel zur LED (kein Glimmen über die 1-MΩ-Pulldowns der MFP-Pins)")
    # ---------------- Lüfter (Option) ----------------
    S = Sammler(T, "Lüfter")
    T.append(Teil("J12", f"{B.FP_LIB}:Stecker_4_ohne_MP", "Lüfter 4-pol.", "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical",
                  {"1": "GND", "2": "FAN_5V", "3": None, "4": "FAN_PWM_OD"}, "Lüfter",
                  bem="PC-Lüfterbuchse 4-pol. 2,54 mm (Molex 47053-1000), Option – nur bei Bedarf einlöten",
                  beschr="Lüfter 5 V mit PWM (Belegung wie PC: GND, +V, Tacho offen, PWM), z. B. Noctua NF-A4x10 5V PWM; "
                         "nur mit USB-C-Kabel (VBUS), bei Koaxbetrieb ohne Strom",
                  bestueckung="THT (JLC oder Hand)", lcsc=SMD_TEILE["LUEFTER4"][0], mpn="47053-1000", hersteller="Molex",
                  hoehe=11.0))
    T.append(Teil("Q11", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23",
                  {"1": "FAN_G", "2": "VBUS_F", "3": "FAN_5V"}, "Lüfter", bem="P-MOSFET 30 V SOT-23",
                  beschr="Lüfter-Versorgung aus VBUS_F (Gate low = an)", **smd("AO3401A")))
    S.R("R143", "100k", "VBUS_F", "FAN_G", "P-FET aus, wenn Q12 sperrt")
    S.NFET("Q12", "FAN_EN", "FAN_G", "MFP0 schaltet den Lüfter (high = an)")
    S.R("R144", "100k", "FAN_EN", "GND", "Lüfter aus, solange die Firmware nichts tut")
    S.NFET("Q10", "FAN_PWM", "FAN_PWM_OD", "PWM Open-Drain, invertiert (MFP8 high = Lüfter-PWM low = langsam)")
    S.R("R140", "100k", "FAN_PWM", "GND", "Gate definiert, falls MFP8 als Eingang eingestellt wird")
    S.C("C114", "10u", "FAN_5V", "GND", "Lüfter Puffer", "C10u", C0603)
    T.append(Teil("#FLG10", "power:PWR_FLAG", "PWR_FLAG", "", {"1": "FAN_5V"}, "Flags", in_bom=False,
                  bem="ERC: Netz wird versorgt"))
    return T
