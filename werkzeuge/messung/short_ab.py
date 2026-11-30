"""Short-Setups A und B (30.11.2026, Regeln von Micky freigegeben). Ebene Tag, Stufe 4 an der 150-Tage-Linie (≈ 30 Wochen).
A · Gefallener Anführer, Rücktest von unten: Anführer = an einem Tag der letzten 189 Tage stand das Hoch ≥ 2× über dem
tiefsten Tief der 252 Tage davor · Stufe 4 = Schluss unter der 150-Tage-Linie, die tiefer liegt als vor 20 Tagen ·
Erholung = in den letzten 10 Tagen ein Hoch ≥ 99 % der fallenden 20- oder 50-Tage-Linie · Auslöser = heute Schluss unter
dem Vortagestief und unter dieser Linie (nur der erste binnen 10 Tagen) · Stopp = höchstes Hoch der 10 Tage.
B · Verworfene Zahlen (Zahlentermine aus daten/fundament): Reaktionstag = Termin (vor Börse) bzw. Handelstag danach (nach
Schluss); Eröffnung ≥ 3 % unter dem Vortagesschluss, Schluss in der unteren Hälfte, Volumen ≥ 1,5× 50-Tage-Schnitt.
B1 Einstieg am Schluss des Reaktionstags · B2 erster Schluss unter dessen Tief binnen 5 Tagen · Stopp = Hoch des Reaktionstags.
Realisiert: Stopp gilt, sonst Ausstieg am Schluss von Tag 5 bzw. 20; 1 R = Stopp-Abstand, mindestens 0,5 ATR.
Vergleich: dieselben Tage mit Stopp 2 ATR · Zufall short (jeder Tag) und Abbruch/Fortsetzung abwärts mit Stopp 2 ATR.
E_N wie immer gekappt bei 15 ATR. Ohne 15.02.–31.05.2020."""
import os, glob, sys, io, json, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); FU = os.path.join(H, '..', 'InvestCockpit', 'daten', 'fundament')
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).Close
s200 = SP.rolling(200).mean(); mx = SP.rolling(252, min_periods=126).max()
GEL = {'steigt': (SP > s200) & (s200 > s200.shift(20)), 'Korrektur': (SP <= 0.9 * mx) & (SP > 0.8 * mx), 'Bär': SP <= 0.8 * mx}
BS = pd.read_pickle(H + '/branche_schwach.pkl')
S = {}
def add(g, m, R5, R20, E):
    if m.any():
        v = S.setdefault(g, np.zeros(10)); v[0] += m.sum(); v[1] += R5[m].sum(); v[2] += (R5[m] > 0).sum(); v[3] += R20[m].sum()
        v[4] += (R20[m] > 0).sum(); v[5:10] += np.r_[E[0][m].sum(), E[1][m].sum(), E[2][m].sum(), E[3][m].sum(), E[4][m].sum()][:5]
def real(idx, stop, c, h, a, N):
    E_ = c[idx]; risk = np.maximum(stop - E_, 0.5 * a[idx]); R = np.full(len(idx), np.nan); offen = np.ones(len(idx), bool)
    for k in range(1, N + 1):
        s_ = offen & (h[idx + k] >= E_ + risk); R[s_] = -1; offen &= ~s_
    R[offen] = (E_[offen] - c[idx[offen] + N]) / risk[offen]
    return R
