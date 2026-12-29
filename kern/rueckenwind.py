"""Rückenwind (Konzept: KONZEPT_RUECKENWIND.md, 09.11.2026) – eigene Seite, getrennt von den Setups.

Je Titel des Reviers drei Rückenwinde als Ampeln, dazu Earnings:
  Kurs   RS-Dynamik: Stärke (RS-Rang 1–99 wie IBD, der IBD-Formel), Tempo (Veränderung des Rangs in 4 Wochen),
         Beschleunigung (Tempo gegen das Tempo der 4 Wochen davor); Zeichen: RS-Linie am 52-Wochen-Hoch, der Kurs noch
         nicht (O'Neil/Minervini).
  Zeichen dazu: Steigung der RS-Linie in 4 Wochen (und davor), Volumen-Zufluss des Titels selbst (Volumen an
         steigenden ÷ fallenden Tagen, 50 Tage: ab 1,1 Zufluss, unter 0,9 Abfluss).
  Geld   Sektor, Branche und Thema der Gruppe (drei Stimmen: grün = zwei vorne, keine im Abfluss); „stabil“ = führt
         seit mindestens 8 Wochen und größter Rückschlag des Gruppenindex in 8 Wochen höchstens 8 %: Feld (Stärke × Tempo gegen den S&P 500 wie sektoren.reihen, gleich-
         gewichtete Indizes der Revier-Titel), Weg der letzten 4 Wochen, Volumen-Zufluss (Volumen an steigenden gegen
         fallende Tage, 50 Tage).
  Zahlen nur der Termin der nächsten Zahlen (Fundament-Ampeln und Reaktion seit 03.12.2026 entfernt: ohne Wirkung).
Rangordnung (Micky 21.11., gemessen und neu 30.11.2026): Klasse 1–5 aus Stärke (vorne: ⭐, ⚡ RS-Tempo,
🚀 oder RS-Rang ≥ 70; sonst RS-Linie steigt oder fällt) und Geldfluss (💰 Geld der Branche); in der Klasse die Stärke
der Spitzengruppe, dann der Rang; dazu Abstand zum 52-Wochen-Hoch (nah · mittel · fern).
Alles aus den Massive-Tagesdateien des Nachtlaufs, gespeichert in daten/rueckenwind/.
"""
import json
import os

import numpy as np
import pandas as pd

import livermore
import massive
import sektoren
from dateien import json_lesen, json_schreiben  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
SPEICHER = os.path.join(HIER, "..", "daten", "rueckenwind")
from daten import INDEX as MARKT  # noqa: E402  der S&P 500 der App (SPY) – eine Quelle (daten.INDEX)
TAGE = 320                     # 12 Monate RS-Rang + 8 Wochen zurück
WOCHEN4 = 20                   # Handelstage in 4 Wochen
STARK = 85                     # Spitzenreiter einer Gruppe: Rang ab 85 (IBD: Ø 87 vor den großen Läufen)
VORNE = ("Führend", "Erstarkend")
STABIL_WOCHEN, STABIL_RUECKSCHLAG = 8, 8.0   # stabil: führt seit 8 Wochen und größter Rückschlag (8 Wochen) ≤ 8 %
from zeichen import TROCKEN_TAGE, TROCKEN_VERGLEICH  # noqa: E402  Volumen trocken: eine Quelle (zeichen)
import rs as rs_  # noqa: E402  RS-Linie und ihr Hoch – eine Rechnung (Schritt B, 29.11.2026)
from rs import JUNG_MIN, QUARTAL  # noqa: E402  eine Quelle (rs)
# RS-Rang wie das RS-Rating von IBD: ein Quartal in Handelstagen (rs.QUARTAL),
Q3, Q4 = 3, 4          # das dritte und vierte Quartal zurück,
GEWICHT_LETZTES = 0.4  # das letzte Quartal zählt 40 % …
GEWICHT_FRUEHER = 0.2  # … die drei davor je 20 %;
RANG_SPANNE = 98       # Rang 1 bis 99
from masse import JAHR_TAGE, MONAT_TAGE, VOL_TAGE  # noqa: E402
HOCH_MITTEL = 25.0                      # 🏜️ trocken zählt nur bis 25 % unter dem 52-Wochen-Hoch (Minervini: Konsolidierung)
RANG_VORNE = 70                         # Spitzengruppe vorne ab RS-Rang 70 (Klassen: Stärke; wie einstieg.RANG_KRAFT)


# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────
GD50_MIN_TAGE = 40       # GD50 der Mitglieder ab 40 Tagen Daten
GRUPPE_MIN = 5           # eine Gruppe ab 5 Titeln (wie das Rudel)
VOR_4_WOCHEN_W = 5       # Wochenreihe: der 5. Wert zurück = vor 4 Wochen
BREITE_MIN_TITEL = 5     # Breite der Gruppe ab 5 Mitgliedern mit Daten
SCHWEIF_WOCHEN = 5       # Weg im Rotationsbild: die letzten 5 Wochen
THEMA_TITEL = 4          # Themenname: die 4 stärksten Titel
ANFUEHRER_ZAHL = 3       # Spitzenreiter einer Gruppe: die 3 stärksten
VORNE_GRUEN = 2  # Geldfluss grün: mindestens 2 Gruppen vorne und kein Abfluss


def _pfad(name):
    os.makedirs(SPEICHER, exist_ok=True)
    return os.path.join(SPEICHER, name)




def _wert(C):
    """RS-Wert nach IBD (letztes Quartal 40 %, die drei davor je 20 %) – bei jungen Titeln nur aus den Quartalen, die
    sie haben, Gewichte darauf verteilt. Bei voller Historie genau der IBD-Formel."""
    letzt = C.iloc[-1]
    summe, gewicht = 0 * letzt.fillna(0), 0 * letzt.fillna(0)
    for k, w in ((1, GEWICHT_LETZTES), (2, GEWICHT_FRUEHER), (Q3, GEWICHT_FRUEHER), (Q4, GEWICHT_FRUEHER)):
        if len(C) <= QUARTAL * k:
            break
        q = letzt / C.iloc[-1 - QUARTAL * k] - 1
        da = q.notna()
        summe, gewicht = summe + (w * q).where(da, 0), gewicht + w * da
    return (summe / gewicht.where(gewicht > 0)).where(letzt.notna())


def _rang(C):
    w = _wert(C).dropna()
    return (w.rank(pct=True) * RANG_SPANNE + 1).round()


def _zusatz(rv):
    """Titel außerhalb des Reviers, die trotzdem mitgerechnet werden: Watchlist und jeder auf der Titelseite geöffnete
    Titel (ohne SPY/QQQ/IWM). Sektor und Branche aus dem Steckbrief; sie zählen nicht in die Gruppen (wie im Rudel),
    bekommen aber deren Geldfluss. Ergebnis: {Ticker: {sektor, branche, etf, herkunft}}; die Marken der Listen setzt die Seite frisch (watchlists.zeichen)."""
    import daten
    import tpo_daten
    import watchlists
    try:
        wl = set(watchlists.alle())
    except Exception:  # noqa: BLE001
        wl = set()
    try:
        offen = tpo_daten._geoeffnet()
    except Exception:  # noqa: BLE001
        offen = set()
    aus = {}
    for t in sorted((wl | offen) - set(rv.index) - set(tpo_daten.FEST)):
        sb = daten.steckbrief_gespeichert(t) or {}
        aus[t] = {"sektor": sb.get("sektor", ""), "branche": sb.get("branche", ""),
                  "etf": sektoren.sektor_von(sb.get("sektor", "")) or "",
                  "herkunft": "Watchlist" if t in wl else "geöffnet"}
    return aus


