"""Anchored VWAP nach Brian Shannon und die Anker des Volumenprofils nach James Dalton – eine Quelle für Chart,
Lagekarte und Zustand. Grundsatz (Micky 13.11.2026: „Die Verankerung ist extrem wichtig – falsch verankert führen beide
zu falschen Annahmen“): Anker aus Ereignis und Struktur; dazu seit 03.12.2026 ein Kalender-Anker, der Jahresbeginn
(Micky; Shannon: Fonds werden am Kalenderjahr gemessen – vorher galt „nie aus dem Kalender“, strenger als Shannon).

Neu am 14.11.2026 nach den Meistern (LUV: das alte „Hoch der 52 Wochen“ hing am 17.02., das Tief am 02.04. – beide aus
einem Zyklus, der im April endete; die Linien lagen flach und sagten nichts über den laufenden Schub):
  Shannon: Ein Hoch wird erst zum Anker, wenn der Rückgang danach zeigt, dass es wichtig war („Nobody knew it was the
  high at that point … after it broke down … that's when we set that anchor“). Anker: das Pivot-Hoch bzw. -Tief, das
  einen Trend gestartet hat, das jüngste große Hoch, der Tag der Zahlen; mehrere übereinander. Stopp unter dem
  jüngsten relevanten höheren Tief.
  Dalton: Der Markt geht von Balance zu Balance; die Balance erkennt man an überlappendem Wert, das Profil fasst sie
  zusammen.

  hoch      letztes Hoch: das jüngste Hoch, das der Kurs seitdem nicht überschritten hat und das bestätigt ist – durch
            einen Rückgang von mindestens 8 % danach (Micky 14.11.2026, sonst kam der Anker bis zu 2 Wochen zu spät)
            oder als Schwunghoch der Wochenkerzen (n = 2). Steht der Kurs über allen, das letzte Schwunghoch (der
            Ausbruchspunkt). Ohne Schwunghoch: das höchste Hoch (bis 2 Jahre, nicht am Rand).
  tief      Tief der Bewegung = das Tief, an dem der Trend begann, der zum letzten Hoch führte (Shannon: „the pivot low
            that launched the trend“; Micky 14.11.2026: nur dieses, kein Rücksetzer-Tief): das tiefste Tief zwischen dem
            früheren, höheren Hoch (dem Gipfel davor; ohne ihn 52 Wochen zurück, liegt das Tief am Rand des Fensters, bis 2 Jahre) und dem letzten Hoch. Fiel der
            Kurs seitdem darunter, ist der Trend gebrochen: dann das tiefste Tief seit dem letzten Hoch, wenn der Kurs
            mindestens 1 ATR darüber steht und es nicht von heute ist (sonst hat keine Bewegung begonnen).
  hoeher    letztes höheres Tief (Plan 20, Micky 16.11.2026: beide Linien): das Tief des letzten Rückgangs ab 8 %,
            aus dem der Anstieg zum letzten Hoch kam (Shannons Stopp-Anker); nur nach dem Trendstart-Tief und solange
            der Kurs nicht darunter fiel.
  gipfel    Hoch des Rückgangs: das höchste bestätigte Hoch der letzten 2 Jahre, das der Kurs seitdem nicht
            überschritten hat – der Gipfel, von dem die ganze Korrektur ausging (14.11.2026, vorher schied es aus, wenn der
            Kurs danach tiefer fiel als seit dem letzten Hoch). Nur, wenn es nicht das letzte Hoch ist.
  zahlen    der letzte Zahlentag (jeder, gleich wie stark die Reaktion), höchstens 6 Monate zurück – eigene Linie seit
            16.11.2026 (Shannon: mehrere Ereignisse übereinander; vorher verdrängte eine spätere Lücke den Zahlentag).
  jahr      erster Handelstag des laufenden Jahres (Shannon: AVWAP seit Jahresbeginn, der Bezugspunkt der Fonds).
  ipo       Tag des Börsengangs bei jungen Aktien (Kursreihe jünger als die des Index; Shannon).
  ausbruch  Handoff nach Shannon: der Tag des laufenden Ausbruchs aus der Spanne (ohne Fehlausbruch).
  ereignis  die Neubewertung ohne Zahlen (Shannon: Lücke, große Nachricht): die jüngste Lücke ab 4 % und Volumenspitze (mindestens doppeltes 50-Tage-Volumen bei einer Bewegung
            ab 3 % – ein Tag mit viel Volumen und ohne Bewegung, etwa eine Indexanpassung, ist kein Ereignis), höchstens
            6 Monate zurück (Micky 14.11.2026; vorher nur Lücken mit doppeltem Volumen).
Letztes Hoch und Tief zusammen sind Shannons Zange („Pinch“).
Volumenprofil (profil_anker): grau ab dem Beginn der laufenden Balance nach Dalton – dem ersten Tag, ab dem sich die
Tagesspannen überlappen (balance_beginn; Micky 14.11.2026, vorher ab der Wertzone des Market Profile, also immer an einem
Montag, mit Trendtagen und Lücken im Profil). Ist die laufende Balance kürzer als 2 Wochen (der Wert wandert seit
wenigen Tagen), ab dem Beginn der Balance davor; gibt es keine, ab der Spanne des Scanners, sonst ab dem Tief der
Bewegung. Mauer: Knoten über dem Kurs im Profil ab dem Gipfel (sonst ab dem letzten
Hoch); Stütze: Knoten unter dem Kurs im Profil ab dem Tief der Bewegung.
Bis 14.11.2026: Hoch = höchstes Hoch der 52 Wochen, grau = der jüngere von Spanne und Ereignis."""
import numpy as np
import pandas as pd
from masse import ATR_N  # noqa: E402

