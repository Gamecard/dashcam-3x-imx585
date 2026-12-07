# Dashcam mit drei Kameras – 3× Sony IMX585 (4K) über GMSL2, Radxa CM5

**English summary:** A DIY three-camera dashcam (front, cabin, rear), each camera a Sony IMX585 (4K, 30 fps, RAW) behind
a MAX96717 GMSL2 serializer. The cameras connect to the hidden main unit either through a USB-C cable used as a plain
shielded twisted-pair cable (own pinout, not USB) or through a FAKRA coax cable with power over coax – selected just by
which cable is plugged in. The main board carries a Radxa CM5 (RK3588S), a MAX96724 deserializer, an M.2 NVMe SSD, GPS,
accelerometer, audio codec, a supercapacitor buffer and an automotive input stage (reverse polarity, load dump). The
cabin camera board additionally drives a small touch display via an ESP32-S3 that receives the preview picture over
USB 2.0 running in the spare D+/D− wires of the same USB-C camera cable. This repository contains the generator-built
KiCad designs of all three boards with Gerber, BOM and pick-and-place files for JLCPCB, and the simulations
(power-up, load dump, voltage drop, thermal, impedance, GMSL2 loss budget) with their results.
Status: designed and checked by ERC/DRC and calculation; **nothing ordered, built or tested yet; no firmware exists**
(state 2026-12-07). Not affiliated with any manufacturer named. Licences: hardware design CERN-OHL-W v2 (`LICENSE`),
program code GPL-3.0-or-later (`LICENSE-GPL-3.0.txt`). The documentation is in German.

Stand: konstruiert, in KiCad geprüft (ERC/DRC) und durchgerechnet, **nicht bestellt, nicht gebaut, nicht erprobt**;
Firmware gibt es noch nicht (Unterlagen-Stand 07.12.2026). Lizenz: [`LIZENZ.md`](LIZENZ.md).

![Hauptplatine Entwurf 6](pcb/hauptplatine/ausgabe/fertigung/render_schraeg.png)

## Worum es geht

Eine Dashcam zum Selbstbauen mit drei gleichwertigen Kameras (vorne, Innenraum, Heck), jede mit dem Bildsensor
**Sony IMX585** (4K, 30 Bilder/s, Rohbild). Das Hauptgerät sitzt versteckt im Auto, sichtbar sind nur die Kameras.
Die wichtigsten Entwurfsentscheidungen ([`KONZEPT.md`](KONZEPT.md)):

- **Kameraverbindung GMSL2:** Jede Kamera hat einen Serialisierer MAX96717 (6 Gbit/s), das Hauptgerät einen
  Deserialisierer MAX96724. Je Kamera gibt es zwei Buchsen: **USB-C** (als Stecker und Kabel mit eigener Belegung,
  kein USB: ein Adernpaar GMSL2, 5 V, Kennung) und **FAKRA-Koax** (Bild und 12 V über dieselbe Ader). Welches Kabel
  steckt, erkennen die Platinen selbst – ohne Löten oder Brücken.
- **Rechner:** Radxa CM5 (RK3588S) auf eigener Trägerplatine, Bildverarbeitung (ISP) und H.265 im Modul, Aufnahme auf
  eine M.2-NVMe-SSD; WLAN/Bluetooth über einen M.2-E-Key-Steckplatz.
- **Bordnetz:** Festanschluss an Dauerplus und Zündung mit Parkmodus. Eingang mit LTC4368 und zwei MOSFETs gegen
  Verpolung und Überspannung (Load Dump), 5-V-Wandler LT8645S, Superkondensator als Puffer für sauberes Herunterfahren,
  ein kleiner Mikrocontroller (STM32G030) als Wachhalter.
- **Bedienung:** Touch-Bildschirm an der Innenraumkamera. Das Vorschaubild läuft als USB 2.0 über die freien
  D+/D−-Adern desselben USB-C-Kamerakabels zu einem ESP32-S3, der ein SPI-Display mit I2C-Touch treibt. Der
  Display-Anschluss ist für verschiedene Displays ausgelegt (Kennwiderstand im Adapter).
- **Schutz:** ESD-Dioden an allen Außenanschlüssen der drei Platinen.
- **Fertigung:** 4 Lagen, JLCPCB mit Bestückung; alle Bauteile mit LCSC-Nummern.

