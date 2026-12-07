# Dashcam mit 3 Kameras – Konzept (begonnen 05.12.2026, Stand 07.12.2026)

Entscheidungen, Rechnungen und offene Punkte. Die Schaltungen und Platinen dazu liegen unter `pcb/`
(Hauptplatine Entwurf 6, Innenraum-Kameraplatine Entwurf 1, Kameraplatine Front/Heck Entwurf 3).

## Entscheidungen des Nutzers

| Thema | Entscheidung |
|---|---|
| Kameras | 3 Stück: vorne, Innenraum, Heck – alle 4K (3840×2160) mit 30 fps |
| Sensor | Sony **IMX585** in allen drei Kameras (8 MP, 2,9 µm Pixel, Starvis 2, HDR) |
| Kameraverbindung | **USB-C als Stecker und Kabel**, aber kein USB: im Kabel läuft GMSL2 (siehe unten) |
| Innenraum | keine IR-Beleuchtung, normale Farbkamera |
| Hauptmodul | **Radxa CM5 (RK3588S)** auf eigener Trägerplatine |
| Speicher | **M.2-NVMe-SSD** (M-Key, 2230/2242) |
| Strom | **Festanschluss** an Dauerplus (Kl. 30) und Zündung (Kl. 15), **mit Parkmodus** |
| Zusätze | GPS, Beschleunigungssensor, WLAN/Bluetooth (CM5 mit Funkmodul), **Mikrofon** |
| Parkmodus | **Sparbetrieb dauerhaft**: CM5 läuft, Front + Heck mit wenigen Bildern/s, Innenraum aus; bei Erschütterung volle Aufnahme mit Vorlauf aus dem RAM. Ziel 3–4 W, Abschaltung bei einstellbarer Bordspannung (Standard 12,0 V) |
| Einbauort | **Hauptgerät versteckt** (Handschuhfach/unter Sitz), nur die Kameras sichtbar |
| Blickwinkel vorne | **ca. 120° horizontal** |
| Bedienung | **App (WLAN) + Ereignistaste + Status-LED**, kein Display (Stand 05.12.; geändert 07.12., nächste Zeile) |
| Bedienung (neu 07.12.) | **Touch-Bildschirm an der Innenraumkamera** (statt Tasten; Größe um 3,2–3,5″, Modul noch nicht gewählt) zur Bildkontrolle und Bedienung, dazu dimmbare Kontroll-LEDs. Bild und Bedienung laufen über **USB 2.0 in den freien D+/D−-Adern des USB-C-Kamerakabels** (kein USB4, kein zweites Kabel). Hauptplatine Entwurf 6: USB-Host 1 des CM5 an D+/D− der Buchse „Kamera 2“ (J12). **Geht nur, wenn die Innenraumkamera per USB-C-Kabel an „Kamera 2“ steckt – über Koax gibt es keinen Bildschirm.** Die neue, größere Kameraplatine für die Innenraumkamera (Bildschirm-Anschluss, Mikrocontroller mit USB) steht noch aus; Front und Heck behalten die kleine Platine. |
| Mikrofon | **eigenes Mikrofon mit Kabel (3,5-mm-Klinke)** am Hauptgerät |
| Fertigung | **1–2 Stück, JLCPCB mit Bestückung** |
| Kameras (neu 05.12., endgültig) | **gekauftes IMX585-Sensormodul (MIPI, z. B. Arducam/Khadas) + eigene kleine GMSL2-Adapterplatine (MAX96717, STP 6 Gbit/s) mit USB-C**. Rohbild RAW10 → ISP im RK3588S. **Bildabstimmung (rkaiq-IQ-JSON) machen wir selbst.** (Fertige GMSL2-Kameras mit ISP verworfen: brauchen ~4 Gbit/s und Koax, passt nicht zu USB-C.) |
| Kabel (neu 05.12.) | **USB-C überall, erst testen** (Testaufbau mit 5-m-Kabel vor dem Layout) |
| Testweg (neu 05.12.) | **direkt Hauptplatine**, kein separater Testaufbau (Risiko bewusst getragen) |
| WLAN/BT (neu 05.12.) | **M.2-E-Key-Steckplatz** an der zweiten PCIe-2.0-Leitung, Antennen per Kabel nach außen |
| Deserialisierer (geändert 05.12. spät) | **MAX96724** (C27243025, 29,75 USD): öffentliches Datenblatt, Modus „Legacy (MAX96712)“; MAX96712-Datenblatt gibt es nur unter NDA. Rockchip-Treiber maxim4c muss angepasst werden |
| Serialisierer (geändert 05.12. spät) | **MAX96717** (ohne F, C7528388, 3,86 USD): 6 Gbit/s über STP → 4K30 RAW10/12 passt; 3 Gbit/s als Rückfall umschaltbar |
| Kühlung (neu 05.12.) | **Kühlkörper + 4-Pin-Lüfter (PWM + Drehzahl)**, CM5 bleibt |

