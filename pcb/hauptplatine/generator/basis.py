# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Gemeinsame Bausteine des Platinen-Generators (übernommen aus einem früheren Generator):
S-Ausdrücke, Symbol-Flachlegung, Schaltplan-Grundelemente, Footprint-Hilfen, Netzliste, Berichte.
Die Projektkonstanten (PROJ, FP_LIB, PROJEKT, MODELL_DIR …) setzt das Hauptskript vor dem ersten Aufruf."""
import json
import math
import sys
import uuid
from pathlib import Path

PROJ = None
FP_LIB = None
PROJEKT = None
MODELL_DIR = None
LCSC_DIR = None
LCSC_MODELLE = {}
SYMDIR = Path("/usr/share/kicad/symbols")
NS = uuid.UUID("7c4e2a91-3b5d-4f60-a8e2-91d0c3b74f25")


def uid(*teile):
    return str(uuid.uuid5(NS, "/".join(str(t) for t in teile)))


ROOT_UUID = uid("root-sheet")


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)



class Teil:
    def __init__(self, ref, lib, wert, fp, pins, gruppe, bem="", dnp=False, in_bom=True,
                 beschr="", hinweise=None, bestueckung="selbst", lcsc="", mpn="", hersteller="",
                 on_board=True, hoehe=0.0, unten_tht=0.0, gesteckt=None):
        self.ref, self.lib, self.wert, self.fp = ref, lib, wert, fp
        self.on_board = on_board
        self.pins = pins
        self.gruppe = gruppe
        self.sch = None
        self.bem, self.dnp, self.in_bom, self.beschr = bem, dnp, in_bom, beschr
        self.hinweise = hinweise or {}
        self.verdrahtet = set()
        self.bestueckung = bestueckung
        self.lcsc, self.mpn, self.hersteller = lcsc, mpn, hersteller
        self.hoehe = hoehe              # Bauhöhe über der Bestückungsseite (Datenblatt) [mm]
        self.unten_tht = unten_tht      # THT: Überstand der Anschlüsse unter der Unterseite [mm]
        self.gesteckt = gesteckt        # stehende Stecker: Höhe mit Gegenstecker + Kabelaustritt [mm] (nur Hinweis)




def soll_netze(T):
    netze = {}
    nc = []
    for t in T:
        if t.ref.startswith("#"):
            continue
        for p, n in t.pins.items():
            if n is None:
                nc.append((t.ref, p))
            else:
                netze.setdefault(n, set()).add((t.ref, p))
    return netze, nc
# =============================================================================
#  S-Expression-Hilfen
# =============================================================================
def sx_tokens(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in "()":
            yield c
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while s[j] != '"':
                if s[j] == "\\":
                    nxt = s[j + 1]
                    buf.append("\n" if nxt == "n" else nxt)
                    j += 2
                else:
                    buf.append(s[j])
                    j += 1
            yield ("S", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in "()":
                j += 1
            yield s[i:j]
            i = j


def sx_parse(s):
    st = [[]]
    for t in sx_tokens(s):
        if t == "(":
            st.append([])
        elif t == ")":
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t[1] if isinstance(t, tuple) else t)
    return st[0][0]


def sx_find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def roh_symbol(text, name):
    """Rohtext eines Top-Level-Symbols aus einer .kicad_sym-Datei (stringbewusst)."""
    marker = f'(symbol "{name}"'
    i = 0
    depth = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == "\\" else 1
        elif c == "(":
            if depth == 1 and text.startswith(marker, i) and text[i + len(marker)] in " \n\t\r":
                start = i
                d = 0
                j = i
                while True:
                    cj = text[j]
                    if cj == '"':
                        j += 1
                        while text[j] != '"':
                            j += 2 if text[j] == "\\" else 1
                    elif cj == "(":
                        d += 1
                    elif cj == ")":
                        d -= 1
                        if d == 0:
                            return text[start:j + 1]
                    j += 1
            depth += 1
        elif c == ")":
            depth -= 1
        i += 1
    raise KeyError(name)


_libcache = {}


def _top_kinder(raw):
    """Spannen (Start, Ende) der Elemente auf Tiefe 2 eines Symbol-Rohtexts (stringbewusst)."""
    teile, tiefe, start, i = [], 0, None, 0
    while i < len(raw):
        c = raw[i]
        if c == '"':
            i += 1
            while raw[i] != '"':
                i += 2 if raw[i] == "\\" else 1
        elif c == "(":
            tiefe += 1
            if tiefe == 2:
                start = i
        elif c == ")":
            if tiefe == 2:
                teile.append((start, i + 1))
            tiefe -= 1
        i += 1
    return teile


def flach_symbol(lib, name):
    """Rohtext eines Symbols; abgeleitete Symbole (extends) werden aufgelöst: Grafik/Pins vom
    Eltern-Symbol (rekursiv), Eigenschaften vom abgeleiteten Symbol (Entwurf 3: THVD1450D,
    USBLC6-2SC6)."""
    import re
    if lib not in _libcache:
        quelle = PROJ / f"{FP_LIB}.kicad_sym" if lib == FP_LIB else SYMDIR / f"{lib}.kicad_sym"
        if lib == FP_LIB:
            erzeuge_symbole()
        _libcache[lib] = quelle.read_text(encoding="utf-8")
    raw = roh_symbol(_libcache[lib], name)
    m = re.search(r'\(extends "([^"]+)"\)', raw)
    if not m:
        return raw
    eltern = m.group(1)
    praw = flach_symbol(lib, eltern)
    praw = praw.replace(f'(symbol "{eltern}"', f'(symbol "{name}"', 1)
    praw = re.sub(r'\(symbol "' + re.escape(eltern) + r'_(\d+)_(\d+)"', f'(symbol "{name}_\\1_\\2"', praw)
    kind_props = {}
    for a, b in _top_kinder(raw):
        el = raw[a:b]
        pm = re.match(r'\(property "([^"]+)"', el)
        if pm:
            kind_props[pm.group(1)] = el
    teile = _top_kinder(praw)
    neu, letzte = [], 0
    gesehen = set()
    for a, b in teile:
        el = praw[a:b]
        pm = re.match(r'\(property "([^"]+)"', el)
        neu.append(praw[letzte:a])
        if pm and pm.group(1) in kind_props:
            neu.append(kind_props[pm.group(1)])
            gesehen.add(pm.group(1))
        else:
            neu.append(el)
        letzte = b
    rest = "".join(f"\n\t\t{el}" for k, el in kind_props.items() if k not in gesehen)
    neu.append(praw[letzte:])
    text = "".join(neu)
    if rest:
        i = text.find("(property ")
        text = text[:i] + rest.strip() + "\n\t\t" + text[i:]
    return text




def _pin(art, x, y, winkel, name, nummer, versteckt=False, laenge=2.54):
    h = " (hide yes)" if versteckt else ""
    return (f'(pin {art} line (at {f(x)} {f(y)} {winkel}) (length {f(laenge)}){h} '
            f'(name {q(name)} (effects (font (size 1.27 1.27)))) '
            f'(number {q(nummer)} (effects (font (size 1.27 1.27)))))')


def _prop(name, wert, x, y, versteckt=False):
    h = " (hide yes)" if versteckt else ""
    return f'(property {q(name)} {q(wert)} (at {f(x)} {f(y)} 0){h} (effects (font (size 1.27 1.27))))'


def _symbol(name, ref, fp, beschr, breite, hoehe, pins, ds=""):
    return [f'(symbol {q(name)} (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
            _prop("Reference", ref, 0, hoehe / 2 + 3.81), _prop("Value", name, 0, hoehe / 2 + 1.27),
            _prop("Footprint", fp, 0, -hoehe / 2 - 2.54, True), _prop("Datasheet", ds, 0, -hoehe / 2 - 5.08, True),
            _prop("Description", beschr, 0, -hoehe / 2 - 7.62, True),
            f'(symbol {q(name + "_0_1")} (rectangle (start {f(-breite / 2)} {f(hoehe / 2)}) (end {f(breite / 2)} '
            f'{f(-hoehe / 2)}) (stroke (width 0.254) (type default)) (fill (type background))))',
            f'(symbol {q(name + "_1_1")}', *pins, ')', '(embedded_fonts no)', ')']



class LibSym:
    def __init__(self, lib_id):
        lib, name = lib_id.split(":")
        raw = flach_symbol(lib, name)
        tree = sx_parse(raw)
        if sx_find(tree, "extends"):
            raise RuntimeError(f"{lib_id}: abgeleitetes Symbol (extends) nicht aufgelöst")
        self.lib_id = lib_id
        self.raw = raw.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)
        self.pins = {}
        self.props = {}
        for p in sx_find(tree, "property"):
            at = sx_find(p, "at")[0]
            self.props[p[1]] = (float(at[1]), float(at[2]))

        def walk(x):
            if isinstance(x, list):
                if x and x[0] == "pin":
                    at = sx_find(x, "at")[0]
                    num = sx_find(x, "number")[0][1]
                    self.pins[num] = (float(at[1]), float(at[2]), float(at[3]))
                for y in x:
                    walk(y)
        walk(tree)




# =============================================================================
#  Schaltplan (ein Blatt A0; Symbole automatisch in Gruppen angeordnet, Verbindungen über globale Labels)
# =============================================================================
def rot(px, py, r):
    """Bibliothek (y nach oben) -> Schaltplan-Offset (y nach unten), Drehung r (gegen Uhrzeiger)."""
    x, y = px, -py
    c, s = round(math.cos(math.radians(r))), round(math.sin(math.radians(r)))
    return (x * c + y * s, -x * s + y * c)


def richtung(winkel):
    c, s = round(math.cos(math.radians(winkel))), round(math.sin(math.radians(winkel)))
    return (c, -s)


def r2(v):
    return round(v + 0.0, 2)


class Schaltplan:
    def __init__(self):
        self.el = []

    def draht(self, a, b):
        self.el.append(f'(wire (pts (xy {f(r2(a[0]))} {f(r2(a[1]))}) (xy {f(r2(b[0]))} {f(r2(b[1]))})) '
                       f'(stroke (width 0) (type default)) (uuid {q(uid("w", a, b))}))')

    def label(self, text, at, winkel):
        just = "left" if winkel in (0, 90) else "right"
        self.el.append(f'(global_label {q(text)} (shape passive) (at {f(r2(at[0]))} {f(r2(at[1]))} {winkel}) '
                       f'(fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) '
                       f'(uuid {q(uid("l", text, at))}) '
                       f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(r2(at[0]))} {f(r2(at[1]))} 0) '
                       f'(effects (font (size 1.27 1.27)) (hide yes))))')

    def nc(self, at):
        self.el.append(f'(no_connect (at {f(r2(at[0]))} {f(r2(at[1]))}) (uuid {q(uid("nc", at))}))')

    def text(self, t, at, size=1.27, bold=False, just="left bottom"):
        b = " (bold yes)" if bold else ""
        self.el.append(f'(text {q(t)} (exclude_from_sim no) (at {f(r2(at[0]))} {f(r2(at[1]))} 0) '
                       f'(effects (font (size {size} {size}){b}) (justify {just})) (uuid {q(uid("t", t, at))}))')


def pin_info(sym, t, p):
    px, py, pw = sym.pins[p]
    x0, y0, r = t.sch
    dx, dy = rot(px, py, r)
    ende = (x0 + dx, y0 + dy)
    aussen = int((pw + 180 + r) % 360)
    return ende, aussen


def prop_pos(t, sym):
    x, y, r = t.sch
    if t.lib == "Device:R" and r == 0:
        return (x + 2.54, y - 1.27, "left"), (x + 2.54, y + 1.27, "left")
    if t.lib == "Connector:TestPoint":
        return (x, y - 5.08, ""), (x, y - 7.62, "")
    rp = sym.props.get("Reference", (0, 0))
    vp = sym.props.get("Value", (0, 0))
    a = rot(rp[0], rp[1], r)
    b = rot(vp[0], vp[1], r)
    return (x + a[0], y + a[1], ""), (x + b[0], y + b[1], "")


def symbol_instanz(t, sym):
    x, y, r = t.sch
    (rx, ry, rj), (vx, vy, vj) = prop_pos(t, sym)

    def eff(just, hide=False):
        j = f" (justify {just})" if just else ""
        h = " (hide yes)" if hide else ""
        return f"(effects (font (size 1.27 1.27)){j}{h})"
    out = [f'(symbol (lib_id {q(t.lib)}) (at {f(x)} {f(y)} {r}) (unit 1) (exclude_from_sim no) '
           f'(in_bom {"yes" if t.in_bom else "no"}) (on_board {"yes" if t.on_board else "no"}) (dnp {"yes" if t.dnp else "no"}) '
           f'(uuid {q(uid("sym", t.ref))})',
           f'(property "Reference" {q(t.ref)} (at {f(r2(rx))} {f(r2(ry))} {r}) {eff(rj)})',
           f'(property "Value" {q(t.wert)} (at {f(r2(vx))} {f(r2(vy))} {r}) {eff(vj)})',
           f'(property "Footprint" {q(t.fp)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "Datasheet" "~" (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "Description" {q(t.beschr)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "Bemerkung" {q(t.bem)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "Bestueckung" {q(t.bestueckung)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "LCSC" {q(t.lcsc)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "MPN" {q(t.mpn)} (at {f(x)} {f(y)} 0) {eff("", True)})',
           f'(property "Manufacturer" {q(t.hersteller)} (at {f(x)} {f(y)} 0) {eff("", True)})']
    for p in sorted(sym.pins, key=lambda s: (len(s), s)):
        out.append(f'(pin {q(p)} (uuid {q(uid("pin", t.ref, p))}))')
    out.append(f'(instances (project {q(PROJEKT)} (path {q("/" + ROOT_UUID)} (reference {q(t.ref)}) (unit 1))))')
    out.append(")")
    return "\n".join(out)


GRUPPEN = ["CM5", "Flachkabel", "Ethernet", "USB", "USB-C", "DSI", "UART", "RS485", "CAN", "24V", "Wandler", "5V",
           "Messung", "LEDs", "Messpunkte", "Mechanik", "Flags"]
GRUPPEN_TITEL = {
    "CM5": "CM5 – beide Steckverbinder (Pin-Namen aus dem Datenblatt)",
    "Flachkabel": "J1 – Original-Flachkabel (Pin n = Breakout n; GND nur 18/33, über PTC F3)",
    "Ethernet": "Ethernet – eigener 10/100-Übertrager T1 (Bridge-Board hat keinen), Bob-Smith-Abschluss, ESD",
    "USB": "USB Kamera (USB3-0, USB2-Lane) und Hub (USB3-1, USB2-Lane) – nur J1 <-> CM5 + ESD",
    "USB-C": "Notfall-USB-C J10 (stehend, OTG/rpiboot), Jumper JP_BOOT = nRPIBOOT",
    "DSI": "DSI-Display J12 an MIPI1 (DSI1): 2 Lanes + Takt, I2C ID_SC/ID_SD, eigene 3,3 V (TLV62569, 2 A)",
    "UART": "UART2 (Düse) / UART4 (Main): Ioff-Puffer + 1 kΩ + ESD",
    "RS485": "RS485 an UART0 + DE (GPIO17), Bias/Abschluss über Lötbrücken",
    "CAN": "CAN: MCP2518FD (SPI0, INT GPIO25) + SN65HVD230",
    "24V": "24-V-Eingang J7 (XT30, Kante A): tauschbare Sicherung F1, TVS, Shunt 5 mΩ",
    "Wandler": "24 V -> 5,2 V / 5 A (LMR51450)",
    "5V": "5-V-Power-Mux TPS2121 (Wandler vor USB-C), Shunt CM5-5V",
    "Messung": "INA226 an I2C1: 0x40 Eingang (ALERT = Stromausfall), 0x41 CM5-5V",
    "LEDs": "Anzeige-LEDs", "Messpunkte": "Messpunkte (Unterseite)", "Mechanik": "Befestigung, Passermarken",
    "Flags": "ERC-Markierungen",
}



def lcsc_modell(fp_name, versatz=(0, 0, 0)):
    """(Pfad, Versatz, Drehung) des LCSC/EasyEDA-Modells, falls lokal vorhanden; sonst None (-> Quader)."""
    e = LCSC_MODELLE.get(fp_name)
    if e is None or not (PROJ / LCSC_DIR / e[0]).exists():
        return None
    return (f"${{KIPRJMOD}}/{LCSC_DIR}/{e[0]}", tuple(a + b for a, b in zip(e[1], versatz)), e[2])


def wrl_quader(name, quader):
    """VRML-Datei aus Quadern [(cx, cy, z0, sx, sy, sz, (r, g, b), transparenz)] in mm (Footprint-Koordinaten,
    y nach unten). KiCad-WRL: 1 Einheit = 2,54 mm, y nach oben."""
    d = PROJ / MODELL_DIR
    d.mkdir(exist_ok=True)
    zeilen = ["#VRML V2.0 utf8", f"# {name} – schlichter Quader (Kamera-Träger, eigene Darstellung)"]
    for cx, cy, z0, sx, sy, sz, farbe, tr in quader:
        zeilen.append(
            f"Transform {{ translation {cx / 2.54:.4f} {-cy / 2.54:.4f} {(z0 + sz / 2) / 2.54:.4f} children [ Shape {{ "
            f"appearance Appearance {{ material Material {{ diffuseColor {farbe[0]} {farbe[1]} {farbe[2]} "
            f"specularColor 0.2 0.2 0.2 shininess 0.3 transparency {tr} }} }} "
            f"geometry Box {{ size {sx / 2.54:.4f} {sy / 2.54:.4f} {sz / 2.54:.4f} }} }} ] }}")
    (d / f"{name}.wrl").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    return f"${{KIPRJMOD}}/{MODELL_DIR}/{name}.wrl"


SCHWARZ, GRAU, BEIGE, GRUEN = (0.1, 0.1, 0.1), (0.55, 0.55, 0.58), (0.85, 0.8, 0.65), (0.1, 0.45, 0.2)


def _fp_kopf(name, beschr, tags, attr="smd", ref_y=-3.0, wert_y=3.0):
    return [f'(footprint {q(name)} (version 20260206) (generator "kamera_traeger_generator") (layer "F.Cu")',
            f'(descr {q(beschr)})', f'(tags {q(tags)})',
            f'(property "Reference" "REF**" (at 0 {f(ref_y)} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
            f'(property "Value" {q(name)} (at 0 {f(wert_y)} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
            f'(attr {attr})']


def _linie(a, b, layer, w=0.12):
    return (f'(fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) '
            f'(stroke (width {w}) (type solid)) (layer "{layer}"))')


def _rechteck(x0, y0, x1, y1, layer, w):
    return [_linie((x0, y0), (x1, y0), layer, w), _linie((x1, y0), (x1, y1), layer, w),
            _linie((x1, y1), (x0, y1), layer, w), _linie((x0, y1), (x0, y0), layer, w)]


def _modell(pfad, offset=(0, 0, 0), drehung=(0, 0, 0)):
    return (f'(model {q(pfad)} (offset (xyz {f(offset[0])} {f(offset[1])} {f(offset[2])})) (scale (xyz 1 1 1)) '
            f'(rotate (xyz {f(drehung[0])} {f(drehung[1])} {f(drehung[2])})))')


def _silk_ohne_pads(segmente, pads, abstand=0.25):
    """Siebdruckstrecken in Stücke zerlegen, die mindestens 'abstand' von allen Pads (Rechteck-Hüllen) entfernt sind."""
    aus = []
    for (ax, ay), (bx, by) in segmente:
        laenge = math.hypot(bx - ax, by - ay)
        n = max(2, int(laenge / 0.05))
        frei = []
        for i in range(n + 1):
            t = i / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            ok = all(not (px - sx / 2 - abstand <= x <= px + sx / 2 + abstand and
                          py - sy / 2 - abstand <= y <= py + sy / 2 + abstand) for px, py, sx, sy in pads)
            frei.append((ok, (x, y)))
        start = None
        for i, (ok, pt) in enumerate(frei):
            if ok and start is None:
                start = pt
            if (not ok or i == len(frei) - 1) and start is not None:
                ende = pt if ok else frei[i - 1][1]
                if math.hypot(ende[0] - start[0], ende[1] - start[1]) > 0.3:
                    aus.append((start, ende))
                start = None
    return aus



def lies_netzliste(pfad):
    t = sx_parse(Path(pfad).read_text(encoding="utf-8"))
    comps = {}
    for c in sx_find(sx_find(t, "components")[0], "comp"):
        d = {"ref": sx_find(c, "ref")[0][1], "value": sx_find(c, "value")[0][1],
             "footprint": (sx_find(c, "footprint") or [[None, ""]])[0][1],
             "tstamp": sx_find(c, "tstamps")[0][1], "props": {}}
        for pr in sx_find(c, "property"):
            nm = sx_find(pr, "name")[0][1]
            val = sx_find(pr, "value")
            d["props"][nm] = val[0][1] if val else ""
        comps[d["ref"]] = d
    nets = {}
    for n in sx_find(sx_find(t, "nets")[0], "net"):
        name = sx_find(n, "name")[0][1]
        nets[name] = {(sx_find(nd, "ref")[0][1], sx_find(nd, "pin")[0][1]) for nd in sx_find(n, "node")}
    return comps, nets


SPIEGEL_BEWERTUNG = {   # J1-Pin -> Bewertung, wenn das Kabel gespiegelt steckt (Kontakt n -> 51 − n)
    "J1_GND": "GND auf GND (18 <-> 33) – sicher",
    "BR_5V": "Drucker-5V-Netz bekommt GND/Ethernet-Kontakte -> rote LED D10 bleibt AUS (Erkennung)",
    "ETH": "Übertrager trennt galvanisch; Gleichspannung lädt nur den Bob-Smith-Kondensator – sicher (B)",
    "USB": "5-V-Signal/GND auf USB-Leitung: USB 2.0 fordert Kurzschlussfestigkeit gegen VBUS (V); ESD-VBUS-Pin offen",
    "UART": "über 1 kΩ + Ioff-Puffer (5,5-V-tolerant) – sicher",
    "RS485": "Bus-Pins des THVD1450 −7…+12 V tolerant – sicher",
}



def bericht(art, pfad, ausgabe=None):
    from collections import Counter
    d = json.loads(Path(pfad).read_text(encoding="utf-8"))
    zeilen = []
    if art == "erc":
        v = [x for sh in d.get("sheets", []) for x in sh.get("violations", [])]
        gruppen = {"ERC": v}
    else:
        gruppen = {"DRC": d.get("violations", []), "Nicht verbunden": d.get("unconnected_items", []),
                   "Schaltplan-Parität": d.get("schematic_parity", [])}
    fehler = 0
    for name, liste in gruppen.items():
        c = Counter(x["severity"] for x in liste)
        fehler += c.get("error", 0)
        zeilen.append(f"{name}: {len(liste)} Einträge (Fehler {c.get('error', 0)}, Warnungen {c.get('warning', 0)})")
        for (sev, typ), n in sorted(Counter((x["severity"], x["type"]) for x in liste).items()):
            zeilen.append(f"    {sev:8s} {typ:35s} {n}")
    text = "\n".join(zeilen)
    print(text)
    if ausgabe:
        Path(ausgabe).write_text(text + "\n", encoding="utf-8")
    if fehler:
        print(f"{art.upper()}: {fehler} FEHLER – Abbruch.")
        sys.exit(1)




ROOT_UUID = uid("root-sheet")
SCHWARZ, GRAU, BEIGE, GRUEN = (0.1, 0.1, 0.1), (0.55, 0.55, 0.58), (0.85, 0.8, 0.65), (0.1, 0.45, 0.2)
