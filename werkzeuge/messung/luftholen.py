"""Luftholen short (30.11.2026): Einstieg am Schluss, Ziel x % darunter (3 / 5 %), Stopp 2 ATR darüber, sonst Ausstieg am
Schluss von Tag 5. Fallen Ziel und Stopp auf einen Tag, zählt der Stopp. Ergebnis in R (1 R = Stopp-Abstand).
Gruppen: Zufall short (jeder Tag), Short-Setups (abbruch/abwaerts), P1 Überdehnung (≥ 6 ATR über 50-Tage-Linie und
≥ 30 % in 20 Tagen), K1 Kauf-Klimax (App-Regel). Gelände SPY: alle · Aufwärts · Korrektur (≥ 10 % unter Hoch).
Ohne 15.02.–31.05.2020."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean()
GEL = {'Aufwärts': (SP > s200) & (s200 > s200.shift(20)), 'Korrektur': SP <= 0.9 * SP.rolling(252, min_periods=126).max()}
S = {}
def add(g, R, T, St):
    v = S.setdefault(g, np.zeros(4)); v += [len(R), R.sum(), T.sum(), St.sum()]
teil = int(sys.argv[1])
for f in sorted(glob.glob(H + '/kurse/*.csv'))[teil::4]:
    tk = os.path.basename(f)[:-4]
    if tk == 'SPY': continue
    try:
        df = pd.read_csv(f, index_col=0, parse_dates=True).dropna(); df = df[(df.Close > 0) & (df.High >= df.Low)]
        if len(df) < 300: continue
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume')); n = len(c)
        tr = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
        a = pd.Series(tr).rolling(14).mean().to_numpy()
        ok = (np.arange(n) >= 260) & (np.arange(n) + 5 < n) & (a > 0)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        gel = {k: g.reindex(df.index).ffill().fillna(False).to_numpy(bool) for k, g in GEL.items()}; gel['alle'] = np.ones(n, bool)
        v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
        sp = h - l; lage = np.where(sp > 0, (c - l) / np.where(sp > 0, sp, 1), 1)
        K1 = (v50 > 0) & (v >= 2 * v50) & (sp >= 1.5 * a) & (h >= pd.Series(h).rolling(60).max().to_numpy()) & (lage <= 0.5)
        sma50 = pd.Series(c).rolling(50).mean().to_numpy(); c20 = np.r_[np.full(20, np.nan), c[:-20]]
        with np.errstate(all='ignore'):
            P1 = ((c - sma50) / a >= 6) & (c / c20 - 1 >= 0.30)
        st = np.zeros(n, bool)
        sgp = f'{H}/signale/{tk}.csv'
        if os.path.exists(sgp) and os.path.getsize(sgp) > 10:
            sg = pd.read_csv(sgp, parse_dates=['tag'])
            if 'setup' in sg:
                i_ = df.index.get_indexer(sg[sg.setup.isin(['abbruch', 'abwaerts'])].tag); st[i_[i_ >= 0]] = True
        idx = np.where(ok)[0]
        E = c[idx]; stop = E + 2 * a[idx]; risk = 2 * a[idx]
        for x in (0.03, 0.05):
            ziel = E * (1 - x)
            R = np.full(len(idx), np.nan); T = np.zeros(len(idx), bool); St = np.zeros(len(idx), bool); offen = np.ones(len(idx), bool)
            for k in range(1, 6):
                hk, lk = h[idx + k], l[idx + k]
                s_ = offen & (hk >= stop); R[s_] = -1; St |= s_; offen &= ~s_
                t_ = offen & (lk <= ziel); R[t_] = (E[t_] - ziel[t_]) / risk[t_]; T |= t_; offen &= ~t_
            R[offen] = (E[offen] - c[idx[offen] + 5]) / risk[offen]
            for gn, gm in gel.items():
                g_ = gm[idx]
                for nm, m in (('Zufall short', g_), ('Short-Setups', g_ & st[idx]), ('P1 Überdehnung', g_ & P1[idx]), ('K1 Kauf-Klimax', g_ & K1[idx])):
                    if m.any(): add(f'{int(x*100)} % | {gn:9s} | {nm}', R[m], T[m], St[m])
            jahr = df.index.year.to_numpy()[idx]
            for j0, j1 in ((2017, 2019), (2020, 2021), (2022, 2023), (2024, 2026)):
                g_ = gel['Korrektur'][idx] & (jahr >= j0) & (jahr <= j1)
                for nm, m in (('Zufall short', g_), ('Short-Setups', g_ & st[idx]), ('P1 Überdehnung', g_ & P1[idx])):
                    if m.any(): add(f'{int(x*100)} % | K {j0}-{j1} | {nm}', R[m], T[m], St[m])
    except Exception as e: print(tk, e, file=sys.stderr)
pd.to_pickle(S, f'{H}/luft_teil{teil}.pkl')
