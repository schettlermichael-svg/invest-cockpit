"""Was erkennt Trends? (einstieg31.py, 04.12.2026, Micky: „gehe mal alle charts von allen titeln durch und prüfe alles auf
trends. wie hätten diese anhand eines kanals, von zonen und gleitender durchschnitte erkannt werden können … dann wissen
wir ganz genau, was ins chart gehört“). Ebene Tag, 10 Jahre, alle Titel (Corona 15.02.–31.05.2020 ausgelassen).

1 · Früherkennung: große Läufe = Aufschwünge im Zickzack der Schlusskurse (Umkehr ab 25 %) mit mindestens +50 % vom
    Tief zum Hoch. Je Zeichen: Anteil der Läufe mit dem ersten Zeichen im ersten Drittel des Laufs (Kurs höchstens
    Tief + ⅓ des Wegs), Median der Stelle des ersten Zeichens (0 % = am Tief, 100 % = am Hoch), Anteil ohne Zeichen.
    Gesucht wird ab 10 Tagen vor dem Tief bis zum Hoch.
2 · Verlässlichkeit: je Zeichen jeder Tag, an dem es feuert – Treffer = +30 % innerhalb von 120 Tagen, bevor der Schluss
    10 % unter den Kauf fällt; Ø R mit Kronleuchter-Exit 8 ATR (Stopp 3 ATR, ≤ 250 T, gekappt 20); Zeichen je Titel und
    Jahr. Vergleich: beliebiger Tag (jeder 5.). Umfeld: alle Titel · Gelände steigt (S&P über steigender 200er).
    vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kron) über dem beliebigen Tag.
Zeichen (feuert am ersten Tag, an dem es gilt, nach mindestens 10 Tagen ohne):
  Durchschnitte: Schluss über die 50er · 50er dreht nach oben · 50er kreuzt 200er · 100er kreuzt 350er · Trendvorlage
    (Kurs > 50 > 150 > 200, 200er steigt seit 20 T., ≥ 30 % über dem Jahrestief, ≤ 25 % unter dem Jahreshoch)
  Kanal: Ausbruch über das 20-Tage-Hoch · über das 55-Tage-Hoch (Turtle) · über den ATR-Kanal (20er + 2 ATR) ·
    52-Wochen-Schlusshoch (jedes)
  Zonen: Schluss über der Spanne der letzten 60 Tage nach Enge (Spanne 60 T. ≤ 25 %)
  unsere Einstiege: E1 E2 E3 E4 E5 E6 (einstieg.verlauf)
Aufruf: python3 einstieg31.py <teil 0–3> → ein31_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

LAUF, UMKEHR, VOR, KRON, MAX_T, PAUSE = 0.50, 0.25, 10, 8.0, 250, 10
ZIEL, VERLUST, FRIST = 0.30, 0.10, 120
ZEICHEN = ['ü50', '50 dreht', '50×200', '100×350', 'Trendvorlage', 'Hoch 20', 'Hoch 55', 'ATR-Kanal', '52W-Hoch',
           'Spanne eng, Ausbruch', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6']


def zickzack_laeufe(c):
    """Aufschwünge (i_tief, i_hoch) im Zickzack der Schlusskurse (Umkehr ab UMKEHR) mit Gewinn ≥ LAUF."""
    aus, auf, tief, hoch = [], False, 0, 0
    for i in range(1, len(c)):
        if not auf:
            if c[i] < c[tief]:
                tief = i
            elif c[i] >= c[tief] * (1 + UMKEHR):
                auf, hoch = True, i
        else:
            if c[i] > c[hoch]:
                hoch = i
            elif c[i] <= c[hoch] * (1 - UMKEHR):
                if c[hoch] / c[tief] - 1 >= LAUF:
                    aus.append((tief, hoch))
                auf, tief = False, i
    if auf and c[hoch] / c[tief] - 1 >= LAUF:
        aus.append((tief, hoch))
    return aus


def erstes(b):
    """Zeichen nur am ersten Tag nach mindestens PAUSE Tagen ohne."""
    b = np.asarray(b, bool)
    vor = pd.Series(b).shift(1).rolling(PAUSE, min_periods=1).max().fillna(0).to_numpy().astype(bool)
    return b & ~vor


def r_kron(o, l, c, atr, s, ein, st0):
    n = len(c); W = min(MAX_T, n - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


def treffer(c):
    """Je Tag: +30 % innerhalb von 120 Tagen, bevor der Schluss 10 % unter den Kauf fällt → 1/0 (nan am Ende)."""
    n = len(c); aus = np.full(n, np.nan)
    if n <= FRIST + 1:
        return aus
    f = np.lib.stride_tricks.sliding_window_view(c[1:], FRIST)[: n - FRIST - 1] / c[: n - FRIST - 1, None]
    oben = f >= 1 + ZIEL; unten = f <= 1 - VERLUST
    io = np.where(oben.any(1), oben.argmax(1), FRIST + 1); iu = np.where(unten.any(1), unten.argmax(1), FRIST + 1)
    aus[: n - FRIST - 1] = (io < iu).astype(float)
    return aus


def zeichen(df, vl):
    o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
    cs = pd.Series(c)
    m = {g: cs.rolling(g).mean().to_numpy() for g in (20, 50, 100, 150, 200, 350)}
    atr = vcp_zone.atr(df).to_numpy(float)
    with np.errstate(invalid='ignore'):
        z = {'ü50': c > m[50], '50 dreht': m[50] > np.r_[np.full(5, np.nan), m[50][:-5]],
             '50×200': m[50] > m[200], '100×350': m[100] > m[350],
             'Trendvorlage': (c > m[50]) & (m[50] > m[150]) & (m[150] > m[200])
             & (m[200] > np.r_[np.full(20, np.nan), m[200][:-20]])
             & (c >= 1.3 * cs.rolling(252).min().to_numpy()) & (c >= 0.75 * cs.rolling(252).max().to_numpy()),
             'Hoch 20': c > pd.Series(h).rolling(20).max().shift(1).to_numpy(),
             'Hoch 55': c > cs.rolling(55).max().shift(1).to_numpy(),
             'ATR-Kanal': c > m[20] + 2 * atr,
             '52W-Hoch': c > cs.rolling(252).max().shift(1).to_numpy()}
        sp60 = (pd.Series(h).rolling(60).max().shift(1) / pd.Series(l).rolling(60).min().shift(1) - 1).to_numpy()
        z['Spanne eng, Ausbruch'] = (sp60 <= 0.25) & (c > pd.Series(h).rolling(60).max().shift(1).to_numpy())
    aus = {k: erstes(v) for k, v in z.items()}
    aus['52W-Hoch'] = z['52W-Hoch']                               # jedes Hoch (wie E4 ohne Pause)
    for k in ('e1', 'e2', 'e3', 'e4', 'e5', 'e6'):
        aus[k.upper()] = np.asarray(vl[k], bool)
    return aus, atr


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    laeufe, tage = [], []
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
            vl = ek.verlauf(df)
            z, atr = zeichen(df, vl)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            i_ = np.arange(n)
            for t0, t1 in zickzack_laeufe(c):
                if t0 < 360 or corona[t0:t1 + 1].any():
                    continue
                L, Hh = c[t0], c[t1]
                zeile = {'tk': tk, 'tag': idx[t0], 'gewinn': Hh / L - 1, 'tage': t1 - t0}
                for k in ZEICHEN:
                    w = np.nonzero(z[k][max(0, t0 - VOR):t1 + 1])[0]
                    zeile[k] = (c[max(0, t0 - VOR) + w[0]] - L) / (Hh - L) if len(w) else np.nan
                laeufe.append(zeile)
            tr = treffer(c)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            gueltig = (i_ >= 360) & (i_ + FRIST + 2 < n) & (atr > 0) & ~corona
            jeder = np.zeros(n, bool)
            for k in ZEICHEN:
                jeder |= z[k]
            zuf = i_ % 5 == 0
            for s in np.nonzero(gueltig & (jeder | zuf))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                tage.append((tk, idx[s], bool(gel[s]), bool(zuf[s]), tr[s], r_kron(o, l, c, atr, s, ein, st0),
                             *[bool(z[k][s]) for k in ZEICHEN]))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(laeufe), pd.DataFrame(tage, columns=['tk', 'tag', 'gel', 'zufall', 'treffer', 'rk'] + ZEICHEN)),
                 f'{H}/ein31_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein31_teil[0-3].pkl'))]
    LA = pd.concat([t[0] for t in T], ignore_index=True)
    D = pd.concat([t[1] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['abschn'] = abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    jahre = D.tag.dt.year.nunique(); titel = D.tk.nunique()
    aus = [f'Was erkennt Trends? (einstieg31.py, 04.12.2026) – {len(LA)} große Läufe (≥ +{LAUF * 100:.0f} %, Zickzack '
           f'{UMKEHR * 100:.0f} %) in {titel} Titeln; Median Gewinn {LA.gewinn.median() * 100:.0f} %, Median Dauer '
           f'{LA.tage.median():.0f} Tage.']
    zz = []
    for k in ZEICHEN:
        x = LA[k]
        zz.append((k, round((x <= 1 / 3).mean() * 100), round(x.median() * 100) if x.notna().any() else np.nan,
                   round(x.isna().mean() * 100)))
    aus.append('1 · Früherkennung (erstes Zeichen ab 10 Tagen vor dem Tief bis zum Hoch)\n' + pd.DataFrame(
        zz, columns=['Zeichen', 'im 1. Drittel %', 'Median Stelle %', 'ohne Zeichen %']).to_string(index=False))
    for um, m in (('alle Titel', D.index == D.index), ('Gelände steigt', D.gel)):
        b = D[m & D.zufall]
        jb = b.groupby('abschn', observed=True).kk.mean()
        zz = [('beliebiger Tag', len(b), np.nan, round(b.treffer.mean() * 100, 1), round(b.kk.mean(), 2),
               ' / '.join(f'{x:+.2f}' for x in jb), np.nan)]
        for k in ZEICHEN:
            d = D[m & D[k]]
            if len(d) < 50:
                continue
            je = d.groupby('abschn', observed=True).kk.mean()
            zz.append((k, len(d), round(len(d) / titel / jahre, 1), round(d.treffer.mean() * 100, 1), round(d.kk.mean(), 2),
                       ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                       int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))))
        aus.append(f'2 · Verlässlichkeit – {um} (Treffer = +30 % in 120 T. vor −10 %; Kron = Kronleuchter-Exit 8 ATR)\n'
                   + pd.DataFrame(zz, columns=['Zeichen', 'n', 'je Titel und Jahr', 'Treffer %', 'Ø R Kron',
                                               'je Abschnitt', 'vorn']).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg31_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
