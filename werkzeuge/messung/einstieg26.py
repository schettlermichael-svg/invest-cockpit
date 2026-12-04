"""Schluss des Tages und des Freitags (04.12.2026, Micky: „was der Vortagesschluss auf den nächsten Tag für einen
Einfluss hat … und der Schluss am Freitag – ein positiver Schluss am Freitag gilt als starkes Signal, weil Anleger mit
dem Titel ins Wochenende gehen“). Ebene Tag, 10 Jahre, alle Titel des Reviers, ohne Corona (15.02.–31.05.2020).
Schlusslage = (Schluss − Tief) ÷ (Hoch − Tief): stark ≥ 0,8 (oberes Fünftel), schwach ≤ 0,2, sonst Mitte.
Richtung = Schluss über / unter dem Vortag. Woche = Freitagsschluss gegen den Schluss 5 Handelstage davor.
Wirkung in ATR 14 (vom Schluss des Tages): Lücke = Eröffnung am nächsten Tag · T+1 · T+5 · T+20 (Schluss), dazu
Anteil positiv. Zum Vergleich je Zeile alle Tage. vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 über allen Tagen.
E · Einstiege E1–E6 in der Truppe (Kraft · Gelände steigt · Rang ≥ 70) nach Schlusslage am Signaltag, Kronleuchter.
Aufruf: python3 einstieg26.py <teil 0–3> → ein26_teil<n>.pkl ; … auswerten"""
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
    teile, ez = [], []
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
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            g = (i_ >= 260) & (i_ + 21 < n) & (atr > 0) & (h > l) & ~corona
            s = np.nonzero(g)[0]
            with np.errstate(invalid='ignore', divide='ignore'):
                clv = (c - l) / (h - l)
                pc = np.r_[np.nan, c[:-1]]
                c5 = np.r_[np.full(5, np.nan), c[:-5]]
            a = atr[s]
            teile.append(pd.DataFrame({
                'tk': tk, 'tag': idx[s], 'wt': idx[s].dayofweek.astype(np.int8), 'clv': clv[s].astype(np.float32),
                'auf': (c[s] > pc[s]), 'tag_atr': ((c[s] - pc[s]) / a).astype(np.float32),
                'woche': (c[s] / c5[s] - 1).astype(np.float32),
                'luecke': ((o[s + 1] - c[s]) / a).astype(np.float32), 't1': ((c[s + 1] - c[s]) / a).astype(np.float32),
                't5': ((c[s + 5] - c[s]) / a).astype(np.float32), 't20': ((c[s + 20] - c[s]) / a).astype(np.float32)}))
            # E · Einstiege in der Truppe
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
            tr = kraft & gel & (rg >= 70)
            for k in np.nonzero(e_any & tr & (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona & (h > l))[0]:
                ez.append((tk, idx[k], float(clv[k]), bool(c[k] > pc[k]), int(idx[k].dayofweek),
                           r_kron(o, l, c, atr, k, c[k], c[k] - 3 * atr[k])))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.concat(teile, ignore_index=True),
                  pd.DataFrame(ez, columns=['tk', 'tag', 'clv', 'auf', 'wt', 'rk'])), f'{H}/ein26_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def lage(x):
    return np.where(x >= 0.8, 'stark', np.where(x <= 0.2, 'schwach', 'Mitte'))


