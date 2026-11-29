"""E-Quotient je Gruppe und Fenster N = 1..120 (Faith Kap. 5): Einstieg zum Schluss des Signaltags, MGA/MUA über die
N folgenden Tage, beide durch die ATR am Signaltag; E_N = Ø MGA ÷ Ø MUA über alle Signale mit vollen N Tagen.
Zufall mit Filter = jeder Tag, in Richtung des Tors Richtung (Erwartungswert unendlich vieler Zufallsläufe)."""
import os, glob, sys, json, numpy as np, pandas as pd
from collections import defaultdict
H = os.path.dirname(os.path.abspath(__file__)); NMAX = 120
SPY = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)['Close']
S = defaultdict(lambda: np.zeros((3, NMAX + 1)))   # Zeilen: Summe MGA, Summe MUA, Anzahl

def add(g, idx, sgn, C, Hi, Lo, A, fmax, fmin, n):
    if not len(idx): return
    for N in ((5, 10, 20, 50, 70, 120) if (' R✓ ' in g or ' Note ' in g or 'alle Tage' in g) else range(1, NMAX + 1)):   # Bausteine: nur die Stützpunkte
        ok = idx[idx + N < n]
        if not len(ok): break
        e = C[ok]; a = A[ok]; s = sgn[:len(idx)][idx + N < n] if np.ndim(sgn) else sgn
        mga = np.where(s > 0, fmax[N][ok] - e, e - fmin[N][ok]).clip(0) / a
        mua = np.where(s > 0, e - fmin[N][ok], fmax[N][ok] - e).clip(0) / a
        S[g][0, N] += mga.sum(); S[g][1, N] += mua.sum(); S[g][2, N] += len(ok)

def titel(tk):
    sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
    if 'atr' not in sg: return
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
    pos = df.index.get_indexer(sg['tag']); sg = sg[pos >= 0].assign(i=pos[pos >= 0])
    sg = sg[sg['atr'] > 0]
    C, Hi, Lo = (df[k].to_numpy(float) for k in ('Close', 'High', 'Low')); n = len(df)
    A = np.full(n, np.nan); A[sg['i']] = sg['atr']
    fmax, fmin = {0: np.full(n, -np.inf)}, {0: np.full(n, np.inf)}
    for N in range(1, NMAX + 1):
        sh = np.r_[Hi[N:], np.full(N, np.nan)]; sl = np.r_[Lo[N:], np.full(N, np.nan)]
        fmax[N] = np.fmax(fmax[N - 1], sh); fmin[N] = np.fmin(fmin[N - 1], sl)
    bp = f'{H}/bausteine/{tk}.csv'
    if os.path.exists(bp) and os.path.getsize(bp) > 10:
        bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
        sg = sg.merge(bs, on='tag', how='left')
    ri = sg['richtung'].map({'auf': 1, 'ab': -1}).fillna(0).to_numpy()
    I = sg['i'].to_numpy()
    def g(name, mask, sgn):
        idx = I[mask]; s = np.asarray(sgn)[mask] if np.ndim(sgn) else np.full(len(idx), sgn)
        add(name, idx, s, C, Hi, Lo, A, fmax, fmin, n)
    alle = np.ones(len(sg), bool)
    g('zufall long', alle, 1); g('zufall short', alle, -1)
    g('zufall mit Richtung', ri != 0, ri)
    g('zufall long | Richtung ✓', ri == 1, 1); g('zufall short | Richtung ✓', ri == -1, -1)
    for nm, r in (('fortsetzung', 1), ('aufbruch', 1), ('ruecktest', 1), ('abbruch', -1), ('abwaerts', -1)):
        m = (sg['setup'] == nm).to_numpy()
        g(nm, m, r); g(nm + ' | Richtung ✓', m & (ri == r), r); g(nm + ' | Richtung ✗', m & (ri == -r), r)
        if 'ort' in sg:
            g(nm + ' | Richtung ✓ Ort ✓', m & (ri == r) & (sg['ort'] == '✓').to_numpy(), r)
        if 'zirkel' in sg:                                     # Stufe 2: Bausteine der Note, auf Richtung ✓
            def col(k): return sg[k].to_numpy() if k in sg else np.full(len(sg), np.nan)
            bau = {'Zirkel ✓': col('zirkel') == '✓',
                   'RS am Hoch' if r > 0 else 'RS am Tief': (col('rs_hoch') if r > 0 else col('rs_tief')) == True,
                   'RS vor dem Kurs': col('rs_vor_kurs') == True,
                   'RS-Rang ≥ 70' if r > 0 else 'RS-Rang ≤ 30': (col('rang') >= 70) if r > 0 else (col('rang') <= 30),
                   'SiS Katalog': col('sis_katalog') == r, 'SiS Distribution': col('sis_dist') == r,
                   'Einq. alt': col('einq_alt') == r, 'Einq. neu': col('einq_neu') == r,
                   'Momentum 🚀': (col('mom_auf') if r > 0 else col('mom_ab')) == True,
                   'Knoten voraus': col('knoten_vor') == True, 'altes Hoch voraus': col('althoch_vor') == True}
            basis = m & (ri == r) & pd.notna(col('zirkel'))
            for bn, bm in bau.items():
                bm = np.asarray(bm, bool)
                g(f'{nm} | R✓ mit {bn}', basis & bm, r); g(f'{nm} | R✓ ohne {bn}', basis & ~bm, r)
        if 'volumen' in sg:
            g(nm + ' | mit Volumen', m & (sg['volumen'] == True).to_numpy(), r)
    # Treppe A+ bis D (Entwurf 29.11.2026), alle Signale des Setups, Vorrang A+ > A > B > D > C
    if 'zirkel' in sg:
        def c_(k): return sg[k].to_numpy() if k in sg else np.full(len(sg), np.nan)
        rang = pd.to_numeric(pd.Series(c_('rang')), errors='coerce').to_numpy()
        zk, mo_a, mo_b = c_('zirkel') == '✓', c_('mom_auf') == True, c_('mom_ab') == True
        vor, hoch, tief = c_('rs_vor_kurs') == True, c_('rs_hoch') == True, c_('rs_tief') == True
        lang = {'Aplus': mo_a & (rang >= 70), 'A': vor | (rang >= 70), 'B': hoch | zk, 'D': rang < 30}
        kurz = {'D': mo_b, 'Aplus': (vor & tief) | (zk & tief), 'A': zk | tief, 'B': rang <= 30}
        for nm, r in (('fortsetzung', 1), ('aufbruch', 1), ('ruecktest', 1), ('abbruch', -1), ('abwaerts', -1)):
            m = (sg['setup'] == nm).to_numpy(); frei = m.copy()
            folge = ('Aplus', 'A', 'B', 'D') if r > 0 else ('D', 'Aplus', 'A', 'B')
            for st in folge:
                mm = frei & np.asarray((lang if r > 0 else kurz)[st], bool)
                g(f'{nm} | Note {st}', mm, r); frei &= ~mm
            g(f'{nm} | Note C', frei, r)
    # Stärke in der Schwäche nach der Katalog-Regel an ALLEN Tagen (zeichen.tage_gegen_markt, 20 Tage)
    sp = SPY.reindex(df.index).ffill()
    r_, ir = df['Close'].pct_change(), sp.pct_change()
    schw, stk = ir <= -0.01, ir >= 0.01
    n_s, p_s = schw.rolling(20).sum(), (schw & (r_ > 0)).rolling(20).sum()
    n_k, m_k = stk.rolling(20).sum(), (stk & (r_ < 0)).rolling(20).sum()
    sis_l = (p_s >= np.maximum(4, 0.6 * n_s)).to_numpy()[I]
    sis_s = (m_k >= np.maximum(4, 0.6 * n_k)).to_numpy()[I]
    g('SiS Katalog long | alle Tage', sis_l, 1); g('Zufall long | alle Tage', np.ones(len(I), bool), 1)
    g('SiS Katalog short | alle Tage', sis_s, -1); g('Zufall short | alle Tage', np.ones(len(I), bool), -1)
    g('Zufall long | Korrektur alle Tage', (n_s >= 4).to_numpy()[I], 1); g('Zufall short | Rally alle Tage', (n_k >= 4).to_numpy()[I], -1)
    for r, nm in ((1, 'pendel long'), (-1, 'pendel short')):
        m = (sg['pendel'] == r).to_numpy()
        g(nm, m, r); g(nm + ' | Richtung ✓', m & (ri == r), r)

