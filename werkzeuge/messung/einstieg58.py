"""Hai-Radar schärfen (einstieg58.py, 08.12.2026, Micky: „dann lass uns daran auch noch einmal feilen. wir finden unseren
zuverlässigen hai radar“). Ausgang einstieg57: 🦈 = Gelände steigt nicht + Wächter laut (Z Zinsdruck oder A Arbeitsmarkt
≥ 20 % über Jahrestief). Schwächen: 2008 erst am 07.04.08 Alarm; an 🦈-Tagen stand der S&P nach 60 T noch in 52 % höher.
Fassungen (alle nur Bekanntes, Erstanträge eine Woche später):
 Z  IEF unter fallender 200er · Z50 IEF-50er unter IEF-200er
 A20/A15/A10  Erstanträge 4-Wochen-Schnitt ≥ 20/15/10 % über Jahrestief · Atr: 4-Wochen-Schnitt über dem 26-Wochen-Schnitt
 K  HYG/IEF unter fallender 200er · I  Breakeven 5 J. > 2,5 % und steigend · V  VIX ≥ 30 an 10 der letzten 20 Tage
Ziele, nur an Tagen ohne steigendes Gelände: Titel (E1–E7 Kraft · Rang ≥ 70, 10 J.) 🦈 tief, 🌊 hoch; Index (S&P ab 2007)
Hai-Biss (−10 % in 60 T) 🦈 hoch, 🌊 tief; erster Alarm im Bärenmarkt 2007/08 (Gelände aus seit Dez. 2007) und 2022;
Fehlalarm = Anteil 🦈-Tage in den Korrekturen 2010, 2011, 2015/16, 2018, 2025.
Aufruf: python3 einstieg58.py"""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg53 as e53
M = e53.M


def an(s, idx):
    return s.reindex(idx.union(s.index)).ffill().reindex(idx).fillna(False).astype(bool)


def bausteine(idx):
    ief, hyg = e53.lese('IEF'), e53.lese('HYG')
    m200 = ief.rolling(200).mean()
    B = {'Z': (ief < m200) & (m200 < m200.shift(20)), 'Z50': ief.rolling(50).mean() < m200}
    ic = pd.read_csv(M + '/fred_ICSA.csv', index_col=0, parse_dates=True)['ICSA']; ic4 = ic.rolling(4).mean()
    for p in (20, 15, 10):
        a = ic4 >= (1 + p / 100) * ic4.rolling(52).min(); a.index = a.index + pd.Timedelta(days=7); B[f'A{p}'] = a
    a = ic4 > ic.rolling(26).mean() * 1.05; a.index = a.index + pd.Timedelta(days=7); B['Atr'] = a
    k = (hyg / ief).dropna(); km = k.rolling(200).mean(); B['K'] = (k < km) & (km < km.shift(20))
    be = pd.read_csv(M + '/fred_T5YIE.csv', index_col=0, parse_dates=True)['T5YIE']; B['I'] = (be > 2.5) & (be > be.shift(60))
    vix = e53.lese('_VIX'); B['V'] = (vix >= 30).astype(int).rolling(20).sum() >= 10
    return {k: an(v, idx) for k, v in B.items()}


def fassungen(B):
    return {'Z oder A20 (einstieg57)': B['Z'] | B['A20'], 'Z oder A15': B['Z'] | B['A15'], 'Z oder A10': B['Z'] | B['A10'],
            'Z oder Atr': B['Z'] | B['Atr'], 'Z50 oder A15': B['Z50'] | B['A15'],
            'Z oder A20 oder (K und A10)': B['Z'] | B['A20'] | (B['K'] & B['A10']),
            'Z oder A15 oder (K und Atr)': B['Z'] | B['A15'] | (B['K'] & B['Atr']),
            'Z oder A15 oder V': B['Z'] | B['A15'] | B['V'], 'Z oder A15 oder I': B['Z'] | B['A15'] | B['I'],
            'Z und nicht V … nur Z': B['Z']}


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
    gel, _, _, sp = e52.zustaende()
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    G = D[D.sig & (D.rang >= 70) & ~D.gel]
    FT = fassungen(bausteine(sp.index))
    spx = e53.lese('_GSPC'); _, g2, _ = e53.zustaende(); g2 = g2.reindex(spx.index).fillna(False).astype(bool)
    FI = fassungen(bausteine(spx.index))
    fw = (spx.shift(-60) / spx - 1) * 100
    tief = spx[::-1].rolling(60, min_periods=60).min()[::-1].shift(-1); biss = (tief / spx - 1) <= -0.10
    ok = (spx.index >= '2007-06-01') & fw.notna().to_numpy() & ~g2.to_numpy()
    korr = [('2010', '2010-05-01', '2010-10-31'), ('2011', '2011-07-15', '2012-02-28'), ('2015/16', '2015-08-15', '2016-06-30'),
            ('2018', '2018-10-01', '2019-02-28'), ('2025', '2025-02-15', '2025-05-31')]
    zz = []
    for nm in FT:
        w = FT[nm].reindex(G.tag).fillna(False).to_numpy(bool)
        h, r = G[w], G[~w]
        hj = h.groupby('abschn', observed=True).kk.mean(); rj = r.groupby('abschn', observed=True).kk.mean()
        wi = FI[nm]
        m1 = wi.to_numpy() & ok; m0 = ~wi.to_numpy() & ok
        a07 = wi.loc['2007-11-01':'2009-06-30']; erst = a07[a07 & ~g2.loc[a07.index]].index
        a22 = wi.loc['2022-01-01':'2022-12-31']; e22 = a22[a22 & ~g2.loc[a22.index]].index
        fa = ' '.join(f'{lab}:{(wi.loc[a:b] & ~g2.loc[a:b]).mean() / max((~g2.loc[a:b]).mean(), 1e-9):.0%}' for lab, a, b in korr)
        zz.append((nm, len(h), round(h.kk.mean(), 2), ' / '.join(f'{x}: {y:+.2f}' for x, y in hj.items() if y == y),
                   len(r), round(r.kk.mean(), 2), ' / '.join(f'{x}: {y:+.2f}' for x, y in rj.items() if y == y),
                   f'{biss[m1].mean():.0%}', f'{biss[m0].mean():.0%}', round(fw[m1].mean(), 1), round(fw[m0].mean(), 1),
                   f'{erst[0]:%d.%m.%y}' if len(erst) else '–', f'{e22[0]:%d.%m.%y}' if len(e22) else '–', fa))
    pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 80)
    T = pd.DataFrame(zz, columns=['Wächter', 'n 🦈', 'Ø R 🦈', 'je Abschnitt 🦈', 'n 🌊', 'Ø R 🌊', 'je Abschnitt 🌊',
                                  'Biss 🦈', 'Biss 🌊', 'S&P 60 T 🦈', 'S&P 60 T 🌊', 'erster Alarm 07/08', 'erster Alarm 2022',
                                  'Fehlalarm (Anteil 🦈 der Tage ohne Gelände)'])
    aus = [__doc__.split('\n')[0], '', T.to_string(index=False)]
    open('einstieg58_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    main()