LUECKE, VOLUMEN_FACH = 0.04, 2.0
RAND = 5                      # ein Extrem in den ersten 5 Tagen des Fensters ist kein Anker, sondern der Rand
TIEF_ATR = 1.0                # Tief der Bewegung: der Kurs steht mindestens 1 ATR darüber – sonst hat keine Bewegung begonnen
PROFIL_MIN_TAGE = 10          # Profil mindestens 2 Wochen
WOCHEN_N = 2                  # Schwunghoch der Wochenkerzen: höher als je 2 Wochen davor und danach
TREND_FENSTER = 252           # ohne früheres, höheres Hoch: Start des Trends höchstens 52 Wochen vor dem letzten Hoch
WOCHE_TAGE = 5                # ein Hoch der 8-%-Regel ist zugleich das höchste der Woche davor (Gipfel, keine Stufe)
HOCH_RUECKGANG = 0.08         # ein Hoch ist bestätigt, sobald der Kurs 8 % darunter fiel (Micky 14.11.2026)
SPITZE_BEWEGUNG = 0.03        # Volumenspitze zählt als Ereignis erst mit einer Bewegung ab 3 % (Schluss zu Schluss)
BALANCE_BLOCK = 5             # Balance: in Blöcken zu 5 Tagen zurück (eine Rotation dauert oft eine Woche)
BALANCE_FEHL = 2              # höchstens 2 Blöcke in Folge ohne Überlappung (Rotation zum Rand), dann Ende
BALANCE_MAX = 65 * 5          # höchstens 65 Wochen zurück
LUECKE_BALANCE = 0.02         # eine Lücke ab 2 % beendet die Balance (Plan 10, Micky 16.11.2026: rund 3 je Jahr)


# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────
HALBJAHR = 126          # ein halbes Jahr in Handelstagen (Ereignis-Anker höchstens so alt)
JAHR = 252              # 52 Wochen in Handelstagen
ZWEI_JAHRE = 504        # 2 Jahre in Handelstagen (Hoch des Rückgangs, Fenster des Tiefs)
WOCHE_KALENDERTAGE = 7  # eine Woche
NACHRICHT_KALENDERTAGE = 1   # Lücke oder Spitze bis 1 Tag neben dem Zahlentag ist die Reaktion auf die Zahlen
JUNG_KALENDERTAGE = 30       # Börsengang: die Kursreihe beginnt mehr als 30 Tage nach der des Index
AUSBRUCH_SPEICHER = 500      # Technik: so viele Ausbrüche im Zwischenspeicher
KERN_UNTEN = 25         # Kern der Balance: mittlere Hälfte der typischen Preise (25. …
KERN_OBEN = 75          # … bis 75. Perzentil)


