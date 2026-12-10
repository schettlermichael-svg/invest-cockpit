"""Haifischkäfig – Filter innerhalb 🦈 (einstieg60.py, 10.12.2026, Micky: „wir müssen also mit einem haifischkäfig ins
wasser während die haie noch im wasser sind“ + „was ist hiermit?“ – alle 5 Kandidaten + 🦈 bei steigender/fallender 200er).
Fälle wie einstieg51/59: E1–E7 Kraft · Rang ≥ 70, Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR, 10 Jahre (bis 03.11.2026).
🦈 = S&P (SPY) nicht über steigender 200er + Wächter laut (Z IEF unter fallender 200er oder A15 Erstanträge, wie die App).
Kandidaten (nur an 🦈-Tagen, alles am Schluss des Kauftags bekannt):
 1 🌅 Frühzeichen: MACD des SPY dreht unter null oder Lowry-90-%-Tag (wie einstieg57)
 2 Powerplay voll: ▲▲▲ und 🚩 (✚4h gibt es erst ab Dez. 2024 – in dieser Zeit kein 🦈, also ohne ✚4h)
 3 Stärke in der Schwäche: RS-Linie (Titel / SPY) am 252-Tage-Hoch (≤ 5 T alt), S&P unter seiner 200er
 4 Ursache: nur Zinsdruck, nur Arbeitsmarkt, beide
 6 S&P-200er steigt noch (gegen 20 T) gegen fällt
 5 Verpasster Lauf: je Wechsel von 🦈 (≥ 10 T, ab Nov. 2017) auf 🌊/🏄 – die 30 späteren Leader des Reviers (bester Lauf in den 120 T
   nach dem Wechsel): Anstieg vom Tief in der 🦈-Phase bis zum Wechsel gegen den Lauf danach; dazu der S&P.
Maßstab Käfig: Ø R > 0 in 4 von 4 Abschnitten mit 🦈-Fällen, oder 3 von 4 mit ≥ +0,10 R.
Aufruf: python3 einstieg60.py"""
import glob, numpy as np, pandas as pd
import klassen_robust as kr, einstieg38 as e38, einstieg52 as e52, einstieg58 as e58


def m(x):
    if len(x) < 30:
        return (len(x), round(x.kk.mean(), 2) if len(x) else np.nan, 'zu wenige Fälle', '')
    je = x.groupby('abschn', observed=True).kk.mean().dropna()
    plus = f'{int((je > 0).sum())} von {len(je)}'
    return (len(x), round(x.kk.mean(), 2), ' / '.join(f'{a}: {b:+.2f}' for a, b in je.items()), plus)


