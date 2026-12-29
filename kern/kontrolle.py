"""Kontrollzentrum (Micky 29.12.2026: „sind die daten alle auf dem aktuellsten stand. und wenn nicht, dann den Grund.
welche daten ziehen wir wann woher, wofür werden diese benötigt und sind sie auf dem aktuellsten stand.“)

Eine Quelle für alle Datenteile der App: QUELLEN nennt je Teil woher, wann, wofür und wie sein Stand gelesen wird.
Daraus rechnen die Datenstand-Wache des Nachtlaufs (nachtlauf.datenstand), der ⏳-Kasten jeder Seite und die Seite
Kontrolle. Anlass: die Wache prüfte bis 29.12.2026 die Sektor-ETF-Dateien, die seit dem Entrümpeln am 21.12.2026 kein
Teil der App mehr las – sie standen auf dem 18.12. und hielten die Wache zehn Tage rot, obwohl Yahoo lieferte.

Arten des Soll-Stands:
  handelstag  Kurstag des Teils = letzter abgeschlossener US-Handelstag (Wochenende übersprungen)
  woche       wöchentlich veröffentlicht (FRED-Erstanträge): höchstens FRED_TAGE Kalendertage alt
  lauf        vom Nachtlauf neu geschrieben: Datei nicht älter als der letzte Nachtlauf
  freitag     vom Nachtlauf nur freitags: höchstens FREITAG_TAGE Kalendertage alt
  bedarf      wird beim Öffnen eines Titels geladen und 30 Tage aufbewahrt – kein Soll
"""
import json
import os
from datetime import datetime, timedelta

import pandas as pd

HIER = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.join(HIER, "..", "daten")
PROTOKOLL = os.path.join(DATEN, "nachtlauf", "protokoll.json")
ZEITPLAN = "Di–Sa 06:05 Uhr"                 # werkzeuge/server/nachtlauf.timer (OnCalendar=Tue..Sat 06:05 Europe/Berlin)
SICHERUNG = "täglich 12:10 Uhr"              # werkzeuge/server/sicherung.timer
ANTEIL_ZURUECK = 5                           # ab 5 % der Dateien hinter dem neuesten Tag gilt der Teil als alt
FRED_TAGE = 13                              # FRED-Erstanträge: Woche bis Samstag, veröffentlicht am Donnerstag danach
FREITAG_TAGE = 8                             # Revier-Pflege läuft freitags
WOCHENTAGE = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
LESEN_BYTES = 300                            # Technik: so viel vom Dateiende genügt für die letzte Zeile
LEERER_TAG_BYTES = 200                       # Technik: kleinere Massive-Tagesdatei = leerer Tag (Feiertag)
LAUF_AUSFALL_STUNDEN = 30                    # Technik: älter als 30 Stunden an Di–Sa = der Nachtlauf ist ausgefallen
GRUND_ZEICHEN = 200                          # Technik: so lang wird ein Fehlertext höchstens
DATUM_ZEICHEN = len("2026-12-29")            # Technik: Länge eines Datums JJJJ-MM-TT
LAUFTAGE = range(1, 6)                       # Technik: Di–Sa (Montag = 0)
AUSWEICHEN_TAGE = 3                          # Ausweich-Vermerke der letzten 3 Tage gelten als Grund


def _letzte_zeile_tag(pfad):
    """Datum der letzten Zeile einer CSV (nur das Ende der Datei lesen) oder None."""
    try:
        with open(pfad, "rb") as f:
            f.seek(max(0, os.path.getsize(pfad) - LESEN_BYTES))
            z = f.read().decode("utf-8", "ignore").strip().splitlines()
        return z[-1].split(",")[0][:DATUM_ZEICHEN] if z else None
    except OSError:
        return None


