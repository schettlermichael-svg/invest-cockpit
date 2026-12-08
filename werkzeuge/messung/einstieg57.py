"""Marktphase je Tag – Haiwarnung (einstieg57.py, 08.12.2026, Micky: „wir wollen jeden tag zuverlässig einschätzen können,
in welcher phase wir uns an diesem tag befinden. heute sind keine haie im wasser. es ist ein guter tag zum surfen. oder,
heute sind haie gesichtet worden, bleibt lieber draußen. gelände steigt nicht ist etwas für risikofreudige surfer“).
Phasen aus Gelände (S&P über steigender 200er) und Bärenmarkt-Wächter (einstieg56: Z Zinsdruck oder A Arbeitsmarkt):
 🏄 Surfen        Gelände steigt, Wächter ruhig
 👀 Hai in Sicht   Gelände steigt, Wächter laut
 🌊 Unruhige See   Gelände steigt nicht, Wächter ruhig (Korrektur) – darin 🌅 mit Frühzeichen (MACD dreht oder Lowry)
 🦈 Haie im Wasser Gelände steigt nicht, Wächter laut (Bärenmarkt-Umfeld)
Titel (10 Jahre, E1–E7 Kraft · Rang ≥ 70, Kronleuchter): n, Ø R, Anteil voller Verlust (R ≤ −0,9), je Abschnitt.
Index (S&P 500, 20 Jahre): Anteil der Tage, S&P nach 60 T, Anteil der Tage mit einem Absturz ≥ 10 % in den 60 Tagen
danach (der „Hai-Biss“: Tief der nächsten 60 Tage ≥ 10 % unter dem Schluss).
Aufruf: python3 einstieg57.py"""
import glob, numpy as np, pandas as pd
import einstieg38 as e38, einstieg52 as e52, einstieg53 as e53, einstieg56 as e56


def phasen(idx, gel, W, frueh):
    w = W['Z Zinsdruck'] | W['A Arbeitsmarkt']
    p = pd.Series('🌊 Unruhige See', index=idx)
    p[gel & ~w] = '🏄 Surfen'; p[gel & w] = '👀 Hai in Sicht'; p[~gel & w] = '🦈 Haie im Wasser'
    p[(~gel) & (~w) & frueh] = '🌅 Unruhige See + Frühzeichen'
    return p


FOLGE = ['🏄 Surfen', '👀 Hai in Sicht', '🌅 Unruhige See + Frühzeichen', '🌊 Unruhige See', '🦈 Haie im Wasser']
D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20); D['abschn'] = e38.abschnitt(D.tag)
gel, F52, _, sp = e52.zustaende()
fr = (F52['MACD des SPY dreht unter null'] | F52['Lowry 90-%-Tage']).reindex(sp.index).fillna(False)
P = phasen(sp.index, gel.reindex(sp.index).fillna(False).astype(bool), e56.waechter(sp.index), fr)
K = D[D.sig & (D.rang >= 70)].copy(); K['ph'] = P.reindex(K.tag).to_numpy()
aus = [__doc__.split('\n')[0], '', '--- Titel: E1–E7 Kraft · Rang ≥ 70 je Phase am Kauftag (10 Jahre) ---']
zz = []
for ph in FOLGE:
    x = K[K.ph == ph]
    if not len(x):
        zz.append((ph, 0, '', '', '', '')); continue
    je = x.groupby('abschn', observed=True).kk.mean()
    tage = (P == ph).loc['2017':'2026-08'].mean()
    zz.append((ph, f'{tage:.0%}', len(x), round(x.kk.mean(), 2), f'{(x.rk <= -0.9).mean():.0%}',
               ' / '.join(f'{a}: {b:+.2f}' for a, b in je.items() if b == b)))
pd.set_option('display.width', 250)
aus.append(pd.DataFrame(zz, columns=['Phase', 'Tage', 'n', 'Ø R', 'voller Verlust', 'je Abschnitt']).to_string(index=False))
spx = e53.lese('_GSPC'); _, g2, F53 = e53.zustaende()
fr2 = F53['MACD des S&P dreht unter null']
P2 = phasen(spx.index, g2.reindex(spx.index).fillna(False).astype(bool), e56.waechter(spx.index), fr2)
fw = (spx.shift(-60) / spx - 1) * 100
tief = spx[::-1].rolling(60, min_periods=60).min()[::-1].shift(-1)
biss = (tief / spx - 1) <= -0.10
ok = (spx.index >= '2007-06-01') & fw.notna().to_numpy()
zz = []
for ph in FOLGE:
    m = (P2 == ph).to_numpy() & ok
    zz.append((ph, f'{m.sum() / ok.sum():.0%}', round(fw[m].mean(), 1) if m.any() else np.nan,
               f'{biss[m].mean():.0%}' if m.any() else '', f'{(fw[m] > 0).mean():.0%}' if m.any() else ''))
aus += ['', '--- Index: S&P 500 je Phase (06/2007–2026; Frühzeichen hier nur MACD) ---',
        pd.DataFrame(zz, columns=['Phase', 'Tage', 'S&P nach 60 T %', 'Hai-Biss (−10 % in 60 T)', 'S&P nach 60 T > 0']).to_string(index=False)]
j = P2.loc['2007':]
wech = j[j != j.shift()]
aus += ['', 'Wechsel der Phase (Index, ab 2007): ' + ' · '.join(f'{t:%d.%m.%y} {p.split(" ")[0]}' for t, p in wech.items())]
open('einstieg57_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))
