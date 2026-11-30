"""Short-Führung (30.11.2026, Regeln von Micky freigegeben). Ebene Tag. Einstiege:
A      gefallener Anführer, Rücktest von unten (wie short_ab.py; Stopp = höchstes Hoch der 10 Tage)
A-früh Wechsel Stufe 3→4: Anführer · erster Schluss unter der 50-Tage-Linie seit ≥ 40 Tagen (Bruch) · danach binnen 15
       Tagen eine Erholung mit Hoch ≥ 99 % der 20- oder 50-Tage-Linie, die unter dem Hoch der 40 Tage vor dem Bruch bleibt ·
       Auslöser: Schluss unter dem Vortagestief und unter der 50-Tage-Linie (nur der erste je Bruch) · Stopp = Hoch seit dem Bruch
Zufall jeder Tag, Stopp 2 ATR.
Ausstiege (Stopp hat am selben Tag Vorrang): Z Schluss Tag 5 · K erster Verkaufs-Klimax (Volumen ≥ 2× 50-Tage-Schnitt,
Spanne ≥ 1,5 ATR, Schluss in der oberen Hälfte), sonst Tag 20 · G erster Schluss über dem Vortageshoch, sonst Tag 20 ·
L erster Schluss über der 20-Tage-Linie, sonst Tag 40. 1 R = Stopp-Abstand (mindestens 0,5 ATR). Ohne 15.02.–31.05.2020."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean(); mx = SP.rolling(252, min_periods=126).max()
GEL = {'steigt': (SP > s200) & (s200 > s200.shift(20)), 'Korrektur': (SP <= 0.9 * mx) & (SP > 0.8 * mx), 'Bär': SP <= 0.8 * mx}
S = {}
def add(g, R, T):
    if len(R):
        v = S.setdefault(g, np.zeros(4)); v += [len(R), R.sum(), (R > 0).sum(), T.sum()]
def fuehre(idx, stop, c, h, l, a, kl, m20, regel):
    N = {'Z': 5, 'K': 20, 'G': 20, 'L': 40}[regel]
    E = c[idx]; risk = np.maximum(stop - E, 0.5 * a[idx]); R = np.full(len(idx), np.nan); T = np.zeros(len(idx)); offen = np.ones(len(idx), bool)
    for k in range(1, N + 1):
        j = idx + k
        s_ = offen & (h[j] >= E + risk); R[s_] = -1; T[s_] = k; offen &= ~s_
        if regel == 'K': x_ = offen & kl[j]
        elif regel == 'G': x_ = offen & (c[j] > h[j - 1])
        elif regel == 'L': x_ = offen & (c[j] > m20[j])
        else: x_ = np.zeros(len(idx), bool)
        R[x_] = (E[x_] - c[j[x_]]) / risk[x_]; T[x_] = k; offen &= ~x_
    R[offen] = (E[offen] - c[idx[offen] + N]) / risk[offen]; T[offen] = N
    return R, T
teil = int(sys.argv[1])
for f in sorted(glob.glob(H + '/kurse/*.csv'))[teil::4]:
    tk = os.path.basename(f)[:-4]
    if tk == 'SPY': continue
    try:
        df = pd.read_csv(f, index_col=0, parse_dates=True).dropna(); df = df[(df.Close > 0) & (df.High >= df.Low)]
        if len(df) < 400: continue
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume')); n = len(c); S_ = lambda x: pd.Series(x)
        tr = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
        a = S_(tr).rolling(14).mean().to_numpy()
        m20, m50, m150 = (S_(c).rolling(k).mean().to_numpy() for k in (20, 50, 150))
        v50 = S_(v).rolling(50, min_periods=20).mean().shift().to_numpy(); sp = h - l
        with np.errstate(all='ignore'):
            kl = (v >= 2 * v50) & (sp >= 1.5 * a) & ((c - l) >= 0.5 * sp)
            anf = S_(h / S_(l).rolling(252, min_periods=200).min().to_numpy()).rolling(189, min_periods=1).max().to_numpy() >= 2
            st4 = (c < m150) & (m150 < np.r_[np.full(20, np.nan), m150[:-20]])
            f20 = m20 < np.r_[np.full(20, np.nan), m20[:-20]]; f50 = m50 < np.r_[np.full(20, np.nan), m50[:-20]]
            t20 = S_((h >= 0.99 * m20) & f20).rolling(10, min_periods=1).max().to_numpy() > 0
            t50 = S_((h >= 0.99 * m50) & f50).rolling(10, min_periods=1).max().to_numpy() > 0
            pl = np.r_[np.nan, l[:-1]]
            A = anf & st4 & (c < pl) & ((t20 & (c < m20)) | (t50 & (c < m50)))
            A &= ~(S_(A.astype(float)).rolling(10, min_periods=1).max().shift().fillna(0).to_numpy() > 0)
            stopA = S_(h).rolling(10, min_periods=1).max().to_numpy()
            unter50 = c < m50
            vorher = S_(unter50.astype(float)).rolling(40, min_periods=40).max().shift().fillna(1).to_numpy() == 0
            bruch = unter50 & vorher
        F = np.zeros(n, bool); stopF = np.full(n, np.nan)
        for b in np.where(bruch)[0]:
            if not anf[b] or b < 40: continue
            hoch_vor = h[b - 40:b].max(); erholt = False
            for t in range(b + 1, min(b + 16, n)):
                if h[t] >= 0.99 * min(m20[t], m50[t]) and h[t] < hoch_vor: erholt = True
                if h[t] >= hoch_vor: break
                if erholt and c[t] < l[t - 1] and c[t] < m50[t]:
                    F[t] = True; stopF[t] = h[b:t + 1].max(); break
        ok = (np.arange(n) >= 300) & (np.arange(n) + 41 < n) & (a > 0)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        jahr = df.index.year.to_numpy()
        gel = {k: g_.reindex(df.index).ffill().fillna(False).to_numpy(bool) for k, g_ in GEL.items()}; gel['alle'] = np.ones(n, bool)
        for nm, m, stop in (('A', A & ok, stopA), ('A-früh', F & ok, stopF), ('Zufall', ok, c + 2 * a)):
            idx = np.where(m)[0]
            if not len(idx): continue
            for rg in 'ZKGL':
                R, T = fuehre(idx, stop[idx], c, h, l, a, kl, m20, rg)
                for gn, gm in gel.items():
                    g_ = gm[idx]; add(f'{gn:9s} | {nm:6s} | {rg}', R[g_], T[g_])
                if nm != 'Zufall':
                    for j0, j1 in ((2017, 2019), (2020, 2021), (2022, 2023), (2024, 2026)):
                        jm = (jahr[idx] >= j0) & (jahr[idx] <= j1); add(f'Jahre {j0}-{j1} | {nm:6s} | {rg}', R[jm], T[jm])
                        jk = jm & gel['Korrektur'][idx]; add(f'K {j0}-{j1} | {nm:6s} | {rg}', R[jk], T[jk])
    except Exception as e: print(tk, repr(e), file=sys.stderr)
pd.to_pickle(S, f'{H}/sf_teil{teil}.pkl')
