"""Lockern? Long unter der 50er und Short nach dem Bruch der 50er (einstieg30.py, 04.12.2026, Micky: „und seit dem gab es
kein einziges neues einstiegssignal für long oder short? sind unsere setups nicht zu starr?“ – „miss beides durch“).
Anlass: HWM 20.08.–04.11.2026 jeden Tag unter der 50er, −36 %; Ende Sept./Okt. Enge 0,59–0,67 (E2 ohne die 50er).
Ebene Tag, 10 Jahre (Corona 15.02.–31.05.2020 ausgelassen), Kauf/Verkauf am Schluss, Stopp 3 ATR.

1 · Long: die Bedingungen von E2 (Enge: ATR 5 < 60 % ATR 50) und E5 (1,5–3 ATR unter dem 10-Tage-Hoch, Volumen 3 Tage
    < 70 % des Schnitts) ohne die 50er, 🤝 gesperrt wie in der App – aufgeteilt: über der 50er (= heute E2/E5) · unter
    der 50er, aber über der 200er · unter der 200er. Vergleich: beliebiger Tag (jeder 5.) derselben Gruppe und Lage.
    Ausstieg Kronleuchter-Exit 8 ATR (≤ 250 T, gekappt 20) und fest 70 T (gekappt 10).
    Gruppen: Truppe (Kraft · Gelände steigt · Rang ≥ 70) · Kraft · Rang ≥ 70 · alle Titel.
2 · Short: Bruch der 50er = erster Schluss unter der 50er (Vortag darüber) eines Anführers: Rang ≥ 70 am Vortag;
    Varianten: + Volumen über dem 50-Tage-Schnitt · + am 52-Wochen-Schlusshoch in den 60 Tagen davor (Lauf vorher).
    Vergleich: beliebiger Tag (jeder 5.) Short mit Rang ≥ 70 · beliebiger Tag Short aller Titel.
    Ausstiege: T5 (raus am Schluss von Tag 5, wie der gefallene Anführer) · T20 · gespiegelter Kronleuchter-Exit.
    Umfeld: alle · Gelände steigt · Gelände fällt (S&P unter der 200er, die tiefer steht als vor 20 Tagen).
vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 über der Vergleichszeile.
Aufruf: python3 einstieg30.py <teil 0–3> → ein30_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0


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


def s_fest(o, h, c, s, ein, st, N):
    w = h[s + 1:s + 1 + N]
    t_ = np.nonzero(w >= st)[0]
    if len(t_):
        return (ein - max(o[s + 1 + t_[0]], st)) / (st - ein)
    return (ein - c[s + N]) / (st - ein)


def s_kron(o, h, c, atr, s, ein, st0):
    n = len(c); W = min(MAX_T, n - 1 - s)
    lc = np.minimum.accumulate(c[s:s + W])
    stp = np.minimum(st0, np.minimum.accumulate(lc + KRON * atr[s:s + W]))
    ber = h[s + 1:s + 1 + W] >= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (ein - max(o[s + 1 + k], stp[k])) / (st0 - ein)
    return (ein - c[s + W]) / (st0 - ein)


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
    GEL = (sp > m200s) & (m200s > m200s.shift(20)); FAELLT = (sp < m200s) & (m200s < m200s.shift(20))
    lz, sz = [], []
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
            w = ek._werte(df)
            if w['n'] != n:
                continue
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
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); fa = FAELLT.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            m50 = w['m50']; m200 = pd.Series(c).rolling(200).mean().to_numpy()
            with np.errstate(invalid='ignore'):
                enge = (w['a_k'] < ek.ENGE_ANTEIL * w['a_l']) & ~w['uebern']
                abst = (w['h10'] - c) / w['a']
                rueck = (abst >= ek.RUECK_VON) & (abst <= ek.RUECK_BIS) & (w['v_leise'] < ek.LEISE_ANTEIL * w['v50']) & ~w['uebern']
                lage = np.where(c > m50, 0, np.where(c > m200, 1, 2))
                bruch = np.zeros(n, bool); bruch[1:] = (c[1:] < m50[1:]) & (c[:-1] >= m50[:-1])
                rg_vor = np.r_[np.nan, rg[:-1]]
                vol = v > w['v50']
                hoch52 = pd.Series(w['neu'].astype(float)).rolling(60, min_periods=1).max().shift(1).fillna(0).to_numpy() > 0
            zuf = (i_ % 5 == 0)
            for s in np.nonzero(gueltig & (enge | rueck | zuf))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                lz.append((tk, idx[s], bool(enge[s]), bool(rueck[s]), bool(zuf[s]), int(lage[s]), bool(kraft[s]),
                           bool(gel[s]), rg[s], r_fest(o, l, c, s, ein, st0, 70), r_kron(o, l, c, atr, s, ein, st0)))
            for s in np.nonzero(gueltig & ((bruch & (rg_vor >= 70)) | zuf))[0]:
                ein, st0 = c[s], c[s] + 3 * atr[s]
                sz.append((tk, idx[s], bool(bruch[s] and rg_vor[s] >= 70), bool(vol[s]), bool(hoch52[s]), bool(zuf[s]),
                           rg[s], bool(gel[s]), bool(fa[s]), s_fest(o, h, c, s, ein, st0, 5),
                           s_fest(o, h, c, s, ein, st0, 20), s_kron(o, h, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(lz, columns=['tk', 'tag', 'enge', 'rueck', 'zufall', 'lage', 'kraft', 'gel', 'rang', 'r70', 'rk']),
                  pd.DataFrame(sz, columns=['tk', 'tag', 'bruch', 'vol', 'lauf', 'zufall', 'rang', 'gel', 'faellt',
                                            'r5', 'r20', 'rk'])), f'{H}/ein30_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def vorn(d, b, sp_):
    je = d.groupby('abschn', observed=True)[sp_].mean(); jb = b.groupby('abschn', observed=True)[sp_].mean()
    return (' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
            int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein30_teil[0-3].pkl'))]
    L = pd.concat([t[0] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk', 'r70'])
    S = pd.concat([t[1] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk', 'r5', 'r20'])
    for D in (L, S):
        D['abschn'] = abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    L['k70'] = L.r70.clip(upper=10)
    S['k5'], S['k20'] = S.r5.clip(upper=10), S.r20.clip(upper=10)
    aus = ['Lockern? (einstieg30.py, 04.12.2026) – Kauf/Verkauf am Schluss, Stopp 3 ATR. vorn = Abschnitte 17-19 / 20-21 / '
           '22-23 / 24-26 (Kronleuchter-Exit) über der Vergleichszeile.']
    # 1 · Long
    LAGE = {0: 'über der 50er', 1: 'unter der 50er, über der 200er', 2: 'unter der 200er'}
    gruppen = [('Truppe', L.kraft & L.gel & (L.rang >= 70)), ('Kraft · Rang ≥ 70', L.kraft & (L.rang >= 70)),
               ('alle Titel', L.index == L.index)]
    zz = []
    for gn, gm in gruppen:
        for lg, ln in LAGE.items():
            b = L[gm & (L.lage == lg) & L.zufall]
            for art, sel in (('Enge (E2)', L.enge), ('leiser Rücksetzer (E5)', L.rueck), ('beliebiger Tag', L.zufall)):
                d = L[gm & (L.lage == lg) & sel]
                if len(d) < 20:
                    zz.append((gn, ln, art, len(d), np.nan, np.nan, '', np.nan)); continue
                vk, nk = vorn(d, b, 'kk')
                zz.append((gn, ln, art, len(d), round(d.k70.mean(), 2), round(d.kk.mean(), 2), vk,
                           nk if art != 'beliebiger Tag' else np.nan))
    aus.append('1 · Long: E2/E5-Bedingung über und unter der 50er (vorn = über dem beliebigen Tag derselben Gruppe und Lage)\n'
               + pd.DataFrame(zz, columns=['Gruppe', 'Lage', 'Einstieg', 'n', 'Ø R 70 T', 'Ø R Kron',
                                           'je Abschnitt Kron', 'vorn']).to_string(index=False))
    # 2 · Short
    zz = []
    for un, um in (('alle', S.index == S.index), ('Gelände steigt', S.gel), ('Gelände fällt', S.faellt)):
        b = S[um & S.zufall & (S.rang >= 70)]
        for art, sel in (('Bruch der 50er (Rang ≥ 70)', S.bruch), ('… + Volumen', S.bruch & S.vol),
                         ('… + Lauf (52W-Hoch in 60 T)', S.bruch & S.lauf), ('… + Volumen + Lauf', S.bruch & S.vol & S.lauf),
                         ('beliebiger Tag Rang ≥ 70', S.zufall & (S.rang >= 70)), ('beliebiger Tag alle', S.zufall)):
            d = S[um & sel]
            if len(d) < 20:
                zz.append((un, art, len(d), np.nan, np.nan, np.nan, '', np.nan, np.nan)); continue
            vk, nk = vorn(d, b, 'kk'); _, n5 = vorn(d, b, 'k5')
            zz.append((un, art, len(d), round(d.k5.mean(), 2), round(d.k20.mean(), 2), round(d.kk.mean(), 2), vk,
                       nk if not art.startswith('beliebiger') else np.nan, round((d.r5 > 0).mean() * 100)))
    aus.append('2 · Short nach dem Bruch der 50er (vorn = über dem beliebigen Tag Rang ≥ 70 im selben Umfeld)\n'
               + pd.DataFrame(zz, columns=['Umfeld', 'Einstieg', 'n', 'Ø R T5', 'Ø R T20', 'Ø R Kron',
                                           'je Abschnitt Kron', 'vorn Kron', 'Treffer T5 %']).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg30_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
