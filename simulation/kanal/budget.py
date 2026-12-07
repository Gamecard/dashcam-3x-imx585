# SPDX-License-Identifier: GPL-3.0-or-later
"""Dämpfungsbudget der Kamerastrecke GMSL2 6 Gbit/s bei 3 GHz (Nyquist), Kamera 3 (Heck) als längster Weg.
Grenze: Einfügedämpfung Chip zu Chip höchstens 21,0 dB bei 3,0 GHz (MAX96724/MAX96717 Datenblatt S. 1, recherche/max96724_max96717.md).
Leitungslängen aus den verlegten Platinen (07.12.2026, Hauptplatine E6, Kameraplatine E2). ANNAHME = nicht gemessen/nicht belegt.
Aufruf: python3 -I budget.py"""
GRENZE = 21.0
PCB_DB_MM = 0.016    # FR-4 7628 (εr 4,4, tanδ 0,02): dielektrisch ca. 0,10 + Leiter (0,25 mm, rau) ca. 0,06 dB/cm, ANNAHME
SCHALTER = 1.0       # HD3SS3212: −0,8 dB bei 2,5 GHz, −1,4 dB bei 4 GHz (TI-Datenblatt) -> ca. 1,0 dB bei 3 GHz
KOPPEL_C = 0.1       # 100 nF 0402 samt Pads, ANNAHME
VIA = 0.05           # je Lagenwechsel, ANNAHME
WARM = 1.2           # Kabel gealtert/heiß: MAX96717-Angabe STP AWG26 1,8 dB/m typ., 2,2 dB/m bei 105 °C gealtert

usb_c = {  # (Posten, dB)
    'Leiterbahnen Hauptplatine J13 -> MAX96724, 80 mm': 80 * PCB_DB_MM,
    'Leiterbahnen Kameraplatine J1 -> MAX96717, 11 mm': 11 * PCB_DB_MM,
    'Vias (4 Lagenwechsel)': 4 * VIA,
    'Umschalter HD3SS3212 × 3 (U26, U29, Kamera U5)': 3 * SCHALTER,
    'Koppel-C × 3': 3 * KOPPEL_C,
    'ESD-Dioden: TPD4E05U06 0,5 pF (0,24 dB) + Kamera 0,4 pF (0,15–0,28 dB)': 0.24 + 0.28,
    'USB-C-Steckverbindungen × 2 (gesteckt), ANNAHME 0,5 dB je': 2 * 0.5,
    'Fehlanpassung Platine 113 Ω / Kabel 90 Ω / Chip 100 Ω, ANNAHME': 0.3,
}
koax = {
    'Leiterbahnen Hauptplatine J16 -> MAX96724, 95 mm': 95 * PCB_DB_MM,
    'Leiterbahnen Kameraplatine J4 -> MAX96717, 20 mm': 20 * PCB_DB_MM,
    'Vias (2 Lagenwechsel)': 2 * VIA,
    'PoC-Drosseln an beiden Enden (Streukapazität), ANNAHME 0,5 dB je': 2 * 0.5,
    'Umschalter HD3SS3212 × 2 (U29, Kamera U5)': 2 * SCHALTER,
    'Koppel-C × 3': 3 * KOPPEL_C,
    'ESD-Dioden 0,24 + 0,28 dB': 0.24 + 0.28,
    'FAKRA-Steckverbindungen × 2, ANNAHME 0,15 dB je': 2 * 0.15,
}
kabel_usb = {  # dB/m bei 3 GHz, Raumtemperatur
    'gutes USB-C-3.x-Kabel, 28 AWG (wie STP AWG26 1,8 dB/m), ANNAHME 2,0': 2.0,
    'übliches USB-C-3.x-Kabel 30–32 AWG, ANNAHME 2,8': 2.8,
    'Kabel an der USB-3.0-Grenzkurve (−7,5 dB bei 2,5 GHz für 2 m), ca. 4,0': 4.0,
}
kabel_koax = {
    'LEONI Dacar 302-4 (Datenblatt 88,1 dB/100 m bei 3 GHz)': 0.88,
    'RG174 (Datenblätter 1,4–2,0 dB/m bei 3 GHz), 2,0': 2.0,
}
for name, posten, kabel in (('USB-C', usb_c, kabel_usb), ('Koax', koax, kabel_koax)):
    summe = sum(posten.values())
    print(f'== {name}: Strecke ohne Kabel')
    for k, v in posten.items():
        print(f'   {v:5.2f} dB  {k}')
    print(f'   {summe:5.2f} dB  Summe -> für das Kabel bleiben {GRENZE - summe:.1f} dB von {GRENZE} dB')
    for k, a in kabel.items():
        rest = GRENZE - summe
        print(f'   Kabel {k}: max. {rest / a:4.1f} m kalt, {rest / (a * WARM):4.1f} m heiß/gealtert; '
              + ', '.join(f'{L} m: Reserve {rest - L * a * WARM:+.1f} dB' for L in (2, 5)))
print('\nRückfalloption 3 Gbit/s: Grenze 19,5 dB bei 1,5 GHz (Datenblatt), Verluste dort ca. 0,7×; Nutzrate ca. 2,6 Gbit/s ->'
      ' 4K25 RAW10 (2,41 Gbit/s mit Aufschlag) passt, 4K30 (2,89) nicht.')
