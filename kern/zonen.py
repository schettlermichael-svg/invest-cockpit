"""Spannen, Phasen, Strömung – das schlanke Cockpit (Micky 21./22.11.2026).

Grundsatz: Eine Spanne ist das Gerüst im Chart (der Nordstern) – sie beschreibt, sie löst seit 02.12.2026 keinen
Trade mehr aus. Long kauft die App nur noch über die gemessenen Einstiege E1–E5 (einstieg.py); der Auslöser an der Kante
(Ausbruch, Rücktest, Bruch der Unterkante) brachte gemessen keinen Vorteil (ausloeser_r.py).

Die Spanne je Ebene (Micky 27.11.2026, Einheitlichkeit): Livermores Spanne auf allen vier Ebenen aus ihren eigenen
  Kerzen (vcp_zone.zone, livermore.spanne): Oberkante = letzter Pivotal Point oben = Front, Unterkante = letzter
  Pivotal Point unten; beide stehen, bis ein Schluss 1 ATR jenseits liegt (Regel 1, livermore.steht) – dieselbe Front
  und Unterkante wie im Lagebericht. Läuft gerade ein Ausbruch (vcp_zone.ausbruch, 4 Wochen in Zeit), gilt die Spanne,
  aus der er kam; ist ihre Front gefallen, heißt sie alte Spanne mit alter Front (die Linie des Rücktests). Unter
  NOTIZBUCH_MIN Kerzen: zu wenig Kerzen (kein zweites Messgerät).
Phase (Zeichenliste): 🟡 Spanne im Aufbau · 🦬 an der Front (in der Kipp-Zone, bis 1 ATR darunter) ·
  🦬 Ausbruch (Schluss über der Front) · 🪝 Rücktest · 🦊 Fehlausbruch · 🐻 Bruch der Unterkante · 🔴 Unterkante gefallen
  · ⚪ keine Spanne (Kurs läuft am Hoch).
Der eine Trade der Tagesebene (02.12.2026): long ein Einstieg E1–E5 (einstieg.plan, Stopp 3 ATR), short nur der
  gefallene Anführer (anfuehrer_short). Position 2, Stopp eng/weit und das Aufstocken bei 📒 sind mit den alten Setups
  entfallen.
Kein festes Ziel (Micky: Gewinne laufen lassen, Stopp nachziehen) – die Ampel zeigt das Risiko: 🟢 bis 8 %, 🔴 darüber.
Profil (Micky 21.11.2026: nur eines, aber aussagekräftig): Zeit und Volumen gespiegelt in einer Silhouette, verankert am
  Beginn der Spanne (bzw. am eigenen Anker), aus den feineren Kerzen der Ebene; sein POC ist der POC der Spanne.
Stellungen (Micky 25./26.11.2026, nur Livermore, eine Rechnung: livermore.offene → front, stellungen, frei): jeder
Pivotal Point der letzten 2 Jahre, den kein Schluss 1 ATR jenseits durchbrochen hat; über dem Kurs eine Decke, darunter
ein Boden, in Richtung des Setups das Ziel; je Richtung die 2 nächsten.
Freie Bahn ✈️ (Micky 22.11.2026, Livermores Linie des geringsten Widerstands): über dem Kurs steht keine Stellung mehr
(auch nicht die Front); ✈️↓ gespiegelt für den Short.
Reines Zeichen ohne Schwelle: wie leicht der Kurs läuft, zeigen Front, Volumen-Spur, 🏜️ und 🧲 Absorption.
"""
import numpy as np
import pandas as pd

import tiefe
import vcp_zone
MAX_STOPP = 0.08           # Minervini: 8 % – nur noch die Ampel des Risikos, der Stopp geht nach der ATR (29.11.2026)
from masse import JAHR_TAGE, NOTIZBUCH_MIN   # eine Quelle
from livermore import BESTAETIGUNG     # Kipp-Zone: 1 ATR um die Kante – eine Quelle

