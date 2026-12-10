"""Bessere Setups (04.12.2026, Micky: „unsere setups müssen besser werden … warum nur 10?“ – gewählt: Übernahme sperrt
E2/E5, Ausbruch und Flagge neu messen, Reihenfolge nach gemessener Stärke, Truppe erweitern). Ebene Tag, 10 Jahre,
Kauf am Schluss, Stopp 3 ATR; Ø R fest 70 Tage (gekappt 10) und Kronleuchter 8 ATR (≤ 250 T, gekappt 20) wie die App.
Truppe = Kraft · Gelände steigt · Rang ≥ 90. vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 (Kronleuchter) über der
Vergleichszeile.

A · 🤝 Übernahme (wie einstieg.uebernahme, je Tag ohne Blick voraus): ATR 5 ≤ 1 % des Kurses, die übliche Spanne
    (Median Tagesspanne/Kurs der 252 Tage bis 20 Tage zurück) ≥ 3-fach, Schlüsse der 5 Tage in 3 %. E2 und E5 mit und
    ohne 🤝, alle Titel und Truppe.
B · Ausbruch aus der Konsolidierung (Qullamaggie): Vorlauf ≥ +30 % (Hoch der Konsolidierung zum tiefsten Schluss der 60
    Tage davor), Konsolidierung 10–40 Tage seit dem Hoch, Schluss heute über ihrem Hoch, über der 50er, Volumen über dem
    50-Tage-Schnitt (Micky). Varianten: + höhere Tiefs (Tief der zweiten Hälfte über dem der ersten) · + eng (Spanne der
    Konsolidierung ≤ 15 %) · Volumen ≥ 1,5-fach · Vorlauf ≥ +50 %.
    Flagge: Stange ≥ +25 % in höchstens 20 Tagen, Flagge 5–20 Tage, Rückgang ≤ 50 % der Stange und ≤ 25 %, Schluss über
    dem Flaggenhoch mit Volumen über dem Schnitt. High Tight Flag (Minervini/O'Neil): Stange ≥ +90 % in ≤ 40 Tagen,
    Rückgang ≤ 25 %. Je alle Titel und Truppe, gegen den beliebigen Tag und gegen E1–E5.
C · Reihenfolge innerhalb der Truppe (E1–E5): ▲▲▲ · Enge-Grad (ATR 5 ÷ ATR 50) · Rang 95–100 gegen 90–94 · Klasse
    Garde gegen Angriff · mehrere E zugleich · je E.
D · Truppe erweitern (E1–E5 bei steigendem Gelände): Kraft mit Rang 80–89 und 70–79 · Rang ≥ 90 ohne Kraft · Vorhut
    (Kurs steigt, Geld nicht grün; Rang dort immer < 70, sonst wäre der Titel „vorne“).
Aufruf: python3 einstieg24.py <teil 0–3> → ein24u_teil<n>.pkl ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
import fuehrt_note as fn
import relativ4 as r4
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
ek.UEBERNAHME_ATR = -1.0   # einstieg62: Sperre aus, damit 🤝 an E2/E5 neu messbar ist
import vcp_zone

FE = ('Führend', 'Erstarkend')
MAX_T, KRON = 250, 8.0
EK = ('e1', 'e2', 'e3', 'e4', 'e5')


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


def ausbrueche(o, h, l, c, v, m50, v50):
    """Je Tag: Ausbruch-Varianten und Flaggen (bool-Arrays)."""
    n = len(c)
    A = {k: np.zeros(n, bool) for k in ('QB', 'QB höhere Tiefs', 'QB eng ≤ 15 %', 'QB Volumen 1,5×', 'QB Vorlauf ≥ 50 %',
                                        'QB höhere Tiefs + eng', 'Flagge', 'High Tight Flag')}
    for i in range(110, n):
        if not (c[i] > m50[i] and v[i] > v50[i] and v50[i] > 0):
            continue
        # Konsolidierung: Hoch der letzten 10–40 Tage vor heute, heute Schluss darüber
        fen = h[i - 40:i]
        j = i - 40 + int(np.argmax(fen))                      # Hoch der Konsolidierung
        tage = i - j
        if 10 <= tage <= 40 and c[i] > h[j] and c[i - 1] <= h[j]:
            vor = c[max(0, j - 60):j + 1].min()
            lauf = h[j] / vor - 1 if vor > 0 else 0
            tief = l[j + 1:i].min() if i > j + 1 else l[j]
            spanne = 1 - tief / h[j]
            mitte = j + 1 + (i - j - 1) // 2
            hoeher = i - j > 3 and l[mitte:i].min() > l[j + 1:mitte].min()
            if lauf >= 0.30:
                A['QB'][i] = True
                A['QB höhere Tiefs'][i] = hoeher
                A['QB eng ≤ 15 %'][i] = spanne <= 0.15
                A['QB Volumen 1,5×'][i] = v[i] >= 1.5 * v50[i]
                A['QB Vorlauf ≥ 50 %'][i] = lauf >= 0.50
                A['QB höhere Tiefs + eng'][i] = hoeher and spanne <= 0.15
        # Flagge: Flaggenhoch j2 vor 5–20 Tagen, Stange davor
        fen2 = h[i - 20:i]
        j2 = i - 20 + int(np.argmax(fen2))
        t2 = i - j2
        if 5 <= t2 <= 20 and c[i] > h[j2] and c[i - 1] <= h[j2]:
            tief2 = l[j2 + 1:i].min() if i > j2 + 1 else l[j2]
            for name, stange_max, stange_min_pct in (('Flagge', 20, 0.25), ('High Tight Flag', 40, 0.90)):
                fuss = l[max(0, j2 - stange_max):j2 + 1].min()
                stange = h[j2] / fuss - 1 if fuss > 0 else 0
                rueck = (h[j2] - tief2) / max(h[j2] - fuss, 1e-9)
                if stange >= stange_min_pct and rueck <= 0.5 and 1 - tief2 / h[j2] <= 0.25:
                    A[name][i] = True
    return A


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
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            atr = vcp_zone.atr(df).to_numpy(float)
            w = ek._werte(df)
            enge = w['a_k'] / w['a_l']
            m50 = pd.Series(c).rolling(50).mean().to_numpy()
            v50 = pd.Series(v).rolling(50).mean().shift(1).to_numpy()
            pc = np.r_[c[0], c[:-1]]
            tr = np.maximum(h, pc) - np.minimum(l, pc)
            a5 = pd.Series(tr).rolling(5).mean().to_numpy()
            ueblich = pd.Series(tr / c).rolling(252, min_periods=126).median().shift(20).to_numpy()
            c5 = pd.Series(c)
            spanne5 = ((c5.rolling(5).max() - c5.rolling(5).min()) / c5).to_numpy()
            with np.errstate(invalid='ignore', divide='ignore'):
                uebern = (a5 / c <= 0.01) & (ueblich >= 3 * a5 / c) & (spanne5 <= 0.03)
            vl = ek.verlauf(df)
            e_any = np.zeros(n, bool)
            for k in vl:
                e_any |= vl[k]
            AB = ausbrueche(o, h, l, c, v, m50, v50)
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
            garde = ok & vf & geld_gruen
            angriff = ok & ((vf & (vz >= 1) & ~geld_gruen) | (~vf & stg & geld_gruen))
            vorhut = ok & ~vf & stg & ~geld_gruen
            fu = pd.Series(fn.zeichen(df)[0], index=r4.SP.index).reindex(idx).fillna(False).to_numpy(bool)
            dreifach = (garde | angriff) & geld_gruen & fu
            rg = R[tk].reindex(idx).to_numpy() if tk in R else np.full(n, np.nan)
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ok & ~corona
            ab_any = np.zeros(n, bool)
            for k in AB:
                ab_any |= AB[k]
            for s in np.nonzero(gueltig & (e_any | ab_any | (i_ % 5 == 0)))[0]:
                ein, st0 = c[s], c[s] - 3 * atr[s]
                es = ''.join(k[1] for k in EK if vl[k][s])
                abn = '|'.join(k for k in AB if AB[k][s])
                zeilen.append((tk, idx[s], es, abn, bool(i_[s] % 5 == 0), bool(kraft[s]), bool(gel[s]), rg[s],
                               'Garde' if garde[s] else 'Angriff' if angriff[s] else 'Vorhut' if vorhut[s] else 'sonst',
                               bool(dreifach[s]), enge[s], bool(uebern[s]),
                               r_fest(o, l, c, s, ein, st0, 70), r_kron(o, l, c, atr, s, ein, st0)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'e', 'ab', 'zufall', 'kraft', 'gel', 'rang', 'klasse',
                                               'dreifach', 'enge', 'uebern', 'r70', 'rk']), f'{H}/ein24u_teil{teil}.pkl')


def abschnitt(t):
    return pd.cut(pd.to_datetime(t).dt.year, [0, 2019, 2021, 2023, 2100], labels=['17-19', '20-21', '22-23', '24-26'])


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein24u_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = abschnitt(D.tag); D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)
    D['truppe'] = D.kraft & D.gel & (D.rang >= 90)
    E = D[D.e != '']

    def zeile(name, d, basis):
        if len(d) < 20:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True).kk.mean()
        jb = basis.groupby('abschn', observed=True).kk.mean()
        return (name, len(d), round(d.k70.mean(), 2), round(d.kk.mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))

    def tab(titel, zz):
        return f'--- {titel} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                                 'Kronleuchter je Abschnitt', 'vorn (von 4)']).to_string(index=False)
    aus = [__doc__.split('\n')[0], '']
    # A
    z = ['A · 🤝 Übernahme bei E2 und E5']
    for sicht, d in (('alle Titel', E), ('Truppe', E[E.truppe])):
        d25 = d[d.e.str.contains('2|5')]
        z.append(tab(sicht, [zeile('E2/E5 ohne 🤝', d25[~d25.uebern], d25), zeile('E2/E5 mit 🤝', d25[d25.uebern], d25[~d25.uebern])]))
    aus.append('\n\n'.join(z))
    # B
    z = ['B · Ausbruch und Flagge (Kauf am Schluss des Ausbruchstags) gegen den beliebigen Tag; zum Vergleich E1–E5']
    namen = ['QB', 'QB höhere Tiefs', 'QB eng ≤ 15 %', 'QB Volumen 1,5×', 'QB Vorlauf ≥ 50 %', 'QB höhere Tiefs + eng',
             'Flagge', 'High Tight Flag']
    for sicht, d in (('alle Titel', D), ('Truppe', D[D.truppe]), ('Gelände steigt', D[D.gel])):
        basis = d[d.zufall]
        zz = [zeile('beliebiger Tag', basis, basis), zeile('E1–E5', d[d.e != ''], basis)]
        for nm in namen:
            zz.append(zeile(nm, d[d.ab.str.split('|').map(lambda x, nm=nm: nm in x)], basis))
        z.append(tab(sicht, zz))
    aus.append('\n\n'.join(z))
    # C
    T = E[E.truppe]
    zz = [zeile('Truppe E1–E5 alle', T, T)]
    for nm, m in (('▲▲▲', T.dreifach), ('ohne ▲▲▲', ~T.dreifach),
                  ('Enge < 0,5', T.enge < 0.5), ('Enge 0,5–0,6', (T.enge >= 0.5) & (T.enge < 0.6)),
                  ('Enge 0,6–0,8', (T.enge >= 0.6) & (T.enge < 0.8)), ('Enge ≥ 0,8', T.enge >= 0.8),
                  ('Rang 95–100', T.rang >= 95), ('Rang 90–94', T.rang < 95),
                  ('Garde', T.klasse == 'Garde'), ('Angriff', T.klasse == 'Angriff'),
                  ('mehrere E zugleich', T.e.str.len() >= 2), ('ein E', T.e.str.len() == 1)) + \
            tuple((f'E{k}', T.e.str.contains(k)) for k in '12345'):
        zz.append(zeile(nm, T[m], T))
    aus.append('C · Reihenfolge innerhalb der Truppe (vorn = über allen Truppe-Einstiegen)\n' + tab('Truppe', zz))
    # D
    G = E[E.gel]
    zz = [zeile('Truppe (Kraft, Rang ≥ 90)', G[G.kraft & (G.rang >= 90)], G[G.kraft & (G.rang >= 90)])]
    base = G[G.kraft & (G.rang >= 90)]
    for nm, m in (('Kraft, Rang 80–89', G.kraft & (G.rang >= 80) & (G.rang < 90)),
                  ('Kraft, Rang 70–79', G.kraft & (G.rang >= 70) & (G.rang < 80)),
                  ('Kraft, Rang < 70', G.kraft & (G.rang < 70)),
                  ('ohne Kraft, Rang ≥ 90', ~G.kraft & (G.rang >= 90)),
                  ('Vorhut (Rang < 70, Kurs steigt, Geld nicht grün)', G.klasse == 'Vorhut'),
                  ('alle bei steigendem Gelände', G.e != '')):
        zz.append(zeile(nm, G[m], base))
    aus.append('D · Truppe erweitern (E1–E5, Gelände steigt; vorn = über der Truppe)\n' + tab('Gelände steigt', zz))
    open(H + '/einstieg24_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
