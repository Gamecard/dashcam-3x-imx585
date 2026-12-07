# GMSL2: MAX96717F und MAX96712 – Entwurfsdaten

Quelle MAX96717F: ADI-Datenblatt (LCSC C2998684, PDF 234 Seiten, Rev. 12/21-Stand mit Revisionstabelle S. 231). Seitenzahlen = Seitenzahl im PDF/Fussnote "Analog Devices | n". Gepruefte Seiten wurden als Bild bzw. Text gegengelesen.
Quelle MAX96712: **KEINE.** Siehe Abschnitt 0.

## 0. Verfuegbarkeit / Blocker
- **MAX96712: kein oeffentliches Datenblatt.** LCSC (C3178389) hat kein PDF hinterlegt (pdfUrl leer); analog.com ist aus der Sandbox nicht erreichbar (Verbindungsabbruch/Timeout); DigiKey-Forum (Thread "Cannot find MAX96712 datasheet", 22./23.10.2026): ADI hat nichts oeffentlich, nur auf Anfrage/NDA. Ein auf CSDN angebotenes "FDS" ist als NDA-Leck gekennzeichnet und wurde nicht benutzt.
  Aus oeffentlicher Quelle (Linux-DT-Binding maxim,max96712.yaml, kernel.org): Quad GMSL2/GMSL1 -> CSI-2 D-PHY oder C-PHY, bis 4 Sensoren, Coax oder STP, GMSL2 je Link fest 3 oder 6 Gbps vorwaerts, 187,5 Mbps rueckwaerts; Package laut LCSC VQFN-64 (9x9).
  **Alle 96712-Punkte (Rails, Pins, Straps, Ausgangsdatenraten, Fehler) sind daher NICHT belegt** und muessen von ADI (MAX96712 FDS, EV-Kit-Schaltplan MAX96712-BAK-EVK) geholt werden. Pin-JSON bewusst leer (nur Hinweis).
- **MAX96717F: Register-Map ist im oeffentlichen Datenblatt enthalten** (S. 74-230, z. B. DEV_ADDR S. 91). Nicht oeffentlich ("Contact the factory", S. 26): GMSL2 User Guide, Hardware Design Guide, Channel Specification, Errata, Safety Manual.
- Aus dem 717F-Datenblatt belegt, mit Auswirkung auf den 96712: **Tunnel-Modus funktioniert nur mit Deserialisierern, die Tunneling unterstuetzen (S. 38)**; **RoR setzt RoR-faehigen Deserialisierer voraus (S. 60)**. Ob der 96712 beides kann, ist unbekannt (Vermutung: Pixel-Modus sicher, Tunnel/RoR nachpruefen). Fuer den 717F daher Pixel-Modus und eigenen Quarz einplanen.

