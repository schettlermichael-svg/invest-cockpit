"""Kreuzungs-System 20/70 (02.12.2026) – wie kreuz_system.py, nur 20- und 70-Tage-Linie.
Kreuzungs-System 100/350 ohne Stopp (01.12.2026, Micky: „hier wird auch kein stopp gesetzt. der ausstieg erfolgt
wieder, wenn die linie von oben kreuzt. hier geht man short.“). Je Titel (Ebene Tag): 100-Tage-Linie kreuzt die
350-Tage-Linie von unten → long am Schluss; von oben → long raus und short am Schluss; bis zur nächsten Kreuzung.
Kein Stopp. Je Trade: Ergebnis in %, Haltedauer, tiefster Zwischenstand (größter Rückschlag gegen die Position, %).
Offene Trades am Ende zum letzten Schluss bewertet (getrennt ausgewiesen). Vergleich long: Kaufen und Halten desselben
Titels über dieselbe Spanne ab der ersten Kreuzung. Gruppen: alle · Rang ≥ 90 beim Einstieg (long) / Rang ≤ 10 (short).
Ohne Kosten und Leihgebühren. Achtung: das Revier sind die Titel von heute (Überlebende) – long zu gut, short zu schlecht.
Aufruf: python3 kreuz_system.py → kreuz_system_20_70_ergebnis.txt"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))


def abschnitt(j):
    return '17-19' if j < 2020 else '20-21' if j < 2022 else '22-23' if j < 2024 else '24-26'


def main():
    R = pd.read_pickle(H + '/rang.pkl'); R = R[R.count(axis=1) > 500]
    T, BH = [], []
    for p in sorted(glob.glob(H + '/kurse/*.csv')):
        tk = os.path.basename(p)[:-4]
        try:
            df = pd.read_csv(p, index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            if len(df) < 500:
                continue
            c, h, l = (df[k].to_numpy(float) for k in ('Close', 'High', 'Low'))
            cs = pd.Series(c)
            m100, m350 = cs.rolling(20).mean().to_numpy(), cs.rolling(70).mean().to_numpy()   # hier 20 und 70
            ok = ~np.isnan(m350)
            ueber = m100 > m350
            wechsel = [i for i in range(1, len(c)) if ok[i] and ok[i - 1] and ueber[i] != ueber[i - 1]]
            if not wechsel:
                continue
            n0 = len(T)
            rg = R[tk].reindex(df.index).to_numpy() if tk in R else np.full(len(c), np.nan)
            for k, i in enumerate(wechsel):
                j = wechsel[k + 1] if k + 1 < len(wechsel) else len(c) - 1
                if j <= i:
                    continue
                lang = bool(ueber[i])
                if lang:
                    erg = c[j] / c[i] - 1; tief = l[i + 1:j + 1].min() / c[i] - 1
                else:
                    erg = 1 - c[j] / c[i]; tief = 1 - h[i + 1:j + 1].max() / c[i]
                T.append(dict(tk=tk, tag=df.index[i], art='long' if lang else 'short', erg=erg * 100, tief=tief * 100,
                              tage=j - i, offen=k + 1 == len(wechsel), rang=rg[i]))
            i0 = wechsel[0]
            BH.append(dict(tk=tk, bh=(c[-1] / c[i0] - 1) * 100,
                           sys_lang=np.prod([1 + t['erg'] / 100 for t in T[n0:] if t['art'] == 'long']) * 100 - 100,
                           sys_beide=np.prod([1 + t['erg'] / 100 for t in T[n0:]]) * 100 - 100))
        except Exception as ex:  # noqa: BLE001
            print(tk, ex, file=sys.stderr)
    d = pd.DataFrame(T); b = pd.DataFrame(BH)
    d.to_pickle(H + '/kreuz_system_20_70.pkl')
    z = []

    def zeile(name, g):
        if len(g) == 0:
            return f'{name:44s} keine'
        return (f'{name:44s} n={len(g):6d}  Ø {g.erg.mean():+7.1f} %  Median {g.erg.median():+6.1f} %  Treffer {(g.erg > 0).mean()*100:3.0f} %  '
                f'Ø Tage {g.tage.mean():4.0f}  Ø tiefster Stand {g.tief.mean():+6.1f} %  schlimmster 10 % {g.tief.quantile(0.1):+6.1f} %')
    for art in ('long', 'short'):
        g = d[d.art == art]
        z.append(zeile(f'{art} · alle (mit offenen)', g))
        z.append(zeile(f'{art} · nur geschlossene', g[~g.offen]))
        z.append(zeile(f'{art} · ' + ('Rang ≥ 90' if art == 'long' else 'Rang ≤ 10'), g[g.rang >= 90] if art == 'long' else g[g.rang <= 10]))
        for a in ('17-19', '20-21', '22-23', '24-26'):
            z.append(zeile(f'{art} · Einstieg {a}', g[g.tag.dt.year.map(abschnitt) == a]))
    z.append('')
    z.append(f'Je Titel ab der ersten Kreuzung (n={len(b)}): Kaufen und Halten Median {b.bh.median():+.1f} % · System nur long '
             f'Median {b.sys_lang.median():+.1f} % · System long + short Median {b.sys_beide.median():+.1f} %')
    z.append(f'  Anteil Titel, bei denen das System (long + short) Kaufen und Halten schlägt: {(b.sys_beide > b.bh).mean()*100:.0f} % · '
             f'nur long: {(b.sys_lang > b.bh).mean()*100:.0f} %')
    open(H + '/kreuz_system_20_70_ergebnis.txt', 'w').write('\n'.join(z) + '\n')


if __name__ == '__main__':
    main()
