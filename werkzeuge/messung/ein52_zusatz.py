"""Zusatz zu einstieg52: Zweig-Schub als Verstärker bei steigendem Gelände und die Regel „Gelände steigt ODER
Zweig-Schub in den letzten 60 Handelstagen“ gegen die heutige Regel (Kraft · Rang ≥ 70, E1–E7, Kronleuchter)."""
import glob, numpy as np, pandas as pd, einstieg52 as e, einstieg38 as e38
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
gel, F, ereig, sp = e.zustaende()
z = F['Zweig-Schub']
D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool); D['z'] = z.reindex(D.tag).fillna(False).to_numpy(bool)
K = D[D.sig & (D.rang >= 70)]
B = D[D.bel & (D.rang >= 70)]; bj = B.groupby('abschn', observed=True).kk.mean()
def m(x, vj=bj):
    je = x.groupby('abschn', observed=True).kk.mean()
    return f'n {len(x)} · Ø {x.kk.mean():+.2f} R · ' + ' / '.join(f'{a}: {v:+.2f}' for a, v in je.items() if v == v) + \
        f' · vorn {sum(je.get(a) > vj.get(a) for a in je.index if je.get(a) == je.get(a))}'
print(__doc__.split('\n')[0])
print('Basis: beliebiger Tag Kraft · Rang ≥ 70', m(B))
print('1 · Gelände steigt, mit Zweig (60 T)   ', m(K[K.gel & K.z], K[K.gel & ~K.z].groupby('abschn', observed=True).kk.mean()))
print('    Gelände steigt, ohne Zweig         ', m(K[K.gel & ~K.z]))
print('2 · heutige Regel (Gelände steigt)     ', m(K[K.gel]))
print('    Gelände steigt ODER Zweig          ', m(K[K.gel | K.z]))
print('    nur der Zusatz (Zweig, Gelände aus)', m(K[K.z & ~K.gel]))
print('    ausgeschlossen bleibt              ', m(K[~K.gel & ~K.z]))
x = (z & ~gel); t = x[x].index
print('Zusatztage:', len(t), 'von', t.min().date() if len(t) else '', 'bis', t.max().date() if len(t) else '', '·', sorted({(d.year, d.month) for d in t}))
