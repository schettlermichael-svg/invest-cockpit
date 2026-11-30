"""Aufbruch und Fortsetzung je Note nach Überhang (Messung 30.11.2026, HWM-Frage). Feste Stufen, Vergleich mit dem
Zufall in derselben Stufe (nicht gegen den Zeitpunkt bereinigt). Ergebnis: aufbruch_ueberhang_ergebnis_30112026.txt"""
import sys, os, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser('~/mnt/Apps/messung_10j'))
import ueberhang as u
from multiprocessing import Pool
H = u.H
B = ((0, 30, '0–30 %'), (30, 60, '30–60 %'), (60, 101, 'über 60 %'))
def t(tk):
    out = []
    try:
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
        if 'atr' not in sg: return out
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume')); n = len(c)
        uh = u.ueberhang(h, l, c, v)
        pos = df.index.get_indexer(sg['tag']); sg = sg[pos >= 0].assign(i=pos[pos >= 0])
        sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
        bp = f'{H}/bausteine/{tk}.csv'
        if os.path.exists(bp) and os.path.getsize(bp) > 10:
            bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
            sg = sg.merge(bs, on='tag', how='left')
        for d in sg.itertuples(index=False):
            d = d._asdict(); i, a = int(d['i']), float(d['atr'])
            if uh[i] != uh[i]: continue
            s = d.get('setup')
            g = 'Aufbruch' if s == 'aufbruch' else 'Fortsetzung' if s == 'fortsetzung' else ('Zufall' if i % 5 == 0 else None)
            if not g: continue
            rang = pd.to_numeric(d.get('rang'), errors='coerce')
            note = ('A+' if u._ja(d.get('mom_auf')) and rang >= 70 else 'A' if u._ja(d.get('rs_vor_kurs')) or rang >= 70 else 'B') if g != 'Zufall' else ''
            out.append((g, note, float(uh[i]), max(h[i+1:i+71].max()-c[i],0)/a, max(c[i]-l[i+1:i+71].min(),0)/a))
    except Exception:
        pass
    return out
if __name__ == '__main__':
    tk = sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/signale/*.csv'))
    with Pool(4) as p: rows = [r for x in p.imap_unordered(t, tk, chunksize=8) for r in x]
    x = pd.DataFrame(rows, columns=['g', 'note', 'uh', 'mga', 'mua'])
    x['b'] = pd.cut(x.uh, [-1, 30, 60, 101], labels=[b[2] for b in B])
    for (g, note), y in x.groupby(['g', 'note']):
        z = ' · '.join(f'{b}: E70 {w.mga.sum()/w.mua.sum():.2f} (n={len(w)})' for b, w in y.groupby('b', observed=True))
        print(f'{g:12s} {note or "-":3s} {z}')
