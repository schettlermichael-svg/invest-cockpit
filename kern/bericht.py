"""Lagebericht über alle Ebenen – seit 04.12.2026 eine kurze Karte (Micky: „auf der Titelseite ist sehr viel Altes
drin und gemischt“). Je Ebene (Woche, Tag, 4 Stunden, Stunde) aus Livermores Notizbuch auf den Kerzen der Ebene:

  Kerze     die letzte abgeschlossene Kerze mit Datum; in der Woche dazu die laufende Woche bisher
  Lage      🟢 Aufwärts · 🟡 Pause · 🔴 Abwärts (Spalte des Notizbuchs)
  Kanten    Wendehoch und Unterkante (letzter Pivotal Point oben bzw. unten, solange er steht)
  Wendepunkt  nächste Decke über und nächster Boden unter dem Kurs (stehende Pivotal Points, livermore.gruppen)

Eine Hinweis, kein Signal – gemessen (einstieg27/28): 📈 Lage Tag Aufwärtstrend trägt (+0,92 gegen +0,75 R) und 🚩 Rückgewinn (+1,28 R) – Wendehoch, Kanten und Livermores Einstieg ohne Vorteil (Korrektur 05.12.2026: hier stand „ungemessen“). Entfallen am 04.12.2026: Treppe, alte Plattform, Abpraller, Drittel und Chop, Gegenzeichen,
Einigkeit im Urteil, Kante und Short-Kante unter „Beobachten“ (gemessen ohne Vorteil), tore.py.

Beobachten  🔔 die Alarme aus unserem System: die Linien, an denen ein gemessener Einstieg (E1–E9) entstehen kann,
            short nur der gestürzte Spitzenreiter.
"""
import livermore
import vcp_zone



def _zahl(x, n=2):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _pz(x, kurs):
    v = (x / kurs - 1) * 100
    return f"{'+' if v >= 0 else '−'}{abs(v):.1f} %".replace(".", ",")


def _farbe(o, c):
    return "grün" if c > o else "rot" if c < o else "doji"


KERZE_WORT = {"grün": "🟢 grün", "rot": "🔴 rot", "doji": "⚪ Doji"}


def kerze(name, df, tage=None, laufend=False):
    """Die letzte abgeschlossene Kerze der Ebene mit Datum → Text. Woche: aus den Tageskerzen; ist die Woche noch nicht
    zu Ende (letzter Kurstag Mo–Do), zählt die Vorwoche, die laufende Woche steht als „bisher“ dabei (Micky 04.12.2026:
    „die letzte Kerze auf Wochenebene war grün“ – er sah die laufende Woche). Tag: bei laufend=True der Vortag."""
    import tiefe
    if name == "Woche":
        d = tage if tage is not None else df
        d = d.iloc[:-1] if laufend and len(d) > 1 else d
        w = tiefe.woche(d)
        if not len(w):
            return ""
        offen = d.index[-1].weekday() < tiefe.FREITAG and len(w) > 1
        fertig = w.iloc[-2] if offen else w.iloc[-1]
        txt = f'Wochenkerze bis {w.index[-2 if offen else -1]:%d.%m.} {KERZE_WORT[_farbe(fertig["Open"], fertig["Close"])]}'
        if offen:
            txt += f' · laufende Woche bisher {KERZE_WORT[_farbe(w["Open"].iloc[-1], w["Close"].iloc[-1])]}'
        return txt
    d = df.iloc[:-1] if laufend and name == "Tag" and len(df) > 1 else df
    if not len(d):
        return ""
    wort = {"Tag": f'Tageskerze {d.index[-1]:%d.%m.}', "4 Stunden": "letzte 4-Stunden-Kerze",
            "Stunde": "letzte Stundenkerze"}.get(name, "letzte Kerze")
    return f'{wort} {KERZE_WORT[_farbe(float(d["Open"].iloc[-1]), float(d["Close"].iloc[-1]))]}'


