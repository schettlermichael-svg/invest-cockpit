"""Fünf offene Messungen (03.12.2026, Micky: „dann machen wir jetzt 3,4,5“ – Punkt 4: Kauf am nächsten Schluss, 🩸-Regel,
▲▲▲ mit E1–E5, Position 2, Zahlentermin). Grundlage wie einstieg21.py: E1–E5 nach kern/einstieg.verlauf, Kauf am
Schluss, Anfangsstopp 3 ATR (im Markt). Zwei Ausstiege: fest 70 Tage (Ø R gekappt bei 10 R, unser Maßstab) und der
Kronleuchter 8 ATR wie in der App seit 03.12.2026 (höchstens 250 Tage, Ø R gekappt bei 20 R; am Datenende zum letzten
Schluss bewertet). Truppe = Kraft · Gelände steigt · Rang ≥ 90.
 1 · Kauf am nächsten Schluss: dieselben Signale, Kauf einen Tag später zum Schluss (Stopp 3 ATR von dort).
 2 · 🩸: VIX-Rang (10 Jahre) am Kauftag < 50 · 50–80 · ≥ 80.
 3 · ▲▲▲ = Klasse Garde/Angriff + 💰 Geld grün + führt aus der Korrektur (wie dreifach2.py / fuehrt_note.zeichen).
 4 · Position 2: Folge je Titel mit dem Kronleuchter – erste Position (keine offen) · zweite im Gewinn (erste offen und
     Schluss über ihrem Kauf, Mickys Regel) · zweite im Verlust (zum Vergleich). Je Titel höchstens eine zweite zugleich.
 5 · Zahlentermin: a) nächste Zahlen binnen 1–5 / 6–15 Handelstagen nach dem Kauf oder später (Gewinndaten Yahoo,
     daten/fundament, nur Titel mit Daten) · b) Kauf nach der Reaktion: Schluss des Reaktionstags (Meldetag, bei
     „nach Schluss“ der Tag danach) ≥ +5 % bzw. ≥ +10 % zum Schluss davor und Schluss in der oberen Tageshälfte –
     ohne E-Signal, alle Titel und Truppe; Vergleich beliebiger Tag über der 50er.
hinten/vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 gegen den Vergleich der Zeile darüber.
Aufruf: python3 einstieg22.py <teil 0–3> → ein22_teil<n>.pkl ; … auswerten"""
import os, sys, io, json, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
import fuehrt_note as fn
import relativ4 as r4
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')   # messung hat ein eigenes einstieg.py
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0
FUND = os.path.join(H, '..', 'InvestCockpit', 'daten', 'fundament')


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def r_kron(o, l, c, atr, s, ein, st0):
    """Kronleuchter 8 ATR → (R, Tage, Tage bis der Stopp den Kauf sichert – sonst die Tage selbst)."""
    n = len(c); W = min(MAX_T, n - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    sicher = np.nonzero(stp >= ein)[0]
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0), k + 1, (int(sicher[0]) + 1 if len(sicher) and sicher[0] < k else k + 1)
    return (c[s + W] - ein) / (ein - st0), W, (int(sicher[0]) + 1 if len(sicher) else W)