if __name__ == '__main__':
    import pickle, time
    fs = sorted(glob.glob(H + '/signale/*.csv'))
    os.makedirs(H + '/' + os.environ.get('TEILE', 'teile'), exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'teil':          # Teillauf: Titel ab Nummer a bis b, Summen speichern
        a_, b_ = int(sys.argv[2]), int(sys.argv[3]); t0 = time.time()
        for f in fs[a_:b_]:
            try: titel(os.path.basename(f)[:-4])
            except Exception as ex: print('Fehler', f, ex)
        pickle.dump(dict(S), open(H + '/' + os.environ.get('TEILE', 'teile') + f'/{a_:05d}.pkl', 'wb'))
        print('Teil', a_, b_, f'{time.time()-t0:.0f} s'); sys.exit()
    for f in sorted(glob.glob(H + '/' + os.environ.get('TEILE', 'teile') + '/*.pkl')):
        for g, v in pickle.load(open(f, 'rb')).items():
            S[g] += v
    fs = [f for f in glob.glob(H + '/' + os.environ.get('TEILE', 'teile') + '/*.pkl')]
    out = {g: {'E': (v[0, 1:] / np.where(v[1, 1:] > 0, v[1, 1:], np.nan)).round(4).tolist(), 'n': v[2, 1:].astype(int).tolist()}
           for g, v in S.items()}
    json.dump({'titel': len(fs), 'gruppen': out}, open(H + '/e_kurven.json', 'w'))
    for g in sorted(out):
        E, n = out[g]['E'], out[g]['n']
        print(f"{g:38s} n={n[0]:7d}  " + "  ".join(f"E{N}={E[N-1]:.2f}" for N in (5, 10, 20, 50, 70, 120)))
