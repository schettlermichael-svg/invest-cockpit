"""E7 Kreuzung und E1 nach allen drei Kreuzungen (einstieg45.py, 05.12.2026, Micky: „Ja, als E7 Kreuzung“ und „E1 auf
alle drei erweitern“) – die Zahlen für die App im alten Maß (Ø R fest 70 T, gekappt 10, Truppe der damaligen Messung:
Kraft · Gelände steigt · Rang ≥ 90, wie EINSTIEGE) und im heutigen Maß (Kronleuchter, Truppe Rang ≥ 70). E7 = Kauf am Tag
einer Kreuzung 50/200, 100/350 oder am Ende der Kreuzungswoche 10/40 (ein Tag zählt einmal); E1 neu = erster Rücksetzer
nach einer der drei; E1 alt = nur nach 100/350. Grundlage einstieg44.py:
Kreuzung, dann Rücksetzer? (einstieg44.py, 05.12.2026, Micky: „wurden die nochmals stärker nach einem rücksetzer. also
erst kreuzung, dann rücksetzer und dann einstieg? … fast alle setzten noch einmal zurück“ – „los“). einstieg10 maß das
nur für 100/350 im alten Maß; hier alle drei Kreuzungen im heutigen Maß, alle Titel und Truppe.
Je Kreuzung nach oben (50/200 Tag, 100/350 Tag, 10/40 Woche – Kauftag ist der letzte Handelstag der Kreuzungswoche):
 direkt = Kauf am Kreuzungstag · erster Rücksetzer = erster Tag in den 60 Handelstagen danach mit Schluss 1,5–3 ATR unter
 dem 10-Tage-Hoch und über der 50er, solange die kurze Linie noch über der langen steht (wie E1 der App) · Anteil der
 Kreuzungen, nach denen ein Rücksetzer kam · direkt geteilt in „Rücksetzer kam“ / „kam nicht“ (Rückschau, nicht handelbar).
Heutiges Maß: Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20); Vergleich beliebiger Tag derselben
Sicht; vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26. Sichten: alle Titel · Truppe (Kraft · Gelände steigt · Rang ≥ 70,
am Kauftag).
Aufruf: python3 einstieg44.py <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import vcp_zone
from einstieg40 import woche

FE = ('Führend', 'Erstarkend')
ZEICHEN_ALT = ['✚ 50/200 heute', '✖ 50/200 nach unten heute', '↗ 50/200 nähert sich (≤ 10 T)', '✚ 100/350 heute',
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
            m50 = cs.rolling(50).mean().to_numpy()
            h10 = df['High'].rolling(10).max().to_numpy()
            with np.errstate(invalid='ignore'):
                rueck = ((h10 - c) >= 1.5 * atr) & ((h10 - c) <= 3 * atr) & (c > m50)
            paare = []                                             # (Art, Kreuzungstag, Linie oben je Tag)
            for art, kurz, lang in (('50/200', 50, 200), ('100/350', 100, 350)):
                mk, ml = cs.rolling(kurz).mean(), cs.rolling(lang).mean()
                hoch, _, _ = kreuzungen(mk, ml, PAUSE, ANFLUG_T, ANFLUG_TEMPO)
                paare.append((art, np.nonzero(hoch)[0], (mk > ml).to_numpy()))
            w = woche(df); wc = w['Close']
            hw, _, _ = kreuzungen(wc.rolling(10).mean(), wc.rolling(40).mean(), 1, 4, 2)
            ii = idx.get_indexer(w.index[hw])
            ue_w = (wc.rolling(10).mean() > wc.rolling(40).mean())
            pos = w.index.searchsorted(idx, side='right') - 1
            ue_wt = np.zeros(n, bool); okp = pos >= 0
            ue_wt[okp] = ue_w.to_numpy()[pos[okp]]
            paare.append(('10/40 W', ii[ii >= 0], ue_wt))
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
            def kauf(s_, art, was, kam):
                if not gueltig[s_]:
                    return
                ein, st0 = c[s_], c[s_] - 3 * atr[s_]
                zeilen.append((tk, idx[s_], art, was, kam, bool(kraft[s_]), bool(gel[s_]), rg[s_],
                               e38.r_kron(o, l, c, atr, s_, ein, st0), e38.r_fest(o, l, c, s_, ein, st0, 70)[0]))
            for art, kr_, ue in paare:
                for j_, k in enumerate(kr_):
                    bis = min(k + 60, (kr_[j_ + 1] - 1) if j_ + 1 < len(kr_) else n - 1, n - 1)
                    r_ = next((i for i in range(k + 1, bis + 1) if ue[i] and rueck[i]), None)
                    kauf(k, art, 'direkt', r_ is not None)
                    if r_ is not None:
                        kauf(r_, art, 'erster Rücksetzer', True)
            for s_ in np.nonzero(gueltig & (i_ % 5 == 0))[0]:
                kauf(s_, '', 'beliebiger Tag', False)
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'art', 'was', 'kam', 'kraft', 'gel', 'rang', 'rk', 'r70']),
                 f'{H}/ein45_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein45_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20); D['k70'] = D.r70.clip(upper=10)
    aus = [__doc__.split('\n')[0], '']
    for sicht, maske, wert in (('alt: Kraft · Gelände steigt · Rang ≥ 90 · Ø R fest 70 T', D.kraft & D.gel & (D.rang >= 90), 'k70'),
                               ('heute: Truppe Rang ≥ 70 · Kronleuchter', D.kraft & D.gel & (D.rang >= 70), 'kk'),
                               ('heute: alle Titel · Kronleuchter', pd.Series(True, index=D.index), 'kk')):
        d = D[maske]
        basis = d[d.was == 'beliebiger Tag']; jb = basis.groupby('abschn', observed=True)[wert].mean()

        def zeile(nm, x):
            x = x.drop_duplicates(['tk', 'tag'])
            je = x.groupby('abschn', observed=True)[wert].mean()
            return (nm, len(x), round(x[wert].mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                    int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
        zz = [zeile('beliebiger Tag', basis), zeile('E7 Kreuzung (50/200, 100/350, 10/40 W)', d[d.was == 'direkt']),
              zeile('E1 neu (Rücksetzer nach einer der drei)', d[d.was == 'erster Rücksetzer']),
              zeile('E1 alt (Rücksetzer nach 100/350)', d[(d.was == 'erster Rücksetzer') & (d.art == '100/350')])]
        aus.append(f'--- {sicht} ---\n' + pd.DataFrame(zz, columns=['Kauf', 'n', 'Ø R', 'je Abschnitt', 'vorn (von 4)']).to_string(index=False))
    open(H + '/einstieg45_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
