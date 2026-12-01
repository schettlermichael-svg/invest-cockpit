"""Kraft ohne Weg (Wyckoff, zeichen.kraft_ohne_weg) – Messung 30.11.2026, Ebene Tag, ohne Blick in die Zukunft.
Tag i ist ein Kraft-ohne-Weg-Tag, wenn: Volumen ≥ 2 × Schnitt der 50 Tage davor, Spanne ≤ 70 % des Schnitts der
20 Tage davor, davor ein Trend (Schluss Vortag gegen 5 Tage davor) und das Hoch (nach Anstieg) bzw. Tief (nach Fall)
höchstens 1 ATR an einer Marke. Marken (kausal): 52-Wochen-Hoch/-Tief bis zum Vortag und Livermores Pivotal Points
(eingetragen bis zum Tag, 3 Jahre). Die App nimmt dazu Spanne und AVWAP-Anker – die blicken über den ganzen Verlauf
und fehlen hier.
Kontrolle: dieselbe Lage (Trend davor, an einer Marke), aber gewöhnliches Volumen (unter 1,5-fach).
Gemessen: E_N in Richtung der erwarteten Umkehr (oben = abwärts, unten = aufwärts), N = 5, 10, 20, in ATR.
Aufruf: KERNE=4 python3 kow.py → kow/<TK>.json ; python3 kow.py auswerten"""
import os, sys, glob, json, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); IC = H + '/code'
sys.path[:0] = [IC + '/kern', IC + '/oberflaeche', IC + '/werkzeuge']
Z = H + '/kow_vix'
VIX = pd.read_csv(H + '/../InvestCockpit/daten/markt/_VIX.csv', index_col=0, parse_dates=True)['Close']
VR = VIX.rolling(2520, min_periods=252).apply(lambda x: (x[:-1] < x[-1]).mean() * 100, raw=True)
NS = (5, 10, 20)


def titel(tk):
    import livermore
    ziel = f'{Z}/{tk}.json'
    if os.path.exists(ziel) and os.path.getsize(ziel) > 1:
        return
    S = {}
    try:
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
        if len(df) < 300:
            raise ValueError('kurz')
        nb = livermore.notizbuch(df)
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume'))
        n = len(c)
        tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
        atr = pd.Series(tr).rolling(14).mean().to_numpy()
        sp = h - l
        sp20 = pd.Series(sp).rolling(20).mean().shift().to_numpy()
        v50 = pd.Series(v).rolling(50).mean().shift().to_numpy()
        h52 = pd.Series(h).rolling(252, min_periods=60).max().shift().to_numpy()
        l52 = pd.Series(l).rolling(252, min_periods=60).min().shift().to_numpy()
        piv = [(p['preis'], p['gesetzt_i'], p['i']) for p in (nb or {}).get('pivotal', [])]
        for i in range(260, n - 21):
            if pd.Timestamp('2020-02-15') <= df.index[i] <= pd.Timestamp('2020-05-31'): continue
            a = atr[i]
            if not (a > 0 and v50[i] > 0 and sp20[i] > 0):
                continue
            stieg, fiel = c[i - 1] > c[i - 6], c[i - 1] < c[i - 6]
            if not (stieg or fiel):
                continue
            preis = h[i] if stieg else l[i]
            marken = [h52[i], l52[i]] + [p for p, g, j in piv if g <= i and i - j <= 756]
            if not any(m == m and abs(preis - m) <= a for m in marken):
                continue
            kow = v[i] >= 2 * v50[i] and sp[i] <= 0.7 * sp20[i]
            normal = v[i] < 1.5 * v50[i]
            if not (kow or normal):
                continue
            rand = 'oben' if stieg else 'unten'
            if rand == 'oben':
                continue
            vr = VR.asof(df.index[i]); vb = '?' if vr != vr else '< 50' if vr < 50 else '50–80' if vr < 80 else '≥ 80'
            g = f'{"Absorption" if kow else "Kontrolle"} | VIX {vb}'
            for g_ in (g, f'{"Absorption" if kow else "Kontrolle"} | alle'):
                s = S.setdefault(g_, [0.0] * 7)
                for k, N in enumerate(NS):
                    hi, lo = h[i + 1:i + N + 1].max(), l[i + 1:i + N + 1].min()
                    s[2 * k] += min(max(hi - c[i], 0) / a, 15)
                    s[2 * k + 1] += min(max(c[i] - lo, 0) / a, 15)
                s[6] += 1
    except Exception as e:  # noqa: BLE001
        if str(e) != 'kurz':
            print(tk, e, flush=True)
    json.dump(S, open(ziel + '.tmp', 'w'))
    os.replace(ziel + '.tmp', ziel)


if __name__ == '__main__':
    os.makedirs(Z, exist_ok=True)
    if sys.argv[1:] == ['auswerten']:
        T = {}
        for f in glob.glob(Z + '/*.json'):
            for k, s in json.load(open(f)).items():
                T[k] = np.array(s) + T.get(k, 0)
        zeilen = [f'{k:32s} n={int(s[6]):8d}  E5 {s[0]/s[1]:.2f}  E10 {s[2]/s[3]:.2f}  E20 {s[4]/s[5]:.2f}'
                  for k, s in sorted(T.items())]
        print('\n'.join(zeilen))
        open(H + '/kow_vix_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')
        sys.exit()
    from multiprocessing import Pool
    tk = sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/kurse/*.csv'))
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        for n_, _ in enumerate(p.imap_unordered(titel, tk, chunksize=4), 1):
            if n_ % 400 == 0:
                print(n_, 'von', len(tk), flush=True)
    print('FERTIG', flush=True)