EBENEN = ("Woche", "Tag", "4 Stunden", "Stunde")   # wie Mickys Favoriten in TradingView (1W, 1T, 4h, 1h)
PHASE = {"aufbau": ("🟡", "Spanne im Aufbau"), "kante": ("🦬", "an der Front"),
         "ausbruch": ("🦬", "Ausbruch"), "ruecktest": ("🪝", "Rücktest"), "fehl": ("🦊", "Fehlausbruch"),
         "bruch": ("🐻", "Bruch der Unterkante"), "gefallen": ("🔴", "Unterkante gefallen – keine Spanne"),
         "hoch": ("⚪", "keine Spanne – Kurs läuft am Hoch")}
RICHTUNG = {"ausbruch": 1, "ruecktest": 1, "fehl": -1, "bruch": -1, "gefallen": -1}

# Short · gefallener Anführer, Rücktest von unten (O'Neil, Morales/Kacher, Weinstein; Micky 30.11.2026). Robust gemessen
# (relativ zu Zufall short −0,038 R und Abbruch −0,066 R nach 5 Tagen): A −0,003 R über alle Tage, +0,136 R in der
# Korrektur (SPY 10–20 % unter Hoch, vor allem 2022); früherer Einstieg (rechte Schulter) und längeres Halten schwächer.
ANFUEHRER_FAKTOR = 2.0     # Anführer: Hoch mindestens das Doppelte des tiefsten Tiefs der 252 Tage davor …
ANFUEHRER_TAGE = 189       # … an einem Tag der letzten 9 Monate (Claudes Übersetzung von „ehemaliger Anführer“)
STUFE4_LINIE = 150         # Weinsteins 30-Wochen-Linie auf Tageskerzen
LINIE_VERGLEICH = 20       # Linie fällt: tiefer als vor 20 Tagen
ERHOLUNG_LINIEN = (20, 50)  # die Erholung läuft an die fallende 20- oder 50-Tage-Linie (Morales: zweiter Einstieg)
LINIE_NAH = 0.99           # die Erholung reicht bis höchstens 1 % unter die fallende 20- oder 50-Tage-Linie
ERHOLUNG_TAGE = 10         # Erholung und Stopp: die letzten 10 Tage
SHORT_FRIST = 5            # Haltedauer: raus am Schluss von Tag 5 (gemessen bester Ausstieg, 30.11.2026)


SPANNE = {"Woche": pd.Timedelta(days=7), "Tag": pd.Timedelta(days=1), "4 Stunden": pd.Timedelta(hours=4),
          "Stunde": pd.Timedelta(hours=1)}


def _von_bis(e, t):
    """Zeitraum der Kerze t der Ebene in feineren Kerzen: die Woche trägt den Freitag als Namen (W-FRI)."""
    t = pd.Timestamp(t)
    if e["name"] == "Woche":
        return t - pd.Timedelta(days=6), t + pd.Timedelta(days=1)  # Technik: Montag bis Freitag
    return t, t + SPANNE[e["name"]]


def _doppel(teil, schritt):
    """Volumen- und Zeitprofil (Market Profile: eine Marke je Kerze und berührter Stufe) auf denselben Stufen, dazu die
    Truppen (Micky 21.11.2026, Näherung ohne Orderdaten): das Volumen steigender Kerzen zählt zu den Käufern."""
    pr = tiefe.profil(teil["High"], teil["Low"], teil["Volume"], schritt)
    zp = tiefe.profil(teil["High"], teil["Low"], [1.0] * len(teil), schritt)
    auf = (teil["Close"] >= teil["Open"]).to_numpy()
    kp = tiefe.profil(teil["High"], teil["Low"], teil["Volume"].where(auf, 0.0), schritt)
    pr["zeit"], pr["tpoc"], pr["kauf"] = zp["volumen"], zp["poc"], kp["volumen"]
    return pr


def profil_seit(e, ab_):
    """Zeit- und Volumenprofil ab Kerze ab_ der Ebene bis heute (auch am eigenen Anker, Micky 21.11.2026), aus den
    feineren Kerzen, sonst aus denen der Ebene → tiefe.profil plus zeit, tpoc, ab, quelle."""
    df, fein = e["df"], e.get("fein")
    ab_ = pd.Timestamp(ab_)
    ab = _von_bis(e, ab_)[0]
    schritt = tiefe.stufe(float(df["Close"].iloc[-1]))
    f_ = fein[fein.index >= ab] if fein is not None and len(fein) else None
    if f_ is not None and len(f_) >= tiefe.STUNDEN_MIN and f_.index[0] <= ab + pd.Timedelta(days=tiefe.ZEIT_VERSATZ):
        teil, quelle = f_, "fein"
    else:
        teil, quelle = df[df.index >= ab_], "Ebene"
    pr = _doppel(teil, schritt)
    pr["ab"], pr["quelle"] = ab_, quelle
    return pr


