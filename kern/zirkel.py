"""Der Zirkel je Titel (Micky 22.11.2026, löst den Kartentisch ab): ein Nachtlauf-Schritt rechnet für jeden Titel des
Reviers und der Watchlist aus den gespeicherten Tageskursen

  · den Kreislauf (Phase 1–4, Zeichen der Stärke und Schwäche, Keime – zeichen.fuer_titel),
  · das Setup: Livermores Trade der Tagesebene (zonen.basis, lage, trade), benannt nach der Art seines Pivotal Points, vom Zirkel
    mit ✓/✗ bestätigt (setup) – Aufbruch, Fortsetzung, Rücktest, Fortsetzung abwärts, dazu der gefallene Anführer
    (short, zonen.anfuehrer_short),
  · ob der Titel heute am 52-Wochen-Hoch oder -Tief steht (Zeichen unter der Markt-Ampel: Hochs gegen Tiefs),
  · die Markt-Ampel: Livermores Notizbuch auf S&P 500 und Nasdaq, der Zirkel der Indizes bestätigt (Micky 25.11.2026),
    dazu die Führer (Garde und Angriff) im Aufwärts- bzw. Abwärtstrend des Notizbuchs.

Abgelegt mit dem Kreislauf in daten/kreislauf/<stand>.json (zeichen.ablegen): {"titel": Kreisläufe, "feld": je Titel
Phase und Trade, "barometer": Hochs, Tiefs, Titel, Zirkel der Indizes}. Die Morgenmeldung (heisse) liest Feld und Rückenwind.
"""
import functools
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from masse import JAHR_TAGE

KURSE_MIN = 60                  # Technik: darunter weder Base noch Kreislauf
TRADE_FELDER = ("art", "name", "zeichen", "richtung", "einstieg", "stopp", "pivot", "risiko", "ampel", "wartet", "zirkel",
                "zirkel_grund", "aufstocken", "aufgestockt", "stopp_weit", "risiko_weit", "ampel_weit", "pos2", "frist",
                "frist_tag")
MELDUNG_JE_SEITE = 5           # Morgenmeldung: die ersten 5 Long und 5 Short


def _gewinne(tk):
    """Gewinnreihe aus dem Zwischenspeicher der Fundamentaldaten, ohne Abruf (für Zahlentage im Kreislauf)."""
    import quellen
    pfad = os.path.join(quellen.SPEICHER, f"{tk.upper()}.json")
    if not os.path.exists(pfad):
        return None
    try:
        return quellen._aus_json(json.load(open(pfad, encoding="utf-8"))).get("gewinne")
    except Exception:  # noqa: BLE001 – ohne Zahlen rechnet der Kreislauf ohne Zahlentage
        return None


def lagebild_vorab(ticker_liste, prozesse=None, rw=None):
    """Das Lagebild von heute vor dem großen Lauf (Audit 26.11.2026: eine Lage für Titel, Gruppen und Fenster): je Titel
    nur Livermores Spalte aus den gespeicherten Tageskursen → {fuehrer, heer, ampel, kurstag}. Einmal je Kurstag
    gerechnet und abgelegt (daten/kreislauf/lagebild.json) – der Rückenwind-Lauf (Zirkel der Gruppen) und der
    Zirkel-Lauf lesen dasselbe. rw = Titel des Rückenwinds mit Klasse (sonst der gespeicherte Stand)."""
    import daten
    from dateien import json_lesen, json_schreiben
    pfad = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "daten", "kreislauf", "lagebild.json")
    try:
        kurstag = f"{daten.kurse_gespeichert(daten.INDEX).index[-1]:%Y-%m-%d}"
    except Exception:  # noqa: BLE001
        kurstag = None
    alt_ = json_lesen(pfad) or {}
    if kurstag and alt_.get("kurstag") == kurstag and rw is None:
        return alt_
    with ProcessPoolExecutor(prozesse or max(1, (os.cpu_count() or 2) - 1)) as ex:
        vorab = {tk: {"lv_spalte": sp}                                              # Technik: Pakete je Prozess
                 for tk, sp in zip(ticker_liste, ex.map(_spalte_titel, ticker_liste, chunksize=20)) if sp}  # Technik
    sp_, he_ = fuehrer(vorab, rw), heer(vorab)
    aus = {"fuehrer": sp_, "heer": he_, "ampel": lage_ampel(sp_, he_), "kurstag": kurstag}
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    json_schreiben(pfad, aus)
    return aus


