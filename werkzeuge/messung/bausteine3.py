"""Stufe 3 (01.12.2026, Micky: „mess das bitte“): an jedem Long-Setup-Tag (Aufbruch, Fortsetzung, Rücktest) ohne Blick
in die Zukunft, Code der App vom 01.12.2026 (code3/), 756 Kerzen bis zum Tag:
  lage   Livermores Notizbuch des Titels (livermore.notizbuch → lage): 🟢 Vormarsch · 🟡 Gefechtspause · 🔴 Rückzug (Tag)
  phase  Jahreszeit des Zirkels 1–4 (zeichen.fuer_titel → zirkel; Woche)
  halt   🏰 / 🌊 / ⛈️ / 🌱 (zeichen.halt)
  fund   Fundament-Ampel nachgebildet wie rueckenwind._zahlen aus dem, was es damals gab: Quartalsgewinn, Beschleunigung,
         Überraschung, drei Jahresgewinne (gewinne, Meldetag = Index) und Umsatz, Marge (sec_lang, nur gemeldet ≤ Tag);
         ohne Schätzungen, Eigenkapitalrendite und Institutionen (keine alten Stände).
Aufruf: KERNE=4 python3 bausteine3.py  (überspringt Fertiges) → bausteine3/<TK>.csv"""
import sys, os, glob, io, json, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H + '/code3/kern', H + '/code3/oberflaeche', H + '/code3/werkzeuge']
Z = H + '/bausteine3'; FENSTER = 756; FU = H + '/../InvestCockpit/daten'
SPY = None


def start(spy):
    global SPY
    SPY = spy


def fund_ampel(gew, sec, tag):
    import fundament, rueckenwind as rw
    g = gew[gew.index <= tag]
    s = sec[sec['gemeldet'] <= tag].set_index('ende')[['umsatz', 'nettogewinn']] if sec is not None else None
    if len(g) < 5:
        return 'grau'
    pk = {'q': fundament.quartalsgewinn(g), 'b': fundament.beschleunigung(g), 'u': fundament.umsatz(s),
          'm': fundament.marge(s), 'ue': fundament.ueberraschung(g), 'j': tuple(rw._jahre(g))}
    rot = sum(1 for a, _ in pk.values() if a == 'rot')
    q, bes, ums = pk['q'][0], pk['b'][0], pk['u'][0]
    if q == 'grau' and ums == 'grau':
        return 'grau'
    if q == 'grün' and 'grün' in (bes, ums) and rot <= rw.ROT_ERLAUBT:
        return 'grün'
    if q == 'rot' and ums == 'rot' or rot >= rw.ROT_PUNKTE:
        return 'rot'
    return 'gelb'


def titel(tk):
    import zeichen, livermore
    aus = f'{Z}/{tk}.csv'
    if os.path.exists(aus) and os.path.getsize(aus) > 5:
        return
    zeilen = []
    try:
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
        sg = sg[sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])] if 'setup' in sg else sg.iloc[0:0]
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
        gew = sec = None
        fp = f'{FU}/fundament/{tk}.json'
        if os.path.exists(fp):
            gew = pd.read_json(io.StringIO(json.load(open(fp))['gewinne']), orient='split')
        sp = f'{FU}/sec_lang/{tk}.csv'
        if os.path.exists(sp):
            sec = pd.read_csv(sp, parse_dates=['ende', 'gemeldet'])
        for _, s in sg.iterrows():
            i = df.index.get_indexer([s['tag']])[0]
            if i < 260:
                continue
            d = df.iloc[max(0, i - FENSTER + 1):i + 1]
            idx = SPY[SPY.index <= d.index[-1]].iloc[-FENSTER:]
            r = {'tag': f"{s['tag']:%Y-%m-%d}", 'setup': s['setup']}
            try:
                nb = livermore.notizbuch(d)
                r['lage'] = livermore.lage(nb['spalte'])[0] if nb else None
            except Exception:  # noqa: BLE001
                r['lage'] = None
            try:
                k = zeichen.fuer_titel(tk, d, idx, mit_wertzone=False)
                zk = zeichen.zirkel(k) if k else None
                r['phase'] = zk['phase'] if zk else None
                r['halt'] = zeichen.halt(zk)[0] if zk else None
            except Exception:  # noqa: BLE001
                r['phase'] = r['halt'] = None
            try:
                r['fund'] = fund_ampel(gew, sec, s['tag']) if gew is not None else 'keine'
            except Exception:  # noqa: BLE001
                r['fund'] = 'fehler'
            zeilen.append(r)
    except Exception as e:  # noqa: BLE001
        print(tk, e, flush=True)
    pd.DataFrame(zeilen, columns=['tag', 'setup', 'lage', 'phase', 'halt', 'fund']).to_csv(aus + '.tmp', index=False)
    os.replace(aus + '.tmp', aus)


if __name__ == '__main__':
    os.makedirs(Z, exist_ok=True)
    from multiprocessing import Pool
    spy = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
    tks = sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/signale/*.csv'))
    rest = [t for t in tks if not os.path.exists(f'{Z}/{t}.csv')]
    print('offen', len(rest), flush=True)
    with Pool(int(os.environ.get('KERNE', 4)), initializer=start, initargs=(spy,)) as p:
        for n, _ in enumerate(p.imap_unordered(titel, rest, chunksize=1), 1):
            if n % 50 == 0:
                print(n, flush=True)