## 1. MAX96717F: Versorgungen (TQFN-32 5x5, "T3255Y+8", Seite 10)
| Pin | Bereich (S. 26, Tab. 2) | Anmerkung |
|---|---|---|
| VDD18 (11) | 1,7 / 1,8 / 1,9 V; max. Rauschen 25 mVpp | Analog; Strom max. 53 mA (S. 13, 1,9 V) |
| VDD (15) | 0,95-1,26 V (Pin-Text: 1,0-1,2 V); Rauschen 25 mVpp @1,0 V, 37,5 @1,1 V, 50 @1,2 V | Typ. 74 mA, max. 228 mA (1,05 V) / 238 mA (1,26 V); Messbedingung 3 Gbps, 4 Lane x 600 Mbps RGB888 (S. 13) |
| VDDIO (16) | 1,7-3,6 V; Rauschen 50 mVpp @1,8 V, 100 @3,3 V | Dynamisch 44 uA/MHz je schaltendem GPIO @1,9 V, 81 @3,6 V (S. 13) |
| CAP_VDD (14) | interner 1-V-LDO-Ausgang aus VDD | nicht extern speisen; speist auch GMSL-Treiber (S. 60/61) |
- Es gibt **keine 5-V-Schiene am Chip**: aus VBUS 5 V muessen 1,8 V und ~1,0-1,2 V (VDD, >=250 mA, mit Reserve fuer 2,5-Gbps-CSI) per Buck/LDO erzeugt werden; VDDIO kann = 1,8 V (an VDD18) liegen. Hinweis: Die 228-238 mA gelten fuer 600 Mbps/Lane, bei 2,5 Gbps/Lane ist mehr moeglich (nicht im DB angegeben, Annahme).
- Sequenz (S. 61): beliebige Reihenfolge erlaubt, intern geregelt. Empfohlen bei steuerbarem PMIC: VDD18, dann VDDIO, dann VDD. Rampe 20 us < t < 2 ms, monoton, nach Erreichen der Mindestspannung nicht mehr einbrechen.
- Link-Aufbau ca. 35 ms nach PWDNB high des letzten Teils; Serializer und Deserializer duerfen in beliebiger Reihenfolge hochfahren (S. 59).
- Entkopplung (Tab. 3, S. 27, "nur Empfehlung ausser CAP_VDD"): VDDIO, VDD18, VDD je 0,01 uF + 0,1 uF direkt am Pin + min. 10 uF Bulk; CAP_VDD 0,1 uF direkt am Pin 14 + 10 uF.
- Leistungsaufnahme Power-Down/Sleep: wenige uA (S. 14).
- ESD: SIO +-8 kV HBM, ISO10605 +-6 kV Kontakt / +-8 kV Luft ohne externe Teile (S. 18).
- Abs. Max (S. 10): VDDIO -0,3...3,9 V; VDD18, VDD -0,3...2,0 V; CAP_VDD bis 1,2 V; SIO -0,3...CAP_VDD+0,3 V.

## 1b. MAX96712 Versorgungen
**Nicht gefunden (kein oeffentliches Datenblatt).** Nichts angenommen. Platzhalter fuer die Planung (Vermutung aus Familienaehnlichkeit, NICHT belegt): 1,2 V Kern, 1,8 V Analog, 1,8/3,3 V IO, Strom im Bereich einiger 100 mA bis ca. 1 A+.

## 2. Pin-Tabellen
- MAX96717F: vollstaendig in max96717f_pins.json (Quelle S. 21-24 Pinbelegung, S. 72 Bild). Zusammenfassung: 1 PWDNB, 2 MFP0, 3 MFP1/CFG0, 4 MFP2/CFG1, 5 MFP9 (SDA), 6 MFP10 (SCL), 7 VREF, 8 X1/OSC, 9 X2, 10 XRES, 11 VDD18, 12 SIOP, 13 SION, 14 CAP_VDD, 15 VDD, 16 VDDIO, 17 MFP3, 18 MFP4, 19/20 D2P/N, 21 MFP5, 22 MFP6, 23/24 D3P/N, 25/26 D0P/N, 27/28 CKP/CKN, 29/30 D1P/N, 31 MFP7, 32 MFP8, EP = GND.
- MAX96712: **nicht verfuegbar** (siehe 0).

## 3. Takt
- MAX96717F (S. 59/60, S. 8, Pin S. 24, Tab. 3 S. 27): Referenz **25 MHz +-200 ppm** Quarz an X1/X2 (Lastkapazitaeten nach Quarzhersteller, "Quarz-Daten abhaengig", keine ESR-/CL-Vorgabe im DB), oder externer 25-MHz-Oszillator/Takt an X1 (X2 offen; Jitter <600 ps pp, Tastverhaeltnis 40-60 %, Flanke <=5 ns, S. 13), oder **Reference-over-Reverse (RoR)**: X1/X2 offen, Takt kommt ueber den Rueckkanal vom Deserialisierer (CFG0 waehlt RoR/Xtal, Tab. 10); RoR nur wenn Deserialisierer es unterstuetzt (S. 60). Der 96712 ist darauf nicht geprueft.
- **Sensor-MCLK ja:** Pin MFP4 (18) liefert RCLKOUT 25 / 12,5 / 6,25 MHz oder DPLL_OUT 1-75 MHz; vordefiniert 13,5, 19,2, **24**, 27, **37,125**, 74,25 MHz (S. 60). Alternativ MFP2 (nur "Alt"-Funktionen, Pin 4, aber Strap-Pin CFG1: nicht empfohlen). DPLL-Jitter 360 ps pp (S. 14), also kein Referenztakt-Niveau; ob die IMX585-Anforderung (typ. 74,25 / 37,125 / 24 MHz, Jitter-Toleranz) passt, im Sensor-Datenblatt pruefen (nicht beschafft). Die DPLL benoetigt weiterhin die 25-MHz-Referenz (Quarz oder RoR).
- MAX96712: nicht gefunden.

