"""Volumenprofil an Mickys Anker (einstieg64.py, 11.12.2026, Micky: „ich verankere immer an der letzten deutlichen
aufwärtsbewegung oder der abwärtsbewegung, also dem vorherigen ausbruch“ – gewählt: am Tief, an dem die Bewegung
begann; deutlich = Schwung ≥ 2 ATR; zur Gegenprobe 4 ATR).
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (dividendenbereinigte Tageskurse), ATR 14 Tage.
Anker: Schwünge aus Hoch/Tief mit Umkehr ≥ k ATR (k = 2 bzw. 4); Anker = das letzte bestätigte Schwungtief (bekannt am
Vortag). Profil: Volumen jedes Tages vom Anker bis zum Vortag gleichmäßig von Tief bis Hoch verteilt (Stufen 0,4 % im
log. Preis), POC = stärkste Stufe, Wertzone = die Stufen mit den meisten Volumen bis 70 % (ihre Hülle = VAL … VAH).
Mindestens 5 Tage seit dem Anker.
Fälle (long, Kauf am Schluss):
 VAL   Rücksetzer an die VAL: Tief ≤ VAL, Schluss > VAL, Vortag schloss über der VAL
 POC   Rücksetzer an den POC: Tief ≤ POC, Schluss > POC, Vortag schloss über dem POC
 AUS   Ausbruch: Schluss über dem höchsten Hoch seit dem Anker (Vortag noch nicht); dazu die Zahl abgelehnter Vorstöße
       über die VAH seit dem Anker (Hoch ≥ VAH des Tages, Schluss darunter; neue erst nach ≥ 3 Tagen ohne)
 BEL   beliebiger Tag (jeder 5.) mit Schluss über dem Anker – Vergleich
Stopp: 3 ATR (heute) gegen knapp unter der VAL (VAL − 0,25 ATR, mindestens 0,5 ATR unter dem Kauf); danach Kronleuchter
8 ATR (≤ 250 T, gekappt 20 R). R je Fall in seinem eigenen Stopp-Abstand (gleiches Risiko je Trade).
Gruppen: alle Titel und Rang ≥ 70. Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Housel: 24-26 Pflicht).
Aufruf: python3 einstieg64.py <teil 0–1> ; python3 einstieg64.py auswerten"""
import glob, os, sys, numpy as np, pandas as pd
import einstieg38 as e38
from einstieg63 import atr, r_kron

STUFE, WERT, MIN_TAGE, PAUSE, BEL_JEDER, KAPPE = 0.004, 0.70, 5, 3, 5, 20.0
SCHWUNG = (2.0, 4.0)
STOPP, VAL_PUFFER, MIN_ABSTAND = 3.0, 0.25, 0.5


def anker_reihe(h, l, a, k):
    """Je Tag i: Index des letzten bestätigten Schwungtiefs (bekannt am Ende von Tag i), sonst -1."""
    n = len(h); aus = np.full(n, -1); anker = -1
    auf = True; hi, lo, lo_i = h[0], l[0], 0
    for i in range(1, n):
        if not a[i] > 0:
            aus[i] = anker; continue
        if auf:
            if h[i] > hi:
                hi = h[i]
            if l[i] <= hi - k * a[i]:
                auf = False; lo, lo_i = l[i], i
        else:
            if l[i] < lo:
                lo, lo_i = l[i], i
            if h[i] >= lo + k * a[i]:
                auf = True; anker = lo_i; hi = h[i]
        aus[i] = anker
    return aus


def profil_lage(prof, b0, b1):
    """POC, VAL, VAH als Stufen-Index aus prof[b0:b1+1]."""
    p = prof[b0:b1 + 1]
    s = p.sum()
    if s <= 0:
        return None
    poc = int(p.argmax())
    o = np.argsort(p)[::-1]; cs = np.cumsum(p[o])
    wahl = o[:int(np.searchsorted(cs, WERT * s)) + 1]
    return b0 + poc, b0 + wahl.min(), b0 + wahl.max()


