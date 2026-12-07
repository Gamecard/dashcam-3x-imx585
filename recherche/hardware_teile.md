# Dashcam: Hardware-Recherche (Stand 05.12.2026)

Legende: **[V]** = in Quelle gelesen/verifiziert, **[A]** = Annahme/Schlussfolgerung, **[?]** = nicht klärbar.
Ampel: grün = unkritisch, gelb = lösbar mit Aufwand/Prüfung, rot = Showstopper-Risiko.
Hinweis: analog.com war aus der Recherche-Umgebung nicht abrufbar. Datenblatt-Werte stammen aus Spiegeln (LCSC, Farnell) und Suchauszügen.

## 1. Radxa CM5

**Befund**
- SoC RK3588S2 (CM5) bzw. RK3582 (CM5 Lite, ohne GPU). SKUs RM120-D4E32R26 bis D32E256R26 (4–32 GB RAM, 32–256 GB eMMC). Verfügbarkeit zugesichert bis 09/2032. [V]
- Kamera-RX laut Produktbrief: 1x 2-Lane D-PHY CSI und 1x 4-Lane D/C-PHY CSI. [V]
- Laut IO-Board-Schaltplan v2.2 liegt CAM0 auf `MIPI_CSI0_RX_D0/D1 + CLK` (2 Lane) und CAM1 auf `MIPI_DPHY0_RX_D0..D3 + CLK` (4 Lane). Beide sind an Connector 2 des B2B-Steckers geführt. [V]
- Das 4-Lane-Port eignet sich für den MAX96724-Ausgang (4 Lane, 3 Kameras per Virtual Channel). [A]
- PCIe: nur 2x PCIe 2.0 x1, einer davon mit USB3 und SATA geteilt, der andere mit SATA. Kein PCIe 3.0 x2/x4 am CM5. [V] Ein NVMe-SSD läuft also mit PCIe 2.0 x1 (ca. 400 MB/s real, [A]). Das genügt für Dashcam-Schreiben. Auf dem IO-Board hängt PCIE20_0 am M.2-E-Key (WLAN). [V]
- B2B: 3x 100-Pin, im CM5-V2.21-Schaltplan als `DF40C-100DP-0.4V` beschriftet (Hirose DF40, 0,4 mm). [V] Gegenstück auf dem Carrier wäre DF40C-100DS-0.4V in passender Bauhöhe (Variante 1,5/2,0/3,0/4,0 mm). [A, gegen Radxa-Pinout/Datenblatt prüfen]
- Referenzdesigns: Schaltplan CM5 V2.21, IO-Board V2.2 (PDF), Pinout-XLSX, 3D-STP, DXF; IO-Board-Projektdateien (OrCAD/PADS/Altium) auf GitHub. [V]
- Versorgung: Das IO-Board nimmt 5 V oder 12 V am DC-Eingang. [V] Das Modul wird über `VCC_SYSIN` gespeist (5-V-Schiene, Pin 106 `5V_HDMI` nur bei HDMI). Strombedarf: keine belastbare Radxa-Angabe gefunden. Eine flux.ai-Quelle nennt 0,4 A Leerlauf, 0,9 A typisch, 2,5 A Auslegung, aber das ist unbestätigt und möglicherweise für das Raspberry-Pi-CM5. [?]
- Betriebstemperatur: Radxa-Forum, Radxa bestätigt nur 0 bis 50 °C. Der SoC ist laut Forum für -20 bis 85 °C spezifiziert. Das Modul ist nicht für Fahrzeugtemperaturen qualifiziert. [V]
- Varianten mit WLAN/BT und Antennenbuchse: keine CM5-SKU gefunden. WLAN geht nur über M.2-E-Key-Karte (Radxa Wireless A8, RTL8852BE, 0 bis 70 °C) auf dem Carrier. [V]

**Quellen**
- https://dl.radxa.com/cm5/radxa_cm5_product_brief_Revision_1.3.pdf
- https://dl.radxa.com/cm5/v2200/radxa_cm5_io_v2200_schematic.pdf
- https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_schematic.pdf
- https://docs.radxa.com/en/som/cm/cm5/download
- https://github.com/radxa/radxa-cm-projects/tree/main/cm5/radxa-cm5-io-board
- https://dl.radxa.com/cm5/radxa_cm5_carrier_board_design_note.pdf (Design-Note, nicht gelesen)
- https://forum.radxa.com/t/radxa-cm5-enviromental-temperature/22668
- https://forum.radxa.com/t/cm5-carrier-clarification/27602
- https://dl.radxa.com/accessories/wireless-module/a8/radxa_wireless_module_a8_product_brief.pdf

