# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Kameraspeisung über Koax (PoC) und USB-C bei Bordnetz-Einbrüchen – quasistatisch.

Warum quasistatisch: Ein Einbruch (Start-Stopp, Kaltstart) dauert 100 ms … mehrere s. Die Kamera hat am Eingang VIN_KAM
nur C4 + C5 (2 × 10 µF / 25 V 0805, bei 11 V je ca. 4 µF) und zieht 1,5–2 W: das überbrückt rund 0,2 ms. Während des
Einbruchs gilt also der Gleichgewichtszustand. Gerechnet wird je Bordnetzspannung (KL30), ob es einen stabilen
Arbeitspunkt mit VIN_KAM ≥ 3,8 V (TPS62933-Mindesteingang) und Kamerastrom ≤ eFuse-Grenze gibt.

Varianten
  usb     5V_SYS (LT8645S, 4,86 V) -> TPS2051C 0,09 Ω -> USB-C-Kabel -> FB1 -> Q3 -> VIN_KAM
  buck    Entwurf 5: POC_12V = TPS54360B aus VIN_SCHUTZ (Start 6,04 V / Stopp 5,04 V, Tastgrad bis 98 %)
  boost   Entwurf 5b (gebaut): POC_12V = TPS61175 aus 5V_SYS (12,29 V, solange 5V_SYS ≥ 2,9 V), eFuse ILIM 150 k
  bubo    Vorschlag: POC_12V = Auf-/Abwärtswandler aus VIN_SCHUTZ (12,19 V ab VIN_SCHUTZ ≥ 3,5 V)
Koax-Strecke je Kamera: eFuse TPS25961 + 560 nH (0,71 Ω) + 22 µH (0,76 Ω) auf beiden Platinen + Kabel + Diode M7 (Si,
SMA) auf der Kamera. eFuse laut Datenblatt (RON skaliert mit RILIM): ILIM 100 k -> 0,516 A, RON 195 mΩ (Entwurf 5);
ILIM 150 k -> 0,344 A (I ≈ 51,6/R[kΩ]), RON ≈ 0,25 Ω (zwischen 195 mΩ bei 100 k und 367 mΩ bei 250 k; ANNAHME) (5b).

