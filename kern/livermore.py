"""Livermores Notizbuch (Market Key) je Titel – Micky 25.11.2026: „Der Zirkel deutet, Livermore liefert das System.“

Quelle: Jesse L. Livermore, How to Trade in Stocks (1940), Kapitel VIII „The Livermore Market Key“ und IX
„Explanatory Rules“ (Regeln 1–10). Jeder Tag wird in eine von sechs Spalten eingetragen:

  SE Sekundäre Erholung · NE Natürliche Erholung · AT Aufwärtstrend (schwarze Tinte)
  AB Abwärtstrend (rote Tinte) · NR Natürliche Reaktion · SR Sekundäre Reaktion   (die vier übrigen in Bleistift)

Schwellen (Micky 25.11.2026): Livermores ~6 Punkte für einen Schwung = SCHWUNG × ATR (dieselben 2 ATR wie die
Wendepunkte im Chart, vcp_zone.GROB), seine ~3 Punkte zur Bestätigung = BESTAETIGUNG × ATR. Hochs zählen mit dem
Tageshoch, Tiefs mit dem Tagestief – so sind seine Pivotal Points dieselben Punkte wie die grauen Wendepunkte.

Regeln (verkürzt, Nummern wie im Buch):
  4   Pivot-Linien beim Spaltenwechsel nach einem Schwung: rot unter dem letzten Kurs im AT (→ NR) und unter dem letzten
      Kurs der NR (→ NE/AT); schwarz unter dem letzten Kurs im AB (→ NE) und unter dem letzten Kurs der NE (→ NR/AB).
  5   Aus NE ≥ Bestätigung über dem letzten schwarz unterstrichenen NE-Kurs → AT; aus NR ≥ Bestätigung unter dem letzten
      rot unterstrichenen NR-Kurs → AB.
  6   Wechsel nach einem Schwung; NE über dem letzten AT-Kurs → AT, NR unter dem letzten AB-Kurs → AB; eine Erholung
      aus der NR, die die letzte NE nicht übertrifft → SE (bis sie es tut), gespiegelt SR.
  7/8 Der letzte Trendkurs wird Pivotal Point beim Wechsel in NE/NR, ebenso das Extrem der NE/NR beim Wechsel zurück.
  10  b) nach einem Aufwärtstrend fällt die NR um die Bestätigung unter den letzten rot unterstrichenen NR-Kurs (das
      vorige Reaktionstief dieses Laufs – ein Punkt, den der Abwärtstrend schon unterschritten hat, ist verbraucht und
      zählt nicht mehr; gespiegelt oben): Aufwärtstrend vorbei · d) gespiegelt: Abwärtstrend vorbei · a) dasselbe in Trendrichtung:
      Pivotal Point bestätigt · e) NE endet kurz (≤ Bestätigung) unter dem AT-Pivotal-Point und
      fällt dann um die Bestätigung: Gefahrensignal, der Aufwärtstrend ist zu Ende · f) gespiegelt.
"""
import numpy as np
import pandas as pd

from masse import NOTIZBUCH_MIN, SCHWUNG  # noqa: E402  Livermores ~6 Punkte = 2 × ATR – dieselbe Zahl wie die Wendepunkte (vcp_zone.GROB)
BESTAETIGUNG = 1.0        # Livermores ~3 Punkte = 1 × ATR
STELLUNG_JAHRE = 2        # Wendepunkte: stehende Pivotal Points der letzten 2 Jahre (so weit reichen die Massive-Tage der
                          # Liste – Titelseite, Chart, Liste und Zeichen sehen dieselben Wendepunkte)
STELLUNG_ATR = 0.5        # Pivotal Points innerhalb ½ ATR sind ein Wendepunkt (Gewicht = wie viele dort stehen)
ABPRALL_ATR = 0.25        # Abpraller: ein Docht kommt bis ¼ ATR an den Wendepunkt, der Schluss bleibt auf seiner Seite
SPALTEN = {"SE": "Sekundäre Erholung", "NE": "Natürliche Erholung", "AT": "Aufwärtstrend",
           "AB": "Abwärtstrend", "NR": "Natürliche Reaktion", "SR": "Sekundäre Reaktion"}