def _echt(reihe, art, fenster, bis=None):
    """Position des echten Extrems (art "max"/"min") in den letzten `fenster` Tagen vor `bis` – liegt es am Rand, wird
    das Fenster bis auf 2 Jahre verlängert."""
    n = len(reihe) if bis is None else bis
    for f in (fenster, fenster + HALBJAHR, fenster + JAHR, ZWEI_JAHRE):
        lo = max(0, n - f)
        seg = reihe[lo:n]
        if not len(seg):
            return None
        i = lo + int(np.argmax(seg) if art == "max" else np.argmin(seg))
        if i - lo >= RAND or lo == 0:
            return i
    return i


def zahlentag(df, gewinne):
    """Reaktionstag der jüngsten Zahlen als Datum oder None – jeder Zahlentag, gleich wie stark die Reaktion (Shannon,
    Micky 14.11.2026, Chart-Prüfer Lauf 3: vorher erst ab 3 %, sonst saß der Anker auf einem älteren Ereignis; die
    Schwelle von 3 % gilt weiter für das Setup Zahlen-Reaktion)."""
    try:
        import zahlen_reaktion
        rt = zahlen_reaktion.reaktionstag(df, gewinne)
    except Exception:  # noqa: BLE001
        return None
    if rt:
        return df.index[rt[0]]
    return None


def _wochen_hochs(df):
    """Schwunghochs der Wochenkerzen (n = 2) als [(Tag des Hochs in der Woche, Preis)]."""
    import zeichen
    w = zeichen.wochenkerzen(df)
    # nur fertige Wochen bestätigen ein Schwunghoch (Chart-Prüfer Lauf 4: frische Hochs ohne 2 fertige Wochen danach)
    w = w[w.index <= df.index[-1]]
    hochs, _ = zeichen.schwungpunkte(w["High"].to_numpy(float), w["Low"].to_numpy(float), WOCHEN_N)
    aus = []
    for i, p in hochs:
        ende = w.index[i]
        teil = df[(df.index > ende - pd.Timedelta(days=WOCHE_KALENDERTAGE)) & (df.index <= ende)]
        if len(teil):
            aus.append((teil["High"].idxmax(), float(p)))
    return aus


ANKER_NAME = {"gipfel": "Hoch des Rückgangs", "hoch": "letztes Hoch", "tief": "Tief der Bewegung",   # Anker in Worten
              "hoeher": "letztes höheres Tief", "zahlen": "Zahlentag", "ereignis": "Lücke/Volumen", "jahr": "Jahresbeginn",
              "ipo": "Börsengang", "ausbruch": "Ausbruch (Handoff)"}