def richtung(jetzt, davor):
    """Richtung der RS-Linie aus ihrer Steigung in 4 Wochen (jetzt) und den 4 Wochen davor → steigt schneller, dreht
    nach oben, steigt, dreht nach unten, fällt oder None (Micky 21.11.2026)."""
    if jetzt is None:
        return None
    if jetzt > 0:
        if davor is not None and davor <= 0:
            return "dreht nach oben"
        return "steigt schneller" if davor is not None and jetzt > davor else "steigt"
    return "dreht nach unten" if davor is not None and davor > 0 else "fällt"


MOMENTUM_FENSTER = {"1M": 22, "3M": 67, "6M": 126}   # Kullamägi: Scanner über 1, 3 und 6 Monate (Handelstage)
MOMENTUM_SPITZE = 0.98         # Kullamägi: die besten 1–2 % des Reviers in einem Fenster = 🚀
KREUZ_KURZ, KREUZ_LANG, KREUZ_PAUSE = 50, 200, 10   # ✚ Kreuzung 50/200: heute 50er über der 200er, die 10 Tage davor
                               # nicht (einstieg31.py: +0,63 gegen +0,43 R, 3 von 4; Micky 05.12.2026: in Liste und Chart)
ANFLUG_TAGE, ANFLUG_TEMPO = 10, 5   # ↗ Kreuzung naht: Linien laufen zusammen, bei gleichem Tempo der letzten 5 Tage Kreuzung
                               # in ≤ 10 Tagen (einstieg42.py, Micky 05.12.2026: „wenn die kreuzung sich nähert“)
WOCHE_ANFLUG, WOCHE_ANFLUG_TEMPO = 4, 2   # ↗ 10/40 W naht: bei gleichem Tempo der letzten 2 Wochen in ≤ 4 Wochen
RS_TEMPO_SPITZE = 0.90         # ⚡ RS-Tempo: Steigung der RS-Linie in 4 Wochen unter den besten 10 % des Reviers
                               # (Messung 30.11.2026, werkzeuge/messung/rs_tempo.py: hebt Note B robust von E70 1,19 auf 1,33)
KLASSEN = ("Marktführer", "Herausforderer", "Einzelgänger", "Frühstarter", "Nachzügler")   # Rangordnung (Micky 21.11., neu 30.11.2026)
ANGRIFF_KLASSEN = (1, 2)       # Marktführer und Herausforderer: Spitzengruppe und Geldfluss vorn
VORNE_KLASSEN = (1, 2, 3, 4)   # alle, deren Stärke nicht zurückweicht (Messung 30.11.: alle über Nachzügler)
STEIGT = ("steigt schneller", "steigt", "dreht nach oben")


def dreifach(x):
    """Dreifacher Rückenwind ▲▲▲ (neu 01.12.2026, gemessen): Kraft (Marktführer oder Herausforderer), Geld (Geld-Ampel grün) und
    „führt“ aus der Korrektur (zeichen.fuehrt) zugleich. Long-Setups, Tag, 10 Jahre, robust, E70: Kraft + Geld 1,32 gegen
    1,19; darin führt 1,73 gegen 1,27, in 4 von 4 Abschnitten vorn. Zahlen grün trug nicht (1,35 gegen 1,32) und ist raus.
    ▲▲▲ gibt es darum nur nach einer Korrektur des Markts, solange das Fenster offen ist. Mit E1–E5 (einstieg22.py,
    03.12.2026, Kronleuchter-Exit 8 ATR): in der Spitzengruppe +1,04 R gegen +0,67 ohne ▲▲▲, in 4 von 4 Abschnitten vorn."""
    return bool(x) and klasse(x) in ANGRIFF_KLASSEN and x.get("geld_ampel") == "grün" and bool(x.get("fuehrt"))


from einstieg import FLACH_GRENZE, FLACH_LAUF, FLACH_RUECK, FLACH_SCHWUNG, POWERPLAY_RANG  # noqa: E402  eine Quelle (einstieg)


def truppe_powerplay(x):
    """Titel der Spitzengruppe im Maß von einstieg51: Marktführer oder Herausforderer, Rang ≥ 70 (der Grundtrend steht getrennt)."""
    return bool(x) and klasse(x) in ANGRIFF_KLASSEN and (x.get("rang") or 0) >= POWERPLAY_RANG


def _rueck_truppe(tk, x, B):
    """🚩 Rückgewinn am letzten Schluss für die Spitzengruppe (livermore, wie am Einstieg) – sonst None (nicht gerechnet)."""
    if not truppe_powerplay(x):
        return None
    try:
        tf = _tagesframe(tk, B)
        return bool(livermore.rueckeroberung(tf)) if tf is not None and len(tf) else None
    except Exception:  # noqa: BLE001 – ohne Notizbuch kein Zeichen
        return None


def flach_tiefe(tf):
    """🪶 Wie viel des Laufs hat der Kurs abgegeben? (Micky 13.12.2026, einstieg65/66) Lauf = vom Tief der Bewegung (das
    letzte Schwungtief, Umkehr ≥ FLACH_SCHWUNG ATR, bekannt am Vortag) bis zum höchsten Hoch seither; Tiefe = (Hoch −
    tiefstes Tief seit dem Hoch, heute eingeschlossen) ÷ Lauf in %. → Prozent, oder None ohne Rücksetzer (am Hoch,
    weniger als FLACH_RUECK ATR darunter, Lauf unter FLACH_LAUF ATR oder unter dem Anker). Ebene Tag."""
    import atr as atr_
    if tf is None or len(tf) < JAHR_TAGE // 2:
        return None
    h, l = tf["High"].to_numpy(float), tf["Low"].to_numpy(float)
    a = atr_.reihe(tf).to_numpy(float)
    auf, hi, lo, lo_i, anker = True, h[0], l[0], 0, -1
    for i in range(1, len(h) - 1):                           # Schwünge bis zum Vortag
        if not a[i] > 0:
            continue
        if auf:
            hi = max(hi, h[i])
            if l[i] <= hi - FLACH_SCHWUNG * a[i]:
                auf, lo, lo_i = False, l[i], i
        else:
            if l[i] < lo:
                lo, lo_i = l[i], i
            if h[i] >= lo + FLACH_SCHWUNG * a[i]:
                auf, anker, hi = True, lo_i, h[i]
    t = len(h) - 1
    if anker < 0 or not a[t] > 0:
        return None
    hoch_i = anker + int(np.argmax(h[anker:t])); hoch = h[hoch_i]
    if hoch_i >= t:
        return None
    tief = l[hoch_i + 1:t + 1].min(); lauf = hoch - l[anker]
    if lauf < FLACH_LAUF * a[t] or hoch - tief < FLACH_RUECK * a[t] or tief <= l[anker]:
        return None
    return round(float((hoch - tief) / lauf * 100), 1)


