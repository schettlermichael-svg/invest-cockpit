"""Die vier Zeichen „Stärke in der Korrektur“ aus zeichen.relativ() – robust gemessen (30.11.2026).
Long, E20/E70 = Ø MGA / Ø MUA in ATR des Tages, jeder Lauf auf 15 ATR gekappt, 15.02.–31.05.2020 ausgelassen.
Fenster wie korrekturfenster(): läuft, solange SPY ≥ 3 % unter dem Hoch der 60 Tage (start = dieses Hoch); vorbei:
die letzte Korrektur ≥ 3 %, deren Tief höchstens 45 Tage zurückliegt. Das Lagebild (Ampel ≠ grün) gibt es
rückwirkend nicht – das Fenster hängt hier nur am Abstand zum Hoch.
  hält  am Indextief so weit im Plus wie der Index im Minus und ≥ 15 Punkte vor ihm
  führt seit dem Indextief ≥ 10 Punkte vor dem Index, Kurs ≤ 15 % unter dem 52-Wochen-Hoch
  nah   am Indextief höchstens halb so weit vom eigenen Hoch wie der Index und ≤ 15 %
  RS    RS-Linie in den letzten 5 Tagen des Fensters am 52-Wochen-Hoch (≤ 1 % darunter)
Vergleich: alle Titel an denselben Fenstertagen; dazu an Setup-Tagen (fortsetzung/aufbruch/ruecktest) mit/ohne."""
import os, glob, sys, numpy as np, pandas as pd
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__))
SP = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
SC, SHI = SP.Close.to_numpy(float), SP.High.to_numpy(float)
N_ = len(SC)
S_ = np.full(N_, -1); B_ = np.full(N_, -1); T_ = np.full(N_, -1)   # Start, Ende, Tief des Fensters je Tag
for p in range(300, N_):
    w = SC[p - 59:p + 1]
    if (1 - SC[p] / w.max()) * 100 >= 3:
        s, b = p - 59 + int(w.argmax()), p
    else:
        t = p - 44 + int(SC[p - 44:p + 1].argmin())
        h = max(t - 59, p - 104) + int(SC[max(t - 59, p - 104):t + 1].argmax())
        if not (h < t < p and (1 - SC[t] / SC[h]) * 100 >= 3):
            continue
        s, b = h, t
    t = s + int(SC[s:b + 1].argmin())
    if SC[b] / SC[s] < 1 and (1 - SC[t] / SC[s]) * 100 >= 3:
        S_[p], B_[p], T_[p] = s, b, t
SHM = pd.Series(SHI).rolling(252, min_periods=1).max().to_numpy()
CRASH = (SP.index >= '2020-02-15') & (SP.index <= '2020-05-31')


def titel(f):
    R = {}
    tk = os.path.basename(f)[:-4]
    if tk == 'SPY':
        return R
    try:
        df = pd.read_csv(f, index_col=0, parse_dates=True).dropna()
        df = df[(df.Close > 0) & (df.High >= df.Low)]
        if len(df) < 300:
            return R
        echt = SP.index.isin(df.index)
        d = df.reindex(SP.index).ffill()
        h, l, c = (d[k].to_numpy(float) for k in ('High', 'Low', 'Close'))
        tr = np.maximum(df.High - df.Low, np.maximum((df.High - df.Close.shift()).abs(), (df.Low - df.Close.shift()).abs()))
        a = tr.rolling(14).mean().reindex(SP.index).ffill().to_numpy(float)
        hm = pd.Series(h).rolling(252, min_periods=126).max().to_numpy()
        rs = c / SC
        rsm = pd.Series(rs).rolling(252, min_periods=126).max().to_numpy()
        rs5 = pd.Series(rs).rolling(5).max().to_numpy()
        erst = np.argmax(echt)
        p = np.arange(N_)
        ok = echt & (S_ >= 0) & (p >= erst + 260) & ~CRASH & (a > 0)
        s, b, t = np.clip(S_, 0, None), np.clip(B_, 0, None), np.clip(T_, 0, None)
        ifall = (1 - SC[t] / SC[s]) * 100
        ttief = (c[t] / c[s] - 1) * 100
        haelt = (ttief >= ifall) & (ttief + ifall >= 15)
        fuehrt = (t < p) & (((c / c[t] - 1) - (SC / SC[t] - 1)) * 100 >= 10) & ((1 - c / hm) * 100 <= 15)
        abst = (1 - c[t] / hm[t]) * 100
        i_abst = (1 - SC[t] / SHM[t]) * 100
        nah = (abst <= 0.5 * i_abst) & (abst <= 15)
        rsh = rs5[b] >= 0.99 * rsm[b]
        zeichen = {'hält': haelt, 'führt': fuehrt, 'nah': nah, 'RS-Hoch': rsh}
        irgend = haelt | fuehrt | nah | rsh
        # Ausgänge
        W = np.full((N_, 4), np.nan)
        for k, n in enumerate((20, 70)):
            fmax = pd.Series(h[::-1]).rolling(n, min_periods=n).max()[::-1].shift(-1).to_numpy()
            fmin = pd.Series(l[::-1]).rolling(n, min_periods=n).min()[::-1].shift(-1).to_numpy()
            W[:, 2 * k] = np.clip(np.clip(fmax - c, 0, None) / a, None, 15)
            W[:, 2 * k + 1] = np.clip(np.clip(c - fmin, 0, None) / a, None, 15)
        ok &= ~np.isnan(W).any(1)

        def add(nm, m):
            if m.any():
                v = R.setdefault(nm, np.zeros(5)); v[:4] += W[m].sum(0); v[4] += m.sum()
        add('Fenster: alle Titel', ok)
        for nm, z in zeichen.items():
            add(f'Fenster: {nm} mit', ok & z); add(f'Fenster: {nm} ohne', ok & ~z)
        add('Fenster: irgendeins mit', ok & irgend); add('Fenster: keins', ok & ~irgend)
        sp_ = f'{H}/signale/{tk}.csv'
        if os.path.exists(sp_):
            sg = pd.read_csv(sp_, parse_dates=['tag'])
            if 'setup' in sg:
                tg = sg[sg.setup.isin(['fortsetzung', 'aufbruch', 'ruecktest'])].tag
                st = np.zeros(N_, bool); i = SP.index.get_indexer(tg); st[i[i >= 0]] = True
                st &= ok
                add('Setup im Fenster: alle', st)
                for nm, z in zeichen.items():
                    add(f'Setup im Fenster: {nm} mit', st & z); add(f'Setup im Fenster: {nm} ohne', st & ~z)
                add('Setup im Fenster: irgendeins mit', st & irgend); add('Setup im Fenster: keins', st & ~irgend)
    except Exception as e:
        print(tk, e, file=sys.stderr)
    return R


if __name__ == '__main__':
    teil = int(sys.argv[1]) if len(sys.argv) > 1 else -1
    fs = sorted(glob.glob(H + '/kurse/*.csv'))
    if teil >= 0:
        fs = fs[teil::4]
    T = {}
    with Pool(4) as pool:
        for R in pool.imap_unordered(titel, fs, chunksize=8):
            for k, v in R.items():
                T[k] = T.get(k, 0) + v
    pd.to_pickle(T, f'{H}/rel4_teil{teil}.pkl')
    print(len(fs), 'Titel', 'Fenstertage SPY', int((S_ >= 0).sum()))
