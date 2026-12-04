"""Gruppe 3 und 4 der Inventur im heutigen Maß, Teil 2 (einstieg34.py, 04.12.2026): die Bausteine, die die App am
01.12. an jedem Setup-Tag mit ihrem eigenen Code gerechnet hat (bausteine.py mit code2/, bausteine3.py mit code3/ –
App-genau, ohne Blick in die Zukunft), jetzt im heutigen Maß nachgerechnet: Kauf am Schluss des Setup-Tags, Stopp
3 ATR, Kronleuchter-Exit 8 ATR (≤ 250 T, gekappt 20), Ø R fest 70 T (gekappt 10), Treffer +30 % vor −10 % in 120 T.
Setups: Aufbruch, Fortsetzung, Rücktest (die alten Setups; ihre Tage sind die Stichprobe). Vergleich: dieselben
Setup-Tage ohne den Baustein. vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kron).
Bausteine: Jahreszeit des Zirkels (1–4, jung) · Halt 🏰 🌊 ⛈️ 🌱 · Lage im Notizbuch 🟢 🟡 🔴 · Fundament (Zahlen-Ampel)
· Zirkel ✓/✗ · RS am Hoch · 🦈 RS vor dem Kurs · RS am Tief · Momentum oben/unten · Stärke in der Schwäche (Katalog,
Distributionstage) · Einquetschung (alt, neu) · Volumen-Knoten voraus · altes Hoch voraus.
Umfeld: alle Titel · Gelände steigt.
Aufruf: python3 einstieg34.py rechnen → ein34.pkl ; python3 einstieg34.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import vcp_zone
import einstieg31 as e31
from einstieg33 import r_fest


def rechnen():
    C, V, spy = kr.matrizen()
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    zeilen = []
    for f in sorted(glob.glob(H + '/bausteine3/*.csv')):
        tk = os.path.basename(f)[:-4]
        try:
            b3 = pd.read_csv(f, parse_dates=['tag'])
            p1 = H + f'/bausteine/{tk}.csv'
            b1 = pd.read_csv(p1, parse_dates=['tag']) if os.path.exists(p1) else None
            if not len(b3) or not os.path.exists(f'{H}/kurse/{tk}.csv'):
                continue
            df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            o, l, c = (df[k].to_numpy(float) for k in ('Open', 'Low', 'Close'))
            atr = vcp_zone.atr(df).to_numpy(float); tr = e31.treffer(c); n = len(df)
            gel = GEL.reindex(df.index).fillna(False).to_numpy(bool)
            b = b3.merge(b1, on=['tag', 'setup'], how='left') if b1 is not None else b3
            b = b.drop_duplicates(['tag', 'setup'])
            for _, z in b.iterrows():
                t = pd.Timestamp(z['tag'])
                if t not in df.index:
                    continue
                s = int(df.index.get_loc(t))
                if s + 122 >= n or not atr[s] > 0 or pd.Timestamp('2020-02-15') <= t <= pd.Timestamp('2020-05-31'):
                    continue
                ein, st0 = c[s], c[s] - 3 * atr[s]
                d = z.to_dict(); d.update(tk=tk, gel=bool(gel[s]), treffer=tr[s], rk=e31.r_kron(o, l, c, atr, s, ein, st0),
                                          r70=r_fest(o, l, c, s, ein, st0, 70))
                zeilen.append(d)
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen), H + '/ein34.pkl')


def auswerten():
    D = pd.read_pickle(H + '/ein34.pkl').replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['abschn'] = e31.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20); D['k70'] = D.r70.clip(upper=10)
    wahr = lambda s: s.astype(str).str.lower().isin(['true', '1', '1.0'])     # noqa: E731
    gruppen = []
    for v in sorted(D.phase.dropna().unique()):
        gruppen.append((f'Jahreszeit {int(v) if v == v else v}', D.phase == v))
    for v in ('🏰', '🌊', '⛈️', '🌱'):
        gruppen.append((f'Halt {v}', D.halt.astype(str) == v))
    for v in ('🟢', '🟡', '🔴'):
        gruppen.append((f'Lage {v}', D.lage.astype(str) == v))
    for v in ('grün', 'gelb', 'rot', 'grau'):
        gruppen.append((f'Fundament {v}', D.fund.astype(str) == v))
    if 'zirkel' in D:
        gruppen += [('Zirkel ✓', D.zirkel.astype(str) == '✓'), ('Zirkel ✗', D.zirkel.astype(str) == '✗')]
        gruppen += [(k, wahr(D[s])) for k, s in (('RS am Hoch', 'rs_hoch'), ('🦈 RS vor dem Kurs', 'rs_vor_kurs'),
                                                   ('RS am Tief', 'rs_tief'), ('Momentum oben', 'mom_auf'),
                                                   ('Momentum unten', 'mom_ab'), ('Volumen-Knoten voraus', 'knoten_vor'),
                                                   ('altes Hoch voraus', 'althoch_vor'))]
        gruppen += [('Stärke in der Schwäche (Katalog)', pd.to_numeric(D.sis_katalog, errors='coerce') > 0),
                    ('Stärke in der Schwäche (Distributionstage)', pd.to_numeric(D.sis_dist, errors='coerce') > 0),
                    ('Einquetschung alt', D.einq_alt.notna() & (D.einq_alt.astype(str) != '')),
                    ('Einquetschung neu', D.einq_neu.notna() & (D.einq_neu.astype(str) != ''))]
    aus = ['Bausteine der App an den alten Setup-Tagen, heutiges Maß (einstieg34.py, 04.12.2026). Vergleich: dieselben '
           'Setup-Tage ohne den Baustein; vorn = Abschnitte (Kron) über „ohne“.']
    for um, m in (('alle Titel', D.index == D.index), ('Gelände steigt', D.gel)):
        X = D[m]; jb_all = X.groupby('abschn', observed=True).kk.mean()
        zz = [('alle Setup-Tage', len(X), round(X.treffer.mean() * 100, 1), round(X.k70.mean(), 2), round(X.kk.mean(), 2),
               ' / '.join(f'{x:+.2f}' for x in jb_all), np.nan)]
        for name, g in gruppen:
            g = g[m].fillna(False).astype(bool)
            d, o_ = X[g], X[~g]
            if len(d) < 50:
                continue
            je = d.groupby('abschn', observed=True).kk.mean(); jb = o_.groupby('abschn', observed=True).kk.mean()
            zz.append((name, len(d), round(d.treffer.mean() * 100, 1), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                       ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index) + f'  (ohne {o_.kk.mean():+.2f})',
                       int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))))
        aus.append(f'{um}\n' + pd.DataFrame(zz, columns=['Baustein', 'n', 'Treffer %', 'Ø R 70 T', 'Ø R Kron',
                                                         'je Abschnitt (ohne = Rest)', 'vorn']).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg34_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    rechnen() if sys.argv[1:] == ['rechnen'] else auswerten()
