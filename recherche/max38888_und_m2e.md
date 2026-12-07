# Recherche: MAX38888 (Superkondensator-Backup) und M.2-Key-E-Buchse (Stand 05.12.2026)

Quellen: Datenblatt MAX38888 Rev 5 (8/20), 16 S., LCSC-Kopie https://datasheet.lcsc.com/datasheet/pdf/449a073bc26c646d73b9b29831b17f32.pdf; LOTES-Zeichnung AP-APCI0147-P (LCSC C841646); Foxconn-Zeichnung 317-0000-2149 (LCSC C3020019); LCSC-JSON (wmsc.lcsc.com/ftps/wm/product/detail).

## A) MAX38888ATD+T (LCSC C2931491)

LCSC: 2053 Stk., 3,15 USD (1 Stk.), 2,68 USD (ab 10); Gehäuse TDFN-14-EP 3x3 (Maxim-Gehäusecode T1433+2C, Zeichnung 21-0137, Land Pattern 90-0063, S. 7). Betrieb -40..+125 C, theta-JA 41 C/W.

### Pinbelegung (S. 8)
| Pin | Name | Funktion |
|---|---|---|
| 1 | SYS | Systemschiene 2,5..5 V, 22 uF nach GND |
| 2 | NC | nicht verbunden |
| 3 | BKUPB | Open-Drain, low im Backup (FBS<0,5 V und FBCL>0,5 V); high bei FBCL<0,475 V oder FBS>0,56 V; Pullup extern |
| 4 | RDY | Open-Drain, high wenn Kappe voll (FBCH>0,5 V); low bei FBCL<0,475 V; Pullup extern |
| 5 | ISET | Stromeinstellung: Entladespitze = 50 kV/RISET (siehe unten) |
| 6 | FBS | SYS-Feedback (Teiler SYS-FBS-GND); Backup-Regelung auf 0,5 V x (1+Rtop/Rbot) wenn FBS<0,5 V |
| 7 | GND | Analogmasse |
| 8 | FBCL | CAP-Feedback oben; Preserve-Modus bei VFBCL<0,475 V |
| 9 | FBCH | CAP-Feedback unten; CAP lädt bis 0,5 V x (1+RCtop/RCbot) wenn VFBS>0,56 V |
| 10 | EN | Enable (high = an); wenn nicht getrieben an SYS |
| 11 | CAP | Superkondensator (0,8..5 V, Maximalspannung kleiner als VSYS) |
| 12 | LX | Induktivknoten, Spule 1,0..4,7 uH nach CAP |
| 13 | NC | nicht verbunden |
| 14, EP | PGND | Leistungsmasse; Exposed Pad intern mit PGND verbunden, mit mehreren (gekappten/kleinen) Vias auf Innenlage-GND, S. 15 |

### Typische Anwendung (Fig. 1, S. 2 und 10)
L1 1 uH zwischen CAP und LX; C2 22 uF an CAP; C1 22 uF an SYS; Superkondensator 10 F an CAP. CAP-Teiler: R3 (1,8 M, von CAP nach FBCL), R2 (402 k, FBCL nach FBCH), R1 (499 k, FBCH nach GND). SYS-Teiler: R6 (2,49 M, SYS nach FBS), R5 (499 k, FBS nach GND). R7/R8 je 1 M Pullups von RDY/BKUPB nach SYS. R4 = 20 k von ISET nach GND. EN an Freigabe oder SYS.

### Formeln (S. 10-11, 13-14)
- Max. Kappenspannung: R2+R3 = R1 x (VCAPMAX/0,5 - 1), R1 = 499 k empfohlen, 1 % oder besser.
- Min. Kappenspannung (Preserve): R3 = (R1+R2) x (VCAPMIN/0,5 - 1). Vorgabe: Boost-Tastgrad max. 80 %, daher VCAPMIN >= ca. 0,2 x VSYS.
- Backup-Spannung am System: R6 = R5 x (VSYSMIN/0,5 - 1), R5 = 499 k empfohlen.
- Entladestrom (Spitzenstrom in der Spule) = 2,5 A x 20 k/RISET; Ladestrom = 1/5 davon = 0,5 A x 20 k/RISET. RISET 20..100 k empfohlen. Bei 100 k Pflicht 4,7 uH (1 uH dort nicht unterstuetzt).
- Spule: 1..4,7 uH, 1 uH Standard; Saettigungsstrom muss > 2,5 A Spitze sein (Annahme: >= 3,5 A; LX-RMS max. 2,0 A, S. 3). Kondensatoren: 22 uF Keramik X5R/X7R an SYS und CAP (DC-Bias-Derating beachten, Spannungsklasse >= 10 V empfohlen - eigene Annahme).
- Kapazitaet: C = 2 x VSYS x ISYS x tBACKUP / ((VCAPMAX^2 - VCAPMIN^2) x eta) (S. 13).
- Pullups fuer RDY/BKUPB: 1 M nach SYS empfohlen.

