"""Luks Liste als Kompass (einstieg38.py, 05.12.2026, Micky: „mir geht es in erster linie um sein aktienscreening und die
beobachtung der liste … was long nicht mehr funktioniert und das bei überdurchschnittlich vielen titeln, wird geshortet“).
Martin Luk (Video Tradermacher 03.12.2026): Scanner der schnellsten Anführer (Schwankung, Dollar-Umsatz, sortiert nach
Monatsrendite); kippt die Liste – 90 von 100 sehen schlecht aus – oder scheitern die eigenen Longs in Serie, geht er short
(schwache Erholung in fallende Durchschnitte).
Ebene Tag, 10 Jahre, Revier der App (heutige Titel – Überlebende). Kauf/Short am Schluss, Stopp 3 ATR; Ø R fest 70 T
(gekappt 10) und Kronleuchter 8 ATR (≤ 250 T, gekappt 20; Short gespiegelt). vorn = Abschnitte 17-19/20-21/22-23/24-26.
Liste (je Tag, ohne Blick voraus): ADR 20 (Ø Hoch/Tief − 1) ≥ 5 %, Dollar-Umsatz 20 T ≥ 50 Mio $, die 100 mit der
höchsten Rendite über 22 Tage – gebildet vor 10 Handelstagen (die Anführer von gestern). Zustand heute: Anteil dieser
Liste mit Schluss unter dem EMA 20 („krank“), dazu unter dem EMA 9. Größe: Titel mit ADR/Umsatz-Filter und +20 % in
22 Tagen, gegen vor 20 Tagen (wächst/schrumpft). Feedback: Anteil der Truppe-Einstiege (E1–E5) der letzten 20 Handelstage,
die bis heute am Anfangsstopp ausgestoppt sind.
Long: Truppe (Kraft · Gelände steigt · Rang ≥ 70) E1–E5 und beliebiger Tag je Zustand. Short: schwache Erholung = EMA 20
und EMA 50 fallen, Hoch heute ≥ EMA 20, Schluss darunter; Short am Schluss – gegen den beliebigen Short-Tag.
Aufruf: python3 einstieg38.py liste ; <teil 0–3> ; auswerten"""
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
LISTE, VOR, ADR_MIN, UMSATZ_MIN, GROESSE_LAUF = 100, 10, 0.05, 50e6, 0.20


def r_fest(o, l, c, s, ein, st, N, kurz=False):
    if kurz:
        w = o[s + 1:s + 1 + N]; hh = HH[s + 1:s + 1 + N]
        t_ = np.nonzero(hh >= st)[0]
        if len(t_):
            return (ein - max(w[t_[0]], st)) / (st - ein), s + 1 + t_[0]
        return (ein - c[s + N]) / (st - ein), -1
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st), s + 1 + t_[0]
    return (c[s + N] - ein) / (ein - st), -1


def r_kron(o, l, c, atr, s, ein, st0, kurz=False):
    n = len(c); W = min(MAX_T, n - 1 - s)
    if kurz:
        lc = np.minimum.accumulate(c[s:s + W])
        stp = np.minimum(st0, np.minimum.accumulate(lc + KRON * atr[s:s + W]))
        ber = HH[s + 1:s + 1 + W] >= stp
        if ber.any():
            k = int(np.argmax(ber))
            return (ein - max(o[s + 1 + k], stp[k])) / (st0 - ein)
        return (ein - c[s + W]) / (st0 - ein)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


HH = None


