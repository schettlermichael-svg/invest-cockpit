"""Weitere Einstiege mit großem Edge gesucht (02.12.2026, Micky: „findest du noch einen anderen einstiegspunkt mit
gewaltigem edge?“). Kandidaten vorab festgelegt (Quelle in Klammern), alle mit Rang ≥ 90 beim Einstieg:
 erste Enge nach Kreuzung 100/350 (Kombination) · Zahlen-Reaktion ≥ +3 % mit 1,5× Volumen (O'Neil, PEAD) · EP-Gap ≥ 10 %
 mit 3× Volumen (Kullamägi) · erstes 52W-Schlusshoch nach Base ≥ 120 Tage (O'Neil/George-Hwang) · Stärke in der
 Schwäche: S&P ≤ −1,5 %, Titel ≥ +1 % (Micky) · 🩸 VIX-Rang ≥ 80 (Marks/Rothschild) · Gelände dreht auf „steigt“
 (O'Neil, Follow-Through). Vergleich: beliebiger Tag + Rang ≥ 90. Sonst wie einstieg7b.py.
Gegenprobe mit Vergleich „beliebiger Tag + Rang ≥ 90“ (02.12.2026).
Kreuzung 100/350 (01.12.2026, Micky: „einstieg, wenn sich der 100 tage durchschnitt mit dem langsameren 350 tage
durchschnitt kreuzt“): Tag, an dem die 100-Tage-Linie die 350-Tage-Linie von unten kreuzt. Kauf am Schluss, Stopp 3 ATR,
20 / 70 / 150 Tage, Gewinne bei 10 R gekappt; alle Titel UND Truppe Kraft, jeweils nach Gelände.
Vergleich: beliebiger Tag derselben Gruppe; Zustand „100er über steigender 350er“. (Grundgerüst aus einstieg6.py.)
Rücksetzer im selben strengen Maßstab wie die Enge (01.12.2026, Micky: „was ist mit rücksetzer?“): Truppe Kraft,
steigendes Gelände, Kauf am Schluss, Stopp 3 ATR, 20 und 70 Tage, Gewinne bei 10 R gekappt, je Abschnitt.
Rücksetzer: 1,5–3 ATR unter dem 10-Tage-Hoch · an die steigende 20er · an die steigende 50er · Luft holen (3 rote Tage) ·
RSI 2 < 10 / < 5 · jeweils + Rang ≥ 90 · leiser Rücksetzer (Volumen der letzten 3 Tage unter 70 % des 50-Tage-Schnitts) ·
Rücksetzer in der Enge. Vergleich: Zufall, Enge + Rang ≥ 90.
(Grundgerüst aus einstieg5d.py.) Prüfung auf Ausreißer zu einstieg5.py: je Einstieg die Einzelfälle (Titel, Tag, R) für 70 Tage im steigenden Gelände.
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
    spr = sp.pct_change(); dreh = GEL & ~GEL.shift(1, fill_value=False)
    vix = pd.read_csv(H + '/../InvestCockpit/daten/markt/_VIX.csv', index_col=0, parse_dates=True)['Close']
    vrang = vix.rolling(2520, min_periods=252).apply(lambda x: (x[:-1] < x[-1]).mean() * 100, raw=True)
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
            gueltig = (i_ >= 360) & (i_ + 151 < n) & (atr > 0) & ok & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            enge, enge5 = (a5 < 0.6 * a50) & (c > s50), (a5 < 0.5 * a50) & (c > s50)
            rsi = (rsi2 < 10) & (c > s200)
            m100, m350 = cs.rolling(100).mean().to_numpy(), cs.rolling(350).mean().to_numpy()
            ueber = m100 > m350; kreuz = ueber & ~np.r_[True, ueber[:-1]]
            auf350 = m350 > np.r_[np.full(20, np.nan), m350[:-20]]
            top = rg >= 90
            v = df['Volume'].to_numpy(float); v50 = pd.Series(v).shift(1).rolling(50).mean().to_numpy()
            a5_ = pd.Series(np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)).rolling(5).mean().to_numpy()
            a50_ = pd.Series(np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)).rolling(50).mean().to_numpy()
            eng = (a5_ < 0.6 * a50_) & (c > s50)
            enk = np.zeros(n, bool)
            for i in np.where(kreuz)[0]:
                ks = [k for k in range(i + 1, min(i + 121, n)) if ueber[k] and eng[k]]
                if ks:
                    enk[ks[0]] = True
            ch = pd.Series(c).rolling(252).max().to_numpy(); chv = np.r_[np.nan, ch[:-1]]
            neu = c > chv
            letzt = pd.Series(np.where(neu, np.arange(n), np.nan)).ffill().shift(1).to_numpy()
            base = neu & ((np.arange(n) - letzt) >= 120)
            spr_t = spr.reindex(idx).to_numpy(); schwach = (spr_t <= -0.015) & (c >= pc * 1.01)
            vr = vrang.reindex(idx).ffill().to_numpy(); blut = (vr >= 80) & (i_ % 5 == 0)
            dr = dreh.reindex(idx).fillna(False).to_numpy(bool)
            zr = np.zeros(n, bool)
            fp = H + '/../InvestCockpit/daten/fundament/' + tk + '.json'
            if os.path.exists(fp):
                try:
                    import json
                    g_ = json.load(open(fp)).get('gewinne')
                    g_ = pd.read_json(g_, orient='split') if isinstance(g_, str) else None
                    for dd, rr in (g_.iterrows() if g_ is not None else []):
                        dd = pd.Timestamp(dd).normalize()
                        k = idx.searchsorted(dd + pd.Timedelta(days=1) if bool(rr.get('nach_schluss')) else dd)
                        if 0 < k < n and c[k] >= pc[k] * 1.03 and v[k] >= 1.5 * v50[k]:
                            zr[k] = True
                except Exception:  # noqa: BLE001
                    pass
            schluss = {'Zufall': i_ % 5 == 0, 'Zufall + Rang ≥ 90': (i_ % 5 == 0) & top,
                       'Enge + Rang ≥ 90 (bekannt)': eng & top,
                       'erste Enge nach Kreuzung 100/350 + Rang': enk & top,
                       'erste Enge nach Kreuzung 100/350': enk,
                       'Zahlen-Reaktion + Rang': zr & top,
                       'EP-Gap + Rang': (np.r_[np.nan, c[:-1]] * 1.10 <= df['Open'].to_numpy(float)) & (v >= 3 * v50) & top,
                       'erstes 52W-Hoch nach Base ≥ 120 T + Rang': base & top,
                       'erstes 52W-Hoch nach Base ≥ 120 T': base,
                       'Stärke in der Schwäche + Rang': schwach & top,
                       '🩸 VIX-Rang ≥ 80 + Rang': blut & top,
                       'Gelände dreht auf steigt + Rang': dr & top}
            ab_j = idx.year.to_numpy()
            for N in (20, 70, 150):
                for name, e in schluss.items():
                    sel = np.where(e & gueltig)[0]
                    if not len(sel):
                        continue
                    ein = c[sel]
                    for sn, st in (('3 ATR', ein - 3 * atr[sel]),):
                        for j, r in zip(sel, r_werte(o, l, c, sel, ein, st, N)):
                            g = 'steigt' if gel[j] else 'sonst'
                            L.append((tk, idx[j], N, ('Kraft' if kraft[j] else 'Rest') + ' · ' + g, name, float(r)))
                            add(f'Schluss | {sn} | {N} T | {name} | {g}', r); add(f'Schluss | {sn} | {N} T | {name} | {g} | {abschnitt(ab_j[j])}', r)
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'stopp', 'name', 'r']).to_pickle(f'{H}/ein12_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein12_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=10)
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    sichten = {'alle Titel, jedes Gelände': d, 'alle Titel, steigendes Gelände': d[d.stopp.str.endswith('steigt')],
               'Kraft, steigendes Gelände': d[d.stopp == 'Kraft · steigt']}
    aus = []
    for sicht, dd in sichten.items():
        for N, g in dd.groupby('art'):
            t = g.groupby(['name', 'ab'], observed=True).rk.mean().unstack().round(2)
            t['n'] = g.groupby('name').size(); t['Titel'] = g.groupby('name').tk.nunique()
            t['Ø R'] = g.groupby('name').rk.mean().round(2); t['Treffer %'] = g.groupby('name').r.apply(lambda r: (r > 0).mean() * 100).round(0)
            z = t.loc['Zufall + Rang ≥ 90']
            t['vorn'] = [sum(t.loc[i, a] > z[a] for a in ['17-19', '20-21', '22-23', '24-26'] if a in t) for i in t.index]
            aus.append(f'--- {sicht} · {N} Tage ---\n' + t.sort_values('Ø R', ascending=False).to_string())
    open(H + '/einstieg12_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
