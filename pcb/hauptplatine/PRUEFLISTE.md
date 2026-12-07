# Prüfliste Hauptplatine (Stand 07.12.2026, Entwurf 6)

**Hinweis:** Die Abschnitte 1 (TPS54560B) und 2 (LM74700-Q1 + Q1) beschreiben Entwurf 1 und gelten nicht mehr: seit Entwurf 2 sitzt der
LT8645S auf der Platine, seit Entwurf 3 der LTC4368. Aktuell sind Abschnitt 13 (Eingang, Entwurf 4), 14 (LT8645S), 15 (Koax-Zweig, Entwurf 5), 16 (Layout-Regeln) und 17 (ESD und USB 2.0, Entwurf 6).

Gegen Datenblätter geprüft; Lager/Preis über wmsc.lcsc.com am 05.12.2026. Seitenangaben: TPS54560B = LCSC-PDF (chin. Ausgabe ZHCSJB3, Seitenzählung der Datei), LM74700-Q1 = ZHCSHV4G, ES8388 = Rev. 5.0, MAX-M10S = UBX-20035208 R03 (DB) und UBX-20053088 R05 (IHB).
Status: **bestätigt** / **geändert** / **offen** (nicht prüfbar oder Messung nötig).

## 1. TPS54560B (U4, C1850354, Lager 25537)

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| R10 (RT) | 243k | 243k (C43249) | Gl. 27 (S. 26): RT = 101756 / fsw^1,008 = 242 kΩ bei 400 kHz; Datenblatt wählt ebenfalls 243 k. Max. fsw ohne Pulsüberspringen bei 42 V: 991 kHz, bei 60 V: 708 kHz (Gl. 25) – 400 kHz passt. | bestätigt |
| R11 (EN oben) | 470k | **294k** (C40836) | Gl. 4 (S. 13): RUVLO1 = (VSTART−VSTOP)/IHYS = (8−7 V)/3,4 µA = 294 kΩ. Alt ergab nur 7,5 V Start / 5,9 V Stopp. | geändert |
| R12 (EN unten) | 82k | **49k9** (C25897) | Gl. 5: RUVLO2 = 1,2 V / ((VSTART−1,2 V)/RUVLO1 + I1) = 1,2/(6,8/294k + 1,2 µA) = 49,3 kΩ → 49,9 k. Ergebnis: Start 7,92 V, Stopp 6,92 V (I1 = 1,2 µA, IHYS = 3,4 µA, Schwelle 1,2 V). EN bei 42 V ≈ 6,1 V < 8,4 V abs. max. (S. 13) – keine Zener nötig. | geändert |
| R14/R15 (FB) | 51k1/10k | 51k1/10k | Gl. 3 / Gl. 42 (S. 29): 0,8 V·(1+51,1/10) = 4,89 V. | bestätigt |
| L1 | 6,8 µH, C108296 | 6,8 µH, C108296 behalten | Gl. 28 (S. 26): Lmin = (42−4,9)/(5·0,3)·4,9/(42·400k) = 7,2 µH bei 42 V Klemmung (5,7 µH bei 16 V Dauer); 6,8 µH → Welligkeit 1,6 A (KIND 0,32). Spitze 5,8 A; Datenblatt empfiehlt Isat ≥ Stromgrenze 7,5 A. Chilisin MHCI06030-6R8M-R8: Isat 8 A, Irms 4,5 A, RDC 60 mΩ max. (Chilisin-DB, Lager 5120). Irms knapp unter 5 A Dauerlast – bei realer Last < 4 A unkritisch. Footprint Bourns SRP7028A 7,3×6,6 passt mechanisch (Chilisin-Land 3,5 Lücke/6,05 breit/2,35 lang, KiCad-Pads 2,95×3,5 bei ±2,725). | bestätigt |
| C16–C19 | 4×22 µF 1206 | 4×22 µF | Datenblatt S. 26–27: Ausgleich Laststufe Gl. 33 → ≈ 42 µF nötig (L 6,8 µH, 3,75→1,25 A, +4 %); Datenblatt-Beispiel braucht 62,5 µF abgeregelt. 4×22 µF 25 V X5R bei 4,9 V ≈ 60 µF + C21 (22 µF) am selben Netz. Abregelung der Samsung-Kurve bei Bestellung gegenprüfen. | bestätigt |
| R16 (COMP) | 15k | **12k** (C25752, Basic) | Gl. 44–48 (S. 30): COUT abgeregelt 60 µF, fp(mod) = 5 A/(2π·4,9 V·60 µF) = 2,7 kHz, fco ≈ 30 kHz (Datenblatt-Wahl nach Messung), gmps 17 A/V, gmea 350 µA/V, VREF 0,8 V → R = 2π·30k·60µ/17 · 4,9/(0,8·350µ) = 11,6 kΩ. 15 k ergäbe fco ≈ 39 kHz (zu hoch, da Slope-Kompensation nicht berücksichtigt). | geändert |
| C14 (CCOMP) | 4n7 | 4n7 (C1538, Basic) | Gl. 49: C = 1/(2π·12k·2,7 kHz) = 4,9 nF. | bestätigt |
| C15 (CPOLE) | 47p | **68p** (C14441 / C107009) | Gl. 50/51 (S. 31): C8 = max(COUT·ESR/R = 12 pF; 1/(R·fsw·π) = 66 pF) → 68 pF C0G. Neuer Schlüssel nötig (C68p). | geändert |
| C13 (Boot) | 100n 50 V | 100n | S. 6/Anwendung: 0,1 µF Keramik BOOT–SW (X7R, ≥ 10 V). | bestätigt |
| D2 | B560C, leer | **B560C-13-F, C85100** (Diodes Inc., SMC, Lager 50100, 0,195 $) | Referenzdiode des Datenblatts (S. 27–28): 60 V ≥ 42 V/60 V, 5 A, 0,7 V @ 5 A. Verlust ≈ 2,4 W bei 16 V, 3,4 W bei 60 V (Gl. 37). Footprint D_SMC passt. Alternativ C6807784 (B560C, 31845). | geändert |

