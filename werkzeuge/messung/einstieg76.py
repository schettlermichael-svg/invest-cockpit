"""Rückeroberung der Durchschnittslinien und Surfen (einstieg76.py, 28.12.2026, Micky: „was sind zwischenschritte auf dem
weg der kurs zurückeroberung. rückeroberung gd10/20. dann gd 50. surfen entlang des gd 10/gd20. rückeroberung des gd 200“
– dann „miss bitte alles durch“).

Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App, Yahoo dividendenbereinigt; GD = einfacher gleitender
Durchschnitt der Schlusskurse. Kauf am Schluss, Stopp 3 ATR, Kronleuchter 8 ATR (≤ 250 T, gekappt 20 R), dazu fest 70 T –
wie einstieg75 (Hilfen von dort).
Ereignisse je Linie (10, 20, 50, 200):
  A · jede Rückkehr: Schluss heute über dem GD, gestern darunter
  B · Rückeroberung nach Einbruch (wie einstieg37): der erste Schluss wieder über dem GD nach einem Einbruch (erster
      Schluss darunter nach mindestens 20 Schlüssen darüber), bis 90 Tage nach dem Einbruch
Surfen an GD 10 bzw. 20: Aufwärtstrend (Schluss > GD 20 > GD 50, GD 20 höher als vor 5 Tagen, mindestens 10 der letzten
15 Schlüsse über dem GD 20); heute berührt das Tief den GD (Tief ≤ GD + ¼ ATR) und der Schluss liegt darüber.
  C · zurück nach langer Zeit darunter: Schluss heute über dem GD nach mindestens 20 Schlüssen in Folge darunter
      (die Rückkehr nach einer Bodenbildung, nicht der kurze Ausrutscher)
Abfolge: Rückeroberung GD 200 (B), während der Kurs schon über GD 10, 20 und 50 steht – der letzte Schritt der Skizze.
Gruppen: Spitzengruppe (wie einstieg75: Kraft, Grundtrend steigt, Rang ≥ 70) und alle Titel bei steigendem Grundtrend.
vorn = Abschnitte über dem beliebigen Tag derselben Gruppe; in der Spitzengruppe zusätzlich gegen E1–E7.
Aufruf: DATEN=<Ordner mit kurse/, revier.csv, spitze70.pkl> python3 einstieg76.py <teil 0–1> ; … auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import einstieg75 as e75                             # noqa: E402  lesen, atr, r_kron, r_fest, ABSCHNITTE, ek
D = e75.D
LINIEN = (10, 20, 50, 200)
EINBRUCH_VOR, EINBRUCH_FRIST, LANG_UNTER = 20, 90, 20
SURF_BERUEHR, SURF_STEIGT, SURF_FENSTER, SURF_MIN = 0.25, 5, 15, 10


def teil(nr, von=2):
    sp = pd.read_pickle(f"{D}/spitze70.pkl")
    spy = e75.lesen("SPY").Close
    m200 = spy.rolling(200).mean(); gel = (spy > m200) & (m200 > m200.shift(20))
    zeilen = []
    for tk in sorted(sp.columns)[nr::von]:
        try:
            df = e75.lesen(tk)
            if df is None or len(df) < 400:
                continue
            idx = df.index; n = len(df)
            o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
            a = e75.atr(h, l, c); cs = pd.Series(c)
            gd = {k: cs.rolling(k).mean().to_numpy() for k in LINIEN}
            ueber = {k: c > gd[k] for k in LINIEN}
            vl = e75.ek.verlauf(df[["Open", "High", "Low", "Close", "Volume"]])
            e_any = np.zeros(n, bool)
            for k_ in vl:
                e_any |= vl[k_]
            ereig = {}
            for k in LINIEN:
                u = ueber[k]
                A = np.zeros(n, bool); A[1:] = u[1:] & ~u[:-1]
                B = np.zeros(n, bool)
                lauf = pd.Series(u.astype(int)).groupby((~u).cumsum()).cumsum().to_numpy()   # Schlüsse in Folge darüber
                einbruch = -10 ** 9
                for i in range(1, n):
                    if not u[i] and u[i - 1] and lauf[i - 1] >= EINBRUCH_VOR:
                        einbruch = i
                    elif u[i] and not u[i - 1] and 0 < i - einbruch <= EINBRUCH_FRIST:
                        B[i] = True; einbruch = -10 ** 9
                unter = pd.Series((~u).astype(int)).groupby(u.cumsum()).cumsum().to_numpy()   # Schlüsse in Folge darunter
                C = np.zeros(n, bool); C[1:] = A[1:] & (unter[:-1] >= LANG_UNTER)
                ereig[f"A{k}"], ereig[f"B{k}"], ereig[f"C{k}"] = A, B, C
            g20s = gd[20] > np.r_[np.full(SURF_STEIGT, np.nan), gd[20][:-SURF_STEIGT]]
            ueb20 = pd.Series(ueber[20].astype(int)).rolling(SURF_FENSTER).sum().to_numpy()
            trend = (c > gd[20]) & (gd[20] > gd[50]) & g20s & (ueb20 >= SURF_MIN)
            for k in (10, 20):
                ereig[f"S{k}"] = trend & (l <= gd[k] + SURF_BERUEHR * a) & (c > gd[k])
            ereig["F200"] = ereig["B200"] & ueber[10] & ueber[20] & ueber[50]
            spz = sp[tk].reindex(idx).fillna(False).to_numpy(bool)
            gl = gel.reindex(idx).fillna(False).to_numpy(bool)
            corona = (idx >= "2020-02-15") & (idx <= "2020-05-31")
            for s in range(300, n - e75.FEST - 2):
                if not gl[s] or corona[s] or not a[s] > 0:
                    continue
                arten = [k_ for k_, m in ereig.items() if m[s]]
                if e_any[s]:
                    arten.append("E")
                if s % 5 == 0:
                    arten.append("Z")
                if not arten:
                    continue
                st0 = c[s] - e75.STOPP * a[s]
                rk, rf = e75.r_kron(o, l, c, a, s, c[s], st0), e75.r_fest(o, l, c, s, c[s], st0)
                for art in arten:
                    zeilen.append((tk, idx[s], art, bool(spz[s]), rk, rf))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=["tk", "tag", "art", "spitze", "rk", "rf"]), f"{D}/ein76_teil{nr}.pkl")


NAMEN = {"A10": "GD 10 · jede Rückkehr", "B10": "GD 10 · Rückeroberung nach Einbruch",
         "A20": "GD 20 · jede Rückkehr", "B20": "GD 20 · Rückeroberung nach Einbruch",
         "A50": "GD 50 · jede Rückkehr", "B50": "GD 50 · Rückeroberung nach Einbruch",
         "A200": "GD 200 · jede Rückkehr", "B200": "GD 200 · Rückeroberung nach Einbruch",
         "C10": "GD 10 · zurück nach ≥ 20 Schlüssen darunter", "C20": "GD 20 · zurück nach ≥ 20 Schlüssen darunter",
         "C50": "GD 50 · zurück nach ≥ 20 Schlüssen darunter", "C200": "GD 200 · zurück nach ≥ 20 Schlüssen darunter",
         "F200": "GD 200 zurück, schon über GD 10/20/50 (letzter Schritt)",
         "S10": "Surfen · Berührung GD 10 im Aufwärtstrend", "S20": "Surfen · Berührung GD 20 im Aufwärtstrend"}


def auswerten():
    d = pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f"{D}/ein76_teil*.pkl"))])
    d["ab"] = None
    for nm, a_, b_ in e75.ABSCHNITTE:
        d.loc[(d.tag >= a_) & (d.tag <= b_ + "-12-31"), "ab"] = nm

    def zeile(name, x, *basen):
        if not len(x):
            return f"{name:58s}     0"
        ab = x.groupby("ab").rk.agg(["mean", "size"])
        teile = " / ".join(f"{nm}: {ab.loc[nm, 'mean']:+.2f} ({int(ab.loc[nm, 'size'])})" if nm in ab.index else f"{nm}: –"
                           for nm, *_ in e75.ABSCHNITTE)
        vorn = " ".join(f"{bn} {sum(1 for nm, *_ in e75.ABSCHNITTE if nm in ab.index and ab.loc[nm, 'mean'] > b.get(nm, np.inf))}/4"
                        for bn, b in basen)
        return (f"{name:58s} {len(x):7d}  Ø R Kron {x.rk.mean():+.2f}  fest 70 T {x.rf.mean():+.2f}  Gewinn "
                f"{100 * (x.rk > 0).mean():3.0f} %  24-26 {x[x.ab == '24-26'].rk.mean():+.2f}  vorn {vorn}   {teile}")
    out = [__doc__.split("\n")[0], ""]
    for titel, g in (("Spitzengruppe (Kraft, Rang ≥ 70), Grundtrend steigt", d[d.spitze]),
                     ("Alle Titel, Grundtrend steigt", d)):
        bz = g[g.art == "Z"].groupby("ab").rk.mean().to_dict()
        be = g[g.art == "E"].groupby("ab").rk.mean().to_dict()
        basen = [("Tag", bz)] + ([("E1–E7", be)] if titel.startswith("Spitzen") else [])
        out += [f"--- {titel} · vorn = Abschnitte über dem beliebigen Tag (und E1–E7) ---",
                zeile("beliebiger Tag (jeder 5.)", g[g.art == "Z"], *basen),
                zeile("E1–E7", g[g.art == "E"], *basen)]
        out += [zeile(nm, g[g.art == k], *basen) for k, nm in NAMEN.items()] + [""]
    txt = "\n".join(out)
    open(f"{H}/einstieg76_ergebnis.txt", "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    auswerten() if sys.argv[1] == "auswerten" else teil(int(sys.argv[1]))
