"""Eigene Frühindikatoren des Geländes (einstieg55.py, 08.12.2026, Micky: „eventuell entwerfen wir einen eigenen
indikator?“ – gewählt: „Truppen-Echo messen und Wucht der Anführer messen“). Fälle wie einstieg51: Einstiege E1–E7 der
Kraft mit Rang ≥ 70 (jedes Gelände), Kauf am Schluss, Stopp 3 ATR, Kronleuchter.
 1 · Truppen-Echo: Wie stehen die Einstiege der letzten 20 Handelstage am Schluss von heute? Je Einstieg (nur Bekanntes):
     ausgestoppt (ein Tief bis heute ≤ Kauf − 3 ATR) oder nicht, R bis heute = (Schluss − Kauf) ÷ 3 ATR. Echo = Anteil
     nicht ausgestoppt und im Plus; dazu Ø R bis heute. Mindestens 20 Einstiege im Fenster. Schwellen 50 / 60 / 70 % und
     Ø R ≥ 0,3 / 0,5. Zustand je Tag (kein Ereignis).
 2 · Wucht der Anführer: Zweig-Schub nur unter den Titeln mit Rang ≥ 80 (rang.pkl): 10-Tage-EMA von Steigende ÷
     (Steigende + Fallende) von unter TIEF auf über HOCH in ≤ 10 Tagen, gilt 60 Tage. Raster 0,35/0,40 × 0,615/0,65/0,70.
Je Kandidat wie einstieg52/54: Vorlauf (an, Gelände steigt noch nicht) gegen aus, je Abschnitt; als Verstärker bei
steigendem Gelände mit gegen ohne (vorn von 4); Vorsprung vor den Einschalttagen des Geländes.
Aufruf: python3 einstieg55.py"""
import os, glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52
H = os.path.dirname(os.path.abspath(__file__))
FENSTER, MIN_N, GILT = 20, 20, 60


def ohlc():
    Hm, Lm, Cm = {}, {}, {}
    for f in glob.glob(H + '/kurse/*.csv'):
        tk = os.path.basename(f)[:-4]
        if tk in e52.ETF:
            continue
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        d = d[(d['Close'] > 0) & (d['High'] >= d['Low'])].dropna()
        Hm[tk], Lm[tk], Cm[tk] = d['High'], d['Low'], d['Close']
    return pd.DataFrame(Hm), pd.DataFrame(Lm), pd.DataFrame(Cm)


def echo(D, Hm, Lm, Cm):
    """Je Tag: Anteil der Einstiege der letzten 20 Tage, die nicht ausgestoppt und im Plus sind, und Ø R bis heute."""
    idx = Cm.index
    tr = pd.concat([Hm - Lm, (Hm - Cm.shift(1)).abs(), (Lm - Cm.shift(1)).abs()]).groupby(level=0).max().reindex(idx)
    atr = tr.rolling(14, min_periods=14).mean()
    n = len(idx); gut = np.zeros(n); rsum = np.zeros(n); cnt = np.zeros(n)
    pos = {t: i for i, t in enumerate(idx)}
    E = D[D.sig]
    for tk, grp in E.groupby('tk'):
        if tk not in Cm.columns:
            continue
        c, l, a = Cm[tk].to_numpy(), Lm[tk].to_numpy(), atr[tk].to_numpy()
        for t in grp.tag:
            s = pos.get(t)
            if s is None or not a[s] > 0 or c[s] != c[s]:
                continue
            ein, st = c[s], c[s] - 3 * a[s]
            w = slice(s + 1, min(s + 1 + FENSTER, n))
            cc, ll = c[w], l[w]
            gestoppt = np.minimum.accumulate(np.where(np.isnan(ll), np.inf, ll)) <= st
            r = np.where(gestoppt, -1.0, (cc - ein) / (ein - st))
            ok = ~np.isnan(cc)
            k = np.arange(w.start, w.start + len(cc))[ok]
            gut[k] += ((~gestoppt) & (cc > ein))[ok]; rsum[k] += r[ok]; cnt[k] += 1
    anteil = pd.Series(np.where(cnt >= MIN_N, gut / np.maximum(cnt, 1), np.nan), index=idx)
    rmit = pd.Series(np.where(cnt >= MIN_N, rsum / np.maximum(cnt, 1), np.nan), index=idx)
    return anteil, rmit, pd.Series(cnt, index=idx)