def _flach_truppe(tk, x, B):
    """🪶 Tiefe des Rücksetzers für die Spitzengruppe (sonst None, nicht gerechnet)."""
    if not truppe_powerplay(x):
        return None
    try:
        return flach_tiefe(_tagesframe(tk, B))
    except Exception:  # noqa: BLE001 – ohne Tageskerzen kein Zeichen
        return None


def flach(x):
    """🪶 flacher Rücksetzer: weniger als FLACH_GRENZE % des Laufs abgegeben (einstieg66: E1–E7 der Spitzengruppe +2,00 gegen
    +0,77 R, 4 von 4, 2024–26 +2,37 gegen +0,87; unabhängig von ▲▲▲ und 🚩)."""
    t_ = (x or {}).get("flach_tiefe")
    return t_ is not None and t_ < FLACH_GRENZE


def powerplay(x):
    """Die Verstärker eines Titels der Spitzengruppe (Micky 08.12.2026, Seite Kandidaten · Powerplay; seit 13.12.2026 vier mit 🪶 flach).
    Sie addieren sich – Spitzengruppe E1–E7, Grundtrend steigt, 2 Jahre (einstieg66): 0 +1,18 · 1 +1,26 · 2 +1,92 · 3 von 4 und mehr
    +3,65 R; vorher drei (einstieg51): 0 +1,18 · 1 +1,29 · 2 +2,15 · 3 +3,29 R. → {"da": [Zeichen], "fehlt": [Zeichen]}
    oder None außerhalb der Spitzengruppe. ✚4h = 50er über der 200er auf 4 Stunden, Kreuzung ≤ 20 Handelstage alt."""
    if not truppe_powerplay(x):
        return None
    k4 = x.get("kreuz_50_200_4h")
    teile = (("✚4h" + (f" {k4} T" if k4 else " heute"), k4 is not None), ("▲▲▲", dreifach(x)), ("🚩", bool(x.get("rueck"))),
             (f"🪶 {round(x['flach_tiefe'])} %" if flach(x) else "🪶", flach(x)))
    return {"da": [z for z, ja in teile if ja], "fehlt": [z.split(" ")[0] for z, ja in teile if not ja]}


def vorne(x):
    """Die Spitzengruppe steht vorne (gemessen 29./30.11.2026): ⭐ RS vor dem Kurs, ⚡ RS-Tempo, 🚀 Momentum oder Rang ≥ 70."""
    return bool(x.get("rs_hoch_vor_kurs") or x.get("rs_tempo_spitze") or (x.get("rang") or 0) >= RANG_VORNE
                or any(v[1] for v in (x.get("momentum") or {}).values()))


def klasse(x):
    """Klasse 1–5 aus Wendehoch und Geldfluss (Micky 30.11.2026, gemessen robust: Setups E70 1,39 · 1,24 · 1,22 · 1,19 · 1,15),
    keine Punkte: 1 Marktführer = vorne, 💰 grün · 2 Herausforderer = vorne mit 💰 gelb oder RS steigt mit 💰 grün · 3 Einzelgänger
    = vorne, 💰 rot · 4 Frühstarter = RS steigt, 💰 gelb oder rot · 5 Nachzügler = RS-Linie dreht nach unten oder fällt.
    Wendehoch: vorne (vorne()) oder Richtung der RS-Linie; Geldfluss: Geld der Branche (Sektor, Branche, Thema). Das Volumen
    des Titels zählt nicht mehr (gemessen verkehrt, robust: Abfluss 1,31 gegen Zufluss 1,22). None = ohne RS-Linie."""
    r = x.get("richtung") or richtung(x.get("rs_tempo"), x.get("rs_vortempo"))
    v = vorne(x)
    if r is None and not v:
        return None
    if not v and r not in STEIGT:
        return 5                          # Technik: Klassennummer (Nachzügler)
    g = x.get("geld_ampel")
    if v:
        return 1 if g == "grün" else 3 if g == "rot" else 2   # Technik: Klassennummern (Marktführer, Einzelgänger, Herausforderer)
    return 2 if g == "grün" else 4                        # Technik: Klassennummern (Herausforderer, Frühstarter)


def kreuzungen(kurz, lang, pause=KREUZ_PAUSE, anflug=ANFLUG_TAGE, tempo=ANFLUG_TEMPO):
    """Kreuzung nach oben und Anflug (einstieg42.py) → (hoch, naht, bis): hoch = die kurze Linie schließt über der langen,
    die pause Kerzen davor nicht; naht = die kurze liegt noch darunter, der Abstand schrumpft, und bei gleichem Tempo der
    letzten tempo Kerzen kreuzen sie in höchstens anflug Kerzen; bis = in wie vielen Kerzen (aufgerundet, sonst NaN).
    Die Kreuzung nach unten ist gemessen ohne Vorteil, als Long-Warnung (einstieg42) und als Short (einstieg43), und
    darum nicht dabei."""
    ue = (kurz > lang).to_numpy()
    gueltig = (kurz.notna() & lang.notna()).to_numpy()
    vorher = pd.Series(np.where(gueltig, ue, np.nan)).shift(1).rolling(pause, min_periods=pause).max().to_numpy()
    # 07.12.2026: die pause Kerzen davor müssen gerechnet sein – sonst galt bei jungen Titeln der erste Tag, an dem die
    # lange Linie überhaupt entsteht, als Kreuzung (Prüfung Kreuzungen: MMED, BOBS, MANE, SUNB, SVAQ, MDLN)
    hoch = ue & gueltig & (vorher == 0)
    abst = (lang - kurz).to_numpy()
    zu = (abst - (lang - kurz).shift(tempo).to_numpy()) / tempo           # Änderung des Abstands je Kerze (< 0: zusammen)
    with np.errstate(invalid="ignore", divide="ignore"):
        bis = np.ceil(abst / -zu)
        naht = np.nan_to_num(gueltig & ~ue & (zu < 0) & (bis <= anflug)).astype(bool)
    return hoch, naht, np.where(naht, bis, np.nan)


def kreuzung_reihen(c):
    """Die vier gemessenen Kreuzungs-Zeichen des Tages je Kerze (einstieg31/42, Micky 05.12.2026: „immer im chart und
    in der liste“) → {"kreuz_50_200", "naht_50_200", "kreuz_100_350", "naht_100_350"}: bool-Arrays, dazu "bis_50_200",
    "bis_100_350": in wie vielen Tagen die Kreuzung bei gleichem Tempo kommt (NaN, wo sie nicht naht)."""
    import einstieg
    k5, n5, b5 = kreuzungen(c.rolling(KREUZ_KURZ).mean(), c.rolling(KREUZ_LANG).mean())
    k1, n1, b1 = kreuzungen(c.rolling(einstieg.KREUZ_SCHNELL).mean(), c.rolling(einstieg.KREUZ_LANGSAM).mean())
    return {"kreuz_50_200": k5, "naht_50_200": n5, "kreuz_100_350": k1, "naht_100_350": n1, "bis_50_200": b5,
            "bis_100_350": b1}