def _spalte_titel(tk):
    """Livermores Spalte eines Titels aus den gespeicherten Tageskursen (Vorlauf für das Lagebild) oder None."""
    import daten
    import livermore
    try:
        df = daten.kurse_gespeichert(tk)
        if df is None or len(df) < KURSE_MIN:
            return None
        nb = livermore.notizbuch(df.dropna(subset=["High", "Low", "Close"]))
        return nb["spalte"] if nb else None
    except Exception:  # noqa: BLE001 – ein Titel scheitert, das Lagebild steht trotzdem
        return None


def _titel(tk, start=None):
    """Kreislauf, Phase, Trade und Hoch/Tief eines Titels → (tk, kreislauf, feld) oder None."""
    import atr as atr_modul
    import daten
    import vcp_zone
    import zeichen
    import zonen
    try:
        df = daten.kurse_gespeichert(tk)
        if df is None or len(df) < KURSE_MIN:
            return None
        df = df.dropna(subset=["High", "Low", "Close"])
        df.attrs.update(ticker=tk, jung=len(df) < JAHR_TAGE)
        index = daten.kurse_gespeichert(daten.INDEX)
        ba = zonen.basis(df)
        a = ba["ausbruch"]
        fehl = vcp_zone.ausbruch_text(a) if a and a["fehl"] else None
        try:
            k = zeichen.fuer_titel(tk, df, index, _gewinne(tk), start=start, fehlausbruch=fehl)
        except Exception:  # noqa: BLE001 – ohne Kreislauf stehen Trade und Hoch/Tief trotzdem
            k = None
        e = {"name": "Tag", "df": df, "atr": atr_modul.wert(df)}
        la = zonen.lage(e, ba, profil=False)
        t = setup(zonen.trade(e, la, ba), zeichen.zirkel(k))
        h, l = df["High"].to_numpy(float), df["Low"].to_numpy(float)
        nb_ = ba.get("nb") or {}
        import livermore
        import tore
        to = tore.tore(df, t)                               # die drei Tore (Sharp, Micky 26.11.2026)
        feld = {"phase": la["phase"] if la else None, "lv_spalte": nb_.get("spalte"),   # Livermores Spalte = Lage
                "tore": {k_: to[k_] for k_ in ("r", "o", "a", "kurz")},
                "frei": livermore.frei(df, nb_ or None),        # ✈️ aus denselben Kursen wie die Titelseite (Audit 26.11.)
                "pivot": la["pivot"] if la else None, "kurs": la["kurs"] if la else None,   # ▲▲▲-Liste (23.11.2026)
                "trade": {x: t.get(x) for x in TRADE_FELDER} if t else None,
                "hoch52": bool(len(h) >= JAHR_TAGE and h[-1] >= h[-JAHR_TAGE:].max()),
                "tief52": bool(len(l) >= JAHR_TAGE and l[-1] <= l[-JAHR_TAGE:].min())}
        return tk, k, feld
    except Exception:  # noqa: BLE001 – ein Titel scheitert, der Lauf steht trotzdem
        return None


def liste(revier):
    """Titel des Zirkel-Laufs: Revier, Watchlist und die Positionen des Depots (Führung nach dem Kauf, 23.11.2026)."""
    import depot
    import watchlists
    return sorted(set(revier) | set(watchlists.alle()) | {p["ticker"] for p in depot.laden()["positionen"]})