## Aufbau

```
 Frontkamera ─┐  USB-C-Kabel (GMSL2 + 5 V)
 Innenraum   ─┼──────────────► MAX96724 (4-fach-Deserialisierer) ──MIPI-CSI──► Radxa CM5 (RK3588S)
 Heckkamera  ─┘                                                                 │  ISP + H.265-Encoder
                                                                                ├─ PCIe 2.0 ×1 ─► M.2 NVMe
 Kl.30/Kl.15 ─► Schutz (Load Dump) ─► 5-V-Wandler ─► CM5, Kameras              ├─ UART ─► GPS
                 │                    Superkondensator (Nachlauf)               ├─ PDM/I2S ─► MEMS-Mikrofon
                 └─► Wachhalter-µC (immer an) ◄── Beschleunigungssensor (INT)   └─ WLAN/BT (auf CM5)
```

### Kameraplatine (3× gleich)
- Gekauftes IMX585-Sensormodul (Sensor + Objektivhalter) per FPC an unsere Adapterplatine:
  Serialisierer **MAX96717** (6 Gbit/s, Pixel-Modus) + Spannungsregler + USB-C-Buchse.
- Schaltplan-Generator: `pcb/kamera/` (22-pol. FPC in Raspberry-Pi-Belegung, 4 Lanes; Kennung per Lötbrücke
  JP1 Front / JP2 Innenraum / JP3 Heck; Taster + LED über JST-SH, nur bei der Innenraumkamera angeschlossen).
- Keine fertige IQ-Datei für IMX585 (auch nicht für IMX678) → Grundabstimmung aus vorhandener Datei ableiten
  (wie Community-Port iN1PE/imx585-zero3w), dann nachts gezielt nachstimmen.
- Rohbild (RAW10/12) geht unverarbeitet zur Hauptplatine; Bildverarbeitung (ISP) im RK3588S.
  Vorteil: gleiche Bildabstimmung für alle drei Kameras, volle Kontrolle über Belichtung/HDR.

### Belegung der USB-C-Buchse (eigene Belegung, kein USB!)
- 1 SuperSpeed-Paar (TX1±) → GMSL2 im STP-Betrieb (geschirmtes Paar), inkl. Rückkanal für I2C.
- VBUS → 5 V für die Kamera (ca. 1–1,5 W je Kamera).
- SBU1 → Kennwiderstand der Kamera. **Die Hauptplatine schaltet VBUS erst frei, wenn dieser Widerstand erkannt wird.**
  So bekommt ein versehentlich eingestecktes Handy/Ladegerät weder Strom noch Signal.
- D+/D− (nur Buchse „Kamera 2“ = Innenraum, ab Hauptplatine Entwurf 6): **echtes USB 2.0** vom CM5 (USB-Host 1) für
  den Touch-Bildschirm an der Innenraumkamera. An „Kamera 1“ und „Kamera 3“ bleiben D+/D− offen. Ein an „Kamera 2“
  gestecktes Handy sähe die USB-Datenleitungen, bekommt aber ohne Kennwiderstand weiter keine 5 V.
  VBUS-Schalter an „Kamera 2“: TPS2065C (1 A) statt TPS2051C (0,5 A), weil Kamera und Bildschirm zusammen mehr ziehen.
- GMSL-Leitungen sind kondensatorgekoppelt → Gleichspannung von fremden Geräten schadet nicht.
- **Nötig: vollwertiges USB-C-3.x-Kabel.** Reine USB-2.0-Ladekabel haben keine SuperSpeed-Adern → Kamera geht dann nicht
  (kein Schaden). Gehäuse/Buchse beschriften.