def ebene(name, df, tage=None, laufend=False):
    """Eine Ebene in Zahlen → dict oder None (zu wenig Kerzen). df = Kerzen der Ebene, tage = Tageskerzen."""
    if df is None or not len(df):
        return None
    df = df.dropna(subset=["High", "Low", "Close"])
    nb = livermore.notizbuch(df)
    if not nb:
        return None
    fr = livermore.front(df, nb)
    kurs = fr["kurs"]
    gr = livermore.gruppen(df, nb, fr)
    decke = min((g for g in gr if g["preis"] > kurs), key=lambda g: g["preis"], default=None)
    boden = max((g for g in gr if g["preis"] < kurs), key=lambda g: g["preis"], default=None)
    return {"name": name, "df": df, "nb": nb, "lage": livermore.lage(nb["spalte"]), "spalte": nb["spalte"],
            "kerze": kerze(name, df, tage, laufend), "front": (fr["oben"] or {}).get("preis"),
            "unterkante": (fr["unten"] or {}).get("preis"), "kurs": kurs,
            "decke": decke["preis"] if decke else None, "boden": boden["preis"] if boden else None,
            "atr": float(vcp_zone.atr(df).iloc[-1] or 0)}


def saetze(b):
    """Die Ebene in zwei kurzen Sätzen: die Kanten, dann die nächster Wendepunkt über und unter dem Kurs."""
    if not b:
        return []
    kurs, aus = b["kurs"], []
    k = [f'{w} {_zahl(x)} ({_pz(x, kurs)})' for w, x in (("Wendehoch", b["front"]), ("Unterkante", b["unterkante"])) if x]
    aus.append((" · ".join(k) if k else "Keine Kante – weder Wendehoch noch Unterkante steht.") + ".")
    st_ = []
    for x, wort in ((b["decke"], "Nächste Decke"), (b["boden"], "nächster Boden")):
        kname = "Wendehoch" if x is not None and x == b["front"] else "Unterkante" if x is not None and x == b["unterkante"] else None
        if x is None:
            st_.append(f'{wort.replace("Nächste", "keine").replace("nächster", "kein")} – kein Wendepunkt '
                       f'{"darüber" if "Decke" in wort else "darunter"}')
        elif kname:
            st_.append(f'{wort} = {kname}')
        else:
            st_.append(f'{wort} {_zahl(x)} ({_pz(x, kurs)})')
    aus.append(" · ".join(st_) + ".")
    return aus


def kurzurteil(b):
    """Die Zeile rechts im Kopf der Ebene: Kerze mit Datum und Lage."""
    if not b:
        return ""
    return " · ".join(x for x in (b["kerze"], f'{b["lage"][0]} {b["lage"][1]}') if x)


def alle(r):
    """Alle Ebenen der Titelseite (zonenseite.rechnen) → {Name: ebene()}."""
    import zonen
    aus = {}
    for n in zonen.EBENEN:
        e_ = (r.get("ebenen") or {}).get(n)
        try:
            aus[n] = ebene(n, e_["df"] if e_ else None, r["df"], bool(r.get("laufend")))
        except Exception:  # noqa: BLE001 – eine Ebene ohne Kerzen bleibt leer, der Bericht steht trotzdem
            aus[n] = None
    return aus


