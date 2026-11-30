"""RS – das Messgerät für Stärke und Schwäche (Einheitlichkeit Schritt B, Micky 29.11.2026): eine Rechnung für die
RS-Linie und ihr Hoch, die Katalog, Analyse, Chart und Rückenwind teilen. Vorher rechneten sechs Stellen selbst
(Ergebnis am 04.11.2026 bei 1.867 Titeln gleich, aber drei Regeln für junge Titel und zwei für „Kurs am Hoch“).

  RS-Linie       Kurs ÷ S&P 500 auf den Kerzen des Titels (Index vorgetragen). Der S&P 500 ist überall SPY, der Fonds
                 mit Dividenden – wie unsere Titelkurse (daten.INDEX, Micky 29.11.2026).
  am Hoch        höchstens 1 % unter ihrem Hoch der letzten 52 Wochen (RS_HOCH), gespiegelt am Tief.
  Kurs am Hoch   Schluss höchstens 3 % unter dem höchsten Schluss der 52 Wochen (KURS_NAH).
  vor dem Kurs   RS-Linie am Hoch, der Kurs noch nicht (🦈) – gespiegelt am Tief.
  jung           ab einem Quartal plus 8 Wochen Kerzen (Micky 09.11.2026), gemessen seit Börsengang; auf anderen
                 Ebenen im selben Anteil an einem Jahr.
"""
import pandas as pd

from masse import JAHR_TAGE

RS_HOCH = 0.99             # RS-Linie „am Hoch“: höchstens 1 % darunter – ein Maßstab für die ganze App
KURS_NAH = 0.97            # Kurs „am Hoch“: höchstens 3 % unter dem höchsten Schluss
QUARTAL = 63               # ein Quartal in Handelstagen (RS-Rang wie IBD)
JUNG_MIN = QUARTAL + 2 * 20   # junge Titel ab einem Quartal plus 8 Wochen (Micky, 09.11.2026)


def linie(kurs, index):
    """RS-Linie: Kurs (Serie) ÷ Index (Serie oder Kurstabelle) auf den Kerzen des Titels, Index vorgetragen."""
    i_ = index["Close"] if isinstance(index, pd.DataFrame) else index
    return (kurs / i_.reindex(kurs.index).ffill()).dropna()


def mindest(fenster=JAHR_TAGE):
    """Kerzen, ab denen das Hoch zählt: JUNG_MIN Tage, auf anderen Ebenen derselbe Anteil am Jahr (fenster)."""
    return max(1, round(JUNG_MIN * fenster / JAHR_TAGE))


def hoch(kurs, index, fenster=JAHR_TAGE):
    """RS-Linie heute gegen ihr Hoch und Tief → {rs, am_hoch, am_tief, kurs_hoch, vor_kurs, abstand (%), tag} oder None
    (zu jung). am_tief gespiegelt: höchstens 1 % über dem Tief der 52 Wochen."""
    rs = linie(kurs, index)
    if len(rs) < mindest(fenster):
        return None
    c = kurs.reindex(rs.index)
    h = rs.iloc[-fenster:]
    am = bool(rs.iloc[-1] >= RS_HOCH * h.max())
    kh = bool(c.iloc[-1] >= KURS_NAH * c.iloc[-fenster:].max())
    return {"rs": rs, "am_hoch": am, "am_tief": bool(rs.iloc[-1] <= h.min() / RS_HOCH), "kurs_hoch": kh, "vor_kurs": am and not kh,
            "abstand": float(rs.iloc[-1] / h.max() - 1) * 100, "tag": h.idxmax()}


def marken(rv, kurs, fenster):
    """Für jede Kerze: RS-Hoch vor Kurs und RS-Tief vor Kurs (Chart) → (hoch, tief) als bool-Serien."""
    n = mindest(fenster)
    r_max, r_min = rv.rolling(fenster, min_periods=n).max(), rv.rolling(fenster, min_periods=n).min()
    k_max, k_min = kurs.rolling(fenster, min_periods=n).max(), kurs.rolling(fenster, min_periods=n).min()
    return ((rv >= RS_HOCH * r_max) & (kurs < KURS_NAH * k_max),
            (rv <= r_min / RS_HOCH) & (kurs > (2 - KURS_NAH) * k_min))
