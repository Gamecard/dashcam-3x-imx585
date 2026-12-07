# Simulationen der Dashcam-Hauptplatine und Kameraplatine (Stand 07.12.2026, Hauptplatine Entwurf 6)

Alle Modelle sind Näherungen (2D-Feldlöser, gemittelte ngspice-Verhaltensmodelle). Bauteilwerte stammen aus dem Code
(`pcb/hauptplatine/generator/teile_haupt.py`, `pcb/kamera/generator/kamera.py`), nicht aus KONZEPT.md oder TEILELISTE.md, die abweichen
(siehe 2.8). Mit **ANNAHME** markierte Zahlen stehen nicht im Code und sind nicht am Datenblatt geprüft. Alles unter „Vorschlag“ ist
**offen, Nutzerentscheidung**. Seit Entwurf 2 sind die freigegebenen Vorschläge (LT8645S, 3V3_AO-ODER, Lüfterschalter, 25 F, Wärmepad, UVLO 4,39 V) umgesetzt und alle Abschnitte auf der Platine Entwurf 2 neu gerechnet.

Aufbau: `impedanz/` (Feldlöser, Läufe), `einschalten/` (Modell `modell.py`, Szenarien `lauf.py`, Load Dump `lastabwurf.py`,
Rohwerte `ergebnis.json`, `lastabwurf.json`, Netzlisten/Logs/Bilder in `lauf/`).
Abschnitt 3 (Spannungsabfall, `spannungsabfall/`) und 4 (Wärme, `waerme/`) sind nach dem Routing gerechnet (Stand 05.12.2026, geroutete Platine `dashcam-haupt.kicad_pcb`, nur gelesen).
**Neu am 07.12.2026 (Entwurf 5b):** Abschnitt 3.3 und 4.1 (Spannungsabfall und Wärme der vergrößerten Platine mit Koaxspeisung),
**Neu am 07.12.2026 nachmittags (Entwurf 6):** Abschnitt 7 (ESD-Dioden: Dämpfung/Reflexion) und 3.4/4.2/6.3 (Nachrechnung auf der neu verlegten Platine).
Abschnitt 5 (Koaxspeisung, quasistatisch und ngspice), Abschnitt 6 (automatische Prüfung beider Platinen mit kicad-happy).

## 1. Leitungsimpedanz (`impedanz/`, eigener 2D-Feldlöser, Genauigkeit etwa ±5 Ω)

Stackup JLC04161H-7628: Prepreg 0,2104 mm, εr 4,4, Außenlage 35 µm Kupfer, Lötstopplack 15 µm über Kupfer (εr 3,8).
Außenlage mit Bezug auf die Nachbarlage (L1 über L2 = GND, L4 über L3). Das Modell kennt keine Unterbrechungen der Bezugsfläche.
Gerechnet wird mit **Mittenabstand** (Achse zu Achse), Spalt = Mittenabstand − Breite. Spanne = andere Kupferdicke (45 µm) bzw. ohne Lack.

| Paar | Breite / Mittenabstand | Ziel | Ergebnis (Spanne) | Bewertung |
|---|---|---|---|---|
| Haupt MIPI-CSI | 0,20 / 0,45 | 100 Ω ±10 % | **113 Ω** (111–123) | zu hoch (+13 %) |
| Haupt GMSL2 | 0,20 / 0,45 | 100 Ω (Kabelpaar ~90 Ω) | **113 Ω** (111–123) | +13 % zu 100 Ω, +26 % zum Kabel |
| Haupt PCIe | 0,25 / 0,45 | 85 Ω ±15 % (72–98) | **99 Ω** (97–107) | knapp über der Grenze (+16 %) |
| Haupt USB | 0,25 / 0,45 | 90 Ω | **99 Ω** (97–107) | +10 %, grenzwertig |
| Kamera MIPI (36 mm) und GMSL2 (5 mm) | 0,20 / 0,50 (Spalt 0,30, `routing_kamera.py`) | 100 Ω | **117 Ω** (115–126) | +17 %, GMSL-Stück nur 5 mm lang |
| Kamera, 8,5 mm CSI nahe Chip | 0,20 / 0,35 | 100 Ω | 101 Ω | passt |

Breite für den Sollwert (Mittenabstand bleibt, Kupfer 35 µm, mit Lack):

| Ziel | Mittenabstand 0,45 | Mittenabstand 0,50 (Kamera) |
|---|---|---|
| 100 Ω (MIPI, GMSL2) | **0,246 mm** (Spalt 0,20) | **0,264 mm** |
| 90 Ω (USB, GMSL2 im Kabel) | **0,285 mm** | 0,307 mm |
| 85 Ω (PCIe) | **0,304 mm** | 0,329 mm |

Alternativ Breite behalten und Abstand ändern: 0,20 mm breit braucht für 100 Ω Mittenabstand **0,345 mm**;
0,25 mm breit braucht für 90 Ω **0,385 mm**, für 85 Ω **0,355 mm**.

Stand nach dem Routing: Die Paarbreiten sind inzwischen umgesetzt (MIPI/GMSL 0,25 mm, PCIe 0,30 mm, USB 0,28 mm bei 0,45 mm Mittenabstand;
an Pinreihen und Via-Rastern kurze Engstellen mit 0,20/0,25 mm). Die Tabelle oben und die Bewertung darunter gelten für den früheren Stand 0,20/0,25 mm.
Nicht neu gerechnet.

Bewertung und Vorschläge (offen, Nutzerentscheidung):
- Die Hauptplatine liegt mit allen Paaren 10–15 % über dem Ziel, weil der Mittenabstand 0,45 mm gewählt wurde (Spalt 0,25 mm).
  Für MIPI/GMSL2 würde 0,25 / 0,45 schon 99 Ω geben. Das ändert Raster und Platz im Routing (`W_MIPI`, `W_GMSL` in `routing_haupt.py`), solange das Routing läuft.
- 113–117 Ω ist für kurze CSI-Strecken bis 2,5 Gbit/s kein Ausschlusskriterium (Reflexion ca. 6–8 %), für GMSL2 mit 6 Gbit/s und
  −21 dB Kanalbudget ist jede Fehlanpassung ein Verlust. Das Kabelpaar (~90 Ω) wird mit 113 Ω auf der Platine zusätzlich fehlangepasst.
- Mit JLC-Impedanzkontrolle bestellen: JLC gleicht dann die Breite am echten Aufbau an. Die Rechnung hier ist nur Vorabschätzung.
- Nicht geprüft: Bezugsfläche der Hauptplatine (Routing läuft) und Lagen mit 5V_SYS statt GND als L3 (wirkt als Wechselstrom-Masse, gleiche
  Impedanz, solange die Fläche durchgehend ist). Kameraplatine (nur gelesen): unter den Paaren GND bei 98 % der Länge, 2,2 mm ohne Fläche.
- Kommentar in `dashcam_haupt.py:436` „6 Lagen (geplant)“ passt nicht zum 4-Lagen-Stackup im Code und in UEBERGABE.md (siehe 2.8).

Dateien: `impedanz/lauf.py` (Ist-Werte, Kurven), `lauf2.py` (Abstand bei fester Breite), `kurve.py` (Sollbreiten, `impedanz.png`),
`geo_kamera.py` (liest Kameraplatine, nur lesend). Ergebnisse `lauf.json`, `lauf2.json`, `breiten.json`. Plausibilität des Lösers:
50-Ω-Einzelleitung 0,36 mm gibt 52,7 Ω.

## 2. Einschalten (`einschalten/`, ngspice, gemittelte Reglermodelle)

Stand Entwurf 4 (06.12.2026): Szenarien A–G und der Load Dump mit dem neuen Eingang neu gerechnet (`ergebnis_e4.json`); die Pufferzeiten in 2.3
(Szenario H) stammen aus Entwurf 2 (`ergebnis.json`) – der Eingang ist dort nach dem Ausfall getrennt und spielt keine Rolle.
Modell: Quelle (Batterie + Kabelbaum 0,08 Ω / 3 µH, ANNAHME) → Eingangsschalter LTC4368-1 mit Q1/Q7 und R16 (24 mΩ, 32 ms Einschaltverzögerung, siehe 2.5)
→ 3 × 4,7 µF X7S + 2 × 22 µF Hybrid → **LT8645S** (4,86 V, 8 A, UVLO **4,62 / 4,41 V** mit R11/R12 243k/68k) → 5V_SYS mit **MAX38888** + **25-F-Zelle** (Backup-Regelung 4,08 V, Laden ab 4,57 V,
Preserve 1,43 / 1,51 V) → **TPS62933** 3V3_M2 (3,31 V, Soft-Start 3,2 ms), **TLV62569** 3V3_SYS, 3V3_WLAN (EN vom CM5), 1V0_GMSL, 1V8_GMSL,
3 × **TPS2051C** + Kabel zu den Kameras, Lüfter über Q5 schaltbar.

Annahmen (nicht im Code): LT8645S Soft-Start 5 ms (C14 10 nF), Wirkungsgrad 93 %, mittlere Stromgrenze 9,5 A (Datenblatt 8,5–13,5 A Schaltergrenze); MAX38888 **Mittel**entladestrom an
der Kondensatorseite 2,0 A (Spule 2,5 A Spitze minus halbe Welligkeit), Laden 0,4 A, ESR der Zelle 30 mΩ; TPS62933-UVLO 3,7 / 3,4 V.
Lasten: CM5 Boot 3 W, Aufnahme 8 W, Spitze 12,5 W (2,5 A); SSD 0,3 A Ruhe, 2,5 A Spitze (3,3 V); WLAN 0,35 A, Spitze 1,0 A; Kamera 1,5 W (Spitze 2,0 W)
mit Kabel 0,35 Ω (2 m) bzw. 0,80 Ω (5 m); MAX96724 über 1V0/1V8 0,75 / 0,33 A; 3V3_SYS 0,25 A; Lüfter 0,2 A. Reihenfolge der Freigaben
(CM5 nach 250 ms, Kameras 400/450/500 ms, WLAN 550 ms) ist Annahme, die Wachhalter-Firmware gibt es noch nicht.

### 2.1 Einschaltstrom und Hochlauf (Szenario A–E, Bilder `lauf/A_…png`)

| Fall | Ergebnis |
|---|---|
| 12,6 V anlegen (Flanke 1 ms), Kondensator leer | Der Eingangsschalter wartet 32 ms, dann Hochlauf mit ca. **1,0 A** Spitze; 5V_SYS > 4,5 V nach **39,9 ms**, 3V3_SYS/1V0/1V8 nach 38,5 ms, 3V3_M2 nach 41,9 ms |
| 9 V / 14,4 V (Lichtmaschine) | Zeiten wie oben (40,1 / 39,8 ms); Eingangsspitze im Betrieb 5,3 A / 3,1 A |
| Stecker hart gesteckt (20-µs-Flanke) | **1,0 A** (Entwurf 2: 18,5 A): der Schalter ist beim Stecken noch offen und fährt dann weich hoch; VIN_SCHUTZ schwingt nicht über |
| Kondensator voll beim Anlegen | MAX38888 stützt 5V_SYS beim Hochlauf auf 4,08 V, bis der Buck startet. Ob der echte Baustein das tut, ist offen |
| Kondensator leer, Erstanschluss | Vollladen 25 F mit 0,4 A dauert **ca. 160 s** (25 F · 2,6 V / 0,4 A); erst danach gilt die Haltezeit aus 2.3 |

Reihenfolge: 3V3_SYS, 1V0, 1V8 (hängen direkt an 5V_SYS, EN = 5V_SYS) laufen schon bei ca. 3,3 V auf 5V_SYS an, dann 3V3_M2 (EN offen), dann 5V_SYS voll.
3V3_M2 ist **nicht** vom CM5 geschaltet (anders als in einem früheren Entwurf). Alles ist nach 42 ms da, die CM5-Freigabe erfolgt später per Firmware.
MAX96724 bekommt 1V0/1V8 ab ca. 38 ms, VDDIO (CM_1V8) erst nach dem CM5-Start: **offen**, ob das Datenblatt eine Reihenfolge verlangt.
Wenn CM5, Kameras, WLAN und MAX96724 alle gleichzeitig 20 ms nach dem Anlegen freigegeben werden (Szenario B): unkritisch, 5V_SYS bleibt bei 4,86 V.

### 2.2 Last und Reserve (Spitze = CM5 12,5 W, SSD 2,5 A, WLAN 1 A, 3 Kameras gleichzeitig)

| Größe | Aufnahme (8 W CM5, 3 Kameras à 1,5 W) | alle Spitzen gleichzeitig | Grenze | Reserve |
|---|---|---|---|---|
| 5V_SYS-Strom (Wandlerausgang) | 4,0 A | **7,3 A** (Kameras 2 W am langen Kabel: **7,7 A**) | LT8645S 8 A Nennstrom | Aufnahme 4 A; Spitze **0,3–0,7 A** |
| 5V_SYS in der Spitze | 4,86 V | **4,86 V** (vorher mit TPS54560B: Einbruch auf 3,3 V) | CM5 ≥ 3,6 V | ausreichend |
| Eingangsstrom bei 12,6 V | 1,6 A | 3,1–3,3 A | Sicherung 5 A in KL30 (extern) | 1,7 A |
| Eingangsstrom bei 9 V | 2,3–2,5 A | **4,5–4,7 A** | 5 A | knapp |
| Eingangsstrom bei 8 V | 2,9 A | **5,4 A** | 5 A | **überschritten** (träge Sicherung hält kurze Spitzen) |
| 3V3_M2 (SSD-Spitze 2,5 A) | – | 2,5 A, 3,31 V | TPS62933 3 A | 0,5 A (17 %) |
| WLAN 3,3 V | – | 1,0 A | TLV62569 2 A | 1,0 A |
| Kamera (am Kabelende 4,5–4,7 V) | 0,32–0,33 A | 0,45 A (2 W), 4,46 V am 5-m-Kabel | TPS2051C 0,5 A | 0,05–0,18 A |