def titel(pfad, rang, k):
    d = pd.read_csv(pfad, index_col=0, parse_dates=True).dropna()
    d = d[(d.Close > 0) & (d.High >= d.Low) & (d.Low > 0)]
    if len(d) < 300:
        return []
    o, h, l, c, v = (d[x].to_numpy(float) for x in ('Open', 'High', 'Low', 'Close', 'Volume'))
    a = atr(h, l, c); tage = d.index; tk = os.path.basename(pfad)[:-4]
    anc = anker_reihe(h, l, a, k)
    lh, ll = np.log(h), np.log(l); g0 = ll.min()
    bh = ((lh - g0) / STUFE).astype(int); bl = ((ll - g0) / STUFE).astype(int)
    prof = np.zeros(bh.max() + 2)
    preis = lambda b: np.exp(g0 + (b + 0.5) * STUFE)  # noqa: E731
    rg = rang.get(tk)
    zeilen = []; akt = -2; b0 = b1 = 0; hoch = hoch_alt = -np.inf; vorst = 0; aus_vor = PAUSE
    for t in range(1, len(c)):
        an = anc[t - 1]
        if an != akt:                                  # neuer Anker: Profil neu ab dem Anker bis zum Vortag
            prof[:] = 0; akt = an; vorst = 0; aus_vor = PAUSE
            if an < 0:
                continue
            for j in range(an, t):
                n_ = bh[j] - bl[j] + 1; prof[bl[j]:bh[j] + 1] += v[j] / n_
            b0, b1 = bl[an:t].min(), bh[an:t].max(); hoch = h[an:t].max()
            hoch_alt = h[an:t - 1].max() if t - 1 > an else h[an]
        elif an >= 0:                                  # Vortag anhängen
            j = t - 1; n_ = bh[j] - bl[j] + 1; prof[bl[j]:bh[j] + 1] += v[j] / n_
            b0, b1 = min(b0, bl[j]), max(b1, bh[j]); hoch_alt = hoch; hoch = max(hoch, h[j])
        if an < 0 or t - an < MIN_TAGE or not a[t] > 0:
            continue
        lage = profil_lage(prof, b0, b1)
        if lage is None:
            continue
        poc, val, vah = (preis(x) for x in lage)
        tag = tage[t]
        ok_zeit = not (pd.Timestamp('2020-02-15') <= tag <= pd.Timestamp('2020-05-31')) and tag >= pd.Timestamp('2017-01-01')
        if ok_zeit:
            arten = []
            if l[t] <= val < c[t] and c[t - 1] > val:
                arten.append('VAL')
            if l[t] <= poc < c[t] and c[t - 1] > poc:
                arten.append('POC')
            if c[t] > hoch and c[t - 1] <= hoch_alt:
                arten.append('AUS')
            if t % BEL_JEDER == 0 and c[t] > l[an]:
                arten.append('BEL')
            if arten:
                r3 = r_kron(o, h, l, c, a, t, False)
                st_v = min(val - VAL_PUFFER * a[t], c[t] - MIN_ABSTAND * a[t])
                r_v = r_kron_stopp(o, l, c, a, t, st_v)
                r_ = np.nan
                if rg is not None:
                    try:
                        r_ = rg.asof(tag)
                    except Exception:  # noqa: BLE001
                        pass
                for art in arten:
                    zeilen.append((tk, tag, k, art, vorst, (c[t] - st_v) / a[t], r_, r3, r_v))
        if h[t] >= vah and c[t] < vah:
            if aus_vor >= PAUSE:
                vorst += 1
            aus_vor = 0
        else:
            aus_vor += 1
    return zeilen


def r_kron_stopp(o, l, c, a, s, st0, KRON=8.0, MAX_T=250):
    n = len(c); W = min(MAX_T, n - 1 - s)
    if W < 2:
        return np.nan
    ein = c[s]
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * a[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        kk = int(np.argmax(ber)); return (min(o[s + 1 + kk], stp[kk]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


def lauf(teil):
    R = pd.read_pickle('rang.pkl'); rang = {x: R[x].dropna() for x in R.columns}
    dateien = sorted(glob.glob('kurse/*.csv'))[teil::2]
    Z = []
    for p in dateien:
        for k in SCHWUNG:
            Z += titel(p, rang, k)
    pd.DataFrame(Z, columns=['tk', 'tag', 'k', 'art', 'vorst', 'abst_val', 'rang', 'r3', 'rv']).to_pickle(f'ein64_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(f'ein64_teil{i}.pkl') for i in (0, 1)], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['r3'])
    D['k3'] = D.r3.clip(upper=KAPPE); D['kv'] = D.rv.clip(upper=KAPPE); D['abschn'] = e38.abschnitt(D.tag)
    pd.set_option('display.width', 260)
    aus = [__doc__.split('\n')[0], '']

    def m(x, w, bas):
        je = x.groupby('abschn', observed=True)[w].mean(); jb = bas.groupby('abschn', observed=True)['k3'].mean()
        return (len(x), round(x[w].mean(), 2), round(x[w].median(), 2), f'{(x[w] <= -0.9).mean():.0%}',
                ' / '.join(f'{a_}: {b:+.2f}' for a_, b in je.items() if b == b),
                int(sum(je.get(a_, np.nan) > jb.get(a_, np.nan) for a_ in je.index)),
                f'{je.get("24-26", np.nan):+.2f} gg {jb.get("24-26", np.nan):+.2f}')
    for k in SCHWUNG:
        for grp, X in (('alle Titel', D[D.k == k]), ('Rang ≥ 70', D[(D.k == k) & (D.rang >= 70)])):
            bas = X[X.art == 'BEL']
            zz = [('beliebiger Tag', 'Stopp 3 ATR') + m(bas, 'k3', bas)]
            for art, nm in (('VAL', 'Rücksetzer an die VAL'), ('POC', 'Rücksetzer an den POC'), ('AUS', 'Ausbruch über das Hoch seit dem Anker')):
                y = X[X.art == art]
                if len(y) < 30:
                    continue
                zz.append((nm, 'Stopp 3 ATR') + m(y, 'k3', bas))
                zz.append((nm, 'Stopp unter der VAL') + m(y.dropna(subset=['kv']), 'kv', bas))
            aus += [f'--- Schwung ≥ {k:.0f} ATR · {grp} (vorn = Abschnitte über dem beliebigen Tag, Stopp 3 ATR) ---',
                    pd.DataFrame(zz, columns=['Fall', 'Stopp', 'n', 'Ø R', 'Median', 'voller Verlust', 'je Abschnitt', 'vorn', '24-26']).to_string(index=False), '']
            y = X[X.art == 'AUS'].copy(); y['st'] = np.where(y.vorst >= 4, '4+', y.vorst.astype(int).astype(str))
            zz = [(s_,) + m(y[y.st == s_], 'k3', bas) for s_ in ['0', '1', '2', '3', '4+'] if (y.st == s_).sum() >= 30]
            aus += ['    Ausbruch nach Zahl abgelehnter Vorstöße über die VAH seit dem Anker (Stopp 3 ATR)',
                    pd.DataFrame(zz, columns=['Vorstöße', 'n', 'Ø R', 'Median', 'voller Verlust', 'je Abschnitt', 'vorn', '24-26']).to_string(index=False), '']
    open('einstieg64_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    auswerten() if sys.argv[1] == 'auswerten' else lauf(int(sys.argv[1]))
