#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Dashcam – kleine Kameraplatine (Front/Heck) – Generator Entwurf 3 (07.12.2026)

Entwurf 2 (kamera.py, teile_kamera.py, layout_kamera.py, routing_kamera.py) bleibt als Kern unverändert, weil die
Innenraumplatine (../../kamera_innen) darauf aufbaut. Diese Datei stellt den Kern für Entwurf 3 um (ESD-Dioden,
dimmbare Kontroll-LED, Lüfteranschluss als Option, Platine 54 × 38 mm) – siehe teile_e3.py, layout_e3.py, routing_e3.py.

  schaltplan | pruefe-netzliste N | bericht-erc J     wie kamera.py (wird von ../bauen.sh aufgerufen)
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import kamera as K                   # noqa: E402
import teile_kamera as TK            # noqa: E402
import teile_e3 as TE                # noqa: E402

PROJ = K.PROJ
K.TITEL = "Dashcam – Kameraplatine Front/Heck IMX585 / MAX96717"
K.STAND = "Entwurf 3"
K.DATUM = "2026-12-07"
K.DATUM_DE = "07.12.2026"


def bauteile():
    return TE.kern_anpassen(TK.bauteile()) + TE.bauteile_neu()


K.bauteile = bauteile
K.NETZKLASSEN = tuple((n, w, a, m + ["FAN_5V"] if n == "Leistung" else m) for n, w, a, m in K.NETZKLASSEN)
K.GRUPPEN = ["Buchse", "Versorgung", "Serialisierer", "Sensor", "Bedienung", "Anzeige", "Lüfter", "Mechanik", "Flags"]
K.GRUPPEN_TITEL.update({
    "Buchse": "Buchsen USB-C (TX1 = GMSL2 STP, VBUS 5 V, SBU = Kennung 10 k) und FAKRA (Koax 50 Ω + 12 V); Umschaltung "
              "automatisch; ESD-Dioden D14–D16",
    "Bedienung": "Taster + LED am Gehäuse (Option, JST-SH 4-pol.)",
    "Anzeige": "Kontroll-LED auf der Platine: hell (MFP6) / dunkel (MFP5), Open-Drain",
    "Lüfter": "Lüfteranschluss 4-pol. (Option): 5 V aus VBUS schaltbar (MFP0), PWM Open-Drain (MFP8)",
})
_regeln = K.pruefe_netzliste


def pruefe_netzliste(pfad):
    _regeln(pfad)                                         # Soll-Netze und die Regeln von Entwurf 2
    import basis as B
    _, nets = B.lies_netzliste(pfad)

    def netz_von(ref, pin):
        for n, kn in nets.items():
            if (ref, pin) in kn:
                return n
    regeln = [
        (netz_von("D16", "1") == "KOAX_SIG", "Koax-ESD-Diode hinter dem Koppelkondensator (nicht an 12 V)"),
        (netz_von("D14", "1") == "USBC_TX1_P" and netz_von("D15", "1") == "USBC_TX1_N", "ESD-Dioden an TX1 P/N"),
        (netz_von("Q11", "2") == "VBUS_F", "Lüfter aus VBUS_F (5 V), nicht aus VIN_KAM (bei Koax ca. 11 V)"),
        (netz_von("D20", "2") == "3V3_KAM", "Kontroll-LED an 3V3_KAM"),
        (netz_von("R132", "1") == "3V3_KAM" and netz_von("R132", "2") == netz_von("D20", "1"),
         "Ableitwiderstand parallel zur LED (kein Glimmen im Grundzustand)"),
        (netz_von("U1", "21") == "LED_DIM_N" and netz_von("U1", "22") == "LED_HELL_N",
         "LED an den Open-Drain-Pins MFP5/MFP6 (Grundzustand hochohmig = aus)"),
        (netz_von("U1", "2") == "FAN_EN", "Lüfter ein über MFP0 (Grundzustand low = aus)"),
    ]
    fehler = [text for ok, text in regeln if not ok]
    if fehler:
        print("NETZLISTEN-PRÜFUNG E3 FEHLGESCHLAGEN:")
        for x in fehler:
            print("  - REGEL:", x)
        sys.exit(1)
    print("Regeln Entwurf 3 erfüllt.")


K.pruefe_netzliste = pruefe_netzliste

if __name__ == "__main__":
    K.main()