Mit dem LT8645S ist die Lastspitze kein Problem mehr. Offen bleibt nur die Eingangssicherung bei niedriger Bordspannung (8–9 V, alle Spitzen gleichzeitig): 6,3-A-Sicherung oder Lastspitzen in der Firmware staffeln.

### 2.3 Pufferzeit nach KL30-Ausfall (Szenario H, Bilder `lauf/halten.png`, `lauf/halten_verlauf.png`)

Stand 05.12.2026 spät nachts: Superkondensator **25 F** (Ø 16 × 26, ESR 30 mΩ). Der Puffer ist jetzt mit der **Datenblattkurve des MAX38888** gerechnet:
„ISYS max über VCAP“ (toc12, VSYS 4,2 V, 3 % Regelung, aus dem Bild abgelesen): VCAP 2,5 V → 0,83 A, 2,0 V → 0,45 A, 1,5 V → 0,10 A.
RISET 20 kΩ ergibt laut Datenblatt 2,5 A Spitzenstrom in der Spule (min 2,0 A), Laden 0,5 A. Quelle: `recherche/` bzw. Datenblatt S. 6 und S. 9/10.
Haltezeit = Zeit, bis 5V_SYS erstmals unter 3,6 V fällt. Last konstant an 5V_SYS, Zelle voll (2,6 V).

| Last an 5V_SYS | 25 F | 20 F (−20 % Toleranz) | altes Modell (Mittelstrom 2,0 A, zu optimistisch) |
|---|---|---|---|
| 1,0 W | **37 s** | 30 s | – |
| 1,5 W | **21 s** | 17 s | – |
| 2,0 W | **12 s** | 9,9 s | 24 s |
| 3,0 W | **2,8 s** | 2,3 s | 13 s |
| 3,5 W und mehr | **sofort** | sofort | 4 W: 3,7 s |

- Der MAX38888 liefert bei 4 V Ausgang nur ca. **3,4 W bei voller Zelle**. Mit sinkender Zellenspannung wird es weniger: bei 2,1 V noch ca. 2 W.
  Mehr Kapazität verlängert die Zeit nur bei kleiner Last.
- **Folgerung:** Beim KL30-Ausfall muss die Last sofort auf **≤ 2 W** sinken. Dazu Lüfter (Q5), Kameras (TPS2051C), WLAN und MAX96724 abschalten, die SSD nur noch zum Abschließen benutzen. Dann bleiben ca. 12 s.
  Ob der CM5 mit SSD beim Herunterfahren unter 2 W bleibt, ist offen und muss gemessen werden.
- Wenn das nicht reicht, hilft nur ein stärkerer Puffer-Wandler (Nutzerentscheidung). Mehr Kapazität am MAX38888 bringt dann nichts.
- 3V3_AO hängt über D4 an 5V_SYS. Der Wachhalter läuft, solange der Puffer hält (analytisch).

### 2.4 Einbruch durch Anlasser / Bordnetz (Szenario F)

Der LT8645S schaltet jetzt erst unter **4,41 V** ab (typisch; Streuung der EN-Schwelle 4,14–4,69 V) (vorher 5,64 V bzw. mit TPS54560B 6,92 V). Bis dahin regelt er 5V_SYS weiter bzw. läuft in die Sättigung.

| Fall | Ergebnis |
|---|---|
| 12,6 → 9 V, 1 s (Park) | kein Eingriff, Zelle wird weiter geladen |
| Parkmodus auf 6 V, 100 ms / 1 s / 3 s | 5V_SYS bleibt bei 4,86 V, kein Puffereinsatz |
| **Aufnahme auf 6 V, 100 ms / 1 s** (z. B. Start-Stopp) | 5V_SYS bleibt bei **4,86 V**, Eingangsstrom 3,8 A. Vorher (UVLO 5,64 V): 5V_SYS pendelte 2,9–4,0 V, **CM5-Neustart**. Darum R12 49k9 → 68k geändert |
| Aufnahme auf 5 V, 100 ms | 5V_SYS sinkt auf 4,17 V (Wandler gesättigt), CM5 läuft weiter, Eingangsstrom 4,4 A |
| Aufnahme auf 4,5 V, 100 ms | Am Wandlereingang (Kabelbaum 0,08 Ω) unter 4,41 V → Abschaltung. Der Puffer trägt die ≈ 20 W nicht (Grenze ≈ 3–4 W), 5V_SYS fällt auf 2,2 V, **CM5-Neustart** |

Kaltstart-Profile nach ISO 16750-2 (bis 4,5 V, 15 ms bis einige 100 ms) werden während der Aufnahme also nur bis ca. 5 V überbrückt. Darunter hilft nur ein stärkerer Puffer.
3V3_AO hängt über D4 jetzt auch an 5V_SYS und fällt bei Einbrüchen nicht mehr aus (analytisch, die Diode ist im Modell nicht enthalten).

### 2.5 Eingangsschutz: Load Dump, Impulse, Spannungsstufen, Stabilität (`lastabwurf.py`, `impulse.py`, Stand Entwurf 4)

**Eingang seit Entwurf 4:** D2 SMBJ100A + D9 SMBJ20A gegeneinander (positiv ab 111 V, negativ ab 22–26 V) → LTC4368-**1** mit Q1/Q7
BSC093N15NS5 (150 V) Rücken an Rücken → R16 3 mΩ (Abgriff über R18/R19 direkt an den Pads) → VIN_SCHUTZ mit D1 SMBJ40A, 3 × 4,7 µF
Keramik und **2 × 22 µF Hybrid-Polymer** (C4/C13). VIN-Pin über R5 470 Ω mit D7 SMBJ58CA, Gate-Glied R28 22 k + C26 4,7 nF.
Der LTC4368 trennt über 40 V und unter 4 V in 2–7 µs und schaltet 32 ms nach Rückkehr ins Fenster weich wieder ein.
Beim Load Dump nimmt **kein Bauteil Energie auf**: KL30 steht auf der Lichtmaschinenspannung, die FETs sperren.

**Was die Prüfung gegen das Datenblatt am 06.12.2026 an Entwurf 3 gefunden hat (und Entwurf 4 behebt):**

| Mangel in Entwurf 3 | Folge | Abhilfe in Entwurf 4 |
|---|---|---|
| VIN-Pin hinter 1,5 kΩ mit 100 nF und Klemme auf −34 V; KL30 selbst durfte bis −119 V gehen | Bei negativem Eingang legt der Baustein das Gate an den **VIN-Pin**. Bleibt der Pin bei −34 V stehen, während KL30 (und der Source-Knoten) tiefer geht, liegen bis ca. 85 V zwischen Gate und Source: Q7 schaltet ein statt zu sperren, das Gate-Oxid (±20 V) wird zerstört. Datenblatt-Grenze für VIN und GATE: −40 V | KL30 wird direkt am Stecker auf −22…−32 V geklemmt (D9), der Pin folgt über 470 Ω ohne Kondensator; VGS von Q7 bei Verpolung ≤ 0,8 V |
| Variante -2 (Rückstromschwelle −3 mV = 0,2–1 A) | Jede schnelle Stufe im Bordnetz ab ca. 0,5 V nach unten treibt kurz Strom zurück → Abschaltung; bis die FETs wieder leiten (≈ 0,5 ms), ist VIN_SCHUTZ leer → **CM5-Neustart während der Aufnahme** | Variante -1 (−50 mV = 14–19 A): löst erst bei einer 6-V-Stufe mit 1-µs-Flanke aus |
| Nur 14 µF Keramik hinter dem Schalter | (1) Eingangsfilter aus Kabel (3 µH) und Keramik schwingt gegen den Wandler als Konstantleistungslast auf: bei 6 V Bordspannung ab ca. 25 W instabil. (2) Impuls 1 zieht in den 2–7 µs bis zum Abschalten VIN_SCHUTZ auf −1,1 V (13 A durch D1) | 2 × 22 µF Hybrid-Polymer: stabil bis 6 V / 40 W, VIN_SCHUTZ bleibt ≥ 0 V |
| SENSE/VOUT irgendwo an den Kupferflächen angeschlossen | Kupfer zwischen Abgriff und Messwiderstand zählt mit (bis ca. 20 % Fehler) | eigene Netze über 0 Ω direkt an den Pads von R16 |
| Schutzschalter 5 mΩ = 8–12 A | größter Betriebsstrom (6 V, 40 W) 7,2 A: nur 10 % Abstand | 3 mΩ = 13–20 A |
| Kein Kondensator am Gate | VIN_SCHUTZ folgt dem Gate (Sourcefolger); ohne Gate-Kondensator steigt es in µs, der Ladestrom der Kondensatoren kann den Schutzschalter auslösen | 22 k + 4,7 nF wie im Datenblatt: 7,4 V/ms, Ladestrom 0,25–0,75 A |
| C2 (KL30) nur 100 V | KL30 erreicht 101 V (Load Dump) bis 125 V (Impuls 2a) | 200 V |

**Load Dump (Gesamtmodell `lastabwurf.py`, Last ca. 3,5 W an 5V_SYS):**

| Impuls | KL30 max | VIN_SCHUTZ max | Q1 U_DS max | TVS-Energie | Eingang getrennt | 5V_SYS min |
|---|---|---|---|---|---|---|
| 24 V Fremdstart | 24 V | 24 V | 0 | 0 | nein | 4,86 V |
| 35 V / 1 Ω / 400 ms (Prüfung B, zentral unterdrückt) | 34,8 V | 34,8 V | 0 | 0 | nein | 4,86 V |
| 79 V / 0,5 Ω / 400 ms | 79 V | 39,9 V | 75 V | 0 | 192 ms (davon 32 ms Wartezeit) | 2,89 V |
| 87 V / 2 Ω / 400 ms | 87 V | 39,5 V | 83 V | 0 | 212 ms | 2,89 V |
| 87 V / 0,5 Ω / 40 ms | 87 V | 39,5 V | 83 V | 0 | 56 ms | 2,91 V |
| **101 V / 0,5 Ω / 400 ms (härteste Ecke Prüfung A)** | 101 V | 39,5 V | 97 V | **0** | 243 ms | 2,88 V |

**ISO 7637-2 und Load Dump, nur Eingangsteil, fein aufgelöst (`impulse.py`, Prüfleitung 0,5 µH, Last 9 W):**

| Impuls | KL30 | Q1 / Q7 U_DS max | VIN-Pin | VIN_SCHUTZ | TVS am Eingang | Schalter |
|---|---|---|---|---|---|---|
| 1: −150 V / 10 Ω / 2 ms (Abschaltzeit 2,7 µs und 7,4 µs gerechnet) | **−31 V** (Grenze −40 V) | 14 / 35 V | −30 V, VGS Q7 ≤ 1,7 V | bleibt ≥ 0 V | 10 A, 0,13 J je Impuls | aus für die Impulsdauer + 32 ms |
| 2a: +112 V / 2 Ω / 50 µs | 41 V bzw. 93 V nach dem Abschalten | 73 / 4 V | ≤ 65 V | ≤ 27 V | 0 | Strom 53 A für µs: je nach Exemplar löst der Schutzschalter aus (dann 55 ms + 32 ms getrennt) oder der Impuls läuft durch |
| Load Dump 101 V / 0,5 Ω / 400 ms | 101 V | 100 / 2 V | 64,7 V (D7: 5 W Spitze, 0,22 J; R5: 0,08 J) | ≤ 40,1 V | 0 | 242 ms getrennt |

**Schnelle Stufe nach unten am Sicherungskasten (über 3 m Leitung, Last 0,67 A, Flanke 1 µs):**

| Stufe | Rückstrom durch den Schalter | LTC4368-2 (0,2–1 A) | LTC4368-1 (14–19 A) |
|---|---|---|---|
| −0,5 V | 0,85 A für 26 µs | löst aus | läuft durch |
| −2 V | 5,4 A | löst aus | läuft durch |
| −3 V | 8,4 A | löst aus | läuft durch |
| −6 V | 17,6 A | löst aus | löst aus (so steile 6-V-Flanken hat ein Anlasser nicht) |

**Eingangsfilter gegen den Wandler (Lastsprung 50 → 100 %, Wandler als Konstantleistungslast mit 40 kHz Bandbreite):**

| Bordspannung, Last | nur 14 µF Keramik (Entwurf 3) | mit 2 × 22 µF Hybrid (Entwurf 4) |
|---|---|---|
| 8 V, 25 W | klingt ab | – |
| 6 V, 25 W | **schwingt dauerhaft** (13 V Spitze-Spitze im Modell) | – |
| 6 V, 40 W (Wandler voll ausgelastet) | schwingt dauerhaft | klingt ab, VIN_SCHUTZ ≥ 4,5 V |

- Grenzen: FET 150 V, VIN-Pin/GATE −40…100 V (SHDN ≤ 80 V), LT8645S 65 V – alle eingehalten.
- Impulse 3a/3b (±150–220 V, 50 Ω, 0,15 µs) nicht gerechnet: je Impuls < 0,1 mJ, C2 und die Eingangs-TVS begrenzen KL30.
- Impuls 1 wird in der Prüfung bis zu 5000-mal im Abstand von 0,5 s wiederholt: 0,13 J × 2 Hz = 0,26 W Dauerleistung in D9 (SMB), unkritisch.
- **Preis der Lösung (unverändert):** Während der Trennung (Prüfung A: bis ca. 0,24 s; Impuls 1: ca. 35 ms; Impuls 2a: 0 bis ca. 90 ms) bekommt
  der 5-V-Wandler keinen Eingang. Der Superkondensator-Puffer trägt laut Datenblatt nur ≤ 2–3 W; bei Aufnahmelast fällt 5V_SYS auf ca. 2,9 V,
  **der CM5 startet neu**. Prüfung B (heutige Fahrzeuge mit zentraler Unterdrückung, ≤ 35 V) läuft ohne Unterbrechung durch.
  Durchhalten ginge nur mit ca. 3 mF / 50 V an VIN_SCHUTZ – nicht umgesetzt.
