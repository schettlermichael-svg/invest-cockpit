"""Stufe 2 der E-Messung: die Bausteine der Note an jedem Signaltag (Tag für Tag ohne Blick in die Zukunft, dieselben
756 Kerzen wie messe.py). Je Signal: Zirkel ✓/✗, RS am Hoch / vor dem Kurs, RS-Rang (IBD-Formel über das Revier des
Tages), Stärke in der Schwäche nach beiden Regeln (Katalog −1-%-Tage, O'Neils Distributionstage), Einquetschung in
beiden Fassungen (heute: ab Profil-Anker, Hochs ±2 %; neu: Drittel seit Beginn der Spanne, Hochs in der Kipp-Zone).
Ohne Zahlentermine (alte Stände fehlen): der Profil-Anker der heutigen Einquetschung fällt auf den Beginn der Balance."""
import sys, os, glob, time, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H + '/code2/kern', H + '/code2/oberflaeche', H + '/code2/werkzeuge']
import zeichen, zirkel, tiefe, vcp_zone, livermore, zonen, rs as rs_
FENSTER = 756
Z = H + '/bausteine'
ART = {'fortsetzung': 'ausbruch', 'aufbruch': 'ausbruch', 'ruecktest': 'ruecktest', 'abbruch': 'short', 'abwaerts': 'short'}
RANG = SPY = MOM = None


def rang_matrix():
    """RS-Rang 1–99 je Tag und Titel nach der IBD-Formel (rueckenwind._wert), über alle Titel des Reviers."""
    pfad = H + '/rang.pkl'
    if os.path.exists(pfad):
        return pd.read_pickle(pfad)
    C = pd.concat({os.path.basename(f)[:-4]: pd.read_csv(f, index_col=0, parse_dates=True)['Close']
                   for f in glob.glob(H + '/kurse/*.csv')}, axis=1).sort_index()
    Q = rs_.QUARTAL
    summe, gewicht = 0 * C.fillna(0), 0 * C.fillna(0)
    for k, w in ((1, .4), (2, .2), (3, .2), (4, .2)):
        q = C / C.shift(Q * k) - 1
        da = q.notna()
        summe, gewicht = summe + (w * q).where(da, 0), gewicht + w * da
    wert = (summe / gewicht.where(gewicht > 0)).where(C.notna())
    r = (wert.rank(axis=1, pct=True) * 98 + 1).round()
    r.to_pickle(pfad)
    return r


def momentum_matrix():
    """🚀 je Tag und Titel (rueckenwind: Rendite über 1, 3, 6 Monate, die besten 2 % des Reviers in einem Fenster);
    gespiegelt die schwächsten 2 % für Short → (auf, ab) als bool-Tabellen."""
    pfad = H + '/momentum.pkl'
    if os.path.exists(pfad):
        return pd.read_pickle(pfad)
    C = pd.concat({os.path.basename(f)[:-4]: pd.read_csv(f, index_col=0, parse_dates=True)['Close']
                   for f in glob.glob(H + '/kurse/*.csv')}, axis=1).sort_index()
    auf = ab = None
    for n in (22, 67, 126):
        r = C / C.shift(n) - 1
        o, u = r.ge(r.quantile(.98, axis=1), axis=0), r.le(r.quantile(.02, axis=1), axis=0)
        auf = o if auf is None else auf | o
        ab = u if ab is None else ab | u
    erg = (auf, ab)
    pd.to_pickle(erg, pfad)
    return erg


def start(rang, spy, mom=None):
    global RANG, SPY, MOM
    RANG, SPY, MOM = rang, spy, mom


def einq_neu(d, nb):
    z = vcp_zone.zone(d, nb)
    if not z.get('zone') or len(d) - z['start_i'] < 6:
        return None
    teil = d.iloc[z['start_i']:]
    ix = np.array_split(np.arange(len(teil)), 3)
    lo = [float(teil['Low'].iloc[x].min()) for x in ix]
    hi = [float(teil['High'].iloc[x].max()) for x in ix]
    a = float(vcp_zone.atr(d).iloc[-1]); c = float(d['Close'].iloc[-1])
    if lo[0] < lo[1] < lo[2] and min(hi) >= z['oben'] - a and c <= z['oben'] + a:
        return 1
    if hi[0] > hi[1] > hi[2] and max(lo) <= z['unten'] + a and c >= z['unten'] - a:
        return -1
    return None


