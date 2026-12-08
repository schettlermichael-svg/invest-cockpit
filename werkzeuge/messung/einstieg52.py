"""Frühindikatoren des Geländes, zweiter Durchgang (einstieg52.py, 08.12.2026, Micky: „welche indikatoren zeigen ein
steigendes gelände an, bevor die masse es sieht. rs beschleunigung, steigende rs kurve, kurve vor hoch, etc??? Gibt es
diese Indikatoren auch für den s&p 500? beschränke dich dabei nicht auf meine Vorschläge“ – gewählt: alles Messbare).

Lehre aus einstieg51: schnell sind alle – die Frage ist, ob ein Indikator die echte Wende (Korrektur 2018/19, 2025) von
den Fehlstarts im Bärenmarkt 2022 trennt. Breite aus dem Revier der App (rund 1.900 Titel ohne ETFs, nicht die NYSE).
Kandidaten (Zustand am Schluss; Ereignisse gelten 60 Handelstage):
 Schübe  · Zweig: 10-Tage-EMA von Steigende ÷ (Steigende + Fallende) von unter 0,40 auf über 0,615 in ≤ 10 Tagen
         · Deemer Breakaway Momentum: 10-Tage-Summe Steigende ÷ Fallende ≥ 1,97
         · Lowry: 90-%-Aufwärtstag (Aufwärtsvolumen ≥ 90 %) oder zwei 80-%-Tage in Folge, binnen 20 Tagen nach einem
           90-%-Abwärtstag (nur Volumen – die „Punkte“ der NYSE gibt es hier nicht)
 Kurve vor Hoch · A/D-Linie am 52-Wochen-Hoch, SPY ≥ 2,5 % unter seinem Hoch (Sentimentrader)
         · Linie der Netto-Hochs (kumuliert 52W-Hochs − Tiefs) am 52-Wochen-Hoch, SPY ≥ 2,5 % unter seinem Hoch
         · 🦈 im Revier: Anteil der Titel mit RS-Linie am 52W-Hoch, Kurs ≥ 3 % unter seinem Hoch – 10-Tage-Schnitt über
           dem eigenen Schnitt der 60 Tage, während SPY unter seiner 200er steht oder diese nicht steigt
 Risikoappetit (RS des Marktes) · Verhältnis über seiner steigenden 50er: XLY/XLP (Zykliker gegen Basiskonsum) ·
           IWM/SPY (klein gegen groß) · QQQ/SPY · Revier gleich gewichtet gegen SPY
 Beschleunigung · MACD 12/26/9 des SPY unter null, aber über seiner Signallinie und steigend
Fälle wie einstieg51 (Kraft · Rang ≥ 70, E1–E7, Kronleuchter, ein51_teil*.pkl). Je Kandidat: Vorlauf (an, Gelände steigt
noch nicht) gegen „beides aus“, je Abschnitt; Anteil der Vorlauf-Tage im Bärenmarkt 2022; Vorsprung vor den 5
Einschalttagen des Geländes. Dazu Kombinationen der besten.
Aufruf: python3 einstieg52.py"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr
import einstieg38 as e38

ETF = {'SPY', 'QQQ', 'IWM', 'XLY', 'XLP', 'XLK', 'XLU', 'XLF', 'XLI', 'XLV', 'XLE', 'XLB', 'XLRE', 'XLC'}
GILT = 60


def halten(ereignis, tage=GILT):
    """Ereignis-Tage → Zustand „an“ für die folgenden `tage` Handelstage."""
    e = ereignis.fillna(False).astype(int)
    return e.rolling(tage, min_periods=1).max().astype(bool)


def ueber_steigender_50(r):
    m = r.rolling(50).mean()
    return (r > m) & (m > m.shift(10))


def zustaende():
    C, V, spy = kr.matrizen()
    T = [c for c in C.columns if c not in ETF]
    Ct, Vt = C[T], V[T]
    Ct = Ct[Ct.notna().sum(axis=1) > 0.5 * Ct.notna().sum(axis=1).max()]
    Vt = Vt.reindex(Ct.index)
    S = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
    sp = S['Close']
    m200 = sp.rolling(200).mean(); gel = ((sp > m200) & (m200 > m200.shift(20))).fillna(False)
    r = Ct.pct_change(fill_method=None)
    auf, ab = (r > 0).sum(axis=1), (r < 0).sum(axis=1)
    anteil = auf / (auf + ab).replace(0, np.nan)
    ema = anteil.ewm(span=10, adjust=False).mean()
    zweig = (ema > 0.615) & (ema.rolling(10).min() < 0.40)
    deemer = auf.rolling(10).sum() / ab.rolling(10).sum().replace(0, np.nan) >= 1.97
    vauf = Vt.where(r > 0).sum(axis=1); vab = Vt.where(r < 0).sum(axis=1)
    vant = vauf / (vauf + vab).replace(0, np.nan)
    d90 = vant <= 0.10
    nach_d90 = d90.astype(int).rolling(20, min_periods=1).max().astype(bool)
    up = (vant >= 0.90) | ((vant >= 0.80) & (vant.shift(1) >= 0.80))
    lowry = up & nach_d90.shift(1, fill_value=False)
    spr = sp.reindex(Ct.index)
    unter_hoch = spr < 0.975 * spr.rolling(252, min_periods=60).max()
    ad = (auf - ab).cumsum()
    ad_hoch = (ad >= ad.rolling(252, min_periods=120).max()) & unter_hoch
    hmax, lmin = Ct.rolling(252, min_periods=200).max(), Ct.rolling(252, min_periods=200).min()
    nhl = ((Ct >= hmax).sum(axis=1) - (Ct <= lmin).sum(axis=1)).cumsum()
    nhl_hoch = (nhl >= nhl.rolling(252, min_periods=120).max()) & unter_hoch
    rs = Ct.div(spr, axis=0)
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (Ct < 0.97 * hmax)
    hai_a = (hai.sum(axis=1) / Ct.notna().sum(axis=1)).rolling(10).mean()
    schwach = ~gel.reindex(Ct.index).fillna(False)
    hai_z = (hai_a > hai_a.rolling(60).mean()) & schwach
    gl = (1 + r.mean(axis=1).fillna(0)).cumprod()

    def lese(t):
        return pd.read_csv(H + f'/kurse/{t}.csv', index_col=0, parse_dates=True)['Close']
    macd = sp.ewm(span=12, adjust=False).mean() - sp.ewm(span=26, adjust=False).mean()
    sig = macd.ewm(span=9, adjust=False).mean()
    F = {'Zweig-Schub': halten(zweig), 'Deemer Breakaway Momentum': halten(deemer),
         'Lowry 90-%-Tage': halten(lowry), 'A/D-Linie am Hoch vor dem S&P': halten(ad_hoch),
         'Netto-Hochs am Hoch vor dem S&P': halten(nhl_hoch), '🦈-Anteil steigt bei schwachem Markt': hai_z,
         'XLY/XLP über steigender 50er': ueber_steigender_50(lese('XLY') / lese('XLP')),
         'IWM/SPY über steigender 50er': ueber_steigender_50(lese('IWM') / sp),
         'QQQ/SPY über steigender 50er': ueber_steigender_50(lese('QQQ') / sp),
         'Revier gleich gewichtet/SPY über steig. 50er': ueber_steigender_50(gl / spr),
         'MACD des SPY dreht unter null': (macd < 0) & (macd > sig) & (macd > macd.shift(5))}
    F = {k: v.reindex(sp.index).fillna(False).astype(bool) for k, v in F.items()}
    ereignisse = {'Zweig-Schub': zweig, 'Deemer Breakaway Momentum': deemer, 'Lowry 90-%-Tage': lowry}
    return gel, F, ereignisse, sp


def mass(x, vgl_je):
    if len(x) < 30:
        return len(x), np.nan, '', ''
    je = x.groupby('abschn', observed=True).kk.mean()
    vorn = int(sum(je.get(a, np.nan) > vgl_je.get(a, np.nan) for a in vgl_je.index if vgl_je.get(a, np.nan) == vgl_je.get(a, np.nan)))
    return len(x), round(x.kk.mean(), 2), ' / '.join(f'{a}: {v:+.2f}' for a, v in je.items() if v == v), vorn


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
    gel, F, ereig, sp = zustaende()
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    K = D[D.sig & (D.rang >= 70)].copy()
    G = K[~K.gel]
    aus = [__doc__.split('\n')[0], '',
           f'Gelände steigt: E1–E7 Kraft · Rang ≥ 70 {K[K.gel].kk.mean():+.2f} R (n {int(K.gel.sum())}) · steigt nicht '
           f'{G.kk.mean():+.2f} R (n {len(G)}): ' + ' / '.join(f'{a}: {v:+.2f}' for a, v in
                                                            G.groupby("abschn", observed=True).kk.mean().items() if v == v), '']
    for nm, e in ereig.items():
        tage = e[e].index
        erste = [t for i, t in enumerate(tage) if i == 0 or (t - tage[i - 1]).days > 90]
        aus.append(f'{nm}: {len(erste)} Signale (Abstand > 90 Tage) – ' + ', '.join(f'{t:%d.%m.%y}' for t in erste))
    zz = []
    j22 = (gel.index.year == 2022)
    for nm, f in F.items():
        an = f.reindex(G.tag).fillna(False).to_numpy(bool)
        vor, nix = G[an], G[~an]
        nj = nix.groupby('abschn', observed=True).kk.mean()
        n1, r1, j1, v1 = mass(vor, nj); n0, r0, _, _ = mass(nix, nj)
        vl = (f & ~gel)
        anteil22 = vl[j22].sum() / max(vl.loc['2017':'2026-08'].sum(), 1)
        zz.append((nm, f'{vl.loc["2017":"2026-08"].mean():.0%}', f'{anteil22:.0%}', n1, r1, j1, v1, r0))
    aus += ['', '--- Vorlauf (Indikator an, Gelände steigt noch nicht) gegen „aus“ – Kraft · Rang ≥ 70, E1–E7; '
                'Tage = Anteil aller Handelstage im Vorlauf, davon 2022 = Anteil dieser Tage im Bärenmarkt 2022 ---',
            pd.DataFrame(zz, columns=['Kandidat', 'Tage', 'davon 2022', 'n Vorlauf', 'Ø R Vorlauf', 'je Abschnitt',
                                      'vorn (von 3)', 'Ø R aus']).to_string(index=False)]
    g = gel.astype(int); start = g.index[(g.diff() == 1) & (g.rolling(21).sum().shift(1) == 0)]
    start = start[(start >= '2017-01-01') & (start <= '2026-08-31')]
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
    aus += ['', '--- Vorsprung in Handelstagen vor jedem Einschalten des Geländes (– = nicht an) ---',
            pd.DataFrame(zz, columns=['Kandidat'] + [f'{t:%d.%m.%y}' for t in start]).to_string(index=False)]
    # Kombinationen: zwei Kandidaten zugleich an
    namen = list(F)
    zz = []
    for i in range(len(namen)):
        for j in range(i + 1, len(namen)):
            f = F[namen[i]] & F[namen[j]]
            an = f.reindex(G.tag).fillna(False).to_numpy(bool)
            vor, nix = G[an], G[~an]
            nj = nix.groupby('abschn', observed=True).kk.mean()
            n1, r1, j1, v1 = mass(vor, nj)
            if n1 >= 100:
                zz.append((namen[i] + ' + ' + namen[j], n1, r1, j1, v1))
    T = pd.DataFrame(zz, columns=['Paar', 'n Vorlauf', 'Ø R', 'je Abschnitt', 'vorn']).sort_values('Ø R', ascending=False)
    aus += ['', '--- Paare (beide an, Gelände steigt noch nicht), n ≥ 100, die 12 besten nach Ø R ---',
            T.head(12).to_string(index=False)]
    open(H + '/einstieg52_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    auswerten()
