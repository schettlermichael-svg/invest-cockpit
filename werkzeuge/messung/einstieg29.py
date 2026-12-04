"""Zahlentermin: Streuung statt Schnitt (04.12.2026, Micky: „warum warnen dann immer alle vor einem Einstieg bei einem
Zahlentermin?“ – „ja miss das mal durch“). E1–E6 (kern/einstieg.verlauf), Kauf am Schluss, Stopp 3 ATR, Kronleuchter-
Exit 8 ATR (Lücken zählen zum Eröffnungskurs). Gruppen: nächste Zahlen in 1–5 / 6–15 Handelstagen nach dem Kauf oder später
(Gewinndaten Yahoo, nur Titel mit Daten), alle Titel und Truppe (Kraft · Gelände steigt · Rang ≥ 70).
Je Gruppe: Ø R, Median, Anteil Verlust ≤ −1,5 R / ≤ −2 R / ≤ −3 R (mehr als der Stopp: nur über eine Lücke möglich),
1-%-Quantil (der schlimme Fall), Anteil Gewinner ≥ +3 R. Dazu am Reaktionstag, solange die Position noch offen ist: die
Lücke über Nacht in ATR (abwärts ≥ 3 ATR = durch den Anfangsstopp, ≥ 5 ATR, ≥ 8 ATR) gegen einen beliebigen anderen Tag.
Aufruf: python3 einstieg29.py <teil 0–3> → ein29_teil<n>.pkl ; … auswerten"""
import os, sys, io, json, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')   # messung hat ein eigenes einstieg.py
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0
FUND = os.path.join(H, '..', 'InvestCockpit', 'daten', 'fundament')


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def r_kron(o, l, c, atr, s, ein, st0):
    """Kronleuchter 8 ATR → (R, Tage, Tage bis der Stopp den Kauf sichert – sonst die Tage selbst)."""
    n = len(c); W = min(MAX_T, n - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    sicher = np.nonzero(stp >= ein)[0]
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0), k + 1, (int(sicher[0]) + 1 if len(sicher) and sicher[0] < k else k + 1)
    return (c[s + W] - ein) / (ein - st0), W, (int(sicher[0]) + 1 if len(sicher) else W)


def termine(tk):
    p = os.path.join(FUND, f'{tk}.json')
    if not os.path.exists(p):
        return None
    try:
        g = pd.read_json(io.StringIO(json.load(open(p))['gewinne']), orient='split')
        return g
    except Exception:  # noqa: BLE001
        return None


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
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    E, L = [], []
    for tk in sorted(rv.index)[teil::4]:
        try:
            p = f'{H}/kurse/{tk}.csv'
            g = termine(tk)
            if not os.path.exists(p) or g is None or not len(g):
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 400:
                continue
            idx = df.index; n = len(df)
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            atr = vcp_zone.atr(df).to_numpy(float)
            vl = ek.verlauf(df)
            e_any = np.zeros(n, bool)
            for k in vl:
                e_any |= vl[k]
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            K = kraft & gel & (rg >= 70)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            tage = []
            for t_, ns in zip(pd.to_datetime(g.index), g['nach_schluss'] if 'nach_schluss' in g else [False] * len(g)):
                j = int(idx.searchsorted(t_))
                if j >= n:
                    continue
                j = j + 1 if (bool(ns) and idx[j] == t_) else j
                if j < n:
                    tage.append(j)
            tage = np.array(sorted(set(tage)))
            if not len(tage):
                continue
            naechst = np.full(n, np.nan)
            pos_ = np.searchsorted(tage, i_, side='right')
            has = pos_ < len(tage)
            naechst[has] = tage[pos_[has]] - i_[has]
            luecke = np.r_[np.nan, (o[1:] - c[:-1]) / np.where(atr[:-1] > 0, atr[:-1], np.nan)]   # Lücke in ATR des Vortags
            ist_tag = np.zeros(n, bool); ist_tag[tage] = True
            for j in np.nonzero(gueltig)[0]:
                if ist_tag[j] or j % 5 == 0:
                    L.append((bool(ist_tag[j]), bool(K[j]), luecke[j]))
            for s in np.nonzero(e_any & gueltig)[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                rk, dk, _ = r_kron(o, l, c, atr, s, ein, st0)
                j = s + int(naechst[s]) if naechst[s] == naechst[s] else None
                lz = luecke[j] if j is not None and naechst[s] <= dk and j < n else np.nan   # Lücke am Reaktionstag, noch offen
                E.append((tk, idx[s], bool(K[s]), naechst[s], rk, lz))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(E, columns=['tk', 'tag', 'K', 'naechst', 'rk', 'lz']),
                  pd.DataFrame(L, columns=['zahltag', 'K', 'luecke'])), f'{H}/ein29_teil{teil}.pkl')


