"""Gelände gegen Anführer – wer hat das Sagen? (einstieg47.py, 06.12.2026, Micky: „das müssen wir noch messen. wir haben
ja auch mittlerweile unsere eigene liste … wem wollen wir jetzt die aussagekraft verleihen?“ – Gelände steigt nicht,
Anführer gesund). Einstiege E1–E7 (Regeln der App von heute, kern/einstieg.py im Speicher) in der Kraft (Garde/Angriff)
mit Rang ≥ 70 – OHNE die Bedingung Gelände –, geteilt nach Gelände (S&P 500 über steigender 200er · unter der 200er,
die aber steigt · 200er fällt) mal Anführer-Ampel (Anteil der Luk-Liste unter dem EMA 20: 🟢 < 30 % · 🟡 30–50 % ·
🔴 > 50 %, liste38.pkl aus einstieg38). Kronleuchter wie immer; Vergleich beliebiger Tag derselben Gruppe.
Grundlage einstieg44.py:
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
KERN = '/home/claude/invest-cockpit/kern'; sys.path.insert(0, KERN)
import einstieg as ek_app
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
    G3 = pd.Series(np.where(GEL, 0, np.where(m200s > m200s.shift(20), 1, 2)), index=sp.index).where(m200s.notna())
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
            gel3 = G3.reindex(idx).fillna(-1).to_numpy()
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona
            def kauf(s_, art, was, kam):
                if not gueltig[s_]:
                    return
                ein, st0 = c[s_], c[s_] - 3 * atr[s_]
                zeilen.append((tk, idx[s_], art, was, kam, bool(kraft[s_]), int(gel3[s_]), rg[s_],
                               e38.r_kron(o, l, c, atr, s_, ein, st0)))
            vl = ek_app.verlauf(df)
            e_any = np.zeros(n, bool)
            for k_ in vl:
                e_any |= vl[k_][:n] if len(vl[k_]) == n else np.zeros(n, bool)
            for s_ in np.nonzero(gueltig & e_any)[0]:
                kauf(s_, '', 'Einstieg', False)
            for s_ in np.nonzero(gueltig & (i_ % 5 == 0))[0]:
                kauf(s_, '', 'beliebiger Tag', False)
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'art', 'was', 'kam', 'kraft', 'gel', 'rang', 'rk']),
                 f'{H}/ein47_teil{teil}.pkl')


GELAENDE = {0: 'Gelände steigt (über steigender 200er)', 1: 'unter der 200er, die aber steigt', 2: '200er fällt'}


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein47_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    L = pd.read_pickle(H + '/liste38.pkl')
    D['krank'] = L.krank20.reindex(D.tag).to_numpy()
    D['anf'] = pd.cut(D.krank, [-0.01, 0.3, 0.5, 1.01], labels=['🟢 < 30 %', '🟡 30–50 %', '🔴 > 50 %'])
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    K = D[D.kraft & (D.rang >= 70)]
    basis = K[K.was == 'beliebiger Tag']; jb = basis.groupby('abschn', observed=True).kk.mean()
    E = K[K.was == 'Einstieg']

    def zeile(nm, x):
        if len(x) < 50:
            return (nm, len(x), np.nan, '', '')
        je = x.groupby('abschn', observed=True).kk.mean()
        return (nm, len(x), round(x.kk.mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
    zz = [zeile('beliebiger Tag (Kraft, Rang ≥ 70, jedes Gelände)', basis), zeile('alle Einstiege E1–E7', E)]
    for g, gn in GELAENDE.items():
        zz.append(zeile(gn, E[E.gel == g]))
    for a_ in E.anf.cat.categories:
        zz.append(zeile(f'Anführer {a_}', E[E.anf == a_]))
    for g, gn in GELAENDE.items():
        for a_ in E.anf.cat.categories:
            zz.append(zeile(f'{gn} · Anführer {a_}', E[(E.gel == g) & (E.anf == a_)]))
    aus = [__doc__.split('\n')[0], '', '--- Einstiege E1–E7 in der Kraft mit Rang ≥ 70 (vorn = über dem beliebigen Tag) ---\n'
           + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R Kronleuchter', 'je Abschnitt', 'vorn (von 4)']).to_string(index=False)]
    open(H + '/einstieg47_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