def _mehrheit(pfade):
    """Neuester Tag über viele Dateien – liegen mehr als ANTEIL_ZURUECK % dahinter, deren häufigster Tag.
    → (Tag, Text) – der Text nennt die Zahl der Dateien dahinter."""
    tage = [t for t in (_letzte_zeile_tag(p) for p in pfade) if t]
    if not tage:
        return None, "keine Dateien"
    neu = max(tage)
    zurueck = [t for t in tage if t < neu]
    tag = pd.Series(zurueck).mode().iloc[0] if len(zurueck) > ANTEIL_ZURUECK / 100 * len(tage) else neu
    return tag, f"{len(tage) - len(zurueck)} von {len(tage)} Dateien auf dem {pd.Timestamp(neu):%d.%m.}"


def _us_titel():
    import tpo_daten
    import tpo_laden
    return [t for t in tpo_laden.titel() if not tpo_daten.auslaendisch(t)]


def _zeit(pfad):
    return datetime.fromtimestamp(os.path.getmtime(pfad)) if os.path.exists(pfad) else None


# ── Stand je Teil: → (Tag "YYYY-MM-DD" | datetime | None, Text) ──────────────────────────────────────────────────────
def _massive():
    import massive
    tage = sorted(f[:DATUM_ZEICHEN] for f in os.listdir(massive.SPEICHER) if f[0].isdigit() and f.endswith(".csv")
                  and os.path.getsize(os.path.join(massive.SPEICHER, f)) > LEERER_TAG_BYTES)   # leere Tage (Feiertag) nicht
    return (tage[-1] if tage else None), f"{len(tage)} Handelstage gespeichert"


def _titel():
    import daten
    return _mehrheit([os.path.join(daten.SPEICHER, f"{t.upper()}.csv") for t in _us_titel()])


def _indizes():
    import daten
    import zirkel
    tage = {tk: _letzte_zeile_tag(os.path.join(daten.SPEICHER, f"{tk}.csv")) for tk in zirkel.INDIZES.values()}
    return (None if None in tage.values() else min(tage.values())), " · ".join(f"{k} {v or '–'}" for k, v in tage.items())


def _marktdaten():
    import einstieg
    import marktdaten
    tage = {tk: _letzte_zeile_tag(marktdaten._pfad(tk)) for tk in ("^VIX", einstieg.ZINS_ETF)}
    return (None if None in tage.values() else min(tage.values())), " · ".join(f"{k} {v or '–'}" for k, v in tage.items())


def _fred():
    import einstieg
    import marktdaten
    return _letzte_zeile_tag(marktdaten._pfad(f"fred_{einstieg.ARBEIT_REIHE}")), f"Reihe {einstieg.ARBEIT_REIHE}"


def _fx():
    import daten
    return _letzte_zeile_tag(os.path.join(daten.SPEICHER, "EURUSD=X.csv")), "EUR/USD"


def _kerzen():
    import tpo_daten
    return _mehrheit([os.path.join(tpo_daten.SPEICHER, f"{t.upper()}.csv") for t in _us_titel()])


def _tv():
    import tv_kennzahlen
    return _zeit(tv_kennzahlen.DATEI), "eine Zeile je Revier- und Watchlist-Titel"


def _fundament():
    import quellen
    pfade = [os.path.join(quellen.SPEICHER, f) for f in os.listdir(quellen.SPEICHER)] if os.path.isdir(quellen.SPEICHER) else []
    return (max((_zeit(p) for p in pfade), default=None)), f"{len(pfade)} Dateien"


def _rudel():
    import rudel
    return f"{rudel.stand():%Y-%m-%d}", ""


def _rueckenwind():
    import rueckenwind
    return (rueckenwind.laden() or {}).get("stand"), ""


def _zirkel():
    import zeichen
    return (zeichen.laden() or {}).get("kurstag"), ""


def _uebersicht():
    return _zeit(os.path.join(DATEN, "uebersicht.pkl.gz")), "Seite Lage, vom Nachtlauf vorgebaut"


def _revier():
    return _zeit(os.path.join(HIER, "..", "einstellungen", "revier.csv")), "einstellungen/revier.csv"


