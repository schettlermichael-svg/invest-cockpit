"""Rückeroberung der 50er im heutigen Maß (einstieg37.py, 05.12.2026). einstieg18 maß sie nur mit festem Ausstieg (20/70 T).
Ereignis A: Schluss heute über der 50er, gestern darunter (jede Rückkehr). Ereignis B: wie einstieg18 – der erste Schluss
wieder über der 50er nach einem Einbruch (erster Schluss unter der 50er nach mindestens 20 Schlüssen darüber), bis 90 Tage
danach. Rest wie einstieg36 (Kopie):
einstieg9 maß „RSI 2 < 10 + Rang ≥ 90“ nur mit festem Ausstieg nach 70 Tagen und nur ab Rang 90; einstieg24 zeigte, dass
der feste Ausstieg die großen Läufe abschneidet und die volle Stufe ab Rang 70 gilt. Hier beide Zeichen nach dem
heutigen Maß: Ebene Tag, 10 Jahre, Kauf am Schluss, Stopp 3 ATR; Ø R fest 70 Tage (gekappt 10) und Kronleuchter 8 ATR
(≤ 250 T, gekappt 20). vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kronleuchter) über dem beliebigen Tag desselben
Rangbands.
RSI 2 < 10 über der 200er (wie einstieg9: Wilder-Glättung alpha 0,5). ⚡ RS-Tempo: Steigung der RS-Linie in 20 Tagen
unter den besten 10 % des Reviers (wie die App).
Sichten: Kraft · Gelände steigt (Truppe) und alle Titel; Rang 70–79 / 80–89 / ≥ 90 / ≥ 70.
Aufruf: python3 einstieg36.py <teil 0–3> → ein37_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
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
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            atr = vcp_zone.atr(df).to_numpy(float)
            cs = pd.Series(c); s200 = cs.rolling(200).mean().to_numpy()
            d_ = cs.diff(); up = d_.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
            dn = (-d_.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
            rsi2 = (100 - 100 / (1 + up / dn.replace(0, np.nan))).to_numpy()
            s50 = cs.rolling(50).mean().to_numpy()
            with np.errstate(invalid='ignore'):
                ueb = c > s50
            jede = ueb & np.r_[False, ~ueb[:-1]] & ~np.isnan(s50)
            erst = np.zeros(n, bool); lauf = 0; offen = -1
            for i in range(50, n):
                if ueb[i]:
                    if offen >= 0 and i - offen <= 90:
                        erst[i] = True
                    offen = -1; lauf += 1
                else:
                    if lauf >= 20:
                        offen = i
                    lauf = 0
            rsi = erst
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            te = tempo[tk].reindex(idx).fillna(False).to_numpy(bool)
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            for s in np.nonzero(gueltig & (rsi | jede | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                zeilen.append((tk, idx[s], bool(i_[s] % 5 == 0), bool(rsi[s]), bool(jede[s]), bool(kraft[s]), bool(gel[s]),
                               rg[s], r_fest(o, l, c, s, ein, st0, 70), r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'rsi', 'tempo', 'kraft', 'gel', 'rang', 'r70', 'rk']),
                 f'{H}/ein37_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein37_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = abschnitt(D.tag); D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)

    def zeile(name, d, basis):
        if len(d) < 20:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean()
        jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))

    def tab(titel, zz):
        return f'--- {titel} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                                 'Kronleuchter je Abschnitt', 'vorn (von 4)']).to_string(index=False)
    BAND = (('alle Ränge', lambda d: d.rang.notna() | d.rang.isna()), ('Rang ≥ 70', lambda d: d.rang >= 70),
            ('Rang 70–79', lambda d: (d.rang >= 70) & (d.rang < 80)), ('Rang 80–89', lambda d: (d.rang >= 80) & (d.rang < 90)),
            ('Rang ≥ 90', lambda d: d.rang >= 90), ('Rang < 70', lambda d: d.rang < 70))
    aus = [__doc__.split('\n')[0], '']
    for sicht, S in (('Kraft · Gelände steigt', D[D.kraft & D.gel]), ('alle Titel', D)):
        zz = []
        for bn, f in BAND:
            d = S[f(S)]; basis = d[d.zufall]
            zz += [zeile(f'{bn} · beliebiger Tag', basis, basis), zeile(f'{bn} · Rückeroberung nach Einbruch (B)', d[d.rsi], basis),
                   zeile(f'{bn} · jede Rückkehr über die 50er (A)', d[d.tempo], basis)]
        aus.append(tab(sicht, zz))
    open(H + '/einstieg37_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
