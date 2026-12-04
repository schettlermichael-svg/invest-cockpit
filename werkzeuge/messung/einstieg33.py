"""Gruppe 3 und 4 der Inventur im heutigen Maß, Teil 1 (einstieg33.py, 04.12.2026, Micky: „okay. dann mach das“):
alle Zeichen aus Kurs und Volumen des Titels, die die App zeigt, dazu die Zustände der Rückenwind-Liste.
Ebene Tag, 10 Jahre, alle Titel, Corona 15.02.–31.05.2020 ausgelassen, ohne Blick in die Zukunft.
Maß: Kauf am Schluss, Stopp 3 ATR, Kronleuchter-Exit 8 ATR (≤ 250 T, gekappt 20) und Ø R fest 70 T (gekappt 10),
Treffer = +30 % in 120 T. vor −10 %. vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kron) über der Vergleichszeile.

Zwei Blickwinkel je Zeichen:
  1 · als Kauftag – Ereignis: am Tag, an dem es entsteht (nach mindestens 10 Tagen ohne), gegen den beliebigen Tag;
      Zustand: Tage mit gegen Tage ohne (jeder 5. Tag)
  2 · als Zeichen am Einstieg – E1–E6 mit dem Zeichen (Ereignis in den 10 Tagen bis zum Signaltag, Zustand am Tag)
      gegen E1–E6 ohne
Umfeld: alle Titel · Gelände steigt · Truppe (Kraft · Gelände steigt · Rang ≥ 70).

Zeichen (Regeln aus kern/zeichen.py, kern/rueckenwind.py, kern/livermore.py, kern/vcp_zone.py, Stand 04.12.2026):
  Volumen (zeichen.akkumulation, 20 T.): Akkumulation · Distribution · verdeckte Abgabe (≥ 3 Tage im Plus mit Volumen,
    Schluss im unteren Drittel) · Pocket Pivot (Morales/Kacher)
  Umkehrkerzen (zeichen.umkehr, Nison, an Marken: 52W-Hoch/-Tief vor dem Tag, Front und Unterkante der Spanne am
    Tag – vcp_zone.zone wie die App): Hammer, Engulfing ↑, Morning Star (Stärke) · Shooting Star, Engulfing ↓,
    Evening Star (Schwäche) – je bestätigt (Schluss am Folgetag jenseits des Körpers; Kauf am Folgetag)
  🧲 Absorption (zeichen.absorption): Volumen ≥ 2× Schnitt, Spanne ≤ 70 % der 20 T., nach Fall, Tief an einer Marke
  Spring · Upthrust (vcp_zone.spring_upthrust): Kauf am Tag, an dem der Schluss zurück in der Spanne ist
  Secondary Reaction · Secondary Rally (zeichen.secondary, Wendepunkte 2 ATR, bestätigt)
  Livermore Regel 10 (Notizbuch-Ereignisse): Aufwärtstrend vorbei · Abwärtstrend vorbei · Gefahrensignal auf/ab ·
    bestätigt auf/ab
  Tape Reading (zeichen.livermore): Ausbruch über/unter einen der letzten 4 Pivotal Points mit Umsatz über dem Schnitt ·
    Gefahrensignal am Tag (Schluss 2 ATR unter dem Tageshoch) · Umkehr am Tag (2 ATR über dem Tagestief) · Reaktion
    leise/laut (am 3. Tag einer Reaktion im Aufwärtstrend: Umsatz der 3 Tage gegen den 50-Tage-Schnitt)
  Zustände (rueckenwind): 🏜️ trocken (≤ 25 % unter dem Hoch, in 10 T. der leiseste Tag seit 50) · Volumen-Zufluss
    ≥ 1,1 / Abfluss < 0,9 (Volumen an steigenden ÷ fallenden Tagen, 50 T.) · CMF 20 > +0,05 / < −0,05 · 🦈 RS am
    Hoch vor dem Kurs · 🚀 Momentum (beste 2 % in 1, 3 oder 6 Monaten) · Klassen Garde, Angriff, 🐺 Einzelkämpfer,
    Vorhut, Rückzug · 💰 Geld grün/gelb/rot · Abstand zum 52W-Schlusshoch · Monat, Wochentag, Monatswechsel
Aufruf: python3 einstieg33.py <teil 0–3> → ein33_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone, livermore
import einstieg31 as e31

FE = ('Führend', 'Erstarkend')
PAUSE, NAH = 10, 10
EREIGNISSE = ['Akkumulation', 'Distribution', 'verdeckte Abgabe', 'Pocket Pivot',
              'Hammer', 'Engulfing ↑', 'Morning Star', 'Shooting Star', 'Engulfing ↓', 'Evening Star',
              '🧲 Absorption', 'Spring', 'Upthrust', 'Secondary Reaction', 'Secondary Rally',
              'Aufwärtstrend vorbei', 'Abwärtstrend vorbei', 'Gefahrensignal auf', 'Gefahrensignal ab',
              'bestätigt auf', 'bestätigt ab', 'Ausbruch über Pivotal Point', 'Bruch unter Pivotal Point',
              'Gefahrensignal am Tag', 'Umkehr am Tag', 'Reaktion leise', 'Reaktion laut']
SCHWAECHE = {'Distribution', 'verdeckte Abgabe', 'Shooting Star', 'Engulfing ↓', 'Evening Star', 'Upthrust',
             'Secondary Rally', 'Aufwärtstrend vorbei', 'Gefahrensignal auf', 'bestätigt ab', 'Bruch unter Pivotal Point',
             'Gefahrensignal am Tag', 'Reaktion laut'}
ZUSTAENDE = ['🏜️ trocken', 'Zufluss ≥ 1,1', 'Abfluss < 0,9', 'CMF > +0,05', 'CMF < −0,05', '🦈 RS-Hoch vor Kurs',
             '🚀 Momentum', 'Garde', 'Angriff', '🐺 Einzelkämpfer', 'Vorhut', 'Rückzug', '💰 grün', '💰 gelb', '💰 rot',
             'am Hoch (≤ 3 %)', '3–10 % unter dem Hoch', '10–25 % unter dem Hoch', '> 25 % unter dem Hoch',
             'Monatswechsel', 'Montag', 'Freitag']
EV_LV = {'auf_vorbei': 'Aufwärtstrend vorbei', 'ab_vorbei': 'Abwärtstrend vorbei', 'gefahr_auf': 'Gefahrensignal auf',
         'gefahr_ab': 'Gefahrensignal ab', 'bestaetigt_auf': 'bestätigt auf', 'bestaetigt_ab': 'bestätigt ab'}


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def zigzag_bestaetigt(h, l, a, f):
    """vcp_zone.zigzag Zeile für Zeile nachgebaut, mit dem Tag der Bestätigung → [(i, preis, art, bestätigt_am)]."""
    pk, r, ext = [], 0, 0
    for i in range(1, len(h)):
        if r == 0:
            hi, lo = int(np.argmax(h[:i + 1])), int(np.argmin(l[:i + 1]))
            if h[i] - l[lo] >= f * a[lo] and lo < i:
                pk.append((lo, l[lo], 'T', i)); r, ext = 1, i
            elif h[hi] - l[i] >= f * a[hi] and hi < i:
                pk.append((hi, h[hi], 'H', i)); r, ext = -1, i
            continue
        if r == 1:
            if h[i] >= h[ext]:
                ext = i
            elif h[ext] - l[i] >= f * a[ext]:
                pk.append((ext, h[ext], 'H', i)); r, ext = -1, i
        else:
            if l[i] <= l[ext]:
                ext = i
            elif h[i] - l[ext] >= f * a[ext]:
                pk.append((ext, l[ext], 'T', i)); r, ext = 1, i
    return pk


def zeichen_titel(df, nb):
    n = len(df); idx = df.index
    o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
    a = vcp_zone.atr(df).to_numpy(float)
    E = {k: np.zeros(n, bool) for k in EREIGNISSE}
    cs, vs = pd.Series(c), pd.Series(v)
    with np.errstate(invalid='ignore', divide='ignore'):
        # Volumen (zeichen.akkumulation)
        sch = vs.rolling(50).mean()
        auf, ab = cs > cs.shift(1), cs < cs.shift(1)
        hv = vs > sch
        lage = ((cs - pd.Series(l)) / (pd.Series(h) - pd.Series(l)).replace(0, np.nan))
        kauf = (auf & hv & (lage >= 2 / 3)).rolling(20).sum(); abg = (ab & hv & (lage <= 1 / 3)).rolling(20).sum()
        churn = (auf & hv & (lage <= 1 / 3)).rolling(20).sum()
        sal = kauf - abg
        E['Akkumulation'] = e31.erstes(((sal >= 3) & (kauf >= 2 * abg)).to_numpy())
        E['Distribution'] = e31.erstes(((sal <= -3) & (abg >= 2 * kauf)).to_numpy())
        E['verdeckte Abgabe'] = e31.erstes((churn >= 3).to_numpy())
        g10, g50 = cs.rolling(10).mean().to_numpy(), cs.rolling(50).mean().to_numpy()
        lg = lage.to_numpy()
        for i in range(60, n):
            if (c[i] > c[i - 1] and c[i] > g10[i] and c[i] > g50[i] and lg[i] >= 0.5 and c[i] <= g10[i] * 1.04
                    and c[i - 1] / c[i - 6] - 1 <= 0.03):
                vor_c, vor_v = c[i - 10:i], v[i - 10:i]
                abv = vor_v[vor_c < c[i - 11:i - 1]]
                if len(abv) and v[i] > abv.max():
                    E['Pocket Pivot'][i] = True
        # Marken: 52W-Hoch/-Tief vor dem Tag; Front und Unterkante nur an Kandidatentagen (vcp_zone.zone)
        m_hoch = pd.Series(h).rolling(252, min_periods=60).max().shift().to_numpy()
        m_tief = pd.Series(l).rolling(252, min_periods=60).min().shift().to_numpy()
        zcache = {}

        def zone_am(i):
            if i not in zcache:
                try:
                    z = vcp_zone.zone(df.iloc[:i + 1], nb)
                    zcache[i] = (float(z['oben']), float(z['unten'])) if z.get('zone') else None
                except Exception:  # noqa: BLE001
                    zcache[i] = None
            return zcache[i]

        def an_marke(i, preis):
            if m_hoch[i] == m_hoch[i] and abs(preis - m_hoch[i]) <= a[i]:
                return True
            if m_tief[i] == m_tief[i] and abs(preis - m_tief[i]) <= a[i]:
                return True
            z = zone_am(i)
            return bool(z and (abs(preis - z[0]) <= a[i] or abs(preis - z[1]) <= a[i]))
        sp = h - l
        for i in range(65, n - 1):
            if not sp[i] > 0:
                continue
            kp = abs(c[i] - o[i]); un, ob = min(o[i], c[i]) - l[i], h[i] - max(o[i], c[i])
            fiel, stieg = c[i - 1] < c[i - 6], c[i - 1] > c[i - 6]
            k1 = abs(c[i - 2] - o[i - 2]); f2, s2 = c[i - 2] < c[i - 7], c[i - 2] > c[i - 7]
            stern = k1 > 0 and abs(c[i - 1] - o[i - 1]) <= 0.35 * k1
            tr = []
            if fiel and kp > 0 and un >= 2 * kp and ob <= 0.1 * sp[i]:
                tr.append(('Hammer', 1, l[i]))
            if stieg and kp > 0 and ob >= 2 * kp and un <= 0.1 * sp[i]:
                tr.append(('Shooting Star', -1, h[i]))
            if fiel and c[i - 1] < o[i - 1] and c[i] > o[i] and o[i] <= c[i - 1] and c[i] >= o[i - 1]:
                tr.append(('Engulfing ↑', 1, l[i]))
            if stieg and c[i - 1] > o[i - 1] and c[i] < o[i] and o[i] >= c[i - 1] and c[i] <= o[i - 1]:
                tr.append(('Engulfing ↓', -1, h[i]))
            if (f2 and stern and c[i - 2] < o[i - 2] and max(o[i - 1], c[i - 1]) < c[i - 2] and c[i] > o[i]
                    and c[i] > (o[i - 2] + c[i - 2]) / 2):
                tr.append(('Morning Star', 1, l[i - 2:i + 1].min()))
            if (s2 and stern and c[i - 2] > o[i - 2] and min(o[i - 1], c[i - 1]) > c[i - 2] and c[i] < o[i]
                    and c[i] < (o[i - 2] + c[i - 2]) / 2):
                tr.append(('Evening Star', -1, h[i - 2:i + 1].max()))
            for name, sg, preis in tr:
                best = c[i + 1] > max(o[i], c[i]) if sg > 0 else c[i + 1] < min(o[i], c[i])
                if best and an_marke(i, preis):
                    E[name][i + 1] = True                               # Kauf am Tag der Bestätigung
        # 🧲 Absorption
        sp20 = pd.Series(sp).rolling(20).mean().shift().to_numpy(); v50 = vs.rolling(50).mean().shift().to_numpy()
        for i in range(65, n):
            if v50[i] > 0 and sp20[i] > 0 and v[i] >= 2 * v50[i] and sp[i] <= 0.7 * sp20[i] and c[i - 1] < c[i - 6] \
                    and an_marke(i, l[i]):
                E['🧲 Absorption'][i] = True
        # Spring / Upthrust (vcp_zone.spring_upthrust)
        for i in range(80, n):
            nt, nh = l[i] < l[i - 5:i].min(), h[i] > h[i - 5:i].max()
            if not (nt or nh) or not a[i] == a[i]:
                continue
            z = zone_am(i - 1)
            if not z:
                continue
            ob_, un_ = z
            for art, jen, tf in (('Spring', l[i] < un_, un_ - l[i]), ('Upthrust', h[i] > ob_, h[i] - ob_)):
                if not jen or tf > a[i]:
                    continue
                j = next((j for j in range(i, min(i + 3, n)) if un_ < c[j] < ob_), None)
                if j is not None:
                    E[art][j] = True
        # Secondary (bestätigte Wendepunkte, letzter höchstens 20 Tage alt)
        pk = zigzag_bestaetigt(h, l, a, vcp_zone.GROB)
        bis = 0
        for i in range(n):
            while bis < len(pk) and pk[bis][3] <= i:
                bis += 1
            if bis < 4:
                continue
            (_, a_, _, _), (_, b_, _, _), (_, m_, _, _), (il, l_, art, _) = pk[bis - 4:bis]
            if i - il > 20:
                continue
            if art == 'T' and m_ > a_ and l_ > b_ and c[i] > l_:
                E['Secondary Reaction'][i] = True
            if art == 'H' and m_ < a_ and l_ < b_ and c[i] < l_:
                E['Secondary Rally'][i] = True
        E['Secondary Reaction'] = e31.erstes(E['Secondary Reaction']); E['Secondary Rally'] = e31.erstes(E['Secondary Rally'])
        # Livermore: Regel 10 und Tape Reading
        pos = {t: k for k, t in enumerate(idx)}
        for t, k, _ in nb['ereignisse']:
            if k in EV_LV and t in pos:
                E[EV_LV[k]][pos[t]] = True
        piv = sorted(nb['pivotal'], key=lambda p_: p_['gesetzt_i'])
        v50b = vs.rolling(50).mean().shift(1).to_numpy()
        bis = 0
        for i in range(1, n):
            while bis < len(piv) and piv[bis]['gesetzt_i'] <= i - 1:
                bis += 1
            for p_ in piv[max(0, bis - 4):bis]:
                if p_['i'] >= i or not v50b[i] > 0 or v[i] <= v50b[i]:
                    continue
                if p_['art'] == 'hoch' and c[i] > p_['preis'] >= c[i - 1]:
                    E['Ausbruch über Pivotal Point'][i] = True
                if p_['art'] == 'tief' and c[i] < p_['preis'] <= c[i - 1]:
                    E['Bruch unter Pivotal Point'][i] = True
            if a[i] == a[i] and h[i] - c[i] >= livermore.SCHWUNG * a[i]:
                E['Gefahrensignal am Tag'][i] = True
            elif a[i] == a[i] and c[i] - l[i] >= livermore.SCHWUNG * a[i]:
                E['Umkehr am Tag'][i] = True
        jt = nb['je_tag']; lauf = 0
        for i in range(n):
            sp_, tr_ = jt[i]
            gegen = tr_ == 'AT' and sp_ in ('NR', 'SR')                          # Reaktion im Aufwärtstrend
            lauf = lauf + 1 if gegen else 0
            if lauf == 3 and v50b[i] > 0:
                q = v[i - 2:i + 1].mean() / v50b[i]
                E['Reaktion leise' if q < 1 else 'Reaktion laut'][i] = True
    return E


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
            nb = livermore.notizbuch(df)
            if not nb:
                continue
            idx = df.index; n = len(df)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            atr = vcp_zone.atr(df).to_numpy(float)
            E = zeichen_titel(df, nb)
            et, br = rv.at[tk, 'etf'], rv.at[tk, 'branche']
            if et not in F_sek or br not in F_bra:
                continue
            fs, fb = F_sek[et].reindex(idx), F_bra[br].reindex(idx)
            ok = fs.map(lambda x: isinstance(x, str)).to_numpy() & fb.map(lambda x: isinstance(x, str)).to_numpy() \
                & jetzt[tk].reindex(idx).notna().to_numpy()
            vz = fs.isin(FE).to_numpy().astype(int) + fb.isin(FE).to_numpy().astype(int)
            muede = (fs == 'Ermüdend').to_numpy() | (fb == 'Ermüdend').to_numpy()
            vf = vorne_f[tk].reindex(idx).fillna(False).to_numpy(bool); stg = steigt[tk].reindex(idx).fillna(False).to_numpy(bool)
            gg = (vz == 2) & ~muede
            kl = np.select([ok & vf & gg, ok & ((vf & (vz >= 1) & ~gg) | (~vf & stg & gg)), ok & vf & (vz == 0),
                            ok & ~vf & stg & ~gg, ok & ~vf & ~stg], ['Garde', 'Angriff', '🐺 Einzelkämpfer', 'Vorhut', 'Rückzug'], '')
            kraft = ok & ((vf & (vz >= 1)) | (~vf & stg & (vz == 2)))
            geld = np.select([gg, (vz >= 1) & ~muede], ['💰 grün', '💰 gelb'], '💰 rot')
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            cs, vs = pd.Series(c), pd.Series(v)
            with np.errstate(invalid='ignore', divide='ignore'):
                hoch_s = cs.rolling(252, min_periods=126).max().to_numpy(); abst = (1 - c / hoch_s) * 100
                vmin = vs.rolling(50).min().to_numpy()
                leis = pd.Series(v <= vmin).rolling(10).max().fillna(0).to_numpy().astype(bool)
                r1 = cs.pct_change()
                up = vs.where(r1 > 0, 0).rolling(50).sum(); dn = vs.where(r1 < 0, 0).rolling(50).sum()
                ud = (up / dn).to_numpy()
                spn = (pd.Series(h) - pd.Series(l)).replace(0, np.nan)
                mf = (((cs - pd.Series(l)) - (pd.Series(h) - cs)) / spn).fillna(0) * vs
                cmf = (mf.rolling(20).sum() / vs.rolling(20).sum()).to_numpy()
            haiT = hai[tk].reindex(idx).fillna(False).to_numpy(bool); rakT = rak[tk].reindex(idx).fillna(False).to_numpy(bool)
            Z = {'🏜️ trocken': leis & (abst <= 25), 'Zufluss ≥ 1,1': ud >= 1.1, 'Abfluss < 0,9': ud < 0.9,
                 'CMF > +0,05': cmf > 0.05, 'CMF < −0,05': cmf < -0.05, '🦈 RS-Hoch vor Kurs': haiT, '🚀 Momentum': rakT,
                 'am Hoch (≤ 3 %)': abst <= 3, '3–10 % unter dem Hoch': (abst > 3) & (abst <= 10),
                 '10–25 % unter dem Hoch': (abst > 10) & (abst <= 25), '> 25 % unter dem Hoch': abst > 25,
                 'Monatswechsel': np.r_[idx.month[1:] != idx.month[:-1], False] | np.r_[False, idx.month[1:] != idx.month[:-1]],
                 'Montag': idx.dayofweek == 0, 'Freitag': idx.dayofweek == 4}
            for k_ in ('Garde', 'Angriff', '🐺 Einzelkämpfer', 'Vorhut', 'Rückzug'):
                Z[k_] = kl == k_
            for k_ in ('💰 grün', '💰 gelb', '💰 rot'):
                Z[k_] = ok & (geld == k_)
            vl = ek.verlauf(df); e_any = np.zeros(n, bool)
            for k_ in vl:
                e_any |= vl[k_]
            nahE = {k_: pd.Series(E[k_]).rolling(NAH, min_periods=1).max().to_numpy().astype(bool) for k_ in EREIGNISSE}
            tr = e31.treffer(c)
            i_ = np.arange(n); corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 122 < n) & (atr > 0) & ok & ~corona
            jeder = np.zeros(n, bool)
            for k_ in EREIGNISSE:
                jeder |= E[k_]
            zuf = i_ % 5 == 0
            for s in np.nonzero(gueltig & (jeder | zuf | e_any))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                zeilen.append((tk, idx[s], bool(zuf[s]), bool(e_any[s]), bool(gel[s]),
                               bool(kraft[s] and gel[s] and rg[s] >= 70), tr[s],
                               e31.r_kron(o, l, c, atr, s, ein, st0), r_fest(o, l, c, s, ein, st0, 70),
                               sum(1 << b for b, k_ in enumerate(EREIGNISSE) if E[k_][s]),
                               sum(1 << b for b, k_ in enumerate(EREIGNISSE) if nahE[k_][s]),
                               sum(1 << b for b, k_ in enumerate(ZUSTAENDE) if bool(Z[k_][s]))))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'zufall', 'e', 'gel', 'truppe', 'treffer', 'rk', 'r70',
                                               'ev', 'ev_nah', 'zu']), f'{H}/ein33_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein33_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk'])
    D['abschn'] = e31.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20); D['k70'] = D.r70.clip(upper=10)
    bit = lambda spalte, b: pd.Series(((D[spalte].to_numpy(np.int64) >> b) & 1) == 1, index=D.index)   # noqa: E731

    def zeile(name, d, basis):
        if len(d) < 50:
            return (name, len(d), np.nan, np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean(); jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.treffer.mean() * 100, 1), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
    sp = ['Zeichen', 'n', 'Treffer %', 'Ø R 70 T', 'Ø R Kron', 'je Abschnitt', 'vorn']
    aus = ['Gruppe 3 und 4, Teil 1 (einstieg33.py, 04.12.2026). Kauf am Schluss, Stopp 3 ATR. vorn = Abschnitte über der '
           'Vergleichszeile (Kron). Schwäche-Zeichen (S): ein Warnzeichen trägt, wenn es HINTER der Vergleichszeile liegt '
           '(vorn klein).']
    for um, m in (('alle Titel', D.index == D.index), ('Gelände steigt', D.gel), ('Truppe', D.truppe)):
        Z_ = D[m & D.zufall]
        zz = [zeile('beliebiger Tag', Z_, Z_)]
        for b, k in enumerate(EREIGNISSE):
            zz.append(zeile(('S ' if k in SCHWAECHE else '') + k, D[m & bit('ev', b)], Z_))
        aus.append(f'1a · Ereignis als Kauftag – {um}\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
        zz = []
        for b, k in enumerate(ZUSTAENDE):
            mit = Z_[bit('zu', b)[Z_.index]]; ohne = Z_[~bit('zu', b)[Z_.index]]
            zz.append(zeile(k + ' · mit', mit, ohne)); zz.append(zeile(k + ' · ohne', ohne, ohne))
        aus.append(f'1b · Zustand: Tage mit gegen ohne – {um}\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
        Es = D[m & D.e]
        zz = [zeile('E1–E6 alle', Es, Es)]
        for b, k in enumerate(EREIGNISSE):
            mit = Es[bit('ev_nah', b)[Es.index]]; ohne = Es[~bit('ev_nah', b)[Es.index]]
            zz.append(zeile(('S ' if k in SCHWAECHE else '') + k + ' · in 10 T.', mit, ohne))
        for b, k in enumerate(ZUSTAENDE):
            mit = Es[bit('zu', b)[Es.index]]; ohne = Es[~bit('zu', b)[Es.index]]
            zz.append(zeile(k + ' · am Tag', mit, ohne))
        aus.append(f'2 · Zeichen am Einstieg: E1–E6 mit gegen ohne – {um}\n' + pd.DataFrame(zz, columns=sp).to_string(index=False))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg33_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
