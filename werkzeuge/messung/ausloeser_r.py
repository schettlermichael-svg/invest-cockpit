"""Tor A mit Stopp gemessen (01.12.2026, Micky: „Realisiertes R messen: ✓ mit Kanten-Stopp gegen beliebigen Tag“).
✓-Tag = erster Tag, an dem das Long-Setup auslöst (Aufbruch, Fortsetzung, Rücktest; signale/ wie messe.py). Einstieg am
Schluss, Stopp: (a) Kanten-Stopp der App = Kante × (1 − Risiko %), nur Aufbruch und Fortsetzung, (b) feste ATR-Stopps 1,5 / 3 ATR. Zufall: jeder 5.
Tag desselben Titels, nur ATR-Stopps. Ausstieg: Stopp (an Stopp oder schlechterer Eröffnung) oder Schluss nach 20 / 70
Tagen. R = Ergebnis ÷ Stoppabstand; zusätzlich gekappt bei 10 R. Klasse wie dreifach.py; ohne 15.02.–31.05.2020.
Aufruf: python3 ausloeser_r.py <teil 0–3> → ar_teil<n>.pkl ; python3 ausloeser_r.py auswerten"""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

KL = {('vorne', 'grün'): '1 Garde', ('vorne', 'gelb'): '2 Angriff', ('vorne', 'rot'): '3 Einzelkämpfer',
      ('steigt', 'grün'): '2 Angriff', ('steigt', 'gelb'): '4 Vorhut', ('steigt', 'rot'): '4 Vorhut'}
LANG = ('fortsetzung', 'aufbruch', 'ruecktest')


def abschnitt(j):
    return '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'


def r_wert(o, l, c, i, stopp, N):
    """Realisiertes R ab Schluss i mit Stopp, Ausstieg spätestens am Schluss i+N."""
    e = c[i]; d = e - stopp
    for k in range(i + 1, i + N + 1):
        if l[k] <= stopp:
            return (min(o[k], stopp) - e) / d
    return (c[i + N] - e) / d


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
    S = {}

    def add(g, r):
        s = S.setdefault(g, np.zeros(4)); s += (1, r, min(r, 10), r > 0)
    for f in sorted(glob.glob(H + '/signale/*.csv'))[teil::4]:
        tk = os.path.basename(f)[:-4]
        if tk not in rv.index or tk not in C.columns:
            continue
        try:
            sg = pd.read_csv(f, parse_dates=['tag'])
            if 'atr' not in sg or 'setup' not in sg:
                continue
            df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close')); n = len(c)
            pos = df.index.get_indexer(sg['tag']); sg = sg[pos >= 0].assign(i=pos[pos >= 0])
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
            sg = sg[sg['setup'].isin(LANG) | (sg['i'] % 5 == 0)]
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            for d in sg.itertuples(index=False):
                i, a, tag = int(d.i), float(d.atr), d.tag
                if pd.Timestamp('2020-02-15') <= tag <= pd.Timestamp('2020-05-31') or tag not in C.index:
                    continue
                fs = F_sek.at[tag, et] if et in F_sek else None; fb = F_bra.at[tag, br] if br in F_bra else None
                if not isinstance(fs, str) or not isinstance(fb, str) or jetzt.at[tag, tk] != jetzt.at[tag, tk]:
                    continue
                vorne = sum(x in ('Führend', 'Erstarkend') for x in (fs, fb))
                geld = 'grün' if vorne == 2 and 'Ermüdend' not in (fs, fb) else 'gelb' if vorne else 'rot'
                fr = 'vorne' if bool(vorne_f.at[tag, tk]) else 'steigt' if bool(steigt.at[tag, tk]) else 'fällt'
                kl = '5 Rückzug' if fr == 'fällt' else KL[(fr, geld)]
                gk = 'Kraft (1–2)' if kl in ('1 Garde', '2 Angriff') else 'Rest (3–5)'
                art = '✓ Setup' if d.setup in LANG else 'Zufall'
                ab = abschnitt(tag.year)
                stopps = {f'{k} ATR': c[i] - k * a for k in (1.5, 3.0)}
                if art == '✓ Setup' and d.setup != 'ruecktest' and d.kante == d.kante and d.risiko == d.risiko:
                    st = float(d.kante) * (1 - abs(float(d.risiko)) / 100)   # beim Rücktest liegt die Kante über dem Kurs
                    if c[i] - st >= 0.5 * a:                                 # Technik: Stopps unter ½ ATR sind Datenfehler
                        stopps['Kante'] = st
                        add(f'Stoppabstand in ATR (Kante) | {gk}', (c[i] - st) / a)
                for sn, st in stopps.items():
                    for N in (20, 70):
                        r = r_wert(o, l, c, i, st, N)
                        for g in (f'{art} | {sn} | {N} T | alle', f'{art} | {sn} | {N} T | {gk}',
                                  f'{art} | {sn} | {N} T | {gk} | {ab}'):
                            add(g, r)
        except Exception as e:  # noqa: BLE001
            print(tk, e, file=sys.stderr)
    pd.to_pickle(S, f'{H}/ar_teil{teil}.pkl')


def auswerten():
    T = {}
    for f in glob.glob(H + '/ar_teil[0-3].pkl'):
        for k, v in pd.read_pickle(f).items():
            T[k] = T.get(k, 0) + v
    z = [f'{k:58s} n={int(s[0]):8d}  Ø {s[1]/s[0]:+.3f} R  gekappt {s[2]/s[0]:+.3f} R  Treffer {s[3]/s[0]*100:4.0f} %'
         for k, s in sorted(T.items()) if s[0] >= 30]
    open(H + '/ausloeser_r_ergebnis.txt', 'w').write('\n'.join(z) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
