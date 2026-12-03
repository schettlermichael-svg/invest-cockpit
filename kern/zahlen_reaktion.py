"""Reaktionstag der Zahlen (12.11.2026, Micky): erster Handelstag nach der Meldung (nach Börsenschluss gemeldet →
Folgetag), wie „E +x %“ im Chart. Gelesen von den Zeichen (Ereignis: Lücke gekauft/verkauft, Reaktion ab REAKTION_PCT)
und als Zahlentag für den Anker des Profils (avwap.zahlentag). Das Setup „Zahlen-Reaktion“ mit dem AVWAP ab dem
Reaktionstag ist entfernt (Setups seit 02.12.2026 E1–E5; AVWAP seit 03.12.2026 gemessen ohne Edge)."""
import pandas as pd

REAKTION_PCT = 3.0            # Micky 12.11.2026


# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────


def reaktionstag(df, gewinne):
    """Jüngster Reaktionstag: (Index-Position, Prozent) oder None."""
    if gewinne is None or getattr(gewinne, "empty", True) or df is None or len(df) < 60:
        return None
    best = None
    for tag, z in gewinne.iterrows():
        pos = int(df.index.searchsorted(pd.Timestamp(tag)))
        if z.get("nach_schluss", 0) and pos < len(df) and df.index[pos] == pd.Timestamp(tag):
            pos += 1
        if 0 < pos < len(df):
            pct = (float(df["Close"].iloc[pos]) / float(df["Close"].iloc[pos - 1]) - 1) * 100
            if best is None or pos > best[0]:
                best = (pos, pct)
    return best




