"""Der nachgezogene Stopp und die Reibung nach dem Kauf (Stufenfolge Schritt 5).

  nachgezogen(...)     Der Kronleuchter-Exit (Micky 03.12.2026, einstieg21.py): der Stopp liegt 8 ATR unter dem höchsten Schluss
                       seit dem Kauf und steigt nur, nie unter den Anfangsstopp (3 ATR); er steht im Markt (Tief berührt =
                       raus). Gemessen +0,81 R gegen +0,11 R für Livermore + 20er-Notbremse (Median 4 Tage gehalten),
                       in 4 von 4 Abschnitten vorn. Short (gestürzter Spitzenreiter): kein Kronleuchter-Exit – Stopp über dem
                       Erholungshoch, raus am Schluss von Tag 5 (zonen.SHORT_FRIST, gemessen 30.11.2026).
                       Vorher (25.11.–03.12.2026) Livermore: ¼ ATR unter jedem Pivotal Point, Regel 10b, 20er ab Tag 3 –
                       10b, 10e und der 20er stehen seitdem nur noch als Zeichen (zeichen_nach_dem_kauf).
  zeichen_nach_dem_kauf(...)  Livermores Regel 10b / 10e und Schluss jenseits des 20er seit dem Kauf – Zeichen, der Stopp führt.
  ende_zeichen(...)    Mauer, 🧲 Absorption (short) und Klimax – nur Zeichen; Klimax als Ausstieg kostet gemessen in allen
                       Paarungen Ertrag (einstieg21.py).
"""
import pandas as pd

from masse import ATR_N, LAGE_MITTE, VOL_MIN_TAGE  # noqa: E402
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)

GD20 = 20                   # Zeichen nach dem Kauf: Schluss jenseits des 20er (bis 03.12.2026 Notbremse)
KLIMAX_VOL, KLIMAX_SPANNE, KLIMAX_TAGE = 2.0, 1.5, 15   # Klimax: Volumen 2-fach, Spanne 1,5 ATR, letzte 15 Tage
KLIMAX_EXTREM_TAGE = 59     # Klimax: Tief bzw. Hoch der letzten 60 Tage (Tag selbst + 59)
MAUER_NAH = 3.0             # Mauer: Kurs höchstens 3 % vor dem Knoten (short: Stütze)
KRONLEUCHTER_ATR = 8.0      # Stopp 8 ATR unter dem höchsten Schluss seit dem Kauf (einstieg21.py: 3 ATR +0,30 · 5 +0,61 ·
                            # 6 +0,68 · 8 +0,81 · 10 +0,92, aber 2017–19 nur +0,05; Micky 03.12.2026: 8 ATR)


def nachgezogen(df, kauf_tag, einstieg, anfang, seite="long"):
    """Kronleuchter-Exit einer Position → {stopp, linie, regel, raus, raus_grund, tag_nr, hoechst}.
      stopp    höchster Schluss seit dem Kauf (Kauftag eingeschlossen) − 8 ATR (14 Tage, am Tag dieses Schlusses), steigt
               nur und liegt nie unter dem Anfangsstopp; gilt ab dem Tag danach.
      raus     ein Tief nach dem Kauf hat den Stopp berührt, der an jenem Tag galt (Stopp im Markt).
      short    der gestürzte Spitzenreiter: Stopp bleibt über dem Erholungshoch, raus am Schluss von Tag 5 (gemessen)."""
    import zonen
    import atr as atr_mod
    if df is None or not len(df):
        return None
    df = df.dropna(subset=["High", "Low", "Close"])
    lang = seite != "short"
    kauf_i = int(df.index.searchsorted(pd.Timestamp(kauf_tag))) if kauf_tag is not None else len(df) - 1
    kauf_i = min(kauf_i, len(df) - 1)
    tag_nr = len(df) - 1 - kauf_i
    aus = {"stopp": anfang, "linie": None, "regel": f"Anfangsstopp ({_s('stopp')} ATR unter dem Kauf)" if lang else
           "Anfangsstopp (über dem Erholungshoch)", "raus": False, "raus_grund": "", "tag_nr": tag_nr, "hoechst": None}
    if anfang is None:
        return aus
    c = df["Close"].to_numpy(float)
    h, l = df["High"].to_numpy(float), df["Low"].to_numpy(float)
    a = atr_mod.reihe(df, ATR_N).to_numpy(float)
    stopp, bester = float(anfang), None
    for i in range(kauf_i, len(df)):
        if i > kauf_i and ((l[i] <= stopp) if lang else (h[i] >= stopp)):     # der Stopp, der an diesem Tag galt
            aus.update(raus=True, raus_grund=f"Stopp {stopp:.2f} am {df.index[i]:%d.%m.} berührt ({aus['regel']})")
            break
        if not lang:                                   # gestürzter Spitzenreiter: kein Nachziehen, raus am Schluss von Tag 5
            if i - kauf_i >= zonen.SHORT_FRIST:
                aus.update(raus=True, raus_grund=f"Tag {zonen.SHORT_FRIST} nach dem Kauf: raus am Schluss "
                                                 f"({df.index[i]:%d.%m.}, gemessen bester Ausstieg)")
                break
            continue
        if a[i] == a[i] and (bester is None or c[i] > bester):
            bester = c[i]
            kand = bester - KRONLEUCHTER_ATR * a[i]
            if kand > stopp:
                stopp = float(kand)
                aus.update(linie="Kronleuchter-Exit",
                           regel=f"8 ATR unter dem höchsten Schluss seit dem Kauf {bester:.2f} ({df.index[i]:%d.%m.})")
    aus.update(stopp=stopp, hoechst=bester)
    return aus


