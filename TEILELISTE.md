# Dashcam – Teileliste (Entwurf 1, 05.12.2026)

Preise und Lagerbestände: LCSC/JLC über jlcsearch.tscircuit.com, abgefragt am 05.12.2026 (Preis = 1 Stück, USD).
Stecker und Kleinteile: `recherche/teile_lcsc_stecker.md`.

## Hauptplatine – aktive Bauteile

| Zweck | LCSC | Teil | Gehäuse | Lager | Preis | Bemerkung |
|---|---|---|---|---|---|---|
| Rechenmodul | – | Radxa CM5 (RK3588S), 8 GB / 64 GB eMMC | 3× DF40 | – | ca. 100–130 | separat kaufen |
| Modulstecker (3×) | C597931 | DF40C-100DS-0.4V(51) | 0,4 mm | ✓ | 1,5 | wie in einem früheren Entwurf |
| Deserialisierer | **C3178389** | MAX96712GTB/V+T | VQFN-64 9×9 | **36** | 13,33 | Lager knapp → bald bestellen; Treiber maxim4c im Rockchip-BSP |
| Verpol-/Überspannungsschutz | C688391 | LTC4368HMS-1#PBF (ADI) | MSOP-10 | 20 (LCSC, 06.12.2026) | 16,2 $ (JLC) / 19,9 $ (LCSC) | Entwurf 4: trennt über 40 V (Load Dump bis 101 V), unter 4 V, bei Verpolung bis −40 V und über 13–20 A (beide Richtungen); 32 ms Wiederanlauf. Variante -1, weil die -2 (Rückstrom ab 0,2–1 A) bei jeder schnellen Spannungsstufe im Bordnetz trennt. H-Grade bis 125 °C. Lager knapp |
| Schalt-FETs (2×, Rücken an Rücken) | C454270 | Infineon BSC093N15NS5 | PG-TDSON-8 | 6131 | 1,62 $ | 150 V, 9,3 mΩ; sperren nur, keine Linearbelastung |
| 12 V → 5 V, 8 A | C514430 | LT8645SEV#PBF | LQFN-32 6×4 | 241 (LCSC, 05.12.2026) | 20,68 $ (LCSC, 1 Stk.); JLC-Bestückpreis 11,57 $ | 65 V, synchron (Silent Switcher 2), ersetzt TPS54560B + Schottky (Wärme); JLC Extended |
| Superkondensator-Nachlauf | C2931491 | MAX38888ATD+T | TDFN-14 | 2053 | 4,34 | lädt **eine** 2,7-V-Zelle, hält 5 V bis 2,5 A → keine Symmetrierung nötig |
| Dauer-3,3 V für Wachhalter | C527569 | TPS7B6933DBVR | SOT-23-5 | 3276 | 0,49 | 40 V Eingang, 15 µA Ruhestrom, an Kl. 30 |
| Wachhalter-µC | C529330 | STM32G030F6P6TR | TSSOP-20 | 10265 | 0,80 | Bordspannung, Zündung, CM5 ein/aus, Lüfterdrehzahl |
| Kamera-Stromschalter (3×) | C55266 | TPS2553DBVR | SOT-23-6 | 33258 | 0,30 | Strombegrenzung je USB-C-Buchse; erst nach SBU-Kennung ein |
| 3,3 V allgemein | C141836 | TLV62569DBVR | SOT-23-5 | ✓ | 1,45 | wie in einem früheren Entwurf |
| Beschleunigungssensor | C110926 | LIS2DH12TR | LGA-12 | 8406 | 0,84 | INT an µC (Wecken) und CM5 |
| GPS | C4153167 | MAX-M10S-00B | LCC-18 | 721 | 10,78 | aktive Antenne über u.FL |
| Audio-Codec | C962342 | ES8311 | QFN-20 | 103938 | 0,55 | Mikrofoneingang mit Speisespannung, I2S zum CM5 |
| NVMe-Steckplatz (M-Key) | C30167366 | X1302WVS-67CM-LPV01 | – | ✓ | 4,2 | wie in einem früheren Entwurf |

### Stecker und Kleinteile Hauptplatine (Lager per LCSC-Produktseite 05.12.2026)