**Bewertung: gelb.** Unterlagen für den Carrier-Bau sind gut. Kritisch sind der Temperaturbereich (0 bis 50 °C, im Auto-Innenraum im Sommer überschritten) und PCIe nur 2.0 x1.

**Offen:** Design-Note und Pinout-XLSX lesen (Stromaufnahme, Power-Sequencing, exakte DF40-Gegenstecker-Bauhöhe). Thermik/Kühlkonzept. Prüfen, ob die 4-Lane-Camera-RX in Radxa-Linux (Kernel, MAX96724-Treiber) lauffähig ist.

## 2. MAX96724 und MAX96717

**Befund MAX96724 (Deserializer)**
- Quad-GMSL2/1-zu-CSI-2, 1/2/4 MIPI-Ausgänge (D-PHY oder C-PHY), Produktseite nennt 2x4 oder 4x2 Lane CSI-2 v1.3. D-PHY v1.2 bis 2,5 Gbps/Lane. [V, Suchauszug der ADI-Seite]
- GMSL2-Eingang 3 oder 6 Gbps vorwärts, 187,5 Mbps rückwärts, über 50-Ω-Koax oder 100-Ω-STP. [V]
- Varianten: MAX96724, F (ASIL-B), R. Status "Recommended for new designs". Datenblatt Rev 5 (12/25) öffentlich. [V]
- Öffentlich sind auch User Guide (MAX96724F/R) und Errata. Der Errata nennt Registerschreibzugriffe für robusten 6-Gbps-Betrieb. Das ADI-Forum meldet widersprüchliche Registerangaben im öffentlichen User Guide bei Extended Virtual Channels. Das GMSL2 Channel Specification gibt es nur auf Anfrage ("Contact the factory"). [V]
- Ob ein Mainline-Linux-Treiber existiert: nicht gefunden [?]. ADI pflegt einen eigenen GMSL-Treibersatz, nicht belegt.

**Befund MAX96717-Familie (Serializer), WICHTIG bei der Variantenwahl**
- MAX96717 (Basis): 4-Lane D-PHY-Eingang, 6 Gbps GMSL2. Ausgang 3 oder 6 Gbps. [V, Suchauszug]
- MAX96717F: 3 Gbps fest, 4 Lane D-PHY bis 2,5 Gbps, 16 Virtual Channels, Koax oder STP, -40 bis +105 °C, 5x5 mm TQFN. Typ. 1,8 dB/m (STP AWG26, 3 GHz, Raumtemp), max. 2,2 dB/m (gealtert, 105 °C). Max. Kabellänge bei 105 °C: 11 m (STP, 3 Gbps). [V, Datenblatt Rev 3 gelesen]
- MAX96717R: nur Koax, 3 Gbps, D-PHY nur 600 Mbps/Lane, 4 Virtual Channels. **Nicht verwenden**: weder STP noch ausreichende Lane-Rate für IMX585. [V]
- Für die Basisvariante: 6 Gbps, STP 8 m bei 105 °C (3,2-mm-Koax 15 m, 2,7-mm-Koax 9 m), Kanal max. 21 dB bei 3 GHz. Spaltenzuordnung aus dem Suchauszug abgeleitet. [A]
- STP-Anschluss: Leitungspaar an LMN0/LMN1 mit externen Widerständen 42,2 kΩ/48,7 kΩ (Line-Fault), remote 49,9 kΩ nach GND. [V, MAX96717F]
- GPIO-Tunnelung: GPIO über Link (Forward/Reverse), 2x I2C/UART-Pass-Through, SPI-Tunnel, ADC, Temperatursensor. Erzeugt Referenztakt für den Sensor. [V]
- Leistung: ca. 210 mW bei 6 Gbps, 4 Lane (RGB888-Testbild). [V, ADI-Appnote-Auszug] Zuführung über Power-over-Coax/Leitung ist beim 5-V-VBUS-Konzept eigenes Thema.

**Verfügbarkeit/Preise (Momentaufnahmen aus Suchergebnissen)**
- MAX96724GTN/VY+ (LCSC C18198080): ca. 27,4 USD bei 1 Stück, 43 auf Lager. Auch bei JLCPCB (ca. 26,8 USD, 42 auf Lager). [V]
- MAX96724FGTN/V+: LCSC ca. 25,5 USD (5 Stk.), DigiKey ca. 23,5 EUR, 500+ auf Lager. [V]
- MAX96717GTJ/VY+T (LCSC C7528388): ca. 6 USD/1 Stk., 1756 auf Lager. MAX96717FGTJ/VY+T (C2998684): ca. 5,4 USD (LCSC), ca. 3,35 USD (JLCPCB), über 2000 auf Lager. [V]
- Mouser: keine Treffer in der Suche [?].