QUELLEN = [  # teil, gruppe, woher, wann, wofür, art, Schritt des Nachtlaufs, Stand, in der Datenstand-Wache?
    dict(teil="Massive-Tageskurse", gruppe="Kurse", stand=_massive, art="handelstag", wache=True,
         woher="Massive (api.massive.com, früher Polygon): eine Tagesdatei aller US-Aktien und ETFs, um Splits bereinigt",
         wann=f"Nachtlauf {ZEITPLAN} – wartet bis 30 Minuten, bis Massive den Vortag freigibt",
         schritt="Massive: Tageskurse und Splits",
         wofuer="Rückenwind (RS-Rang, Klassen, Momentum, Geld der Sektoren und Branchen), Rudel, Breite; Ersatz, wenn Yahoo fehlt"),
    dict(teil="Tageskurse der Titel", gruppe="Kurse", stand=_titel, art="handelstag", wache=True,
         woher="Yahoo (yfinance), dividendenbereinigt; fehlende Tage aus Massive (seit 29.12.2026)",
         wann=f"Nachtlauf {ZEITPLAN}; auf der Titelseite zusätzlich mit „↻ Kurse aktualisieren“",
         schritt="Tageskurse und Wechselkurse",
         wofuer="Charts, Einstiege E1–E9, Zirkel, Titelseite, Kandidaten, Morgenmeldung"),
    dict(teil="Indizes (SPY, QQQ)", gruppe="Kurse", stand=_indizes, art="handelstag", wache=True,
         woher="Yahoo (yfinance), Lücken aus Massive", wann=f"Nachtlauf {ZEITPLAN}", schritt="Tageskurse und Wechselkurse",
         wofuer="Markt-Ampel und Hai-Radar (Grundtrend S&P 500 gegen seine 200er), RS-Linien"),
    dict(teil="Marktdaten (VIX, IEF)", gruppe="Kurse", stand=_marktdaten, art="handelstag", wache=True,
         woher="Yahoo (yfinance); IEF-Lücken aus Massive – den VIX hat Massive nicht",
         wann=f"Nachtlauf {ZEITPLAN} beim Bau der Seite Lage", schritt="Lage",
         wofuer="Hai-Radar: 🩸 Angst (VIX), Warnsignal Zinsdruck (IEF, Staatsanleihen 7–10 Jahre)"),
    dict(teil="Wechselkurs EUR/USD", gruppe="Kurse", stand=_fx, art="handelstag", wache=False,
         woher="Yahoo (yfinance)", wann=f"Nachtlauf {ZEITPLAN}", schritt="Tageskurse und Wechselkurse",
         wofuer="Depot: Stückzahl und Risiko in Euro"),
    dict(teil="30-Minuten-Kerzen", gruppe="Kurse", stand=_kerzen, art="handelstag", wache=False,
         woher="Massive (2 Jahre rückwärts), fortgesetzt mit Yahoo (letzte 60 Tage)",
         wann=f"Nachtlauf {ZEITPLAN}", schritt="30-Minuten-Kerzen",
         wofuer="Ebenen 4 Stunden und Stunde, ✚4h, Market Profile der Titelseite"),
    dict(teil="Arbeitsmarkt (FRED)", gruppe="Zusatzdaten", stand=_fred, art="woche", wache=False,
         woher="FRED, US-Notenbank St. Louis (wöchentliche Erstanträge auf Arbeitslosenhilfe)",
         wann=f"beim Bau der Seite Lage (Nachtlauf {ZEITPLAN}); FRED veröffentlicht donnerstags", schritt="Lage",
         wofuer="Hai-Radar: Warnsignal Arbeitsmarkt"),
    dict(teil="TradingView-Kennzahlen", gruppe="Zusatzdaten", stand=_tv, art="lauf", wache=False,
         woher="TradingView-Screener (scanner.tradingview.com, ohne Login)", wann=f"Nachtlauf {ZEITPLAN}",
         schritt="TradingView-Kennzahlen",
         wofuer="Börsenwert, Margen, Kapitalrendite, Verschuldung, 📅 nächster Zahlentermin"),
    dict(teil="Zahlen und SEC-Meldungen", gruppe="Zusatzdaten", stand=_fundament, art="lauf", wache=False,
         woher="Yahoo (Gewinn je Aktie, Schätzung, Überraschung) und SEC EDGAR (Umsatz, Gewinn, 🤝 Übernahmemeldungen)",
         wann=f"Nachtlauf {ZEITPLAN} für Titel nach ihrem Zahlentermin; sonst beim Öffnen eines Titels",
         schritt="Zahlen nach den Terminen",
         wofuer="Zahlen-Zeichen, 🤝 Übernahme bestätigt, Tiefenanalyse der Titelseite"),
    dict(teil="Revier", gruppe="Zusatzdaten", stand=_revier, art="freitag", wache=False,
         woher="TradingView-Screener (Zugänge), Yahoo (Sektor und Branche des Zugangs)",
         wann="Nachtlauf freitags", schritt="Revier-Pflege",
         wofuer="die Liste aller Titel, die die App rechnet"),
    dict(teil="Rudel", gruppe="Gerechnet", stand=_rudel, art="handelstag", wache=False,
         woher="gerechnet aus den Massive-Tageskursen", wann=f"Nachtlauf {ZEITPLAN}", schritt="Rudel",
         wofuer="Rudel, Kursverwandte und Themen-Gruppen (Titelseite, Story)"),
    dict(teil="Rückenwind", gruppe="Gerechnet", stand=_rueckenwind, art="handelstag", wache=True,
         woher="gerechnet aus Massive-Tageskursen, TradingView-Kennzahlen und Zahlen", wann=f"Nachtlauf {ZEITPLAN}",
         schritt="Rückenwind", wofuer="Rangordnung, Klassen, Geldfluss, ▲▲▲, Spitzengruppe"),
    dict(teil="Zirkel", gruppe="Gerechnet", stand=_zirkel, art="handelstag", wache=True,
         woher="gerechnet aus den Tageskursen der Titel und Indizes", wann=f"Nachtlauf {ZEITPLAN}", schritt="Zirkel",
         wofuer="Kreislauf, Einstiege des Tages, Hochs und Tiefs, Markt-Ampel"),
    dict(teil="Seite Lage", gruppe="Gerechnet", stand=_uebersicht, art="lauf", wache=False,
         woher="gerechnet aus Indizes, Marktdaten, FRED und Zirkel", wann=f"Nachtlauf {ZEITPLAN}", schritt="Lage",
         wofuer="Hai-Radar, Spitzenreiter, Strömung"),
]
WOFUER = {q["teil"]: q["wofuer"] for q in QUELLEN}