## 4. Straps (MAX96717F, S. 56-58, Bild geprueft)
Teiler: R1 von VDDIO zum CFG-Pin, R2 vom Pin nach GND, je Widerstand <=100k, 1 % Toleranz, Teiler direkt am Pin; sonstige Last am Pin >=25x(R1+R2). Latch ~1 ms nach POR bzw. bei PWDNB low->high. CFG-Pins danach als Ausgang nutzbar, nie als Eingang.
**Tab. 10 CFG0 (Prozent von VDDIO typ.):**
| Typ-% | R1 | R2 | Schnittstelle | Takt | Adresse (8 Bit) |
|---|---|---|---|---|---|
| 0 | offen | 10k | I2C | RoR | 0x80 |
| 20,2 | 80,6k | 20,5k | I2C | RoR | 0x84 |
| 32,1 | 68,1k | 32,4k | I2C | Quarz | 0x80 |
| 44,0 | 56,2k | 44,2k | I2C | Quarz | 0x84 |
| 56,0 | 44,2k | 56,2k | UART | RoR | 0x84 |
| 67,9 | 32,4k | 68,1k | UART | RoR | 0x80 |
| 79,8 | 20,5k | 80,6k | UART | Quarz | 0x84 |
| 100 | 10k | offen | UART | Quarz | 0x80 |
**Tab. 11 CFG1:** Kabel / Rate (immer 3 Gbps) / Modus
| Typ-% | R1 | R2 | Kabel | Modus |
|---|---|---|---|---|
| 0 | offen | 10k | STP | Tunnel |
| 20,2 | 80,6k | 20,5k | STP | Tunnel |
| 32,1 | 68,1k | 32,4k | STP | Pixel |
| 44,0 | 56,2k | 44,2k | STP | Pixel |
| 56,0 | 44,2k | 56,2k | Coax | Tunnel |
| 67,9 | 32,4k | 68,1k | Coax | Tunnel |
| 79,8 | 20,5k | 80,6k | Coax | Pixel |
| 100 | 10k | offen | Coax | Pixel |
- Hinweis: Die Zeilenzuordnung der Zellen "STP/Coax" und "Tunnel/Pixel" ist aus dem Seitenbild abgeleitet (Zeilenpaare), eine Rate 6 Gbps gibt es beim 717F nicht (fest 3 Gbps, S. 1/45).
- **Vorschlag Kamera:** CFG1 = STP + Pixel: 68,1k/32,4k (oder 56,2k/44,2k); CFG0 = I2C + Quarz + 0x80: 68,1k/32,4k. (Pixel statt Tunnel, solange 96712-Tunnelfaehigkeit offen ist; fuer RoR statt Quarz: CFG0 z. B. 100k/ ... Zeile 0 % bzw. 20,2 %.)
- I2C-Adresse zusaetzlich per Register DEV_ADDR aenderbar (S. 91); CFG_BLOCK sperrt Register.
- MAX96712 CFG-Tabellen: nicht gefunden.

