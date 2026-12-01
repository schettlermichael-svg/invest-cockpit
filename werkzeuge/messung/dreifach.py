"""▲▲▲ nachgemessen (01.12.2026): Kurs (Garde/Angriff), Geld grün, Zahlen grün (bausteine3.fund) – sonst wie
kalender_vix.py. Kalender, VIX und 🏜️ an unseren Long-Setups (Micky 01.12.2026). Robust wie immer: E_N = Ø Weg nach oben ÷ Ø Weg nach
unten über N Tage in ATR, Läufe bei 15 ATR gekappt, ohne 15.02.–31.05.2020. Setups: Aufbruch, Fortsetzung, Rücktest
(signale/); Zufall: jeder 5. Tag. Klasse wie die App seit 30.11.2026 (rueckenwind.klasse): vorne (🦈, ⚡, 🚀, Rang ≥ 70):
grün → 1 Garde, gelb → 2 Angriff, rot → 3 Einzelkämpfer; steigt: grün → 2 Angriff, sonst 4 Vorhut; fällt → 5 Rückzug.
Gruppen: Monat · Wochentag · Monatswechsel (letzter Handelstag + erste 3) · VIX-Rang am Tag (Rang des Schlusses unter den
2.520 Tagen davor: < 50 · 50–80 · ≥ 80) · 🏜️ trocken (leisester Tag seit 50 in den letzten 10, höchstens 25 % unter dem
Hoch – wie rueckenwind.py) · jeweils auch je Klasse und je Zeitabschnitt (Stabilität).
Aufruf: python3 kalender_vix.py <teil 0–3>  → dr_teil<n>.pkl ;  python3 kalender_vix.py auswerten"""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

KL = {('vorne', 'grün'): '1 Garde', ('vorne', 'gelb'): '2 Angriff', ('vorne', 'rot'): '3 Einzelkämpfer',
      ('steigt', 'grün'): '2 Angriff', ('steigt', 'gelb'): '4 Vorhut', ('steigt', 'rot'): '4 Vorhut'}
TAG = ('Mo', 'Di', 'Mi', 'Do', 'Fr')


def abschnitt(j):
    return '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'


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
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index)
    vorne_f = hai | tempo | rak | (R.reindex(columns=C.columns) >= 70)
    leise = V <= V.rolling(50, min_periods=50).min()
    abstand = 1 - C / C.rolling(252, min_periods=126).max()
    trocken = (leise.astype(float).rolling(10, min_periods=1).max() > 0) & (abstand <= 0.25)
    vix = pd.read_csv(H + '/../InvestCockpit/daten/markt/_VIX.csv', index_col=0, parse_dates=True)['Close']
    vrang = vix.rolling(2520, min_periods=252).apply(lambda x: (x[:-1] < x[-1]).mean() * 100, raw=True)
    tage = spy.dropna().index; mon = tage.to_period('M')
    ende = pd.Series(tage, index=tage).groupby(mon).transform('max'); erst = pd.Series(np.arange(len(tage)), index=tage)
    pos_m = erst.groupby(mon).transform(lambda s: s - s.iloc[0])
    totm = set(tage[(tage == ende.values) | (pos_m.values <= 2)])
    S = {}

    def add(g, w):
        s = S.setdefault(g, np.zeros(5)); s[:4] += w; s[4] += 1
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
            h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close')); n = len(c)
            pos = df.index.get_indexer(sg['tag']); sg = sg[pos >= 0].assign(i=pos[pos >= 0])
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
            lang = sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])
            sg = sg[lang | (sg['i'] % 5 == 0)]
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            fp = f'{H}/bausteine3/{tk}.csv'
            fund = {}
            if os.path.exists(fp) and os.path.getsize(fp) > 5:
                b3 = pd.read_csv(fp, parse_dates=['tag'])
                fund = dict(zip(b3.tag, b3.fund))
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
                w = []
                for N in (20, 70):
                    w += [min(max(h[i + 1:i + N + 1].max() - c[i], 0) / a, 15), min(max(c[i] - l[i + 1:i + N + 1].min(), 0) / a, 15)]
                w = np.array(w)
                vr = vrang.asof(tag); vb = 'VIX ?' if vr != vr else 'VIX < 50' if vr < 50 else 'VIX 50–80' if vr < 80 else 'VIX ≥ 80'
                wt = tag.weekday()
                if d.setup not in ('fortsetzung', 'aufbruch', 'ruecktest'):
                    continue
                kraft = kl in ('1 Garde', '2 Angriff'); gg = geld == 'grün'; zg = fund.get(tag) == 'grün'
                ab = abschnitt(tag.year)
                gr = ['alle', 'Kraft' if kraft else 'Kraft nein', 'Geld grün' if gg else 'Geld nicht grün',
                      'Kraft + Geld' if kraft and gg else 'nicht Kraft + Geld']
                if kraft and gg:
                    gr.append('▲▲▲ Kraft + Geld + Zahlen grün' if zg else 'Kraft + Geld, Zahlen nicht grün')
                if zg:
                    gr.append('Zahlen grün')
                for g in gr:
                    add(f'Setups | {g}', w); add(f'Setups | {ab} | {g}', w)
        except Exception as e:  # noqa: BLE001
            print(tk, e, file=sys.stderr)
    pd.to_pickle(S, f'{H}/dr_teil{teil}.pkl')


def auswerten():
    T = {}
    for f in glob.glob(H + '/dr_teil[0-3].pkl'):
        for k, v in pd.read_pickle(f).items():
            T[k] = T.get(k, 0) + v
    z = [f'{k:60s} n={int(s[4]):8d}  E20 {s[0]/s[1]:.2f}  E70 {s[2]/s[3]:.2f}' for k, s in sorted(T.items()) if s[4] >= 30]
    open(H + '/dreifach_ergebnis.txt', 'w').write('\n'.join(z) + '\n'); return T


if __name__ == '__main__':
    if sys.argv[1:] == ['auswerten']:
        auswerten()
    else:
        main(int(sys.argv[1]))