REIHE = ("SE", "NE", "AT", "AB", "NR", "SR")                  # Reihenfolge der Spalten im Buch
ZEICHEN = {"AT": "📈", "AB": "📉", "NE": "↗", "NR": "↘", "SE": "⤴", "SR": "⤵"}
EREIGNIS = {"auf_vorbei": "Aufwärtstrend vorbei (Regel 10b)", "ab_vorbei": "Abwärtstrend vorbei (Regel 10d)",
            "gefahr_auf": "Gefahrensignal: die Erholung stockte unter dem Pivotal Point (Regel 10e)",
            "gefahr_ab": "Gefahrensignal: die Reaktion stockte über dem Pivotal Point (Regel 10f)",
            "bestaetigt_auf": "Pivotal Point nach oben bestätigt (Regel 10a)",
            "bestaetigt_ab": "Pivotal Point nach unten bestätigt (Regel 10a)"}


_SPEICHER = {}             # Technik: dasselbe Notizbuch wird je Seite mehrfach gebraucht (Zone, Chart, Zeichen, Tabelle)
SPEICHER_MAX = 400         # Technik: höchstens so viele Notizbücher im Speicher


def notizbuch(df, atr=None):
    """Livermores Notizbuch über die Tageskerzen → {spalte, trend, eintraege: [(Tag, Spalte, Preis)], pivotal:
    [{tag, preis, farbe, aus, art, i, gesetzt_i}], ereignisse: [(Tag, Schlüssel, Preis)], letzte: {Spalte: Preis},
    je_tag: [(Spalte, Trend)] je Zeile} oder None. Das Notizbuch schaut nie voraus: die Einträge bis Zeile t sind
    dieselben wie im Notizbuch über df.iloc[:t + 1] (gesetzt_i = Zeile, an der ein Pivotal Point eingetragen wurde)."""
    import vcp_zone
    if df is None or len(df) < NOTIZBUCH_MIN:
        return None
    if atr is None:
        schl = (len(df), df.index[0], df.index[-1], float(df["High"].iloc[-1]), float(df["Low"].iloc[-1]),
                float(df["High"].sum()))
        if schl not in _SPEICHER:
            if len(_SPEICHER) > SPEICHER_MAX:
                _SPEICHER.clear()
            _SPEICHER[schl] = _notizbuch(df, None)
        return _SPEICHER[schl]
    return _notizbuch(df, atr)


