"""Seite Lage · Darf ich angreifen? (eigene Seite seit 03.12.2026, Micky: „extrem unübersichtlich“ – je Frage eine Seite;
früher Teil von Rückenwind, davor die Übersicht „Lageeinschätzung“): oben das Gelände als die eine gemessene Ampel,
darunter als Beschreibung (grau, nicht gemessen) Markt (Indizes, Hochs/Tiefs), Moral der Truppe, Wirtschaftswetter;
aufklappbar das Wirtschaftswetter im Einzelnen (Dalio-Quad mit Spur, Instrumente, Abgleich mit den Sektoren)."""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "kern"))
sys.path.insert(0, HIER)

import lage                                                  # noqa: E402
STRESS_GRUEN, STRESS_GELB = 60, 30   # Pendel: Rang ab 60 von 100 grün, ab 30 gelb (Kredit, VIX gespiegelt)
BREITE_GRUEN, BREITE_GELB = 60, 40   # Pendel: Marktbreite ab 60 % über GD200 grün, ab 40 % gelb
import marktdaten                                            # noqa: E402
from frontkarte import quad_abgleich  # noqa: E402
import quadbild                                              # noqa: E402
from gestaltung import (KARTE, RAND, TEXT, GRUEN, GELB, ROT, TEXT_2, TEXT_3, AMPEL, PUNKT_KLEIN, ampelzeile, punkt, seite,
                        t, zahl)  # noqa: E402
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)


def _kachel(label, ampel, wert, pfeil, zeile, mehr="", zeile_html=""):
    # lange Wörter (z. B. „Abwärtsbeschleunigung“) kleiner setzen und notfalls trennen, damit nichts aus der Kachel ragt
    wort = max((len(w) for w in str(wert).split()), default=0)
    groesse = 26 if wort <= 14 else 22 if wort <= 17 else 19  # Layout
    return (f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:20px;'
            f'display:flex;flex-direction:column;gap:10px">'
            f'<div style="font-size:13px;color:{TEXT_3};letter-spacing:0.06em;text-transform:uppercase">{t(label)}</div>'
            f'<div style="display:flex;align-items:center;gap:12px">'
            f'<span style="width:22px;height:22px;border-radius:50%;background:{AMPEL[ampel]};flex-shrink:0"></span>'
            f'<span lang="de" style="font-size:{groesse}px;font-weight:600;min-width:0;overflow-wrap:anywhere;'
            f'hyphens:auto">{t(wert)}</span>'
            f'<span style="font-size:24px;color:{TEXT_2}">{t(pfeil)}</span></div>'
            + (zeile_html or f'<div style="font-size:14px;color:{TEXT_2};line-height:1.5">{t(zeile)}</div>')
            + (f'<details><summary style="cursor:pointer;font-size:13px;color:{TEXT_3}">Instrumente</summary>'
               f'<div style="margin-top:8px">{mehr}</div></details>' if mehr else "") + '</div>')


ANF_ZEIGEN = 12                       # Anführer-Karte: höchstens 12 kranke Titel mit Namen


def datum_kurz(iso):
    """„2026-12-04“ → „04.12.“"""
    import datetime
    return f"{datetime.date.fromisoformat(iso):%d.%m.}"