def auswerten():
    tt = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein26_teil[0-3].pkl'))]
    D = pd.concat([a for a, _ in tt], ignore_index=True); E = pd.concat([b for _, b in tt], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['clv', 't20'])
    for k in ('luecke', 't1', 't5', 't20'):
        D[k] = D[k].clip(-10, 10)
    D['abschn'] = abschnitt(D.tag); D['lage'] = lage(D.clv)
    basis = D.groupby('abschn', observed=True).t1.mean()

    def zeile(name, d):
        je = d.groupby('abschn', observed=True).t1.mean()
        return (name, len(d), round(d.luecke.mean(), 3), round(d.t1.mean(), 3), round((d.t1 > 0).mean() * 100, 1),
                round(d.t5.mean(), 3), round(d.t20.mean(), 3),
                ' / '.join(f'{je.get(a, np.nan):+.3f}' for a in basis.index),
                int(sum(je.get(a, np.nan) > basis.get(a, np.nan) for a in basis.index)))
    sp = ['Gruppe', 'n', 'Lücke ATR', 'T+1 ATR', 'T+1 positiv %', 'T+5 ATR', 'T+20 ATR', 'T+1 je Abschnitt', 'vorn T+1']
    aus = ['Schluss des Tages und des Freitags (einstieg26.py, 04.12.2026). Wirkung in ATR vom Schluss; vorn = über allen '
           'Tagen in den Abschnitten 17-19 / 20-21 / 22-23 / 24-26 (T+1).']
    zz = [zeile('alle Tage', D)]
    for lg in ('stark', 'Mitte', 'schwach'):
        zz.append(zeile(f'Schluss {lg}', D[D.lage == lg]))
    zz += [zeile('Schluss über Vortag', D[D.auf]), zeile('Schluss unter Vortag', D[~D.auf])]
    for lg in ('stark', 'schwach'):
        for au, nm in ((True, 'und über Vortag'), (False, 'und unter Vortag')):
            zz.append(zeile(f'Schluss {lg} {nm}', D[(D.lage == lg) & (D.auf == au)]))
    zz += [zeile('Tag ≥ +2 ATR, Schluss stark', D[(D.tag_atr >= 2) & (D.lage == 'stark')]),
           zeile('Tag ≥ +2 ATR, Schluss schwach/Mitte', D[(D.tag_atr >= 2) & (D.lage != 'stark')]),
           zeile('Tag ≤ −2 ATR, Schluss stark', D[(D.tag_atr <= -2) & (D.lage == 'stark')]),
           zeile('Tag ≤ −2 ATR, Schluss schwach', D[(D.tag_atr <= -2) & (D.lage == 'schwach')])]
    aus.append('A · Der Schluss des Tages und der nächste Tag\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
    F = D[D.wt == 4]; MD = D[D.wt < 4]
    q = F.groupby('tag').woche.transform(lambda x: x.rank(pct=True))
    zz = [zeile('Mo–Do alle', MD), zeile('Freitag alle', F)]
    for lg in ('stark', 'schwach'):
        zz += [zeile(f'Mo–Do Schluss {lg}', MD[MD.lage == lg]), zeile(f'Freitag Schluss {lg}', F[F.lage == lg])]
    zz += [zeile('Freitag über Vortag', F[F.auf]), zeile('Freitag unter Vortag', F[~F.auf])]
    gut = q >= 0.8
    zz += [zeile('gute Woche (beste 20 %), Freitag stark', F[gut & (F.lage == 'stark')]),
           zeile('gute Woche, Freitag Mitte', F[gut & (F.lage == 'Mitte')]),
           zeile('gute Woche, Freitag schwach (Gewinnmitnahme)', F[gut & (F.lage == 'schwach')]),
           zeile('gute Woche, Freitag über Vortag', F[gut & F.auf]),
           zeile('gute Woche, Freitag unter Vortag', F[gut & ~F.auf]),
           zeile('schwache Woche (schlechteste 20 %), Freitag stark', F[(q <= 0.2) & (F.lage == 'stark')]),
           zeile('schwache Woche, Freitag schwach', F[(q <= 0.2) & (F.lage == 'schwach')])]
    aus.append('B · Der Freitag (Lücke = Montag früh, T+1 = Montag, T+5 = nächste Woche)\n'
               + pd.DataFrame(zz, columns=sp).to_string(index=False))
    E = E.replace([np.inf, -np.inf], np.nan).dropna()
    E['abschn'] = abschnitt(E.tag); E['lage'] = lage(E.clv); E['kk'] = E.rk.clip(upper=20)
    bE = E.groupby('abschn', observed=True).kk.mean()

    def ze(name, d):
        je = d.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.kk.mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in bE.index),
                int(sum(je.get(a, np.nan) > bE.get(a, np.nan) for a in bE.index)))
    zz = [ze('alle E1–E6 (Truppe)', E)] + [ze(f'Signaltag Schluss {lg}', E[E.lage == lg]) for lg in ('stark', 'Mitte', 'schwach')]
    zz += [ze('Signaltag über Vortag', E[E.auf]), ze('Signaltag unter Vortag', E[~E.auf]),
           ze('Signal am Freitag', E[E.wt == 4]), ze('Signal am Freitag, Schluss stark', E[(E.wt == 4) & (E.lage == 'stark')])]
    aus.append('E · Einstiege E1–E6 in der Truppe nach dem Schluss des Signaltags (Kronleuchter, Ø R gekappt 20)\n'
               + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R Kron', 'je Abschnitt', 'vorn']).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg26_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
