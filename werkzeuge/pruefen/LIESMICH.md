# Prüfwerkzeuge (Stand 07.12.2026)

Mit diesen Skripten ist der Endstand von Entwurf 5b nachgeprüft worden (ERGEBNISSE Abschnitt 3.3, 4.1 und 6, UEBERGABE).
Nach jeder Neuverlegung in dieser Reihenfolge laufen lassen: `fertigung.sh` → `sim_neu.sh` → `kh_lauf.sh` → `ansichten.sh`.
Python-Skripte, die eine Platine laden, brauchen KiCads Python: vorher `. pcb/hauptplatine/werkzeuge/umg.sh` (wechselt den
Ordner, daher absolute Pfade angeben).

| Skript | Zweck | Aufruf |
|---|---|---|
| `sim_neu.sh` | Spannungsabfall und Wärme der verlegten Hauptplatine neu rechnen (ca. 2 min) | `werkzeuge/pruefen/sim_neu.sh` |
| `kh_lauf.sh` | kicad-happy für eine Platine; Ergebnis unter `simulation/kicad_happy/<name>/<Zeit>/` (ca. 2 min). Nutzt `~/.cache/kicad-happy` (Stand 6b9767e) und klont es neu, falls es fehlt | `werkzeuge/pruefen/kh_lauf.sh haupt pcb/hauptplatine dashcam-haupt` bzw. `kamera pcb/kamera dashcam-kamera` |
| `kh_befunde.py` | Einzelbefunde eines kicad-happy-Laufs je Regel; mit `KH_MEHR=-v` ausführlich | `python3 kh_befunde.py <laufordner> [beispiele] [REGEL ...]` |
| `ansichten.sh` | Nahansichten (Wandler, SSD-Zuleitung, MAX96724, Mikrofon, TPS61175) nach `pcb/hauptplatine/ausgabe/` | `werkzeuge/pruefen/ansichten.sh` |
| `ansicht.py` | Einen Ausschnitt zeichnen (Layout-Koordinaten = KiCad − (50, 76)), Netze hervorheben | `python3 ansicht.py board.kicad_pcb bild.png x0 y0 x1 y1 NETZ1,NETZ2` |
| `eingangs_c.py` | Abstand VIN-Pin → nächster Kondensator nach GND (Mitte zu Mitte) | `python3 eingangs_c.py board U6=3 U7=4 U8=4 U31=4 U32=4 U4=4,5,6,21,22,23 U37=3,4` |
| `netze_laenge.py` | Bahnlänge je Lage und Zahl der Vias | `python3 netze_laenge.py board NETZ ...` |
| `schmal.py` | Schmalste Stellen der Leistungsnetze, Abstand der Passmarken zum Rand | `python3 schmal.py board` |
| `via_im_pad.py` | Vias, die ein SMD-Pad berühren | `python3 via_im_pad.py board` |
| `gnd_inseln.py` | Nicht angebundene GND-Flächeninseln | `python3 gnd_inseln.py board 50 76` |
| `modelle_pruefen.py` | Bauteile ohne 3D-Modell | `python3 modelle_pruefen.py board` |

Dazu im Projekt: `simulation/spannungsabfall/bahn_abfall.py` (Abfall über Bahnen, Vias und Pads eines Netzes).
