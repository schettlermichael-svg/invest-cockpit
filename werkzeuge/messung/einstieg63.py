"""Tests der Kante vor dem Ausbruch (einstieg63.py, 11.12.2026, Micky: „ich habe das gefühl, dass durch das pendeln die
zonen erst aufgerieben werden müssen, um einen neuen ausbruch zu ermöglichen“ – „ja miss das mal. das gleiche auch für die
unterkante“).
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (dividendenbereinigte Tageskurse).
Balance = die letzten 40 Handelstage vor dem Tag. Oberkante = höchstes Hoch, Unterkante = tiefstes Tief dieser 40 Tage.
Ausbruch: erster Schluss über der Oberkante, die schon ≥ 15 Tage steht (sonst ist es ein laufender Trend, keine Balance).
Ausbruch nach unten gespiegelt. ATR = 14 Tage.
Gezählt in den 40 Tagen vor dem Ausbruch:
 A Berührungen der Kante: Hoch ≥ Oberkante − 0,5 ATR (unten: Tief ≤ Unterkante + 0,5 ATR); eine neue Berührung erst
   nach ≥ 3 Tagen außerhalb dieses Saums. Die erste Berührung ist die, die die Kante bildet.
 C Berührungen der anderen Kante (long: wie oft die Unterkante hielt; short: wie oft die Oberkante hielt).
 B Abgelehnte Vorstöße über die VAH (unten: unter die VAL) des Volumenprofils der 40 Tage (Volumen je Tag gleichmäßig
   von Tief bis Hoch verteilt, 60 Stufen, Wertzone 70 % um den POC): Hoch ≥ VAH und Schluss darunter; neue erst nach
   ≥ 3 Tagen ohne Vorstoß.
Long: Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20 R). Short gespiegelt; zusätzlich fest 20 T.
Gruppen: alle Titel und Rang ≥ 70 (RS-Rang am Tag). Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Housel: 24-26 Pflicht).
Aufruf: python3 einstieg63.py"""
import glob, os, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
import einstieg38 as e38

N, ALTER, SAUM, PAUSE, ATR_T, STOPP, KRON, MAX_T, KAPPE = 40, 15, 0.5, 3, 14, 3.0, 8.0, 250, 20.0
STUFEN, WERT = 60, 0.70


def atr(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.c_[h - l, np.abs(h - pc), np.abs(l - pc)], axis=1)
    return pd.Series(tr).rolling(ATR_T).mean().to_numpy()


def episoden(maske):
    k, aus = 0, PAUSE
    for m in maske:
        if m:
            if aus >= PAUSE:
                k += 1
            aus = 0
        else:
            aus += 1
    return k


def wertzone(h, l, v):
    lo, hi = l.min(), h.max()
    if not hi > lo:
        return np.nan, np.nan
    kanten = np.linspace(lo, hi, STUFEN + 1); mitte = (kanten[:-1] + kanten[1:]) / 2
    prof = np.zeros(STUFEN)
    for a, b, vv in zip(l, h, v):
        m = (mitte >= a) & (mitte <= b)
        if m.any() and vv > 0:
            prof[m] += vv / m.sum()
    if prof.sum() <= 0:
        return np.nan, np.nan
    p = int(prof.argmax()); u = o = p; s = prof[p]
    while s < WERT * prof.sum():
        lu = prof[u - 1] if u > 0 else -1; lo_ = prof[o + 1] if o < STUFEN - 1 else -1
        if lo_ >= lu:
            o += 1; s += prof[o]
        else:
            u -= 1; s += prof[u]
    return mitte[o], mitte[u]          # VAH, VAL


def r_kron(o, h, l, c, a, s, kurz):
    n = len(c); W = min(MAX_T, n - 1 - s)
    if W < 2:
        return np.nan
    ein = c[s]
    if kurz:
        st0 = ein + STOPP * a[s]
        lc = np.minimum.accumulate(c[s:s + W])
        stp = np.minimum(st0, np.minimum.accumulate(lc + KRON * a[s:s + W]))
        ber = h[s + 1:s + 1 + W] >= stp
        if ber.any():
            k = int(np.argmax(ber)); return (ein - max(o[s + 1 + k], stp[k])) / (st0 - ein)
        return (ein - c[s + W]) / (st0 - ein)
    st0 = ein - STOPP * a[s]
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * a[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber)); return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


def r_fest_kurz(o, h, c, a, s, T=20):
    if s + T >= len(c):
        return np.nan
    ein = c[s]; st = ein + STOPP * a[s]
    t_ = np.nonzero(h[s + 1:s + 1 + T] >= st)[0]
    if len(t_):
        return (ein - max(o[s + 1 + t_[0]], st)) / (st - ein)
    return (ein - c[s + T]) / (st - ein)


