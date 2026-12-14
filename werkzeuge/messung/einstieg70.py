"""Vor dem Einbau des neuen E3 (einstieg70.py, 14.12.2026, Micky: „Als neuen E3 aufnehmen“ – „Erwachen aus dem
Mittelfeld“: RS-Rang 50–69, Lücke ≥ 10 %, Volumen ≥ 3×, Gelände steigt; Schwellen unverändert, nichts schöngerechnet).
Zwei offene Fragen für die Regel in der App:
  1. Dürfen ruhige Titel mitzählen? (einstieg69 schloss sie aus: 63 T ±15 % und Spanne ≤ 1,40 oder 126 T ±20 % und ≤ 1,60)
  2. Wie verteilt es sich auf die Truppe? (Kraft wie einstieg51: vorn [Hai, Tempo, Rakete, Rang ≥ 70] mit ≥ 1 Geld-Feld
     Führend/Erstarkend, oder nicht vorn, RS steigt und beide Felder) – die App zeigt Rang < 70 mit Kraft als 🟡, sonst ⚪.
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Kauf am Schluss des Lückentags, Stopp 3 ATR, Kronleuchter 8 ATR (gekappt 20).
Vergleich: beliebiger Tag Rang 50–69 (jeder 10.), Gelände steigt.
Aufruf: python3 einstieg70.py <teil 0–3> ; python3 einstieg70.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr
import einstieg38 as e38

FE = ('Führend', 'Erstarkend')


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
    L = []
    for tk in sorted(rv.index)[teil::4]:
        try:
            p = f'{H}/kurse/{tk}.csv'
            if not os.path.exists(p) or tk not in R:
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 400:
                continue
            idx = df.index; n = len(df); i_ = np.arange(n)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
            S = pd.Series

            def ruhig(t, chg, spanne):
                c0, cp = S(c).shift(1), S(c).shift(1 + t)
                hi, lo = S(h).shift(1).rolling(t).max(), S(l).shift(1).rolling(t).min()
                return ((c0 / cp - 1).abs() <= chg) & (hi / lo <= spanne)
            ru = (ruhig(63, 0.15, 1.40) | ruhig(126, 0.20, 1.60)).to_numpy(bool)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et in F_sek and br in F_bra:
                fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
                ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                    & jetzt[tk].reindex(idx).notna().to_numpy()
                vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
                vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
                kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            else:
                kraft = np.zeros(n, bool)
            rg = R[tk].reindex(idx).to_numpy()
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            with np.errstate(invalid='ignore'):
                mitte = (rg >= 50) & (rg < 70)
                ep = (o >= 1.10 * pc) & (v50 > 0) & (v >= 3 * v50)
            gueltig = (i_ >= 260) & (i_ + 2 < n) & (atr > 0) & ~((idx >= '2020-02-15') & (idx <= '2020-05-31')) & gel & mitte
            for s in np.nonzero(ep & gueltig)[0]:
                L.append((tk, idx[s], 'Lücke', bool(ru[s]), bool(kraft[s]), float(e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s]))))
            for s in np.nonzero((i_ % 10 == 0) & gueltig)[0]:
                L.append((tk, idx[s], 'beliebig', bool(ru[s]), bool(kraft[s]), float(e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s]))))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'ruhig', 'kraft', 'r']).to_pickle(f'{H}/ein70_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein70_teil[0-3].pkl'))
    d = d.replace([np.inf, -np.inf], np.nan).dropna(subset=['r'])
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=20); d['ab'] = e38.abschnitt(d.tag)
    AB = ['17-19', '20-21', '22-23', '24-26']
    L, B = d[d.art == 'Lücke'], d[d.art == 'beliebig']
    gruppen = [('Lücke, alle', L), ('Lücke, ohne ruhige (einstieg69)', L[~L.ruhig]), ('Lücke, nur ruhige', L[L.ruhig]),
               ('Lücke, Kraft (🟡 in der App)', L[L.kraft]), ('Lücke, ohne Kraft (⚪ in der App)', L[~L.kraft]),
               ('Lücke, Kraft, ohne ruhige', L[L.kraft & ~L.ruhig]),
               ('beliebiger Tag, alle', B), ('beliebiger Tag, Kraft', B[B.kraft]), ('beliebiger Tag, ohne Kraft', B[~B.kraft])]
    rows = []
    for name, g in gruppen:
        je = g.groupby('ab', observed=True).rk.mean()
        rows.append((name, len(g), round(g.rk.mean(), 2), round(g.r.median(), 2), round((g.r > 0).mean() * 100),
                     round((g.r >= 5).mean() * 100, 1), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in AB),
                     int((g.tag.dt.year >= 2024).sum())))
    t = pd.DataFrame(rows, columns=['Gruppe (Rang 50–69, Gelände steigt)', 'n', 'Ø R', 'Median', 'Gewinn %', '≥5R %',
                                    '17-19 / 20-21 / 22-23 / 24-26', 'n 24–26'])
    open(H + '/einstieg70_ergebnis.txt', 'w').write(__doc__.split('Aufruf')[0].strip() + '\n\n' + t.to_string(index=False) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