- Modell: Schalter ideal mit Verzögerung, 32 ms, weiche Gate-Rampe; TVS als Vbr + Rd; Wandler in `impulse.py` als Widerstand bzw.
  Konstantleistungslast. Die Gate-Kapazität (5 nF) ist nicht nachgebildet; VGS bei negativem Eingang ist deshalb über 2 µs gemittelt.
  Stationär gilt VGS(Q7) = Pin-Sperrstrom ≤ 2,5 mA × 470 Ω − ca. 0,4 V ≤ 0,8 V (Schwelle min. 3,0 V, heiß ca. 2,3 V).
- Nicht simuliert, nur nach Datenblatt ausgelegt: Einschaltstrom mit C26 (35 µA / 4,7 nF = 7,4 V/ms → 0,43 A in 58 µF).

**Prüfung des alten Q1 (NTMFS5C670NL, Entwurf 2) bei 55 A / 0,3 s:** 55 A × ca. 10 mΩ (heiß) ≈ 30 W, abklingend, Energie ca. 2,6 J;
Z_thJA (Datenblatt Fig. 13, Einzelpuls) 0,1–0,3 s ≈ 3,5–5,5 K/W → Sperrschicht ca. +100 K. Bei 25 °C noch zulässig, bei
60–85 °C Platinentemperatur über 175 °C – **nicht sicher**; die SOA-Kurve reicht nur bis 10 ms. Außerdem hätte die 7,5-A-Sicherung
bei 55 A (730 %) innerhalb des Impulses ausgelöst. Seit Entwurf 3 tritt dieser Strom nicht mehr auf.

### 2.6 Unterspannungsschwellen

| Baustein | Einschalten / Ausschalten |
|---|---|
| LT8645S (R11/R12 243k/68k) | **4,62 V / 4,41 V** am Eingang (EN 1,01 V steigend, 45 mV Hysterese; Streuung laut Datenblatt 0,95–1,07 V → Einschalten 4,34–4,89 V, Ausschalten 4,14–4,69 V) |
| LTC4368 (R6/R7/R8 1,4M/180k/20k) | trennt unter **4,0 V** und über **40 V** an KL30; wieder ein über 4,2 V bzw. unter 38 V nach 32 ms |
| MAX38888 | Backup unter 4,08 V an 5V_SYS, Laden erst über 4,57 V (Buck 4,86 V: nur ca. 0,3 V Abstand), Preserve 1,43 V (Wiederfreigabe 1,51 V) |
| TPS62933 | ANNAHME 3,7 / 3,4 V |
| TLV62569 | 2,5 V |
| CM5 VCC_SYSIN | 3,6–5,2 V |
| LM2936 (3V3_AO) | Betrieb ab 5,5 V, davor Ausgang folgt dem Eingang |

Toleranzen: 5V_SYS = 4,86 V nominal (0,97 V · (1 + 200k/49,9k)); mit Vref 0,958–0,982 V (Datenblatt, über Temperatur) und 1-%-Widerständen 4,72–5,00 V.
Die obere Grenze trifft gerade den MAX38888-Bereich bis 5,0 V an SYS; die untere liegt nur 0,15 V über der Ladefreigabe 4,57 V (Schwelle ebenfalls
toleranzbehaftet): **im ungünstigsten Fall lädt die Zelle nicht**. Am Muster messen.

### 2.7 Vorschläge (Stand Entwurf 2)
- Erledigt: LT8645S (Reserve in der Spitze), 3V3_AO über Dioden-ODER, Lüfter schaltbar (Q5), Superkondensator 25 F, UVLO 4,39 V (Einbrüche bis 5 V während der Aufnahme).
- Pufferzeit: Last im Puffer auf ≤ 3 W begrenzen (Firmware). MAX38888-Strombegrenzung klären (Datenblatt oder Muster).
- Eingangssicherung bei 8–9 V und allen Spitzen gleichzeitig: 6,3 A träge oder Spitzen staffeln.
- R14 anpassen (5V_SYS ≤ 4,8 V nominal) oder MAX38888-Rand mit Vref-Toleranz neu rechnen (Ladefreigabe 4,57 V liegt nur 0,3 V unter 5V_SYS).
- Kamera-Strombegrenzer: TPS2051C (0,5 A) reicht mit 0,05–0,18 A Reserve gerade.
- Load Dump: erledigt (Entwurf 3/4, Abschnitt 2.5).

### 2.8 Abweichungen Doku ↔ Code
- **Superkondensator:** erledigt, KONZEPT.md beschreibt jetzt die eine 25-F-Zelle am MAX38888.
- **Eingangsschutz:** erledigt, KONZEPT.md und Code nennen beide den LTC4368-1 (Entwurf 4).
- **TEILELISTE.md:** 3V3_AO TPS7B6933 (C527569) ↔ Code LM2936MPX-3.3 (C2872050); Wachhalter STM32G030F6P6 (C529330, TSSOP-20) ↔ Code STM32G030K6T6 (C529331, LQFP-32);
  Kamera-Stromschalter TPS2553 (C55266, einstellbar) ↔ Code TPS2051C (C129581, fest 0,5 A); Deserialisierer MAX96712 ↔ MAX96724.
- **Kamera-Leistung:** KONZEPT.md 1–1,5 W je Kamera. kamera.py: Sensormodul 0,3 A bei 3,3 V (1 W) + 1V2 ≥ 0,4 A + 1V8 → 1,6–1,9 W bei 5 V.
- **Parkmodus:** KONZEPT.md 3–4 W (0,3 A aus 12 V). Aus den Code-Lasten ergibt eine grobe Aufsummierung ca. 6 W an 5V_SYS (Annahmen in 2.4), Messung nötig.
- **Lagenzahl:** Titelblatt-Kommentar `dashcam_haupt.py:436` „6 Lagen (geplant)“ und KONZEPT.md „vermutlich 6 Lagen“ ↔ Stackup in `routing_basis.py`, UEBERGABE.md und `dashcam_haupt.py:249`: 4 Lagen.
- **5V_SYS:** KONZEPT.md „5,0 V ±2 %“ ↔ R14/R15 = 4,86 V (−2,8 %), bewusst unter 5,0 V wegen der MAX38888-Grenze.
- **Netzklassen:** `NETZKLASSEN` setzt für alle Paare 0,15 mm Abstand, die festen Paare im Routing 0,45 mm Mittenabstand (Spalt 0,20–0,25 mm). Kein Fehler, aber die Netzklassenwerte gelten nur für ungepaarte Reste.
- **Rechnung der Kommentare bestätigt:** UVLO 4,62 / 4,41 V (R11/R12, mit den Datenblattwerten 1,01 V / 45 mV), Backup 4,08 V und Ladefreigabe 4,57 V (R21/R22), VCAPMAX 2,61 V (R23–R25), 3V3_M2 3,31 V, 3V3_SYS 3,32 V.
- Am 06.12.2026 gegen die Datenblätter geprüft: TPS62933 (EN offen = ein, RT offen = 500 kHz, SS beschaltet), TPS2051C DBV (1 OUT, 2 GND, 3 FLT, 4 EN, 5 IN), TLV62569 DBV (1 EN, 2 GND, 3 SW, 4 VIN, 5 FB), LM2936 SOT-223 (1 IN, 2 GND, 3 OUT), LT8645S und LTC4368 (siehe `pcb/hauptplatine/PRUEFLISTE.md` Abschnitt 13/14) – Belegung im Code stimmt.

## 3. Spannungsabfall (`spannungsabfall/`, Widerstandsnetz aus der Platine, Raster 0,4 mm, 20 °C)

Modell: `extract.py` liest Bahnen, Vias, Pads und gefüllte Flächen (nur lesend), `model.py` baut das Netz (Flächen als Rasterwiderstände,
Bahnen als Stücke, Via-Hülse 18 µm, Pads), `run.py` löst je Netz (Quelle am Regler, Lasten an den Verbraucherpads), `plot.py` zeichnet `IR_<Netz>.png`
(Abfall je Lage + Flächenstromdichte), Rohwerte `ergebnis.txt`, `ergebnis.json`. Stackup aus der Datei: Außenlagen 35 µm, **Innenlagen 15,2 µm** (nicht 17,5),
Dielektrikum 0,2104 / 1,065 / 0,2104 mm. Koordinaten: Platinenkoordinaten (KiCad minus 50 mm).
Lasten (Spitze, Abschnitt 2.2): CM5 2,5 A, Folgewandler aus Ausgangsstrom und Wirkungsgrad 0,90/0,85 (ANNAHME): U6 1,88 A (SSD 2,5 A), U7 0,75 A, U8 0,19 A, U31/U32 0,18/0,14 A,
3 Kameras je 0,45 A, Lüfter 0,25 A, zusammen **7,2 A** an 5V_SYS; Eingang 3,6 A bei 12,6 V; 3V3_SYS 0,24 A (Verteilung auf Verbraucher ANNAHME); VCAP 2,5 A Spulenstrom.
Quelle ist jeweils der Reglerausgang (Spule L1/L3/L4/L5 Pin 2, U21–U23 Pin 1, Q1 Pin 5), nicht der Ausgangskondensator (pessimistischer).

### 3.1 Abfall Regler → Last (Spitze, 20 °C; Stand Entwurf 2: LT8645S, USB 3.0, schaltbarer Lüfter)

| Netz | Strecke | Strom | Abfall + (GND-Rückleiter) |
|---|---|---|---|
| KL30 | J1 Pin 1 → Q1 | 3,6 A | 13,0 mV (+ Q1 selbst 8,8 mΩ ≈ 32 mV) |
| VIN_SCHUTZ | Q1 Pin 5 → U4 (LT8645S, VIN-Pins) | 3,59 A | **6,2 mV**; D3 (3V3_AO-ODER) 2,1 mV |
| **5V_SYS** | L1 → **CM5 (U1)** | 2,5 A | **40,0 mV** (+ 3,1 mV GND) |
| 5V_SYS | L1 → U6 / U7 / U8 | 1,88 / 0,75 / 0,19 A | 27 / 18 / 21 mV (GND 1,8 / 1,4 / 1,1 mV) |
| 5V_SYS | L1 → U31 / U32 (1V0/1V8) / Lüfterschalter Q5 | 0,18 / 0,14 / 0,25 A | 31 / 31 / 30 mV |
| 5V_SYS | L1 → TPS2051C U21 / U22 / U23 (Kameras) | je 0,45 A | 17,3 / 16,3 / 13,5 mV (GND 1,9–2,2 mV an J11–J13) |
| 3V3_M2 | L3 → M.2 J5 (SSD) | 2,5 A | 10,0 mV (GND 1,6 mV) |
| 3V3_WLAN | L4 → M.2 J6 | 1,0 A | 4,6 mV (GND 1,0 mV) |
| 3V3_SYS | L5 → Kleinlasten (U33, FB1, U24–U26) | 0,02–0,08 A | 4,9–5,5 mV, U12 (GPS) 0,5 mV |
| VCAP | Zelle C23 → L2 | 2,5 A | 0,5 mV |
| CAMx_VBUS | U2x Pin 1 → J11/J12/J13 | je 0,45 A | 3,1 / 1,5 / 3,5 mV (+ Kabel, hier nicht enthalten) |
| GND | alle Lasten gegen Regler-Senke | gesamt 14,6 A | höchstens 3,1 mV (U1), meist 1–2 mV |

Bewertung: unverändert unkritisch (CM5 4,82 V statt 4,86 V). Heiß (85 °C Kupfer) ca. 25 % mehr. Alte Werte (TPS54560B-Stand): `spannungsabfall/vorher_tps/`.

### 3.2 Engstellen (ΔT nach IPC-2221 grob; real 2–3× niedriger durch Wärmeleitung ins Umfeld)

| Ort | Netz | Befund | Strom / Dichte | ΔT (Formel) |
|---|---|---|---|---|
| (84,0 \| 55,6), (92,8 \| 55,2) | 5V_SYS In2 | Südende des 3V3-Korridors bzw. Weg zum CM5 | 1,03 / 0,90 A/mm bei 15,2 µm | 28 / 21 K innen |
| (64,0 \| 8,0) | KL30 F.Cu | Fläche am J1-Pad | 3,6 A, 2,4 A/mm | 10 K |
| (86,0 \| 10,4), (90,4 \| 26,4) | VIN_SCHUTZ F.Cu | Hals Q1 → U4. Vorher (TPS54560B-Lage) 4,1 A/mm, jetzt 1,4 A/mm | 3,59 A | 3 K |
| (75,6 \| 41,2), (75,3 \| 40,5) | 5V_SYS Via | U6 über 2 Vias | je 0,94 A | 5 K |
| (83,9 \| 80,6) | 5V_SYS Via | Einzelvia für U7 (WLAN-Buck) | 0,75 A | 3 K |
| (73,6 \| 45,6) | 3V3_M2 F.Cu | Fläche am U6/L3 | 2,5 A, 1,7 A/mm | 4 K |

Der VIN_SCHUTZ-Hals ist kein Engpass mehr; wärmster Leiter ist die 5V-Fläche auf In2 (28 K nach Formel). Vias: 5V_SYS 95, VIN_SCHUTZ 2 (tragen nichts).

### 3.3 Entwurf 5b (07.12.2026, Endstand der verlegten Platine; Rohwerte `spannungsabfall/ergebnis.txt`)

