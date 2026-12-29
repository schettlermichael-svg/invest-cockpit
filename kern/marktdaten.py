"""Marktdaten (Hai-Radar, Spitzenreiter, 🩸) – mit Speicher in daten/markt/.

fred(reihe)        amtliche und Hochfrequenz-Reihen der US-Notenbank (FRED, ohne Schlüssel)
yahoo(ticker)      Tagesschlüsse ab 2006 (Rohstoffe, ETFs, VIX, Index)
(Die Marktbreite der 515 großen US-Werte für das Pendel ist seit 21.12.2026 entfernt – mit dem Pendel, Micky: entrümpeln.)
Alles wird höchstens einmal je 12 Stunden neu geholt. Kurse von Yahoo (Prüfung 12.11.2026): eine noch laufende Tageskerze
wird nie gespeichert, und eine Datei ohne den letzten abgeschlossenen Handelstag gilt nicht als frisch – vorher konnte ein
Aufruf während der US-Börse (z. B. 17 Uhr) den halben Tag speichern, und der Frühlauf am Morgen las ihn noch als „frisch“.
"""
import io
import os
import time

import pandas as pd

HIER = os.path.dirname(os.path.abspath(__file__))
SPEICHER = os.path.join(HIER, "..", "daten", "markt")
START = "2006-01-01"


def _frisch(pfad, stunden=12):
    return os.path.exists(pfad) and time.time() - os.path.getmtime(pfad) < stunden * 3600


def _kurs_frisch(pfad):
    """Kursdatei frisch: jünger als 12 Stunden UND mit dem letzten abgeschlossenen Handelstag (oder in der letzten Stunde
    geholt – an US-Feiertagen gibt es den Tag nicht, dann nicht bei jedem Aufruf neu laden)."""
    if not _frisch(pfad):
        return False
    if _frisch(pfad, 1):
        return True
    try:
        soll = _soll_tag()
        with open(pfad, "rb") as f:                 # letzte Zeile genügt
            f.seek(max(0, os.path.getsize(pfad) - 200))
            letzte = f.read().decode("utf-8", "ignore").strip().splitlines()[-1]
        return pd.Timestamp(letzte.split(",")[0]) >= soll
    except Exception:  # noqa: BLE001
        return True


def _soll_tag():
    """Der letzte abgeschlossene Handelstag (Wochenende übersprungen; US-Feiertage kennt die Rechnung nicht)."""
    import massive
    soll = massive._letzter_schluss()
    while soll.weekday() >= 5:
        soll -= pd.Timedelta(days=1)
    return soll


def _ohne_laufende(ticker, df):
    """Laufende Tageskerze (Börse heute noch offen) weglassen – gespeichert werden nur abgeschlossene Tage."""
    try:
        import daten
        if len(df) and daten._offen(ticker, df.index[-1]):
            return df.iloc[:-1]
    except Exception:  # noqa: BLE001
        pass
    return df


def _massive_nachtragen(ticker, pfad):
    """Yahoo liefert nichts (auf dem Server seit 19.12.2026: Sektor-ETFs blieben auf dem 18.12. stehen, Datenstand rot):
    die fehlenden Tage aus den Massive-Tagesdateien anhängen – dort steht jeder US-Ticker, ETFs eingeschlossen.
    Nur Börsenticker (nicht ^VIX, HG=F). Massive bereinigt nur Splits, Yahoo auch Dividenden: der Unterschied betrifft
    nur die angehängten Tage bis zum nächsten erfolgreichen Yahoo-Abruf, der die Datei ganz neu schreibt."""
    import datenwache
    alt_tag = None
    try:
        alt = pd.read_csv(pfad, parse_dates=["Datum"], index_col="Datum")
        alt_tag = alt.index[-1]
        if "^" in ticker or "=" in ticker:                # Index oder Rohstoff: bei Massive nicht vorhanden
            raise LookupError
        import massive
        neu = massive.kursmatrix([ticker], n=30)[ticker].dropna()
        neu = neu[neu.index > alt_tag]
        if neu.empty:
            if alt_tag >= _soll_tag():                    # schon auf dem letzten Handelstag: nichts zu vermerken
                return
            raise LookupError
        zusatz = pd.DataFrame({"Close": neu.to_numpy()}, index=pd.DatetimeIndex(neu.index, name="Datum"))
        pd.concat([alt[["Close"]], zusatz]).to_csv(pfad)
        datenwache.vermerken("Yahoo", ticker, neu.index[-1], "Massive")
    except Exception:  # noqa: BLE001 – Massive hat nichts: der letzte Stand gilt, aber vermerkt (Datenwache)
        datenwache.vermerken("Yahoo", ticker, alt_tag, "alter Stand")