def rechnen(ticker_liste, prozesse=None, melden=print):
    """Alle Titel in mehreren Prozessen; legt Kreislauf, Feld und Barometer ab → Zusammenfassung."""
    import daten
    import zeichen
    beginn = time.time()
    ampel = lagebild_vorab(ticker_liste, prozesse)["ampel"]   # das Lagebild von heute zuerst (Audit 26.11.2026): das
    with ProcessPoolExecutor(prozesse or max(1, (os.cpu_count() or 2) - 1)) as ex:   # Fenster der Stärke in der
        try:                                                                         # Schwäche liest es                                        # Beginn der Marktschwäche einmal für alle Titel
            start = zeichen.startdatum(daten.kurse_gespeichert(daten.INDEX), ampel)
        except Exception:  # noqa: BLE001
            start = zeichen.KEIN
        erg = [x for x in ex.map(functools.partial(_titel, start=start), ticker_liste, chunksize=20) if x]  # Technik
    feld = {tk: f for tk, _, f in erg}
    barometer = {"hochs": sum(f["hoch52"] for f in feld.values()), "tiefs": sum(f["tief52"] for f in feld.values()),
                 "titel": len(feld), "index": indizes(), "fuehrer": fuehrer(feld), "heer": heer(feld)}
    stand = pd.Timestamp.now().strftime("%Y-%m-%d")   # Datei je Lauftag: die jüngste gilt (zeichen.laden)
    try:                                            # Kurstag für die Datenstand-Wache
        kurstag = f"{daten.kurse_gespeichert(daten.INDEX).index[-1]:%Y-%m-%d}"
    except Exception:  # noqa: BLE001
        kurstag = None
    zeichen.ablegen(stand, {tk: k for tk, k, _ in erg if k}, feld=feld, barometer=barometer, kurstag=kurstag)
    trades = sum(1 for f in feld.values() if f["trade"])
    melden(f"  {len(feld)} Titel in {time.time() - beginn:.0f} s, {trades} mit Setup")
    return {"stand": stand, "kurstag": kurstag, "titel": len(feld), "trades": trades, "barometer": barometer}


P_BASIS, P_AUF, P_VERTEILUNG, P_AB = 1, 2, 3, 4   # Technik: Phasen des Zirkels
INDIZES = {"S&P 500": "SPY", "Nasdaq": "QQQ"}     # über die ETFs (gespeicherte Tageskurse mit echtem Volumen)
INDEX_FELDER = ("phase", "name", "ziel", "wort", "keim", "traegt", "wochen", "gewicht_keim", "gewicht_traegt")


def indizes():
    """Der Durchschnitt (Schicht 3 der Lage, Micky 26.11.2026): je Index Livermores Notizbuch (ampel, spalte, trend)
    und sein Zirkel als Zeichen (phase, name, ziel, wort, keim, traegt, wochen) → {Name: {…, ticker, kurstag}}."""
    import daten
    import livermore
    import zeichen
    aus = {}
    for name, tk in INDIZES.items():
        try:
            df = daten.kurse_gespeichert(tk).dropna(subset=["High", "Low", "Close"])
            nb = livermore.notizbuch(df)
            z = zeichen.zirkel_index(df)
        except Exception:  # noqa: BLE001 – ein Index ohne Kurse fehlt in der Ampel
            continue
        if not nb:
            continue
        aus[name] = {**{x: (z or {}).get(x) for x in INDEX_FELDER}, "ampel": LIVERMORE_AMPEL.get(nb["spalte"], "gelb"),
                     "spalte": livermore.spalte_text(nb), "trend": nb["trend"], "ticker": tk,
                     "kurstag": f"{df.index[-1]:%Y-%m-%d}"}
    return aus


def spalte(x):
    """Livermores Spalte eines Titels aus dem Feld (ältere Läufe: der Trend)."""
    return x.get("lv_spalte", x.get("lv_trend"))


def _zaehlen(xs):
    """{auf, pause, ab}: wie viele im Vormarsch (Spalte Aufwärtstrend), in der Gefechtspause, im Rückzug – dieselbe
    Sprache wie der Lagebericht des Titels (livermore.lage, Micky 26.11.2026)."""
    sp = [spalte(x) for x in xs]
    return {"auf": sp.count("AT"), "pause": sum(1 for s_ in sp if s_ and s_ not in ("AT", "AB")), "ab": sp.count("AB")}


def fuehrer(f_, rw=None):
    """Die Spitze (Schicht 1 der Lage): die Führer – Garde und Angriff im Rückenwind – im Notizbuch → {auf, pause, ab}.
    rw = Titel des Rückenwinds mit Klasse (sonst der gespeicherte Stand)."""
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    return _zaehlen([f_[tk] for tk, x in rw.items() if x.get("klasse") in rueckenwind.ANGRIFF_KLASSEN and tk in f_])


def heer(f_):
    """Das Heer (Schicht 2 der Lage): alle Titel des Laufs (Revier, Watchlist, Depot) im Notizbuch → {auf, pause, ab}."""
    return _zaehlen(list(f_.values()))