def _notizbuch(df, atr):
    import vcp_zone
    h, lo = df["High"].to_numpy(float), df["Low"].to_numpy(float)
    a = (atr if atr is not None else vcp_zone.atr(df)).to_numpy(float)
    idx = df.index
    eintraege, pivotal, ereignisse = [], [], []
    letzte = {}                     # letzter (extremer) Kurs je Spalte, wenn sie verlassen wurde
    pp = {}                         # letzter Pivotal Point je Herkunft: AT, NR (rot) · AB, NE (schwarz)
    spalte, ext, ext_i = None, None, None
    trend = None                    # die letzte Trendspalte (AT oder AB) – entscheidet zwischen 10a und 10b/d
    gefahr_gemeldet = set()

    def eintragen(i, sp, preis):
        eintraege.append((idx[i], sp, float(preis)))

    def linie(i_ext, aus, i_jetzt):
        farbe = "rot" if aus in ("AT", "NR") else "schwarz"
        pp[aus] = float(ext)
        pivotal.append({"tag": idx[i_ext], "preis": float(ext), "farbe": farbe, "aus": aus, "i": i_ext,
                        "gesetzt_i": i_jetzt, "art": "hoch" if aus in ("AT", "NE") else "tief"})

    def ereignis(i, k, preis):
        ereignisse.append((idx[i], k, float(preis)))

    start = vcp_zone.ATR_TAGE
    je_tag = [(None, None)] * len(df)            # (Spalte, Trend) am Ende jedes Tages – für die Spanne an früheren Tagen
    for i in range(start, len(df)):
        c = BESTAETIGUNG * a[i]
        s = SCHWUNG * (a[ext_i] if ext_i is not None else a[i])       # wie die Wendepunkte: ATR am Extrem
        if not s == s:                                              # ATR noch nicht gerechnet
            continue
        if spalte is None:                                          # Start: der erste Schwung entscheidet
            hi_i = start + int(np.argmax(h[start:i + 1]))
            lo_i = start + int(np.argmin(lo[start:i + 1]))
            if h[i] - lo[lo_i] >= SCHWUNG * a[lo_i] and lo_i < i:
                spalte = trend = "AT"
                ext, ext_i = h[i], i
                eintragen(i, "AT", h[i])
            elif h[hi_i] - lo[i] >= SCHWUNG * a[hi_i] and hi_i < i:
                spalte = trend = "AB"
                ext, ext_i = lo[i], i
                eintragen(i, "AB", lo[i])
            je_tag[i] = (spalte, trend)
            continue

        if spalte == "AT":
            if h[i] > ext:
                ext, ext_i = h[i], i
                eintragen(i, "AT", h[i])
            elif ext - lo[i] >= s:                                  # Regel 6a, 4a: rote Linie unter dem letzten AT-Kurs
                letzte["AT"] = ext
                linie(ext_i, "AT", i)
                spalte, ext, ext_i = "NR", lo[i], i
                eintragen(i, "NR", lo[i])
        elif spalte == "AB":
            if lo[i] < ext:
                ext, ext_i = lo[i], i
                eintragen(i, "AB", lo[i])
            elif h[i] - ext >= s:                                   # Regel 6c, 4c: schwarze Linie unter dem letzten AB-Kurs
                letzte["AB"] = ext
                linie(ext_i, "AB", i)
                spalte, ext, ext_i = "NE", h[i], i
                eintragen(i, "NE", h[i])
        elif spalte in ("NR", "SR"):
            if lo[i] < ext:
                ext, ext_i = lo[i], i
                if spalte == "SR" and "NR" in letzte and lo[i] < letzte["NR"]:
                    spalte = "NR"                                   # Regel 6h: unter der letzten NR → zurück in NR
                if spalte == "NR":
                    if ("AB" in letzte and lo[i] < letzte["AB"]) or ("NR" in pp and lo[i] <= pp["NR"] - c):
                        ereignis(i, "auf_vorbei" if trend == "AT" else "bestaetigt_ab", lo[i])   # Regel 10b / 10a
                        spalte = trend = "AB"                       # Regel 5b, 6e: rote Tinte im Abwärtstrend
                eintragen(i, spalte, lo[i])
            elif h[i] - ext >= s:                                   # Erholung um einen Schwung
                if spalte == "NR":
                    letzte["NR"] = ext
                    linie(ext_i, "NR", i)                              # Regel 4b: rote Linie unter dem letzten NR-Kurs
                else:
                    letzte["SR"] = ext
                neu = "SE" if ("NE" in letzte and h[i] <= letzte["NE"]) else "NE"   # Regel 6g
                if neu == "NE" and "AT" in letzte and h[i] > letzte["AT"]:
                    neu = trend = "AT"                              # Regel 6d: über dem letzten AT-Kurs
                spalte, ext, ext_i = neu, h[i], i
                eintragen(i, neu, h[i])
        elif spalte in ("NE", "SE"):
            if h[i] > ext:
                ext, ext_i = h[i], i
                if spalte == "SE" and "NE" in letzte and h[i] > letzte["NE"]:
                    spalte = "NE"                                   # Regel 6g: über der letzten NE → zurück in NE
                if spalte == "NE":
                    if ("AT" in letzte and h[i] > letzte["AT"]) or ("NE" in pp and h[i] >= pp["NE"] + c):
                        ereignis(i, "ab_vorbei" if trend == "AB" else "bestaetigt_auf", h[i])   # Regel 10d / 10a
                        spalte = trend = "AT"                       # Regel 5a, 6f: schwarze Tinte im Aufwärtstrend
                eintragen(i, spalte, h[i])
            else:
                if (spalte == "NE" and "AT" in pp and ext < pp["AT"] and pp["AT"] - ext <= c
                        and ext - lo[i] >= c and ("10e", ext_i) not in gefahr_gemeldet):
                    ereignis(i, "gefahr_auf", lo[i])                # Regel 10e: stockt kurz unter dem Pivotal Point
                    gefahr_gemeldet.add(("10e", ext_i))
                if ext - lo[i] >= s:                                # Reaktion um einen Schwung
                    if spalte == "NE":
                        letzte["NE"] = ext
                        linie(ext_i, "NE", i)                          # Regel 4d: schwarze Linie unter dem letzten NE-Kurs
                    else:
                        letzte["SE"] = ext
                    neu = "SR" if ("NR" in letzte and lo[i] >= letzte["NR"]) else "NR"   # Regel 6h
                    if neu == "NR" and "AB" in letzte and lo[i] < letzte["AB"]:
                        neu = trend = "AB"                          # Regel 6b
                    spalte, ext, ext_i = neu, lo[i], i
                    eintragen(i, neu, lo[i])
        if spalte == "NR" and "AB" in pp and ext > pp["AB"] and ext - pp["AB"] <= c \
                and h[i] - ext >= c and ("10f", ext_i) not in gefahr_gemeldet:
            ereignis(i, "gefahr_ab", h[i])                          # Regel 10f: stockt kurz über dem Pivotal Point
            gefahr_gemeldet.add(("10f", ext_i))
        if spalte == "AT":                                          # verbraucht (Micky 25.11.2026, TTWO): hat der
            for k_ in ("NE", "AT"):                                 # Aufwärtstrend einen Pivotal Point oben überschritten,
                if k_ in pp and ext > pp[k_]:                       # gilt er nicht mehr – Regel 10 misst am Punkt dieses
                    del pp[k_]                                      # Laufs; gespiegelt im Abwärtstrend unten
        elif spalte == "AB":
            for k_ in ("NR", "AB"):
                if k_ in pp and ext < pp[k_]:
                    del pp[k_]
        je_tag[i] = (spalte, trend)
    if spalte is None:
        return None
    return {"spalte": spalte, "trend": trend, "eintraege": eintraege, "pivotal": pivotal, "ereignisse": ereignisse,
            "letzte": {k: float(v) for k, v in letzte.items()}, "extrem": float(ext), "je_tag": je_tag}


