"""Haie geteilt (einstieg72.py, 18.12.2026, Micky: „dafür dass heute haie im wasser sind, haben sich doch recht viele titel
sehr gut entwickelt. macht die haie regel wirklich in diesem umfang sinn?“).
🦈 = Gelände steigt nicht (SPY nicht über steigender 200er) und ein Wächter laut (Z Zinsdruck oder A15 Arbeitsmarkt, wie
die App). Geteilt nach der 200er des SPY: steigt sie noch (höher als vor 20 Tagen, Kurs nur darunter = Korrektur im
Aufwärtstrend) oder fällt sie. Titel: E1–E7 Kraft · Rang ≥ 70, Kronleuchter (wie einstieg57). Index: S&P nach 60 T, Biss."""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg53 as e53, einstieg56 as e56

D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)


def waechter(idx):
    W = e56.waechter(idx)
    ic = pd.read_csv(e56.M + '/fred_ICSA.csv', index_col=0, parse_dates=True)['ICSA']
    ic4 = ic.rolling(4).mean(); A = ic4 >= 1.15 * ic4.rolling(52).min(); A.index = A.index + pd.Timedelta(days=7)
    A = A.reindex(idx.union(A.index)).ffill().reindex(idx).fillna(False).astype(bool)
    return W['Z Zinsdruck'], A


def teilung(s):
    m = s.rolling(200).mean()
    gel = (s > m) & (m > m.shift(20))
    steigt = m > m.shift(20)
    return gel.fillna(False), steigt.fillna(False)


_, _, _, sp = e52.zustaende()
gel, steigt = teilung(sp)
Z, A = waechter(sp.index)
hai = ~gel & (Z | A)
grp = pd.Series('', index=sp.index)
grp[hai & steigt] = '🦈 a: 200er steigt noch'; grp[hai & ~steigt] = '🦈 b: 200er fällt'
grp[~gel & ~(Z | A)] = '🌊 zum Vergleich'; grp[gel] = '🏄 zum Vergleich'
K = D[D.sig & (D.rang >= 70)].copy(); K['g'] = grp.reindex(K.tag).to_numpy()
zz = []
for g in ['🏄 zum Vergleich', '🌊 zum Vergleich', '🦈 a: 200er steigt noch', '🦈 b: 200er fällt']:
    x = K[K.g == g]
    je = x.groupby('abschn', observed=True).kk.agg(['mean', 'size'])
    zz.append((g, len(x), round(x.kk.mean(), 2), f'{(x.rk <= -0.9).mean():.0%}', round(x.kk.median(), 2),
               ' / '.join(f'{a}: {r["mean"]:+.2f} (n {int(r["size"])})' for a, r in je.iterrows() if r['size'])))
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 200)
aus = [__doc__.split('\n')[0], '', '--- Titel: E1–E7 Kraft · Rang ≥ 70 (Kronleuchter, R) ---',
       pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R', 'voller Verlust', 'Median R', 'je Abschnitt']).to_string(index=False)]
spx = e53.lese('_GSPC'); g2, st2 = teilung(spx); Z2, A2 = waechter(spx.index); h2 = ~g2 & (Z2 | A2)
fw = (spx.shift(-60) / spx - 1) * 100
tief = spx[::-1].rolling(60, min_periods=60).min()[::-1].shift(-1); biss = (tief / spx - 1) <= -0.10
ok = (spx.index >= '2007-06-01') & fw.notna().to_numpy()
zz = []
for n_, m in (('🦈 a: 200er steigt noch', h2 & st2), ('🦈 b: 200er fällt', h2 & ~st2), ('🌊', ~g2 & ~(Z2 | A2))):
    m = m.to_numpy() & ok
    zz.append((n_, int(m.sum()), round(fw[m].mean(), 1), f'{biss[m].mean():.0%}', f'{(fw[m] > 0).mean():.0%}'))
aus += ['', '--- Index: S&P 500 (06/2007–2026) ---',
        pd.DataFrame(zz, columns=['Gruppe', 'Tage', 'S&P nach 60 T %', 'Biss −10 % in 60 T', 'S&P nach 60 T > 0']).to_string(index=False)]
a_tage = (h2 & st2)[spx.index >= '2007-06-01']
wech = a_tage[a_tage != a_tage.shift()]
aus += ['', '🦈 a (Index) Phasen ab: ' + ' · '.join(f'{t:%d.%m.%y}' for t, v in wech.items() if v)]
open('einstieg72_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
