"""Overhead Supply (Minervini; Grinblatt & Han 2005, capital gains overhang) – Messung 30.11.2026, Ebene Tag.
Überhang am Tag i = Anteil des Volumens der letzten 252 Tage, der ÜBER dem Schluss von i gehandelt wurde (Volumen
eines Tages gleichmäßig über seine Spanne Tief–Hoch verteilt). Kein Blick in die Zukunft.
E_N (Faith): Ø MGA ÷ Ø MUA über N Tage ab dem Schluss, in ATR des Signaltags; long.
Gruppen: Zufall long (jeder Tag) und die Long-Setups (Fortsetzung, Aufbruch, Rücktest) je Note A+/A/B wie in der App,
jeweils nach Überhang-Stufe. Nutzt signale/ und bausteine/ aus messe.py/bausteine.py.
Aufruf: KERNE=4 python3 ueberhang.py (wiederholbar, setzt fort) ; python3 ueberhang.py auswerten"""
import os, glob, sys, json, numpy as np, pandas as pd
from collections import defaultdict
H = os.path.dirname(os.path.abspath(__file__))
STUFEN = ((0, 10, 'Überhang 0–10 %'), (10, 30, 'Überhang 10–30 %'), (30, 50, 'Überhang 30–50 %'),
          (50, 101, 'Überhang über 50 %'))
NS, JAHR = (20, 50, 70), 252


def ueberhang(h, l, c, v):
    n, aus = len(c), np.full(len(c), np.nan)
    sp = np.maximum(h - l, 1e-12)
    for i in range(JAHR, n):
        hh, vv, sp_ = h[i - JAHR + 1:i + 1], v[i - JAHR + 1:i + 1], sp[i - JAHR + 1:i + 1]
        tot = vv.sum()
        if tot > 0:
            aus[i] = (vv * np.clip((hh - c[i]) / sp_, 0, 1)).sum() / tot * 100
    return aus


def _ja(x):
    return str(x).strip().lower() in ('true', '1', '1.0')


def titel(tk):
    ziel = f'{H}/ueberhang/{tk}.json'
    if os.path.exists(ziel) and os.path.getsize(ziel) > 1:
        return
    S = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0])    # MGA20, MUA20, MGA50, MUA50, MGA70, MUA70, n
    try:
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
        if 'atr' not in sg:
            json.dump({}, open(ziel, 'w')); return
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume'))
        n = len(c)
        uh = ueberhang(h, l, c, v)
        pos = df.index.get_indexer(sg['tag'])
        sg = sg[pos >= 0].assign(i=pos[pos >= 0])
        sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
        bp = f'{H}/bausteine/{tk}.csv'
        if os.path.exists(bp) and os.path.getsize(bp) > 10:
            bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
            sg = sg.merge(bs, on='tag', how='left')
        for _, r in sg.iterrows():
            i, a = int(r['i']), float(r['atr'])
            u = uh[i]
            if u != u:
                continue
            stufe = next(nm for lo, hi, nm in STUFEN if lo <= u < hi)
            gruppen = ['Zufall long']
            if r.get('setup') in ('fortsetzung', 'aufbruch', 'ruecktest'):
                rang = pd.to_numeric(r.get('rang'), errors='coerce')
                mom, vor = _ja(r.get('mom_auf')), _ja(r.get('rs_vor_kurs'))
                note = 'A+' if mom and rang >= 70 else 'A' if vor or rang >= 70 else 'B'
                gruppen += ['Setups long', f'Setups long · Note {note}']
            werte = []
            for N in NS:
                mga = max(h[i + 1:i + N + 1].max() - c[i], 0) / a
                mua = max(c[i] - l[i + 1:i + N + 1].min(), 0) / a
                werte += [mga, mua]
            for g in gruppen:
                for key in (f'{g} | {stufe}', f'{g} | alle'):
                    s = S[key]
                    for k in range(6):
                        s[k] += werte[k]
                    s[6] += 1
    except Exception as e:  # noqa: BLE001
        print(tk, e, flush=True)
    json.dump(dict(S), open(ziel + '.tmp', 'w'))
    os.replace(ziel + '.tmp', ziel)


