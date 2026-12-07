# SPDX-License-Identifier: GPL-3.0-or-later
"""Alle Fehler/Warnungen eines kicad-happy-Laufs je Regel mit Beispielen. Aufruf: kh_befunde.py <laufordner> [max_beispiele] [REGEL...]"""
import json, sys, os, glob
from collections import defaultdict
lauf = sys.argv[1]; n_max = int(sys.argv[2]) if len(sys.argv) > 2 else 3; nur = set(sys.argv[3:])
gruppen = defaultdict(list)
for f in sorted(glob.glob(os.path.join(lauf, "*.json"))):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    for fi in d.get("findings", []) or []:
        sev = fi.get("severity", "?")
        if sev not in ("error", "warning"):
            continue
        rid = fi.get("rule_id") or fi.get("id") or "?"
        txt = (fi.get("message") or fi.get("title") or fi.get("summary") or "")
        if "-v" in os.environ.get("KH_MEHR", ""):
            txt += " | " + str(fi.get("description", ""))[:300] + " | Netze " + str(fi.get("nets", ""))[:120] + " | Teile " + str(fi.get("components", ""))[:80]
        gruppen[(rid, sev)].append((os.path.basename(f), txt))
for (rid, sev), lst in sorted(gruppen.items(), key=lambda e: (e[0][1] != "error", e[0][0])):
    if nur and rid not in nur:
        continue
    print(f"{rid:9s} {sev:8s} {len(lst):3d}")
    for quelle, txt in lst[:n_max]:
        print(f"    [{quelle}] {txt[:230]}")