def zeichen_nach_dem_kauf(df, kauf_tag, seite="long"):
    """Livermores Regel 10b / 10e (short 10d / 10f) seit dem Kauf und der letzte Schluss jenseits des 20er → [(text, tag)].
    Bis 03.12.2026 führten sie den Stopp; gemessen schnitten sie die Läufe ab (einstieg21.py) – jetzt nur Zeichen."""
    import livermore
    if df is None or len(df) < GD20 or kauf_tag is None:
        return []
    lang = seite != "short"
    kauf_i = int(df.index.searchsorted(pd.Timestamp(kauf_tag)))
    nb = livermore.notizbuch(df) or {"ereignisse": []}
    arten = ("auf_vorbei", "gefahr_auf") if lang else ("ab_vorbei", "gefahr_ab")
    aus = [(livermore.EREIGNIS[k_], t_) for t_, k_, _ in nb["ereignisse"] if k_ in arten and df.index.searchsorted(t_) > kauf_i]
    c = df["Close"].astype(float)
    g20 = c.rolling(GD20).mean()
    if len(df) - 1 > kauf_i and g20.iloc[-1] == g20.iloc[-1] and ((c.iloc[-1] < g20.iloc[-1]) if lang else (c.iloc[-1] > g20.iloc[-1])):
        aus.append((f"Schluss {'unter' if lang else 'über'} dem 20er {g20.iloc[-1]:.2f}", df.index[-1]))
    return aus


def ende_zeichen(df, seite="long", profil=None, zone=None):
    """Die Ende-Zeichen (Reibung): Mauer höchstens MAUER_NAH % über dem Kurs (short: Stütze darunter), 🧲 Absorption an
    der Unterkante nur für short (die Käufer schlucken das Angebot; die Spiegelung oben für long ist gemessen ohne
    Wirkung, 30.11.2026), Kauf-Klimax (Verkaufs-Klimax). → [(art, tag)]."""
    import vcp_zone
    import zeichen
    lang = seite != "short"
    aus = []
    z = zone or vcp_zone.zone(df)
    kw = zeichen.absorption(df, unten=z["unten"]) if z.get("zone") and not lang else None
    if kw:
        aus.append(("🧲 Absorption", kw["tag"]))
    kl = klimax_tag(df)
    if kl and kl["art"] == ("Kauf-Klimax" if lang else "Verkaufs-Klimax"):
        aus.append((kl["art"], kl["tag"]))
    if profil is None:
        try:
            import volumenprofil
            profil = volumenprofil.verankert(df)
        except Exception:  # noqa: BLE001
            profil = None
    knoten = (profil or {}).get("mauer" if lang else "stuetze")
    if knoten:
        c = df["Close"].to_numpy(float)
        grenze = knoten[0] if lang else knoten[1]
        nah = (c >= grenze * (1 - MAUER_NAH / 100)) if lang else (c <= grenze * (1 + MAUER_NAH / 100))
        if nah[-1]:                            # seit wann der Kurs vor der Mauer steht
            i = len(nah) - 1
            while i > 0 and nah[i - 1]:
                i -= 1
            aus.append(("Mauer" if lang else "Stütze", df.index[i]))
    return aus


def klimax_tag(df):
    """Verkaufs-Klimax am Boden bzw. Kauf-Klimax am Hoch in den letzten 15 Tagen → {tag, art, volumen, spanne_atr}."""
    if len(df) < 70:
        return None
    h, l, c, v = (df[x].to_numpy(float) for x in ("High", "Low", "Close", "Volume"))
    v50 = pd.Series(v).rolling(50, min_periods=VOL_MIN_TAGE).mean().shift().to_numpy()
    import atr as atr_
    a = atr_.reihe(df, ATR_N).to_numpy(float)
    for i in range(len(df) - 1, len(df) - 1 - KLIMAX_TAGE, -1):
        sp = h[i] - l[i]
        if not (v50[i] > 0 and a[i] > 0 and sp > 0) or v[i] < KLIMAX_VOL * v50[i] or sp < KLIMAX_SPANNE * a[i]:
            continue
        lage = (c[i] - l[i]) / sp
        if l[i] <= l[i - KLIMAX_EXTREM_TAGE:i + 1].min() and lage >= LAGE_MITTE:
            return {"tag": df.index[i], "art": "Verkaufs-Klimax", "volumen": v[i] / v50[i], "spanne_atr": sp / a[i]}
        if h[i] >= h[i - KLIMAX_EXTREM_TAGE:i + 1].max() and lage <= LAGE_MITTE:
            return {"tag": df.index[i], "art": "Kauf-Klimax", "volumen": v[i] / v50[i], "spanne_atr": sp / a[i]}
    return None