## 5. Link-Schaltung
- STP (Bild Fig. 22, S. 45; Tab. 3 S. 27): SIOP und SION je ueber **CLINK = 0,1 uF** in Reihe, nah am Pin (<500 mil, S. 62), 100-Ohm-differentiell geroutet. **Keine externe Terminierung im STP-Modus**; Treiber haben intern 50 Ohm je Leitung, der Deserialisierer-Eingang ist intern ueber ca. 55 Ohm (Bild) auf VDD18 terminiert. Ausgangshub 600-1000 mVpp differentiell (S. 10).
- Optionale Leitungsfehlererkennung (S. 43-44): Sender-seitig LMN0 ueber REXT2 = 42,2 kOhm, LMN1 ueber REXT1 = 48,7 kOhm an die jeweilige Ader; Gegenseite beide Adern je 49,9 kOhm (RPD) nach GND. Nutzt MFP5/MFP6. Nicht noetig.
- Coax (Plan B, Fig. 21, S. 44): nur SIOP am Innenleiter ueber 0,1 uF; **SION ueber RTERM 49,9 Ohm in Reihe mit 0,1 uF nach GND**; CFG1 auf COAX stellen (Tab. 11). Leitungsfehler (Coax): REXT1 = 48,7 kOhm von LMN auf die Leitung, Gegenseite RPD 49,9 kOhm nach GND. Mit CFG1-Wahl muss die Platine und die Gegenseite (96712-Eingang) passend bestueckt/konfiguriert werden: UMSTELLUNG STP/Coax = andere CFG1-Widerstaende und andere Bestueckung.
- ESD: Chip-intern +-8 kV HBM / ISO10605 +-6/+-8 kV (S. 18). Externe TVS ist im DB nicht empfohlen (nicht gefunden); falls gewuenscht nur Typen mit sehr geringer Kapazitaet (<0,2 pF, Annahme), eher darauf verzichten oder im Hardware Design Guide (nicht oeffentlich) nachlesen. USB-C-Kabel: Eignung als GMSL2-Kanal muss vorab gegen die Channel Spec (nicht oeffentlich) geprueft werden; DB nennt 100-Ohm-STP AWG26 mit 1,8 dB/m @3 GHz (typ.) bzw. 2,2 dB/m (max.) (S. 1).
- 96712 Eingangsseite: nicht gefunden (siehe 0); laut 717F-Bild interne 55 Ohm gegen VDD18 am Deserialisierer.

## 6. CSI-2
- MAX96717F Eingang (S. 54): CSI-2 v1.3 / D-PHY v1.2, 1-4 Lanes, **bis 2,5 Gbps/Lane**, freie Lane-Zuordnung (Lane Swap) und Polaritaetsvertauschung je Lane (Fig. 27, S. 55; Register MIPI_RX S. 82/160ff.), 16 virtuelle Kanaele, beliebige Datentypen im Tunnel-Modus (S. 1). Nicht benutzte Lane-Pins offen lassen; Clock-Lane CKP/CKN fest. Pegel: Standard-D-PHY, LP-Pegel (1,2 V) und Eingangsspezifikation im DB nicht separat angegeben (Annahme).
- Max. PCLK 300 MHz bei 3 Gbps Link (Tab. 6, S. 45); Pixel-Modus: PCLK = MIPI-Rate/bpp.
- **Bandbreitenproblem (S. 45):** Link 3 Gbps, Overhead ~16 % -> ca. **2,6 Gbps Nutzdaten**. IMX585 4K30 RAW10 = 3840x2160x30x10 = 2,49 Gbit/s Netto; mit Formel x1,16 = 2,89 Gbps ohne Blanking (>2,6 Gbps; knapp unter 3,0 nur ohne Blanking/FEC, FEC +6,7 %). **4K30 RAW10 passt nach Datenblatt nicht zuverlaessig.** Moeglich: 4K ca. 25 fps RAW10, oder Binning/Crop/RAW8, oder Serializer mit mehr Rate (z. B. 6-Gbps-Typ; hier nicht geprueft).
- MAX96712 Ausgang, VC-Aggregation, Lane-Swap/Polaritaet: nicht gefunden. Aus DT-Binding nur: D-PHY oder C-PHY-Ausgaenge. VC-Aggregation von 3 Links auf einen 4-Lane-Port ist fuer GMSL2 ueblich, hier unbelegt.

