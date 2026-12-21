"""Angstindex für das Zeichen 🩸 Blut auf den Straßen (uebersicht.blut, Karte Hai-Radar der Seite Lage). Ebene Tag.

Bis 21.12.2026 stand hier die ganze Lageleiste: Dalio-Quadrant (Wirtschaftswetter) und Marks-Pendel (Moral der Spitzengruppe,
Kreditrisiko, Marktbreite). Beides war Beschreibung ohne gemessenen Vorteil und ist mit dem Entrümpeln der App
entfernt (Micky 21.12.2026: „ganz klar und übersichtlich“); geblieben ist nur, was 🩸 braucht.
"""
import pandas as pd

import marktdaten as md

RANG_JAHRE = 10             # Rang in der eigenen Geschichte der letzten 10 Jahre
JAHR_KALENDERTAGE = 365     # Kalendertage je Jahr
RANG_MITTE = 50.0           # ohne Geschichte: Rang in der Mitte


def _rang(s, wert, jahre=RANG_JAHRE):
    """Perzentil des Wertes in der eigenen Geschichte der letzten zehn Jahre (0–100)."""
    teil = s[s.index > s.index[-1] - pd.Timedelta(days=JAHR_KALENDERTAGE * jahre)].dropna()
    return float((teil <= wert).mean() * 100) if len(teil) else RANG_MITTE


def angst():
    """→ {vix, vix_rang}: der VIX am letzten Schluss und sein Rang in 10 Jahren (100 = höchste Angst)."""
    vix = md.yahoo("^VIX").dropna()
    return {"vix_rang": _rang(vix, vix.iloc[-1]), "vix": float(vix.iloc[-1])}