### Folgen aus dem versteckten Einbau
- Alle drei Kabel sind lang (vorne/innen ca. 1,5–2 m, Heck 3–5 m) → GMSL2 für alle drei war die richtige Wahl.
- **GPS- und WLAN-Antenne extern** (u.FL/SMA, aktive GPS-Antenne an der Scheibe), weil Handschuhfach/Sitz abschirmen.
- **Taste, LED und Mikrofon gehören nicht ans Hauptgerät**, sondern ans Innenraum-Kameragehäuse am Spiegel:
  - Taste + LED über die GPIO-Weiterleitung von GMSL2 (MAX96717 ↔ MAX96724) – keine extra Adern.
- Wärme deutlich entspannter als hinter der Scheibe; Metallgehäuse als Kühlkörper bleibt sinnvoll.

## Rechnungen

**Datenrate Sensor → Hauptplatine**
- 4K30 RAW12: 3840 × 2160 × 30 × 12 bit ≈ **3,0 Gbit/s** je Kamera (RAW10: 2,5 Gbit/s).
- GMSL2 liefert 6 Gbit/s vorwärts → passt.
- Drei Kameras zusammen 7,5–9 Gbit/s; ein 4-Lane-CSI-Ausgang am RK3588S schafft 4 × 2,5 = 10 Gbit/s
  → RAW10 bevorzugen oder zwei CSI-Ausgänge des MAX96724 nutzen.

**Kodieren**
- RK3588S-Encoder: bis 8K30 H.265 = Leistung für 4 × 4K30 → 3 × 4K30 passt.

**Speicher**
- 3 × H.265 4K30 mit je ca. 25 Mbit/s = 75 Mbit/s ≈ **34 GB pro Stunde**.
- 512 GB ≈ 15 h Ringspeicher; 1 TB ≈ 30 h.
- Schreiblast bei 2 h Fahrt/Tag ≈ 25 TB/Jahr → SSD mit ≥ 300 TBW reicht über 10 Jahre.
- PCIe 2.0 ×1 (5 Gbit/s) am RK3588S ist dafür weit mehr als genug.

**Kennzeichen vorne bei 120°**
- 3840 px / 120° ≈ 32 px pro Grad (Bildmitte, ohne Verzeichnung gerechnet).
- Kennzeichen 52 cm breit: in 10 m ≈ 3° ≈ **95 px**, in 20 m ≈ **48 px** breit.
- Erfahrungswert: ab ca. 80–100 px sicher lesbar, darunter nur bei gutem Licht und ohne Unschärfe.

**Parkmodus**
- 3,5 W aus 12 V ≈ 0,3 A. Nutzbar bis 12,0 V bei 60-Ah-Batterie etwa 10–15 Ah → **ca. 1,5–2 Tage**.

**Nachlauf nach Stromausfall (Superkondensator)**
- Umgesetzt (05.12.2026): **eine** Zelle 25 F / 2,7 V (Ø 16 mm) am MAX38888 (Laden + Hochsetzen auf 5V_SYS).
  Der MAX38888 liefert aus der Zelle höchstens ca. 3 W; mehr Kapazität verlängert die Zeit, hebt aber diese Grenze nicht.
  Haltezeiten: `simulation/ERGEBNISSE.md` Abschnitt 2.3. (Ursprünglicher Plan: 2 × 5 F in Reihe, ca. 5 s bei 5 W.)
  Superkondensator statt Akku, weil im Sommer hinter der Scheibe 80 °C und mehr erreicht werden.

## Weitere Baugruppen (Vorschläge, noch nicht entschieden)
- **Eingangsschutz 12 V** (Entwurf 4): LTC4368-1 mit zwei 150-V-FETs trennt bei Load Dump über 40 V (bis 101 V, ISO 16750-2 Prüfung A) und bei Verpolung; davor zwei TVS gegeneinander (positiv ab 111 V, negativ ab 22 V) für ISO-7637-2-Impulse, dahinter 2 × 22 µF Hybrid-Kondensator; Weitbereichs-Abwärtswandler LT8645S auf 5 V / 8 A.
- **Wachhalter-µC** (z. B. RP2040 oder kleiner STM32): misst Bordspannung (Tiefentladeschutz, Schwelle einstellbar),
  wertet Zündung aus, schaltet CM5 ein/aus, wird vom Beschleunigungssensor geweckt.