def auswerten():
    tt = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein29_teil[0-3].pkl'))]
    E = pd.concat([a for a, _ in tt], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    L = pd.concat([b for _, b in tt], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna()
    E['zt'] = pd.cut(E.naechst, [0, 5, 15, 10000], labels=['Zahlen in 1–5 T', 'Zahlen in 6–15 T', 'Zahlen später'])
    E['kk'] = E.rk.clip(upper=20)

    def zeile(name, d):
        r = d.rk
        return (name, len(d), round(d.kk.mean(), 2), round(r.median(), 2), round((r <= -1.5).mean() * 100, 1),
                round((r <= -2).mean() * 100, 2), round((r <= -3).mean() * 100, 2), round(r.quantile(0.01), 2),
                round(r.min(), 1), round((r >= 3).mean() * 100, 1))
    sp = ['Gruppe', 'n', 'Ø R Kron', 'Median R', '≤ −1,5 R %', '≤ −2 R %', '≤ −3 R %', '1-%-Quantil R', 'schlimmster R',
          '≥ +3 R %']
    aus = ['Zahlentermin: Streuung statt Schnitt (einstieg29.py, 04.12.2026). E1–E6, Stopp 3 ATR, Kronleuchter-Exit, '
           'Lücken zum Eröffnungskurs.']
    for sicht, d in (('alle Titel mit Gewinndaten', E), ('Truppe (Kraft · Gelände steigt · Rang ≥ 70)', E[E.K])):
        zz = [zeile(z, d[d.zt == z]) for z in ('Zahlen in 1–5 T', 'Zahlen in 6–15 T', 'Zahlen später')]
        aus.append(sicht + '\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
    zz = []
    for sicht, d in (('alle Titel', L), ('Truppe', L[L.K])):
        for zt, nm in ((True, 'Reaktionstag'), (False, 'anderer Tag')):
            x = d[d.zahltag == zt].luecke
            zz.append((sicht, nm, len(x), round((x <= -3).mean() * 100, 2), round((x <= -5).mean() * 100, 2),
                       round((x <= -8).mean() * 100, 2), round((x >= 3).mean() * 100, 2), round(x.quantile(0.01), 1)))
    aus.append('Lücke über Nacht in ATR (abwärts ≤ −3 ATR = durch den Anfangsstopp eines Kaufs am Vortag)\n'
               + pd.DataFrame(zz, columns=['Sicht', 'Tag', 'n', '≤ −3 ATR %', '≤ −5 ATR %', '≤ −8 ATR %', '≥ +3 ATR %',
                                           '1-%-Quantil ATR']).to_string(index=False))
    d = E[E.zt == 'Zahlen in 1–5 T'].lz.dropna()
    aus.append(f'Positionen mit Zahlen in 1–5 T, Lücke am Reaktionstag (n {len(d)}): ≤ −3 ATR {round((d <= -3).mean() * 100, 1)} % · '
               f'≤ −5 ATR {round((d <= -5).mean() * 100, 1)} % · ≥ +3 ATR {round((d >= 3).mean() * 100, 1)} %')
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg29_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
