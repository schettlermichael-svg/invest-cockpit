"""Trefferquote nach Zahl der Verstärker (einstieg71.py, 14.12.2026, Micky: „bei powerplay 3,65 R ist dann die
Trefferquote doch wesentlich höher als 39 Prozent, oder nicht?“). Daten wie einstieg66: E1–E7 der Truppe (Rang ≥ 70),
Gelände steigt, Kronleuchter-Exit, Gewinne bei 20 R gekappt. Verstärker: ▲▲▲ (drei), 🚩 (rueck), 🪶 (Tiefe < 15 % des Laufs),
✚4h (k4, nur 2 Jahre). Je Zahl: n, Ø R, Median, Gewinn %, ≥ 5 R %, ≥ 10 R %."""
import glob, os, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52
from einstieg66 import tiefe_reihe
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20)
gel = e52.zustaende()[0]
D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
K = D[D.sig & (D.rang >= 70) & D.gel].copy()
tf = {}
for tk in K.tk.unique():
    p = f'kurse/{tk}.csv'
    if os.path.exists(p):
        s = tiefe_reihe(p)
        if s is not None:
            tf[tk] = s
K['tiefe'] = [tf[tk].get(t, np.nan) if tk in tf else np.nan for tk, t in zip(K.tk, K.tag)]
K['flach'] = (K.tiefe >= 0) & (K.tiefe < 15)   # −1 = kein Rücksetzer, zählt nicht
def mass(x):
    return dict(n=len(x), R=round(x.kk.mean(), 2), Median=round(x.rk.median(), 2), Gewinn=round((x.rk > 0).mean() * 100),
                ab5=round((x.rk >= 5).mean() * 100, 1), ab10=round((x.rk >= 10).mean() * 100, 1))
aus = [__doc__, '']
Z = K[K.k4.notna()].copy(); Z['zahl'] = Z.drei.astype(int) + Z.rueck.astype(int) + Z.flach.astype(int) + (Z.k4 > 0).astype(int)
rows = [dict(Zahl='alle', **mass(Z))] + [dict(Zahl=str(z) if z < 3 else '3 oder 4 (Powerplay)', **mass(Z[Z.zahl == z] if z < 3 else Z[Z.zahl >= 3])) for z in range(4)]
aus += ['--- 2 Jahre, alle vier Verstärker ---', pd.DataFrame(rows).to_string(index=False), '']
K['zahl3'] = K.drei.astype(int) + K.rueck.astype(int) + K.flach.astype(int)
rows = [dict(Zahl='alle', **mass(K))] + [dict(Zahl=str(z), **mass(K[K.zahl3 == z])) for z in range(4)]
aus += ['--- 10 Jahre, drei Verstärker ohne ✚4h (▲▲▲, 🚩, 🪶) ---', pd.DataFrame(rows).to_string(index=False)]
open('einstieg71_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