### Wichtige Einschraenkungen fuer unseren Fall (VSYS = 5,0 V, 1 Zelle 2,7 V)
1. VSYS-Bereich 2,5..5,0 V (S. 3); Abs.-Max. an SYS/CAP/LX/EN +6 V. 5,0 V liegt genau am Limit, kein Spielraum fuer Buck-Toleranz/Ueberschwinger.
2. CAP-Maximum muss unter VSYS liegen; bei VSYS < VCAP startet das Geraet nicht (S. 11, "True Shutdown"). Also VSYS >= VCAP erforderlich, bei 2,7 V Zelle kein Problem. CAP-Bereich 0,8..4,5 V.
3. **Backup-Schwelle 4,6..4,8 V ist mit 5,0-V-Schiene NICHT machbar.** Das Laden beginnt erst, wenn VFBS > 0,56 V; Backup beginnt bei VFBS <= 0,5 V (S. 8, 11). Das ist ein festes Verhaeltnis 1,12. Die Backup-Spannung ist zugleich die Regelspannung im Backup. Beispiel 4,7 V (R6 = 4,22 M mit R5 = 499 k): Ladefreigabe erst bei ca. 5,3 V > 5,0 V, die Kappe wuerde nie geladen. Bedingung: 1,12 x VBackup < VSchiene_min (inkl. +-2 % Schwelle und Buck-Toleranz). Bei Schiene min. 4,85 V: VBackup <= ca. 4,3 V.
   - Beispiel 4,25 V: R6 = 3,74 M (E96), R5 = 499 k -> Backup 4,25 V, Ladefreigabe 4,76 V (knapp bei 4,85 V Schiene); sicherer 3,57 M -> 4,08 V / 4,56 V.
   - Wenn wirklich >= 4,6 V gefordert: nur mit hoeherer Quellspannung nicht moeglich (SYS max 5 V) -> Alternative: Schiene vom Buck auf ca. 4,9..5,0 V halten und Last toleriert 4,1..4,3 V (z.B. nachgelagerte LDO/Buck-Boost), oder anderer Baustein. Nicht verifiziert: ob die Hysterese real exakt wie spezifiziert ist (nur Pin-Text, keine Tabelle gesehen; Datenblatt-Kurven nicht ausgewertet).
4. Ladestrom: fest 1/5 des Entladestroms. 2,5 A Entladung (RISET = 20 k) -> max. 0,5 A Ladung (Spulenspitzenstrom). 0,5..1 A Ladung ist nicht erreichbar; 1 A Ladung wuerde 5 A Entladespitze brauchen (ausserhalb Spezifikation, RISET < 20 k nicht empfohlen). Die 2,5 A sind Spitzenstrom in der Spule, der mittlere Ausgangsstrom im Boost ist deutlich kleiner (grob Iout ~ Ipeak/2 x VCAP/VSYS x eta; eigene Abschaetzung, nicht aus dem DB), bei 2,5 V Kappe und 4,25 V Ausgang ca. 0,6..0,7 A.
5. Beim ersten Anlegen von VSYS Kappe auf 2,7 V laden, damit Backup aktiv wird (S. 10, Datenblatt-Text; der genaue Zusammenhang ist unklar, unverifiziert).

### Vorschlag Bauteilwerte (eigene Rechnung nach Datenblattformeln)
- VCAPMAX 2,6 V (Zelle 2,7 V mit Reserve): R1 = 499 k, R2 = 365 k, R3 = 1,74 M -> VCAPMAX = 0,5 x (1+2105/499) = 2,61 V; VCAPMIN = 0,5 x (1 + 2 x 1740/864)... = 1,51 V (Preserve-Eintritt 0,475/0,5 davon).
  (Das Datenblattbeispiel mit 402 k/1,8 M ergibt 2,71 V = Zellennennspannung, daher bewusst reduziert.)
- ISET: R4 = 20 k (2,5 A / 0,5 A), 1 uH, Isat >= 3,5 A, DCR klein.
- SYS: R5 = 499 k, R6 = 3,57..3,74 M (siehe Punkt 3). EN an SYS. R7/R8 1 M nach SYS.
- 10..25 F Zelle: Energie E = 1/2 C (2,6^2-1,5^2): 10 F -> 22,5 J.

### KiCad-Footprint
Datenblatt enthaelt keine Package-Zeichnung (nur Verweis auf 21-0137 / 90-0063; Wert nicht verifiziert). Vorschlag aus der KiCad-Bibliothek: `Package_DFN_QFN:TDFN-14-1EP_3x3mm_P0.4mm_EP1.78x2.35mm` (Raster 0,4 mm, EP 1,78 x 2,35; Variante `_ThermalVias` vorhanden). Raster 0,4 mm und EP-Groesse gegen Maxim 21-0137 / 90-0063 pruefen (nicht verifiziert, aus Wissen zum T1433+2C). EP = PGND (Pin 14 + EP verbinden).

