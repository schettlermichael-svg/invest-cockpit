"""Levy-Zeile und Führung nach dem Kauf (03.12.2026, Micky: Levy-Zeile „Erst messen“ · „Führung nach dem Kauf“).

A · Levy (Pendel der Lage): S&P 500 (SPY) zum Schnitt von 130 Tagen (26 Wochen) am Kauftag, Stufen < 1,00 (rot) ·
    1,00–1,05 · 1,05–1,10 (beide grün) · ≥ 1,10 (gelb, „überdehnt“) · ≥ 1,15. Kauf am Schluss, Stopp 3 ATR, Ø R nach
    20 / 70 Tagen, gekappt bei 10 R (unser Maßstab). Signale: E1–E5 (kern/einstieg.verlauf, jeder Einstieg) und ein
    beliebiger Tag über der 50er. hinten = Abschnitte, in denen die Stufe unter allen Tagen desselben Signals liegt.
B · Führung nach dem Kauf, nur Truppe Kraft · Gelände steigt · Rang ≥ 90 mit E1–E5. Kauf am Schluss, Anfangsstopp
    3 ATR (im Markt: Tief berührt → raus zum Stopp, Lücke → Eröffnung). Höchstens 250 Tage, dann raus zum Schluss.
    App      Livermore wie reiten.nachgezogen: Stopp ¼ ATR unter jedem Pivotal Point unten nach dem Kauf (ab dem Tag nach
             dem Eintrag) · Regel 10b → raus zum Schluss · Gefahrensignal 10e → Stopp eng unter das Tief jenes Tages
             (überholt bei neuem Hoch danach) · Notbremse ab Tag 3: Schluss unter dem 20er
    weitere: fest 70 Tage (Maßstab) · Livermore ohne Notbremse · nur 20er · nur 50er · Kronleuchter 3 ATR unter dem
             höchsten Schluss · jeweils mit Klimax-Ausstieg (Kauf-Klimax wie reiten.klimax_tag: Volumen 2-fach,
             Spanne 1,5 ATR, Hoch der letzten 60 Tage, Schluss in der unteren Hälfte → raus zum Schluss).
    Weitere: fest 150 / 250 Tage, Kronleuchter 4 / 5 / 6 / 8 / 10 ATR. R gekappt bei 20 und 50 R (ungekappt verzerren Datenfehler wie
    DFTX 2020 mit über 1000 R); vorn = Abschnitte, in denen Ø R (gekappt) über der App liegt.
Aufruf: python3 einstieg21.py <teil 0–3> → ein21_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')   # messung hat ein eigenes einstieg.py
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import livermore
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T = 250
LEVY_STUFEN = [0, 1.0, 1.05, 1.10, 1.15, 9]
LEVY_NAMEN = ['< 1,00 (rot)', '1,00–1,05', '1,05–1,10', '1,10–1,15 (gelb)', '≥ 1,15 (gelb)']


def r_fest(o, l, c, s, st, N):
    """Fest N Tage, Stopp im Markt."""
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        k = t_[0]
        return min(o[s + 1 + k], st), k + 1
    return c[s + N], N


def fuehren(o, l, c, s, stopp, raus_schluss):
    """stopp[k], raus_schluss[k] für Tag s+1+k → (Ausstiegskurs, Tage)."""
    W = len(stopp)
    ber = l[s + 1:s + 1 + W] <= stopp
    k1 = np.argmax(ber) if ber.any() else W
    k2 = np.argmax(raus_schluss) if raus_schluss.any() else W
    if k1 == W and k2 == W:
        return c[s + W], W
    if k1 <= k2:
        return min(o[s + 1 + k1], stopp[k1]), k1 + 1
    return c[s + 1 + k2], k2 + 1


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
    LEVY = sp / sp.rolling(130).mean()
    A, B = [], []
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
            atr = vcp_zone.atr(df).to_numpy(float)
            cs = pd.Series(c)
            m20, m50 = cs.rolling(20).mean().to_numpy(), cs.rolling(50).mean().to_numpy()
            v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
            spn = h - l
            with np.errstate(invalid='ignore', divide='ignore'):
                lage = np.where(spn > 0, (c - l) / spn, 0.5)
                hoch60 = pd.Series(h).rolling(60).max().to_numpy()
                klimax = (v50 > 0) & (v >= 2 * v50) & (spn >= 1.5 * atr) & (h >= hoch60) & (lage <= 0.5)
                ueber50 = c > m50
            vl = ek.verlauf(df)
            e_any = np.zeros(n, bool)
            for k in vl:
                e_any |= vl[k]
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
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); top = rg >= 90
            levy = LEVY.reindex(idx).to_numpy()
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 71 < n) & (atr > 0) & ok & ~corona & (levy == levy)
            K = kraft & gel & top
            # A · Levy
            for name, e in (('E1–E5', e_any), ('beliebiger Tag über der 50er', (i_ % 5 == 0) & ueber50)):
                for s in np.nonzero(e & gueltig)[0]:
                    st = c[s] - 3 * atr[s]
                    x20, _ = r_fest(o, l, c, s, st, 20); x70, _ = r_fest(o, l, c, s, st, 70)
                    A.append((tk, idx[s], name, bool(K[s]), levy[s], (x20 - c[s]) / (c[s] - st), (x70 - c[s]) / (c[s] - st)))
            # B · Führung
            sel = np.nonzero(e_any & K & gueltig & (i_ + MAX_T + 1 < n))[0]
            if not len(sel):
                continue
            nb = livermore.notizbuch(df) or {'pivotal': [], 'ereignisse': []}
            tiefs = [(pp['i'], pp['gesetzt_i'], pp['preis'] - 0.25 * atr[pp['i']]) for pp in nb['pivotal']
                     if pp['art'] == 'tief' and atr[pp['i']] == atr[pp['i']]]
            ev = [(int(idx.searchsorted(t_)), k_) for t_, k_, _ in nb['ereignisse']]
            vorbei_i = np.array([j for j, k_ in ev if k_ == 'auf_vorbei'], int)
            gefahr_i = [j for j, k_ in ev if k_ == 'gefahr_auf']
            for s in sel:
                ein, a0 = c[s], atr[s]
                st0 = ein - 3 * a0
                rr = ein - st0
                T = np.arange(s + 1, s + 1 + MAX_T)                     # Tage nach dem Kauf
                liv = np.full(MAX_T, st0)
                for pi, gi, pr in tiefs:
                    if pi >= s and gi + 1 <= T[-1]:
                        liv = np.where(T >= gi + 1, np.maximum(liv, pr), liv)
                eng = liv.copy()
                for g in gefahr_i:
                    if g <= s or g > T[-1]:
                        continue
                    hmax = h[:g + 1].max()
                    neu = np.nonzero((T > g) & (h[T] > hmax))[0]
                    bis = T[neu[0]] if len(neu) else T[-1] + 1
                    eng = np.where((T >= g + 1) & (T < bis), np.maximum(eng, l[g]), eng)
                ab3 = (T - s) >= 3
                vb = np.isin(T, vorbei_i[vorbei_i > s])
                u20 = ab3 & (c[T] < m20[T]); u50 = c[T] < m50[T]
                kl = klimax[T]
                hc = np.maximum.accumulate(c[s:s + MAX_T])
                kron = np.maximum(st0, np.maximum.accumulate(hc - 3 * atr[s:s + MAX_T]))
                kron_k = {k_: np.maximum(st0, np.maximum.accumulate(hc - k_ * atr[s:s + MAX_T])) for k_ in (4, 5, 6, 8, 10)}
                fest = np.full(MAX_T, st0)
                nie = np.zeros(MAX_T, bool)
                var = {'App: Livermore + 20er-Notbremse': (eng, vb | u20),
                       'App + Klimax-Ausstieg': (eng, vb | u20 | kl),
                       'Livermore ohne Notbremse': (eng, vb),
                       'nur 20er (Schluss darunter ab Tag 3)': (fest, u20),
                       'nur 20er + Klimax-Ausstieg': (fest, u20 | kl),
                       'nur 50er (Schluss darunter)': (fest, u50),
                       'nur 50er + Klimax-Ausstieg': (fest, u50 | kl),
                       'Kronleuchter 3 ATR unter höchstem Schluss': (kron, nie),
                       'Kronleuchter + Klimax-Ausstieg': (kron, kl),
                       **{f'Kronleuchter {k_} ATR unter höchstem Schluss': (st_, nie) for k_, st_ in kron_k.items()}}
                for N_, nm in ((70, 'fest 70 Tage (Maßstab)'), (150, 'fest 150 Tage'), (MAX_T, f'fest {MAX_T} Tage')):
                    x, d_ = r_fest(o, l, c, s, st0, N_)
                    B.append((tk, idx[s], nm, (x - ein) / rr, d_))
                for name, (stp, rs_) in var.items():
                    x, d_ = fuehren(o, l, c, s, stp, rs_)
                    B.append((tk, idx[s], name, (x - ein) / rr, d_))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(A, columns=['tk', 'tag', 'signal', 'K', 'levy', 'r20', 'r70']),
                  pd.DataFrame(B, columns=['tk', 'tag', 'art', 'r', 'tage'])), f'{H}/ein21_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein21_teil[0-3].pkl'))]
    A = pd.concat([t[0] for t in T]); B = pd.concat([t[1] for t in T])
    aus = []
    A['ab'] = abschnitt(A.tag); A['rk20'], A['rk70'] = A.r20.clip(upper=10), A.r70.clip(upper=10)
    A['stufe'] = pd.cut(A.levy, LEVY_STUFEN, labels=LEVY_NAMEN, right=False)
    aus.append('A · Levy: S&P 500 (SPY) zum 130-Tage-Schnitt am Kauftag · Kauf am Schluss, Stopp 3 ATR, Ø R gekappt bei '
               '10 R; hinten = Abschnitte (17-19 / 20-21 / 22-23 / 24-26), in denen Ø R 70 T UNTER allen Tagen desselben '
               'Signals liegt (Warnzeichen trägt bei ≥ 3 von 4)')
    for sig in ('E1–E5', 'beliebiger Tag über der 50er'):
        for sicht, dd in (('alle Titel', A[A.signal == sig]), ('Kraft · Gelände steigt · Rang ≥ 90', A[(A.signal == sig) & A.K])):
            ges = dd.groupby('ab', observed=True).rk70.mean()
            g = dd.groupby('stufe', observed=True)
            t = pd.DataFrame({'n': g.size(), 'Anteil %': (g.size() / len(dd) * 100).round(1),
                              'Ø R 20 T': g.rk20.mean().round(2), 'Ø R 70 T': g.rk70.mean().round(2)})
            je = dd.groupby(['stufe', 'ab'], observed=True).rk70.mean().unstack()
            t['R 70 T je Abschnitt'] = [' / '.join(f'{x:+.2f}' for x in je.loc[i]) for i in t.index]
            t['hinten'] = [int(sum(je.loc[i, a] < ges[a] for a in je.columns if je.loc[i, a] == je.loc[i, a])) for i in t.index]
            aus.append(f'--- {sig} · {sicht} · alle Tage: n {len(dd)}, Ø R 70 T {dd.rk70.mean():+.2f} '
                       f'({" / ".join(f"{x:+.2f}" for x in ges)}) ---\n' + t.to_string())
    B['ab'] = abschnitt(B.tag); B['rk'], B['rk50'] = B.r.clip(upper=20), B.r.clip(upper=50)
    APP = 'App: Livermore + 20er-Notbremse'
    je = B.groupby(['art', 'ab'], observed=True).rk.mean().unstack()
    g = B.groupby('art')
    t = pd.DataFrame({'n': g.size(), 'Ø R (gekappt 20)': g.rk.mean().round(2),
                      'Ø R (gekappt 50)': g.rk50.mean().round(2),
                      'Median R': g.r.median().round(2), 'Treffer %': g.r.apply(lambda s: (s > 0).mean() * 100).round(0),
                      '≥ 5 R %': g.r.apply(lambda s: (s >= 5).mean() * 100).round(1),
                      '≥ 10 R %': g.r.apply(lambda s: (s >= 10).mean() * 100).round(1),
                      'Tage Median': g.tage.median(), 'Tage Ø': g.tage.mean().round(0)})
    t['Ø R je Abschnitt'] = [' / '.join(f'{x:+.2f}' for x in je.loc[i]) for i in t.index]
    t['vorn ggü. App'] = [int(sum(je.loc[i, a] > je.loc[APP, a] for a in je.columns)) for i in t.index]
    aus.append('B · Führung nach dem Kauf · Kraft · Gelände steigt · Rang ≥ 90, E1–E5 · Kauf am Schluss, Anfangsstopp 3 ATR, '
               f'höchstens {MAX_T} Tage · vorn = Abschnitte mit Ø R (gekappt 20) über der App\n'
               + t.sort_values('Ø R (gekappt 20)', ascending=False).to_string())
    open(H + '/einstieg21_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
