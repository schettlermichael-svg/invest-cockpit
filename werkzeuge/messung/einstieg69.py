"""Gegenprobe zum Nebenfund aus einstieg68 (einstieg69.py, 14.12.2026, Micky: „E3 raus, Fund gegenprüfen“).
Fund: Lücke + Volumen bei Rang < 70 und NICHT ruhig, Gelände steigt: +0,71 R gegen +0,42 R (4 von 4, 2024–26 +0,67 gegen +0,42).
Gegenprobe: andere Schwellen (Lücke 8/10/15 %, Volumen 2/3/5×) und Rang-Bänder (< 50, 50–69), ohne Ruhe-Bedingung,
sowie Rang ≥ 70 mit denselben Schwellen. Trägt der Fund nur bei genau 10 %/3×, ist es Zufall.
Ursprung (einstieg68):
Dornröschen-EP gegen E3 in der Stärke (einstieg68.py, 14.12.2026, Micky: „und wenn e3 keinen edge mehr hat, kann es
auch raus … qullamaggie … episodic pivot … ein vernachlässigter titel, der aufgrund eines ereignisses einen ordentlichen
schub erhält und so aus seinem dornröschenschlaf erwacht“ – gewählt: „Dornröschen-EP messen, dann entscheiden“).
Hintergrund: Bondes/Kullamägis EP verlangt Vernachlässigung (N = Neglected, Monate kaum bewegt, Seitwärts besser als
Abwärts). Unser E3 prüft nur Lücke ≥ 10 % und Volumen ≥ 3× und wurde nur in der Truppe (Rang ≥ 70) gemessen.
Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (dividendenbereinigte Tageskurse).
Lücke: Eröffnung ≥ 1,10 × Vortagesschluss · Volumen ≥ 3 × 50-Tage-Schnitt (bis zum Vortag) · Kauf am Schluss des
Lückentags, Stopp 3 ATR (14), Kronleuchter 8 ATR (≤ 250 T, gekappt 20) – wie die App.
Vernachlässigt (am Vortag, nur Bekanntes):
  N3  die 63 Handelstage davor: Schluss heute−1 gegen vor 63 Tagen höchstens ±15 %, Spanne (Hoch ÷ Tief) ≤ 1,40
  N6  die 126 Handelstage davor: Schluss höchstens ±20 %, Spanne ≤ 1,60
  und Rang < 70 (nicht in der Stärke). Zusätzlich je Fall: seitwärts (über der 200er) oder abwärts (unter der 200er).
Gruppen: EP Rang ≥ 70 (wie E3) · EP vernachlässigt N3 · N6 · EP Rang < 70 ohne Vernachlässigung ·
Vergleich: beliebiger Tag (jeder 10.) Rang ≥ 70 und Rang < 70.
Sichten: alle Tage · Gelände steigt (SPY über steigender 200er). Abschnitte 17-19/20-21/22-23/24-26; Housel 2024–26.
Aufruf: python3 einstieg69.py <teil 0–3> ; python3 einstieg68.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr
import einstieg38 as e38


def main(teil):
    C, V, spy = kr.matrizen()
    rv = pd.read_csv(H + '/revier.csv', keep_default_na=False).set_index('ticker'); rv = rv[rv.index.isin(C.columns)]
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500].reindex(C.index).reindex(columns=C.columns)
    sp = spy.dropna(); m200 = sp.rolling(200).mean(); GEL = (sp > m200) & (m200 > m200.shift(20))
    L = []
    for tk in sorted(rv.index)[teil::4]:
        try:
            p = f'{H}/kurse/{tk}.csv'
            if not os.path.exists(p) or tk not in R:
                continue
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 400:
                continue
            idx = df.index; n = len(df); i_ = np.arange(n)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume'))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.nanmax([h - l, abs(h - pc), abs(l - pc)], axis=0)
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            v50 = pd.Series(v).rolling(50, min_periods=20).mean().shift().to_numpy()
            m200c = pd.Series(c).rolling(200).mean().to_numpy()
            S = pd.Series
            def ruhig(t, chg, spanne):
                c0, cp = S(c).shift(1), S(c).shift(1 + t)
                hi, lo = S(h).shift(1).rolling(t).max(), S(l).shift(1).rolling(t).min()
                return ((c0 / cp - 1).abs() <= chg) & (hi / lo <= spanne)
            n3 = ruhig(63, 0.15, 1.40).to_numpy(bool); n6 = ruhig(126, 0.20, 1.60).to_numpy(bool)
            rg = R[tk].reindex(idx).to_numpy()
            gel = GEL.reindex(idx).fillna(False).to_numpy(bool)
            gueltig = (i_ >= 260) & (i_ + 2 < n) & (atr > 0) & ~((idx >= '2020-02-15') & (idx <= '2020-05-31')) & ~np.isnan(rg) & gel
            ruhig_ = n3 | n6
            with np.errstate(invalid='ignore'):
                for lu in (1.08, 1.10, 1.15):
                    for vf in (2, 3, 5):
                        ep = (o >= lu * pc) & (v50 > 0) & (v >= vf * v50)
                        for band, m in (('Rang < 50', rg < 50), ('Rang 50–69', (rg >= 50) & (rg < 70)), ('Rang ≥ 70', rg >= 70)):
                            for s in np.nonzero(ep & m & ~ruhig_ & gueltig)[0]:
                                r = e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s])
                                L.append((tk, idx[s], f'Lücke {round((lu-1)*100)} % · Vol {vf}× · {band}', True, True, float(r)))
                for band, m in (('Rang < 50', rg < 50), ('Rang 50–69', (rg >= 50) & (rg < 70)), ('Rang ≥ 70', rg >= 70)):
                    for s in np.nonzero((i_ % 10 == 0) & m & gueltig)[0]:
                        r = e38.r_kron(o, l, c, atr, s, c[s], c[s] - 3 * atr[s])
                        L.append((tk, idx[s], f'beliebiger Tag · {band}', True, True, float(r)))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.DataFrame(L, columns=['tk', 'tag', 'name', 'gel', 'ueber200', 'r']).to_pickle(f'{H}/ein69_teil{teil}.pkl')


def auswerten():
    d = pd.concat(pd.read_pickle(f) for f in glob.glob(H + '/ein69_teil[0-3].pkl'))
    d = d.replace([np.inf, -np.inf], np.nan).dropna(subset=['r'])
    d['tag'] = pd.to_datetime(d['tag']); d['rk'] = d['r'].clip(upper=20); d['ab'] = e38.abschnitt(d.tag)
    AB = ['17-19', '20-21', '22-23', '24-26']
    rows = []
    for name, g in d.groupby('name'):
        je = g.groupby('ab', observed=True).rk.mean()
        rows.append((name, len(g), round(g.rk.mean(), 2), round(g.r.median(), 2), round((g.r > 0).mean() * 100),
                     round((g.r >= 5).mean() * 100, 1), ' / '.join(f'{je.get(a, np.nan):+.2f}' for a in AB),
                     int((g.tag.dt.year >= 2024).sum())))
    t = pd.DataFrame(rows, columns=['Gruppe (nur Gelände steigt, nicht ruhig)', 'n', 'Ø R', 'Median', 'Gewinn %', '≥5R %', '17-19 / 20-21 / 22-23 / 24-26', 'n 24–26'])
    open(H + '/einstieg69_ergebnis.txt', 'w').write(__doc__.split('Aufruf')[0].strip() + '\n\n' + t.to_string(index=False) + '\n')


if __name__ == '__main__':
    auswerten() if sys.argv[1:] == ['auswerten'] else main(int(sys.argv[1]))
