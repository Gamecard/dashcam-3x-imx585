# SPDX-License-Identifier: GPL-3.0-or-later
"""Vias, die ein SMD-Pad berühren (Lötstopp-Öffnung), mit Maßen auflisten. Aufruf: python3 via_im_pad.py board.kicad_pcb"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
            continue
        ly = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        sh = p.GetEffectivePolygon(ly)
        for v in vias:
            r = v.GetWidth(ly) // 2
            pos = v.GetPosition()
            if sh.Collide(pcbnew.VECTOR2I(pos.x, pos.y), r):
                inside = sh.Contains(pcbnew.VECTOR2I(pos.x, pos.y))
                sz = p.GetSize(ly) if hasattr(p, "GetSize") else None
                print(f"{fp.GetReference()}.{p.GetNumber()} {p.GetNetname():10s} Pad {mm(sz.x):.2f}x{mm(sz.y):.2f} | Via {mm(v.GetWidth(ly)):.2f}/{mm(v.GetDrillValue()):.2f} "
                      f"{'Mitte im Pad' if inside else 'Rand berührt'} bei ({mm(pos.x):.2f}, {mm(pos.y):.2f})")
