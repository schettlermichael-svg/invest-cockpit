"""Überdehnt als Short (03.12.2026, Micky: „dann messe es mal bitte auch als short signal“). Überdehnt = Schluss
mindestens 10 × ATR 20 (Wilder) über der 350-Tage-Linie (einstieg15.py: dort war der Kauf am schlechtesten).

Short am Schluss, Stopp 3 ATR (ATR 14) darüber, Ausstieg am Stopp (oder schlechterer Eröffnung) oder am Schluss nach
5 / 20 / 70 Tagen; R = Ergebnis ÷ Stoppabstand, Gewinne bei 10 R gekappt. Edge = vor „Zufall short“ in ≥ 3 von 4
Abschnitten und Ø R über 0 (ein Short muss selbst verdienen, nicht nur weniger verlieren).
Kandidaten: überdehnt (jeder 5. Tag) · erster Tag überdehnt · überdehnt + Umkehr (Schluss unter dem Vortagestief) ·
erste Umkehr nach Überdehnung (innerhalb von 20 Tagen nach einem überdehnten Tag, Schluss unter dem Vortagestief) ·
stark überdehnt (≥ 15 ATR) · Vergleich: Zufall short, Zufall short über der 350er, Zufall short Rang ≥ 90.
Sichten: alle Titel · nach Gelände (steigt / sonst) · Rang ≥ 90.
Aufruf: python3 einstieg16.py <teil 0–3> → ein16_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

UEBER_ATR, STARK_ATR, LINIE, ATR_N = 10.0, 15.0, 350, 20
NACH_TAGEN = 20                                   # Umkehr bis 20 Tage nach dem letzten überdehnten Tag


def r_short(o, h, c, sel, ein, st, N):
    W = fenster(h[1:], N)[sel]; t_ = W >= st[:, None]; hat = t_.any(1); k = t_.argmax(1)
    aus = np.where(hat, np.maximum(o[sel + 1 + k], st), c[sel + N])
    return (ein - aus) / (st - ein)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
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
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            pc, pl = np.r_[np.nan, c[:-1]], np.r_[np.nan, l[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            atr20 = pd.Series(tr).ewm(alpha=1 / ATR_N, adjust=False, min_periods=ATR_N).mean().to_numpy()
            m350 = pd.Series(c).rolling(LINIE).mean().to_numpy()
            with np.errstate(invalid='ignore'):
                abst = (c - m350) / atr20
                ue = abst >= UEBER_ATR; stark = abst >= STARK_ATR; umkehr = c < pl
            erst = ue & ~np.r_[True, ue[:-1]]
            letzt_ue = pd.Series(np.where(ue, np.arange(n), np.nan)).ffill().to_numpy()
            i_ = np.arange(n)
            nach = umkehr & ~ue & ((i_ - letzt_ue) <= NACH_TAGEN)
            erste_nach = np.zeros(n, bool); gesehen = -1
            for k in np.where(nach)[0]:
                if letzt_ue[k] != gesehen:
                    erste_nach[k] = True; gesehen = letzt_ue[k]
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            z5 = i_ % 5 == 0; top = rg >= 90
            gueltig = (i_ >= 360) & (i_ + 71 < n) & (atr > 0) & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            schluss = {'Zufall short': z5, 'Zufall short über der 350er': z5 & (c > m350), 'Zufall short + Rang ≥ 90': z5 & top,
                       'überdehnt (jeder 5. Tag)': ue & z5, 'erster Tag überdehnt': erst,
                       'überdehnt + Umkehr (Schluss < Vortagestief)': ue & umkehr,
                       'erste Umkehr nach Überdehnung (≤ 20 T)': erste_nach,
                       'stark überdehnt ≥ 15 ATR (jeder 5. Tag)': stark & z5}
            for name, e in schluss.items():
                sel = np.where(e & gueltig)[0]
                if not len(sel):
                    continue
                ein = c[sel]
                for N in (5, 20, 70):
                    for j, r in zip(sel, r_short(o, h, c, sel, ein, ein + 3 * atr[sel], N)):
                        L.append((tk, idx[j], N, 'steigt' if gel[j] else 'sonst', bool(top[j]), name, float(r)))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'gel', 'top', 'name', 'r']).to_pickle(f'{H}/ein16_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein16_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=10)
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    aus = ['Short, Stopp 3 ATR, Ø R (Gewinne bei 10 R gekappt); vorn = Abschnitte vor „Zufall short“']
    for sicht, dd in {'alle Titel': d, 'Gelände steigt': d[d.gel == 'steigt'], 'Gelände sonst': d[d.gel == 'sonst'],
                      'Rang ≥ 90': d[d.top]}.items():
        for N, g in dd.groupby('art'):
            t = g.groupby(['name', 'ab'], observed=True).rk.mean().unstack().round(2)
            t['n'] = g.groupby('name').size(); t['Titel'] = g.groupby('name').tk.nunique()
            t['Ø R'] = g.groupby('name').rk.mean().round(2); t['Median R'] = g.groupby('name').r.median().round(2)
            t['Treffer %'] = g.groupby('name').r.apply(lambda r: (r > 0).mean() * 100).round(0)
            z = t.loc['Zufall short'] if 'Zufall short' in t.index else None
            t['vorn'] = [sum(t.loc[i, a] > z[a] for a in ['17-19', '20-21', '22-23', '24-26'] if a in t) if z is not None else 0
                         for i in t.index]
            aus.append(f'--- {sicht} · {N} Tage ---\n' + t.sort_values('Ø R', ascending=False).to_string())
    open(H + '/einstieg16_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
