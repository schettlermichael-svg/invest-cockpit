"""Welcher Einstieg trägt? (01.12.2026, Micky: „was wäre denn ein sinnvoller einstieg der trägt?“) Nach ausloeser_r.py
(✓-Tag nicht besser als ein beliebiger Tag): Einstiegs-Kandidaten in derselben Truppe gegen den beliebigen Tag.
Gleich für alle: Einstieg am Schluss, Stopp 3 ATR (ATR 14 Tage), Ausstieg am Stopp (oder schlechterer Eröffnung) oder am
Schluss nach 20 / 70 Tagen; R = Ergebnis ÷ 3 ATR; ohne 15.02.–31.05.2020. Truppe wie dreifach.py: Kraft = Klasse 1–2.
Kandidaten (Ebene Tag): Zufall (jeder 5. Tag) · ✓ Setup (signale/) · Rücksetzer an die steigende 20-Tage-Linie ·
Wendetag nach Rücksetzer (Linie in den letzten 5 Tagen berührt, Schluss über dem Vortageshoch) · Luft holen (3 rote
Schlüsse über der steigenden 50er) · Rücksetzer 1,5–3 ATR unter das 10-Tage-Hoch über der 50er · neues 20-Tage-Hoch ·
am 52-Wochen-Hoch (≤ 3 %) · überdehnt (> 3 ATR über der 20er).
Aufruf: python3 einstieg.py <teil 0–3> → ein_teil<n>.pkl ; python3 einstieg.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

STOPP_ATR, NAH, LANG = 3.0, 1.01, ('fortsetzung', 'aufbruch', 'ruecktest')   # Technik: 1 % an der Linie = „berührt“
FE = ('Führend', 'Erstarkend')


def abschnitt(j):
    return '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    F_sek = kr.felder(C, spy, rv.groupby('etf').groups); F_bra = kr.felder(C, spy, rv.groupby('branche').groups)
    rs = C.div(spy, axis=0); jetzt = rs / rs.shift(20) - 1; steigt = jetzt > 0
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98; rak = m if rak is None else (rak | m)
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    vorne_f = hai | tempo | rak | (R >= 70)
    S = {}
    for tk in sorted(rv.index)[teil::4]:
        try:
            p = f'{H}/kurse/{tk}.csv'
            if not os.path.exists(p):
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 400:
                continue
            idx = df.index; o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close')); n = len(c)
            pc = np.r_[np.nan, c[:-1]]
            atr = pd.Series(np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)).rolling(14).mean().to_numpy()
            cs = pd.Series(c)
            s20, s50 = cs.rolling(20).mean().to_numpy(), cs.rolling(50).mean().to_numpy()
            s20_auf = s20 > np.r_[np.full(5, np.nan), s20[:-5]]; s50_auf = s50 > np.r_[np.full(5, np.nan), s50[:-5]]
            hs = pd.Series(h)
            h10 = hs.rolling(10).max().to_numpy(); h20v = hs.shift(1).rolling(20).max().to_numpy()
            h252 = hs.rolling(252).max().to_numpy()
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            beruehrt = l <= s20 * NAH
            ber5 = pd.Series(beruehrt).rolling(5, min_periods=1).max().to_numpy() > 0
            rot = c < pc; rot3 = rot & np.r_[False, rot[:-1]] & np.r_[False, False, rot[:-2]]
            i_ = np.arange(n)
            ev = {'Zufall': i_ % 5 == 0,
                  'Rücksetzer an die 20er': s20_auf & (c > s50) & beruehrt & (c >= s20 / NAH),
                  'Wendetag nach Rücksetzer': s20_auf & (c > s50) & ber5 & (c > np.r_[np.nan, h[:-1]]),
                  'Luft holen (3 rote Tage)': rot3 & (c > s50) & s50_auf,
                  'Rücksetzer 1,5–3 ATR': ((h10 - c) >= 1.5 * atr) & ((h10 - c) <= 3 * atr) & (c > s50),
                  'neues 20-Tage-Hoch': c > h20v,
                  'am 52W-Hoch (≤ 3 %)': c >= 0.97 * h252,
                  'überdehnt (> 3 ATR über 20er)': (c - s20) > 3 * atr}
            sp = f'{H}/signale/{tk}.csv'
            if os.path.exists(sp) and os.path.getsize(sp) > 5:
                sg = pd.read_csv(sp, parse_dates=['tag'])
                if 'setup' in sg:
                    pos = idx.get_indexer(sg.loc[sg['setup'].isin(LANG), 'tag']); m_ = np.zeros(n, bool); m_[pos[pos >= 0]] = True
                    ev['✓ Setup'] = m_
            gueltig = (i_ >= 252) & (i_ + 70 < n) & (atr > 0) & ok & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            jahr = idx.year.to_numpy()
            for N in (20, 70):
                W = fenster(l[1:], N)                     # Zeile i = Tiefs der Tage i+1 … i+N
                for name, e in ev.items():
                    sel = np.where(e & gueltig)[0]
                    if not len(sel):
                        continue
                    st = c[sel] - STOPP_ATR * atr[sel]
                    tr = W[sel] <= st[:, None]; hat = tr.any(1); k = tr.argmax(1)
                    r = np.where(hat, (np.minimum(o[sel + 1 + k], st) - c[sel]), c[sel + N] - c[sel]) / (STOPP_ATR * atr[sel])
                    for j, rr in zip(sel, r):
                        gk = 'Kraft' if kraft[j] else 'Rest'
                        for g in (f'{name} | {N} T | {gk}', f'{name} | {N} T | {gk} | {abschnitt(jahr[j])}'):
                            s = S.setdefault(g, np.zeros(3)); s += (1, rr, rr > 0)
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.to_pickle(S, f'{H}/ein_teil{teil}.pkl')


def auswerten():
    T = {}
    for f in glob.glob(H + '/ein_teil[0-3].pkl'):
        for k, v in pd.read_pickle(f).items():
            T[k] = T.get(k, 0) + v
    z = [f'{k:62s} n={int(s[0]):8d}  Ø {s[1]/s[0]:+.3f} R  Treffer {s[2]/s[0]*100:3.0f} %' for k, s in sorted(T.items()) if s[0] >= 30]
    open(H + '/einstieg_ergebnis.txt', 'w').write('\n'.join(z) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
