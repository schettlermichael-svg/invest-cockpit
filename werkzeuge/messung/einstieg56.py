"""Bärenmarkt-Wächter + Frühzeichen (einstieg56.py, 08.12.2026, Micky: „dann lass uns einen indikator finden. es muss eine
möglichkeit geben“). Lehre aus einstieg51–55: die häufigen Frühzeichen schalten in echten Wenden früh ein, scheitern
aber an den Erholungen im Bärenmarkt 2022. Neuer Ansatz – nicht die Erholung erkennen, sondern das Umfeld: Bärenmärkte
kommen aus zwei Quellen (Lehrbuch): Geld wird teurer (Zinsen steigen im Trend, 2022) oder Kredit und Konjunktur brechen
(2008). Ein Wächter schaut nur darauf; ist er ruhig, darf ein Frühzeichen vor dem Gelände zählen.
Wächter (Schluss des Tages, nur Bekanntes; Daten der App daten/markt, Kopie bis 03.11.2026):
 Z Zinsdruck: IEF (7–10-jährige Staatsanleihen) unter seiner 200er, die tiefer steht als vor 20 Tagen
 K Kreditdruck: HYG/IEF unter seiner 200er, die tiefer steht als vor 20 Tagen
 A Arbeitsmarkt: Erstanträge (FRED ICSA, eine Woche später bekannt) im 4-Wochen-Schnitt ≥ 20 % über ihrem Tief der 52 Wochen
 I Inflation: 5-jährige Breakeven-Inflation (FRED T5YIE) über 2,5 % und höher als vor 60 Tagen
Fassungen: Z · K · A · Z oder K · Z oder K oder A · Z oder K oder A oder I.
Frühzeichen (aus einstieg52 und 53): Breite der App (515 Werte) ≥ 50 % und steigend · Revier gleich gewichtet/SPY · XLY/XLP ·
Lowry 90-%-Tage · Deemer · 🦈-Anteil · MACD · gelockerter Schub 42 → 60 % · Zweig-Schub (zum Vergleich).
Fälle wie einstieg51 (E1–E7 Kraft · Rang ≥ 70, Kronleuchter). Je Paar: Vorlauf (Frühzeichen an, Wächter ruhig, Gelände
steigt noch nicht) – n, Ø R, je Abschnitt, Anteil 2022; dazu ohne Wächter zum Vergleich. Und Index-Ebene 20 Jahre: in
welchen Phasen ohne Gelände war der Wächter laut (2008? 2022?).
Aufruf: python3 einstieg56.py"""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg53 as e53
M = e53.M


def fall200(s):
    m = s.rolling(200).mean()
    return (s < m) & (m < m.shift(20))


