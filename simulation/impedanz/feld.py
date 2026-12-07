# SPDX-License-Identifier: GPL-3.0-or-later
"""2D-Feldlöser (Finite Differenzen, matrixfreies CG) für Mikrostreifen-Paare mit Lötstopplack."""
import numpy as np, sys
C0 = 299792458.0
def loese(w, s, h=0.2104, t=0.035, er=4.4, mask=0.015, erm=3.8, d=0.005, einzel=False, luft=False):
    B = 2*w + s + 10*h + 2.0
    H = h + t + 1.5
    nx, ny = int(B/d), int(H/d)
    x = (np.arange(nx)+0.5)*d - B/2; y = (np.arange(ny)+0.5)*d
    X, Y = np.meshgrid(x, y, indexing="xy")
    eps = np.ones((ny, nx))
    if not luft:
        eps[Y < h] = er
    # Leiter
    l1 = (X > -s/2-w) & (X < -s/2) & (Y > h) & (Y < h+t)
    l2 = (X > s/2) & (X < s/2+w) & (Y > h) & (Y < h+t)
    if not luft and mask > 0:
        def nah(m):  # Zellen im Abstand <= mask um Leiter (grob, Rechteck)
            return (X > -s/2-w-mask)&(X < -s/2+mask)&(Y>h)&(Y<h+t+mask) if m==1 else (X > s/2-mask)&(X < s/2+w+mask)&(Y>h)&(Y<h+t+mask)
        mk = ((Y > h) & (Y < h+mask)) | nah(1) | nah(2)
        eps[mk] = erm
    fix = np.zeros((ny, nx), bool); V = np.zeros((ny, nx))
    fix |= l1; V[l1] = 1.0
    if not einzel:
        fix |= l2; V[l2] = -1.0
    # Kanten-Permittivitäten (harmonisches Mittel)
    ex = 2*eps[:, :-1]*eps[:, 1:]/(eps[:, :-1]+eps[:, 1:])
    ey = 2*eps[:-1, :]*eps[1:, :]/(eps[:-1, :]+eps[1:, :])
    eyb = eps[0, :]*2  # Rand unten: Masse bei y=0 (halbe Zelle)
    def A(p):
        r = np.zeros_like(p)
        fx = ex*(p[:, 1:]-p[:, :-1]); r[:, :-1] -= fx; r[:, 1:] += fx
        fy = ey*(p[1:, :]-p[:-1, :]); r[:-1, :] -= fy; r[1:, :] += fy
        r[0, :] += eyb*p[0, :]
        r[-1, :] += 2*eps[-1, :]*p[-1, :]  # Deckel 0 V weit oben
        return r
    frei = ~fix
    b = -A(V); b[fix] = 0
    p = np.zeros_like(V); r = b.copy(); z = r.copy(); rr = (r*r).sum()
    for it in range(20000):
        Az = A(z); Az[fix] = 0
        a = rr/(z*Az).sum(); p += a*z; r -= a*Az
        rn = (r*r).sum()
        if rn < 1e-14*(b*b).sum(): break
        z = r + rn/rr*z; rr = rn
    phi = p + V
    # Energie
    W = 0.5*(ex*(phi[:, 1:]-phi[:, :-1])**2).sum() + 0.5*(ey*(phi[1:, :]-phi[:-1, :])**2).sum() \
        + 0.5*(eyb*phi[0, :]**2).sum() + 0.5*(2*eps[-1, :]*phi[-1, :]**2).sum()
    e0 = 8.8541878128e-12
    Wj = W*e0  # pro m (d kürzt sich in 2D)
    return (2*Wj) if einzel else Wj   # C einzel: 2W/V²;  ungerade: C_odd = W bei ±1 V
def Z(w, s, **k):
    if s is None:
        C = loese(w, 1.0, einzel=True, **k); Ca = loese(w, 1.0, einzel=True, luft=True, **k)
        z = 1/(C0*np.sqrt(C*Ca)); return z, np.sqrt(C/Ca)
    C = loese(w, s, **k); Ca = loese(w, s, luft=True, **k)
    zo = 1/(C0*np.sqrt(C*Ca)); return 2*zo, np.sqrt(C/Ca)
if __name__ == "__main__":
    # Plausibilität: 50-Ohm-Leitung grob vs. Hammerstad
    for w in (0.36, 0.38):
        z, ee = Z(w, None, mask=0); print(f"einzel w={w}: {z:.1f} Ohm (eeff {ee**2:.2f})")
