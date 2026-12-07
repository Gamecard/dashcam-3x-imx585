# SPDX-License-Identifier: GPL-3.0-or-later
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.."
Z=$PWD/zwischen; UMG=$Z/umgebung; mkdir -p "$UMG"/{kicad-config,kicad-cache,xdg-cache,home,xdg-config,xdg-state}
export KICAD_CONFIG_HOME="$UMG/kicad-config" KICAD_CACHE_HOME="$UMG/kicad-cache" XDG_CACHE_HOME="$UMG/xdg-cache"
export KICAD10_SYMBOL_DIR=/usr/share/kicad/symbols KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints KICAD10_3DMODEL_DIR=/usr/share/kicad/3dmodels
JAR=${FREEROUTING_JAR:?Pfad zu freerouting-2.5.0.jar in FREEROUTING_JAR angeben}