def spanne(nb, n=None):
    """Livermores Spanne am Ende der Zeile n − 1 (Micky 25.11.2026: streng nach Livermore) → {oben, unten, trend,
    spalte} oder None: oben = der letzte Pivotal Point oben (aus Aufwärtstrend oder natürlicher Erholung), unten = der
    letzte Pivotal Point unten (aus Abwärtstrend oder natürlicher Reaktion) – die beiden Linien, die Livermore im
    Notizbuch beobachtet. Das Wendehoch ist der Pivotal Point oben (Regel 5a, 6d). Ohne Pivotal Point oben: None."""
    if not nb:
        return None
    n = len(nb["je_tag"]) if n is None else n
    if n < 1 or n > len(nb["je_tag"]):
        return None
    spalte, trend = nb["je_tag"][n - 1]
    if trend not in ("AT", "AB"):
        return None
    pps = [p_ for p_ in nb["pivotal"] if p_["gesetzt_i"] <= n - 1]
    oben = next((p_ for p_ in reversed(pps) if p_["art"] == "hoch"), None)
    unten = next((p_ for p_ in reversed(pps) if p_["art"] == "tief"), None)
    if oben is None:
        return None
    return {"oben": oben, "unten": unten, "trend": trend, "spalte": spalte}


def offene(df, nb=None):
    """Livermores Pivotal Points, die noch stehen (Micky 25.11.2026): durchbrochen ist ein Punkt erst, wenn ein
    Schluss BESTAETIGUNG × ATR (Livermores ~3 Punkte, Regel 10) jenseits liegt – oben darüber, unten darunter; ein
    Schluss knapp jenseits oder ein Ausflug im Tagesverlauf zählt nicht. Nur die letzten STELLUNG_JAHRE Jahre.
    → [Pivotal Point] in der Reihenfolge des Notizbuchs – die eine Quelle aller Wendepunkte der App (Micky 26.11.2026:
    ein Breite, eine Sprache, eine Rechnung)."""
    import vcp_zone
    nb = nb or notizbuch(df)
    if not nb:
        return []
    c = df["Close"].to_numpy(float)
    a = vcp_zone.atr(df).to_numpy(float)
    ab = df.index[-1] - pd.DateOffset(years=STELLUNG_JAHRE)
    return [p_ for p_ in nb["pivotal"] if pd.Timestamp(p_["tag"]) >= ab and steht(c, a, p_)]