## 2. LM74700-Q1 (U2, C2941042) und N-FET Q1

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| U2-Pins | 1 VCAP, 2 GND, 3 EN, 4 CATHODE, 5 GATE, 6 ANODE | gleich | Tab. 5-1 (S. 3), DBV-6. Generator-Belegung stimmt. EN an ANODE ist laut Tab. 5-1 für Dauer-EIN zulässig (EN-Bereich −60…60 V). | bestätigt |
| C1 (VCAP) | 100n | 100n | §10.1.1.2.3: VCAP min. 0,1 µF, empfohlen ≥ 10·CISS des FET (hier 1,4 nF → 14 nF). CIN min. 22 nF (C2 100n ok), COUT min. 100 nF ok. VCAP–ANODE (also an KL30). | bestätigt |
| Q1 | leer | **NTMFS5C670NLT1G, C179626** (onsemi, 60 V, 71 A, SO-8FL, Lager 15259, 0,40 $) | §10.1.1.2.2: VDS 60 V, VGS ±20 V (Treiber max. 13 V), Vth ≤ 2,5 V, RDS(on) 20–50 mV/ILast. FET: Vth 1,2–2,0 V, RDS(on) 7,0 typ./8,8 mΩ max. @ 4,5 V → 21–26 mV bei 3 A; QG 9 nC @ 4,5 V; CISS 1400 pF. Alternative: C184922 (…T3G, 4967). | geändert |
| Q1-Footprint/Pads | SOIC-8, Pins 1 G/2 D/3 S | `Package_SO:ONSemi_SO-8FL_488AA` (Pads 1–5, Gehäuse 488AA) | Pads 1,2,3 = Source (→ KL30), 4 = Gate (→ LM747_GATE), 5 = Drain (Fahne, → VIN_SCHUTZ). Symbol auf 5 Pads anpassen. | geändert |

## 3. LM2936MPX-3.3 (U3, C2872050, Lager 1050)

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| U3-Pins | 1 IN, 2 GND, 3 OUT | gleich | SOT-223 (DCY): IN 1, GND 2 und 4 (Fahne), OUT 3 (Pin-Tabelle S. 4). | bestätigt |
| C8 | 10 µF X5R 0603 | **47 µF 10 V Tantal, CA45-B010K476T, C123253** (Case B 3528, ESR ≤ 1 Ω @ 100 kHz, Lager 139940) | §8.2/8.2.2.1: 3,3-V-Typ braucht **≥ 22 µF** mit **ESR 0,3…8 Ω** über den ganzen Temperaturbereich. 10 µF Keramik erfüllt weder Kapazität noch ESR (§8.2.2.2: Keramik nur mit 0,5–1 Ω Serienwiderstand). Footprint `Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B`, Plus-Pol an 3V3_AO. Alternative: 2×C22u0805 parallel (≥ 22 µF abgeregelt) + 1 Ω 0402 in Reihe (C140193). | geändert |
| Eingang | 100 nF | 100 nF | Betrieb 5,5–40 V, Überlast 60 V; TVS klemmt 42 V → nur kurzzeitig über 40 V (Dauerwert), unter Survival 60 V. | bestätigt |

## 4. ES8388 (U13, C365736, Lager 34064)

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| Versorgung | DVDD/PVDD 1,8 V, AVDD/HPVDD 3,3 V | gleich | Tab. 8.2 (S. 31): analog 1,7–3,6 V, digital 1,5–3,6 V; Prüfbedingungen AVDD 3,3 V / DVDD 1,8 V (S. 31). | bestätigt |
| C83 (VMID, Pin 20) | 10u | 10u **+ 100n parallel** | Referenzschaltung S. 7: je 10 µF + 0,1 µF. | geändert |
| C84 (ADCVREF, Pin 19) | 1u | **10u + 100n parallel** | S. 7: 10 µF + 0,1 µF (Pinbild nennt Pin 19 „DACVREF“, Tabelle S. 6 „ADCVREF“). | geändert |
| C85 (VREF, Pin 10) | 1u | **10u** | S. 7: 10 µF gegen GND. | geändert |
| Entkopplung DVDD/PVDD | C82 100n | **+ 10u + 100n** an CM_1V8 | S. 7: 10 µF + 2×0,1 µF (je Pin 0,1 µF). | geändert |
| Entkopplung AVDD/HPVDD | C80 10u, C81 100n | **+ 10u + 100n** an AUDIO_3V3 | S. 7: je Pin 10 µF + 0,1 µF. | geändert |
| Mikrofon LIN1 | 2k2 / 100R+10u / 1u | gleich | Kein MICBIAS-Pin → externe Speisung nötig. Koppelkondensator 1 µF wie S. 7, Eingangsimpedanz 20 kΩ (S. 31) → Hochpass 8 Hz. | bestätigt |
| RIN1 (C88) | 1u gegen GND | gleich | Datenblatt nennt keine Behandlung ungenutzter Eingänge; AC-Masse über 1 µF ist üblich. Alternative: RIN1 mit LIN1 verbinden. | bestätigt (Datenblatt schweigt) |
| I2C-Adresse | 0x10 | 0x10 | §5.2: Adresse 001000x, x = AD0 = CE → CE = GND = 0x10. CE darf nicht von Hoch nach Tief wechseln (wählt SPI), fest an GND ist ok. Pull-ups 10 k an PVDD laut S. 7 (hier auf CM5-Seite sicherstellen). | bestätigt |

## 5. MAX-M10S (U12, C4153167, Lager 222)

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| Pinbelegung | wie Generator | gleich | DB Tab. 9 (S. 11): 1 GND, 2 TXD, 3 RXD, 4 TIMEPULSE, 5 EXTINT, 6 V_BCKP, 7 V_IO, 8 VCC, 9 RESET_N, 10 GND, 11 RF_IN, 12 GND, 13 LNA_EN, 14 VCC_RF, 15 VIO_SEL, 16 SDA, 17 SCL, 18 SAFEBOOT_N. | bestätigt |
| VIO_SEL (15) | offen | offen | DB Tab. 9 / Tab. 12: offen = V_IO 2,7–3,6 V; IHB Abb. 35 (S. 94) „typisches 3,3-V-Design“ lässt VIO_SEL offen. | bestätigt |
| V_BCKP (6) | 3V3_AO + 100n | gleich | 1,65–3,6 V (DB Tab. 12); IHB Abb. 35. | bestätigt |
| RESET_N (9) | offen | offen | IHB §3.2.3.1 (S. 28): interner Pull-up 10 k, offen lassen, **kein Kondensator**. | bestätigt |
| SAFEBOOT_N (18) / R77 | 10k nach 3V3_SYS | R77 **entfallen lassen**, nur Testpunkt/Pad | IHB S. 28–29, DB Tab. 9: Pin „offen lassen“, intern 17 k Pull-up und über 1 k mit TIMEPULSE verbunden; äußerer Pull-up ist unnötig. Pin darf beim Start nicht von außen nach unten gezogen werden (auch GPS_PPS nicht belasten). | geändert (optional) |
| LNA_EN (13) | offen | offen | IHB §3.2.3.4: steuert intern das LNA und optional die Antennenspeisung; bei Dauer-Speisung über VCC_RF unbeschaltet lassen. | bestätigt |
| R76 | 10 Ω | 10 Ω (C138066) | IHB Anh. C.3 (Tab. 53): R8 10 Ω 5 %, 0,25 W (bei 50 mA nur 25 mW). | bestätigt |
| L6 | 27 nH | 27 nH Murata LQG15HS27NJ02D, **C12669** (350 mA, Lager 46100) | IHB Anh. C.4: 27 nH 5 %, > 500 Ω bei GNSS, > 300 mA; Murata LQG15H empfohlen. | bestätigt |
| C73 | 47p | 47p C0G (C1567, Basic) | IHB Tab. 52: C18 DC-Sperre 47 pF 5 % 25 V C0G, in Reihe vor RF_IN. | bestätigt |
| Antennen-C (neu) | fehlt | **10 nF X7R 16 V+ von GPS_ANT_V nach GND** (C15195, Basic) | IHB Abb. 28 (S. 80) / Abb. 37 (S. 96), Tab. 52: C14 am Knoten zwischen R8 und L3. Reihenfolge VCC_RF → R → Knoten(C14) → L3 → Antenne stimmt im Generator. | geändert (ergänzen) |
| Antenne | – | Antenne muss mit ≈ 3,0 V (VCC−0,1 V, ≤ 50 mA) laufen | DB Tab. 12: VCC_RF = VCC−0,1 V, max. 50 mA. 5-V-Antennen brauchen externe Speisung (IHB Abb. 38). | offen (Antennentyp) |