Gleiches Modell und gleiche Lasten wie 3.1, auf der Platine 116 × 120 mm. Neu: Eingang über Q1 Drain (Pin 5) und den
Messwiderstand R16, Koaxzweig als eigener Fall „5V_SYS_KOAX“ (die drei USB-C-Kameras fallen weg, dafür zieht der
Aufwärtswandler über F1 1,64 A aus 5V_SYS), POC_VIN und POC_12V (3 × 0,19 A an den eFuses). Koordinaten wie oben
(KiCad minus 50 mm, also Layout-y + 26).

| Netz | Strecke | Strom | Abfall (Entwurf 2 zum Vergleich) |
|---|---|---|---|
| KL30 | J1 → Q1 Drain | 3,6 A | 12,3 mV (13,0) |
| VIN_SCHUTZ | R16 → U4 (LT8645S, VIN) | 3,59 A | 6,9 mV (6,2); D3 0,7 mV |
| **5V_SYS** | L1 → **CM5 (U1)** | 2,5 A | **39,2 mV** (40,0), GND 3,3 mV |
| 5V_SYS | L1 → U6 / U7 / U8 | 1,88 / 0,75 / 0,19 A | 25,1 / 16,2 / 19,7 mV |
| 5V_SYS | L1 → U31 / U32 / Lüfterschalter Q5 | 0,18 / 0,14 / 0,25 A | 29,7 / 30,3 / 29,0 mV |
| 5V_SYS | L1 → TPS2051C U21 / U22 / U23 (USB-C-Kameras) | je 0,45 A | 34,3 / 32,2 / 27,0 mV (17,3 / 16,3 / 13,5; die Schalter sitzen jetzt im Nordstreifen) |
| 5V_SYS, Kameras über Koax | L1 → F1 (Aufwärtswandler) | 1,64 A | 8,5 mV; CM5 dabei 39,3 mV |
| POC_VIN | F1 → L15 | 1,64 A | 0,4 mV |
| POC_12V | D12 → eFuses U34 / U35 / U36 | je 0,19 A | 4,9 / 4,7 / 4,8 mV |
| 3V3_M2 / 3V3_WLAN | L3 → J5 / L4 → J6 | 2,5 / 1,0 A | 8,0 / 4,5 mV |
| 3V3_SYS | L5 → Kleinlasten | 0,02–0,08 A | 0,5–9,9 mV |
| VCAP | C23 → L2 | 2,5 A | 2,6 mV (0,5) |
| CAMx_VBUS | U2x → J11 / J12 / J13 | je 0,45 A | 1,5 / 1,6 / 1,5 mV |
| GND | alle Lasten gegen die Senke | – | höchstens 3,3 mV |

Engstellen (Formelwerte nach IPC-2221, real 2–3× niedriger): 5V_SYS-Fläche auf In2 bei (84,4 | 81,6) und (103,6 | 13,2)
mit 1,09 / 0,95 A/mm → 32 / 24 K (vor der Neuverlegung 26 / 20 K); das stärkste GND-Via trägt 0,97 A (5 K, am
Eingangskondensator von U6); die zwei GND-Vias neben dem 5-V-Wandler, die vor der Neuverlegung 1,88 / 1,74 A trugen, sind
entlastet (höchstens 0,61 A); VCAP fließt über ein einzelnes Via bei (96,6 | 62,6) mit 1,25 A (9 K); KL30-Fläche mit 1,7 A/mm
und VIN_SCHUTZ-Vias mit 0,9 A je 4–5 K. **3V3_M2:** Ein Zwischenstand der Neuverlegung führte den SSD-Strom über die
0,2-mm-Messleitung des FB-Teilers (0,77 A darin, 17 mV bis J5, Engstelle 3,7 A/mm neben R30/R31); die feste SSD-Zuleitung
(Abschnitt 6.2) trägt jetzt 0,86 A, der Rest fließt über die Fläche, höchstens 1,17 A/mm (2 K), 8,0 mV bis J5. Die
Koaxnetze sind unkritisch (unter 1 K). Bewertung: CM5 erhält 4,82 V wie bisher; der Koaxzweig ändert daran nichts.
Netze ohne Kupferfläche rechnet `spannungsabfall/bahn_abfall.py` nur über Bahnen und Vias: 1V0_GMSL (MAX96724-Kern)
12,5 mV bei 0,7 A von der Drossel L7 bis U30, 1V8_GMSL 13,8 mV bei 0,33 A.

### 3.4 Entwurf 6 (07.12.2026 abends, Endstand `sicherung/geroutet_e6`; Rohwerte `spannungsabfall/ergebnis.txt`)

Gleiches Modell und gleiche Lasten wie 3.3 (U22 weiter mit 0,45 A gerechnet; mit Bildschirmteil der Innenraumkamera sind es
laut `pcb/kamera_innen` bis ca. 0,72 A zusätzlich – über die 0,3-mm-Bahn und die Fläche unkritisch, nicht eigens gerechnet).
Ergebnis praktisch wie 5b: CM5 39,9 mV (5b 39,2), U6/U7/U8 25,7 / 16,8 / 20,4 mV, U21–U23 34,2 / 31,9 / 26,9 mV,
3V3_M2 bis J5 7,6 mV, CAMx_VBUS 1,5–1,6 mV, Koaxzweig F1 8,9 mV. Bahnnetze (`bahn_abfall.py`): **1V0_GMSL 16,0 mV** bei 0,7 A
(5b 12,5), **1V8_GMSL 20,2 mV** bei 0,33 A (5b 13,8). Der Kern erhält damit ca. 0,984 V (Untergrenze 0,95 V); 1V8 bleibt weit
in 1,7–1,9 V. Die Zunahme kommt aus der anderen Leitungsführung der Neuverlegung (Ursache nicht einzeln untersucht);
darin u. a. ein 2,1 mm langes 0,15-mm-Stück von 1V8_GMSL bei (41,6 | 37–38,5) (kicad-happy TW-001). Keine Änderung nötig.

## 4. Wärme (`waerme/`, 2D-Finite-Differenzen, 1-mm-Raster, Grobabschätzung ±20–30 K)

Modell: Kupferanteil der vier Lagen aus der Platine (`extrahieren.py`) → Querleitung; Wärmeabgabe über beide Flächen an die Innenluft
(`sim.py`, `lauf.py`; Ergebnisse `ergebnis.txt`, `ergebnis.json`, `waermekarte_*.png`). Sperrschicht = Platinentemperatur am Ort + P × R (ANNAHME: U4 8, L1 20, U6 50, L3 25, U7/U8/U31/U32 50, MAX96724 6, Q1 5 K/W).
Wesentliche **Annahmen** (nicht aus Datenblatt geprüft, bestimmen das Ergebnis stark):
- Gerät im Handschuhfach, Umgebung 60 °C. **Innenluft = Umgebung + Verlustleistung × 1,0 K/W** (Gehäuse), Wärmeübergang der Platine **h = 12 W/m²K** je Fläche (Lüfter wälzt die Luft um; ohne Lüfter 5), unter dem CM5 halbe freie Fläche.
- CM5: 85 % der Leistung über Kühlkörper + Lüfter an die Innenluft, **2,5 K/W** gesamt (ANNAHME), 15 % in die Platine. SSD als Einzelknoten (Leitwert zur Platine 0,15 W/K, zur Luft 25 W/m²K auf 35 cm²).
- 5V-Wandler **LT8645S** (synchron): Leitverluste aus Rds(on), Schaltverluste mit 4 ns Flanken (ANNAHME), 0,15 W Ansteuerung; L1 20 mΩ + 0,15 W Kern (ANNAHME).
- Alte Werte mit TPS54560B + Schottky D2: `waerme/vorher_tps/` (D2 152 °C bei Aufnahme, 244 °C in der Spitze).

Verluste (W):

| Bauteil | Aufnahme (CM5 8 W, SSD 0,9 A) | Spitze (CM5 12,5 W, SSD 2,5 A) |
|---|---|---|
| U4 LT8645S | 0,88 | 2,12 |
| L1 | 0,50 | 1,18 |
| 5V-Stufe gesamt (Wirkungsgrad) | 1,4 (**94 %**; vorher 3,2 / 87 %) | 3,3 (**91 %**; vorher 7,1 / 83 %) |
| U6 + L3 (3V3_M2) | 0,53 | 0,82 |
| MAX96724 (ANNAHME) | 0,9 | 1,0 |
| CM5 / SSD | 8,0 / 2,7 | 12,5 / 7,5 |
| **Gesamt im Gerät** | **14,6** (vorher 16,4) | **26,4** (vorher 30,1) |

Ergebnis (°C, Umgebung 60 °C):

| Szenario | Innenluft | SoC | U4 | L1 | U6 | MAX96724 | SSD | Platine max / mittel |
|---|---|---|---|---|---|---|---|---|
| A Aufnahme | 75 | **92** | 115 | 117 | 118 | 108 | 101 | 109 / 97 |
| B Spitze (alles zugleich) | 86 | **113** | 174 | 176 | 165 | 134 | 149 | 159 / 128 |
| C Parkmodus | 64 | 68 | 76 | 78 | 73 | 79 | 69 | 76 / 71 |
| D Aufnahme, **Lüfter ausgefallen** | 75 | **129** | 151 | 153 | 155 | 143 | 141 | 146 / 132 |
| E Spitze, Gehäuse 2 K/W | 113 | 139 | 200 | 203 | 192 | 161 | 175 | 185 / 154 |
| F Aufnahme, 40 °C | 55 | 72 | 95 | 97 | 98 | 88 | 81 | 89 / 77 |
| **G Aufnahme + Wärmepad** 0,4 W/K unter Buck-Stufe | 75 | 92 | **88** | **90** | 108 | 104 | 98 | 100 / 89 |
| **H Spitze + Wärmepad** | 86 | 113 | **118** | **120** | 144 | 127 | 143 | 129 / 112 |

Bewertung:
- Der LT8645S spart bei Aufnahme 1,8 W, in der Spitze 3,8 W. Die Schottky-Diode (vorher 152 °C bei Aufnahme) ist weg.
- **Mit Wärmepad** (Fläche auf B.Cu ist vorgesehen, Pad zum Gehäuse nötig) bleibt die Buck-Stufe bei Aufnahme unter 90 °C, in der Spitze bei ca. 120 °C. **Ohne Pad** wird die Spitze mit 174 °C an U4 zu heiß. Das Pad ist also Pflicht.
- Wärmster Punkt mit Pad ist jetzt **U6 (3V3_M2-Buck für die SSD)**: 108 °C bei Aufnahme, 144 °C in der Spitze. Der Wärmewiderstand 50 K/W ist eine ANNAHME. Abhilfe wäre das Pad auch unter U6/L3 oder eine Begrenzung der SSD-Leistung.
- SoC 92 °C bei Aufnahme, 129 °C ohne Lüfter. SSD ab ca. 100 °C → Drosselung zu erwarten. Kühlpad zum Gehäuse vorsehen.
- Empfindlichkeit (Aufnahme): Gehäuse 0 / 2 / 3 K/W → SoC 77 / 106 / 121 °C, U4 101 / 130 / 144 °C. Am Muster messen.

### 4.1 Entwurf 5b (07.12.2026, Endstand; Rohwerte `waerme/ergebnis.txt`, Karte `waerme/waermekarte_spitze_koax_60C.png`)

Gleiches Modell auf der Platine 116 × 120 mm; neu sind die Szenarien I/J (Wärmepad unter Buck-Stufe **und** 3V3_M2) und
K/L (wie I/J, aber alle drei Kameras über Koax mit 2 W, also mit dem Aufwärtswandler U37). Verluste des Koaxzweigs
(Aufnahme / Spitze): U37 0,36 / 0,55 W, D12 0,19 / 0,25 W, L15 0,12 / 0,18 W, F1 0,03 / 0,05 W; zusammen ca. 0,9 W mehr im
Gerät, 5V_SYS +0,3 A. Wärmewiderstand zur Platine: **U37 29,9 K/W (ψJB, TPS61175-Datenblatt SLVS892F 6.4), D12 25 K/W
(RθJT, Datenblatt B340A-13-F)**, L15 25 K/W und F1 40 K/W (ANNAHME).

| Szenario (60 °C Umgebung) | SoC | U4 | L1 | U6 | MAX96724 | U37 | L15 | D12 | SSD | Platine max / mittel |
|---|---|---|---|---|---|---|---|---|---|---|
| A Aufnahme | 92 | 109 | 111 | 116 | 105 | – | – | – | 100 | 104 / 92 |
| B Spitze (alles zugleich) | 113 | 162 | 165 | 161 | 130 | – | – | – | 148 | 148 / 120 |
| D Aufnahme, Lüfter ausgefallen | 129 | 138 | 140 | 146 | 134 | – | – | – | 136 | 132 / 121 |
| G Aufnahme + Pad Buck | 92 | 88 | 89 | 108 | 103 | – | – | – | 97 | 98 / 87 |
| H Spitze + Pad Buck | 113 | 117 | 120 | 144 | 125 | – | – | – | 143 | 129 / 108 |
| I Aufnahme + beide Pads | 92 | 87 | 89 | 98 | 102 | – | – | – | 96 | 97 / 85 |
| J Spitze + beide Pads | 113 | 116 | 119 | 126 | 123 | – | – | – | 139 | 124 / 105 |
| **K Aufnahme, Koax, beide Pads** | 92 | 90 | 91 | 100 | 104 | **102** | 91 | **96** | 97 | 100 / 88 |
| **L Spitze, Koax, beide Pads** | 114 | 121 | 123 | 128 | 126 | **129** | 112 | **119** | 141 | 126 / 108 |

Bewertung:
- Die größere Platine kühlt etwas besser als Entwurf 2 (Aufnahme: U4 109 statt 115 °C, Platine 104 statt 109 °C).
- **Koax bei Aufnahme (K):** alle neuen Teile ≤ 102 °C, unter ihren Grenzen (TPS61175: empfohlen ≤ 125 °C; B340A ≤ 150 °C).
- **Koax in der Spitze (L): U37 129 °C**, über den empfohlenen 125 °C (Datenblatt-Grenze 150 °C, Abschaltung 160 °C). Ursache
  ist die warme Platine (ca. 110 °C an U37), nicht der Wandler selbst. D12 119 °C: mit der zuerst gewählten MDD SS34 (nur bis
  125 °C, kein Wert zur Platine angegeben) wären es mit angenommenen 60 K/W 128 °C gewesen – deshalb B340A-13-F (150 °C).