def basis(df):
    """Die Base des Titels aus Tageskerzen für Woche und Tag (vcp_zone, Livermores Spanne): {"z", "ausbruch", "jetzt",
    "bruch", "nb", "df"}
    – z datiert (Index → Datum), oder None, wenn der Kurs am Hoch läuft."""
    import livermore
    df = df.dropna(subset=["High", "Low", "Close"])
    nb = livermore.notizbuch(df)
    jetzt = vcp_zone.zone(df, nb)
    a = vcp_zone.ausbruch(df, jetzt=jetzt, nb=nb)
    gestern = vcp_zone.zone(df.iloc[:-1], nb) if len(df) > 1 else {}
    bruch = bool(not a and gestern.get("zone") and float(df["Close"].iloc[-1]) < gestern["unten"])
    if bruch:                                    # Bruch der Unterkante: die Spanne von gestern
        b = gestern
    elif a:                                      # Ausbruch: steht seine Front noch (Kipp-Zone), gilt die Spanne von heute –
        b = jetzt if jetzt.get("zone") else a["zone"]   # dieselbe wie im Lagebericht; sonst die alte Spanne (27.11.)
    else:
        b = jetzt if jetzt.get("start_i") is not None else None
    return {"z": vcp_zone.datiert(df, b) if b else None, "ausbruch": a, "jetzt": jetzt, "df": df, "bruch": bruch, "nb": nb}


KERZE = {"Tag": "T.", "Woche": "Wo.", "4 Stunden": "4h", "Stunde": "Std."}   # Einheit der Kerzen je Ebene


def lage(e, ba=None, profil=True):
    """Spanne, Phase und Richtung einer Ebene → dict, aus ihrer Spanne ba (basis() auf den Kerzen der Ebene, 26.11.2026);
    None ohne Notizbuch (zu wenig Kerzen – kein zweites Messgerät, Micky 27.11.2026).
    profil=False (Zirkel-Lauf über alle Titel, nur Tageskurse): ohne Volumenprofil, poc und profil sind None."""
    if not e or ba is None:
        return None
    df = e["df"]
    kurs = float(df["Close"].iloc[-1])
    z, a = ba["z"], ba["ausbruch"]
    if z is None:                              # keine Spanne: Front gefallen (Kurs läuft am Hoch) oder Unterkante
        gef = "gefallen" if (ba.get("jetzt") or {}).get("gefallen") == "unten" else "hoch"   # gefallen (27.11.)
        z_, w_ = PHASE[gef]                    # das Profil ab dem Start der Bewegung: dem letzten Pivotal Point
        art_ = "tief" if gef == "hoch" else "hoch"                              # der Gegenseite (Micky 26.11.)
        pp_ = next((p_ for p_ in reversed((ba.get("nb") or {}).get("pivotal") or []) if p_["art"] == art_), None)
        ab_ = pp_["tag"] if pp_ is not None else e["struktur"]["balance_start"]
        pr = profil_seit(e, ab_) if profil else None
        r_ = RICHTUNG.get(gef, 0)
        return {"zone": None, "phase": gef, "zeichen": z_, "wort": w_, "richtung": r_, "pfeil": {1: "↗", -1: "↘", 0: "→"}[r_],
                "kurs": kurs, "name": "", "info": "", "pivot": None, "poc": float(pr["poc"]) if pr else None,
                "profil": pr, "beginn": None, "spalte": (ba.get("nb") or {}).get("spalte"),
                "kante": (ba.get("jetzt") or {}).get("kante")}
    lo, hi, beginn = float(z["unten"]), float(z["oben"]), pd.Timestamp(z["start_t"])
    alt = not (ba.get("jetzt") or {}).get("zone")     # Kante gefallen (Ausbruch, Bruch): die alte Spanne (27.11.)
    pivot = float(a["pivot"]) if a else float(z.get("pivot") or hi)   # Livermores Pivotal Point
    td = ba["df"]
    if a and a["fehl"]:
        phase = "fehl"
    elif a:
        phase = "ruecktest" if a["ruecktest"] else "ausbruch"
    elif ba["bruch"]:
        phase = "bruch"
    elif float(td["Close"].iloc[-1]) >= pivot - BESTAETIGUNG * float(vcp_zone.atr(td).iloc[-1] or 0):
        phase = "kante"                                # an der Front = in der Kipp-Zone, bis 1 ATR darunter (27.11.)
    else:
        phase = "aufbau"
    name = "alte Spanne" if alt else (z.get("name") or "Spanne")
    dauer = (f'seit {beginn:%d.%m. %H:%M}' if e["name"] in tiefe.INTRADAY          # Dauer in Kalenderwochen, gleich
             else f'{max(0, (df.index[-1] - beginn).days) / 7:.0f} Wo.')                # auf jeder Ebene (26.11.)
    teile = [dauer, f'{z["tiefe"]:.0f} % tief'.replace(".", ",")]
    if a and not a["fehl"]:
        ein_ = KERZE.get(e["name"], "T.")
        teile.append(f'Ausbruch vor {a["tage_her"]} {ein_} ' + ("mit Volumen" if a["mit_volumen"] else "ohne Volumen"))
        teile.append(vcp_zone.wucht(a, ein_))                                   # Masse mal Geschwindigkeit (26.11.)
    info = " · ".join(teile)
    pr = profil_seit(e, beginn) if profil else None
    z_, w_ = PHASE[phase]
    r = RICHTUNG.get(phase, 0)
    return {"zone": (lo, hi), "pivot": pivot, "alt": alt, "poc": float(pr["poc"]) if pr else None, "profil": pr, "beginn": beginn, "name": name,
            "info": info, "phase": phase, "zeichen": z_, "wort": w_, "richtung": r,
            "pfeil": {1: "↗", -1: "↘", 0: "→"}[r], "kurs": kurs, "spalte": ((ba or {}).get("nb") or {}).get("spalte")}


