#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# =============================================================================
#  Dashcam – Hauptplatine Radxa CM5: Neubau (Entwurf 4, 06.12.2026)
#  Hier: Schaltplan -> ERC -> Netzliste -> Netzlisten-Wächter -> Schaltplan-PDF + Stückliste (löscht zwischen/)
#  Danach: werkzeuge/kette.sh 16 (Platzierung, feste Leitungen, Freerouting, Flächen, DRC; ~75 min) -> ./fertigung.sh
#  Verlegter, DRC-sauberer Stand gesichert in sicherung/geroutet_sauber.kicad_pcb
#  Aufruf: ./bauen.sh        Benötigt: KiCad 10 (kicad-cli), python3
# =============================================================================
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$(readlink -f "$0")")"
G=generator/dashcam_haupt.py
DIR="$PWD"; Z="$DIR/zwischen"; A="$DIR/ausgabe"; P=dashcam-haupt
rm -rf "$Z"; mkdir -p "$Z" "$A"
UMG="$Z/umgebung"; mkdir -p "$UMG"/{kicad-config,kicad-cache,xdg-cache}
export KICAD_CONFIG_HOME="$UMG/kicad-config" KICAD_CACHE_HOME="$UMG/kicad-cache" XDG_CACHE_HOME="$UMG/xdg-cache"
export KICAD10_SYMBOL_DIR="${KICAD10_SYMBOL_DIR:-/usr/share/kicad/symbols}"
export KICAD10_FOOTPRINT_DIR="${KICAD10_FOOTPRINT_DIR:-/usr/share/kicad/footprints}"
export KICAD10_3DMODEL_DIR="${KICAD10_3DMODEL_DIR:-/usr/share/kicad/3dmodels}"
schritt() { echo; echo "== $*"; }

schritt "1 Schaltplan, Bibliotheken, Symbole, Footprints"
python3 $G schaltplan
schritt "2 ERC"
kicad-cli sch erc --format json --severity-all -o "$Z/erc.json" "$P.kicad_sch" >/dev/null
kicad-cli sch erc --format report --severity-all -o "$A/erc-bericht.txt" "$P.kicad_sch" >/dev/null
python3 $G bericht-erc "$Z/erc.json" "$A/erc-zusammenfassung.txt"
schritt "3 Netzliste + Netzlisten-Wächter"
kicad-cli sch export netlist -o "$A/$P.net" "$P.kicad_sch" >/dev/null
python3 $G pruefe-netzliste "$A/$P.net"
schritt "4 Schaltplan-PDF und Stückliste"
kicad-cli sch export pdf -o "$A/${P}_schaltplan.pdf" "$P.kicad_sch" >/dev/null
kicad-cli sch export bom -o "$A/stueckliste.csv" \
  --fields 'Reference,Value,Footprint,LCSC,MPN,Manufacturer,Bemerkung,${QUANTITY}' \
  --labels 'Referenzen,Wert,Footprint,LCSC,MPN,Hersteller,Bemerkung,Anzahl' \
  --group-by 'Value,Footprint,LCSC' "$P.kicad_sch" >/dev/null
rm -rf "$Z" "$DIR"/*-backups
echo; echo "== FERTIG (Stufe 1). Ausgaben in ausgabe/:"; ls -1 "$A"
