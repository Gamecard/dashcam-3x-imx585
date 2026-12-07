# IMX585-Modul und LCSC-Teile für die Adapterplatine (Recherche 05.12.2026)

Datenblätter und Quellen liegen nicht bei.

## 1. Käufliche IMX585-Module mit Pi-22-pol.-FPC

Kernergebnis: Der Markt ist dünn. Nur ein Modul ist derzeit regulär verkauft/beschrieben (Innomaker), und es ist ausverkauft. Die Open-Source-Platine StarlightEye ist die einzige mit offenem Schaltplan.

| Modul | Preis | Bezug | Lanes am FPC | Oszillator | Versorgung / Strom | I2C | Pin 17/18 | Objektiv |
|---|---|---|---|---|---|---|---|---|
| Innomaker CAM-IMX585-Color / -Mono | 169 / 149 USD (Liste 199), beide am 05.12.2026 "out of stock" | inno-maker.com, auch Amazon | 4 (1,5 Gbit/s je Lane), 22-pol. FPC | nicht dokumentiert | nicht dokumentiert (Handbuch nennt nur EEPROM) | Sensor vermutlich 0x1A (Treiber will127534), EEPROM FT24C02A 0x50 | nicht dokumentiert | CS-Mount / M12 (Handbuch), 38x38 mm; STEP in github.com/INNO-MAKER/CAM-IMX585 (mechanical/CAM-IMX585.stp). Nur Pi 5 / Jetson offiziell |
| StarlightEye V2.0 (Will Whang) | ab 199 USD | shop.willwhang.dev, Tindie-Eintrag zurückgezogen; am 05.12. "Sold out" | 4 | 24 MHz (Schaltplan: SX2M24.000M20F30TNN) | V2: nur aus FPC-3V3 per Step-up auf 3,6 V, dann 3,3 V analog + 1,8 V digital per LDO; V1 brauchte externes 5 V. Strom nicht angegeben | 0x1A, I2C-Pegel 3,3 V (Pegelwandler 1,8 V/3,3 V auf Platine); weitere Slaves: CH32V003 (IR-Filter), TMP117, IMU | Netz CAM_EN am FPC (aktiviert die Regler) = Power-Enable; Pin 18 nicht verifiziert | C-Mount (CS nicht möglich), 39x39 mm. Hardware offen: github.com/will127534/StarlightEye (KiCad, Gerber, BOM) |
| Eason/Cine-Fox "Opensource camera with IMX585" (Tindie) | nicht genannt | nicht mehr verkäuflich | 4 (22-pol., 0,5 mm Kabel dabei) | nicht angegeben | nicht angegeben | - | - | C-Mount-Basis ohne IR-Filter |
| Kurokesu 585C-CSI-CS-NIR1 | 290,40 EUR inkl. MwSt | kurokesu.com, teils auf Bestellung | 4, 22-pol. 0,5 mm | nicht angegeben | nicht angegeben | - | - | CS; M12 derzeit nicht lieferbar. Zusätzlich 5-pol. Sync-Stecker (meist unbestückt) |
| Soho Enterprise IMX585 (Modul des Treibers iN1PE/imx585-zero3w) | nicht auffindbar | keine Verkaufsseite gefunden | Das Repo betreibt es standardmäßig mit 2 Lanes (Radxa Zero 3W), per `imx585-setup 4` 4 Lanes: Modul führt also 4 Lanes | Takt als Dummy-fixed-clock im Overlay: "Oszillator ist auf dem Modul" (Frequenz nicht genannt) | Kamera-Enable über GPIO3_C6 (Radxa-Overlay, entspricht Pin 17) | 0x1A (Gerät "2-001a") | Pin 17 = Enable | nicht genannt |
| Arducam, Waveshare, Pi Soho | kein IMX585-CSI-Modul gefunden (Arducam nur USB-3.0-Modul, 299,99 USD) | - | - | - | - | - | - | - |

Treiber-Fakten (will127534/imx585-v4l2-driver, imx585.c): unterstützte externe Takte 74,25 / 37,125 / 72 / 27 / 24 MHz; Pi-Overlay: I2C-Adresse 0x1A, Lanes 4 oder 2 per `data-lanes`; Kamera-Regler über CAM_GPIO (startup-delay 300 ms).

