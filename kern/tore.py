"""Kerzenfarben für den Lagebericht (seit 02.12.2026 der Rest der drei Tore nach Harry Sharp): die Zwei-Kerzen-Regel
(letzte abgeschlossene Wochen- und Tageskerze) und die Richtung daraus – für die Gegenzeichen im Lagebericht
(bericht.gegenzeichen) und die Farbe der letzten Kerze je Ebene. Die Tore selbst (Richtung → Ort → Auslöser) sind
entfallen: gemessen brachten Richtung, Ort und der Auslöser an der Kante keinen Vorteil (ausloeser_r.py, 01.12.2026);
gekauft wird über die Einstiege E1–E5 (einstieg.py).
"""
import livermore
import tiefe

KERZE = {"grün": "🟢", "rot": "🔴", "doji": "⚪"}


def _farbe(o, c):
    return "grün" if c > o else "rot" if c < o else "doji"


def zwei_kerzen(df, laufend=False):
    """Die letzte abgeschlossene Wochenkerze und Tageskerze → {"woche", "tag"} je grün/rot/doji. Die laufende Woche
    (letzter Kurstag vor Freitag) und bei laufend=True der laufende Tag zählen nicht."""
    d = df.iloc[:-1] if laufend and len(df) > 1 else df
    w = tiefe.woche(d)
    if len(w) > 1 and d.index[-1].weekday() < tiefe.FREITAG:    # Woche noch nicht zu Ende (Mo–Do)
        w = w.iloc[:-1]
    if not len(w) or not len(d):
        return None
    return {"woche": _farbe(float(w["Open"].iloc[-1]), float(w["Close"].iloc[-1])),
            "tag": _farbe(float(d["Open"].iloc[-1]), float(d["Close"].iloc[-1]))}


def richtung(df, laufend=False):
    """Richtung → {"wert": auf/ab/None, "kerzen", "woche_lage", "grund"} oder None."""
    zk = zwei_kerzen(df, laufend)
    if not zk:
        return None
    nbw = livermore.notizbuch(tiefe.woche(df))
    sp_w = nbw["spalte"] if nbw else None
    if zk["woche"] == zk["tag"] == "grün":
        wert, grund = "auf", "beide Kerzen grün"
    elif zk["woche"] == zk["tag"] == "rot":
        wert, grund = "ab", "beide Kerzen rot"
    elif sp_w in ("AT", "AB"):
        wert, grund = ("auf" if sp_w == "AT" else "ab"), f"gemischt, die Woche entscheidet: {livermore.lage(sp_w)[1]}"
    else:
        wert = {"grün": "auf", "rot": "ab"}.get(zk["tag"])
        grund = "gemischt, die Woche ruht, die Tageskerze entscheidet" if wert else "gemischt, ohne Entscheidung"
    return {"wert": wert, "kerzen": zk, "woche_lage": sp_w, "grund": grund}


def _pz(x):
    """Prozent mit Vorzeichen in deutscher Schreibweise: +4,4 % · −13,1 %."""
    return f"{'+' if x >= 0 else '−'}{abs(x):.1f} %".replace(".", ",")
