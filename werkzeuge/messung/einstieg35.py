"""Gruppe 3 und 4 der Inventur im heutigen Maß, Teil 3 (einstieg35.py, 04.12.2026, Micky: „dann leg los“).
Die Zeichen, die nur mit den Funktionen der App selbst sauber zu rechnen sind – deshalb an jedem 20. Handelstag (für
alle Titel dieselben Tage) mit dem Kursstand bis zu diesem Tag (ohne Blick in die Zukunft):
  zeichen.relativ (Korrekturfenster nur nach dem Abstand des Index: ≥ 3 % unter dem Hoch der 60 Tage bzw. bis 45 Tage
    nach dem Tief – das Lagebild der App gibt es rückwirkend nicht): führt aus der Korrektur · hält im Bärenmarkt ·
    höheres Tief gegen den Index · Schwäche in der Stärke · RS-Linie am 52W-Tief · tieferes Hoch gegen den Index
  zeichen.rs_linie: RS steigt, Kurs gibt nach · RS höheres Tief bei tieferem Kurstief · gespiegelt
  zonen.basis: Fehlausbruch in den 10 Tagen davor · Rücktest · Decke der Gefangenen über dem Kurs (≤ 3 ATR)
  livermore.gruppen: 🛡 Boden mit Abprall höchstens 1 ATR unter dem Kurs · 🛡 Decke mit Abprall höchstens 1 ATR darüber
  Key Price (livermore.key_price, Schwester = Titel derselben Branche mit dem höchsten Rang an diesem Tag):
    bestätigt (gleicher Trend im Notizbuch) · nicht bestätigt
  RS gegen den Sektor (Kurs ÷ Sektor-ETF): steigt in 20 Tagen · am 52W-Hoch
  Überhang (Anteil des Volumens der 252 Tage über dem Schluss, tiefe.profil): Drittel unter allen Titeln am selben Tag
  Hochs : Tiefs des Reviers (neue 52W-Schlusshochs gegen -tiefs am Tag): mehr Hochs · mehr Tiefs
Dazu je Zahlentermin (Yahoo-Gewinndaten, zahlen_reaktion.reaktionstag wie die App) die Reaktion als Kauftag am
Reaktionstag: Lücke gekauft · Lücke verkauft · Überraschung gegen Kurs (Nachfrage trägt / Käufer erschöpft) · gute
Zahlen + Kurs ≥ 3 % · schlechte Zahlen − 3 %; und als Kauftag am Tag, an dem sie zurückgekauft bzw. verworfen werden.
Maß wie einstieg33: Kauf am Schluss, Stopp 3 ATR, Kronleuchter-Exit, Ø R 70 T, Treffer. Vergleich: dieselben Stichtage
ohne das Zeichen; Zahlen gegen den beliebigen Stichtag. Umfeld: alle Titel · Gelände steigt.
Aufruf: python3 einstieg35.py <teil 0–3> → ein35_teil<n>.pkl ; … auswerten"""
import os, sys, io, json, glob, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import zeichen, zonen, livermore, vcp_zone, tiefe, zahlen_reaktion
import einstieg31 as e31
from einstieg33 import r_fest

SCHRITT = 20
FUND = os.path.join(H, 'fundament')
ZUST = ['führt aus der Korrektur', 'hält im Bärenmarkt', 'höheres Tief gegen den Index', 'Schwäche in der Stärke',
        'RS-Linie am 52W-Tief', 'tieferes Hoch gegen den Index', 'RS steigt, Kurs gibt nach', 'RS höheres Tief, Kurs tieferes',
        'RS fällt, Kurs steigt', 'RS tieferes Hoch, Kurs höheres', 'Fehlausbruch in 10 T.', 'Rücktest',
        'Decke der Gefangenen ≤ 3 ATR', '🛡 Boden mit Abprall ≤ 1 ATR', '🛡 Decke mit Abprall ≤ 1 ATR',
        'Key Price bestätigt', 'Key Price nicht bestätigt', 'RS gegen Sektor steigt', 'RS gegen Sektor am Hoch',
        'Hochs > Tiefs im Revier', 'Tiefs > Hochs im Revier']