| Zweck | LCSC | Teil | Lager | Preis | Bemerkung |
|---|---|---|---|---|---|
| Kamerabuchsen (3×) | C5119948 | Amphenol 12401610E4#2A, USB-C 24-pol. | 4434 | 1,35 | Alternative C464604 (Amphenol, 4908) |
| WLAN-Steckplatz E-Key | C841646 | LOTES APCI0147-P001A | 1109 | 0,60 | Halter/Standoff noch offen |
| Mikrofonbuchse | C128989 | Korean Hroparts PJ-327F-5A (3,5 mm, SMD, vierpolig mit Steckerkennung) | – | 0,18 $ | Nutzerwahl 06.12.2026; ersetzt PJ-320D-4A. Für zwei- und dreipolige Mikrofonstecker beschaltet |
| TVS Eingang (vor dem Schalter, 2 Stück gegeneinander) | C151249 / C151257 | Littelfuse SMBJ100A / SMBJ20A (SMB, unidirektional) | 5195 / 8360 | 0,16 $ / 0,19 $ | positiv ab 111 V (leitet beim Load Dump ≤ 101 V nicht), negativ ab 22–26 V: hält KL30 bei ISO-7637-2-Impuls 1 über −40 V (Grenze des LTC4368) |
| TVS hinter dem Schalter | C157525 | Littelfuse SMBJ40A (SMB) | 3545 | 0,15 $ | VBR 44,4–49,1 V > OV-Schwelle 40 V; letzte Grenze für VIN_SCHUTZ |
| VIN-Pin-Klemme LTC4368 | C151267 / C844431 | Littelfuse SMBJ58CA (SMB) / Vishay CRCW1206470RFKEAHP 470 Ω | 2825 / 6463 | 0,12 $ / 0,07 $ | VIN-Pin positiv ≤ 72 V (Load Dump, Impuls 2a); negativ folgt der Pin KL30 (kein Kondensator am Pin) |
| Messwiderstand LTC4368 | C601095 | HoLR1206-1W-3mR-1%-75ppm, 3 mΩ 1 W 1206 | 5532 | 0,06 $ | Schutzschalter 13–20 A; Abgriff über 2 × 0 Ω (C17168) direkt an den Pads |
| Stützkondensator VIN_SCHUTZ (2×) | C454662 | Panasonic EEHZA1J220XP, 22 µF 63 V Hybrid-Polymer, Ø 6,3 × 7,7 | 5389 | 0,50 $ | dämpft Kabel + Keramik gegen den Wandler, hält VIN_SCHUTZ bei schnellen negativen Impulsen über 0 V |
| Gate-Glied LTC4368 | C12164 / C25768 | 4,7 nF 100 V X7R 0603 / 22 kΩ 0402 | – | < 0,01 $ | begrenzt den Ladestrom der 58 µF beim Einschalten auf 0,25–0,75 A |
| Eingangskondensator KL30 | C113894 | Yageo CC1206KKX7RABB104, 100 nF 200 V 1206 | 37080 | 0,03 $ | KL30 sieht bis 125 V |
| Quarz 25 MHz (MAX96712) | C20612972 | SX32Y025000BA1T001, 10 pF | 39450 | 0,07 | Lastkapazität gegen Datenblatt prüfen |
| Lüfterbuchse 4-pol. | C240840 | Molex 47053-1000 | 44375 | 0,20 | PC-Lüfter-Codierung |
| GPS-Antenne u.FL | C88373 | Hirose U.FL-R-SMT-1(10) | 47420 | 0,21 | |
| Bordnetzstecker 4-pol. | C277684 | Molex Micro-Fit 43650-0400 | **127** | 0,63 | Lager knapp |
| SSD-Halter | C49236518 | SMTWEM225STR (M2-Mutter) | 2870 | 0,07 | |
| Superkondensator 2,7 V | – | eine Zelle 25 F, 85 °C, radial Ø 16 × 26, RM 7,5 | – | – | Kandidaten Tecate TPL-25/16X26F (28 mΩ), Vishay MAL222551006E3 (Ø 16 × 27); von Hand löten, Höhe mit Sitz ca. 28 mm |
| Service-Buchse USB 3.0 | C5119948 | Amphenol 12401610E4#2A, USB-C 24-pol. | 4434 | 1,35 | wie die Kamerabuchsen |
| USB-C-Port-Controller | C132291 | FUSB302BMPX (WQFN-14 2,5×2,5) | 10089 | 0,82 | an I2C7 (0x22), meldet die Steckerlage für den USB-3.0-PHY |
| ESD USB 3.0 (2×) | C138714 | TPD4E05U06DQAR (USON-10) | 18420 | 0,09 | 0,5 pF, Durchgangsführung |

Noch auszuwählen: 1,0-V- und 1,8-V-Regler für MAX96712 (nach Datenblatt), Lüfter-Schalt-FET, Zündungseingang (Spannungsteiler + Schutz).

### Koax-Zweig (Hauptplatine Entwurf 5b, Kameraplatine Entwurf 2; Lager/Preis LCSC wmsc am 06.12.2026, PoC-Wandler am 07.12.2026, 1 Stück, USD)

Jede Kamera hat auf beiden Platinen USB-C **und** FAKRA; gewählt wird nur durch das gesteckte Kabel (siehe KONZEPT „Absicherung“).