def _anfuehrer_karte():
    """Die Liste der Anführer als Markt-Ampel (anfuehrer.py, einstieg38.py; Micky 05.12.2026: ersetzt die alte Markt-Ampel)
    – Anteil der Anführer von vor 10 Tagen, die heute unter dem EMA 20 schließen, dazu das eigene Feedback. Ebene Tag."""
    import anfuehrer
    import rueckenwind
    a = ((rueckenwind.laden() or {}).get("anfuehrer") or {})
    li, fb = a.get("liste"), a.get("feedback")
    if not li:
        grund = a.get("fehler") or "noch kein Nachtlauf mit der Liste"
        return (f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:16px 24px;margin-bottom:16px;'
                f'color:{TEXT_2}">Anführer · Markt-Ampel: {t(grund)}</div>')
    farbe = {"grün": GRUEN, "gelb": GELB, "rot": ROT}[li["ampel"]]
    wort = {"grün": "Anführer gesund – Einstiege tragen", "gelb": "Anführer wanken – Einstiege ohne gemessenen Vorteil",
            "rot": "Anführer fallen – Einstiege ohne gemessenen Vorteil"}[li["ampel"]]
    pz = zahl(li["krank"] * 100, 0)
    fb_satz = ""
    if fb and fb.get("anteil") is not None:
        fb_satz = (f' · Feedback: {fb["ausgestoppt"]} von {fb["n"]} Einstiegen der Truppe (20 Tage) ausgestoppt'
                   + (" – ⚠️ Warnung (ab 40 %: −0,19 R, 0 von 4)" if fb["warnung"] else ""))
    elif fb:
        fb_satz = f' · Feedback: erst {fb.get("n", 0)} Einstiege der Truppe im Fenster (zählt ab {anfuehrer.FEEDBACK_MIN})'
    unter = ", ".join(li["unter"][:ANF_ZEIGEN]) + (" …" if len(li["unter"]) > ANF_ZEIGEN else "")
    return (f'<div style="background:{KARTE};border:2px solid {farbe};border-radius:12px;padding:20px 24px;margin-bottom:16px">'
            f'<div style="font-size:13px;color:{TEXT_3};letter-spacing:0.06em;text-transform:uppercase">Anführer · Markt-Ampel · '
            f'gemessen</div><div style="display:flex;align-items:center;gap:14px;margin-top:8px">'
            f'<span style="width:28px;height:28px;border-radius:50%;background:{farbe};flex-shrink:0"></span>'
            f'<span style="font-size:28px;font-weight:600">{wort}</span></div>'
            f'<div style="font-size:15px;color:{TEXT_2};margin-top:8px;line-height:1.5">{li["krank"] * li["n"]:.0f} von {li["n"]} '
            f'Anführern ({pz} %) schließen unter dem EMA 20 · 🟢 unter 30 % · 🟡 30–50 % · 🔴 darüber{t(fb_satz)} · '
            f'Ebene Tag, Schluss {datum_kurz(li["tag"])}</div>'
            f'<div style="font-size:13px;color:{TEXT_3};margin-top:6px">Liste nach Martin Luk: die 100 stärksten Titel über '
            f'22 Tage von vor 10 Tagen ({"Luks Scanner: ADR ≥ 5 %, Umsatz ≥ 50 Mio $" if li["fassung"] == "Luk" else "weite Fassung: ADR ≥ 4 %, Umsatz ≥ 10 Mio $"}). '
            f'Gemessen (einstieg47, 10 Jahre, Einstiege E1–E7 der Kraft mit Rang ≥ {_s("rang")} bei steigendem Gelände): 🟢 +1,11 R · '
            f'🟡 +1,02 R · 🔴 +0,69 R, je 4 von 4 (beliebiger Tag +0,43). Ohne steigendes Gelände tragen die Einstiege auch '
            f'bei 🟢 nicht – das Gelände entscheidet. Unter dem EMA 20: {t(unter) or "–"}</div></div>')   # Layout