def anker(df, zahltag=None):
    """{"hoch"|"tief"|"hoeher"|"gipfel"|"zahlen"|"ereignis"|"jahr"|"ipo"|"ausbruch": Tag} aus Tageskerzen (fehlt ein Anker, fehlt der Schlüssel). zahltag:
    Reaktionstag der Zahlen (zahlentag()), wenn bekannt."""
    if df is None or len(df) < 30 or not {"High", "Low", "Close", "Volume"} <= set(df.columns):
        return {}
    h, l = df["High"], df["Low"]
    n = len(df)
    hv, lv = h.to_numpy(float), l.to_numpy(float)
    wh = _wochen_hochs(df)
    offen = {d: p for d, p in wh if not (h[h.index > d] > p).any()}     # seitdem nicht überschritten
    suf_max = np.maximum.accumulate(hv[::-1])[::-1]
    suf_min = np.minimum.accumulate(lv[::-1])[::-1]
    for i in range(max(0, n - ZWEI_JAHRE), n - 1):                            # bestätigt durch 8 % Rückgang danach
        if (hv[i] >= suf_max[i] and hv[i] >= hv[max(0, i - WOCHE_TAGE):i + 1].max()     # ein echter Gipfel, keine
                and suf_min[i + 1] <= hv[i] * (1 - HOCH_RUECKGANG)):                     # Stufe im Fall

            offen.setdefault(df.index[i], float(hv[i]))
    offen = sorted(offen.items())
    if offen:
        hoch = offen[-1][0]
    elif wh:
        hoch = wh[-1][0]                                                   # Kurs über allen: der Ausbruchspunkt
    else:
        hoch = df.index[_echt(hv, "max", JAHR)]
    aus = {"hoch": hoch}
    if not offen:                    # sichtbar machen (Chart-Prüfer Lauf 4): kein Hoch steht mehr über dem Kurs
        aus["ausbruchspunkt"] = True
    t_ = _trendstart(df, hoch)
    if t_ is not None:
        aus["tief"] = t_
    hh = _hoeheres_tief(df, hoch, t_)
    if hh is not None:
        aus["hoeher"] = hh
    # Hoch des Rückgangs = der Gipfel, von dem die ganze Korrektur ausging: das höchste bestätigte Hoch, das der Kurs
    # seitdem nicht überschritten hat (Chart-Prüfer 14.11.2026, KBH/BAX/ORA: vorher schied jedes Hoch aus, nach dem der
    # Kurs tiefer fiel als seit dem letzten Hoch – lag das letzte Hoch nach dem Tief, blieb nur das letzte Hoch selbst)
    kand = [(p, d) for d, p in offen if d >= df.index[max(0, n - ZWEI_JAHRE)]]
    if kand:
        g = max(kand)[1]
        if g != hoch:
            aus["gipfel"] = g
    grenze = df.index[max(0, n - HALBJAHR)]
    # Zahlentag als eigene Linie (Shannon: mehrere Ereignisse übereinander, nicht nur das jüngste – Micky 16.11.2026);
    # Lücke und Volumenspitze als zweite Linie, wenn sie nicht auf den Zahlentag fallen
    zt_ = pd.Timestamp(zahltag) if zahltag is not None and pd.Timestamp(zahltag) >= grenze else None
    if zt_ is not None:
        aus["zahlen"] = zt_
    tage = []
    if "Open" in df.columns:
        d = df.iloc[-HALBJAHR:]
        vol50 = df["Volume"].rolling(50).mean().shift(1).reindex(d.index)
        luecke = (d["Open"] / df["Close"].shift(1).reindex(d.index) - 1).abs()
        bewegung = (d["Close"] / df["Close"].shift(1).reindex(d.index) - 1).abs()
        tage = list(d.index[(luecke >= LUECKE) | ((d["Volume"] >= VOLUMEN_FACH * vol50) & (bewegung >= SPITZE_BEWEGUNG))])
    tage = [t for t in tage if zt_ is None or abs((t - zt_).days) > NACHRICHT_KALENDERTAGE]
    if tage:
        aus["ereignis"] = max(tage)
    jahr_ = df.index[df.index.year == df.index[-1].year]
    if len(jahr_) and jahr_[0] > df.index[0]:                 # erster Handelstag des Jahres, wenn die Kurse davor beginnen
        aus["jahr"] = jahr_[0]
    ipo = _boersengang(df)
    if ipo is not None:
        aus["ipo"] = ipo
    br = _ausbruch(df)
    if br is not None:
        aus["ausbruch"] = br
    return aus


_INDEX_START = {}
_AUSBRUCH = {}


def _boersengang(df):
    """Erster Handelstag, wenn die Aktie jünger ist als die Kursreihe des Index (Shannon: bei jungen Aktien ist der Tag
    des Börsengangs der wichtigste Anker – Micky 16.11.2026; vorher galt der Rand nie als Anker) – sonst None."""
    try:
        if "start" not in _INDEX_START:
            import daten
            _INDEX_START["start"] = daten.kurse_gespeichert(daten.INDEX).index[0]
        return df.index[0] if df.index[0] > _INDEX_START["start"] + pd.Timedelta(days=JUNG_KALENDERTAGE) else None
    except Exception:  # noqa: BLE001 – ohne Index kein Urteil
        return None


