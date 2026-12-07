# SPDX-License-Identifier: GPL-3.0-or-later
"""Fehlende 3D-Modelle einer Platine auflisten. Aufruf: python3 modelle_pruefen.py board.kicad_pcb"""
import sys, os, pcbnew
pfad = sys.argv[1]
b = pcbnew.LoadBoard(pfad)
proj = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(pfad))
env = {"KICAD10_3DMODEL_DIR": "/usr/share/kicad/3dmodels", "KICAD9_3DMODEL_DIR": "/usr/share/kicad/3dmodels",
       "KICAD8_3DMODEL_DIR": "/usr/share/kicad/3dmodels", "KIPRJMOD": proj}
fehlt = {}
ohne = []
for fp in b.GetFootprints():
    ms = list(fp.Models())
    if not ms:
        ohne.append(fp.GetReference())
    for m in ms:
        f = m.m_Filename
        for k, v in env.items():
            f = f.replace("${%s}" % k, v)
        if not os.path.exists(f):
            alt = os.path.splitext(f)[0] + ".wrl"
            if not os.path.exists(alt):
                fehlt.setdefault(m.m_Filename, []).append(fp.GetReference())
print("ohne Modell:", ", ".join(sorted(ohne)) or "-")
for k, v in fehlt.items():
    print("FEHLT", k, "->", ", ".join(sorted(v)))