# ── Teil 2 (30.11.2026): gegen den Zeitpunkt bereinigt. Hoher Überhang häuft sich nach Einbrüchen des ganzen Markts
# (2020, 2022), nach denen alles stieg – das verfälscht Teil 1. Darum je Tag ein Querschnitt: Drittel des Überhangs
# unter allen Titeln an DEMSELBEN Tag (wie Grinblatt & Han). Aufruf: python3 ueberhang.py roh ; … quer
def roh(tk):
    ziel = f'{H}/ueberhang_roh/{tk}.csv'
    if os.path.exists(ziel) and os.path.getsize(ziel) > 1:
        return
    zeilen = []
    try:
        sg = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
        df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
        df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
        h, l, c, v = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume'))
        n, uh = len(c), ueberhang(h, l, c, v)
        if 'atr' in sg:
            pos = df.index.get_indexer(sg['tag'])
            sg = sg[pos >= 0].assign(i=pos[pos >= 0])
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
            bp = f'{H}/bausteine/{tk}.csv'
            if os.path.exists(bp) and os.path.getsize(bp) > 10:
                bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
                sg = sg.merge(bs, on='tag', how='left')
            for j, r in enumerate(sg.itertuples(index=False)):
                d = r._asdict()
                i, a = int(d['i']), float(d['atr'])
                if uh[i] != uh[i]:
                    continue
                gr = []
                if j % 5 == 0:
                    gr.append('Zufall long')
                if d.get('setup') in ('fortsetzung', 'aufbruch', 'ruecktest'):
                    rang = pd.to_numeric(d.get('rang'), errors='coerce')
                    mom, vor = _ja(d.get('mom_auf')), _ja(d.get('rs_vor_kurs'))
                    gr.append('Note ' + ('A+' if mom and rang >= 70 else 'A' if vor or rang >= 70 else 'B'))
                if not gr:
                    continue
                w = []
                for N in NS:
                    w += [max(h[i + 1:i + N + 1].max() - c[i], 0) / a, max(c[i] - l[i + 1:i + N + 1].min(), 0) / a]
                for g in gr:
                    zeilen.append([d['tag'].strftime('%Y-%m-%d'), g, round(float(uh[i]), 2)] + [round(x, 4) for x in w])
    except Exception as e:  # noqa: BLE001
        print(tk, e, flush=True)
    pd.DataFrame(zeilen, columns=['tag', 'gruppe', 'uh', 'g20', 'u20', 'g50', 'u50', 'g70', 'u70']).to_csv(
        ziel + '.tmp', index=False)
    os.replace(ziel + '.tmp', ziel)


def quer():
    t = pd.concat([pd.read_csv(f) for f in glob.glob(H + '/ueberhang_roh/*.csv') if os.path.getsize(f) > 60],
                  ignore_index=True)
    z = t[t.gruppe == 'Zufall long']
    q = z.groupby('tag')['uh'].quantile([1 / 3, 2 / 3]).unstack()
    q = q[z.groupby('tag').size() >= 100]                                  # nur Tage mit breitem Querschnitt
    t = t.merge(q.rename(columns={1 / 3: 'q1', 2 / 3: 'q2'}), left_on='tag', right_index=True)
    t['drittel'] = np.where(t.uh <= t.q1, '1 wenig Überhang', np.where(t.uh <= t.q2, '2 mittel', '3 viel Überhang'))
    zeilen = []
    for g in ('Zufall long', 'Note A+', 'Note A', 'Note B'):
        for d_, x in t[t.gruppe == g].groupby('drittel'):
            zeilen.append(f'{g:12s} {d_:18s} n={len(x):8d}  Ø Überhang {x.uh.mean():5.1f} %  E20 {x.g20.sum()/x.u20.sum():.2f}'
                          f'  E50 {x.g50.sum()/x.u50.sum():.2f}  E70 {x.g70.sum()/x.u70.sum():.2f}')
    print('\n'.join(zeilen))
    open(H + '/ueberhang_quer_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')



if __name__ == '__main__' and sys.argv[1:2] in (['roh'], ['quer']):
    os.makedirs(H + '/ueberhang_roh', exist_ok=True)
    if sys.argv[1] == 'quer':
        quer(); sys.exit()
    from multiprocessing import Pool
    tk = sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/signale/*.csv'))
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        for n_, _ in enumerate(p.imap_unordered(roh, tk, chunksize=4), 1):
            if n_ % 200 == 0:
                print(n_, 'von', len(tk), flush=True)
    print('FERTIG', flush=True)
    sys.exit()

if __name__ == '__main__':
    os.makedirs(H + '/ueberhang', exist_ok=True)
    if sys.argv[1:] != ['auswerten']:
        from multiprocessing import Pool
        tk = sorted(os.path.basename(f)[:-4] for f in glob.glob(H + '/signale/*.csv'))
        with Pool(int(os.environ.get('KERNE', 4))) as p:
            for n_, _ in enumerate(p.imap_unordered(titel, tk, chunksize=4), 1):
                if n_ % 200 == 0:
                    print(n_, 'von', len(tk), flush=True)
        print('FERTIG', flush=True)
        sys.exit()
    T = defaultdict(lambda: np.zeros(7))
    for f in glob.glob(H + '/ueberhang/*.json'):
        for k, s in json.load(open(f)).items():
            T[k] += np.array(s)
    zeilen = []
    for k in sorted(T):
        s = T[k]
        zeilen.append(f'{k:52s} n={int(s[6]):8d}  E20 {s[0]/s[1]:.2f}  E50 {s[2]/s[3]:.2f}  E70 {s[4]/s[5]:.2f}')
    print('\n'.join(zeilen))
    open(H + '/ueberhang_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')