## 6. M.2 Key E (J6, Foxconn AS0BC21-S30BE-7H) – Richtungsfehler bei PCIe

Quelle: Radxa CM5 IO v2200, Schaltplan S. 7 (M.2-E-Key-Symbol J2) und PCI-SIG-Namensgebung (Host-Sicht).

| Pin | Funktion | Generator | Befund |
|---|---|---|---|
| 1,7,18,33,39,45,51,57,63,69,75 | GND | GND | bestätigt (Radxa: 1, 18, 33, 39, 45, 51, 57 GND) |
| 2,4,72,74 | 3,3 V | 3V3_WLAN | bestätigt |
| 3 / 5 | USB_D+ / USB_D− | USB_H0_DP / DM | bestätigt |
| 52 | PERST0# | PCIE_B_PERST_N | bestätigt |
| 53 / 55 | CLKREQ0# / PEWAKE0# | CLKREQ / WAKE | bestätigt |
| 54 / 56 | W_DISABLE2# / W_DISABLE1# | WDIS2 / WDIS1 | bestätigt (M.2-Spezifikation; Radxa beschaltet 54/56 als BT-Signale) |
| 47 / 49 | REFCLKp0 / REFCLKn0 | CLK_P / CLK_N | bestätigt |
| **35 / 37** | PETp0 / PETn0 = **Host-Sendeleitung (Karte empfängt)** | PCIE_B_RX_P/N | **falsch**: Radxa führt PCIE20_0_**TX**P/N über 100 nF auf Pin 35/37. |
| **41 / 43** | PERp0 / PERn0 = **Host-Empfang** | M2E_TX_P/N | **falsch**: Radxa führt PCIE20_0_**RX**P/N direkt auf Pin 41/43. |

Änderung in `m2e_belegung()`: `"35": "M2E_TX_P", "37": "M2E_TX_N", "41": "PCIE_B_RX_P", "43": "PCIE_B_RX_N"` (C65/C66 bleiben in der TX-Leitung, SoC-TX → 100 nF → Pin 35/37). Status: **geändert**. (M-Key-Zuordnung 47/49 = TX im Generator ist nach derselben Host-Sicht konsistent.)

## 7. Klinkenbuchse J8 – bis 06.12.2026 PJ-320D-4A (C95562), jetzt PJ-327F-5A (C128989, siehe letzte Zeile)

| Punkt | Befund | Status |
|---|---|---|
| Padnamen | KiCad-Footprint hat Pads **S, T, R1, R2**, keine „1…4“. Die Generator-Belegung {"1","2","3","4"} trifft kein Pad. | geändert |
| Zuordnung | Herstellerzeichnung (Layout von oben): Pad 1 einzeln auf Gegenseite, Pads 2/3/4 in einer Reihe mit 4,0 mm und 3,0 mm Abstand; Pad 1 liegt 1,1 mm hinter Pad 2. KiCad: S einzeln, T–R1 4,0, R1–R2 3,0, S 1,1 hinter T. Also Hersteller-Pad 1 = S, 2 = T, 3 = R1, 4 = R2. | bestätigt (Geometrie) |
| Neu | `{"S": "GND", "T": "MIC_BUCHSE", "R1": "MIC_BUCHSE", "R2": None}` | geändert |
| Geklärt 06.12.2026 | Datenblatt (`recherche/datenblaetter/HRO_PJ-320D.pdf`): Die Stecköffnung liegt vor Pad 4; die Pads 4/3/2 sitzen 3,2 / 6,2 / 10,2 mm hinter der Gehäusefront. Im Schaltbild reicht der Kontakt von Pin 1 als lange Feder bis an die Öffnung (Schaft), Pin 2 liegt am tiefsten (Spitze). Also Pin 1 = S (Schaft), 2 = T (Spitze), 3 = R1, 4 = R2 – die KiCad-Namen stimmen. | bestätigt |
| Neu 06.12.2026 | T und R1 waren direkt verbunden. Ein zweipoliger Mono-Stecker legt seinen Schaft auf den R1-Kontakt und hätte das Mikrofonsignal kurzgeschlossen. Jetzt: T an R80 (2k2) und den Koppelkondensator, R1 über eigenen R29 (2k2) an MIC_BIAS (PC-Belegung). Zwei- und dreipolige Mikrofonstecker funktionieren; vierpolige Headset-Stecker (Mikrofon am Schaft) nicht. | **geändert** |
| Buchse getauscht 06.12.2026 | Nutzerwahl **PJ-327F-5A** (C128989), Datenblatt `recherche/datenblaetter/HRO_PJ-327F-5A.pdf`. Eigener Footprint `Jack_3.5mm_KoreanHropartsElec_PJ-327F-5A_Horizontal` nach „P.C.B Layout (Top View)“: Pads 1,6 × 2,7, Außenmaß 9,8; ab Gehäusefront Pad 5/1 bei 2,0, Pad 3 bei 5,3, Pad 2 bei 7,5, Pad 4 bei 9,8; Zapfenlöcher Ø 1,6 bei 3,0 und 9,0. Belegung laut Schaltbild: 1 Schaft, 2 Ring 2, 3 Ring 1, 4 Spitze, 5 Steckerkennung. Beschaltung: 4 → MIC_BUCHSE (R80, C87), 3 → MIC_RING (R29), 1 und 2 → GND, 5 offen. | **geändert** |

## 8. Molex 47053-1000 (J9, C240840, Lager 44375)

