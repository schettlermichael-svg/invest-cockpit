"""Kreuzungen nach unten als Short (einstieg43.py, 05.12.2026, Micky: „Ja, erst messen“ – Kreuzungen nach unten und im
Anflug als Short-Einstieg; was trägt, kommt auf die Seite Kreuzungen).

Short am Schluss des Signaltags, Stopp 3 ATR (ATR 14) darüber, Ausstieg am Stopp (oder schlechterer Eröffnung) oder am
Schluss nach 5 / 20 / 70 Tagen, dazu Kronleuchter gespiegelt (8 ATR über dem tiefsten Schluss, ≤ 250 T, gekappt 20);
R = Ergebnis ÷ Stoppabstand, fest gekappt bei 10 R. Wie einstieg16: Edge = vor „beliebiger Tag short“ in ≥ 3 von 4
Abschnitten UND Ø R über 0 (ein Short muss selbst verdienen, nicht nur weniger verlieren).
Zeichen (gespiegelt zu einstieg42): ✖ 50/200 nach unten heute · ↘ 50/200 naht von oben (≤ 10 T) · ✖ 100/350 heute ·
↘ 100/350 naht (≤ 10 T) · ✖ 10/40 W (≤ 4 Wochen) · ↘ 10/40 W naht (≤ 4 Wochen).
Sichten: alle Titel · Gelände steigt nicht (S&P 500 nicht über steigender 200er) · Rückzug-artig (RS-Linie fällt 20 T).
Aufruf: python3 einstieg43.py <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import vcp_zone
from einstieg40 import woche
from einstieg42 import kreuzungen as _kreuzungen


def kreuzungen(*a):
    k_, _, n_ = _kreuzungen(*a)
    return k_, n_

ZEICHEN = ['✖ 50/200 nach unten heute', '↘ 50/200 naht (≤ 10 T)', '✖ 100/350 nach unten heute', '↘ 100/350 naht (≤ 10 T)',
           '✖ 10/40 W nach unten (≤ 4 W)', '↘ 10/40 W naht (≤ 4 W)']
FRISTEN = (5, 20, 70)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    rs = C.div(spy, axis=0); faellt = (rs / rs.shift(20) - 1) < 0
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
            r52, n52 = kreuzungen(cs.rolling(200).mean(), cs.rolling(50).mean(), 10, 10, 5)       # gespiegelt: nach unten
            r13, n13 = kreuzungen(cs.rolling(350).mean(), cs.rolling(100).mean(), 10, 10, 5)
            w = woche(df); wc = w['Close']
            rw_, nw = kreuzungen(wc.rolling(40).mean(), wc.rolling(10).mean(), 1, 4, 2)
            rw4 = pd.Series(rw_).rolling(4, min_periods=1).max().to_numpy().astype(bool)
            pos = w.index.searchsorted(idx, side='right') - 1
            ZW = np.zeros((n, 2), bool); okp = pos >= 0
            ZW[okp] = np.vstack([rw4, nw]).T[pos[okp]]
            Z = np.vstack([r52, n52, r13, n13, ZW[:, 0], ZW[:, 1]]).T
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            fl = faellt[tk].reindex(idx).fillna(False).to_numpy(bool) if tk in faellt else np.zeros(n, bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona
            for s in np.nonzero(gueltig & (Z.any(axis=1) | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] + 3 * atr[s]
                rr = [e38.r_fest(o, l, c, s, ein, st0, N_, kurz=True)[0] for N_ in FRISTEN]
                zeilen.append((tk, idx[s], bool(i_[s] % 5 == 0), bool(gel[s]), bool(fl[s]),
                               int(np.packbits(Z[s], bitorder='little')[0]), *rr,
                               e38.r_kron(o, l, c, atr, s, ein, st0, kurz=True)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'gel', 'rs_faellt', 'zu', 'r5', 'r20', 'r70', 'rk']),
                 f'{H}/ein43_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein43_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag)
    for k in ('r5', 'r20', 'r70'):
        D[k] = D[k].clip(upper=10)
    D['rk'] = D.rk.clip(upper=20)
    zu = D.zu.to_numpy(np.int64)
    aus = [__doc__.split('\n')[0], '']
    for sicht, maske in (('alle Titel', np.ones(len(D), bool)), ('Gelände steigt nicht', ~D.gel.to_numpy()),
                         ('RS-Linie fällt (20 T)', D.rs_faellt.to_numpy())):
        basis = D[maske & D.zufall.to_numpy()]
        zz = []
        for nm, x in [('beliebiger Tag short', basis)] + [(nm, D[maske & (((zu >> b) & 1) == 1)]) for b, nm in enumerate(ZEICHEN)]:
            if len(x) < 100:
                zz.append((nm, len(x)) + (np.nan,) * 4 + ('', '', ''))
                continue
            je = x.groupby('abschn', observed=True).r20.mean(); jb = basis.groupby('abschn', observed=True).r20.mean()
            vorn = int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))
            urteil = '' if nm.startswith('beliebig') else ('trägt' if vorn >= 3 and x.r20.mean() > 0 else 'trägt nicht')
            zz.append((nm, len(x), round(x.r5.mean(), 2), round(x.r20.mean(), 2), round(x.r70.mean(), 2), round(x.rk.mean(), 2),
                       ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index), vorn if not nm.startswith('beliebig') else '',
                       urteil))
        aus.append(f'--- {sicht} ---\n' + pd.DataFrame(zz, columns=['Zeichen', 'n', 'Ø R 5 T', 'Ø R 20 T', 'Ø R 70 T',
                                                                     'Ø R Kronleuchter', '20 T je Abschnitt', 'vorn (von 4)',
                                                                     'Urteil (20 T)']).to_string(index=False))
    open(H + '/einstieg43_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
