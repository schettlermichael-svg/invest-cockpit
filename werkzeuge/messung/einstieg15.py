"""Faiths ATR Channel Breakout (03.12.2026, Micky: „was ist eigentlich mit dem setup, in einen starken trend einfach
einzusteigen? … in dem buch über das turtle trading gab es dazu eine passage … die trendstärke wurde auch in atr
gemessen“). Curtis Faith, Way of the Turtle (2007): long, wenn der Schluss über 350-Tage-Linie + 7 × ATR (20 Tage)
liegt; raus, wenn der Kurs wieder unter die 350er fällt; kein Stopp.

Gemessen wie einstieg12.py (10 Jahre, Kauf am Schluss, Gewinne bei 10 R gekappt, Edge = vor „Zufall + Rang ≥ 90“ in
≥ 3 von 4 Abschnitten), dazu:
 A · Stopp 3 ATR (ATR 14), Ausstieg am Stopp oder nach 20 / 70 / 150 Tagen (unser Maßstab).
 B · Faiths eigener Ausstieg: erster Schluss unter der 350er (kein Stopp) → Rendite in %, Haltedauer; Vergleich
     „Zufall über der 350er (+ Rang ≥ 90)“ mit demselben Ausstieg. Noch laufende Trades am letzten Schluss bewertet.
Kandidaten: Kanal-Tag (erster Schluss über 350er + 7 ATR20, Vortag darunter) · im Kanal (jeder 5. Tag, Schluss über
der Linie) · Stärke-Stufen: Abstand des Schlusses zur 350er in ATR20 (0–3, 3–5, 5–7, 7–10, ≥ 10; jeder 5. Tag).
ATR 20 nach Wilder (wie Faith). Aufruf: python3 einstieg15.py <teil 0–3> → ein15_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

FE = ('Führend', 'Erstarkend')
KANAL_ATR, KANAL_LINIE, KANAL_N = 7.0, 350, 20      # Faith: 350er + 7 × ATR 20
STUFEN = (0, 3, 5, 7, 10, 1e9)                      # Abstand zur 350er in ATR 20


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
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
    L, B = [], []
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
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            atr20 = pd.Series(tr).ewm(alpha=1 / KANAL_N, adjust=False, min_periods=KANAL_N).mean().to_numpy()
            m350 = pd.Series(c).rolling(KANAL_LINIE).mean().to_numpy()
            band = m350 + KANAL_ATR * atr20
            with np.errstate(invalid='ignore'):
                im = c > band; kanal_tag = im & ~np.r_[True, im[:-1]]
                abst = (c - m350) / atr20; ueber = c > m350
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
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n); z5 = i_ % 5 == 0; top = rg >= 90
            gueltig = (i_ >= 360) & (i_ + 151 < n) & (atr > 0) & ok & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            schluss = {'Zufall': z5, 'Zufall + Rang ≥ 90': z5 & top, 'Zufall über der 350er': z5 & ueber,
                       'Zufall über der 350er + Rang': z5 & ueber & top,
                       'Kanal-Tag (Faith)': kanal_tag, 'Kanal-Tag + Rang': kanal_tag & top,
                       'im Kanal (jeder 5. Tag)': im & z5, 'im Kanal + Rang': im & z5 & top}
            for a_, b_ in zip(STUFEN[:-1], STUFEN[1:]):
                with np.errstate(invalid='ignore'):
                    s_ = (abst >= a_) & (abst < b_) & z5
                nm = f'{a_}–{b_} ATR über 350er' if b_ < 1e8 else f'≥ {a_} ATR über 350er'
                schluss[nm] = s_; schluss[nm + ' + Rang'] = s_ & top
            unter = ~ueber                                 # Faith-Ausstieg: erster Schluss unter der 350er
            nxt = np.full(n + 1, n - 1)                    # nxt[k] = erster Tag ≥ k unter der 350er
            for k in range(n - 1, -1, -1):
                nxt[k] = k if unter[k] else nxt[k + 1]
            for name, e in schluss.items():
                sel = np.where(e & gueltig)[0]
                if not len(sel):
                    continue
                ein = c[sel]
                for N in (20, 70, 150):
                    for j, r in zip(sel, r_werte(o, l, c, sel, ein, ein - 3 * atr[sel], N)):
                        L.append((tk, idx[j], N, ('Kraft' if kraft[j] else 'Rest') + ' · ' + ('steigt' if gel[j] else 'sonst'),
                                  name, float(r)))
                for j in sel:                              # B: Faiths Ausstieg
                    x = nxt[j + 1]
                    B.append((tk, idx[j], ('Kraft' if kraft[j] else 'Rest') + ' · ' + ('steigt' if gel[j] else 'sonst'),
                              name, float(c[x] / c[j] - 1) * 100, int(x - j), bool(not unter[x])))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'stopp', 'name', 'r']).to_pickle(f'{H}/ein15_teil{teil}.pkl')
    pd.DataFrame(B, columns=['tk', 'tag', 'stopp', 'name', 'pct', 'tage', 'offen']).to_pickle(f'{H}/ein15b_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein15_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=10)
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    sichten = {'alle Titel, jedes Gelände': d, 'alle Titel, steigendes Gelände': d[d.stopp.str.endswith('steigt')],
               'Kraft, steigendes Gelände': d[d.stopp == 'Kraft · steigt']}
    aus = ['A · Stopp 3 ATR, Ø R (Gewinne bei 10 R gekappt); vorn = Abschnitte vor „Zufall + Rang ≥ 90“']
    for sicht, dd in sichten.items():
        for N, g in dd.groupby('art'):
            t = g.groupby(['name', 'ab'], observed=True).rk.mean().unstack().round(2)
            t['n'] = g.groupby('name').size(); t['Titel'] = g.groupby('name').tk.nunique()
            t['Ø R'] = g.groupby('name').rk.mean().round(2)
            t['Treffer %'] = g.groupby('name').r.apply(lambda r: (r > 0).mean() * 100).round(0)
            z = t.loc['Zufall + Rang ≥ 90']
            t['vorn'] = [sum(t.loc[i, a] > z[a] for a in ['17-19', '20-21', '22-23', '24-26'] if a in t) for i in t.index]
            aus.append(f'--- {sicht} · {N} Tage ---\n' + t.sort_values('Ø R', ascending=False).to_string())
    b = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein15b_teil[0-3].pkl'))
    b['tag'] = pd.to_datetime(b['tag'])
    b['ab'] = pd.cut(b.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    aus.append('B · Faiths Ausstieg (erster Schluss unter der 350er, kein Stopp): Rendite % je Trade')
    for sicht, bb in {'alle Titel, jedes Gelände': b, 'alle Titel, steigendes Gelände': b[b.stopp.str.endswith('steigt')],
                      'Kraft, steigendes Gelände': b[b.stopp == 'Kraft · steigt']}.items():
        t = bb.groupby(['name', 'ab'], observed=True).pct.median().unstack().round(1)
        t['n'] = bb.groupby('name').size(); t['Ø %'] = bb.groupby('name').pct.mean().round(1)
        t['Median %'] = bb.groupby('name').pct.median().round(1)
        t['Ø % je 100 T'] = (bb.groupby('name').pct.sum() / bb.groupby('name').tage.sum() * 100).round(2)
        t['Treffer %'] = bb.groupby('name').pct.apply(lambda r: (r > 0).mean() * 100).round(0)
        t['Ø Tage'] = bb.groupby('name').tage.mean().round(0); t['offen %'] = (bb.groupby('name').offen.mean() * 100).round(0)
        aus.append(f'--- {sicht} (Spalten der Abschnitte = Median %) ---\n' + t.sort_values('Ø % je 100 T', ascending=False).to_string())
    open(H + '/einstieg15_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