def _markt_spalten(mm):
    """Markt-Kachel (Micky 26.11.2026: Lagebild in drei Schichten): oben Spitze und Heer, die die Ampel bestimmen, darunter
    S&P 500 und Nasdaq untereinander (seit 09.12.2026; nebeneinander lief der Text über den Rand) – je Index Livermores Spalte mit ✓/✗ (bestätigt die Lage oder nicht), der Zirkel
    als Zeichen (Phase und Halt: 🏰 hält · 🌊 Welle · ⛈️ Sturm, Zeichen in Klartext); unten Hochs : Tiefs."""
    import zeichen
    schichten = "".join(
        f'<div style="font-size:14px;color:{TEXT}">{wort}: <b>{x["auf"]}</b> im Vormarsch · <b>{x.get("pause", 0)}</b> in der Gefechtspause · <b>{x["ab"]}</b> im Rückzug</div>'
        for wort, x in (("Spitze (Garde und Angriff)", mm.get("fuehrer")), ("Heer (alle Titel)", mm.get("heer"))) if x)
    spalten = []
    for name, x in (mm.get("indizes") or {}).items():
        seite_k = zeichen.KEIM_SEITE.get(x.get("phase"), "schwäche")
        seite_t = "stärke" if seite_k == "schwäche" else "schwäche"
        sym, wort, _ = zeichen.halt(x)
        zeilen_ = ([(sym, wort)] if sym else []) + \
                  [("dagegen:", zeichen.klartext(k, seite_k)) for k in x.get("keim") or []] + \
                  [("dafür:", zeichen.klartext(k, seite_t)) for k in x.get("traegt") or []]   # 06.12.2026: nicht „trägt“ (= gemessen)
        phase = f'Zirkel: Jahreszeit {x["wort"]}' if x.get("wort") else "Zirkel: jung"
        b_ = x.get("bestaetigt", "")
        spalten.append(
            f'<div style="display:flex;flex-direction:column;gap:4px;min-width:0">'   # 09.12.2026: untereinander statt nebeneinander
            f'<div style="font-size:13px;color:{TEXT_3}">{t(name)}</div>'
            f'<div style="display:flex;align-items:center;gap:8px">{punkt(x["ampel"], PUNKT_KLEIN)}'
            f'<span style="font-size:15px;font-weight:600">{t(x.get("spalte") or "")}</span></div>'
            + (f'<div style="font-size:13px;color:{GRUEN if b_ == "✓" else GELB}">{b_} '
               f'{"bestätigt den Markt" if b_ == "✓" else "bestätigt den Markt nicht"}</div>' if b_ else "")
            + f'<div style="font-size:13px;color:{TEXT_2}">{t(phase)} ({t(x.get("name") or "")})</div>'
            + "".join(f'<div style="font-size:13px;color:{TEXT_2};line-height:1.4">{z} {t(k)}</div>'
                      for z, k in dict.fromkeys(zeilen_))
            + ("" if zeilen_ else f'<div style="font-size:13px;color:{TEXT_3}">keine Zeichen gemessen</div>')
            + '</div>')
    hochs = (f'<div style="font-size:13px;color:{TEXT_2};border-top:1px solid {RAND};padding-top:6px">'
             f'neue 52-Wochen-Hochs : Tiefs {mm["hochs"]} : {mm["tiefs"]}</div>' if mm.get("hochs") is not None else "")
    return (f'<div style="display:flex;flex-direction:column;gap:2px;margin-bottom:8px">{schichten}</div>'
            f'<div style="display:flex;flex-direction:column;gap:12px">{"".join(spalten)}</div>' + hochs)


BLUT_RANG = 80   # 🩸 ab VIX-Rang 80 von 100 (10 Jahre): gemessen 01.12.2026 (alte Setups) und 03.12.2026 (E1–E5, einstieg22)


def blut(m):
    """🩸 Blut auf den Straßen (Rothschild; Marks: gierig, wenn andere ängstlich sind) – ein Zeichen statt einer Ampel
    (Micky 01.12.2026): nur wenn der VIX-Rang in 10 Jahren ab 80 steht, sonst "". Gemessen (Ebene Tag, Long-Setups,
    robust): VIX-Rang ab 80 E70 1,62 · 50–80 1,25 · unter 50 1,10; in 3 von 4 Zeitabschnitten vorn, 2022 nicht
    (die Angst hielt monatelang an). Mit E1–E5 und Kronleuchter-Exit (einstieg22.py, 03.12.2026): alle Titel +1,12 R gegen
    +0,36 bei Rang < 50, 3 von 4 Abschnitten vorn; in der Truppe (Gelände steigt) +1,48 gegen +0,62, aber nur 1 von 4 –
    getragen von 2020–21. Wirkt auf den ganzen Markt, nicht auf einzelne Titel."""
    if not m or m.get("vix_rang") is None or m["vix_rang"] < BLUT_RANG:
        return ""
    return (f'🩸 Blut auf den Straßen: Angstindex {zahl(m["vix"], 1)}, Rang {zahl(m["vix_rang"], 0)} von 100 in 10 Jahren '
            f'– die Herde hat Angst. Gemessen (E1–E5, alle Titel): Einstiege {_m("blut")} bei Ruhe, in 3 von 4 '
            f'Zeitabschnitten vorn; 2022 hielt die Angst monatelang an. In der Truppe bei steigendem Gelände nur 1 von 4.')