def anfuehrer_short(df):
    """Letzter Auslöser „gefallener Anführer, Rücktest von unten“ der Tageskerzen in den letzten SHORT_FRIST Tagen →
    {einstieg, stopp, tag, tage_her} oder None. Anführer: Hoch ≥ 2× das tiefste Tief der 252 Tage davor, in den letzten
    9 Monaten · Stufe 4: Schluss unter der fallenden 150-Tage-Linie · Erholung in den letzten 10 Tagen an die fallende
    20- oder 50-Tage-Linie · Auslöser: Schluss unter dem Vortagestief und unter dieser Linie (der erste binnen 10 Tagen) ·
    Stopp über dem höchsten Hoch der 10 Tage."""
    if df is None or len(df) < JAHR_TAGE + STUFE4_LINIE:
        return None
    h, l, c = (df[k].to_numpy(float) for k in ("High", "Low", "Close"))
    S = pd.Series
    m20, m50, m150 = (S(c).rolling(k).mean().to_numpy() for k in (*ERHOLUNG_LINIEN, STUFE4_LINIE))

    def vor(x):
        return np.r_[np.full(LINIE_VERGLEICH, np.nan), x[:-LINIE_VERGLEICH]]
    with np.errstate(all="ignore"):
        tief = S(l).rolling(JAHR_TAGE, min_periods=JAHR_TAGE * 4 // 5).min().to_numpy()   # Technik: 4/5 des Jahres reichen
        anf = S(h / tief).rolling(ANFUEHRER_TAGE, min_periods=1).max().to_numpy() >= ANFUEHRER_FAKTOR
        st4 = (c < m150) & (m150 < vor(m150))
        t20 = S((h >= LINIE_NAH * m20) & (m20 < vor(m20))).rolling(ERHOLUNG_TAGE, min_periods=1).max().to_numpy() > 0
        t50 = S((h >= LINIE_NAH * m50) & (m50 < vor(m50))).rolling(ERHOLUNG_TAGE, min_periods=1).max().to_numpy() > 0
        a = anf & st4 & (c < np.r_[np.nan, l[:-1]]) & ((t20 & (c < m20)) | (t50 & (c < m50)))
    a &= ~(S(a.astype(float)).rolling(ERHOLUNG_TAGE, min_periods=1).max().shift().fillna(0).to_numpy() > 0)
    i = np.nonzero(a[-SHORT_FRIST:])[0]
    if not len(i):
        return None
    j = len(c) - SHORT_FRIST + int(i[-1])
    return {"einstieg": float(c[j]), "stopp": float(h[max(0, j - ERHOLUNG_TAGE + 1):j + 1].max()),
            "tag": df.index[j], "tage_her": len(c) - 1 - j}


def trade(e, la, ba):
    """Der eine Trade der Tagesebene (02.12.2026) → dict oder None: long ein Einstieg E1–E5 am letzten Schluss
    (einstieg.plan, Stopp 3 ATR), sonst short der gefallene Anführer (Stufe 4, frischer Auslöser der letzten 5 Tage).
    la (Spanne der Ebene) beschreibt nur noch, sie löst keinen Trade mehr aus."""
    import einstieg
    if not e or ba is None:
        return None
    t = einstieg.plan(ba["df"], einstieg.signale(ba["df"]))
    if t:
        return t
    fa = anfuehrer_short(ba["df"])
    if not fa:
        return None
    risiko = round((fa["stopp"] - fa["einstieg"]) / fa["einstieg"] * 100, 1)
    ende = pd.bdate_range(fa["tag"], periods=SHORT_FRIST + 1)[-1]          # Technik: Handelstage ohne Feiertage
    return {"art": "anfuehrer", "richtung": -1, "einstieg": fa["einstieg"], "wartet": False,
            "pivot": fa["einstieg"],                         # die Linie des Auslösers: der Schluss am Tag
            "stopp": fa["stopp"], "risiko": risiko, "ampel": "🟢" if risiko <= MAX_STOPP * 100 else "🔴",
            "name": "Gefallener Anführer", "zeichen": "🐻", "frist": f'{ende:%d.%m.}', "frist_tag": fa["tage_her"],
            "tag": f'{fa["tag"]:%Y-%m-%d}'}


def plan_kurz(t, zahl=None):
    """Der Plan in einer Zeile: „Einstieg 191,63 (Schluss) · Stopp 3 ATR 178,40 · 🟢 6,9 %“; beim gefallenen Anführer:
    „Einstieg 222,59 · Stopp 226,06 · 🟢 1,6 % · raus am Schluss 14.10. (Tag 2 von 5)“."""
    if not t:
        return ""
    z = zahl or (lambda x: f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    r_ = f'{t["ampel"]} ' + f'{t["risiko"]:.1f} %'.replace(".", ",")
    if t.get("art") == "anfuehrer":
        return (f'Einstieg {z(t["einstieg"])} · Stopp {z(t["stopp"])} · {r_} · raus am Schluss {t["frist"]} '
                + (f'(Tag {t["frist_tag"]} von {SHORT_FRIST})' if t.get("frist_tag") else "(heute Einstieg)"))
    return f'Einstieg {z(t["einstieg"])} (Schluss) · Stopp 3 ATR {z(t["stopp"])} · {r_}'


KNOTEN_ANTEIL = 0.5        # Knoten (HVN): Gipfel mit mindestens ½ des POC-Volumens (Claude 21.11.2026, ungemessen)
KNOTEN_MAX = 3             # höchstens die 3 dicksten Knoten
KNOTEN_GLAETTEN = 3        # Gipfel auf dem über 3 Stufen geglätteten Profil (gegen Zacken)


def profil_details(pr):
    """Profil-Details nach Dalton (Micky 21.11.2026): Wertzone (VAL–VAH, 70 %), Knoten (HVN: Gipfel ab ½ POC-Volumen,
    voneinander durch eine dünne Stufe unter ⅓ getrennt), dünne Stellen (LVN, tiefe.zonen) und Einzeldrucke im
    Zeitprofil (nur eine Kerze, mindestens 2 Stufen am Stück, tiefe.SCHWANZ_ZEILEN)."""
    p, k, m = np.asarray(pr["volumen"], float), pr["grenzen"], pr["mitte"]
    top = p.max() or 1.0
    glatt = np.convolve(p, np.ones(KNOTEN_GLAETTEN) / KNOTEN_GLAETTEN, mode="same")
    gipfel = [i for i in range(len(p)) if p[i] >= KNOTEN_ANTEIL * top
              and glatt[i] >= glatt[max(0, i - 1)] and glatt[i] >= glatt[min(len(p) - 1, i + 1)]]
    knoten = []
    for i in sorted(gipfel, key=lambda i: -p[i]):
        if all((p[min(i, j):max(i, j) + 1] < tiefe.DUENN * top).any() for j in knoten):
            knoten.append(i)
        if len(knoten) >= KNOTEN_MAX:
            break
    einzel, z, i = [], np.asarray(pr["zeit"], float), 0
    while i < len(z):
        if z[i] != 1:
            i += 1
            continue
        j = i
        while j + 1 < len(z) and z[j + 1] == 1:
            j += 1
        if j - i + 1 >= tiefe.SCHWANZ_ZEILEN:
            einzel.append((float(k[i]), float(k[j + 1])))
        i = j + 1
    return {"val": float(pr["wert_unten"]), "vah": float(pr["wert_oben"]), "knoten": sorted(float(m[i]) for i in knoten),
            "duenn": tiefe.zonen(pr)["duenn"], "einzel": einzel}












STELLUNGEN_JE_SEITE = 2    # je Richtung die 2 nächsten Stellungen (Micky 21.11.2026)




def stellungen(e):
    """Die Stellungen der Ebene (livermore.stellungen, dieselbe Liste wie die Frontkarte) – je Richtung die 2 nächsten
    zum Kurs. → {"oben": [...], "unten": [...]} je {preis, grund, abstand, gewicht}."""
    import livermore
    if not e:
        return {"oben": [], "unten": []}
    df = e["df"].dropna(subset=["High", "Low", "Close"])
    if len(df) < vcp_zone.ATR_TAGE + 2:
        return {"oben": [], "unten": []}
    return livermore.stellungen(df, je_seite=STELLUNGEN_JE_SEITE)


def frei(e):
    """✈️ freie Bahn der Ebene (livermore.frei) oder None (zu kurz)."""
    import livermore
    if not e or len(e["df"]) < vcp_zone.ATR_TAGE + 2:
        return None
    return livermore.frei(e["df"].dropna(subset=["High", "Low", "Close"]))


def fuehrte(ebenen):
    """Alles für Kopfzeile und Chart: Livermores Spanne je Ebene (sein Notizbuch auf den Kerzen jeder Ebene – eine
    Sprache auf allen Ebenen), Lage je Ebene, Stellungen, der Trade (Tag), die Einigkeit der Ebenen."""
    tag = ebenen.get("Tag")
    ba_e = {}
    for n in EBENEN:
        e_ = ebenen.get(n)
        try:
            ba_e[n] = basis(e_["df"]) if e_ and len(e_["df"]) >= NOTIZBUCH_MIN else None
        except Exception:  # noqa: BLE001 – Technik: ohne Notizbuch zu wenig Kerzen (kein zweites Messgerät)
            ba_e[n] = None
    ba = ba_e.get("Tag")
    la = {n: lage(ebenen.get(n), ba_e.get(n)) for n in EBENEN}
    fest = {n: stellungen(ebenen.get(n)) for n in EBENEN}
    return {"lage": la, "trade": trade(tag, la["Tag"], ba), "stellungen": fest, "basis": ba, "frei": frei(tag),
            "einigkeit": einigkeit(la)}


def einigkeit(la):
    """Einigkeit der Ebenen (Micky 26.11.2026): Livermores Spalte auf Woche, Tag und Stunde → {ebenen: {Name: (Ampel,
    Wort)}, alle: "auf" | "ab" | None}. Vormarsch auf allen drei = "auf", Rückzug auf allen drei = "ab"."""
    import livermore
    sp = {n: (la.get(n) or {}).get("spalte") for n in EBENEN}
    if not any(sp.values()):
        return None
    werte = set(sp.values())
    return {"ebenen": {n: livermore.lage(s_) for n, s_ in sp.items() if s_},
            "alle": "auf" if werte == {"AT"} else "ab" if werte == {"AB"} else None}
