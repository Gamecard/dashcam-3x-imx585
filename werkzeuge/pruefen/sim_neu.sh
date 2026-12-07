#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Spannungsabfall (Abschnitt 3.3) und Wärme (4.1) auf der aktuell verlegten Hauptplatine neu rechnen. Dauer ca. 2 min.
# Rohausgaben: simulation/spannungsabfall/lauf.log, simulation/waerme/lauf.log; Ergebnisse in den jeweiligen ergebnis.txt.
W=$(cd "$(dirname "$0")" && pwd); D=$(cd "$W/../.." && pwd)
. "$D/pcb/hauptplatine/werkzeuge/umg.sh" >/dev/null 2>&1
cd "$D/simulation/spannungsabfall" || exit 1
echo "extract $(date +%H:%M)"; timeout 900 nice python3 extract.py 2>&1 | grep -v Debug | tail -1
echo "run $(date +%H:%M)"; timeout 1800 nice python3 run.py > lauf.log 2>&1; echo "run exit $?"
echo "plot $(date +%H:%M)"; timeout 900 nice python3 plot.py 2>&1 | grep -v Debug | tail -1
cd ../waerme || exit 1
echo "extrahieren $(date +%H:%M)"; timeout 900 nice python3 extrahieren.py 2>&1 | grep -v Debug | tail -1
echo "lauf $(date +%H:%M)"; timeout 2400 nice python3 lauf.py > lauf.log 2>&1; echo "lauf exit $?"
echo "fertig $(date +%H:%M)"