def beobachten(r, tr=None):
    """🔔 Beobachten (04.12.2026): die Linien aus unserem System, an denen TradingView Alarm geben soll → {"long": [...],
    "short": [...]}. Long: ist heute ein Einstieg da, sein Plan; sonst die Linien, an denen E1/E5 (Rücksetzer-Zone;
    E1 über der 50er, E5 seit 05.12.2026 über der 200er), E6 (Flaggenhoch einer Flagge, die sich bildet), E4 (52-Wochen-Schlusshoch nach langer Pause), E8 (Hoch der
    Konsolidierung, seit 29.12.2026) und E9 (die 200er, solange der Kurs darunter liegt, seit 29.12.2026) entstehen. E2 Enge und E3 Erwachen haben keine Preislinie. Short: nur der gestürzte Spitzenreiter. Der Alarm heißt
    „hinschauen“ – gekauft wird am Schluss, wenn der Einstieg feuert."""
    import einstieg
    import zonen
    aus = {"long": [], "short": []}
    df = (r.get("ebenen") or {}).get("Tag", {}).get("df") if (r.get("ebenen") or {}).get("Tag") else r["df"]
    df = df.dropna(subset=["High", "Low", "Close"])
    if tr and tr.get("richtung", 1) > 0:
        aus["long"].append(f'Heute Einstieg {tr["name"]}: {zonen.plan_kurz(tr, _zahl)}.')
    ne = einstieg.naehe(df)
    if ne:
        kurs = ne["kurs"]
        if kurs > ne["rueck_oben"] and kurs > ne["m200"]:
            wer = "E1/E5" if kurs > ne["m50"] and einstieg.e1_wartet(ne) else "E5"   # E1 nur über der 50er und im offenen Fenster
            aus["long"].append(f'{wer} Rücksetzer-Zone {_zahl(ne["rueck_unten"])}–{_zahl(ne["rueck_oben"])} '
                               f'({_pz(ne["rueck_oben"], kurs)}) – 🔔 Kurs kreuzt {_zahl(ne["rueck_oben"])} abwärts.')
        w = einstieg._werte(df)
        fl = einstieg.flagge_letzte(w, einstieg.verlauf(df)["e6"]) if w else None
        if fl and fl["ausbruch_tag"] is None:
            aus["long"].append(f'E6 Flagge Tag {fl["tage"]} (zählt ab Tag {einstieg.FLAGGE_TAGE[0]}): Flaggenhoch '
                               f'{_zahl(fl["hoch"])} ({_pz(fl["hoch"], kurs)}) – 🔔 Kurs kreuzt {_zahl(fl["hoch"])} aufwärts.')
        sh = ne["seit_hoch"]
        if ne["hoch52"] == ne["hoch52"] and ne["hoch52"] > kurs and sh is not None:
            aus["long"].append(f'E4 52-Wochen-Schlusshoch {_zahl(ne["hoch52"])} ({_pz(ne["hoch52"], kurs)}), Pause {sh} T. '
                               + ("– lang genug" if sh >= einstieg.BASE_TAGE else f'(zählt ab {einstieg.BASE_TAGE} T.)')
                               + f' – 🔔 Kurs kreuzt {_zahl(ne["hoch52"])} aufwärts.')
        ko = einstieg.konsolidierung_an(w, w["n"] - 1) if w else None          # E8 (einstieg75, 29.12.2026)
        if ko and ko["tage"] <= einstieg.KONS_TAGE[1] and einstieg.KONS_TIEFE[0] <= ko["lauf_tief"] < einstieg.KONS_TIEFE[1] \
                and ko["hoch"] > kurs:
            aus["long"].append(f'E8 Konsolidierung Tag {ko["tage"]} (zählt ab Tag {einstieg.KONS_TAGE[0]}), '
                               f'{_zahl(ko["lauf_tief"], 0)} % des Laufs abgegeben: Hoch {_zahl(ko["hoch"])} ({_pz(ko["hoch"], kurs)}) '
                               f'– 🔔 Kurs kreuzt {_zahl(ko["hoch"])} aufwärts (Volumen über dem Schnitt).')
        if ne["m200"] == ne["m200"] and kurs <= ne["m200"]:                     # E9 (einstieg76, 29.12.2026)
            aus["long"].append(f'E9 200er {_zahl(ne["m200"])} ({_pz(ne["m200"], kurs)}) – 🔔 Kurs kreuzt {_zahl(ne["m200"])} '
                               f'aufwärts (zählt am Schluss, nur ab Rang {einstieg.schwelle("rang")}).')
    if not aus["long"]:
        aus["long"].append("Keine Preislinie für E1–E9 in Reichweite (E2 Enge und E3 Erwachen haben keine Linie).")
    if tr and tr.get("art") == "anfuehrer":
        aus["short"].append(f'Gestürzter Spitzenreiter: {zonen.plan_kurz(tr, _zahl)}.')
    else:
        aus["short"].append("Short nur als gestürzter Spitzenreiter – heute keiner.")
    return aus
