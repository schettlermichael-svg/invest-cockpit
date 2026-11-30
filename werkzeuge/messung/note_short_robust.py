"""Short-Note robust (30.11.2026): Setups abbruch und abwaerts, Short-E = Ø Weg nach unten / Ø Weg nach oben in ATR,
jeder Lauf bei 15 ATR gekappt, ohne 15.02.–31.05.2020. Note wie zirkel.note: D = Momentum unten (schwächste 2 %),
A+ = Zirkel ✓ und RS am Tief, A = eines davon, B = Rest. Dazu Bausteine mit/ohne, Zufall short alle Tage, Zeitabschnitte."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); S = {}
def ja(x): return str(x).strip().lower() in ('true', '1', '1.0')
def add(g, w, n=1):
    s = S.setdefault(g, np.zeros(5)); s[:4] += w; s[4] += n
teil = int(sys.argv[1])
for f in sorted(glob.glob(H + '/signale/*.csv'))[teil::4]:
    tk = os.path.basename(f)[:-4]
    try:
        if os.path.getsize(f) < 10: continue
        sg = pd.read_csv(f, parse_dates=['tag'])
        if 'atr' not in sg or 'setup' not in sg: continue
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
        df = df[(df.Close > 0) & (df.High >= df.Low)].dropna()
        h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close')); n = len(c)
        pos = df.index.get_indexer(sg.tag); sg = sg[pos >= 0].assign(i=pos[pos >= 0]); sg = sg[(sg.atr > 0) & (sg.i + 70 < n)]
        crash = (sg.tag >= '2020-02-15') & (sg.tag <= '2020-05-31'); sg = sg[~crash]
        # Zufall short: jeder Signaltag (alle Tage der Reihe)
        for d in sg[['i', 'atr']].itertuples(index=False):
            i, a = int(d.i), float(d.atr); w = []
            for N in (20, 70):
                w += [min(max(c[i] - l[i+1:i+N+1].min(), 0) / a, 15), min(max(h[i+1:i+N+1].max() - c[i], 0) / a, 15)]
            add('Zufall short alle Tage', np.array(w))
        st = sg[sg.setup.isin(['abbruch', 'abwaerts'])]
        bp = f'{H}/bausteine/{tk}.csv'
        if not len(st) or not (os.path.exists(bp) and os.path.getsize(bp) > 10): continue
        st = st.merge(pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag'), on='tag', how='left')
        for d in st.itertuples(index=False):
            d = d._asdict(); i, a = int(d['i']), float(d['atr']); w = []
            for N in (20, 70):
                w += [min(max(c[i] - l[i+1:i+N+1].min(), 0) / a, 15), min(max(h[i+1:i+N+1].max() - c[i], 0) / a, 15)]
            w = np.array(w)
            zk = d.get('zirkel') == '✓'; tief = ja(d.get('rs_tief')); mo = ja(d.get('mom_ab'))
            rang = pd.to_numeric(d.get('rang'), errors='coerce')
            note = 'D' if mo else 'A+' if zk and tief else 'A' if zk or tief else 'B'
            add('Setups short alle', w); add(f'Setup {d["setup"]}', w); add(f'Note {note}', w)
            add(f'Richtung {"✓" if d.get("richtung") == "ab" else "✗"}', w)
            for nm, v in (('Zirkel ✓', zk), ('RS am Tief', tief), ('Momentum unten', mo), ('Rang ≤ 30', rang <= 30)):
                add(f'{nm} {"mit" if v else "ohne"}', w)
            j = d['tag'].year; jj = '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'
            add(f'{jj} alle', w); add(f'{jj} Note {note}', w)
    except Exception as e: print(tk, e, file=sys.stderr)
pd.to_pickle(S, f'{H}/nshort_teil{teil}.pkl')
