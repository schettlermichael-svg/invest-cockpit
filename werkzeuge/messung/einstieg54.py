"""Gelockerter Schub (einstieg54.py, 08.12.2026, Micky: „variante 1“ – die Hürden des Zweig-Schubs niedriger legen, damit
er öfter kommt; Frage: ab welcher Hürde fällt er in den Bärenmarkt 2022?). Breite wie einstieg52 (Revier ohne ETFs):
10-Tage-EMA von Steigende ÷ (Steigende + Fallende) springt in ≤ F Tagen von unter TIEF auf über HOCH; gilt 60 Tage.
Raster TIEF 0,40/0,42/0,45/0,48 × HOCH 0,56/0,58/0,60/0,615 × F 10/15. Je Fassung: Zahl der Schübe (Abstand > 60 T),
davon im Bärenmarkt 2022, Vorlauf (Gelände steigt noch nicht) E1–E7 Kraft · Rang ≥ 70 Ø R und je Abschnitt, und als
Verstärker bei steigendem Gelände (mit gegen ohne, vorn von 4). Fälle wie einstieg51 (Kronleuchter).
Aufruf: python3 einstieg54.py"""
import glob, numpy as np, pandas as pd
import klassen_robust as kr, einstieg38 as e38, einstieg52 as e52
C, V, spy = kr.matrizen()
T = [c for c in C.columns if c not in e52.ETF]
Ct = C[T]; Ct = Ct[Ct.notna().sum(axis=1) > 0.5 * Ct.notna().sum(axis=1).max()]
r = Ct.pct_change(fill_method=None); auf, ab = (r > 0).sum(axis=1), (r < 0).sum(axis=1)
ant = auf / (auf + ab).replace(0, np.nan)
S = pd.read_csv('kurse/SPY.csv', index_col=0, parse_dates=True)['Close'].dropna()
m = S.rolling(200).mean(); gel = ((S > m) & (m > m.shift(20))).fillna(False)
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
K = D[D.sig & (D.rang >= 70)]
zz = []
for F in (10, 15):
    ema = ant.ewm(span=10, adjust=False).mean()
    for tief in (0.40, 0.42, 0.45, 0.48):
        for hoch in (0.56, 0.58, 0.60, 0.615):
            ev = (ema > hoch) & (ema.rolling(F).min() < tief)
            tage = list(ev[ev].index); erste = [t for i, t in enumerate(tage) if i == 0 or ema.index.get_loc(t) - ema.index.get_loc(tage[i - 1]) > 60]
            an = ev.astype(int).rolling(60, min_periods=1).max().astype(bool).reindex(S.index).fillna(False)
            a = an.reindex(K.tag).fillna(False).to_numpy(bool)
            vor, aus_ = K[a & ~K.gel], K[~a & ~K.gel]
            mit, ohne = K[a & K.gel], K[~a & K.gel]
            oj = ohne.groupby('abschn', observed=True).kk.mean(); mj = mit.groupby('abschn', observed=True).kk.mean()
            vorn = int(sum(mj.get(x, np.nan) > oj.get(x, np.nan) for x in oj.index))
            vj = vor.groupby('abschn', observed=True).kk.mean()
            n22 = sum(1 for t in erste if t.year == 2022)
            zz.append((F, tief, hoch, len(erste), n22, len(vor), round(vor.kk.mean(), 2) if len(vor) else np.nan,
                       ' / '.join(f'{x}: {v:+.2f}' for x, v in vj.items() if v == v), round(aus_.kk.mean(), 2),
                       round(mit.kk.mean(), 2) if len(mit) else np.nan, round(ohne.kk.mean(), 2), vorn,
                       ' '.join(f'{t:%m.%y}' for t in erste)))
Tb = pd.DataFrame(zz, columns=['F', 'unter', 'über', 'Schübe', 'davon 2022', 'n Vorlauf', 'Ø R Vorlauf', 'je Abschnitt',
                               'Ø R aus', 'Ø R mit (Gel.)', 'Ø R ohne', 'vorn', 'Schübe (Monat.Jahr)'])
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 120)
aus = [__doc__.split('\n')[0], '', Tb.to_string(index=False)]
open('einstieg54_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