- **Beschleunigungssensor**: LIS2DH12 o. ä. (Interrupt an µC und CM5).
- **GPS**: u-blox MAX-M10S mit u.FL für aktive Antenne; liefert auch die Uhrzeit.
- **Mikrofon** (Entscheidung): **eigenes kleines Mikrofon mit Kabel und 3,5-mm-Klinke**, frei platzierbar. Auf der Hauptplatine
  Klinkenbuchse mit Speisespannung für Elektret-Mikrofon (Plug-in-Power) und Audio-Codec an I2S (z. B. ES8311 – der RK3588S
  hat keinen eingebauten Analog-Codec). Ton per Taste/App abschaltbar.
  Hinweis: Gespräche von Mitfahrern ohne deren Wissen aufzunehmen ist strafbar (§ 201 StGB) → Standard „aus“ oder deutlicher Hinweis.
- **Wiederverwendung** aus einem früheren Projekt: M.2-Teil, eFuse, Generator-Werkzeuge (KiCad per Python).

## Recherche-Ergebnisse (05.12.2026)
- Software/ISP: `recherche/software_isp.md`. Kurz:
  - VPU-Encoder 3×4K30 **grün**.
  - ISP-Durchsatz rechnerisch ok, aber 3×8 MP30 nicht belegt (**gelb**).
  - IMX585-Treiber nur Community-Port für RK3566 (**gelb**).
  - **IQ-Datei für IMX585 gibt es nicht (rot für Nachtqualität)**.
  - Rockchip-BSP kennt MAX96712/96722, nicht MAX96724 → **MAX96712 statt MAX96724 erwägen**.
- Hardware/Teile: `recherche/hardware_teile.md`. Kurz:
  - CM5: 1× 4-Lane- + 1× 2-Lane-CSI, nur PCIe 2.0 ×1, Stecker 3× DF40C-100DP-0.4V, **nur 0–50 °C**,
    **kein WLAN auf dem Modul** → zusätzlich M.2-E-Key-WLAN-Karte nötig (Antennen extern).
  - MAX96724 öffentlich dokumentiert, ca. 25 USD, bei LCSC/JLC; **MAX96717F nur 3 Gbps** (STP bis 11 m),
    MAX96717R nur Koax. Varianten für STP mit 6 Gbps noch prüfen.
  - **GMSL2 über USB-C: rot ab 3 m** (passive 5-m-USB-C-3.x-Kabel gibt es praktisch nicht, Steckerdrehung vertauscht Paare)
    → Heckkabel muss überdacht werden (z. B. HSD/FAKRA-STP).
  - **IMX585 als Einzelchip kaum beschaffbar**, Module 110–440 USD; fertiges GMSL2-Modul Leopard LI-IMX585-GM2B-110H.
  - Objektiv 120°/f1.4–1.8 für 1/1.2″ nicht gefunden (nächstes: Commonlands CIL505, 136°, f/2.2).
  - Industrie-NVMe: WD IX SN530 2230 (−40…85 °C) u. a. – grün.

## Befunde zur CM5-Anschlussbelegung (`recherche/radxa-cm5-schnittstelle.md`, `recherche/radxa_cm5_pins.json`)
- **Versorgung 3,6–5,2 V** (VCC_SYSIN, U13A 77–87), ca. 2 A typ. → unser 5-V-Netz eng halten (5,0 V ±2 %, max. 5,2 V).
- **4-Lane-CSI** passt direkt zum MAX96712 (Takt U13B 127/129, D0–D3). Kamera-I2C = I2C8_M2 mit **1,8 V**.
- **Gemischte Pegel:** I2S0, Kamera-Steuerung, I2C8 = 1,8 V; PCIe-Steuerung, I2C7, UART2, Lüfter-PWM (PWM11_M3, J1-18) = 3,3 V.
  GPIO_VREF (U13A 78) muss beschaltet werden.
- **PCIe:** Lane A (U13B, bei Radxa = WLAN) ist erprobt → **NVMe auf Lane A**.
  Lane B (J1) teilt sich die Leitung mit USB 3/SATA und ist als PCIe nicht belegt → **WLAN-Steckplatz an Lane B, zusätzlich
  USB 2.0 an den E-Key führen**, damit notfalls eine USB-WLAN-Karte geht.
- TX-Koppelkondensatoren 100 nF auf die Trägerplatine. Maskrom U13A 93, Reset U13A 92, PWRON U13A 99, Debug-UART2 U13A 55/51.
- Kein RTC-Batterieanschluss am Modul → Uhrzeit vom GPS bzw. vom Wachhalter-µC.

