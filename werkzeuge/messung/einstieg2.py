"""Einstieg mit Edge gesucht (01.12.2026, Micky: „irgend einen sinnvollen einstieg mit edge muss es ja geben. finde es
heraus.“). Regel VOR dem Blick auf die Zahlen festgelegt, damit kein Zufallstreffer als Edge durchgeht:
Kandidaten nur aus der Literatur; alle gleich gemessen wie einstieg.py (Kauf am Schluss, Stopp 3 ATR, Ausstieg am Stopp
oder am Schluss nach 10 / 20 / 70 Tagen, R = Ergebnis ÷ 3 ATR, ohne 15.02.–31.05.2020, Truppe Kraft = Klasse 1–2).
Edge heißt: in der Truppe Kraft vor dem beliebigen Tag (jeder 5. Tag) derselben Truppe, in mindestens 3 von 4
Abschnitten (2017–19 · 2020–21 · 2022–23 · 2024–26), auf derselben Haltedauer.
Kandidaten (Ebene Tag; Quelle):
 Zahlen-Reaktion ≥ +3 % mit Volumen ≥ 1,5× (Post-Earnings-Drift, Bernard/Thomas; O'Neil) · dasselbe mit Überraschung
 ≥ 5 % · Gap ≥ 4 % mit Volumen ≥ 1,5× und Schluss über der Eröffnung · Gap ≥ 10 % mit Volumen ≥ 3× (Episodic Pivot,
 Kullamägi) · Pocket Pivot (Morales/Kacher: Volumen über jedem Abgabetag der letzten 10, nahe der 10er oder 50er) ·
 NR7 (Crabel) · Innenstab (Crabel) · Enge: ATR 5 ÷ ATR 50 < 0,6 (Minervini VCP) · RSI 2 < 10 über der 200er
 (Connors) · Wochenschluss im oberen Viertel nach Plus-Woche (Micky: freitags keine Gewinnmitnahmen) ·
 Rückeroberung der 50er · eingequetscht: steigende Tiefs bei gleichen Hochs über 15 Tage (Micky) ·
 Wendetag nach Rücksetzer 1,5–3 ATR · zum Vergleich Luft holen und Zufall.
Aufruf: python3 einstieg2.py <teil 0–3> → ein2_teil<n>.pkl ; python3 einstieg2.py auswerten"""
import os, sys, glob, json, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

STOPP_ATR, FE = 3.0, ('Führend', 'Erstarkend')
FUND = H + '/../InvestCockpit/daten/fundament'


def abschnitt(j):
    return '2017-19' if j < 2020 else '2020-21' if j < 2022 else '2022-23' if j < 2024 else '2024-26'