Empfehlung: Als Entwicklungs-Prüfling das Innomaker CAM-IMX585-Color kaufen, sobald wieder lieferbar (einziges regulär verkauftes Modul, M12/CS, 4 Lanes, offener Treiber). Falls keins zu bekommen ist: StarlightEye V2.0 vom Willwhang-Shop oder selbst fertigen lassen (offene Gerber/BOM, 24 MHz-Takt, nur 3,3 V über den FPC). Wichtig vor dem Kauf beim Innomaker beim Hersteller nachfragen: Versorgung (3,3 V ausreichend?), Strom, Funktion von Pin 17/18 und Takt, weil das Handbuch nichts davon sagt. Für die GMSL-Adapterplatine heißt das: den MAX96717 so auslegen, dass er den Sensortakt (24 MHz bei StarlightEye) bei Bedarf selbst liefern könnte, aber primär davon ausgehen, dass der Oszillator auf dem Modul sitzt; 3,3 V mit Reserve für ca. 0,5 A vorsehen (Schätzung, nicht belegt).

## 2. Pinbelegung des 22-pol. Pi-Kamerasteckers

Quellen: Raspberry-Pi-CMIO-Schaltplan (datasheets.raspberrypi.com/cmio/cmio-schematics.pdf, Stecker CAM1 = Molex 54548-2271); CM4-IO-Datenblatt (Abschnitt 2.11: "Dual CSI-2 camera connectors (22-pin 0.5mm pitch)... the same as on the existing CMIO board"); Arducam-Doku docs.arducam.com/Raspberry-Pi-Camera/raspberry-pi-camera-pinout; StarlightEye-README ("same pinout as Raspberry Pi Compute Module 4 IO Board").

Aus dem CMIO-Schaltplan (CAM1) bestätigt: 2 DN0, 3 DP0, 5 DN1, 6 DP1, 8 CN, 9 CP, 11 DN2, 12 DP2, 14 DN3, 15 DP3, 17 CAM1_IO0, 18 CAM1_IO1, 20 CD1_SCL, 21 CD1_SDA, 22 3V3; Pins 1, 4, 7, 10, 13, 16, 19 ohne Signalnamen, also GND (Masse, im Text-Export nicht beschriftet; Arducam bestätigt GND).

Ergebnis: Die erwartete Belegung stimmt vollständig.
1 GND, 2 D0N, 3 D0P, 4 GND, 5 D1N, 6 D1P, 7 GND, 8 CKN, 9 CKP, 10 GND, 11 D2N, 12 D2P, 13 GND, 14 D3N, 15 D3P, 16 GND, 17 CAM_IO0 (Arducam: POWER-EN), 18 CAM_IO1 (Arducam: LED-EN), 19 GND, 20 SCL, 21 SDA, 22 3V3.
- Kleine Namensabweichung, keine funktionale: Auf Pi-Seite heißen 17/18 CAM1_IO0/IO1 bzw. im CM4-IO CAM_GPIO; die Lanes 0/1 sind bei CAM0 (2 Lanes) getrennt, CAM1 führt alle 4.
- I2C-Pegel: 3,3 V. Im CMIO-Schaltplan hängen an CD1_SCL/SDA je ein 1,8-kOhm-Pull-up (R16/R17) auf 3V3 (Zuordnung aus dem Text-Export abgeleitet; die Arducam-Doku nennt den Pegel nicht). StarlightEye nutzt entsprechend SCL_3V3/SDA_3V3 am FPC.
- Pin 17 ist Hosts-Ausgang CAM_IO0/CAM_GPIO (Power-Enable des Kameramoduls); Pin 18 (LED) ist am Pi optional. Die Adapterplatine sollte Pin 17 als Eingang/Treibersignal bereitstellen (z. B. per MAX96717-GPIO) und das Modul darüber ein- und ausschalten.
- Kontaktseite: Die Pi-Buchse (Molex 54548-2271) ist eine Bottom-Contact-ZIF-Buchse (Digikey/Arrow-Beschreibung "Contacts, Bottom"). FH12-22S-0.5SH(55) ist ebenfalls Bottom-Contact (LCSC: "Contact Type Bottom Contact", Flip-Top), also gleiche Seite. Das Flachkabel hat nur einseitig freiliegende Kontakte (Standard-FFC); die Buchse kontaktiert einseitig. Beachten: Ob das Kabel zwischen Modul und Adapterplatine "gleichseitig" oder "gegenseitig" sein muss, hängt von der Buchsenseite am Modul und der Faltung ab, das ist für das gewählte Modul vor der Kabelbestellung zu klären (Innomaker: nicht dokumentiert). StarlightEye-Wiki: "Kontakt zeigt nach oben" bei Pi-5-Anschluss, also nicht übertragbar auf CM4-IO.
- Nicht gefunden: den CM4-IO-Schaltplan selbst (URL liefert 404); der CMIO-Schaltplan ist laut Raspberry Pi derselbe Stecker.

