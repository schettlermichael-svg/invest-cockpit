"""Kandidaten für den Wechsel (einstieg61.py, 10.12.2026, Micky: Beobachtungsliste bei 🦈 auf Powerplay – „okay, dann 1“).
Frage: Werden die Titel, deren RS-Linie bei 🦈 am Hoch steht (rs.RS_HOCH: höchstens 1 % unter dem 52-Wochen-Hoch, wie die
App), die Leader nach dem Wechsel von 🦈 auf 🌊/🏄?
🦈-Phasen wie einstieg60 (Z oder A15, S&P nicht über steigender 200er), ab Nov. 2017, Lücken ≤ 5 Handelstage verbunden,
≥ 10 🦈-Tage. Revier ohne ETF; Titel mit Kurs am Wechsel und 120 Handelstage danach.
Gruppen: K1 RS-Linie am Hoch am letzten 🦈-Tag (so stünde die Liste beim Wechsel) · K2 an mindestens einem 🦈-Tag am Hoch
(S&P unter 200er) · Truppe Rang ≥ 70 am letzten 🦈-Tag · Rest = alle übrigen.
Ergebnis je Gruppe: Median Lauf Wechsel → +60 / +120 T, Anteil unter den 10 % besten (+120 T), Trefferquote gegen Zufall.
Maßstab: K besser als Rest und Truppe in jeder Phase.
Aufruf: python3 einstieg61.py"""
import pandas as pd
import klassen_robust as kr, einstieg52 as e52, einstieg58 as e58

RS_HOCH = 0.99


def phasen(hai):
    h = hai.loc['2017-11':]
    tage = list(h[h].index)
    ph, beg, letzt = [], None, None
    pos = {d: i for i, d in enumerate(h.index)}
    for d in tage:
        if beg is None:
            beg = letzt = d
        elif pos[d] - pos[letzt] <= 6:
            letzt = d
        else:
            ph.append((beg, letzt)); beg = letzt = d
    if beg is not None:
        ph.append((beg, letzt))
    return [(b, e) for b, e in ph if int(h.loc[b:e].sum()) >= 10]


def main():
    gel, _, _, sp = e52.zustaende()
    idx = sp.index
    B = e58.bausteine(idx)
    gel = gel.reindex(idx).fillna(False).astype(bool)
    hai = ~gel & (B['Z'] | B['A15'])
    unter = sp < sp.rolling(200).mean()
    C, _, _ = kr.matrizen()
    T = [c for c in C.columns if c not in e52.ETF]
    C = C[T]
    rs = C.div(sp.reindex(C.index).ffill(), axis=0)
    am = rs >= RS_HOCH * rs.rolling(252, min_periods=166).max()
    Rg = pd.read_pickle('rang.pkl').reindex(columns=T)
    zz, zj = [], []
    for beg, ende in phasen(hai):
        p = C.index.get_indexer([ende])[0]
        nxt = p + 1                                     # erster Tag nach 🦈
        if p < 0 or nxt + 120 >= len(C.index):
            continue
        basis = C.iloc[nxt]
        n60, n120 = C.iloc[nxt + 60] / basis - 1, C.iloc[nxt + 120] / basis - 1
        ok = basis.notna() & n120.notna()
        n120, n60 = n120[ok], n60[ok]
        top = n120 >= n120.quantile(0.9)
        k1 = am.iloc[p].reindex(n120.index).fillna(False)
        tage = hai.loc[beg:ende]; tage = tage[tage & unter.reindex(tage.index).fillna(False)].index
        k2 = am.reindex(tage).any().reindex(n120.index).fillna(False)
        rg = Rg.reindex(Rg.index[Rg.index <= ende]).ffill().iloc[-1] if (Rg.index <= ende).any() else pd.Series(dtype=float)
        tr = (rg.reindex(n120.index) >= 70).fillna(False)
        rest = ~k1 & ~k2 & ~tr
        for nm, g in (('K1 RS am Hoch am letzten 🦈-Tag', k1), ('K2 RS am Hoch an einem 🦈-Tag', k2),
                      ('Truppe Rang ≥ 70', tr), ('K1 und Truppe', k1 & tr), ('Rest', rest), ('alle', ok[ok])):
            g = g.astype(bool)
            if g.sum() == 0:
                continue
            zz.append((f'{beg:%d.%m.%y}–{ende:%d.%m.%y}', nm, int(g.sum()), f'{n60[g].median():+.0%}', f'{n120[g].median():+.0%}',
                       f'{top[g].mean():.0%}', round(top[g].mean() / 0.1, 1)))
            zj.append((nm, f'{beg:%y}', n120[g].median(), top[g].mean()))
    pd.set_option('display.width', 250)
    S = pd.DataFrame(zj, columns=['g', 'p', 'med', 'top'])
    gesamt = S.groupby('g', sort=False).agg(med=('med', 'mean'), top=('top', 'mean'))
    aus = [__doc__.split('\n')[0], '', '--- je 🦈-Phase: Lauf ab dem ersten Tag nach 🦈 (Median), Anteil unter den 10 % besten (+120 T) ---',
           pd.DataFrame(zz, columns=['🦈-Phase', 'Gruppe', 'Titel', '+60 T', '+120 T', 'unter 10 % besten', '× Zufall']).to_string(index=False),
           '', '--- Mittel über die Phasen ---',
           gesamt.assign(med=lambda d: d.med.map('{:+.0%}'.format), top=lambda d: d.top.map('{:.0%}'.format)).to_string()]
    open('einstieg61_ergebnis.txt', 'w').write('\n'.join(aus) + '\n'); print('\n'.join(aus))


if __name__ == '__main__':
    main()