| Zweck | LCSC | Teil | Lager | Preis | Menge | Bemerkung |
|---|---|---|---|---|---|---|
| Koaxbuchse | C5365914 | Kinghelm KH-FAKRA-Z-CB (FAKRA-Randbuchse, Codierung Z) | 800 | 1,10 | 3 Haupt + 1 je Kamera | Kante genau an der Footprint-Linie |
| Kabelwahl-Umschalter | C544517 | TI HD3SS3212IRKSR (DHVQFN-20) | 3872 | 1,89 | 3 Haupt (U27–U29) + 1 je Kamera (U5) | zusätzlich zu U24–U26 (Steckerlage) |
| Koaxspeisung je Kamera | C5571272 | TI TPS25961DRVR eFuse (WSON-6 2 × 2) | 4414 | 5,64 | 3 (U34–U36) | Grenze 0,34 A (ILIM 150 k, C25755), aus über 14,9 V (220k/20k) |
| POC_12V-Wandler (Entwurf 5b) | C43276 | TI TPS61175PWPR Aufwärtswandler (HTSSOP-14 PowerPAD) | 4193 | 2,46 | 1 (U37) | 12,29 V aus 5V_SYS, 1,17 MHz; Lager/Preis 07.12.2026 |
| Speicherdrossel POC_12V | C51933843 | FAUKU GSM0650-100-M 10 µH, Isat 6,5 A, 47,5 mΩ, 7,5 × 6,6 × 5,0 | 15165 | 0,15 | 1 (L15) | |
| Diode Aufwärtswandler | C85098 | Diodes Inc. B340A-13-F 40 V 3 A SMA, TJ bis 150 °C | 94960 | 0,08 | 1 (D12) | statt MDD SS34 (C8678, Basic): die nennt nur 125 °C Sperrschicht, Wärmesimulation Spitze + Koax bei 60 °C ergab dort 128 °C (mit angenommenen 60 K/W, MDD nennt keinen Wert) |
| Sicherung vor dem Wandler | C136349 | JDTfuse JFC1206-1400FS 4 A flink 1206 | 33820 | 0,06 | 1 (F1) | schützt 5V_SYS, falls POC_12V kurzschließt |
| PoC-Drossel Leitungsseite | C269831 | Murata LQW15CNR56J10D 560 nH 0402, 300 mA | 7555 | 0,15 | 3 Haupt + 1 je Kamera | Strom der Kamera unter 300 mA halten (Prüfliste) |
| PoC-Drossel | C20598931 | Coilcraft 1210POC-223MRC 22 µH 1210 | 4530 | 2,12 | 3 Haupt + 1 je Kamera | parallel 5,1 kΩ |
| Koax-Koppel-C / PoC-Abblockung | C307331 | Samsung CL05B104KB54PNC 100 nF 50 V 0402 | 1082500 | 0,01 | mehrere | 50 V wegen der 12-V-Speisung |
| Speiseweiche Kamera | C95872 / C15127 | M7 (1N4007, SMA) / AO3401A P-FET | 4265300 / 757065 | 0,01 / 0,08 | je Kamera 1 / 1 | Koax- bzw. USB-C-Speisung nach VIN_KAM |

Kabel: je Kamera **entweder** ein USB-C-3.x-Kabel **oder** ein FAKRA-Koaxkabel 50 Ω mit Stecker Codierung Z an beiden Enden (Dämpfung bei 3 GHz vor dem Kauf im Datenblatt nachsehen: für 5 m Heckkabel bleiben ca. 19 dB).

### ESD-Schutz und USB 2.0 für den Bildschirm (Hauptplatine Entwurf 6, 07.12.2026)

Lager: jlcsearch.tscircuit.com am 07.12.2026 (nur wo angegeben; die LCSC-Produktseiten waren nicht abfragbar).

| Zweck | LCSC | Teil | Lager | Preis (1 Stk.) | Menge | Bemerkung |
|---|---|---|---|---|---|---|
| ESD GMSL (USB-C und Koax) | C138714 | TI TPD4E05U06DQAR (USON-10) | 18420 (05.12., nicht neu abgefragt) | 0,08 | 6 neu (D21–D26), dazu D5/D6 wie bisher | 0,5 pF, ±12 kV Kontakt; gleiche Stücklistenzeile wie an der Service-Buchse |
| ESD Mikrofon / USB 2.0 an Kamera 2 | C7519 | ST USBLC6-2SC6 (SOT-23-6) | nicht abgefragt | 0,16 | 2 (D8, D27) | 3,5 pF max.; neue Stücklistenzeile |
| TVS VBUS Service-Buchse | C46956403 | SMF5.0A (SOD-123FL) | nicht abgefragt | 0,02 | 1 (D11) | wie Kameraplatine D1; neue Stücklistenzeile |
| VBUS-Schalter Kamera 2 | C353882 | TI TPS2065CDBVR (SOT-23-5) | 906 | 0,26 | 1 (U22) | 1 A statt 0,5 A (Kamera + Bildschirm); U21/U23 bleiben TPS2051C |
| Koppel-C der USB-C-GMSL-Leitungen | C307331 | Samsung CL05B104KB54PNC 100 nF 50 V 0402 | 1082500 (06.12.) | 0,01 | 12 (C103–C106, C123–C126, C143–C146) | 50 V statt 16 V, weil die ESD-Diode dahinter sitzt; JLC Basic |

