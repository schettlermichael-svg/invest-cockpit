"""Drittes ▲ gesucht und Gruppen-Volumen geprüft (01.12.2026, Micky: „▲▲▲ behalten, drittes ▲ durch ein gemessenes
Zeichen ersetzen“; „Volumen-Zufluss der Gruppe erst messen“). Grundlage wie dreifach.py (robust, E_N in ATR, Läufe bei
15 ATR gekappt, ohne 15.02.–31.05.2020; Long-Setups Aufbruch, Fortsetzung, Rücktest; Klasse wie die App).
Teil 1 – innerhalb Kraft + Geld (Garde/Angriff, 💰 grün) je Kandidat mit/ohne: 🏜️ trocken · 🚀 Rakete · 🦈 Hai ·
⚡ Tempo · führt (fuehrt_note.zeichen) · Rang ≥ 90 · Zahlen grün.
Teil 2 – Volumen-Zufluss der Branche und des Sektors wie rueckenwind._gruppe: Index = Ø Tagesrendite der Mitglieder,
Volumen = Summe; Up/Down-Volumen 50 Tage: ≥ 1,1 rein · < 0,9 raus · sonst gleich; über alle Setups und in Kraft + Geld.
Aufruf: python3 dreifach2.py <teil 0–3> → dr2_teil<n>.pkl ; python3 dreifach2.py auswerten"""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr
import fuehrt_note as fn
import relativ4 as r4

KL = {('vorne', 'grün'): '1 Garde', ('vorne', 'gelb'): '2 Angriff', ('vorne', 'rot'): '3 Einzelkämpfer',
      ('steigt', 'grün'): '2 Angriff', ('steigt', 'gelb'): '4 Vorhut', ('steigt', 'rot'): '4 Vorhut'}
VOL_TAGE, ZUFLUSS = 50, (1.1, 0.9)   # wie rueckenwind.py


def abschnitt(j):
    return '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'


def gruppen_ud(C, V, gruppen):
    """Up/Down-Volumen (50 Tage) je Gruppe als DataFrame Tag × Gruppe."""
    aus = {}
    for name, mit in gruppen.items():
        g = [m for m in mit if m in C.columns]
        if len(g) < 3:
            continue
        r = C[g].pct_change(fill_method=None).mean(axis=1, skipna=True)
        v = V[g].sum(axis=1, min_count=1)
        auf = v.where(r > 0, 0).rolling(VOL_TAGE, min_periods=VOL_TAGE).sum()
        ab = v.where(r < 0, 0).rolling(VOL_TAGE, min_periods=VOL_TAGE).sum()
        aus[name] = auf / ab.replace(0, np.nan)
    return pd.DataFrame(aus)


def wort(z):
    return 'gleich ?' if z != z else 'rein' if z >= ZUFLUSS[0] else 'raus' if z < ZUFLUSS[1] else 'gleich'


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    F_sek = kr.felder(C, spy, rv.groupby('etf').groups); F_bra = kr.felder(C, spy, rv.groupby('branche').groups)
    U_sek = gruppen_ud(C, V, rv.groupby('etf').groups); U_bra = gruppen_ud(C, V, rv.groupby('branche').groups)
    rs = C.div(spy, axis=0); jetzt = rs / rs.shift(20) - 1; steigt = jetzt > 0
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98; rak = m if rak is None else (rak | m)
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    vorne_f = hai | tempo | rak | (R >= 70)
    leise = V <= V.rolling(50, min_periods=50).min()
    abstand = 1 - C / C.rolling(252, min_periods=126).max()
    trocken = (leise.astype(float).rolling(10, min_periods=1).max() > 0) & (abstand <= 0.25)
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
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n) & sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])]
            if sg.empty:
                continue
            fu = pd.Series(fn.zeichen(df)[0], index=r4.SP.index)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            fp = f'{H}/bausteine3/{tk}.csv'; fund = {}
            if os.path.exists(fp) and os.path.getsize(fp) > 5:
                b3 = pd.read_csv(fp, parse_dates=['tag']); fund = dict(zip(b3.tag, b3.fund))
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
                kg = kl in ('1 Garde', '2 Angriff') and geld == 'grün'
                ab = abschnitt(tag.year)
                vb = wort(U_bra.at[tag, br]) if br in U_bra else 'gleich ?'
                vs = wort(U_sek.at[tag, et]) if et in U_sek else 'gleich ?'
                gr = [f'B alle | Branche {vb}', f'B alle | Sektor {vs}']
                if kg:
                    rg = R.at[tag, tk]
                    kand = {'🏜️ trocken': bool(trocken.at[tag, tk]), '🚀 Rakete': bool(rak.at[tag, tk]),
                            '🦈 Hai': bool(hai.at[tag, tk]), '⚡ Tempo': bool(tempo.at[tag, tk]),
                            'führt': bool(fu.get(tag, False)), 'Rang ≥ 90': rg == rg and rg >= 90,
                            'Zahlen grün': fund.get(tag) == 'grün'}
                    gr += ['A Kraft + Geld'] + [f'A {k} {"ja" if v else "nein"}' for k, v in kand.items()]
                    gr += [f'B KG | Branche {vb}', f'B KG | Sektor {vs}']
                else:
                    gr.append('A nicht Kraft + Geld')
                for g in gr:
                    add(g, w); add(f'{g} | {ab}', w)
        except Exception as e:  # noqa: BLE001
            print(tk, e, file=sys.stderr)
    pd.to_pickle(S, f'{H}/dr2_teil{teil}.pkl')


def auswerten():
    T = {}
    for f in glob.glob(H + '/dr2_teil[0-3].pkl'):
        for k, v in pd.read_pickle(f).items():
            T[k] = T.get(k, 0) + v
    z = [f'{k:55s} n={int(s[4]):7d}  E20 {s[0]/s[1]:.2f}  E70 {s[2]/s[3]:.2f}' for k, s in sorted(T.items()) if s[4] >= 30]
    open(H + '/dreifach2_ergebnis.txt', 'w').write('\n'.join(z) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