# ── Markt-Ampel: das Lagebild in drei Schichten (Micky 26.11.2026; Livermore las den Markt an den Führern, nie am
# Index – How to Trade in Stocks, Kap. I und III; Weinstein: vom Wald zu den Bäumen). Davor 25.11. das Notizbuch des
# S&P 500, 23.–25.11. der Zirkel des Index, bis 23.11. O'Neil.
#   Spitze (fuehrer) und Heer (heer) bestimmen nach der Mehrheit im Notizbuch, je Titel die Spalte von heute
#   (livermore.lage: Aufwärtstrend = Vormarsch, Rally und Reaktion = Gefechtspause, Abwärtstrend = Rückzug) – keine
#   eigene Prozentzahl, ungemessen:
#   🟢 Vormarsch      in beiden mehr Titel im Vormarsch als im Rückzug
#   🔴 Rückzug        in beiden mehr im Rückzug
#   🟡 Gefechtspause  sonst (auch wenn Spitze und Heer uneins sind)
#   Der Durchschnitt (indizes: Notizbuch des S&P 500 und des Nasdaq) bestätigt mit ✓ (dieselbe Farbe) oder ✗.
LIVERMORE_AMPEL = {"AT": "grün", "AB": "rot"}
MARKT_WORT = {"grün": "Vormarsch", "gelb": "Gefechtspause", "rot": "Rückzug"}


def lage_ampel(spitze, heer_):
    """Ampel aus Spitze und Heer ({auf, ab} je Schicht) → "grün" | "gelb" | "rot"."""
    if not spitze or not heer_:
        return "gelb"
    if spitze["auf"] > spitze["ab"] and heer_["auf"] > heer_["ab"]:
        return "grün"
    if spitze["ab"] > spitze["auf"] and heer_["ab"] > heer_["auf"]:
        return "rot"
    return "gelb"


def livermore_ampel(df):
    """Livermores Frontbericht eines Index aus Tageskerzen → "grün" | "gelb" | "rot"; ohne Notizbuch "gelb"."""
    import livermore
    nb = livermore.notizbuch(df.dropna(subset=["High", "Low", "Close"]))
    return LIVERMORE_AMPEL.get((nb or {}).get("spalte"), "gelb")


def markt():
    """Die eine Markt-Ampel aus dem letzten Zirkel-Lauf (Lagebild in drei Schichten) → {ampel, wort, fuehrer, heer,
    indizes (je mit bestaetigt ✓/✗), hochs, tiefs} oder None (ältere Läufe ohne das Heer)."""
    b = barometer()
    if not b.get("heer") or not b.get("fuehrer"):
        return None
    ampel = lage_ampel(b["fuehrer"], b["heer"])
    ix = {n: {**x, "bestaetigt": "✓" if x.get("ampel") == ampel else "✗"} for n, x in (b.get("index") or {}).items()}
    return {"ampel": ampel, "wort": MARKT_WORT[ampel], "fuehrer": b["fuehrer"], "heer": b["heer"], "indizes": ix,
            "hochs": b.get("hochs"), "tiefs": b.get("tiefs")}


def markt_text(m):
    """Markt-Ampel in Worten: Spitze, Heer, dann je Index Livermores Spalte mit ✓/✗ und dem Zirkel als Zeichen."""
    teile = []
    for wort, k in (("Spitze (Garde und Angriff)", "fuehrer"), ("Heer (alle Titel)", "heer")):
        x = (m or {}).get(k)
        if x:
            teile.append(f'{wort}: {x["auf"]} im Vormarsch, {x.get("pause", 0)} in der Gefechtspause, {x["ab"]} im Rückzug')
    for name, x in (m or {}).get("indizes", {}).items():
        teile.append(f'{name}: {x.get("spalte", "")} {x.get("bestaetigt", "")}'
                     + (f' · Zirkel: Jahreszeit {x["wort"]} ({x["name"]})' if x.get("wort") else "")
                     + (f' · Keim: {"; ".join(x["keim"])}' if x.get("keim") else ""))
    if (m or {}).get("hochs") is not None:
        teile.append(f'neue 52-Wochen-Hochs : Tiefs {m["hochs"]} : {m["tiefs"]}')
    return teile


def feld(tk=None):
    """Phase und Trade aus dem letzten Lauf: alle {tk: feld} oder der eine Titel (dict oder {})."""
    import zeichen
    f = zeichen.laden().get("feld") or {}
    return f if tk is None else (f.get(tk) or {})


def barometer():
    import zeichen
    return zeichen.laden().get("barometer") or {}


