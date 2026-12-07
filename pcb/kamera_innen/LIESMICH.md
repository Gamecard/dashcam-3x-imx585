# Innenraum-Kameraplatine mit Display-Anschluss (Entwurf 1, 07.12.2026)

Größere Kameraplatine nur für die **Innenraumkamera**: Kern wie die Kameraplatine Entwurf 2 (`../kamera`), dazu ein
ESP32-S3 als USB-Gerät am CM5, ein universeller Display-Anschluss, drei dimmbare Kontroll-LEDs, Helligkeits- und
Temperaturfühler und ein Lüfteranschluss. Front- und Heckkamera behalten die kleine Platine.

Stand und Endwerte: Abschnitt „Ergebnis“ ganz unten. Firmware gibt es noch nicht.

## Aufbau

```
USB-C-Kabel von der Hauptplatine (Buchse „Kamera 2“)
  TX1-Paar ── GMSL2 ── HD3SS3212 ── MAX96717 ── FPC ── IMX585-Modul        (wie Kameraplatine E2)
  VBUS 5 V ─┬─ Stromweiche ── VIN_KAM ── Kameraversorgung                  (wie Kameraplatine E2)
            └─ FB10 ── 5V_UI ─┬─ TLV62569 ── 3V3_UI ── ESP32-S3, Fühler, FB11 ── 3V3_DISP
                              ├─ TPS2051C (DISP_EN) ── DISP_5V ── Display-Stecker J10
                              ├─ LEDs rot/grün/blau (je 2N7002, PWM)
                              └─ AO3401A (FAN_EN) ── Lüfterbuchse J12
  D+/D− ── USBLC6 ── 0 Ω ── ESP32-S3 IO20/IO19 (USB 2.0 Full Speed, Host = CM5)
Koaxkabel (FAKRA): Kamera läuft wie bisher über PoC; an VBUS liegt dann nichts an, das ganze Bedienteil ist aus.
```

Der ESP32-S3 bekommt vom CM5 fertige JPEG-Bilder und Befehle über USB und treibt Display (SPI), Touch (I2C), LEDs und
Lüfter. WLAN/Bluetooth des Moduls werden nicht gebraucht; die Antenne hat trotzdem ihren Freiraum (Ostkante).

**Nur mit USB-C-Kabel:** Im Koaxkabel gibt es keine USB-Adern. Die Kamera mit Bildschirm muss über USB-C an der Buchse
der Hauptplatine hängen, an der USB 2.0 anliegt (Hauptplatine Entwurf 6: J12 „Kamera 2“, bis 1 A).

## Platine

- 86 × 38 mm, 4 Lagen (JLC04161H-7628 wie die Kameraplatine), Bauteile nur oben. Kern der Kameraplatine unverändert auf
  x 0…42; Verlängerung nach Osten.
- Befestigung 4 × M2 bei (2,6 / 2,6), (77,6 / 2,6), (2,6 / 35,4), (77,6 / 35,4); Pads auf GND.
- Antennenstreifen x > 80,5 mm: kein Kupfer, keine Bauteile, im Gehäuse dort kein Metall.
- Vor der Taster/LED-Buchse J3 (Öffnung nach Osten) bleibt x 42…47,5, y 11,5…18,2 frei für den Stecker.
- Kabelabgänge: Sensor-FPC J2 und Display-FFC J10 nach Norden; USB-C J1, Koax J4 und Waveshare-Stecker J11 nach Süden.

## Display-Anschluss

Nur **ein** Display anschließen (J10 und J11 liegen parallel an denselben Leitungen).

### J10 – universell, FFC 24-pol., 0,5 mm (Hirose FH12-24S-0.5SH, Kontakte unten)

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | GND | 13 | GND |
| 2 | DISP_5V (geschaltet, begrenzt 0,67–1,01 A) | 14 | MOSI |
| 3 | DISP_5V | 15 | SCLK |
| 4 | 3V3_DISP | 16 | MISO |
| 5 | GND | 17 | DC (Daten/Befehl) |
| 6 | AUX1 (frei: SD-CS, TE …) | 18 | GND |
| 7 | TP_SCL | 19 | RST (Display-Reset, low-aktiv) |
| 8 | GND | 20 | BL (Hintergrundbeleuchtung, PWM, high = an) |
| 9 | TP_SDA | 21 | TP_RST |
| 10 | ID (Kennung, Widerstand nach GND) | 22 | GND |
| 11 | TP_INT | 23 | GND |
| 12 | CS | 24 | GND |