def _pendel_instrumente(m):
    """Die Instrumente des Pendels als Ampeln: Name → (Ampel, Text). Der Angstindex steht seit 01.12.2026 nicht mehr
    als Ampel hier (gemessen ist hohe Angst eher Chance als Gefahr), sondern als Zeichen 🩸 (blut). Die Levy-Zeile
    (S&P 500 zum 26-Wochen-Schnitt) ist seit 03.12.2026 entfernt: gemessen ohne Wirkung (einstieg21.py)."""
    stress = lambda rang: "grün" if rang >= STRESS_GRUEN else "gelb" if rang >= STRESS_GELB else "rot"   # noqa: E731
    return {
        "Kreditrisiko": (stress(m["kredit_rang"]),
                         f'Hochzins gegen Staatsanleihen: Rang {zahl(m["kredit_rang"], 0)} von 100 in 10 Jahren '
                         f'(100 = ruhig), {"+" if m["kredit_4w"] >= 0 else "−"}{zahl(abs(m["kredit_4w"]), 1)} Punkte in 4 Wochen'),
        "Marktbreite": ("grün" if m["breite"] >= BREITE_GRUEN else "gelb" if m["breite"] >= BREITE_GELB else "rot",
                        f'{zahl(m["breite"], 0)} % über GD200, vor 4 Wochen {zahl(m["breite"] - m["breite_4w"], 0)} %'),
    }


def _bewegung(vorher, jetzt):
    """Wie sich das Pendel in 4 Wochen bewegt hat, in Worten statt Pfeil."""
    if vorher == jetzt:
        return f"Seit 4 Wochen unverändert {jetzt}."
    schritt = (lage.ZONEN.index(jetzt) - lage.ZONEN.index(vorher)) % len(lage.ZONEN)
    if schritt <= 3:  # Layout
        return f"Vor 4 Wochen {vorher}: Der Zyklus läuft weiter."
    if vorher in ("Überhitzung", "Topbildung"):
        return f"Vor 4 Wochen {vorher}: Das Pendel schwingt zurück, die Überhitzung baut sich ab."
    if vorher in ("Frühe Erholung", "Gesunder Aufwärtstrend"):
        return f"Vor 4 Wochen {vorher}: Die Erholung hat einen Rückschlag erlitten."
    return f"Vor 4 Wochen {vorher}: Das Pendel schwingt zurück."


ABLAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", "uebersicht.pkl.gz")


def ablegen(teile):
    """Vom Abendlauf gebaute Übersicht (ohne Kartentisch) speichern – die App zeigt sie dann sofort."""
    import gzip
    import pickle
    os.makedirs(os.path.dirname(ABLAGE), exist_ok=True)
    tmp = f"{ABLAGE}.{os.getpid()}.neu"
    with gzip.open(tmp, "wb", compresslevel=3) as f:  # Layout
        pickle.dump(teile, f)
    os.replace(tmp, ABLAGE)


def abgelegt():
    """Gespeicherte Übersicht als (Teile, veraltet) oder None (fehlt, älter als 30 Stunden oder älter als das Depot).
    Veraltet = vor der letzten Programmänderung gebaut: wird sofort gezeigt, nachtlauf.py --seiten baut sie im
    Hintergrund neu (09.11.2026)."""
    import gzip
    import pickle
    import depot
    import zonenseite
    try:
        zeit = os.path.getmtime(ABLAGE)
        if time.time() - zeit > 30 * 3600 or (os.path.exists(depot.DATEI) and zeit < os.path.getmtime(depot.DATEI)):  # Layout
            return None
        with gzip.open(ABLAGE, "rb") as f:
            return pickle.load(f), zeit < zonenseite.codezeit()
    except Exception:  # noqa: BLE001
        return None