## 3. LCSC-Teile (Lager am 05.12.2026, per wmsc.lcsc.com)

KiCad-Footprints (verifiziert in /usr/share/kicad/footprints):
- FPC: Connector_FFC-FPC:Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal
- JST: Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal
- Quarz: Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm
- Taster: Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A
- TVS: Diode_SMD:D_SOD-123F; LDO: Package_TO_SOT_SMD:SOT-23-5

| Schlüssel | LCSC | MPN | Lager | Preis (USD) |
|---|---|---|---|---|
| a) FPC-Buchse 22p 0,5 mm Bottom Contact (Wahl) | C597981 | HRS FH12-22S-0.5SH(55) | 1508 | 2,27 |
| a) Alternative (billig, Footprint prüfen) | C49166758 | HC-FPC-0.5-22P-FH20 (Bottom Contact) | 1590 | 0,072 |
| b) LDO 1,8 V | C176944 | AP2112K-1.8TRG1 | 31140 | 0,179 |
| c) 402R | C41042 | 0402WGF4020TCE | 63700 | 0,0007 |
| c) 44k2 | C25895 | 0402WGF4422TCE | 5000 | 0,0015 |
| c) 56k2 | C54968 | 0402WGF5622TCE | 128000 | 0,0009 |
| c) 68k1 | C11537 | 0402WGF6812TCE | 5600 | 0,0010 |
| c) 32k4 | C26974 | 0402WGF3242TCE | 200 (knapp) | 0,0014 |
| c) 680R | C25130 | 0402WGF6800TCE | 222000 | 0,0012 |
| c) 4k7 | C25900 | 0402WGF4701TCE | 5500800 | 0,0012 |
| c) 22k | C25768 | 0402WGF2202TCE | 516900 | 0,0010 |
| d) 12 pF C0G 0402 (Wahl) | C1547 | 0402CG120J500NT (FH, 5 %, 50 V) | 452000 | 0,0019 |
| d) Alternativen | C26406 / C76700 | CL05C120JB5NNNC (Samsung) / CGA2B2C0G1H120JT0Y0F (TDK) | 4700 / 8590 | 0,0077 / 0,0087 |
| e) Quarz 25 MHz 3225-4P | C20612972 | SX32Y025000BA1T001 (TKD) | 39450 | 0,067 |
| f) TVS 5 V SOD-123FL (Wahl) | C46956403 | SMF5.0A | 31250 | 0,0195 |
| f) Alternative | C726891 | SMF5.0A | 7960 | 0,026 |
| g) Taster 5,1x5,1 SMD (Basic) | C318884 | TS-1187A-B-A-B | 191700 | 0,0198 |
| g) JST-SH 4p | C160404 | SM04B-SRSS-TB(LF)(SN) | 12810 | 0,217 |

Anmerkungen:
- C20612972: CL = 10 pF (passt in 8-10 pF), Toleranz ±10 ppm bei 25 °C, -40...+85 °C, 3225 4-Pad. Lager 39450. Bedingung ±20 ppm erfüllt. Gesamtstabilität über Temperatur nicht aus dem Datenblatt lesbar (PDF ist nur ein Bild, kein Text).
- Widerstands-MPNs findet das Suchskript nicht direkt (Suche ergibt leere Ausgabe); die LCSC-Nummern stammen aus jlcsearch (resistors/list.json) und wurden gegen das LCSC-JSON geprüft (Typ, Lager, Wert 1 %).
- 32k4 hat nur 200 Stück Lager: ggf. Alternativwert/Parallelschaltung vermeiden oder 2-3 Reserve-Rollen früh bestellen.
- FH12-22S-0.5SH(55) ist Extended-Teil bei JLCPCB (Aufpreis); HC-FPC-0.5-22P-FH20 ist die preiswerte Bottom-Contact-Alternative, aber ihr Footprint ist nicht mit dem Hirose-Footprint identisch (Datenblatt/Pad-Zeichnung prüfen).
- Das tscircuit-Suchskript lieferte für FH12, SM04B, 54548-2271 nichts; die Nummern C597981 und C160404 stammen aus einer Websuche und wurden im LCSC-JSON bestätigt.
