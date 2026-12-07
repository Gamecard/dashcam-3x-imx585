# Lizenz – Dashcam mit drei Kameras (Hauptplatine, Innenraum-Kameraplatine, Kameraplatine Front/Heck)

Stand 07.12.2026.

## Zwei Lizenzen: Hardware und Software

| Teil | Dateien | Lizenz |
|---|---|---|
| **Hardware-Entwurf** | KiCad-Dateien, Gerber- und Fertigungsdaten, Stücklisten, Bilder, Beschreibungen (`*.md`), Ergebnisdateien der Simulationen | CERN-OHL-W v2, Text in [`LICENSE`](LICENSE) |
| **Software** | Programmcode: `pcb/*/generator/`, `pcb/*/werkzeuge/`, `pcb/*/bauen.sh`, `pcb/*/fertigung.sh`, `werkzeuge/`, Skripte in `simulation/` – jede dieser Dateien trägt die Zeile `SPDX-License-Identifier: GPL-3.0-or-later` | GNU General Public License Version 3 oder später, Text in [`LICENSE-GPL-3.0.txt`](LICENSE-GPL-3.0.txt) |

Die mit dem Programmcode **erzeugten** Dateien (Schaltplan, Platine, Fertigungsdaten) sind Hardware-Entwurf und stehen
unter der CERN-OHL-W v2, nicht unter der GPL.

Auf allen drei Platinen steht die Lizenz im Bestückungsdruck der Rückseite: `LIZENZ: CERN-OHL-W V2`.

## Lizenz des Hardware-Entwurfs

Der Entwurf steht unter der **CERN Open Hardware Licence Version 2 – Weakly Reciprocal (CERN-OHL-W v2)**,
SPDX-Kennung `CERN-OHL-W-2.0`. Der vollständige, maßgebliche Lizenztext liegt in der Datei [`LICENSE`](LICENSE)
(Quelle: <https://ohwr.org/cern_ohl_w_v2.txt>).

### Hinweis nach der Lizenz (Notice)

```
Copyright Gamecard 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-W v2.

You may redistribute and modify this source and make products using it under
the terms of the CERN-OHL-W v2 (https://ohwr.org/cern_ohl_w_v2.txt).

This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING
OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE.
Please see the CERN-OHL-W v2 for applicable conditions.

Source location: https://github.com/Gamecard/dashcam-3x-imx585

As per CERN-OHL-W v2 section 4, should You produce hardware based on this
source, You must where practicable maintain the Source Location visible on
the board or other products you make using this source.
```

### Was das praktisch heißt (Kurzfassung, maßgeblich ist der Lizenztext)

- **Erlaubt:** nachbauen, ändern, weitergeben und auch verkaufen – privat wie gewerblich.
- **Bedingung (schwach wechselseitig):** Wer den Entwurf ändert und geänderte Dateien oder danach gebaute Platinen
  weitergibt, muss die geänderten Quelldateien dieses Entwurfs unter derselben Lizenz zugänglich machen und die Hinweise
  (Urheber, Lizenz, Quellort) erhalten.
- **Nicht erfasst:** fremde Teile, die nur zusammen mit dem Entwurf verwendet werden.

## Lizenz der Software

Der Programmcode ist freie Software: Er darf unter den Bedingungen der **GNU General Public License**, wie von der Free
Software Foundation veröffentlicht, weitergegeben und verändert werden – Version 3 der Lizenz oder (nach Wahl) jede
spätere Version (SPDX-Kennung `GPL-3.0-or-later`). Der vollständige Lizenztext liegt in
[`LICENSE-GPL-3.0.txt`](LICENSE-GPL-3.0.txt) (Quelle: <https://www.gnu.org/licenses/gpl-3.0.txt>).

```
Copyright (C) 2026 Gamecard

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
```

Kurz: benutzen, ändern und weitergeben ist erlaubt; wer geänderten Code weitergibt, muss ihn ebenfalls unter der GPL
offenlegen.

## Was NICHT unter diesen Lizenzen steht

- **KiCad-Bibliotheken:** Symbole, Footprints und 3D-Modelle aus den KiCad-Standardbibliotheken bleiben unter deren Lizenz
  (CC BY-SA 4.0 mit der Ausnahme, dass sie in eigenen Entwürfen ohne weitere Auflagen verwendet werden dürfen). Die
  3D-Modelle in `pcb/*/dashcam_*.3dshapes/` sind eigene Nachbauten aus Footprint- und Datenblattmaßen.
- **Herstellerdaten:** Datenblätter gehören den jeweiligen Herstellern und liegen nicht im Repository; `recherche/` enthält
  nur eigene Auszüge und Zusammenfassungen mit Quellenangabe.
- **Fremde Werkzeuge:** Freerouting (Autorouter) und kicad-happy (Prüfwerkzeug) werden nur benutzt und liegen nicht bei.
- **Marken:** Hersteller- und Produktnamen (z. B. Sony, Analog Devices, Radxa, Rockchip, Texas Instruments, Espressif,
  JLCPCB, LCSC, Waveshare, Displaytech, Noctua) dienen nur der Bezeichnung. Dieses Projekt steht in keiner Verbindung zu
  den genannten Herstellern.

---

**English summary:** Hardware design of a DIY three-camera dashcam (main board, cabin camera board with display
connector, front/rear camera board). Hardware design files are licensed under CERN-OHL-W v2 (weakly reciprocal), see
`LICENSE`; program code (generators, tools, simulation scripts) under GPL-3.0-or-later, see `LICENSE-GPL-3.0.txt`.
KiCad library parts and manufacturer data are not covered by these licences.
