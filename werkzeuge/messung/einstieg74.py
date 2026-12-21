"""RS-Momentum im Pine-Script (einstieg74.py, 21.12.2026, Micky: „ist RS Momentum auch mit drin?“ → „ja bitte“ = erst
messen). App „vorne“ (rueckenwind.vorne): Rang ≥ 70 ODER ⚡ RS-Tempo (Steigung RS-Linie 4 W unter den besten 10 % des
Reviers) ODER ⭐ RS vor dem Kurs (RS-Linie ≤ 1 % unter ihrem 52-W-Hoch, Kurs > 3 % unter seinem) ODER 🚀 (1M/3M/6M unter
den besten 2 %). Pine sieht nur den Titel und SPY: RS-Wert (fest), ⭐ exakt, Richtung der RS-Linie exakt, RS-Tempo mit
fester Schwelle. Frage: Welche Pine-Regel trifft „vorne“ am besten? Revier kurse/*.csv, 89 Stichtage 12/2024–11/2026."""
import glob, os, numpy as np, pandas as pd
C = {}
for f in glob.glob('kurse/*.csv'):
    tk = os.path.basename(f)[:-4]
    if tk.startswith('_') or tk in ('QQQ', 'IWM'):
        continue
    C[tk] = pd.read_csv(f, index_col=0, parse_dates=True)['Close']
C = pd.DataFrame(C).sort_index(); C = C[C.index >= '2023-01-01']
spy = C.pop('SPY')
wert = sum(w * (C / C.shift(63 * k) - 1) for k, w in ((1, .4), (2, .2), (3, .2), (4, .2)))
rs = C.div(spy, axis=0)
tempo = (rs / rs.shift(20) - 1) * 100; vortempo = (rs.shift(20) / rs.shift(40) - 1) * 100
stern = (rs >= .99 * rs.rolling(252, min_periods=200).max()) & (C < .97 * C.rolling(252, min_periods=200).max())
mom = {n: C / C.shift(n) - 1 for n in (22, 67, 126)}
tage = [t for t in C.index if t >= pd.Timestamp('2024-12-01')][::5]
Z, tschw = [], []
for t in tage:
    w = wert.loc[t].dropna()
    if len(w) < 500:
        continue
    ix = w.index
    rang = (w.rank(pct=True) * 98 + 1).round()
    te = tempo.loc[t].reindex(ix)
    blitz = te >= te.quantile(.90)
    rak = pd.concat([(m.loc[t].reindex(ix) >= m.loc[t].reindex(ix).quantile(.98)) for m in mom.values()], axis=1).any(axis=1)
    st = stern.loc[t].reindex(ix).fillna(False)
    vorne = (rang >= 70) | blitz | st | rak
    tschw.append(te.quantile(.90))
    Z.append(pd.DataFrame({'t': t, 'vorne': vorne, 'w': w, 'st': st, 'te': te, 'vt': vortempo.loc[t].reindex(ix),
                           'rang70': rang >= 70, 'blitz': blitz, 'rak': rak}))
D = pd.concat(Z)
T = pd.Series(tschw)
aus = [__doc__.split('\n')[0], '', f'Stichtage {D.t.nunique()} · Titel je Tag Ø {len(D) / D.t.nunique():.0f} · „vorne“ Ø {D.vorne.mean():.0%} des Reviers',
       f'Anteil an „vorne“: Rang ≥ 70 {D[D.vorne].rang70.mean():.0%} · ⚡ {D[D.vorne].blitz.mean():.0%} · ⭐ {D[D.vorne].st.mean():.0%} · 🚀 {D[D.vorne].rak.mean():.0%}',
       f'⚡-Schwelle (RS-Tempo 4 W, 90 %-Quantil): Median {T.median():.1f} % · 10–90 %: {T.quantile(.1):.1f}–{T.quantile(.9):.1f} %', '']
steigt = (D.te > 0)
regeln = [('RS-Wert ≥ 15 %', D.w >= .15),
          ('RS-Wert ≥ 15 % oder ⭐', (D.w >= .15) | D.st),
          (f'RS-Wert ≥ 15 % oder ⭐ oder RS-Tempo ≥ {T.median():.0f} %', (D.w >= .15) | D.st | (D.te >= round(T.median()))),
          ('RS-Wert ≥ 15 % oder ⭐ oder RS-Linie steigt', (D.w >= .15) | D.st | steigt),
          ('Perf 6M > 20 % (heute)', None)]
z = []
for n, m in regeln:
    if m is None:
        continue
    erf = (m & D.vorne).sum() / D.vorne.sum(); rein = (m & D.vorne).sum() / m.sum()
    je = D.assign(m=m).groupby('t').apply(lambda g: (g.m & g.vorne).sum() / max(g.vorne.sum(), 1))
    z.append((n, f'{erf:.0%}', f'{rein:.0%}', f'{je.quantile(.1):.0%}', f'{m.mean():.0%}'))
aus.append(pd.DataFrame(z, columns=['Pine-Regel', 'fängt von „vorne“', 'davon wirklich vorne', 'schwache Tage (10 %)',
                                    'Anteil des Reviers']).to_string(index=False))
open('einstieg74_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
