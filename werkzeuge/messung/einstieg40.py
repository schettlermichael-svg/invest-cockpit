"""Die Woche im heutigen Maß (einstieg40.py, 05.12.2026, Micky: „okay. dann let´s go“ – Option 1: Woche messen, dann alle
Charts wie Entwurf 5). Was trägt auf Wochenkerzen? Gemessen wird wie immer am Tag (Kauf am Schluss, Stopp 3 ATR,
Kronleuchter 8 ATR ≤ 250 T gekappt 20, Ø R fest 70 T gekappt 10), die Woche ist der Zustand am Kauftag – die letzte
abgeschlossene Woche (Freitag ≤ Kauftag), ohne Blick voraus.
Teil 1 · Woche als Filter: Einstiege E1–E6 der Truppe (Kraft · Gelände steigt · Rang ≥ 70) und der beliebige Tag aller
  Titel je Wochenzustand: Schluss über/unter der 10er und der 40er (Wochen) · 10er bzw. 40er steigt (gegen vor 4 Wochen) ·
  Weinstein Stufe 2 (über der steigenden 40er, 10er über 40er) · Kreuzung 10/40 in den letzten 4 Wochen · im Wochen-Kanal
  (1,5–3 Wochen-ATR unter dem 10-Wochen-Hoch) · Enge der Woche (ATR 5 W unter 60 % der ATR 50 W) · mehr als 25 % unter
  dem 52-Wochen-Hoch (Wochenschluss).
Teil 2 · Einstiege auf Wochenkerzen: dieselben Regeln E1–E6 (einstieg.verlauf auf Wochenkerzen), Kauf am Freitagsschluss,
  dann täglich geführt – gegen den beliebigen Freitag.
Aufruf: python3 einstieg40.py <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
import einstieg38 as e38
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
ZUST = ['über 10er W', 'unter 10er W', 'über 40er W', 'unter 40er W', '10er W steigt', '40er W steigt', '40er W fällt',
        'Stufe 2 (Weinstein)', 'Kreuzung 10/40 (≤ 4 W)', 'im Wochen-Kanal', 'Enge der Woche', '> 25 % unter Hoch (W)']


def woche(df):
    w = df.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()
    letzt = df.index.to_series().resample('W-FRI').max().dropna()          # letzter Handelstag der Woche
    w.index = pd.DatetimeIndex(letzt.reindex(w.index).to_numpy())
    return w


def zustaende(w):
    c = w['Close']; h, l = w['High'], w['Low']
    m10, m40 = c.rolling(10).mean(), c.rolling(40).mean()
    pc = c.shift(1); tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    a14 = tr.rolling(14).mean(); a5, a50 = tr.rolling(5).mean(), tr.rolling(50).mean()
    h10 = h.rolling(10).max()
    ue = m10 > m40
    kreuz = ue & ~ue.shift(1, fill_value=False)
    Z = pd.DataFrame({
        'über 10er W': c > m10, 'unter 10er W': c < m10, 'über 40er W': c > m40, 'unter 40er W': c < m40,
        '10er W steigt': m10 > m10.shift(4), '40er W steigt': m40 > m40.shift(4), '40er W fällt': m40 < m40.shift(4),
        'Stufe 2 (Weinstein)': (c > m40) & (m40 > m40.shift(4)) & ue,
        'Kreuzung 10/40 (≤ 4 W)': kreuz.rolling(4, min_periods=1).max().astype(bool),
        'im Wochen-Kanal': ((h10 - c) >= 1.5 * a14) & ((h10 - c) <= 3 * a14),
        'Enge der Woche': a5 < 0.6 * a50,
        '> 25 % unter Hoch (W)': c < 0.75 * c.rolling(52, min_periods=26).max()}, index=w.index)
    gueltig = m40.notna() & a50.notna()
    return Z.where(gueltig, False).astype(bool), gueltig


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
    zeilen, wz = [], []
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
            e38.HH = h
            atr = vcp_zone.atr(df).to_numpy(float)
            vl = ek.verlauf(df)
            e_any = np.zeros(n, bool)
            for k in vl:
                e_any |= vl[k]
            w = woche(df)
            Z, gw = zustaende(w)
            # Zustand der letzten abgeschlossenen Woche am Kauftag (Woche endet am letzten Handelstag ≤ Kauftag)
            pos = w.index.searchsorted(idx, side='right') - 1
            Zt = np.zeros((n, len(ZUST)), bool); gt = np.zeros(n, bool)
            ok_p = pos >= 0
            Zt[ok_p] = Z.to_numpy()[pos[ok_p]]; gt[ok_p] = gw.to_numpy()[pos[ok_p]]
            # Einstiege auf Wochenkerzen (Kauf am letzten Handelstag der Woche)
            vw = ek.verlauf(w)
            ew = np.zeros(len(w), bool)
            for k in vw:
                ew |= vw[k]
            ew_tag = np.zeros(n, bool); fr_tag = np.zeros(n, bool)
            ii = idx.get_indexer(w.index)
            fr_tag[ii[ii >= 0]] = True
            ew_tag[ii[(ii >= 0) & ew]] = True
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
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona & gt
            for s in np.nonzero(gueltig & (e_any | ew_tag | fr_tag | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                r70, _ = e38.r_fest(o, l, c, s, ein, st0, 70)
                zeilen.append((tk, idx[s], bool(i_[s] % 5 == 0), bool(e_any[s]), bool(ew_tag[s]), bool(fr_tag[s]),
                               bool(kraft[s]), bool(gel[s]), rg[s], int(np.packbits(Zt[s], bitorder='little').view(np.uint16)[0]),
                               r70, e38.r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'e', 'ew', 'freitag', 'kraft', 'gel', 'rang', 'zu',
                                               'r70', 'rk']), f'{H}/ein40_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein40_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)
    D['truppe'] = D.kraft & D.gel & (D.rang >= 70)
    zu = D.zu.to_numpy(np.int64)

    def zeile(name, d, basis):
        if len(d) < 30:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean(); jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))

    def tab(t, zz):
        return f'--- {t} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                            'Kronleuchter je Abschnitt', 'vorn (von 4)']).to_string(index=False)
    aus = [__doc__.split('\n')[0], '']
    for sicht, d in (('Teil 1 · Truppe E1–E6 je Wochenzustand (vorn = über allen Truppe-Einstiegen)', D[D.truppe & D.e]),
                     ('Teil 1 · Truppe beliebiger Tag je Wochenzustand', D[D.truppe & D.zufall]),
                     ('Teil 1 · alle Titel beliebiger Tag je Wochenzustand', D[D.zufall])):
        z_ = zu[d.index]
        zz = [zeile('alle', d, d)]
        for b, nm in enumerate(ZUST):
            mit = ((z_ >> b) & 1) == 1
            zz.append(zeile(f'{nm} · mit', d[mit], d))
            zz.append(zeile(f'{nm} · ohne', d[~mit], d))
        aus.append(tab(sicht, zz))
    for sicht, d in (('Teil 2 · Einstiege auf Wochenkerzen, alle Titel (vorn = über dem beliebigen Freitag)', D[D.freitag]),
                     ('Teil 2 · Einstiege auf Wochenkerzen, Truppe', D[D.freitag & D.truppe])):
        aus.append(tab(sicht, [zeile('beliebiger Freitag', d, d), zeile('E1–E6 auf Wochenkerzen', d[d.ew], d),
                               zeile('E1–E6 auf Tageskerzen (zum Vergleich, gleiche Sicht)', D[D.e & (D.truppe if 'Truppe' in sicht else True)], d)]))
    open(H + '/einstieg40_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