teil = int(sys.argv[1])
for f in sorted(glob.glob(H + '/kurse/*.csv'))[teil::4]:
    tk = os.path.basename(f)[:-4]
    if tk == 'SPY': continue
    try:
        df = pd.read_csv(f, index_col=0, parse_dates=True).dropna(); df = df[(df.Close > 0) & (df.High >= df.Low)]
        if len(df) < 400: continue
        o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume')); n = len(c)
        tr = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
        a = pd.Series(tr).rolling(14).mean().to_numpy()
        S_ = lambda x: pd.Series(x)
        m20, m50, m150 = (S_(c).rolling(k).mean().to_numpy() for k in (20, 50, 150))
        with np.errstate(all='ignore'):
            ratio = h / S_(l).rolling(252, min_periods=200).min().to_numpy()
            anf = S_(ratio).rolling(189, min_periods=1).max().to_numpy() >= 2
            st4 = (c < m150) & (m150 < np.r_[np.full(20, np.nan), m150[:-20]])
            f20 = m20 < np.r_[np.full(20, np.nan), m20[:-20]]; f50 = m50 < np.r_[np.full(20, np.nan), m50[:-20]]
            t20 = S_((h >= 0.99 * m20) & f20).rolling(10, min_periods=1).max().to_numpy() > 0
            t50 = S_((h >= 0.99 * m50) & f50).rolling(10, min_periods=1).max().to_numpy() > 0
            pl = np.r_[np.nan, l[:-1]]
            ausl = (c < pl) & ((t20 & (c < m20)) | (t50 & (c < m50)))
        A = anf & st4 & ausl
        A &= ~(S_(A.astype(float)).rolling(10, min_periods=1).max().shift().fillna(0).to_numpy() > 0)
        stopA = S_(h).rolling(10, min_periods=1).max().to_numpy()
        spy = SP.reindex(df.index).ffill().to_numpy(); rs = c / spy
        rstief = rs <= S_(rs).rolling(252, min_periods=126).min().to_numpy() / 0.99
        bsw = BS[tk].reindex(df.index).ffill().fillna(False).to_numpy(bool) if tk in BS.columns else np.zeros(n, bool)
        # B: Zahlen
        B1 = np.zeros(n, bool); B2 = np.zeros(n, bool); stopB2 = np.full(n, np.nan); unter_sch = np.zeros(n, bool)
        fp = f'{FU}/{tk}.json'
        if os.path.exists(fp):
            g = pd.read_json(io.StringIO(json.load(open(fp))['gewinne']), orient='split')
            v50 = S_(v).rolling(50, min_periods=20).mean().shift().to_numpy()
            for dt, r in g.iterrows():
                p = df.index.searchsorted(pd.Timestamp(dt)); p += 1 if r.get('nach_schluss') == 1 else 0
                if p < 1 or p + 25 >= n: continue
                sp_ = h[p] - l[p]
                if not (o[p] <= 0.97 * c[p - 1] and sp_ > 0 and (c[p] - l[p]) / sp_ <= 0.5 and v50[p] > 0 and v[p] >= 1.5 * v50[p]): continue
                B1[p] = True; u = r.get('ueberraschung_pct'); unter_sch[p] = bool(u == u and u < 0)
                for k in range(1, 6):
                    if c[p + k] < l[p]:
                        B2[p + k] = True; stopB2[p + k] = h[p]; unter_sch[p + k] = unter_sch[p]; break
        stopB = np.where(B2, stopB2, h)
        st = np.zeros(n, bool); sgp = f'{H}/signale/{tk}.csv'
        if os.path.exists(sgp) and os.path.getsize(sgp) > 10:
            sg = pd.read_csv(sgp, parse_dates=['tag'])
            if 'setup' in sg:
                i_ = df.index.get_indexer(sg[sg.setup.isin(['abbruch', 'abwaerts'])].tag); st[i_[i_ >= 0]] = True
        ok = (np.arange(n) >= 300) & (np.arange(n) + 70 < n) & (a > 0)
        ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
        idx = np.where(ok)[0]
        E = []
        for N in (5, 20, 70):
            fmax = S_(h[::-1]).rolling(N, min_periods=N).max()[::-1].shift(-1).to_numpy()[idx]
            fmin = S_(l[::-1]).rolling(N, min_periods=N).min()[::-1].shift(-1).to_numpy()[idx]
            E.append([np.clip(np.clip(c[idx] - fmin, 0, None) / a[idx], None, 15), np.clip(np.clip(fmax - c[idx], 0, None) / a[idx], None, 15)])
        EE = [E[0][0], E[0][1], E[1][0], E[1][1], E[2][0]]; U70 = E[2][1]
        stop2 = c + 2 * a
        R5_2, R20_2 = real(idx, stop2[idx], c, h, a, 5), real(idx, stop2[idx], c, h, a, 20)
        R5_A, R20_A = real(idx, stopA[idx], c, h, a, 5), real(idx, stopA[idx], c, h, a, 20)
        R5_B, R20_B = real(idx, stopB[idx], c, h, a, 5), real(idx, stopB[idx], c, h, a, 20)
        jahr = df.index.year.to_numpy()[idx]
        gel = {k: g_.reindex(df.index).ffill().fillna(False).to_numpy(bool)[idx] for k, g_ in GEL.items()}
        gel['alle'] = np.ones(len(idx), bool)
        def put(name, m, R5, R20):
            add(name, m, R5, R20, EE)
            v_ = S.setdefault(name + ' #U70', np.zeros(1)); v_[0] += U70[m].sum()
        a_, b1, b2, s_ = A[idx], B1[idx], B2[idx], st[idx]
        for gn, gm in gel.items():
            put(f'{gn:9s} | Zufall short (2 ATR)', gm, R5_2, R20_2)
            put(f'{gn:9s} | Abbruch/abwärts (2 ATR)', gm & s_, R5_2, R20_2)
            put(f'{gn:9s} | A gefallener Anführer', gm & a_, R5_A, R20_A)
            put(f'{gn:9s} | A (Stopp 2 ATR)', gm & a_, R5_2, R20_2)
            put(f'{gn:9s} | B1 Zahlen verworfen', gm & b1, R5_B, R20_B)
            put(f'{gn:9s} | B2 Zahlen bestätigt', gm & b2, R5_B, R20_B)
        for nm, m, R5, R20 in (('A', a_, R5_A, R20_A), ('B1', b1, R5_B, R20_B), ('B2', b2, R5_B, R20_B)):
            put(f'alle      | {nm} + RS am Tief', m & rstief[idx], R5, R20); put(f'alle      | {nm} ohne RS am Tief', m & ~rstief[idx], R5, R20)
            put(f'alle      | {nm} + Branche schwach', m & bsw[idx], R5, R20); put(f'alle      | {nm} Branche nicht schwach', m & ~bsw[idx], R5, R20)
            if nm != 'A':
                put(f'alle      | {nm} + Anführer', m & anf[idx], R5, R20)
                put(f'alle      | {nm} unter Schätzung', m & unter_sch[idx], R5, R20); put(f'alle      | {nm} über Schätzung', m & ~unter_sch[idx], R5, R20)
            for j0, j1 in ((2017, 2019), (2020, 2021), (2022, 2023), (2024, 2026)):
                put(f'Jahre {j0}-{j1} | {nm}', m & (jahr >= j0) & (jahr <= j1), R5, R20)
    except Exception as e: print(tk, repr(e), file=sys.stderr)
pd.to_pickle(S, f'{H}/sab_teil{teil}.pkl')
