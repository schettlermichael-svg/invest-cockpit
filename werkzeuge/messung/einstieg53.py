"""Kreditmarkt und Index-Frühindikatoren über 20 Jahre (einstieg53.py, 08.12.2026, Micky: „Kreditmarkt ab jetzt sammeln“ +
„alles Messbare messen“). Die App lädt HYG, IEF, VIX und S&P 500 (^GSPC) seit 2006 für die Seite Lage (daten/markt,
Kopie vom Mac bis 03.11.2026); dazu die Breite der App (Anteil von 515 großen US-Werten über ihrem GD200).
Index-Ebene, 20 Jahre – mehr Wenden als die 10 Jahre der Titel: Gelände = S&P 500 über seiner 200er, die höher steht als
vor 20 Tagen (wie die App). Ergebnis je Tag: S&P 500 nach 60 Handelstagen (%). Vorlauf = Kandidat an, Gelände steigt
noch nicht. Je Phase ohne Gelände (≥ 20 Tage): Ø +60 T an den Vorlauf-Tagen – trennt der Kandidat die Korrektur vom
Bärenmarkt (2008, 2022)? Dazu der Vorsprung vor dem Einschalten des Geländes.
Kandidaten: Kredit HYG/IEF über steigender 50er · HYG/IEF am 50-Tage-Hoch · VIX unter 20 nach > 30 in 60 Tagen ·
VIX unter seiner 50er und unter 25 · XLY/XLP über steigender 50er · Breite ≥ 50 % und steigend (20 T) · MACD des S&P dreht
unter null · Paare mit dem Kredit. Danach dieselben Kandidaten an den Einstiegen der Titel (10 Jahre, wie einstieg52).
Aufruf: python3 einstieg53.py"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
M = H + '/markt'


def lese(n, sp='Close'):
    return pd.read_csv(f'{M}/{n}.csv', index_col=0, parse_dates=True)[sp].dropna()


def ueber_steigender_50(r):
    m = r.rolling(50).mean()
    return (r > m) & (m > m.shift(10))


def zustaende():
    sp = lese('_GSPC')
    m200 = sp.rolling(200).mean(); gel = ((sp > m200) & (m200 > m200.shift(20))).fillna(False)
    kr_ = (lese('HYG') / lese('IEF')).reindex(sp.index).ffill(limit=3)
    vix = lese('_VIX').reindex(sp.index).ffill(limit=3)
    xx = (lese('XLY') / lese('XLP')).reindex(sp.index).ffill(limit=3)
    br = lese('breite', 'breite').reindex(sp.index).ffill(limit=3)
    macd = sp.ewm(span=12, adjust=False).mean() - sp.ewm(span=26, adjust=False).mean()
    sig = macd.ewm(span=9, adjust=False).mean()
    F = {'Kredit HYG/IEF über steigender 50er': ueber_steigender_50(kr_),
         'Kredit HYG/IEF am 50-Tage-Hoch': kr_ >= kr_.rolling(50).max(),
         'VIX unter 20 nach > 30 (60 T)': (vix < 20) & (vix.rolling(60).max() > 30),
         'VIX unter seiner 50er und unter 25': (vix < vix.rolling(50).mean()) & (vix < 25),
         'XLY/XLP über steigender 50er': ueber_steigender_50(xx),
         'Breite ≥ 50 % und steigend (20 T)': (br >= 50) & (br > br.shift(20)),
         'MACD des S&P dreht unter null': (macd < 0) & (macd > sig) & (macd > macd.shift(5))}
    k = F['Kredit HYG/IEF über steigender 50er']
    for nm in ('VIX unter seiner 50er und unter 25', 'XLY/XLP über steigender 50er', 'Breite ≥ 50 % und steigend (20 T)',
               'MACD des S&P dreht unter null'):
        F['Kredit + ' + nm.split(' (')[0]] = k & F[nm]
    F = {n: f.reindex(sp.index).fillna(False).astype(bool) for n, f in F.items()}
    return sp, gel, F


def auswerten():
    sp, gel, F = zustaende()
    fw = (sp.shift(-60) / sp - 1) * 100
    gueltig = sp.index >= '2007-06-01'
    aus_ = (~gel) & gueltig
    # Phasen ohne Gelände (≥ 20 Tage)
    g = gel.astype(int).to_numpy(); ph, i = [], 0
    while i < len(g):
        if not g[i] and gueltig[i]:
            j = i
            while j < len(g) and not g[j]:
                j += 1
            if j - i >= 20:
                tief = (sp.iloc[i:j].min() / sp.iloc[:i + 1].iloc[-252:].max() - 1) * 100
                ph.append((sp.index[i], sp.index[min(j, len(g) - 1)], i, j, tief))
            i = j
        else:
            i += 1
    aus = [__doc__.split('\n')[0], '',
           f'S&P 500 nach 60 T: Gelände steigt Ø {fw[gel & gueltig].mean():+.1f} % · steigt nicht Ø {fw[aus_].mean():+.1f} % '
           f'(Tage mit Ergebnis seit 06/2007)', '',
           'Phasen ohne steigendes Gelände (≥ 20 Tage): ' + ' · '.join(
               f'{a:%m.%y}–{b:%m.%y} ({t:+.0f} %)' for a, b, _, _, t in ph), '']
    zz = []
    for nm, f in F.items():
        vl = f & aus_
        x1, x0 = fw[vl].dropna(), fw[aus_ & ~f].dropna()
        je = []
        for a, b, i0, j0, _ in ph:
            s = fw.iloc[i0:j0][vl.iloc[i0:j0]].dropna()
            je.append(f'{s.mean():+.0f}' if len(s) else '·')
        zz.append((nm, int(vl.sum()), round(x1.mean(), 1) if len(x1) else np.nan, f'{(x1 > 0).mean():.0%}' if len(x1) else '',
                   round(x0.mean(), 1) if len(x0) else np.nan) + tuple(je))
    T = pd.DataFrame(zz, columns=['Kandidat', 'Tage Vorlauf', 'Ø +60 T Vorlauf %', 'davon > 0', 'Ø +60 T aus %']
                     + [f'{a:%m.%y}' for a, *_ in ph])
    aus += ['--- Vorlauf gegen aus (S&P 500 nach 60 Handelstagen, %) und je Phase Ø an den Vorlauf-Tagen (· = nie an) ---',
            T.to_string(index=False)]
    # Vorsprung
    st = gel.astype(int); start = st.index[(st.diff() == 1) & (st.rolling(21).sum().shift(1) == 0) & gueltig]
    zz = []
    for nm, f in F.items():
        vl = []
        for t in start:
            i = sp.index.get_loc(t)
            w = f.iloc[max(0, i - 120):i + 1].to_numpy()
            if not w[-2:].any():
                vl.append('–'); continue
            k = len(w) - 1
            while k > 0 and w[k - 1]:
                k -= 1
            vl.append(str(len(w) - 1 - k))
        zz.append((nm,) + tuple(vl))
    aus += ['', '--- Vorsprung in Handelstagen vor dem Einschalten des Geländes (– = nicht an) ---',
            pd.DataFrame(zz, columns=['Kandidat'] + [f'{t:%m.%y}' for t in start]).to_string(index=False)]
    # Titel-Einstiege (10 Jahre) wie einstieg52
    try:
        import einstieg38 as e38
        D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein51_teil[0-3].pkl'))], ignore_index=True)
        D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20)
        D['abschn'] = e38.abschnitt(D.tag)
        S2 = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)['Close'].dropna()
        m2 = S2.rolling(200).mean(); gel2 = ((S2 > m2) & (m2 > m2.shift(20))).fillna(False)
        D['gel'] = gel2.reindex(D.tag).fillna(False).to_numpy(bool)
        G = D[D.sig & (D.rang >= 70) & ~D.gel]
        zz = []
        for nm, f in F.items():
            an = f.reindex(G.tag).fillna(False).to_numpy(bool)
            v, n_ = G[an], G[~an]
            je = v.groupby('abschn', observed=True).kk.mean()
            zz.append((nm, len(v), round(v.kk.mean(), 2) if len(v) else np.nan,
                       ' / '.join(f'{a}: {w:+.2f}' for a, w in je.items() if w == w), round(n_.kk.mean(), 2)))
        aus += ['', f'--- Titel: E1–E7 Kraft · Rang ≥ 70 bei NICHT steigendem Gelände (Ø {G.kk.mean():+.2f} R), Vorlauf gegen '
                    'aus (Kronleuchter, bis 08/2026) ---',
                pd.DataFrame(zz, columns=['Kandidat', 'n Vorlauf', 'Ø R Vorlauf', 'je Abschnitt', 'Ø R aus']).to_string(index=False)]
    except Exception as ex:  # noqa: BLE001
        aus.append(f'Titel-Teil nicht gerechnet: {ex!r}')
    open(H + '/einstieg53_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    auswerten()