def waechter(idx):
    ief, hyg = e53.lese('IEF'), e53.lese('HYG')
    Z = fall200(ief)
    K = fall200((hyg / ief).dropna())
    ic = pd.read_csv(M + '/fred_ICSA.csv', index_col=0, parse_dates=True)['ICSA']
    ic4 = ic.rolling(4).mean(); A = (ic4 >= 1.2 * ic4.rolling(52).min())
    A.index = A.index + pd.Timedelta(days=7)                     # eine Woche später bekannt
    be = pd.read_csv(M + '/fred_T5YIE.csv', index_col=0, parse_dates=True)['T5YIE']
    I = (be > 2.5) & (be > be.shift(60))

    def an(s):
        return s.reindex(idx.union(s.index)).ffill().reindex(idx).fillna(False).astype(bool)
    Z, K, A, I = an(Z), an(K), an(A), an(I)
    return {'Z Zinsdruck': Z, 'K Kreditdruck': K, 'A Arbeitsmarkt': A, 'Z oder K': Z | K, 'Z oder K oder A': Z | K | A,
            'Z, K, A oder I': Z | K | A | I}


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
    gel, F52, _, sp = e52.zustaende()
    _, _, F53 = e53.zustaende()
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    G = D[D.sig & (D.rang >= 70) & ~D.gel]
    idx = sp.index
    C, V, spy = e52.kr.matrizen()
    T = [c for c in C.columns if c not in e52.ETF]; Ct = C[T]; Ct = Ct[Ct.notna().sum(axis=1) > 0.5 * Ct.notna().sum(axis=1).max()]
    r = Ct.pct_change(fill_method=None); a_ = (r > 0).sum(axis=1); b_ = (r < 0).sum(axis=1)
    ema = (a_ / (a_ + b_).replace(0, np.nan)).ewm(span=10, adjust=False).mean()
    lock = ((ema > 0.60) & (ema.rolling(10).min() < 0.42)).astype(int).rolling(60, min_periods=1).max().astype(bool)
    X = {'Breite 515 ≥ 50 % und steigend': F53['Breite ≥ 50 % und steigend (20 T)'],
         'Revier gleich gewichtet/SPY': F52['Revier gleich gewichtet/SPY über steig. 50er'],
         'XLY/XLP': F52['XLY/XLP über steigender 50er'], 'Lowry 90-%-Tage': F52['Lowry 90-%-Tage'],
         'Deemer': F52['Deemer Breakaway Momentum'], '🦈-Anteil': F52['🦈-Anteil steigt bei schwachem Markt'],
         'MACD dreht': F52['MACD des SPY dreht unter null'], 'gelockerter Schub 42 → 60 %': lock,
         'Zweig-Schub (Vergleich)': F52['Zweig-Schub']}
    X = {k: v.reindex(idx).fillna(False).astype(bool) for k, v in X.items()}
    W = waechter(idx)
    aus = [__doc__.split('\n')[0], '',
           f'E1–E7 Kraft · Rang ≥ 70 bei NICHT steigendem Gelände: n {len(G)}, Ø {G.kk.mean():+.2f} R', '']
    ws = pd.DataFrame({k: v.reindex(G.tag).fillna(False).to_numpy() for k, v in W.items()})
    aus.append('Wächter laut an den Einstiegstagen ohne Gelände: ' + ' · '.join(
        f'{k} {ws[k].mean():.0%} (2022: {ws[k][(G.tag.dt.year == 2022).to_numpy()].mean():.0%}, sonst '
        f'{ws[k][(G.tag.dt.year != 2022).to_numpy()].mean():.0%})' for k in W))
    zz = []
    for xn, x in X.items():
        xa = x.reindex(G.tag).fillna(False).to_numpy(bool)
        for wn, w in [('ohne Wächter', None)] + list(W.items()):
            ruhig = np.ones(len(G), bool) if w is None else ~w.reindex(G.tag).fillna(False).to_numpy(bool)
            v = G[xa & ruhig]
            if len(v) < 30:
                zz.append((xn, wn, len(v), np.nan, '', '')); continue
            je = v.groupby('abschn', observed=True).kk.mean()
            zz.append((xn, wn, len(v), round(v.kk.mean(), 2), ' / '.join(f'{a}: {b:+.2f}' for a, b in je.items() if b == b),
                       f'{(v.tag.dt.year == 2022).mean():.0%}'))
    pd.set_option('display.width', 250)
    aus += ['', '--- Vorlauf: Frühzeichen an, Wächter ruhig, Gelände steigt noch nicht (E1–E7 Kraft · Rang ≥ 70) ---',
            pd.DataFrame(zz, columns=['Frühzeichen', 'Wächter', 'n', 'Ø R', 'je Abschnitt', 'Anteil 2022']).to_string(index=False)]
    # Index-Ebene: Wächter in den Phasen ohne Gelände (20 Jahre)
    spx = e53.lese('_GSPC'); m = spx.rolling(200).mean(); g2 = ((spx > m) & (m > m.shift(20))).fillna(False)
    W2 = waechter(spx.index)
    g = g2.astype(int).to_numpy(); ph, i = [], 0
    while i < len(g):
        if not g[i] and spx.index[i] >= pd.Timestamp('2007-06-01'):
            j = i
            while j < len(g) and not g[j]:
                j += 1
            if j - i >= 20:
                ph.append((spx.index[i], spx.index[min(j, len(g) - 1)], i, j))
            i = j
        else:
            i += 1
    zz = []
    for wn, w in W2.items():
        zz.append((wn,) + tuple(f'{w.iloc[a:b].mean():.0%}' for _, _, a, b in ph))
    aus += ['', '--- Index-Ebene: Anteil der Tage mit lautem Wächter je Phase ohne Gelände (Bärenmärkte: 12.07–08.09, 04.22–04.23) ---',
            pd.DataFrame(zz, columns=['Wächter'] + [f'{a:%m.%y}' for a, *_ in ph]).to_string(index=False)]
    open('einstieg56_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    main()
