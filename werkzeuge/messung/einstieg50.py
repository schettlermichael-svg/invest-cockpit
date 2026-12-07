"""4 Stunden und Stunde, 2 Jahre (einstieg50.py, 06.12.2026, Micky: „dann lass uns das auf 2 jahresebene durchführen.
dadurch, dass es so viele kerzen sind, wird es wieder aussagekräftiger“ – gewählt: Timing des Einstiegs, Kanal auf
4 Std./Stunde, Kreuzungen auf 4 Std./Stunde).

Daten: 30-Minuten-Kerzen der App (daten/tpo, Massive + Yahoo, Dez. 2024 bis 04.11.2026), auf die dividendenbereinigten
Tageskurse ausgerichtet (tpo_daten.ausrichten) und wie in der App zu Stunde (9:30, 10:30 …) und 4 Stunden (9:30–13:30,
13:30–16:00) zusammengefasst (tiefe.stunde, tiefe.vier_stunden). Nur 2 Jahre: ein kurzer Ausschnitt, kein 10-Jahres-Maß.
Abschnitte: 4 Zeiträume von je rund 4,5 Monaten (Feb.–Mitte Juni 2025 · bis Okt. 2025 · bis Mitte März 2026 · bis Aug. 2026).

Für jeden Kauf gleich: Stopp 3 ATR(14) des Tages unter dem Kaufkurs, Ausstieg Kronleuchter 8 ATR auf dem Tag (≤ 250 T,
gekappt 20 R) – verglichen wird nur der Einstieg. Ein Kauf innerhalb des Tages wird ab dem nächsten Tagesschluss geführt.
Filter (Truppe: Kraft · Gelände steigt · Rang ≥ 70) für Käufe innerhalb des Tages vom Vortag – nur Bekanntes.

 1 · Timing: Tag gibt einen Einstieg E1–E7 (einstieg.verlauf, wie die App). Verglichen: Kauf am Schluss des Signaltags
     (wie die App) · Kauf am Schluss des Tages danach · Stunde: erste Stundenkerze des Folgetags, die über dem Hoch der
     Kerze davor schließt · 4 Stunden: erste 4-Std.-Kerze der zwei Folgetage, die über dem Hoch der Kerze davor schließt.
     Gleiche Signale: der Kauf am Schluss nur dort, wo der Auslöser kam (Auswahl-Effekt getrennt).
 2 · Kanal: erste Kerze im Kanal der Ebene (1,5–3 ATR(14) der Ebene unter dem Hoch der letzten 10 Kerzen), Tag am Vortag
     über der 200er (grün) bzw. darunter (grau); höchstens ein Kauf je Titel und Tag.
 3 · Kreuzungen: 50er kreuzt die 200er der Ebene nach oben (die 10 Kerzen davor darunter, wie die App).
 Vergleich: beliebiger Zeitpunkt = jeden 5. Tag die Kerze ab 12:30 (Stunde) bzw. die erste 4-Std.-Kerze, derselbe Filter.
vorn = Abschnitte, in denen der Kauf über dem beliebigen Zeitpunkt derselben Sicht liegt (Timing: über dem Kauf am Schluss
derselben Signale).
Aufruf: python3 einstieg50.py <teil 0–3> ; python3 einstieg50.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = '/home/claude/invest-cockpit/kern'; sys.path.append(KERN)
import klassen_robust as kr
import einstieg38 as e38
import vcp_zone, einstieg, tiefe, tpo_daten

def kreuzungen(kurz, lang, pause, anflug, tempo):
    """Kreuzung nach oben wie die App (rueckenwind.kreuzungen, berichtigt 07.12.2026): die pause Kerzen davor müssen
    gerechnet und darunter sein – der erste Tag, an dem die lange Linie entsteht, ist keine Kreuzung."""
    ue = (kurz > lang).to_numpy()
    gueltig = (kurz.notna() & lang.notna()).to_numpy()
    vorher = pd.Series(np.where(gueltig, ue, np.nan)).shift(1).rolling(pause, min_periods=pause).max().to_numpy()
    return ue & gueltig & (vorher == 0), None, None


FE = ('Führend', 'Erstarkend')
TPO = H + '/tpo_in/tpo'
VON, BIS = pd.Timestamp('2025-02-01'), pd.Timestamp('2026-08-31')
GRENZEN = [VON, pd.Timestamp('2025-06-15'), pd.Timestamp('2025-11-01'), pd.Timestamp('2026-03-15'), BIS]


def abschnitt(t):
    return pd.cut(pd.to_datetime(t), GRENZEN, labels=['A Feb–Jun 25', 'B Jun–Okt 25', 'C Nov 25–Mär 26', 'D Mär–Aug 26'],
                  right=False)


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
    zeilen, timing = [], []
    for tk in sorted(rv.index)[teil::4]:
        try:
            p, pt = f'{H}/kurse/{tk}.csv', f'{TPO}/{tk}.csv'
            if not (os.path.exists(p) and os.path.exists(pt)):
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            d30 = pd.read_csv(pt, index_col=0, parse_dates=True)
            if len(df) < 400 or len(d30) < 13 * 300:
                continue
            d30 = tpo_daten.ausrichten(d30, df)
            if d30 is None or not len(d30):
                continue
            idx = df.index; n = len(df)
            o, h, l, c = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
            e38.HH = h
            atr = vcp_zone.atr(df).to_numpy(float)
            m200 = df['Close'].rolling(200).mean().to_numpy()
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
            truppe = kraft & gel & (np.nan_to_num(rg) >= 70)
            i_ = np.arange(n)
            im_fenster = (idx >= VON) & (idx < BIS) & (i_ + 72 < n) & (atr > 0)
            tagpos = pd.Series(i_, index=idx.normalize())

            def r_von(di, preis):                    # Kauf am Tag di zum Preis, Stopp 3 ATR des Vortags (bekannt)
                a_ = atr[di - 1]
                if not a_ > 0:
                    return np.nan
                return e38.r_kron(o, l, c, atr, di, preis, preis - 3 * a_)

            ebenen = {'Stunde': tiefe.stunde(d30), '4 Stunden': tiefe.vier_stunden(d30)}
            for eb, k_ in ebenen.items():
                if k_ is None or len(k_) < 300:
                    continue
                kc = k_['Close'].to_numpy(float)
                ka = vcp_zone.atr(k_).to_numpy(float)
                h10 = k_['High'].rolling(10).max().to_numpy()
                with np.errstate(invalid='ignore'):
                    im_k = ((h10 - kc) >= 1.5 * ka) & ((h10 - kc) <= 3 * ka)
                erst_k = im_k & ~np.r_[False, im_k[:-1]]
                hoch, _, _ = kreuzungen(k_['Close'].rolling(50).mean(), k_['Close'].rolling(200).mean(), 10, 10, 5)
                di_ = tagpos.reindex(k_.index.normalize()).to_numpy()
                gesehen = set()
                tag_mitte = (k_.index.hour == (12 if eb == 'Stunde' else 9))
                for j in range(1, len(k_)):
                    di = di_[j]
                    if di != di or di < 1:
                        continue
                    di = int(di)
                    if not im_fenster[di]:
                        continue
                    gruen = c[di - 1] > m200[di - 1] if m200[di - 1] == m200[di - 1] else None
                    if gruen is None:
                        continue
                    arten = []
                    if erst_k[j] and (di, eb, 'kanal') not in gesehen:
                        gesehen.add((di, eb, 'kanal')); arten.append('Kanal ' + ('grün' if gruen else 'grau'))
                    if hoch[j]:
                        arten.append('Kreuzung 50/200')
                    if tag_mitte[j] and di % 5 == 0 and (di, eb, 'bel') not in gesehen:
                        gesehen.add((di, eb, 'bel')); arten.append('beliebiger Zeitpunkt')
                    for a in arten:
                        zeilen.append((tk, idx[di], eb, a, bool(gruen), bool(truppe[di - 1]), r_von(di, kc[j])))
            # 1 · Timing
            ve = einstieg.verlauf(df)
            sig = np.zeros(n, bool)
            for k in ve:
                sig |= ve[k]
            st_ = ebenen['Stunde']; v4 = ebenen['4 Stunden']
            for s in np.nonzero(sig & im_fenster)[0]:
                if s + 3 >= n:
                    continue
                base = e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s])
                naechst = e38.r_kron(o, l, c, atr, s + 1, c[s + 1], c[s + 1] - 3 * atr[s])
                aus = {}
                for eb, k_, tage in (('Stunde', st_, 1), ('4 Stunden', v4, 2)):
                    aus[eb] = np.nan
                    if k_ is None:
                        continue
                    t0, t1 = idx[s].normalize() + pd.Timedelta(days=1), idx[min(s + tage, n - 1)].normalize() + pd.Timedelta(days=1)
                    lage = np.nonzero((k_.index >= t0) & (k_.index < t1))[0]
                    for j in lage:
                        if j >= 1 and k_['Close'].iat[j] > k_['High'].iat[j - 1]:
                            di = int(tagpos.get(k_.index[j].normalize(), -1))
                            if di > s:
                                ein = float(k_['Close'].iat[j])
                                aus[eb] = e38.r_kron(o, l, c, atr, di, ein, ein - 3 * atr[s])
                            break
                timing.append((tk, idx[s], bool(truppe[s]), base, naechst, aus['Stunde'], aus['4 Stunden']))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle((pd.DataFrame(zeilen, columns=['tk', 'tag', 'ebene', 'art', 'gruen', 'truppe', 'r']),
                  pd.DataFrame(timing, columns=['tk', 'tag', 'truppe', 'schluss', 'schluss_danach', 'stunde', 'vier'])),
                 f'{H}/ein50_teil{teil}.pkl')


def auswerten():
    Z, T = [], []
    for x in sorted(glob.glob(H + '/ein50_teil[0-3].pkl')):
        z, t = pd.read_pickle(x); Z.append(z); T.append(t)
    Z = pd.concat(Z, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    T = pd.concat(T, ignore_index=True).replace([np.inf, -np.inf], np.nan)
    Z['ab'] = abschnitt(Z.tag); T['ab'] = abschnitt(T.tag)
    Z['kk'] = Z.r.clip(upper=20)
    for k in ('schluss', 'schluss_danach', 'stunde', 'vier'):
        T[k] = T[k].clip(upper=20)
    aus = [__doc__.split('\n')[0], '']

    def je(x, sp):
        return x.groupby('ab', observed=False)[sp].mean()
    for sicht, mt in (('Truppe (Kraft · Gelände steigt · Rang ≥ 70)', T.truppe), ('alle Titel', pd.Series(True, index=T.index))):
        d = T[mt]; zz = []
        for nm, sp in (('Kauf am Schluss des Signaltags (App)', 'schluss'), ('Kauf am Schluss des Tages danach', 'schluss_danach'),
                       ('Stunde: erste Kerze über dem Hoch der Vorkerze (Folgetag)', 'stunde'),
                       ('4 Std.: erste Kerze über dem Hoch der Vorkerze (2 Folgetage)', 'vier')):
            x = d[d[sp].notna()]
            b = je(x, 'schluss'); w = je(x, sp)
            zz.append((nm, len(x), f'{len(x) / max(len(d), 1):.0%}', round(x[sp].mean(), 2), round(x['schluss'].mean(), 2),
                       ' / '.join(f'{v:+.2f}' for v in w), int(sum(w > b))))
        aus.append(f'--- 1 · Timing · {sicht} (Signale E1–E7 auf dem Tag: {len(d)}) ---\n' + pd.DataFrame(
            zz, columns=['Kauf', 'n', 'Anteil', 'Ø R', 'Ø R Schluss (dieselben)', 'je Abschnitt', 'vorn gegen Schluss']).to_string(index=False))
    for sicht, mz in (('Truppe', Z.truppe), ('alle Titel', pd.Series(True, index=Z.index))):
        for eb in ('Stunde', '4 Stunden'):
            d = Z[mz & (Z.ebene == eb)]
            bel = d[d.art == 'beliebiger Zeitpunkt']; jb = je(bel, 'kk')
            bel_g = bel[bel.gruen]; jbg = je(bel_g, 'kk')
            zz = [('beliebiger Zeitpunkt', len(bel), round(bel.kk.mean(), 2), ' / '.join(f'{v:+.2f}' for v in jb), ''),
                  ('beliebiger Zeitpunkt, Tag über der 200er', len(bel_g), round(bel_g.kk.mean(), 2),
                   ' / '.join(f'{v:+.2f}' for v in jbg), '')]
            for a in ('Kanal grün', 'Kanal grau', 'Kreuzung 50/200'):
                x = d[d.art == a]; w = je(x, 'kk')
                ref = jbg if a == 'Kanal grün' else jb
                zz.append((a, len(x), round(x.kk.mean(), 2), ' / '.join(f'{v:+.2f}' for v in w), int(sum(w > ref))))
            aus.append(f'--- {"2 · Kanal und 3 · Kreuzung"} · {eb} · {sicht} ---\n' + pd.DataFrame(
                zz, columns=['Kauf', 'n', 'Ø R', 'je Abschnitt', 'vorn (von 4)']).to_string(index=False)
                + '\n(Kanal grün gegen den beliebigen Zeitpunkt über der 200er, sonst gegen jeden beliebigen Zeitpunkt)')
    open(H + '/einstieg50_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')
    print('\n\n'.join(aus))


if __name__ == '__main__':
    if sys.argv[1] == 'auswerten':
        auswerten()
    else:
        main(int(sys.argv[1]))
