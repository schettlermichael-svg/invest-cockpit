"""Flacher Rücksetzer gegen E5 und als Verstärker (einstieg66.py, 13.12.2026, Micky: „ja, dann miss das auch durch“ –
nach einstieg65: Rücksetzer mit 10–15 % Tiefe des Laufs +0,72 gegen +0,43 R).
Fälle wie einstieg51/62: E1–E7 in der Kraft, Rang ≥ 70 (die Truppe), Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR
(gekappt 20 R), 10 Jahre; Hauptgruppe bei steigendem Gelände wie in einstieg62.
Tiefe am Kauftag wie einstieg65: Lauf vom Anker (Tief der Bewegung, Schwung ≥ 2 ATR) zum höchsten Hoch bis zum Vortag;
Tiefe = (Hoch − tiefstes Tief seit dem Hoch, heute eingeschlossen) ÷ (Hoch − Anker). Kein Rücksetzer = Kurs am Hoch
(weniger als 1 ATR darunter) oder Lauf < 4 ATR.
Fragen: 1 Trägt die flache Tiefe innerhalb von E5 (Verstärker)? 2 Innerhalb aller E1–E7? 3 Flacher Rücksetzer ohne E-Signal
(einstieg65, Rang ≥ 70) gegen E5 der Truppe – schlägt er E5?
Aufruf: python3 einstieg66.py"""
import glob, os, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52
from einstieg63 import atr
from einstieg64 import anker_reihe

SCHWUNG, LAUF_MIN, RUECK_MIN, KAPPE = 2.0, 4.0, 1.0, 20.0
STUFEN = [(-1, 'kein Rücksetzer (am Hoch / Lauf zu klein)'), (0, '< 10 %'), (10, '10–15 %'), (15, '15–20 %'),
          (20, '20–30 %'), (30, '30–50 %'), (50, '≥ 50 %')]


def tiefe_reihe(pfad):
    d = pd.read_csv(pfad, index_col=0, parse_dates=True).dropna()
    d = d[(d.Close > 0) & (d.High >= d.Low) & (d.Low > 0)]
    if len(d) < 300:
        return None
    h, l, c = (d[x].to_numpy(float) for x in ('High', 'Low', 'Close'))
    a = atr(h, l, c); anc = anker_reihe(h, l, a, SCHWUNG)
    aus = np.full(len(c), np.nan)
    akt = -2; hoch = -np.inf; hoch_i = -1; tief = np.inf
    for t in range(1, len(c)):
        an = anc[t - 1]
        if an != akt:
            akt = an
            if an < 0:
                continue
            hoch_i = an + int(np.argmax(h[an:t])); hoch = h[hoch_i]
            tief = l[hoch_i + 1:t].min() if hoch_i + 1 < t else np.inf
        elif an >= 0:
            j = t - 1
            if h[j] > hoch:
                hoch, hoch_i, tief = h[j], j, np.inf
            elif j > hoch_i:
                tief = min(tief, l[j])
        if an < 0 or not a[t] > 0:
            continue
        tv = min(tief, l[t]) if t > hoch_i else np.inf
        lauf = hoch - l[an]
        if lauf < LAUF_MIN * a[t] or not np.isfinite(tv) or hoch - tv < RUECK_MIN * a[t]:
            aus[t] = -1.0
        elif tv > l[an]:
            aus[t] = (hoch - tv) / lauf * 100
    return pd.Series(aus, index=d.index)


def stufe(x):
    if not x == x:
        return None
    for g, nm in reversed(STUFEN):
        if x >= g:
            return nm
    return None


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=KAPPE); D['abschn'] = e38.abschnitt(D.tag)
    gel, _, _, sp = e52.zustaende()
    D['gel'] = gel.reindex(D.tag).fillna(False).to_numpy(bool)
    K = D[D.sig & (D.rang >= 70)].copy()
    tf = {}
    for tk in K.tk.unique():
        p = f'kurse/{tk}.csv'
        if os.path.exists(p):
            s = tiefe_reihe(p)
            if s is not None:
                tf[tk] = s
    K['tiefe'] = [tf[tk].get(t, np.nan) if tk in tf else np.nan for tk, t in zip(K.tk, K.tag)]
    K['stufe'] = K.tiefe.map(stufe)
    K['e5'] = K.e.astype(str).str.contains('5')
    pd.set_option('display.width', 250)
    aus = [__doc__.split('\n')[0], '', f'Tiefe bekannt: {K.stufe.notna().mean():.0%} der Fälle']

    def m(x, bas):
        je = x.groupby('abschn', observed=True).kk.mean(); jb = bas.groupby('abschn', observed=True).kk.mean()
        n_neu = int((x.abschn == '24-26').sum())
        return (len(x), round(x.kk.mean(), 2), round(x.kk.median(), 2),
                ' / '.join(f'{a_}: {b:+.2f}' for a_, b in je.items() if b == b),
                int(sum(je.get(a_, np.nan) > jb.get(a_, np.nan) for a_ in je.index)),
                f'{je.get("24-26", np.nan):+.2f} gg {jb.get("24-26", np.nan):+.2f} (n {n_neu})')
    for nm, X in (('E5 der Truppe, Gelände steigt', K[K.gel & K.e5]), ('E1–E7 der Truppe, Gelände steigt', K[K.gel]),
                  ('E5 der Truppe, jedes Gelände', K[K.e5])):
        zz = [('alle',) + m(X, X)] + [(s,) + m(X[X.stufe == s], X) for _, s in STUFEN if (X.stufe == s).sum() >= 30]
        aus += ['', f'--- {nm} · nach Tiefe des Rücksetzers am Kauftag (vorn = Abschnitte über „alle“) ---',
                pd.DataFrame(zz, columns=['Tiefe', 'n', 'Ø R', 'Median', 'je Abschnitt', 'vorn', '2024–26']).to_string(index=False)]
    # 3: flacher Rücksetzer ohne E-Signal (einstieg65) gegen E5 der Truppe
    F = pd.concat([pd.read_pickle(f'ein65_teil{i}.pkl') for i in (0, 1)], ignore_index=True)
    F = F.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); F['kk'] = F.rk.clip(upper=KAPPE); F['abschn'] = e38.abschnitt(F.tag)
    F['gel'] = gel.reindex(F.tag).fillna(False).to_numpy(bool)
    F = F[(F.rang >= 70)]
    e5 = K[K.e5]
    zz = [('E5 der Truppe (alle Gelände)',) + m(e5, e5),
          ('flacher Rücksetzer 10–15 %, Rang ≥ 70 (Umkehrtag)',) + m(F[F.tiefe.between(10, 15)], e5),
          ('flacher Rücksetzer 10–20 %, Rang ≥ 70 (Umkehrtag)',) + m(F[F.tiefe.between(10, 20)], e5),
          ('E5 der Truppe, Gelände steigt',) + m(e5[e5.gel], e5[e5.gel]),
          ('flacher Rücksetzer 10–15 %, Rang ≥ 70, Gelände steigt',) + m(F[F.tiefe.between(10, 15) & F.gel], e5[e5.gel])]
    aus += ['', '--- 3 · Flacher Rücksetzer als eigener Einstieg gegen E5 (vorn = Abschnitte über E5 derselben Gelände-Wahl) ---',
            pd.DataFrame(zz, columns=['Fall', 'n', 'Ø R', 'Median', 'je Abschnitt', 'vorn', '2024–26']).to_string(index=False)]
    open('einstieg66_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    main()
