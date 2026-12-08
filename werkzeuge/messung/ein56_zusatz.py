"""Zusatz zu einstieg56: Wächter „Z oder A“ (Zinsdruck oder Arbeitsmarkt – beide Quellen eines Bärenmarkts). Index-Ebene
20 Jahre: Frühzeichen der Index-Ebene (einstieg53) im Vorlauf je Phase ohne Gelände mit und ohne Wächter, S&P nach 60 T;
Titel-Ebene: Zahl der Vorlauf-Tage je Frühzeichen (wie oft meldet es) und Ø R."""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg53 as e53, einstieg56 as e56
spx = e53.lese('_GSPC'); _, gel2, F53 = e53.zustaende()
W = e56.waechter(spx.index); ZA = W['Z Zinsdruck'] | W['A Arbeitsmarkt']
fw = (spx.shift(-60) / spx - 1) * 100
g = gel2.astype(int).to_numpy(); ph, i = [], 0
while i < len(g):
    if not g[i] and spx.index[i] >= pd.Timestamp('2007-06-01'):
        j = i
        while j < len(g) and not g[j]:
            j += 1
        if j - i >= 20:
            ph.append((spx.index[i], i, j))
        i = j
    else:
        i += 1
print(__doc__.split('\n')[0])
print('Wächter Z oder A laut je Phase: ' + ' '.join(f'{a:%m.%y}:{ZA.iloc[b:c].mean():.0%}' for a, b, c in ph))
for nm in ('Breite ≥ 50 % und steigend (20 T)', 'XLY/XLP über steigender 50er', 'VIX unter seiner 50er und unter 25',
           'MACD des S&P dreht unter null', 'Kredit HYG/IEF über steigender 50er'):
    f = F53[nm]
    z1 = []
    for lab, w in (('ohne', None), ('Z|A ruhig', ZA)):
        zz = []
        for a, b, c in ph:
            m = f.iloc[b:c] & (True if w is None else ~w.iloc[b:c])
            s = fw.iloc[b:c][m].dropna()
            zz.append(f'{s.mean():+.0f}({len(s)})' if len(s) else '·')
        z1.append(f'  {lab:9s} ' + ' '.join(zz))
    print(nm); print('\n'.join(z1))
# Titel-Ebene: Häufigkeit
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
gel, F52, ereig, sp = e52.zustaende(); D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
G = D[D.sig & (D.rang >= 70) & ~D.gel]
Wt = e56.waechter(sp.index); ZAt = Wt['Z Zinsdruck'] | Wt['A Arbeitsmarkt']
X = {'Deemer': F52['Deemer Breakaway Momentum'], 'Lowry 90-%-Tage': F52['Lowry 90-%-Tage'],
     'XLY/XLP': F52['XLY/XLP über steigender 50er'], 'Revier gleich gewichtet': F52['Revier gleich gewichtet/SPY über steig. 50er'],
     'MACD dreht': F52['MACD des SPY dreht unter null'], 'Zweig-Schub': F52['Zweig-Schub']}
print('\nTitel-Ebene 2017–08/2026, Wächter Z oder A ruhig, Gelände steigt nicht:')
for nm, f in X.items():
    f = f.reindex(sp.index).fillna(False)
    tage = (f & ~ZAt & ~gel).loc['2017':'2026-08']
    st = tage.astype(int).diff() == 1
    a = (f & ~ZAt).reindex(G.tag).fillna(False).to_numpy(bool)
    v = G[a]; je = v.groupby('abschn', observed=True).kk.mean()
    print(f'  {nm:24s} Tage {int(tage.sum()):4d} · Phasen {int(st.sum()):2d} · n {len(v):5d} · Ø {v.kk.mean():+.2f} R · '
          + ' / '.join(f'{x}: {y:+.2f}' for x, y in je.items() if y == y))

# Ein Indikator: eines der Frühzeichen an UND Wächter Z oder A ruhig
print('\nEin Indikator „Frühzeichen + Wächter“ (Titel-Ebene):')
for nm, teile in (('MACD oder Lowry', ['MACD dreht', 'Lowry 90-%-Tage']),
                  ('MACD, Lowry, Deemer, XLY/XLP', ['MACD dreht', 'Lowry 90-%-Tage', 'Deemer', 'XLY/XLP']),
                  ('alle fünf + Revier', ['MACD dreht', 'Lowry 90-%-Tage', 'Deemer', 'XLY/XLP', 'Revier gleich gewichtet'])):
    f = None
    for t_ in teile:
        x = X[t_].reindex(sp.index).fillna(False)
        f = x if f is None else (f | x)
    tage = (f & ~ZAt & ~gel).loc['2017':'2026-08']
    a = (f & ~ZAt).reindex(G.tag).fillna(False).to_numpy(bool)
    v, nix = G[a], G[~a]; je = v.groupby('abschn', observed=True).kk.mean(); nj = nix.groupby('abschn', observed=True).kk.mean()
    print(f'  {nm:30s} Tage {int(tage.sum()):4d} · Phasen {int((tage.astype(int).diff() == 1).sum()):2d} · n {len(v):5d} · '
          f'Ø {v.kk.mean():+.2f} R (übrige {nix.kk.mean():+.2f}) · ' + ' / '.join(f'{x}: {y:+.2f}' for x, y in je.items() if y == y)
          + f' · vorn {int(sum(je.get(x) > nj.get(x) for x in je.index if je.get(x) == je.get(x)))}')
