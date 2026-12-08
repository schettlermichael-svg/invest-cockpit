"""Verstärker zusammen und Frühindikator des Geländes (einstieg51.py, 08.12.2026, Micky: „miss das einmal durch. das wäre
noch interessant. und ob unsere Leader wirklich nur steigendes gelände brauchen. meistens ist es ja so, dass wenn das
gelände steigt und man erst dann positionen eingeht die gefahr besteht, dass der titel schon deutlich davongezogen ist.
eventuell bräuchten wir einen frühindikator, der steigendes gelände aufspüren kann.“).

Fälle: Einstiege E1–E7 (kern/einstieg.verlauf, Regeln der App von heute) in der Kraft (Garde/Angriff-Rechnung wie
einstieg47) mit Rang ≥ 70 – OHNE die Bedingung Gelände; dazu jeder 5. Tag derselben Gruppe als beliebiger Tag.
Heutiges Maß: Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20). 10 Jahre, ohne 15.02.–31.05.2020.
Verstärker je Fall (am Schluss des Kauftags, nur Bekanntes):
 ▲▲▲  Klasse Garde/Angriff + 💰 Geld grün + führt aus der Korrektur (wie einstieg22 / fuehrt_note.zeichen)
 🚩   Rückeroberung: Front gefallen, ältere Stellung der letzten 2 Jahre darüber (wie einstieg28 / livermore)
 ✚4h  50er über der 200er auf 4 Stunden, Kreuzung höchstens 20 Handelstage alt (wie rueckenwind._kreuz_4h) – nur wo
      30-Minuten-Kerzen da sind (Dez. 2024 – 04.11.2026)
Teil A · Verstärker zusammen: Truppe (Kraft · Gelände steigt · Rang ≥ 70), E1–E7 nach Zahl und Art der Verstärker;
         10 Jahre ▲▲▲ × 🚩, 2 Jahre dazu ✚4h. Vergleich: E1–E7 der Truppe ohne Verstärker.
Teil B · Gelände: Kraft · Rang ≥ 70, E1–E7 je Zustand des Marktes am Kauftag: Gelände steigt (heute: SPY über seiner
         200er, die höher steht als vor 20 Tagen) · Vorlauf (Frühindikator an, Gelände noch nicht) · beides aus.
         Frühindikatoren: SPY über steigender 50er · SPY über der 200er · Follow-Through-Day (O'Neil) · Breite > 60 %
         über ihrer 50er · Breiten-Schub · mehr 52-Wochen-Hochs als -Tiefs · Anführer gesund (Rang ≥ 80 zu > 60 %
         über ihrer 50er) · Nasdaq 100 über steigender 50er. Dazu der Vorlauf in Tagen und was der Markt und die
         Anführer bis zum Einschalten des Geländes schon gelaufen sind.
         Und: Leader (▲▲▲ oder 🚩) bei NICHT steigendem Gelände.
vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (2 Jahre: 4 Zeiträume à 4,5 Monate) über der Vergleichszeile.
Aufruf: python3 einstieg51.py <teil 0–3> → ein51_teil<n>.pkl ; python3 einstieg51.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = '/home/claude/invest-cockpit/kern'; sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import fuehrt_note as fn
import relativ4 as r4
import vcp_zone, einstieg, tiefe, tpo_daten, livermore

FE = ('Führend', 'Erstarkend')
TPO = H + '/tpo_in/tpo'
ZWEI_JAHRE = pd.DateOffset(years=2)
K4_TAGE = 20
VON, BIS = pd.Timestamp('2025-02-01'), pd.Timestamp('2026-08-31')
GRENZEN = [VON, pd.Timestamp('2025-06-15'), pd.Timestamp('2025-11-01'), pd.Timestamp('2026-03-15'), BIS]


def kreuzungen(kurz, lang, pause=10):
    ue = (kurz > lang).to_numpy()
    gueltig = (kurz.notna() & lang.notna()).to_numpy()
    vorher = pd.Series(np.where(gueltig, ue, np.nan)).shift(1).rolling(pause, min_periods=pause).max().to_numpy()
    return ue & gueltig & (vorher == 0), ue & gueltig


def rueck_am(nb, c, a, idx, i):
    """🚩 am Ende von Tag i: Front (letzter Pivotal Point oben) gefallen, eine stehende Stellung der 2 Jahre darüber."""
    ab = idx[i] - ZWEI_JAHRE
    stehend = []
    for p_ in nb['pivotal']:
        if p_['gesetzt_i'] > i or pd.Timestamp(p_['tag']) < ab:
            continue
        cc, aa = c[p_['i'] + 1:i + 1], a[p_['i'] + 1:i + 1]
        weg = (cc > p_['preis'] + aa).any() if p_['art'] == 'hoch' else (cc < p_['preis'] - aa).any()
        if not weg:
            stehend.append(p_)
    if not any(p_['preis'] > c[i] for p_ in stehend):
        return False
    hochs = [p_ for p_ in nb['pivotal'] if p_['gesetzt_i'] <= i and p_['art'] == 'hoch']
    return bool(hochs) and not any(p_ is hochs[-1] for p_ in stehend)


def k4_reihe(tk, df):
    """✚4h je Tag (1.0/0.0) oder NaN ohne 30-Minuten-Kerzen."""
    n = len(df); aus = np.full(n, np.nan)
    pt = f'{TPO}/{tk}.csv'
    if not os.path.exists(pt):
        return aus
    d30 = pd.read_csv(pt, index_col=0, parse_dates=True)
    if len(d30) < 13 * 250:
        return aus
    d30 = tpo_daten.ausrichten(d30, df)
    if d30 is None or not len(d30):
        return aus
    k4 = tiefe.vier_stunden(d30)
    if k4 is None or len(k4) < 260:
        return aus
    hoch, ueber = kreuzungen(k4['Close'].rolling(50).mean(), k4['Close'].rolling(200).mean())
    tagpos = pd.Series(np.arange(n), index=df.index.normalize())
    di = tagpos.reindex(k4.index.normalize()).to_numpy()
    kreuz_tag = pd.Series(np.where(hoch, di, np.nan)).ffill().to_numpy()
    gerechnet = k4['Close'].rolling(200).mean().notna().to_numpy()
    for j in range(len(k4)):                       # die letzte 4-Std.-Kerze des Tages zählt (spätere überschreiben)
        d = di[j]
        if d != d or not gerechnet[j]:
            continue
        d = int(d)
        aus[d] = float(bool(ueber[j]) and kreuz_tag[j] == kreuz_tag[j] and d - kreuz_tag[j] <= K4_TAGE)
    return aus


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
    zeilen = []
    for tk in sorted(rv.index)[teil::4][:int(os.environ.get("NUR", "100000"))]:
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
            garde_angriff = ok & ((vf & (vz >= 1)) | (stg & ~vf & geld_gruen))
            fu = pd.Series(fn.zeichen(df)[0], index=r4.SP.index).reindex(idx).fillna(False).to_numpy(bool)
            dreifach = garde_angriff & geld_gruen & fu
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & kraft & (np.nan_to_num(rg) >= 70) & ~corona
            if not gueltig.any():
                continue
            ve = einstieg.verlauf(df)
            sig = np.zeros(n, bool)
            for k in ve:
                sig |= ve[k]
            nb = livermore.notizbuch(df)
            k4 = k4_reihe(tk, df)
            for s in np.nonzero(gueltig & (sig | (i_ % 5 == 0)))[0]:
                es = ''.join(k[1] for k in sorted(ve) if ve[k][s])
                rk = e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s])
                ru = bool(rueck_am(nb, c, atr, idx, s)) if (sig[s] and nb) else False
                zeilen.append((tk, idx[s], es, bool(sig[s]), bool(i_[s] % 5 == 0), rg[s], bool(dreifach[s]), ru,
                               k4[s], rk))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'e', 'sig', 'bel', 'rang', 'drei', 'rueck', 'k4', 'rk']),
                 f'{H}/ein51_teil{teil}.pkl')


# ───────────────────────── Auswertung ─────────────────────────

def linie(s, n, v):
    m = s.rolling(n).mean()
    return m, m > m.shift(v)


def markt():
    """Zustände des Marktes je Tag (Schluss): Gelände heute und die Frühindikatoren."""
    C, _, spy = kr.matrizen()
    C = C[C.notna().sum(axis=1) > 0.5 * C.notna().sum(axis=1).max()]
    S = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
    sp, vol = S['Close'], S['Volume']
    m200, st200 = linie(sp, 200, 20); m50, st50 = linie(sp, 50, 10)
    gel = (sp > m200) & st200
    q = pd.read_csv(H + '/kurse/QQQ.csv', index_col=0, parse_dates=True)['Close']; qm, qst = linie(q, 50, 10)
    m50t = C.rolling(50, min_periods=45).mean()
    ueb50 = (C > m50t).where(m50t.notna()).astype(float)
    breite = (ueb50.sum(axis=1) / ueb50.count(axis=1).replace(0, np.nan)).reindex(sp.index).ffill()
    schub = (breite - breite.shift(10) >= 0.25).astype(float).replace(0, np.nan).ffill(limit=40).fillna(0).astype(bool)
    hmax, lmin = C.rolling(252, min_periods=200).max(), C.rolling(252, min_periods=200).min()
    nh = (C >= hmax).sum(axis=1).rolling(10).sum(); nl = (C <= lmin).sum(axis=1).rolling(10).sum()
    hochs = (nh > nl).reindex(sp.index).ffill().fillna(False)
    Rg = pd.read_pickle(H + '/rang.pkl').reindex(C.index).reindex(columns=C.columns)
    an = ueb50.where(Rg >= 80)
    anf = ((an.sum(axis=1) / an.count(axis=1).replace(0, np.nan)) > 0.6).reindex(sp.index).ffill().fillna(False)
    ftd = follow_through(sp, vol)
    F = {'SPY über steigender 50er': (sp > m50) & st50,
         'SPY über der 200er (200er egal)': sp > m200,
         "Follow-Through-Day (O'Neil)": ftd,
         'Breite > 60 % über ihrer 50er': breite > 0.6,
         'Breiten-Schub (+25 Punkte in 10 T, 40 T gültig)': schub,
         'mehr 52W-Hochs als -Tiefs (10 T)': hochs,
         'Anführer gesund (Rang ≥ 80 zu > 60 % über 50er)': anf,
         'Nasdaq 100 über steigender 50er': ((q > qm) & qst).reindex(sp.index).fillna(False)}
    return gel.fillna(False), {k: v.reindex(sp.index).fillna(False).astype(bool) for k, v in F.items()}, sp, C, Rg


def follow_through(sp, vol, schwelle=0.0125, korrektur=0.08, spaet=30, dauer=60):
    """O'Neil: nach einem Tief, das ≥ 8 % unter dem Hoch der 250 Tage liegt, an Tag 4–30 des Erholungsversuchs ein
    Schluss ≥ +1,25 % mit mehr Volumen als am Vortag. Gilt 60 Handelstage, außer der Schluss fällt vorher unter das
    Tief des Versuchs."""
    c, v = sp.to_numpy(float), vol.to_numpy(float)
    hoch = pd.Series(c).rolling(250, min_periods=60).max().to_numpy()
    an = np.zeros(len(c), bool)
    tief_i, aktiv, tief, seit = None, False, None, 0
    for i in range(1, len(c)):
        if aktiv:
            if c[i] < tief:
                aktiv, tief_i = False, i                       # unter das Tief: neuer Versuch ab hier
            elif i - seit > dauer:
                aktiv, tief_i = False, None
            else:
                an[i] = True
            continue
        if c[i] <= (1 - korrektur) * hoch[i] and (tief_i is None or c[i] < c[tief_i]):
            tief_i = i                                         # neues Tief in der Korrektur
        if tief_i is None:
            continue
        tag = i - tief_i
        if tag > spaet:
            tief_i = None
            continue
        if tag >= 4 and c[i] / c[i - 1] - 1 >= schwelle and v[i] > v[i - 1]:
            aktiv, tief, an[i], seit = True, c[tief_i], True, i
    return pd.Series(an, index=sp.index)


def abschnitt2(t):
    return pd.cut(pd.to_datetime(t), GRENZEN, labels=['A', 'B', 'C', 'D'], right=False)


def mass(x, vgl_je, ab='abschn'):
    if len(x) < 30:
        return len(x), np.nan, '', ''
    je = x.groupby(ab, observed=True).kk.mean()
    vorn = int(sum(je.get(a, np.nan) > vgl_je.get(a, np.nan) for a in vgl_je.index))
    return len(x), round(x.kk.mean(), 2), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in vgl_je.index), vorn


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
    gel, F, sp, C, Rg = markt()
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    E = D[D.sig].copy(); B = D[D.bel].copy()
    aus = [__doc__.split('\n')[0], '']

    # ── Teil A ──
    T = E[E.gel & (E.rang >= 70)].copy()
    T['leader'] = np.where(T.drei & T.rueck, '▲▲▲ + 🚩', np.where(T.drei, 'nur ▲▲▲', np.where(T.rueck, 'nur 🚩', 'ohne')))
    ohne = T[T.leader == 'ohne']; oj = ohne.groupby('abschn', observed=True).kk.mean()
    zz = [('Truppe E1–E7 alle',) + mass(T, oj)]
    for g in ('ohne', 'nur ▲▲▲', 'nur 🚩', '▲▲▲ + 🚩'):
        zz.append((g,) + mass(T[T.leader == g], oj))
    zz.append(('▲▲▲ (mit oder ohne 🚩)',) + mass(T[T.drei], oj))
    zz.append(('🚩 (mit oder ohne ▲▲▲)',) + mass(T[T.rueck], oj))
    aus.append('--- A1 · Truppe, 10 Jahre: ▲▲▲ und 🚩 einzeln und zusammen (vorn gegen „ohne“) ---')
    aus.append(pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R', 'je Abschnitt 17-19/20-21/22-23/24-26',
                                         'vorn (von 4)']).to_string(index=False))
    T2 = T[(T.tag >= VON) & (T.tag < BIS) & T.k4.notna()].copy()
    T2['abschn'] = abschnitt2(T2.tag); T2['k4b'] = T2.k4 > 0.5
    T2['zahl'] = T2.drei.astype(int) + T2.rueck.astype(int) + T2.k4b.astype(int)
    o2 = T2[T2.zahl == 0].groupby('abschn', observed=True).kk.mean()
    zz = [('Truppe E1–E7 alle (2 Jahre)',) + mass(T2, o2)]
    for z_ in range(4):
        zz.append((f'{z_} Verstärker',) + mass(T2[T2.zahl == z_], o2))
    for nm, m in (('nur ✚4h', T2.k4b & ~T2.drei & ~T2.rueck), ('nur ▲▲▲', T2.drei & ~T2.k4b & ~T2.rueck),
                  ('nur 🚩', T2.rueck & ~T2.k4b & ~T2.drei), ('✚4h + ▲▲▲', T2.k4b & T2.drei & ~T2.rueck),
                  ('✚4h + 🚩', T2.k4b & T2.rueck & ~T2.drei), ('▲▲▲ + 🚩', T2.drei & T2.rueck & ~T2.k4b),
                  ('✚4h + ▲▲▲ + 🚩', T2.k4b & T2.drei & T2.rueck), ('✚4h (mit allem)', T2.k4b)):
        zz.append((nm,) + mass(T2[m], o2))
    aus += ['', '--- A2 · Truppe, 2 Jahre (30-Minuten-Kerzen): ✚4h, ▲▲▲, 🚩 nach Zahl und Art (vorn gegen 0 Verstärker; '
                'Zeiträume A Feb–Jun 25 · B Jun–Okt 25 · C Nov 25–Mär 26 · D Mär–Aug 26) ---',
            pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R', 'je Zeitraum A/B/C/D', 'vorn (von 4)']).to_string(index=False)]

    # ── Teil B ──
    K = E[E.rang >= 70].copy()
    bj = B[B.rang >= 70].groupby('abschn', observed=True).kk.mean()
    aus += ['', f'--- B1 · Kraft · Rang ≥ 70, E1–E7, je Gelände (vorn gegen den beliebigen Tag derselben Gruppe, jedes '
                f'Gelände: Ø {B[B.rang >= 70].kk.mean():+.2f} R) ---']
    zz = [('Gelände steigt (heute)',) + mass(K[K.gel], bj), ('Gelände steigt nicht',) + mass(K[~K.gel], bj)]
    aus.append(pd.DataFrame(zz, columns=['Zustand', 'n', 'Ø R', 'je Abschnitt', 'vorn']).to_string(index=False))
    nie = K[~K.gel]
    zz = []
    for nm, f in F.items():
        an = f.reindex(K.tag).fillna(False).to_numpy(bool)
        vor = K[an & ~K.gel.to_numpy()]; aus_ = K[~an & ~K.gel.to_numpy()]
        aj = aus_.groupby('abschn', observed=True).kk.mean()
        n1, r1, j1, v1 = mass(vor, aj); n0, r0, j0, _ = mass(aus_, aj)
        tage = (f & ~gel).loc['2017-01-01':'2026-08-31'].mean()
        zz.append((nm, f'{tage:.0%}', n1, r1, j1, v1, n0, r0, j0))
    aus += ['', '--- B2 · Vorlauf: Frühindikator an, Gelände steigt noch nicht – gegen „beides aus“ (Kraft · Rang ≥ 70, '
                'E1–E7; Tage = Anteil aller Handelstage im Vorlauf) ---',
            pd.DataFrame(zz, columns=['Frühindikator', 'Tage', 'n Vorlauf', 'Ø R Vorlauf', 'je Abschnitt', 'vorn',
                                      'n aus', 'Ø R aus', 'je Abschnitt aus']).to_string(index=False),
            f'(zum Vergleich: Gelände steigt nicht insgesamt {nie.kk.mean():+.2f} R, n {len(nie)}; Gelände steigt '
            f'{K[K.gel].kk.mean():+.2f} R)']

    # Vorlauf in Tagen und verpasster Lauf
    g = gel.astype(int); start = g.index[(g.diff() == 1) & (g.rolling(21).sum().shift(1) == 0)]
    start = start[(start >= '2017-01-01') & (start <= '2026-08-31')]
    C2 = C.reindex(sp.index).ffill(limit=5)
    zz = []
    for nm, f in F.items():
        vl, msp, man = [], [], []
        for t in start:
            i = sp.index.get_loc(t)
            w = f.iloc[max(0, i - 120):i + 1].to_numpy()
            if not w[-1] and not w[-2]:
                continue
            k = len(w) - 1
            while k > 0 and w[k - 1]:
                k -= 1
            t0 = sp.index[max(0, i - 120) + k]
            vl.append((sp.index.get_loc(t) - sp.index.get_loc(t0)))
            msp.append(sp.loc[t] / sp.loc[t0] - 1)
            an_ = Rg.reindex(sp.index).loc[t0]
            tks = an_[an_ >= 90].index
            if len(tks):
                man.append((C2.loc[t, tks] / C2.loc[t0, tks] - 1).median())
        zz.append((nm, f'{len(vl)} von {len(start)}', int(np.median(vl)) if vl else None,
                   f'{np.median(msp):+.1%}' if msp else '', f'{np.median(man):+.1%}' if man else ''))
    aus += ['', f'--- B3 · Wie früh? Je Einschalten des Geländes (nach ≥ 20 Tagen aus, {len(start)} Mal seit 2017): '
                f'war der Frühindikator schon an, seit wie vielen Handelstagen (Median), was SPY und die Anführer '
                f'(Rang ≥ 90 am Einschalttag des Indikators) bis zum Gelände schon gelaufen sind ---',
            pd.DataFrame(zz, columns=['Frühindikator', 'vorher an', 'Vorlauf T', 'SPY bis Gelände',
                                      'Anführer bis Gelände']).to_string(index=False),
            'Einschalttage des Geländes: ' + ', '.join(f'{t:%d.%m.%y}' for t in start)]

    # Leader bei nicht steigendem Gelände
    G0 = K[~K.gel]; gj = G0[~G0.drei & ~G0.rueck].groupby('abschn', observed=True).kk.mean()
    zz = [('E1–E7 ohne Leader',) + mass(G0[~G0.drei & ~G0.rueck], gj), ('▲▲▲',) + mass(G0[G0.drei], gj),
          ('🚩',) + mass(G0[G0.rueck], gj), ('▲▲▲ oder 🚩',) + mass(G0[G0.drei | G0.rueck], gj)]
    aus += ['', '--- B4 · Leader bei NICHT steigendem Gelände (Kraft · Rang ≥ 70, E1–E7; vorn gegen ohne Leader) ---',
            pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R', 'je Abschnitt', 'vorn']).to_string(index=False)]
    open(H + '/einstieg51_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    if sys.argv[1] == 'auswerten':
        auswerten()
    else:
        main(int(sys.argv[1]))
