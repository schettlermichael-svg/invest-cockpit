"""Datenwache (Micky 29.12.2026: „unsere app ist auf den korrekten datenstand angewiesen“): jedes Ausweichen einer
Kursquelle wird vermerkt, nie still. Anlass: Yahoo lieferte auf dem Server ab dem 19.12.2026 keine Sektor-ETFs mehr,
die App nahm zehn Tage lang still den Stand vom 18.12.

vermerken(quelle, ticker, bis, ersatz)  -> ein Eintrag in daten/ausweichen.json (Quelle, Titel, letzter Tag, Ersatz)
seit(zeitpunkt)                         -> die Einträge ab einem Zeitpunkt (der Nachtlauf meldet sie aufs Handy)
"""
import os
from datetime import datetime, timedelta

from dateien import json_lesen, json_schreiben

HIER = os.path.dirname(os.path.abspath(__file__))
DATEI = os.path.join(HIER, "..", "daten", "ausweichen.json")
AUFBEWAHREN_TAGE = 14                  # Technik: ältere Einträge fallen heraus
MELDUNG_NAMEN = 8                      # Layout: so viele Titel nennt die Meldung, der Rest als Zahl


def vermerken(quelle, ticker, bis, ersatz):
    """Ein Ausweichen festhalten. ersatz: „Massive“ (Lücke gefüllt) oder „alter Stand“ (nichts gefunden)."""
    try:
        alt = json_lesen(DATEI, []) or []
        grenze = (datetime.now() - timedelta(days=AUFBEWAHREN_TAGE)).isoformat()
        alt = [e for e in alt if e.get("zeit", "") >= grenze]
        alt.append({"zeit": datetime.now().isoformat(timespec="seconds"), "quelle": quelle, "ticker": ticker,
                    "bis": f"{bis:%Y-%m-%d}" if bis is not None else None, "ersatz": ersatz})
        json_schreiben(DATEI, alt)
    except Exception:  # noqa: BLE001 – der Vermerk darf keine Rechnung anhalten
        pass


def seit(zeitpunkt):
    """Einträge ab zeitpunkt (datetime)."""
    grenze = zeitpunkt.isoformat()
    return [e for e in (json_lesen(DATEI, []) or []) if e.get("zeit", "") >= grenze]


def kurz(eintraege):
    """„Yahoo → Massive: XLK, XLV (bis 24.12.) · alter Stand: ^VIX (bis 18.12.)“ für die Meldung."""
    gruppen = {}
    for e in eintraege:
        gruppen.setdefault(e["ersatz"], {})[e["ticker"]] = e.get("bis")
    teile = []
    for ersatz, tk in gruppen.items():
        namen = sorted(tk)
        bis = max((b for b in tk.values() if b), default=None)
        rest = len(namen) - MELDUNG_NAMEN
        teile.append(f"{ersatz}: {', '.join(namen[:MELDUNG_NAMEN])}{f' und {rest} weitere' if rest > 0 else ''}"
                     + (f" (bis {datetime.strptime(bis, '%Y-%m-%d'):%d.%m.})" if bis else ""))
    return " · ".join(teile)
