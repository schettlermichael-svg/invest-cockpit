"""Fibonacci-Rücksetzer (einstieg65.py, 13.12.2026, Micky: „okay, dann miss es“ – nachdem „Shape“ Fibonacci erwähnt).
Frage: Laufen Rücksetzer, die an 38,2 %, 50 % oder 61,8 % des Laufs drehen, besser als solche, die irgendwo dazwischen
drehen?
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (dividendenbereinigte Tageskurse), ATR 14 Tage.
Lauf: vom Anker (Tief der Bewegung, Schwung ≥ 2 ATR wie einstieg64) zum höchsten Hoch seither; der Lauf muss ≥ 4 ATR
groß sein. Rücksetzer: Tiefstes Tief nach dem Hoch, mindestens 1 ATR unter dem Hoch, nicht unter dem Anker.
Fall: der erste Umkehrtag des Rücksetzers – Schluss über dem Hoch des Vortags, das Rücksetzer-Tief höchstens 3 Tage alt,
Schluss noch unter dem Hoch des Laufs; je Lauf und Hoch einmal. Tiefe = (Hoch − Rücksetzer-Tief) ÷ (Hoch − Anker).
Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20 R).
Zonen: an einer Fibonacci-Stufe = höchstens 2,5 Prozentpunkte von 23,6 / 38,2 / 50 / 61,8 / 78,6 %; sonst dazwischen.
Dazu die Tiefe in 5-%-Schritten. Gruppen: alle Titel, Rang ≥ 70. Abschnitte 17-19 / 20-21 / 22-23 / 24-26.
Aufruf: python3 einstieg65.py <teil 0–1> ; python3 einstieg65.py auswerten"""
import glob, os, sys, numpy as np, pandas as pd
import einstieg38 as e38
from einstieg63 import atr, r_kron
from einstieg64 import anker_reihe

SCHWUNG, LAUF_MIN, RUECK_MIN, FRISCH, KAPPE = 2.0, 4.0, 1.0, 3, 20.0
STUFEN = (23.6, 38.2, 50.0, 61.8, 78.6)
NAH = 2.5


def titel(pfad, rang):
    d = pd.read_csv(pfad, index_col=0, parse_dates=True).dropna()
    d = d[(d.Close > 0) & (d.High >= d.Low) & (d.Low > 0)]
    if len(d) < 300:
        return []
    o, h, l, c = (d[x].to_numpy(float) for x in ('Open', 'High', 'Low', 'Close'))
    a = atr(h, l, c); tage = d.index; tk = os.path.basename(pfad)[:-4]
    anc = anker_reihe(h, l, a, SCHWUNG)
    rg = rang.get(tk)
    zeilen, genommen = [], set()
    akt = -2; hoch = -np.inf; hoch_i = -1; tief = np.inf; tief_i = -1
    for t in range(1, len(c)):
        an = anc[t - 1]
        if an != akt:
            akt = an
            if an < 0:
                continue
            seg = h[an:t]; hoch_i = an + int(np.argmax(seg)); hoch = h[hoch_i]
            if hoch_i + 1 < t:
                s2 = l[hoch_i + 1:t]; tief_i = hoch_i + 1 + int(np.argmin(s2)); tief = l[tief_i]
            else:
                tief, tief_i = np.inf, -1
        elif an >= 0:
            j = t - 1
            if h[j] > hoch:
                hoch, hoch_i, tief, tief_i = h[j], j, np.inf, -1
            elif j > hoch_i and l[j] < tief:
                tief, tief_i = l[j], j
        if an < 0 or not a[t] > 0:
            continue
        tv, ti = (l[t], t) if l[t] < tief else (tief, tief_i)        # Rücksetzer-Tief einschließlich heute
        if ti < 0 or ti <= hoch_i:
            continue
        lauf = hoch - l[an]
        if lauf < LAUF_MIN * a[t] or hoch - tv < RUECK_MIN * a[t] or tv <= l[an]:
            continue
        if not (c[t] > h[t - 1] and c[t] < hoch and t - ti <= FRISCH):
            continue
        if (an, hoch_i) in genommen:
            continue
        genommen.add((an, hoch_i))
        tag = tage[t]
        if pd.Timestamp('2020-02-15') <= tag <= pd.Timestamp('2020-05-31') or tag < pd.Timestamp('2017-01-01'):
            continue
        tiefe = (hoch - tv) / lauf * 100
        r_ = np.nan
        if rg is not None:
            try:
                r_ = rg.asof(tag)
            except Exception:  # noqa: BLE001
                pass
        zeilen.append((tk, tag, tiefe, lauf / a[t], r_, r_kron(o, h, l, c, a, t, False)))
    return zeilen


