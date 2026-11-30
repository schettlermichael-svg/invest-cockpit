"""Verhalten nahe am 52-Wochen-Hoch und am höchsten Hoch der Daten (30.11.2026, robust, long, alle Titel, alle Tage).
E_N = Ø Weg nach oben ÷ Ø Weg nach unten über N Tage in ATR, Läufe bei 15 ATR gekappt, ohne 15.02.–31.05.2020.
Abstand = Schluss unter dem höchsten Hoch der letzten 252 Tage (ohne heute) bzw. aller Daten bis gestern (erst ab 5 Jahren
Kursgeschichte, „Hoch der Daten“ ≈ Allzeithoch). „neues Hoch“ = Schluss über diesem Hoch. Dazu: Anteil der Fälle, die
binnen 20 Tagen 1 ATR über das Hoch steigen (durchbrechen), und Anteil, die vorher 2 ATR fallen (abprallen)."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean()
GEL = {'Aufwärts': (SP > s200) & (s200 > s200.shift(20)), 'Korrektur': SP <= 0.9 * SP.rolling(252, min_periods=126).max()}
STUFEN = [(-1e9, 0, 'neues Hoch (Schluss darüber)'), (0, 2, '0–2 % darunter'), (2, 5, '2–5 %'), (5, 10, '5–10 %'),
          (10, 20, '10–20 %'), (20, 35, '20–35 %'), (35, 1e9, '> 35 %')]
NN = (5, 20, 70); S = {}
def add(g, m, D, U, br, ab):
    if m.any():
        v = S.setdefault(g, np.zeros(9)); v[:3] += U[m].sum(0); v[3:6] += D[m].sum(0); v[6] += m.sum(); v[7] += br[m].sum(); v[8] += ab[m].sum()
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
        U = np.full((n, 3), np.nan); D = np.full((n, 3), np.nan)
        for k, N in enumerate(NN):
            fmax = pd.Series(h[::-1]).rolling(N, min_periods=N).max()[::-1].shift(-1).to_numpy()
            fmin = pd.Series(l[::-1]).rolling(N, min_periods=N).min()[::-1].shift(-1).to_numpy()
            with np.errstate(all='ignore'):
                U[:, k] = np.clip(np.clip(fmax - c, 0, None) / a, None, 15); D[:, k] = np.clip(np.clip(c - fmin, 0, None) / a, None, 15)
        ok = (np.arange(n) >= 260) & (a > 0) & ~np.isnan(U).any(1) & ~np.isnan(D).any(1)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        h52 = pd.Series(h).rolling(252).max().shift().to_numpy()
        hall = pd.Series(h).cummax().shift().to_numpy()
        alt5 = np.arange(n) >= 5 * 252
        gel = {k: g.reindex(df.index).ffill().fillna(False).to_numpy(bool) for k, g in GEL.items()}; gel['alle'] = np.ones(n, bool)
        for name, ref, zus in (('52W', h52, np.ones(n, bool)), ('Hoch der Daten', hall, alt5)):
            with np.errstate(all='ignore'):
                abst = (1 - c / ref) * 100
            # durchbrechen / abprallen binnen 20 Tagen (Reihenfolge: was zuerst kommt, gleicher Tag = abprallen)
            br = np.zeros(n, bool); ab = np.zeros(n, bool); offen = np.ones(n, bool)
            for k in range(1, 21):
                hk = np.r_[h[k:], np.full(k, np.nan)]; lk = np.r_[l[k:], np.full(k, np.nan)]
                with np.errstate(all='ignore'):
                    a_ = offen & (lk <= c - 2 * a); ab |= a_; offen &= ~a_
                    b_ = offen & (hk >= np.maximum(ref, c) + a); br |= b_; offen &= ~b_
            for lo, hi, st in STUFEN:
                m = ok & zus & (abst > lo) & (abst <= hi) if lo > -1e8 else ok & zus & (abst <= 0)
                for gn, gm in gel.items():
                    add(f'{name:14s} | {gn:9s} | {st}', m & gm, D, U, br, ab)
        add('Zufall long', ok, D, U, np.zeros(n, bool), np.zeros(n, bool))
    except Exception as e: print(tk, e, file=sys.stderr)
pd.to_pickle(S, f'{H}/hoch_teil{teil}.pkl')