def _pfad(name):
    os.makedirs(SPEICHER, exist_ok=True)
    return os.path.join(SPEICHER, name.replace("^", "_").replace("=", "_") + ".csv")


SCHLUESSEL = os.path.join(HIER, "..", "einstellungen", "fred_schluessel.txt")


def _curl(url):
    import subprocess
    erg = subprocess.run(["curl", "-sSfL", "--http1.1", "--max-time", "40", "-A",
                          "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/130.0 Safari/537.36", url],
                         capture_output=True, text=True)
    if erg.returncode == 0 and erg.stdout.strip():
        return erg.stdout
    raise OSError(f"curl: {erg.stderr.strip() or 'keine Antwort'}")


def _fred_api(reihe, schluessel):
    """Offizielle FRED-Schnittstelle (kostenloser Schlüssel) – wird nicht ausgebremst."""
    import json
    url = (f"https://api.stlouisfed.org/fred/series/observations?series_id={reihe}"
           f"&api_key={schluessel}&file_type=json")
    daten = json.loads(_curl(url))
    df = pd.DataFrame(daten["observations"])[["date", "value"]]
    df.columns = ["Datum", reihe]
    return df


def fred(reihe):
    """Mit Schlüssel (einstellungen/fred_schluessel.txt) über die offizielle Schnittstelle,
    sonst über den öffentlichen CSV-Abruf, den FRED aber oft abweist."""
    pfad = _pfad("fred_" + reihe)
    if not _frisch(pfad):
        print(f"FRED: lade {reihe} …", flush=True)
        try:
            schluessel = open(SCHLUESSEL, encoding="utf-8").read().strip() if os.path.exists(SCHLUESSEL) else ""
            if schluessel:
                df = _fred_api(reihe, schluessel)
            else:
                df = pd.read_csv(io.StringIO(_curl(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={reihe}")))
                df.columns = ["Datum", reihe]
            df[reihe] = pd.to_numeric(df[reihe], errors="coerce")
            df.dropna().to_csv(pfad, index=False)
        except Exception:  # noqa: BLE001 – FRED nicht erreichbar: der letzte Stand gilt (Hai-Radar, 08.12.2026)
            if not os.path.exists(pfad):
                raise
            import datenwache                       # … aber vermerkt (Datenwache, 29.12.2026)
            datenwache.vermerken("FRED", reihe, None, "alter Stand")
    s = pd.read_csv(pfad, parse_dates=["Datum"], index_col="Datum")[reihe]
    return s.dropna()


def yahoo(ticker):
    """Schlusskurse von Yahoo mit Zwischenspeicher. Liefert Yahoo nichts (z. B. HG=F, Kupfer, 03.12.2026: „Fehlerkarte
    HG=F“), gilt der letzte gespeicherte Stand – erst ohne ihn ein Fehler."""
    pfad = _pfad(ticker)
    if not _kurs_frisch(pfad):
        import yfinance as yf
        try:
            df = yf.download(ticker, start=START, auto_adjust=True, progress=False, threads=False)
        except Exception:  # noqa: BLE001 – Yahoo nicht erreichbar
            df = None
        if df is not None and isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if df is None or df.empty:
            if os.path.exists(pfad):
                _massive_nachtragen(ticker, pfad)
                return pd.read_csv(pfad, parse_dates=["Datum"], index_col="Datum")["Close"]
            raise OSError(f"Yahoo: keine Kurse für {ticker}")
        df = df[["Close"]].dropna()
        df.index = pd.to_datetime(df.index).tz_localize(None)
        df.index.name = "Datum"
        _ohne_laufende(ticker, df).to_csv(pfad)
        if len(df) and df.index[-1] < _soll_tag():         # Yahoo liefert, aber alt (Kontrollzentrum 29.12.2026: die
            _massive_nachtragen(ticker, pfad)              # Sektor-ETFs blieben trotz Massive-Ersatz auf dem 18.12.)
    return pd.read_csv(pfad, parse_dates=["Datum"], index_col="Datum")["Close"]