def _ausbruch(df):
    """Tag des laufenden Ausbruchs aus der Spanne (vcp_zone.ausbruch, ohne Fehlausbruch) – Shannons „Handoff“: nach dem
    Ausbruch die AVWAP ab dem Ausbruchstag als neue Stütze (Micky 16.11.2026) – sonst None."""
    schl = (len(df), df.index[-1], float(df["Close"].iloc[-1]))
    if schl not in _AUSBRUCH:
        import vcp_zone
        try:
            br = vcp_zone.ausbruch(df)
        except Exception:  # noqa: BLE001
            br = None
        if len(_AUSBRUCH) > AUSBRUCH_SPEICHER:
            _AUSBRUCH.clear()
        _AUSBRUCH[schl] = br["tag"] if br and not br.get("fehl") else None
    return _AUSBRUCH[schl]


def _trendstart(df, hoch):
    """Tag des Tiefs, an dem der Trend begann, der zum letzten Hoch führte (Shannon), oder None – siehe oben (tief)."""
    h, l = df["High"], df["Low"]
    hp = float(h[hoch])
    vorher = h[(h.index < hoch) & (h > hp)]                    # das frühere, höhere Hoch (der Gipfel davor)
    if len(vorher):
        lauf = l[(l.index >= vorher.index[-1]) & (l.index <= hoch)]
        start = lauf.idxmin() if len(lauf) else None
    else:                                                      # ohne: 52 Wochen, liegt das Tief am Rand, weiter zurück
        i = _echt(l.to_numpy(float), "min", TREND_FENSTER, bis=df.index.get_loc(hoch) + 1)
        start = df.index[i] if i is not None else None
    if start is not None and not (l[l.index > start] < float(l[start])).any():
        return start                                           # der Trend steht noch über seinem Start
    seit = l[l.index >= hoch]                                  # Trend gebrochen: die neue Bewegung seit dem Hoch
    tag = seit.idxmin()
    import atr as atr_
    atr = atr_.wert(df) or float((h - l).iloc[-ATR_N:].mean())      # die eine ATR der App
    if tag != df.index[-1] and float(df["Close"].iloc[-1]) >= float(seit.min()) + TIEF_ATR * atr:
        return tag
    return None


def _hoeheres_tief(df, hoch, tief):
    """Tag des letzten höheren Tiefs (Plan 20, Micky 16.11.2026: neben dem Trendstart-Tief) oder None: das Tief des
    letzten Rückgangs ab 8 % (dieselbe Bestätigung wie beim Hoch), aus dem der Anstieg zum letzten Hoch kam – Shannons
    „most recent and relevant higher low“, unter dem sein Stopp sitzt. Nur nach dem Trendstart-Tief und solange der
    Kurs nicht darunter fiel."""
    hv, lv = df["High"].to_numpy(float), df["Low"].to_numpy(float)
    ih = df.index.get_loc(hoch)
    it = df.index.get_loc(tief) if tief is not None else max(0, len(df) - ZWEI_JAHRE)
    for i in range(ih - 1, it, -1):                       # vom letzten Hoch zurück: das jüngste bestätigte Hoch davor
        if hv[i] < hv[max(0, i - WOCHE_TAGE):i + 1].max():
            continue
        ueber = np.nonzero(hv[i + 1:ih + 1] > hv[i])[0]    # der Anstieg zum letzten Hoch hat es überschritten
        if not len(ueber) or ueber[0] == 0:
            continue
        rueck = lv[i + 1:i + 1 + ueber[0]]
        if rueck.min() > hv[i] * (1 - HOCH_RUECKGANG):
            continue
        k = i + 1 + int(rueck.argmin())
        if k <= it or (lv[k + 1:] < lv[k]).any():         # nicht nach dem Trendstart oder seitdem unterschritten
            return None
        return df.index[k]
    return None