# ── Das Setup (Micky 25.11.2026: Livermore liefert das System, der Zirkel bestätigt nur): jedes Signal aus Livermores
# Spanne ist ein Setup. Der Name kommt aus der Art seines Pivotal Points – Livermores Trend im Notizbuch, als die Spanne
# stand (zone["trend"]):
#   Ausbruch über den Pivotal Point oben, Trend aufwärts   → Fortsetzung (long, Fortsetzungs-Pivotal-Point)
#   Ausbruch über den Pivotal Point oben, Trend abwärts    → Aufbruch (long, Umkehr – Regel 10d)
#   Rücktest der Front nach dem Ausbruch                   → Rücktest (long)
#   Bruch des Pivotal Points unten, Trend abwärts           → Fortsetzung abwärts (short)
#   Erholung eines gefallenen Anführers scheitert an der fallenden 20-/50-Tage-Linie → Gefallener Anführer (short; ersetzt
#   seit 30.11.2026 den Abbruch = Bruch im Aufwärtstrend: robust gemessen −0,066 R gegen −0,003 R nach 5 Tagen)
# Der Zirkel (Woche) bestätigt mit ✓ (trägt) oder ✗ (steht dagegen, mit Grund) – nichts wird weggelassen. ✓ wie bis
# 25.11.2026 die Bedingung des Setups: long 1 Basis mit 🌱 oder Wechsel zu 2, 2 Aufwärts ohne 🍂 (Rücktest: 2, oder 1
# mit Wechsel zu 2); short 3 Verteilung mit 🍂 oder Wechsel zu 4, 4 Abwärts ohne 🌱; junge Titel ohne Zirkel: long ✓.
SETUP = {"aufbruch": ("🦬", "Aufbruch"), "fortsetzung": ("🦬", "Fortsetzung"), "ruecktest": ("🪝", "Rücktest"),
         "anfuehrer": ("🐻", "Gefallener Anführer"), "abwaerts": ("🐻", "Fortsetzung abwärts")}


def bestaetigt(t, zk):
    """Bestätigt der Zirkel den Spannen-Trade t? → (True|False, Grund)."""
    p = (zk or {}).get("phase") or 0
    keim = bool((zk or {}).get("keim"))
    ziel = (zk or {}).get("ziel")
    if t["art"] == "ausbruch":
        ja = p == 0 or (p == P_BASIS and (keim or ziel == P_AUF)) or (p == P_AUF and not keim)
    elif t["art"] == "ruecktest":
        ja = p in (0, P_AUF) or (p == P_BASIS and ziel == P_AUF)
    else:
        ja = (p == P_VERTEILUNG and (keim or ziel == P_AB)) or (p == P_AB and not keim)
    if p == 0:                                    # wie bis 25.11.: junge Titel nur long (IPO-Base)
        return t["art"] != "short", "junger Titel ohne Zirkel"
    grund = f'Jahreszeit {p} {zk.get("name") or ""}'.strip() + (f', Wechsel zu {ziel}' if ziel else "") \
        + (f', Keim: {(zk.get("keim") or [""])[0].split(":")[0]}' if keim else "")
    return ja, grund


def setup(t, zk):
    """Spannen-Trade t (zonen.trade, mit zone_trend = Livermores Trend der Spanne) und Zirkel zk (zeichen.zirkel) → der
    Trade als Setup: Name nach der Art von Livermores Pivotal Point, dazu zirkel ✓/✗ und zirkel_grund; None nur ohne Trade."""
    if not t:
        return None
    auf = t.get("zone_trend", "AT") == "AT"
    art = {"ausbruch": "fortsetzung" if auf else "aufbruch", "ruecktest": "ruecktest", "short": "abwaerts",
           "anfuehrer": "anfuehrer"}[t["art"]]
    ja, grund = bestaetigt(t, zk)
    return dict(t, art=art, zeichen=SETUP[art][0], name=SETUP[art][1], zirkel="✓" if ja else "✗", zirkel_grund=grund)


HEISS = ("kante", "ausbruch", "ruecktest", "bruch")   # Morgenmeldung: an der Front, frischer Ausbruch, Rücktest, Bruch