def anflug_heute(c):
    """Der Anflug am letzten Schluss → {naht_…: Tage bis zur Kreuzung oder None} (die Kreuzung selbst: kreuz_lage)."""
    r = kreuzung_reihen(c)
    if not len(c):
        return {}
    return {f"naht_{k}": (int(r[f"bis_{k}"][-1]) if r[f"naht_{k}"][-1] else None) for k in ("50_200", "100_350")}


from einstieg import KREUZ_ANZEIGE_TAGE  # noqa: E402  ✚ steht 20 Handelstage – eine Quelle (einstieg)


_GESPEICHERT = {}


def _gespeichert(tk):
    """Die gespeicherten Tageskurse (daten.kurse_gespeichert, dividendenbereinigt), gemerkt je Dateistand."""
    import daten
    pfad = os.path.join(daten.SPEICHER, f"{tk.upper().replace('^', '_')}.csv")
    try:
        stand = os.path.getmtime(pfad)
    except OSError:
        return None
    if _GESPEICHERT.get(tk, (None,))[0] != stand:
        try:
            g = daten.kurse_gespeichert(tk)
            g = g.dropna(subset=["Close"]) if g is not None else None
        except Exception:  # noqa: BLE001
            g = None
        _GESPEICHERT[tk] = (stand, g)
    return _GESPEICHERT[tk][1]


TENDENZ_TAGE = 5          # Kurs und Tendenz in den Listen (Micky 29.12.2026): Wochenbewegung über 5 Handelstage,
TENDENZ_GRENZE = 0.5      # gemessen in ATR (die übliche Schwankung des Titels): innerhalb ±0,5 ATR seitwärts,
TENDENZ_STARK = 1.5       # ab ±1,5 ATR stark – reine Anzeige, ungemessen, ändert kein Signal
VERLAUF_TAGE = 20         # Mini-Kurve: die letzten 20 Schlusskurse


def kursbild(tf, c):
    """Kurs auf einen Blick (Micky 29.12.2026): Schluss, Veränderung zum Vortag in %, Wochenbewegung in ATR und die
    letzten VERLAUF_TAGE Schlüsse – aus denselben Tageskerzen wie der Chart (tf), sonst aus der Kursmatrix (c, ohne ATR).
    Ebene Tag."""
    import atr as atr_modul
    z = tf["Close"].dropna() if tf is not None and len(tf) > VERLAUF_TAGE else c.dropna()
    if len(z) <= TENDENZ_TAGE:
        return {}
    a = atr_modul.wert(tf) if tf is not None and len(tf) > VERLAUF_TAGE else None
    return {"schluss": round(float(z.iloc[-1]), 2), "tag_pct": round(float((z.iloc[-1] / z.iloc[-2] - 1) * 100), 1),
            "tendenz_atr": round(float((z.iloc[-1] - z.iloc[-1 - TENDENZ_TAGE]) / a), 2) if a else None,
            "verlauf": [round(float(v), 2) for v in z.iloc[-VERLAUF_TAGE:]]}


def _tagesframe(tk, B):
    """Die Tageskerzen eines Titels für Kreuzungen, Anflug, Überdehnung, Woche und Übernahme: dieselben
    dividendenbereinigten Kurse wie Chart und Messungen, wenn sie bis zum selben Tag reichen wie die Kursmatrix B;
    sonst B (nur splitbereinigt). 06.12.2026: vorher immer B – bei Titeln mit Dividende kreuzten die Linien in der
    Liste an anderen Tagen als im Chart (UPS: Liste „↗ 50/200 naht“, Chart ✚ am 01.12.)."""
    b = pd.DataFrame({k: B[k][tk] for k in ("Open", "High", "Low", "Close", "Volume")}).dropna(subset=["Close"]) \
        if tk in B["Close"].columns else None
    g = _gespeichert(tk)
    if g is not None and len(g) and (b is None or not len(b) or g.index[-1].date() == b.index[-1].date()) \
            and all(k in g.columns for k in ("Open", "High", "Low", "Close", "Volume")):
        return g[["Open", "High", "Low", "Close", "Volume"]]
    return b


def _kreuz_4h(tk, tf):
    """✚ 50/200 auf 4 Stunden (einstieg50, Micky 06.12.2026: „1 und 2“ – im 4-Std.-Chart und als Zeichen in der Liste):
    Alter der jüngsten Kreuzung in Handelstagen, solange die 50er noch über der 200er steht und sie höchstens
    KREUZ_ANZEIGE_TAGE zurückliegt; sonst None. 4-Std.-Kerzen wie im Chart (tpo_daten, tiefe.vier_stunden)."""
    import tiefe
    import tpo_daten
    try:
        k4 = tiefe.vier_stunden(tpo_daten.kerzen(tk, tf, abruf=False))
    except Exception:  # noqa: BLE001 – ohne 30-Minuten-Kerzen keine 4-Std.-Kreuzung
        return None
    if k4 is None or len(k4) < KREUZ_LANG + 12:
        return None
    m5, m2 = k4["Close"].rolling(KREUZ_KURZ).mean(), k4["Close"].rolling(KREUZ_LANG).mean()
    hoch = np.nonzero(kreuzungen(m5, m2)[0])[0]
    if not len(hoch) or not m5.iloc[-1] > m2.iloc[-1]:
        return None
    tage = pd.Index(k4.index.normalize().unique())
    alter = len(tage) - 1 - int(tage.get_loc(k4.index[hoch[-1]].normalize()))
    return alter if alter <= KREUZ_ANZEIGE_TAGE else None


def _rs_kurse(tf, c, spy):
    """Kurs und Index für die RS-Linie der Liste: die dividendenbereinigten Tageskurse (wie Chart und Messungen), wenn
    sie und der gespeicherte Index bis zum selben Tag reichen wie die Kursmatrix; sonst die Matrix. 08.12.2026: vorher
    immer die Matrix – ⭐ der Liste wich an Grenztagen vom ● im Chart ab (Prüfung: ARMK, TPC, NSP)."""
    import daten
    s = _gespeichert(daten.INDEX)
    if tf is not None and s is not None and len(tf) and len(s) and tf.index[-1].date() == c.index[-1].date():
        s = s["Close"].loc[:tf.index[-1]]
        if len(s) and s.index[-1].date() == tf.index[-1].date():   # der Index reicht bis zum selben Tag
            return tf["Close"], s
    return c, spy


def _abstand_hoch(tk, c):
    """% unter dem 52-Wochen-Schlusshoch – aus denselben dividendenbereinigten Tageskursen wie Chart und Messungen
    (daten.kurse_gespeichert), wenn sie bis zum selben Tag reichen; sonst aus der Kursmatrix (nur splitbereinigt).
    06.12.2026: vorher immer aus der Matrix – bei Titeln mit Dividende wichen 🔝 und ⤵ der Liste vom Chart ab."""
    g = _gespeichert(tk)
    g = g["Close"] if g is not None else None
    q = g if g is not None and len(g) and g.index[-1].date() == c.index[-1].date() else c
    return float((1 - q.iloc[-1] / q.iloc[-JAHR_TAGE:].max()) * 100)