def balance_beginn(df, bis=None):
    """Erster Tag der Balance nach Dalton (überlappender Wert), die am Tag `bis` (Position, Vorgabe: heute) läuft, als
    Position oder None. Von `bis` in Blöcken zu 5 Tagen zurück: ein Block gehört dazu, wenn seine Spanne den Kern der
    Balance berührt (mittlere Hälfte der typischen Preise der Tage, die schon dazugehören). Höchstens BALANCE_FEHL Blöcke
    in Folge ohne Berührung (eine Rotation zum Rand und zurück), dann endet die Balance – davor lag ein Trend oder eine
    Lücke. Der Beginn ist der erste Tag des ältesten Blocks, der den Kern berührt."""
    n = len(df) if bis is None else bis + 1
    if n < 2 * BALANCE_BLOCK:
        return None
    hv, lv = df["High"].to_numpy(float)[:n], df["Low"].to_numpy(float)[:n]
    tp = (hv + lv + df["Close"].to_numpy(float)[:n]) / 3
    drin = list(range(n - BALANCE_BLOCK, n))
    fehl, e = 0, n - BALANCE_BLOCK
    while e - BALANCE_BLOCK >= max(0, n - BALANCE_MAX):
        blk = list(range(e - BALANCE_BLOCK, e))
        k0, k1 = np.percentile(tp[drin], [KERN_UNTEN, KERN_OBEN])
        if lv[blk].min() <= k1 and hv[blk].max() >= k0:
            drin += blk
            fehl = 0
        else:
            fehl += 1
            if fehl > BALANCE_FEHL:
                break
        e -= BALANCE_BLOCK
    k0, k1 = np.percentile(tp[drin], [KERN_UNTEN, KERN_OBEN])
    i = min(drin)
    # Plan 10 (Chart-Prüfer Lauf 4, Micky 16.11.2026): eine Lücke ohne Überlappung ist Ungleichgewicht und beendet die
    # Balance – sie beginnt erst nach der letzten Lücke (die Spanne des Tages liegt mehr als LUECKE_BALANCE neben der des
    # Vortags); den langsamen Trend ohne Lücke beendet schon der Kern (Blöcke ohne Berührung)
    for g in range(n - 1, i, -1):
        if lv[g] > hv[g - 1] * (1 + LUECKE_BALANCE) or hv[g] < lv[g - 1] * (1 - LUECKE_BALANCE):
            i = g + 1
            break
    if i >= n:
        return n - 1
    while i < n - 1 and not (lv[i] <= k1 and hv[i] >= k0):     # der erste Tag, der den Wert berührt
        i += 1
    return i


def profil_anker(df, zahltag=None, zone_start=None):
    """Anker des Volumenprofils → {"grau": (Tag, Art), "mauer": Tag, "stuetze": Tag} (siehe oben)."""
    a = anker(df, zahltag)
    if not a:
        return {}
    lang = lambda t: t is not None and (df.index >= pd.Timestamp(t)).sum() >= PROFIL_MIN_TAGE   # noqa: E731
    n = len(df)
    z0 = int(df.index.searchsorted(pd.Timestamp(zone_start))) if zone_start is not None else 0
    bb = balance_beginn(df)
    if bb is not None:
        bb = max(bb, z0)                     # nie vor dem Beginn der Spanne (Plan 10, Micky 16.11.2026)
    vor = balance_beginn(df, bb - 1) if bb is not None and n - bb < PROFIL_MIN_TAGE and bb > 0 else None
    if vor is not None:
        vor = max(vor, z0) if vor < bb else None
    if bb is not None and n - bb >= PROFIL_MIN_TAGE:
        grau = (df.index[bb], "Balance")
    elif vor is not None and bb - vor >= PROFIL_MIN_TAGE:   # Wert wandert seit wenigen Tagen: die Balance davor (Dalton:
        #                                                   verlassen erst, wenn der neue Wert angenommen ist)
        grau = (df.index[vor], "Balance, Wert wandert")
    elif lang(zone_start):
        grau = (pd.Timestamp(zone_start), "Spanne")
    else:
        grau = (a.get("tief", a["hoch"]), "Tief" if "tief" in a else "Hoch")
    return {"grau": grau, "mauer": a.get("gipfel", a["hoch"]), "stuetze": a.get("tief"),
            "hoch": a["hoch"], "tief": a.get("tief")}


def reihe(df, ab):
    """AVWAP ab dem Tag `ab` (typischer Preis × Volumen, aufsummiert) als Reihe; leer, wenn zu wenig Kerzen."""
    t_ = df[df.index >= pd.Timestamp(ab)]
    if len(t_) < 2:
        return pd.Series(dtype=float)
    tp = (t_["High"] + t_["Low"] + t_["Close"]) / 3
    return ((tp * t_["Volume"]).cumsum() / t_["Volume"].cumsum().replace(0, np.nan)).dropna()