LCSC: 1×4, Raster 2,54 mm, Länge 10,2 mm (4×2,54), THT, Tin. Footprint `Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical` (Bohrung 1,19 mm, 2,54 mm Raster) gehört zur KK-254-Familie und passt in Raster und Polzahl. Die Molex-Zeichnung 470531000_sd.pdf war aus der Sitzung nicht abrufbar (Verbindung blockiert), daher Bohrdurchmesser und Rampenseite nicht gegen die Zeichnung geprüft. Status: **offen, wahrscheinlich kompatibel**; vor Fertigung Molex-Zeichnung gegen Footprint prüfen (Lüfterstecker ist von Hand gesteckt, kein Bestückungsrisiko).

## 9. STM32G030 LSE (Y1, C53, C54)

| Ref | alt | neu | Begründung | Status |
|---|---|---|---|---|
| Y1 | leer | **XKXEL89CJI-SUAYLC-32.768K, C7528807** (SMD3215, CL 7 pF, ±20 ppm, ESR 80 kΩ, Lager 13950, 0,23 $) | CL ≤ 9 pF erfüllt, Lager gut. | geändert |
| C53, C54 | 10p | **8p2 C0G** (C1579, Lager 191200) | CL = C1·C2/(C1+C2) + Cstray → C = 2·(CL − Cstray) = 2·(7 − 3 pF) = 8 pF (Cstray ≈ 3 pF angenommen). 10 pF ergäbe CL ≈ 8 pF. | geändert |
| Hinweis | – | LSEDRV in Firmware auf mittlere Treiberstärke | ESR 80 kΩ: gm_crit = 4·ESR·(2πf)²·(C0+CL)² ≈ 0,9 µA/V; Grenzwert der Treiberstufen im STM32G030-Datenblatt (Tabelle LSE) gegenprüfen, sonst Quarz mit ESR ≤ 50 kΩ wählen. | offen |

## 10. MAX38888 (U5)

| Ref | alt | neu | Begründung + Quelle | Status |
|---|---|---|---|---|
| Footprint | TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm | gleich | Datenblatt: Gehäusecode T1433+2C, Zeichnung 21-0137, Land 90-0063 (S. 2). KiCad-Footprint verweist auf dieselbe Zeichnung 21-0137 (T1433-2C). Raster 0,4 mm und EP 1,78×2,35 mm stammen aus dem KiCad-Namen; die Maxim/ADI-Zeichnungen waren nicht abrufbar. | bestätigt (indirekt) |
| L2 | 1 µH, leer | **CYA0420-1.0UH, C19274346** (4,7×4,2 mm, 24 mΩ, Idc 4,5 A, Isat 7 A, Lager 2025) | Isat ≥ 3,5 A (Entladung 2,5 A + Welligkeit). Nominal passt `Inductor_SMD:L_Cenker_CKCS4020` (4×4 mm) nur knapp (Körper 0,35 mm breiter); Land nach CYA-Datenblatt prüfen. Alternative: C434842 SPM4012T-1R0M-LR (TDK 4,4×4,1, Isat 6,4 A, Lager 515). | geändert |

## 11. LCSC-Nummern (alle am 05.12.2026 über wmsc geprüft)

| Schlüssel | LCSC | MPN | Lager | Basic |
|---|---|---|---|---|
| C4u7_100V | C6120041 | CGA1210X7S475K101RT (TDK) | 1865 | – |
| C100n100V | C15725 | CL10B104KC8NNNC (Samsung) | 131250 | – |
| C10p | C32949 | CL05C100JB5NNNC | 160050 | ja |
| C47p | C1567 | 0402CG470J500NT | 199800 | ja |
| C68p (neu) | C14441 / C107009 | CL05C680JB5NNNC / CC0402JRNPO9BN680 | 31300 / 233700 | – |
| C4n7 | C1538 | 0402B472K500NT | 297600 | ja |
| C10n (neu, GPS) | C15195 | CL05B103KB5NNNC | 1875700 | ja |
| C8p2 (neu, LSE) | C1579 | 0402CG8R2C500NT | 191200 | – |
| L27n | C12669 | LQG15HS27NJ02D | 46100 | – |
| R10 | C138066 | RC0402FR-0710RL | 3551500 | – |
| R33k | C25779 | 0402WGF3302TCE | 1099800 | ja |
| R51k1 | C25904 | 0402WGF5112TCE | 17500 | – |
| R68k | C36871 | 0402WGF6802TCE | 780400 | – |
| R82k | C4142 | 0402WGF8202TCE | 434600 | – |
| R243k | C43249 | 0402WGF2433TCE | 116800 | – |
| R365k | C27006 | 0402WGF3653TCE | 59800 | – |
| R470k | C25790 | 0402WGF4703TCE | 777600 | – |
| R499k | C25793 | 0402WGF4993TCE | 215100 | – |
| R1M | C26083 | 0402WGF1004TCE | 1560200 | ja |
| R1M74 | C477225 | RC0402FR-071M74L | 8700 | – |
| R3M57 | C2766825 | 0402WGF3574TCE | 9800 | – |
| R294k (neu, R11) | C40836 | 0402WGF2943TCE | 19900 | – |
| R49k9 (neu, R12) | C25897 | 0402WGF4992TCE | 571500 | – |
| R12k (neu, R16) | C25752 | 0402WGF1202TCE | 237600 | ja |
| NFET60 | C179626 | NTMFS5C670NLT1G | 15259 | – |
| SB560 | C85100 | B560C-13-F | 50100 | – |
| XTAL32K | C7528807 | XKXEL89CJI-SUAYLC-32.768K | 13950 | – |
| L1u | C19274346 | CYA0420-1.0UH | 2025 | – |
| C8 (LM2936) | C123253 | CA45-B010K476T | 139940 | – |

Status: **geändert** (Nummern ergänzt). „Basic“ nach Kennzeichnung in jlcsearch; vor der Bestellung im JLCPCB-Teilekatalog gegenprüfen.

## 12. Superkondensator C23

LCSC führt in der verwendeten Datenbank keine 2,7-V-Zelle ≥ 10 F (mehrere Suchen ohne Treffer). Passende Zelle laut DigiKey-Eintrag: **Abracon ADCR-X02R7SC106MT**, 10 F, 2,7 V, radial, Ø 12,5 mm, Raster 5,0 mm, Höhe 22 mm, −40…+85 °C, ESR 68 mΩ. Passt zu `Capacitor_THT:CP_Radial_D12.5mm_P5.00mm`, Höhe im Generator (25 mm) ist ausreichend. Alternative: WEC DGH106Q2R7B (Ø 12,5, Höhe 27 mm, 1500 h @ 85 °C, Marktplatz, Höhe an Gehäuse prüfen). Lager/Preis bei Mouser/DigiKey nicht abgefragt. Status: **offen** (Bestellquelle, kein LCSC-Teil).

