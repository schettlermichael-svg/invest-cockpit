"""Der Zirkel im heutigen Maß (einstieg39.py, 05.12.2026, Micky: „wir müssen uns endlich um den zirkel kümmern … er ist
da und hat Bedeutung. er ist aber nicht gemessen“). einstieg34 maß Jahreszeit und Halt nur an den Tagen der alten Setups
(Aufbruch, Fortsetzung, Rücktest, Bausteine vom 01.12.) – dort mit widersprüchlichem Bild (Jahreszeit 2 „Aufwärts“ am
schlechtesten, 4 „Abwärts“ und 🌱 am besten). Hier mit dem Code der App (zeichen.fuer_titel → zirkel → halt; ohne
Market Profile, das es über 10 Jahre nicht gibt) an den heutigen Stichproben:
  · jeder Einstieg E1–E5 in der Truppe (Kraft · Gelände steigt · Rang ≥ 70) und
  · jeder 40. Handelstag (alle Titel; darin die Truppe).
Dazu der Zirkel des S&P 500 (zeichen.zirkel_index) als Markt-Filter. Ebene Tag (der Kreislauf liest Wochen), 10 Jahre,
Kauf am Schluss, Stopp 3 ATR; Ø R fest 70 T (gekappt 10) und Kronleuchter 8 ATR (≤ 250 T, gekappt 20); Short gespiegelt
am 40. Handelstag. vorn = Abschnitte 17-19/20-21/22-23/24-26 über der Vergleichszeile.
Aufruf: python3 einstieg39.py index ; <teil 0–3> ; auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
KERN = os.path.expanduser('~/ic/kern'); sys.path.append(KERN)
import importlib.util
import klassen_robust as kr
import einstieg38 as e38
_sp = importlib.util.spec_from_file_location('einstieg_kern', KERN + '/einstieg.py')
ek = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ek)
import vcp_zone
import zeichen

FE = ('Führend', 'Erstarkend')
JAHR = {0: '0 jung', 1: '1 Basis', 2: '2 Aufwärts', 3: '3 Verteilung', 4: '4 Abwärts'}


def _z(k):
    z = zeichen.zirkel(k)
    if not z:
        return -1, '', 0
    return int(z.get('phase') or 0), zeichen.halt(z)[0], int(bool(z.get('ziel')))


def index():
    spy = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)
    aus = []
    for i in range(len(spy)):
        if i < 300:
            aus.append((-1, '', 0)); continue
        try:
            z = zeichen.zirkel_index(spy.iloc[:i + 1])
            aus.append((int(z.get('phase') or 0), zeichen.halt(z)[0], int(bool(z.get('ziel')))) if z else (-1, '', 0))
        except Exception:  # noqa: BLE001
            aus.append((-1, '', 0))
    pd.DataFrame(aus, index=spy.index, columns=['ix_phase', 'ix_halt', 'ix_ziel']).to_pickle(H + '/index39.pkl')


def main(teil):
    C, V, spy = kr.matrizen()
    spy_df = pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)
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
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            truppe = kraft & gel & (rg >= 70)
            i_ = np.arange(n)
            corona = (idx >= '2020-02-15') & (idx <= '2020-05-31')
            gueltig = (i_ >= 360) & (i_ + 72 < n) & (atr > 0) & ~corona
            for s in np.nonzero(gueltig & ((truppe & e_any) | (i_ % 40 == 0)))[0]:
                try:
                    k = zeichen.fuer_titel(tk, df.iloc[:s + 1].copy(), spy_df.loc[:idx[s]], mit_wertzone=False)
                except Exception:  # noqa: BLE001
                    k = None
                ph, ha, zi = _z(k)
                ein = c[s]; st0 = ein - 3 * atr[s]
                r70, _ = e38.r_fest(o, l, c, s, ein, st0, 70); rk = e38.r_kron(o, l, c, atr, s, ein, st0)
                r70s = rks = np.nan
                if i_[s] % 40 == 0:
                    st1 = ein + 3 * atr[s]
                    r70s, _ = e38.r_fest(o, l, c, s, ein, st1, 70, kurz=True); rks = e38.r_kron(o, l, c, atr, s, ein, st1, kurz=True)
                zeilen.append((tk, idx[s], bool(i_[s] % 40 == 0), bool(e_any[s]), bool(truppe[s]), rg[s],
                               ph, ha, zi, r70, rk, r70s, rks))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=['tk', 'tag', 'stich', 'e', 'truppe', 'rang', 'phase', 'halt', 'ziel',
                                               'r70', 'rk', 'r70s', 'rks']), f'{H}/ein39_teil{teil}.pkl')


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein39_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D = D.join(pd.read_pickle(H + '/index39.pkl'), on='tag')
    D['abschn'] = e38.abschnitt(D.tag)
    D['k70'], D['kk'] = D.r70.clip(upper=10), D.rk.clip(upper=20)
    D['k70s'], D['kks'] = D.r70s.clip(upper=10), D.rks.clip(upper=20)
    D['jz'] = D.phase.map(JAHR).fillna('ohne')
    D['ixjz'] = D.ix_phase.map(JAHR).fillna('ohne')
    D['jzh'] = D.jz + ' ' + D.halt.fillna('')

    def zeile(name, d, basis, sp='kk', sp70='k70'):
        d = d[d[sp].notna()]; basis = basis[basis[sp].notna()]
        if len(d) < 30:
            return (name, len(d), np.nan, np.nan, '', np.nan)
        je = d.groupby('abschn', observed=True)[sp].mean()
        jb = basis.groupby('abschn', observed=True)[sp].mean()
        return (name, len(d), round(d[sp70].mean(), 2), round(d[sp].mean(), 2),
                ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in jb.index),
                int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index)))

    def tab(titel, zz):
        return f'--- {titel} ---\n' + pd.DataFrame(zz, columns=['Gruppe', 'n', 'Ø R 70 T', 'Ø R Kronleuchter',
                                                                 'Kronleuchter je Abschnitt', 'vorn (von 4)']).to_string(index=False)
    aus = [__doc__.split('\n')[0], '',
           'Verteilung der Jahreszeiten (Stichtage alle Titel): ' + D[D.stich].jz.value_counts(normalize=True).round(2).to_dict().__repr__(),
           'Index-Jahreszeiten (Anteil der Tage): ' + pd.read_pickle(H + '/index39.pkl').ix_phase.map(JAHR).value_counts(normalize=True).round(2).to_dict().__repr__(), '']
    for sicht, d in (('Truppe E1–E5 (vorn = über allen Truppe-Einstiegen)', D[D.truppe & D.e]),
                     ('Truppe, jeder 40. Handelstag', D[D.truppe & D.stich]),
                     ('alle Titel, jeder 40. Handelstag', D[D.stich])):
        zz = [zeile('alle', d, d)]
        for spalte, wort in (('jz', 'Jahreszeit'), ('halt', 'Halt'), ('jzh', 'Jahreszeit + Halt'), ('ixjz', 'S&P-Jahreszeit'),
                             ('ix_halt', 'S&P-Halt')):
            for g, dd in d.groupby(spalte, observed=True):
                if spalte == 'jzh' and len(dd) < 300:
                    continue
                zz.append(zeile(f'{wort}: {g or "–"}', dd, d))
        aus.append(tab(sicht, zz))
    d = D[D.stich]
    zz = [zeile('alle · Short', d, d, 'kks', 'k70s')]
    for spalte, wort in (('jz', 'Jahreszeit'), ('halt', 'Halt'), ('ixjz', 'S&P-Jahreszeit')):
        for g, dd in d.groupby(spalte, observed=True):
            zz.append(zeile(f'{wort}: {g or "–"} · Short', dd, d, 'kks', 'k70s'))
    aus.append(tab('Short am 40. Handelstag, alle Titel (vorn = über allen Short-Tagen)', zz))
    open(H + '/einstieg39_ergebnis.txt', 'w').write('\n\n'.join(aus) + '\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    auswerten() if a == ['auswerten'] else index() if a == ['index'] else main(int(a[0]))