def trade_wort(f):
    """Setup eines Titels aus dem Feld in Worten mit der Bestätigung des Zirkels: „🦬 Fortsetzung ✓ · an der Front“,
    „🦬 Aufbruch ✗ · Spanne im Aufbau“, „🐻 Gefallener Anführer ✓ · Tag 2 von 5“; ohne Setup ""."""
    import zonen
    t = (f or {}).get("trade")
    if not t:
        return ""
    z = f' {t["zirkel"]}' if t.get("zirkel") else ""
    if t["art"] == "anfuehrer":
        return f'{t["zeichen"]} {t["name"]}{z} · ' + (f'Tag {t["frist_tag"]} von {zonen.SHORT_FRIST}' if t.get("frist_tag")
                                                      else "heute Einstieg")
    if t["art"] not in ("aufbruch", "fortsetzung"):
        return f'{t["zeichen"]} {t["name"]}{z}'
    return f'{t["zeichen"]} {t["name"]}{z} · ' + ("läuft" if not t["wartet"] else zonen.PHASE[f["phase"]][1])


_GRUPPEN = {}


def branche(tk):
    """Zirkel der Branche eines Titels aus dem letzten Rückenwind-Lauf ({phase, name, ziel, wort, keim, traegt,
    wochen, gruppe}) oder None – je Stand einmal gelesen."""
    import rueckenwind
    try:
        pfad = rueckenwind._pfad("stand.json")
        schluessel = (pfad, os.path.getmtime(pfad))
    except OSError:
        return None
    if _GRUPPEN.get("k") != schluessel:
        erg = rueckenwind.laden() or {}
        zk = {g["name"]: g.get("zirkel") for g in erg.get("gruppen") or [] if g["art"] == "Branche"}
        _GRUPPEN.update(k=schluessel, titel={t: x.get("branche") for t, x in (erg.get("titel") or {}).items()}, zk=zk)
    name = _GRUPPEN["titel"].get(tk)
    z = _GRUPPEN["zk"].get(name) if name else None
    return dict(z, gruppe=name) if z else None


def dreifach(tk, t, rw=None):
    """▲▲▲ am Long-Setup (Micky 23.11.2026): der Titel hat dreifachen Rückenwind – Kurs, Geld und Zahlen grün
    (rueckenwind.dreifach). rw = Titel des Rückenwinds, sonst aus dem letzten Lauf. Short-Setups: leer."""
    if not t or t["richtung"] <= 0:
        return ""
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    return "▲▲▲" if rueckenwind.dreifach(rw.get(tk)) else ""


# ── Die Note (E-Messung 29./30.11.2026, Micky): der Vorteil kommt aus der Stärke der Truppe, nicht aus dem Tor. Robust
# gemessen (1.911 Titel, 10 Jahre, Läufe bei 15 ATR gekappt, ohne Corona-Tief; E70, Zufall long 1,31): long A+ 1,51 ·
# A (🦈, ⚡ oder führt aus der Korrektur) 1,43 · B 1,18; Rang ≥ 70 allein 1,23 = B. Short (robust, Zufall 0,76): RS am Tief
# 0,80 gegen 0,68 = A+; Zirkel ✓ allein 0,66 und Momentum unten (D) 0,69 trennen nicht – gestrichen 30.11.2026.
# Woche (Zirkel) und Tag (RS, Rang, RS-Tempo, Momentum); 4 Stunden und Stunde geben nur den Zeitpunkt.
NOTE_RANG = 70             # RS-Rang ab 70: zusammen mit 🚀 die Garde (A+); allein kaum Vorteil (robust +0,04 bis +0,06)
NOTE = {"A+": "🟢", "A": "🟢", "B": "🟡"}
NOTE_WORT = {1: {"A+": "Garde im Sturmlauf: Momentum 🚀 und RS-Rang ≥ 70",
                 "A": "Truppe sammelt Kraft oder holt auf: 🦈 RS vor dem Kurs, ⚡ RS-Tempo oder führt aus der Korrektur",
                 "B": "die Linie: Tor offen, Truppe durchschnittlich – kein gemessener Vorteil"},
             -1: {"A+": "RS am Tief: die Truppe ist ausgeblutet", "B": "kein gemessener Vorteil"}}


