# SPDX-License-Identifier: GPL-3.0-or-later
"""Auswertung lauf.json: Sollbreiten (bei festem Mittenabstand) und Bild impedanz.png."""
import json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = json.load(open("lauf.json"))
ZIEL = [("MIPI-CSI / GMSL2 (Platine) 100 Ω", 100), ("GMSL2 im USB-C-Kabel ~90 Ω", 90), ("USB 90 Ω", 90), ("PCIe 85 Ω", 85)]
out = {}
fig, ax = plt.subplots(figsize=(9, 5.5))
for c, col in (("0.45", "#d62728"), ("0.5", "#1f77b4")):
    w = np.array([a for a, b in d["kurve"][c]]); z = np.array([b for a, b in d["kurve"][c]])
    ax.plot(w, z, "o-", color=col, label=f"Mittenabstand {c.replace('.', ',')} mm")
    for n, zt in ZIEL:
        wt = float(np.interp(zt, z[::-1], w[::-1]))       # z fällt mit w
        out[f"{n} @ Mittenabstand {c}"] = round(wt, 3)
for z1, z2, t, col in ((90, 110, "MIPI/GMSL 100 Ω ±10 %", "#d62728"), (72.25, 97.75, "PCIe 85 Ω ±15 %", "#1f77b4")):
    ax.axhspan(z1, z2, color=col, alpha=0.07, label=t)
for k, (zz, lab) in {"0.2/0.45": ("MIPI/GMSL Haupt", 0), "0.25/0.45": ("PCIe/USB Haupt", 0), "0.2/0.5": ("Kamera", 0)}.items():
    w = float(k.split("/")[0]); z = d["ist"][k]["0.035/0.015"][0]
    ax.plot([w], [z], "k*", ms=13); ax.annotate(f"{zz} {k}: {z:.0f} Ω", (w, z), xytext=(8, 6), textcoords="offset points", fontsize=8)
ax.set_xlabel("Leiterbreite [mm]"); ax.set_ylabel("Differenzielle Impedanz [Ω]")
ax.set_title("Außenlage über GND, JLC04161H-7628 (Prepreg 0,21 mm, εr 4,4), mit Lötstopplack")
ax.grid(alpha=.3); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig("impedanz.png", dpi=120)
json.dump(out, open("breiten.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v)
