# Kleine Kameraplatine (Front und Heck) – Entwurf 3, 07.12.2026

IMX585-Modul (22-pol. FPC) → MAX96717 → USB-C **oder** Koax zur Hauptplatine, Umschaltung automatisch (wie Entwurf 2).
Neu in Entwurf 3: ESD-Schutz an den Kameraleitungen, dimmbare Kontroll-LED auf der Platine, Lüfteranschluss als Option.
Platine **54 × 38 mm** (vorher 42 × 38), 4 Lagen, Bauteile nur oben. Die Innenraumkamera hat eine eigene Platine
(`../kamera_innen`).

## Aufbau des Generators

Entwurf 2 bleibt als **Kern** unverändert (`generator/kamera.py`, `teile_kamera.py`, `layout_kamera.py`,
`routing_kamera.py`), weil die Innenraumplatine darauf aufbaut. Entwurf 3 hängt sich darüber:
`kamera_e3.py` (Einstieg), `teile_e3.py` (neue Teile), `layout_e3.py` (Platzierung, Platinengröße), `routing_e3.py`
(feste Leitungen der neuen Teile), `fertigung_e3.py`. Den Kern nur ändern, wenn die Änderung auch für die
Innenraumplatine gelten soll (dann dort neu bauen).

Bauen: `./bauen.sh` (Schaltplan, ERC, Netzliste) → `werkzeuge/kette.sh 16` (Platzierung, Verlegung, DRC; ca. 5 min) →
`./fertigung.sh`. `bauen.sh` löscht `zwischen/`. Sicherungen: `sicherung/geroutet_e3.*`, Entwurf 2 komplett in
`sicherung/alt_e2/`.

## Neu in Entwurf 3

| Was | Bauteile | Hinweise |
|---|---|---|
| ESD-Schutz USB-C | D14, D15 (PESD5V0F1BL, 0,4 pF) an TX1 P/N, 1–2 mm hinter den Buchsenpads | Lage und Leitungsführung wie auf der Innenraumplatine |
| ESD-Schutz Koax | D16 hinter dem Koppelkondensator C14 (dort 0 V Gleichspannung, davor liegen 12 V) | |
| Kontroll-LED | D20 rot an der Nordkante, R130 680 Ω, R131 6,8 kΩ, R132 100 kΩ parallel zur LED | an 3V3_KAM, leuchtet auch im Koaxbetrieb; R132 verhindert schwaches Glimmen über die internen 1-MΩ-Pulldowns der Steuerpins |
| Lüfter (Option) | J12 (4-pol. PC-Lüfterbuchse, **unbestückt**, von Hand einlöten), Q11 AO3401A, Q12/Q10 2N7002, C114 | 5 V aus VBUS der USB-C-Buchse: **nur mit USB-C-Kabel**, bei Koax ohne Strom |

## Steuerung über den MAX96717 (für die Firmware)

Die Platine hat keinen Mikrocontroller; der CM5 setzt die Pins über die Register des MAX96717 (I2C über den GMSL-Link).

| Pin | MFP | Netz | Funktion | Grundzustand nach dem Einschalten |
|---|---|---|---|---|
| 22 | MFP6 (ODO6, Open-Drain) | LED_HELL_N | low = LED hell (ca. 2,2 mA) | hochohmig = aus |
| 21 | MFP5 (ODO5, Open-Drain) | LED_DIM_N | low = LED dunkel (ca. 0,2 mA) | hochohmig = aus |
| 2 | MFP0 (GPIO0) | FAN_EN | high = Lüfter hat Strom | 1 MΩ nach GND = aus |
| 32 | MFP8 (GPIO8) | FAN_PWM | high = PWM-Stift des Lüfters low = langsam; low = volle Drehzahl (invertiert) | high = langsam |
| 18 | MFP4 | LED | LED am Gehäuse über J3 (wie Entwurf 2) | aus |
| 17 | MFP3 | TASTER | Taster am Gehäuse über J3 (wie Entwurf 2) | Eingang |

- LED-Stufen: aus / dunkel / hell / beide (ca. 2,4 mA). Feiner geht es mit einem PWM-Signal über den GMSL-GPIO-Tunnel.
- Der Tacho-Stift des Lüfters (J12 Pin 3) ist nicht angeschlossen: am MAX96717 ist kein Pin mehr frei.
- Der MAX96717 misst seine Sperrschichttemperatur selbst (Register REGADCBIST) – damit lässt sich der Lüfter schalten
  und die Kamera bei Hitze abschalten (`simulation/ERGEBNISSE.md` 8.4).
- Strom: Kamera 0,30–0,40 A + Lüfter ca. 0,05 A an VBUS; die Hauptplatine gibt für Kamera 1 und 3 bis 0,5 A.

## Ergebnis (07.12.2026)

- 104 Teile, ERC 0. Verlegt mit Kette e3c (Variante 0): **DRC 0 Fehler / 0 unverbunden / Parität 0**, Warnungen nur
  `lib_footprint_mismatch` (10: entfernte Druckstriche, ESD-Dioden ohne Druck und Courtyard).
- GMSL-Paar 10,72 mm je Leitung, CSI-Paare in sich abgeglichen (unverändert gegenüber Entwurf 2).
- Fertigung: 94 Positionen, 45 Stücklistenzeilen; J12 steht in `selbst_bestuecken.csv`.
- Nachgesehen: Vias an SMD-Pads nur gewollt in den Wärmepads von U1 und U5; Nahansichten `ausgabe/ansicht_e3_*.png`
  (Tasche der MFP-Vias zwischen den CSI-Paaren, ESD-Dioden, Ostteil).
- kicad-happy: Lauf `simulation/kicad_happy/kamera/2026-12-07_2120-2`, Bewertung `simulation/ERGEBNISSE.md` 6.1a.

## Offen

- Befestigungsbohrungen im Osten sind von x 39,4 auf x 51,4 gewandert (Gehäuse gibt es noch nicht).
- Lagerbestände der neuen Teile ungeprüft (die Abfrage liefert keine Zahlen mehr); JLC-Vorschau auf Drehung der
  Dioden/LED prüfen.
- Lüfter nur mit USB-C-Kabel; ohne Tacho. Ob er überhaupt nötig ist, entscheidet die Messung am Muster.
