"""Gelände je Sektor und je Branche (einstieg59.py, 09.12.2026, Micky: „wenn die wenigen riesen den s&p prägen können
dann nicht normale leader trotzdem gut laufen. KI ist ja im Moment sehr instabil. dafür andere branchen und sektoren
nicht“ – gewählt: Sektor und Branche messen). Fälle wie einstieg51 (E1–E7 Kraft · Rang ≥ 70, Kronleuchter, 10 Jahre).
Sektor-Gelände: Sektor-ETF des Titels (revier.csv) über seiner 200er, die höher steht als vor 20 Tagen.
Branchen-Gelände: gleich gewichtete Titel der Branche im Revier (≥ 5 Titel) als Index, über steigender 200er.
Gezeigt: je Gelände allein (Trennung), S&P × Sektor, S&P × Branche, Hai-Radar (einstieg57/58: Z oder A15) × Sektor /
Branche. vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 über „beides steigt nicht“ bzw. über dem Vergleich.
Aufruf: python3 einstieg59.py"""
import glob, numpy as np, pandas as pd
import klassen_robust as kr, einstieg38 as e38, einstieg52 as e52, einstieg58 as e58


def steigt(s):
    m = s.rolling(200, min_periods=180).mean()
    return (s > m) & (m > m.shift(20))


D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
K = D[D.sig & (D.rang >= 70)].copy()
gel, _, _, sp = e52.zustaende()
rv = pd.read_csv('revier.csv', keep_default_na=False).set_index('ticker')
C, _, _ = kr.matrizen()
# Sektor
sek = {}
for et in rv.etf.unique():
    try:
        s = pd.read_csv(f'kurse/{et}.csv', index_col=0, parse_dates=True)['Close'].dropna()
        sek[et] = steigt(s)
    except Exception:  # noqa: BLE001
        pass
# Branche
T = [c for c in C.columns if c in rv.index]
r = C[T].pct_change(fill_method=None)
bra = {}
for b, g in rv.loc[T].groupby('branche').groups.items():
    g = [t for t in g if t in r.columns]
    if len(g) < 5:
        continue
    rr = r[g].where(r[g].abs() < 0.5)
    idx = (1 + rr.mean(axis=1).fillna(0)).cumprod()
    bra[b] = steigt(idx)


def wert(m, schl, tk, tag):
    s = m.get(schl)
    if s is None:
        return np.nan
    v = s.get(tag, np.nan) if hasattr(s, 'get') else np.nan
    return float(v) if v == v else np.nan


K['gel'] = gel.reindex(K.tag).fillna(False).to_numpy(bool)
K['sek'] = [wert(sek, rv.at[tk, 'etf'] if tk in rv.index else None, tk, t) for tk, t in zip(K.tk, K.tag)]
K['bra'] = [wert(bra, rv.at[tk, 'branche'] if tk in rv.index else None, tk, t) for tk, t in zip(K.tk, K.tag)]
W = e58.bausteine(sp.index); w = (W['Z'] | W['A15'])
K['hai'] = (~K.gel) & w.reindex(K.tag).fillna(False).to_numpy(bool)
K['see'] = (~K.gel) & ~K.hai


def m(x, vj=None):
    if len(x) < 30:
        return (len(x), np.nan, '', '')
    je = x.groupby('abschn', observed=True).kk.mean()
    vorn = '' if vj is None else int(sum(je.get(a) > vj.get(a) for a in je.index if je.get(a) == je.get(a) and vj.get(a, np.nan) == vj.get(a, np.nan)))
    return (len(x), round(x.kk.mean(), 2), ' / '.join(f'{a}: {b:+.2f}' for a, b in je.items() if b == b), vorn)


aus = [__doc__.split('\n')[0], '', f'Fälle mit Sektor-Gelände: {K.sek.notna().mean():.0%} · mit Branchen-Gelände: {K.bra.notna().mean():.0%}', '']
zz = []
for nm, col in (('S&P (heute)', 'gel'), ('Sektor-ETF', 'sek'), ('Branche (Revier)', 'bra')):
    x = K[K[col].notna()] if col != 'gel' else K
    a, b = x[x[col].astype(bool)], x[~x[col].astype(bool)]
    zz.append((nm,) + m(a) + m(b)[:2] + (round(a.kk.mean() - b.kk.mean(), 2),))
aus += ['--- Je Gelände allein: steigt gegen steigt nicht ---',
        pd.DataFrame(zz, columns=['Gelände', 'n steigt', 'Ø R steigt', 'je Abschnitt', 'vorn', 'n nicht', 'Ø R nicht', 'Trennung']).to_string(index=False)]
for nm, col in (('Sektor', 'sek'), ('Branche', 'bra')):
    x = K[K[col].notna()].copy(); x[col] = x[col].astype(bool)
    vj = x[~x.gel & ~x[col]].groupby('abschn', observed=True).kk.mean()
    zz = [(f'S&P steigt, {nm} steigt',) + m(x[x.gel & x[col]], vj), (f'S&P steigt, {nm} nicht',) + m(x[x.gel & ~x[col]], vj),
          (f'S&P nicht, {nm} steigt',) + m(x[~x.gel & x[col]], vj), (f'S&P nicht, {nm} nicht',) + m(x[~x.gel & ~x[col]], vj),
          (f'🌊 Korrektur, {nm} steigt',) + m(x[x.see & x[col]], vj), (f'🌊 Korrektur, {nm} nicht',) + m(x[x.see & ~x[col]], vj),
          (f'🦈 Haie, {nm} steigt',) + m(x[x.hai & x[col]], vj), (f'🦈 Haie, {nm} nicht',) + m(x[x.hai & ~x[col]], vj)]
    aus += ['', f'--- S&P bzw. Hai-Radar × {nm}-Gelände (vorn gegen „S&P nicht, {nm} nicht“) ---',
            pd.DataFrame(zz, columns=['Lage', 'n', 'Ø R', 'je Abschnitt', 'vorn']).to_string(index=False)]
pd.set_option('display.width', 250)
open('einstieg59_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