Die Reihenfolge folgt der Pinreihe des ESP32-Moduls, damit die Leitungen auf der Platine kreuzungsfrei laufen.
**Kabel:** Bei zwei gleichen FFC-Steckern landet Pin 1 der einen Seite auf Pin 24 der anderen (gerades Kabel mit
Kontakten auf derselben Seite, „Typ A“). Ein Adapter muss seinen Stecker deshalb gespiegelt belegen (Adapter-Pin k =
Signal von Pin 25 − k dieser Tabelle).

- Pegel 3,3 V. In jeder Signalleitung 33 Ω (ID: 1 kΩ), am Stecker ESD-Schutz (TPD4E05U06, Pin 21: PESD5V0F1BL).
- Touch-I2C: 4,7 kΩ nach 3,3 V auf der Platine (am Modulpin), TP_INT 10 kΩ nach 3,3 V.
- BL hat 100 kΩ nach GND, DISP_5V ist bis zum Einschalten durch den ESP32 aus.
- Die Stromstifte liegen spiegelsymmetrisch: Ein Kabel mit falscher Pinfolge legt 5 V auf GND (der Schalter begrenzt),
  nie auf einen Signaleingang.
- **Kennung (ID):** auf der Platine 10 kΩ nach 3,3 V; der Display-Adapter legt einen Widerstand nach GND. Vorschlag für
  die Firmware (noch nicht festgelegt): offen = Waveshare/Standard ST7796S + FT6336U, 10 kΩ = Displaytech-Adapter
  (ST7796 + ST1633I); weitere Werte für weitere Displays.

### J11 – Waveshare „3.5inch Capacitive Touch LCD“ (SKU 29318), JST GH 1,25 mm 15-pol.

| Pin | Waveshare | hier | Pin | Waveshare | hier |
|---|---|---|---|---|---|
| 1 | VCC | 3V3_DISP | 9 | LCD_DC | DC |
| 2 | 3V3 | 3V3_DISP | 10 | LCD_RST | RST |
| 3 | GND | GND | 11 | LCD_BL | BL |
| 4 | MISO | MISO | 12 | TP_SDA | TP_SDA |
| 5 | MOSI | MOSI | 13 | TP_SCL | TP_SCL |
| 6 | SCLK | SCLK | 14 | TP_INT | TP_INT |
| 7 | SD_CS | AUX1 | 15 | TP_RST | TP_RST |
| 8 | LCD_CS | CS | | | |

- Kabel: 1:1 (Pin 1 auf Pin 1), GH 15-pol. auf GH 15-pol.
- **Ungeprüft:** Die Belegung stammt aus einer Händlertabelle („15-pin Connector“); das Waveshare-Wiki war nicht
  abrufbar. Vor dem Anstecken am Aufdruck des Moduls vergleichen. Offen ist auch, ob das beiliegende Kabel beidseitig
  GH-Stecker hat (sonst ein 1:1-Kabel GH 15-pol. beschaffen) und ob VCC bei 3,3 V Speisung zusammen mit dem
  3V3-Pin gespeist werden darf (hier liegen beide an 3,3 V, damit die Signale 3,3-V-Pegel haben).

### Passende Displays

| Display | Anschluss | Stand |
|---|---|---|
| Waveshare 3.5inch Capacitive Touch LCD (ST7796S + FT6336U, 320 × 480) | J11, 1:1-Kabel | vorgesehen, Belegung ungeprüft (siehe oben) |
| Displaytech DT035CTFT-IPS-SHB-PTS (ST7796 + ST1633I, 850 cd/m², −20…70 °C) | J10 über Adapterplatine | **Adapter noch nicht gebaut** (siehe „Offen“) |
| Jedes SPI-Display bis 3,3 V mit I2C-Touch | J10 über Adapter oder J11-kompatibles Kabel | Firmware-Treiber nötig |

Bildrate: Der Engpass ist die SPI-Schnittstelle des Displays. 320 × 480 mit 16 Bit sind 2,46 Mbit je Bild; das
Displaytech-Datenblatt erlaubt 66 ns Schreibtakt (15 MHz) = 6 Bilder/s für das volle Bild, mit den üblichen 40 MHz
(außerhalb dieser Datenblattangabe) wären es 16 Bilder/s. Ein halbes Bild (Vorschau 320 × 240) geht doppelt so schnell.

## ESP32-S3-WROOM-1-N4 (U6): Pins