| Platine | Größe | Stand | Bild |
|---|---|---|---|
| Hauptplatine | 116 × 120 mm | Entwurf 6 | [oben](pcb/hauptplatine/ausgabe/fertigung/render_oben.png) |
| Kameraplatine Innenraum (mit Display-Anschluss) | 86 × 38 mm | Entwurf 1 | [oben](pcb/kamera_innen/ausgabe/fertigung/render_oben.png) |
| Kameraplatine Front/Heck | 54 × 38 mm | Entwurf 3 | [oben](pcb/kamera/ausgabe/fertigung/render_oben.png) |

![Kameraplatine Innenraum](pcb/kamera_innen/ausgabe/fertigung/render_schraeg.png)
![Kameraplatine Front/Heck](pcb/kamera/ausgabe/fertigung/render_schraeg.png)

## Inhalt des Repositorys

| Ordner / Datei | Inhalt |
|---|---|
| [`KONZEPT.md`](KONZEPT.md) | Entscheidungen, Aufbau, Rechnungen (Datenrate, Speicher, Blickwinkel), Risiken |
| [`TEILELISTE.md`](TEILELISTE.md) | Bauteile mit LCSC-Nummern und Begründung |
| [`pcb/hauptplatine/`](pcb/hauptplatine/) | Hauptplatine: KiCad-Projekt, Generator (`generator/`), Prüfliste gegen die Datenblätter ([`PRUEFLISTE.md`](pcb/hauptplatine/PRUEFLISTE.md)), Fertigungsdaten in `ausgabe/fertigung/` |
| [`pcb/kamera_innen/`](pcb/kamera_innen/) | Innenraum-Kameraplatine mit ESP32-S3 und Display-Anschluss ([`LIESMICH.md`](pcb/kamera_innen/LIESMICH.md)) |
| [`pcb/kamera/`](pcb/kamera/) | Kameraplatine Front/Heck ([`LIESMICH.md`](pcb/kamera/LIESMICH.md)); ihr Generator ist zugleich der Kern der Innenraumplatine |
| [`simulation/`](simulation/) | Rechnungen und Simulationen, Ergebnisse in [`simulation/ERGEBNISSE.md`](simulation/ERGEBNISSE.md) |
| [`werkzeuge/pruefen/`](werkzeuge/pruefen/) | Prüfskripte für die verlegten Platinen ([`LIESMICH.md`](werkzeuge/pruefen/LIESMICH.md)) |
| [`recherche/`](recherche/) | Eigene Auszüge aus Datenblättern und Herstellerunterlagen (Pinbelegungen, Grenzwerte, Bezugsquellen) |
| [`LIZENZ.md`](LIZENZ.md), `LICENSE`, `LICENSE-GPL-3.0.txt` | Lizenzen |

Die Platinen werden nicht von Hand gezeichnet, sondern von Python-Skripten erzeugt: Teileliste und Netze stehen im
Generator, daraus entstehen Schaltplan, Platzierung, die fest verlegten schnellen Leitungen (GMSL2, MIPI CSI, USB, PCIe)
und die Vorgaben für den Autorouter. In den Unterlagen wird an einigen Stellen auf eine Datei `UEBERGABE.md` verwiesen;
das ist das interne Arbeitsprotokoll, es gehört nicht zur Veröffentlichung.

## Platinen neu erzeugen

Voraussetzungen: Linux, KiCad 10 (mit `kicad-cli` und dem Python-Modul `pcbnew`), Python 3 mit `numpy`, `matplotlib`
und `Pillow`, Java und **Freerouting 2.5.0** (die JAR-Datei liegt nicht bei; ihren Pfad in der Umgebungsvariable
`FREEROUTING_JAR` angeben), für die Schaltungssimulationen `ngspice`.

```
cd pcb/kamera                 # oder pcb/kamera_innen, pcb/hauptplatine
./bauen.sh                    # Schaltplan, ERC, Netzliste, Stückliste
werkzeuge/kette.sh 16         # Platzierung, feste Leitungen, Freerouting (16 Varianten), Flächen, DRC
./fertigung.sh                # Gerber, Bohrdaten, JLCPCB-Stückliste und -Bestückungsdatei, PDFs, Bilder
```