def kreuz_lage(df):
    """Die Kreuzungen am letzten Schluss aus den Tageskerzen (einstieg.kreuz_reihen) → {"kreuz_50_200", "kreuz_100_350",
    "kreuz_10_40": Handelstage seit der Kreuzung, wenn sie höchstens 20 Tage her ist und die kurze Linie oben steht, sonst
    None; "e1_fenster": {name, seit} der jüngsten Kreuzung, deren 60 Tage für E1 noch laufen und nach der der erste
    Rücksetzer noch nicht kam, sonst None}."""
    import einstieg
    leer = {"kreuz_50_200": None, "kreuz_100_350": None, "kreuz_10_40": None, "e1_fenster": None}
    if df is None or len(df) < einstieg.ENGE_LANG + 2:
        return leer
    n = len(df.dropna(subset=["High", "Low", "Close"]))
    aus, offen = dict(leer), []
    rueck = einstieg._werte(df)["rueck"]
    for p_ in einstieg.kreuz_reihen(df):
        if not len(p_["kreuz"]) or not p_["ue"][-1]:
            continue
        k = int(p_["kreuz"][-1])
        alter = n - 1 - k
        if alter <= KREUZ_ANZEIGE_TAGE:
            aus["kreuz_" + p_["name"].replace(" W", "").replace("/", "_")] = alter
        gekommen = bool(np.any(p_["ue"][k + 1:n] & rueck[k + 1:n]))       # der erste Rücksetzer kam schon (oder heute: E1)
        if alter <= einstieg.KREUZ_FENSTER and not gekommen:              # 06.12.2026: Fenster heißt „wartet auf den Rücksetzer“
            offen.append((alter, p_["name"]))
    aus["e1_fenster"] = {"seit": min(offen)[0], "name": min(offen)[1]} if offen else None
    return aus


def _trocken(vol):
    """Volumen trocknet aus (Minervini, letzte Kontraktion): in den letzten TROCKEN_TAGE Tagen der leiseste Tag seit
    50 Tagen. Anders als das Zeichen auf der Titelseite (O'Neil: untere Hälfte der Spanne) ohne Lage in der Spanne –
    Minervini sucht das Austrocknen nahe am Hoch; rechnen() wertet es nur bis HOCH_MITTEL unter dem Hoch (Micky
    22.11.2026: positives Zeichen, nicht rot)."""
    v = vol.dropna()
    v = v[v > 0]
    if len(v) <= TROCKEN_VERGLEICH + TROCKEN_TAGE:
        return False
    return any(v.iloc[i] <= v.iloc[i - TROCKEN_VERGLEICH:i + 1].min() for i in range(len(v) - TROCKEN_TAGE, len(v)))


def _ud(kurs, vol):
    """Volumen an steigenden gegen fallende Tage (50 Tage) – über 1 = Zufluss."""
    r = kurs.pct_change(fill_method=None).iloc[-VOL_TAGE:]
    v = vol.reindex(r.index)
    auf, ab = v[r > 0].sum(), v[r < 0].sum()
    return float(auf / ab) if ab else None


def _gruppe(art, name, mitglieder, C, V):
    g = [m for m in mitglieder if m in C.columns]
    if len(g) < GRUPPE_MIN:
        return None
    kurs = 100 * (1 + C[g].pct_change(fill_method=None).iloc[1:].mean(axis=1, skipna=True)).cumprod()
    vol = V[g].iloc[1:].sum(axis=1, min_count=1)
    rot = sektoren.reihen(kurs, C[MARKT])
    if len(rot) < 6:
        return None
    s, w = rot["staerke"], rot["schwung"]
    feld = sektoren.feld(s.iloc[-1], w.iloc[-1])
    vorher = sektoren.feld(s.iloc[-VOR_4_WOCHEN_W], w.iloc[-VOR_4_WOCHEN_W])
    seit = 1
    while seit < len(s) and sektoren.feld(s.iloc[-1 - seit], w.iloc[-1 - seit]) == feld:
        seit += 1
    ud = _ud(kurs, vol)
    # Breite in der Gruppe (Auktion, 13.11.2026): Anteil der Mitglieder über dem GD50, heute und vor 4 Wochen
    x = C[g]
    g50 = x.rolling(50, min_periods=GD50_MIN_TAGE).mean()
    def _br(i):
        ok = g50.iloc[i].notna() & x.iloc[i].notna()
        return round(float((x.iloc[i][ok] > g50.iloc[i][ok]).mean() * 100), 0) if ok.sum() >= BREITE_MIN_TITEL else None
    breite, breite_vor4 = _br(-1), _br(-1 - WOCHEN4)
    k8 = kurs.iloc[-2 * WOCHEN4:]
    rueck = float((1 - k8 / k8.cummax()).max() * 100)
    return {"art": art, "name": name, "anzahl": len(g), "feld": feld, "feld_vor4": vorher, "seit_wochen": seit,
            "rueckschlag": round(rueck, 1),
            "stabil": feld == "Führend" and seit >= STABIL_WOCHEN and rueck <= STABIL_RUECKSCHLAG,
            "staerke": round(float(s.iloc[-1]), 1), "schwung": round(float(w.iloc[-1]), 1),
            "weg": [[round(float(a), 1), round(float(b), 1)] for a, b in zip(s.iloc[-SCHWEIF_WOCHEN:], w.iloc[-SCHWEIF_WOCHEN:])],
            "zufluss": round(ud, 2) if ud else None, "breite": breite, "breite_vor4": breite_vor4,
            "mitglieder": g}


def _gruppen_index(mitglieder, B):
    """Gleichgewichteter Tageskerzen-Index einer Gruppe aus den Massive-Tagen der Mitglieder (zwei Jahre): Schluss =
    Index des Vortags × mittlere Rendite; Eröffnung, Hoch und Tief ebenso, jeweils gegen den Schluss des Vortags;
    Volumen = Summe. → DataFrame oder None."""
    g = [m for m in mitglieder if m in B["Close"].columns]
    if len(g) < GRUPPE_MIN:
        return None
    c = B["Close"][g]
    vor = c.shift()
    r = (c / vor).mean(axis=1, skipna=True).iloc[1:]
    kurs = 100 * r.cumprod()
    basis = kurs.shift().fillna(100)
    df = pd.DataFrame({k: basis * (B[k][g] / vor).mean(axis=1, skipna=True).iloc[1:] for k in ("Open", "High", "Low")})
    df["Close"], df["Volume"] = kurs, B["Volume"][g].iloc[1:].sum(axis=1, min_count=1)
    df["High"] = df[["High", "Close", "Open"]].max(axis=1)
    df["Low"] = df[["Low", "Close", "Open"]].min(axis=1)
    return df.dropna(subset=["High", "Low", "Close"])


ZIRKEL_FELDER = ("phase", "name", "ziel", "wort", "keim", "traegt", "wochen", "gewicht_keim", "gewicht_traegt")


def _ein_zirkel(arg):
    """Zirkel einer Gruppe aus ihrem Index (für den Prozess-Pool) → dict oder None."""
    name, df, idx, start = arg
    import zeichen
    if df is None:
        return None
    try:
        z = zeichen.zirkel(zeichen.fuer_titel(name, df, idx, start=start, mit_wertzone=False))
    except Exception:  # noqa: BLE001 – eine Gruppe ohne Zirkel steht trotzdem in der Liste
        return None
    return {x: z.get(x) for x in ZIRKEL_FELDER} if z else None