**Quellen**
- https://datasheet.lcsc.com/datasheet/pdf/8ec407328495c92e48db19c61dd2b427.pdf?productCode=C2998684 (MAX96717F, gelesen)
- https://www.farnell.com/datasheets/3965954.pdf (MAX96717R, gelesen)
- https://www.analog.com/en/products/max96724.html, https://www.analog.com/max96717/datasheet (nur Suchauszug)
- https://wcm-cce.cldnet.analog.com/media/en/technical-documentation/user-guides/max96724fr-user-guide.pdf
- https://www.analog.com/media/en/technical-documentation/data-sheets/max96724-max96724f-max96724r-errata.pdf
- https://jlcpcb.com/partdetail/MAX96724GTN/VY+/C18198080 , https://jlcpcb.com/partdetail/MAX96717FGTJ/VY+T/C2998684
- https://www.lcsc.com/product-image/C18198080.html , https://www.lcsc.com/product-image/C7528388.html
- https://ez.analog.com/video/f/q-a/605467/ (Virtual-Channel-Registerwiderspruch)

**Bewertung: gelb.** Chips sind bei JLCPCB bestückbar (Teile "Extended", Bestandszahlen klein beim 96724). Datenblätter/User Guides sind öffentlich, das Kanal-Spec nicht.

**Offen:** Basis-MAX96717 (nicht F) 6-Gbps-Datenblatt selbst lesen. IMX585 4K braucht evtl. 6G-Link oder reduzierte Auflösung (siehe Abschnitt 4). Treiber-/Registerlage für MAX96724 plus RK3588 klären. Bestand beim MAX96724 vor Bestellung prüfen.

## 3. GMSL2 über USB-C-Kabel

**Befund**
- Keine Quelle gefunden, die GMSL, FPD-Link oder MIPI auf einem USB-C-Kabel dokumentiert. Nächster Treffer: Innodisk "MIPI over Type-C" (ca. 2 m, proprietär, Lanes unbekannt) und eine Chalmers-Arbeit mit LVDS-Serializern (MAX9291/9288) hinter USB 3.0. Das ist kein Beleg für Machbarkeit. [V, kein Beleg]
- GMSL2-STP-Anforderung: 100-Ω-STP, AWG26, 1,8 dB/m bei 3 GHz (typ.). [V] USB-3-SuperSpeed-Paare in Full-Featured-C-Kabeln sind ca. 85 Ω differentiell (spezifikationsgemäß, nicht in dieser Recherche belegt) [A]. Mismatch 85 gegenüber 100 Ω ist gering, Reflexionen sind mit etwa 8 % Amplitude erwartbar [A].
- Dämpfung pro Meter von USB-C-Kabeln: keine belastbare Quelle gefunden [?]. Dünne USB-3-Kabel (AWG 28–30 Twinax) haben typisch mehr als 2 dB/m bei 2,5 GHz [A, Erfahrungswert, ungeprüft].
- 5-m-Passivkabel: gefundene 5-m-USB-3.2-Gen-2-Kabel (Manhattan, Club3D, Lindy, Tripp Lite) sind aktiv mit Retimer. Lightware CAB-USBC-T500B (5 m, "MicroCoax") ist unklar passiv/aktiv. Aktive Kabel/Retimer sind für GMSL unbrauchbar, da sie den Link verändern. [V]
- Praktische Folgen [A]: Für 3–5 m rear ist ein Standard-USB-C-Kabel mit hoher Wahrscheinlichkeit zu dämpfend, 2 m front sind plausibel bei 3 Gbps. Steckerumkehr (Flip) vertauscht TX1/RX1 und TX2/RX2: nur ein SS-Paar wird belegt, welches das ist, hängt von der Orientierung ab. Entweder beide Paare am Board zusammenführen (Mux) oder verpolsicheren Stecker nutzen. Zudem kein standardkonformer USB-Betrieb: Anschluss an einen echten USB-Port (Laptop, Ladegerät) kann ein Wirrwarr anrichten (VBUS 5 V an falschem Gerät).
- Alternative: Hersteller-STP-Kabel (HSD/FAKRA Z-Code, Rosenberger/Amphenol) sind für GMSL2 spezifiziert. Eine USB-C-Buchse am Gehäuse kann bleiben, wenn das Kabel intern auf HSD-Qualität aufgebaut wird [A].