def soll_tag():
    """Letzter abgeschlossener US-Handelstag (US-Feiertage kennt die Rechnung nicht – dann gelb statt rot)."""
    import marktdaten
    return marktdaten._soll_tag()


def protokoll():
    try:
        with open(PROTOKOLL, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def wache():
    """{Teil: 'YYYY-MM-DD' oder None} für die Datenstand-Wache des Nachtlaufs (alle Teile mit wache=True)."""
    aus = {}
    for q in QUELLEN:
        if q["wache"]:
            try:
                st_ = q["stand"]()[0]
                aus[q["teil"]] = st_ if isinstance(st_, str) or st_ is None else f"{st_:%Y-%m-%d}"
            except Exception:  # noqa: BLE001
                aus[q["teil"]] = None
    return aus


def _ausweichen_fuer(teil, eintraege):
    """Ausweich-Vermerke, die zu einem Teil gehören (nach Quelle und Titel)."""
    import einstieg
    def gehoert(e):
        tk = e.get("ticker") or ""
        if teil == "Marktdaten (VIX, IEF)":
            return tk in ("^VIX", einstieg.ZINS_ETF)
        if teil == "Arbeitsmarkt (FRED)":
            return e.get("quelle") == "FRED"
        if teil == "Wechselkurs EUR/USD":
            return tk.endswith("=X")
        if teil == "Indizes (SPY, QQQ)":
            return tk in ("SPY", "QQQ")
        if teil == "Tageskurse der Titel":
            return e.get("quelle") == "Yahoo" and not tk.endswith("=X") and tk not in ("^VIX", einstieg.ZINS_ETF, "SPY", "QQQ")
        return False
    return [e for e in eintraege if gehoert(e)]


def pruefen():
    """Alle Teile prüfen → {"soll": Tag, "zeilen": [{teil, gruppe, woher, wann, wofuer, ampel, stand, text, grund}],
    "lauf": Protokoll des letzten Nachtlaufs, "ausweichen": Vermerke der letzten 14 Tage, "ampel": gesamt}."""
    import datenwache
    soll = soll_tag()
    p = protokoll()
    schritte = {s["name"]: s for s in p.get("schritte", [])}
    try:
        lauf_start = datetime.strptime(p.get("start", ""), "%d.%m.%Y %H:%M")
    except ValueError:
        lauf_start = None
    vermerke = datenwache.seit(datetime.now() - timedelta(days=AUSWEICHEN_TAGE))
    zeilen = []
    for q in QUELLEN:
        try:
            st_, text = q["stand"]()
        except Exception as e:  # noqa: BLE001
            st_, text = None, f"Stand nicht lesbar: {type(e).__name__}: {e}"[:GRUND_ZEICHEN]
        schritt = next((s for n, s in schritte.items() if n.startswith(q["schritt"])), None)
        heute = datetime.now()
        if st_ is None:
            ampel, stand = "rot", "fehlt"
        elif q["art"] in ("handelstag", "woche"):
            tag = pd.Timestamp(st_)
            stand = f"{WOCHENTAGE[tag.weekday()]} {tag:%d.%m.%Y}"
            if q["art"] == "woche":
                ampel = "grün" if (heute - tag).days <= FRED_TAGE else "rot"
            else:
                ampel = "grün" if tag >= soll else "rot"
        else:
            stand = f"{st_:%d.%m.%Y %H:%M}"
            grenze = (lauf_start or heute) - timedelta(hours=1) if q["art"] == "lauf" else heute - timedelta(days=FREITAG_TAGE)
            ampel = "grün" if st_ >= grenze else "rot"
        grund = ""
        if ampel != "grün":
            gruende = []
            if schritt and not schritt.get("ok"):
                gruende.append(f"Nachtlauf-Schritt „{schritt['name']}“ gescheitert: {schritt.get('text', '')}")
            aw = _ausweichen_fuer(q["teil"], vermerke)
            if aw:
                gruende.append("Quelle ausgewichen – " + datenwache.kurz(aw))
            if lauf_start and heute - lauf_start > timedelta(hours=LAUF_AUSFALL_STUNDEN) and heute.weekday() in LAUFTAGE:
                gruende.append(f"der Nachtlauf lief zuletzt am {lauf_start:%d.%m. %H:%M}")
            if not gruende and q["art"] == "handelstag" and st_ is not None:
                gruende.append(f"die Quelle liefert nur bis {pd.Timestamp(st_):%d.%m.} – Soll {soll:%d.%m.} (an einem "
                               f"US-Feiertag gibt es keinen neuen Tag)")
            if st_ is None and not gruende:
                gruende.append(f"Datei fehlt oder ist nicht lesbar ({text})")
            grund = " · ".join(gruende) or "ohne erkennbaren Grund – Datei älter als erwartet"
        zeilen.append({**{k: q[k] for k in ("teil", "gruppe", "woher", "wann", "wofuer")}, "ampel": ampel, "stand": stand,
                       "text": text, "grund": grund, "schritt": schritt})
    alle = datenwache.seit(datetime.now() - timedelta(days=datenwache.AUFBEWAHREN_TAGE))
    return {"soll": soll, "zeilen": zeilen, "lauf": p, "ausweichen": alle,
            "ampel": "grün" if all(z["ampel"] == "grün" for z in zeilen) else "rot"}
