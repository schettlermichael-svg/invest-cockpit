"""Depot-Hitze und Risiko je Trade (03.12.2026, Micky: „warum eigentlich depot hitze bei 6 Prozent?“). Grundlage:
einstieg22.py (E1–E5, Truppe Kraft · Gelände steigt · Rang ≥ 90, Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR, R
gekappt bei 20, tiefster Verlust −3 R bei Lücken). Chronologisch über 2018–2026: ein Titel höchstens einmal zugleich;
ein Signal wird genommen, wenn die Hitze Platz hat – Hitze = Summe der Risiken offener Positionen, eine Position zählt,
bis ihr Kronleuchter den Kauf sichert (wie depot.offenes_risiko); am selben Tag in fester Reihenfolge (Ticker). Konto
nur zu Ausstiegen bewertet (geschlossene Trades) – der Rückgang zwischendurch ist größer als hier ausgewiesen.
Aufruf (nach einstieg22.py): python3 hitze_sim.py"""
import glob, numpy as np, pandas as pd
E = pd.concat(pd.read_pickle(x)[0] for x in sorted(glob.glob('ein22_teil[0-3].pkl'))).replace([np.inf, -np.inf], np.nan)
E = E[E.K & E.rk.notna()].sort_values(['tag', 'tk'])
E['r'] = E.rk.clip(upper=20, lower=-3)
idx = pd.bdate_range(E.tag.min(), E.tag.max() + pd.Timedelta(days=400))
E['aus'] = [idx[min(idx.searchsorted(t) + int(d), len(idx) - 1)] for t, d in zip(E.tag, E.dk)]
E['frei'] = [idx[min(idx.searchsorted(t) + int(d), len(idx) - 1)] for t, d in zip(E.tag, E.ds)]
jahre = (E.tag.max() - E.tag.min()).days / 365.25
zeilen = []
for risk in (0.5, 1.0, 1.5, 2.0, 3.0):
    for cap in (4, 6, 8, 10, 15, 100):
        konto, hoch, mdd, n, gleich = 1.0, 1.0, 0.0, 0, []
        offen = []          # (aus, tk, risiko_euro, R, frei)
        for tag, grp in E.groupby('tag', sort=True):
            for o_ in sorted([o for o in offen if o[0] <= tag], key=lambda o: o[0]):
                konto += o_[2] * o_[3]; hoch = max(hoch, konto); mdd = max(mdd, 1 - konto / hoch)
            offen = [o for o in offen if o[0] > tag]
            for z in grp.itertuples():
                hitze = sum(o[2] for o in offen if o[4] > tag) / konto * 100
                if any(o[1] == z.tk for o in offen) or hitze + risk > cap + 1e-9:
                    continue
                offen.append((z.aus, z.tk, konto * risk / 100, z.r, z.frei)); n += 1
            gleich.append(len(offen))
        for o_ in sorted(offen, key=lambda o: o[0]):
            konto += o_[2] * o_[3]; hoch = max(hoch, konto); mdd = max(mdd, 1 - konto / hoch)
        zeilen.append((risk, 'ohne' if cap == 100 else cap, n, int(np.max(gleich)), round((konto ** (1 / jahre) - 1) * 100, 1),
                       round(mdd * 100, 1)))
t = pd.DataFrame(zeilen, columns=['Risiko je Trade %', 'Hitze max %', 'Trades', 'Positionen zugleich (max)',
                                  'Rendite p. a. %', 'größter Rückgang % (geschlossen)'])
open('hitze_sim_ergebnis.txt', 'w').write(__doc__ + f'\nZeitraum {E.tag.min():%Y-%m} bis {E.tag.max():%Y-%m}, Signale {len(E)}\n\n'
                                          + t.to_string(index=False) + '\n')
print(open('hitze_sim_ergebnis.txt').read())
