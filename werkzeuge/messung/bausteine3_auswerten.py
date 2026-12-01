"""Auswertung bausteine3: Long-Setups nach Lage, Jahreszeit, Halt, Fundament – robust (15 ATR, ohne 15.02.–31.05.2020),
E20/E70, gesamt und je Zeitabschnitt."""
import os, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); S = {}
def add(g, w):
    s = S.setdefault(g, np.zeros(5)); s[:4] += w; s[4] += 1
for f in sorted(glob.glob(H + '/bausteine3/*.csv')):
    tk = os.path.basename(f)[:-4]
    try:
        b = pd.read_csv(f, parse_dates=['tag'])
        if b.empty: continue
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])[['tag', 'atr', 'setup']]
        b = b.merge(sg, on=['tag', 'setup'], how='left')
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
        h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close')); n = len(c)
        for d in b.itertuples(index=False):
            i = df.index.get_indexer([d.tag])[0]; a = d.atr
            if i < 0 or not a > 0 or i + 70 >= n or pd.Timestamp('2020-02-15') <= d.tag <= pd.Timestamp('2020-05-31'): continue
            w = []
            for N in (20, 70):
                w += [min(max(h[i+1:i+N+1].max() - c[i], 0) / a, 15), min(max(c[i] - l[i+1:i+N+1].min(), 0) / a, 15)]
            w = np.array(w); j = d.tag.year
            ab = '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'
            ph = {1: '1 Basis', 2: '2 Aufwärts', 3: '3 Verteilung', 4: '4 Abwärts'}.get(d.phase if d.phase == d.phase else 0, 'jung')
            merk = [f'Lage {d.lage}', f'Jahreszeit {ph}', f'Halt {d.halt}', f'Fundament {d.fund}']
            add('alle', w); add(f'{ab} | alle', w)
            for m in merk:
                add(m, w); add(f'{ab} | {m}', w)
            add(f'Jahreszeit {ph} | Halt {d.halt}', w)
    except Exception as e: print(tk, e)
z = [f'{k:44s} n={int(s[4]):7d}  E20 {s[0]/s[1]:.2f}  E70 {s[2]/s[3]:.2f}' for k, s in sorted(S.items()) if s[4] >= 30]
open(H + '/bausteine3_ergebnis.txt', 'w').write('\n'.join(z) + '\n'); print('\n'.join(x for x in z if not x.startswith('20')))
