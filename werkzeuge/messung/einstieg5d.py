"""Prüfung auf Ausreißer zu einstieg5.py: je Einstieg die Einzelfälle (Titel, Tag, R) für 70 Tage im steigenden Gelände.
Der beste Einstiegspunkt (01.12.2026, Micky: „finde den besten punkt zum einstieg … finde den edge“). Nach
einstieg4.py (Enge, EP, RSI 2 tragen nur im steigenden Gelände) jetzt der PUNKT: Stopp an der Struktur und Kaufstopp.
Fair verglichen – jede Stopp-Regel gegen den beliebigen Tag mit DERSELBEN Stopp-Regel:
 Stopp A = 3 ATR unter dem Einstieg · Stopp B = Tief der letzten 5 Tage (Struktur; mindestens ½ ATR Abstand).
 Einstieg am Schluss, oder Kaufstopp über dem 5-Tage-Hoch des Vortags (Einstieg = max(Eröffnung, Hoch);
 Vergleich: jeder Ausbruch über das 5-Tage-Hoch, Stopp = 5-Tage-Tief des Vortags).
 Ausstieg am Stopp (oder schlechterer Eröffnung) oder am Schluss nach 20 / 70 Tagen. R = Ergebnis ÷ Stoppabstand.
Truppe Kraft (Klasse 1–2), getrennt nach Gelände (steigt = S&P über der steigenden 200er). Edge = vor der
Vergleichsgruppe in ≥ 3 von 4 Abschnitten. Kandidaten: Enge (ATR 5 ÷ ATR 50 < 0,6 / < 0,5), Enge + 🚀 / ⚡ / Rang ≥ 90 /
höchstens 10 % unter dem Hoch, RSI 2 < 10 über der 200er (+ 🚀/⚡), EP-Gap ≥ 10 % mit 3× Volumen; Kaufstopp über der Enge.
Aufruf: python3 einstieg5.py <teil 0–3> → ein5_teil<n>.pkl ; python3 einstieg5.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

FE = ('Führend', 'Erstarkend')
AB = ('2017-19', '2020-21', '2022-23', '2024-26')


def abschnitt(j):
    return AB[0] if j < 2020 else AB[1] if j < 2022 else AB[2] if j < 2024 else AB[3]


def r_werte(o, l, c, sel, ein, st, N):
    """R je Einstieg: Kauf zu ein am Tag sel, Stopp st ab dem Folgetag, Ausstieg spätestens am Schluss sel+N."""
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
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
    S = {}

    L = []

    def add(g, r):
        pass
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
            a5, a50 = pd.Series(tr).rolling(5).mean().to_numpy(), pd.Series(tr).rolling(50).mean().to_numpy()
            cs = pd.Series(c)
            s50, s200 = cs.rolling(50).mean().to_numpy(), cs.rolling(200).mean().to_numpy()
            v50 = pd.Series(v).shift(1).rolling(50).mean().to_numpy()
            d_ = cs.diff(); up = d_.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
            rsi2 = (100 - 100 / (1 + up / dn.replace(0, np.nan))).to_numpy()
            hi5, lo5 = pd.Series(h).rolling(5).max().to_numpy(), pd.Series(l).rolling(5).min().to_numpy()
            h252 = pd.Series(h).rolling(252).max().to_numpy()
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            ra = rak[tk].reindex(idx).fillna(False).to_numpy(bool); te = tempo[tk].reindex(idx).fillna(False).to_numpy(bool)
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            gueltig = (i_ >= 252) & (i_ + 71 < n) & (atr > 0) & kraft & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            enge, enge5 = (a5 < 0.6 * a50) & (c > s50), (a5 < 0.5 * a50) & (c > s50)
            rsi = (rsi2 < 10) & (c > s200)
            schluss = {'Zufall': i_ % 5 == 0, 'Enge < 0,6': enge, 'Enge < 0,5': enge5,
                       'Enge + 🚀': enge & ra, 'Enge + ⚡': enge & te, 'Enge + Rang ≥ 90': enge & (rg >= 90),
                       'Enge ≤ 10 % unter dem Hoch': enge & (c >= 0.9 * h252),
                       'RSI 2 < 10': rsi, 'RSI 2 < 10 + 🚀 oder ⚡': rsi & (ra | te),
                       'EP-Gap ≥ 10 % mit 3× Volumen': (o >= pc * 1.10) & (v >= 3 * v50)}
            # Kaufstopp über dem 5-Tage-Hoch des Vortags
            hi5v, lo5v = np.r_[np.nan, hi5[:-1]], np.r_[np.nan, lo5[:-1]]
            enge_v = np.r_[False, enge[:-1]]
            bruch = h > hi5v
            stopkauf = {'Ausbruch 5-Tage-Hoch (jeder)': bruch, 'Ausbruch aus der Enge': bruch & enge_v}
            ab_j = idx.year.to_numpy()
            for N in (20, 70):
                for name, e in schluss.items():
                    sel = np.where(e & gueltig)[0]
                    if not len(sel):
                        continue
                    ein = c[sel]
                    for sn, st in (('3 ATR', ein - 3 * atr[sel]), ('5-Tage-Tief', np.minimum(lo5[sel], ein - 0.5 * atr[sel]))):
                        for j, r in zip(sel, r_werte(o, l, c, sel, ein, st, N)):
                            g = 'steigt' if gel[j] else 'sonst'
                            if N == 70 and g == 'steigt':
                                L.append((tk, idx[j], 'Schluss', sn, name, float(r)))
                            add(f'Schluss | {sn} | {N} T | {name} | {g}', r); add(f'Schluss | {sn} | {N} T | {name} | {g} | {abschnitt(ab_j[j])}', r)
                for name, e in stopkauf.items():
                    sel = np.where(e & gueltig & (i_ >= 1))[0]
                    if not len(sel):
                        continue
                    ein = np.maximum(o[sel], hi5v[sel]); st = np.minimum(lo5v[sel], ein - 0.5 * atr[sel])
                    for j, r in zip(sel, r_werte(o, l, c, sel, ein, st, N)):
                        g = 'steigt' if gel[j] else 'sonst'
                        if N == 70 and g == 'steigt':
                            L.append((tk, idx[j], 'Kaufstopp', '5-Tage-Tief', name, float(r)))
                        add(f'Kaufstopp | 5-Tage-Tief | {N} T | {name} | {g}', r); add(f'Kaufstopp | 5-Tage-Tief | {N} T | {name} | {g} | {abschnitt(ab_j[j])}', r)
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'stopp', 'name', 'r']).to_pickle(f'{H}/ein5d_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein5d_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag'])
    z = []
    for (art, st, nm), g in d.groupby(['art', 'stopp', 'name']):
        r = g['r']
        z.append(f'{art:9s} | {st:11s} | {nm:30s} n={len(r):7d} Titel={g.tk.nunique():5d}  Ø {r.mean():+.2f}  Median {r.median():+.2f}  '
                 f'gekappt 10R {r.clip(upper=10).mean():+.2f}  ohne beste 1 % {r[r < r.quantile(0.99)].mean():+.2f}  Treffer {(r > 0).mean()*100:3.0f} %')
        if nm in ('Enge + 🚀', 'Enge + Rang ≥ 90') and st == '3 ATR':
            top = g.nlargest(8, 'r')
            z += ['      ' + f'{t.tk:6s} {t.tag:%d.%m.%Y} {t.r:+.1f} R' for t in top.itertuples()]
    open(H + '/einstieg5_ausreisser.txt', 'w').write('\n'.join(z) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
