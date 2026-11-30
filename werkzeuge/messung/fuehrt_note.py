"""„führt“ als Baustein der Note und „hält“ nach Tiefe der Korrektur (30.11.2026, robust wie relativ4.py).
A heute = 🦈 oder ⚡ (A+ = 🚀 und Rang ≥ 70). Geprüft: trägt „führt“ neben 🦈/⚡ eigenständig?
„hält“: an allen Fenstertagen nach dem Rückgang des Index bis zu seinem Tief (3–10 / 10–15 / 15–20 / ≥ 20 %)."""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import relativ4 as r4
import rs_tempo as rt


def ja(x):
    return str(x).strip().lower() in ('true', '1', '1.0')


def zeichen(df):
    """führt, hält, Rückgang des Index bis zum Tief – auf dem SPY-Kalender."""
    d = df.reindex(r4.SP.index).ffill()
    h, c = d.High.to_numpy(float), d.Close.to_numpy(float)
    hm = pd.Series(h).rolling(252, min_periods=126).max().to_numpy()
    p = np.arange(r4.N_)
    s, t = np.clip(r4.S_, 0, None), np.clip(r4.T_, 0, None)
    ifall = (1 - r4.SC[t] / r4.SC[s]) * 100
    ttief = (c[t] / c[s] - 1) * 100
    fenster = r4.S_ >= 0
    haelt = fenster & (ttief >= ifall) & (ttief + ifall >= 15)
    fuehrt = fenster & (t < p) & (((c / c[t] - 1) - (r4.SC / r4.SC[t] - 1)) * 100 >= 10) & ((1 - c / hm) * 100 <= 15)
    return fuehrt, haelt, np.where(fenster, ifall, np.nan)


if __name__ == '__main__':
    teil = int(sys.argv[1])
    tempo, _, _ = rt.matrizen()
    S = {}

    def add(g, w, n=1):
        v = S.setdefault(g, np.zeros(5)); v[:4] += w; v[4] += n
    for f in sorted(glob.glob(H + '/signale/*.csv'))[teil::4]:
        tk = os.path.basename(f)[:-4]
        try:
            df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
            df = df[(df.Close > 0) & (df.High >= df.Low)].dropna()
            if len(df) < 300:
                continue
            fu, ha, ifall = zeichen(df)
            h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close')); n = len(c)
            # Teil 1: „hält“ an allen Fenstertagen nach Tiefe (Titelkalender)
            tr = np.maximum(df.High - df.Low, np.maximum((df.High - df.Close.shift()).abs(), (df.Low - df.Close.shift()).abs()))
            a = tr.rolling(14).mean().to_numpy(float)
            sp = r4.SP.index.get_indexer(df.index)
            for N in (70,):
                fmax = pd.Series(h[::-1]).rolling(N, min_periods=N).max()[::-1].shift(-1).to_numpy()
                fmin = pd.Series(l[::-1]).rolling(N, min_periods=N).min()[::-1].shift(-1).to_numpy()
                g = np.clip(np.clip(fmax - c, 0, None) / a, None, 15); u = np.clip(np.clip(c - fmin, 0, None) / a, None, 15)
            ok = (sp >= 0) & (np.arange(n) >= 260) & (a > 0) & ~np.isnan(g) & ~np.isnan(u)
            ok &= ~((df.index >= '2020-02-15') & (df.index <= '2020-05-31'))
            spc = np.clip(sp, 0, None)
            fen = ok & ~np.isnan(ifall[spc])
            stf = np.digitize(np.nan_to_num(ifall[spc]), [10, 15, 20])
            for k_, st in enumerate(('3–10 %', '10–15 %', '15–20 %', '≥ 20 %')):
                m = fen & (stf == k_)
                for nm, z in (('Feld', m), ('hält', m & ha[spc])):
                    if z.any():
                        add(f'Tiefe {st} {nm}', np.array([0, 0, g[z].sum(), u[z].sum()]), int(z.sum()))
            # Teil 2: Setups
            sg = pd.read_csv(f, parse_dates=['tag'])
            if 'atr' not in sg or 'setup' not in sg:
                continue
            sg = sg[sg.setup.isin(['fortsetzung', 'aufbruch', 'ruecktest'])]
            pos = df.index.get_indexer(sg.tag); sg = sg[pos >= 0].assign(i=pos[pos >= 0]); sg = sg[(sg.atr > 0) & (sg.i + 70 < n)]
            bp = f'{H}/bausteine/{tk}.csv'
            if not (os.path.exists(bp) and os.path.getsize(bp) > 10):
                continue
            sg = sg.merge(pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag'), on='tag', how='left')
            for d in sg.itertuples(index=False):
                d = d._asdict(); i, a_, tag = int(d['i']), float(d['atr']), d['tag']
                if pd.Timestamp('2020-02-15') <= tag <= pd.Timestamp('2020-05-31'):
                    continue
                try:
                    tp = bool(tempo.at[tag, tk] >= 0.9)
                except KeyError:
                    tp = False
                q = r4.SP.index.get_indexer([tag])[0]
                fue = bool(q >= 0 and fu[q])
                rang = pd.to_numeric(d.get('rang'), errors='coerce'); hai = ja(d.get('rs_vor_kurs')); mom = ja(d.get('mom_auf'))
                w = []
                for N in (20, 70):
                    w += [min(max(h[i+1:i+N+1].max() - c[i], 0) / a_, 15), min(max(c[i] - l[i+1:i+N+1].min(), 0) / a_, 15)]
                w = np.array(w)
                aplus = mom and rang >= 70
                heute = 'A+' if aplus else 'A' if hai or tp else 'B'
                neu = 'A+' if aplus else 'A' if hai or tp or fue else 'B'
                add(f'Note heute {heute}', w); add(f'Note mit führt {neu}', w)
                add(f'Setup führt {"mit" if fue else "ohne"}', w)
                if not aplus:
                    art = ('führt und 🦈/⚡' if fue and (hai or tp) else 'nur führt' if fue else
                           'nur 🦈/⚡' if (hai or tp) else 'nichts')
                    add(f'ohne A+ | {art}', w)
                else:
                    add(f'A+ | führt {"mit" if fue else "ohne"}', w)
        except Exception as e:
            print(tk, e, file=sys.stderr)
    pd.to_pickle(S, f'{H}/fnote_teil{teil}.pkl')