- Der Wärmepfad zum Gehäuse bleibt Pflicht (ohne Pads: U4 163 °C in der Spitze). U6 und die SSD sind in der Spitze die
  wärmsten Teile (128 / 141 °C mit beiden Pads), unabhängig vom Koaxzweig.
- MAX96724: Seit dem 07.12. sitzen 9 Vias in seinem Wärmepad (in den Lücken zwischen den Pastenfenstern, vor dem Routing
  gesetzt, siehe 6.2);
  das 1-mm-Raster bildet einzelne Vias nur grob ab, der angenommene Wärmewiderstand von 6 K/W bestimmt den Wert. Am Muster messen.

### 4.2 Entwurf 6 (07.12.2026 abends; Rohwerte `waerme/ergebnis.txt`)

Gleiches Modell und gleiche Verluste wie 4.1 (ESD-Dioden und USB-Leitung setzen keine Leistung um; U22 TPS2065C statt
TPS2051C ist nicht eigens modelliert). Werte fast gleich wie 5b, höchstens ±1 K: A Aufnahme SoC 92 / U4 110 / U6 116 /
MAX96724 105 / SSD 100 / Platine 104 °C; L Spitze über Koax mit beiden Pads U37 129 °C, SSD 141 °C. Die Bewertung aus 4.1
gilt unverändert (Wärmepfad zum Gehäuse Pflicht, U37 in der Spitze über 125 °C empfohlen).

## 5. Koaxspeisung der Kameras (Entwurf 5 / 5b; `koax/`, `einschalten/koax.py`; Stand 07.12.2026)

Frage: Laufen die Kameras über Koax bei Bordnetz-Einbrüchen genauso lange wie über USB-C, und was kostet das 5V_SYS?
Kabel 2 / 2 / 5 m. ANNAHMEN: Koaxkabel RG174 mit verkupfertem Stahl-Innenleiter 0,35 Ω/m Schleife, USB-C-Kabel 0,175 Ω/m,
Wirkungsgrad des Aufwärtswandlers 0,88, eFuse-RON bei ILIM 150 k 0,25 Ω (zwischen den Datenblattwerten für 100 k und 250 k).

### 5.1 Quasistatisch (`koax/speisung_quasistatisch.py`, Bild `koax/speisung_quasistatisch.png`)

Ein Einbruch dauert 100 ms bis einige s. Die Kamera puffert am Eingang nur ca. 0,2 ms (2 × 10 µF) → es gilt der Gleichgewichtszustand.

| Speisung | Alle 3 Kameras laufen ab KL30 (1,5 W / 2 W je Kamera) | Kamera 3 (5 m) bei 6 V KL30 | 5V_SYS-Last bei 12,6 V (1,5 / 2 W) |
|---|---|---|---|
| USB-C (5V_SYS → TPS2051C → Kabel) | 5,05 / 5,2 V | 4,52 / 4,40 V | 18,5 / 20,2 W |
| Koax, Entwurf 5: TPS54360B aus VIN_SCHUTZ | **7,3 / 8,05 V** | aus | 13,8 W + Wandler aus VIN_SCHUTZ |
| **Koax, Entwurf 5b (gebaut): TPS61175 aus 5V_SYS** | **4,0 V** (untere Rechengrenze; läuft, solange 5V_SYS steht) | 10,70 / 10,42 V | 19,6 / 21,7 W |
| Koax, Auf-/Abwärtswandler aus VIN_SCHUTZ (nicht gebaut) | 4,05 / 4,15 V | 10,60 / 10,33 V | 13,8 W + Wandler aus VIN_SCHUTZ |

Bewertung: Mit Entwurf 5 wäre beim Anlassen (Einbruch auf 6–8 V) das Koaxbild ausgefallen, das USB-C-Bild nicht. Deshalb
Entwurf 5b: Beide Kabelarten hängen an 5V_SYS und überstehen dieselben Einbrüche (bei KL30-Ausfall auch die Pufferzeit des
Superkondensators). Der Auf-/Abwärtswandler aus VIN_SCHUTZ hätte 5V_SYS entlastet, braucht aber deutlich mehr Bauteile und
hätte bei KL30-Ausfall keine Pufferung.

### 5.2 Dynamisch (`einschalten/koax.py`, ngspice, Log `einschalten/koax_lauf_e5b.log`, Bilder `einschalten/lauf/KS_*.png`, `U_*.png`)

Koaxkameras als Konstantleistung an 5V_SYS (`modell.koax_last`: 12,29 V, Pfad 3,19 Ω + Kabel; am Wandlerausgang 1,70–1,72 W
je Kamera bei 1,5 W bzw. 2,31–2,36 W bei 2 W, geteilt durch 0,88). „U“ = alle Kameras über USB-C, „KS“ = alle über Koax (5b).

| Szenario | USB-C: 5V_SYS min / LT8645S max | Koax 5b: 5V_SYS min / LT8645S max | Kameras | CM5-Neustart |
|---|---|---|---|---|
| A Hochlauf 12,6 V, Spitzenlast | 4,80 V / 7,70 A | 4,80 V / 7,90 A | laufen | nein |
| Bedarf 9 V, 2 W je Kamera, Lüfter (Grenze 15 A) | 4,80 V / 8,09 A | 4,80 V / **8,39 A** | laufen | nein |
| E 9 V ungünstigst | 4,79 V / 8,33 A | 4,80 V / **8,63 A** | laufen | nein |
| F4 6 V 100 ms / F6 6 V 1 s | 4,86 V / 4,04 A | 4,86 V / 4,28 A | laufen | nein |
| F7 5 V 100 ms | 4,17 V / 4,65 A | 4,09 V / 4,90 A | laufen | nein |
| F9 8 V 1 s / F10 7 V 1 s | 4,86 V / 4,04 A | 4,86 V / 4,28 A | laufen | nein |

Ehrlich: Bei Spitzenlast an 9 V liegt der LT8645S schon mit USB-C-Kameras über seinem Nennstrom 8 A (8,1–8,3 A); über Koax
kommen ca. 0,3 A dazu (8,4–8,6 A). Das Modell rechnet mit einer mittleren Strombegrenzung von 9,5 A (ANNAHME; die untere Schalter-Stromgrenze
liegt laut Datenblatt bei 8,5–13,5 A); die Spitze ist kurz und tritt nur auf, wenn CM5, SSD, WLAN und alle Kameras
gleichzeitig ihr Maximum ziehen. Bei Aufnahme (CM5 8 W) bleibt der Strom bei 4,0–4,3 A. Abhilfe, falls am Muster nötig:
Kameraleistung auf 1,5 W begrenzen (−0,6 A) oder SSD-Schreibrate drosseln.

### 5.3 Aufwärtswandler und eFuses (Rechnung, Prüfliste Abschnitt 15)

- POC_12V = 1,229 V × (1 + 180/20) = **12,29 V** (Toleranz 12,04–12,77 V), 1,17 MHz, Soft-Start ca. 6,5 ms.
- Regelschleife: fc ≈ 13 kHz (lastunabhängig), Nullstelle 1,06 kHz, rechte Halbebenen-Nullstelle ≥ 53 kHz bei 0,57 A
  (37,6 kHz bei 4,08 V Eingang) → fc liegt unter einem Drittel davon.
- Verluste bei 3 × 2 W: U37 ca. 0,5 W, D12 0,25 W, L15 0,18 W, F1 0,05 W → zusammen ca. 1,0 W, Wirkungsgrad ca. 0,88;
  Eingangsstrom 1,64 A, Schalter-Spitzenstrom 1,76 A (2,1 A bei 4,08 V) gegen die Grenze von mindestens 3 A.
- eFuse TPS25961 je Kamera: ILIM 150 k → 0,34 A (Kamera zieht 0,19 A bei 2 W). Kurzschluss an einem Kabel: höchstens
  0,34 A × 12,3 V am Ausgang → ca. 2,2 A Schalter-Spitze, unter der Grenze. Überspannungsabschaltung 220k/20k: aus über
  14,9 V, wieder ein unter 13,6 V (im ungünstigsten Fall 12,96 V; das ist mehr als das höchste POC_12V von 12,77 V).
- Pufferbetrieb nach KL30-Ausfall (Abschnitt 2.3, Last muss auf ≤ 2 W sinken): Die Koaxkameras werden wie die TPS2051C über
  `CAMk_KOAX_EIN` abgeschaltet (eFuses aus). Der Wandler bleibt eingeschaltet (VIN/EN an 5V_SYS) und läuft leer; er muss nur den
  Rückkopplungsteiler (12,29 V an 200 kΩ = 61 µA) und seinen Ruhestrom decken. Den Leerlaufverbrauch am Muster messen.
- Diode D12: B340A-13-F (Diodes, C85098), Durchlass ca. 0,45 V × 0,57 A ≈ 0,25 W in der Spitze; Datenblatt TJ bis 150 °C,
  RθJT 25 K/W, Sperrstrom bis 20 mA bei 100 °C und 40 V (bei 12,3 V weniger). Wärmesimulation: 96 °C bei Aufnahme, 119 °C in
  der Spitze (4.1). Die zuerst gewählte MDD SS34 (C8678) ist nur bis 125 °C spezifiziert.

## 6. Automatische Prüfung mit kicad-happy (Stand 07.12.2026)

Werkzeug: https://github.com/aklofas/kicad-happy (nur die Skripte, ohne Netzwerkzugriff: SPICE mit `--offline`, keine
Lebenszyklus-Abfrage). Geprüft werden Schaltplan, Platine, Gerber, Querabgleich, Wärme, EMV und SPICE-Teilschaltungen.
Rohdaten je Lauf: `kicad_happy/kamera/<Datum_Zeit>/`, `kicad_happy/haupt/<Datum_Zeit>/`; Kurzfassung `zusammenfassung.txt`.
Das Werkzeug kennt die Absicht hinter der Schaltung nicht. Jeder Fehler und jede Warnung ist unten einzeln bewertet.

### 6.1 Kameraplatine (Lauf `kamera/2026-12-07_0138`, Entwurf 2 nach der Via-Regel; DRC 0/0/0)

**Behoben wegen kicad-happy:** Vias in und an Pads (VP-001; erster Lauf `2026-12-07_0026`: R7.2, C10.2, C7.2, Y1.2,
J3.2/4, Laschen von J2, später die FAKRA-Laschen J4.2). Beim Löten fließt dort das Lot in die Bohrung ab. Neue Regel:
- kein Via an SMD-Pads unter 2 mm;
- Stitching-Vias an keinem SMD-Pad;
- feste GND-Vias für J3.2, R7.2, C41.2 und C12.2.

Jetzt 0 Befunde. Absichtlich bleiben nur die Vias in den Wärmepads von U1 und U5.

