"""Was kommt nach der Überdehnung? (03.12.2026, Micky: „miss diese szenarien durch: 1. Was kommt nach einer Überdehnung
häufiger: Rücksetzer, Pause, Weiterlaufen ohne Pause oder Einbruch unter die 50er? 2. Tragen E2 und E5 nach einer
Überdehnung genauso gut wie sonst, oder sogar besser?“)

Überdehnt = Schluss ≥ 10 × ATR 20 (Wilder) über der 350er (einstieg15/16). Ausgangspunkt: erster Tag überdehnt.
1 · Was kommt ZUERST in den folgenden 60 Tagen (Schlusskurse, Gleichstand am selben Tag: Einbruch vor Rücksetzer vor
    Pause): Einbruch (Schluss unter der 50er) · tiefer Rücksetzer (> 3 ATR unter dem 10-Tage-Hoch, über der 50er) ·
    Rücksetzer (1,5–3 ATR unter dem 10-Tage-Hoch, über der 50er = Zone von E1/E5) · Pause (ATR 5 < 0,6 × ATR 50, über
    der 50er = Enge von E2) · nichts davon (Weiterlaufen ohne Pause). Dazu: Anteil, bei dem es überhaupt binnen 20 /
    60 Tagen eintritt, Tage bis dahin, und ob E2 / E5 (mit Volumenregel) binnen 60 Tagen feuern.
2 · E2 und E5 (Regeln wie kern/einstieg.py) getrennt: „nach Überdehnung“ (≤ 60 Tage nach einem überdehnten Tag) und
    „sonst“; Vergleich „Zufall nach Überdehnung“ und „Zufall + Rang ≥ 90“. Kauf am Schluss, Stopp 3 ATR, 20 / 70 Tage,
    Gewinne bei 10 R gekappt; Sichten alle Titel und Kraft · steigendes Gelände · Rang ≥ 90.
Aufruf: python3 einstieg17.py <teil 0–3> → ein17_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as fenster
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr

FE = ('Führend', 'Erstarkend')
UEBER_ATR, LINIE, ATR_N, FENSTER = 10.0, 350, 20, 60


def r_werte(o, l, c, sel, ein, st, N):
    W = fenster(l[1:], N)[sel]; t_ = W <= st[:, None]; hat = t_.any(1); k = t_.argmax(1)
    aus = np.where(hat, np.minimum(o[sel + 1 + k], st), c[sel + N])
    return (aus - ein) / (ein - st)


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    F_sek = kr.felder(C, spy, rv.groupby('etf').groups); F_bra = kr.felder(C, spy, rv.groupby('branche').groups)
    rs = C.div(spy, axis=0); jetzt = rs / rs.shift(20) - 1; steigt = jetzt > 0
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98; rak = m if rak is None else (rak | m)
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    vorne_f = hai | tempo | rak | (R >= 70)
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
    L, F = [], []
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
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            atr20 = pd.Series(tr).ewm(alpha=1 / ATR_N, adjust=False, min_periods=ATR_N).mean().to_numpy()
            a5, a50 = pd.Series(tr).rolling(5).mean().to_numpy(), pd.Series(tr).rolling(50).mean().to_numpy()
            cs = pd.Series(c); m50, m350 = cs.rolling(50).mean().to_numpy(), cs.rolling(LINIE).mean().to_numpy()
            h10 = pd.Series(h).rolling(10).max().to_numpy()
            v50 = pd.Series(v).shift(1).rolling(50).mean().to_numpy(); v3 = pd.Series(v).rolling(3, min_periods=1).mean().to_numpy()
            with np.errstate(invalid='ignore'):
                ue = (c - m350) / atr20 >= UEBER_ATR
                ab_ = h10 - c
                ueber50 = c > m50
                rueck = (ab_ >= 1.5 * atr) & (ab_ <= 3 * atr) & ueber50
                tief = (ab_ > 3 * atr) & ueber50
                pause = (a5 < 0.6 * a50) & ueber50
                einbruch = c < m50
                e2 = pause; e5 = rueck & (v3 < 0.7 * v50)
            erst = ue & ~np.r_[True, ue[:-1]]
            i_ = np.arange(n)
            letzt_ue = pd.Series(np.where(ue, i_, np.nan)).ffill().to_numpy()
            nach_ue = (i_ - letzt_ue >= 1) & (i_ - letzt_ue <= FENSTER)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); top = rg >= 90; z5 = i_ % 5 == 0
            gueltig = (i_ >= 360) & (i_ + 71 < n) & (atr > 0) & ok & ~((idx >= '2020-02-15') & (idx <= '2020-05-31'))
            gruppe = np.where(kraft & gel & top, 'Kraft · steigt · Rang', 'Rest')
            for j in np.where(erst & (i_ >= 360) & (i_ + FENSTER < n))[0]:      # 1 · was kommt zuerst
                w = slice(j + 1, j + 1 + FENSTER)
                tage = {}
                for nm, arr in (('Einbruch unter die 50er', einbruch), ('tiefer Rücksetzer (> 3 ATR)', tief),
                                ('Rücksetzer (1,5–3 ATR)', rueck), ('Pause (Enge)', pause),
                                ('E5 feuert', e5), ('E2 feuert', e2)):
                    k = np.nonzero(arr[w])[0]
                    tage[nm] = int(k[0]) + 1 if len(k) else None
                kand = [(tage[nm], rang_, nm) for rang_, nm in enumerate(('Einbruch unter die 50er', 'tiefer Rücksetzer (> 3 ATR)',
                                                                          'Rücksetzer (1,5–3 ATR)', 'Pause (Enge)')) if tage[nm]]
                zuerst = min(kand)[2] if kand else 'nichts davon (läuft weiter)'
                F.append((tk, idx[j], gruppe[j], zuerst, *[tage[k_] for k_ in tage],
                          float(c[min(j + FENSTER, n - 1)] / c[j] - 1) * 100))
            schluss = {'E2 nach Überdehnung': e2 & nach_ue, 'E2 sonst': e2 & ~nach_ue,
                       'E5 nach Überdehnung': e5 & nach_ue, 'E5 sonst': e5 & ~nach_ue,
                       'Zufall nach Überdehnung': z5 & nach_ue, 'Zufall + Rang ≥ 90': z5 & top, 'Zufall': z5}
            for name, e in schluss.items():
                sel = np.where(e & gueltig)[0]
                if not len(sel):
                    continue
                ein = c[sel]
                for N in (20, 70):
                    for j, r in zip(sel, r_werte(o, l, c, sel, ein, ein - 3 * atr[sel], N)):
                        L.append((tk, idx[j], N, gruppe[j], name, float(r)))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'art', 'gruppe', 'name', 'r']).to_pickle(f'{H}/ein17_teil{teil}.pkl')
    pd.DataFrame(F, columns=['tk', 'tag', 'gruppe', 'zuerst', 'einbruch', 'tief', 'rueck', 'pause', 'e5', 'e2', 'pct60']
                 ).to_pickle(f'{H}/ein17f_teil{teil}.pkl')


def auswerten():
    aus = []
    f = pd.concat(pd.read_pickle(x) for x in glob.glob(H + '/ein17f_teil[0-3].pkl'))
    f['tag'] = pd.to_datetime(f['tag'])
    f['ab'] = pd.cut(f.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    aus.append('1 · Was kommt zuerst nach dem ersten Tag überdehnt (60 Tage)?')
    for sicht, ff in {'alle Titel': f, 'Kraft · steigt · Rang ≥ 90 (am Tag der Überdehnung)': f[f.gruppe != 'Rest']}.items():
        t = (ff.groupby('zuerst').size() / len(ff) * 100).round(0).to_frame('zuerst %')
        t['je Abschnitt %'] = [' / '.join(f'{x:.0f}' for x in (ff[ff.zuerst == z_].groupby('ab', observed=False).size()
                                                               / ff.groupby('ab', observed=False).size() * 100)) for z_ in t.index]
        t['Kurs nach 60 T (Median %)'] = ff.groupby('zuerst').pct60.median().round(1)
        aus.append(f'--- {sicht} · n = {len(ff)} Überdehnungen (Abschnitte 17-19 / 20-21 / 22-23 / 24-26) ---\n'
                   + t.sort_values('zuerst %', ascending=False).to_string())
        z = []
        for k_, nm in (('einbruch', 'Einbruch unter die 50er'), ('tief', 'tiefer Rücksetzer'), ('rueck', 'Rücksetzer 1,5–3 ATR'),
                       ('pause', 'Pause (Enge)'), ('e5', 'E5 feuert'), ('e2', 'E2 feuert')):
            s_ = ff[k_]
            z.append((nm, round((s_.notna() & (s_ <= 20)).mean() * 100), round(s_.notna().mean() * 100), s_.median()))
        aus.append('überhaupt eingetreten:\n' + pd.DataFrame(z, columns=['Ereignis', 'binnen 20 T %', 'binnen 60 T %',
                                                                        'Median Tage bis dahin']).to_string(index=False))
    d = pd.concat(pd.read_pickle(x) for x in glob.glob(H + '/ein17_teil[0-3].pkl'))
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=10)
    d['ab'] = pd.cut(d.tag.dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])
    aus.append('2 · E2 und E5 nach Überdehnung (≤ 60 T) und sonst · Stopp 3 ATR, Ø R gekappt bei 10 R; '
               'vorn = Abschnitte vor „Zufall + Rang ≥ 90“')
    for sicht, dd in {'alle Titel': d, 'Kraft · steigt · Rang ≥ 90 (am Einstiegstag)': d[d.gruppe != 'Rest']}.items():
        for N, g in dd.groupby('art'):
            t = g.groupby(['name', 'ab'], observed=True).rk.mean().unstack().round(2)
            t['n'] = g.groupby('name').size(); t['Titel'] = g.groupby('name').tk.nunique()
            t['Ø R'] = g.groupby('name').rk.mean().round(2)
            t['Treffer %'] = g.groupby('name').r.apply(lambda r: (r > 0).mean() * 100).round(0)
            zz = t.loc['Zufall + Rang ≥ 90']
            t['vorn'] = [sum(t.loc[i, a] > zz[a] for a in ['17-19', '20-21', '22-23', '24-26'] if a in t and a in zz and zz[a] == zz[a])
                         for i in t.index]
            aus.append(f'--- {sicht} · {N} Tage ---\n' + t.sort_values('Ø R', ascending=False).to_string())
    open(H + '/einstieg17_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
