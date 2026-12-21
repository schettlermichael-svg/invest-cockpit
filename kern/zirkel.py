"""Der Zirkel je Titel (Micky 22.11.2026, löst den Kartentisch ab): ein Nachtlauf-Schritt rechnet für jeden Titel des
Reviers und der Watchlist aus den gespeicherten Tageskursen

  · den Kreislauf (Phase 1–4, Zeichen der Stärke und Schwäche, Keime – zeichen.fuer_titel),
  · den Trade der Tagesebene (zonen.trade, seit 02.12.2026): long die gemessenen Einstiege E1–E5 (einstieg.py, Stopp
    3 ATR), short der gestürzte Spitzenreiter (zonen.anfuehrer_short); die Spanne (zonen.lage) beschreibt nur noch,
  · ob der Titel heute am 52-Wochen-Hoch oder -Tief steht (Zeichen unter der Markt-Ampel: Hochs gegen Tiefs),
  · die Markt-Ampel: Livermores Notizbuch auf S&P 500 und Nasdaq, der Zirkel der Indizes bestätigt (Micky 25.11.2026),
    dazu die Führer (Marktführer und Herausforderer) im Aufwärts- bzw. Abwärtstrend des Notizbuchs.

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
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)

KURSE_MIN = 60                  # Technik: darunter weder Base noch Kreislauf
TRADE_FELDER = ("art", "arten", "name", "zeichen", "richtung", "einstieg", "stopp", "pivot", "risiko", "ampel", "wartet",
                "tag", "frist", "frist_tag", "enge", "rueck")   # enge und rueck für die Reihenfolge (04.12.2026)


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
    """Das Marktbild von heute vor dem großen Lauf (Audit 26.11.2026: eine Lage für Titel, Gruppen und Fenster): je Titel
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
    """Livermores Spalte eines Titels aus den gespeicherten Tageskursen (Vorlauf für das Marktbild) oder None."""
    import daten
    import livermore
    try:
        df = daten.kurse_gespeichert(tk)
        if df is None or len(df) < KURSE_MIN:
            return None
        nb = livermore.notizbuch(df.dropna(subset=["High", "Low", "Close"]))
        return nb["spalte"] if nb else None
    except Exception:  # noqa: BLE001 – ein Titel scheitert, das Marktbild steht trotzdem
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
        t = zonen.trade(e, la, ba)                          # E1–E5 oder der gestürzte Spitzenreiter (02.12.2026)
        h, l = df["High"].to_numpy(float), df["Low"].to_numpy(float)
        nb_ = ba.get("nb") or {}
        feld = {"phase": la["phase"] if la else None, "lv_spalte": nb_.get("spalte"),   # Livermores Spalte = Lage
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
    ampel = lagebild_vorab(ticker_liste, prozesse)["ampel"]   # das Marktbild von heute zuerst (Audit 26.11.2026): das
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
    try:                                            # Vorwärts-Protokoll der Einstiege (02.12.2026)
        import einstieg
        import rueckenwind
        neu = einstieg.protokollieren(feld, (rueckenwind.laden() or {}).get("titel") or {}, einstieg.frei())
        melden(f"  Vorwärts-Protokoll: {neu} neue Einstiege abgelegt")
    except Exception as ex:  # noqa: BLE001 – das Protokoll darf den Lauf nicht kippen
        melden(f"  Vorwärts-Protokoll gescheitert: {type(ex).__name__}: {ex}")
    trades = sum(1 for f in feld.values() if f["trade"])
    melden(f"  {len(feld)} Titel in {time.time() - beginn:.0f} s, {trades} mit Einstieg")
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
    """{auf, pause, ab}: wie viele aufwärts (Spalte Aufwärtstrend), in der Pause, abwärts – dieselbe
    Sprache wie der Lagebericht des Titels (livermore.lage, Micky 26.11.2026)."""
    sp = [spalte(x) for x in xs]
    return {"auf": sp.count("AT"), "pause": sum(1 for s_ in sp if s_ and s_ not in ("AT", "AB")), "ab": sp.count("AB")}


def fuehrer(f_, rw=None):
    """Die Spitze (Schicht 1 der Lage): die Führer – Marktführer und Herausforderer im Rückenwind – im Notizbuch → {auf, pause, ab}.
    rw = Titel des Rückenwinds mit Klasse (sonst der gespeicherte Stand)."""
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    return _zaehlen([f_[tk] for tk, x in rw.items() if x.get("klasse") in rueckenwind.ANGRIFF_KLASSEN and tk in f_])


def heer(f_):
    """Die Breite (Schicht 2 der Lage): alle Titel des Laufs (Revier, Watchlist, Depot) im Notizbuch → {auf, pause, ab}."""
    return _zaehlen(list(f_.values()))


# ── Markt-Ampel: das Marktbild in drei Schichten (Micky 26.11.2026; Livermore las den Markt an den Führern, nie am
# Index – How to Trade in Stocks, Kap. I und III; Weinstein: vom Wald zu den Bäumen). Davor 25.11. das Notizbuch des
# S&P 500, 23.–25.11. der Zirkel des Index, bis 23.11. O'Neil.
#   Spitze (fuehrer) und Breite (heer) bestimmen nach der Mehrheit im Notizbuch, je Titel die Spalte von heute
#   (livermore.lage: Aufwärtstrend = Aufwärts, Rally und Reaktion = Pause, Abwärtstrend = Abwärts) – keine
#   eigene Prozentzahl, ungemessen:
#   🟢 Aufwärts      in beiden mehr Titel aufwärts als abwärts
#   🔴 Abwärts        in beiden mehr abwärts
#   🟡 Pause  sonst (auch wenn Spitze und Breite uneins sind)
#   Der Durchschnitt (indizes: Notizbuch des S&P 500 und des Nasdaq) bestätigt mit ✓ (dieselbe Farbe) oder ✗.
LIVERMORE_AMPEL = {"AT": "grün", "AB": "rot"}
MARKT_WORT = {"grün": "Aufwärts", "gelb": "Pause", "rot": "Abwärts"}


def lage_ampel(spitze, heer_):
    """Ampel aus Spitze und Breite ({auf, ab} je Schicht) → "grün" | "gelb" | "rot"."""
    if not spitze or not heer_:
        return "gelb"
    if spitze["auf"] > spitze["ab"] and heer_["auf"] > heer_["ab"]:
        return "grün"
    if spitze["ab"] > spitze["auf"] and heer_["ab"] > heer_["auf"]:
        return "rot"
    return "gelb"


def livermore_ampel(df):
    """Livermores Notizbuch-Bericht eines Index aus Tageskerzen → "grün" | "gelb" | "rot"; ohne Notizbuch "gelb"."""
    import livermore
    nb = livermore.notizbuch(df.dropna(subset=["High", "Low", "Close"]))
    return LIVERMORE_AMPEL.get((nb or {}).get("spalte"), "gelb")


def markt():
    """Die eine Markt-Ampel aus dem letzten Zirkel-Lauf (Marktbild in drei Schichten) → {ampel, wort, fuehrer, heer,
    indizes (je mit bestaetigt ✓/✗), hochs, tiefs} oder None (ältere Läufe ohne die Breite)."""
    b = barometer()
    if not b.get("heer") or not b.get("fuehrer"):
        return None
    ampel = lage_ampel(b["fuehrer"], b["heer"])
    ix = {n: {**x, "bestaetigt": "✓" if x.get("ampel") == ampel else "✗"} for n, x in (b.get("index") or {}).items()}
    return {"ampel": ampel, "wort": MARKT_WORT[ampel], "fuehrer": b["fuehrer"], "heer": b["heer"], "indizes": ix,
            "hochs": b.get("hochs"), "tiefs": b.get("tiefs")}


def feld(tk=None):
    """Phase und Trade aus dem letzten Lauf: alle {tk: feld} oder der eine Titel (dict oder {})."""
    import zeichen
    import einstieg
    f = zeichen.laden().get("feld") or {}
    for x in f.values():                          # Namen aus EINSTIEGE, nicht aus dem Lauf (E4 umbenannt 03.12.2026)
        t_ = x.get("trade") or {}
        if t_.get("art") in einstieg.EINSTIEGE:
            t_["name"] = einstieg.trade_name(t_.get("arten") or [t_["art"]])
    return f if tk is None else (f.get(tk) or {})


def barometer():
    import zeichen
    return zeichen.laden().get("barometer") or {}


def trade_wort(f):
    """Trade eines Titels aus dem Feld in Worten ohne Stufe: „E2 Enge“ oder „🐻 Gestürzter Spitzenreiter · Tag 2 von 5“;
    ohne Trade "" (Läufe vor dem 02.12.2026 mit alten Setups ebenfalls ""). Mit Stufe: einstieg_wort."""
    import einstieg
    import zonen
    t = (f or {}).get("trade")
    if not t:
        return ""
    if t["art"] == "anfuehrer":
        return f'{t["zeichen"]} {t["name"]} · ' + (f'Tag {t["frist_tag"]} von {zonen.SHORT_FRIST}' if t.get("frist_tag")
                                                   else "heute Einstieg")
    return t["name"] if t["art"] in einstieg.EINSTIEGE else ""


def _rw():
    import rueckenwind
    return (rueckenwind.laden() or {}).get("titel") or {}


def stufe(tk, t, rw=None, steigt=None):
    """Stufe des Long-Einstiegs eines Titels → ("voll" | "schwach" | "ohne", Grund) oder None (einstieg.stufe)."""
    import einstieg
    if not t or t.get("art") not in einstieg.EINSTIEGE:
        return None
    rw = rw if rw is not None else _rw()
    return einstieg.stufe(t, rw.get(tk), einstieg.frei() if steigt is None else steigt)


def einstieg_wort(tk, t, rw=None, steigt=None):
    """„🟢 E2 Enge“ für einen Titel (Stufe aus Rückenwind und Grundtrend) oder „🐻 Gestürzter Spitzenreiter · Tag 2 von 5“."""
    import einstieg
    if not t:
        return ""
    if t.get("art") not in einstieg.EINSTIEGE:
        return trade_wort({"trade": t})
    s_ = stufe(tk, t, rw, steigt)
    if not s_:
        return ""
    x_ = (rw if rw is not None else _rw()).get(tk) or {}
    u = x_.get("ueberdehnung") or {}                                              # Überdehnung (03.12.2026)
    zusatz = (" · 🤝 Übernahme? – Kurs festgenagelt" if x_.get("uebernahme") else
              " · ↘ an der 50er" if u.get("an50") and not u.get("heute") else
              " · ⚠️ überdehnt" if u.get("stand") in ("über", "wirkt") else "")
    rueck = " · 🚩 Rückgewinn" if t.get("rueck") else ""                      # einstieg28.py (04.12.2026)
    zt = einstieg.zahlen_luecke(x_)                                              # 📅 Lückenrisiko (einstieg29.py)
    zahlen = f" · 📅 Zahlen in {zt} T – Lückenrisiko" if zt is not None else ""
    return f'{einstieg.STUFE[s_[0]]} {t["name"]}{rueck}{zusatz}{zahlen}'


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
    """▲▲▲ am Long-Setup (Micky 23.11.2026, neu 01.12.2026): dreifacher Rückenwind – Kraft, Geld grün und führt aus der
    Korrektur (rueckenwind.dreifach). rw = Titel des Rückenwinds, sonst aus dem letzten Lauf. Short-Setups: leer."""
    if not t or t["richtung"] <= 0:
        return ""
    import rueckenwind
    rw = rw if rw is not None else (rueckenwind.laden() or {}).get("titel") or {}
    return "▲▲▲" if rueckenwind.dreifach(rw.get(tk)) else ""


GELAENDE_KORREKTUR = (10.0, 20.0)   # Short-Umfeld: S&P 500 10–20 % unter dem 52-Wochen-Hoch (robust 30.11.2026)


def short_gelaende(idx=None):
    """Umfeld für Short (Tag): (Ampel, Wort, Abstand des S&P 500 zum 52-Wochen-Hoch in %) oder None. 🟢 nur in der
    Korrektur (10–20 % darunter) – dort war der gestürzte Spitzenreiter im Plus (+0,136 R nach 5 Tagen, vor allem 2022);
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
        return "🟢", "Markt in der Korrektur – Umfeld für Short", ab
    return "🔴", "tiefer Bärenmarkt – Short kommt zu spät", ab


def heisse():
    """Die Morgenmeldung (seit 02.12.2026 die gemessenen Einstiege): Long = Titel mit einem Einstieg E1–E7 am letzten
    Schluss, 🟢 voll vor 🟡 schwächer vor ⚪ ohne Vorteil, darin ▲▲▲ zuerst, dann Enge 0,5–0,8, dann der Rest, je nach
    Klasse (einstieg24.py, 04.12.2026); Short =
    gestürzter Spitzenreiter (Tag 1–5), Nachzügler zuerst. Je Titel: Kürzel mit Firmenname, Stufe und Einstieg, Klasse, ▲▲▲,
    Plan (Einstieg am Schluss, Stopp 3 ATR, Risiko). Seit 04.12.2026 ohne Grenze (Micky: „warum nur 10?“ – vorher 5 + 5):
    alle 🟢 und 🟡 einzeln, ⚪ (ohne gemessenen Vorteil) als Zahl mit Verweis auf die Seite Kandidaten · Einstiege; Short seit
    09.12.2026 nur „heute Einstieg“ einzeln (Micky), die laufenden (Tag 1–4 von 5) als Zahl.
    → (Text, Anzahl)."""
    import daten
    import einstieg
    import rueckenwind
    from gestaltung import zahl
    import zonen
    rw = _rw()
    f_ = feld()
    steigt = einstieg.frei()

    def zeile(tk, sym):
        x, t = rw.get(tk) or {}, f_[tk]["trade"]
        kl = x.get("klasse")
        nm = daten.kurzname(tk)                                                     # Name hinter dem Kürzel (26.11.)
        teile = [f"{sym} {tk}" + (f" ({nm})" if nm else ""), einstieg_wort(tk, t, rw, steigt),
                 f"{kl} · {rueckenwind.KLASSEN[kl - 1]}" if kl else "", dreifach(tk, t, rw),
                 zonen.plan_kurz(t, zahl)]
        return " · ".join(s for s in teile if s)

    def klasse_nr(tk):
        return (rw.get(tk) or {}).get("klasse") or len(rueckenwind.KLASSEN) + 1   # ohne Klasse ganz hinten

    def folge(tk):
        t = f_[tk]["trade"]
        s_ = stufe(tk, t, rw, steigt)
        return (einstieg.STUFE_FOLGE[s_[0]] if s_ else len(einstieg.STUFE_FOLGE),
                einstieg.folge_gruppe(t, rw.get(tk)), klasse_nr(tk))   # ▲▲▲, Enge 0,5–0,8, Rest (einstieg24, 04.12.)
    alle_lang = sorted((tk for tk, x in f_.items() if (x.get("trade") or {}).get("art") in einstieg.EINSTIEGE), key=folge)
    lang = [tk for tk in alle_lang if (stufe(tk, f_[tk]["trade"], rw, steigt) or ("ohne",))[0] != "ohne"]
    ohne = len(alle_lang) - len(lang)
    alle_kurz = sorted((tk for tk, x in f_.items() if (x.get("trade") or {}).get("art") == "anfuehrer"),
                       key=lambda tk: (-klasse_nr(tk), (rw.get(tk) or {}).get("rang") or 0))
    kurz = [tk for tk in alle_kurz if not f_[tk]["trade"].get("frist_tag")]   # 09.12.2026: nur „heute Einstieg“ einzeln
    laufen = len(alle_kurz) - len(kurz)
    gw = einstieg.gelaende_werte() or {}
    mk = einstieg.markt()
    sb = gw.get("schub")
    zeilen = [f"{mk['zeichen']} Marktphase (Tag): {mk['name']}" if mk else "Marktphase unbekannt – keine Kurse"] + \
             ([f"⚡ Schubphase Tag {sb['tage'] + 1} von {einstieg.SCHUB_GILT} – bei steigendem Grundtrend gemessen {_m('schub')}"] if sb else []) + \
             ([zeile(tk, "🦬") for tk in lang] or ["Long: heute kein Einstieg E1–E7 in voller oder schwächerer Stufe"]) + \
             ([f"⚪ + {ohne} Long ohne gemessenen Vorteil – Seite Kandidaten · Einstiege"] if ohne else []) + \
             ([zeile(tk, "🐻") for tk in kurz] or ["🐻 Short: heute kein neuer gestürzter Spitzenreiter"]) + \
             ([f"🐻 + {laufen} Short aus den Vortagen (Tag 1–{zonen.SHORT_FRIST - 1} von {zonen.SHORT_FRIST}) – Seite Kandidaten · Einstiege"]
              if laufen else [])
    zeilen += ueberdehnung_meldung(rw)
    return "\n".join(zeilen), len(alle_lang) + len(alle_kurz)


def ueberdehnung_meldung(rw=None):
    """Morgenmeldung „🌡️ Überdehnung“ (Micky 03.12.2026): überdehnte Titel, die heute an der 50er schließen (höchstens
    1 ATR darüber) oder sie zum ersten Mal berühren (normalisiert). Einzeln: Marktführer, Herausforderer, Watchlist und Trade – nur dort
    ist der Kauf an der 50er gemessen besser als ein beliebiger Tag (einstieg18); die übrigen als Zahl. → Zeilen."""
    import daten
    import rueckenwind
    import watchlists
    from gestaltung import zahl
    rw = rw if rw is not None else _rw()
    wl = watchlists.laden()
    eigen = set(wl.get("Watchlist") or []) | set(wl.get("Trade") or [])
    treffer = [(tk, x) for tk, x in rw.items() if (x.get("ueberdehnung") or {}).get("an50")]
    if not treffer:
        return []
    kl_ = {tk: rueckenwind.klasse(x) for tk, x in treffer}                # dieselbe Klasse wie auf der Seite
    einzeln = sorted(((tk, x) for tk, x in treffer if kl_[tk] in rueckenwind.ANGRIFF_KLASSEN or tk in eigen),
                     key=lambda p: (kl_[p[0]] or len(rueckenwind.KLASSEN) + 1, -(p[1].get("rang") or 0)))
    zeilen = ["🌡️ Überdehnung · an der 50er (Kauf dort wieder normal)"]
    for tk, x in einzeln:
        u, kl, nm = x["ueberdehnung"], kl_[tk], daten.kurzname(tk)
        was = f'50er berührt ({zahl(u["m50"])}), normalisiert' if u.get("heute") else f'an der 50er ({zahl(u["m50"])})'
        zeilen.append(f"{'✓' if u.get('heute') else '↘'} {tk}" + (f" ({nm})" if nm else "")
                      + (f" · {kl} · {rueckenwind.KLASSEN[kl - 1]}" if kl else "") + f" · {was}"
                      + (" · ◆/🎯" if tk in eigen else ""))
    rest = len(treffer) - len(einzeln)
    if rest:
        zeilen.append(f"+ {rest} weitere – Seite Kandidaten · Einstiege (↘ An der 50er)")   # 06.12.2026: Block auf Rangliste gibt es nicht mehr
    return zeilen
