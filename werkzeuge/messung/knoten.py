"""Reaktion an der Marke (Micky 30.11.2026, nach Osler 2000/2003): Halten Volumen-Knoten und alte Pivotal Points als
Decke und Boden, und läuft der Kurs nach ihrem Durchbruch schneller – jeweils gegen beliebige Preisniveaus im selben
Abstand (Kontrolle)?

Ohne Blick in die Zukunft: an jedem 5. Handelstag sieht die Messung nur die Kerzen bis dahin (756 Tage Fenster).
- Knoten: Volumenprofil ab Beginn der Spanne (zonen.basis, wie die App; ohne Spanne ab dem letzten Pivotal Point der
  Gegenseite), aus Tageskerzen geschätzt, Knoten nach zonen.profil_details.
- Pivotal Points: Livermores Notizbuch (eingetragen bis zum Tag), Hochs und Tiefs der letzten 756 Tage – über dem Kurs
  Decke, unter dem Kurs Boden (auch gefallene: Rollentausch).
- Marken 0,5–3 ATR vom Schluss; je Marke eine Kontrolle auf derselben Seite in zufälligem Abstand 0,5–3 ATR, nicht
  näher als 0,5 ATR an einer echten Marke.
Berührung binnen 20 Tagen, dann binnen 5 Tagen: Abprall (1 ATR zurück, bevor ein Schluss 0,25 ATR jenseits liegt)
oder Durchbruch (Schluss 0,25 ATR jenseits); nach dem Durchbruch MFE/MAE über 5 und 10 Tage in ATR.
Aufruf: KERNE=6 python3 knoten.py  →  knoten/<TK>.csv ;  python3 knoten.py auswerten"""
import sys, os, time, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); IC = H + '/code'
sys.path[:0] = [IC + '/kern', IC + '/oberflaeche', IC + '/werkzeuge']
Z = H + '/knoten'
FENSTER, START, SCHRITT, VOR, REAKT = 756, 260, 5, 20, 5
NAH, WEIT, LUECKE, JENSEITS, ZURUECK = 0.5, 3.0, 0.5, 0.25, 1.0


def _marken(d, i_abs, nb, c, a):
    """Echte Marken am Tag: [(preis, typ)]; typ knoten | hoch | tief."""
    import zonen, tiefe
    k, aus = float(d['Close'].iloc[-1]), []
    try:
        ba = zonen.basis(d)
        if ba['z'] is not None:
            ab = pd.Timestamp(ba['z']['start_t'])
        else:
            gef = (ba.get('jetzt') or {}).get('gefallen') == 'unten'          # wie zonen.lage: am Hoch ab dem
            art_ = 'hoch' if gef else 'tief'                                    # letzten Tief, gefallen ab dem Hoch
            pp = [p for p in (ba.get('nb') or {}).get('pivotal') or [] if p['art'] == art_]
            ab = pd.Timestamp(pp[-1]['tag']) if pp else d.index[-252]
        teil = d[d.index >= ab]
        if len(teil) >= 20:
            pr = zonen._doppel(teil, tiefe.stufe(k))
            aus += [(float(x), 'knoten') for x in zonen.profil_details(pr)['knoten']]
    except Exception:
        pass
    for p in nb['pivotal']:
        if p['gesetzt_i'] <= i_abs and i_abs - p['i'] <= FENSTER:
            aus.append((p['preis'], p['art']))
    return aus