| Modulpin | GPIO | Netz | Funktion |
|---|---|---|---|
| 4 | IO4 (ADC1_CH3) | LICHT | Helligkeitssensor ALS-PT19, 100 kΩ nach GND: 100 lx ≈ 1,5 V, ab ca. 200 lx Sättigung |
| 5 | IO5 (ADC1_CH4) | NTC | 10 kΩ NTC (B 3950) nach GND, 10 kΩ nach 3,3 V: 25 °C = 1,65 V, 70 °C ≈ 0,5 V |
| 6 | IO6 (ADC1_CH5) | MESS_5V | 5V_UI über 100 k/100 k: 5 V = 2,5 V |
| 7 | IO7 | LED_R | LED rot, high = an (PWM) |
| 8 | IO15 | LED_G | LED grün |
| 9 | IO16 | AUX1 | freie Leitung zum Display-Stecker (J10 Pin 6, J11 Pin 7 = SD_CS) |
| 10 | IO17 | TP_SCL | Touch-I2C |
| 11 | IO18 | TP_SDA | Touch-I2C |
| 12 | IO8 (ADC1_CH7) | ESP_ID | Display-Kennung (10 kΩ nach 3,3 V, Adapterwiderstand nach GND) |
| 13 | IO19 | USB D− | |
| 14 | IO20 | USB D+ | |
| 17 | IO9 | TP_INT | Touch-Interrupt (low-aktiv) |
| 18 | IO10 (FSPICS0) | CS | Display |
| 19 | IO11 (FSPID) | MOSI | |
| 20 | IO12 (FSPICLK) | SCLK | |
| 21 | IO13 (FSPIQ) | MISO | |
| 22 | IO14 | DC | |
| 23 | IO21 | RST | |
| 24 | IO47 | BL | Hintergrundbeleuchtung PWM |
| 25 | IO48 | TP_RST | |
| 27 | IO0 | ESP_BOOT | Taster SW1 nach GND |
| 31 | IO38 | FAN_EN | Lüfter 5 V ein (high) |
| 32 | IO39 | FAN_PWM | 25 kHz, **invertiert** (high = PWM-Leitung low) |
| 33 | IO40 | FAN_TACHO_E | Tacho (2 Impulse je Umdrehung), 10 kΩ nach 3,3 V |
| 34 | IO41 | DISP_EN | 5 V zum Display ein (high) |
| 35 | IO42 | LED_B | LED blau |
| 36 / 37 | IO44 / IO43 | RXD0 / TXD0 | UART0 an Prüfpunkten TP2 / TP1 |
| 38 | IO2 | DISP_FLT_N | low = Überstrom am Display-5-V |
| 3 | EN | ESP_EN | 10 kΩ + 1 µF; Prüfpunkt TP4 (nach GND brücken = Reset) |

Offen gelassen: IO3, IO45, IO46 (Strapping), IO35–37 (bei PSRAM-Varianten belegt), IO1.

**Firmware einspielen:** Im Auslieferzustand meldet sich der ESP32-S3 am CM5 als USB-Serial/JTAG und lässt sich mit
`esptool` beschreiben. Nutzt die eigene Firmware später einen eigenen USB-Stack, muss sie selbst einen Weg in den
Download-Modus anbieten. Notweg: SW1 (BOOT) halten und die Kamera aus- und einschalten (die Hauptplatine schaltet
VBUS) oder TP4 kurz an GND legen.

**Modulvariante:** bestückt wird ESP32-S3-WROOM-1-**N4** (−40…85 °C, bei JLC lagernd). Die 105-°C-Variante **H4** ist
pin- und lötgleich, bei JLC aber nicht geführt (07.12.2026); wer sie will, lötet sie von Hand ein. Varianten mit
R8-PSRAM sind nur bis 65 °C zugelassen und gehören nicht auf diese Platine.

## Hitze

- Fühler RT1 misst die Platinentemperatur neben dem Modul; die Firmware soll das Display ab ca. 65–70 °C abschalten
  (BL aus, DISP_EN low). Die Kamera läuft unabhängig davon weiter.
- Grenzen der Bauteile: ESP32-S3-N4 85 °C, ALS-PT19 85 °C, MAX96717 105 °C, Displays 70 °C Betrieb / 80 °C Lagerung.
- Lüfter (Option, J12, 4-pol. wie PC): standardmäßig aus (FAN_EN hat 100 kΩ nach GND). Ohne Lüfter bleibt die Buchse
  einfach frei. Gedacht für einen 40-mm-Lüfter mit 5 V und PWM (z. B. Noctua NF-A4x10 5V PWM).