**Quellen**
- https://www.eenewseurope.com/en/first-mipi-over-usb-type-c-boosts-ai-vision/
- https://odr.chalmers.se/server/api/core/bitstreams/35de4b3e-4fcb-4636-93c5-973249cac91b/content
- https://www.lightware.com/en/products/Cables/cab-usbc-t500b
- https://www.manhattanproducts.eu (aktives 5-m-Kabel), https://www.memoryexpress.com/Products/MX00115483 (Club3D, aktiv)

**Bewertung: rot (Kabel 3–5 m), gelb (Kabel bis 2 m).** Die Idee ist unerprobt. Dämpfungsbudget der Strecke (Stecker ×2, PCB-Leitungen, Kabel) ist bei 5 m wahrscheinlich nicht gedeckt.

**Offen:** Messung mit VNA oder TDR an Muster-Kabeln. Kabel-Hersteller-Datenblatt mit Insertion Loss bei 3 GHz einholen. Testaufbau mit der ADI-Eval-Kette vor dem PCB-Layout. Fallback-Plan (HSD/FAKRA-Stecker) mitführen.

## 4. Sony IMX585

**Befund**
- Sensor: 1/1.2", 3840x2160 (8,3 MP), 2,9-µm-Pixel, Diagonale ca. 12,8 mm (aktive Fläche 11,14 x 6,26 mm), STARVIS 2, MIPI CSI-2 mit 2/4/8 Lane. [V]
- Linux-Treiber (Patchserie von Will Whang): 2 oder 4 Lane, bis 2079 Mbps/Lane, Linkfrequenz-Tabelle mit 1782 Mbps/Lane. [V]
- Nacktchip: nicht frei erhältlich. Datenblatt nur über Sony/Distributor unter NDA. [A] Versorgungsspannungen (üblich 3,3 V / 1,8 V / 1,2 V) nicht belegt. [?]
- Fertige Module:
  - StarlightEye (Will Whang): Tindie-Listing eingestellt, Shop zeigt V2.0 "ab 199 USD", ausverkauft. 4 Lane, 22-Pin-FPC für Raspberry Pi 5/CM4. Kein GMSL. [V]
  - Arducam IMX585 USB 3.0: 249,99 USD. MIPI-Variante "Darksee" (xISP, Jetson): 249,99 USD. [V]
  - Leopard Imaging LI-IMX585-MIPI-110H: 439 USD, 4 Lane. **LI-IMX585-GM2B-110H**: GMSL2-Modul mit MAX96717, Datenblatt V0.1 (Entwurf), 60 fps bei 12 Bit, nicht wasserdicht. Preis nicht gefunden. [V]
  - Khadas K-CM585-1: ca. 112 GBP netto bei DigiKey, 4 Lane. [V]
  - FRAMOS FSM-IMX585 und e-con e-CAM87_CUMI585 existieren. Preise nicht erfasst. [V]
  - Soho Enterprise, Veye: keine IMX585-Treffer. [?]
- Datenrate [A]: 4K, 12 Bit, 30 fps entspricht ca. 3 Gbit/s Nutzdaten pro Kamera. Drei Kameras auf einem 4-Lane-CSI-Port des RK3588 (max. ca. 2,5 Gbps/Lane = 10 Gbps) sind bei 4K/30 knapp bis zu eng. Bei 10 Bit und 1080p/Binning komfortabel. Der 6-Gbps-GMSL-Link reicht pro Kamera, der 3-Gbps-Link (Nutzlast unter 3 Gbps) nur bei reduzierter Datenrate.
- Objektive für 120° horizontal, 1/1.2", f/1.4–1.8: Kein exakter Treffer gefunden. Commonlands CIL505 (4,9 mm, C-Mount, f/2.2, 136° H) und CIL293 (1,3 mm Fisheye M12, f/2.2, Bildkreis deckt Sensor nicht). Arducam M12-120°-Objektive decken nur 1/2,3"–1/1,8". Kurokesu L176 (4 mm, f/1.2, M12, bis 1/2.5"). [V] Für 1/1.2" mit f/1.6 ist die Auswahl dünn (Commonlands CIL339-F1.6-M12B640, 6,8 mm, zu eng). [V]
  