def veraltet():
    """Fehlt die abgelegte Übersicht oder ist sie älter als das Programm?"""
    import zonenseite
    try:
        return os.path.getmtime(ABLAGE) < zonenseite.ablage_grenze()
    except OSError:
        return True


def seite_uebersicht():
    start = time.time()
    q, p = lage.quadrant(), lage.pendel()
    br = marktdaten.breite()
    breite_zeichen = marktdaten.breite_pruefung()       # Plausibilitätswächter (Abdeckung, Sprünge, Quelle)
    m = p["messwerte"]
    stand = br.index[-1]

    w, i = q["wachstum"], q["inflation"]

    def achse(name, a):
        zahl_dafuer = a["steigt"] if a["richtung"] == "steigt" else a["fällt"]
        return f'{name} {a["richtung"]} ({zahl_dafuer} von {a["von"]})'

    amtlich = (f'Amtliche Zahlen noch Quad {q["amtlich"]}: Wechsel möglich.' if q["wechsel_moeglich"]
               else f'Amtliche Zahlen bestätigen Quad {q["amtlich"]}.')
    quad_zeile = f'{achse("Wachstum", w)}, {achse("Inflation", i)}. {amtlich} Typische Führer: {q["fuehrer"]}.'

    instr = _pendel_instrumente(m)
    gegen = [n for n, (a, _) in instr.items() if a != "grün"]
    pendel_zeile = _bewegung(p["vor_4_wochen"], p["zone"])
    if breite_zeichen:
        pendel_zeile += " 🟡 Marktbreite unsicher – Zone nur unter Vorbehalt."
    if p["ampel"] == "grün" and gegen:
        pendel_zeile += " Gegenstimmen: " + ", ".join(gegen) + "."
    import zirkel
    try:                                         # Markt-Ampel: Lagebild in drei Schichten (26.11.2026)
        mm = zirkel.markt()
    except Exception:  # noqa: BLE001
        mm = None
    markt_mehr = "".join(ampelzeile(f'{n}: {x.get("spalte", "")} {x.get("bestaetigt", "")} · Zirkel {x["name"]} ({x["wort"]})',
                                    "grau",              # gemessen ohne Beitrag zum Gelände (einstieg27)
                                    " · ".join([f"trägt – {y}" for y in x.get("traegt") or []]
                                               + [f"Keim – {y}" for y in x.get("keim") or []]) or "keine Zeichen gemessen")
                         for n, x in ((mm or {}).get("indizes") or {}).items())
    pendel = "".join(ampelzeile(n, a, x) for n, (a, x) in instr.items())
    import einstieg                              # die eine gemessene Ampel: seit 08.12.2026 der Hai-Radar (Marktphase)
    TAUSEND = 1000                               # Layout: Erstanträge in Tausend
    mk = einstieg.markt()
    gelaende = ""
    if mk:
        gw, w = mk["gelaende"], mk["waechter"]
        farbe_g = {"surfen": GRUEN, "see": GELB, "haie": ROT}[mk["phase"]]
        sb_ = einstieg.schub() or {}
        schub_g = (f'<div style="font-size:15px;color:{TEXT};margin-top:8px;line-height:1.5">{t(einstieg.schub_text(gw["schub"]))}'
                   f'</div>' if gw.get("schub") else
                   f'<div style="font-size:14px;color:{TEXT_2};margin-top:8px">⚡ Zweig-Schub: keiner in den letzten '
                   f'{einstieg.SCHUB_GILT} Tagen · Anteil steigender Titel im Revier (10-Tage-Schnitt) '
                   f'{zahl(sb_["ema"] * 100, 0)} % – Schub, wenn er in höchstens {einstieg.SCHUB_FENSTER} Tagen von unter '
                   f'{zahl(einstieg.SCHUB_TIEF * 100, 0)} % auf über {zahl(einstieg.SCHUB_HOCH * 100, 1)} % springt '
                   f'(Verstärker bei steigendem Gelände, einstieg52/54)</div>' if sb_.get("ema") is not None else "")

        def zeile_(farbe, text):
            return (f'<div style="font-size:15px;color:{TEXT_2};margin-top:8px;line-height:1.5;display:flex;gap:8px">'
                    f'<span style="width:10px;height:10px;border-radius:50%;background:{farbe};flex-shrink:0;margin-top:7px">'
                    f'</span><span>{text}</span></div>')   # Layout
        z_ = w.get("zins")
        zins = (zeile_(ROT if z_["laut"] else GRUEN,
                       f'<b>Wächter Zinsdruck {"laut" if z_["laut"] else "ruhig"}</b> – US-Staatsanleihen 7–10 Jahre '
                       f'({einstieg.ZINS_ETF}) {zahl(z_["kurs"])} {"unter" if z_["kurs"] < z_["linie"] else "über"} ihrer 200er '
                       f'{zahl(z_["linie"])}, die {"fällt" if z_["linie"] < z_["linie_vor"] else "steigt"} (vor 20 Tagen '
                       f'{zahl(z_["linie_vor"])}) · laut, wenn unter fallender 200er: die Zinsen steigen im Trend (wie 2022) · '
                       f'Schluss {z_["tag"]:%d.%m.}') if z_ else zeile_(TEXT_3, "Wächter Zinsdruck: keine Daten"))
        a_ = w.get("arbeit")
        arbeit = (zeile_(ROT if a_["laut"] else GRUEN,
                         f'<b>Wächter Arbeitsmarkt {"laut" if a_["laut"] else "ruhig"}</b> – Erstanträge auf '
                         f'Arbeitslosenhilfe im 4-Wochen-Schnitt {zahl(a_["schnitt"] / TAUSEND, 0)} Tsd., '
                         f'{zahl(a_["abstand"] * 100, 0)} % über ihrem Jahrestief {zahl(a_["tief"] / TAUSEND, 0)} Tsd. · laut ab '
                         f'{zahl(einstieg.ARBEIT_SCHWELLE * 100, 0)} %: eine Rezession droht (wie 2008) · Woche bis '
                         f'{a_["woche"]:%d.%m.}') if a_ else zeile_(TEXT_3, "Wächter Arbeitsmarkt: keine Daten"))
        fr = mk.get("frueh") or {}
        frueh = (zeile_(GRUEN, "🌅 <b>Frühzeichen</b> – " + " und ".join(x for x, ja in (("der MACD des S&amp;P dreht unter null",
                                                                                         fr.get("macd")),
                                                                                        ("ein Lowry-90-%-Tag (Panikkauf nach "
                                                                                         "Panikverkauf)", fr.get("lowry"))) if ja)
                        + f": in der Korrektur ohne Haie gemessen {_m('fruehzeichen')} (einstieg56)")
                 if mk["phase"] == "see" and (fr.get("macd") or fr.get("lowry")) else "")
        gelaende = (f'<div style="background:{KARTE};border:2px solid {farbe_g};border-radius:12px;padding:20px 24px;'
                    f'margin-bottom:16px">'
                    f'<div style="font-size:13px;color:{TEXT_3};letter-spacing:0.06em;text-transform:uppercase">Marktphase heute · '
                    f'Hai-Radar · gemessen</div><div style="display:flex;align-items:center;gap:14px;margin-top:8px">'
                    f'<span style="font-size:34px;line-height:1">{mk["zeichen"]}</span>'
                    f'<span style="font-size:28px;font-weight:600">{t(mk["name"])}</span></div>'
                    + zeile_(GRUEN if gw["steigt"] else ROT,
                             f'<b>Gelände {"steigt" if gw["steigt"] else "steigt nicht"}</b> – S&amp;P 500 {zahl(gw["kurs"])} '
                             f'{"über" if gw["kurs"] > gw["linie"] else "unter"} seiner 200-Tage-Linie {zahl(gw["linie"])}, die '
                             f'{"höher" if gw["linie"] > gw["linie_vor"] else "nicht höher"} steht als vor 20 Tagen '
                             f'({zahl(gw["linie_vor"])}) · so seit {gw["seit"]:%d.%m.%Y} · Schluss {gw["tag"]:%d.%m.}')
                    + zins + arbeit + frueh + schub_g
                    + f'<div style="font-size:13px;color:{TEXT_3};margin-top:8px">Gemessen ({t(mk["name"].split(" – ")[0])}): '
                      f'{t(mk["messung"])}. Die Wächter zählen nur, wenn das Gelände nicht steigt – bei steigendem Gelände ist '
                      f'Zinsdruck kein Hai (+1,08 R). Ebene Tag; Einstiege 10 Jahre, S&amp;P 20 Jahre (einstieg57/58).</div></div>')   # Layout
    gelaende += _anfuehrer_karte()                # die zweite gemessene Ampel (einstieg38, Micky 05.12.2026)
    kacheln = [                                  # Beschreibung, nicht gemessen: ohne Ampelfarbe (grau)
        _kachel("Markt (Notizbuch) · Lesekarte, gemessen ohne Vorteil", "grau", mm["wort"], "", "", markt_mehr,
                (f'<div style="font-size:14px;color:{TEXT};line-height:1.5">{t(blut(m))}</div>' if blut(m) else "")
                + f'<div style="font-size:12px;color:{TEXT_3}">Spitze und Heer im Notizbuch – gemessen ohne Beitrag zum '
                  f'Gelände (einstieg27: Einstiege bei „Vormarsch“ +0,77 R, alle +0,75 R)</div>'
                + _markt_spalten(mm))
        if mm else "",   # eine Ampel (Micky 12.11.2026), seit 26.11.2026 Spitze und Heer
        _kachel("Moral der Truppe · Beschreibung", "grau", p["zone"], "", pendel_zeile, pendel),
        _kachel("Wirtschaftswetter · Beschreibung", "grau",
                f'Quad {q["quad"]} · {q["name"]}', "", quad_zeile),
    ]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "werkzeuge"))
    import nachtlauf
    _nacht = nachtlauf.stand()
    kopf = (f'<header style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;'
            f'gap:16px;border-bottom:1px solid {RAND};padding-bottom:16px">'
            f'<div style="display:flex;flex-direction:column;gap:4px">'
            f'<div style="font-size:13px;letter-spacing:0.12em;text-transform:uppercase;color:{TEXT_3}">MARAGA INVESTMENT APP</div>'
            f'<h1 style="margin:0;font-size:32px;font-weight:600">Lage · Darf ich angreifen?</h1></div>'
            f'<div style="display:flex;gap:16px;font-size:14px;color:{TEXT_2}">'
            f'<span>Stand {stand:%d.%m.%Y}</span>'
            f'<span title="Datenampel aus dem Protokoll des Nachtlaufs (daten/nachtlauf/protokoll.json)" '
            f'style="display:flex;gap:6px;align-items:center">{punkt(_nacht[0], 10)}{t(_nacht[1])}</span>'  # Layout
            f'<span style="font-family:monospace;color:{TEXT_3}">geladen in {zahl(time.time() - start, 1)} s</span>'
            f'</div></header>')
    leiste = (f'<section aria-label="Lageleiste" style="display:grid;grid-template-columns:repeat(auto-fit,'
              f'minmax(240px,1fr));gap:16px">{"".join(kacheln)}</section>')

    try:
        quad_bild = quadbild.bild(q, quadbild.verlauf(lage))
    except Exception:  # noqa: BLE001 – ohne Bild bleibt die Kachel
        quad_bild = ""
    try:
        abgleich = quad_abgleich(q)
    except Exception:  # noqa: BLE001
        abgleich = ""
    from gestaltung import klapp
    einzeln = klapp("Wirtschaftswetter im Einzelnen", f"Dalio-Quad mit Spur, Instrumenten und Abgleich mit den Sektoren · "
                    f"heute Quad {q['quad']} · {q['name']}", quad_bild + abgleich)
    return {"lage": seite(kopf + '<div style="height:16px"></div>' + gelaende + leiste + '<div style="height:12px"></div>'
                          + einzeln, unten=12)}  # Layout (Seite Lage seit 03.12.2026)
