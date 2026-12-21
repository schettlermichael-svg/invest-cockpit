"""Die Liste der Spitzenreiter als Markt-Ampel (Micky 05.12.2026, nach Martin Luk; gemessen einstieg38.py). Ebene Tag.

  Liste     die 100 Titel des Reviers mit der höchsten Rendite über 22 Tage, gebildet vor 10 Handelstagen (die
            Spitzenreiter von gestern) – Luks Scanner: ADR 20 ≥ 5 %, Dollar-Umsatz 20 Tage ≥ 50 Mio $; hat er weniger als
            50 Titel, gilt die weite Fassung (ADR ≥ 4 %, Umsatz ≥ 10 Mio $) wie in der Messung.
  krank     Anteil der Liste mit Schluss heute unter dem EMA 20.
  Ampel     🟢 unter 30 % krank · 🟡 30–50 % · 🔴 über 50 %. einstieg38 (alte Einstiege): Spitzengruppe 🟢 +1,00 gegen +0,75 R,
            30–50 % +0,45 R. einstieg47 (06.12.2026, E1–E7 von heute, Kraft mit Rang ≥ 70, steigender Grundtrend): 🟢 +1,11 ·
            🟡 +1,02 · 🔴 +0,69 R, je 4 von 4; ohne steigenden Grundtrend tragen sie auch bei 🟢 nicht.
  Feedback  Anteil der Einstiege mit voller Stufe (Spitzengruppe) der letzten 20 Handelstage aus dem Vorwärts-Protokoll, die
            bis heute am Anfangsstopp ausgestoppt sind; ab 40 % Warnung (einstieg38: dann −0,19 R, 0 von 4; selten).
            Erst ab 10 Einstiegen im Fenster.
Die alte Markt-Ampel (Spitze und Breite im Notizbuch, zirkel.markt) bleibt als Beschreibung – gemessen ohne Vorteil
(einstieg27); sie bestimmt weiter nur das Fenster der Korrektur (zeichen.korrekturfenster).
"""
import numpy as np
import pandas as pd

LISTE, VOR, TAGE_LAUF, EMA = 100, 10, 22, 20      # Liste: 100 Titel, Rendite 22 Tage, gebildet vor 10 Tagen; EMA 20
ADR_TAGE, ADR_MIN_TAGE = 20, 15                   # ADR und Umsatz: Schnitt der 20 Tage (mindestens 15 mit Kurs)
LUK = (0.05, 50e6)                                # Luks Scanner: ADR ≥ 5 %, Dollar-Umsatz ≥ 50 Mio $
WEIT = (0.04, 10e6)                               # weite Fassung der Messung
LISTE_MIN = 50                                    # unter 50 Titeln die weite Fassung
GRUEN_BIS, GELB_BIS = 0.30, 0.50                  # 🟢 unter 30 % krank · 🟡 bis 50 % · 🔴 darüber
FEEDBACK_TAGE, FEEDBACK_MIN, FEEDBACK_WARNUNG = 20, 10, 0.40


def _liste(B, titel, adr_min, umsatz_min):
    C, Hm, Lm, V = (B[k].reindex(columns=titel) for k in ("Close", "High", "Low", "Volume"))
    adr = (Hm / Lm - 1).rolling(ADR_TAGE, min_periods=ADR_MIN_TAGE).mean()
    umsatz = (C * V).rolling(ADR_TAGE, min_periods=ADR_MIN_TAGE).mean()
    r = C / C.shift(TAGE_LAUF) - 1
    j = len(C) - 1 - VOR
    ok = (adr.iloc[j] >= adr_min) & (umsatz.iloc[j] >= umsatz_min) & r.iloc[j].notna()
    return r.iloc[j][ok].nlargest(LISTE).index


def zustand(B, titel):
    """Zustand der Liste am letzten Schluss → {krank (Anteil), n, ampel, fassung, unter (Titel unter dem EMA 20),
    gesund (darüber), tag} oder None."""
    if B is None or "Close" not in B or len(B["Close"]) < TAGE_LAUF + VOR + EMA:
        return None
    titel = [t for t in titel if t in B["Close"].columns]
    top, fassung = _liste(B, titel, *LUK), "Luk"
    if len(top) < LISTE_MIN:
        top, fassung = _liste(B, titel, *WEIT), "weit"
    if not len(top):
        return None
    C = B["Close"][list(top)]
    ema = C.ewm(span=EMA, adjust=False).mean()
    unter = C.iloc[-1] < ema.iloc[-1]
    krank = float(unter.mean())
    ampel = "grün" if krank < GRUEN_BIS else "gelb" if krank <= GELB_BIS else "rot"
    return {"krank": round(krank, 3), "n": int(len(top)), "ampel": ampel, "fassung": fassung,
            "unter": sorted(unter[unter].index), "gesund": sorted(unter[~unter].index),
            "tag": f"{C.index[-1]:%Y-%m-%d}"}


def feedback(B):
    """Eigenes Feedback aus dem Vorwärts-Protokoll → {anteil, n, ausgestoppt, warnung} oder {n} (zu wenige)."""
    import einstieg
    if B is None or "Low" not in B:
        return None
    tage = B["Low"].index
    if len(tage) <= FEEDBACK_TAGE:
        return None
    ab = tage[-1 - FEEDBACK_TAGE]
    fenster = [e for e in einstieg.protokoll_laden() if e.get("stufe") == "voll" and e.get("richtung", 1) > 0
               and ab <= pd.Timestamp(e["tag"]) < tage[-1]]
    if len(fenster) < FEEDBACK_MIN:
        return {"n": len(fenster)}
    aus = 0
    for e in fenster:
        tk = e["tk"].replace("-", ".")
        if tk not in B["Low"].columns:
            continue
        lows = B["Low"][tk].loc[pd.Timestamp(e["tag"]):].iloc[1:]
        aus += bool(len(lows) and np.nanmin(lows.to_numpy(float)) <= float(e["stopp"]))
    anteil = aus / len(fenster)
    return {"anteil": round(anteil, 3), "n": len(fenster), "ausgestoppt": aus, "warnung": anteil >= FEEDBACK_WARNUNG}