## Absicherung, weil ohne Testaufbau gebaut wird (Vorschlag)
- **Kabelwahl je Kamera: USB-C oder Koax, nur durch Umstecken (Entscheidung 06.12.2026 abends, ersetzt den Plan „R14
  auslöten + Adapter“).** Nutzerwunsch: später nur das Kabel wählen, nichts löten; die Hauptplatine darf dafür größer werden.
  Jede Kamera hat auf **beiden** Platinen fest eine USB-C-Buchse **und** eine FAKRA-Buchse (Kinghelm KH-FAKRA-Z-CB, Codierung Z):
  - **Kameraplatine Front/Heck Entwurf 3 (07.12.2026):** 54 × 38 mm; ESD-Dioden (0,4 pF) an TX1 und hinter dem Koax-Koppel-C, rote Kontroll-LED in zwei Helligkeitsstufen über die Open-Drain-Pins MFP5/MFP6 des MAX96717, Lüfteranschluss als unbestückte Option (nur mit USB-C-Kabel). Einzelheiten `pcb/kamera/LIESMICH.md`. Die Umschaltung unten gilt unverändert.
  - **Kameraplatine (Entwurf 2):** Liegen 5 V an der USB-C-Buchse, stellt Q1 den Umschalter U5 (HD3SS3212) auf USB-C und Q2 schaltet
    R14 zu (CFG1 = STP 6 Gbit/s). Ohne USB-C-Speisung steht U5 auf Koax und CFG1 liegt nur über R13 (= Koax 6 Gbit/s, Pixel).
    Versorgung dann über das Koaxkabel (PoC 12 V: 560 nH + 22 µH ∥ 5,1 kΩ, Diode M7 nach VIN_KAM; der USB-C-Zweig läuft über den
    P-FET AO3401A, der sperrt, sobald Koaxspeisung anliegt).
  - **Hauptplatine (Entwurf 5, 116 × 120 mm statt 116 × 94 mm):** Je Kamera ein zweiter Umschalter U27–U29 (HD3SS3212) zwischen
    dem USB-C-Zweig (hinter Umschalter 1, der die Steckerlage wählt) und der Koaxbuchse J14–J16 (Koppel-C 100 nF/50 V, Minus-Seite
    100 nF + 49,9 Ω nach GND). `CAMk_KOAX_EIN` vom CM5 schaltet Umschalter 2 und die Koaxspeisung (eFuse TPS25961 je Kamera,
    Grenze 0,34 A, aus `POC_12V` = 12,3 V) gleichzeitig.
  - **Koaxspeisung aus 5V_SYS (Entwurf 5b, 07.12.2026):** `POC_12V` kommt aus einem Aufwärtswandler TPS61175 (1,17 MHz,
    Drossel 10 µH, Diode B340A-13-F) hinter der Sicherung F1 (4 A) an 5V_SYS. Grund: Mit dem bisherigen Abwärtswandler TPS54360B aus
    VIN_SCHUTZ gingen die Koaxkameras schon unter 7,3 V (1,5 W) bzw. 8,0 V (2 W) Bordnetz aus – beim Anlassen und bei Start-Stopp
    hätte das Koaxbild Lücken gehabt, das USB-C-Bild nicht (Simulation `simulation/koax/`). Jetzt hängen beide Kabelarten an
    5V_SYS (LT8645S + Superkondensator) und überstehen dieselben Einbrüche. Preis: 5V_SYS trägt im Koax-Fall etwa 0,3 A mehr
    (Spitze 8,4–8,6 A statt 8,1–8,3 A, Nennstrom LT8645S 8 A, Strombegrenzung darüber – siehe `simulation/ERGEBNISSE.md` Abschnitt 5).
  - **Firmware:** Kennung an SBU erkannt → USB-C (KOAX_EIN low, TPS2051C ein); keine Kennung → KOAX_EIN high und den Link per
    Register auf Koax stellen (CXTP), Errata 5 des MAX96717 beachten. Stecken beide Kabel, gewinnt USB-C.
  - **Umstecken nur bei ausgeschaltetem Gerät** – Stecken unter Spannung ist nicht abgesichert (Überschwingen an VBUS, 12 V am Koax).
  - **Preis der Lösung (ehrlich):** Im USB-C-Weg liegen jetzt drei Umschalter hintereinander (Kamera U5, Hauptplatine Umschalter 1
    und 2), im Koax-Weg zwei. Je Umschalter ca. 1 dB bei 3 GHz (TI: −0,8 dB bei 2,5 GHz, −1,4 dB bei 4 GHz) → vom Verlustbudget
    −21 dB bei 3 GHz bleiben für Kabel, Stecker und Leiterbahnen ca. 18 dB (USB-C) bzw. 19 dB (Koax). Stichleitungen entstehen
    nicht: der Umschalter trennt den unbenutzten Zweig ab (CON 0,6 pF). Koax ist für das lange Heckkabel der robustere Weg.