ANNAHMEN (nicht im Datenblatt/Code belegt): Koaxkabel RG174 mit verkupfertem Stahl-Innenleiter 0,35 Ω/m Schleife;
USB-C-Kabel 0,175 Ω/m Schleife (VBUS + GND); Zuleitung Batterie–Stecker 0,08 Ω; TPS54360B-Weg (High-Side 92 mΩ + L15)
0,25 Ω; Wirkungsgrade Aufwärtswandler 0,88, Auf-/Abwärtswandler 0,90, TPS54360B 0,90; übrige 5V_SYS-Last beim Fahren
13,8 W (Werte aus einschalten/modell.py: CM5 8 W, SSD, WLAN, GMSL, Lüfter).
Ergebnis: ergebnis_quasistatisch.json, speisung_quasistatisch.png
"""
import json, math, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HIER = os.path.dirname(os.path.abspath(__file__))

V_POC = 0.8 * (1 + 47 / 3.3)              # TPS54360B R230/R231 47k/3k3 -> 12,19 V (Entwurf 5)
V_POC_BOOST = 1.229 * (1 + 180 / 20)      # TPS61175 R230/R231 180k/20k -> 12,29 V (Entwurf 5b)
V5 = 0.97 * (1 + 200 / 49.9)              # LT8645S R14/R15 -> 4,86 V
R_EIN = 0.08 + 0.024                       # Zuleitung (ANNAHME) + LTC4368-Schalter 2 × BSC093N15NS5 + Messwiderstand
P_SYS = 13.8                               # übrige 5V_SYS-Last beim Fahren (W)
ETA5 = 0.93
R_PFAD = 0.195 + 2 * (0.71 + 0.76)         # eFuse (ILIM 100 k) + PoC-Drosseln beider Platinen (Datenblatt-DCR)
I_GRENZE = 0.516                           # TPS25961 ILIM 100 k
R_PFAD_BOOST = 0.25 + 2 * (0.71 + 0.76)    # eFuse ILIM 150 k (RON ANNAHME 0,25 Ω)
I_GRENZE_BOOST = 0.344                     # TPS25961 ILIM 150 k
V_KAM_MIN = 3.8                            # TPS62933 Mindesteingang (Datenblatt 3,8 V)
R_KOAX_M, R_USB_M = 0.35, 0.175            # Schleifenwiderstand je Meter (ANNAHME)


def v_diode(i):
    """M7 (1 A Si, SMA): Shockley IS 2 nA, N 1,9, RS 0,08 Ω -> 0,93 V bei 0,25 A, 1,06 V bei 1 A (Datenblatt max. 1,1 V)."""
    return 1.9 * 0.02585 * math.log(1 + max(i, 0) / 2e-9) + 0.08 * i


def kamera(v_quelle, p, r, diode=True, i_max=I_GRENZE):
    """Stabiler Arbeitspunkt einer Konstantleistungs-Last hinter Widerstand r (+ Diode): kleinster Strom mit
    i · (v_quelle − i·r − Vd(i)) = p. Rückgabe (V_KAM, I) oder None (kein Arbeitspunkt / Grenze überschritten)."""
    if v_quelle <= 0:
        return None
    vd = v_diode if diode else (lambda i: 0.0)
    g = lambda i: i * (v_quelle - i * r - vd(i)) - p
    i_n = np.linspace(1e-4, i_max, 4000)
    vd_n = 1.9 * 0.02585 * np.log1p(i_n / 2e-9) + 0.08 * i_n if diode else 0.0
    w = i_n * (v_quelle - i_n * r - vd_n) - p
    k = np.argmax(w >= 0)
    if w[k] < 0:
        return None                            # Leistung auch an der Stromgrenze nicht erreichbar -> Einbruch
    a, b = i_n[max(k - 1, 0)], i_n[k]
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if g(m) < 0 else (a, m)
    i = (a + b) / 2
    v = v_quelle - i * r - vd(i)
    return (v, i) if v >= V_KAM_MIN else None


def system(v_kl, art, p_kam, laengen):
    """Arbeitspunkt der Kette bei Bordnetzspannung v_kl. Rückgabe dict."""
    v_sch = v_kl
    for _ in range(200):
        p_5v = P_SYS                                   # 5V_SYS-Last ohne Kameras
        p_ein_poc = 0.0
        kam = []
        if art == "usb":
            v5 = V5 if v_sch >= V5 + 0.35 else max(v_sch - 0.35, 0)   # LT8645S-Abfall bei Tastgrad-Grenze (ANNAHME 0,35 V)
            for L_ in laengen:
                k = kamera(v5, p_kam, 0.09 + R_USB_M * L_ + 0.05, diode=False, i_max=1.0)
                kam.append(k)
                if k:
                    p_5v += v5 * k[1]
            v_poc = None
        else:
            if art == "buck":
                v_poc = min(V_POC, 0.98 * v_sch - 0.25 * 0.6) if v_sch >= 5.04 else 0.0
            elif art == "boost":
                v5 = V5 if v_sch >= V5 + 0.35 else max(v_sch - 0.35, 0)
                v_poc = V_POC_BOOST if v5 >= 2.9 else 0.0
            else:   # bubo
                v_poc = V_POC if v_sch >= 3.5 else 0.0
            p_poc = 0.0
            for L_ in laengen:
                k = (kamera(v_poc, p_kam, R_PFAD_BOOST + R_KOAX_M * L_, i_max=I_GRENZE_BOOST) if art == "boost"
                     else kamera(v_poc, p_kam, R_PFAD + R_KOAX_M * L_))
                kam.append(k)
                if k:
                    p_poc += v_poc * k[1]
            if art == "boost":
                p_5v += p_poc / 0.88
            elif art == "buck":
                p_ein_poc = p_poc / 0.90
            else:
                p_ein_poc = p_poc / 0.90
        i_ein = (p_5v / ETA5 + p_ein_poc) / max(v_sch, 1.0)
        v_neu = v_kl - R_EIN * i_ein
        if abs(v_neu - v_sch) < 1e-5:
            break
        v_sch = 0.5 * v_sch + 0.5 * v_neu
    return dict(v_sch=v_sch, v_poc=v_poc, p_5v=p_5v, i_ein=i_ein,
                kam=[(round(k[0], 3), round(k[1], 4)) if k else None for k in kam])


if __name__ == "__main__":
    laengen = (2.0, 2.0, 5.0)
    v_kls = np.round(np.arange(4.0, 16.01, 0.05), 3)
    erg = {}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for j, p in enumerate((1.5, 2.0)):
        for art, farbe in (("usb", "C0"), ("buck", "C3"), ("boost", "C2"), ("bubo", "C1")):
            reihe = [system(v, art, p, laengen) for v in v_kls]
            # Schwelle: kleinste KL30-Spannung, ab der alle drei Kameras laufen (von oben her gesucht)
            ok = [all(r["kam"]) for r in reihe]
            schwelle = None
            for v, o in zip(v_kls[::-1], ok[::-1]):
                if not o:
                    break
                schwelle = float(v)
            erg[f"{art}_{p:.1f}W"] = dict(schwelle_kl30=schwelle,
                                          bei_6v=system(6.0, art, p, laengen), bei_7v=system(7.0, art, p, laengen),
                                          bei_12v6=system(12.6, art, p, laengen))
            v3 = [r["kam"][2][0] if r["kam"][2] else np.nan for r in reihe]
            ax[j].plot(v_kls, v3, color=farbe, label=f"{ {'usb': 'USB-C', 'buck': 'Koax, Abwärts aus VIN (E5)', 'boost': 'Koax, Aufwärts aus 5V_SYS (E5b)', 'bubo': 'Koax, Auf/Ab aus VIN'}[art]} (ab {schwelle} V)")
        ax[j].axhline(V_KAM_MIN, color="k", ls="--", lw=0.8)
        ax[j].axvline(6.0, color="gray", ls=":", lw=0.8)
        ax[j].set_title(f"Kamera 3 (5 m), {p:.1f} W je Kamera", fontsize=10)
        ax[j].set_xlabel("Bordnetz KL30 (V)")
        ax[j].grid(alpha=0.3)
        ax[j].legend(fontsize=7.5, loc="lower right")
    ax[0].set_ylabel("VIN_KAM (V)")
    fig.suptitle("Kamera-Eingangsspannung über der Bordnetzspannung (quasistatisch; Lücke = Kamera aus)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HIER, "speisung_quasistatisch.png"), dpi=120)
    json.dump(erg, open(os.path.join(HIER, "ergebnis_quasistatisch.json"), "w"), indent=1, ensure_ascii=False)
    for k, v in erg.items():
        b6 = v["bei_6v"]
        print(f"{k:12s} alle Kameras ab KL30 {v['schwelle_kl30']} V | bei 6 V: VIN_SCHUTZ {b6['v_sch']:.2f}, POC {b6['v_poc']}, "
              f"Kameras {b6['kam']} | 5V-Last bei 12,6 V {v['bei_12v6']['p_5v']:.1f} W")
