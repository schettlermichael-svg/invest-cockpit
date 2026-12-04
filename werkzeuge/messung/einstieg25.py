"""Bärische Flagge (04.12.2026, Micky: „was ist mit einer bärischen flagge? wollen wir das auch einmal messen?“ –
gewählt: beide Ausstiege vergleichen, Umfeld aufteilen). Ebene Tag, 10 Jahre, Short am Schluss, Stopp 3 ATR darüber.
Regel = Spiegelbild von E6: Stange ≥ −25 % in höchstens 20 Tagen (vom höchsten Hoch der 20 Tage vor dem Flaggentief),
Flagge 5–20 Tage seit dem Flaggentief, Erholung ≤ 25 % und ≤ ½ Stange, heute der erste Schluss unter dem Flaggentief,
unter der 50er, Volumen über dem 50-Tage-Schnitt.
Ausstiege: T5 = raus am Schluss von Tag 5 wie der gefallene Anführer (zonen.SHORT_FRIST), Stopp im Markt · Kron =
gespiegelter Kronleuchter (tiefster Schluss + 8 ATR, fällt nur, nie über dem Anfangsstopp; ≤ 250 T, gekappt 20).
Vergleich: beliebiger Tag (jeder 5.) als Short im selben Umfeld · Bruch ohne Flagge (erster Schluss unter dem 20-Tage-
Tief, unter der 50er, Volumen über dem Schnitt).
Umfeld: alle Titel · Klassen (Garde, Angriff, Einzelkämpfer, Vorhut, Rückzug) · Gelände fällt (S&P unter seiner 200er,
die tiefer steht als vor 20 Tagen) · Korrektur (S&P 10–20 % unter dem Schlusshoch der 252 Tage) · Rang < 30.
vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 über der Vergleichszeile (Kron bzw. T5).
Aufruf: python3 einstieg25.py <teil 0–3> → ein25_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON, FRIST = 250, 8.0, 5


def r_t5(o, h, c, s, ein, st):
    w = h[s + 1:s + 1 + FRIST]
    t_ = np.nonzero(w >= st)[0]
    if len(t_):
        return (ein - max(o[s + 1 + t_[0]], st)) / (st - ein)
    return (ein - c[s + FRIST]) / (st - ein)


def r_kron(o, h, c, atr, s, ein, st0):
    n = len(c); W = min(MAX_T, n - 1 - s)
    lc = np.minimum.accumulate(c[s:s + W])
    stp = np.minimum(st0, np.minimum.accumulate(lc + KRON * atr[s:s + W]))
    ber = h[s + 1:s + 1 + W] >= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (ein - max(o[s + 1 + k], stp[k])) / (st0 - ein)
    return (ein - c[s + W]) / (st0 - ein)


def baerflagge(h, l, c, v, m50, v50):
    n = len(c); F = np.zeros(n, bool); B = np.zeros(n, bool)
    for i in range(60, n):
        if not (c[i] < m50[i] and v[i] > v50[i] and v50[i] > 0):
            continue
        t20 = l[i - 20:i].min()
        if c[i] < t20 and c[i - 1] >= t20:
            B[i] = True
        j = i - 20 + int(np.argmin(l[i - 20:i]))
        t = i - j
        if 5 <= t <= 20 and c[i] < l[j] and c[i - 1] >= l[j]:
            kopf = h[max(0, j - 20):j + 1].max()
            erh = h[j + 1:i].max() if i > j + 1 else h[j]
            if kopf > 0 and 1 - l[j] / kopf >= 0.25 and (erh - l[j]) <= 0.5 * (kopf - l[j]) and erh / l[j] - 1 <= 0.25:
                F[i] = True
    return F, B & ~F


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
    sp = spy.dropna(); m200s = sp.rolling(200).mean()
    FAELLT = (sp < m200s) & (m200s < m200s.shift(20))
    ab_hoch = 1 - sp / sp.rolling(252, min_periods=126).max()
    KORR = (ab_hoch >= 0.10) & (ab_hoch <= 0.20)
    zeilen = []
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
            m50 = pd.Series(c).rolling(50).mean().to_numpy()
            v50 = pd.Series(v).rolling(50).mean().shift(1).to_numpy()
            FL, BR = baerflagge(h, l, c, v, m50, v50)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            muede = (fs == 'Ermüdend').to_numpy() | (fb == 'Ermüdend').to_numpy()
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            geld_gruen = (vz == 2) & ~muede
            garde = ok & vf & geld_gruen
            angriff = ok & ((vf & (vz >= 1) & ~geld_gruen) | (~vf & stg & geld_gruen))
            einzel = ok & vf & (vz == 0)
            vorhut = ok & ~vf & stg & ~geld_gruen
            rueckzug = ok & ~vf & ~stg
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            fa = FAELLT.reindex(idx).fillna(False).to_numpy(bool); ko = KORR.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            for s in np.nonzero(gueltig & (FL | BR | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] + 3 * atr[s]
                kl = ('Garde' if garde[s] else 'Angriff' if angriff[s] else 'Einzelkämpfer' if einzel[s] else
                      'Vorhut' if vorhut[s] else 'Rückzug' if rueckzug[s] else 'sonst')
                zeilen.append((tk, idx[s], bool(FL[s]), bool(BR[s]), bool(i_[s] % 5 == 0), kl, bool(fa[s]), bool(ko[s]),
                               rg[s], r_t5(o, h, c, s, ein, st0), r_kron(o, h, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'flagge', 'bruch', 'zufall', 'klasse', 'faellt', 'korr',
                                               'rang', 'r5', 'rk']), f'{H}/ein25_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein25_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = abschnitt(D.tag); D['k5'], D['kk'] = D.r5.clip(upper=10), D.rk.clip(upper=20)

    def vorn(d, b, sp_):
        je = d.groupby('abschn', observed=True)[sp_].mean(); jb = b.groupby('abschn', observed=True)[sp_].mean()
        return ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index), int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))

    umfelder = [('alle Titel', D.index == D.index), ('Gelände fällt', D.faellt), ('Korrektur 10–20 %', D.korr),
                ('Rang < 30', D.rang < 30)] + [(f'Klasse {k}', D.klasse == k) for k in
                                               ('Garde', 'Angriff', 'Einzelkämpfer', 'Vorhut', 'Rückzug')] + \
        [('Rückzug + Gelände fällt', (D.klasse == 'Rückzug') & D.faellt), ('Rückzug + Korrektur', (D.klasse == 'Rückzug') & D.korr)]
    zz = []
    for name, m in umfelder:
        b = D[m & D.zufall]
        for art, sel in (('Flagge', D.flagge), ('Bruch ohne Flagge', D.bruch), ('beliebiger Tag', D.zufall)):
            d = D[m & sel]
            if len(d) < 20:
                zz.append((name, art, len(d), np.nan, '', np.nan, np.nan, '', np.nan, np.nan)); continue
            v5, n5 = vorn(d, b, 'k5'); vk, nk = vorn(d, b, 'kk')
            zz.append((name, art, len(d), round(d.k5.mean(), 2), v5, n5 if art != 'beliebiger Tag' else np.nan,
                       round(d.kk.mean(), 2), vk, nk if art != 'beliebiger Tag' else np.nan,
                       round((d.r5 > 0).mean() * 100)))
    T = pd.DataFrame(zz, columns=['Umfeld', 'Einstieg', 'n', 'Ø R Tag 5', 'je Abschnitt T5', 'vorn T5',
                                  'Ø R Kron', 'je Abschnitt Kron', 'vorn Kron', 'Treffer T5 %'])
    txt = ('Bärische Flagge (einstieg25.py, 04.12.2026): Short am Schluss, Stopp 3 ATR. vorn = Abschnitte 17-19 / 20-21 / '
           '22-23 / 24-26 über dem beliebigen Tag im selben Umfeld.\n\n' + T.to_string(index=False))
    open(H + '/einstieg25_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    if sys.argv[1] == 'auswerten':
        auswerten()
    else:
        main(int(sys.argv[1]))