def titel(tk):
    import livermore, vcp_zone
    aus = f'{Z}/{tk}.csv'
    if os.path.exists(aus) and os.path.getsize(aus) > 10:
        return
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
    zeilen, rng = [], np.random.default_rng(abs(hash(tk)) % 2**32)
    if len(df) < START + 40:
        pd.DataFrame(zeilen).to_csv(aus, index=False); return
    nb = livermore.notizbuch(df)
    if not nb:
        pd.DataFrame(zeilen).to_csv(aus, index=False); return
    c, h, l = df['Close'].to_numpy(float), df['High'].to_numpy(float), df['Low'].to_numpy(float)
    atr = vcp_zone.atr(df).to_numpy(float)
    gesehen = set()
    for i in range(START, len(df) - 1, SCHRITT):
        a, k = atr[i], c[i]
        if not a or a != a:
            continue
        d = df.iloc[max(0, i - FENSTER + 1):i + 1]
        m_ = _marken(d, i, nb, c, atr)
        alle = [p for p, _ in m_]                                   # Kontrolle fern von jeder echten Marke
        echt = [(p, t) for p, t in m_ if NAH * a < abs(p - k) <= WEIT * a]
        for p, typ in echt:
            sg = 1 if p > k else -1
            key = (typ, sg, round(p / (0.25 * a)))
            if key in gesehen:
                continue
            gesehen.add(key)
            kontrolle = None
            for _ in range(20):
                q = k + sg * rng.uniform(NAH, WEIT) * a
                if all(abs(q - x) > LUECKE * a for x in alle):
                    kontrolle = q; break
            for preis, art in ((p, typ), (kontrolle, 'kontrolle_' + typ)):
                if preis is None:
                    continue
                r = _reaktion(c, h, l, i, preis, sg, a)
                if r:
                    zeilen.append(dict(tag=df.index[i], typ=art, seite='decke' if sg > 0 else 'boden',
                                       abstand=round(abs(preis - k) / a, 2), **r))
    pd.DataFrame(zeilen).to_csv(aus, index=False)


def _reaktion(c, h, l, i, L, sg, a):
    n = len(c)
    u = next((j for j in range(i + 1, min(n, i + 1 + VOR)) if (h[j] >= L if sg > 0 else l[j] <= L)), None)
    if u is None:
        return None
    erg, b = 'offen', None
    for j in range(u, min(n, u + 1 + REAKT)):
        if sg * (c[j] - L) > JENSEITS * a:
            erg, b = 'durchbruch', j; break
        if j > u and (l[j] <= L - ZURUECK * a if sg > 0 else h[j] >= L + ZURUECK * a):
            erg = 'abprall'; break
    r = dict(ergebnis=erg, tage_bis=u - i)
    if b is not None:
        for m in (5, 10):
            e = min(n, b + 1 + m)
            if e - b - 1 < m:
                continue
            hh, ll = h[b + 1:e].max(), l[b + 1:e].min()
            r[f'mfe{m}'] = (hh - c[b]) / a if sg > 0 else (c[b] - ll) / a
            r[f'mae{m}'] = (c[b] - ll) / a if sg > 0 else (hh - c[b]) / a
    return r


def auswerten():
    t = pd.concat([pd.read_csv(f) for f in glob.glob(Z + '/*.csv') if os.path.getsize(f) > 10], ignore_index=True)
    t['gruppe'] = t['typ'].str.replace('kontrolle_', '')
    t['art'] = np.where(t['typ'].str.startswith('kontrolle_'), 'Kontrolle', 'Marke')
    print(f'{len(t)} Berührungen · {t.tag.min()[:10]} bis {t.tag.max()[:10]}\n')
    for seite in ('decke', 'boden'):
        print(f'== {seite.upper()} (Kurs kommt von {"unten" if seite == "decke" else "oben"})')
        for g in ('knoten', 'hoch', 'tief'):
            for art in ('Marke', 'Kontrolle'):
                x = t[(t.seite == seite) & (t.gruppe == g) & (t.art == art)]
                if len(x) < 50:
                    continue
                q = x.ergebnis.value_counts(normalize=True)
                db = x[x.ergebnis == 'durchbruch']
                e5 = db.mfe5.mean() / db.mae5.mean() if len(db) else float('nan')
                e10 = db.mfe10.mean() / db.mae10.mean() if len(db) else float('nan')
                print(f'  {g:7s} {art:9s} n={len(x):7d}  Abprall {q.get("abprall", 0)*100:5.1f} %  '
                      f'Durchbruch {q.get("durchbruch", 0)*100:5.1f} %  offen {q.get("offen", 0)*100:5.1f} %  '
                      f'nach Durchbruch E5 {e5:.2f}  E10 {e10:.2f}')
        print()


if __name__ == '__main__':
    if sys.argv[1:] == ['auswerten']:
        auswerten(); sys.exit()
    os.makedirs(Z, exist_ok=True)
    from multiprocessing import Pool
    tk = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/kurse/*.csv'))
    t0 = time.time()
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        for n, _ in enumerate(p.imap_unordered(titel, tk, chunksize=1), 1):
            if n % 20 == 0 or n == len(tk):
                print(n, 'von', len(tk), f'{(time.time()-t0)/60:.1f} min', flush=True)
    print('FERTIG', flush=True)
