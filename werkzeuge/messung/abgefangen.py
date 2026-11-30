"""🧲 Absorption als Long-Setup („Abgefangen") – Messung 30.11.2026, Ebene Tag (💰 Woche), ohne Blick in die Zukunft.
Signal: Tag mit Volumen ≥ 2 × Schnitt der 50 Tage davor, Spanne ≤ 70 % des Schnitts der 20 Tage davor, nach einem Fall
(Schluss Vortag unter dem Schluss 5 Tage davor), Tief höchstens 1 ATR an einer Marke (52-Wochen-Tief bis zum Vortag,
Livermores Pivotal Points eingetragen bis zum Tag) – wie kow.py. Einstieg: Schluss des Signaltags.
Je Signal: E20/E50/E70 (Faith), Anteil ausgestoppt (Tief binnen 20 Tagen unter Einstieg − 2 bzw. 3 ATR, am Schluss
gemessen wie stopp.py: Schluss darunter), getrennt nach Note (A+ / A / B wie die App) und Klasse (Front × 💰, klassen.py).
Vergleich: alle Tage (Zufall) derselben Note bzw. Klasse aus klassen_ergebnis_30112026.txt / rs_tempo.
Aufruf: python3 abgefangen.py"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); IC = H + '/code'
sys.path[:0] = [H, IC + '/kern', IC + '/oberflaeche', IC + '/werkzeuge']
import klassen as kl  # noqa: E402

NS = (20, 50, 70)


def signale(tk):
    """Signaltage eines Titels → [(tag, w)] mit w = MGA/MUA für 20/50/70 Tage und ausgestoppt 2/3 ATR."""
    import livermore
    aus = []
    try:
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
        if len(df) < 400:
            return tk, aus
        nb = livermore.notizbuch(df)
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume'))
        n = len(c)
        tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
        atr = pd.Series(tr).rolling(14).mean().to_numpy()
        sp = h - l
        sp20 = pd.Series(sp).rolling(20).mean().shift().to_numpy()
        v50 = pd.Series(v).rolling(50).mean().shift().to_numpy()
        l52 = pd.Series(l).rolling(252, min_periods=60).min().shift().to_numpy()
        piv = [(p['preis'], p['gesetzt_i'], p['i']) for p in (nb or {}).get('pivotal', [])]
        for i in range(260, n - 71):
            a = atr[i]
            if not (a > 0 and v50[i] > 0 and sp20[i] > 0):
                continue
            if not (v[i] >= 2 * v50[i] and sp[i] <= 0.7 * sp20[i] and c[i - 1] < c[i - 6]):
                continue
            marken = [l52[i]] + [p for p, g, j in piv if g <= i and i - j <= 756]
            if not any(m == m and abs(l[i] - m) <= a for m in marken):
                continue
            w = []
            for N in NS:
                w += [max(h[i + 1:i + N + 1].max() - c[i], 0) / a, max(c[i] - l[i + 1:i + N + 1].min(), 0) / a]
            w += [float((c[i + 1:i + 21] < c[i] - 2 * a).any()), float((c[i + 1:i + 21] < c[i] - 3 * a).any())]
            aus.append((df.index[i], w))
    except Exception as e:  # noqa: BLE001
        print(tk, e, file=sys.stderr)
    return tk, aus


def main():
    from multiprocessing import Pool
    C, V, spy = kl.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker')
    rv = rv[rv.index.isin(C.columns)]
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        alle = p.map(signale, list(rv.index), chunksize=8)
    F_sek = kl.felder(C, spy, rv.groupby('etf').groups)
    F_bra = kl.felder(C, spy, rv.groupby('branche').groups)
    rs = C.div(spy, axis=0)
    jetzt = rs / rs.shift(20) - 1
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98
        rak = m if rak is None else (rak | m)
    R = pd.read_pickle(H + '/rang.pkl')
    R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    S = {}

    def add(g, w):
        s = S.setdefault(g, np.zeros(10)); s[:8] += w; s[8] += 1

    for tk, liste in alle:
        et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
        for tag, w in liste:
            if tag not in C.index:
                continue
            rg = R.at[tag, tk]
            rg = rg if rg == rg else 0
            ra, tp, hv = bool(rak.at[tag, tk]), bool(tempo.at[tag, tk]), bool(hai.at[tag, tk])
            note = 'A+' if ra and rg >= 70 else 'A' if hv or rg >= 70 or tp else 'B'
            fs = F_sek.at[tag, et] if et in F_sek else None
            fb = F_bra.at[tag, br] if br in F_bra else None
            geld = None
            if isinstance(fs, str) and isinstance(fb, str):
                vg = sum(x in ('Führend', 'Erstarkend') for x in (fs, fb))
                geld = 'grün' if vg == 2 and 'Ermüdend' not in (fs, fb) else 'gelb' if vg else 'rot'
            vorne = ra or tp or hv or rg >= 70
            steigt = jetzt.at[tag, tk] > 0
            if geld is None:
                klasse = 'ohne 💰'
            elif not vorne and not steigt:
                klasse = '5 Rückzug'
            elif vorne:
                klasse = {'grün': '1 Garde', 'gelb': '2 Angriff', 'rot': '3 Einzelkämpfer'}[geld]
            else:
                klasse = '2 Angriff' if geld == 'grün' else '4 Vorhut'
            for g in ('alle', f'Note {note}', f'Klasse {klasse}', f'💰 {geld}'):
                add(g, np.array(w))
    zeilen = [f'Abgefangen | {k:24s} n={int(s[8]):6d}  E20 {s[0]/s[1]:.2f}  E50 {s[2]/s[3]:.2f}  E70 {s[4]/s[5]:.2f}'
              f'  ausgestoppt 2 ATR {s[6]/s[8]*100:4.1f} %  3 ATR {s[7]/s[8]*100:4.1f} %' for k, s in sorted(S.items())]
    print('\n'.join(zeilen))
    open(H + '/abgefangen_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')


if __name__ == '__main__':
    main()