## 13. Eingangsschutz LTC4368 (U2), Prüfung gegen das Datenblatt am 06.12.2026 (Rev. B, `recherche/datenblaetter/ADI_LTC4368.pdf`)

| Punkt | Datenblatt | Entwurf 3 | Entwurf 4 | Status |
|---|---|---|---|---|
| Pinbelegung MSOP-10 | 1 VIN, 2 UV, 3 OV, 4 RETRY, 5 GND, 6 SHDN, 7 FAULT, 8 VOUT, 9 SENSE, 10 GATE (S. 2) | stimmt | gleich | bestätigt |
| FET-Anordnung | Sources gemeinsam, Drain M1 an VIN, Drain M2 an SENSE (S. 15, Abb. 11) | stimmt | gleich | bestätigt |
| Gate im Aus-Zustand | „pulled just below the lower of VIN or VOUT“, folgt VOUT (S. 7, 11, 16) → VGS bleibt klein, auch wenn VOUT noch 40 V hat | – | – | bestätigt |
| Verpolung / negativer Eingang | Gate wird intern an den **VIN-Pin** gelegt (S. 15). VIN, GATE: −40 V Grenzwert (S. 2). „The trace length between the VIN pin and the drain of the external MOSFET should be minimized“ (S. 18) | VIN-Pin hinter 1,5 kΩ + 100 nF, auf −34 V geklemmt; KL30 selbst bis −119 V (Impuls 1) → Gate folgt dem Source-Knoten nicht | KL30 mit D9 auf −22…−32 V geklemmt, R5 470 Ω ohne Kondensator, D7 nur positiv wirksam | **geändert** |
| VIN-Sperrstrom bei −40 V | −1,5 typ. / −2,5 mA max. (S. 3) | 3,8 V an 1,5 kΩ | 1,2 V an 470 Ω → VGS(Q7) ≤ 0,8 V; Schwelle BSC093N15NS5 3,0–4,6 V | **geändert** |
| VIN positiv | Betrieb bis 60 V, Schutz bis 100 V; SHDN ≤ 80 V (S. 2, 7) | 65–72 V über SMF58A | 65–72 V über SMBJ58CA; Load Dump: 5 W Spitze, 0,22 J (SMB statt SOD-123F) | **geändert** |
| Rückstromschwelle | -1: −42…−58 mV, -2: −1…−5 mV; nach Rückstromfehler wieder ein, wenn VOUT 100 mV unter VIN (S. 3, 14) | -2 mit 5 mΩ: 0,2–1 A → trennt bei schnellen Stufen im Bordnetz, VIN_SCHUTZ leer bis zum Wiedereinschalten | -1 mit 3 mΩ: 14–19 A | **geändert** |
| Vorwärtsschwelle | 40–60 mV (30–70 mV bei VOUT = 0) (S. 3) | 5 mΩ: 8–12 A bei 7,2 A Betriebsspitze | 3 mΩ: 13–20 A (beim Anlauf min. 10 A) | **geändert** |
| Abgriff SENSE/VOUT | „must be connected with traces that tie directly and solely to the sense resistor“ (S. 18) | über die Leistungsflächen | R18/R19 (0 Ω) an den Pads von R16, eigene Netze LTC_SNS/LTC_VOUT | **geändert** |
| Einschaltstrom | I = COUT/CGATE · 35 µA; RGATE 22 k „for most applications“ (S. 13) | kein CGATE | R28 22 k + C26 4,7 nF: 0,25–0,75 A in 58 µF | **geändert** |
| Kondensator an VOUT | „Place at least 1µF from VOUT to GND“; Beispiel 100 µF (S. 7, 1) | 14 µF Keramik | 14 µF + 2 × 22 µF Hybrid (auch als Dämpfung, siehe LT8645S-Datenblatt S. 22: „additional bulk capacitance … long wires“) | **geändert** |
| TVS am Eingang | „In order to maintain reverse supply protection, D1 must be a bidirectional clamp“ (S. 18) | SMCJ100CA | D2 + D9 gegeneinander = bidirektional, unsymmetrisch (+111 V / −22 V); sperrt bei Verpolung −14 V | **geändert** |
| UV/OV-Teiler | Schwellen 0,5 V ±1,5 %, Hysterese 25 mV (S. 4) | 1,4M/180k/20k: UV 4,0 V fallend / 4,2 V steigend, OV 40 V steigend / 38 V fallend | gleich | bestätigt |
| Wiederanlauf nach Überstrom | 5,5 ms/nF (S. 13) | 100 nF: 0,55 s | 10 nF: 55 ms | **geändert** |
| Temperaturbereich | I: −40…85 °C, H: −40…125 °C (S. 2) | IMS-2 (I) | HMS-1 (H), C688391, Lager 20 | **geändert** |
| C2 an KL30 | – | 100 V | 200 V (KL30 bis 125 V) | **geändert** |

Offen (nur am Muster prüfbar): Verhalten bei ISO-7637-2-Impuls 2a (Schutzschalter löst je nach Exemplar aus oder nicht), Einschaltstrom mit C26.

## 14. LT8645S (U4), Prüfung am 06.12.2026 (Rev. E, `recherche/datenblaetter/ADI_LT8645S.pdf`)

| Punkt | Datenblatt | Platine | Status |
|---|---|---|---|
| Pinbelegung LQFN-32 | 1 BIAS, 2 INTVCC, 3/7/20/24 NC, 4–6 und 21–23 VIN, 8–10 und 17–19 GND, 11 BST, 12–16 SW, 25 EN/UV, 26 RT, 27 CLKOUT, 28 SYNC/MODE, 29 TR/SS, 30 GND, 31 PG, 32 FB, 33–38 GND (S. 2) | stimmt | bestätigt |
| BST, INTVCC | „This pin should be floated“ (S. 12) | offen | bestätigt |
| SYNC/MODE | GND = Burst Mode (S. 12) | GND | bestätigt |
| FB | 0,970 V (0,958–0,982 V), Phasenvorhalt 1–10 pF (S. 3, 13) | 200k/49k9 → 4,86 V (4,72–5,00 V), C15 10 pF | bestätigt |
| RT | RT = 46,5/fSW − 5,2 (S. 19) | 44k2 → 0,94 MHz | bestätigt |
| EN/UV | 1,01 V steigend (0,95–1,07 V), Hysterese 45 mV (S. 4) | 243k/68k → 4,62 / 4,41 V (bisher mit 1,00 / 0,96 V gerechnet: 4,57 / 4,39 V) | Wert berichtigt |
| Grenzwerte | VIN, EN/UV 65 V; PG 42 V; BIAS 25 V; FB, TR/SS 4 V; kein negativer Wert für VIN angegeben (S. 2) | VIN_SCHUTZ ≤ 40 V Betrieb, ≤ 50 V (D1); negativ durch C4/C13 und D1 verhindert | bestätigt |
| Rückspeisung | Ausgang gehalten, VIN auf Masse: Strom über die Bodydioden (S. 25) | Im Pufferbetrieb (5V_SYS 4,08 V) ist der Eingangsschalter offen (KL30 < 4,0 V), VIN_SCHUTZ schwebt auf ca. 3,5 V | bestätigt |