## Strombilanz an VBUS (5 V, Hauptplatine gibt bis 1 A)

| Verbraucher | Strom bei 5 V | Quelle |
|---|---|---|
| Kamera (Sensor, MAX96717, Regler), 1,5–2 W | 0,30–0,40 A | KONZEPT / Simulation Koax |
| ESP32-S3 ohne Funk, ca. 0,1 A bei 3,3 V | 0,08 A | Annahme |
| Display Displaytech: Logik + Hintergrundbeleuchtung 60 mA × 12,4 V | 0,18 A | Datenblatt, Wandler 85 % angenommen |
| LEDs (3 × ≤ 4,4 mA) | 0,01 A | gerechnet |
| Lüfter 40 mm | 0,05 A | Annahme |
| **Summe** | **0,62–0,72 A** | |

Mit eingeschaltetem WLAN (Spitzen bis 0,34 A bei 3,3 V) wäre die Grenze erreicht: Funk aus lassen.

## Bauen

```
./bauen.sh                 # Schaltplan, ERC, Netzliste, Stückliste
werkzeuge/kette.sh 8       # Platzierung, feste Leitungen, Freerouting (8 Reihenfolgen), Flächen, DRC
./fertigung.sh             # Gerber, JLC-Stückliste/Positionen, PDFs, Bilder -> ausgabe/fertigung/
```

- `generator/kamera_innen.py` stellt die importierten Module der Kameraplatine (`../kamera/generator`) auf dieses
  Projekt um; neue Teile stehen in `teile_innen.py`, Platzierung in `layout_innen.py`, feste Leitungen in
  `routing_innen.py`. An `../kamera` und `../hauptplatine` wird nichts geändert; Änderungen dort (Kern der Schaltung,
  gemeinsame Teileliste) wirken beim nächsten Bau auch hier.
- `generator/fertigung_innen.py status` fragt Lager und Basic/Extended ab (jlcsearch, nur LCSC-Nummern).
- `werkzeuge/abstand_diagnose.py` nennt zu Abstandsbefunden der festen Leitungen das störende Teil;
  `werkzeuge/ansicht.py` zeichnet einen Ausschnitt (`ANSICHT_OX=50 ANSICHT_OY=50`).
- `bauen.sh` löscht `zwischen/`; verlegte Stände liegen in `sicherung/`.

## Offen: Adapterplatine für das Displaytech-Modul (noch nicht gebaut)

Das Industriemodul DT035CTFT-IPS-SHB-PTS hat ein Roh-FPC und braucht eine kleine Adapterplatine auf J10. Gesammelte
Daten für den Bau (Datenblatt V1.1 vom 11.07.2025 und Zeichnung gelesen):

- FPC 39-pol., Raster 0,3 mm, empfohlene Buchse Hirose FH26-39S-0.3SHW(05); bei LCSC lagert FH26W-39S-0.3SHW(60)
  (C92280) – **Landemuster von FH26 und FH26W vor dem Bau am Hirose-Datenblatt vergleichen** (KiCad hat
  `Hirose_FH26-39S-0.3SHW_2Rows-39Pins-1MP_P0.60mm_Horizontal`).
- Belegung: 1 RESET, 2 CSX, 3 DCX, 4 SCK, 5 MOSI, 6 MISO, 7 VSYNC, 8 HSYNC, 9 DE, 10 DOTCLK, 11–26 DB15…DB0,
  27/28 VDD (3,3 V), 29 GND, 30 TP_GND, 31 TP_RST, 32 TP_INT, 33 TP_SDA, 34 TP_SCL, 35 TP_IOVCC, 36 TP_VDD, 37 NC,
  38 LED-A, 39 LED-K. Bei SPI-Betrieb die RGB-Eingänge 7–26 auf GND legen (so üblich; im Datenblatt nicht genannt).
- Hintergrundbeleuchtung: 6 LEDs (2 × 3), 60 mA, 11,4–13,4 V -> Aufwärtswandler als Stromquelle aus DISP_5V, z. B.
  TI TPS61169 (C71045, SC-70-5: 1 SW, 2 GND, 3 FB, 4 CTRL, 5 VIN; VIN 2,7–5,5 V, FB 204 mV -> 3,4 Ω für 60 mA,
  Drossel 4,7–10 µH, PWM an CTRL 5–100 kHz, CTRL länger als 2,5 ms low = aus). Die Firmware muss BL dann mit
  mindestens 5 kHz takten.
