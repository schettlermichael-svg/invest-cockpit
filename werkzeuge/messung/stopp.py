"""Wie tief ist der normale Rücksetzer? (Faith Kap. 5, Micky 29.11.2026: Stopp nach der Schwankungsbreite.)
Je Setup (mit Tor Richtung ✓): Einstieg zum Schluss des Signaltags, ATR am Signaltag. Ein Stopp k ATR gegen den
Einstieg greift bei einem SCHLUSS jenseits (wie in der App). Ziel: Hoch (Short: Tief) +3 ATR innerhalb von 50 Tagen.
Ausgabe je k: Anteil gestoppt · Anteil der Signale, die ihr Ziel später erreicht hätten, aber vorher gestoppt wurden
(„gute Trades verloren“) · Anteil, die das Ziel zuerst erreichten."""
import os, sys, glob, pickle, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
KS, ZIEL, TAGE = (1.0, 1.5, 2.0, 2.5, 3.0), 3.0, 50
SEITE = {'fortsetzung': 1, 'aufbruch': 1, 'ruecktest': 1, 'abbruch': -1, 'abwaerts': -1}
erg = {}
FS = sorted(glob.glob(H + '/signale/*.csv'))
TEIL = len(sys.argv) > 2
for f in (FS[int(sys.argv[1]):int(sys.argv[2])] if TEIL else []):
    tk = os.path.basename(f)[:-4]
    try:
        sg = pd.read_csv(f, parse_dates=['tag'])
    except Exception:
        continue
    if 'setup' not in sg: continue
    sg = sg[sg['setup'].notna() & (sg['atr'] > 0)]
    if os.environ.get('NUR'):                         # nur Signale mit einem Baustein (Stufe 2), z. B. NUR=rang
        bp = f'{H}/bausteine/{tk}.csv'
        if not os.path.exists(bp) or os.path.getsize(bp) <= 10: continue
        bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
        sg = sg.merge(bs, on='tag', how='left')
        lang = sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])
        if os.environ['NUR'] == 'rang':
            sg = sg[(lang & (sg['rang'] >= 70)) | (~lang & (sg['rang'] <= 30))]
        else:
            sg = sg[(lang & (sg['mom_auf'] == True)) | (~lang & (sg['mom_ab'] == True))]
    if not len(sg): continue
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    C, Hi, Lo = (df[k].to_numpy(float) for k in ('Close', 'High', 'Low'))
    pos = df.index.get_indexer(sg['tag'])
    for (_, s), i in zip(sg.iterrows(), pos):
        if i < 0 or i + TAGE >= len(df): continue
        r = SEITE[s['setup']]
        if {1: 'auf', -1: 'ab'}[r] != s['richtung']: continue
        e, a = C[i], s['atr']
        gut = (Hi[i+1:i+1+TAGE] - e) / a if r > 0 else (e - Lo[i+1:i+1+TAGE]) / a
        schl = (e - C[i+1:i+1+TAGE]) / a if r > 0 else (C[i+1:i+1+TAGE] - e) / a
        t_ziel = np.argmax(gut >= ZIEL) if (gut >= ZIEL).any() else None
        z = erg.setdefault(s['setup'], {'n': 0, **{k: [0, 0, 0] for k in KS}})
        z['n'] += 1
        for k in KS:
            t_st = np.argmax(schl >= k) if (schl >= k).any() else None
            if t_st is not None and (t_ziel is None or t_st < t_ziel):
                z[k][0] += 1
                if t_ziel is not None: z[k][1] += 1
            elif t_ziel is not None:
                z[k][2] += 1
if TEIL:
    os.makedirs(H + '/' + os.environ.get('ST', 'stopp_teile'), exist_ok=True); pickle.dump(erg, open(H + '/' + os.environ.get('ST', 'stopp_teile') + f'/{int(sys.argv[1]):05d}.pkl', 'wb')); sys.exit()
for fp in sorted(glob.glob(H + '/' + os.environ.get('ST', 'stopp_teile') + '/*.pkl')):
    for nm, z in pickle.load(open(fp, 'rb')).items():
        e = erg.setdefault(nm, {'n': 0, **{k: [0, 0, 0] for k in KS}}); e['n'] += z['n']
        for k in KS: e[k] = [x + y for x, y in zip(e[k], z[k])]
for nm, z in erg.items():
    n = z['n']
    print(f"{nm:12s} n={n:6d}  " + "  ".join(f"{k}ATR: gestoppt {100*z[k][0]/n:4.1f}% · gute verloren {100*z[k][1]/n:4.1f}% · Ziel zuerst {100*z[k][2]/n:4.1f}%" for k in KS))
