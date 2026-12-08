import glob, numpy as np, pandas as pd, einstieg51 as e, einstieg38 as e38
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
gel, F, sp, C, Rg = e.markt()
m200 = sp.rolling(200).mean(); faellt = (m200 < m200.shift(20)).fillna(False)
D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool); D['faellt'] = faellt.reindex(D.tag).fillna(False).to_numpy(bool)
K = D[D.sig & (D.rang >= 70) & ~D.gel]
bj = K[K.faellt].groupby('abschn', observed=True).kk.mean()
def m(x):
    je = x.groupby('abschn', observed=True).kk.mean()
    return len(x), round(x.kk.mean(), 2), ' / '.join(f'{a}: {v:+.2f}' for a, v in je.items() if v == v)
print('Gelände aus, 200er fällt   ', m(K[K.faellt]))
print('Gelände aus, 200er fällt nicht', m(K[~K.faellt]))
for nm, f in F.items():
    an = f.reindex(K.tag).fillna(False).to_numpy(bool)
    print(f'{nm[:40]:40s} Vorlauf, 200er fällt nicht', m(K[an & ~K.faellt.to_numpy()]), '| fällt', m(K[an & K.faellt.to_numpy()])[:2])
x = (faellt & ~gel).loc['2017':]; print('Tage 200er fällt:', f'{x.mean():.0%}', sorted({t.year for t in x[x].index}))
y = (~faellt & ~gel).loc['2017':]; print('Tage aus ohne fallende 200er:', f'{y.mean():.0%}', sorted({t.year for t in y[y].index}))
