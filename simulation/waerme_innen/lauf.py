# SPDX-License-Identifier: GPL-3.0-or-later
"""Wärme der Innenraum-Kameraplatine (pcb/kamera_innen, Entwurf 1) im Kameragehäuse am Innenspiegel.

Modell: 2D-Finite-Differenzen auf 1-mm-Raster (Kupfer aller 4 Lagen aus kupfer.npz als Querleitwert), Wärmeabgabe der Platine
über beide Flächen an die Gehäuseluft. Gehäuseluft = Kabinenluft + (Elektronik + Sensormodul + Sonne) × R_Gehäuse.
Bauteil = Platine am Ort + P × R_Bauteil->Platine. Alle mit ANNAHME markierten Werte sind nicht am Datenblatt geprüft.
Aufruf: python3 -I lauf.py  (nach extrahieren.py). Ausgabe: ergebnis.txt, ergebnis.json, waermekarte_*.png
"""
import json, os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
K = np.load(os.path.join(HERE, 'kupfer.npz')); T = json.load(open(os.path.join(HERE, 'teile.json')))
NY, NX = K['F.Cu'].shape
TC = {'F.Cu': 35e-6, 'In1.Cu': 15.2e-6, 'In2.Cu': 15.2e-6, 'B.Cu': 35e-6}
kt = sum(K[l] * TC[l] * 390.0 for l in TC) + 1.6e-3 * 0.9          # W/K je Quadrat

gx = 2 * kt[:, 1:] * kt[:, :-1] / (kt[:, 1:] + kt[:, :-1]); gy = 2 * kt[1:, :] * kt[:-1, :] / (kt[1:, :] + kt[:-1, :])
DG = np.zeros_like(kt); DG[:, 1:] += gx; DG[:, :-1] += gx; DG[1:, :] += gy; DG[:-1, :] += gy


def aop(x, g):
    o = (DG + g) * x
    o[:, :-1] -= gx * x[:, 1:]; o[:, 1:] -= gx * x[:, :-1]; o[:-1, :] -= gy * x[1:, :]; o[1:, :] -= gy * x[:-1, :]
    return o


def solve(g, b, t0):
    x = np.full_like(b, t0); r = b - aop(x, g); D = DG + g; z = r / D; p = z.copy(); rz = (r * z).sum()
    for _ in range(20000):
        ap = aop(p, g); a = rz / (p * ap).sum(); x += a * p; r -= a * ap
        if np.linalg.norm(r) < 1e-11 * np.linalg.norm(b): break
        z = r / D; rz2 = (r * z).sum(); p = z + rz2 / rz * p; rz = rz2
    return x


def zellen(bb):
    i0 = max(0, int(np.floor(bb[0]))); i1 = min(NX, max(i0 + 1, int(np.ceil(bb[2]))))
    j0 = max(0, int(np.floor(bb[1]))); j1 = min(NY, max(j0 + 1, int(np.ceil(bb[3]))))
    return i0, i1, j0, j1


# ---------------- Verluste [W] ----------------
# Kamera (aus pcb/kamera/generator/teile_kamera.py): Sensormodul 0,3 A an 3V3_KAM (1 W, sitzt am FPC, nicht auf der Platine),
# MAX96717 mit Datenblatt-Höchstwerten (VDD 0,24 A, VDD18 53 mA), also eher zu warm gerechnet. ESP32-S3 ohne Funk 0,1 A bei 3,3 V (ANNAHME, LIESMICH).
def verluste(s):
    P = {}
    if s['kamera']:
        p12 = 0.24 * 1.2; p18 = 0.053 * 1.8                         # VDD max. 228–238 mA, VDD18 max. 53 mA (MAX96717F-Datenblatt S. 13, 3 Gbit/s); ADI nennt ca. 0,21 W typ. bei 6 Gbit/s
        P['U1'] = p12 + p18 + 0.05                                   # MAX96717 (+ VDDIO 3,3 V ca. 15 mA)
        l3 = p12 * (1 / 0.85 - 1); P['U3'], P['L2'] = 0.6 * l3, 0.4 * l3        # TLV62569 1V2, Wirkungsgrad 85 % (ANNAHME)
        P['U4'] = (3.3 - 1.8) * 0.053                                 # AP2112K LDO
        p33 = 1.0 + p12 / 0.85 + 0.053 * 3.3 + 0.05                   # 3V3_KAM gesamt
        l2 = p33 * (1 / 0.88 - 1); P['U2'], P['L1'] = 0.6 * l2, 0.4 * l2         # TPS62933 aus 5 V, 88 % (ANNAHME)
        P['Q3'] = (p33 / 0.88 / 4.8) ** 2 * 0.08                      # AO3401A Stromweiche (80 mΩ warm, ANNAHME)
        s['sensor_W'] = 1.0
    else:
        s['sensor_W'] = 0.0
    pe = s['esp_W']
    if pe or s['disp']:
        pui = pe + (0.03 if s['disp'] else 0.0)                       # Display-Logik an 3V3_UI (ANNAHME)
        l7 = pui * (1 / 0.85 - 1); P['U7'], P['L10'] = 0.6 * l7, 0.4 * l7
        P['U6'] = pe
    if s['disp']:
        P['U8'] = s['disp_A'] ** 2 * 0.1                              # TPS2051C, 0,1 Ω warm (ANNAHME)
    if s['leds']:
        for r in ('D20', 'D21', 'D22'): P[r] = 0.0044 * 5.0           # LED + Vorwiderstand je ≤ 4,4 mA
    return P