def steht(c, a, p_):
    """Regel 1 der Systemseite (2b): ein Pivotal Point steht, bis ein Schluss BESTAETIGUNG × ATR jenseits liegt (oben
    darüber, unten darunter). c, a = Schlüsse und ATR als Arrays über dieselben Kerzen wie das Notizbuch. Die eine
    Rechnung für Wendehoch, Unterkante und Wendepunkte (offene, vcp_zone.zone)."""
    c_, a_ = c[p_["i"] + 1:], a[p_["i"] + 1:]
    weg = c_ > p_["preis"] + BESTAETIGUNG * a_ if p_["art"] == "hoch" else c_ < p_["preis"] - BESTAETIGUNG * a_
    return not weg.any()


def rueckeroberung(df, nb=None):
    """🚩 Rückgewinn (Micky 04.12.2026, einstieg27/28.py): das Wendehoch (letzter Pivotal Point oben) ist gefallen –
    ein Schluss 1 ATR darüber –, aber ein älterer Wendepunkt der letzten STELLUNG_JAHRE Jahre steht noch über dem Kurs:
    der Titel holt sich Niveau zurück, das er schon einmal gehalten hat. Gemessen an E1–E7 der Spitzengruppe (Kronleuchter-
    Exit): mit +1,28 R gegen +0,69 R ohne, 4 von 4 Abschnitten; trägt in E2 (+2,12 gegen +0,85), E6 (+1,34 gegen +0,74)
    und E5 (+1,14 gegen +0,63), nicht in E1, E3, E4. → bool."""
    nb = nb or notizbuch(df)
    if not nb:
        return False
    kurs = float(df["Close"].iloc[-1])
    stehend = offene(df, nb)
    if not any(p_["preis"] > kurs for p_ in stehend):
        return False
    hochs = [p_ for p_ in nb["pivotal"] if p_["art"] == "hoch"]
    return bool(hochs) and not any(p_ is hochs[-1] for p_ in stehend)


def front(df, nb=None):
    """Die Kantenkarte (Micky 26.11.2026): Livermores stehende Pivotal Points nach Rang → {offen: [alle stehenden],
    stark: {(i, art)}, oben, unten (das Wendehoch = Spanne, sofern sie steht), ziel (nächster stehender Wendepunkt über dem
    Kurs außer dem Wendehoch), boden (nächste darunter), kurs} oder None ohne Notizbuch."""
    nb = nb or notizbuch(df)
    if not nb:
        return None
    offen = offene(df, nb)
    sp = spanne(nb) or {}
    kurs = float(df["Close"].iloc[-1])
    schl = lambda p_: (p_["i"], p_["art"])                                      # noqa: E731
    k_offen = {schl(p_) for p_ in offen}
    oben = sp.get("oben") if sp.get("oben") and schl(sp["oben"]) in k_offen else None
    unten = sp.get("unten") if sp.get("unten") and schl(sp["unten"]) in k_offen else None
    f_ = {schl(p_) for p_ in (oben, unten) if p_}
    rest = [p_ for p_ in offen if schl(p_) not in f_]
    ziel = min((p_ for p_ in rest if p_["preis"] > kurs), key=lambda p_: p_["preis"], default=None)
    boden = max((p_ for p_ in rest if p_["preis"] < kurs), key=lambda p_: p_["preis"], default=None)
    return {"offen": offen, "stark": f_ | {schl(p_) for p_ in (ziel, boden) if p_}, "oben": oben, "unten": unten,
            "ziel": ziel, "boden": boden, "kurs": kurs}


