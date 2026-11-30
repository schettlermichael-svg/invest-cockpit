"""Zukunftstest (30.11.2026): Kurse am SCHNITT abschneiden, neu rechnen, mit dem vollen Lauf vergleichen.
Was vor dem Schnitt liegt, darf sich nicht ändern – sonst hat eine Rechnung in die Zukunft geschaut."""
import os, sys, numpy as np, pandas as pd, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); IC = H + '/code'
sys.path[:0] = [H, IC + '/kern', IC + '/oberflaeche', IC + '/werkzeuge']
SCHNITT = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else '2023-01-03')
TITEL = sys.argv[2].split(',') if len(sys.argv) > 2 else ['AAPL', 'NVDA', 'HWM', 'XOM', 'JPM', 'CELH']
import messe, livermore
tmp = tempfile.mkdtemp()
# 1) Setups (messe.titel) auf abgeschnittenen Kursen
os.makedirs(tmp + '/kurse'); os.makedirs(tmp + '/signale')
for tk in TITEL:
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
    df[df.index <= SCHNITT].to_csv(f'{tmp}/kurse/{tk}.csv')
messe.H, messe.Z = tmp, tmp + '/signale'
abw = 0; zeilen = 0
for tk in TITEL:
    messe.titel(tk)
    a = pd.read_csv(f'{tmp}/signale/{tk}.csv', parse_dates=['tag'])
    b = pd.read_csv(f'{H}/signale/{tk}.csv', parse_dates=['tag'])
    b = b[b.tag <= SCHNITT]
    m = a.merge(b, on='tag', suffixes=('_k', '_v'))
    zeilen += len(m)
    for sp in ('setup', 'kante', 'phase', 'richtung', 'woche', 'pendel'):
        if sp + '_k' in m:
            x, y = m[sp + '_k'].astype(str), m[sp + '_v'].astype(str)
            d = (x != y).sum()
            if d:
                abw += d; print(f'  {tk} {sp}: {d} Abweichungen, z. B. {m.loc[x != y, "tag"].iloc[0]:%d.%m.%Y}')
print(f'Setups (messe): {zeilen} Tage verglichen, {abw} Abweichungen')
# 2) Livermores Notizbuch: Pivotal Points bis zum Schnitt
abw = 0
for tk in TITEL:
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    df = df[(df.Close > 0) & (df.High >= df.Low)]
    voll = livermore.notizbuch(df); kurz = livermore.notizbuch(df[df.index <= SCHNITT])
    n = int((df.index <= SCHNITT).sum()) - 1
    pv = sorted((p['tag'], round(p['preis'], 4)) for p in voll['pivotal'] if p['gesetzt_i'] <= n)
    pk = sorted((p['tag'], round(p['preis'], 4)) for p in kurz['pivotal'])
    if pv != pk:
        abw += 1; print(f'  {tk}: Pivotal Points weichen ab ({len(pv)} gegen {len(pk)})')
print(f'Notizbuch (gesetzt_i): {len(TITEL)} Titel, {abw} mit Abweichung')
# 3) Matrizen: RS-Tempo, Felder der Branchen (klassen.felder), Überhang
import klassen as kl
C, V, spy = kl.matrizen()
rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
g = dict(list(rv.groupby('branche').groups.items())[:25])
Fv = kl.felder(C, spy, g)
Ck, sk = C[C.index <= SCHNITT], spy[spy.index <= SCHNITT]
Fk = kl.felder(Ck, sk, g)
vg = Fv.loc[Fv.index <= SCHNITT].astype(str).values != Fk.astype(str).values
print(f'Felder der Branchen (25 Branchen): {vg.sum()} von {vg.size} Werten weichen ab')
rs = C.div(spy, axis=0); rsk = Ck.div(sk, axis=0)
tv = ((rs / rs.shift(20) - 1).rank(axis=1, pct=True) >= 0.9).loc[C.index <= SCHNITT]
tk_ = (rsk / rsk.shift(20) - 1).rank(axis=1, pct=True) >= 0.9
print(f'RS-Tempo: {int((tv.values != tk_.values).sum())} von {tv.size} Werten weichen ab')
import ueberhang as uh
abw = 0
for tk in TITEL:
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna(); df = df[(df.Close > 0) & (df.High >= df.Low)]
    a = uh.ueberhang(*(df[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume')))
    dk = df[df.index <= SCHNITT]; b = uh.ueberhang(*(dk[k].to_numpy(float) for k in ('High', 'Low', 'Close', 'Volume')))
    abw += int(np.nansum(np.abs(a[:len(b)] - b) > 1e-9))
print(f'Überhang: {abw} Abweichungen')
shutil.rmtree(tmp)