## B) M.2 Key E, 2230, 0,5 mm, SMD
Referenz-Footprint (KiCad, TE_M.2_E_2x38-1MP_P0.5mm): Pads 0,30 x 1,55 mm, Reihen bei y = +-3,775 mm (Reihenabstand 7,55), Pin 1 bei x = -9,25, Pin 2 bei -9,0, Pin 75 bei +9,25, Pins 24..31 (Kodierung) fehlen (67 Kontakte); NPTH Ø1,1 bei x=-10 und Ø1,8 bei x=+10 (beide y=1,5); zwei Metall-Haltepads "MP" 1,2 x 2,75 bei x = +-10,35, y = -3.

| | LOTES APCI0147-P001A | Foxconn AS0BC21-S30BE-7H |
|---|---|---|
| LCSC | C841646 | C3020019 |
| Lager / Preis (05.12.2026) | 1109 Stk.; 0,60 USD (1), 0,485 (10), 0,427 (30), 0,369 (100) | 6038 Stk.; 0,379 USD (1), 0,303 (10), 0,271 (30), 0,230 (100) |
| Typ | M.2 Key E, 67 P, SMD, abgewinkelt | M.2 Key E, 67 P, SMD, abgewinkelt (Key-Buchstabe E im Teilenamen) |
| Bauhoehe | 2,05 mm Gehaeuse (LCSC), Zeichnung "H2.3"; Stapel Board-Oberseite bis Modul-Oberseite 2,45/2,60/2,75 mm je nach Bauteilhoehe 1,2/1,35/1,5 | Teilenummer "30 = 3,0 mm Hoehe", Zeichnung 3,2 max; Modul-Oberseite max. 3,55/3,70/3,85 (Typ S1/S2/S3) |
| Pads | 0,28 x 1,55, Raster 0,5, Reihen 6,05/3,05 zum Loch -> deckt sich mit +-3,775 und Loch y=1,5 | 0,30 x 1,55, Raster 0,5, Reihen 5,275/2,275 zum Loch (= 7,55 Reihenabstand, Loch y=1,5) |
| Loecher | Ø1,2 (Pin-2-Seite) und Ø1,7, 20,0 mm Abstand | Ø1,10 und Ø1,60, 20,0 mm Abstand |
| Haltepads | keine SMD-Metalllaschen (Tab: WITHOUT) | 2 Metalllaschen 1,2 x 2,75 bei +-10,35 -> identisch zu KiCad "MP" |
| Footprint-Match | Pads/Reihen/Loecher gleich; MP-Pads im KiCad-Footprint ueberfluessig (unbelegt lassen) | bestes Match, alle Masse stimmen (Pad 0,30; MP 1,2 x 2,75 @ 10,35) |

Anmerkungen: Die LOTES-Zeichnung listet P007A/P008A, nicht P001A (Variante nicht belegt, unverifiziert). Ob Foxconns Buchse mit 3,0 mm Hoehe fuer das Gehaeuse zu hoch ist, vom Aufbau abhaengig (Bauhoehe unverifiziert; Zeichnung sagt "Mid-/Top-Mount" nicht explizit). Weitere Kandidaten (XKB X1302WVS-..., TE 2199119-x) nicht geprueft (LCSC-Suche ueber API gesperrt).

**Empfehlung:** Foxconn AS0BC21-S30BE-7H (C3020019) wegen identischer Pad- und Haltepad-Geometrie zum TE-Footprint, guenstiger und mehr Lager; falls niedrige Bauhoehe wichtig: LOTES C841646 (MP-Pads weglassen).

### Abstandshalter / Mutter
Nicht gefunden: LCSC-Suche liefert Zugriffsfehler, Web-Suche ohne konkrete Teilenummer. Anforderungen: SMD-Abstandshalter/Mutter M2-Gewinde, Aufnahme fuer Karte mit Ø3,5-Loch (2230, Loch 3,5 mm, 1,0/3,8 mm vom Kartenrand, Foxconn S. 2), Oberkante auf Hoehe der Kartenunterseite (LOTES S. 2: 0,80 +-0,08 mm Kartenabstand zur Leiterplatte, Deutung unverifiziert; Foxconn: Hoehe passend zu 20-Grad-Einsteckwinkel). Auf LCSC Kategorie "Board Spacers, Standoffs" (https://www.lcsc.com/category/218.html) nach SMD-Typ mit M2-Gewinde und passender Hoehe suchen; Standoff-Loch im Footprint: 4,2 mm Ø-NPTH/Pad Ø6,5 (Foxconn S. 3, "Ø4,20 / Ø6,50" bei x=0, y ca. +8,4, 28,25 mm Abstand fuer 2230 = DIM.P).