R_BAUTEIL = dict(U1=12, U2=50, U3=50, U4=60, U7=50, U6=10, L1=25, L2=30, L10=30, Q3=60, U8=80, D20=200, D21=200, D22=200)  # K/W, ANNAHME

# Platine -> Gehäuseluft: h innen 10 W/m²K je Seite (freie Konvektion ca. 4 + Strahlung zur Wand ca. 6, ANNAHME), mit Lüfter 14.
# Gehäuse (ANNAHME): ca. 95 × 45 × 35 mm, Oberfläche 0,018 m², außen h = 10 W/m²K (frei + Strahlung) -> 5,4 K/W.
# Lüfter: Luftaustausch mit der Kabine 2 m³/h (40-mm-Lüfter langsam, gedrosselt durch Gehäuseöffnungen, ANNAHME) -> 0,67 W/K.
# Sonne durch die Scheibe: 900 W/m² × 70 % Durchlass × 0,0043 m² Ansichtsfläche × Absorption 0,9 (schwarz) = 2,4 W,
# hell/silbern (Absorption 0,3) 0,8 W.
BASIS = dict(T_kabine=30.0, sonne_W=2.4, R_geh=5.4, luefter=False, h_innen=10.0, kamera=True, esp_W=0.33, disp=True,
             disp_A=0.18, leds=True)
SZ = {
    'A Fahrt mit Klima (Kabine 30 °C), Sonne, Bildschirm an': dict(BASIS),
    'B Fahrt ohne Klima (Kabine 45 °C), Sonne, Bildschirm an': dict(BASIS, T_kabine=45.0),
    'C wie B, mit Lüfter': dict(BASIS, T_kabine=45.0, luefter=True, h_innen=14.0),
    'D Geparkt in der Sonne (Kabine 65 °C), Parkmodus: Kamera an, ESP32 schläft, Bildschirm aus': dict(BASIS, T_kabine=65.0, esp_W=0.0, disp=False, leds=False),
    'E wie D, mit Lüfter': dict(BASIS, T_kabine=65.0, esp_W=0.0, disp=False, leds=False, luefter=True, h_innen=14.0),
    'F wie D, Kabine 75 °C (Scheibenoberkante)': dict(BASIS, T_kabine=75.0, esp_W=0.0, disp=False, leds=False),
    'G wie D, aber ESP32 wach (0,33 W)': dict(BASIS, T_kabine=65.0, disp=False, leds=False),
    'H wie D, helles Gehäuse (Sonne 0,8 W)': dict(BASIS, T_kabine=65.0, esp_W=0.0, disp=False, leds=False, sonne_W=0.8),
    'J wie F (Kabine 75 °C), mit Lüfter': dict(BASIS, T_kabine=75.0, esp_W=0.0, disp=False, leds=False, luefter=True, h_innen=14.0),
    'K wie D, mit Lüfter und hellem Gehäuse': dict(BASIS, T_kabine=65.0, esp_W=0.0, disp=False, leds=False, luefter=True, h_innen=14.0, sonne_W=0.8),
    'L wie D, helles Alugehäuse (3 K/W, Sonne 0.8 W), ohne Lüfter': dict(BASIS, T_kabine=65.0, R_geh=3.0, sonne_W=0.8, esp_W=0.0, disp=False, leds=False),
    'M wie L, Kabine 75 °C': dict(BASIS, T_kabine=75.0, R_geh=3.0, sonne_W=0.8, esp_W=0.0, disp=False, leds=False),
    'I Geparkt in der Sonne, alles aus (nur Aufheizen)': dict(BASIS, T_kabine=65.0, kamera=False, esp_W=0.0, disp=False, leds=False),
}


def lauf(s):
    s = dict(s); P = verluste(s)
    p_el = sum(P.values()) + s['sensor_W']
    G_geh = 1 / s['R_geh'] + (0.67 if s['luefter'] else 0.0)
    t_in = s['T_kabine'] + (p_el + s['sonne_W']) / G_geh
    g = np.full((NY, NX), 2 * s['h_innen'] * 1e-6)
    src = np.zeros((NY, NX))
    for k, v in P.items():
        if k in T:
            a, b_, c, d = zellen(T[k]['bb']); src[c:d, a:b_] += v / ((b_ - a) * (d - c))
    tb = solve(g, src + g * t_in, t_in)
    r = {'Gehaeuseluft': t_in, 'P_Platine': sum(P.values()), 'P_gesamt_mit_Sonne': p_el + s['sonne_W'],
         'Platine_max': float(tb.max()), 'Platine_mittel': float(tb.mean())}
    for k in ('U1', 'U2', 'U3', 'U6', 'U7', 'Q23', 'J10', 'J11'):
        a, b_, c, d = zellen(T[k]['bb'])
        r[k] = float(tb[c:d, a:b_].mean() + P.get(k, 0.0) * R_BAUTEIL.get(k, 0))
    r['Sensormodul'] = t_in + s['sensor_W'] * 10.0                     # ANNAHME 10 K/W Modul -> Gehäuseluft
    return P, tb, r


