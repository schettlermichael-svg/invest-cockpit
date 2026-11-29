"""E-Quotienten-Messung (Faith Kap. 5) – Tag für Tag ohne Blick in die Zukunft: an jedem Tag sieht die App nur die
letzten 756 Tageskerzen (3 Jahre, wie daten.kurse). Je Tag: Setup (zonen.trade + zirkel.setup-Namen), Tor Richtung,
Woche (Livermore-Spalte), Pendel-Abpraller. Ergebnis je Titel als CSV."""
import sys, os, time, glob, numpy as np, pandas as pd
IC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'code')
sys.path[:0] = [IC+'/kern', IC+'/oberflaeche', IC+'/werkzeuge']
import zonen, vcp_zone, tore, livermore
H = os.path.dirname(os.path.abspath(__file__)); Z = H+'/signale'
FENSTER, START = 756, 260

def name(t):
    auf = t.get("zone_trend", "AT") == "AT"
    return {"ausbruch": "fortsetzung" if auf else "aufbruch", "ruecktest": "ruecktest",
            "short": "abbruch" if auf else "abwaerts"}[t["art"]]

def titel(tk):
    aus = f'{Z}/{tk}.csv'
    if os.path.exists(aus) and os.path.getsize(aus) > 10: return
    df = pd.read_csv(f'{H}/kurse/{tk}.csv', index_col=0, parse_dates=True).dropna()
    df = df[(df['Close'] > 0) & (df['High'] >= df['Low'])]
    zeilen = []
    gesehen = set()
    for i in range(START, len(df)):
        d = df.iloc[max(0, i-FENSTER+1):i+1]
        try:
            ba = zonen.basis(d)
            a_ = float(vcp_zone.atr(d).iloc[-1])
            e = {"df": d, "name": "Tag", "atr": a_, "struktur": {"balance_start": d.index[0]}}
            la = zonen.lage(e, ba, profil=False)
            t = zonen.trade(e, la, ba)
            ri = tore.richtung(d)
        except Exception as ex:
            zeilen.append(dict(tag=d.index[-1], fehler=str(ex)[:80])); continue
        aktiv = name(t) if t and not t["wartet"] else None
        kante = round(float(t["pivot"]), 4) if aktiv else None
        neu = aktiv if aktiv and (aktiv, kante) not in gesehen else None   # je Setup und Kante nur das erste Signal
        if neu: gesehen.add((aktiv, kante))
        # Pendeln: Abpraller an der Kante einer stehenden Spanne (Docht bis ¼ ATR heran, Schluss bleibt drin)
        pend = None
        if la and la.get("zone") and la["phase"] in ("aufbau", "kante") and not la.get("alt"):
            lo, hi = la["zone"]; k = d.iloc[-1]
            if k['Low'] <= lo + 0.25*a_ and k['Close'] > lo and k['Close'] < lo + (hi-lo)/3: pend = 1
            elif k['High'] >= hi - 0.25*a_ and k['Close'] < hi and k['Close'] > hi - (hi-lo)/3: pend = -1
        r = dict(tag=d.index[-1], atr=a_, phase=la["phase"] if la else None, setup=neu, kante=kante if neu else None,
                 richtung=(ri or {}).get("wert"), woche=(ri or {}).get("woche_lage"), pendel=pend)
        if neu:
            to = tore.tore(d, t)
            r.update(ort=to["o"], risiko=t["risiko"], volumen=bool((ba["ausbruch"] or {}).get("mit_volumen")))
        zeilen.append(r)
    pd.DataFrame(zeilen).to_csv(aus, index=False)

if __name__ == '__main__':
    from multiprocessing import Pool
    tk = sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(H+'/kurse/*.csv'))
    t0 = time.time()
    with Pool(int(os.environ.get('KERNE', 4))) as p:
        for n, _ in enumerate(p.imap_unordered(titel, tk, chunksize=1), 1):
            if n % 20 == 0 or n == len(tk): print(n, 'von', len(tk), f'{(time.time()-t0)/60:.1f} min', flush=True)
    print('FERTIG', flush=True)
