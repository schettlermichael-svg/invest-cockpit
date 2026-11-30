"""Klassen, Volumen-Zufluss, Geld der Branche, Einzelkämpfer – Messung 30.11.2026 (Micky: „kann man das nicht auch
messen?"). Long, E_N (Faith) = Ø MGA ÷ Ø MUA über N Tage in ATR des Signaltags, ohne Blick in die Zukunft.
Regeln wie rueckenwind.py (Stand 30.11.2026), aus Tageskursen der 10 Jahre:
- Front: Richtung der RS-Linie (4 Wochen gegen die 4 davor), 🦈 RS am 52W-Hoch (≥ 99 %) und Kurs nicht (< 97 %)
- Truppen: Volumen an steigenden ÷ fallenden Tagen (50) – ab 1,1 Zufluss, unter 0,9 Abfluss; trocken (leisester Tag
  seit 50 in den letzten 10, bis 25 % unter dem Hoch) zählt wie Zufluss
- Klasse 1 Garde · 2 Angriff · 3 Vorhut · 4 Ohne Nachschub · 5 Rückzug (rueckenwind.klasse)
- 💰 Geld der Branche: Sektor (ETF-Gruppe) und Branche des heutigen Reviers, gleichgewichtete Indizes, Wochen-RS gegen
  SPY → Stärke (RS ÷ Schnitt 26 Wochen, geglättet 4) und Schwung (Änderung in 6 Wochen) → Feld; grün = beide vorne
  (führend/erstarkend) ohne Ermüdend, gelb = eines vorne, rot = keines (ohne Thema, wie die App ohne Thema)
- 🐺 Einzelkämpfer: Garde oder Angriff, Branche nicht vorne
Note wie in der App (A+ = 🚀 und Rang ≥ 70 · A = 🦈, Rang ≥ 70 oder ⚡ RS-Tempo · B).
Aufruf: python3 klassen.py   (braucht kurs_matrix.pkl aus rs_tempo.py, rang.pkl, revier.csv neben dem Skript)"""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
NS = (20, 50, 70)
KLASSEN = ('1 Garde', '2 Angriff', '3 Vorhut', '4 Ohne Nachschub', '5 Rückzug')


def ja(x):
    return str(x).strip().lower() in ('true', '1', '1.0')


def matrizen():
    C = pd.read_pickle(H + '/kurs_matrix.pkl')
    p = H + '/vol_matrix.pkl'
    if os.path.exists(p):
        V = pd.read_pickle(p)
    else:
        V = {}
        for f in glob.glob(H + '/kurse/*.csv'):
            d = pd.read_csv(f, index_col=0, parse_dates=True)
            V[os.path.basename(f)[:-4]] = d.loc[d['Close'] > 0, 'Volume']
        V = pd.DataFrame(V)
        V.to_pickle(p)
    spy = C['SPY']
    C, V = C.reindex(spy.index), V.reindex(spy.index)
    return C, V, spy


def felder(C, spy, gruppen):
    """Feld je Gruppe und Tag (wöchentlich, ab dem Freitag gültig) wie sektoren.reihen/feld."""
    aus = {}
    for name, mit in gruppen.items():
        g = [m for m in mit if m in C.columns]
        if len(g) < 5:
            continue
        kurs = 100 * (1 + C[g].pct_change(fill_method=None).iloc[1:].mean(axis=1, skipna=True)).cumprod()
        rs = (kurs / spy.reindex(kurs.index)).resample('W-FRI').last().dropna()
        st = (100 * rs / rs.rolling(26).mean()).ewm(span=4).mean()
        sw = 100 + st.diff(6)
        f = pd.Series(np.where(st >= 100, np.where(sw >= 100, 'Führend', 'Ermüdend'),
                               np.where(sw >= 100, 'Erstarkend', 'Abgehängt')), index=st.index)
        f[st.isna() | sw.isna()] = None
        aus[name] = f.reindex(C.index, method='ffill')
    return pd.DataFrame(aus)


