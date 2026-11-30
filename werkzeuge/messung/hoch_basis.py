"""Basis zu hoch_naehe.py (30.11.2026): an JEDEM Tag – was kommt binnen 20 Tagen zuerst, Schluss + 1 ATR oder Schluss − 2 ATR
(gleicher Tag = abprallen)? Dazu dasselbe am neuen 52-Wochen-Hoch und 0–2 % darunter, jeweils mit Ziel Schluss + 1 ATR
(nicht Hoch + 1 ATR), getrennt nach Gelände. Und Ø Ergebnis in R bei Ziel +1 ATR / Stopp −2 ATR / sonst Schluss Tag 20
(1 R = 2 ATR). Ohne 15.02.–31.05.2020."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean()
GEL = {'Aufwärts': (SP > s200) & (s200 > s200.shift(20)), 'Korrektur': SP <= 0.9 * SP.rolling(252, min_periods=126).max()}
S = {}
def add(g, m, br, ab, R):
    if m.any():
        v = S.setdefault(g, np.zeros(4)); v += [m.sum(), br[m].sum(), ab[m].sum(), R[m].sum()]
teil = int(sys.argv[1])
for f in sorted(glob.glob(H + '/kurse/*.csv'))[teil::4]:
    tk = os.path.basename(f)[:-4]
    if tk == 'SPY': continue
    try:
        df = pd.read_csv(f, index_col=0, parse_dates=True).dropna(); df = df[(df.Close > 0) & (df.High >= df.Low)]
        if len(df) < 300: continue
        h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close')); n = len(c)
        tr = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
        a = pd.Series(tr).rolling(14).mean().to_numpy()
        ok = (np.arange(n) >= 260) & (np.arange(n) + 20 < n) & (a > 0)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        br = np.zeros(n, bool); ab = np.zeros(n, bool); offen = np.ones(n, bool); R = np.zeros(n)
        for k in range(1, 21):
            hk = np.r_[h[k:], np.full(k, np.nan)]; lk = np.r_[l[k:], np.full(k, np.nan)]
            with np.errstate(all='ignore'):
                a_ = offen & (lk <= c - 2 * a); ab |= a_; offen &= ~a_
                b_ = offen & (hk >= c + a); br |= b_; offen &= ~b_
        c20 = np.r_[c[20:], np.full(20, np.nan)]
        with np.errstate(all='ignore'):
            R = np.where(br, 0.5, np.where(ab, -1.0, (c20 - c) / (2 * a)))
        ok &= ~np.isnan(R)
        h52 = pd.Series(h).rolling(252).max().shift().to_numpy()
        with np.errstate(all='ignore'):
            abst = (1 - c / h52) * 100
        gel = {k: g.reindex(df.index).ffill().fillna(False).to_numpy(bool) for k, g in GEL.items()}; gel['alle'] = np.ones(n, bool)
        for gn, gm in gel.items():
            add(f'{gn:9s} | jeder Tag', ok & gm, br, ab, R)
            add(f'{gn:9s} | neues 52W-Hoch (Schluss darüber)', ok & gm & (abst <= 0), br, ab, R)
            add(f'{gn:9s} | 0–2 % unter 52W-Hoch', ok & gm & (abst > 0) & (abst <= 2), br, ab, R)
            add(f'{gn:9s} | 10–20 % unter 52W-Hoch', ok & gm & (abst > 10) & (abst <= 20), br, ab, R)
    except Exception as e: print(tk, e, file=sys.stderr)
pd.to_pickle(S, f'{H}/hbasis_teil{teil}.pkl')