def stellungen(df, nb=None, je_seite=None):
    """Die Wendepunkte über und unter dem Kurs – dieselbe Liste wie gruppen() (eine Rechnung für Bericht, Leiter und
    Chart, Micky 27.11.2026): über dem Kurs heißt sie Decke, darunter Boden. → {"oben": [...], "unten": [...]} nach
    Abstand zum Kurs, je {preis, grund, abstand, gewicht}; je_seite = höchstens so viele je Richtung."""
    nb = nb or notizbuch(df)
    if not nb:
        return {"oben": [], "unten": []}
    kurs = float(df["Close"].iloc[-1])
    aus = {}
    for seite, sg in (("oben", 1), ("unten", -1)):
        liste = sorted((g for g in gruppen(df, nb) if g["seite"] == sg), key=lambda g: abs(g["preis"] - kurs))
        aus[seite] = [{"preis": g["preis"], "gewicht": g["gewicht"], "abstand": round((g["preis"] / kurs - 1) * 100, 1),
                       "grund": [f'{"Decke" if sg > 0 else "Boden"} ═ {p_["tag"]:%d.%m.%y}' for p_ in g["punkte"]]}
                      for g in liste][:je_seite or None]
    return aus


def abpraller(df, preis, ab_i, seite):
    """Wie oft ein Docht an des Wendepunkts abprallte (Sharp: viele Dochte machen ein Niveau stärker): Kerzen nach ab_i,
    deren Hoch (Decke, seite "oben") bis ABPRALL_ATR × ATR an den Preis kam und deren Schluss darunter blieb –
    gespiegelt am Boden."""
    import vcp_zone
    d = df.iloc[ab_i + 1:]
    if not len(d):
        return 0
    a = vcp_zone.atr(df).iloc[ab_i + 1:].to_numpy(float)
    if seite == "oben":
        return int(((d["High"].to_numpy(float) >= preis - ABPRALL_ATR * a) & (d["Close"].to_numpy(float) < preis)).sum())
    return int(((d["Low"].to_numpy(float) <= preis + ABPRALL_ATR * a) & (d["Close"].to_numpy(float) > preis)).sum())


def gruppen(df, nb=None, fr=None):
    """Alle Wendepunkte → [{preis, gewicht, i, abpraller, seite, punkte}] nach Preis – die eine Liste für Gewicht, Weg
    voraus, Chop, Bericht, Leiter und die Etiketten des Charts (Micky 27.11.2026: eine Rechnung, eine Zahl):
      · stehende Pivotal Points innerhalb ½ ATR (STELLUNG_ATR) sind ein Wendepunkt – gemessen vom Punkt, der dem Kurs
        am nächsten liegt, und nie über den Kurs hinweg (über dem Kurs Decken, darunter Böden);
      · ihr Preis ist der Punkt, den der Kurs zuerst trifft – liegt das Wendehoch bzw. Unterkante in ihr, deren Preis
        (die Linie des Auslösers);
      · Abpraller an diesem Preis seit dem ältesten ihrer Punkte."""
    import vcp_zone
    nb = nb or notizbuch(df)
    if not nb:
        return []
    a = float(vcp_zone.atr(df).iloc[-1] or 0)
    kurs = float(df["Close"].iloc[-1])
    fr = fr or front(df, nb) or {}
    kanten = [k["preis"] for k in (fr.get("oben"), fr.get("unten")) if k]
    offen = offene(df, nb)
    aus = []
    for sg in (1, -1):
        for p_ in sorted((p_ for p_ in offen if sg * (p_["preis"] - kurs) > 0), key=lambda x: abs(x["preis"] - kurs)):
            nah = next((g for g in aus if g["seite"] == sg and abs(g["punkte"][0]["preis"] - p_["preis"]) <= a * STELLUNG_ATR), None)
            if nah:
                nah["gewicht"] += 1
                nah["i"] = min(nah["i"], p_["i"])
                nah["punkte"].append(p_)
                continue
            aus.append({"preis": float(p_["preis"]), "gewicht": 1, "i": p_["i"], "seite": sg, "punkte": [p_]})
    for g in aus:
        k = next((k for k in kanten if any(q["preis"] == k for q in g["punkte"])), None)
        if k is not None:
            g["preis"] = float(k)
        g["abpraller"] = abpraller(df, g["preis"], g["i"], "oben" if g["seite"] > 0 else "unten")
    return sorted(aus, key=lambda g: g["preis"])