def lauf(teil):
    R = pd.read_pickle('rang.pkl'); rang = {x: R[x].dropna() for x in R.columns}
    Z = []
    for p in sorted(glob.glob('kurse/*.csv'))[teil::2]:
        Z += titel(p, rang)
    pd.DataFrame(Z, columns=['tk', 'tag', 'tiefe', 'lauf_atr', 'rang', 'rk']).to_pickle(f'ein65_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(f'ein65_teil{i}.pkl') for i in (0, 1)], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['kk'] = D.rk.clip(upper=KAPPE); D['abschn'] = e38.abschnitt(D.tag)
    abst = np.min(np.abs(D.tiefe.to_numpy()[:, None] - np.array(STUFEN)[None, :]), axis=1)
    naechste = np.array(STUFEN)[np.argmin(np.abs(D.tiefe.to_numpy()[:, None] - np.array(STUFEN)[None, :]), axis=1)]
    D['zone'] = np.where(abst <= NAH, [f'an {s:.1f} %' for s in naechste], 'dazwischen')
    D['schritt'] = (D.tiefe // 5 * 5).clip(upper=95).astype(int)
    pd.set_option('display.width', 250)
    aus = [__doc__.split('\n')[0], '']

    def m(x, bas):
        je = x.groupby('abschn', observed=True).kk.mean(); jb = bas.groupby('abschn', observed=True).kk.mean()
        return (len(x), round(x.kk.mean(), 2), round(x.kk.median(), 2), f'{(x.kk <= -0.9).mean():.0%}',
                ' / '.join(f'{a_}: {b:+.2f}' for a_, b in je.items() if b == b),
                int(sum(je.get(a_, np.nan) > jb.get(a_, np.nan) for a_ in je.index)))
    for grp, X in (('alle Titel', D), ('Rang ≥ 70', D[D.rang >= 70])):
        bas = X[X.zone == 'dazwischen']
        zz = [('alle Rücksetzer',) + m(X, bas)]
        for z in [f'an {s:.1f} %' for s in STUFEN] + ['dazwischen']:
            y = X[X.zone == z]
            if len(y) >= 30:
                zz.append((z,) + m(y, bas))
        aus += [f'--- {grp} · Fibonacci-Stufe gegen dazwischen (vorn = Abschnitte über „dazwischen“) ---',
                pd.DataFrame(zz, columns=['Zone', 'n', 'Ø R', 'Median', 'voller Verlust', 'je Abschnitt', 'vorn']).to_string(index=False), '']
        zz = [(f'{s}–{s + 5} %',) + m(X[X.schritt == s], X) for s in range(0, 100, 5) if (X.schritt == s).sum() >= 30]
        aus += [f'--- {grp} · Tiefe in 5-%-Schritten (vorn = Abschnitte über allen Rücksetzern) ---',
                pd.DataFrame(zz, columns=['Tiefe', 'n', 'Ø R', 'Median', 'voller Verlust', 'je Abschnitt', 'vorn']).to_string(index=False), '']
    open('einstieg65_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    auswerten() if sys.argv[1] == 'auswerten' else lauf(int(sys.argv[1]))
