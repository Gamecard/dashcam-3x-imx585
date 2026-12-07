# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Routing-Bausteine (übernommen aus einem früheren Generator): Geometrie, feste Leitungen (Kupfer),
Freerouting-Varianten, SES-Bereinigung, Stummel kürzen, Flächen-Nachbindung, Fragment-Vias, Leistungsflächen,
Bohrungsabstände, Lagenaufbau. Die Projektwerte (URSPRUNG, LEISTUNGSNETZE …) setzt routing.py."""
import math
from pathlib import Path

URSPRUNG = (50.0, 50.0)
NETZKLASSEN = ()
VIA_LAENGE = 1.53
VIAS_SCHIEBEN = False
FLAECHENNETZE = ("GND",)
ROUTING_VIA_MM = 0.45
LEISTUNGSNETZE = ()
_KLASSEN_CACHE = {}


def klassen_abstand(netz):
    """Mindestabstand eines Netzes laut Netzklasse; unbekannte Netze 0."""
    import fnmatch
    if netz not in _KLASSEN_CACHE:
        wert = 0.0
        for _, _, ab_, muster in NETZKLASSEN:
            if any(fnmatch.fnmatchcase(netz or "", m) for m in muster):
                wert = max(wert, ab_)
        _KLASSEN_CACHE[netz] = wert
    return _KLASSEN_CACHE[netz]


def _pp(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _ps(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dy * dy
    t = 0.0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _schneiden(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


def _ss(a, b, c, d):
    if _schneiden(a, b, c, d):
        return 0.0
    return min(_ps(a, c, d), _ps(b, c, d), _ps(c, a, b), _ps(d, a, b))


def _rp(p, r):
    dx = max(r[0] - p[0], 0, p[0] - r[2])
    dy = max(r[1] - p[1], 0, p[1] - r[3])
    return math.hypot(dx, dy)


def _rs(a, b, r):
    """Abstand Strecke a–b zum Rechteck r (0 bei Berührung/Überlappung)."""
    for p in (a, b):
        if r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]:
            return 0.0
    ecken = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    return min(_ss(a, b, ecken[i], ecken[(i + 1) % 4]) for i in range(4))


def _schnittpunkt(a1, b1, a2, b2):
    x1, y1, x2, y2 = a1[0], a1[1], b1[0], b1[1]
    x3, y3, x4, y4 = a2[0], a2[1], b2[0], b2[1]
    nenner = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(nenner) < 1e-12:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / nenner
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def versatz(pts, d):
    """Parallele Linie im Abstand d (positiv = rechts der Laufrichtung; y nach unten)."""
    linien = []
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        lg = math.hypot(dx, dy)
        nx, ny = -dy / lg, dx / lg
        linien.append(((a[0] + nx * d, a[1] + ny * d), (b[0] + nx * d, b[1] + ny * d)))
    aus = [linien[0][0]]
    for (a1, b1), (a2, b2) in zip(linien, linien[1:]):
        aus.append(_schnittpunkt(a1, b1, a2, b2) or b1)
    aus.append(linien[-1][1])
    return [(round(x, 4), round(y, 4)) for x, y in aus]


def laenge(pts):
    return sum(_pp(a, b) for a, b in zip(pts, pts[1:]))


def beulen(pts, i, s0, n, extra, seite, c=0.25, breite=0.6):
    """In das achsparallele Segment i ab Koordinate s0 (x bei waagerecht, y bei senkrecht) n Rechteck-Beulen
    (45°-Ecken c) einsetzen, Gesamtzuwachs 'extra'. seite = ±1: Ausbeulung in Richtung kleinerer/größerer Quer-
    koordinate (−1 = nach oben bzw. links)."""
    a, b = pts[i], pts[i + 1]
    waag = abs(a[1] - b[1]) < 1e-6
    assert waag or abs(a[0] - b[0]) < 1e-6
    rich = (1 if b[0] > a[0] else -1) if waag else (1 if b[1] > a[1] else -1)
    h = (extra / n + 4 * c * (2 - math.sqrt(2))) / 2      # Zuwachs je Beule = 2h − 4c(2 − √2)
    if h < 2 * c + 0.02:                                    # kleiner Zuwachs: flachere Ecken
        c = 0.04
        h = (extra / n + 4 * c * (2 - math.sqrt(2))) / 2
    q = a[1] if waag else a[0]

    def P(s, quer):
        return (round(s, 4), round(quer, 4)) if waag else (round(quer, 4), round(s, 4))
    neu = [a]
    s = s0
    for _ in range(n):
        neu += [P(s, q), P(s + rich * c, q + seite * c), P(s + rich * c, q + seite * (h - c)),
                P(s + rich * 2 * c, q + seite * h), P(s + rich * (2 * c + breite), q + seite * h),
                P(s + rich * (3 * c + breite), q + seite * (h - c)), P(s + rich * (3 * c + breite), q + seite * c),
                P(s + rich * (4 * c + breite), q)]
        s += rich * (4 * c + breite + 0.8)
    return pts[:i] + neu + pts[i + 1:], h


def abgleichen(a, b, via_a=0, via_b=0, segment=None, s0=None, n=1, seite=None, c=0.25, breite=0.6):
    """Zwei Polylinien auf gleiche Länge bringen (inkl. Via-Längen): Beulen in die kürzere. segment/s0/seite:
    je Linie (dict 'a'/'b') das Segment, die Startkoordinate und die Ausbeulrichtung."""
    la, lb = laenge(a) + via_a * VIA_LAENGE, laenge(b) + via_b * VIA_LAENGE
    if abs(la - lb) <= 0.02:
        return a, b
    if la < lb:
        a, _ = beulen(a, segment["a"], s0["a"], n, lb - la, seite["a"], c, breite)
    else:
        b, _ = beulen(b, segment["b"], s0["b"], n, la - lb, seite["b"], c, breite)
    return a, b


_KLASSEN_CACHE = {}


class Kupfer:
    """Feste (gesperrte) Leiterbahnen und Vias, vor dem Freerouting gesetzt."""
    def __init__(self):
        self.seg = []
        self.via = []

    def bahn(self, a, b, w, netz, lage="F", gruppe=None):
        if _pp(a, b) > 1e-6:
            self.seg.append({"a": (round(a[0], 4), round(a[1], 4)), "b": (round(b[0], 4), round(b[1], 4)), "w": w,
                             "netz": netz, "lage": lage, "gruppe": gruppe})

    def zug(self, pts, w, netz, lage="F", gruppe=None):
        for a, b in zip(pts, pts[1:]):
            self.bahn(a, b, w, netz, lage, gruppe)

    def via_setzen(self, p, netz, d=0.6, bohr=0.3, gruppe=None):
        self.via.append({"p": (round(p[0], 4), round(p[1], 4)), "d": d, "bohr": bohr, "netz": netz, "gruppe": gruppe})

    def frei(self, art, geo, netz, lage, pads, abstand=0.15):
        """Prüft ein neues Element gegen Pads (anderer Netze) und vorhandenes Kupfer (BR_5V: 0,4 mm, DRU)."""
        a0 = max(abstand, klassen_abstand(netz))

        def ab(n):                                  # 1 µm Toleranz gegen Rundungsrauschen bei exakt passenden Lücken
            return max(a0, klassen_abstand(n)) - 0.001
        if art == "via":
            p, r, bohr = geo
            for pr, ly, pn in pads:
                if pn != netz and _rp(p, pr) < r + ab(pn):
                    return False
            for s in self.seg:
                if s["netz"] != netz and _ps(p, s["a"], s["b"]) < r + s["w"] / 2 + ab(s["netz"]):
                    return False
            for v in self.via:
                if v["netz"] != netz:
                    if _pp(p, v["p"]) < r + v["d"] / 2 + ab(v["netz"]) or _pp(p, v["p"]) < bohr / 2 + v["bohr"] / 2 + 0.5 + 1e-3:
                        return False
                elif _pp(p, v["p"]) < bohr / 2 + v["bohr"] / 2 + 0.25:
                    return False
            return True
        a, b, w = geo
        for pr, ly, pn in pads:
            if pn != netz and lage in ly and _rs(a, b, pr) < w / 2 + ab(pn):
                return False
        for s in self.seg:
            if s["netz"] != netz and s["lage"] == lage and _ss(a, b, s["a"], s["b"]) < w / 2 + s["w"] / 2 + ab(s["netz"]):
                return False
        for v in self.via:
            if v["netz"] != netz and _ps(v["p"], a, b) < w / 2 + v["d"] / 2 + ab(v["netz"]):
                return False
        return True

    def setzen(self, board, netinfo):
        import pcbnew
        from pcbnew import FromMM as mm
        ox, oy = URSPRUNG
        lagen = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu, "I1": pcbnew.In1_Cu, "I2": pcbnew.In2_Cu}
        for s in self.seg:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(mm(ox + s["a"][0]), mm(oy + s["a"][1])))
            t.SetEnd(pcbnew.VECTOR2I(mm(ox + s["b"][0]), mm(oy + s["b"][1])))
            t.SetWidth(mm(s["w"]))
            t.SetLayer(lagen[s["lage"]])
            t.SetNet(netinfo[s["netz"]])
            t.SetLocked(True)
            board.Add(t)
        for v in self.via:
            t = pcbnew.PCB_VIA(board)
            t.SetPosition(pcbnew.VECTOR2I(mm(ox + v["p"][0]), mm(oy + v["p"][1])))
            t.SetWidth(mm(v["d"]))
            t.SetDrill(mm(v["bohr"]))
            t.SetNet(netinfo[v["netz"]])
            t.SetLocked(True)
            board.Add(t)


def pad_hindernisse(board):
    """[(Rechteck x0,y0,x1,y1), Lagen {'F','B'}, Netz] aller Pads (Platinenkoordinaten)."""
    import pcbnew
    ox, oy = URSPRUNG
    aus = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            r = (pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetTop()) - oy,
                 pcbnew.ToMM(bb.GetRight()) - ox, pcbnew.ToMM(bb.GetBottom()) - oy)
            ly = set()
            if p.IsOnLayer(pcbnew.F_Cu):
                ly.add("F")
            if p.IsOnLayer(pcbnew.B_Cu):
                ly.add("B")
            if p.GetDrillSize().x > 0:
                ly |= {"F", "B", "I1", "I2"}
            if not ly:
                continue                                   # reine Pasten-/Maskenpads (z. B. Wärmepad-Fenster)
            aus.append((r, ly, p.GetNetname() or f"#pad-{fp.GetReference()}-{p.GetNumber()}"))
    return aus


# Paare: Bahnbreite/Abstand (Näherung IPC-2141 für JLC04161H-7628, h = 0,21 mm, εr 4,4 – mit dem
# JLC-Impedanzrechner bestätigen): USB 90 Ω -> 0,25/0,15 mm (Raster 0,40), Ethernet 100 Ω -> 0,20/0,20 mm (0,40)
USB_W, ETH_W, PAAR_D = 0.25, 0.2, 0.2
VIA_LAENGE = 1.53          # Durchkontaktierung L1 -> L4 (für den Längenabgleich mitgezählt)
PAARE = {"CAM": ("CAM_DP", "CAM_DM"), "HUB": ("HUB_DP", "HUB_DM"), "OTG": ("OTG_DP", "OTG_DM"),
         "ETH1": ("ETH1_P", "ETH1_N"), "ETH0": ("ETH0_P", "ETH0_N"),
         "ETH_A": ("ETH_A_P", "ETH_A_N"), "ETH_B": ("ETH_B_P", "ETH_B_N"),
         "DSI_C": ("DSI1_C_P", "DSI1_C_N"), "DSI_D1": ("DSI1_D1_P", "DSI1_D1_N"), "DSI_D0": ("DSI1_D0_P", "DSI1_D0_N")}
DSI_W = 0.2                # DSI 100 Ω wie Ethernet: 0,20/0,20 mm


def fest_aufteilen(board):
    """Feste (gesperrte) Leiterbahnen an jedem Knoten teilen: Endpunkte anderer Bahnen, Via-Mitten und
    Pad-Mitten desselben Netzes, die auf einer Bahn liegen. Freerouting erkennt Verbindungen nur an
    Bahnenden – T-Abzweige mitten auf einer Bahn zählt es sonst als unverlegt."""
    import pcbnew
    bahnen = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.IsLocked()]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    pads = [p_ for fp in board.GetFootprints() for p_ in fp.Pads()]
    n = 0
    for t in bahnen:
        # Kopien: GetStart/GetEnd liefern Verweise, SetEnd würde b_ sonst mit verändern
        a_ = pcbnew.VECTOR2I(t.GetStart().x, t.GetStart().y)
        b_ = pcbnew.VECTOR2I(t.GetEnd().x, t.GetEnd().y)
        dx, dy = b_.x - a_.x, b_.y - a_.y
        ll = dx * dx + dy * dy
        if ll == 0:
            continue
        kand = [o.GetStart() for o in bahnen if o is not t and o.GetNetCode() == t.GetNetCode()
                and o.GetLayer() == t.GetLayer()]
        kand += [o.GetEnd() for o in bahnen if o is not t and o.GetNetCode() == t.GetNetCode()
                 and o.GetLayer() == t.GetLayer()]
        kand += [v.GetPosition() for v in vias if v.GetNetCode() == t.GetNetCode()]
        kand += [p_.GetPosition() for p_ in pads if p_.GetNetCode() == t.GetNetCode() and p_.IsOnLayer(t.GetLayer())]
        teil = set()
        for q_ in kand:
            u_ = ((q_.x - a_.x) * dx + (q_.y - a_.y) * dy) / ll
            if not 1e-6 < u_ < 1 - 1e-6:
                continue
            px, py = a_.x + u_ * dx, a_.y + u_ * dy
            if abs(px - q_.x) <= 2000 and abs(py - q_.y) <= 2000:      # 2 µm
                teil.add((u_, q_.x, q_.y))
        if not teil:
            continue
        pkt = [pcbnew.VECTOR2I(x_, y_) for _, x_, y_ in sorted(teil)] + [b_]
        t.SetEnd(pkt[0])
        for c_, d_ in zip(pkt, pkt[1:]):
            neu = pcbnew.PCB_TRACK(board)
            neu.SetStart(c_)
            neu.SetEnd(d_)
            neu.SetWidth(t.GetWidth())
            neu.SetLayer(t.GetLayer())
            neu.SetNet(t.GetNet())
            neu.SetLocked(True)
            board.Add(neu)
        n += 1
    return n




def dsn_mischen(src, dst, seed):
    """Netzreihenfolge im DSN mischen (Startwert seed; 0 = unverändert). Freerouting verlegt je nach
    Reihenfolge unterschiedlich gut – mehrere Varianten, die beste wird genommen."""
    import random
    import re
    t = Path(src).read_text(encoding="utf-8")
    if seed:
        i = t.index("(network")
        j = t.index("(class", i)
        nets = re.findall(r"\s*\(net .*?\n\s*\)", t[i + len("(network"):j], re.S)
        random.Random(seed).shuffle(nets)
        t = t[:i] + "(network\n" + "".join(nets) + "\n    " + t[j:]
    Path(dst).write_text(t, encoding="utf-8")


def freerouting_varianten(jar, dsn, ses, umg, anzahl=24, parallel=6):
    """Freerouting mit `anzahl` Netzreihenfolgen laufen lassen (je `parallel` gleichzeitig) und die SES mit den
    wenigsten unverlegten Verbindungen (dann bester Punktzahl) nach `ses` kopieren."""
    import os
    import re
    import shutil
    import subprocess
    z = Path(dsn).parent
    env = dict(os.environ)
    for k_ in ("DISPLAY", "WAYLAND_DISPLAY"):
        env.pop(k_, None)
    env.update({"HOME": f"{umg}/home", "XDG_CONFIG_HOME": f"{umg}/xdg-config", "XDG_STATE_HOME": f"{umg}/xdg-state",
                "XDG_CACHE_HOME": f"{umg}/xdg-cache"})
    ergebnis = []
    s0 = int(os.environ.get("KT_SEED_START", "0"))     # weitere Netzreihenfolgen auf dieselbe Platine
    parallel = int(os.environ.get("KT_PARALLEL", parallel))
    for start in range(s0, s0 + anzahl, parallel):
        laeufe = []
        for seed in range(start, min(s0 + anzahl, start + parallel)):
            vd, vs, vl = z / f"variante{seed}.dsn", z / f"variante{seed}.ses", z / f"variante{seed}.log"
            dsn_mischen(dsn, vd, seed)
            vs.unlink(missing_ok=True)
            cmd = ["java", "-Djava.awt.headless=true", f"-Duser.home={umg}/home", "-jar", str(jar), "-de", str(vd),
                   "-do", str(vs), "--router.autorouter.max_passes=100", "--router.automatic_neckdown=" + os.environ.get("KT_NECKDOWN", "false"),
                   "--router.fanout.enabled=true", "--gui.enabled=false", "-mt", "1"]   # 1 Thread = wiederholbar
            laeufe.append((seed, vs, vl, subprocess.Popen(cmd, stdout=open(vl, "w"), stderr=subprocess.STDOUT, env=env)))
        for seed, vs, vl, pr in laeufe:
            pr.wait()
            m = re.findall(r"Auto-routing stage completed.*?final score: ([\d.]+) \((\d+) unrouted", vl.read_text())
            if m and vs.exists() and vs.stat().st_size:
                ergebnis.append((int(m[-1][1]), -float(m[-1][0]), seed))
                print(f"  Variante {seed}: {m[-1][1]} unverlegt, Punktzahl {m[-1][0]}")
            else:
                print(f"  Variante {seed}: kein Ergebnis")
    if not ergebnis:
        raise RuntimeError("Freerouting: keine Variante lieferte eine SES-Datei")
    # Reihenfolge für die Endauswahl (bauen.sh prüft die besten Kandidaten nacheinander mit DRC)
    (z / "kandidaten.txt").write_text("\n".join(str(sd) for _, _, sd in sorted(ergebnis)) + "\n")
    unv, _, seed = min(ergebnis)
    shutil.copy(z / f"variante{seed}.ses", ses)
    shutil.copy(z / f"variante{seed}.log", z / "freerouting.log")
    print(f"Freerouting: Variante {seed} gewählt ({unv} unverlegt).")


def ses_vias_bereinigen(board, ses):
    """Signal-Vias aus der SES-Datei streichen, an denen nur auf EINER Lage Leiterbahnen enden
    (Fanout-Reste von Freerouting). Objekte nach dem Import zu löschen bringt die Python-Anbindung
    von KiCad zum Absturz, darum wird die SES-Datei vor dem Import bereinigt."""
    import re
    import pcbnew
    text = Path(ses).read_text(encoding="utf-8")
    fest = {}                                   # (Netz, Lage) -> Endpunkte fester Bahnen (0,1 µm)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            for pt in (t.GetStart(), t.GetEnd()):
                fest.setdefault((t.GetNetname(), board.GetLayerName(t.GetLayer())), set()).add(
                    (round(pt.x / 100), round(-pt.y / 100)))
    tht = {(round(p_.GetPosition().x / 100), round(-p_.GetPosition().y / 100))
           for fp in board.GetFootprints() for p_ in fp.Pads() if p_.GetAttribute() == pcbnew.PAD_ATTRIB_PTH}
    raus = 0
    teile = re.split(r'(?=\(net ")', text)
    for i, teil in enumerate(teile):
        m = re.match(r'\(net "([^"]+)"', teil)
        if not m or m.group(1) == "GND":
            continue
        netz = m.group(1)
        punkte = {}
        for lage, pfad in re.findall(r'\(path (\S+) \d+\s+([-\d\s]+)\)', teil):
            z = [int(v) for v in pfad.split()]
            punkte.setdefault(lage, set()).update(zip(z[0::2], z[1::2]))
        for lage, pk in fest.items():
            if lage[0] == netz:
                punkte.setdefault(lage[1], set()).update(pk)

        def pruefe(mv):
            nonlocal raus
            xy = (int(mv.group(1)), int(mv.group(2)))
            lagen = [ly for ly, pk in punkte.items() if xy in pk]
            if len(lagen) <= 1 and xy not in tht:
                raus += 1
                return ""
            return mv.group(0)
        teile[i] = re.sub(r'\(via "[^"]+" (-?\d+) (-?\d+)\s*\)\s*', pruefe, teil)
    if raus:
        print(f"{raus} überflüssige Signal-Vias aus der SES gestrichen (nur auf einer Lage angeschlossen).")
    # Entwurf 3: Vias desselben Netzes, deren Bohrungen zu nah liegen (Mitte < 0,8 mm, Loch-Loch 0,5 mm),
    # zu einem Via zusammenlegen: zweites Via entfällt, seine Bahnenden springen auf das erste
    zus = 0
    for i, teil in enumerate(teile):
        vs = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r'\(via "[^"]+" (-?\d+) (-?\d+)\s*\)', teil)]
        ersetzt = {}
        for a_ in range(len(vs)):
            for b_ in range(a_ + 1, len(vs)):
                if vs[a_] in ersetzt or vs[b_] in ersetzt:
                    continue
                if 0 < math.hypot(vs[a_][0] - vs[b_][0], vs[a_][1] - vs[b_][1]) < 5500:     # 0,55 mm (0,1 µm)
                    ersetzt[vs[b_]] = vs[a_]
        if not ersetzt:
            continue
        for (bx, by), (ax, ay) in ersetzt.items():
            teil = re.sub(rf'\(via "[^"]+" {bx} {by}\s*\)\s*', "", teil, count=1)
            teil = re.sub(rf'(?<![\d-]){bx} {by}(?!\d)', f"{ax} {ay}", teil)
            zus += 1
        teile[i] = teil
    if zus:
        print(f"{zus} zu nahe Vias desselben Netzes zusammengelegt (Loch-Loch-Abstand).")
    # Vias verschiedener Netze mit Bohrungsabstand < 0,5 mm (Mitte < 0,8 mm): das Freerouting-Via um die
    # Differenz wegschieben (feste Vias der Platine bleiben), Bahnenden ziehen mit
    fest_v = {(round(t.GetPosition().x / 100), round(-t.GetPosition().y / 100))
              for t in board.GetTracks() if t.GetClass() == "PCB_VIA"}
    alle = []
    for i, teil in enumerate(teile):
        for m in re.finditer(r'\(via "[^"]+" (-?\d+) (-?\d+)\s*\)', teil):
            alle.append([i, int(m.group(1)), int(m.group(2))])
    alle += [[-1, x_, y_] for x_, y_ in fest_v]
    # Hindernisse für die neue Via-Lage (Einheit 0,1 µm, y nach oben wie in der SES): Bahnen der SES je Netzteil,
    # feste Bahnen und Pads der Platine je Netz
    ses_bahnen = []
    for i, teil in enumerate(teile):
        for lage, br, pfad in re.findall(r'\(path (\S+) (\d+)\s+([-\d\s]+)\)', teil):
            z = [int(v) for v in pfad.split()]
            for k_ in range(0, len(z) - 3, 2):
                ses_bahnen.append((i, z[k_], z[k_ + 1], z[k_ + 2], z[k_ + 3], int(br)))
    netz_von = {}
    for i, teil in enumerate(teile):
        m = re.match(r'\(net "([^"]+)"', teil)
        if m:
            netz_von[i] = m.group(1)
    platte = []
    for t_ in board.GetTracks():
        if t_.GetClass() == "PCB_TRACK":
            platte.append((t_.GetNetname(), round(t_.GetStart().x / 100), round(-t_.GetStart().y / 100),
                           round(t_.GetEnd().x / 100), round(-t_.GetEnd().y / 100), round(t_.GetWidth() / 100)))
    for fp in board.GetFootprints():
        for p_ in fp.Pads():
            bb = p_.GetBoundingBox()
            platte.append((p_.GetNetname(), round(bb.GetLeft() / 100), round(-bb.GetTop() / 100),
                           round(bb.GetRight() / 100), round(-bb.GetBottom() / 100), -1))

    def seg_abst(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        ll = dx * dx + dy * dy
        u = 0 if ll == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / ll))
        return math.hypot(px - x1 - u * dx, py - y1 - u * dy)

    def reserve(nx, ny, eigen):
        """Kleinster Überschuss (0,1 µm) über die geforderten Abstände; ≥ 0 = Lage frei."""
        netz = netz_von.get(eigen, "")
        r_ = 1e9
        for v_ in alle:
            if v_[0] != eigen:
                r_ = min(r_, math.hypot(v_[1] - nx, v_[2] - ny) - 8000)
        for i, x1, y1, x2, y2, br in ses_bahnen:
            if i != eigen and netz_von.get(i) != netz:
                r_ = min(r_, seg_abst(nx, ny, x1, y1, x2, y2) - (3000 + br / 2 + 2000))
        for n_, x1, y1, x2, y2, br in platte:
            if n_ == netz:
                continue
            if br < 0:
                ddx = max(x1 - nx, 0, nx - x2)
                ddy = max(y2 - ny, 0, ny - y1)
                r_ = min(r_, math.hypot(ddx, ddy) - (3000 + 2000))
            else:
                r_ = min(r_, seg_abst(nx, ny, x1, y1, x2, y2) - (3000 + br / 2 + 2000))
        return r_
    geschoben = 0
    for a_ in range(len(alle) if VIAS_SCHIEBEN else 0):
        for b_ in range(len(alle)):
            if a_ == b_ or alle[b_][0] < 0 or alle[a_][0] == alle[b_][0]:
                continue
            ax, ay, bx, by = alle[a_][1], alle[a_][2], alle[b_][1], alle[b_][2]
            d_ = math.hypot(bx - ax, by - ay)
            if d_ == 0 or d_ >= 8000:
                continue
            # Notfall (Freerouting sieht Routing-Vias mit 0,8 mm und hält 0,5 mm Loch-Loch selbst ein): entlang der
            # Verbindungslinie auf 0,82 mm, bei Platzmangel bis 1,0 mm
            nx, ny = round(ax + (bx - ax) * 8200 / d_), round(ay + (by - ay) * 8200 / d_)
            for dist in (8200, 9000, 10000):
                kx, ky = round(ax + (bx - ax) * dist / d_), round(ay + (by - ay) * dist / d_)
                if reserve(kx, ky, alle[b_][0]) >= 0:
                    nx, ny = kx, ky
                    break
            teil = teile[alle[b_][0]]
            teil = re.sub(rf'(?<![\d-]){bx} {by}(?!\d)', f"{nx} {ny}", teil)
            teile[alle[b_][0]] = teil
            alle[b_][1], alle[b_][2] = nx, ny
            geschoben += 1
    if geschoben:
        print(f"{geschoben} Vias verschiedener Netze auseinandergeschoben (Loch-Loch 0,5 mm).")
    neu = Path(ses).with_name(Path(ses).stem + "_bereinigt.ses")
    neu.write_text("".join(teile), encoding="utf-8")
    return neu




def stummel_kuerzen(board):
    """Leiterbahnenden ohne Anschluss kürzen: endet ein Segment frei, wird es bis zur letzten
    Abzweigung (T-Stoß einer anderen Bahn bzw. Via) gekürzt. (Kein Entfernen von Objekten –
    das bringt die Python-Anbindung von KiCad zum Absturz.)"""
    import pcbnew

    def mm_(v):
        return (pcbnew.ToMM(v.x), pcbnew.ToMM(v.y))

    def auf_segment(p, a, b, tol):
        ax, ay = a
        bx, by = b
        px, py = p
        dx, dy = bx - ax, by - ay
        ll = dx * dx + dy * dy
        t = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
        qx, qy = ax + t * dx, ay + t * dy
        return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5 <= tol, t
    gesamt = 0
    for _ in range(80):
        spuren = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
        vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
        pads = [p for fp in board.GetFootprints() for p in fp.Pads()]
        geaendert = 0
        for t in spuren:
            a, b = mm_(t.GetStart()), mm_(t.GetEnd())
            for ende, anderes in ((b, a), (a, b)):
                pt = pcbnew.VECTOR2I(pcbnew.FromMM(ende[0]), pcbnew.FromMM(ende[1]))
                verbunden = False
                for o in spuren:
                    if o is t or o.GetLayer() != t.GetLayer() or o.GetNetCode() != t.GetNetCode():
                        continue
                    ok, _ = auf_segment(ende, mm_(o.GetStart()), mm_(o.GetEnd()), pcbnew.ToMM(o.GetWidth()) / 2)
                    if ok:
                        verbunden = True
                        break
                if not verbunden:
                    for v in vias:
                        if v.GetNetCode() == t.GetNetCode():
                            vx, vy = mm_(v.GetPosition())
                            if ((vx - ende[0]) ** 2 + (vy - ende[1]) ** 2) ** 0.5 <= 0.3:
                                verbunden = True
                                break
                if not verbunden:
                    for p in pads:
                        if p.GetNetCode() == t.GetNetCode() and p.IsOnLayer(t.GetLayer()) and p.HitTest(pt):
                            verbunden = True
                            break
                if verbunden:
                    continue
                # freies Ende: nächstgelegene Abzweigung auf diesem Segment suchen
                bestes = None
                for o in spuren + vias:
                    if o is t or o.GetNetCode() != t.GetNetCode():
                        continue
                    if o.GetClass() == "PCB_TRACK" and o.GetLayer() != t.GetLayer():
                        continue
                    kand = [mm_(o.GetPosition())] if o.GetClass() == "PCB_VIA" else [mm_(o.GetStart()), mm_(o.GetEnd())]
                    for k in kand:
                        ok, tt = auf_segment(k, anderes, ende, 0.01)
                        if ok and tt < 0.999:
                            if bestes is None or tt > bestes[0]:
                                bestes = (tt, k)
                if bestes is None or bestes[0] < 0.001:
                    continue                      # nichts zu kürzen (DRC meldet es dann)
                else:
                    neu = pcbnew.VECTOR2I(pcbnew.FromMM(bestes[1][0]), pcbnew.FromMM(bestes[1][1]))
                    if ende == b:
                        t.SetEnd(neu)
                    else:
                        t.SetStart(neu)
                geaendert += 1
                break
            if geaendert:
                break
        if not geaendert:
            break
        gesamt += geaendert
    return gesamt




def _lagen():
    import pcbnew
    return (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)


def gnd_haupt_netz(board):
    import pcbnew
    return netz_haupt(board, "GND", pcbnew.In1_Cu)


def netz_haupt(board, netz, hauptlage):
    """Zusammenhang eines Flächennetzes über alle 4 Lagen: Flächenstücke, Vias, Pads, Bahnen (Union-Find).
    Hauptkomponente = größtes Flächenstück der Hauptlage (GND: In1, CM5_3V3: In2)."""
    import pcbnew
    stuecke, zaehler = {}, {}
    for z in board.Zones():                            # alle Zonen des Netzes (mehrere je Lage möglich)
        if z.GetIsRuleArea() or z.GetNetname() != netz:
            continue
        ly = z.GetLayer()
        poly = z.GetFilledPolysList(ly)
        for i in range(poly.OutlineCount()):
            sp = pcbnew.SHAPE_POLY_SET()
            sp.AddOutline(poly.Outline(i))
            for j in range(poly.HoleCount(i)):
                sp.AddHole(poly.Hole(i, j))
            k = zaehler.get(ly, 0)
            zaehler[ly] = k + 1
            stuecke[(ly, k)] = sp
    eltern = {}

    def wurzel(k):
        while eltern.setdefault(k, k) != k:
            eltern[k] = eltern[eltern[k]]
            k = eltern[k]
        return k

    def verbinde(a, b):
        eltern[wurzel(a)] = wurzel(b)
    for k in stuecke:
        wurzel(("S",) + k)
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == netz]
    for v in vias:
        kv = ("V", v.m_Uuid.AsString())
        wurzel(kv)
        for (ly, i), sp in stuecke.items():
            if sp.Contains(v.GetPosition()):
                verbinde(kv, ("S", ly, i))
    padpoly = {}
    for fp in board.GetFootprints():
        for p_ in fp.Pads():
            if p_.GetNetname() != netz:
                continue
            kp = ("P", fp.GetReference(), p_.GetNumber(), p_.m_Uuid.AsString())
            wurzel(kp)
            for ly in _lagen():
                if not p_.IsOnLayer(ly):
                    continue
                pp_ = p_.GetEffectivePolygon(ly)
                padpoly[(kp, ly)] = pp_
                for (sl, i), sp in stuecke.items():
                    if sl != ly:
                        continue
                    sch = pcbnew.SHAPE_POLY_SET(sp)
                    sch.BooleanIntersection(pp_)
                    if sch.OutlineCount():
                        verbinde(kp, ("S", sl, i))
    bahnen = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == netz]
    for a in bahnen:                                   # Bahnen, die sich berühren (Ende auf anderer Bahn)
        for b in bahnen:
            if a is not b and a.GetLayer() == b.GetLayer() and \
                    (b.HitTest(a.GetStart(), 1000) or b.HitTest(a.GetEnd(), 1000)):
                verbinde(("T", a.m_Uuid.AsString()), ("T", b.m_Uuid.AsString()))
    for t in bahnen:
        kt = ("T", t.m_Uuid.AsString())
        wurzel(kt)
        for ende in (t.GetStart(), t.GetEnd()):
            for v in vias:
                if abs(v.GetPosition().x - ende.x) < 10000 and abs(v.GetPosition().y - ende.y) < 10000:
                    verbinde(kt, ("V", v.m_Uuid.AsString()))
            for (kp, ly), pp_ in padpoly.items():
                if t.IsOnLayer(ly) and pp_.Contains(ende):
                    verbinde(kt, kp)
            for (sl, i), sp in stuecke.items():
                if t.IsOnLayer(sl) and sp.Contains(ende):
                    verbinde(kt, ("S", sl, i))
    in1 = [k for k in stuecke if k[0] == hauptlage] or list(stuecke)
    groesstes = max(in1, key=lambda k: stuecke[k].Area())
    return wurzel(("S",) + groesstes), wurzel, stuecke


def _bohrungen(board):
    import pcbnew
    b = [(t.GetPosition(), pcbnew.ToMM(t.GetDrillValue()) / 2) for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    b += [(p_.GetPosition(), pcbnew.ToMM(max(p_.GetDrillSize().x, p_.GetDrillSize().y)) / 2)
          for fp in board.GetFootprints() for p_ in fp.Pads() if p_.GetDrillSize().x > 0]
    return b


GROSS_PAD = 2.0   # mm: Via im Pad nur, wenn die kleinste Padseite mindestens so groß ist (Wärmepads, Laschen)


class PadSperre:
    """Prüft schnell, ob ein Via (Mitte, Radius) ein kleines SMD-Kupferpad berührt, gleich welches Netz
    (kicad-happy 07.12.2026: Vias in 0402-, Quarz-, Stecker- und IC-Pads; das Lot fließt in die Bohrung ab).
    Pads mit kleinster Seite ≥ GROSS_PAD (Wärmepads, Befestigungs- und Steckerlaschen) zählen nicht."""

    def __init__(self, board, zelle=2.0, gross=None):
        import pcbnew
        from pcbnew import FromMM as mm
        grenze = GROSS_PAD if gross is None else gross   # gross=1e6: alle SMD-Pads sperren (Stitching)
        self.z = mm(zelle)
        self.gitter = {}
        self.polys = []
        for fp in board.GetFootprints():
            for p_ in fp.Pads():
                if p_.GetDrillSize().x > 0:
                    continue
                lagen = [ly for ly in (pcbnew.F_Cu, pcbnew.B_Cu) if p_.IsOnLayer(ly)]
                if not lagen:
                    continue                                   # reine Pasten- oder Lötstoppöffnung
                s = p_.GetSize(lagen[0])
                if min(s.x, s.y) >= mm(grenze):
                    continue
                k = len(self.polys)
                self.polys.append(p_.GetEffectivePolygon(lagen[0]))
                bb = p_.GetBoundingBox()
                for i in range(bb.GetLeft() // self.z, bb.GetRight() // self.z + 1):
                    for j in range(bb.GetTop() // self.z, bb.GetBottom() // self.z + 1):
                        self.gitter.setdefault((i, j), []).append(k)

    def trifft(self, pt, r_mm):
        import pcbnew
        from pcbnew import FromMM as mm
        r = mm(r_mm)
        q = pcbnew.VECTOR2I(pt.x, pt.y)
        gesehen = set()
        for i in range((pt.x - r) // self.z, (pt.x + r) // self.z + 1):
            for j in range((pt.y - r) // self.z, (pt.y + r) // self.z + 1):
                for k in self.gitter.get((i, j), ()):
                    if k in gesehen:
                        continue
                    gesehen.add(k)
                    if self.polys[k].Collide(q, r):
                        return True
        return False


def gnd_pads_nachbinden(board):
    import pcbnew
    return pads_nachbinden(board, "GND", pcbnew.In1_Cu)


def pads_nachbinden(board, netz, hauptlage):
    """Pads eines Flächennetzes ohne Verbindung zur Hauptfläche: kurzes Stück + Via in die Hauptfläche der Innenlage
    (GND: In1, CM5_3V3: In2). Feinraster-Pads (< 0,5 mm) mit 0,2-mm-Stich und 0,15 mm Abstand."""
    import pcbnew
    from pcbnew import FromMM as mm
    haupt, wurzel, stuecke = netz_haupt(board, netz, hauptlage)
    ziel = pcbnew.SHAPE_POLY_SET()
    for (sl, i), sp in stuecke.items():
        if sl == hauptlage and wurzel(("S", sl, i)) == haupt:
            ziel.BooleanAdd(sp)
    ziel.Deflate(mm(0.35), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
    sperren = [z.Outline() for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    gnd = board.FindNet(netz)
    bohr = _bohrungen(board)
    sperre = PadSperre(board)
    fremd = {ly: [] for ly in (pcbnew.F_Cu, pcbnew.B_Cu)}
    innen = []
    for t in board.GetTracks():
        if t.GetNetname() != netz:
            for ly in fremd:
                if t.IsOnLayer(ly):
                    fremd[ly].append(t)
            if t.GetClass() == "PCB_TRACK" and t.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu):
                innen.append(t)
    for fp in board.GetFootprints():
        for p_ in fp.Pads():
            if p_.GetNetname() != netz:
                for ly in fremd:
                    if p_.IsOnLayer(ly):
                        fremd[ly].append(p_)
    n = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != netz or pad.GetDrillSize().x > 0:
                continue
            if wurzel(("P", fp.GetReference(), pad.GetNumber(), pad.m_Uuid.AsString())) == haupt:
                continue
            ly = pcbnew.B_Cu if pad.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu
            c = pad.GetPosition()
            fein = min(pad.GetSize(ly).x, pad.GetSize(ly).y) < mm(0.5)
            bw, ba = (0.2, 0.15 + 0.1 + 0.02) if fein else (0.3, 0.2 + 0.2)   # Stichbreite, Prüfabstand Stich
            gefunden = None
            # zuletzt (24.10.2026): Via versetzt im Pad (ganz innerhalb), falls Zentrum und Ringe blockiert sind
            hx = pcbnew.ToMM(pad.GetBoundingBox().GetWidth()) / 2 - 0.3
            hy = pcbnew.ToMM(pad.GetBoundingBox().GetHeight()) / 2 - 0.3
            im_pad = [(dx, dy) for dx in (0.0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3) for dy in (0.0, 0.15, -0.15, 0.3, -0.3, 0.42, -0.42)
                      if (dx or dy) and abs(dx) <= hx + 1e-6 and abs(dy) <= hy + 1e-6]
            for rad in (0.0, 0.7, 0.9, 1.2, 1.5, 1.8, 2.2, 2.7, 3.2, 3.8, "pad"):
                for k in range(len(im_pad) if rad == "pad" else (1 if rad == 0 else 24)):
                    if rad == "pad":
                        v_ = pcbnew.VECTOR2I(c.x + mm(im_pad[k][0]), c.y + mm(im_pad[k][1]))
                    else:
                        w = 2 * math.pi * k / 24
                        v_ = pcbnew.VECTOR2I(c.x + mm(rad * math.cos(w)), c.y + mm(rad * math.sin(w)))
                    if rad in (0, "pad") and min(pad.GetSize(ly).x, pad.GetSize(ly).y) < mm(GROSS_PAD):
                        continue                         # Via im Pad nur bei großen Pads (Wärmepads, Laschen ≥ 2 mm)
                    if not ziel.Contains(v_) or any(sp.Contains(v_) for sp in sperren):
                        continue
                    if sperre.trifft(v_, 0.3 + 0.1):     # auch kein Via an kleinen Pads des eigenen Netzes (07.12.2026)
                        continue
                    if any(math.hypot(pcbnew.ToMM(v_.x - q.x), pcbnew.ToMM(v_.y - q.y)) < 0.5 + r + 0.15 for q, r in bohr):
                        continue
                    pkt = [v_] + [pcbnew.VECTOR2I(int(c.x + (v_.x - c.x) * i / 12), int(c.y + (v_.y - c.y) * i / 12))
                                  for i in range(1, 12)]
                    abst = [mm(0.3 + 0.2)] + [mm(ba)] * 11
                    if any(it.HitTest(q_, a_ + (mm(0.2) if it.GetNetname() == "BR_5V" else 0))
                           for q_, a_ in zip(pkt, abst) for it in fremd[ly]):
                        continue
                    if any(it.HitTest(v_, mm(0.7) if it.GetNetname() == "BR_5V" else mm(0.5))
                           for it in fremd[pcbnew.F_Cu if ly == pcbnew.B_Cu else pcbnew.B_Cu] + innen):
                        continue
                    gefunden = v_
                    break
                if gefunden is not None:
                    break
            if gefunden is None:
                # Rückfall: Bahn auf der Padlage zum nächsten angebundenen Via/Pad desselben Netzes (gerade oder mit
                # einem Knick), frei geprüft gegen fremde Bahnen/Pads dieser Lage
                ziele = []
                for v2 in board.GetTracks():
                    if v2.GetClass() == "PCB_VIA" and v2.GetNetname() == netz and \
                            wurzel(("V", v2.m_Uuid.AsString())) == haupt:
                        ziele.append(v2.GetPosition())
                for fp2 in board.GetFootprints():
                    for p2 in fp2.Pads():
                        if p2.GetNetname() == netz and p2.IsOnLayer(ly) and p2 is not pad and \
                                wurzel(("P", fp2.GetReference(), p2.GetNumber(), p2.m_Uuid.AsString())) == haupt:
                            ziele.append(p2.GetPosition())
                ziele = sorted((z_ for z_ in ziele if math.hypot(pcbnew.ToMM(z_.x - c.x), pcbnew.ToMM(z_.y - c.y)) < 6.0),
                               key=lambda z_: math.hypot(z_.x - c.x, z_.y - c.y))

                def weg_frei(pkte):
                    for a_, b_ in zip(pkte, pkte[1:]):
                        n_ = max(2, int(math.hypot(b_.x - a_.x, b_.y - a_.y) / mm(0.1)))
                        for i_ in range(n_ + 1):
                            q_ = pcbnew.VECTOR2I(int(a_.x + (b_.x - a_.x) * i_ / n_), int(a_.y + (b_.y - a_.y) * i_ / n_))
                            if any(it.HitTest(q_, mm(0.125 + 0.15 + 0.02) + (mm(0.2) if it.GetNetname() == "BR_5V" else 0))
                                   for it in fremd[ly]):
                                return False
                    return True
                weg = None
                for z_ in ziele:
                    for pkte in ([c, z_], [c, pcbnew.VECTOR2I(c.x, z_.y), z_], [c, pcbnew.VECTOR2I(z_.x, c.y), z_]):
                        if weg_frei(pkte):
                            weg = pkte
                            break
                    if weg:
                        break
                if weg is None:
                    print(f"  {netz}-Pad {fp.GetReference()}.{pad.GetNumber()}: kein Platz für ein Anschluss-Via")
                    continue
                for a_, b_ in zip(weg, weg[1:]):
                    if a_ != b_:
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(a_)
                        t.SetEnd(b_)
                        t.SetWidth(mm(0.25))
                        t.SetLayer(ly)
                        t.SetNet(gnd)
                        board.Add(t)
                print(f"  {netz}-Pad {fp.GetReference()}.{pad.GetNumber()}: über Bahn an das Netz angebunden")
                n += 1
                continue
            if gefunden != c:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(c)
                t.SetEnd(gefunden)
                t.SetWidth(mm(bw))
                t.SetLayer(ly)
                t.SetNet(gnd)
                board.Add(t)
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(gefunden)
            v.SetWidth(mm(0.6))
            v.SetDrill(mm(0.3))
            v.SetNet(gnd)
            board.Add(v)
            bohr.append((gefunden, 0.15))
            n += 1
    return n


def gnd_fragmente_verbinden(board):
    import pcbnew
    return fragmente_verbinden(board, "GND", pcbnew.In1_Cu)


def fragmente_verbinden(board, netz, hauptlage):
    """Abgetrennte Flächenstücke eines Flächennetzes per Via (0,45/0,25) mit seiner Hauptfläche der Innenlage verbinden
    (GND: In1, 5V_SYS: In2)."""
    import pcbnew
    from pcbnew import FromMM as mm
    haupt, wurzel, stuecke = netz_haupt(board, netz, hauptlage)
    innen = pcbnew.SHAPE_POLY_SET()
    for (sl, i), sp in stuecke.items():
        if sl == hauptlage and wurzel(("S", sl, i)) == haupt:
            innen.BooleanAdd(sp)
    bohr = _bohrungen(board)
    sperren = [z.Outline() for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    fremd_bahnen = [t for t in board.GetTracks() if t.GetNetname() != netz]
    fremd_pads = [p_ for fp in board.GetFootprints() for p_ in fp.Pads() if p_.GetNetname() != netz]
    sperre = PadSperre(board)
    gnd = board.FindNet(netz)
    erledigt, n = set(), 0
    for (ly, i), sp in sorted(stuecke.items(), key=lambda kv: -kv[1].Area()):
        if ly == hauptlage:
            continue
        w_ = wurzel(("S", ly, i))
        if w_ == haupt or w_ in erledigt:
            continue
        sch = pcbnew.SHAPE_POLY_SET(sp)
        sch.BooleanIntersection(innen)
        sch.Deflate(mm(0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
        if sch.OutlineCount() == 0:
            continue
        bb = sch.BBox()
        kand = [sch.Outline(k).Centre() for k in range(sch.OutlineCount())]
        for gx in range(bb.GetX(), bb.GetRight() + 1, mm(0.1)):
            for gy in range(bb.GetY(), bb.GetBottom() + 1, mm(0.1)):
                kand.append(pcbnew.VECTOR2I(gx, gy))
        punkt = None
        for p_ in kand:
            if not sch.Contains(p_) or any(z.Contains(p_) for z in sperren):
                continue
            if any(math.hypot(pcbnew.ToMM(p_.x - q.x), pcbnew.ToMM(p_.y - q.y)) < 0.5 + r + 0.125 for q, r in bohr):
                continue
            if any(it.HitTest(p_, mm(0.4)) for it in fremd_bahnen) or any(it.HitTest(p_, mm(0.4)) for it in fremd_pads):
                continue
            if sperre.trifft(p_, 0.225 + 0.1):
                continue
            punkt = p_
            break
        if punkt is None:
            continue
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(punkt)
        v.SetWidth(mm(0.45))
        v.SetDrill(mm(0.25))
        v.SetNet(gnd)
        board.Add(v)
        bohr.append((punkt, 0.125))
        erledigt.add(w_)
        n += 1
    return n


GND_FANOUT_PASSIV = {"R30", "R31", "C8", "C6", "C26", "R43", "R44", "R16"}   # Passive mit GND-Inseln in früheren Läufen

def leistungsflaechen(board):
    """Für die Leistungsnetze zusätzliche Kupferflächen (oben/unten) entlang ihrer Pads und Bahnen
    (Rechtecke + 0,6 mm, vereinigt). Priorität über GND; gefüllt wird nur, wo Platz ist."""
    import pcbnew
    from pcbnew import FromMM as mm
    n = 0
    for prio, netz in enumerate(LEISTUNGSNETZE):
        ni = board.FindNet(netz)
        if ni is None:
            continue
        for ly in (pcbnew.F_Cu, pcbnew.B_Cu):
            poly = pcbnew.SHAPE_POLY_SET()
            for fp in board.GetFootprints():
                for p_ in fp.Pads():
                    if p_.GetNetname() == netz and p_.IsOnLayer(ly):
                        bb = p_.GetBoundingBox()
                        bb.Inflate(mm(0.8))
                        r = pcbnew.SHAPE_POLY_SET()
                        r.NewOutline()
                        for x_, y_ in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()),
                                       (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
                            r.Append(x_, y_)
                        poly.BooleanAdd(r)
            for t in board.GetTracks():
                if t.GetNetname() == netz and t.GetClass() == "PCB_TRACK" and t.GetLayer() == ly:
                    s_ = pcbnew.SHAPE_POLY_SET()
                    t.TransformShapeToPolygon(s_, ly, mm(1.0), mm(0.01), pcbnew.ERROR_INSIDE)
                    poly.BooleanAdd(s_)
            if poly.OutlineCount() == 0:
                continue
            poly.Simplify()
            # eine Zone je Umriss: mehrere Umrisse in einer Zone gingen beim Speichern verloren
            # (3V3_M2 oben um L2/C25–C27 fehlte, 03.12.2026)
            for k in range(poly.OutlineCount()):
                z = pcbnew.ZONE(board)
                z.SetLayer(ly)
                z.SetNetCode(ni.GetNetCode())
                z.SetZoneName(f"{netz}_{'oben' if ly == pcbnew.F_Cu else 'unten'}" + (f"_{k + 1}" if k else ""))
                z.SetAssignedPriority(10 + prio)
                z.Outline().AddOutline(poly.Outline(k))
                z.SetLocalClearance(mm(0.2))
                z.SetMinThickness(mm(0.25))
                z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
                z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
                board.Add(z)
                n += 1
    return n


def leistungs_vias(board, netze, gnd_refs, je_via=4, je_teil=3):
    """netze: {Netz: Referenzen, an deren Pads dieses Netzes zusätzlich Vias gesucht werden}"""
    """Zusätzliche Vias neben den Lagenwechseln der Leistungsnetze (IR-Drop-Simulation 04.12.2026: VBUS und 3V3_M2
    liefen mit 3 A bzw. 2,5 A über je ein einzelnes Via) und GND-Vias an den Regler-Ausgangskondensatoren.
    Ein Kandidat zählt nur, wenn er auf mindestens zwei Lagen in der gefüllten Fläche des eigenen Netzes liegt und auf
    allen übrigen Lagen in gefüllter GND-Fläche (je um Ring + Abstand verkleinert) – dann berührt er keine fremde
    Bahn. Aufruf nach dem Füllen; danach neu füllen."""
    import math
    import pcbnew
    from pcbnew import FromMM as mm
    lagen = list(_lagen())
    ring, abst = 0.225, 0.2

    def flaechen(netz):
        f = {}
        for z in board.Zones():
            if z.GetIsRuleArea() or z.GetNetname() != netz:
                continue
            for ly in z.GetLayerSet().Seq():
                if ly not in lagen:
                    continue
                p = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(ly))
                p.Deflate(mm(ring), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.005))
                f.setdefault(ly, pcbnew.SHAPE_POLY_SET()).BooleanAdd(p)
        return f

    gnd = flaechen("GND")
    bohr = _bohrungen(board)

    smd = [p_ for fp in board.GetFootprints() for p_ in fp.Pads()]

    def frei(pt, netz):
        if any(p_.HitTest(pt, mm(ring + 0.2)) for p_ in smd):      # kein Via im/am Pad (Lot würde abfließen)
            return False
        for q, r in bohr:
            d = math.hypot(pcbnew.ToMM(pt.x - q.x), pcbnew.ToMM(pt.y - q.y))
            if d < 0.75 + r - 0.125:
                return False
        return True

    def setzen(pt, ni):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt)
        v.SetWidth(mm(0.45))
        v.SetDrill(mm(0.25))
        v.SetNet(ni)
        board.Add(v)
        bohr.append((pt, 0.125))

    def kandidaten(mitte, rmax):
        pts = []
        for i in range(-8, 9):
            for j in range(-8, 9):
                d = math.hypot(i, j) * 0.25
                if 0.5 <= d <= rmax:
                    pts.append((d, pcbnew.VECTOR2I(mitte.x + mm(i * 0.25), mitte.y + mm(j * 0.25))))
        return [p for _, p in sorted(pts, key=lambda a: a[0])]

    n = 0
    for netz in netze:
        neu_netz = []
        ni = board.FindNet(netz)
        eigen = flaechen(netz)
        alt = [t.GetPosition() for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == netz]
        alt += [p_.GetPosition() for fp in board.GetFootprints() if fp.GetReference() in netze[netz]
                for p_ in fp.Pads() if p_.GetNetname() == netz]
        for mitte in alt:
            k = 0
            for pt in kandidaten(mitte, 2.0):
                if k >= je_via or len([1 for q, _ in bohr if math.hypot(pcbnew.ToMM(pt.x - q.x), pcbnew.ToMM(pt.y - q.y)) < 2.0
                                       and q in neu_netz]) >= je_via:
                    break
                drin = [ly for ly in lagen if ly in eigen and eigen[ly].Contains(pt)]
                rest = [ly for ly in lagen if ly not in drin]
                if len(drin) >= 2 and all(ly in gnd and gnd[ly].Contains(pt) for ly in rest) and frei(pt, netz):
                    setzen(pt, ni)
                    neu_netz.append(pt)
                    k += 1
                    n += 1
    gi = board.FindNet("GND")
    for fp in board.GetFootprints():
        if fp.GetReference() not in gnd_refs:
            continue
        for pad in fp.Pads():
            if pad.GetNetname() != "GND":
                continue
            k = 0
            for pt in kandidaten(pad.GetPosition(), 2.0):
                if k >= je_teil:
                    break
                if all(ly in gnd and gnd[ly].Contains(pt) for ly in lagen) and frei(pt, "GND"):
                    setzen(pt, gi)
                    k += 1
                    n += 1
    return n


def loch_abstand_bohrungen(board):
    """Vias verschiedener Netze mit Loch-Loch < 0,5 mm: Bohrung zuerst am gerouteten, dann am festen Via auf 0,2 mm
    verkleinern (Kupfer bleibt, Restring ≥ 0,15 mm) – keine Geometrieänderung, also keine neuen Abstandsfehler."""
    import pcbnew
    from pcbnew import FromMM as mm
    vias = [v for v in board.GetTracks() if v.GetClass() == "PCB_VIA"]
    n = 0

    def abstand(a, b):
        d = math.hypot(pcbnew.ToMM(a.GetPosition().x - b.GetPosition().x), pcbnew.ToMM(a.GetPosition().y - b.GetPosition().y))
        return d - pcbnew.ToMM(a.GetDrillValue()) / 2 - pcbnew.ToMM(b.GetDrillValue()) / 2
    for i, a in enumerate(vias):
        for b in vias[i + 1:]:
            if a.GetNetname() == b.GetNetname() or abstand(a, b) >= 0.5 - 1e-4:
                continue
            for v in sorted((a, b), key=lambda x: x.IsLocked()):
                if abstand(a, b) < 0.5 - 1e-4 and v.GetDrillValue() > mm(0.2):
                    v.SetDrill(mm(0.2))
                    n += 1
    return n




STAPEL = '''	(stackup
		(layer "F.SilkS" (type "Top Silk Screen"))
		(layer "F.Paste" (type "Top Solder Paste"))
		(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
		(layer "F.Cu" (type "copper") (thickness 0.035))
		(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
		(layer "In1.Cu" (type "copper") (thickness 0.0152))
		(layer "dielectric 2" (type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
		(layer "In2.Cu" (type "copper") (thickness 0.0152))
		(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
		(layer "B.Cu" (type "copper") (thickness 0.035))
		(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
		(layer "B.Paste" (type "Bottom Solder Paste"))
		(layer "B.SilkS" (type "Bottom Silk Screen"))
		(copper_finish "ENIG")
		(dielectric_constraints no)
	)
'''


def stapel_eintragen(pfad):
    """Lagenaufbau JLC04161H-7628 (1,6 mm) in die Platinendatei schreiben (nur Dokumentation/Impedanz)."""
    t = Path(pfad).read_text(encoding="utf-8")
    if "(stackup" in t:
        return
    i = t.find("(setup")
    if i < 0:
        return
    j = t.find("\n", i)
    t = t[:j + 1] + STAPEL + t[j + 1:]
    Path(pfad).write_text(t, encoding="utf-8")


# =============================================================================
#  Wächter: Lage, Höhe, Paare, Siebdruck
# =============================================================================
