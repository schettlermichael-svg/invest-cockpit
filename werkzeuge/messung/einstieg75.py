"""Ausbruch aus kurzer Konsolidierung und Wiederanlauf nach 🪶 (einstieg75.py, 28.12.2026, Micky: „was ist eigentlich mit
titeln, die sich nach einer konsolidierung wieder stabilisieren bzw. erstarken? oder nach einem flacheren rücksetzer wieder
fahrt aufnehmen?“ – gewählt A: Tiefe in Bändern am Lauf und vom Hoch, dazu das Zusammenziehen nach Minervini).

Ebene Tag, 10 Jahre (ohne 15.02.–31.05.2020), Revier der App (heutige Titel – Überlebende), Yahoo dividendenbereinigt.
Kauf am Schluss, Stopp 3 ATR (14), Kronleuchter 8 ATR (≤ 250 T, gekappt 20 R) und fest 70 Tage – wie die App.
Spitzengruppe wie einstieg38/66: Kraft (vorne = ⭐ RS-Hoch vor Kurs, RS-Tempo-Spitze 10 %, 🚀 2 % oder Rang ≥ 70; Geld =
Sektor-ETF und Branche im Feld Führend/Erstarkend) · Grundtrend steigt (SPY über der 200er, 200er steigt in 20 T) · Rang ≥ 70.
Die Gruppenfelder hier: Sektor = Sektor-ETF, Branche = gleich gewichteter Index der Branchentitel des Reviers (≥ 3), Feld
nach kern/sektoren (RS-Stärke 26 W, Glättung 4 W, Schwung 6 W), bekannt am letzten Freitag.

K · Ausbruch aus kurzer Konsolidierung: Hoch der Konsolidierung = höchstes Hoch der letzten 40 Tage, gesetzt vor 15–40
Tagen; heute erster Schluss darüber; Volumen heute über dem 50-Tage-Schnitt (bis gestern).
  Tiefe vom Hoch  = (Hoch − tiefstes Tief seitdem) ÷ Hoch                 Bänder ≤ 15 · 15–25 · 25–35 · > 35 %
  Tiefe am Lauf   = (Hoch − tiefstes Tief) ÷ (Hoch − letztes Schwungtief vor dem Hoch, Schwung 2 ATR – der Lauf wie bei 🪶)
                                                                          Bänder < 15 · 15–33 · 33–50 · ≥ 50 %
  Zusammenziehen  = Spanne des letzten Drittels der Konsolidierung kleiner als der erste Rücksetzer (erstes Drittel)
W · Wiederanlauf nach 🪶: in den 20 Tagen davor mindestens ein Tag mit flachem Rücksetzer (< 15 % des Laufs, Regel der
App, einstieg66); heute erster Schluss über dem 10-Tage-Hoch.
Vergleich: E1–E7 der Spitzengruppe; E1–E7 mit 🪶 (der Verstärker, einstieg66); beliebiger Tag der Spitzengruppe (jeder 5.).
Aufruf: python3 einstieg75.py prep ; python3 einstieg75.py <teil 0–1> ; python3 einstieg75.py auswerten"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("DATEN", H)                       # Ordner mit kurse/ und revier.csv
sys.path.insert(0, os.path.join(H, "..", "..", "kern"))
import einstieg as ek                                # noqa: E402  die Einstiege der App (verlauf)

ATR_T, STOPP, KRON, MAX_T, KAPPE, FEST = 14, 3.0, 8.0, 250, 20.0, 70
SCHWUNG, LAUF_MIN, RUECK_MIN, FLACH = 2.0, 4.0, 1.0, 15.0
K_MIN, K_MAX, W_FENSTER, W_HOCH, LAUF3 = 15, 40, 20, 10, 63
VORNE = ("Führend", "Erstarkend")
SEKTOR_ETF = ("XLK", "XLC", "XLY", "XLF", "XLI", "XLB", "XLE", "XLV", "XLP", "XLU", "XLRE")
B_HOCH = [(0, "≤ 15 %"), (15, "15–25 %"), (25, "25–35 %"), (35, "> 35 %")]
B_LAUF = [(0, "< 15 %"), (15, "15–33 %"), (33, "33–50 %"), (50, "≥ 50 %")]
ABSCHNITTE = (("17-19", "2017", "2019"), ("20-21", "2020", "2021"), ("22-23", "2022", "2023"), ("24-26", "2024", "2026"))


def lesen(tk):
    p = f"{D}/kurse/{tk}.csv"
    if not os.path.exists(p):
        return None
    d = pd.read_csv(p, index_col=0, parse_dates=True).dropna()
    return d[(d.Close > 0) & (d.High >= d.Low) & (d.Low > 0)]


def atr(h, l, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.c_[h - l, np.abs(h - pc), np.abs(l - pc)], axis=1)
    return pd.Series(tr).rolling(ATR_T).mean().to_numpy()


def anker_reihe(h, l, a, k):
    """Je Tag i: Index des letzten bestätigten Schwungtiefs (bekannt am Ende von Tag i), sonst -1 (wie einstieg64)."""
    n = len(h); aus = np.full(n, -1); anker = -1
    auf = True; hi, lo, lo_i = h[0], l[0], 0
    for i in range(1, n):
        if not a[i] > 0:
            aus[i] = anker; continue
        if auf:
            hi = max(hi, h[i])
            if l[i] <= hi - k * a[i]:
                auf = False; lo, lo_i = l[i], i
        else:
            if l[i] < lo:
                lo, lo_i = l[i], i
            if h[i] >= lo + k * a[i]:
                auf = True; anker = lo_i; hi = h[i]
        aus[i] = anker
    return aus


def tiefe_reihe(h, l, c, a, anc):
    """🪶 Tiefe des Rücksetzers in % des Laufs je Tag (wie einstieg66 / rueckenwind.flach_tiefe); -1 = am Hoch."""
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
    return aus


def r_kron(o, l, c, a, s, ein, st0):
    W = min(MAX_T, len(c) - 1 - s)
    hc = np.maximum.accumulate(c[s:s + W])
    stp = np.maximum(st0, np.maximum.accumulate(hc - KRON * a[s:s + W]))
    ber = l[s + 1:s + 1 + W] <= stp
    if ber.any():
        k = int(np.argmax(ber))
        r = (min(o[s + 1 + k], stp[k]) - ein) / (ein - st0)
    else:
        r = (c[s + W] - ein) / (ein - st0)
    return min(r, KAPPE)


def r_fest(o, l, c, s, ein, st):
    w = l[s + 1:s + 1 + FEST]
    t_ = np.nonzero(w <= st)[0]
    if len(t_):
        return (min(o[s + 1 + t_[0]], st) - ein) / (ein - st)
    return min((c[s + FEST] - ein) / (ein - st), KAPPE)


def _feld(kurs, spy):
    rs = (kurs / spy.reindex(kurs.index).ffill()).resample("W-FRI").last().dropna()
    st = (100 * rs / rs.rolling(26).mean()).ewm(span=4).mean()
    sw = 100 + st.diff(6)
    f = pd.Series(np.where(st >= 100, np.where(sw >= 100, "Führend", "Ermüdend"),
                           np.where(sw >= 100, "Erstarkend", "Abgehängt")), index=st.index)
    return f.where(st.notna() & sw.notna())


def prep():
    """Spitzengruppe je Tag und Titel → spitze.pkl (bool), dazu GEL."""
    rv = pd.read_csv(f"{D}/revier.csv", keep_default_na=False).drop_duplicates("ticker").set_index("ticker")
    C, V = {}, {}
    for tk in list(rv.index) + ["SPY", *SEKTOR_ETF]:
        d = lesen(tk)
        if d is not None and len(d) > 300:
            C[tk], V[tk] = d.Close, d.Volume
    C = pd.DataFrame(C).sort_index(); spy = C.pop("SPY")
    etf = {e: C.pop(e) for e in SEKTOR_ETF if e in C}
    C = C[[t for t in C.columns if t in rv.index]]
    print("Titel", C.shape, flush=True)
    summe, gewicht = 0 * C.fillna(0), 0 * C.fillna(0)      # RS-Rang nach IBD (bausteine.rang_matrix)
    for k, w in ((1, .4), (2, .2), (3, .2), (4, .2)):
        q = C / C.shift(63 * k) - 1
        da = q.notna()
        summe, gewicht = summe + (w * q).where(da, 0), gewicht + w * da
    rang = ((summe / gewicht.where(gewicht > 0)).where(C.notna()).rank(axis=1, pct=True) * 98 + 1).round()
    rs = C.div(spy, axis=0); jetzt = rs / rs.shift(20) - 1
    hai = (rs >= 0.99 * rs.rolling(252, min_periods=126).max()) & (C < 0.97 * C.rolling(252, min_periods=126).max())
    tempo = jetzt.rank(axis=1, pct=True) >= 0.90
    rak = None
    for nn in (22, 67, 126):
        m = (C / C.shift(nn) - 1).rank(axis=1, pct=True) >= 0.98; rak = m if rak is None else (rak | m)
    vorne = hai | tempo | rak | (rang >= 70)
    f_sek = {e: _feld(s.dropna(), spy).reindex(C.index, method="ffill") for e, s in etf.items()}
    ret = C.pct_change(fill_method=None)
    f_bra = {}
    for br, glieder in rv.groupby("branche").groups.items():
        g = [t for t in glieder if t in C.columns]
        if len(g) >= 3:
            idx = (1 + ret[g].mean(axis=1, skipna=True).fillna(0)).cumprod()
            f_bra[br] = _feld(idx, spy).reindex(C.index, method="ffill")
    m200 = spy.rolling(200).mean(); gel = (spy > m200) & (m200 > m200.shift(20))
    spitze = pd.DataFrame(False, index=C.index, columns=C.columns)
    for tk in C.columns:
        e, b = rv.at[tk, "etf"], rv.at[tk, "branche"]
        if e not in f_sek or b not in f_bra:
            continue
        fs, fb = f_sek[e], f_bra[b]
        ok = fs.notna() & fb.notna() & jetzt[tk].notna()
        vz = fs.isin(VORNE).astype(int) + fb.isin(VORNE).astype(int)
        kraft = ok & ((vorne[tk] & (vz >= 1)) | (~vorne[tk] & (jetzt[tk] > 0) & (vz == 2)))
        spitze[tk] = kraft & gel & (rang[tk] >= 70)
    spitze.to_pickle(f"{D}/spitze70.pkl")
    print("Spitzengruppe Ø je Tag", round(spitze.sum(axis=1).mean(), 1), flush=True)


def band(x, baender):
    if x is None or not x == x:
        return "–"
    for g, nm in reversed(baender):
        if x >= g:
            return nm
    return baender[0][1]


def teil(nr, von=2):
    sp = pd.read_pickle(f"{D}/spitze70.pkl")
    zeilen = []
    for tk in sorted(sp.columns)[nr::von]:
        try:
            df = lesen(tk)
            if df is None or len(df) < 400:
                continue
            idx = df.index; n = len(df)
            o, h, l, c, v = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "Volume"))
            a = atr(h, l, c); anc = anker_reihe(h, l, a, SCHWUNG); tf = tiefe_reihe(h, l, c, a, anc)
            vl = ek.verlauf(df[["Open", "High", "Low", "Close", "Volume"]])
            e_any = np.zeros(n, bool)
            for k_ in vl:
                e_any |= vl[k_]
            spz = sp[tk].reindex(idx).fillna(False).to_numpy(bool)
            v50 = pd.Series(v).rolling(50).mean().shift(1).to_numpy()
            flach = (tf >= 0) & (tf < FLACH)
            flach_vor = pd.Series(flach).rolling(W_FENSTER).max().shift(1).fillna(0).to_numpy(bool)
            hoch10 = pd.Series(h).rolling(W_HOCH).max().shift(1).to_numpy()
            corona = (idx >= "2020-02-15") & (idx <= "2020-05-31")
            for s in range(300, n - FEST - 2):
                if not spz[s] or corona[s] or not a[s] > 0:
                    continue
                arten = []
                p = s - K_MAX + int(np.argmax(h[s - K_MAX:s]))
                if K_MIN <= s - p <= K_MAX and c[s] > h[p] and v[s] > v50[s]:
                    mn = l[p + 1:s].min()
                    an = anc[p]
                    lauf = h[p] - l[an] if an >= 0 else np.nan
                    L = s - p; d3 = max(1, L // 3)
                    erst = (h[p] - l[p + 1:p + 1 + d3].min()) / h[p]
                    letzt = (h[s - d3:s].max() - l[s - d3:s].min()) / h[s - d3:s].max()
                    fuss3 = l[max(0, p - LAUF3):p + 1].min()          # Lauf nach Qullamaggie: tiefstes Tief der 3 Monate davor
                    lauf3 = h[p] - fuss3
                    arten.append(("K", band((h[p] - mn) / h[p] * 100, B_HOCH),
                                  band((h[p] - mn) / lauf * 100 if lauf and lauf > 0 else np.nan, B_LAUF),
                                  "zieht sich zusammen" if letzt < erst else "zieht sich nicht zusammen",
                                  band((h[p] - mn) / lauf3 * 100 if lauf3 > 0 else np.nan, B_LAUF),
                                  "Lauf ≥ 30 %" if fuss3 > 0 and h[p] / fuss3 - 1 >= 0.30 else "Lauf < 30 %"))
                if flach_vor[s] and c[s] > hoch10[s] and c[s - 1] <= hoch10[s - 1]:
                    arten.append(("W", "", "", "", "", ""))
                if e_any[s]:
                    arten.append(("E", "", "", "", "", ""))
                if e_any[s] and flach[s]:
                    arten.append(("T", "", "", "", "", ""))
                if s % 5 == 0:
                    arten.append(("Z", "", "", "", "", ""))
                if not arten:
                    continue
                st0 = c[s] - STOPP * a[s]
                rk, rf = r_kron(o, l, c, a, s, c[s], st0), r_fest(o, l, c, s, c[s], st0)
                for art, bh, bl, zs, b3, l3 in arten:
                    zeilen.append((tk, idx[s], art, bh, bl, zs, b3, l3, rk, rf))
        except Exception as ex:  # noqa: BLE001
            print(tk, repr(ex), file=sys.stderr)
    pd.to_pickle(pd.DataFrame(zeilen, columns=["tk", "tag", "art", "b_hoch", "b_lauf", "zieht", "b_lauf3", "lauf3", "rk", "rf"]),
                 f"{D}/ein70_teil{nr}.pkl")


def auswerten():
    d = pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f"{D}/ein70_teil*.pkl"))])
    d["ab"] = None
    for nm, a_, b_ in ABSCHNITTE:
        d.loc[(d.tag >= a_) & (d.tag <= b_ + "-12-31"), "ab"] = nm
    basis = d[d.art == "E"]
    bas_ab = basis.groupby("ab").rk.mean()

    def zeile(name, x):
        if not len(x):
            return f"{name:52s}     0"
        ab = x.groupby("ab").rk.agg(["mean", "size"])
        teile = " / ".join(f"{nm}: {ab.loc[nm, 'mean']:+.2f} ({int(ab.loc[nm, 'size'])})" if nm in ab.index else f"{nm}: –"
                           for nm, *_ in ABSCHNITTE)
        vorn = sum(1 for nm, *_ in ABSCHNITTE if nm in ab.index and ab.loc[nm, "mean"] > bas_ab.get(nm, np.inf))
        jung = x[x.ab == "24-26"].rk.mean()
        return (f"{name:52s} {len(x):6d}  Ø R Kron {x.rk.mean():+.2f}  fest 70 T {x.rf.mean():+.2f}  "
                f"Gewinn {100 * (x.rk > 0).mean():3.0f} %  24-26 {jung:+.2f}  vorn {vorn}/4   {teile}")
    out = [__doc__.split("\n")[0], "", "Spitzengruppe, Grundtrend steigt · vorn = Abschnitte über E1–E7 der Spitzengruppe", ""]
    out.append(zeile("E1–E7 (Vergleich)", basis))
    out.append(zeile("beliebiger Tag (jeder 5.)", d[d.art == "Z"]))
    out.append(zeile("E1–E7 mit 🪶 (Verstärker, einstieg66)", d[d.art == "T"]))
    out.append(zeile("W · Wiederanlauf nach 🪶", d[d.art == "W"]))
    k = d[d.art == "K"]
    out += ["", zeile("K · Ausbruch aus kurzer Konsolidierung (alle)", k), "", "K nach Tiefe vom Hoch"]
    out += [zeile("  " + nm, k[k.b_hoch == nm]) for _, nm in B_HOCH]
    out += ["", "K nach Tiefe am Lauf"] + [zeile("  " + nm, k[k.b_lauf == nm]) for _, nm in B_LAUF] + [zeile("  ohne Lauf", k[k.b_lauf == "–"])]
    out += ["", "K nach Zusammenziehen"] + [zeile("  " + z, k[k.zieht == z]) for z in ("zieht sich zusammen", "zieht sich nicht zusammen")]
    out += ["", "K · Tiefe am Lauf × Zusammenziehen"]
    for _, nm in B_LAUF:
        for z in ("zieht sich zusammen", "zieht sich nicht zusammen"):
            out.append(zeile(f"  {nm} · {z}", k[(k.b_lauf == nm) & (k.zieht == z)]))
    out += ["", "K · Tiefe vom Hoch × Zusammenziehen"]
    for _, nm in B_HOCH:
        for z in ("zieht sich zusammen", "zieht sich nicht zusammen"):
            out.append(zeile(f"  {nm} · {z}", k[(k.b_hoch == nm) & (k.zieht == z)]))
    out += ["", "Lauf nach Qullamaggie (Hoch − tiefstes Tief der 63 Tage davor; 28.12.2026, Micky „a“) – Tiefe am Lauf"]
    out += [zeile("  " + nm, k[k.b_lauf3 == nm]) for _, nm in B_LAUF]
    out += ["", "Lauf nach Qullamaggie × Laufgröße (≥ 30 % in 3 Monaten wie bei Kullamägi)"]
    for _, nm in B_LAUF:
        for g in ("Lauf ≥ 30 %", "Lauf < 30 %"):
            out.append(zeile(f"  {nm} · {g}", k[(k.b_lauf3 == nm) & (k.lauf3 == g)]))
    out += ["", "Lauf nach Qullamaggie 15–50 % · Zusammenziehen"]
    for z in ("zieht sich zusammen", "zieht sich nicht zusammen"):
        out.append(zeile(f"  15–50 % · {z}", k[k.b_lauf3.isin(["15–33 %", "33–50 %"]) & (k.zieht == z)]))
    out.append(zeile("  15–50 % alle", k[k.b_lauf3.isin(["15–33 %", "33–50 %"])]))
    out.append(zeile("  15–50 % · Lauf ≥ 30 %", k[k.b_lauf3.isin(["15–33 %", "33–50 %"]) & (k.lauf3 == "Lauf ≥ 30 %")]))
    txt = "\n".join(out)
    open(f"{H}/einstieg75_ergebnis.txt", "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    a_ = sys.argv[1]
    prep() if a_ == "prep" else auswerten() if a_ == "auswerten" else teil(int(a_))
