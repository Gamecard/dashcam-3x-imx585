# SPDX-License-Identifier: GPL-3.0-or-later
"""Haltezeit nach KL30-Ausfall aus ergebnis.json (Zeit bis 5V_SYS erstmals unter 3,6 V, Mindestspannung des CM5)."""
import json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HIER = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HIER, "ergebnis.json")))
fig, ax = plt.subplots(figsize=(8, 4.8))
for pref, suf, lab, st in (("H", "25F", "25 F, Datenblattkurve MAX38888", "o-"), ("H", "20F", "20 F (−20 %), Datenblattkurve", "s--"), ("HM", "25F", "25 F, altes Modell Mittelstrom 2,0 A", "^:")):
    xs, ys = [], []
    for k, v in sorted(d.items(), key=lambda kv: kv[1].get("P", 0)):
        if k.startswith(pref + "_") and k.endswith(suf) and "P" in v:
            xs.append(v["P"]); ys.append(max(v["t_unter_3.6V_s"] or 0, 0.002))
    if xs: ax.semilogy(xs, ys, st, label=lab)
ax.axhline(4, color="r", ls=":"); ax.text(1.0, 4.3, "Konzept: ca. 4 s", color="r", fontsize=8)
ax.set_xlabel("Leistung an 5V_SYS im Pufferbetrieb [W]"); ax.set_ylabel("Haltezeit bis 5V_SYS < 3,6 V [s]")
ax.set_title("Superkondensator-Nachlauf (MAX38888, 2,61 V -> Preserve 1,5 V)"); ax.grid(alpha=.3, which="both"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(HIER, "lauf", "halten.png"), dpi=110)
