"""Kreuzungen nach oben, nach unten und im Anflug (einstieg42.py, 05.12.2026, Micky: „wollen wir auch anzeigen, wenn die
kreuzung sich nähert … die Kreuzung nach unten … und die Kreuzung 100/350 … ich möchte immer, dass dies im chart und in
der liste der truppen angezeigt wird, weil es ein starkes signal ist“).

Heutiges Maß: Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20); Vergleich beliebiger Tag derselben
Sicht (jeder 5. Tag); vorn/hinten = Abschnitte 17-19 / 20-21 / 22-23 / 24-26.
Zeichen (Tag, außer W = letzte abgeschlossene Woche):
 ✚ 50/200 heute (die 50er schließt über der 200er, die 10 Tage davor nicht – wie die App) · ✖ 50/200 nach unten heute
 (gespiegelt) · ↗ 50/200 nähert sich (50er unter der 200er, die Linien laufen zusammen, bei gleichem Tempo der letzten
 5 Tage kreuzen sie in ≤ 10 Tagen) · ✚ 100/350 heute · ✚ 100/350 in den letzten 60 Tagen (Fenster von E1) ·
 ✖ 100/350 nach unten heute · ↗ 100/350 nähert sich (≤ 10 Tage) · ✚ 10/40 W (≤ 4 Wochen, zum Vergleich mit einstieg40)
 · ✖ 10/40 W nach unten (≤ 4 Wochen) · ↗ 10/40 W nähert sich (bei gleichem Tempo der letzten 2 Wochen ≤ 4 Wochen).
Sichten: alle Titel · Truppe (Kraft · Gelände steigt · Rang ≥ 70).
Aufruf: python3 einstieg42.py <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import vcp_zone
from einstieg40 import woche

FE = ('Führend', 'Erstarkend')
ZEICHEN = ['✚ 50/200 heute', '✖ 50/200 nach unten heute', '↗ 50/200 nähert sich (≤ 10 T)', '✚ 100/350 heute',
           '✚ 100/350 in ≤ 60 T', '✖ 100/350 nach unten heute', '↗ 100/350 nähert sich (≤ 10 T)', '✚ 10/40 W (≤ 4 W)',
           '✖ 10/40 W nach unten (≤ 4 W)', '↗ 10/40 W nähert sich (≤ 4 W)']
PAUSE, ANFLUG_T, ANFLUG_TEMPO, E1_FENSTER = 10, 10, 5, 60


def kreuzungen(kurz, lang, pause, anflug, tempo):
    """→ (hoch, runter, naht) als bool-Arrays: hoch = kurz über lang, die pause Kerzen davor nicht; runter gespiegelt;
    naht = kurz unter lang, Abstand schrumpft, bei gleichem Tempo der letzten tempo Kerzen Kreuzung in ≤ anflug Kerzen."""
    ue = (kurz > lang).to_numpy()
    gueltig = (kurz.notna() & lang.notna()).to_numpy()
    vor_ue = pd.Series(ue & gueltig).shift(1).rolling(pause, min_periods=pause).max().to_numpy()
    vor_un = pd.Series(~ue & gueltig).shift(1).rolling(pause, min_periods=pause).max().to_numpy()
    hoch = ue & gueltig & (vor_ue == 0)
    runter = ~ue & gueltig & (vor_un == 0)
    abst = (lang - kurz).to_numpy()
    zu = (abst - (lang - kurz).shift(tempo).to_numpy()) / tempo           # Änderung des Abstands je Kerze (< 0: zusammen)
    with np.errstate(invalid='ignore', divide='ignore'):
        naht = gueltig & ~ue & (zu < 0) & (abst / -zu <= anflug)
    return hoch, runter, np.nan_to_num(naht).astype(bool)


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
            e38.HH = h
            atr = vcp_zone.atr(df).to_numpy(float)
            cs = df['Close']
            h52, r52, n52 = kreuzungen(cs.rolling(50).mean(), cs.rolling(200).mean(), PAUSE, ANFLUG_T, ANFLUG_TEMPO)
            h13, r13, n13 = kreuzungen(cs.rolling(100).mean(), cs.rolling(350).mean(), PAUSE, ANFLUG_T, ANFLUG_TEMPO)
            h13_60 = pd.Series(h13).rolling(E1_FENSTER, min_periods=1).max().to_numpy().astype(bool)
            w = woche(df); wc = w['Close']
            hw, rw_, nw = kreuzungen(wc.rolling(10).mean(), wc.rolling(40).mean(), 1, 4, 2)
            hw4 = pd.Series(hw).rolling(4, min_periods=1).max().to_numpy().astype(bool)
            rw4 = pd.Series(rw_).rolling(4, min_periods=1).max().to_numpy().astype(bool)
            pos = w.index.searchsorted(idx, side='right') - 1
            ZW = np.zeros((n, 3), bool); okp = pos >= 0
            ZW[okp] = np.vstack([hw4, rw4, nw]).T[pos[okp]]
            Z = np.vstack([h52, r52, n52, h13, h13_60, r13, n13, ZW[:, 0], ZW[:, 1], ZW[:, 2]]).T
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
            for s in np.nonzero(gueltig & (Z.any(axis=1) | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                zeilen.append((tk, idx[s], bool(i_[s] % 5 == 0), bool(kraft[s]), bool(gel[s]), rg[s],
                               int(np.packbits(Z[s], bitorder='little').view(np.uint16)[0]),
                               e38.r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'kraft', 'gel', 'rang', 'zu', 'rk']),
                 f'{H}/ein42_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein42_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    D['truppe'] = D.kraft & D.gel & (D.rang >= 70)
    zu = D.zu.to_numpy(np.int64)
    aus = [__doc__.split('\n')[0], '']
    for sicht, maske in (('alle Titel', np.ones(len(D), bool)), ('Truppe (Kraft · Gelände steigt · Rang ≥ 70)', D.truppe.to_numpy())):
        basis = D[maske & D.zufall.to_numpy()]
        jb = basis.groupby('abschn', observed=True).kk.mean()
        zz = [('beliebiger Tag', len(basis), round(basis.kk.mean(), 2), ' / '.join(f'{v:+.2f}' for v in jb.values), '', '', '')]
        for b, nm in enumerate(ZEICHEN):
            x = D[maske & (((zu >> b) & 1) == 1)]
            if len(x) < 100:
                zz.append((nm, len(x), np.nan, '', '', '', ''))
                continue
            je = x.groupby('abschn', observed=True).kk.mean()
            vorn = int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))
            d_ = round(x.kk.mean() - basis.kk.mean(), 2)
            urteil = ('trägt' if vorn == 4 or (vorn == 3 and d_ >= 0.10) else
                      'Warnung trägt' if vorn == 0 or (vorn == 1 and d_ <= -0.10) else
                      'Karte' if vorn == 3 else 'ohne Vorteil')
            zz.append((nm, len(x), round(x.kk.mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                       vorn, f'{d_:+.2f}', urteil))
        aus.append(f'--- {sicht} ---\n' + pd.DataFrame(zz, columns=['Zeichen', 'n', 'Ø R Kronleuchter', 'je Abschnitt',
                                                                     'vorn (von 4)', 'Abstand', 'Urteil']).to_string(index=False))
    open(H + '/einstieg42_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
