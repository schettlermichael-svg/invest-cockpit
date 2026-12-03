"""Woran erkennt man eine Überdehnung? (03.12.2026, Micky: „woran man eine überdehnung erkennt. kann man anzeichen der
überdehnung messen und so herausfinden, bei welchen zeichen man von einer überdehnung ausgehen und mit einem
anschließenden rücksetzer sprechen kann.“)

Anzeichen vorab festgelegt (Quelle in Klammern), je am Tagesschluss, Kurs über der 50er:
 350er + 10 ATR (einstieg15) · 50er + 5 / 7 ATR (Abstand zur 50er in ATR 14) · ≥ 25 % über der 50er (O'Neil:
 „extended“) · ≥ 70 % über der 200er (O'Neil, Verkaufsregel) · RSI 14 ≥ 80 (Wilder) · Steiganstieg ≥ 25 % in 15 Tagen
 (O'Neil, Climax Run) · Climax-Tag: größte Tagesspanne ≥ 2 ATR, Schluss im oberen Drittel, Volumen ≥ 2× (O'Neil) ·
 Erschöpfungslücke: Lücke ≥ 3 % bei ≥ 5 ATR über der 50er (O'Neil) · 8 von 10 Tagen grün (O'Neil) · Kurs über dem
 oberen Bollinger-Band 20/2 (Bollinger) · neues 20-Tage-Hoch mit Volumen unter dem Schnitt (Divergenz, Wyckoff).
Folgen je Anzeichen: Schluss unter der 50er binnen 20 / 60 Tagen · tiefster Schluss binnen 20 Tagen in ATR unter dem
Einstieg (Median) · Kauf am Schluss, Stopp 3 ATR, Ø R 20 / 70 Tage (Gewinne bei 10 R gekappt).
Vergleich: beliebiger Tag über der 50er (jeder 5. Tag). Ein Warnzeichen trägt, wenn Ø R in ≥ 3 von 4 Abschnitten
UNTER dem Vergleich liegt („hinten“) und der Rückweg an die 50er häufiger ist.
Sichten: alle Titel · Kraft · Gelände steigt · Rang ≥ 90 (am Tag des Anzeichens).
Aufruf: python3 einstieg19.py <teil 0–3> → ein19_teil<n>.pkl ; … auswerten"""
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
            m50, m200, m350 = (cs.rolling(k).mean().to_numpy() for k in (50, 200, 350))
            sd20, m20 = cs.rolling(20).std().to_numpy(), cs.rolling(20).mean().to_numpy()
            v50 = pd.Series(v).shift(1).rolling(50).mean().to_numpy()
            d_ = cs.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
            rsi = (100 - 100 / (1 + up / dn.replace(0, np.nan))).to_numpy()
            gruen10 = pd.Series((c > pc).astype(float)).rolling(10).sum().to_numpy()
            h20 = pd.Series(c).rolling(20).max().shift(1).to_numpy()
            with np.errstate(invalid='ignore', divide='ignore'):
                ueber50 = c > m50
                a50 = (c - m50) / atr
                zeichen = {
                    '350er + 10 ATR': (c - m350) / atr20 >= 10,
                    '50er + 5 ATR': a50 >= 5, '50er + 7 ATR': a50 >= 7,
                    '≥ 25 % über der 50er': c >= 1.25 * m50, '≥ 70 % über der 200er': c >= 1.70 * m200,
                    'RSI 14 ≥ 80': rsi >= 80,
                    '+25 % in 15 Tagen': c >= 1.25 * np.r_[np.full(15, np.nan), c[:-15]],
                    'Climax-Tag (Spanne ≥ 2 ATR, oben, Volumen ≥ 2×)': ((h - l) >= 2 * atr) & ((c - l) >= 2 / 3 * (h - l)) & (v >= 2 * v50) & (c > pc),
                    'Erschöpfungslücke (≥ 3 % bei 50er + 5 ATR)': (o >= 1.03 * pc) & (a50 >= 5),
                    '8 von 10 Tagen grün': gruen10 >= 8,
                    'über dem oberen Bollinger-Band': c > m20 + 2 * sd20,
                    '20-Tage-Hoch mit leisem Volumen': (c > h20) & (v < v50),
                }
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
    pd.concat(L).to_pickle(f'{H}/ein19_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(x) for x in glob.glob(H + '/ein19_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag'])
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    d['rk20'], d['rk70'] = d.r20.clip(upper=10), d.r70.clip(upper=10)
    aus = ['Anzeichen der Überdehnung · Kauf am Schluss, Stopp 3 ATR, Ø R gekappt bei 10 R; hinten = Abschnitte, in denen '
           'Ø R 70 T UNTER dem Vergleich liegt (Warnzeichen trägt bei ≥ 3 von 4)']
    V_ = 'Vergleich: beliebiger Tag über der 50er'
    for sicht, dd in {'alle Titel': d, 'Kraft · Gelände steigt · Rang ≥ 90': d[d.gruppe == 'K']}.items():
        g = dd.groupby('name')
        t = pd.DataFrame({'n': g.size(), 'Titel': g.tk.nunique(),
                          '50er binnen 20 T %': g.bis50.apply(lambda s: (s <= 20).mean() * 100).round(0),
                          '50er binnen 60 T %': g.bis50.apply(lambda s: (s <= 60).mean() * 100).round(0),
                          'tiefster Schluss 20 T (Median ATR)': g.tief20.median().round(1),
                          'Ø R 20 T': g.rk20.mean().round(2), 'Ø R 70 T': g.rk70.mean().round(2)})
        je = dd.groupby(['name', 'ab'], observed=True).rk70.mean().unstack()
        t['R 70 T je Abschnitt'] = [' / '.join(f'{x:+.2f}' for x in je.loc[i]) for i in t.index]
        t['hinten'] = [int(sum(je.loc[i, a] < je.loc[V_, a] for a in je.columns)) for i in t.index]
        aus.append(f'--- {sicht} (Abschnitte 17-19 / 20-21 / 22-23 / 24-26) ---\n' + t.sort_values('Ø R 70 T').to_string())
    open(H + '/einstieg19_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