OUT = []
def pr(*a):
    t = ' '.join(str(x) for x in a); print(t); OUT.append(t)


SP = [('Gehaeuseluft', 'Luft'), ('U1', 'MAX96717'), ('U2', 'U2 3V3'), ('U6', 'ESP32'), ('Q23', 'Lichts.'), ('Sensormodul', 'Sensor'),
      ('Platine_max', 'Pl.max')]
pr('Innenraum-Kameraplatine: Temperaturen in °C (Bauteil = Platine am Ort + P × R, ANNAHME-Wärmewiderstände)')
pr('%-92s' % 'Szenario' + ' '.join('%8s' % n for _, n in SP) + '   P Platine / mit Sensor+Sonne [W]')
ERG = {}
for nm, sz in SZ.items():
    P, tb, r = lauf(sz); ERG[nm] = (P, tb, r)
    pr('%-92s' % nm + ' '.join('%8.0f' % r[k] for k, _ in SP) + '   %.2f / %.2f' % (r['P_Platine'], r['P_gesamt_mit_Sonne']))
pr('')
pr('Verluste Szenario A [W]:', {k: round(v, 3) for k, v in ERG[list(SZ)[0]][0].items()})
pr('Grenzen: MAX96717 Sperrschicht 125 °C (Datenblatt Rev. 7: Operating Junction Temperature; Umgebung 105 °C); ESP32-S3-WROOM-1-N4 und ALS-PT19 85 °C Umgebung; '
   'IMX585-Modul 85 °C Funktion / 60 °C Bildqualität (FRAMOS-Moduldatenblatt laut Websuche, eigenes Modul ungeprüft); Displays 70 °C Betrieb.')
pr('')
pr('Empfindlichkeit Szenario D (Gehäuseluft / MAX96717 / ESP32):')
for lbl, kw in [('Gehäuse 3 K/W (Alu, gut angekoppelt)', dict(R_geh=3.0)), ('Gehäuse 8 K/W (klein, Kunststoff)', dict(R_geh=8.0)),
                ('h innen 6 (ohne Strahlung zur Gehäusewand)', dict(h_innen=6.0)), ('ohne Sonne (Schatten/Sonnenschutz)', dict(sonne_W=0.0))]:
    r = lauf(dict(SZ[list(SZ)[3]], **kw))[2]
    pr('  %-40s Luft %3.0f  MAX96717 %3.0f  ESP32 %3.0f  Platine max %3.0f' % (lbl, r['Gehaeuseluft'], r['U1'], r['U6'], r['Platine_max']))
open(os.path.join(HERE, 'ergebnis.txt'), 'w').write('\n'.join(OUT) + '\n')
json.dump({k: {kk: round(float(vv), 2) for kk, vv in v[2].items()} for k, v in ERG.items()}, open(os.path.join(HERE, 'ergebnis.json'), 'w'), indent=1)


def karte(nm, fn):
    P, tb, r = ERG[nm]
    fig, ax = plt.subplots(figsize=(13, 6.5))
    im = ax.imshow(tb, origin='upper', extent=[0, NX, NY, 0], cmap='inferno')
    fig.colorbar(im, ax=ax, label='Platinentemperatur [°C]', shrink=.8)
    for k, txt in (('U1', 'MAX96717'), ('U2', 'U2'), ('U3', 'U3'), ('U6', 'ESP32'), ('U7', 'U7'), ('Q23', 'Lichtsensor')):
        b = T[k]['bb']; x = (b[0] + b[2]) / 2; y = (b[1] + b[3]) / 2
        ax.plot(x, y, 'o', mfc='none', mec='c', ms=6); ax.annotate('%s %.0f°' % (txt, r[k]), (x, y), (x + 1, y - 1), color='c', fontsize=9)
    ax.set_title('Innenraum-Kameraplatine, Draufsicht [mm]\n%s\nGehäuseluft %.0f °C, Platine max %.0f °C' % (nm, r['Gehaeuseluft'], r['Platine_max']), fontsize=10)
    fig.savefig(os.path.join(HERE, fn), dpi=100, bbox_inches='tight'); plt.close(fig)


karte(list(SZ)[1], 'waermekarte_fahrt_45C.png'); karte(list(SZ)[3], 'waermekarte_geparkt_sonne_65C.png')