def zahlentage(tk, idx):
    """Reaktionstag je Zahlentermin (nach Börsenschluss → nächster Handelstag) mit Überraschung %."""
    p = f'{FUND}/{tk}.json'
    if not os.path.exists(p):
        return {}
    try:
        g = json.load(open(p)).get('gewinne')
        g = pd.read_json(g, orient='split') if isinstance(g, str) else None
    except Exception:  # noqa: BLE001
        return {}
    if g is None or g.empty:
        return {}
    aus = {}
    for d, r in g.iterrows():
        d = pd.Timestamp(d).normalize()
        k = idx.searchsorted(d + pd.Timedelta(days=1) if bool(r.get('nach_schluss')) else d)
        if k < len(idx):
            aus[k] = r.get('ueberraschung_pct')
    return aus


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
            idx = df.index; n = len(df)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            pc = np.r_[np.nan, c[:-1]]; ph, pl = np.r_[np.nan, h[:-1]], np.r_[np.nan, l[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            a5, a50 = pd.Series(tr).rolling(5).mean().to_numpy(), pd.Series(tr).rolling(50).mean().to_numpy()
            cs, hs, ls, vs = pd.Series(c), pd.Series(h), pd.Series(l), pd.Series(v)
            s10, s50, s200 = (cs.rolling(k).mean().to_numpy() for k in (10, 50, 200))
            s50v = np.r_[np.nan, s50[:-1]]
            s50_auf = s50 > np.r_[np.full(5, np.nan), s50[:-5]]
            v50 = vs.shift(1).rolling(50).mean().to_numpy()
            ab_vol = vs.where(cs < cs.shift(1), 0).shift(1).rolling(10).max().to_numpy()
            rng = h - l; nr7 = rng <= pd.Series(rng).rolling(7).min().to_numpy()
            d_ = cs.diff(); up = d_.clip(lower=0).ewm(alpha=0.5, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
            rsi2 = (100 - 100 / (1 + up / dn.replace(0, np.nan))).to_numpy()
            h10 = hs.rolling(10).max().to_numpy()
            rueck = ((h10 - c) >= 1.5 * atr) & ((h10 - c) <= 3 * atr) & (c > s50)
            rot = c < pc; rot3 = rot & np.r_[False, rot[:-1]] & np.r_[False, False, rot[:-2]]
            # Woche: letzter Handelstag der Kalenderwoche
            wk = idx.to_period('W'); letzter = np.r_[wk[1:] != wk[:-1], True]
            wdf = pd.DataFrame({'h': h, 'l': l, 'c': c, 'w': wk}); g_ = wdf.groupby('w')
            wh, wl = g_['h'].transform('max').to_numpy(), g_['l'].transform('min').to_numpy()
            wlast = pd.Series(c).groupby(wk.to_numpy()).last()
            prev_wclose = wlast.shift(1).reindex(wk.to_numpy()).to_numpy()
            woche = letzter & (c >= wl + 0.75 * (wh - wl)) & (c > prev_wclose)
            # eingequetscht: drei 5-Tage-Blöcke, Tiefs steigen, Hochs innerhalb 1 ATR
            lo5, hi5 = ls.rolling(5).min().to_numpy(), hs.rolling(5).max().to_numpy()
            sh = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]   # noqa: E731
            quetsch = (lo5 > sh(lo5, 5)) & (sh(lo5, 5) > sh(lo5, 10)) & \
                (np.nanmax([hi5, sh(hi5, 5), sh(hi5, 10)], axis=0) - np.nanmin([hi5, sh(hi5, 5), sh(hi5, 10)], axis=0) <= atr) & (c > s50)
            zt = zahlentage(tk, idx)
            zr = np.zeros(n, bool); zu = np.zeros(n, bool)
            for k, ue in zt.items():
                if k > 0 and c[k] >= pc[k] * 1.03 and v[k] >= 1.5 * v50[k]:
                    zr[k] = True
                    zu[k] = ue == ue and ue is not None and ue >= 5
            i_ = np.arange(n)
            ev = {'Zufall': i_ % 5 == 0,
                  'Luft holen (3 rote Tage)': rot3 & (c > s50) & s50_auf,
                  'Zahlen-Reaktion ≥ +3 % mit Volumen': zr,
                  'Zahlen-Reaktion + Überraschung ≥ 5 %': zu,
                  'Gap ≥ 4 % mit Volumen 1,5×': (o >= pc * 1.04) & (v >= 1.5 * v50) & (c >= o),
                  'Gap ≥ 10 % mit Volumen 3× (EP)': (o >= pc * 1.10) & (v >= 3 * v50),
                  'Pocket Pivot': (c > pc) & (v > ab_vol) & (c > s50) & ((l <= s10 * 1.02) | (l <= s50 * 1.02)),
                  'NR7': nr7 & (c > s50),
                  'Innenstab': (h <= ph) & (l >= pl) & (c > s50),
                  'Enge (ATR5/ATR50 < 0,6)': (a5 < 0.6 * a50) & (c > s50),
                  'RSI 2 < 10 über der 200er': (rsi2 < 10) & (c > s200),
                  'Wochenschluss stark': woche,
                  'Rückeroberung der 50er': (c > s50) & (pc <= s50v),
                  'eingequetscht (steigende Tiefs)': quetsch,
                  'Wendetag nach Rücksetzer': np.r_[False, rueck[:-1]] & (c > ph)}
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            gueltig = (i_ >= 252) & (i_ + 70 < n) & (atr > 0) & ok & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            jahr = idx.year.to_numpy()
            for N in (10, 20, 70):
                W = fenster(l[1:], N)
                for name, e in ev.items():
                    sel = np.where(e & gueltig)[0]
                    if not len(sel):
                        continue
                    st = c[sel] - STOPP_ATR * atr[sel]
                    t_ = W[sel] <= st[:, None]; hat = t_.any(1); k = t_.argmax(1)
                    r = np.where(hat, np.minimum(o[sel + 1 + k], st) - c[sel], c[sel + N] - c[sel]) / (STOPP_ATR * atr[sel])
                    for j, rr in zip(sel, r):
                        gk = 'Kraft' if kraft[j] else 'Rest'
                        for g in (f'{name} | {N} T | {gk}', f'{name} | {N} T | {gk} | {abschnitt(jahr[j])}'):
                            s = S.setdefault(g, np.zeros(3)); s += (1, rr, rr > 0)
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.to_pickle(S, f'{H}/ein2_teil{teil}.pkl')


def auswerten():
    T = {}
    for f in glob.glob(H + '/ein2_teil[0-3].pkl'):
        for k, v in pd.read_pickle(f).items():
            T[k] = T.get(k, 0) + v
    z = [f'{k:62s} n={int(s[0]):8d}  Ø {s[1]/s[0]:+.3f} R  Treffer {s[2]/s[0]*100:3.0f} %' for k, s in sorted(T.items()) if s[0] >= 30]
    open(H + '/einstieg2_ergebnis.txt', 'w').write('\n'.join(z) + '\n')
    # Edge-Regel: Kraft, je Haltedauer, Abschnitte vor dem Zufall
    ab = ('2017-19', '2020-21', '2022-23', '2024-26'); zl = []
    for N in (10, 20, 70):
        zf = {a: T.get(f'Zufall | {N} T | Kraft | {a}') for a in ab}
        for name in sorted({k.split(' | ')[0] for k in T}):
            g = T.get(f'{name} | {N} T | Kraft')
            if g is None or name == 'Zufall':
                continue
            vorn = sum(1 for a in ab if T.get(f'{name} | {N} T | Kraft | {a}') is not None and zf[a] is not None
                       and T[f'{name} | {N} T | Kraft | {a}'][1] / T[f'{name} | {N} T | Kraft | {a}'][0] > zf[a][1] / zf[a][0])
            z0 = T[f'Zufall | {N} T | Kraft']
            zl.append(f'{N:2d} T | {name:40s} n={int(g[0]):7d}  Ø {g[1]/g[0]:+.3f}  Zufall {z0[1]/z0[0]:+.3f}  '
                      f'Abstand {g[1]/g[0]-z0[1]/z0[0]:+.3f}  vorn {vorn}/4' + ('  ◀ EDGE' if vorn >= 3 and g[1]/g[0] > z0[1]/z0[0] else ''))
    open(H + '/einstieg2_edge.txt', 'w').write('\n'.join(zl) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