def main():
    D = pd.concat([pd.read_pickle(x) for x in sorted(glob.glob('ein51_teil[0-3].pkl'))], ignore_index=True)
    D = D.replace([np.inf, -np.inf], np.nan).dropna(subset=['rk']); D['kk'] = D.rk.clip(upper=20)
    D['abschn'] = e38.abschnitt(D.tag)
    gel, F52, _, sp = e52.zustaende()
    idx = sp.index
    B = e58.bausteine(idx); Z, A = B['Z'], B['A15']
    gel = gel.reindex(idx).fillna(False).astype(bool)
    hai = ~gel & (Z | A)
    fr = (F52['MACD des SPY dreht unter null'] | F52['Lowry 90-%-Tage']).reindex(idx).fillna(False).astype(bool)
    m200 = sp.rolling(200).mean(); steigt200 = (m200 > m200.shift(20)).fillna(False); unter = sp < m200
    C, _, _ = kr.matrizen()
    rs = C.div(sp.reindex(C.index), axis=0)
    rshoch = (rs >= rs.rolling(252, min_periods=200).max()).astype(int).rolling(5, min_periods=1).max().astype(bool)
    K = D[D.sig & (D.rang >= 70)].copy()
    t = K.tag
    get = lambda s: s.reindex(t).fillna(False).to_numpy(bool)
    K['hai'], K['fr'], K['z'], K['a'], K['st'], K['unter'] = get(hai), get(fr), get(Z), get(A), get(steigt200), get(unter)
    K['rsh'] = [bool(rshoch.at[d, tk]) if (tk in rshoch.columns and d in rshoch.index) else False for tk, d in zip(K.tk, t)]
    H = K[K.hai]
    zz = [('🦈 alle',) + m(H),
          ('1 🦈 + 🌅 Frühzeichen',) + m(H[H.fr]), ('  🦈 ohne 🌅',) + m(H[~H.fr]),
          ('2 🦈 + ▲▲▲ und 🚩',) + m(H[H.drei & H.rueck]), ('  🦈 + nur ▲▲▲',) + m(H[H.drei & ~H.rueck]),
          ('  🦈 + nur 🚩',) + m(H[~H.drei & H.rueck]), ('  🦈 ohne Verstärker',) + m(H[~H.drei & ~H.rueck]),
          ('3 🦈 + RS-Linie am Hoch, S&P unter 200er',) + m(H[H.rsh & H.unter]), ('  🦈 RS-Linie nicht am Hoch',) + m(H[~H.rsh]),
          ('4 🦈 nur Zinsdruck',) + m(H[H.z & ~H.a]), ('  🦈 nur Arbeitsmarkt',) + m(H[~H.z & H.a]), ('  🦈 beide laut',) + m(H[H.z & H.a]),
          ('6 🦈 + S&P-200er steigt noch',) + m(H[H.st]), ('  🦈 + S&P-200er fällt',) + m(H[~H.st]),
          ('  🦈 + 200er steigt + 🌅',) + m(H[H.st & H.fr]), ('  🦈 + 200er steigt + RS am Hoch',) + m(H[H.st & H.rsh & H.unter]),
          ('  🦈 + 200er steigt + nur Zinsdruck',) + m(H[H.st & H.z & ~H.a])]
    pd.set_option('display.width', 250)
    aus = [__doc__.split('\n')[0], '', f'🦈-Tage in den 10 Jahren: {hai.loc["2017":].mean():.0%} · Jahre: '
           + ', '.join(str(y) for y in sorted({d.year for d in hai.loc["2017":][hai.loc["2017":]].index})), '',
           '--- Kandidaten (Einstiege der Truppe an 🦈-Tagen; „über 0“ = Abschnitte mit Ø R > 0) ---',
           pd.DataFrame(zz, columns=['Filter', 'n', 'Ø R', 'je Abschnitt', 'über 0']).to_string(index=False)]
    # 5 Verpasster Lauf
    h = hai.loc['2017-11':].astype(int)          # SPY-Daten ab 28.11.2016: 200er erst ab Herbst 2017
    wech, i, a = [], 0, h.to_numpy()
    while i < len(a):
        if a[i]:
            j = i
            while j < len(a) and a[j]:
                j += 1
            if j - i >= 10 and j < len(a):
                wech.append((h.index[i], h.index[j]))
            i = j
        i += 1
    T = [c for c in C.columns if c not in e52.ETF]
    zz = []
    for beg, ende in wech:
        try:
            pos = C.index.get_indexer([ende])[0]
        except Exception:  # noqa: BLE001
            continue
        if pos < 0 or pos + 120 >= len(C.index):
            continue
        nach = C[T].iloc[pos + 120] / C[T].iloc[pos] - 1
        top = nach.dropna().nlargest(30).index
        tief = C.loc[beg:ende, top].min()
        vor = (C[top].iloc[pos] / tief - 1)
        spt = sp.loc[beg:ende].min(); spv = sp.loc[ende] / spt - 1; spn = sp.iloc[sp.index.get_loc(ende) + 120] / sp.loc[ende] - 1
        tage_tief = int(np.median([(ende - C.loc[beg:ende, tk].idxmin()).days for tk in top]))
        zz.append((f'{beg:%d.%m.%y}–{ende:%d.%m.%y}', (ende - beg).days, f'{vor.median():+.0%}', f'{nach[top].median():+.0%}',
                   f'{(vor.median()) / (vor.median() + nach[top].median() + vor.median() * nach[top].median()):.0%}',
                   tage_tief, f'{spv:+.0%}', f'{spn:+.0%}'))
    aus += ['', '--- 5 Verpasster Lauf: Wechsel von 🦈 (≥ 10 T) auf 🌊/🏄 · 30 spätere Leader (Median) ---',
            pd.DataFrame(zz, columns=['🦈-Phase', 'Kal.-Tage', 'Leader: Tief→Wechsel', 'Leader: Wechsel→+120 T',
                                      'Anteil vor dem Wechsel', 'Tief vor Wechsel (Kal.-T)', 'S&P Tief→Wechsel',
                                      'S&P Wechsel→+120 T']).to_string(index=False)]
    open('einstieg60_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    main()
