"""Welche lange Linie misst die Überdehnung am besten? (03.12.2026, Micky: „minervini nimmt dafür den 200 er. ist der 350
nicht zu weit entfernt und damit zu streng? … in trendstarken titeln ist der 350 vielleicht zu schwerfällig … gerade die
dynamischen“ – „und nimm die 150 auch ruhig mal mit dazu“). Wie einstieg19.py (Kauf am Schluss, Stopp 3 ATR, Ø R 20 / 70
Tage, Gewinne bei 10 R gekappt, Vergleich beliebiger Tag über der 50er, hinten = Abschnitte unter dem Vergleich):
 150er / 200er / 350er + 5 / 7 / 10 ATR 20 (Wilder) · Aufteilung von 350er + 10 ATR: A auch 200er + 10 ATR,
 B nur 350er (die dynamischen Läufer) · Anteil der Tage, an denen das Zeichen steht.
Sichten: alle Titel · Kraft · Gelände steigt · Rang ≥ 90.
Aufruf: python3 einstieg20.py <teil 0–3> → ein20_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

FE = ('Führend', 'Erstarkend')


def r_werte(o, l, c, sel, ein, st, N):
    W = fenster(l[1:], N)[sel]; t_ = W <= st[:, None]; hat = t_.any(1); k = t_.argmax(1)
    aus = np.where(hat, np.minimum(o[sel + 1 + k], st), c[sel + N])
    return (aus - ein) / (ein - st)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    F_sek = kr.felder(C, spy, rv.groupby('etf').groups); F_bra = kr.felder(C, spy, rv.groupby('branche').groups)
    rs = C.div(spy, axis=0); jetzt = rs / rs.shift(20) - 1; steigt = jetzt > 0
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98; rak = m if rak is None else (rak | m)
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    vorne_f = hai | tempo | rak | (R >= 70)
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    L = []
    for tk in sorted(rv.index)[teil::4]:
        try:
            p = f'{H}/kurse/{tk}.csv'
            if not os.path.exists(p):
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 400:
                continue
            idx = df.index; n = len(df)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            atr20 = pd.Series(tr).ewm(alpha=1 / 20, adjust=False, min_periods=20).mean().to_numpy()
            cs = pd.Series(c)
            m50 = cs.rolling(50).mean().to_numpy()
            with np.errstate(invalid='ignore', divide='ignore'):
                ueber50 = c > m50
                zeichen = {}
                ab_ = {}
                for g_ in (150, 200, 350):
                    m_ = cs.rolling(g_).mean().to_numpy()
                    ab_[g_] = (c - m_) / atr20
                    for k_ in (5, 7, 10):
                        zeichen[f'{g_}er + {k_} ATR'] = ab_[g_] >= k_
                zeichen['350er + 10 ATR · A: auch 200er + 10 ATR'] = (ab_[350] >= 10) & (ab_[200] >= 10)
                zeichen['350er + 10 ATR · B: nur 350er (dynamisch)'] = (ab_[350] >= 10) & (ab_[200] < 10)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); top = rg >= 90
            i_ = np.arange(n)
            gueltig = (i_ >= 360) & (i_ + 71 < n) & (atr > 0) & ok & ueber50 & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            unter = ~ueber50                                  # erster Tag unter der 50er ab k
            nxt = np.full(n + 1, n);
            for k in range(n - 1, -1, -1):
                nxt[k] = k if unter[k] else nxt[k + 1]
            schluss = {'Vergleich: beliebiger Tag über der 50er': i_ % 5 == 0}
            schluss.update(zeichen)
            gruppe = np.where(kraft & gel & top, 'K', 'R')
            for name, e in schluss.items():
                sel = np.where(e & gueltig)[0]
                if not len(sel):
                    continue
                ein = c[sel]
                bis = nxt[sel + 1] - sel
                tief20 = (ein - fenster(c[1:], 20)[sel].min(1)) / atr[sel]
                r20 = r_werte(o, l, c, sel, ein, ein - 3 * atr[sel], 20)
                r70 = r_werte(o, l, c, sel, ein, ein - 3 * atr[sel], 70)
                L.append(pd.DataFrame({'tk': tk, 'tag': idx[sel], 'gruppe': gruppe[sel], 'name': name, 'bis50': bis,
                                       'tief20': tief20, 'r20': r20, 'r70': r70}))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.concat(L).to_pickle(f'{H}/ein20_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(x) for x in glob.glob(H + '/ein20_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag'])
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    d['rk20'], d['rk70'] = d.r20.clip(upper=10), d.r70.clip(upper=10)
    aus = ['Lange Linie der Überdehnung · Kauf am Schluss, Stopp 3 ATR, Ø R gekappt bei 10 R; hinten = Abschnitte, in denen '
           'Ø R 70 T UNTER dem Vergleich liegt (Warnzeichen trägt bei ≥ 3 von 4)']
    V_ = 'Vergleich: beliebiger Tag über der 50er'
    for sicht, dd in {'alle Titel': d, 'Kraft · Gelände steigt · Rang ≥ 90': d[d.gruppe == 'K']}.items():
        g = dd.groupby('name')
        basis = len(dd[dd.name == V_]) * 5
        t = pd.DataFrame({'n': g.size(), 'Titel': g.tk.nunique(), 'Tage %': (g.size() / basis * 100).round(1),
                          '50er binnen 20 T %': g.bis50.apply(lambda s: (s <= 20).mean() * 100).round(0),
                          '50er binnen 60 T %': g.bis50.apply(lambda s: (s <= 60).mean() * 100).round(0),
                          'tiefster Schluss 20 T (Median ATR)': g.tief20.median().round(1),
                          'Ø R 20 T': g.rk20.mean().round(2), 'Ø R 70 T': g.rk70.mean().round(2)})
        je = dd.groupby(['name', 'ab'], observed=True).rk70.mean().unstack()
        t['R 70 T je Abschnitt'] = [' / '.join(f'{x:+.2f}' for x in je.loc[i]) for i in t.index]
        t['hinten'] = [int(sum(je.loc[i, a] < je.loc[V_, a] for a in je.columns)) for i in t.index]
        aus.append(f'--- {sicht} (Abschnitte 17-19 / 20-21 / 22-23 / 24-26) ---\n' + t.sort_values('Ø R 70 T').to_string())
    open(H + '/einstieg20_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