def note(tk, t, rw=None):
    """Note des Setups → (Stufe, Grund) oder None ohne Setup. Long: A+ = 🚀 (beste 2 % über 1/3/6 Monate) und RS-Rang ≥ 70 ·
    A = 🦈 RS vor dem Kurs, ⚡ RS-Tempo oder „führt aus der Korrektur“ (zeichen.fuehrt) (robust 30.11.2026: A 1,43, nur führt 1,59,
    in allen vier Zeitabschnitten über B; Rang ≥ 70 allein 1,23 = B, darum nicht in A; Tempo in A+ verwässernd) ·
    B = Rest (1,18). Short: A+ = RS-Linie am 52-Wochen-Tief (robust E70 0,80 gegen 0,68) · B = Rest. Das Gelände steht
    daneben (short_gelaende). Gezeigt, nicht gefiltert."""
    if not t:
        return None
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    x = rw.get(tk) or {}
    if t["richtung"] > 0:
        rakete = any(v[1] for v in (x.get("momentum") or {}).values())
        stark = (x.get("rang") or 0) >= NOTE_RANG
        st = ("A+" if rakete and stark else "A" if x.get("rs_hoch_vor_kurs") or x.get("rs_tempo_spitze") or x.get("fuehrt")
              else "B")
    else:
        st = "A+" if x.get("rs_tief") else "B"
    return st, NOTE_WORT[1 if t["richtung"] > 0 else -1][st]


GELAENDE_KORREKTUR = (10.0, 20.0)   # Short-Gelände: S&P 500 10–20 % unter dem 52-Wochen-Hoch (robust 30.11.2026)


def short_gelaende(idx=None):
    """Gelände für Short (Tag): (Ampel, Wort, Abstand des S&P 500 zum 52-Wochen-Hoch in %) oder None. 🟢 nur in der
    Korrektur (10–20 % darunter) – dort war der gefallene Anführer im Plus (+0,136 R nach 5 Tagen, vor allem 2022);
    darüber steigt der Markt (kein gemessener Vorteil), darunter ist es zu spät (tiefer Bärenmarkt, alle Fassungen im Minus)."""
    if idx is None:
        import daten
        idx = daten.kurse_gespeichert(daten.INDEX)
    if idx is None or len(idx) < JAHR_TAGE // 2:
        return None
    c = idx["Close"]
    ab = float((1 - c.iloc[-1] / idx["High"].iloc[-JAHR_TAGE:].max()) * 100)
    lo, hi = GELAENDE_KORREKTUR
    if ab < lo:
        return "🔴", "Markt nahe am Hoch – Short ohne gemessenen Vorteil", ab
    if ab <= hi:
        return "🟢", "Markt in der Korrektur – Gelände für Short", ab
    return "🔴", "tiefer Bärenmarkt – Short kommt zu spät", ab


def tempo_zeichen(tk, rw=None):
    """„⚡“, wenn die RS-Linie in 4 Wochen unter den besten 10 % des Reviers steigt (rueckenwind.RS_TEMPO_SPITZE) –
    an jedem Titel gezeigt, auch bei B: so sieht man, wer interessant wird (Micky 30.11.2026); sonst ""."""
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    return "⚡" if (rw.get(tk) or {}).get("rs_tempo_spitze") else ""


def note_wort(tk, t, rw=None):
    """„Note A+“ mit Ampel (und ⚡ beim RS-Tempo) oder ""."""
    n = note(tk, t, rw)
    z = tempo_zeichen(tk, rw)
    return f"{NOTE[n[0]]} Note {n[0]}" + (f" {z}" if z else "") if n else ""


NOTE_FOLGE = {"A+": 0, "A": 1, "B": 2}


GEGEN = {1: (P_VERTEILUNG, P_AB), -1: (P_BASIS, P_AUF)}   # Phasen der Branche gegen long bzw. short …
MIT = {1: (P_AUF,), -1: (P_VERTEILUNG, P_AB)}               # … außer der Wechsel läuft schon in die Richtung


def gegenwind(tk, t):
    """Zeichen am Setup, wenn die Branche gegen seine Richtung steht (Micky 23.11.2026, Weinstein: keine Aktie in
    einer schwachen Gruppe kaufen – gezeigt, nicht gefiltert): long in Phase 3/4, short in Phase 1/2, außer der
    Wechsel der Branche läuft schon in die Richtung des Setups (3 → 2 für long; 1 → 4, 2 → 3 für short) → „🟡 Branche
    4 (Abwärts)“, sonst ""."""
    z = branche(tk) if t else None
    r = 1 if t and t["richtung"] > 0 else -1
    if not z or z.get("phase") not in GEGEN[r] or z.get("ziel") in MIT[r]:
        return ""
    return f'🟡 Branche {z["wort"]} ({z["name"]})'