def titel(pfad, rang):
    d = pd.read_csv(pfad, index_col=0, parse_dates=True).dropna()
    d = d[(d.Close > 0) & (d.High >= d.Low)]
    if len(d) < 300:
        return []
    o, h, l, c, v = (d[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
    a = atr(h, l, c); tage = d.index; tk = os.path.basename(pfad)[:-4]
    Hf, Lf = fenster(h[:-1], N), fenster(l[:-1], N)          # Fenster i = Tage i … i+N−1, gilt für Tag i+N
    top, bot = Hf.max(1), Lf.min(1)
    alt_t = Hf[:, ::-1].argmax(1) + 1                         # Tage seit dem jüngsten Auftreten des Hochs
    alt_b = Lf[:, ::-1].argmin(1) + 1
    rg = rang.get(tk)
    zeilen = []
    for j in range(1, len(top)):
        t = j + N
        if t >= len(c) or not a[t] > 0:
            continue
        tag = tage[t]
        if pd.Timestamp('2020-02-15') <= tag <= pd.Timestamp('2020-05-31') or tag < pd.Timestamp('2017-01-01'):
            continue
        for kurz in (False, True):
            if not kurz:
                ok = c[t] > top[j] and c[t - 1] <= top[j - 1] and alt_t[j] >= ALTER
            else:
                ok = c[t] < bot[j] and c[t - 1] >= bot[j - 1] and alt_b[j] >= ALTER
            if not ok:
                continue
            w = slice(t - N, t); aa = a[t]
            if kurz:
                beruehr = episoden(l[w] <= bot[j] + SAUM * aa)
            else:
                beruehr = episoden(h[w] >= top[j] - SAUM * aa)
            vah, val = wertzone(h[w], l[w], v[w])
            if kurz:
                vorst = episoden((l[w] <= val) & (c[w] > val)) if val == val else -1
            else:
                vorst = episoden((h[w] >= vah) & (c[w] < vah)) if vah == vah else -1
            gegen = episoden(h[w] >= top[j] - SAUM * aa) if kurz else episoden(l[w] <= bot[j] + SAUM * aa)   # andere Kante
            rk = r_kron(o, h, l, c, a, t, kurz)
            r20 = r_fest_kurz(o, h, c, a, t) if kurz else np.nan
            r_ = np.nan
            if rg is not None:
                try:
                    r_ = rg.asof(tag)
                except Exception:  # noqa: BLE001
                    r_ = np.nan
            zeilen.append((tk, tag, kurz, beruehr, vorst, gegen, (top[j] - bot[j]) / aa, r_, rk, r20))
    return zeilen


def main():
    R = pd.read_pickle('rang.pkl')
    rang = {k: R[k].dropna() for k in R.columns}
    Z = []
    for p in sorted(glob.glob('kurse/*.csv')):
        Z += titel(p, rang)
    D = pd.DataFrame(Z, columns=['tk', 'tag', 'kurz', 'beruehr', 'vorst', 'gegen', 'hoehe', 'rang', 'rk', 'r20'])
    D.to_pickle('ein63.pkl')
    auswerten(D)


def stufe(x):
    return np.where(x >= 5, '5+', x.astype(int).astype(str))


def auswerten(D=None):
    if D is None:
        D = pd.read_pickle('ein63.pkl')
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']).copy()
    D['kk'] = D.rk.clip(upper=KAPPE); D['k20'] = D.r20.clip(upper=KAPPE); D['abschn'] = e38.abschnitt(D.tag)
    pd.set_option('display.width', 250)
    aus = [__doc__.split('\n')[0], '']

    def tafel(x, spalte, wert, titel_):
        x = x[x[spalte] >= 1].copy(); x['st'] = stufe(x[spalte])
        bas = x.groupby('abschn', observed=True)[wert].mean()
        zz = []
        for s_ in ['1', '2', '3', '4', '5+']:
            y = x[x.st == s_]
            if not len(y):
                continue
            je = y.groupby('abschn', observed=True)[wert].agg(['mean', 'size'])
            zz.append((s_, len(y), round(y[wert].mean(), 2), round(y[wert].median(), 2), f'{(y[wert] <= -0.9).mean():.0%}',
                       ' / '.join(f'{a_}: {m:+.2f} ({int(n)})' for a_, (m, n) in je.iterrows()),
                       int(sum(je['mean'].get(a_, np.nan) > bas.get(a_, np.nan) for a_ in je.index))))
        return [f'--- {titel_} (vorn = Abschnitte über allen Ausbrüchen derselben Seite) ---',
                pd.DataFrame(zz, columns=['Zahl', 'n', 'Ø R', 'Median R', 'voller Verlust', 'je Abschnitt Ø R (n)', 'vorn']).to_string(index=False), '']
    for kurz, seite in ((False, 'Oberkante → Ausbruch nach oben, long'), (True, 'Unterkante → Ausbruch nach unten, short')):
        X = D[D.kurz == kurz]
        aus.append(f'===== {seite}: n {len(X)}, Ø R Kronleuchter {X.kk.mean():+.2f}' +
                   (f', fest 20 T {X.k20.mean():+.2f}' if kurz else '') + ' =====')
        for grp, Y in (('alle Titel', X), ('Rang ≥ 70' if not kurz else 'Rang ≤ 30', X[X.rang >= 70] if not kurz else X[X.rang <= 30])):
            aus += tafel(Y, 'beruehr', 'kk', f'{grp} · A Berührungen der Kante · Kronleuchter')
            aus += tafel(Y, 'vorst', 'kk', f'{grp} · B abgelehnte Vorstöße über VAH/unter VAL · Kronleuchter')
            aus += tafel(Y, 'gegen', 'kk', f'{grp} · C Berührungen der ANDEREN Kante (long: Unterkante gehalten) · Kronleuchter')
            if kurz:
                aus += tafel(Y.dropna(subset=['k20']), 'beruehr', 'k20', f'{grp} · A Berührungen · fest 20 T')
                aus += tafel(Y.dropna(subset=['k20']), 'vorst', 'k20', f'{grp} · B Vorstöße · fest 20 T')
    open('einstieg63_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    import sys
    auswerten() if sys.argv[1:] == ['auswerten'] else main()
