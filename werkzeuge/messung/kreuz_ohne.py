"""Kreuzung 100/350 ohne Rücksetzer in 60 Tagen – warum? (02.12.2026) Aufteilung: durchgestartet (Kurs an Tag 60 über
dem Kreuzungskurs, nie 3 ATR darunter) · gefallen (Stopp 3 ATR getroffen oder unter die 50er) · sonst. Je Gruppe Anzahl
und R des direkten Einstiegs (Stopp 3 ATR, 70 Tage, Gewinne bei 10 R gekappt). Alle Titel, jedes Gelände."""
import os, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
Z = []
for p in sorted(glob.glob(H + '/kurse/*.csv')):
    df = pd.read_csv(p, index_col=0, parse_dates=True)
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
    if len(df) < 500:
        continue
    o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close')); n = len(c)
    pc = np.r_[np.nan, c[:-1]]
    atr = pd.Series(np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)).rolling(14).mean().to_numpy()
    cs = pd.Series(c); s50 = cs.rolling(50).mean().to_numpy()
    m1, m2 = cs.rolling(100).mean().to_numpy(), cs.rolling(350).mean().to_numpy()
    ue = m1 > m2; kr = ue & ~np.r_[True, ue[:-1]] & ~np.isnan(m2)
    h10 = pd.Series(h).rolling(10).max().to_numpy()
    r15 = ((h10 - c) >= 1.5 * atr) & ((h10 - c) <= 3 * atr) & (c > s50)
    for i in np.where(kr)[0]:
        if i < 360 or i + 71 >= n or not atr[i] > 0:
            continue
        mit = any(ue[k] and r15[k] for k in range(i + 1, i + 61))
        st = c[i] - 3 * atr[i]; tr = l[i + 1:i + 71] <= st
        r = ((min(o[i + 1 + tr.argmax()], st) if tr.any() else c[i + 70]) - c[i]) / (3 * atr[i])
        if mit:
            g = 'Rücksetzer kam'
        elif tr[:60].any() or (c[i + 1:i + 61] < s50[i + 1:i + 61]).any():
            g = 'kein Rücksetzer – gefallen'
        elif c[i + 60] > c[i]:
            g = 'kein Rücksetzer – durchgestartet'
        else:
            g = 'kein Rücksetzer – seitwärts'
        Z.append((g, min(r, 10), (c[i + 60] / c[i] - 1) * 100))
d = pd.DataFrame(Z, columns=['g', 'r', 'kurs60'])
t = d.groupby('g').agg(n=('r', 'size'), R=('r', 'mean'), Treffer=('r', lambda x: (x > 0).mean() * 100), Kurs_Tag60=('kurs60', 'median')).round(2)
t['Anteil %'] = (t.n / t.n.sum() * 100).round(0)
open(H + '/kreuz_ohne_ergebnis.txt', 'w').write(t.to_string() + '\n'); print(t.to_string())