def titel(tk):
    aus = f'{Z}/{tk}.csv'
    if os.path.exists(aus) and os.path.getsize(aus) > 10:
        return
    try:
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
    except Exception:                                   # leere Signaldatei (zu wenige Kerzen, z. B. AADX)
        open(aus, 'w').write('tag,setup\n')
        return
    sg = sg[sg['setup'].notna()] if 'setup' in sg else sg.iloc[0:0]
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
    zeilen = []
    for _, s in sg.iterrows():
        i = df.index.get_indexer([s['tag']])[0]
        if i < 0:
            continue
        d = df.iloc[max(0, i - FENSTER + 1):i + 1]
        idx = SPY[SPY.index <= d.index[-1]].iloc[-FENSTER:]
        r = dict(tag=s['tag'], setup=s['setup'])
        try:
            k = zeichen.fuer_titel(tk, d, idx, mit_wertzone=False)
            zk = zeichen.zirkel(k) if k else None
            ja, _ = zirkel.bestaetigt({'art': ART[s['setup']]}, zk)
            r['zirkel'] = '✓' if ja else '✗'
        except Exception as ex:
            r['zirkel'] = None; r['fehler'] = str(ex)[:60]
        try:
            h = rs_.hoch(d['Close'], idx)
            r['rs_hoch'] = bool(h and h['am_hoch']); r['rs_vor_kurs'] = bool(h and h['vor_kurs'])
            r['rs_tief'] = bool(h) and bool(rs_.linie(d['Close'], idx).iloc[-1] <= rs_.linie(d['Close'], idx).iloc[-252:].min() / rs_.RS_HOCH)
        except Exception:
            pass
        rg = RANG[tk].get(d.index[-1]) if tk in RANG else None
        r['rang'] = None if rg is None or rg != rg else int(rg)
        if MOM is not None and tk in MOM[0]:
            r['mom_auf'] = bool(MOM[0][tk].get(d.index[-1], False)); r['mom_ab'] = bool(MOM[1][tk].get(d.index[-1], False))
        try:
            gm = zeichen.tage_gegen_markt(d, idx)
            r['sis_katalog'] = 1 if any(x['seite'] == 'stärke' for x in gm) else -1 if any(x['seite'] == 'schwäche' for x in gm) else 0
            ss = tiefe.staerke_in_schwaeche(d, idx)
            r['sis_dist'] = None if not ss or not ss['n'] else (1 if ss['besser'] * 2 > ss['n'] else -1 if ss['besser'] == 0 else 0)
        except Exception:
            pass
        try:
            e = zeichen.einquetschung(d)
            r['einq_alt'] = None if not e else (1 if e['art'] == 'aufsteigend' else -1)
            r['einq_neu'] = einq_neu(d, livermore.notizbuch(d))
        except Exception:
            pass
        try:                                          # Weg voraus (3 ATR in Richtung des Setups, livermore.WEG_ATR)
            sg_ = 1 if s['setup'] in ('fortsetzung', 'aufbruch', 'ruecktest') else -1
            k_ = float(d['Close'].iloc[-1]); a_ = float(vcp_zone.atr(d).iloc[-1]); w_ = livermore.WEG_ATR * a_
            vor = lambda p: 0 < sg_ * (p - k_) <= w_
            teil = d.iloc[-252:]
            pr = zonen._doppel(teil, tiefe.stufe(k_))
            r['knoten_vor'] = any(vor(x) for x in zonen.profil_details(pr)['knoten'])
            nb_ = livermore.notizbuch(d); c_, aa = d['Close'].to_numpy(float), vcp_zone.atr(d).to_numpy(float)
            art = 'hoch' if sg_ > 0 else 'tief'
            r['althoch_vor'] = any(p_['art'] == art and vor(p_['preis']) and not livermore.steht(c_, aa, p_)
                                   for p_ in (nb_ or {}).get('pivotal', []))
        except Exception:
            pass
        zeilen.append(r)
    pd.DataFrame(zeilen).to_csv(aus, index=False)


if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(Z, exist_ok=True)
    spy = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)
    rang = rang_matrix()
    mom = momentum_matrix()
    tk = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/signale/*.csv'))
    t0 = time.time()
    with Pool(int(os.environ.get('KERNE', 4)), initializer=start, initargs=(rang, spy, mom)) as p:
        for n, _ in enumerate(p.imap_unordered(titel, tk, chunksize=1), 1):
            if n % 20 == 0 or n == len(tk):
                print(n, 'von', len(tk), f'{(time.time() - t0) / 60:.1f} min', flush=True)
    print('FERTIG', flush=True)
