"""Bringt der AVWAP einen Edge? (03.12.2026, Micky: „ja mess das. dann wissen wir es. messe auch generell einmal, ob ein
avwap einen edge bringt.“) Ebene Tag, 10 Jahre, ohne Blick in die Zukunft: jeder Anker wird an jedem Tag nur aus den
Kerzen bis zu diesem Tag bestimmt. AVWAP = Σ(typischer Preis × Volumen) / Σ Volumen ab dem Anker (wie avwap.reihe).

Anker (nachgebildet wie kern/avwap.anker, vereinfacht):
  jahr      erster Handelstag des Jahres
  zahlen    letzter Zahlen-Reaktionstag (Meldetag, bei „nach Schluss“ der Tag danach), höchstens 126 Tage zurück
  ereignis  letzte Lücke ab 4 % oder Volumen ≥ 2 × Schnitt 50 mit Bewegung ab 3 %, höchstens 126 Tage, nicht ±1 Tag
            neben dem Zahlentag
  hoch      letztes Hoch: jüngstes Hoch (Hoch der 5 Tage), seitdem nicht überschritten, bestätigt durch einen Rückgang
            von 8 % (am Tag, an dem er eintritt)
  tief      Tief der Bewegung: tiefstes Tief zwischen dem früheren, höheren Hoch (sonst 252 Tage) und dem letzten Hoch;
            fiel der Kurs seitdem darunter, kein Anker

1 · Abprall: Berührung von oben (Schluss gestern über der Linie, Tief heute an/unter ihr) bzw. von unten (Schluss
    gestern darunter, Hoch heute an/über ihr). Ergebnis in Richtung der erwarteten Reaktion (oben = aufwärts): Weg nach
    10 Tagen in ATR (Schluss zu Schluss) und „hält“ = 5 Tage kein Schluss 0,5 ATR jenseits der Linie. Vergleich: dieselbe
    Linie um 4 % verschoben (×0,96 und ×1,04) – gleiche Form, aber kein echter Anker.
2 · Filter für E1–E5 (kern/einstieg.verlauf): Kurs über bzw. unter dem AVWAP am Kauftag; Kauf am Schluss, Stopp 3 ATR;
    Ø R fest 70 Tage (gekappt 10) und Kronleuchter 8 ATR (≤ 250 T, gekappt 20). Alle Titel und Truppe (Kraft · Gelände
    steigt · Rang ≥ 90).
3 · Allgemein: beliebiger Tag (jeder 5.) über bzw. unter dem AVWAP, über dem steigenden AVWAP (höher als vor 10 Tagen)
    und die Rückeroberung (Schluss kreuzt von unten über die Linie) als Einstieg – gegen alle beliebigen Tage.
Aufruf: python3 einstieg23.py <teil 0–3> → ein23_teil<n>.pkl ; … auswerten"""
import os, sys, io, json, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0
FUND = os.path.join(H, '..', 'InvestCockpit', 'daten', 'fundament')
ANKER = ('jahr', 'zahlen', 'ereignis', 'hoch', 'tief')
VERSCHOB = (0.96, 1.04)


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def r_kron(o, l, c, atr, s, ein, st0):
    n = len(c); W = min(MAX_T, n - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


def zahltage(tk, idx):
    p = os.path.join(FUND, f'{tk}.json')
    if not os.path.exists(p):
        return None
    try:
        g = pd.read_json(io.StringIO(json.load(open(p))['gewinne']), orient='split')
    except Exception:  # noqa: BLE001
        return None
    aus = set()
    ns_ = g['nach_schluss'] if 'nach_schluss' in g else [False] * len(g)
    for t_, ns in zip(pd.to_datetime(g.index), ns_):
        j = int(idx.searchsorted(t_))
        if j < len(idx):
            aus.add(j + 1 if (bool(ns) and idx[j] == t_) else j)
    return sorted(x for x in aus if x < len(idx))


def anker_reihen(o, h, l, c, v, idx, zt):
    """Je Anker der Index des Ankers an jedem Tag (−1 = keiner), kausal."""
    n = len(c)
    A = {k: np.full(n, -1) for k in ANKER}
    jahr = idx.year.to_numpy()
    erster = np.r_[True, jahr[1:] != jahr[:-1]]
    letzt = -1
    for i in range(n):
        if erster[i]:
            letzt = i
        A['jahr'][i] = letzt if letzt > 0 else -1
    zt_ok = np.zeros(n, bool)
    if zt:
        z = -1; zs = set(zt)
        for i in range(n):
            if i in zs:
                z = i
            if z >= 0 and i - z <= 126:
                A['zahlen'][i] = z
        for j in zt:
            zt_ok[max(0, j - 1):j + 2] = True
    v50 = pd.Series(v).rolling(50).mean().shift(1).to_numpy()
    pc = np.r_[np.nan, c[:-1]]
    with np.errstate(invalid='ignore', divide='ignore'):
        ev = ((np.abs(o / pc - 1) >= 0.04) | ((v >= 2 * v50) & (np.abs(c / pc - 1) >= 0.03))) & ~zt_ok
    e = -1
    for i in range(n):
        if ev[i]:
            e = i
        if e >= 0 and i - e <= 126:
            A['ereignis'][i] = e
    # letztes Hoch / Tief der Bewegung: Stapel offener Hochs (absteigende Preise), je mit tiefstem Tief seither
    stapel = []           # [idx, preis, tiefst_seit, bestaetigt]
    for i in range(n):
        for s_ in stapel:
            if l[i] < s_[2]:
                s_[2] = l[i]
            if not s_[3] and s_[2] <= s_[1] * 0.92:
                s_[3] = True
        while stapel and stapel[-1][1] <= h[i]:
            stapel.pop()
        if i >= 5 and h[i] >= h[i - 5:i + 1].max():
            stapel.append([i, h[i], np.inf, False])
        best = [k for k, s_ in enumerate(stapel) if s_[3]]
        if best:
            k = best[-1]; hi = stapel[k][0]
            A['hoch'][i] = hi
            vor = stapel[k - 1][0] if k > 0 else max(0, hi - 252)
            if hi > vor:
                t = vor + int(np.argmin(l[vor:hi + 1]))
                if l[t + 1:i + 1].min(initial=np.inf) >= l[t] and t < i:
                    A['tief'][i] = t
    return A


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
    T, S = [], []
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
            atr = vcp_zone.atr(df).to_numpy(float)
            tp = (h + l + c) / 3
            CPV, CV = np.r_[0, np.cumsum(tp * v)], np.r_[0, np.cumsum(v)]
            zt = zahltage(tk, idx)
            A = anker_reihen(o, h, l, c, v, idx, zt)
            i_ = np.arange(n)
            linie = {}
            for k, a in A.items():
                with np.errstate(invalid='ignore', divide='ignore'):
                    L = np.where((a >= 0) & (i_ - a >= 1), (CPV[i_ + 1] - CPV[np.maximum(a, 0)]) /
                                 (CV[i_ + 1] - CV[np.maximum(a, 0)]), np.nan)
                gleich = np.r_[False, a[1:] == a[:-1]] & (a >= 0)
                linie[k] = (L, gleich)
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
            K = kraft & GEL.reindex(idx).fillna(False).to_numpy(bool) & (rg >= 90)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona
            # 1 · Abprall an echter und verschobener Linie
            for k, (L, gleich) in linie.items():
                for fak in (1.0,) + VERSCHOB:
                    Lf = L * fak
                    Lv = np.r_[np.nan, Lf[:-1]]
                    with np.errstate(invalid='ignore'):
                        von_oben = gleich & (np.r_[np.nan, c[:-1]] > Lv) & (l <= Lf) & gueltig
                        von_unten = gleich & (np.r_[np.nan, c[:-1]] < Lv) & (h >= Lf) & gueltig
                    for art, sel, sg in (('Stütze', von_oben, 1), ('Widerstand', von_unten, -1)):
                        for s in np.nonzero(sel)[0]:
                            weg = sg * (c[s + 10] - c[s]) / atr[s]
                            f5 = c[s + 1:s + 6]
                            haelt = bool(np.all(f5 >= Lf[s] - 0.5 * atr[s])) if sg > 0 else bool(np.all(f5 <= Lf[s] + 0.5 * atr[s]))
                            T.append((tk, idx[s], k, 'echt' if fak == 1.0 else 'verschoben', art, bool(K[s]), weg, haelt))
            # 2 und 3 · Einstiege und beliebige Tage
            for s in np.nonzero(gueltig & (e_any | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                r70 = r_fest(o, l, c, s, ein, st0, 70); rk = r_kron(o, l, c, atr, s, ein, st0)
                lage = {}
                for k, (L, gleich) in linie.items():
                    if L[s] == L[s]:
                        steig = s >= 10 and L[s - 10] == L[s - 10] and A[k][s] == A[k][s - 10] and L[s] > L[s - 10]
                        zurueck = gleich[s] and c[s - 1] < L[s - 1] and c[s] > L[s]
                        lage[k] = (bool(c[s] > L[s]), bool(steig), bool(zurueck))
                S.append((tk, idx[s], bool(e_any[s]), bool(i_[s] % 5 == 0), bool(K[s]), r70, rk, json.dumps(lage)))
            # Rückeroberung an Tagen, die weder E-Signal noch jeder 5. Tag sind
            for k, (L, gleich) in linie.items():
                with np.errstate(invalid='ignore'):
                    rueck = gleich & (np.r_[np.nan, c[:-1]] < np.r_[np.nan, L[:-1]]) & (c > L) & gueltig & ~e_any & (i_ % 5 != 0)
                for s in np.nonzero(rueck)[0]:
                    ein, st0 = c[s], c[s] - 3 * atr[s]
                    S.append((tk, idx[s], False, False, bool(K[s]), r_fest(o, l, c, s, ein, st0, 70),
                              r_kron(o, l, c, atr, s, ein, st0), json.dumps({k: (True, False, True)})))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(T, columns=['tk', 'tag', 'anker', 'linie', 'art', 'K', 'weg', 'haelt']),
                  pd.DataFrame(S, columns=['tk', 'tag', 'E', 'zufall', 'K', 'r70', 'rk', 'lage'])), f'{H}/ein23_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    P = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein23_teil[0-3].pkl'))]
    T = pd.concat([p[0] for p in P], ignore_index=True)
    S = pd.concat([p[1] for p in P], ignore_index=True).replace([np.inf, -np.inf], np.nan)
    del P
    for c_ in ('tk', 'anker', 'linie', 'art'):
        T[c_] = T[c_].astype('category')
    T['ab'] = abschnitt(T.tag); S['ab'] = abschnitt(S.tag)
    T['weg'] = T.weg.clip(-15, 15)
    S['k70'], S['kk'] = S.r70.clip(upper=10), S.rk.clip(upper=20)
    lagen = [json.loads(x) for x in S.lage]
    for k in ANKER:                                    # je Anker: über, steigend, Rückeroberung (NaN = kein Anker)
        for j, nm in enumerate(('ueber', 'steig', 'rueck')):
            S[f'{k}_{nm}'] = [(d[k][j] if k in d else np.nan) for d in lagen]
    S = S.drop(columns='lage')
    aus = [__doc__.split('\n')[0], '']
    z = ['1 · Abprall: echte Linie gegen dieselbe Linie um 4 % verschoben · Weg 10 T in ATR in Richtung der Reaktion · '
         'hält = 5 Tage kein Schluss 0,5 ATR jenseits · vorn = Abschnitte, in denen der Weg der echten Linie größer ist']
    for sicht, d in (('alle Titel', T), ('Truppe', T[T.K])):
        g = d.groupby(['anker', 'art', 'linie'], observed=True)
        t = pd.DataFrame({'n': g.size(), 'Weg 10 T (ATR)': g.weg.mean().round(3), 'hält %': (g.haelt.mean() * 100).round(1)})
        t = t.unstack('linie')
        je = d.groupby(['anker', 'art', 'linie', 'ab'], observed=True).weg.mean().unstack('linie')
        t['vorn (von 4)'] = (je['echt'] > je['verschoben']).groupby(level=[0, 1]).sum()
        z.append(f'--- {sicht} ---\n' + t.to_string())
    aus.append('\n\n'.join(z))

    def tab(d, titel):
        je_alle = d.groupby('ab', observed=True).kk.mean()
        zeilen = [('alle', len(d), d.k70.mean(), d.kk.mean(), np.nan)]
        for k in ANKER:
            u, st_ = d[f'{k}_ueber'], d[f'{k}_steig']
            for wort, m in (('über', u == True), ('unter', u == False), ('über steigend', (u == True) & (st_ == True))):  # noqa: E712
                dd = d[m]
                if len(dd) < 30:
                    continue
                je = dd.groupby('ab', observed=True).kk.mean()
                zeilen.append((f'{k} · {wort}', len(dd), dd.k70.mean(), dd.kk.mean(),
                               int(sum(je.get(a, np.nan) > je_alle.get(a, np.nan) for a in je_alle.index))))
        t = pd.DataFrame(zeilen, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter', 'vorn ggü. alle (von 4)'])
        return f'--- {titel} ---\n' + t.round(2).to_string(index=False)
    aus.append('2 · E1–E5 nach Lage zum AVWAP am Kauftag')
    aus.append(tab(S[S.E], 'alle Titel'))
    aus.append(tab(S[S.E & S.K], 'Truppe'))
    aus.append('3 · Beliebiger Tag (jeder 5.) nach Lage zum AVWAP')
    aus.append(tab(S[S.zufall], 'alle Titel'))
    aus.append(tab(S[S.zufall & S.K], 'Truppe'))
    rk = S[~S.E & ~S.zufall]
    z = ['3b · Rückeroberung (Schluss kreuzt von unten über den AVWAP) als Einstieg gegen beliebige Tage']
    for sicht, d, basis in (('alle Titel', rk, S[S.zufall]), ('Truppe', rk[rk.K], S[S.zufall & S.K])):
        je_b = basis.groupby('ab', observed=True).kk.mean()
        zz = [('beliebiger Tag', len(basis), basis.k70.mean(), basis.kk.mean(), np.nan)]
        for k in ANKER:
            dd = d[d[f'{k}_rueck'] == True]  # noqa: E712
            if len(dd) < 30:
                continue
            je = dd.groupby('ab', observed=True).kk.mean()
            zz.append((f'Rückeroberung {k}', len(dd), dd.k70.mean(), dd.kk.mean(),
                       int(sum(je.get(a, np.nan) > je_b.get(a, np.nan) for a in je_b.index))))
        z.append(f'--- {sicht} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                                   'vorn (von 4)']).round(2).to_string(index=False))
    aus.append('\n\n'.join(z))
    open(H + '/einstieg23_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