## 15. Koax-Zweig je Kamera (Entwurf 5, 06.12.2026; PoC-Wandler 5b, 07.12.2026): FAKRA J14–J16, Umschalter 2 U27–U29, PoC, TPS61175, TPS25961

| Punkt | Grundlage | Platine | Status |
|---|---|---|---|
| Kabelwahl ohne Löten | Nutzerwunsch 06.12.2026 | USB-C J11–J13 und FAKRA J14–J16 fest bestückt; Umschalter 2 (SEL = CAMk_KOAX_EIN) wählt B = USB-C-Zweig oder C = Koax | umgesetzt |
| Koax-Abschluss | ADI GMSL2-Leitfaden: SIOP 100 nF → Koax, SION 100 nF + 49,9 Ω → GND | C(m+1) 100 nF 50 V, R(m) 49,9 Ω an Pin 14; C(n+8/9) 100 nF wie bisher | bestätigt |
| Vorspannung Koax-Knoten | TI HD3SS3212: Koppel-C beidseitig → RBIAS 1 k | R(m+4) 1 kΩ an KOAX_SIG | bestätigt |
| Koaxleitung 50 Ω | JLC04161H-7628, L1 über In1 (h 0,21, εr 4,4) | 0,36 mm, unter dem FAKRA-Mittelpad In1-Aussparung (Bezug In2-GND), Sperrfläche F.Cu unter dem Buchsenkörper | bestätigt (Rechnung), Messung offen |
| Längen Koaxleitung | – | K1 48,6 / K2 60,2 / K3 71,8 mm (FAKRA → Koppel-C) | Dämpfung im Budget mitrechnen (ca. 0,1–0,2 dB/cm bei 3 GHz auf FR4 – **offen**, nicht gemessen) |
| Mehrere Umschalter in Reihe | TI: −0,8 dB (2,5 GHz), −1,4 dB (4 GHz) je Umschalter | USB-C-Weg 3 Umschalter (Kamera U5 + Haupt U24–U26 + U27–U29), Koax-Weg 2 | ca. 3 bzw. 2 dB vom Budget −21 dB (3 GHz) – **offen**, erst am Muster messbar |
| POC_12V (Entwurf 5b) | TPS61175 (SLVS892F): VREF 1,204–1,254 V, FREQ-Tabelle (80 k = 1,2 MHz), Soft-Start-Tabelle | 180k/20k → 12,29 V (max. 12,77 V); 82 k → 1,17 MHz; SS 100 nF → ca. 6,5 ms; EN/VIN an 5V_SYS | bestätigt (Rechnung) |
| Regelschleife TPS61175 | Datenblatt 8.2.2.10: RSENSE 40 mΩ, GEA 340 µS; Ausgang 3 × 22 µF/25 V (bei 12 V ca. 27 µF) | R235 6k8, C237 22 nF, C238 47 pF → fc ≈ 13 kHz (lastunabhängig), Nullstelle 1,06 kHz, RHPZ ≥ 53 kHz (0,57 A) bzw. 38 kHz bei 4,08 V | bestätigt (Rechnung), Sprungantwort am Muster messen |
| Strombelastbarkeit Wandler | Schalter-Grenze 3 A min.; Drossel Isat 6,5 A | Last 3 × 0,19 A (2 W) → Eingang 1,64 A, Spitze 1,8 A; eine Kamera an der eFuse-Grenze (0,34 A) → 2,2 A Spitze | bestätigt (Rechnung) |
| PWP0014K-Pad TPS61175 | TI-Landemuster: Kupfer 3,4 × 5, Lötstopp 2,6 × 2,59 (freiliegendes Pad 1,89–2,59 × 1,9–2,6) | eigener Footprint `…Mask2.6x2.59mm_ThermalVias`: Paste 4 × 1,15², 6 Wärmevias 0,6/0,3 bei y ±1,95 unter der Maske, GND-Fläche B.Cu 2,7 × 4,9 | bestätigt (Datenblatt) |
| Kurzschluss an POC_12V | Aufwärtswandler leitet über L15/D12 durch (keine Strombegrenzung im Pfad) | F1 4 A flink zwischen 5V_SYS und POC_VIN; Kurzschluss am Kabel begrenzen die eFuses | bestätigt; F1 löst erst bei mehreren A aus – kurzer 5V-Einbruch möglich |
| Diode D12 (Entwurf 5b) | B340A-13-F (Diodes, Datenblatt): 40 V, 3 A, VF ≤ 0,50 V bei 3 A, TJ −55…150 °C, RθJT 25 K/W, IR ≤ 20 mA bei 100 °C und 40 V | statt MDD SS34 (C8678, TJ nur bis 125 °C); gleiche Bauform SMA. Wärmesimulation Spitze + Koax bei 60 °C: 119 °C (ERGEBNISSE 4.1) | geändert 07.12.2026 |
| OVLO der eFuses | TPS25961: OVLO steigend 1,2–1,27 V, fallend 1,1–1,161 V | 220k/20k (1:12): aus über 14,9 V, wieder ein unter 13,6 V (≥ 12,96 V im ungünstigsten Fall) > höchstem POC_12V 12,77 V | bestätigt (Rechnung); vorher 100k/10k: Wiedereinschalten im ungünstigsten Fall erst unter 11,9 V |
| 560-nH-Drossel gegen eFuse-Grenze | LQW15CNR56J10D Nennstrom 300 mA (0,71 Ω); TPS25961 Grenze 0,34 A (ILIM 150 k, Entwurf 5b; vorher 0,52 A) | harter Kurzschluss: eFuse trennt in 5 µs; Teilüberlast 0,3–0,52 A bleibt stehen → Drossel bis ca. 0,19 W | **offen**: Kamerastrom am Muster messen; bei > 250 mA größere Drossel (0603) oder ILIM kleiner |
| Abschalten | eFuse EN = CAMk_KOAX_EIN (100 k nach GND); POC_12V folgt 5V_SYS (Wachhalter schaltet 5V_SYS ab, Q8 entfällt) | Koax ohne CM5-Befehl spannungsfrei; R(m+5) 100 k entlädt die Buchse | bestätigt |
| Umstecken unter Spannung | – | nicht abgesichert (Überschwingen an VBUS; 12 V an der Koaxbuchse) | **Regel: nur bei ausgeschaltetem Gerät umstecken** |
| Firmware (CM5) | MAX96724 DB S. 43; MAX96717-Errata | Kennung (ADC_IDk) erkannt → USB-C: KOAX_EIN low, TPS2051C ein, Steckerlage über CAMk_SEL suchen; sonst KOAX_EIN high, Link per CXTP auf Koax, RESET_ONESHOT; Errata 5 am Serialisierer | **offen** (Firmware) |
| Kameraplatine | Entwurf 2 | erkennt die Kabelart selbst (5 V an USB-C → STP, sonst Koax); Taster MFP3, LED MFP4 | bestätigt |
| Mikrofonleitung | J8 sitzt jetzt am Nordrand (x 99) | Audiogruppe starr mitverschoben, Leitung neu verlegt: J8 → R29/R80 und weiter zu C86/C87 auf F.Cu über der GND-Lage In1, MIC_BUCHSE und MIC_RING nebeneinander; die I2S-Leitungen auf B.Cu kreuzen nur (`ausgabe/ansicht_mikrofon.png`) | im Bild geprüft 07.12.2026 |