def liste(adr_min=ADR_MIN, umsatz_min=UMSATZ_MIN, name='liste38'):
    """Zustand der Liste je Tag → liste38.pkl (DataFrame: krank20, krank9, groesse, wachs)."""
    C, V, spy = kr.matrizen()
    Hm, Lm = {}, {}
    for f in glob.glob(H + '/kurse/*.csv'):
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        d = d[d['Close'] > 0]
        Hm[os.path.basename(f)[:-4]] = d['High']; Lm[os.path.basename(f)[:-4]] = d['Low']
    Hm = pd.DataFrame(Hm).reindex(spy.index)[C.columns]; Lm = pd.DataFrame(Lm).reindex(spy.index)[C.columns]
    adr = (Hm / Lm - 1).rolling(20, min_periods=15).mean()
    umsatz = (C * V).rolling(20, min_periods=15).mean()
    r22 = C / C.shift(22) - 1
    ema20 = C.ewm(span=20, adjust=False).mean(); ema9 = C.ewm(span=9, adjust=False).mean()
    ok = (adr >= adr_min) & (umsatz >= umsatz_min) & r22.notna()
    unter20, unter9 = C < ema20, C < ema9
    idx = C.index; aus = []
    for i in range(len(idx)):
        j = i - VOR
        if j < 30:
            aus.append((np.nan, np.nan, np.nan, 0)); continue
        kand = r22.iloc[j][ok.iloc[j]].dropna()
        top = kand.nlargest(LISTE).index
        n_ = len(top)
        k20 = unter20.iloc[i][top].mean() if n_ >= 20 else np.nan
        k9 = unter9.iloc[i][top].mean() if n_ >= 20 else np.nan
        gr = int((ok.iloc[i] & (r22.iloc[i] >= GROESSE_LAUF)).sum())
        aus.append((k20, k9, gr, n_))
    L = pd.DataFrame(aus, index=idx, columns=['krank20', 'krank9', 'groesse', 'n_liste'])
    L['wachs'] = L.groesse - L.groesse.shift(20)
    L.to_pickle(f'{H}/{name}.pkl')
    print(L.describe().to_string())