def wucht(Cm, tief, hoch):
    R = pd.read_pickle(H + '/rang.pkl').reindex(Cm.index).reindex(columns=Cm.columns)
    r = Cm.pct_change(fill_method=None).where(R.shift(1) >= 80)
    auf, ab = (r > 0).sum(axis=1), (r < 0).sum(axis=1)
    ema = (auf / (auf + ab).replace(0, np.nan)).ewm(span=10, adjust=False).mean()
    ev = (ema > hoch) & (ema.rolling(10).min() < tief)
    return ev, ev.astype(int).rolling(GILT, min_periods=1).max().astype(bool)


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20)
    D['abschn'] = e38.abschnitt(D.tag)
    S = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)['Close'].dropna()
    m = S.rolling(200).mean(); gel = ((S > m) & (m > m.shift(20))).fillna(False)
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    K = D[D.sig & (D.rang >= 70)]
    Hm, Lm, Cm = ohlc()
    anteil, rmit, cnt = echo(D, Hm, Lm, Cm)
    F = {}
    for s_ in (0.5, 0.6, 0.7):
        F[f'Echo: ≥ {s_:.0%} der Einstiege (20 T) im Plus, nicht gestoppt'] = anteil >= s_
    for s_ in (0.3, 0.5):
        F[f'Echo: Ø R der Einstiege (20 T) ≥ {s_:+.1f}'] = rmit >= s_
    ereig = {}
    for tief in (0.35, 0.40):
        for hoch in (0.615, 0.65, 0.70):
            ev, an = wucht(Cm, tief, hoch)
            nm = f'Wucht der Anführer {tief:.0%} → {hoch:.1%}'
            F[nm], ereig[nm] = an, ev
    F = {k: v.reindex(S.index).fillna(False).astype(bool) for k, v in F.items()}
    gm = gel.reindex(anteil.index).fillna(False).astype(bool)
    aus = [__doc__.split('\n')[0], '',
           f'Echo im Mittel {anteil.mean():.0%} (Gelände steigt {anteil[gm].mean():.0%}, steigt nicht {anteil[~gm].mean():.0%}); '
           f'Ø Einstiege im Fenster {cnt[cnt > 0].mean():.0f}', '']
    for nm, ev in ereig.items():
        tage = list(ev[ev].index)
        erste = [t for i, t in enumerate(tage) if i == 0 or (t - tage[i - 1]).days > 90]
        aus.append(f'{nm}: {len(erste)} Schübe – ' + ' '.join(f'{t:%m.%y}' for t in erste))
    zz = []
    j22 = S.index.year == 2022
    for nm, f in F.items():
        a = f.reindex(K.tag).fillna(False).to_numpy(bool)
        vor, nix = K[a & ~K.gel], K[~a & ~K.gel]
        mit, ohne = K[a & K.gel], K[~a & K.gel]
        oj = ohne.groupby('abschn', observed=True).kk.mean(); mj = mit.groupby('abschn', observed=True).kk.mean()
        vj = vor.groupby('abschn', observed=True).kk.mean()
        vl = f & ~gel
        zz.append((nm, f'{vl.loc["2017":"2026-08"].mean():.0%}', f'{vl[j22].sum() / max(vl.loc["2017":"2026-08"].sum(), 1):.0%}',
                   len(vor), round(vor.kk.mean(), 2) if len(vor) else np.nan,
                   ' / '.join(f'{x}: {v:+.2f}' for x, v in vj.items() if v == v), round(nix.kk.mean(), 2),
                   round(mit.kk.mean(), 2) if len(mit) else np.nan, round(ohne.kk.mean(), 2),
                   int(sum(mj.get(x, np.nan) > oj.get(x, np.nan) for x in oj.index))))
    pd.set_option('display.width', 250)
    aus += ['', '--- Vorlauf (an, Gelände steigt noch nicht) gegen aus · als Verstärker bei steigendem Gelände ---',
            pd.DataFrame(zz, columns=['Kandidat', 'Tage Vorlauf', 'davon 2022', 'n Vorlauf', 'Ø R Vorlauf', 'je Abschnitt',
                                      'Ø R aus', 'Ø R mit (Gel.)', 'Ø R ohne', 'vorn']).to_string(index=False)]
    g = gel.astype(int); start = g.index[(g.diff() == 1) & (g.rolling(21).sum().shift(1) == 0)]
    start = start[(start >= '2017-01-01') & (start <= '2026-08-31')]
    zz = []
    for nm, f in F.items():
        vl = []
        for t in start:
            i = S.index.get_loc(t); w = f.iloc[max(0, i - 120):i + 1].to_numpy()
            if not w[-2:].any():
                vl.append('–'); continue
            k = len(w) - 1
            while k > 0 and w[k - 1]:
                k -= 1
            vl.append(str(len(w) - 1 - k))
        zz.append((nm,) + tuple(vl))
    aus += ['', '--- Vorsprung in Handelstagen vor dem Einschalten des Geländes (– = nicht an) ---',
            pd.DataFrame(zz, columns=['Kandidat'] + [f'{t:%d.%m.%y}' for t in start]).to_string(index=False)]
    open(H + '/einstieg55_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    main()