## Kamera-Adapterplatine (3×)

| Zweck | LCSC | Teil | Gehäuse | Lager | Preis | Bemerkung |
|---|---|---|---|---|---|---|
| Serialisierer | C2998684 | MAX96717FGTJ/VY+T | TQFN-32 5×5 | 984 | 3,62 | 3 Gbit/s, STP- oder Koax-Betrieb |
| USB-C-Buchse | C5119948 | Amphenol 12401610E4#2A | – | 4434 | 1,35 | wie Hauptplatine |
| Quarz 25 MHz | C20612972 | SX32Y025000BA1T001 | 3225 | 39450 | 0,07 | |
| Sensormodul | – | IMX585-Modul mit Pi-kompatiblem 22-pol. FPC (4 Lanes) | – | – | 110–250 | z. B. Arducam/Khadas; Belegung vor dem Layout prüfen |
| FPC-Buchse | C597981 | FH12-22S-0.5SH(55) | 0,5 mm | ✓ | 2,0 | wie in einem früheren Entwurf |
| Innenraum-Platine zusätzlich | – | Taster + LED | – | – | – | über GPIO-Weiterleitung von GMSL2 |

Noch auszuwählen: Regler 1,8 V / 1,0 V für den MAX96717F, Kennwiderstand an SBU1.

## Separat zu kaufen
- WLAN-Karte M.2 2230 E-Key (z. B. Intel AX210 oder Radxa A8) + 2 Antennen mit u.FL-Kabel
- Aktive GPS-Antenne (u.FL/SMA)
- NVMe-SSD mit Industrie-Temperaturbereich (z. B. WD IX SN530 2230)
- 3 × IMX585-Sensormodul + M12-Objektive (Front ca. 120°)
- 3 × vollwertiges USB-C-3.x-Kabel (Längen: 2 m, 2 m, 5 m) – oder je Kamera stattdessen ein FAKRA-Koaxkabel (Codierung Z)
- 4-Pin-Lüfter 5 V (40 mm) + Kühlkörper für CM5
- Elektret-Mikrofon mit 3,5-mm-Klinke

### JLC-Status Hauptplatine (Entwurf 5b, Stand 07.12.2026; `pcb/hauptplatine/generator/jlc_status.py` → `jlc_status.json`)
Stückliste `pcb/hauptplatine/ausgabe/fertigung/jlcpcb_bom.csv`: 363 Teile in 113 Zeilen (die drei USB-C- und die drei
FAKRA-Buchsen sowie J4 stehen je Kamera in eigener Zeile), 108 verschiedene LCSC-Nummern: **38 Basic, 5 Preferred,
65 Extended**. Rüstgebühr ca. 3 $ je Extended-Teil, zusammen ca. 195 $ (Preferred nach JLC-Regel ohne Gebühr – im
Angebot prüfen). Dazu kommen C23, J1, J9 von Hand (`selbst_bestuecken.csv`).
Frühere Abfrage 05.12.2026 (Entwurf 2, ohne Koaxzweig): 83 verschiedene LCSC-Teile, 32 Basic, 3 Preferred, 48 Extended (ca. 145 $).
Die Extended-Teile sind fast alle Spezialbausteine und Stecker ohne Basic-Ersatz. Getauscht wurde R76 10 Ω → Basic C25077.
C2/C7/C9/C12 (100 nF 100 V an VIN_SCHUTZ) bleiben bewusst 100 V statt Basic 50 V.

## Nachtrag 07.12.2026: Innenraum-Kameraplatine (`pcb/kamera_innen`)
Neue Teile gegenüber der Kameraplatine: ESP32-S3-WROOM-1-N4 (C2913197), FH12-24S-0.5SH(55) (C202112), SM15B-GHS-TB
(C265027), PESD5V0F1BL (C7508780), ALS-PT19-315C (C146233), NTC 10 kΩ 0402 (C52205390), LEDs NCD0603R1/G1/B1
(C84263/C84267/C84266); dazu aus der gemeinsamen Liste USBLC6-2SC6, TPD4E05U06, TLV62569, TPS2051C, 2N7002, AO3401A,
Lüfterbuchse 47053-1000, Taster TS-1187A. Vollständig: `pcb/kamera_innen/ausgabe/fertigung/jlcpcb_bom.csv`.