ZAHL = ['Lücke gekauft', 'Lücke verkauft', 'Nachfrage trägt (schlechte Zahlen, Kurs steigt)',
        'Käufer erschöpft (gute Zahlen, Kurs fällt)', 'gute Zahlen, Kurs ≥ +3 %', 'schlechte Zahlen, Kurs ≤ −3 %',
        'Abverkauf zurückgekauft', 'Zahlen verworfen']


def typen_relativ(rel):
    aus = set()
    for t in (rel or {}).get('staerke', []) + (rel or {}).get('schwaeche', []):
        if 'führt aus der Korrektur' in t:
            aus.add('führt aus der Korrektur')
        elif 'hält im Bärenmarkt' in t:
            aus.add('hält im Bärenmarkt')
        elif 'Schwäche in der Stärke' in t:
            aus.add('Schwäche in der Stärke')
        elif '52-Wochen-Tief' in t:
            aus.add('RS-Linie am 52W-Tief')
        elif 'höheres Tief' in t:
            aus.add('höheres Tief gegen den Index')
        elif 'tieferes Hoch' in t:
            aus.add('tieferes Hoch gegen den Index')
    return aus


def typen_rs(lst):
    aus = set()
    for z in lst or []:
        t = z['text']
        if t.startswith('RS-Linie steigt'):
            aus.add('RS steigt, Kurs gibt nach')
        elif t.startswith('RS-Linie fällt'):
            aus.add('RS fällt, Kurs steigt')
        elif 'höheres Tief' in t:
            aus.add('RS höheres Tief, Kurs tieferes')
        elif 'tieferes Hoch' in t:
            aus.add('RS tieferes Hoch, Kurs höheres')
    return aus


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    SPY = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    neuH = (C > C.rolling(252, min_periods=200).max().shift(1)).sum(axis=1)
    neuT = (C < C.rolling(252, min_periods=200).min().shift(1)).sum(axis=1)
    stich = set(SPY.index[360::SCHRITT])
    fenster = {t: zeichen.korrekturfenster(SPY.loc[:t], 'grün') for t in stich}
    zeilen, zahlen = [], []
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
            atr = vcp_zone.atr(df).to_numpy(float); tr = e31.treffer(c)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            nb = livermore.notizbuch(df)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            sek = C[et].reindex(idx).ffill() if et in C else None
            rs_s = (df['Close'] / sek) if sek is not None else None
            geschw = rv[(rv.branche == br) & (rv.index != tk)].index if br else []
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            for s in range(360, n - 122):
                t = idx[s]
                if t not in stich or corona[s] or not atr[s] > 0:
                    continue
                d = df.iloc[:s + 1]; ix = SPY.loc[:t]
                Z = set()
                f = fenster.get(t)
                try:
                    Z |= typen_relativ(zeichen.relativ(d, ix, f if f else zeichen.KEIN))
                except Exception:  # noqa: BLE001
                    pass
                try:
                    Z |= typen_rs(zeichen.rs_linie(d, ix))
                except Exception:  # noqa: BLE001
                    pass
                try:
                    ba = zonen.basis(d); au = ba.get('ausbruch') or {}
                    if au.get('fehl_tag') is not None and (t - pd.Timestamp(au['fehl_tag'])).days <= 14:
                        Z.add('Fehlausbruch in 10 T.')
                    if au.get('ruecktest'):
                        Z.add('Rücktest')
                    g_ = au.get('gescheitert') or []
                    if g_ and 0 < g_[-1][1] - c[s] <= 3 * atr[s]:
                        Z.add('Decke der Gefangenen ≤ 3 ATR')
                except Exception:  # noqa: BLE001
                    pass
                try:
                    for g in livermore.gruppen(d):
                        if g.get('abpraller') and 0 <= c[s] - g['preis'] <= atr[s] and g['preis'] < c[s]:
                            Z.add('🛡 Boden mit Abprall ≤ 1 ATR')
                        if g.get('abpraller') and 0 <= g['preis'] - c[s] <= atr[s] and g['preis'] > c[s]:
                            Z.add('🛡 Decke mit Abprall ≤ 1 ATR')
                except Exception:  # noqa: BLE001
                    pass
                try:
                    kand = [(R.at[t, g], g) for g in geschw if g in R.columns and R.at[t, g] == R.at[t, g]]
                    if kand and nb:
                        sw = max(kand)[1]
                        d2 = pd.read_csv(f'{H}/kurse/{sw}.csv', index_col=0, parse_dates=True).dropna().loc[:t]
                        ab = t - pd.DateOffset(years=2)
                        a_, b_ = d[d.index >= ab], d2[d2.index >= ab]
                        gm = a_.index.intersection(b_.index)
                        if len(gm) >= 60:
                            a_, b_ = a_.loc[gm], b_.loc[gm]
                            su = a_[['Open', 'High', 'Low', 'Close']] * (100 / a_['Close'].iloc[0]) + \
                                b_[['Open', 'High', 'Low', 'Close']] * (100 / b_['Close'].iloc[0])
                            su['Volume'] = a_['Volume'] + b_['Volume']
                            nb2 = livermore.notizbuch(su)
                            if nb2:
                                Z.add('Key Price bestätigt' if nb2['je_tag'][-1][1] == nb['je_tag'][s][1]
                                      else 'Key Price nicht bestätigt')
                except Exception:  # noqa: BLE001
                    pass
                if rs_s is not None and s >= 260 and rs_s.iloc[s] == rs_s.iloc[s]:
                    if rs_s.iloc[s] > rs_s.iloc[s - 20]:
                        Z.add('RS gegen Sektor steigt')
                    if rs_s.iloc[s] >= 0.99 * rs_s.iloc[s - 251:s + 1].max():
                        Z.add('RS gegen Sektor am Hoch')
                hh, tt = neuH.get(t, 0), neuT.get(t, 0)
                Z.add('Hochs > Tiefs im Revier' if hh > tt else 'Tiefs > Hochs im Revier')
                pr = tiefe.profil(h[max(0, s - 251):s + 1], l[max(0, s - 251):s + 1], v[max(0, s - 251):s + 1],
                                  tiefe.stufe(float(c[s])))
                ueber = float(pr['volumen'][pr['mitte'] > c[s]].sum() / max(pr['volumen'].sum(), 1))
                ein, st0 = c[s], c[s] - 3 * atr[s]
                zeilen.append((tk, t, bool(gel[s]), tr[s], e31.r_kron(o, l, c, atr, s, ein, st0),
                               r_fest(o, l, c, s, ein, st0, 70), ueber,
                               sum(1 << b for b, k in enumerate(ZUST) if k in Z)))
            # Zahlen
            fp = os.path.join(FUND, f'{tk}.json')
            if os.path.exists(fp):
                g = pd.read_json(io.StringIO(json.load(open(fp))['gewinne']), orient='split')
                g.index = pd.to_datetime(g.index)
                for tag in g.index:
                    d = df[df.index <= tag + pd.Timedelta(days=7)]
                    rt = zahlen_reaktion.reaktionstag(d, g[g.index <= tag])
                    if not rt:
                        continue
                    pos, pct = rt
                    if pos < 360 or pos + 122 >= n or corona[pos]:
                        continue
                    ue = g.at[tag, 'ueberraschung_pct'] if 'ueberraschung_pct' in g else None
                    ue = None if ue is None or ue != ue else float(ue)
                    vor = c[pos - 1]; lu = (o[pos] / vor - 1) * 100
                    lage = (c[pos] - l[pos]) / (h[pos] - l[pos]) if h[pos] > l[pos] else 0.5
                    ty = []
                    if lu >= 3 and lage <= 1 / 3:
                        ty.append('Lücke verkauft')
                    elif lu <= -3 and lage >= 2 / 3:
                        ty.append('Lücke gekauft')
                    if ue is not None:
                        if ue > 0 and pct <= -2:
                            ty.append('Käufer erschöpft (gute Zahlen, Kurs fällt)')
                        elif ue < 0 and pct >= 1 and lage >= 0.5:
                            ty.append('Nachfrage trägt (schlechte Zahlen, Kurs steigt)')
                        elif ue > 0 and pct >= 3:
                            ty.append('gute Zahlen, Kurs ≥ +3 %')
                        elif ue < 0 and pct <= -3:
                            ty.append('schlechte Zahlen, Kurs ≤ −3 %')
                    for k in ty:
                        zahlen.append((tk, idx[pos], k, bool(gel[pos]), tr[pos],
                                       e31.r_kron(o, l, c, atr, pos, c[pos], c[pos] - 3 * atr[pos]),
                                       r_fest(o, l, c, pos, c[pos], c[pos] - 3 * atr[pos], 70)))
                    for j in range(pos + 1, min(pos + 61, n - 122)):           # zurückgekauft / verworfen
                        k = ('Zahlen verworfen' if pct > 0 and c[j] < vor and c[j - 1] >= vor else
                             'Abverkauf zurückgekauft' if pct < 0 and c[j] > vor and c[j - 1] <= vor else None)
                        if k:
                            zahlen.append((tk, idx[j], k, bool(gel[j]), tr[j],
                                           e31.r_kron(o, l, c, atr, j, c[j], c[j] - 3 * atr[j]),
                                           r_fest(o, l, c, j, c[j], c[j] - 3 * atr[j], 70)))
                            break
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(zeilen, columns=['tk', 'tag', 'gel', 'treffer', 'rk', 'r70', 'ueber', 'zu']),
                  pd.DataFrame(zahlen, columns=['tk', 'tag', 'art', 'gel', 'treffer', 'rk', 'r70'])),
                 f'{H}/ein35_teil{teil}.pkl')


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein35_teil[0-3].pkl'))]
    D = pd.concat([t[0] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    Zh = pd.concat([t[1] for t in T], ignore_index=True).replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    for X in (D, Zh):
        X['abschn'] = e31.abschnitt(X.tag); X['kk'] = X.rk.clip(upper=20); X['k70'] = X.r70.clip(upper=10)
    D['ue3'] = D.groupby('tag').ueber.transform(lambda s: pd.qcut(s.rank(method='first'), 3, labels=False) if len(s) >= 30 else np.nan)
    bit = lambda b: pd.Series(((D.zu.to_numpy(np.int64) >> b) & 1) == 1, index=D.index)   # noqa: E731

    def zeile(name, d, basis):
        if len(d) < 50:
            return (name, len(d), np.nan, np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean(); jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.treffer.mean() * 100, 1), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index) + f'  (Vergleich {basis.kk.mean():+.2f})',
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
    sp = ['Zeichen', 'n', 'Treffer %', 'Ø R 70 T', 'Ø R Kron', 'je Abschnitt', 'vorn']
    aus = ['Gruppe 3 und 4, Teil 3 (einstieg35.py, 04.12.2026) – Stichtage jeder 20. Handelstag; Vergleich = dieselben '
           'Stichtage ohne das Zeichen; Zahlen gegen alle Stichtage. vorn = Abschnitte (Kron).']
    for um, m in (('alle Titel', D.index == D.index), ('Gelände steigt', D.gel)):
        X = D[m]; zz = [zeile('alle Stichtage', X, X)]
        for b, k in enumerate(ZUST):
            g = bit(b)[X.index]
            zz.append(zeile(k, X[g], X[~g]))
        for q, nm in ((0, 'Überhang unteres Drittel (wenig)'), (1, 'Überhang mittleres Drittel'), (2, 'Überhang oberes Drittel (viel)')):
            zz.append(zeile(nm, X[X.ue3 == q], X[X.ue3 != q]))
        aus.append(f'Zustand am Stichtag – {um}\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
        Y = Zh[Zh.gel] if um == 'Gelände steigt' else Zh
        zz = [zeile(k, Y[Y.art == k], X) for k in ZAHL]
        aus.append(f'Reaktion auf die Zahlen als Kauftag – {um}\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg35_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
