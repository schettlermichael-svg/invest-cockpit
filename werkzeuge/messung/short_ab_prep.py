"""Vorbereitung short_ab.py: je Tag und Titel „Branche schwach“ = mindestens 60 % der Titel seiner Branche (Revier,
ab 5 Titeln) unter ihrer 150-Tage-Linie."""
import pandas as pd
C = pd.read_pickle('kurs_matrix.pkl').dropna(how='all').ffill(limit=5); rv = pd.read_csv('revier.csv').set_index('ticker')
unter = C < C.rolling(150, min_periods=150).mean(); gilt = C.rolling(150, min_periods=150).mean().notna()
out = pd.DataFrame(False, index=C.index, columns=C.columns)
for b, tks in rv.groupby('branche').groups.items():
    t = [x for x in tks if x in C.columns]
    if len(t) < 5: continue
    ant = unter[t].sum(1) / gilt[t].sum(1).where(lambda s: s > 0)
    for x in t: out[x] = (ant >= 0.6).values
out.to_pickle('branche_schwach.pkl'); print(out.values.mean())