## 16. Layout-Regeln nach kicad-happy (07.12.2026)

| Punkt | Grundlage | Platine | Status |
|---|---|---|---|
| Keine Vias in oder an kleinen SMD-Pads | kicad-happy VP-001: Lot fließt beim Reflow in die Bohrung, Lötstelle verarmt | `routing_basis.PadSperre`: kein Via an Pads mit kleinster Seite < 2 mm (alle Netze), Stitching an keinem SMD-Pad; feste GND-Vias, wo danach kein Platz blieb (CM5-Stecker 3: Pins 313–337; C14 um 180° gedreht, Via am GND-Pad im Westen) | umgesetzt (beide Platinen) |
| Absichtliche Vias in Wärmepads | TI-Landemuster PWP0014K; Wärmepads von MAX96724/MAX96717/HD3SS3212/Audio-Codec = GND; kicad-happy TV-001 (Hauptplatine: nach der Via-Regel nur noch 1 Via unter dem MAX96724) | TPS61175: 6 Vias unter der Maske neben der Lötstopp-Öffnung (Kupferfläche 3,4 × 5). Hauptplatine, Stufe `routing_haupt.pad_vias` (seit 07.12.2026 vor dem Routing gesetzt und gesperrt, sonst belegt der Autorouter die Plätze): Vias in den Lücken zwischen den Pastenfenstern, also nicht unter der Lotpaste – U30 (MAX96724) 9 Vias, U13 und U24–U29 je 1. Kameraplatine MAX96717/HD3SS3212: Vias im Pad – etwas Lot fließt ab, beim MAX96717 (ca. 1 W) übliche Praxis | bewusst so; Temperaturen von U30 und Kamera-U1 am Muster prüfen; mehr Vias unter U30 nur mit dichterem Raster (dann unter der Paste) oder gefüllten Vias (JLC-Option) |
| Masse-Vias an den Eingangs-TVS | kicad-happy ES-002: lange Masseanbindung schwächt die Klemmung schneller Impulse | D1 (SMBJ40A an VIN_SCHUTZ) und D9 (SMBJ20A, mit D2 gegen KL30) je 3 GND-Vias direkt am Masse-Pad (`pad_vias`) | umgesetzt 07.12.2026 |
| Eingangs- und Bootstrap-Kondensatoren der Abwärtswandler | TPS62933-/TLV62569-Datenblatt (Layout): direkt an VIN/GND bzw. BST/SW; kicad-happy DC-001 | U6: C31 100 nF und C30 10 µF unmittelbar westlich an Pin 3/4, C32 östlich an Pin 6/5, SS und FB-Teiler am Baustein; U7/U8: C37/C40 direkt unter VIN (Pin 4); feste kurze Leitungen (`routing_haupt.fest_wandler`). Vorher 4–7 mm entfernt (U7/U8 hinter der Drossel). Die FB-Teiler von U7/U8 sitzen weiter ca. 7 mm entfernt (an R34 beginnt die feste GPS-Leitung); ihre Rückführungen laufen fest ca. 1 mm nördlich an der Drossel vorbei und zwischen den Pads der Ausgangskondensatoren C41/C38 (vorher legte Freerouting FB_3V3 zwischen die Drosselpads) | umgesetzt 07.12.2026; Ausgangswelligkeit am Muster messen |
| SSD-Zuleitung 3V3_M2 | M.2: 3,3 V ±5 %, bis 2,5 A Spitze; Messleitung des FB-Teilers darf keinen Laststrom führen | feste 0,8-mm-Leitung C36 → J5 Pins 70–74 südlich am Wandler vorbei (vorher floss der SSD-Strom über die 0,2-mm-Messleitung R30–C34) | umgesetzt 07.12.2026 |
| Kernspeisung MAX96724 | Datenblatt: VDD 0,95–1,05 V, bis ca. 0,7 A; VDD18 bis ca. 0,33 A; kicad-happy TW-001 | 1V0_GMSL/1V8_GMSL in der Netzklasse „Leistung“, verlegt mit 0,3 mm statt 0,15 mm: Abfall L7 → Kern bei 0,7 A 12,5 mV statt 27 mV, 1V8 14 mV bei 0,33 A (`simulation/spannungsabfall/bahn_abfall.py`) | umgesetzt 07.12.2026 |
| ESD-Schutz an Außenanschlüssen | kicad-happy IO-001/UC-002/ES-001 | J11–J16 (Kamera), J8 (Mikrofon), J4-VBUS | **umgesetzt in Entwurf 6**, siehe Abschnitt 17 (Kameraplatinen weiter offen) |
| Passmarken | kicad-happy FD-001 | Hauptplatine FID1–FID3 vorhanden; Kameraplatine keine (JLCPCB setzt sie bei Bestückung auf den Fertigungsrand) | bewusst so |
| Restring Via 0,45/0,25 = 0,1 mm | kicad-happy DFM-001/002 | wie seit Entwurf 1 | **vor der Bestellung im JLC-DFM-Check bestätigen**; sonst `VIA_D` 0,5 mm und neu verlegen |
| Leiterbreite 0,09 mm | kicad-happy DFM-001 (Hauptplatine) | Einschnürungen an Feinraster-Pads, im Generator auf 0,09 mm begrenzt | **vor der Bestellung im JLC-DFM-Check bestätigen** |
| Weitere kicad-happy-Befunde | `simulation/ERGEBNISSE.md` Abschnitt 6 | einzeln bewertet | siehe dort |

## 17. ESD-Schutz und USB 2.0 für den Bildschirm (Entwurf 6, 07.12.2026)

