"""Livermores Notizbuch messen (04.12.2026, Micky: „sollten wir das livermore notizbuch messen?“ – „ja, miss mal durch“).
Ebene Tag (Lage Woche aus Wochenkerzen), 10 Jahre, Kauf am Schluss, Stopp 3 ATR, Kronleuchter-Exit 8 ATR (≤ 250 T, gekappt
20) und Ø R fest 70 T (gekappt 10). Truppe = Kraft · Gelände steigt · Rang ≥ 70 (volle Stufe seit 04.12.). Das Notizbuch
ist das der App (kern/livermore.py, schaut nie voraus: je_tag, gesetzt_i).
1 · Markt-Ampel gegen Gelände: Spitze (Garde und Angriff) und Heer (alle Titel) nach der Mehrheit im Notizbuch (grün =
    in beiden mehr Vormarsch als Rückzug, rot = in beiden mehr Rückzug, sonst gelb) – wie zirkel.lage_ampel; dazu das
    Notizbuch des S&P 500. E1–E6 in der Truppe je Ampel; E1–E6 Kraft · Rang ≥ 70 bei NICHT steigendem Gelände je Ampel.
2 · Lage des Titels am Signaltag: Spalte des Notizbuchs (🟢 Aufwärtstrend · 🟡 Gefechtspause · 🔴 Abwärtstrend), Tag und
    Woche (letzte abgeschlossene Wochenkerze).
3 · Abstand zur Front: Front = letzter Pivotal Point oben, solange er steht (kein Schluss 1 ATR darüber); ✈️ frei = kein
    stehender Pivotal Point (2 Jahre) über dem Schluss. Klassen: frei · über der Front (< 1 ATR) · bis 1 ATR darunter ·
    1–3 ATR · > 3 ATR · ohne Front, Decke darüber. Dazu die nächste Decke (jeder stehende Pivotal Point darüber).
4 · Livermores Einstieg: der Tag, an dem die Front fällt (erster Schluss 1 ATR über dem letzten Pivotal Point oben) und
    die Ereignisse der Regel 10a/10d (bestätigt aufwärts, Abwärtstrend vorbei) – Kauf am Schluss; alle Titel und Truppe,
    gegen den beliebigen Tag und E1–E6.
vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kronleuchter-Exit) über der Vergleichszeile.
Aufruf: python3 einstieg27.py <teil 0–3> → ein27_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone

import livermore
FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0
SP_CODE = {'AT': 1, 'AB': 2}
ZWEI_JAHRE = pd.DateOffset(years=2)


def r_fest(o, l, c, s, ein, st, N):
    w = l[s + 1:s + 1 + N]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return (c[s + N] - ein) / (ein - st)


def r_kron(o, l, c, atr, s, ein, st0):
    n = len(c); W = min(MAX_T, n - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * atr[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber))
        return (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    return (c[s + W] - ein) / (ein - st0)


def sp_code(x):
    return 0 if x is None else SP_CODE.get(x, 3)


def front_lage(nb, c, a, idx, i):
    """Front und Decke am Ende von Tag i (nur Pivotal Points, die bis i gesetzt sind und bis i stehen)."""
    ab = idx[i] - ZWEI_JAHRE
    stehend = []
    for p_ in nb['pivotal']:
        if p_['gesetzt_i'] > i or pd.Timestamp(p_['tag']) < ab:
            continue
        cc, aa = c[p_['i'] + 1:i + 1], a[p_['i'] + 1:i + 1]
        weg = (cc > p_['preis'] + aa).any() if p_['art'] == 'hoch' else (cc < p_['preis'] - aa).any()
        if not weg:
            stehend.append(p_)
    oben = [p_['preis'] for p_ in stehend if p_['preis'] > c[i]]
    decke = (min(oben) - c[i]) / a[i] if oben else np.nan
    hochs = [p_ for p_ in nb['pivotal'] if p_['gesetzt_i'] <= i and p_['art'] == 'hoch']
    fr = hochs[-1] if hochs else None
    fr_steht = fr is not None and any(p_ is fr for p_ in stehend)
    if not oben:
        kl = 'frei'
    elif not fr_steht:
        kl = 'ohne Front, Decke darüber'
    else:
        d = (fr['preis'] - c[i]) / a[i]
        kl = 'über der Front (< 1 ATR)' if d < 0 else 'bis 1 ATR unter der Front' if d <= 1 else \
            '1–3 ATR unter der Front' if d <= 3 else '> 3 ATR unter der Front'
    return kl, decke


def front_faellt(nb, c, a, n):
    """Tage, an denen der letzte Pivotal Point oben (die Front) fällt: erster Schluss 1 ATR darüber, solange kein
    jüngerer Pivotal Point oben gesetzt ist."""
    F = np.zeros(n, bool)
    hochs = [p_ for p_ in nb['pivotal'] if p_['art'] == 'hoch']
    for k, p_ in enumerate(hochs):
        bis = hochs[k + 1]['gesetzt_i'] if k + 1 < len(hochs) else n
        for j in range(max(p_['gesetzt_i'], p_['i']) + 1, min(bis, n)):
            if c[j] > p_['preis'] + a[j]:
                F[j] = True
                break
    return F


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
    tage, zeilen = [], []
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
            nb = livermore.notizbuch(df)
            if not nb:
                continue
            spt = np.array([sp_code(s_) for s_, _ in nb['je_tag']], np.int8)
            wk = df.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last',
                                           'Volume': 'sum'}).dropna()
            nbw = livermore.notizbuch(wk)
            spw = np.zeros(n, np.int8)
            if nbw:
                cw = np.array([sp_code(s_) for s_, _ in nbw['je_tag']], np.int8)
                pos = np.searchsorted(wk.index.values, idx.values, side='right') - 1
                spw = np.where(pos >= 0, cw[np.clip(pos, 0, None)], 0).astype(np.int8)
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
            spitze = ok & ((vf & geld_gruen) | (vf & (vz >= 1) & ~geld_gruen) | (~vf & stg & geld_gruen))
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            g_ = (i_ >= 260)
            tage.append(pd.DataFrame({'tag': idx[g_], 'sp': spt[g_], 'spitze': spitze[g_]}))
            vl = ek.verlauf(df)
            e_any = np.zeros(n, bool)
            for k in vl:
                e_any |= vl[k]
            FF = front_faellt(nb, c, atr, n)
            ER = np.zeros(n, bool)
            pos_ = {t: k for k, t in enumerate(idx)}
            for t, k_, _ in nb['ereignisse']:
                if k_ in ('bestaetigt_auf', 'ab_vorbei') and t in pos_:
                    ER[pos_[t]] = True
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            for s in np.nonzero(gueltig & (e_any | FF | ER | (i_ % 5 == 0)))[0]:
                fk, dk = front_lage(nb, c, atr, idx, s) if (e_any[s] or FF[s] or ER[s]) else ('', np.nan)
                ein, st0 = c[s], c[s] - 3 * atr[s]
                zeilen.append((tk, idx[s], bool(e_any[s]), bool(FF[s]), bool(ER[s]), bool(i_[s] % 5 == 0),
                               bool(kraft[s]), bool(gel[s]), rg[s], int(spt[s]), int(spw[s]), fk, dk,
                               r_fest(o, l, c, s, ein, st0, 70), r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.concat(tage, ignore_index=True),
                  pd.DataFrame(zeilen, columns=['tk', 'tag', 'e', 'ff', 'er', 'zufall', 'kraft', 'gel', 'rang', 'sp', 'spw',
                                                'front', 'decke', 'r70', 'rk'])), f'{H}/ein27_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    tt = [pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein27_teil[0-3].pkl'))]
    T = pd.concat([a for a, _ in tt], ignore_index=True); D = pd.concat([b for _, b in tt], ignore_index=True)
    # Markt-Ampel je Tag (Spitze und Heer nach der Mehrheit)
    T['auf'], T['ab'] = T.sp == 1, T.sp == 2
    heer = T.groupby('tag')[['auf', 'ab']].sum()
    sp_ = T[T.spitze].groupby('tag')[['auf', 'ab']].sum().reindex(heer.index).fillna(0)
    gruen = (sp_.auf > sp_.ab) & (heer.auf > heer.ab)
    rot = (sp_.ab > sp_.auf) & (heer.ab > heer.auf)
    AMP = pd.Series(np.where(gruen, 'grün', np.where(rot, 'rot', 'gelb')), index=heer.index)
    spy = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True).dropna()
    nbs = livermore.notizbuch(spy)
    IX = pd.Series([{'AT': 'grün', 'AB': 'rot'}.get(s_, 'gelb') for s_, _ in nbs['je_tag']], index=spy.index)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk', 'r70'])
    D['abschn'] = abschnitt(D.tag); D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)
    D['ampel'] = AMP.reindex(D.tag).to_numpy(); D['ix'] = IX.reindex(D.tag).to_numpy()
    D['truppe'] = D.kraft & D.gel & (D.rang >= 70)
    LG = {1: '🟢 Aufwärtstrend', 3: '🟡 Gefechtspause', 2: '🔴 Abwärtstrend', 0: 'ohne'}
    ET = D[D.e & D.truppe]

    def zeile(name, d, basis):
        if len(d) < 20:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean(); jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))
    sp = ['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kron', 'je Abschnitt Kron', 'vorn']

    def tab(titel, zz):
        return titel + '\n' + pd.DataFrame(zz, columns=sp).to_string(index=False)
    aus = ['Livermores Notizbuch (einstieg27.py, 04.12.2026). Truppe = Kraft · Gelände steigt · Rang ≥ 70; Kronleuchter-Exit.']
    zz = [zeile('E1–E6 Truppe alle', ET, ET)] + [zeile(f'Markt-Ampel {a}', ET[ET.ampel == a], ET) for a in ('grün', 'gelb', 'rot')]
    zz += [zeile(f'S&P-Notizbuch {a}', ET[ET.ix == a], ET) for a in ('grün', 'gelb', 'rot')]
    NG = D[D.e & D.kraft & (D.rang >= 70) & ~D.gel]
    zz += [zeile('Gelände steigt NICHT, alle', NG, ET)] + [zeile(f'… Markt-Ampel {a}', NG[NG.ampel == a], ET) for a in ('grün', 'gelb', 'rot')]
    zz += [zeile(f'… S&P-Notizbuch {a}', NG[NG.ix == a], ET) for a in ('grün', 'gelb', 'rot')]
    AL = D[D.zufall]
    tage_amp = AL.groupby('ampel').size()
    aus.append(tab('1 · Markt-Ampel gegen Gelände (vorn = über E1–E6 Truppe alle)', zz)
               + f'\nTage je Markt-Ampel (beliebiger Tag): {tage_amp.to_dict()} · Gelände steigt an {round(AL.gel.mean() * 100)} % der Tage')
    zz = [zeile(f'Lage Tag {LG[k]}', ET[ET.sp == k], ET) for k in (1, 3, 2)]
    zz += [zeile(f'Lage Woche {LG[k]}', ET[ET.spw == k], ET) for k in (1, 3, 2)]
    zz += [zeile('Tag und Woche 🟢', ET[(ET.sp == 1) & (ET.spw == 1)], ET), zeile('Tag 🟡/🔴, Woche 🟢', ET[(ET.sp != 1) & (ET.spw == 1)], ET)]
    aus.append(tab('2 · Lage des Titels am Signaltag (E1–E6 Truppe)', zz))
    ks = ['frei', 'über der Front (< 1 ATR)', 'bis 1 ATR unter der Front', '1–3 ATR unter der Front', '> 3 ATR unter der Front',
          'ohne Front, Decke darüber']
    zz = [zeile(k, ET[ET.front == k], ET) for k in ks]
    zz += [zeile('nächste Decke ≤ 1 ATR', ET[ET.decke <= 1], ET), zeile('nächste Decke 1–3 ATR', ET[(ET.decke > 1) & (ET.decke <= 3)], ET),
           zeile('nächste Decke > 3 ATR', ET[ET.decke > 3], ET)]
    aus.append(tab('3 · Abstand zur Front und zur nächsten Decke (E1–E6 Truppe)', zz))
    BZ = D[D.zufall]; BT = BZ[BZ.kraft & BZ.gel & (BZ.rang >= 70)]
    zz = [zeile('beliebiger Tag, alle Titel', BZ, BZ), zeile('Front fällt, alle Titel', D[D.ff], BZ),
          zeile('Regel 10a/10d, alle Titel', D[D.er], BZ), zeile('E1–E6, alle Titel', D[D.e], BZ),
          zeile('beliebiger Tag, Truppe', BT, BT), zeile('Front fällt, Truppe', D[D.ff & D.truppe], BT),
          zeile('Regel 10a/10d, Truppe', D[D.er & D.truppe], BT), zeile('E1–E6, Truppe', ET, BT),
          zeile('Front fällt ohne E1–E6, Truppe', D[D.ff & D.truppe & ~D.e], BT),
          zeile('E1–E6 und Front fällt, Truppe', D[D.ff & D.truppe & D.e], BT)]
    aus.append(tab('4 · Livermores Einstieg (vorn = über dem beliebigen Tag derselben Gruppe)', zz))
    txt = '\n\n'.join(aus) + '\n'
    open(H + '/einstieg27_ergebnis.txt', 'w').write(txt); print(txt)


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