LAGE = {"AT": ("🟢", "Aufwärts"), "AB": ("🔴", "Abwärts")}   # eine Sprache für Titel und Markt (Micky 26.11.2026);
PAUSE_LAGE = ("🟡", "Pause")                         # die vier Bleistift-Spalten sind die Pause


def lage(spalte):
    """(Ampel, Wort) zur Spalte: Aufwärtstrend = 🟢 Aufwärts, Abwärtstrend = 🔴 Abwärts, sonst 🟡 Pause."""
    return LAGE.get(spalte, PAUSE_LAGE)


def spalte_text(nb):
    """„🟢 Aufwärts · 📈 Aufwärtstrend“ usw. – die Lage in unserer Sprache und die Spalte, in der Livermore heute
    schreiben würde."""
    if not nb:
        return ""
    a_, w_ = lage(nb["spalte"])
    return f'{a_} {w_} · {ZEICHEN[nb["spalte"]]} {SPALTEN[nb["spalte"]]}'


KEY_JAHRE = 2              # Key Price: beide Titel über die letzten 2 Jahre auf 100 gesetzt und zusammengezählt


def schwester(tk):
    """Livermores Schwesteraktie (Micky 25.11.2026): der stärkste andere Titel derselben Branche nach RS-Rang aus dem
    letzten Rückenwind-Lauf → (Ticker, Branche) oder (None, None)."""
    import rueckenwind
    erg = rueckenwind.laden() or {}
    titel = erg.get("titel") or {}
    br = (titel.get(tk) or {}).get("branche")
    if not br:
        return None, None
    andere = [(x.get("rang") or 0, t) for t, x in titel.items() if t != tk and x.get("branche") == br]
    return (max(andere)[1], br) if andere else (None, br)


def key_price(tk, df):
    """Livermores Key Price: der Titel und seine Schwesteraktie zusammen (Kapitel VIII: ein Trendwechsel gilt erst,
    wenn der Key Price ihn bestätigt). Weil Livermore zwei ähnlich teure Aktien nahm, setzt die App beide über die
    letzten KEY_JAHRE Jahre auf 100 und zählt sie zusammen (unsere Anpassung); das Notizbuch läuft darüber mit denselben
    Schwellen (die ATR der Summe verdoppelt sich von selbst – Livermores 12 statt 6 Punkte).
    → {schwester, branche, nb} oder None."""
    import daten
    import pandas as pd
    sw, br = schwester(tk)
    if not sw or df is None:
        return None
    df2 = daten.kurse_gespeichert(sw)
    if df2 is None or len(df2) < 60:
        return None
    ab = df.index[-1] - pd.DateOffset(years=KEY_JAHRE)
    a_, b_ = df[df.index >= ab], df2[df2.index >= ab]
    gemein = a_.index.intersection(b_.index)
    if len(gemein) < 60:
        return None
    a_, b_ = a_.loc[gemein], b_.loc[gemein]
    fa, fb = 100 / float(a_["Close"].iloc[0]), 100 / float(b_["Close"].iloc[0])
    summe = a_[["Open", "High", "Low", "Close"]] * fa + b_[["Open", "High", "Low", "Close"]] * fb
    summe["Volume"] = a_["Volume"] + b_["Volume"]
    return {"schwester": sw, "branche": br, "nb": notizbuch(summe)}
