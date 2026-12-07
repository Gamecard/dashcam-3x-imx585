# Radxa CM5 (RK3588S) – Schnittstelle zur Trägerplatine

Recherche für den Eigenbau der Dashcam-Trägerplatine (MAX96712-GMSL2-Deserialisierer an MIPI-CSI mit 4 Lanes D-PHY, PCIe-2.0-x1 für M.2-M-Key-NVMe, PCIe-2.0-x1 für M.2-E-Key-WLAN, Codec ES8311, GPS-UART, Beschleunigungssensor, Lüfter-PWM, USB-2.0-OTG zum Flashen/Debug, Versorgung 5 V).

Stand: 5. Dezember 2026. Alle Angaben stammen aus den unten genannten Radxa-Unterlagen. "Sch. S. n" = Modul-Schaltplan V2.21 (`radxa_cm5_v2210_schematic.pdf`, Kopf "Radxa CM5 schematic V2.21", Blätter 1–19; PDF-Seite = Blattnummer), "IO S. n" = Schaltplan der Radxa-CM5-IO-Platine V2.2 (`radxa_cm5_io_v2200_schematic.pdf`, 19 Blätter), "DN S. n" = Carrier Board Design Note Rev. 1.0 (6 Seiten), "XLSX" = `radxa_cm5_v2210_pinout.xlsx` (Blätter U13-A, U13-B, J1). Dinge, die ich **nicht** aus einer Quelle belegen konnte, sind mit **[nicht verifiziert]** markiert. Der Schaltplantext ist als PDF-Text nur unscharf lesbar; Schaltungsdetails, die ich nur aus Bildausschnitten gelesen habe, sind angegeben.

## 0. Quellen

