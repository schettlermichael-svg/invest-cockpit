"""Woran misst man die Überdehnung am besten? (einstieg41.py, 05.12.2026, Micky: „haben wir mal durchgemessen ab welchem
gleitenden durchschnitt man am besten eine überdehnung messen kann … wir müssten also messen ab welchem gleitenden
durchschnitt mit x atr die wahrscheinlichkeit am größten ist, dass danach der kurs korrigiert bzw. zurücksetzt“ – „los“).

Raster: Linie 20 / 50 / 100 / 150 / 200 / 350 Tage × Abstand des Schlusses über der Linie ≥ 3 / 5 / 7 / 10 / 12 / 15 ATR 20
(Wilder, wie die App). Stichprobe: jeder 5. Handelstag jedes Titels (der beliebige Tag), 10 Jahre, ohne Corona-Crash.
Drei Fragen je Zelle, gegen den beliebigen Tag derselben Sicht:
 1 Rücksetzer zuerst: fällt der Kurs binnen 20 Tagen erst 3 ATR unter den Schluss, bevor er 3 ATR darüber steigt
   (Tief/Hoch der Tageskerzen; beides am selben Tag zählt als Rücksetzer zuerst)? Anteil an den Fällen mit Entscheidung.
 2 Tiefe: größter Rückgang binnen 20 Tagen unter den Schluss in ATR (Median).
 3 Kauf dort: Kauf am Schluss, Stopp 3 ATR (ATR 14), Kronleuchter 8 ATR (≤ 250 T, gekappt 20) – Ø R; „hinten“ = Abschnitte
   17-19 / 20-21 / 22-23 / 24-26, in denen Ø R unter dem beliebigen Tag liegt (Warnung trägt: 4 von 4 hinten oder 3 von 4
   mit mindestens 0,10 R Abstand).
Sichten: alle Titel · Truppe (Kraft · Gelände steigt · Rang ≥ 70).
Aufruf: python3 einstieg41.py <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import vcp_zone

FE = ('Führend', 'Erstarkend')
LINIEN = (20, 50, 100, 150, 200, 350)
ABSTAENDE = (3, 5, 7, 10, 12, 15)
SCHRITT, ZUERST_ATR, ZUERST_T = 5, 3.0, 20


def atr_wilder(h, l, c, n=20):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0)
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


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
    sp = spy.dropna(); m200s = sp.rolling(200).mean(); GEL = (sp > m200s) & (m200s > m200s.shift(20))
    zeilen = []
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
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            e38.HH = h
            atr = vcp_zone.atr(df).to_numpy(float)
            a20 = atr_wilder(h, l, c)
            cs = pd.Series(c)
            abst = np.vstack([(c - cs.rolling(m).mean().to_numpy()) / a20 for m in LINIEN]).T   # n × Linien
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
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & (a20 > 0) & ~corona & (i_ % SCHRITT == 0)
            for s in np.nonzero(gueltig)[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                lo, hi = l[s + 1:s + 1 + ZUERST_T], h[s + 1:s + 1 + ZUERST_T]
                ab_, auf_ = np.nonzero(lo <= ein - ZUERST_ATR * a20[s])[0], np.nonzero(hi >= ein + ZUERST_ATR * a20[s])[0]
                if len(ab_) and (not len(auf_) or ab_[0] <= auf_[0]):
                    zuerst = 1.0
                elif len(auf_):
                    zuerst = 0.0
                else:
                    zuerst = np.nan
                tief = (ein - lo.min()) / a20[s]
                zeilen.append((tk, idx[s], bool(kraft[s]), bool(gel[s]), rg[s], *abst[s].astype(np.float32), zuerst, tief,
                               e38.r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'kraft', 'gel', 'rang', *[f'a{m}' for m in LINIEN],
                                               'zuerst', 'tief', 'rk']), f'{H}/ein41_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein41_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    D['truppe'] = D.kraft & D.gel & (D.rang >= 70)
    aus = [__doc__.split('\n')[0], '']
    for sicht, d in (('alle Titel', D), ('Truppe (Kraft · Gelände steigt · Rang ≥ 70)', D[D.truppe])):
        jb = d.groupby('abschn', observed=True).kk.mean()
        basis = (len(d), round(d.zuerst.mean() * 100, 1), round(d.tief.median(), 2), round(d.kk.mean(), 2))
        zz = []
        for m in LINIEN:
            for k in ABSTAENDE:
                x = d[d[f'a{m}'] >= k]
                if len(x) < 200:
                    zz.append((f'{m}er + {k} ATR', len(x), np.nan, np.nan, np.nan, np.nan, '', np.nan, ''))
                    continue
                je = x.groupby('abschn', observed=True).kk.mean()
                hinten = int(sum(je.get(a, np.nan) < jb.get(a, np.nan) for a in jb.index))
                abstand = round(x.kk.mean() - basis[3], 2)
                traegt = 'trägt' if hinten == 4 or (hinten == 3 and abstand <= -0.10) else ''
                zz.append((f'{m}er + {k} ATR', len(x), round(x.zuerst.mean() * 100, 1),
                           round((x.zuerst.mean() - d.zuerst.mean()) * 100, 1), round(x.tief.median(), 2),
                           round(x.kk.mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index), hinten, traegt))
        T = pd.DataFrame(zz, columns=['Linie + Abstand', 'n', 'Rücksetzer zuerst %', 'gegen Basis (Punkte)',
                                      'tiefster Rückgang 20 T (Median ATR)', 'Ø R Kronleuchter', 'je Abschnitt', 'hinten',
                                      'Warnung'])
        kopf = (f'--- {sicht} · Basis beliebiger Tag: n {basis[0]} · Rücksetzer zuerst {basis[1]} % · tiefster Rückgang '
                f'{basis[2]} ATR · Ø R {basis[3]:+.2f} ({" / ".join(f"{v:+.2f}" for v in jb.values)}) ---')
        aus.append(kopf + '\n' + T.to_string(index=False))
        top = T.dropna(subset=['Ø R Kronleuchter']).sort_values(['gegen Basis (Punkte)'], ascending=False).head(8)
        aus.append(f'Die 8 Zellen mit dem häufigsten Rücksetzer zuerst ({sicht}):\n' + top.to_string(index=False))
    open(H + '/einstieg41_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