def termine(tk):
    p = os.path.join(FUND, f'{tk}.json')
    if not os.path.exists(p):
        return None
    try:
        g = pd.read_json(io.StringIO(json.load(open(p))['gewinne']), orient='split')
        return g
    except Exception:  # noqa: BLE001
        return None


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
    vix = pd.read_csv(H + '/../InvestCockpit/daten/markt/_VIX.csv', index_col=0, parse_dates=True)['Close']
    vrang = vix.rolling(2520, min_periods=252).apply(lambda x: (x[:-1] < x[-1]).mean() * 100, raw=True)
    E, Z = [], []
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
            atr = vcp_zone.atr(df).to_numpy(float)
            m50 = pd.Series(c).rolling(50).mean().to_numpy()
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
            muede = (fs == 'Ermüdend').to_numpy() | (fb == 'Ermüdend').to_numpy()
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            geld_gruen = (vz == 2) & ~muede
            garde_angriff = ok & ((vf & (vz >= 1)) | (stg & ~vf & geld_gruen))   # KL: vorne+grün/gelb, steigt+grün
            fu = pd.Series(fn.zeichen(df)[0], index=r4.SP.index).reindex(idx).fillna(False).to_numpy(bool)
            dreifach = garde_angriff & geld_gruen & fu
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool); top = rg >= 90
            K = kraft & gel & top
            vr = vrang.reindex(idx, method='ffill').to_numpy()
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            g = termine(tk)
            naechst = np.full(n, np.nan)
            reakt = np.zeros(n, int)                     # Reaktionstag: 1 = ≥ +5 %, 2 = ≥ +10 %
            if g is not None and len(g):
                tage = []
                for t_, ns in zip(pd.to_datetime(g.index), g['nach_schluss'] if 'nach_schluss' in g else [False] * len(g)):
                    j = int(idx.searchsorted(t_))
                    if j >= n:
                        continue
                    j = j + 1 if (bool(ns) and idx[j] == t_) else j
                    if j < n:
                        tage.append(j)
                tage = np.array(sorted(set(tage)))
                if len(tage):
                    pos_ = np.searchsorted(tage, i_, side='right')
                    has = pos_ < len(tage)
                    naechst[has] = tage[pos_[has]] - i_[has]
                    for j in tage:
                        if 1 <= j < n and h[j] > l[j]:
                            ch = c[j] / c[j - 1] - 1
                            if ch >= 0.05 and (c[j] - l[j]) / (h[j] - l[j]) >= 0.5:
                                reakt[j] = 2 if ch >= 0.10 else 1
            # Signale E1–E5 + Position 1/2 (Folge mit dem Kronleuchter, nur Truppe)
            p1_bis, p1_ein = -1, np.nan; p2_bis = -1
            for s in np.nonzero(e_any & gueltig)[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                r70 = r_fest(o, l, c, s, ein, st0, 70); rk, dk, ds = r_kron(o, l, c, atr, s, ein, st0)
                s2 = s + 1
                ein2, st2 = c[s2], c[s2] - 3 * atr[s2]
                r70n = r_fest(o, l, c, s2, ein2, st2, 70); rkn, _, _ = r_kron(o, l, c, atr, s2, ein2, st2)
                pos = ''
                if K[s]:
                    if s > p1_bis:
                        pos = 'erste Position'; p1_ein = ein; p1_bis = s + dk
                    elif s > p2_bis:
                        pos = 'zweite im Gewinn' if ein > p1_ein else 'zweite im Verlust'
                        p2_bis = s + dk
                E.append((tk, idx[s], bool(K[s]), bool(dreifach[s]), vr[s], naechst[s], g is not None, pos,
                          r70, rk, dk, ds, r70n, rkn))
            # Zahlen-Reaktion und Vergleich
            for s in np.nonzero(((reakt > 0) | ((i_ % 5 == 0) & (c > m50))) & gueltig)[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                rk, _, _ = r_kron(o, l, c, atr, s, ein, st0)
                art = ('Reaktion ≥ +10 %' if reakt[s] == 2 else 'Reaktion +5–10 %') if reakt[s] else 'beliebiger Tag über der 50er'
                if not reakt[s] and g is None:
                    continue
                Z.append((tk, idx[s], art, bool(K[s]), r_fest(o, l, c, s, ein, st0, 70), rk))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(E, columns=['tk', 'tag', 'K', 'dreifach', 'vix', 'naechst', 'hat_termine', 'pos',
                                           'r70', 'rk', 'dk', 'ds', 'r70n', 'rkn']),
                  pd.DataFrame(Z, columns=['tk', 'tag', 'art', 'K', 'r70', 'rk'])), f'{H}/ein22_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def tabelle(d, spalte, basis=None):
    """Je Gruppe: n, Ø R 70 T (gekappt 10), Ø R Kronleuchter (gekappt 20), je Abschnitt und vorn/hinten gegen basis."""
    d = d.copy(); d['ab'] = abschnitt(d.tag)
    d['k70'], d['kk'] = d.r70.clip(upper=10), d.rk.clip(upper=20)
    g = d.groupby(spalte, observed=True)
    t = pd.DataFrame({'n': g.size(), 'Ø R 70 T': g.k70.mean().round(2), 'Ø R Kronleuchter': g.kk.mean().round(2)})
    je = d.groupby([spalte, 'ab'], observed=True).kk.mean().unstack()
    t['Kronleuchter je Abschnitt'] = [' / '.join(f'{x:+.2f}' for x in je.loc[i]) for i in t.index]
    if basis is not None and basis in je.index:
        t[f'vorn ggü. {basis}'] = [int(sum(je.loc[i, a] > je.loc[basis, a] for a in je.columns if je.loc[i, a] == je.loc[i, a]))
                                   for i in t.index]
    return t.to_string()


def auswerten():
    T = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein22_teil[0-3].pkl'))]
    E = pd.concat([t[0] for t in T]).replace([np.inf, -np.inf], np.nan)   # ATR 0 am Folgetag (selten)
    Z = pd.concat([t[1] for t in T]).replace([np.inf, -np.inf], np.nan)
    aus = ['E1–E5 · Kauf am Schluss, Anfangsstopp 3 ATR · Ø R 70 T gekappt bei 10 R · Kronleuchter 8 ATR (≤ 250 T) gekappt '
           'bei 20 R · Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kronleuchter)']
    for sicht, d in (('alle Titel', E), ('Kraft · Gelände steigt · Rang ≥ 90', E[E.K])):
        # 1 · nächster Schluss
        x = pd.concat([d.assign(wann='am Signaltag'), d.assign(wann='am nächsten Schluss', r70=d.r70n, rk=d.rkn)])
        aus.append(f'1 · Kauf am Signaltag oder am nächsten Schluss · {sicht}\n' + tabelle(x, 'wann', 'am Signaltag'))
        # 2 · VIX
        y = d.assign(vixst=pd.cut(d.vix, [-1, 50, 80, 101], labels=['VIX-Rang < 50', 'VIX-Rang 50–80', 'VIX-Rang ≥ 80 (🩸)']))
        aus.append(f'2 · 🩸 VIX-Rang am Kauftag · {sicht}\n' + tabelle(y, 'vixst', 'VIX-Rang < 50'))
    # 3 · ▲▲▲
    d = E.assign(gr=np.where(E.dreifach, '▲▲▲', 'ohne ▲▲▲'))
    aus.append('3 · ▲▲▲ mit E1–E5 · alle Titel\n' + tabelle(d, 'gr', 'ohne ▲▲▲'))
    d = E[E.K].assign(gr=np.where(E[E.K].dreifach, '▲▲▲', 'ohne ▲▲▲'))
    aus.append('3 · ▲▲▲ mit E1–E5 · innerhalb der Truppe\n' + tabelle(d, 'gr', 'ohne ▲▲▲'))
    # 4 · Position 2
    d = E[E.K & (E.pos != '')]
    aus.append('4 · Position 2 (Truppe, Kronleuchter-Folge je Titel)\n' + tabelle(d, 'pos', 'erste Position'))
    # 5a · Zahlentermin
    for sicht, d in (('alle Titel mit Gewinndaten', E[E.hat_termine]), ('Truppe mit Gewinndaten', E[E.hat_termine & E.K])):
        y = d.assign(zt=pd.cut(d.naechst, [0, 5, 15, 10000], labels=['Zahlen in 1–5 T', 'Zahlen in 6–15 T', 'Zahlen später']))
        aus.append(f'5a · Nächster Zahlentermin nach dem Kauf · {sicht}\n' + tabelle(y, 'zt', 'Zahlen später'))
    # 5b · Reaktion
    for sicht, d in (('alle Titel mit Gewinndaten', Z), ('Truppe', Z[Z.K])):
        aus.append(f'5b · Kauf nach positiver Zahlen-Reaktion (Schluss obere Hälfte) · {sicht}\n'
                   + tabelle(d, 'art', 'beliebiger Tag über der 50er'))
    open(H + '/einstieg22_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
