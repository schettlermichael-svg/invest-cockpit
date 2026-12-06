"""Welche Fassung des Geländes trennt am besten? (einstieg48.py, 06.12.2026, Micky: „messen wir das gelände richtig? ist
die bewertung des s&p 500 korrekt?“ – „Ja, messen“). Die Fälle aus einstieg47 (Einstiege E1–E7 und beliebiger Tag der
Kraft mit Rang ≥ 70, heutiges Maß, Kronleuchter gekappt 20), hier je Fassung des Geländes geteilt in „steigt“ / „steigt
nicht“. Das Gelände ist ein Zustand des Marktes je Tag – es wird für jeden Kauftag neu bestimmt, die Einstiege bleiben.
Fassungen (Schluss des Kauftags, Kurse dividendenbereinigt wie in der App):
 heute: S&P (SPY) über seiner 200er, die höher steht als vor 20 Tagen · nur über der 200er · nur 200er steigt ·
 Puffer 1 % / 2 % (Schluss bis 1 bzw. 2 % unter der steigenden 200er gilt noch) · über der 50er · über der steigenden 50er ·
 Nasdaq 100 (QQQ) über steigender 200er · Russell 2000 (IWM) über steigender 200er · Breite: mehr als 50 % / 60 % der
 Titel über ihrer 200er · heute ODER Breite > 60 %.
Dazu der Abstand des S&P zur 200er in Stufen, getrennt nach 200er steigt / fällt (heute: −0,6 % bei steigender 200er).
vorn = Abschnitte 17-19 / 20-21 / 22-23 / 24-26 über dem beliebigen Tag der Kraft mit Rang ≥ 70 (jedes Gelände).
Trennung = Ø R „steigt“ minus Ø R „steigt nicht“. Aufruf: python3 einstieg48.py"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import klassen_robust as kr
import einstieg38 as e38


def linie(s, n=200, v=20):
    m = s.rolling(n).mean()
    return m, m > m.shift(v)


def fassungen():
    C, _, spy = kr.matrizen()
    C = C[C.notna().sum(axis=1) > 0.5 * C.notna().sum(axis=1).max()]   # Feiertagszeilen ohne Kurse weg
    sp = spy.dropna(); m200, st200 = linie(sp); m50, st50 = linie(sp, 50, 10)
    q = pd.read_csv(H + '/kurse/QQQ.csv', index_col=0, parse_dates=True)['Close']; qm, qst = linie(q)
    w = pd.read_csv(H + '/kurse/IWM.csv', index_col=0, parse_dates=True)['Close']; wm, wst = linie(w)
    ueb = (C > C.rolling(200, min_periods=180).mean()).where(C.rolling(200, min_periods=180).mean().notna())
    ueb = ueb.astype(float); breite = ueb.sum(axis=1) / ueb.count(axis=1).replace(0, np.nan)
    heute = (sp > m200) & st200
    F = {'heute: S&P über steigender 200er': heute,
         'nur über der 200er': sp > m200,
         'nur 200er steigt': st200,
         'Puffer 1 %: bis 1 % unter steigender 200er': (sp > 0.99 * m200) & st200,
         'Puffer 2 %: bis 2 % unter steigender 200er': (sp > 0.98 * m200) & st200,
         'über der 50er': sp > m50,
         'über der steigenden 50er': (sp > m50) & st50,
         'Nasdaq 100 über steigender 200er': ((q > qm) & qst),
         'Russell 2000 über steigender 200er': ((w > wm) & wst),
         'Breite > 50 % über ihrer 200er': breite > 0.5,
         'Breite > 60 % über ihrer 200er': breite > 0.6,
         'heute ODER Breite > 60 %': heute | (breite.reindex(sp.index) > 0.6)}
    abst = sp / m200 - 1
    return F, abst, st200


def auswerten():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob(H + '/ein47_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan)
    D['abschn'] = e38.abschnitt(D.tag); D['kk'] = D.rk.clip(upper=20)
    K = D[D.kraft & (D.rang >= 70)].copy()
    basis = K[K.was == 'beliebiger Tag']; jb = basis.groupby('abschn', observed=True).kk.mean()
    F, abst, st200 = fassungen()

    def mass(x):
        if len(x) < 50:
            return len(x), np.nan, ''
        je = x.groupby('abschn', observed=True).kk.mean()
        return len(x), round(x.kk.mean(), 2), int(sum(je.get(a, np.nan) > jb.get(a, np.nan) for a in jb.index))
    zz = []
    for nm, f in F.items():
        k = f.reindex(K.tag).fillna(False).to_numpy(bool)
        E = K.was.eq('Einstieg').to_numpy(); B = ~E
        n1, r1, v1 = mass(K[E & k]); n0, r0, v0 = mass(K[E & ~k])
        tage = f.loc['2018-05-04':'2026-08-17'].mean()
        zz.append((nm, f'{tage:.0%}', n1, r1, v1, round(K[B & k].kk.mean(), 2), n0, r0, v0,
                   round(K[B & ~k].kk.mean(), 2), round(r1 - r0, 2)))
    T1 = pd.DataFrame(zz, columns=['Fassung', 'Tage steigt', 'n steigt', 'Ø R steigt', 'vorn', 'bel. Tag steigt',
                                   'n nicht', 'Ø R nicht', 'vorn nicht', 'bel. Tag nicht', 'Trennung'])
    st = st200.reindex(K.tag).fillna(False).to_numpy(bool)
    ab = abst.reindex(K.tag).to_numpy()
    stufen = [-1, -0.05, -0.03, -0.02, -0.01, 0, 0.02, 0.05, 1]
    namen = ['< −5 %', '−5 … −3 %', '−3 … −2 %', '−2 … −1 %', '−1 … 0 %', '0 … +2 %', '+2 … +5 %', '> +5 %']
    st_ = pd.cut(ab, stufen, labels=namen)
    yy = []
    for richt, m in (('200er steigt', st), ('200er fällt', ~st)):
        for s in namen:
            sel = (st_ == s) & m & K.was.eq('Einstieg').to_numpy()
            n, r, v = mass(K[sel])
            yy.append((richt, s, n, r, v))
    T2 = pd.DataFrame(yy, columns=['200er', 'S&P zur 200er', 'n', 'Ø R', 'vorn (von 4)'])
    aus = [__doc__.split('\n')[0], '',
           f'Basis: beliebiger Tag der Kraft mit Rang ≥ 70 (jedes Gelände) Ø {basis.kk.mean():+.2f} R · '
           f'je Abschnitt ' + ' / '.join(f'{v:+.2f}' for v in jb), '',
           '--- Fassungen des Geländes: Einstiege E1–E7 (Kraft, Rang ≥ 70) ---\n' + T1.to_string(index=False), '',
           '--- Abstand des S&P zu seiner 200er am Kauftag ---\n' + T2.to_string(index=False)]
    open(H + '/einstieg48_ergebnis.txt', 'w').write('\n'.join(aus) + '\n')
    print('\n'.join(aus))


if __name__ == '__main__':
    auswerten()
