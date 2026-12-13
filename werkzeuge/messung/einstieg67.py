"""Kauf-Klimax am Hoch als Short (einstieg67.py, 13.12.2026, Micky: „gibt es keine möglichkeit am hoch eine ermüdung
festzustellen um dann short gehen zu können“ – nach einstieg16 (Überdehnung/Umkehr als Short: alle negativ) gewählt:
„Klimax-Top als Short messen“).
Kauf-Klimax wie reiten.klimax_tag: Volumen ≥ 2× des 50-Tage-Schnitts (bis zum Vortag), Spanne ≥ 1,5 ATR (14 Tage),
Hoch = höchstes Hoch der 60 Tage (Tag eingeschlossen), Schluss in der unteren Hälfte der Spanne.
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (dividendenbereinigte Tageskurse).
Fälle:
  K0  Short am Schluss des Klimax-Tags
  K1  bestätigt: erster Schluss unter dem Tief des Klimax-Tags binnen 5 Tagen, Hoch seither nicht über dem Klimax-Hoch
  K1ü K1, am Klimax-Tag überdehnt (Schluss ≥ 7 ATR 20 über der 350er – die Stufe „nähert sich“ der App)
  Vergleich: Zufall short (jeder 5. Tag) · Zufall short am 60-Tage-Hoch (jeder Tag mit Hoch = 60-Tage-Hoch)
Stopp: a) 3 ATR über dem Einstieg (wie einstieg16) · b) über dem Klimax-Hoch (mindestens ½ ATR über dem Einstieg).
Ausstieg am Stopp (oder schlechterer Eröffnung) oder am Schluss nach 5 / 20 Tagen; R gekappt bei 10.
Sichten: alle · Gelände steigt (S&P über steigender 200er) · Korrektur (S&P 10–20 % unter dem 52-Wochen-Hoch) ·
Rang ≥ 90. Edge = Ø R über 0 und vor „Zufall short“ in ≥ 3 von 4 Abschnitten; Housel: 2024–26 vorn.
Aufruf: python3 einstieg67.py <teil 0–3> ; python3 einstieg67.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

VOL, SPANNE, EXTREM, FRIST, UEBER = 2.0, 1.5, 60, 5, 7.0


def r_short(o, h, c, sel, ein, st, N):
    W = fenster(h[1:], N)[sel]; t_ = W >= st[:, None]; hat = t_.any(1); k = t_.argmax(1)
    aus = np.where(hat, np.maximum(o[sel + 1 + k], st), c[sel + N])
    return (ein - aus) / (st - ein)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
    ab52 = 1 - sp / sp.rolling(252, min_periods=200).max(); KOR = (ab52 >= 0.10) & (ab52 <= 0.20)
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
            idx = df.index; n = len(df); i_ = np.arange(n)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            atr20 = pd.Series(tr).ewm(alpha=1 / 20, adjust=False, min_periods=20).mean().to_numpy()
            m350 = pd.Series(c).rolling(350).mean().to_numpy()
            v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
            h60 = pd.Series(h).rolling(EXTREM, min_periods=EXTREM).max().to_numpy()
            spn = h - l
            with np.errstate(invalid='ignore', divide='ignore'):
                lage = np.where(spn > 0, (c - l) / spn, 0.5)
                K = (v50 > 0) & (v >= VOL * v50) & (spn >= SPANNE * atr) & (h >= h60) & (lage <= 0.5)
                ueber = (c - m350) / atr20 >= UEBER
                am60 = h >= h60
            K1 = np.zeros(n, bool); k1_von = np.full(n, -1)
            for k in np.where(K)[0]:
                for j in range(k + 1, min(k + 1 + FRIST, n)):
                    if h[j] > h[k]:
                        break
                    if c[j] < l[k]:
                        if not K1[j]:
                            K1[j] = True; k1_von[j] = k
                        break
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); kor = KOR.reindex(idx).fillna(False).to_numpy(bool)
            gueltig = (i_ >= 360) & (i_ + 21 < n) & (atr > 0) & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            kh = np.where(K, h, np.nan)                                 # Klimax-Hoch je Fall
            kh1 = np.where(K1, h[np.maximum(k1_von, 0)], np.nan)
            ue1 = np.where(K1, ueber[np.maximum(k1_von, 0)], False)
            faelle = {'Zufall short': (i_ % 5 == 0, None), 'Zufall short am 60-Tage-Hoch': (am60, None),
                      'K0 Klimax-Tag, Short am Schluss': (K, kh),
                      'K1 bestätigt: Schluss unter Klimax-Tief (≤ 5 T)': (K1, kh1),
                      'K1ü bestätigt und überdehnt (≥ 7 ATR)': (K1 & ue1, kh1)}
            for name, (e, khoch) in faelle.items():
                sel = np.where(e & gueltig)[0]
                if not len(sel):
                    continue
                ein = c[sel]
                stopps = {'3 ATR': ein + 3 * atr[sel]}
                stopps['Klimax-Hoch'] = (np.maximum(khoch[sel], ein + 0.5 * atr[sel]) if khoch is not None
                                         else ein + 3 * atr[sel])
                for sn, st in stopps.items():
                    for N in (5, 20):
                        for j, r in zip(sel, r_short(o, h, c, sel, ein, st, N)):
                            L.append((tk, idx[j], N, sn, bool(gel[j]), bool(kor[j]), bool(rg[j] >= 90), name, float(r)))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'tage', 'stopp', 'gel', 'kor', 'top', 'name', 'r']).to_pickle(f'{H}/ein67_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein67_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=10)
    AB = ['17-19', '20-21', '22-23', '24-26']
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=AB)
    aus = [__doc__.split('Aufruf')[0].strip(), 'vorn = Abschnitte vor „Zufall short“ derselben Sicht; Ø R gekappt bei 10']
    for sicht, dd in {'alle Titel': d, 'Gelände steigt': d[d.gel], 'Korrektur (S&P 10–20 % unter Hoch)': d[d.kor],
                      'Rang ≥ 90': d[d.top]}.items():
        for (N, sn), g in dd.groupby(['tage', 'stopp']):
            t = g.groupby(['name', 'ab'], observed=True).rk.mean().unstack().round(2)
            t['n'] = g.groupby('name').size(); t['Ø R'] = g.groupby('name').rk.mean().round(3)
            t['Median'] = g.groupby('name').r.median().round(2)
            t['Treffer %'] = g.groupby('name').r.apply(lambda r: (r > 0).mean() * 100).round(0)
            z = t.loc['Zufall short']
            t['vorn'] = [sum(t.loc[i, a] > z[a] for a in AB if a in t and a in z and pd.notna(t.loc[i, a])) for i in t.index]
            aus.append(f'--- {sicht} · {N} Tage · Stopp {sn} ---\n' + t.sort_values('Ø R', ascending=False).to_string())
    open(H + '/einstieg67_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