**Quellen**
- https://commonlands.com/pages/image-sensors/imx585
- https://www.tindie.com/products/will123321/starlighteye/ , https://shop.willwhang.dev/
- https://www.arducam.com/blog/?p=102513
- https://leopardimaging.com/product-tag/imx585/ , https://leopardimaging.com/wp-content/uploads/2026/08/LI-IMX585-GM2B-110H_Datasheet_V0.1.pdf
- https://www.digikey.de/en/products/detail/khadas/K-CM585-1/28725681
- https://patchew.org/linux/20250816055432.131912-1-will@willwhang.com/20250816055432.131912-3-will@willwhang.com
- https://mouser.com/datasheet/2/1051/FSM_IMX585_Datasheet-3367767.pdf
- https://www.kurokesu.com/item/L176

**Bewertung: gelb bis rot.** Der Sensor ist verfügbar als Modul, aber nicht als beim JLCPCB bestückbarer Chip. Für drei eigene IMX585-GMSL-Platinen fehlt der Datenblatt- und Bezugsweg. Ein Fertigmodul (Leopard GM2B) wäre der kürzeste Weg.

**Offen:** Sensor-Bezug (Sony-Distributor, NDA, Mindestmenge). Objektiv mit 1/1.2"-Bildkreis (CS/C-Mount oder große M12) bei Commonlands/Sunex/Theia/Edmund anfragen. Auflösung/fps/Bit-Tiefe pro Kamera festlegen.

## 5. Industrie-NVMe M.2 2230/2242

**Befund**
- **WD/SanDisk IX SN530**: -40 bis +85 °C, M.2 2230 und 2242 verfügbar, 256 GB bis 1 TB (2230), TLC/SLC-Modus. Preis nicht gefunden. [V]
- **Cervoz T425**: M.2 2230 (A+E Key), -40 bis 85 °C, bis 512 GB. [V] Preis nicht gefunden.
- **Advantech/SQF**: M.2 2242 NVMe, -40 bis 85 °C, 512 GB bis 2 TB. [V]
- **Kingston Industrial 2230 NVMe** (256 GB bis 2 TB): DigiKey 512 GB, 319 USD (Temperaturbereich auf der Produktseite für die Reihe -40 bis 85 °C). [V]
- **Delkin** 128 GB M.2 NVMe, 97,64 USD bei DigiKey, Formfaktor/Temperatur ungeklärt. [V, unvollständig]
- **Transcend MTE352T**: Wide-Temp nur -20 bis 75 °C. [V]
- Preisrahmen [A]: 128–256 GB Industrie-NVMe ca. 60–150 EUR.
- Hinweis: RK3588S-PCIe ist 2.0 x1, daher reicht eine DRAM-lose 2230-SSD. Dauerschreiblast (TLC gegenüber pSLC) für Dashcam beachten. Bei PCIe 2.0 x1 sind keine Geschwindigkeitseinbußen relevant.

**Quellen**
- https://www.westerndigital.com/en-kw/products/internal-drives/ix-sn530-nvme-ssd
- https://www.mouser.in/sandisk-ix-sn530-industrial-grade-ssds
- https://www.kingston.com/en/industrial-ssd/m2-2230-pcie-nvme
- https://www.digikey.com/en/product-highlight/k/kingston-technology/industrial-solid-state-drive
- https://www.digikey.com/en/product-highlight/d/delkin-devices/industrial-m2-solid-state-drives
- https://buy.advantech.com/Peripherals-Modules/Industrial-Storage-Solutions-NVMe-M-2-2242/AUS_32967.products.htm
- https://techpowerup.com/315323/cervoz-debuts-m-2-2230-a-e-key-nvme-ssd-for-edge-ai-in-ultra-compact-pcs
- https://uk.transcend-info.com/embedded/product/embedded-ssd-solutions/mte370t-mte370t-i

**Bewertung: grün.** Mehrere -40/85-°C-Optionen existieren. SSD-Temperatur ist weniger kritisch als CM5 (0–50 °C).

**Offen:** Konkrete Preise für 128/256 GB (Mouser/DigiKey/Distributor). Kleinstmengen-Verfügbarkeit. Stromausfallschutz (PLP) bei Zündung aus.

## Gesamtrisiko

**Hoch (rot/gelb).** Zwei Hauptrisiken: (1) USB-C als GMSL2-Kabel, vor allem für 3–5 m, ist unerprobt und wahrscheinlich dämpfungskritisch; (2) IMX585-Sensor als Bare-Chip ist praktisch nicht beschaffbar, Fertigmodul mit GMSL2 existiert (Leopard). Dazu: CM5 nur 0–50 °C, PCIe nur 2.0 x1, variantenabhängige MAX96717-Wahl (nicht R, für 6 Gbps nicht F). Empfehlung: Kabel-Test mit VNA/Eval-Kit vor Layout, Fallback auf HSD/FAKRA-STP.