def main(teil):
    global HH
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
            HH = h
            atr = vcp_zone.atr(df).to_numpy(float)
            cs = pd.Series(c)
            e20 = cs.ewm(span=20, adjust=False).mean().to_numpy(); e50 = cs.ewm(span=50, adjust=False).mean().to_numpy()
            fallen = (e20 < np.r_[np.full(5, np.nan), e20[:-5]]) & (e50 < np.r_[np.full(5, np.nan), e50[:-5]])
            schwach = fallen & (h >= e20) & (c < e20)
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
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona
            for s in np.nonzero(gueltig & (e_any | schwach | (i_ % 5 == 0)))[0]:
                ein = c[s]
                lang = bool(e_any[s] or i_[s] % 5 == 0)
                kurz = bool(schwach[s] or i_[s] % 5 == 0)
                r70l = rkl = r70k = rkk = np.nan; stopptag = pd.NaT
                if lang:
                    st0 = ein - 3 * atr[s]
                    r70l, sti = r_fest(o, l, c, s, ein, st0, 70)
                    rkl = r_kron(o, l, c, atr, s, ein, st0)
                    stopptag = idx[sti] if sti >= 0 else pd.NaT
                if kurz:
                    st0 = ein + 3 * atr[s]
                    r70k, _ = r_fest(o, l, c, s, ein, st0, 70, kurz=True)
                    rkk = r_kron(o, l, c, atr, s, ein, st0, kurz=True)
                zeilen.append((tk, idx[s], bool(i_[s] % 5 == 0), bool(e_any[s]), bool(schwach[s]),
                               bool(kraft[s]), bool(gel[s]), rg[s], r70l, rkl, stopptag, r70k, rkk))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'e', 'schwach', 'kraft', 'gel', 'rang',
                                               'r70', 'rk', 'stopptag', 'r70s', 'rks']), f'{H}/ein38_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten(name='liste38'):
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein38_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    L = pd.read_pickle(f'{H}/{name}.pkl')
    D['abschn'] = abschnitt(D.tag)
    D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)
    D['k70s'], D['kks'] = D.r70s.clip(upper=10), D.rks.clip(upper=20)
    D['truppe'] = D.kraft & D.gel & (D.rang >= 70)
    # Feedback: Truppe-Einstiege der letzten 20 Handelstage, am Anfangsstopp ausgestoppt bis heute
    tage = L.index; pos = pd.Series(np.arange(len(tage)), index=tage)
    T = D[D.truppe & D.e].copy()
    T['si'] = pos.reindex(T.tag).to_numpy()
    T['xi'] = pos.reindex(T.stopptag).to_numpy()
    fb = np.full(len(tage), np.nan)
    si, xi = T.si.to_numpy(), T.xi.to_numpy()
    for i in range(len(tage)):
        m = (si >= i - 20) & (si < i)
        if m.sum() >= 10:
            fb[i] = np.nanmean(np.where(np.isnan(xi[m]), 0, xi[m] <= i))
    L['feedback'] = fb
    for k in ('krank20', 'krank9', 'groesse', 'wachs', 'feedback'):
        D[k] = L[k].reindex(D.tag).to_numpy()
    D['k20'] = pd.cut(D.krank20, [-0.01, 0.3, 0.5, 0.7, 0.9, 1.01], labels=['< 30 %', '30–50 %', '50–70 %', '70–90 %', '≥ 90 %'])
    D['k9'] = pd.cut(D.krank9, [-0.01, 0.3, 0.5, 0.7, 0.9, 1.01], labels=['< 30 %', '30–50 %', '50–70 %', '70–90 %', '≥ 90 %'])
    D['fbk'] = pd.cut(D.feedback, [-0.01, 0.2, 0.4, 0.6, 1.01], labels=['< 20 %', '20–40 %', '40–60 %', '≥ 60 %'])
    D['wk'] = np.where(D.wachs > 0, 'wächst', np.where(D.wachs < 0, 'schrumpft', 'gleich'))

    def zeile(name, d, basis, sp='kk', sp70='k70'):
        d = d[d[sp].notna()]; basis = basis[basis[sp].notna()]
        if len(d) < 30:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True)[sp].mean()
        jb = basis.groupby('abschn', observed=True)[sp].mean()
        return (name, len(d), round(d[sp70].mean(), 2), round(d[sp].mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))

    def tab(titel, zz):
        return f'--- {titel} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                                 'Kronleuchter je Abschnitt', 'vorn (von 4)']).to_string(index=False)
    aus = [__doc__.split('\n')[0], '',
           'Zustand der Liste über 10 Jahre (Anteil der Tage):',
           pd.concat([L.krank20.describe(), L.krank9.describe(), L.groesse.describe(), L.feedback.describe()], axis=1).round(2).to_string(), '']
    TR = D[D.truppe]
    for sicht, d, basis_name in (('Long · Truppe E1–E5 (vorn = über allen Truppe-Einstiegen)', TR[TR.e], None),
                                 ('Long · Truppe beliebiger Tag', TR[TR.zufall], None),
                                 ('Long · alle Titel beliebiger Tag', D[D.zufall], None)):
        zz = [zeile('alle', d, d)]
        for spalte, titel in (('k20', 'krank (unter EMA 20)'), ('k9', 'krank (unter EMA 9)'), ('fbk', 'Feedback ausgestoppt'), ('wk', 'Größe 20 T')):
            for g, dd in d.groupby(spalte, observed=True):
                zz.append(zeile(f'{titel}: {g}', dd, d))
        aus.append(tab(sicht, zz))
    for sicht, d in (('Short · schwache Erholung, alle Titel (vorn = über dem beliebigen Short-Tag derselben Zeile)', D),
                     ('Short · schwache Erholung, Rang < 50', D[D.rang < 50])):
        zz = []
        for spalte, titel in (('k20', 'krank (unter EMA 20)'), ('k9', 'krank (unter EMA 9)'), ('fbk', 'Feedback ausgestoppt'), ('wk', 'Größe 20 T')):
            for g, dd in d.groupby(spalte, observed=True):
                basis = dd[dd.zufall]
                zz.append(zeile(f'{titel}: {g} · beliebiger Short-Tag', basis, basis, 'kks', 'k70s'))
                zz.append(zeile(f'{titel}: {g} · schwache Erholung', dd[dd.schwach], basis, 'kks', 'k70s'))
        zz.append(zeile('alle · beliebiger Short-Tag', d[d.zufall], d[d.zufall], 'kks', 'k70s'))
        zz.append(zeile('alle · schwache Erholung', d[d.schwach], d[d.zufall], 'kks', 'k70s'))
        aus.append(tab(sicht, zz))
    return '\n\n'.join(aus)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['auswerten']:
        t = [f'A · Luks Filter (ADR ≥ 5 %, Umsatz ≥ 50 Mio $) – 2017–19 kaum Titel (Liste meist unter 20)', auswerten('liste38'),
             f'B · weiter gefasst (ADR ≥ 4 %, Umsatz ≥ 10 Mio $) – volle Liste in allen Jahren', auswerten('liste38b')]
        open(H + '/einstieg38_ergebnis.txt', 'w').write('\n\n'.join(t) + '\n')
    elif a == ['liste']:
        liste(); liste(0.04, 10e6, 'liste38b')
    else:
        main(int(a[0]))