- Touch: ST1633I an I2C, liegt im selben FPC; TP_IOVCC und TP_VDD an 3,3 V.
- Kennwiderstand 10 kΩ von ID nach GND.
- FFC-Stecker zur Kameraplatine gespiegelt belegen (siehe J10).

## Ergebnis (Entwurf 1, 07.12.2026, 18:20 Uhr)

- Schaltplan: 180 Teile, ERC 0 Fehler / 0 Warnungen, Netzlisten-Wächter in Ordnung.
- Platine 86 × 38 mm verlegt (Kette `zwischen_kette_e1.log`, 12 Reihenfolgen, Kandidat 11): **DRC 0 Fehler, 0 unverbunden,
  Parität 0**; Warnungen nur `lib_footprint_mismatch` (25: entfernte Druckstriche kleiner R/C, ESD-Dioden D14–D16 ohne
  Druck und Courtyard, J4, U6). Vias in Pads nur gewollt in den Wärmepads von U1 und U5. GND-Fläche zusammenhängend.
- Sicherung: `sicherung/geroutet_e1.kicad_pcb` (+ `.kicad_sch`).
- Fertigungsdaten `ausgabe/fertigung/`: 163 Positionen, 59 Stücklistenzeilen (26 Basic, 33 Extended, davon 2 Preferred;
  alle LCSC-Nummern am 07.12.2026 lagernd laut jlcsearch); J12 (Lüfterbuchse, THT) von Hand oder als THT-Bestückung.
- Ansichtsbilder: `ausgabe/ansichten/` (Buchse mit USB und ESD-Dioden, Display-Stecker, Modul-Nordseite, Bedienteil),
  3D-Bilder in `ausgabe/fertigung/render_*.png`.
- USB 2.0 (Full Speed): D+ 79,3 mm mit 5 Vias, D− 76,4 mm mit 4 Vias, überwiegend Unterseite.
- kicad-happy: `simulation/kicad_happy/kamera_innen/2026-12-07_1803/`, Bewertung in `simulation/ERGEBNISSE.md` Abschnitt 8.

Eigene Entscheidungen beim Bau (bitte durchsehen):
1. ESP32-S3-WROOM-1-**N4** (85 °C) statt H4 (105 °C), weil JLC die H4 nicht führt; Modul mit Platinenantenne.
2. ESD an den GMSL-Leitungen mit Einzeldioden PESD5V0F1BL (0,4 pF) statt TPD4E05U06 wie auf der Hauptplatine: An der
   schrägen TX1-Leitung ohne Koppelkondensatoren passt nur eine Einzeldiode. Sie sitzen ohne eigenen Courtyard in den
   Randzonen der Buchsen-Courtyards.
3. Zwei Display-Stecker parallel (J10 universell, J11 Waveshare) statt eines einzigen.
4. LEDs an 5 V mit je einem 2N7002 (grün/blau leuchten an 3,3 V nicht zuverlässig).
5. Kein Reset-Taster, nur BOOT-Taster und EN-Prüfpunkt; keine Freilaufdiode am Lüfter; UART nur an Prüfpunkten.
6. Lüfteranschluss wie auf der Hauptplatine, aber Standard „aus“.
7. Netze des Bedienteils werden mit 0,25 mm geroutet, die Hauptströme laufen über feste Leitungen (5V_UI 0,5/0,4 mm,
   3V3_UI 0,5 mm); die Leistungsklasse steht im DSN auf 0,3 mm (sonst verlegt Freerouting 3V3_KAM/VBUS nicht).

Offen / ungeprüft:
- Adapterplatine für das Displaytech-Modul (siehe oben), Belegung und Kabel des Waveshare-Steckers.
- Firmware (ESP32-S3 und CM5-Seite) fehlt ganz; die Bildrate über SPI ist nur gerechnet.
- Keine Wärme- und Spannungsabfall-Simulation für diese Platine; Strombilanz nur gerechnet (Annahmen markiert).
- USBLC6 sitzt 12 mm Leitungslänge hinter der Buchse (näher war kein Platz); keine Passmarken (wie Kameraplatine).
- NTC und LEDs nur nach Katalogangaben gewählt (Datenblätter nicht gelesen); TPD4E05U06-Werte aus der Hauptplatine übernommen.