def main():
    C, V, spy = matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker')
    rv = rv[rv.index.isin(C.columns)]
    F_sek = felder(C, spy, rv.groupby('etf').groups)
    F_bra = felder(C, spy, rv.groupby('branche').groups)
    # Front
    rs = C.div(spy, axis=0)
    jetzt = rs / rs.shift(20) - 1                 # Klasse braucht nur „steigt“ (jetzt > 0), nicht davor
    steigt = jetzt > 0
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo_spitze = jetzt.rank(axis=1, pct=True) >= 0.90
    # Truppen
    ret = C.pct_change(fill_method=None)
    auf = (V.where(ret > 0, 0)).rolling(50, min_periods=50).sum()
    ab = (V.where(ret < 0, 0)).rolling(50, min_periods=50).sum()
    ud = auf / ab.replace(0, np.nan)
    leise = V <= V.rolling(50, min_periods=50).min()
    abstand = 1 - C / C.rolling(252, min_periods=126).max()
    trocken = (leise.astype(float).rolling(10, min_periods=1).max() > 0) & (abstand <= 0.25)
    zu = trocken | (ud >= 1.1)
    klasse = pd.DataFrame(np.where(~(hai | steigt), 5, np.where(zu, np.where(hai, 1, 2), np.where(ud < 0.9, 4, 3))),
                          index=C.index, columns=C.columns)
    klasse[jetzt.isna() & ~hai] = 0
    R = pd.read_pickle(H + '/rang.pkl')
    R = R[R.count(axis=1) > 500].reindex(C.index)
    # Neue Ordnung (Entwurf 30.11.2026): Front vorne = 🦈, ⚡, 🚀 (beste 2 % über 1/3/6 Monate) oder Rang ≥ 70
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98
        rak = m if rak is None else (rak | m)
    vorne_f = hai | tempo_spitze | rak | (R.reindex(columns=C.columns) >= 70)
    NEU = {('vorne', 'grün'): '1 Garde', ('vorne', 'gelb'): '2 Angriff', ('vorne', 'rot'): '4 Einzelkämpfer',
           ('steigt', 'grün'): '2 Angriff', ('steigt', 'gelb'): '3 Vorhut', ('steigt', 'rot'): '4 Ohne Nachschub'}
    S = {}

    def add(g, w):
        s = S.setdefault(g, np.zeros(7)); s[:6] += w; s[6] += 1

    for f in sorted(glob.glob(H + '/signale/*.csv')):
        tk = os.path.basename(f)[:-4]
        if tk not in rv.index or tk not in C.columns:
            continue
        try:
            sg = pd.read_csv(f, parse_dates=['tag'])
            if 'atr' not in sg or 'setup' not in sg:
                continue
            df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close'))
            n = len(c)
            pos = df.index.get_indexer(sg['tag'])
            sg = sg[pos >= 0].assign(i=pos[pos >= 0])
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
            lang = sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])
            sg = sg[lang | (sg['i'] % 5 == 0)]
            bp = f'{H}/bausteine/{tk}.csv'
            if os.path.exists(bp) and os.path.getsize(bp) > 10:
                bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
                sg = sg.merge(bs, on='tag', how='left')
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            for d in sg.itertuples(index=False):
                d = d._asdict()
                i, a, tag = int(d['i']), float(d['atr']), d['tag']
                if tag not in klasse.index:
                    continue
                k = int(klasse.at[tag, tk])
                if not k:
                    continue
                fs = F_sek.at[tag, et] if et in F_sek else None
                fb = F_bra.at[tag, br] if br in F_bra else None
                if not isinstance(fs, str) or not isinstance(fb, str):
                    continue
                vorne = sum(x in ('Führend', 'Erstarkend') for x in (fs, fb))
                geld = 'grün' if vorne == 2 and 'Ermüdend' not in (fs, fb) else 'gelb' if vorne else 'rot'
                einzel = k in (1, 2) and fb not in ('Führend', 'Erstarkend')
                u = ud.at[tag, tk]
                tr = 'Zufluss' if bool(zu.at[tag, tk]) else 'Abfluss' if u == u and u < 0.9 else 'gemischt'
                w = []
                for N in NS:
                    w += [max(h[i + 1:i + N + 1].max() - c[i], 0) / a, max(c[i] - l[i + 1:i + N + 1].min(), 0) / a]
                w = np.array(w)
                kn = KLASSEN[k - 1]
                fr = 'vorne' if bool(vorne_f.at[tag, tk]) else 'steigt' if bool(steigt.at[tag, tk]) else 'fällt'
                neu = '5 Rückzug' if fr == 'fällt' else NEU[(fr, geld)]
                gruppen = []
                if d['i'] % 5 == 0:
                    gruppen += [f'Neu Zufall | {neu}', f'Neu Zufall | {neu} · {fr}']
                    gruppen += ['Zufall | alle', f'Zufall | Klasse {kn}', f'Zufall | 💰 {geld}', f'Zufall | Volumen {tr}',
                                f'Zufall | Klasse {kn} · 💰 {geld}']
                    if k in (1, 2):
                        gruppen.append('Zufall | Garde/Angriff ' + ('🐺 Einzelkämpfer' if einzel else 'Branche vorne'))
                if d.get('setup') in ('fortsetzung', 'aufbruch', 'ruecktest'):
                    rang = pd.to_numeric(d.get('rang'), errors='coerce')
                    tp = bool(tempo_spitze.at[tag, tk])
                    note = ('A+' if ja(d.get('mom_auf')) and rang >= 70 else
                            'A' if ja(d.get('rs_vor_kurs')) or rang >= 70 or tp else 'B')
                    gruppen += [f'Neu Setups | {neu}', f'Neu Note {note} | {neu}']
                    for pre in ('Setups', f'Note {note}'):
                        gruppen += [f'{pre} | alle', f'{pre} | Klasse {kn}', f'{pre} | 💰 {geld}', f'{pre} | Volumen {tr}']
                        if k in (1, 2):
                            gruppen.append(f'{pre} | Garde/Angriff ' + ('🐺 Einzelkämpfer' if einzel else 'Branche vorne'))
                for g in gruppen:
                    add(g, w)
        except Exception as e:  # noqa: BLE001
            print(tk, e, file=sys.stderr)
    zeilen = [f'{k:52s} n={int(s[6]):8d}  E20 {s[0]/s[1]:.2f}  E50 {s[2]/s[3]:.2f}  E70 {s[4]/s[5]:.2f}'
              for k, s in sorted(S.items()) if s[6] >= 30]
    print('\n'.join(zeilen))
    open(H + '/klassen_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')


if __name__ == '__main__':
    if sys.argv[1:] == ['matrix']:
        matrizen(); print('Matrix fertig')
    else:
        main()
