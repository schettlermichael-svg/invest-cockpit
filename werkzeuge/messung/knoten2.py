"""Reaktion an AUFFÄLLIGEN Marken (Micky 30.11.2026: die Herde achtet auf das Sichtbare) – wie knoten.py, aber nur:
- hoch52 / tief52: 52-Wochen-Hoch und -Tief (252 Kerzen bis zum Tag)
- rekord / boden_alt: höchstes Hoch bzw. tiefstes Tief seit Datenbeginn (bis 10 Jahre, bis zum Tag)
- rund: runde Zahl (Schritt = halbe Zehnerpotenz des Kurses: bei 150 $ also 50er, bei 40 $ 5er)
- mehrfach: mindestens 2 Pivotal Points (Notizbuch, eingetragen bis zum Tag, 3 Jahre) binnen 0,5 ATR – eine Marke,
  die schon mehrmals gehalten hat
Kontrolle: beliebiges Niveau auf derselben Seite, 0,5–3 ATR, nicht näher als 0,5 ATR an einer auffälligen Marke oder
einem Pivotal Point. Aufruf: KERNE=4 python3 knoten2.py → knoten2/<TK>.csv ; python3 knoten2.py auswerten"""
import sys, os, time, glob, math, numpy as np, pandas as pd
import knoten as k1
H = k1.H
Z = H + '/knoten2'
GRUPPEN = ('hoch52', 'tief52', 'rekord', 'boden_alt', 'rund', 'mehrfach')


def _marken(i, h, l, c, a, piv):
    aus = [(float(h[max(0, i - 251):i + 1].max()), 'hoch52'), (float(l[max(0, i - 251):i + 1].min()), 'tief52'),
           (float(h[:i + 1].max()), 'rekord'), (float(l[:i + 1].min()), 'boden_alt')]
    k = c[i]
    schritt = 10 ** math.floor(math.log10(k)) / 2 if k > 0 else 1
    n = math.floor(k / schritt)
    aus += [(float(m * schritt), 'rund') for m in (n - 1, n, n + 1, n + 2) if m > 0]
    p_ = sorted(piv)
    j = 0
    while j < len(p_):                                   # Häufungen von Pivotal Points binnen 0,5 ATR
        g = [p_[j]]
        while j + 1 < len(p_) and p_[j + 1] - g[0] <= 0.5 * a:
            j += 1
            g.append(p_[j])
        if len(g) >= 2:
            aus.append((float(np.mean(g)), 'mehrfach'))
        j += 1
    return aus


def titel(tk):
    import livermore, vcp_zone
    aus = f'{Z}/{tk}.csv'
    if os.path.exists(aus) and os.path.getsize(aus) > 10:
        return
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
    zeilen, rng = [], np.random.default_rng(abs(hash(tk)) % 2**32)
    nb = livermore.notizbuch(df) if len(df) >= k1.START + 40 else None
    if not nb:
        pd.DataFrame(zeilen).to_csv(aus, index=False); return
    c, h, l = df['Close'].to_numpy(float), df['High'].to_numpy(float), df['Low'].to_numpy(float)
    atr = vcp_zone.atr(df).to_numpy(float)
    gesehen = set()
    for i in range(k1.START, len(df) - 1, k1.SCHRITT):
        a, k = atr[i], c[i]
        if not a or a != a:
            continue
        piv = [p['preis'] for p in nb['pivotal'] if p['gesetzt_i'] <= i and i - p['i'] <= k1.FENSTER]
        m_ = _marken(i, h, l, c, a, piv)
        alle = [p for p, _ in m_] + piv
        for p, typ in m_:
            if not (k1.NAH * a < abs(p - k) <= k1.WEIT * a):
                continue
            sg = 1 if p > k else -1
            key = (typ, sg, round(p / (0.25 * a)))
            if key in gesehen:
                continue
            gesehen.add(key)
            kontrolle = None
            for _ in range(20):
                q = k + sg * rng.uniform(k1.NAH, k1.WEIT) * a
                if all(abs(q - x) > k1.LUECKE * a for x in alle):
                    kontrolle = q; break
            for preis, art in ((p, typ), (kontrolle, 'kontrolle_' + typ)):
                if preis is None:
                    continue
                r = k1._reaktion(c, h, l, i, preis, sg, a)
                if r:
                    zeilen.append(dict(tag=df.index[i], typ=art, seite='decke' if sg > 0 else 'boden',
                                       abstand=round(abs(preis - k) / a, 2), **r))
    pd.DataFrame(zeilen).to_csv(aus, index=False)


if __name__ == '__main__':
    if sys.argv[1:] == ['auswerten']:
        k1.Z = Z
        t = pd.concat([pd.read_csv(f) for f in glob.glob(Z + '/*.csv') if os.path.getsize(f) > 10], ignore_index=True)
        t['gruppe'] = t['typ'].str.replace('kontrolle_', '')
        t['art'] = np.where(t['typ'].str.startswith('kontrolle_'), 'Kontrolle', 'Marke')
        print(f'{len(t)} Berührungen · {t.tag.min()[:10]} bis {t.tag.max()[:10]}\n')
        for seite in ('decke', 'boden'):
            print(f'== {seite.upper()} (Kurs kommt von {"unten" if seite == "decke" else "oben"})')
            for g in GRUPPEN:
                for art in ('Marke', 'Kontrolle'):
                    x = t[(t.seite == seite) & (t.gruppe == g) & (t.art == art)]
                    if len(x) < 50:
                        continue
                    q = x.ergebnis.value_counts(normalize=True)
                    db = x[x.ergebnis == 'durchbruch']
                    e5 = db.mfe5.mean() / db.mae5.mean() if len(db) else float('nan')
                    e10 = db.mfe10.mean() / db.mae10.mean() if len(db) else float('nan')
                    print(f'  {g:9s} {art:9s} n={len(x):7d}  Abprall {q.get("abprall", 0)*100:5.1f} %  '
                          f'Durchbruch {q.get("durchbruch", 0)*100:5.1f} %  nach Durchbruch E5 {e5:.2f}  E10 {e10:.2f}')
            print()
        sys.exit()
    os.makedirs(Z, exist_ok=True)
    from multiprocessing import Pool
    tk = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/kurse/*.csv'))
    t0 = time.time()
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        for n, _ in enumerate(p.imap_unordered(titel, tk, chunksize=1), 1):
            if n % 20 == 0 or n == len(tk):
                print(n, 'von', len(tk), f'{(time.time()-t0)/60:.1f} min', flush=True)
    print('FERTIG', flush=True)