def _gruppen_zirkel(gruppen, B, ampel=None):
    """Der Zirkel jeder Gruppe (Micky 23.11.2026: Branchen auf den Zirkel – Weinstein: erst die Gruppe, dann der
    Titel): Kreislauf ihres Index mit den Zeichen relativ zum S&P 500 (zeichen.fuer_titel) → g["zirkel"]; in
    mehreren Prozessen wie der Zirkel-Lauf der Titel."""
    from concurrent.futures import ProcessPoolExecutor
    import daten
    import zeichen
    idx = daten.kurse_gespeichert(daten.INDEX)
    if idx is None:
        return
    start = zeichen.startdatum(idx, ampel)          # ampel = das Marktbild von heute (zirkel.lagebild_vorab)
    arg = [(g["name"], _gruppen_index(g["mitglieder"], B), idx, start) for g in gruppen]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as ex:
        for g, z in zip(gruppen, ex.map(_ein_zirkel, arg)):
            g["zirkel"] = z


def _geld_ampel(sek, bra, th=None):
    """Drei Stimmen: Sektor, Branche, Thema (Micky, 09.11.2026). Grün = mindestens zwei vorne (führend oder
    erstarkend) und keine schwächelnd (Feld „Ermüdend“, das Geld fließt ab); gelb = eine vorne; rot = keine. Ohne Thema zählen Sektor und
    Branche – dann müssen beide vorne sein."""
    stimmen = [x for x in (sek, bra, th) if x]
    vorne = sum(1 for x in stimmen if x["feld"] in VORNE)
    abfluss = any(x["feld"] == "Ermüdend" for x in stimmen)
    return "grün" if vorne >= VORNE_GRUEN and not abfluss else "gelb" if vorne else "rot"


def _tv():
    """TradingView-Kennzahlen des Nachtlaufs je Ticker (für den Zahlentermin)."""
    import tv_kennzahlen
    if not os.path.exists(tv_kennzahlen.DATEI):
        return {}
    return pd.read_csv(tv_kennzahlen.DATEI).drop_duplicates("ticker").set_index("ticker").to_dict("index")


def _zahlen(tk, tv):
    """Termin der nächsten Zahlen aus dem Zwischenspeicher (Yahoo), sonst laut TradingView → {"termin"}. Die
    Fundament-Ampeln, ihre Punkte und die Reaktion auf die letzten Zahlen sind seit 03.12.2026 entfernt (gemessen ohne
    Wirkung: 🟢 1,27 gegen 🔴 1,29; Micky: „Karte ganz entfernen“)."""
    import quellen
    termin = None
    try:
        fd = quellen._aus_json(json.load(open(os.path.join(quellen.SPEICHER, f"{tk.upper()}.json"), encoding="utf-8")))
        t = fd.get("termin")
        if t is not None and len(t):
            d = pd.to_datetime(t["datum"].iloc[0], errors="coerce")
            heute = pd.Timestamp.today().normalize()
            termin = f"{d:%Y-%m-%d}" if pd.notna(d) and d >= heute - pd.Timedelta(days=1) else None   # alte verwerfen
    except Exception:  # noqa: BLE001 – ohne Zwischenspeicher: TradingView
        pass
    if termin is None:
        d = pd.to_datetime((tv.get(tk) or {}).get("earnings_release_next_date"), errors="coerce")
        termin = f"{d:%Y-%m-%d}" if pd.notna(d) else None
    return {"termin": termin}


def _themenname(g, rang):
    top = sorted(g["mitglieder"], key=lambda t: -rang.get(t, 0))[:THEMA_TITEL]
    return ", ".join(top) + " · " + ", ".join(b for b, _ in g.get("branchen", [])[:3])


def _uebernahme(tk, B):
    """🤝 Übernahme? – Kurs festgenagelt (einstieg.uebernahme, Micky 03.12.2026)."""
    import einstieg
    if tk not in B["Close"].columns:
        return False
    df = _tagesframe(tk, B)
    try:
        return einstieg.uebernahme(df)
    except Exception:  # noqa: BLE001
        return False


def _uebernahme_sec(tk, netz):
    """🤝 Übernahme bestätigt: nur für festgenagelte Titel bei der SEC nachgesehen (quellen.sec_uebernahme)."""
    try:
        import quellen
        return quellen.sec_uebernahme(tk, netz)
    except Exception:  # noqa: BLE001
        return None


WOCHE_KURZ, WOCHE_LANG = 10, 40   # ✚ 10/40 der Woche (einstieg40.py); wie lange ✚ steht: KREUZ_ANZEIGE_TAGE


def woche_reihen(w):
    """Die zwei gemessenen Zeichen der Woche je Wochenkerze (einstieg40.py, Micky 05.12.2026: in Chart und Liste) →
    (kreuz, enge, naht, bis) – bis = in wie vielen Wochen die Kreuzung kommt; sonst bool-Arrays: kreuz = die 10er kreuzt die 40er in dieser Woche
    (Spitzengruppe +1,18 gegen +0,73 R, 3 von 4), enge = Schwankung 5 Wochen unter 60 % der 50 Wochen (alle Titel
    +0,71 gegen +0,42 R, 3 von 4), naht = die 10er läuft auf die 40er zu, Kreuzung in ≤ 4 Wochen (einstieg42: Spitzengruppe
    +1,36 gegen +0,49 R, 3 von 4)."""
    import einstieg
    c = w["Close"]
    m_k, m_l = c.rolling(WOCHE_KURZ).mean(), c.rolling(WOCHE_LANG).mean()
    ue = (m_k > m_l).to_numpy()
    kreuz = ue & ~np.r_[False, ue[:-1]] & ~np.isnan(np.r_[np.nan, m_l.to_numpy()[:-1]])
    ww = einstieg._werte(w)
    with np.errstate(invalid="ignore", divide="ignore"):
        enge = ww["a_k"] / ww["a_l"] < einstieg.ENGE_ANTEIL
    _, naht, bis = kreuzungen(m_k, m_l, 1, WOCHE_ANFLUG, WOCHE_ANFLUG_TEMPO)     # ↗ 10/40 W naht (einstieg42)
    return kreuz, enge, naht, bis


def _woche(tk, B):
    """✚ 10/40, ↗ 10/40 naht und ◆ Enge der letzten abgeschlossenen Woche (wie gemessen: ohne die laufende Woche)."""
    import tiefe
    if tk not in B["Close"].columns:
        return {"enge_woche": False, "naht_10_40": None}
    df = _tagesframe(tk, B)
    w = tiefe.woche(df)
    if len(w) and df.index[-1] < w.index[-1]:                                     # laufende Woche nicht mitzählen
        w = w.iloc[:-1]
    if len(w) < WOCHE_LANG + 2:
        return {"enge_woche": False, "naht_10_40": None}
    _, en, na, bis = woche_reihen(w)
    return {"enge_woche": bool(en[-1]), "naht_10_40": int(bis[-1]) if na[-1] else None}