Der Autorouter liefert nicht bei jedem Lauf dasselbe Ergebnis. Die verlegten Platinen im Repository sind die geprüften
Stände; an der Hauptplatine wurden nach dem Autorouter zwei Stellen von Hand nachgearbeitet (eine Leitung am
Modulstecker, eine Linie im Bestückungsdruck).

## Simulationen und Prüfungen

In [`simulation/ERGEBNISSE.md`](simulation/ERGEBNISSE.md), jeweils mit Annahmen und Grenzen:

- Leitungsimpedanz der Paare (eigener 2D-Feldlöser)
- Einschalten, Spannungseinbrüche und Load Dump am Eingang (ngspice, gemittelte Reglermodelle)
- Spannungsabfall und Stromdichte auf der verlegten Hauptplatine (Widerstandsnetz aus den KiCad-Daten)
- Wärme der Hauptplatine und der Kameras im Gehäuse hinter der Scheibe (2D-Finite-Differenzen, Grobabschätzung)
- Koaxspeisung der Kameras
- Dämpfungsbudget der GMSL2-Strecke für USB-C- und Koaxkabel
- Bewertung der Befunde des freien Prüfwerkzeugs [kicad-happy](https://github.com/aklofas/kicad-happy) für alle drei
  Platinen

Alle drei Platinen: ERC 0 Fehler, DRC 0 Fehler, 0 unverbundene Anschlüsse, Schaltplan und Platine stimmen überein.

## Platinen bestellen

Je Platine liegen in `pcb/<platine>/ausgabe/fertigung/`: Gerber- und Bohrdaten als ZIP, `jlcpcb_bom.csv`,
`jlcpcb_cpl.csv`, Schaltplan- und Lagen-PDF, Bilder. Aufbau: 4 Lagen, 1,6 mm, JLC04161H-7628, mit Impedanzkontrolle
bestellen. Vor einer Bestellung selbst prüfen: Lagerbestand der Teile, Lage und Drehung der Bauteile in der
Bestückungsvorschau, den DFM-Bericht des Fertigers. Einzelne Teile werden von Hand gelötet (`selbst_bestuecken.csv`).

## Stand und offene Punkte (07.12.2026)

- **Nichts davon ist gebaut oder gemessen.** Der Entwurf kann Fehler enthalten.
- **Firmware fehlt vollständig:** Wachhalter (STM32G030), Kamera- und ISP-Einrichtung auf dem CM5 (Treiber für
  MAX96724/MAX96717 und IMX585, Bildabstimmung), Aufnahme, ESP32-S3-Displayfirmware.
- **GMSL2 über USB-C-Kabel** liegt außerhalb jeder Norm. Nach der Rechnung reicht es für etwa 2 m mit jedem vollwertigen
  USB-C-Kabel; für ein 5-m-Heckkabel ist Koax der sichere Weg. Bestätigen kann das nur ein Test mit echtem Kabel.
- **Wärme:** Die Kameras sitzen hinter der Scheibe in der Sonne. Nach der Abschätzung braucht es geparkt in der Sonne
  einen Lüfter oder ein helles Metallgehäuse und in jedem Fall eine Abschaltung über die Temperatur.
- Das Display-Modul ist nicht endgültig gewählt; die Belegung des zweiten Display-Steckers der Innenraumplatine ist nicht
  an der Herstellerunterlage geprüft; eine Adapterplatine für weitere Displays fehlt.
- Gehäuse gibt es noch nicht.
- Weitere offene Punkte stehen in den jeweiligen `LIESMICH.md`, in `PRUEFLISTE.md` und in `simulation/ERGEBNISSE.md`.

## Lizenz

Hardware-Entwurf: **CERN-OHL-W v2** ([`LICENSE`](LICENSE)). Programmcode: **GPL-3.0-or-later**
([`LICENSE-GPL-3.0.txt`](LICENSE-GPL-3.0.txt)). Einzelheiten und Ausnahmen: [`LIZENZ.md`](LIZENZ.md).

## Hinweis zu Marken

Hersteller- und Produktnamen dienen nur der Bezeichnung. Dieses Projekt steht in keiner Verbindung zu den genannten
Herstellern.