def heisse(n=MELDUNG_JE_SEITE):
    """Die Morgenmeldung (Micky 22.11.2026: Schlachtordnung, Zirkel, ✈️): Long = Titel an der Front, frisch ausgebrochen
    (in der Kaufzone) oder im Rücktest – ▲▲▲ dreifacher Rückenwind zuerst, dann nach Klasse (1 Garde … 4 Vorhut),
    dann nach Rang; Short = Bruch der Unterkante
    mit Volumen, Rückzug zuerst; je Seite die vom Zirkel bestätigten (✓) vor den übrigen (✗). Spannen im Aufbau kommen
    nicht in die Meldung (sie stehen in der Liste).
    Je Titel: Kürzel mit Firmenname (26.11.2026), Note, Klasse, Trade, Lage, Position 1 und 2 (bei 📒), Stopp eng/weit mit
    Risiko, ✈️ und Keim.
    → (Text, Anzahl)."""
    import daten
    import livermore
    import rueckenwind
    import rueckenwind_seite
    import zeichen
    from gestaltung import zahl
    import zonen
    rw = (rueckenwind.laden() or {}).get("titel") or {}
    f_ = feld()

    def zeile(tk, sym):
        x, t = rw.get(tk) or {}, f_[tk]["trade"]
        zk = zeichen.zirkel(zeichen.von(tk))
        kl = x.get("klasse")
        nm = daten.kurzname(tk)                                                     # Name hinter dem Kürzel (26.11.)
        teile = [f"{sym} {tk}" + (f" ({nm})" if nm else ""), note_wort(tk, t, rw), f"{kl} · {rueckenwind.KLASSEN[kl - 1]}" if kl else "", trade_wort(f_[tk]),
                 dreifach(tk, t, rw), gegenwind(tk, t),
                 " ".join(livermore.lage(spalte(f_[tk]))) if spalte(f_[tk]) else "",      # Lage (26.11.)
                 zonen.plan_kurz(t, zahl)                                                # zwei Positionen, Stopp
                 + (f' · 🚦 {f_[tk]["tore"]["kurz"]}' if (f_[tk].get("tore") or {}).get("kurz") else ""),   # eng/weit (29.11.)
                 rueckenwind_seite.bahn(f_[tk].get("frei"), ""),
                 " ".join(x for x in zeichen.halt(zk)[0::2] if x)]   # Halt der Jahreszeit in Klartext (24.11.2026)
        return " · ".join(s for s in teile if s)

    def klasse_nr(tk):
        return (rw.get(tk) or {}).get("klasse") or len(rueckenwind.KLASSEN) + 1   # ohne Klasse ganz hinten

    mit = [tk for tk, x in f_.items() if x.get("trade") and (x.get("phase") in HEISS or x["trade"].get("art") == "anfuehrer")]
    lang = sorted((tk for tk in mit if f_[tk]["trade"]["richtung"] > 0 and klasse_nr(tk) in rueckenwind.VORNE_KLASSEN),
                  key=lambda tk: (NOTE_FOLGE[note(tk, f_[tk]["trade"], rw)[0]],       # Note zuerst (30.11.)
                                  f_[tk]["trade"].get("zirkel") == "✗",                # ✓ zuerst (25.11.)
                                  not dreifach(tk, f_[tk]["trade"], rw), klasse_nr(tk),   # ▲▲▲ zuerst (23.11.)
                                  -((rw.get(tk) or {}).get("rang") or 0)))[:n]
    kurz = sorted((tk for tk in mit if f_[tk]["trade"]["richtung"] < 0),
                  key=lambda tk: (NOTE_FOLGE[note(tk, f_[tk]["trade"], rw)[0]], f_[tk]["trade"].get("zirkel") == "✗", -klasse_nr(tk),
                                  (rw.get(tk) or {}).get("rang") or 0))[:n]
    zeilen = ([zeile(tk, "🦬") for tk in lang] or ["⚪ Long: heute kein Setup an der Front, im Ausbruch oder Rücktest"]) + \
             ([zeile(tk, "🐻") for tk in kurz] or ["⚪ Short: heute kein gefallener Anführer und keine Fortsetzung abwärts"])
    return "\n".join(zeilen), len(lang) + len(kurz)
