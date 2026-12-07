# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Hilfen aus einem früheren Routing-Skript."""


def lose_enden_entfernen(board):
    """Leiterbahnstücke mit einem freien Ende (keine Bahn, kein Via, kein Pad desselben Netzes) wiederholt löschen –
    z. B. feste Stummel, an die Freerouting am Ende nicht angeschlossen hat (sonst Antennen)."""
    import pcbnew
    n = 0
    while True:
        bahnen = [t_ for t_ in board.GetTracks() if t_.GetClass() == "PCB_TRACK"]
        vias = [t_ for t_ in board.GetTracks() if t_.GetClass() == "PCB_VIA"]
        pads = [p_ for fp in board.GetFootprints() for p_ in fp.Pads()]
        weg = []
        for t_ in bahnen:
            for e in (t_.GetStart(), t_.GetEnd()):
                nc, ly = t_.GetNetCode(), t_.GetLayer()
                ok = any(v.GetNetCode() == nc and abs(v.GetPosition().x - e.x) <= 2000 and abs(v.GetPosition().y - e.y) <= 2000
                         for v in vias)
                ok = ok or any(p_.GetNetCode() == nc and p_.IsOnLayer(ly) and p_.HitTest(e) for p_ in pads)
                ok = ok or any(o is not t_ and o.GetNetCode() == nc and o.GetLayer() == ly and o.HitTest(e, 1000)
                               for o in bahnen)
                if not ok:
                    weg.append(t_)
                    break
        # Signal-Vias, an denen höchstens eine Bahn endet und kein Pad liegt (GND-Vias binden Flächen an -> bleiben)
        flaechen_netze = {z.GetNetname() for z in board.Zones() if not z.GetIsRuleArea()}
        for v in vias:
            if v.GetNetname() in flaechen_netze or v.GetNetname() == "GND":
                continue
            p = v.GetPosition()
            an = [t_ for t_ in bahnen if t_.GetNetCode() == v.GetNetCode() and t_.HitTest(p, 1000)]
            k = len(an) + sum(1 for p_ in pads if p_.GetNetCode() == v.GetNetCode() and p_.HitTest(p))
            # weg, wenn höchstens ein Anschluss oder alle Bahnen auf derselben Lage (Via verbindet nichts)
            if k <= 1 or (len({t_.GetLayer() for t_ in an}) == 1 and k == len(an)):
                weg.append(v)
        if not weg:
            return n
        for t_ in weg:
            board.Delete(t_)
        n += len(weg)