| Kürzel | Datei / URL |
|---|---|
| Sch. | https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_schematic.pdf |
| XLSX | https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_pinout.xlsx (Download-Seite https://docs.radxa.com/en/som/cm/cm5/download) |
| IO | https://dl.radxa.com/cm5/v2200/radxa_cm5_io_v2200_schematic.pdf |
| DN | https://dl.radxa.com/cm5/radxa_cm5_carrier_board_design_note.pdf |
| Doku | https://docs.radxa.com/en/som/cm/cm5 (Produktseite: Größe, Versorgung) |
| DXF/STEP | https://dl.radxa.com/cm5/v2200/radxa_cm5_v2200_2d_dxf.zip, `..._io_board_v2200_2d_dxf.zip`, https://dl.radxa.com/cm5/radxa_cm5_pcba_3d.stp.zip, Bestückungsplan https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_components_placement_map.pdf |
| GitHub | https://github.com/radxa/radxa-som-projects/tree/main/cm5 (Hinweis: das Repo `radxa-cm-projects` leitet dorthin um; IO-Platine als OrCAD-DSN `radxa_cm5_io_board_v2200.DSN` und PADS-Layout, keine BOM/Maßzeichnung gefunden) |

Ein Pi-CM4-Footprint-kompatibler Stecker-Satz: Das GitHub-Repo führt das Modul als "raspberrypi_cm4_compatible".

Namenskonvention: Das Modul hat drei 100-polige Stecker. Im Modul-Schaltplan heißen sie **U13-A** (Pins 1–100, "Low Speed"), **U13-B** (Pins 101–200, "High Speed") und **J1** (Pins 1–100, Radxa-spezifisch). Die Design Note schreibt "U13B-106" und "J1-74". Im JSON heißen die Blöcke `U13A`, `U13B`, `J1`; Footprint-Pads: U13A 1–100, U13B 101–200, J1 n -> 300+n (wie bei CM4).

## 1. Steckverbinder und Mechanik

| Eigenschaft | Wert | Beleg |
|---|---|---|
| Anzahl | 3 × 100 Pin (0,4 mm Raster, 2 × 50) | Sch. S. 3 ("100 PIN Connector"), S. 4 |
| Modulseite | **DF40C-100DP-0.4V** (Hirose, Stecker). Auf diesem Schaltplan steht **ohne** Zusatz "(51)", anders als bei der CM4-Doku. Dreimal in Sch. S. 4 (U13-A, U13-B, J1) | Sch. S. 4 |
| Trägerseite | **DF40C-100DS-0.4V(51)** (Buchse) ×3 ist der naheliegende Gegenstecker. In der IO-DSN (OrCAD) steht das Bauteil "DF40C-100DS-0.4V" bzw. Symbol "DF40C_100DS"; das Suffix "(51)" und die Steckhöhe **[nicht verifiziert]** (im DSN zusätzlich Bibliotheksnamen `DF40C-200DS-D4`, wofür ich keine Verwendung gefunden habe) | Strings der DSN-Datei, IO S. 17 |
| IO-Platine, Bezeichner | U33A, U33B, J24 (Blockdiagramm IO S. 3: "connector 1 (U33A)", "connector 2 (J24)", "connector 3 (U33B)"). Die Zuordnung zu U13-A/U13-B/J1 ist im Schaltplantext nicht eindeutig lesbar **[nicht verifiziert]**; maßgeblich ist die Pin-Nummerierung (Pins 1–100 / 101–200 / J1 1–100) | IO S. 3, 17 |
| Modulgröße | **55 × 40 mm** (Doku: "small form factor of just 55mm x 40mm"), Pi-CM4-kompatibler Formfaktor | Doku, GitHub-README |
| Platinenumriss im DXF | Die Begrenzungslinie `BOARD_OUTLINE` in `radxa_cm5_v2200_2d_top.dxf` ergibt gemessen **56,0 × 41,0 mm** mit 4-mm-Fasen statt Rundungen (x −16,5 … 24,5, y −22,3 … 33,7). Das passt nicht zu 55 × 40 mm. Wahrscheinlich enthält der Umriss einen 0,5-mm-Rand bzw. ist ein Platzierungsumriss; **ungeklärt, [nicht verifiziert]** | DXF |
| Montagelöcher | Keine Lochpositionen belegt. Die DXF enthält keine Kreise; STEP (33 MB) nicht ausgewertet. Das CM4-Lochbild (4 Löcher, 48 × 33 mm, ⌀ 2,6 mm) ist für ein "CM4-kompatibles" Modul zu erwarten, aber **[nicht verifiziert]**. Vor dem Layout im STEP/Bestückungsplan nachmessen | – |
| Pin 1, Lage der Stecker, Höhe, Platinendicke | **nicht ermittelt** (Footprint aus Radxa-Dateien bzw. Hirose-Datenblatt nehmen) | – |
| Schirm-/Masse-Pads | U13-A: GND1–GND8 (A–H), U13-B: GND40–GND48/56–58, GND59–73 sowie Pads 201–204 "HOLE", J1: GND-Pads | Sch. S. 4 |

Die Eigenschaft "Pi-CM4-Stecker-kompatibel" gilt nur mechanisch/teilweise: U13-A und U13-B tragen auf vielen Pins die Pi-Namen (Spalte "Raspberry Pi CM4" in der XLSX), die Funktion ist aber RK3588S-spezifisch (siehe Anhang A). Alle drei Stecker nötig: U13-A (Versorgung, Reset, Maskrom, I2S0, UART2, I2C7, GPIOs), U13-B (PCIe0, CSI, USB-OTG0), J1 (PCIe-Lane 2/USB3, MCLK der Kamera, FAN-PWM, USB-Host 0/1, VBUS-Erkennung).

## 2. Stromversorgung, Referenzpins, Ein-/Ausschalten

### 2.1 Eingang

| Punkt | Wert | Beleg |
|---|---|---|
| Netz / Pins | **VCC_SYSIN**, U13A Pins **77, 79, 81, 83, 85, 87** (sechs Pins; im Schaltplan "+4v_1…+4v_6") | XLSX, Sch. S. 4 |
| Spannungsbereich | **3,6 V bis 5,2 V**; höchster Wirkungsgrad bei **4 V**. 5 V oder mehr "may cause audible humming" (Wandler pfeift) | Doku (Power Supply); DN S. 3: Rockchip empfiehlt 4 V für den RK806, bei 5 V geringerer Wirkungsgrad und möglichst Wandlerpfeifen |
| Strom | Typisch **2 A**; empfohlen wird eine 4-V-Quelle für 3 A | Doku. Spitzenstrom und Anlaufstrom **[nicht verifiziert]** |
| Radxa-IO-Platine | erzeugt VCC_SYSIN (4 V) aus 5 V mit MP8759GD (IO S. 15, Netz "VCC_SYSIN"; Blockdiagramm "5V TO 4V"), selbst aus 12 V mit NB679GD | IO S. 3, 15 |
| **5-V-Eingang** | Zulässig (Bereich bis 5,2 V), aber nicht optimal. Zusatzregel: Pin **U13B-106 (5V_HDMI)** darf offen bleiben, wenn VCC_SYSIN = 5 V ist; bei weniger als 5 V muss dort 5 V von der Trägerplatine zugeführt werden (die IO-Platine legt VCC5V0_SYS über R95616 0 Ω auf Pin 106). Der 5-V-HDMI-Pin wird nur für HDMI gebraucht | DN S. 3; IO S. 17 |
| Toleranz bei 5,2 V | Die Netzteiltoleranz muss unter 5,2 V bleiben. Eine 5-V-Quelle mit +5 % (5,25 V) überschreitet den Radxa-Wert **[Konflikt mit 5-V-Plan, siehe Zusammenfassung]** | Doku |

### 2.2 Vom Modul abgegebene Schienen

| Schiene | Pins | Hinweis | Beleg |
|---|---|---|---|
| VCC_3V3_S3 | U13A 84, 86; J1 92 | Symbolbeschriftung "600 mA Max" bei U13A-84; wegen gemeinsamer Schiene als Summe behandeln **[nicht verifiziert]** | XLSX, Sch. S. 4 |
| VCC_1V8_S0 | U13A 88, 90 | "600 mA Max" (Pin 88) | XLSX, Sch. S. 4 |
| VCCIO_FLASH | U13A 73 | SD-Bank-Versorgung (Override). IO-Platine: über R95589 0 Ω mit VCC_1V8_S3 verbunden und versorgt den RTC (HYM8563) | IO S. 14, 16 |

Die IO-Platine erzeugt die Versorgung für NVMe/WLAN/Kameras separat aus VCC5V0_SYS (3V3_WF mit SY8089AAAC für den E-Key-Slot, IO S. 7; "VCC3V3_SYS" mit SY8113B für Kameras, IO S. 15, 11). 600 mA reichen für NVMe nicht.

### 2.3 GPIO_VREF (U13A Pin 78)

**GPIO_VREF(1,8 V/3,3 V Eingang)** speist über R95033 (0 Ω) die Bank **VCCIO6** (GPIO4_A0 bis GPIO4_C1: SPI0_M1, LCD_PWREN, I2S1_M0, I2C6_M3, I2C5_M1/PWM13/12/14/15, HDMI-TX0-Steuerung u. a., Sch. S. 17). R95034 (Verbindung zu VCC_1V8_S3) ist NC. **Ohne Spannung auf Pin 78 ist VCCIO6 unversorgt.** Wie die Radxa-IO-Platine Pin 78 versorgt, konnte ich im Schaltplantext nicht finden (Netzname steht nur am Symbol, IO S. 17) **[nicht verifiziert]**. Für unsere Platine: Pin 78 auf 3,3 V (aus VCC_3V3_S3, U13A 84/86) legen, wenn die Pins dieser Bank 3,3 V führen sollen.

Die übrigen Bänke sind fest (Sch. S. 9, 13, 17):

| Bank | GPIO | Pegel | Versorgung |
|---|---|---|---|
| PMUIO1 | GPIO0_A0–B3 | 1,8 V | "1.8V Only" (S. 9) |
| PMUIO2 | GPIO0_B4–D6 | **3,3 V** | VCC_3V3_S3 (S. 9) |
| VCCIO1 | GPIO1_C0–D5 (I2S0, I2C8 …) | **1,8 V** | "1.8V Only" (S. 13) |
| VCCIO4 | GPIO1_A0–B7, D6, D7 | **1,8 V** | VCC_1V8_S3 über R9254 0 Ω (S. 17) |
| VCCIO5 | GPIO3_A0–D5 | **3,3 V** | VCC_3V3_S0 über R1928 0 Ω (S. 17) |
| VCCIO6 | GPIO4_A0–C1 | 1,8 oder 3,3 V | **GPIO_VREF** (Pin 78) |
| SD-Bank | GPIO4_C2–D5 (SDMMC) | über VCCIO_FLASH (Pin 73) | **[nicht verifiziert]** |

Achtung: Auf PCIe0, I2C7, UART2 u. a. liegen 3,3 V, auf I2S0, der Kamerasteuerung und CAM-Reset/PDN dagegen **1,8 V**. Das ist anders als bei der CM4 (RK3576).

### 2.4 Ein/Aus, Reset, Recovery, RTC

| Funktion | Pin | Beschaltung | Beleg |
|---|---|---|---|
| **PWRON_L** | U13A **99** | Ein-Taste gegen GND über 100 Ω (R95495) mit ESD-Diode. Ob das Modul bei bloßem Anlegen von VCC_SYSIN von selbst startet, ist aus dem Schaltplantext nicht ersichtlich (PMIC-Seite S. 18) **[nicht verifiziert]** | IO S. 19, Sch. S. 4, 18 |
| **RESET_L** | U13A **92** | Taste gegen GND über 100 Ω; am SoC-NPOR (V42) und am PMIC (PMIC_RESET_L) über R95042 0 Ω | IO S. 19, Sch. S. 9 |
| **MASKROM** (SARADC_VIN0_BOOT) | U13A **93** | Auf dem Modul: 100 Ω (R9202) in Reihe, 10 kΩ nach VCCA_1V8_S0 (R1500), Taste SW9201 gegen GND. Boot-Tabelle (Sch. S. 13): Pin gegen GND beim Einschalten → **USB (Maskrom)**; Teilerwerte 100k/20k/51k/100k/200k/499k wählen SD-USB, eMMC-USB, FSPI-USB. Radxa-IO-Platine: Taste gegen GND über 100 Ω | Sch. S. 13; IO S. 19 |
| **RECOVERY** (SARADC_VIN1_KEY/RECOVERY) | **J1 Pin 26** (im XLSX J1 "26"); auf der IO-Platine Taste gegen GND | XLSX, IO S. 19 |
| SD-Boot | **SDMMC_DET_L (J1 Pin 74)** muss per Default auf GND liegen, wenn von microSD gebootet werden soll | DN S. 4 |
| RTC-Batterie | **Kein RTC-Batteriepin am Modul.** Die IO-Platine hat einen eigenen RTC HYM8563TS (I2C6_M3: J1 69/71, INT an RTC_INT_L = J1 Pin 81) mit CR1220-Knopfzelle (IO S. 14). RTC_32K_SOC (J1 Pin 90) ist belegt (DN S. 4, 100 Ω in Reihe, Sch. S. 4, im XLSX als NC geführt) | IO S. 14, DN S. 4 |
| PWR-LED | LED_BLUE (LED3 auf dem Modul, GPIO4_B4) – nicht herausgeführt; IO-Platine hat eine eigene grüne LED an VCC_SYSIN (IO S. 19) | Sch. S. 4, IO S. 19 |
| LED-Ausgänge | U13A 95 (WIFI_LED, GPIO3_C5, 3,3 V), U13A 21 (PWM15_M1 / GPIO4_B3), U13A 20 HP_INT (GPIO0_A0, 1,8 V) | XLSX |

## 3. Pin-Tabellen (Funktionen, die wir brauchen)

Pegel nach Abschnitt 2.3. Pin-Nummern aus der XLSX, gegengeprüft mit Sch. S. 4.

### 3.1 MIPI CSI RX

Das Modul hat vier RX-Lanes D-PHY (RK3588S-DCPHY0, im Schaltplan "MIPI_DPHY0_RX", auch C-PHY-Trio-Zuordnung in XLSX-Spalte Func2) und zusätzlich einen 2-Lane-Port "MIPI_CSI0_RX" (Sch. S. 3: "MIPI DPHY RX 4Lane" und "MIPI DPHY RX 2Lane"). Alle auf U13-B, N-Leitung auf dem niedrigeren Pin.

**4-Lane-Port (unser MAX96712-Ausgang):**

| Lane | N (Pin) | P (Pin) | Signal |
|---|---|---|---|
| Takt | **127** | **129** | MIPI_DPHY0_RX_CLKN / CLKP (Pi-Name CAM1_C) |
| Daten 0 | 115 | 117 | MIPI_DPHY0_RX_D0N / D0P |
| Daten 1 | 121 | 123 | MIPI_DPHY0_RX_D1N / D1P |
| Daten 2 | 133 | 135 | MIPI_DPHY0_RX_D2N / D2P |
| Daten 3 | 139 | 141 | MIPI_DPHY0_RX_D3N / D3P |

Direkt am Stecker, ohne Bauteile (Sch. S. 4). Masse-Nachbarn: 113/114, 119/120, 125/126, 131/132, 137/138. Auf der IO-Platine hängen diese Signale am 31-poligen FPC-Stecker J5002 (FH35C-31P…, "Camera 0", IO S. 11). Der Stecker führt zusätzlich ein zweites Taktpaar "CLKB" (Pins 8/9 laut Text), das ich nicht einem Modulnetz zuordnen konnte **[nicht verifiziert]**.

**2-Lane-Port (MIPI_CSI0_RX):**

| Lane | N | P |
|---|---|---|
| D0 | 128 | 130 |
| D1 | 134 | 136 |
| Takt (CLK0) | 140 | 142 |

IO-Platine: 15-poliger Stecker J7 "Camera 1" (IO S. 11).

**Steuerleitungen (IO-Platine, IO S. 11 und Sch. S. 17):**

| Funktion | Port 4-Lane ("Camera 0", Stecker J5002) | Modulpin / GPIO / Pegel |
|---|---|---|
| I2C | **I2C8_M2_CAM** (SCL/SDA) | U13A **35** (SCL, GPIO1_D6) / **36** (SDA, GPIO1_D7), **1,8 V**; Pull-ups R1921/R1922 2,2 kΩ nach VCC_1V8_S0 stehen als "NC/2.2K" im Schaltplan, ob bestückt ist offen **[nicht verifiziert]** |
| MCLK | "CAM0-CLK" ← GPIO1_B6_CAM2_CLK (R715 0 Ω) | **J1 Pin 10** (GPIO1_B6, MIPI_CAMERA1_CLK_M0), 1,8 V |
| Reset | MIPI_CAM2_RST_L | U13A **38** (GPIO1_B3), 1,8 V |
| PDN | MIPI_CAM2_PDN_L (R814 0 Ω) | U13A **47** (GPIO1_A7), 1,8 V |
| Versorgung | 3V3_CAM2 (VCC3V3_SYS über Ferrit 120 Ω) und 5V_CAM (VCC5V0_SYS über R316 0 Ω) | auf IO-Platine |

Zweiter Port (J7, "Camera 1"): **I2C7_M2** (U13A **80** SCL / **82** SDA, GPIO3_D2/D3, **3,3 V**, Pull-ups 2,2 kΩ nach VCC_3V3_S0 auf dem Modul, R95381/R95382, Sch. S. 17), GPIO1_B2_CAM1 (U13A **44**), GPIO1_A6_CAM1 (U13A **45**), beide 1,8 V.

Weitere Kamera-MCLK-Funktionen im XLSX: MIPI_CAMERA0_CLK_M0 J1 71 (GPIO4_B1), CAMERA2_CLK J1 12 (GPIO1_B7), CAMERA3_CLK U13A 35 (GPIO1_D6), CAMERA4_CLK U13A 36 (GPIO1_D7).

**Für den Kamerabus I2C:** Radxa meint I2C8_M2 (1,8 V) für den 4-Lane-Port und I2C7_M2 (3,3 V) für den 2-Lane-Port. Ein MAX96712 braucht keinen MCLK vom SoC (eigener Quarz) **[Wissen aus Datenblatt, nicht aus Radxa-Quellen]**. Die D-PHY-Datenraten des RK3588S sind in den Radxa-Unterlagen nicht angegeben **[nicht verifiziert]**.

### 3.2 PCIe (zwei 2.0-x1-Schnittstellen)

Das Modul bietet **zwei** PCIe-2.0-x1-Lanes (Sch. S. 3, 16), beide mit anderen Funktionen gemultiplext:

| | PCIe-Lane A ("PCIE20_0", Controller "PCIe20x1_2") | PCIe-Lane B ("PCIE20_2", Controller "PCIe20x1_1") |
|---|---|---|
| Stecker | U13-B | **J1** |
| Mux | SATA3 Port 0 (Sch. S. 16) | SATA3 Port 2 **und USB-3.0-Host 2** (Sch. S. 16) |
| REFCLK P/N | **U13B 110 / 112** | **J1 39 / 41** |
| TX P/N (SoC sendet) | **U13B 122 / 124** | **J1 51 / 53** |
| RX P/N (SoC empfängt) | **U13B 116 / 118** | **J1 57 / 59** |
| PERST# | **U13B 109** (GPIO3_D1, 3,3 V) | siehe unten |
| CLKREQ# | **U13B 102** (GPIO3_C7, 3,3 V) | siehe unten |
| WAKE# | **U13A 24** (GPIO3_D0, 3,3 V) | siehe unten |
| PWREN | Radxa: **WIFI_PWR_EN = J1 Pin 24** (GPIO1_D3, 1,8 V) schaltet auf der IO-Platine den 3,3-V-Wandler SY8089AAAC (EN, 10 kΩ/51 kΩ-Teiler, IO S. 7). Frei wählbar | beliebiger GPIO |
| Koppelkondensatoren | **TX: 100 nF in Reihe auf der Trägerplatine** (IO-Platine C90392/C90393, IO S. 7). **RX: keine** (direkt). **REFCLK direkt.** Auf dem Modul liegen keine Kondensatoren in diesen Leitungen (Sch. S. 4, 16: Netze laufen ohne Bauteil zum Stecker) | gleiches Prinzip, aber auf der IO-Platine nur für USB3-TX belegt (100 nF C2280/C2281, IO S. 13). **[für PCIe nicht verifiziert]** |

Hinweise Lane A: Die IO-Platine führt PCIE20_0 an den **M.2-E-Key**-Slot J2 (IO S. 7; Pins 37/39 TX, 43/45 RX, 49/51 REFCLK, 52 PERST#, 54 PEWAKE#, 53 CLKREQ#, Steuerleitungen mit 22 Ω in Reihe). Für M.2-M-Key-NVMe gilt dasselbe Prinzip (TX-Kondensatoren 100 nF, direkt RX/REFCLK). Die SATA-Alternative der Lane wird hier nicht genutzt. Das Mux (PCIe oder SATA) wird per Software gewählt **[nicht verifiziert]**.

Hinweise Lane B: Radxa nutzt PCIE20_2 auf der IO-Platine **nicht für PCIe**, sondern als USB-3.0-Host (USB30_2_SS*, IO S. 13). Es gibt daher **kein Radxa-Referenzbeispiel** für PERST#/CLKREQ#/WAKE# dieser Lane. Aus der XLSX (Func-Spalten, nicht von Radxa verdrahtet **[nicht verifiziert]**) sind die PCIE20X1_1-Steuersignale auf folgenden Pins wählbar:

| Signal | Möglichkeiten (XLSX) |
|---|---|
| PERST# | U13A **30** (GPIO4_A2, _M1, GPIO_VREF-Bank), U13A 47 (GPIO1_A7, _M2, 1,8 V) |
| CLKREQ# | U13A **100** (GPIO4_A0, _M1), U13A 97 (GPIO1_A0, _M2, 1,8 V), U13A 57 (GPIO0_B5, _M0, aber Debug-UART2-TX) |
| WAKE# | U13A **28** (GPIO4_A1, _M1), U13A 27 (GPIO1_A1, _M2, 1,8 V), U13A 51 (GPIO0_B6, _M0, aber Debug-UART2-RX) |

Der saubere Satz ist **_M1** (GPIO4_A0/A1/A2 = U13A 100/28/30, Bank VCCIO6 = GPIO_VREF → 3,3 V mit Pin 78 = 3,3 V). Dort liegen auf der IO-Platine SPI0_M1 (40-Pin-Header), also frei für uns. Referenztakt vom SoC an PCIE20_2_REFCLKP/N (J1 39/41), nur nötig wenn das Gerät ihn nicht selbst liefert.

Ob beide Lanes gleichzeitig als PCIe laufen (Lane B statt USB-3), hängt von Device Tree und PHY-Mux ab **[nicht verifiziert]**. Wird Lane B als PCIe genutzt, entfällt USB 3.0 Host 2; der Type-C-SuperSpeed-Pfad (TYPEC0_SS*, J1 9–31) bleibt unberührt.

### 3.3 I2S, I2C, UART, PWM, GPIO, USB

**I2S0 (3,3 V nicht verfügbar, 1,8 V, Bank VCCIO1)** – wie bei der IO-Platine mit dem Codec ES8316 (IO S. 8; Codec: AVDD 3,3 V, digital 1,8 V). Für ES8311 gleiche Pins verwenden (ES8311-Pegel **[aus Wissen, nicht belegt]**):

| Signal | Pin | GPIO |
|---|---|---|
| I2S0_MCLK | U13A **50** | GPIO1_C2 |
| I2S0_SCLK_TX | U13A **46** | GPIO1_C3 |
| I2S0_LRCK_TX | U13A **48** | GPIO1_C5 |
| I2S0_SDO0 (SoC → Codec) | U13A **34** | GPIO1_C7 |
| I2S0_SDI0 (Codec → SoC) | U13A **54** | GPIO1_D4 | (korrigiert 05.12.: laut XLSX Pin 54, nicht 56)
| I2C für Codec | I2C8_M2 (U13A 35/36, 1,8 V) wie auf der IO-Platine | |

3,3-V-Variante: I2S1_M0 auf VCCIO6, z. B. U13A 100 (MCLK_M0, GPIO4_A0), 28 (SCLK_TX_M0, GPIO4_A1), 30 (LRCK_TX_M0, GPIO4_A2) – nicht von Radxa genutzt. **[nicht verifiziert]**

**I2C-Busse:**

| Bus | Pins | Pegel / Pull-ups | Einsatz |
|---|---|---|---|
| I2C7_M2 | U13A **80** SCL / **82** SDA (GPIO3_D2/D3) | 3,3 V, 2,2 kΩ nach VCC_3V3_S0 auf dem Modul (Sch. S. 17) | Beschleunigungssensor (Radxa: 2-Lane-Kamera J7) |
| I2C8_M2_CAM | U13A **35** SCL / **36** SDA (GPIO1_D6/D7) | 1,8 V, Pull-ups "NC/2.2K" nach VCC_1V8_S0 (offen) | Kamera-4-Lane / Codec auf IO |
| I2C6_M3 | J1 **71** SCL / **69** SDA (GPIO4_B1/B0) | Bank GPIO_VREF; **Pull-ups auf dem Modul gegen VCC_3V3_S3** (R1914/R1915, Sch. S. 17) → nur mit GPIO_VREF = 3,3 V sinnvoll | RTC auf der IO-Platine; Deserialisierer-Bus möglich |
| I2C4_M3_WIFI | U13A 49 SCL / 25 SDA (GPIO1_A3/A2) | 1,8 V, 2,2 kΩ nach VCC_1V8_S0 (R1910/R1911) | E-Key-WLAN (IO S. 7) |

Empfehlung (Entwurf, nicht belegt): Beschleunigungssensor I2C7_M2, MAX96712 und Codec auf I2C8_M2 bzw. I2C6_M3.

**UART:**

| Funktion | Pins | Pegel |
|---|---|---|
| Debug UART2_M0 | TX U13A **55** (GPIO0_B5), RX U13A **51** (GPIO0_B6) | **3,3 V**; Baudrate nicht in den Radxa-Unterlagen (RK3588-Standard 1 500 000 **[nicht verifiziert]**) |
| GPS-UART (1,8 V) | UART7_M2: RX U13A **39** (GPIO1_B4), TX U13A **37** (GPIO1_B5); oder UART3_M0 TX J1 22 / RX J1 38 | 1,8 V |
| GPS-UART (3,3 V) | UART5_M1: TX J1 **8** (GPIO3_C4), RX U13A **95** (GPIO3_C5) | 3,3 V |
| 3,3 V, belegt | UART9_M2: RX J1 14 (GPIO3_D4), TX J1 18 (GPIO3_D5, kollidiert mit Lüfter-PWM) | |

**PWM (Lüfter):** Radxa: **PWM11_M3 = J1 Pin 18** (GPIO3_D5, 3,3 V) → R215 1 kΩ → N-FET Q15 AO3416, Lüfter aus VCC5V0_SYS mit Schottky D37 und 22 µF/100 nF (IO S. 14). Alternative: PWM4_M0 = U13A **89** (GPIO0_C5, 3,3 V; auf der IO-Platine R214 NC).

**GPIOs für Interrupts (frei, Beispiele; jeder GPIO kann IRQ):** 3,3 V: U13A 95 (GPIO3_C5), U13A 89 (GPIO0_C5), U13A 58 (GPIO0_D0), J1 93 (GPIO0_C2), J1 94 (GPIO0_D3). 1,8 V: GSENSOR_INT U13A **29** (GPIO1_A4), HP_INT U13A 20 (GPIO0_A0), RTC_INT_L J1 81 (GPIO0_B0), TP_INT_L U13A 37, TP_RST_L U13A 39. Vollständige Liste siehe Anhang A.

**USB 2.0:**

| Funktion | Pins | Beleg |
|---|---|---|
| OTG0 D− / D+ | U13B **103** (TYPEC0_OTG_DM) / **105** (TYPEC0_OTG_DP) | XLSX, IO S. 18 (2,2 Ω + Gleichtaktdrossel + ESD) |
| OTG0 ID | U13B **101** (TYPEC0_USB20_OTG_ID); auf dem Modul Dioden D1/D2 (M1N4148WS) in der Nähe von Pin 101/106 | Sch. S. 4 |
| OTG0 VBUS-Erkennung | **J1 Pin 97** (TYPEC0_OTG_VBUSDET); auf dem Modul R9243 4,7 kΩ nach VCCA_3V3_S0 (Sch. S. 12). Wie VBUS (5 V) angepasst werden muss, ist nicht belegt **[nicht verifiziert]** | XLSX, Sch. S. 12 |
| Host 0 D+ / D− | J1 **63 / 65** (USB20_HOST0_DP/DM) | XLSX; IO-Platine: über USB-Hub |
| Host 1 D+ / D− | J1 **45 / 47** (USB20_HOST1_DP/DM, gemeinsam mit USB3_HOST1 SS-Paar) | XLSX, IO S. 13 |
| Type-C SuperSpeed/DP | J1 3–31 (TYPEC0_SSRX/SSTX, SBU); CC-Controller FUSB302 mit CC_INT0_L J1 96 | XLSX, IO S. 18 |

Flashen: Maskrom-Pin (U13A 93) beim Einschalten gegen GND, dann USB-OTG0 an den Rechner (Radxa-Praxis; Details **[nicht verifiziert]**, Radxa-Doku nicht ausgewertet).

### 3.4 Masse-Pins

U13A (21 Pins): 1, 2, 7, 8, 13, 14, 22, 23, 32, 33, 42, 43, 52, 53, 59, 60, 65, 66, 71, 74, 98 sowie die Eckpads GND1–GND8. U13B (30 Pins): 107, 108, 113, 114, 119, 120, 125, 126, 131, 132, 137, 138, 144, 150, 155, 156, 161, 162, 167, 168, 173, 174, 179, 180, 185, 186, 191, 192, 197, 198 sowie GND-Pads. J1 (25 Pins): 1, 2, 7, 13, 19, 22, 25, 31, 32, 37, 42, 43, 48, 49, 55, 56, 61, 62, 67, 68, 72, 73, 76, 99, 100. (aus der XLSX gezählt.)

## 4. Pflichten laut Design Note (DN, 6 Seiten, Rev. 1.0, 2024-03-05)

Die Design Note ist kurz; sie enthält **keine** Angaben zu Strapping, Einschalt-Sequenz, Längenanpassung oder Impedanz. Enthalten sind:

1. **Versorgung** (DN S. 3): Rockchip empfiehlt 4 V für den RK806; bei 5 V Wirkungsgradverlust und Wandlerpfeifen. VCC_SYSIN (U13B-106 wörtlich so geschrieben, gemeint ist die Pin-106-Leitung 5V_HDMI): bei 5-V-Eingang offen lassen, bei weniger als 5 V muss die Trägerplatine dort 5 V liefern.
2. **HDMI** (DN S. 3–4): HDMI_TX0_HPD (U13B-153) direkt zum Stecker, weil auf dem Modul bereits heruntergeteilt wird (2 kΩ/1,8 kΩ, ESD-Diode, Sch. S. 4). HDMI-Koppelkondensatoren: auf dem Modul liegen 220 nF in Reihe (C90593…C90600); trägerseitig zusätzliche Kondensatoren nur so, dass die Gesamtkapazität 100–250 nF beträgt (220 nF empfohlen). Für uns ohne HDMI nicht relevant.
3. **microSD** (DN S. 4): SDMMC_DET_L (J1-74) muss per Default auf GND, wenn von microSD gebootet werden soll.
4. **GPIO** (DN S. 4): zwei Pegelarten 1,8 V und 3,3 V beachten; RTC_32K_SOC (J1-90) ist bereits belegt.

Aus den Schaltplänen ergeben sich zusätzliche Pflichten:

- GPIO_VREF (U13A 78) versorgen (Abschnitt 2.3).
- PCIe-TX-Koppelkondensatoren 100 nF auf der Trägerplatine (IO S. 7).
- Alle 3 Stecker haben je einen eigenen Satz Masse-Pins; alle verbinden.
- PCIe: differentielle Impedanz und Längenanpassung sind in den Radxa-Unterlagen **nicht** angegeben **[nicht verifiziert]**; die üblichen PCIe-Regeln (85/100 Ω) gelten.
- VCC_SYSIN: Ausgleichskondensatoren auf dem Modul (C658 22 µF, C659/C666 4,7 µF, C660 1 µF an den Eckpads, Sch. S. 4); Eingangskapazität der Trägerplatine **[nicht verifiziert]**.

## 5. Konflikte mit unserem Plan

1. **5-V-Eingang**: Das Modul will 3,6–5,2 V, optimal 4 V. Ein 5-V-Eingang ist möglich, aber mit Wandlerpfeifen und geringerem Wirkungsgrad. Empfohlen: 4-V-Wandler (3 A) auf der Trägerplatine, oder 5 V mit enger Toleranz (< 5,2 V). Pin U13B-106 bleibt dann offen.
2. **MIPI-CSI 4 Lanes**: passt. 4-Lane-D-PHY liegt auf U13B 115–141 (siehe 3.1), 2-Lane-Port zusätzlich. Pegel von Reset/PDN/I2C an der Kamera-Seite 1,8 V.
3. **2× PCIe ×1**: nur eine Lane (U13B) hat Standardsteuerpins verdrahtet; die zweite Lane liegt auf J1 und teilt sich mit USB 3.0/SATA, ohne Radxa-Referenz für PERST#/CLKREQ#/WAKE#. Kein Konflikt, aber **Software-Mux und Bank-Pegel (GPIO_VREF) prüfen**.
4. **Pegel**: Codec-I2S, Kamera-GPIOs und Camera-I2C (I2C8) sind **1,8 V**, PCIe-Steuerung, I2C7, UART2 und Lüfter-PWM **3,3 V**.
5. **GPIO_VREF** muss belegt sein (VCCIO6), sonst ist diese Bank tot.
6. Der DXF-Umriss (56 × 41 mm) weicht vom Datenblattmaß 55 × 40 mm ab.

## Anhang A: Vollständige Pin-Listen (XLSX V2.21)

Spalte "Netz" = Name auf der Modulseite (Spalte "Radxa CM5" der XLSX), "GPIO" = die GPIO-Funktion aus den Func-Spalten, "Pegel" = Spannungsdomäne nach Abschnitt 2.3. Pins ohne GPIO haben nur Spezialfunktionen oder sind NC. Abweichungen zur Schaltplanansicht: J1 Pin 90 (RTC_32K_SOC) ist in der XLSX NC, laut Design Note belegt.

### U13A (Low Speed, Pins 1-100)

| Pin | Netz | GPIO | Pegel |
|---|---|---|---|
| 1 | GND |  |  |
| 2 | GND |  |  |
| 3 | PHY1_MDI3+ |  |  |
| 4 | PHY1_MDI1+ |  |  |
| 5 | PHY1_MDI3- |  |  |
| 6 | PHY1_MDI1- |  |  |
| 7 | GND |  |  |
| 8 | GND |  |  |
| 9 | PHY1_MDI2- |  |  |
| 10 | PHY1_MDI0- |  |  |
| 11 | PHY1_MDI2+ |  |  |
| 12 | PHY1_MDI0+ |  |  |
| 13 | GND |  |  |
| 14 | GND |  |  |
| 15 | PHY1_LED2_Y |  |  |
| 16 | NC |  |  |
| 17 | PHY1_LED1_G |  |  |
| 18 | NC |  |  |
| 19 | PHY1_LED0_Y1 |  |  |
| 20 | HP_INT | GPIO0_A0 | 1,8 V (PMUIO1) |
| 21 | PWM15_M1 | GPIO4_B3 | GPIO_VREF (VCCIO6) |
| 22 | GND |  |  |
| 23 | GND |  |  |
| 24 | PCIE20X1_2_WAKEN_M0 | GPIO3_D0 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 25 | I2C4_SDA_M3_WIFI | GPIO1_A2 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 26 | NC |  |  |
| 27 | WIFI_REG_ON_E | GPIO1_A1 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 28 | SPIO_MOSI_M1 | GPIO4_A1 | GPIO_VREF (VCCIO6) |
| 29 | GSENSOR_INT | GPIO1_A4 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 30 | SPIO_CLK_M1 | GPIO4_A2 | GPIO_VREF (VCCIO6) |
| 31 | SPIO_CS0M1 | GPIO4_B2 | GPIO_VREF (VCCIO6) |
| 32 | GND |  |  |
| 33 | GND |  |  |
| 34 | I2S0_SDO0 | GPIO1_C7 | 1,8 V (VCCIO1) |
| 35 | I2C8_SCL_M2_CAM | GPIO1_D6 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 36 | I2C8_SDA_M2_CAM | GPIO1_D7 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 37 | TP_INT_L | GPIO1_B5 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 38 | MIPI_CAM2_RST_L | GPIO1_B3 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 39 | TP_RST_L | GPIO1_B4 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 40 | GPIO1_B1 | GPIO1_B1 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 41 | LCD_RESET_L | GPIO1_B0 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 42 | GND |  |  |
| 43 | GND |  |  |
| 44 | GPIO1_B2_CAM1 | GPIO1_B2 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 45 | GPIO1_A6_CAM1 | GPIO1_A6 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 46 | I2S0_SCLK_TX | GPIO1_C3 | 1,8 V (VCCIO1) |
| 47 | MIPI_CAM2_PDN_L | GPIO1_A7 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 48 | I2S0_LRCK_TX | GPIO1_C5 | 1,8 V (VCCIO1) |
| 49 | I2C4_SCL_M3_WIFI | GPIO1_A3 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 50 | I2S0_MCLK | GPIO1_C2 | 1,8 V (VCCIO1) |
| 51 | UART2_RX_M0 | GPIO0_B6 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 52 | GND |  |  |
| 53 | GND |  |  |
| 54 | I2S0_SDI0 | GPIO1_D4 | 1,8 V (VCCIO1) |
| 55 | UART2_TX_M0 | GPIO0_B5 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 56 | GPIO0_C7 | GPIO0_C7 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 57 | SDMMC_CLK | GPIO4_D5 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 58 | GPIO0_D0 | GPIO0_D0 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 59 | GND |  |  |
| 60 | GND |  |  |
| 61 | SDMMC_D3 | GPIO4_D3 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 62 | SDMMC_CMD | GPIO4_D4 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 63 | SDMMC_D0 | GPIO4_D0 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 64 | NC |  |  |
| 65 | GND |  |  |
| 66 | GND |  |  |
| 67 | SDMMC_D1 | GPIO4_D1 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 68 | NC |  |  |
| 69 | SDMMC_D2 | GPIO4_D2 | SD-Bank (VCCIO_FLASH/VCCIO_SD, nicht geprüft) |
| 70 | NC |  |  |
| 71 | GND |  |  |
| 72 | NC |  |  |
| 73 | VCCIO_FLASH |  |  |
| 74 | GND |  |  |
| 75 | SD_PWR_ON | GPIO3_C6 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 76 | NC |  |  |
| 77 | VCC_SYSIN |  |  |
| 78 | GPIO_VREF |  |  |
| 79 | VCC_SYSIN |  |  |
| 80 | I2C7_SCL_M2 | GPIO3_D2 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 81 | VCC_SYSIN |  |  |
| 82 | I2C7_SDA_M2 | GPIO3_D3 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 83 | VCC_SYSIN |  |  |
| 84 | VCC_3V3_S3 |  |  |
| 85 | VCC_SYSIN |  |  |
| 86 | VCC_3V3_S3 |  |  |
| 87 | VCC_SYSIN |  |  |
| 88 | VCC_1V8_S0 |  |  |
| 89 | PWM4_M0 | GPIO0_C5 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 90 | VCC_1V8_S0 |  |  |
| 91 | HOST_WAKE_BT_H | GPIO0_C6 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 92 | RESET_L |  |  |
| 93 | SARADC_VIN0_BOOT |  |  |
| 94 | NC |  |  |
| 95 | WIFI_LED | GPIO3_C5 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 96 | SARADC_VIN4 |  |  |
| 97 | USB_HOST_PWREN_H | GPIO1_A0 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 98 | GND |  |  |
| 99 | PWRON_L |  |  |
| 100 | SPIO_MISO_M1 | GPIO4_A0 | GPIO_VREF (VCCIO6) |

### U13B (High Speed, Pins 101-200)

| Pin | Netz | GPIO | Pegel |
|---|---|---|---|
| 101 | TYPEC0_USB20_OTG_ID |  |  |
| 102 | PCIE20X1_2_CLKREQN_M0 | GPIO3_C7 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 103 | TYPEC0_OTG_DM |  |  |
| 104 | NC |  |  |
| 105 | TYPEC0_OTG_DP |  |  |
| 106 | 5V_HDMI |  |  |
| 107 | GND |  |  |
| 108 | GND |  |  |
| 109 | PCIE20X1_2_PERSTN_M0 | GPIO3_D1 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 110 | PCIE20_0_REFCLKP |  |  |
| 111 | NC |  |  |
| 112 | PCIE20_0_REFCLKN |  |  |
| 113 | GND |  |  |
| 114 | GND |  |  |
| 115 | MIPI_DPHY0_RX_D0N |  |  |
| 116 | PCIE20_0_RXP |  |  |
| 117 | MIPI_DPHY0_RX_D0P |  |  |
| 118 | PCIE20_0_RXN |  |  |
| 119 | GND |  |  |
| 120 | GND |  |  |
| 121 | MIPI_DPHY0_RX_D1N |  |  |
| 122 | PCIE20_0_TXP |  |  |
| 123 | MIPI_DPHY0_RX_D1P |  |  |
| 124 | PCIE20_0_TXN |  |  |
| 125 | GND |  |  |
| 126 | GND |  |  |
| 127 | MIPI_DPHY0_RX_CLKN |  |  |
| 128 | MIPI_CSI0_RX_D0N |  |  |
| 129 | MIPI_DPHY0_RX_CLKP |  |  |
| 130 | MIPI_CSI0_RX_D0P |  |  |
| 131 | GND |  |  |
| 132 | GND |  |  |
| 133 | MIPI_DPHY0_RX_D2N |  |  |
| 134 | MIPI_CSI0_RX_D1N |  |  |
| 135 | MIPI_DPHY0_RX_D2P |  |  |
| 136 | MIPI_CSI0_RX_D1P |  |  |
| 137 | GND |  |  |
| 138 | GND |  |  |
| 139 | MIPI_DPHY0_RX_D3N |  |  |
| 140 | MIPI_CSI0_RX_CLK0N |  |  |
| 141 | MIPI_DPHY0_RX_D3P |  |  |
| 142 | MIPI_CSI0_RX_CLK0P |  |  |
| 143 | NC |  |  |
| 144 | GND |  |  |
| 145 | HDMI0_TX_SBDP |  |  |
| 146 | NC |  |  |
| 147 | HDMI0_TX_SBDN |  |  |
| 148 | NC |  |  |
| 149 | NC | GPIO4_B6 | GPIO_VREF (VCCIO6) |
| 150 | GND |  |  |
| 151 | HDMI_TX0_CEC_PORT | GPIO4_C1 | GPIO_VREF (VCCIO6) |
| 152 | NC |  |  |
| 153 | HDMI_TX0_HPD | GPIO1_A5 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 154 | NC |  |  |
| 155 | GND |  |  |
| 156 | GND |  |  |
| 157 | MIPI_DPHY0_TX_D0N |  |  |
| 158 | NC |  |  |
| 159 | MIPI_DPHY0_TX_D0P |  |  |
| 160 | NC |  |  |
| 161 | GND |  |  |
| 162 | GND |  |  |
| 163 | MIPI_DPHY0_TX_D1N |  |  |
| 164 | NC |  |  |
| 165 | MIPI_DPHY0_TX_D1P |  |  |
| 166 | NC |  |  |
| 167 | GND |  |  |
| 168 | GND |  |  |
| 169 | MIPI_DPHY0_TX_CLKN |  |  |
| 170 | HDMI0_TX2P |  |  |
| 171 | MIPI_DPHY0_TX_CLKP |  |  |
| 172 | HDMI0_TX2N |  |  |
| 173 | GND |  |  |
| 174 | GND |  |  |
| 175 | MIPI_DPHY1_TX_D0N |  |  |
| 176 | HDMI0_TX1P |  |  |
| 177 | MIPI_DPHY1_TX_D0P |  |  |
| 178 | HDMI0_TX1N |  |  |
| 179 | GND |  |  |
| 180 | GND |  |  |
| 181 | MIPI_DPHY1_TX_D1N |  |  |
| 182 | HDMI0_TX0P |  |  |
| 183 | MIPI_DPHY1_TX_D1P |  |  |
| 184 | HDMI0_TX0N |  |  |
| 185 | GND |  |  |
| 186 | GND |  |  |
| 187 | MIPI_DPHY1_TX_CLKN |  |  |
| 188 | HDMI0_TX3P |  |  |
| 189 | MIPI_DPHY1_TX_CLKP |  |  |
| 190 | HDMI0_TX3N |  |  |
| 191 | GND |  |  |
| 192 | GND |  |  |
| 193 | MIPI_DPHY1_TX_D2N |  |  |
| 194 | MIPI_DPHY1_TX_D3N |  |  |
| 195 | MIPI_DPHY1_TX_D2P |  |  |
| 196 | MIPI_DPHY1_TX_D3P |  |  |
| 197 | GND |  |  |
| 198 | GND |  |  |
| 199 | HDMI_TX0_SDA_5V | GPIO4_C0 | GPIO_VREF (VCCIO6) |
| 200 | HDMI_TX0_SCL_5V | GPIO4_B7 | GPIO_VREF (VCCIO6) |

### J1 (Pins 1-100)

| Pin | Netz | GPIO | Pegel |
|---|---|---|---|
| 1 | GND |  |  |
| 2 | GND |  |  |
| 3 | TYPEC0_SBU1 |  |  |
| 4 | GPIO3_C0 | GPIO3_C0 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 5 | TYPEC0_SBU2 |  |  |
| 6 | GPIO3_B7 | GPIO3_B7 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 7 | GND |  |  |
| 8 | TYPEC0_SBU1_DC | GPIO3_C4 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 9 | TYPEC0_SSRX1P |  |  |
| 10 | GPIO1_B6_CAM2_CLK | GPIO1_B6 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 11 | TYPEC0_SSRX1N |  |  |
| 12 | GPIO1_B7 | GPIO1_B7 | 1,8 V (VCCIO4, VCC_1V8_S3) |
| 13 | GND |  |  |
| 14 | TYPEC0_SBU2_DC | GPIO3_D4 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 15 | TYPEC0_SSTX1P |  |  |
| 16 | NC |  |  |
| 17 | TYPEC0_SSTX1N |  |  |
| 18 | PWM11_M3 | GPIO3_D5 | 3,3 V (VCCIO5, VCC_3V3_S0) |
| 19 | GND |  |  |
| 20 | GPIO1_C1 | GPIO1_C1 | 1,8 V (VCCIO1) |
| 21 | TYPEC0_SSRX2P |  |  |
| 22 | GND |  |  |
| 23 | TYPEC0_SSRX2N |  |  |
| 24 | WIFI_PWR_EN | GPIO1_D3 | 1,8 V (VCCIO1) |
| 25 | GND |  |  |
| 26 | SARADC_VIN1_KEY/RECOVERY |  |  |
| 27 | TYPEC0_SSTX2P |  |  |
| 28 | SARADC_VIN2_DC |  |  |
| 29 | TYPEC0_SSTX2N |  |  |
| 30 | SARADC_VIN3_HP_HOOK |  |  |
| 31 | GND |  |  |
| 32 | GND |  |  |
| 33 | NC |  |  |
| 34 | LCD_PWREN_H | GPIO4_A3 | GPIO_VREF (VCCIO6) |
| 35 | NC |  |  |
| 36 | HP_DET_L | GPIO1_C0 | 1,8 V (VCCIO1) |
| 37 | GND |  |  |
| 38 | GPIO4_A4 | GPIO4_A4 | GPIO_VREF (VCCIO6) |
| 39 | PCIE20_2_REFCLKP |  |  |
| 40 | GPIO4_A5 | GPIO4_A5 | GPIO_VREF (VCCIO6) |
| 41 | PCIE20_2_REFCLKN |  |  |
| 42 | GND |  |  |
| 43 | GND |  |  |
| 44 | GPIO1_D0 | GPIO1_D0 | 1,8 V (VCCIO1) |
| 45 | USB20_HOST1_DP |  |  |
| 46 | GPIO1_D1 | GPIO1_D1 | 1,8 V (VCCIO1) |
| 47 | USB20_HOST1_DM |  |  |
| 48 | GND |  |  |
| 49 | GND |  |  |
| 50 | NC |  |  |
| 51 | USB30_2_SSTXP |  |  |
| 52 | NC |  |  |
| 53 | USB30_2_SSTXN |  |  |
| 54 | NC |  |  |
| 55 | GND |  |  |
| 56 | GND |  |  |
| 57 | USB30_2_SSRXP |  |  |
| 58 | NC |  |  |
| 59 | USB30_2_SSRXN |  |  |
| 60 | NC |  |  |
| 61 | GND |  |  |
| 62 | GND |  |  |
| 63 | USB20_HOST0_DP |  |  |
| 64 | NC |  |  |
| 65 | USB20_HOST0_DM |  |  |
| 66 | NC |  |  |
| 67 | GND |  |  |
| 68 | GND |  |  |
| 69 | I2C6_SDA_M3 | GPIO4_B0 | GPIO_VREF (VCCIO6) |
| 70 | NC |  |  |
| 71 | I2C6_SCL_M3 | GPIO4_B1 | GPIO_VREF (VCCIO6) |
| 72 | GND |  |  |
| 73 | GND |  |  |
| 74 | SDMMC_DET_L | GPIO0_A4 | 1,8 V (PMUIO1) |
| 75 | GPIO1_C6_S | GPIO1_C6 | 1,8 V (VCCIO1) |
| 76 | GND |  |  |
| 77 | GPIO1_D5_S | GPIO1_D5 | 1,8 V (VCCIO1) |
| 78 | NC |  |  |
| 79 | GPIO1_C4_S | GPIO1_C4 | 1,8 V (VCCIO1) |
| 80 | NC |  |  |
| 81 | RTC_INT_L | GPIO0_B0 | 1,8 V (PMUIO1) |
| 82 | NC |  |  |
| 83 | GPIO1_D2 | GPIO1_D2 | 1,8 V (VCCIO1) |
| 84 | NC |  |  |
| 85 | BT_HOST_WAKE | GPIO4_B5 | GPIO_VREF (VCCIO6) |
| 86 | NC |  |  |
| 87 | GPIO4_A7 | GPIO4_A7 | GPIO_VREF (VCCIO6) |
| 88 | NC |  |  |
| 89 | GPIO4_A6 | GPIO4_A6 | GPIO_VREF (VCCIO6) |
| 90 | RTC_32K_SOC | GPIO0_B2 | 1,8 V (PMUIO1) |
| 91 | NC |  |  |
| 92 | VCC_3V3_S3 |  |  |
| 93 | GPIO0_C2 | GPIO0_C2 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 94 | GPIO0_D3 | GPIO0_D3 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 95 | TYPEC5V_PWREN_H | GPIO0_D5 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 96 | CC_INT0_L | GPIO0_C4 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 97 | TYPEC0_OTG_VBUSDET |  |  |
| 98 | BT_REG_ON_H | GPIO0_D4 | 3,3 V (PMUIO2, VCC_3V3_S3) |
| 99 | GND |  |  |
| 100 | GND |  |  |