"""Short nach Gelände und nach Klimax (30.11.2026, robust: Läufe bei 15 ATR gekappt, ohne 15.02.–31.05.2020).
Short-E_N = Ø Weg nach unten ÷ Ø Weg nach oben über N Tage, in ATR des Einstiegstags (Schluss).
Gelände (SPY): Aufwärts = über steigender 200-Tage-Linie · Rückzug = unter fallender 200-Tage-Linie ·
Korrektur = ≥ 10 % unter dem 52-Wochen-Hoch · Bär = ≥ 20 % darunter.
Klimax: K1 App-Regel (reiten.klimax_tag: 60-Tage-Hoch, Volumen ≥ 2× 50-Tage-Schnitt, Spanne ≥ 1,5 ATR, Schluss in der
unteren Hälfte) · P1 Überdehnung (Schluss ≥ 6 ATR über der 50-Tage-Linie und ≥ 30 % in 20 Tagen), Einstieg am Schluss ·
P2 Reaktion: binnen 5 Tagen nach P1 der erste Schluss unter dem Tief des Vortags · P3 = P2 mit K1 in den 5 Tagen davor."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean()
GEL = {'Aufwärts': (SP > s200) & (s200 > s200.shift(20)), 'Rückzug': (SP < s200) & (s200 < s200.shift(20)),
       'Korrektur': SP <= 0.9 * SP.rolling(252, min_periods=126).max(), 'Bär': SP <= 0.8 * SP.rolling(252, min_periods=126).max()}
NN = (5, 10, 20, 70); S = {}
def add(g, D, U, m):
    if m.any():
        v = S.setdefault(g, np.zeros(9)); v[0:4] += D[m].sum(0); v[4:8] += U[m].sum(0); v[8] += m.sum()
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
        D = np.full((n, 4), np.nan); U = np.full((n, 4), np.nan)
        for k, N in enumerate(NN):
            fmax = pd.Series(h[::-1]).rolling(N, min_periods=N).max()[::-1].shift(-1).to_numpy()
            fmin = pd.Series(l[::-1]).rolling(N, min_periods=N).min()[::-1].shift(-1).to_numpy()
            D[:, k] = np.clip(np.clip(c - fmin, 0, None) / a, None, 15); U[:, k] = np.clip(np.clip(fmax - c, 0, None) / a, None, 15)
        ok = (np.arange(n) >= 260) & (a > 0) & ~np.isnan(D).any(1) & ~np.isnan(U).any(1)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        gel = {k: g.reindex(df.index).ffill().fillna(False).to_numpy(bool) for k, g in GEL.items()}
        gel['alle'] = np.ones(n, bool)
        # Klimax
        v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
        sp = h - l; lage = np.where(sp > 0, (c - l) / np.where(sp > 0, sp, 1), 1)
        h60 = pd.Series(h).rolling(60).max().to_numpy()
        K1 = (v50 > 0) & (v >= 2 * v50) & (sp >= 1.5 * a) & (h >= h60) & (lage <= 0.5)
        sma50 = pd.Series(c).rolling(50).mean().to_numpy()
        c20 = np.r_[np.full(20, np.nan), c[:-20]]
        P1 = ((c - sma50) / a >= 6) & (c / c20 - 1 >= 0.30)
        p1_5 = pd.Series(P1.astype(float)).rolling(5, min_periods=1).max().shift().fillna(0).to_numpy() > 0
        k1_5 = pd.Series(K1.astype(float)).rolling(5, min_periods=1).max().fillna(0).to_numpy() > 0
        unter = c < np.r_[np.nan, l[:-1]]
        P2 = p1_5 & unter
        P2 &= ~(pd.Series(P2.astype(float)).rolling(5, min_periods=1).max().shift().fillna(0).to_numpy() > 0)  # nur der erste
        P3 = P2 & k1_5
        # Setups short
        st = np.zeros(n, bool); tief = np.zeros(n, bool)
        sgp = f'{H}/signale/{tk}.csv'
        if os.path.exists(sgp) and os.path.getsize(sgp) > 10:
            sg = pd.read_csv(sgp, parse_dates=['tag'])
            if 'setup' in sg:
                t_ = sg[sg.setup.isin(['abbruch', 'abwaerts'])].tag; i = df.index.get_indexer(t_); st[i[i >= 0]] = True
            bp = f'{H}/bausteine/{tk}.csv'
            if os.path.exists(bp) and os.path.getsize(bp) > 10:
                bs = pd.read_csv(bp, parse_dates=['tag'])
                t_ = bs[bs.rs_tief.astype(str).str.lower() == 'true'].tag; i = df.index.get_indexer(t_); tief[i[i >= 0]] = True
        for gn, gm in gel.items():
            m = ok & gm
            add(f'{gn} | Zufall short', D, U, m); add(f'{gn} | Setups short', D, U, m & st)
            add(f'{gn} | Setups short + RS am Tief', D, U, m & st & tief)
            add(f'{gn} | K1 Klimax App', D, U, m & K1); add(f'{gn} | P1 Überdehnung', D, U, m & P1)
            add(f'{gn} | P2 Reaktion', D, U, m & P2); add(f'{gn} | P3 Reaktion nach Klimax', D, U, m & P3)
    except Exception as e: print(tk, e, file=sys.stderr)
pd.to_pickle(S, f'{H}/sgel_teil{teil}.pkl')
