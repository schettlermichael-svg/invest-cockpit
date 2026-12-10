"""Housel-Inventur (einstieg62.py, 10.12.2026, Micky: „1“ – Pflicht, wo prüfbar, plus Inventur; nach Morgan Housel: „eher an
der jüngsten Vergangenheit orientieren“). Jedes eingebaute Zeichen aus den Fällen von einstieg51 (E1–E7 in der Kraft,
Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR, gekappt 20 R) im neuesten Abschnitt 24-26 (Jan. 2024 – Aug. 2026) gegen
seinen Vergleich, dazu die drei älteren Abschnitte.
Regel (Micky 10.12.2026): Fall 1 prüfbar (≥ 30 Fälle in 24-26) und vorn → bleibt · Fall 2 prüfbar und nicht vorn →
zurückstufen · Fall 3 unter 30 Fälle → bleibt, „jüngst ungeprüft“.
Aufruf: python3 einstieg62.py"""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg58 as e58

MIN = 30
NEU = '24-26'


def je(x):
    return x.groupby('abschn', observed=True).kk.agg(['mean', 'size'])


def zeile(nm, a, b, vgl):
    ja, jb = je(a), je(b)
    alt = ' / '.join(f'{s}: {ja["mean"].get(s, np.nan):+.2f} gg {jb["mean"].get(s, np.nan):+.2f}'
                     for s in ('17-19', '20-21', '22-23') if s in ja.index and ja['size'].get(s, 0) >= MIN and jb['size'].get(s, 0) >= MIN)
    na, nb = int(ja['size'].get(NEU, 0)), int(jb['size'].get(NEU, 0))
    if na < MIN or nb < MIN:
        fall = '3 jüngst ungeprüft'
        neu = f'n {na} / {nb}'
    else:
        ma, mb = ja['mean'][NEU], jb['mean'][NEU]
        fall = '1 trägt' if ma > mb else '2 versagt'
        neu = f'{ma:+.2f} gg {mb:+.2f} (n {na} / {nb})'
    return (nm, vgl, neu, fall, alt)


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
    gel, F52, _, sp = e52.zustaende()
    idx = sp.index
    B = e58.bausteine(idx)
    g = gel.reindex(idx).fillna(False).astype(bool)
    w = B['Z'] | B['A15']
    fr = (F52['MACD des SPY dreht unter null'] | F52['Lowry 90-%-Tage']).reindex(idx).fillna(False).astype(bool)
    # Zweig-Schub wie die App (einstieg52.halten: Schubphase 60 T)
    sch = F52.get('Zweig-Schub')
    get = lambda s, t: s.reindex(t).fillna(False).to_numpy(bool)
    D['gel'], D['w'], D['fr'] = get(g, D.tag), get(w, D.tag), get(fr, D.tag)
    if sch is not None:
        D['sch'] = get(sch.reindex(idx).fillna(False).astype(bool), D.tag)
    S = D[D.sig]
    K = S[S.rang >= 70]
    T = K[K.gel]
    Bel = D[D.bel & (D.rang >= 70)]
    zz = [zeile('Gelände steigt (S&P)', K[K.gel], K[~K.gel], 'Gelände steigt nicht'),
          zeile('🦈 Haie (draußen bleiben)', K[~K.gel & ~K.w], K[~K.gel & K.w], '🌊 gegen 🦈 (🌊 muss vorn sein)'),
          zeile('🌅 Frühzeichen in 🌊', K[~K.gel & ~K.w & K.fr], K[~K.gel & ~K.w & ~K.fr], '🌊 ohne 🌅'),
          zeile('Rang ≥ 70 (Truppe)', S[S.gel & (S.rang >= 70)], S[S.gel & (S.rang < 70)], 'Rang < 70, Gelände steigt'),
          zeile('▲▲▲ (Powerplay)', T[T.drei], T[~T.drei & ~T.rueck], 'Truppe ohne Verstärker'),
          zeile('🚩 Rückeroberung (Powerplay)', T[T.rueck], T[~T.drei & ~T.rueck], 'Truppe ohne Verstärker'),
          zeile('▲▲▲ + 🚩', T[T.drei & T.rueck], T[T.drei ^ T.rueck], 'nur einer von beiden (addieren sie sich?)'),
          zeile('▲▲▲ in 🌊 (Gelände steigt nicht)', K[~K.gel & ~K.w & K.drei], K[~K.gel & ~K.w & ~K.drei & ~K.rueck], '🌊 ohne Verstärker'),
          zeile('🚩 in 🌊 (Gelände steigt nicht)', K[~K.gel & ~K.w & K.rueck], K[~K.gel & ~K.w & ~K.drei & ~K.rueck], '🌊 ohne Verstärker'),
          zeile('✚4h (Powerplay)', T[T.k4 > 0.5], T[T.k4 <= 0.5], 'Truppe ohne ✚4h (nur 2 Jahre)')]
    if 'sch' in D:
        zz.append(zeile('Zweig-Schub (Verstärker)', T[T.sch], T[~T.sch], 'Truppe außerhalb der Schubphase'))
    for e in '1234567':                                  # e = alle Einstiege des Tages (z. B. „157“)
        zz.append(zeile(f'Einstieg E{e}', K[K.gel & K.e.astype(str).str.contains(e)], Bel[Bel.gel],
                        'beliebiger Tag (Rang ≥ 70, Gelände steigt)'))
    pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 120)
    aus = [__doc__.split('\n')[0], '', f'Zweig-Schub in F52: {"ja" if sch is not None else "nein – " + ", ".join(F52)}', '',
           pd.DataFrame(zz, columns=['Zeichen', 'Vergleich', f'neuester Abschnitt {NEU}: Ø R Zeichen gg Vergleich', 'Fall',
                                     'ältere Abschnitte (≥ 30 Fälle)']).to_string(index=False)]
    open('einstieg62_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    main()