- Testpunkte und Pegel für Link-Lock/Fehlerzähler (Register per I2C auslesbar) einplanen.
- Bildrate per Software umstellbar (30/25 fps), falls die 3-Gbit/s-Verbindung zu knapp ist.

## Risiken – zuerst klären, bevor die Platine entsteht
1. **IMX585 auf RK3588S**: Treiber und vor allem **ISP-Abstimmung (rkaiq-IQ-Datei)**. Ohne gute Abstimmung wird das Nachtbild
   schlecht, egal wie gut der Sensor ist. Prüfen, ob es fertige IQ-Dateien gibt, sonst mit dem Rockchip-Tuner kalibrieren.
2. **ISP-Durchsatz** des RK3588S für 3 × 8 MP × 30 fps gleichzeitig (Mehrkamera-Betrieb des ISP) – in der Doku nachweisen.
3. **CSI-Anschlüsse am CM5**: welche MIPI-CSI-Lanes am Modulstecker herausgeführt sind.
4. **GMSL2 über 5 m USB-C-Kabel** zum Heck: liegt außerhalb jeder Norm – früh mit Musterkabel testen (Augendiagramm/Link-Lock).
5. **Wärme**: CM5 (kommerzieller Temperaturbereich) + SSD im Auto. Kühlkörper/Metallgehäuse, SSD mit Industrie-Temperaturbereich.
6. **Kennzeichen nachts**: Belichtungszeit kurz halten (Bewegungsunschärfe), HDR nutzen, lichtstarkes Objektiv
   (f/1,4–1,8, Bildkreis ≥ 1/1,2″). Blickwinkel vorne ist ein Kompromiss: je breiter, desto weniger Pixel pro Kennzeichen.
7. **ESD an den Außenanschlüssen** (07.12.2026, kicad-happy): **Hauptplatine seit Entwurf 6 geschützt** (Nutzerauftrag
   07.12.2026): je Kamerabuchse ein TPD4E05U06 (0,5 pF) auf den vier GMSL-Leitungen und einer am Koax, jeweils hinter
   den Koppelkondensatoren direkt an den Umschaltern; USBLC6-2 an der Mikrofonbuchse und an D+/D− von „Kamera 2“;
   SMF5.0A an VBUS der Service-Buchse. Preis: je Diode ca. 0,24 dB Dämpfung bei 3 GHz (`simulation/ERGEBNISSE.md`
   Abschnitt 7). **Die Kameraplatinen haben an den GMSL-Leitungen weiter keine ESD-Dioden** (offen, kommt mit der
   neuen Kameraplatine). Die Regel „Kabel nur ausgeschaltet stecken“ bleibt (Stecken unter Spannung ist nicht abgesichert).

## Offene Fragen
- Budget; Lagenzahl: umgesetzt sind 4 Lagen JLC04161H-7628 für beide Platinen (Hauptplatine mit geteilter L3, siehe UEBERGABE.md, 05.12.2026); 6 Lagen wären nur nötig, wenn sich die geteilte L3 als Problem erweist.
- Nächster Schritt (Nutzerentscheidung): Risiken recherchieren → Ergebnisse in `recherche/`.

## Nachtrag 07.12.2026: Innenraum-Kameraplatine mit Touch-Bildschirm (`pcb/kamera_innen`)
Die Innenraumkamera bekommt eine eigene, größere Platine (86 × 38 mm) mit ESP32-S3 als USB-Gerät am CM5 (USB 2.0 über die
freien Adern des USB-C-Kamerakabels), universellem Display-Anschluss (SPI + Touch-I2C, Kennwiderstand), drei dimmbaren
LEDs, Helligkeits- und Temperaturfühler und Lüfteranschluss. Das Bedienteil arbeitet nur am USB-C-Kabel, nicht über Koax.
Einzelheiten: `pcb/kamera_innen/LIESMICH.md`.