Datenblätter: `recherche/datenblaetter/TI_TPD4E05U06.pdf` (SLLSEG6), `ST_USBLC6-2.pdf`, `TI_TPS2051C.pdf` (SLVSAU6I, Familie TPS20xxC).

| Punkt | Grundlage | Platine | Status |
|---|---|---|---|
| ESD an den GMSL-Leitungen der USB-C-Buchsen | TPD4E05U06DQA: CL 0,5 pF typ. (2,5 V, 1 MHz), VRWM 5,5 V, IEC 61000-4-2 ±12 kV Kontakt / ±15 kV Luft, VClamp 14 V bei 5 A TLP, unidirektional; Pins 1/2/4/5 = Kanäle, 3/8 = GND, 6/7/9/10 = Durchleitung (Tab. 4-2) | D21–D23 je Buchse: Kanal 1/2 = B-Paar (RX2), 4/5 = C-Paar (RX1), in Durchgangsführung zwischen Koppel-C und Weiche 1 (U24–U26); Masse-Via nördlich zwischen den Kondensatorpaaren | umgesetzt; Dämpfung 0,24 dB, Reflexion −12,8 dB bei 3 GHz (ERGEBNISSE Abschnitt 7) – **am Muster Fehlerzähler prüfen** |
| Lage hinter statt vor den Koppel-C | Auftrag war „Buchsenseite“; dort hat RX1 auf L1 nur 0,87 mm zwischen Via und Koppel-C, und zwei Bausteine je Buchse hätten den Block um ca. 2,5 mm verlängert | wie an der Service-Buchse (TX-Dioden hinter den Koppel-C): Die Ladung fließt durch den 100-nF-Kondensator in die Diode | **Abweichung vom Auftrag, bewusst**; dafür Koppel-C C(n+3…6) jetzt 50 V (C307331): Stoß 12 V (8 kV) bzw. 22,5 V (15 kV) + Klemmspannung |
| ESD am Koax | wie oben; KOAX_SIG liegt über R(m+4) 1 kΩ auf 0 V, die Buchsenseite auf 12 V PoC | D24–D26: Kanal 1 = KOAX_SIG, Kanal 2 = KOAX_ABS (abgeschlossene SION-Seite, gleiche Last an beiden C-Eingängen), Kanäle 4/5 an GND; direkt über den C-Pins der Weiche 2. 1 kΩ sitzt jetzt östlich am Koppel-C, R(m) 49,9 Ω 2,5 mm weiter östlich | umgesetzt |
| Mikrofonbuchse J8 | USBLC6-2SC6: I/O1 = Pin 1/6, GND 2, I/O2 = 3/4, VBUS 5; 3,5 pF max., Leckstrom ≤ 150 nA, VBR ≥ 6 V, IEC 61000-4-2 Stufe 4 | D8 südlich der Buchse: Pin 1 = MIC_BUCHSE (Spitze), Pin 3 = MIC_RING, Pin 5 = MIC_BIAS (3,3 V, C86) | umgesetzt; Leckstrom gegen 2,2 kΩ Speisewiderstand belanglos |
| VBUS der Service-Buchse J4 | SMF5.0A wie Kameraplatine D1 (VRWM 5 V; Datenblatt am 07.12.2026 nicht neu abgerufen); an J4 liegt nur die Speisung des Rechners (≤ 5,5 V), das Gerät fordert über den FUSB302 keine höhere Spannung an | D11 (SOD-123F) an USB2_VBUS, Platz bei (12,65 / 31,1) | umgesetzt; ein fehlerhaftes Netzteil mit dauerhaft > 6,4 V würde die Diode überlasten (wie an der Kamera) |
| USB 2.0 Host 1 → J12 | Radxa-Pinliste (`radxa_cm5_pins.json`): J1 45 = USB20_HOST1_DP, 47 = USB20_HOST1_DM, bisher frei (Host 0 = M.2-E, OTG0 = Service) | Netze USB_H1_DP/DM an J12 A6+B6 / A7+B7; festes Paar 0,28/0,45 (`routing_haupt.usb_h1`), 99,0 mm, D+ = D−: ca. 75 mm auf L4 (Buchse → x 49 → hinter das PCIe-A-Band), dann 24 mm auf L1 unter dem Modul bis in die J1-Pads; ESD D27 (USBLC6-2SC6) ca. 18 mm hinter der Buchse über Stich-Vias, Klemmschiene an 5V_SYS | umgesetzt; **Device-Tree: USB-Host 1 einschalten** (offen, Firmware) |
| USB-Paar über Flächengrenzen | L4 bezieht sich auf In2: GND (bis y −13), 5V-Streifen, 3V3-Streifen (y −7,4…−3,1), GND (x < 37), 5V, 3V3 (y 18,6…22,9), 5V; das L1-Stück liegt über der durchgehenden GND-Lage | 6 Wechsel der Bezugsfläche auf den 75 mm L4 | **hingenommen** für 480 Mbit/s (alle Flächen sind über viele Kondensatoren mit GND verbunden); am Muster Verbindungsfehler/Neuaufbau im Kernel-Log beobachten |
| Offene Zweige an J12 | D+/D− liegen in beiden Stiftreihen; USB-Typ-C empfiehlt kurze Stiche | je nach Steckerlage ein offener Zweig bis ca. 5 mm (D+) bzw. 7,5 mm (D−) mit 1–2 Vias | für USB 2.0 unkritisch (Viertelwelle weit über 2 GHz) |
| VBUS an J12 nur über A9/B4 | USB-C-Stecker verbindet alle vier VBUS-Stifte; je Stift 1,25 A | A4/B9 offen (östlich der D+/D−-Stifte, nur über eine Kreuzung erreichbar); eigenes Symbol USBC_24 | bewusst; 2 × 1,25 A > Grenze des Schalters |
| VBUS-Schalter Kamera 2 | TPS2065C: 1 A, Grenze 1,3 / 1,55 / 1,8 A, EN aktiv high, SOT-23-5 wie TPS2051C (Tab. 5-2: 1 OUT, 2 GND, 3 FLT, 4 EN, 5 IN); TPS2051C: 0,5 A, Grenze 0,67 / 0,85 / 1,01 A | U22 = TPS2065CDBVR (C353882), U21/U23 bleiben TPS2051C | umgesetzt; Kurzschluss an Kamera 2 zieht bis 1,8 A aus 5V_SYS (vorher 1,0 A) |
| Leistung Kamera + Bildschirm | – | **nicht gerechnet**: Bildschirm, Mikrocontroller und Hinterleuchtung der neuen Kameraplatine sind noch nicht festgelegt | **offen**; 1 A / 5 W ist die Obergrenze für das Kamerakabel an „Kamera 2“ |

