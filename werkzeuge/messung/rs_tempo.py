"""Holt die Truppe auf? (Micky 30.11.2026, HWM-Frage) – Ebene Tag, long, 10 Jahre.
Hebt eine schnell aufholende RS-Linie ein B-Setup? Zwei Merkmale am Signaltag, ohne Blick in die Zukunft:
- Rang-Sprung: RS-Rang (rang.pkl, wie bausteine.py) heute mindestens SPRUNG Plätze über dem Rang vor 20 Handelstagen
- RS-Tempo: Anstieg der RS-Linie (Kurs ÷ SPY) über 20 Handelstage unter den besten 10 % aller Titel an diesem Tag
E_N (Faith) = Ø MGA ÷ Ø MUA über N Tage in ATR des Signaltags. Note wie in der App (A+ / A / B).
Aufruf: python3 rs_tempo.py  (legt beim ersten Lauf kurs_matrix.pkl an)"""
import os, glob, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SPRUNG, TEMPO_TAGE, TEMPO_ANTEIL, NS = 20, 20, 0.90, (20, 50, 70)


def ja(x):
    return str(x).strip().lower() in ('true', '1', '1.0')


def matrizen():
    p = H + '/kurs_matrix.pkl'
    if os.path.exists(p):
        C = pd.read_pickle(p)
    else:
        C = {}
        for f in glob.glob(H + '/kurse/*.csv'):
            tk = os.path.basename(f)[:-4]
            d = pd.read_csv(f, index_col=0, parse_dates=True)['Close']
            C[tk] = d[d > 0]
        C = pd.DataFrame(C)
        C.to_pickle(p)
    spy = C['SPY'] if 'SPY' in C else pd.read_csv(H + '/kurse/SPY.csv', index_col=0, parse_dates=True)['Close']
    C = C.reindex(spy.index)
    rs = C.div(spy, axis=0)
    tempo = (rs / rs.shift(TEMPO_TAGE) - 1).rank(axis=1, pct=True)
    R = pd.read_pickle(H + '/rang.pkl')
    R = R[R.count(axis=1) > 500]
    return tempo, R, R.shift(TEMPO_TAGE)


def main():
    tempo, R, R20 = matrizen()
    S = {}

    def add(g, w):
        s = S.setdefault(g, np.zeros(7))
        s[:6] += w; s[6] += 1

    for f in sorted(glob.glob(H + '/signale/*.csv')):
        tk = os.path.basename(f)[:-4]
        try:
            sg = pd.read_csv(f, parse_dates=['tag'])
            if 'atr' not in sg or 'setup' not in sg:
                continue
            df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True)
            df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])].dropna()
            h, l, c = (df[k].to_numpy(float) for k in ('High', 'Low', 'Close'))
            n = len(c)
            pos = df.index.get_indexer(sg['tag'])
            sg = sg[pos >= 0].assign(i=pos[pos >= 0])
            sg = sg[(sg['atr'] > 0) & (sg['i'] + 70 < n)]
            lang = sg['setup'].isin(['fortsetzung', 'aufbruch', 'ruecktest'])
            zuf = (sg['i'] % 5 == 0)
            sg = sg[lang | zuf]
            bp = f'{H}/bausteine/{tk}.csv'
            if os.path.exists(bp) and os.path.getsize(bp) > 10:
                bs = pd.read_csv(bp, parse_dates=['tag']).drop(columns=['setup'], errors='ignore').drop_duplicates('tag')
                sg = sg.merge(bs, on='tag', how='left')
            for d in sg.itertuples(index=False):
                d = d._asdict()
                i, a, tag = int(d['i']), float(d['atr']), d['tag']
                try:
                    tp = tempo.at[tag, tk] if tk in tempo else np.nan
                except KeyError:
                    tp = np.nan
                try:
                    r_, r20 = R.at[tag, tk], R20.at[tag, tk]
                except KeyError:
                    r_, r20 = np.nan, np.nan
                sprung = r_ == r_ and r20 == r20 and r_ - r20 >= SPRUNG
                schnell = tp == tp and tp >= TEMPO_ANTEIL
                w = []
                for N in NS:
                    w += [max(h[i + 1:i + N + 1].max() - c[i], 0) / a, max(c[i] - l[i + 1:i + N + 1].min(), 0) / a]
                w = np.array(w)
                if d['i'] % 5 == 0:
                    add('Zufall long | alle', w)
                    add('Zufall long | RS-Tempo ' + ('ja' if schnell else 'nein'), w)
                    add('Zufall long | Rang-Sprung ' + ('ja' if sprung else 'nein'), w)
                s = d.get('setup')
                if s not in ('fortsetzung', 'aufbruch', 'ruecktest'):
                    continue
                rang = pd.to_numeric(d.get('rang'), errors='coerce')
                note = 'A+' if ja(d.get('mom_auf')) and rang >= 70 else 'A' if ja(d.get('rs_vor_kurs')) or rang >= 70 else 'B'
                neu = ('A+' if (ja(d.get('mom_auf')) or schnell) and rang >= 70 else
                       'A' if ja(d.get('rs_vor_kurs')) or rang >= 70 or schnell else 'B')     # Weg 1 + 2 (30.11.)
                add(f'Neu Note {neu} | alle', w)
                add(f'Neu {s.capitalize()} Note {neu} | alle', w)
                if neu == 'A+' and not (ja(d.get('mom_auf')) and rang >= 70):
                    add('Neu Note A+ | nur über Tempo', w)
                if neu == 'A' and note == 'B':
                    add('Neu Note A | aus B aufgestiegen', w)
                for pre in (f'Note {note}', f'{s.capitalize()} Note {note}'):
                    add(f'{pre} | alle', w)
                    add(f'{pre} | RS-Tempo ' + ('ja' if schnell else 'nein'), w)
                    add(f'{pre} | Rang-Sprung ' + ('ja' if sprung else 'nein'), w)
                    if sprung and schnell:
                        add(f'{pre} | beides', w)
        except Exception as e:  # noqa: BLE001
            print(tk, e, file=sys.stderr)
    zeilen = [f'{k:45s} n={int(s[6]):8d}  E20 {s[0]/s[1]:.2f}  E50 {s[2]/s[3]:.2f}  E70 {s[4]/s[5]:.2f}'
              for k, s in sorted(S.items()) if s[6] >= 30]
    print('\n'.join(zeilen))
    open(H + '/rs_tempo_ergebnis.txt', 'w').write('\n'.join(zeilen) + '\n')


if __name__ == '__main__':
    if sys.argv[1:] == ['matrix']:
        matrizen(); print('Matrix fertig')
    else:
        main()