def _ueberdehnung(tk, B):
    """Überdehnung des Titels (einstieg.ueberdehnung, Micky 03.12.2026) aus den Tageskerzen der 2 Jahre – JSON-fest."""
    import einstieg
    if tk not in B["Close"].columns:
        return None
    df = _tagesframe(tk, B)
    try:
        u = einstieg.ueberdehnung(df)
    except Exception:  # noqa: BLE001 – ohne Kurse keine Überdehnung
        return None
    if not u:
        return None
    return {"abstand": round(u["abstand"], 1), "linie": round(u["linie"], 2), "m50": round(u["m50"], 2), "stand": u["stand"],
            "an50": u["an50"], "heute": u["heute"],
            "seit": f'{u["seit"]:%Y-%m-%d}' if u["seit"] is not None else None,
            "normal_tag": f'{u["normal_tag"]:%Y-%m-%d}' if u["normal_tag"] is not None else None}


def rechnen(netz=False):
    """Alles rechnen und speichern; Ergebnis als dict. netz=True (Nachtlauf): Fundamentdaten der Titel in einer Stufe
    holen, wenn älter als 12 Stunden (quellen.laden)."""
    import rudel
    rv = rudel.revier()
    zusatz = _zusatz(rv)                    # Watchlist und geöffnete Titel außerhalb des Reviers (09.11.2026)
    alle = list(rv.index) + list(zusatz)
    C = massive.kursmatrix(alle + [MARKT], TAGE)
    V = massive.kursmatrix(alle + [MARKT], TAGE, "Volume")
    B = massive.kursmatrix(alle, livermore.STELLUNG_JAHRE * JAHR_TAGE, ["Open", "High", "Low", "Close", "Volume"])   # Zirkel der Gruppen
    tv = _tv()
    titel_, ohne_daten = [], []
    for t in alle:
        n_ = int(C[t].notna().sum()) if t in C.columns else 0
        if n_ >= JUNG_MIN + 1:
            titel_.append(t)
        else:                                   # nicht still weglassen: auf der Seite in „Ohne Stufe“ mit Grund
            ohne_daten.append({"tk": t, "grund": (f"zu jung ({n_} Handelstage, nötig {JUNG_MIN + 1})" if n_
                                         else "keine Kurse bei Massive (Börse außerhalb der USA oder Fonds)")})
    X = C[titel_]
    r0, r4, r8 = _rang(X), _rang(X.iloc[:-WOCHEN4]), _rang(X.iloc[:-2 * WOCHEN4])
    # Gruppen: Sektoren (über die Revier-Titel je Sektor-ETF), Branchen, Themen
    gruppen, sek_von, bra_von, thema_von = [], {}, {}, {}
    for etf, mit in rv.groupby("etf").groups.items():
        if etf:
            g = _gruppe("Sektor", sektoren.SEKTOREN.get(etf, etf), list(mit), C, V)
            if g:
                gruppen.append(g)
                sek_von.update({t: g for t in mit})
                sek_von.update({t: g for t, z in zusatz.items() if z["etf"] == etf})
    for br, mit in rv.groupby("branche").groups.items():
        if br:
            g = _gruppe("Branche", br, list(mit), C, V)
            if g:
                gruppen.append(g)
                bra_von.update({t: g for t in mit})
                bra_von.update({t: g for t, z in zusatz.items() if z["branche"] == br})
    for th in rudel.themen():
        g = _gruppe("Thema", _themenname(th, r0), th["mitglieder"], C, V)
        if g:
            g["nr"] = th.get("nr")
            gruppen.append(g)
            thema_von.update({t: g for t in th["mitglieder"]})
    # Momentum (Kullamägi, 22.11.2026): Rendite über 1, 3, 6 Monate; die besten 2 % des Reviers je Fenster = 🚀
    mom = {k: C.iloc[-1] / C.iloc[-1 - n] - 1 for k, n in MOMENTUM_FENSTER.items()}
    spitze = {k: float(r_.reindex(rv.index).quantile(MOMENTUM_SPITZE)) for k, r_ in mom.items()}
    # Titel
    titel = {}
    spy = C[MARKT]
    import zeichen                                # „führt aus der Korrektur“ – dasselbe Fenster wie der Katalog
    try:
        fenster = zeichen._fenster(None, pd.DataFrame({"Close": spy.dropna()}))
    except Exception:  # noqa: BLE001 – ohne Fenster kein „führt“
        fenster = None
    for tk in r0.index:
        r, a4, a8 = float(r0[tk]), r4.get(tk), r8.get(tk)
        if a4 is None or a8 is None or a4 != a4 or a8 != a8:
            continue
        tempo, vortempo = r - a4, a4 - a8
        besch = tempo - vortempo
        c = C[tk].dropna()
        tf = _tagesframe(tk, B)                  # dieselben Tageskerzen wie der Chart (06.12.2026)
        ca, sa = _rs_kurse(tf, c, spy)            # RS aus denselben bereinigten Kursen wie Chart und Messungen (08.12.)
        rh = rs_.hoch(ca, sa)                         # jung: seit Börsengang (rs.JUNG_MIN)
        rs = rh["rs"] if rh else rs_.linie(ca, sa)
        rs_hoch = bool(rh and rh["am_hoch"])
        # Tempo der RS-Linie selbst: Steigung in 4 Wochen und in den 4 Wochen davor (%)
        rs_tempo = float((rs.iloc[-1] / rs.iloc[-1 - WOCHEN4] - 1) * 100) if len(rs) > 2 * WOCHEN4 else None
        rs_vortempo = (float((rs.iloc[-1 - WOCHEN4] / rs.iloc[-1 - 2 * WOCHEN4] - 1) * 100)
                       if len(rs) > 2 * WOCHEN4 else None)
        vol = V[tk].reindex(c.index)
        zufluss = _ud(c, vol)                         # Volumen-Zufluss des Titels selbst (Akkumulation)
        kurs_hoch = bool(rh and rh["kurs_hoch"])
        abstand = _abstand_hoch(tk, c)
        trocken = abstand <= HOCH_MITTEL and _trocken(vol)   # nur in der Konsolidierung nahe am Hoch (Minervini: ≤ 25 %)
        sek, bra, th = sek_von.get(tk), bra_von.get(tk), thema_von.get(tk)
        x = {"rang": int(r), "rang_vor4": int(a4), "tempo": int(tempo), "beschleunigung": int(besch),
             "rs_hoch_vor_kurs": rs_hoch and not kurs_hoch, "rs_tief": bool(rh and rh["am_tief"]),
             "abstand_hoch": round(abstand, 1),
             **anflug_heute(tf["Close"] if tf is not None else c),   # 2 Jahre: die 350er braucht mehr als die 320 Tage von C
             "momentum": {k: [round(float(mom[k][tk]) * 100, 1), bool(mom[k][tk] >= spitze[k])]
                          for k in MOMENTUM_FENSTER if tk in mom[k] and mom[k][tk] == mom[k][tk]},
             "rs_tempo": round(rs_tempo, 1) if rs_tempo is not None else None,
             "rs_vortempo": round(rs_vortempo, 1) if rs_vortempo is not None else None,
             "zufluss": round(zufluss, 2) if zufluss else None, "trocken": trocken,
             "sektor_stabil": bool(sek and sek["stabil"]), "branche_stabil": bool(bra and bra["stabil"]),
             "sektor": sek["name"] if sek else (zusatz[tk]["sektor"] if tk in zusatz else rv.loc[tk, "sektor"]),
             "sektor_feld": sek["feld"] if sek else None,
             "branche": bra["name"] if bra else (zusatz[tk]["branche"] if tk in zusatz else rv.loc[tk, "branche"]),
             "branche_feld": bra["feld"] if bra else None,
             "jung": round(len(c) / MONAT_TAGE) if len(c) < 252 + 2 * WOCHEN4 else None, "herkunft": zusatz[tk]["herkunft"] if tk in zusatz else "Revier",
             "thema": th["name"] if th else None, "thema_feld": th["feld"] if th else None,
             "geld_ampel": _geld_ampel(sek, bra, th), "kurs": round(float(c.iloc[-1]), 2),
             "fuehrt": bool(zeichen.fuehrt(c, spy.reindex(c.index).ffill(), fenster, float(c.iloc[-JAHR_TAGE:].max())))}
        x["richtung"] = richtung(x["rs_tempo"], x["rs_vortempo"])
        x.update(kursbild(tf, c))               # Kurs, Tag %, Tendenz 5 Tage in ATR, Verlauf 20 Tage (29.12.2026)
        x["ueberdehnung"] = _ueberdehnung(tk, B)
        x.update(_woche(tk, B))                  # ✚ 10/40 und ◆ Enge der Woche (einstieg40, Micky 05.12.2026)
        x.update(kreuz_lage(tf))                 # ✚ mit Alter, E1-Fenster
        x["kreuz_50_200_4h"] = _kreuz_4h(tk, tf)  # ✚ 50/200 auf 4 Stunden (einstieg50)
        x["uebernahme"] = _uebernahme(tk, B)
        x["uebernahme_sec"] = _uebernahme_sec(tk, netz) if x["uebernahme"] else None   # 🤝 bestätigt (20.12.2026)
        titel[tk] = x
    werte = [x["rs_tempo"] for t_, x in titel.items() if t_ in rv.index and x.get("rs_tempo") is not None]
    grenze = float(np.quantile(werte, RS_TEMPO_SPITZE)) if werte else None
    for tk, x in titel.items():                  # ⚡ zuerst (Quantil über das Revier), dann die Klasse, die es braucht
        x["rs_tempo_spitze"] = bool(grenze is not None and x.get("rs_tempo") is not None and x["rs_tempo"] >= grenze)
        x["klasse"] = klasse(x)                  # Rangordnung Stärke × Geldfluss (Micky 30.11.2026)
        x["rueck"] = _rueck_truppe(tk, x, B)     # 🚩 für Powerplay (einstieg51, 08.12.2026)
        x["flach_tiefe"] = _flach_truppe(tk, x, B)   # 🪶 flacher Rücksetzer für Powerplay (einstieg66, 13.12.2026)
        x["einzelkaempfer"] = x["klasse"] == 3   # Technik: Klassennummer – 🐺 Spitzengruppe vorne, Branche ohne Geld
        if x["klasse"] in VORNE_KLASSEN and netz:   # neue Zahlen holen nur, wo das Wendehoch nicht zurückweicht …
            try:
                import quellen
                quellen.laden(tk)
            except Exception:  # noqa: BLE001 – dann ohne Zahlen
                pass
        x["zahlen"] = _zahlen(tk, tv)            # … gelesen für alle: der Termin (Prüf-Agent 13.11.2026)
    for g in gruppen:                            # Spitzenreiter und Verfolger je Gruppe: folgen die Schwestern?
        anfuehrer_verfolger(g, titel)
    import tpo_daten                             # das Marktbild von heute (Spitze aus den Klassen dieses Laufs) zuerst,
    import zirkel                                # dann der Zirkel der Gruppen – dasselbe Fenster wie bei den Titeln
    lb = zirkel.lagebild_vorab(zirkel.liste(tpo_daten.lauf_liste()), rw=titel)     # (Audit 26.11.2026)
    _gruppen_zirkel(gruppen, B, lb["ampel"])
    stand = f"{C.index[-1]:%Y-%m-%d}"
    try:                                         # Liste der Spitzenreiter als Markt-Ampel (einstieg38.py, Micky 05.12.2026)
        import anfuehrer
        anf = {"liste": anfuehrer.zustand(B, list(rv.index)), "feedback": anfuehrer.feedback(B)}
    except Exception as ex:  # noqa: BLE001 – ohne Liste steht die Kachel grau mit Grund
        anf = {"fehler": repr(ex)}
    import einstieg
    try:                                         # Zweig-Schub im Revier (einstieg52, Micky 08.12.2026)
        sb = einstieg.schub_stand(C[[t for t in rv.index if t in C.columns]])
    except Exception as ex:  # noqa: BLE001 – ohne Schub bleibt der Grundtrend allein
        sb = {"fehler": repr(ex)}
    try:                                         # 🌅 Lowry-90-%-Tag im Revier (Hai-Radar, einstieg56, 08.12.2026)
        rt = [t for t in rv.index if t in C.columns and t in V.columns]
        fr = einstieg.lowry_stand(C[rt], V[rt])
    except Exception as ex:  # noqa: BLE001 – ohne Lowry bleibt der MACD
        fr = {"fehler": repr(ex)}
    erg = {"stand": stand, "gruppen": gruppen, "titel": titel, "ohne_daten": ohne_daten, "anfuehrer": anf, "schub": sb,
           "frueh": fr}
    json_schreiben(_pfad("stand.json"), erg, ensure_ascii=False)
    return erg


