"""RS-Rang im Pine-Script ersetzbar? (einstieg73.py, 21.12.2026, Micky: „warum ist der rs rang nicht im code?“ – gewählt:
„erst messen, dann entscheiden“). Pine sieht nur den einen Titel, nicht das Revier. Frage: Wie gut trifft eine FESTE
Schwelle des gewichteten RS-Werts (IBD: kumuliert 3/6/9/12 M, 40/20/20/20 – rueckenwind._wert) den App-Rang ≥ 70?
Revier: kurse/*.csv (1.912 Titel), Tage 2024-12 bis 2026-11, je 5. Handelstag. Vergleich: Perf 6M > 20 % (heutiger Ersatz)."""
import glob, os, numpy as np, pandas as pd
C = {}
for f in glob.glob('kurse/*.csv'):
    tk = os.path.basename(f)[:-4]
    if tk.startswith('_') or tk in ('SPY', 'QQQ', 'IWM'):
        continue
    s = pd.read_csv(f, index_col=0, parse_dates=True, usecols=[0, 4]).iloc[:, 0] if False else pd.read_csv(f, index_col=0, parse_dates=True)['Close']
    C[tk] = s
C = pd.DataFrame(C).sort_index()
C = C[C.index >= '2023-06-01']
Q = 63
wert = sum(w * (C / C.shift(Q * k) - 1) for k, w in ((1, .4), (2, .2), (3, .2), (4, .2)))   # volle Historie wie IBD
p6 = C / C.shift(126) - 1
tage = [t for t in wert.index if t >= pd.Timestamp('2024-12-01')][::5]
zeilen, schw = [], []
for t in tage:
    w = wert.loc[t].dropna()
    if len(w) < 500:
        continue
    rang = (w.rank(pct=True) * 98 + 1).round()
    top = rang >= 70
    schw.append((t, float(w[top].min()), float(np.quantile(w, 0.704))))
    zeilen.append(pd.DataFrame({'w': w, 'top': top, 'p6': p6.loc[t].reindex(w.index), 't': t}))
D = pd.concat(zeilen)
S = pd.DataFrame(schw, columns=['tag', 'min_top', 'q70']).set_index('tag')
aus = [__doc__.split('\n')[0], '', f'Tage: {len(S)} · Titel je Tag Ø {len(D) / len(S):.0f}', '',
       '--- Schwelle des RS-Werts für Rang 70 (Wert des schwächsten Titels mit Rang ≥ 70) ---',
       f'Median {S.min_top.median():+.1%} · 10 %-Quantil {S.min_top.quantile(.1):+.1%} · 90 %-Quantil {S.min_top.quantile(.9):+.1%} · '
       f'kleinster {S.min_top.min():+.1%} · größter {S.min_top.max():+.1%}',
       'je Quartal: ' + ' · '.join(f'{q}: {v:+.1%}' for q, v in S.min_top.groupby(S.index.to_period("Q")).median().items()), '',
       '--- Treffer gegen App-Rang ≥ 70 (Erfassung = Anteil der Rang-70-Titel, die die Regel fängt; Reinheit = Anteil der '
       'gefangenen Titel mit Rang ≥ 70) ---']
reg = [('Perf 6M > 20 % (heute im Script)', D.p6 > .20), ('Perf 6M > 10 % (Prompt A)', D.p6 > .10)]
for x in (0.10, 0.15, 0.20, 0.25, 0.30):
    reg.append((f'RS-Wert ≥ {x:.0%}', D.w >= x))
z = []
for n, m in reg:
    erf = (m & D.top).sum() / D.top.sum(); rein = (m & D.top).sum() / max(m.sum(), 1)
    je_t = D.assign(m=m).groupby('t').apply(lambda g: (g.m & g.top).sum() / max(g.top.sum(), 1))
    z.append((n, f'{erf:.0%}', f'{rein:.0%}', f'{je_t.quantile(.1):.0%}'))
aus.append(pd.DataFrame(z, columns=['Regel', 'Erfassung', 'Reinheit', 'Erfassung an schlechten Tagen (10 %)']).to_string(index=False))
open('einstieg73_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
