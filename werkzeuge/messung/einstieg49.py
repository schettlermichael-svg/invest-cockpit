"""Verstärken sich Kreuzungen? (einstieg49.py, 06.12.2026, Micky: „macht es eigentlich bei einem Titel einen unterschied
ob die kreuzung zuerst auf wochenebene stattfindet und danach auf tagesebene? ist das ein verstärker?“ – gewählt:
„Schnell, dann langsam“ und „Reihenfolge Woche/Tag“). Kauf am Kreuzungstag (E7), heutiges Maß (Kauf am Schluss, Stopp
3 ATR, Kronleuchter 8 ATR, gekappt 20), Truppe (Kraft · Gelände steigt · Rang ≥ 70) und alle Titel; Basis beliebiger Tag
derselben Sicht; vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26. Nur was am Kauftag schon bekannt ist (kein Blick voraus):
 A · 100/350 (langsam) – vorher in ≤ 120 Handelstagen schon 50/200 oder 10/40 W nach oben gekreuzt (schnell, dann langsam)
     gegen 100/350 ohne vorherige schnelle Kreuzung.
 B · 50/200 Tag – die 10/40 W hat in ≤ 20 Handelstagen davor schon gekreuzt (Woche zuerst) gegen noch nicht (Tag zuerst);
     dazu 10/40 W (Kauf am Ende der Kreuzungswoche) mit 50/200 in ≤ 20 Handelstagen davor (Tag zuerst) gegen ohne.
Grundlage einstieg45.py (Kreuzungen wie die App: Pause 10, Woche nur abgeschlossene Wochen).
Aufruf: python3 einstieg49.py <teil 0–3> ; python3 einstieg49.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = '/home/claude/invest-cockpit/kern'; sys.path.append(KERN)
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
            kz = {art: kr_ for art, kr_, _ in paare}
            def vorher(art, k, tage):                     # gab es diese Kreuzung in den tage Handelstagen vor k (≤ k)?
                x = kz[art]
                return bool(np.any((x <= k) & (x >= k - tage)))
            for k in kz['100/350']:
                schnell = vorher('50/200', k, 120) or vorher('10/40 W', k, 120)
                kauf(k, '100/350', 'schnell, dann langsam' if schnell else 'langsam allein', schnell)
            for k in kz['50/200']:
                kauf(k, '50/200', 'Woche zuerst' if vorher('10/40 W', k, 20) else 'Tag zuerst (Woche noch nicht)', False)
            for k in kz['10/40 W']:
                kauf(k, '10/40 W', 'Tag war zuerst' if vorher('50/200', k, 20) else 'Woche ohne Tag davor', False)
            for s_ in np.nonzero(gueltig & (i_ % 5 == 0))[0]:
                kauf(s_, '', 'beliebiger Tag', False)
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'art', 'was', 'kam', 'kraft', 'gel', 'rang', 'rk', 'r70']),
                 f'{H}/ein49_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein49_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    aus = [__doc__.split('\n')[0], '']
    for sicht, maske in (('Truppe (Kraft · Gelände steigt · Rang ≥ 70) · Kronleuchter', D.kraft & D.gel & (D.rang >= 70)),
                         ('alle Titel · Kronleuchter', pd.Series(True, index=D.index))):
        d = D[maske]
        basis = d[d.was == 'beliebiger Tag']; jb = basis.groupby('abschn', observed=True)['kk'].mean()

        def zeile(nm, x):
            x = x.drop_duplicates(['tk', 'tag'])
            je = x.groupby('abschn', observed=True)['kk'].mean()
            return (nm, len(x), round(x['kk'].mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                    int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
        zz = [zeile('beliebiger Tag', basis)]
        for art, was in (('100/350', 'schnell, dann langsam'), ('100/350', 'langsam allein'),
                         ('50/200', 'Woche zuerst'), ('50/200', 'Tag zuerst (Woche noch nicht)'),
                         ('10/40 W', 'Tag war zuerst'), ('10/40 W', 'Woche ohne Tag davor')):
            zz.append(zeile(f'{art}: {was}', d[(d.art == art) & (d.was == was)]))
        for art in ('100/350', '50/200', '10/40 W'):
            zz.append(zeile(f'{art}: alle', d[d.art == art]))
        aus.append(f'--- {sicht} ---\n' + pd.DataFrame(zz, columns=['Kauf am Kreuzungstag', 'n', 'Ø R', 'je Abschnitt',
                                                                       'vorn (von 4)']).to_string(index=False))
    open(H + '/einstieg49_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')
    print('\n\n'.join(aus))


if __name__ == '__main__':
    if sys.argv[1] == 'auswerten':
        auswerten()
    else:
        main(int(sys.argv[1]))