def anfuehrer_verfolger(g, titel, n=ANFUEHRER_ZAHL):
    """Je Gruppe (22.11.2026 auf die Rangordnung umgestellt): Spitzenreiter = Marktführer oder Herausforderer mit Rang ab STARK,
    höchster Rang zuerst (bei Gleichstand mehr Zufluss); Verfolger = Marktführer oder Herausforderer mit Rang darunter, größtes
    Tempo zuerst. „vorne“ zählt Marktführer und Herausforderer gegen alle Mitglieder."""
    m = [(tk, titel[tk]) for tk in g.get("mitglieder", []) if tk in titel]
    vorn = [(tk, x) for tk, x in m if x.get("klasse") in ANGRIFF_KLASSEN]
    anf = sorted(((tk, x) for tk, x in vorn if x["rang"] >= STARK),
                 key=lambda p: (-p[1]["rang"], -(p[1].get("zufluss") or 0)))
    ver = sorted(((tk, x) for tk, x in vorn if x["rang"] < STARK), key=lambda p: -p[1]["tempo"])
    g["anfuehrer"] = [tk for tk, _ in anf[:n]]
    g["verfolger"] = [tk for tk, _ in ver[:n]]
    g["vorne"] = [len(vorn), len(m)]
    return g


def laden():
    """Gespeicherter Stand (ohne Rechnen) oder None."""
    return json_lesen(_pfad("stand.json"))