## 7. GPIO, I2C, Interrupts (MAX96717F)
- S. 48: bis 13 GPIO/GPO/GPI; Tunnel in beide Richtungen; je Pin GPIO_TX_EN/GPIO_RX_EN; 32 Kanal-IDs (GPIO_TX_ID/RX_ID). Verzoegerung Serializer->Deserializer 1 us (3,5 us kompensiert), Rueckrichtung 6 us (15 us), S. 48.
- Taster-Eingang: z. B. MFP0 (GPIO0), MFP3, MFP4, MFP7 (GPI7, Default Eingang) oder GPI5/6 (ODO5/6 mit Eingangsfunktion, MFP5/6). LED-Ausgang vom Deserializer-Zielpin: Serializer-Pin als GPO/ODO (Richtung Deserializer->Serializer ginge auch). MFP7 (GPI7) und MFP0 am bequemsten, weil Default Hi-Z/1M-Pulldown. Pullups 1 MOhm oder 40 kOhm einstellbar. Alle MFP sind bei Power-Down Hi-Z (S. 58). Achtung Doppelnutzung: MFP1/MFP2 sind Strap-Pins (nach dem Latch nur als Ausgang), MFP8 Default Ausgang high, MFP9/10 = I2C.
- I2C-Haupt: MFP9 SDA / MFP10 SCL, 40k Pullup nach VDDIO intern; Pass-Through-I2C/UART: MFP7/MFP8 (Kanal 1) und MFP9/MFP10 (Kanal 2, SDA2/SCL2) (Tab. 12, S. 58). Kanal-I2C-Bandbreite 18-60 x I2C-Takt (Tab. 6).
- ERRB (MFP3 oder MFP8-Alt), LOCK (MFP3 oder MFP7-Alt), beide Open-Drain/aktiv, S. 22-23, 45. LOCK high = Link verriegelt.
- MAX96712 ERRB/LOCK/GPIO: nicht gefunden.

## 8. Errata / Fallstricke
- Errata fuer 717F ist nicht oeffentlich (S. 26, "Contact the factory"). Fuer MAX96724 gibt es eine oeffentliche Errata-Datei (analog.com/media/en/technical-documentation/data-sheets/max96724-max96724f-max96724r-errata.pdf; nicht abrufbar, Inhalt unbekannt), fuer 96712 nichts gefunden.
- Aus dem DB: Register fuer Linkbetrieb (TX_RATE, RX_RATE, CXTP_A) zuerst setzen, dann RESET_ONESHOT; UART-Pass-Through vor Link-Reset abschalten (S. 59). Bei RESET_ALL im Sleep-Betrieb zurueck in Sleep. Bei Unterspannung kann I2C ausfallen (S. 61). OV-Erkennung nur bei gueltigem PCLK. CFG-Teiler: Last am Pin >=25x(R1+R2).
- Bandbreite siehe Abschnitt 6 (4K30 RAW10 grenzwertig/zu viel).
- Bestellcode: LCSC-Teil MAX96717FGTJ/VY+T; Gehaeuse "TQFN-SW" (side-wettable) bzw. nichtseitenbenetzbare Variante im Ordering-Info (S. 73) pruefen.

## Annahmen / offene Punkte
- Alles zum MAX96712 offen (Datenblatt anfordern bei ADI, "MAX96712 FDS" und EV-Kit-Schaltplan).
- Pixel- vs. Tunnel-Modus und RoR in Verbindung mit 96712 klaeren.
- Quarzdaten (CL/ESR) und ESD-Zusatzschutz nicht im DB; Sensor-MCLK-Anforderungen des IMX585-Moduls pruefen.