| Befund | Bewertung |
|---|---|
| PM-002 (Fehler): J2 0,1 mm vom Rand, J4 ragt 11,7 mm über die Kante | gewollt: FPC-Buchse und FAKRA-Randbuchse sitzen an der Kante |
| FD-001 (Fehler): keine Passmarken | JLCPCB setzt sie bei Bestückaufträgen selbst auf den Fertigungsrand ([JLCPCB-FAQ](https://jlcpcb.com/help/article/PCB-assembly-faqs)); bei der Bestellung auf Rückfragen achten |
| RP-001 (Fehler): CSI_D3 wechselt die Lage ohne GND-Via daneben | nächste GND-Vias 2,7–3,4 mm entfernt (J2-Massepins, Wärmepad U1); zwischen den CSI-Leitungen ist kein Platz für ein weiteres Via; beide Bezugslagen sind GND. Bei höchstens 1,5 Gbit/s je Lane (Modul, `recherche/imx585_modul_und_teile.md`) vertretbar, aber nicht ideal |
| SW-001 (Fehler/Warnung): Oberwellen von U2 (TPS62933, 2,2 MHz) und U3 im UKW-/VHF-Band | Schätzung nur aus der Schaltfrequenz, keine Messung. Eingangskondensatoren sitzen am Wandler. Am Muster mit einem Radio im Auto prüfen |
| PU-001: XRES ohne Pull-up, SEL ohne Pull-down | XRES ist der Anschluss für den Referenzwiderstand (402 Ω nach GND), kein Reset. SEL hat R25 100 k nach 3V3 und wird von Q1 gezogen |
| UC-001 / UC-003: VBUS ohne Kondensator, CC ohne 5,1 k | Die Buchse ist kein USB-Gerät: GMSL2 plus Speisung von der Hauptplatine nach erkannter Kennung. Puffer C4/C5 sitzt hinter FB1/Q3 |
| ES-001: TVS D1 weit von J3 | D1 schützt VBUS an J1, nicht J3 (Taster/LED). Das Werkzeug ordnet die Diode falsch zu |
| TV-001: U5 nur 3 Wärmevias, offen zum Lot | Der HD3SS3212 setzt nur einige mW um, die Vias dienen der GND-Verbindung. Lot kann etwas in die Vias abfließen; unkritisch |
| DFM-001/002: Restring 0,1 mm (Via 0,45/0,25) | wie in allen bisherigen Entwürfen. Die JLC-Angaben sind uneinheitlich (die 0,13 mm gelten laut JLC für Bauteilbohrungen, [JLC-Hilfe](https://jlcpcb.com/help/answers/detail/110-minimum-via-size-vs.-minimum-annular-ring-size)). **Vor der Bestellung im JLC-DFM-Check bestätigen**; sonst `VIA_D` auf 0,5 mm setzen und neu verlegen |
| CC-002, RP-001 (Warnung), DP-003, CK-003, GP-001/004, RS-001, TE-001, DS-002 | langsame Signale mit 0,15 mm, Lagenwechsel langsamer Leitungen, Takt zwangsläufig an J2, keine Testpunkte (bewusst), kein Datenblattordner für das Werkzeug: keine Änderung |

### 6.2 Hauptplatine (Lauf `haupt/2026-12-07_0552`, Entwurf 5b Endstand; DRC 0/0/0)

Frühere Läufe: `haupt/2026-12-07_0314` (vor den Wärmepad-Vias), `haupt/2026-12-07_0322` (vor der Neuanordnung der
Wandler) und `haupt/2026-12-07_0504` (Zwischenstand vor der festen SSD-Zuleitung). Jeder Befund unten ist gegen Datenblatt, Netzliste oder Platine nachgeprüft.

**Behoben (kicad-happy-Befunde und was beim Nachprüfen zusätzlich auffiel):**
- **DC-001 / eigene Nachprüfung – Eingangskondensatoren der Abwärtswandler:** Die Eingangskondensatoren von U7 (3V3_WLAN)
  und U8 (3V3_SYS, beide TLV62569) saßen ca. 7 mm entfernt hinter der Drossel. Beim Nachmessen aller Wandler zeigte sich
  dasselbe bei U6 (TPS62933, 3V3_M2 für die SSD, bis 2,5 A): C30/C31 4–5 mm entfernt, der Bootstrap-Kondensator C32 auf
  der falschen Seite des Bausteins (5–6 mm Leitung zu BST/SW). Die Datenblätter verlangen beide Kondensatoren direkt an den
  Pins. Jetzt: C31/C30 unmittelbar an VIN/GND von U6, C32 direkt an BST/SW, C40/C37 direkt unter VIN von U8/U7, jeweils
  mit festen kurzen Leitungen vor dem Autorouter (`routing_haupt.fest_wandler`); FB-Teiler und SS-Kondensator von U6
  ebenfalls am Baustein. Kameraplatine nachgemessen: Eingangskondensatoren 1,5 mm (TPS62933) und 3,8 mm (TLV62569).
  Endstand Hauptplatine (Mitte zu Mitte, `werkzeuge/pruefen/eingangs_c.py`): U6 1,5 mm, U7/U8 1,7 mm, U31/U32 (1V0/1V8 des
  MAX96724) 3,0 mm, U4 (LT8645S) 1,6 mm. U37 (TPS61175) ist ein Aufwärtswandler: Sein Leistungseingang ist die Drossel L15
  mit C230/C231 direkt daneben (dort fließt Dreieckstrom), der VIN-Pin speist nur den Baustein (C232 3,5 mm entfernt, dazu die
  5V_SYS-Fläche über ein Via 1,8 mm neben den Pins). Der Kreis mit den steilen Flanken, SW → D12 → C234 → PGND, umschließt ca. 22 mm².
- **TW-001 – Kernspeisung des MAX96724:** 1V0_GMSL (VDD 0,95–1,05 V, bis ca. 0,7 A laut Datenblatt) lief mit 0,15 mm
  (21 mm Bahn). Bahnnetz-Rechnung (`spannungsabfall/bahn_abfall.py`) bei 0,7 A: 27 mV von der Drossel L7 bis zum Kern; die
  Rückführung R150 greift am Regler ab, gleicht das also nicht aus. Jetzt gehören 1V0_GMSL und 1V8_GMSL zur Netzklasse
  „Leistung“ und sind wie alle Leistungsnetze mit 0,3 mm verlegt: 12,5 mV (1V8_GMSL 14 mV bei 0,33 A). Von 1,00 V bleiben
  am Kern knapp 0,99 V; bis zur Untergrenze 0,95 V bleiben 37 mV für die Toleranz von Regler und Teiler.
- **TV-001 – MAX96724 (U30, ca. 1 W):** Nach der Via-Regel saß nur noch 1 Via im Wärmepad. Neue Stufe
  `routing_haupt.pad_vias`: Vias in den Lücken zwischen den Pastenfenstern (wie bei KiCads „ThermalVias“-Footprints), also
  nicht unter der Lotpaste. Sie werden vor dem Routing gesetzt und gesperrt; nach dem Routing hatte der Autorouter die Plätze
  unter U30 mit B.Cu-Leitungen belegt (Zwischenstand: 2 Vias). U30 jetzt 9 Vias, U13 (Audio-Codec) und U24–U29
  (HD3SS3212) je 1. kicad-happy zählt sie
  weiter als „offen zum Lot“, weil sie in der Lötstopp-Öffnung des Pads liegen: Etwas Lot kann trotzdem abfließen. Ganz
  verhindern lässt sich das nur mit gefüllten Vias (JLC-Option).
- **Eigene Nachprüfung nach der Neuverlegung (kein kicad-happy-Befund):** Freerouting hatte die M.2-Buchse an den oberen
  FB-Widerstand R30 angeschlossen, so dass der SSD-Strom über die 0,2-mm-Messleitung zu C34 floss (Spannungsabfall-
  Simulation: 0,77 A darin). FB_3V3 lief zwischen den Pads der Drossel L5 hindurch, FB_WLAN 0,2 mm am Schaltpad von L4.
  Jetzt feste Leitungen: SSD-Zuleitung 0,8 mm von C36 zu J5, Rückführungen ca. 1 mm nördlich an den Drosseln vorbei.
- **ES-002 – Eingangs-TVS:** Keine Masse-Vias an D1 (SMBJ40A an VIN_SCHUTZ) und D9 (SMBJ20A, mit D2 in Reihe gegen KL30).
  Jetzt je 3 GND-Vias direkt neben ihren Masse-Pads.

| Befund (Fehler) | Bewertung |
|---|---|
| VM-001 (29): „Pegelübergang 5 V / 3,3 V bzw. 1,0 V“ an allen CM5-Leitungen | Das Werkzeug hält den CM5 für einen 5-V-Baustein, weil er mit 5 V gespeist wird. Nachgeprüft (`recherche/radxa-cm5-schnittstelle.md`): Umschalter-SEL und KOAX_EIN liegen auf der GPIO_VREF-Bank (= CM_3V3), GPS, I2C7 und Wachhalter-Leitungen auf festen 3,3-V-Bänken (PMUIO2, VCCIO5); I2C8, GMSL-Steuerung und CAM_TASTER auf der 1,8-V-Bank VCCIO4, passend zu VDDIO = CM_1V8 des MAX96724; CSI ist D-PHY. Keine Änderung |
| PP-001 (3): GPIO_VREF (U1.78) und U14 VDD an CM_3V3 „ohne Quelle“, U3 VI an AO_EIN | CM_3V3 liefert das Modul selbst; AO_EIN kommt über das Dioden-ODER, das das Werkzeug nicht als Strompfad zählt. Keine Änderung |
| PR-001 (2): I2C7 ohne Pull-ups | Die Pull-ups (2,2 kΩ) sitzen auf dem CM5-Modul (R95381/R95382, Radxa-Schaltplan S. 17). Keine Änderung |
| GP-001 (10): PCIe CLKREQ/PERST/WAKE (A und B), USBC_INT_N, USB_VBUSDET, I2S_MCLK, I2S_SCLK kreuzen auf In2 die Grenze 5V_SYS/GND bzw. 3V3_SYS | Die PCIe-Steuerleitungen und USB_VBUSDET schalten selten. Die I2S-Takte kreuzen die geteilte In2-Fläche nur kurz, ihre nächste Bezugslage ist das durchgehende GND auf In1. Am Muster auf Störungen im Ton achten |
| IO-001 (3): kein Filter- oder ESD-Baustein an J11–J13 | **Stimmt, offen.** Weder die USB-C-Buchsen J11–J13 noch die FAKRA-Buchsen J14–J16 haben eigene ESD-Dioden; das erste Silizium hinter der Buchse ist der Umschalter HD3SS3212 (bzw. TPS2051C an VBUS). Bei 6 Gbit/s kämen nur Dioden mit ca. 0,2 pF oder weniger in Frage, und die kosten Dämpfung in einem Budget, das schon knapp ist (Abschnitt 5, Prüfliste 15). Nicht ohne Rechnung und Messung nachrüsten – Entscheidung für den nächsten Entwurf (UEBERGABE „Ehrlich offen“) |
| PM-002 (7): FID1/FID3 0,35/0,45 mm vom Rand, J1/J8/J14–J16 über der Kante | Die Steckverbinder sitzen gewollt an der Kante. Bei den Passmarken liegt nur die Sperrfläche so nah, der Kupferpunkt hat 1,15/1,25 mm Abstand; JLCPCB setzt bei Bedarf eigene Passmarken auf den Fertigungsrand |
| DFM-001: Leiterbreite 0,09 mm | Einschnürung an Feinraster-Pads, im Generator auf 0,09 mm begrenzt (laut Generator-Kommentar JLC-Mindestmaß bei 4 Lagen). **Im JLC-DFM-Check bestätigen** (wie den Restring 0,1 mm, DFM-001/002) |
| DP-002: Gleichtakt-Abstrahlung PCIE_B_RX | Versatz 0,7 ps (ca. 0,1 mm); die 86 dBµV/m sind eine Pauschalschätzung aus dem Versatz. Keine Änderung |
| SW-001: Oberwellen von U6 im UKW-Band | Schätzung nur aus der Schaltfrequenz, und das Werkzeug nimmt für U6 2,2 MHz an (eingestellt: 500 kHz, RT offen). Am Muster mit einem Radio im Auto prüfen |

NR-001 (I2S_SCLK 0,6 mm vom Rand) und RP-001 als Fehler (MCU_SWCLK ohne GND-Via am Lagenwechsel) aus den früheren Läufen
treten nach der Neuverlegung nicht mehr auf.

| Befund (Warnung) | Bewertung |
|---|---|
| TV-001: Q1/Q7 ohne Wärmevias; U30 9 im Pad (das Werkzeug zählt ein zehntes am Padrand mit) von pauschal 15; U5, U13, U14 und die Umschalter wenige (U24–U29 je 1 Via im Pad, U27 führt das Werkzeug nicht auf) | Q1/Q7 (BSC093N15NS5, höchstens 9,3 mΩ bei 25 °C) setzen bei 3,6 A Spitze je ca. 0,12 W um, warm bis ca. 0,2 W, bei Aufnahme unter 0,05 W; ihre Drain-Pads liegen auf KL30 bzw. LTC_SENSE, nicht auf GND. U30 siehe oben und 4.1. Die übrigen Bausteine setzen nur mW bis ca. 0,1 W um (MAX38888 nur im Pufferbetrieb mehr); ihre kleinen Pads bleiben ohne Via, damit kein Lot abfließt |
| TW-001: 5V_SYS 0,2 mm, 3V3_M2 0,2 mm | 5V_SYS: kurze Stiche an den CM5-Pins (je Pin ca. 0,4–0,5 A, mehrere Pins parallel), der Strom läuft sonst über die Flächen (Abschnitt 3.3: CM5 erhält 4,82 V). 3V3_M2: die 0,2 mm sind die Messleitung R30–C34 des FB-Teilers, die seit der festen SSD-Zuleitung keinen Laststrom mehr trägt (3.3). 1V0/1V8_GMSL meldet das Werkzeug nicht mehr |
| DC-001: U2 (LTC4368) „Entkopplung 5,2 mm entfernt“ | C1 ist der RETRY-Zeitkondensator, kein Entkoppelkondensator. Keine Änderung |
| PU-001: U10 NRST und U30 XRES ohne Pull-up | NRST des STM32G030 hat einen internen Pull-up. XRES des MAX96724 ist kein Reset, sondern der Referenzwiderstand: R154 402 Ω nach GND wie im Datenblatt. Keine Änderung |
| UC-001/UC-002/UC-003: J4 VBUS ohne Kondensator und TVS; J11–J13 ohne TVS an VBUS und ohne CC-Widerstände | J4 (Service-USB) misst VBUS nur (R62 10 k zum Teiler, FUSB302); ein Kondensator ist dort nicht nötig. Ohne TVS an VBUS sind J4 und J11–J13 aber tatsächlich – siehe IO-001. J11–J13 sind keine USB-Buchsen im USB-Sinn (keine CC-Widerstände nötig) |
| ES-001: „ESD-Baustein D1 weit von J8, D7 weit von J2“ | Falsch zugeordnet: D1 und D7 sind Überspannungs-TVS des Eingangs. Richtig ist der Kern: Die Mikrofonbuchse J8 hat keinen eigenen ESD-Schutz (offen, wie IO-001). J2 ist der SWD-Stecker, nur zum Programmieren gesteckt |
| CK-002: I2S_MCLK 143 mm, I2S_SCLK 156 mm lang | Die Takte laufen vom CM5 quer über die Platine zum Codec an der Mikrofonbuchse. Als Störquelle am Muster prüfen (Radio im Auto); bei Bedarf Serienwiderstände am CM5 nachrüsten |
| SW-001 (7): Oberwellen von U6/U7/U8/U31/U32/U37 | Schätzung aus angenommenen Schaltfrequenzen (TLV62569 und TPS61175 laufen mit ca. 1,5 bzw. 1,17 MHz statt der angenommenen 0,5 MHz). Am Muster prüfen |
| DP-003 (42), CC-002 (20), RP-001 (11), CK-003 (11), GP-001 (2), GP-004, RS-001, TE-001, DS-002, DFM-001/002, PM-002 (C23) | Lagenwechsel der Paare über Vias (gewollt); langsame Signale mit 0,09–0,15 mm (Einschnürungen an Feinraster-Pads); Lagenwechsel langsamer Leitungen ohne GND-Via daneben; Takte in der Nähe der M.2-Steckplätze J5/J6 (dort hängt kein Kabel) und des Lüftersteckers J9 (PCIe-Takt als Paar über GND), dazu MIC_BUCHSE an J8 (das Mikrofonsignal selbst, kein Takt); KL15 und LUEFTER_TACHO über kleinen Lücken der Bezugsfläche; F.Cu-GND zu 59 % gefüllt (In1 ist durchgehend GND); Netze, deren Quelle das Werkzeug nicht erkennt; keine Testpunkte; kein Datenblattordner; Restring 0,1 mm (JLC-Check); Superkondensator an der Kante. Keine Änderung |

### 6.1a Kleine Kameraplatine Entwurf 3 (Lauf `kamera/2026-12-07_2120-2`, Endstand mit R132; DRC 0/0/0)

Gegenüber 6.1 (Entwurf 2) neu oder verändert, alles Übrige wie dort bewertet:

| Befund | Bewertung |
|---|---|
| PM-002 (Fehler, 3 statt 2): neu J12 0,42 mm vom Rand | Courtyard der Lüfterbuchse 0,38 mm vor der Ostkante, Lötaugen 2,7 mm. Die Buchse ist eine Option und wird von Hand gelötet. Keine Änderung |
| ES-001 (4 statt 1): D14/D15/D16 „weit von J2/J3“ | falsch zugeordnet: D14/D15 sitzen 1–2 mm hinter den TX1-Pads der USB-C-Buchse J1, D16 direkt am Koax-Koppelkondensator (Lage wie auf der Innenraumplatine, 8.2) |
| GP-001 (3 statt 1): FAN_5V, FAN_PWM_OD über Lücken der Bezugsfläche | Gleichstrom bzw. langsames Schaltsignal. Keine Änderung |
| RP-001 (Warnung, 18 statt 10), CC-002 (20 statt 15): LED_DIM_N, LED_HELL_N, FAN_EN, FAN_PWM | langsame Steuerleitungen mit 0,15 mm und Lagenwechsel ohne GND-Via daneben. Keine Änderung |
| PM-002 (Warnung): D20 0,77 mm vom Rand | LED-Pad 1,0 mm von der Nordkante (wie auf der Innenraumplatine). Keine Änderung |

### 6.3 Hauptplatine Entwurf 6 (Lauf `haupt/2026-12-07_1933-2`, Endstand `sicherung/geroutet_e6`; DRC 0/0/0)

Verlegt in Kette e6b (Variante 10), danach zwei Handkorrekturen direkt an der Platine (nicht im Generator, siehe UEBERGABE):
WLAN_PWREN am CM5-Stecker umgelegt, damit der Massepin U1.322 nicht mehr eingeschlossen ist (+ 1 Fragment-Via), und die
J8-Umrisslinie im Bestückungsdruck gekürzt (überlappte das Pin-1-Dreieck von D8). Vergleich mit 6.2 (5b):

| Befund | Bewertung |
|---|---|
| IO-001 (5b: 3), UC-002 an J4 | **Entfallen** – ESD an J11–J16, J8 (D8 USBLC6-2) und J4-VBUS (D11 SMF5.0A) eingebaut |
| GP-001 Fehler 12 (5b: 10): neu USB_H1_DP/DM (Bildschirm-USB zu J12) kreuzen auf In2 die Grenzen 5V_SYS/3V3_SYS/GND | Die Strecke läuft teils auf B.Cu über der geteilten In2. Am anderen Ende hängt ein ESP32-S3 mit **Full Speed (12 Mbit/s, Flanken 4–20 ns)** – dafür unkritisch. Für einen späteren High-Speed-Bildschirm (480 Mbit/s) müsste die Trasse auf F.Cu über In1 laufen. Keine Änderung |
| RP-001 Fehler 3: USB2_CC1, USBC_INT_N, USB_DM (Service-USB J4) ohne GND-Via am Lagenwechsel | Lagenwechsel zwischen F.Cu (Bezug In1 = GND) und B.Cu (Bezug In2); bei 5b nur unter den abgeschnittenen Warnungen. CC1 und INT_N sind langsam. USB_DM (J4, High Speed) ist der Service-Anschluss, nur in der Werkstatt gesteckt. Keine Änderung; am Muster nicht als Dauerverbindung nutzen |
| ES-001 (6, 5b: 2): D24–D26 „weit von J4/J3“, D27 23 mm von J12 | D24–D26 sitzen auf KOAX_SIG direkt vor den Umschaltern U27–U29 (zum Stecker J4/J3 gehören sie nicht; das Werkzeug ordnet nur nach Nähe zu). Sie schützen das Silizium, der Koaxweg Buchse → Koppel-C (ca. 40 mm, PoC-Drossel daneben) bleibt ohne eigene Diode. D27 (USB_H1) sitzt 17–21 mm hinter J12, weil der Nordstreifen um J12 voll ist: ca. 13 nH Vorleitung, die Diode klemmt trotzdem, nur später. Bewusst so, bei einem weiteren Entwurf näher an J12 setzen |
| UC-001 J12: kein Kondensator an VBUS | CAM2_VBUS hat wie J11/J13 den Ausgangskondensator am TPS2065C; das Werkzeug meldet J12 neu, weil J12 jetzt auch D± führt. Keine Änderung |
| UC-002 J11–J13 VBUS ohne TVS | VBUS kommt vom TPS20xxC (Strombegrenzung, Rückstromsperre); ein Schlag auf VBUS trifft dessen Ausgang. Offen, wie bei 5b; bei Bedarf eine SMF5.0A je Buchse |
| TW-001 1V8_GMSL 0,15 mm (neu) | 2,1 mm Länge, siehe 3.4: 20,2 mV gesamt. Keine Änderung |
| DP-003 44 (5b: 42), RP-001 Warnungen 8, GP-001 Warnungen 4 (LUEFTER_PWM_OD, VCAP, KL15, LUEFTER_TACHO), VM-001, PP-001, PR-001, PM-002, DFM-001/002, DP-002, SW-001, CK-002/003, CC-002, TV-001, PU-001, DC-001, RS-001, TE-001, DS-002, GP-004 | Wie 6.2 bewertet, keine neue Ursache |

Lager: Die Abfrage `jlcsearch` lieferte am Abend für alle Nummern `stock: null` (Dienst gibt keine Bestände aus); am
Mittag waren TPS2065CDBVR C353882 (906) und die übrigen ESD-Teile gelistet. SMF5.0A C46956403 ist im Lager **nicht
bestätigt** – beim Hochladen der Stückliste bei JLC prüfen.

## 7. ESD-Dioden an den Kameraleitungen: Dämpfung und Reflexion (Hauptplatine Entwurf 6, 07.12.2026)

Rechnung von Hand (kein Feldlöser): eine Diode ist eine Kapazität C quer zur Leitung, je Leitung des Paars gegen GND,
Leitungsimpedanz je Leitung Z0 = 50 Ω (100 Ω differentiell; Koax 50 Ω). Mit a = π·f·C·Z0 gilt
|S21| = 1/√(1 + a²) und |S11| = a/√(1 + a²). f = 3 GHz ist die Grundfrequenz von GMSL2 mit 6 Gbit/s, 1,5 GHz die von 3 Gbit/s.

Baustein: TI TPD4E05U06DQAR (Datenblatt SLLSEG6, `recherche/datenblaetter/TI_TPD4E05U06.pdf`): Leitungskapazität
0,5 pF typisch (gemessen bei 2,5 V Vorspannung und 1 MHz), VRWM 5,5 V, IEC 61000-4-2 ±12 kV Kontakt / ±15 kV Luft,
Klemmspannung 14 V bei 5 A (TLP). TI nennt als Anwendung HDMI 2.0 und USB 3.0 mit „Operating frequency 3 GHz“.
Die Leitungen liegen hier bei 0 V; bei 0 V ist die Kapazität etwas höher als bei 2,5 V (**ANNAHME** 0,6 pF als obere
Schätzung, im Datenblatt nur als Kurve).

| C je Leitung | 1,5 GHz: Dämpfung / Reflexion | 3 GHz: Dämpfung / Reflexion |
|---|---|---|
| 0,5 pF (typisch) | 0,06 dB / −18,6 dB | **0,24 dB / −12,8 dB** |
| 0,6 pF (obere Schätzung bei 0 V) | 0,09 dB / −17,1 dB | 0,33 dB / −11,3 dB |

Bewertung:
- Je Kameraweg sitzt **eine** Diode auf der Hauptplatine (USB-C: D21–D23 zwischen Koppel-C und Weiche 1; Koax: D24–D26
  zwischen Koppel-C und Weiche 2). Vom Budget −21 dB bei 3 GHz kostet sie 0,24–0,33 dB; nach drei Umschaltern (USB-C)
  bleiben für Kabel, Stecker und Bahnen ca. 17,7 dB statt 18 dB, im Koaxweg ca. 18,7 dB statt 19 dB.
- Die Reflexion −12,8 dB (23 % der Spannung) ist die eigentliche Last: eine weitere Stoßstelle neben Buchse, Vias und
  Umschaltern. Für die Kameraseite gilt dasselbe, sobald dort Dioden dazukommen. **Nicht simuliert:** das Zusammenspiel
  aller Stoßstellen (bräuchte S-Parameter von Kabel und Umschaltern). Am Muster die Fehlerzähler des MAX96724 je Link
  bei 6 Gbit/s auslesen; Rückfall 3 Gbit/s (dort 0,06 dB / −18,6 dB).
- Eine Diode mit 0,2–0,3 pF wäre besser (0,04–0,09 dB, −21 bis −17 dB). Gewählt wurde trotzdem der TPD4E05U06, weil er
  ein Originalteil mit lesbarem Datenblatt ist und schon auf der Platine sitzt (Service-Buchse). Die Kandidaten mit
  0,2–0,3 pF waren am 07.12.2026 nicht belegbar: PESD5V0F1BL-QYL (C7508780) und ESD7104MUTAG (C2987068) sind bei JLC
  offenbar Nachbauten ohne abrufbares eigenes Datenblatt, das Nexperia-Datenblatt war nicht abrufbar (HTTP 403). Der
  Footprint USON-10 ist derselbe wie beim onsemi ESD7104 (0,3 pF typ.) – ein späterer Tausch geht ohne Layoutänderung.
- Die Dioden sind unidirektional (klemmen negativ bei etwa −0,6 V). Der GMSL-Hub liegt bei ca. ±0,25 V um 0 V; das ist
  dieselbe Lage wie an kondensatorgekoppelten USB-3-Leitungen, für die der Baustein gedacht ist.
- Mikrofon und USB 2.0 (USBLC6-2SC6, ST-Datenblatt: 3,5 pF max.): bei 240 MHz (USB 2.0 High Speed) 0,06 dB je Leitung
  (Z0 45 Ω), für Ton ohne Bedeutung.
- Ladung bei einer Entladung in den Buchsenstift: Sie fließt durch den Koppelkondensator (100 nF) in die Diode. Am
  Kondensator entstehen zusätzlich 8 kV · 150 pF / 100 nF = 12 V (15 kV Luft: 22,5 V) → Koppel-C an den USB-C-Leitungen
  jetzt 50 V (C307331, wie am Koax) statt 16 V.

## 8. Innenraum-Kameraplatine (`pcb/kamera_innen`, Entwurf 1, 07.12.2026)

### 8.1 ESD-Dioden PESD5V0F1BL an den GMSL-Leitungen (gerechnet, keine Feldsimulation)

Datenblatt Nexperia PESD5V0F1BL-Q: Cd 0,4 pF typ. / 0,55 pF max., VRWM 5,5 V, 10 kV Kontakt. Eine Querkapazität C an einer
50-Ω-Leitung (je Leitung des Paares bzw. Koax) bei 3 GHz: Dämpfung 10·lg(1 + (πfCZ0)²), Reflexion 20·lg(x/√(1+x²)) mit x = πfCZ0.

| C | x | Dämpfung | Reflexion |
|---|---|---|---|
| 0,4 pF (typ.) | 0,188 | 0,15 dB | −14,7 dB |
| 0,55 pF (max.) | 0,259 | 0,28 dB | −12,0 dB |

Vom Budget (−21 dB bei 3 GHz, KONZEPT) gehen damit je Kameraseite 0,15–0,3 dB ab. Nicht gerechnet: Padkapazität und der
0,1 mm lange Stich zur Diode.

### 8.2 kicad-happy (Lauf `kicad_happy/kamera_innen/2026-12-07_1803`, Endstand nach den Korrekturen)

10 Fehler, 73 Warnungen, 197 Hinweise. Jeder Befund ist gegen Platine und Netzliste geprüft:

| Befund | Prüfung | Folge |
|---|---|---|
| ES-002 (Fehler, erster Lauf): kein GND-Via am USBLC6 U9 | stimmte: Pin 2 hing nur an der Fläche | **behoben**: festes Via 1,2 mm neben Pin 2 |
| PM-002 (Fehler, erster Lauf): Q23 0,32 mm vom Rand | Lichtsensor-Pad lag 0,57 mm von der Kante | **behoben**: 0,4 mm nach innen (jetzt Warnung, Pad 1,0 mm) |
| PM-002 (Fehler, 4): J2, J10 0,1 mm vom Rand; J4 über der Kante; J12-Courtyard 0,13 mm über der Kante | FFC-/FAKRA-Buchsen sitzen gewollt an der Kante; der Körper der Lüfterbuchse endet 0,33 mm vor der Kante | bleibt |
| FD-001 (Fehler): keine Passmarken | wie Kameraplatine (6.1): JLCPCB setzt sie auf den Fertigungsrand | bleibt, bei der Bestellung darauf achten |
| RP-001 (Fehler, 4): USB_DP, USB_DM, DISP_SCLK, CSI_D3 wechseln die Lage ohne GND-Via innerhalb 1 mm | USB läuft mit 12 Mbit/s; SPI-Takt bis 40 MHz hinter 33 Ω; beide Bezugslagen sind GND und im 2-mm-Raster vernäht; CSI_D3 wie 6.1 | bleibt |
| SW-001 (Fehler/Warnungen): Oberwellen der Wandler U2, U3, U7 | Hinweis ohne Layoutbezug; U7 ist derselbe TLV62569 wie U3 | bleibt, am Muster mit Radio prüfen |
| ES-001 (5): ESD-Bauteile „weit vom Stecker“ | das Werkzeug ordnet D14–D16 und U9 den falschen Steckern zu (J2/J3). Gemessen: D14/D15 1–2 mm vor den Pads von J1, D16 direkt am Koppel-C; U9 12 mm Leitungslänge hinter J1 | U9 bleibt (kein näherer Platz), Rest gegenstandslos |
| UC-001: kein Kondensator an VBUS von J1 | gewollt: erst Ferrit, dann Puffer (C3, C105); TVS D1 direkt an VBUS | bleibt |
| UC-003: CC ohne 5,1 kΩ | gewollt (ein Ladegerät liefert dann nichts) | bleibt |
| PM-002 (Warnung, 4): D20–D22 0,77 mm, Q23 vom Rand | LED-Pads 1,03 mm von der Kante; dazwischen läuft nur die 5-V-Leitung | bleibt |
| TV-001: U5 nur 3 Wärmevias | wie Kameraplatine (Pad 1 × 3 mm) | bleibt |
| CC-002 (20), RP-001 (Warnung, 15), DP-003 (4), CK-003 (4), DFM-001/002, GP-001, GP-004, BE-002, PU-001, RS-001, TE-001, DS-002 | langsame Signale mit 0,11–0,15 mm (Einschnürung an Feinraster-Pads), Lagenwechsel langsamer Leitungen, Takt zwangsläufig am Display-Stecker, Restring 0,1 mm wie beide anderen Platinen, GND-Füllung oben 49 % wegen der Antennenzone, Rest wie 6.1 | bleibt |

Nicht gerechnet für diese Platine: Spannungsabfall und Wärme.

### 8.3 Wärme im Kameragehäuse am Innenspiegel (`waerme_innen/`, Stand 07.12.2026 abends, Grenzwerte berichtigt)

Modell wie Abschnitt 4 (2D-Finite-Differenzen, 1-mm-Raster, Kupfer aus der verlegten Platine), aber für das kleine
Kameragehäuse: Gehäuseluft = Kabinenluft + (Platine + Sensormodul 1 W + Sonne) × R_Gehäuse. **ANNAHME**, nicht gemessen:
Gehäuse ca. 95 × 45 × 35 mm → 5,4 K/W; Platine → Gehäuseluft 10 W/m²K je Seite (Konvektion + Strahlung), mit Lüfter 14;
Lüfter tauscht 2 m³/h mit der Kabine; Sonne durch die Scheibe 2,4 W (schwarzes Gehäuse) bzw. 0,8 W (hell); Kabine geparkt an einem heißen Sommertag
(über 40 °C im Schatten) 65 °C, an der Scheibenoberkante 75 °C; Sensormodul 1 W mit 10 K/W zur Gehäuseluft; Wärmewiderstände der
Bauteile zur Platine siehe `lauf.py`. MAX96717 mit den Datenblatt-Höchstströmen (0,43 W; typisch etwa die Hälfte), also eher
zu warm. Grobabschätzung ±10–15 K. Verluste auf der Platine bei Aufnahme mit Bildschirm 1,25 W.

**Grenzwerte (berichtigt in der Nachprüfung):** MAX96717 **Sperrschicht ≤ 125 °C** (Datenblatt Rev. 7, „Operating Junction
Temperature“; die 105 °C sind die Umgebungstemperatur – die erste Fassung dieses Abschnitts hatte die gerechnete
Sperrschicht fälschlich mit 105 °C verglichen). ESP32-S3-WROOM-1-N4 und ALS-PT19: 85 °C Umgebung. IMX585-Modul: 85 °C
Funktion, 60 °C für die zugesicherte Bildqualität (FRAMOS-Moduldatenblatt laut Websuche; **das eigene Modul ist ungeprüft**).
Fett = über der Grenze.

| Fall (°C) | Gehäuseluft | MAX96717 (≤ 125) | ESP32 (≤ 85) | Lichtsensor (≤ 85) | Sensormodul (≤ 85) | Platine max |
|---|---|---|---|---|---|---|
| A Fahrt, Klima (Kabine 30), Bildschirm an | 55 | 84 | 76 | 74 | 65 | 79 |
| B Fahrt ohne Klima (45), Bildschirm an | 70 | 99 | **91** | **89** | 80 | 94 |
| C wie B, mit Lüfter | 50 | 73 | 66 | 64 | 60 | 69 |
| D Geparkt, Sonne (65), Parkmodus, ESP32 schläft | 88 | 111 | **95** | **95** | **98** | 107 |
| E wie D, mit Lüfter | 70 | 90 | 75 | 75 | 80 | 85 |
| F wie D, Kabine 75 | 98 | 121 | **105** | **105** | **108** | 117 |
| J wie F, mit Lüfter | 80 | 100 | 85 | 85 | **90** | 95 |
| K wie D, Lüfter + helles Gehäuse | 68 | 88 | 73 | 73 | 78 | 83 |
| L wie D, helles Alugehäuse (3 K/W), ohne Lüfter | 73 | 97 | 81 | 81 | 83 | 92 |
| M wie L, Kabine 75 | 83 | 107 | **91** | **91** | **93** | 102 |
| I Geparkt, Sonne, alles aus | 78 | 78 | 78 | 78 | 78 | 78 |

### 8.4 Wärme der Frontkamera (kleine Platine `pcb/kamera` Entwurf 3, `waerme_front/`, gleiches Modell)

Platine Entwurf 3 (54 × 38 mm), Gehäuse ca. 70 × 45 × 35 mm → 7,0 K/W (ANNAHME), Sonne 1,8 W (schwarz) bzw. 0,6 W (hell),
kein ESP32/Bildschirm. Platine 0,79 W bei Aufnahme. Entwurf 3 hat einen Lüfteranschluss als Option (nur mit USB-C-Kabel).

| Fall (°C) | Gehäuseluft | MAX96717 (≤ 125) | Sensormodul (≤ 85) | Platine max |
|---|---|---|---|---|
| A Fahrt, Klima (30) | 55 | 83 | 65 | 78 |
| B Fahrt ohne Klima (45) | 70 | 98 | 80 | 93 |
| C wie B, mit Lüfter | 49 | 72 | 59 | 67 |
| D Geparkt, Sonne (65), Kamera an | 90 | 118 | **100** | 113 |
| E wie D, mit Lüfter | 69 | 92 | 79 | 87 |
| F wie D, Kabine 75 | 100 | **128** | **110** | 123 |
| J wie F, mit Lüfter | 79 | 102 | **89** | 97 |
| K wie D, Lüfter + helles Gehäuse | 68 | 90 | 78 | 86 |
| L wie D, helles Alugehäuse (4 K/W), ohne Lüfter | 75 | 103 | 85 | 98 |
| M wie L, Kabine 75 | 85 | 113 | **95** | 108 |
| I Geparkt, Sonne, alles aus | 78 | 78 | 78 | 78 |

Bewertung (8.3 und 8.4, nach der Berichtigung):
- **Der Kamerachip (MAX96717) ist nicht das Problem:** Er bleibt in fast allen Fällen unter 125 °C Sperrschicht (Ausnahme:
  Frontkamera, schwarzes Gehäuse, 75 °C Kabine). Begrenzend sind der **Bildsensor** (85 °C) und bei der Innenraumkamera der
  **ESP32 in der 85-°C-Ausführung**. Die 105-°C-Ausführung (…-H4, pin- und lötgleich, bei JLC nicht geführt) würde den ESP32
  als Engpass beseitigen.
- **Während der Fahrt** reicht es ohne Lüfter (Sensor ≤ 81 °C bei 45 °C Kabine); nur der ESP32 liegt ohne Klimaanlage mit
  91 °C über seiner Grenze.
- **Geparkt in der Sonne mit laufender Kamera** wird der Bildsensor ohne Lüfter im schwarzen Gehäuse zu warm (98–100 °C).
  Zwei Wege führen knapp unter die Grenze: **Lüfter** (E: 79–80 °C) oder **helles Alugehäuse ohne Lüfter** (L: 83–85 °C).
  Bei 75 °C Kabine reicht keiner von beiden.
- **Der Lüfter ist damit keine Pflicht** (so stand es in der ersten Fassung), sondern eine von zwei Möglichkeiten, im Sommer
  geparkt länger aufzunehmen. Unverzichtbar ist die **Abschaltung über die Temperatur** in der Firmware (der MAX96717 misst
  seine Sperrschicht selbst, Register REGADCBIST; die Innenraumplatine hat zusätzlich den NTC). Ausgeschaltet heizt sich
  das Gehäuse nur auf ca. 77–78 °C auf.
- Größter Einzelposten ist die **Sonne**: helles Gehäuse oder Sonnenschild bringen 8–10 K.
- Unsicherheit: Gehäuse, Sonne, Kabinentemperatur, Lüfterwirkung und die 1 W des Sensormoduls sind Annahmen; die Fälle
  L und E liegen so knapp an der Grenze, dass erst eine Messung am Muster entscheidet.
- Spannungsabfall auf diesen Platinen nicht gerechnet (höchstens ca. 0,7 A an 5 V, Flächen auf 4 Lagen).

## 9. Dämpfungsbudget der Kamerastrecke, GMSL2 6 Gbit/s (`kanal/budget.py`, Rohwerte `kanal/ergebnis.txt`, 07.12.2026)

Grenze: Einfügedämpfung Chip zu Chip **höchstens 21,0 dB bei 3,0 GHz** (MAX96724/MAX96717 Datenblatt S. 1). Gerechnet für die
Heckkamera (Kamera 3, längster Platinenweg). Leitungslängen aus den verlegten Platinen (Hauptplatine E6: USB-C 80 mm mit
zwei Umschaltern, Koax 95 mm mit PoC-Drossel; Kameraplatine 11 / 20 mm). Belegt: Umschalter (TI, ca. 1,0 dB bei 3 GHz), ESD
(Abschnitte 7 und 8.1), Dacar 302-4 (LEONI-Datenblatt 0,88 dB/m), RG174 (Datenblätter 1,4–2,0 dB/m), STP AWG26 1,8 / 2,2 dB/m
(MAX96717). **ANNAHME:** Leiterbahn 0,16 dB/cm, Steckverbindungen, Vias, Koppel-C, Fehlanpassung, PoC-Drosseln, USB-C-Kabel.
„Heiß/gealtert“ = Kabeldämpfung × 1,2.

| Weg | Strecke ohne Kabel | Kabel | max. Länge kalt / heiß | Reserve bei 2 m / 5 m (heiß) |
|---|---|---|---|---|
| USB-C | 6,8 dB (davon 3 Umschalter 3,0 dB) | gutes USB-3.x-Kabel 28 AWG, 2,0 dB/m | 7,1 / 5,9 m | +9,4 / +2,2 dB |
| USB-C | | übliches USB-3.x-Kabel 30–32 AWG, 2,8 dB/m | 5,1 / 4,2 m | +7,5 / **−2,6 dB** |
| USB-C | | Kabel an der USB-3.0-Grenzkurve, 4,0 dB/m | 3,6 / 3,0 m | +4,6 / **−9,8 dB** |
| Koax | 6,1 dB (2 Umschalter, 2 PoC-Drosseln) | LEONI Dacar 302-4, 0,88 dB/m | 17 / 14 m | +12,8 / +9,7 dB |
| Koax | | RG174, 2,0 dB/m | 7,5 / 6,2 m | +10,1 / +2,9 dB |

Bewertung:
- **Front- und Innenraumkamera (1,5–2 m): mit jedem vollwertigen USB-C-Kabel ausreichend** (≥ 4,6 dB Reserve).
- **Heck (3–5 m) über USB-C: nur mit einem sehr guten Kabel**, mit einem üblichen 5-m-Kabel fehlen heiß ca. 3 dB. Dazu: Das
  Kabel muss ein vollwertiges USB-C-Kabel mit SuperSpeed-Adern sein (viele lange USB-C-Kabel führen nur USB 2.0 und haben die
  Adern gar nicht), und **aktive Kabel (mit Verstärkerchip) gehen sehr wahrscheinlich nicht** (der Chip verstärkt je Ader nur in
  eine Richtung, GMSL2 schickt den Rückkanal aber über dasselbe Paar zurück) – passiv sind 5 m mit SuperSpeed-Adern kaum zu kaufen.
- **Heck über Koax: deutlich sicherer** (Dacar 302 fast 10 dB Reserve bei 5 m, selbst RG174 knapp 3 dB). Empfehlung: Heck mit
  Koax (FAKRA) verkabeln, USB-C für vorne und innen.
- Größter Posten auf den Platinen sind die Umschalter (3 dB im USB-C-Weg), nicht die ESD-Dioden (0,5 dB).
- Rückfallstufe: Mit 3 Gbit/s (Grenze 19,5 dB bei 1,5 GHz, Verluste dort ca. 0,7×) reicht der Link fast immer, dann aber nur
  4K25 statt 4K30.
- Nachprüfung: Die 2,0 dB/m für ein „gutes“ USB-C-Kabel sind optimistisch (die USB-Grenzkurve erlaubt ca. 4 dB/m, übliche
  Kabel liegen eher bei 2,5–3 dB/m). Am Ergebnis ändert das nichts: 2 m gehen, 5 m über USB-C nicht verlässlich.
- Nicht gerechnet: Rückflussdämpfung/Reflexionen und Augendiagramm (bräuchte S-Parameter von Umschalter, Steckern und Kabel).
  Endgültig klärt das nur der Linktest am Muster (Lock, Fehlerzähler des MAX96724, KONZEPT Risiko 4).
