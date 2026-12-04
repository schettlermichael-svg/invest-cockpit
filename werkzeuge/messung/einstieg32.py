"""Volumenprofil nach Dalton (einstieg32.py, 04.12.2026, Micky: „manche trader schwören extrem auf das volumenprofil …
ja, mach das“). Gemessen 30.11. (knoten.py) waren nur die Knoten als Decke/Boden (ohne Unterschied zum Zufallspreis);
hier die Wertzone (VAH, VAL, 70 %) und der POC mit drei Regeln von Dalton. Ebene Tag, 10 Jahre, alle Titel.

Profil wie in der App (tiefe.profil: Volumen jeder Tageskerze gleichmäßig über ihre Spanne, Stufe tiefe.stufe, Wertzone
70 % vom POC nach außen) in drei Fassungen – je Fassung eine eigene Zeile:
  P20  zusammengesetztes Profil der letzten 20 Tage
  P60  der letzten 60 Tage
  PL   ab dem letzten Pivotal Point unten (Livermores Notizbuch, eingetragen bis zum Tag) – so rechnet die App, wenn
       keine Spanne steht; mit Spanne beginnt sie am Beginn der Spanne (hier nicht nachgebaut)
Das Profil wird an jedem 5. Tag neu gerechnet (Tag k, nur Kerzen bis k) und gilt für die Tage k+1 … k+5 (Technik).
Regeln (Kauf am Schluss des Signaltags, Stopp 3 ATR):
  R1 Akzeptanz über VAH: zwei Schlusskurse über VAH, davor einer darin (Dalton: Akzeptanz = Zeit über dem Wert).
     Dazu zum Vergleich R1a: erster Schluss über VAH (Ausbruch ohne Akzeptanz).
  R2 80-%-Regel, Tagesfassung: Eröffnung unter VAL, Schluss wieder in der Wertzone → erreicht der Kurs binnen 5 Tagen
     VAH (die andere Seite)? Kontrolle: Tage mit Eröffnung und Schluss in der Wertzone, Schluss im selben Abstand zu VAH
     (± ¼ der Wertzone). Gespiegelt (Eröffnung über VAH, zurück in die Zone → VAL binnen 5 Tagen) nur als Quote.
  R3 Rücksetzer im Aufwärtstrend (Schluss über der steigenden 50er): Tief berührt POC bzw. VAL, Schluss darüber.
Ergebnis: Ø R Kronleuchter-Exit 8 ATR (≤ 250 T, gekappt 20) und Ø R fest 20 T (gekappt 10), Treffer = +30 % in 120 T.
vor −10 %; Vergleich beliebiger Tag (jeder Tag k) bzw. beliebiger Tag im Aufwärtstrend. vorn = 4 Abschnitte (Kron).
Aufruf: python3 einstieg32.py <teil 0–3> → ein32_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import tiefe, livermore, vcp_zone
import einstieg31 as e31

SCHRITT, GILT, TRAVERSE = 5, 5, 5
FASSUNGEN = ('P20', 'P60', 'PL')


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    zeilen, quoten = [], []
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
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            atr = vcp_zone.atr(df).to_numpy(float)
            m50 = pd.Series(c).rolling(50).mean().to_numpy()
            auf = (c > m50) & (m50 > np.r_[np.full(10, np.nan), m50[:-10]])
            tr = e31.treffer(c)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            nb = livermore.notizbuch(df)
            tiefs = sorted((p_['gesetzt_i'], p_['i']) for p_ in (nb or {}).get('pivotal', []) if p_['art'] == 'tief')
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            for k in range(360, n - 130, SCHRITT):
                if corona[k] or not atr[k] > 0:
                    continue
                schritt = tiefe.stufe(float(c[k]))
                ab_l = max([i_ for g_, i_ in tiefs if g_ <= k] or [k - 59])
                for fs, a0 in (('P20', k - 19), ('P60', k - 59), ('PL', max(min(ab_l, k - 19), k - 251))):
                    pr = tiefe.profil(h[a0:k + 1], l[a0:k + 1], v[a0:k + 1], schritt)
                    vah, val, poc = pr['vah'], pr['val'], pr['poc']
                    breite = vah - val
                    if not breite > 0:
                        continue
                    for i in range(k + 1, min(k + 1 + GILT, n - 130)):
                        sig = []
                        if c[i] > vah and c[i - 1] > vah and c[i - 2] <= vah:
                            sig.append('R1 Akzeptanz über VAH')
                        if c[i] > vah and c[i - 1] <= vah:
                            sig.append('R1a erster Schluss über VAH')
                        if o[i] < val <= c[i] <= vah:
                            sig.append('R2 80 %: unter VAL eröffnet, zurück')
                        if auf[i] and l[i] <= poc < c[i]:
                            sig.append('R3 Rücksetzer auf POC')
                        if auf[i] and l[i] <= val < c[i]:
                            sig.append('R3 Rücksetzer auf VAL')
                        zuf = i == k + 1
                        if not sig and not zuf:
                            continue
                        ein, st0 = c[i], c[i] - 3 * atr[i]
                        rk = e31.r_kron(o, l, c, atr, i, ein, st0); r20 = r_fest(o, l, c, i, ein, st0, 20)
                        for s_ in sig + (['beliebiger Tag'] if zuf else []) + (['beliebiger Tag im Aufwärtstrend'] if zuf and auf[i] else []):
                            zeilen.append((tk, idx[i], fs, s_, bool(gel[i]), tr[i], rk, r20))
                        # R2-Quote: erreicht der Kurs binnen 5 Tagen die andere Seite?
                        wh = h[i + 1:i + 1 + TRAVERSE].max(); wl = l[i + 1:i + 1 + TRAVERSE].min()
                        lage = (vah - c[i]) / breite
                        if o[i] < val <= c[i] <= vah:
                            quoten.append((fs, 'unter VAL eröffnet, zurück → VAH', bool(wh >= vah), lage))
                        elif o[i] > vah >= c[i] >= val:
                            quoten.append((fs, 'über VAH eröffnet, zurück → VAL', bool(wl <= val), (c[i] - val) / breite))
                        elif val <= o[i] <= vah and val <= c[i] <= vah:
                            quoten.append((fs, 'Kontrolle in der Zone → VAH', bool(wh >= vah), lage))
                            quoten.append((fs, 'Kontrolle in der Zone → VAL', bool(wl <= val), (c[i] - val) / breite))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(zeilen, columns=['tk', 'tag', 'fassung', 'regel', 'gel', 'treffer', 'rk', 'r20']),
                  pd.DataFrame(quoten, columns=['fassung', 'fall', 'erreicht', 'abstand'])), f'{H}/ein32_teil{teil}.pkl')


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein32_teil[0-3].pkl'))]
    D = pd.concat([t[0] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk', 'r20'])
    Q = pd.concat([t[1] for t in T], ignore_index=True)
    D['abschn'] = e31.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20); D['k20'] = D.r20.clip(upper=10)
    aus = ['Volumenprofil nach Dalton (einstieg32.py, 04.12.2026) – Kauf am Schluss, Stopp 3 ATR. vorn = Abschnitte '
           '17-19 / 20-21 / 22-23 / 24-26 (Kron) über der Vergleichszeile (R3: beliebiger Tag im Aufwärtstrend).']
    for um, m in (('alle Titel', D.index == D.index), ('Gelände steigt', D.gel)):
        for fs in FASSUNGEN:
            X = D[m & (D.fassung == fs)]
            zz = []
            for rg in ['beliebiger Tag', 'beliebiger Tag im Aufwärtstrend', 'R1 Akzeptanz über VAH', 'R1a erster Schluss über VAH',
                       'R2 80 %: unter VAL eröffnet, zurück', 'R3 Rücksetzer auf POC', 'R3 Rücksetzer auf VAL']:
                d = X[X.regel == rg]
                b = X[X.regel == ('beliebiger Tag im Aufwärtstrend' if rg.startswith('R3') else 'beliebiger Tag')]
                if len(d) < 50:
                    continue
                je = d.groupby('abschn', observed=True).kk.mean(); jb = b.groupby('abschn', observed=True).kk.mean()
                zz.append((rg, len(d), round(d.treffer.mean() * 100, 1), round(d.k20.mean(), 2), round(d.kk.mean(), 2),
                           ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                           int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)) if not rg.startswith('beliebiger') else np.nan))
            aus.append(f'{um} · {fs}\n' + pd.DataFrame(zz, columns=['Regel', 'n', 'Treffer %', 'Ø R 20 T', 'Ø R Kron',
                                                                    'je Abschnitt', 'vorn']).to_string(index=False))
    zz = []
    for fs in FASSUNGEN:
        q = Q[Q.fassung == fs]
        for fall, kontr in (('unter VAL eröffnet, zurück → VAH', 'Kontrolle in der Zone → VAH'),
                            ('über VAH eröffnet, zurück → VAL', 'Kontrolle in der Zone → VAL')):
            a_ = q[q.fall == fall]; k_ = q[q.fall == kontr]
            # Kontrolle im selben Abstand: je Viertel der Zone gewichtet wie die Fälle
            bins = np.clip((a_.abstand * 4).astype(int), 0, 3); kb = np.clip((k_.abstand * 4).astype(int), 0, 3)
            gew = bins.value_counts(normalize=True)
            kq = sum(gew.get(b_, 0) * k_[kb == b_].erreicht.mean() for b_ in range(4) if (kb == b_).any())
            zz.append((fs, fall, len(a_), round(a_.erreicht.mean() * 100, 1), round(kq * 100, 1)))
    aus.append('R2 · 80-%-Regel: erreicht der Kurs binnen 5 Tagen die andere Seite der Wertzone? (Kontrolle: Tag in der '
               'Zone, gleicher Abstand)\n' + pd.DataFrame(zz, columns=['Fassung', 'Fall', 'n', 'erreicht %',
                                                                    'Kontrolle %']).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg32_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
