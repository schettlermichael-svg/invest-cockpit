"""Bausteine der Seiten Einstiege, Truppen und Strömung (bis 03.12.2026 eine Seite „Rückenwind“; Modul rueckenwind_seite, Rechnung in kern/rueckenwind.py) (Konzept: KONZEPT_RUECKENWIND.md, 09.11.2026) – nur dieses Setup, getrennt von den Systemen.

Bausteine für app.py: kopf (Lage in Zahlen), wetterkarte (Feld je Gruppe in den letzten 5 Wochen, seit 10.11.2026),
gruppen (Tabelle nach Geldfluss), liste (alle Titel in der Rangfolge des Rückenwinds, 21.11.2026).
Daten: kern/rueckenwind.py (Nachtlauf).
"""
import os
import sys

import pandas as pd

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "kern"))

from gestaltung import BLAU, GELB, GRUEN, KARTE, RAND, ROT, TEXT, TEXT_2, TEXT_3, seite, t, zahl  # noqa: E402

from rueckenwind import KLASSEN, klasse, laden, richtung  # noqa: E402  eine Quelle (rueckenwind)
FELD_FARBE = {"Führend": GRUEN, "Erstarkend": BLAU, "Ermüdend": GELB, "Abgehängt": ROT}
# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────
KOPF_SCHRIFT = 12        # Schriftgröße der Kopfzeile
KOPF_ABSTAND = 8         # Abstand der Kopfzeile
KARTE_RAND = 8           # Rand der Wetterkarte
TERMIN_TAGE_ZEIGEN = 60  # „in n T.“ zeigen bis 60 Tage
THEMA_ZEICHEN = 40       # Layout: Thema höchstens 40 Zeichen


def _fn(f):
    return FELD_TEXT[f].split(" · ")[0] if f in FELD_TEXT else f


FELD_TEXT = {"Führend": "Führend · Geld ist drin", "Erstarkend": "Erstarkend · Geld fließt zu",
             "Ermüdend": "Schwächelnd · Geld fließt ab", "Abgehängt": "Zurückfallend · Geld ist weg"}
PUNKT = {"grün": "🟢", "gelb": "🟡", "rot": "🔴", "grau": "⚪"}




def kopf(erg, titel=True):
    """Kopf der Seite Truppen: Stand, Zähler je Klasse der Schlachtordnung, dreifacher Rückenwind, Überdehnung.
    titel=False: ohne eigene Überschrift (die Seite setzt sie selbst)."""
    from collections import Counter
    n = Counter(klasse(x) for x in erg["titel"].values())
    drei = len(dreifach_liste(erg))
    ue_ = [x.get("ueberdehnung") or {} for x in erg["titel"].values()]            # Überdehnung auf einen Blick (03.12.2026)
    n_ue = sum(1 for u in ue_ if u.get("stand") in ("über", "wirkt") and not u.get("an50"))
    n_50 = sum(1 for u in ue_ if u.get("an50"))
    felder = Counter(g["feld"] for g in erg["gruppen"] if g["art"] == "Branche")
    return seite(
        '<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px">'
        + (f'<h1 style="margin:0;font-size:30px;color:{TEXT}">Rückenwind</h1>' if titel else '<span></span>')
        + f'<div style="color:{TEXT_2};font-size:14px">Stand {pd.Timestamp(erg["stand"]):%d.%m.%Y} · '
        f'{len(erg["titel"])} Titel gerechnet'
        + (f' · {len(erg.get("ohne_daten") or [])} ohne Daten' if erg.get("ohne_daten") else "")
        + '</div></div>'
        f'<p style="color:{TEXT_2};font-size:15px;margin:8px 0 14px">Wer hat Kraft und Nachschub? Schlachtordnung aus '
        f'Front (RS) und Nachschub (Geld der Branche), dazu ▲▲▲ und die Überdehnung. Alle Titel, nichts gefiltert.</p>'
        f'<div style="display:flex;flex-wrap:wrap;gap:12px">'
        + "".join(f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;'
                  f'min-width:150px"><div style="color:{TEXT_2};font-size:13px">{k}</div>'
                  f'<div style="color:{f};font-size:26px;font-weight:600">{v}</div></div>'
                  for k, v, f in (("Dreifacher Rückenwind", drei, GRUEN),
                                  *((f"{i} · {name}", n.get(i, 0), KLASSEN_FARBE[i - 1])
                                    for i, name in enumerate(KLASSEN, 1)),
                                  ("⚠️ Überdehnt", n_ue, ROT), ("↘ An der 50er heute", n_50, GRUEN)))
        + f'</div><p style="color:{TEXT_3};font-size:13px;margin:10px 0 0">Branchen: '
        + " · ".join(f"{FELD_TEXT[k].split(' · ')[0]} {felder.get(k, 0)}" for k in FELD_TEXT) + '</p>', oben=KOPF_SCHRIFT, unten=KOPF_ABSTAND)


def _name(g):
    """Deutscher Name der Gruppe; Themen tragen die Namen ihrer Mitglieder – dort der erste Teil."""
    if g["art"] == "Branche":
        try:
            import namen_de
            return namen_de.branche(g["name"]) or g["name"]
        except Exception:  # noqa: BLE001
            return g["name"]
    return g["name"].split(" · ")[0] if g["art"] == "Thema" else g["name"]


def _wochenfeld(punkt):
    import sektoren
    return sektoren.feld(punkt[0], punkt[1])


def setups():
    """Einstieg jedes Titels aus dem letzten Zirkel-Lauf als Klartext ({Ticker: „🟢 E2 Enge · ▲▲▲“}): Stufe und Einstieg
    (zirkel.einstieg_wort, eine Regel für Liste, Titelseite und Morgenmeldung; 02.12.2026), ▲▲▲. Der Gegenwind der
    Branche (Zirkel, ungemessen) steht seit 03.12.2026 nicht mehr am Einstieg."""
    import einstieg
    import zirkel
    rw = (laden() or {}).get("titel") or {}
    steigt = einstieg.gelaende()
    return {tk: " · ".join(x for x in (zirkel.einstieg_wort(tk, f["trade"], rw, steigt), zirkel.dreifach(tk, f["trade"], rw))
                           if x)
            for tk, f in zirkel.feld().items() if f.get("trade")}


def _mitglieder(erg, art, g, setup, drei):
    """Die Titel einer Gruppe als aufklappbare Liste (10.11.2026): nach RS-Rang, mit Klasse, Tempo, Setup und Link.
    Knapp gehalten (Stil einmal in MITGLIEDER_STIL), damit die Wetterkarte mit allen Titeln schnell lädt."""
    import watchlists
    feld = {"Sektor": "sektor", "Branche": "branche", "Thema": "thema"}[art]
    wl = watchlists.laden()
    liste = sorted(((tk, x) for tk, x in erg["titel"].items() if x.get(feld) == g["name"]), key=lambda p: -p[1]["rang"])
    if not liste:
        return '<div class="mg"><i>keine Titel mit Daten</i></div>'
    zeilen = []
    for tk, x in liste:
        k = klasse(x)
        s_ = setup.get(tk)
        zeilen.append(f'<div><b>{_marke(tk, wl, " ")}{tk}{" ▲▲▲" if tk in drei else ""}{" ⚡" if x.get("rs_tempo_spitze") else ""}</b>'
                      f'<span class="k{k or ""}">{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</span><span>{x["rang"]}</span>'
                      f'<span>{"+" if x["tempo"] >= 0 else ""}{x["tempo"]}</span>'
                      f'<span{"" if s_ else " class=o"}>{t(s_.replace(" · ▲▲▲", "")) if s_ else "kein Einstieg"}</span>'
                      f'<a href="?seite=Titelseite&t={tk}" target="_blank">Titelseite →</a></div>')
    return ('<div class="mg"><div class="k"><span>Titel</span><span>Klasse</span><span>RS-Rang</span><span>Tempo</span>'
            '<span>Einstieg</span><span></span></div>' + "".join(zeilen)
            + '<p>nach RS-Rang · Tempo = RS-Rang heute gegen vor 4 Wochen · ◆ Watchlist · ▲▲▲ dreifacher Rückenwind · '
              '⚡ RS-Linie in 4 Wochen unter den besten 10 %</p></div>')


KLASSEN_FARBE = (GRUEN, GRUEN, GELB, GELB, ROT)   # Garde, Angriff grün · Einzelkämpfer, Vorhut gelb · Rückzug rot
MITGLIEDER_STIL = (
    f"<style>.mg{{margin:4px 0 12px 12px;padding:8px 12px;border-left:2px solid {RAND};font-size:13px}}"
    f".mg>div{{display:grid;grid-template-columns:110px 140px 70px 80px 1fr 90px;gap:8px;align-items:center;"
    f"padding:3px 0;border-bottom:1px dotted {RAND};color:{TEXT_2}}}"
    f".mg>div.k{{font-size:11px;color:{TEXT_3};border:0}}.mg b{{color:{TEXT}}}.mg a{{color:{BLAU};text-decoration:none}}"
    + "".join(f".mg .k{i}{{color:{f}}}" for i, f in enumerate(KLASSEN_FARBE, 1)) + f".mg .o,.mg i{{color:{TEXT_3}}}"
    f".mg p{{color:{TEXT_3};font-size:12px;margin:6px 0 0}}.wk summary{{list-style:none}}"
    f".wk summary::-webkit-details-marker{{display:none}}</style>")


def _zirkel_pille(z):
    """Die Lage einer Gruppe als Zirkel (Micky 23.11.2026, ersetzt den Auktions-Zustand): Phase mit Keim, beim
    Darüberfahren die Zeichen, die tragen, und der Keim; ohne Zirkel „jung“."""
    if not z:
        return f'<span style="color:{TEXT_3};font-size:12px">ohne Zirkel</span>'
    farbe = {1: TEXT_2, 2: GRUEN, 3: GELB, 4: ROT}.get(z["phase"], TEXT_3)
    titel_ = " &#10;".join(t(f"trägt – {x}") for x in z.get("traegt") or []) + (" &#10;" if z.get("traegt") else "") + \
        " &#10;".join(t(f"Keim – {x}") for x in z.get("keim") or [])
    return (f'<span title="{titel_}" style="display:inline-block;border:1px solid {farbe};color:{farbe};'
            f'border-radius:999px;padding:1px 9px;font-size:12px;white-space:nowrap">{t(zirkel_wort(z))}</span>')


def wetterkarte(erg, art):
    """Wetterkarte der Strömung (10.11.2026, ersetzt die Punktwolke): je Gruppe eine Zeile mit dem Feld der letzten
    fünf Wochen als Kästchen und der Phase des Zirkels heute in Worten. Alle Gruppen, geordnet nach Feld heute –
    Erstarkend zuerst (dort entsteht die Strömung), dann Führend offen, Schwächelnd und Zurückfallend zugeklappt.
    Die Geld-Pille (Up/Down-Volumen der Gruppe) ist seit 01.12.2026 raus: gemessen verkehrt (dreifach2.py: Setups in
    Gruppen mit Zufluss 1,21, mit Abfluss 1,32); die Zahl steht beim Darüberfahren."""
    ordnung = ("Erstarkend", "Führend", "Ermüdend", "Abgehängt")
    gr = [g for g in erg["gruppen"] if g["art"] == art]
    setup, drei = setups(), {tk for tk, _ in dreifach_liste(erg)}
    kopf = (f'<div style="display:grid;grid-template-columns:minmax(140px,260px) repeat(5,30px) 1fr;gap:6px;'
            f'font-size:11px;color:{TEXT_3};padding:0 0 4px">'
            f'<span>{art}</span><span>−4</span><span>−3</span><span>−2</span><span>−1</span><span>heute</span>'
            f'<span>Jahreszeit</span></div>')
    teile = []
    for feld in ordnung:
        liste = sorted((g for g in gr if g["feld"] == feld),
                       key=lambda g: (g["seit_wochen"], -g["schwung"]) if feld == "Erstarkend" else (-g["staerke"],))
        zeilen = []
        for g in liste:
            kaestchen = "".join(f'<span title="{FELD_TEXT[_wochenfeld(p)].split(" · ")[0]}" style="height:20px;'
                                f'border-radius:4px;background:{FELD_FARBE[_wochenfeld(p)]}"></span>' for p in g["weg"])
            seit = g["seit_wochen"]
            wort = FELD_TEXT[feld].split(" · ")[0].lower()
            lage = ("neu " + wort if seit == 1 else f"seit {seit} Wochen {wort}")
            if g.get("stabil"):
                lage += " · ◇ stabil"
            if g.get("breite") is not None:          # folgen die Schwestern (13.11.2026)
                lage += f' · Breite {zahl(g["breite_vor4"], 0) if g.get("breite_vor4") is not None else "–"} → ' \
                        f'{zahl(g["breite"], 0)} %'
            if g.get("vorne"):
                lage += f' · vorne {g["vorne"][0]} von {g["vorne"][1]}'
            lage = _zirkel_pille(g.get("zirkel")) + " " + t(lage)
            info = (f'{_name(g)} · {g["anzahl"]} Titel · Stärke {zahl(g["staerke"], 1)} · Tempo {zahl(g["schwung"], 1)} · '
                    f'Rückschlag 8 Wochen {zahl(g.get("rueckschlag"), 1)} %'
                    + (f' · Volumen-Zufluss {zahl(g["zufluss"], 2)}-fach' if g.get("zufluss") else "")
                    + (f' · Mitglieder: {g["name"]}' if art == "Thema" else ""))
            zeilen.append(f'<details><summary title="{t(info)}" style="display:grid;cursor:pointer;'
                          f'grid-template-columns:minmax(140px,260px) repeat(5,30px) 1fr;gap:6px;'
                          f'align-items:center;padding:5px 0;border-bottom:1px solid {RAND};font-size:15px">'
                          f'<span style="color:{TEXT};white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'
                          f'{t(_name(g))} <span style="color:{BLAU};font-size:12px;border:1px solid {RAND};'
                          f'border-radius:6px;padding:0 5px">{g["anzahl"]} ▾</span></span>'
                          f'{kaestchen}<span style="color:{TEXT_2};font-size:14px">{lage}</span></summary>'
                          f'{_mitglieder(erg, art, g, setup, drei)}</details>')
        if not zeilen:
            continue
        titel_ = (f'<span style="color:{FELD_FARBE[feld]};font-weight:600;font-size:16px">{FELD_TEXT[feld]}</span>'
                  f'<span style="color:{TEXT_3};font-size:13px"> · {len(zeilen)}</span>')
        offen = " open" if feld in ("Erstarkend", "Führend") else ""
        teile.append(f'<details{offen} style="margin:10px 0"><summary style="cursor:pointer;padding:4px 0">{titel_}'
                     f'</summary><div style="margin-top:6px">{kopf}{"".join(zeilen)}</div></details>')
    legende_ = " · ".join(f'<span style="color:{FELD_FARBE[f]}">■</span> {FELD_TEXT[f].split(" · ")[0]}' for f in ordnung)
    return seite(MITGLIEDER_STIL + f'<div class="wk" style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:14px 18px">'
                 + "".join(teile)
                 + f'<div style="color:{TEXT_3};font-size:13px;margin-top:8px">{legende_} · je Kästchen eine Woche · '
                   f'Zahl hinter dem Namen = Titel im Revier, '
                   f'Klick auf die Zeile zeigt sie · Zahlen beim Darüberfahren</div>'
                 + "</div>", oben=KARTE_RAND, unten=KARTE_RAND)


def gruppen(erg, art):
    """Tabelle der Gruppen einer Art nach Geldfluss: Führend, Erstarkend (frisch zuerst), Schwächelnd, Zurückfallend."""
    reihen = []
    ordnung = {"Führend": 0, "Erstarkend": 1, "Ermüdend": 2, "Abgehängt": 3}
    for g in sorted((g for g in erg["gruppen"] if g["art"] == art),
                    key=lambda g: (ordnung[g["feld"]], g["seit_wochen"] if g["feld"] == "Erstarkend" else -g["staerke"])):
        reihen.append({"Feld": PUNKT[{"Führend": "grün", "Erstarkend": "grün", "Ermüdend": "gelb",
                                      "Abgehängt": "rot"}[g["feld"]]] + " " + FELD_TEXT[g["feld"]].split(" · ")[0],
                       art: g["name"], "seit Wochen": g["seit_wochen"],
                       "stabil": "◇ stabil" if g.get("stabil") else "",
                       "Rückschlag 8 Wo. %": g.get("rueckschlag"),
                       "vor 4 Wochen": FELD_TEXT[g["feld_vor4"]].split(" · ")[0],
                       "Titel": g["anzahl"]})   # Volumen-Zufluss raus (01.12.2026: gemessen verkehrt)
    return pd.DataFrame(reihen)


def _rs_linie(x):
    """Steigung der RS-Linie in 4 Wochen und davor, z. B. „+6,2 % (davor +1,1 %)“."""
    a, b = x.get("rs_tempo"), x.get("rs_vortempo")
    if a is None:
        return ""
    f = lambda v: f'{"+" if v >= 0 else "−"}{zahl(abs(v), 1)} %'   # noqa: E731
    return f(a) + (f" (davor {f(b)})" if b is not None else "")


def _zufluss(z, trocken=False):
    """Volumen für die Karte der Titelseite als Beschreibung ohne Farbe (01.12.2026: die Zufluss-Ampel ist gemessen
    verkehrt – Abfluss 1,31, Zufluss 1,22): „🏜️ trocken · Zufluss 1,12-fach“."""
    return " · ".join(x for x in ("🏜️ trocken" if trocken else "", f"Zufluss {zahl(z, 2)}-fach" if z else "") if x)


def dreifach_liste(erg):
    import rueckenwind
    return [(tk, x) for tk, x in erg["titel"].items() if rueckenwind.dreifach(x)]


def dreifach_block(erg):
    """Eigene Liste „▲▲▲ Dreifacher Rückenwind“ (Micky 23.11.2026; seit 01.12.2026 Kraft, Geld grün und führt). Seit
    03.12.2026 eine Tabelle ohne eigenen Einstiegsblock – die Einstiege aller Titel stehen auf der Seite Einstiege; hier
    je Titel Klasse, Einstieg (falls heute einer) und Überdehnung. Nach Klasse und Rang, nichts gefiltert."""
    import einstieg
    import watchlists
    import zirkel
    feld, wl = zirkel.feld(), watchlists.laden()
    rw, steigt = (erg or {}).get("titel") or {}, einstieg.gelaende()
    liste_ = sorted(dreifach_liste(erg), key=lambda p: (klasse(p[1]) or len(KLASSEN) + 1, -(p[1].get("rang") or 0)))
    if not liste_:
        return seite(f'<h3 style="margin:0">▲▲▲ Dreifacher Rückenwind</h3><p style="color:{TEXT_3}">heute kein Titel mit '
                     f'Kraft, Geld grün und führt – ▲▲▲ gibt es nur nach einer Korrektur des Markts</p>', oben=8, unten=0)   # Layout
    zeilen = []
    for tk, x in liste_:
        t_ = (feld.get(tk) or {}).get("trade")
        k = klasse(x)
        ein = zirkel.einstieg_wort(tk, t_, rw, steigt) if t_ else ""
        rang = f"🎖️ Elite · Rang {x['rang']}" if einstieg.elite(x) else f"Rang {x.get('rang', '–')}"
        zeilen.append(f'<tr><td><a href="?seite=Titelseite&t={tk}" target="_blank">{tk}</a>{t(_marke(tk, wl))}</td>'
                      f'<td>{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</td><td>{t(rang)}</td><td>{t(ein)}</td>'
                      f'<td>{t(einstieg.ueberdehnung_wort(x.get("ueberdehnung")))}</td></tr>')
    return seite(f'<h3 style="margin:0">▲▲▲ Dreifacher Rückenwind · {len(liste_)} Titel</h3>'
                 f'<p style="color:{TEXT_2};font-size:14px;margin:6px 0 8px">Kraft (Garde oder Angriff), Geld (Sektor und '
                 f'Branche) grün und führt aus der Korrektur – die stärkste Truppe (Setups E70 1,73 gegen 1,27). '
                 f'Gibt es nur nach einer Korrektur des Markts. Einstieg nur, wenn heute einer feuert.</p>'
                 f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">'
                 f'<tr style="color:{TEXT_3};text-align:left"><th>Titel</th><th>Klasse</th><th>Rang</th><th>Einstieg heute</th>'
                 f'<th>🌡️ Überdehnung</th></tr>{"".join(zeilen)}</table>', oben=8, unten=0)   # Layout


STUFE_NAME = {"voll": "Volle Stufe", "schwach": "Schwächer", "ohne": "Ohne gemessenen Vorteil"}
STOPP_ERKLAERUNG = ("Abstand zum Stopp (3 ATR unter dem Kauf): 🟢 bis 8 % · 🔴 darüber (Minervini) – kein Urteil über den "
                    "Einstieg, sondern über die Positionsgröße: je weiter der Stopp, desto weniger Stück bei gleichem Risiko")


def einstiege_block(erg):
    """Seite Einstiege (Micky 03.12.2026: „wo greife ich heute an?“): ALLE Einstiege E1–E5 am letzten Schluss über alle
    Titel, nach Stufe 🟢 🟡 ⚪, darin E1 vor E2 …, ▲▲▲ zuerst, dann Klasse und Rang (dieselbe Folge wie die
    Morgenmeldung); je Titel Klasse, Einstieg mit Überdehnung, Plan mit erklärter Stopp-Ampel. Dann Short: gefallene
    Anführer. Nichts gefiltert. Ebene Tag."""
    import einstieg
    import watchlists
    import zirkel
    import zonen
    feld, wl = zirkel.feld(), watchlists.laden()
    rw, steigt = (erg or {}).get("titel") or {}, einstieg.gelaende()

    def folge(tk):
        t_ = feld[tk]["trade"]
        s_ = zirkel.stufe(tk, t_, rw, steigt)
        return (einstieg.STUFE_FOLGE[s_[0]] if s_ else len(einstieg.STUFE_FOLGE), sorted(einstieg.EINSTIEGE).index(t_["art"]),
                not zirkel.dreifach(tk, t_, rw), klasse(rw.get(tk) or {}) or len(KLASSEN) + 1, -((rw.get(tk) or {}).get("rang") or 0))
    lang = sorted((tk for tk, f in feld.items() if (f.get("trade") or {}).get("art") in einstieg.EINSTIEGE), key=folge)
    kurz = sorted((tk for tk, f in feld.items() if (f.get("trade") or {}).get("art") == "anfuehrer"),
                  key=lambda tk: (-(klasse(rw.get(tk) or {}) or 0), (rw.get(tk) or {}).get("rang") or 0))
    gruppen_ = {k_: [] for k_ in einstieg.STUFE}
    for tk in lang:
        s_ = zirkel.stufe(tk, feld[tk]["trade"], rw, steigt)
        gruppen_[s_[0] if s_ else "ohne"].append(tk)
    wort = {"voll": "volle Stufe – Elite (Rang ≥ 90), Truppe Kraft, Gelände steigt",
            "schwach": "schwächer – E1 oder E2 bei Rang 70–89", "ohne": "ohne gemessenen Vorteil – Grund am Einstieg"}

    def tabelle(tks, short=False):
        z_ = []
        for tk in tks:
            t_, x = feld[tk]["trade"], rw.get(tk) or {}
            k = klasse(x)
            ein = zirkel.einstieg_wort(tk, t_, rw, steigt) + (" · ▲▲▲" if zirkel.dreifach(tk, t_, rw) else "")
            z_.append(f'<tr><td><a href="?seite=Titelseite&t={tk}" target="_blank">{tk}</a>{t(_marke(tk, wl))}</td>'
                      f'<td>{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</td><td>{t(ein)}</td>'
                      f'<td>{t(zonen.plan_kurz(t_, zahl))}</td></tr>')
        return (f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">'
                f'<tr style="color:{TEXT_3};text-align:left"><th>Titel</th><th>Klasse</th><th>Einstieg</th>'
                f'<th>Plan · {"Einstieg, Stopp, Frist" if short else "Kauf am Schluss, Stopp 3 ATR, Abstand"}</th></tr>'
                f'{"".join(z_)}</table>')
    teile = []
    for k_, tks in gruppen_.items():
        teile.append(f'<details{" open" if k_ != "ohne" else ""}><summary style="cursor:pointer;font-size:16px;'
                     f'font-weight:600;padding:6px 0">{einstieg.STUFE[k_]} {STUFE_NAME[k_]} '
                     f'({len(tks)}) <span style="font-weight:400;font-size:13px;color:{TEXT_3}">{t(wort[k_])}</span></summary>'
                     + (tabelle(tks) if tks else f'<p style="color:{TEXT_3};font-size:13px;margin:0">keiner</p>') + '</details>')
    teile.append(f'<details open><summary style="cursor:pointer;font-size:16px;font-weight:600;padding:6px 0">🐻 Short · '
                 f'gefallener Anführer ({len(kurz)}) <span style="font-weight:400;font-size:13px;color:{TEXT_3}">kurz und '
                 f'gezielt: höchstens {zonen.SHORT_FRIST} Tage</span></summary>'
                 + (tabelle(kurz, True) if kurz else f'<p style="color:{TEXT_3};font-size:13px;margin:0">keiner</p>') + '</details>')
    gel = (f'<b style="color:{GRUEN}">🟢 Gelände steigt – Einstiege tragen</b>' if steigt else
           f'<b style="color:{ROT}">🔴 Gelände steigt nicht – Einstiege ohne gemessenen Vorteil</b>')
    return seite(f'<h3 style="margin:0">🎯 Einstiege heute · {len(lang)} long · {len(kurz)} short</h3>'
                 f'<p style="color:{TEXT_2};font-size:14px;margin:6px 0 4px">{gel} · alle Titel, Ebene Tag, am letzten '
                 f'Schluss. Gemessen Ø R nach 70 Tagen (volle Stufe, Stopp 3 ATR): E1 +0,86 · E2 +0,83 · E3 +0,71 · E4 '
                 f'+0,66 · E5 +0,54 · beliebiger Tag +0,38. Zusatz ⚠️ überdehnt: E5 danach schwächer; ↘ an der 50er: '
                 f'Kauf wieder normal.</p><p style="color:{TEXT_3};font-size:13px;margin:0 0 8px">{t(STOPP_ERKLAERUNG)}</p>'
                 + "".join(teile), oben=8, unten=0)   # Layout


UEBER_GRUPPEN = (("an50", "↘", "An der 50er – heute", "überdehnt gewesen, heute höchstens 1 ATR über der 50er oder sie "
                                                       "berührt – Kauf dort wieder normal (+0,46 R statt +0,23)"),
                 ("über", "⚠️", "Überdehnt", "Schluss ab 10 ATR über der 350er – hier nicht kaufen, erst wieder an der 50er"),
                 ("wirkt", "⚠️", "Überdehnt, wirkt nach", "unter 10 ATR, aber die 50er noch nicht berührt – auch der "
                                                           "erste Rücksetzer ist noch zu früh"),
                 ("nah", "↗", "Nähert sich", "7–10 ATR über der 350er – noch keine Warnung (gemessen +0,52 R)"),
                 ("normalisiert", "✓", "Normalisiert", "nach der Überdehnung an der 50er – Kauf wieder normal (+0,45 R)"))


def ueberdehnung_block(erg, nur=None):
    """Überblick Überdehnung (Micky 03.12.2026: „ständig den Überblick haben, welche Titel sich auf eine Überdehnung
    zubewegen, wie weit sie davon entfernt sind oder ob diese bereits überdehnt sind … ebenso sehen, dass sich der Titel
    durch einen Rücksetzer wieder normalisiert hat“). Vier Gruppen (einstieg.ueberdehnung), je nach Klasse und Abstand;
    nichts gefiltert – jeder Titel außerhalb von „normal“ steht in genau einer Gruppe. Ebene Tag."""
    import einstieg
    import watchlists
    wl, titel_ = watchlists.laden(), (erg or {}).get("titel") or {}
    teile, gesamt = [], 0
    for stand, sym, name, erkl in UEBER_GRUPPEN:
        if nur and stand not in nur:
            continue
        def _in(u):
            return bool(u.get("an50")) if stand == "an50" else (u.get("stand") == stand and not u.get("an50"))
        liste_ = sorted(((tk, x) for tk, x in titel_.items() if _in(x.get("ueberdehnung") or {})),
                        key=lambda p: (klasse(p[1]) or len(KLASSEN) + 1, -p[1]["ueberdehnung"]["abstand"]))
        gesamt += len(liste_)
        zeilen = []
        for tk, x in liste_:
            u, k = x["ueberdehnung"], klasse(x)
            datum = (("50er heute berührt" if u.get("heute") else f'überdehnt seit {pd.Timestamp(u["seit"]):%d.%m.}')
                     if stand == "an50" else
                     f'seit {pd.Timestamp(u["seit"]):%d.%m.}' if stand in ("über", "wirkt") and u.get("seit") else
                     f'50er berührt {pd.Timestamp(u["normal_tag"]):%d.%m.}' if stand == "normalisiert" and u.get("normal_tag")
                     else "")
            zeilen.append(f'<tr><td><a href="?seite=Titelseite&t={tk}" target="_blank">{tk}</a>{t(_marke(tk, wl))}'
                          f'{" 🤝" if x.get("uebernahme") else ""}</td>'
                          f'<td>{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</td><td>{einstieg.abstand_text(u["abstand"])}</td>'
                          f'<td>{datum}</td><td>überdehnt ab {zahl(u["linie"])} · 50er {zahl(u["m50"])}</td></tr>')
        teile.append(f'<details{" open" if stand != "nah" else ""}><summary style="cursor:pointer;font-size:16px;'
                     f'font-weight:600;padding:6px 0">{sym} {name} ({len(liste_)}) <span style="font-weight:400;'
                     f'font-size:13px;color:{TEXT_3}">{erkl}</span></summary>'
                     + (f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">'
                        f'<tr style="color:{TEXT_3};text-align:left"><th>Titel</th><th>Klasse</th><th>Abstand zur 350er</th>'
                        f'<th></th><th>Linien</th></tr>{"".join(zeilen)}</table>' if zeilen else
                        f'<p style="color:{TEXT_3};font-size:13px;margin:0">keiner</p>') + '</details>')
    if nur:                                       # Seite Einstiege: nur „an der 50er“ (Kauf dort wieder normal)
        return seite("".join(teile), oben=8, unten=0)   # Layout
    return seite(f'<h3 style="margin:0">🌡️ Überdehnung · {gesamt} Titel</h3>'
                 f'<p style="color:{TEXT_2};font-size:14px;margin:6px 0 8px">🤝 = Kurs festgenagelt, vermutlich eine Übernahme '
                 f'– die winzige Schwankung bläht den Abstand auf, die Überdehnung sagt dort nichts. Abstand des '
                 f'Tagesschlusses zur 350-Tage-Linie, '
                 f'gemessen in der eigenen Schwankung des Titels (ATR 20). Ab 10 ATR hat sich der ganze Lauf zu weit von '
                 f'seinem Fundament entfernt – gemessen der schlechteste Kauf, aber kein Short. Die klassischen Zeichen '
                 f'(Climax-Tag, RSI, +25 % in 15 Tagen) tragen als Warnung nicht.</p>' + "".join(teile), oben=8, unten=0)   # Layout


def protokoll_block():
    """Das Vorwärts-Protokoll (02.12.2026) als Tabelle: je Einstieg und Stufe die Zahl der Signale, offene, Ø R nach 20
    und 70 Tagen und Treffer – daneben der gemessene Wert der Spitzengruppe (einstieg.EINSTIEGE)."""
    import einstieg
    zeilen_ = einstieg.protokoll_auswerten()
    if not zeilen_:
        return seite(f'<p style="color:{TEXT_3}">Noch keine Einträge – der Nachtlauf legt ab jetzt jeden Einstieg ab; nach 20 '
                     f'und 70 Handelstagen steht hier das Ergebnis.</p>', oben=0, unten=0)
    def _r(x):
        return "offen" if x is None else f"{'+' if x >= 0 else '−'}{zahl(abs(x), 2)} R"
    lang_ = einstieg.PROTOKOLL_TAGE[-1]
    kopf_ = (f"<tr style='text-align:left;color:{TEXT_3}'><th>Einstieg</th><th>Stufe</th><th>Signale</th>"
             + "".join(f"<th>Ø R {n} T</th>" for n in einstieg.PROTOKOLL_TAGE)
             + f"<th>Treffer {lang_} T</th><th>gemessen {lang_} T</th></tr>")
    zeilen = "".join(
        f'<tr><td>{einstieg.EINSTIEGE[z_["art"]][0] + " " + einstieg.EINSTIEGE[z_["art"]][1] if z_["art"] in einstieg.EINSTIEGE else "🐻 Gefallener Anführer"}</td>'
        f'<td>{einstieg.STUFE.get(z_["stufe"], "–")}</td><td>{z_["n"]}</td>'
        + "".join(f'<td>{_r(z_["r"][n])}</td>' for n in einstieg.PROTOKOLL_TAGE)
        + f'<td>{"–" if z_["treffer"][lang_] is None else zahl(z_["treffer"][lang_], 0) + " %"}</td>'
        f'<td>{"+" + zahl(einstieg.EINSTIEGE[z_["art"]][2], 2) + " R" if z_["art"] in einstieg.EINSTIEGE and z_["stufe"] == "voll" else "–"}</td></tr>'
        for z_ in zeilen_)
    return seite(f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">{kopf_}{zeilen}</table>'
                 f'<p style="color:{TEXT_3};font-size:12px">Kauf am Schluss des Signaltags, Ausstieg am Stopp oder am Schluss '
                 f'nach 20 bzw. 70 Handelstagen, Gewinne bei 10 R gekappt – wie in der Messung. „gemessen“ = Spitzengruppe, '
                 f'Truppe Kraft, Gelände steigt (10 Jahre).</p>', oben=0, unten=0)


def _termin(x, stand):
    z = x.get("zahlen") or {}
    d = pd.to_datetime(z.get("termin"), errors="coerce")
    if pd.isna(d):
        return "", False
    tage = (d - pd.Timestamp(stand)).days
    if tage < 0:                                 # Termin vorbei, die neuen Daten kommen mit dem nächsten Laden
        return "", False
    import gestaltung
    amp = gestaltung.termin_ampel(tage)             # eine Regel für die App: bis 7 Tage rot, bis 14 gelb
    return f'{d:%d.%m.}' + (f" (in {tage} T.)" if 0 <= tage <= TERMIN_TAGE_ZEIGEN else ""), (amp if amp in ("rot", "gelb") else False)


def _reaktion(x):
    """Reaktion auf die letzten Zahlen mit Deutung (Episodic Pivot, Lücke mit Volumen, Abverkauf trotz Überraschung)."""
    r = (x.get("zahlen") or {}).get("reaktion")
    if not r:
        return ""
    teile = [f'{"+" if r["kurs"] >= 0 else "−"}{zahl(abs(r["kurs"]), 1)} %']
    if r.get("volumen"):
        teile.append(f'Volumen {zahl(r["volumen"], 1)}-fach')
    if r.get("ueberraschung") is not None:
        teile.append(f'Überraschung {"+" if r["ueberraschung"] >= 0 else "−"}{zahl(abs(r["ueberraschung"]), 1)} %')
    return f'{PUNKT[r.get("ampel", "grau")]} {r.get("deutung", "")} {pd.Timestamp(r["tag"]):%d.%m.}: ' + ", ".join(teile)


KURZ = {"Quartalsgewinn zum Vorjahr": "Gewinn", "Beschleunigung Gewinn": "Beschl.", "Umsatz": "Umsatz",
        "Marge": "Marge", "Überraschung": "Überr.", "Schätzungen (30 Tage)": "Schätz.",
        "Jahresgewinne 3 Jahre": "3 Jahre", "Eigenkapitalrendite": "ROE", "Institutionen": "Inst."}


def _punkte_text(x):
    pk = (x.get("zahlen") or {}).get("punkte") or {}
    return " ".join(f'{PUNKT.get(a, "⚪")}{KURZ.get(n, n)}' for n, (a, _) in pk.items())


PFEIL = {"steigt schneller": "⏫", "dreht nach oben": "↗️", "steigt": "⬆️", "dreht nach unten": "↘️", "fällt": "⬇️"}


def _richtung(x):
    """Gespeichert seit 21.11.2026; ältere Stände rechnen sie aus der Steigung nach."""
    return x.get("richtung") or richtung(x.get("rs_tempo"), x.get("rs_vortempo"))


AMPEL_ORDNUNG = {"grün": 0, "gelb": 1, "rot": 2}


def _ordnung(x):
    """Schlachtordnung (Micky 30.11.2026, gemessen): Klasse aus Front und Nachschub; in der Klasse zuerst die Stärke der
    Truppe (🚀 mit Rang ≥ 70, dann vorne: ⚡, 🦈 oder Rang ≥ 70, dann der Rest), dann das Geld der Branche, dann der
    Rang. Zahlen und Volumen des Titels ordnen nicht (ungemessen bzw. gemessen verkehrt) – sie stehen als Ampel da."""
    import rueckenwind
    k = klasse(x)
    rakete = any(v[1] for v in (x.get("momentum") or {}).values()) and (x.get("rang") or 0) >= rueckenwind.RANG_VORNE
    staerke = 0 if rakete else 1 if rueckenwind.vorne(x) else 2
    return (k or len(KLASSEN) + 1, staerke, AMPEL_ORDNUNG.get(x.get("geld_ampel"), len(AMPEL_ORDNUNG)), -x["rang"])


def kraft_ampel(x):
    """⚔️ Kraft: 🟢 Garde oder Angriff, 🟡 Einzelkämpfer oder Vorhut, 🔴 Rückzug, ⚪ ohne Klasse – eine Regel für Liste
    und Titelseite."""
    import rueckenwind
    k = klasse(x)
    return ("grau" if not k else "grün" if k in rueckenwind.ANGRIFF_KLASSEN
            else "gelb" if k in rueckenwind.VORNE_KLASSEN else "rot")


def titel_karten(tk, frei=None):
    """Rückenwind eines Titels für den Kopf der Titelseite (Micky 23.11.2026: statt einer langen Zeile drei Karten, je
    eine Frage mit eigener Ampel und einer Angabe pro Zeile; nichts weggelassen. ▲▲▲ seit 01.12.2026: Kraft und Nachschub
    grün und „führt“ – das steht in der Kraft-Karte):
    ⚔️ Kraft (Kurs), 💰 Nachschub (Geld), 📊 Fundament (Zahlen). → [(Titel, Ampel, [Zeilen])]; leer ohne Stand."""
    erg = laden() or {}
    x = (erg.get("titel") or {}).get(tk)
    if not x:
        return []
    k, r, ab = klasse(x), _richtung(x), x.get("abstand_hoch")
    z = x.get("zahlen") or {}
    termin, warn = _termin(x, erg["stand"])
    import einstieg
    import rueckenwind
    import zirkel
    b_ = bahn(frei if frei is not None else zirkel.feld(tk).get("frei"))
    front = [(f"{k} · {KLASSEN[k - 1]}" if k else "ohne Klasse") + (" · 🦈 RS-Hoch vor Kurs" if x.get("rs_hoch_vor_kurs") else ""),
             f'{PFEIL.get(r, "")} RS-Linie {r or "–"} {_rs_linie(x)}'.strip()
             + (" · ⚡ RS-Tempo: unter den besten 10 % des Reviers" if x.get("rs_tempo_spitze") else ""),
             f'Rang {x["rang_vor4"]} → {x["rang"]}' + (" · 🎖️ Elite (ab Rang 90: bei allen Einstiegen am stärksten)"
                                                       if einstieg.elite(x) else ""),
             *(["führt aus der Korrektur: seit dem Markttief klar vor dem Index, nahe am Hoch"
                + (" · ▲▲▲" if rueckenwind.dreifach(x) else "")] if x.get("fuehrt") else []),
             *(["Momentum " + _momentum(x)] if x.get("momentum") else []),
             (f"Hoch −{zahl(ab, 0)} %" if ab is not None else "Hoch –") + (f" · {b_}" if b_ else "")]   # ohne Punkt (01.12.)
    zb = _branche_zirkel(tk)
    nachschub = ["Volumen " + (_zufluss(x.get("zufluss"), x.get("trocken")) or "–"),
                 f'Sektor {x["sektor"]} ({_fn(x["sektor_feld"]) or "–"}{", stabil" if x.get("sektor_stabil") else ""})',
                 f'Branche {x["branche"]} ({_fn(x["branche_feld"]) or "–"}{", stabil" if x.get("branche_stabil") else ""})'
                 + (f" · Zirkel {zirkel_wort(zb)}" if zb else ""),
                 *([f'Thema {(x["thema"] or "").split(" · ")[0][:THEMA_ZEICHEN]}'] if x.get("thema") else []),
                 *(["🐺 Einzelkämpfer – stark, aber die Branche liegt hinten"] if x.get("einzelkaempfer") else [])]
    fundament = [*([f'📅 nächste Zahlen {("🔴 " if warn == "rot" else "🟡 " if warn else "")}{termin}'] if termin else []),
                 *([f"letzte Zahlen {r_}"] if (r_ := _reaktion(x)) else []),
                 *([f"im Einzelnen: {p_}"] if (p_ := _punkte_text(x)) else [])] or ["keine Zahlen gemessen"]
    return [("⚔️ Kraft · Wie stark ist der Kurs?", kraft_ampel(x), front),
            ("💰 Nachschub · Fließt Geld hinein?", x["geld_ampel"], nachschub),
            ("📊 Fundament · Tragen die Zahlen?", z.get("ampel") or "grau", fundament)]


def _branche_zirkel(tk):
    import zirkel
    return zirkel.branche(tk)


def zirkel_wort(z, vor=""):
    """Zirkel einer Gruppe in Worten (Micky 23.11.2026, Branchen auf den Zirkel): „Branche 2 (Aufwärts) 🌊“ – dahinter
    der Halt der Phase (🏰 hält · 🌊 Welle · ⛈️ Sturm, zeichen.halt)."""
    import zeichen
    return f'{vor}{z["wort"]} ({z["name"]}) {zeichen.halt(z)[0]}'.strip()


def bahn(fr, wort=" freie Bahn"):
    """✈️ freie Bahn (Livermore: Linie des geringsten Widerstands) aus livermore.frei (Feld des Zirkel-Laufs bzw.
    Fährte der Titelseite – dieselben Yahoo-Kurse): keine Stellung über dem Kurs,
    ✈️↓ keine darunter; sonst leer. In der Liste ohne Wort (wort=""), die Spalte heißt schon „Bahn“."""
    return " ".join(z + wort for z, ja in (("✈️", (fr or {}).get("oben")), ("✈️↓", (fr or {}).get("unten"))) if ja)


def _momentum(x):
    """Momentum nach Kullamägi: Rendite über 1, 3, 6 Monate; 🚀 = unter den besten 2 % des Reviers."""
    m = x.get("momentum") or {}
    return " · ".join(f'{"🚀 " if top else ""}{k} {"+" if r > 0 else ""}{zahl(r, 0)} %' for k, (r, top) in m.items())


def _link(tk, text):
    """Titel als Verweis auf seine Titelseite (Micky 22.11.2026: Titel anklicken → Titelseite); die App zeigt nach
    TITEL_TEXT nur den Text hinter „&z=“."""
    return f"?seite=Titelseite&t={tk}&z={text}"


TITEL_TEXT = r"&z=(.*)$"


def _marke(tk, w, vorn=""):
    """Die Marken der Listen, frisch aus einstellungen/watchlists.json: ◆ Watchlist, 🎯 Trade."""
    import watchlists
    m = watchlists.zeichen(tk, w)
    return (m + vorn) if vorn and m else (" " + m if m else "")


def _rs(x):
    """RS als Zeichen: 🦈 RS-Hoch vor Kurs, ⚡ RS-Tempo (beste 10 %), Pfeil der Richtung, Steigung in 4 Wochen –
    „🦈 ⚡ ⏫ +6,2 %“."""
    r, a = _richtung(x), x.get("rs_tempo")
    return " ".join(s_ for s_ in ("🦈" if x.get("rs_hoch_vor_kurs") else "", "⚡" if x.get("rs_tempo_spitze") else "",
                                  PFEIL.get(r, ""),
                                  f'{"+" if a >= 0 else "−"}{zahl(abs(a), 1)} %' if a is not None else "") if s_) or "–"


def _momentum_zeichen(x):
    """Momentum als Zeichen: 🚀, wenn der Titel über 1, 3 oder 6 Monate unter den besten 2 % des Reviers ist
    (Kullamägi; gemessen 1,52 gegen 1,22), sonst „–“. Die Pfeile je Fenster sind seit 01.12.2026 raus (ungemessen);
    die Prozente stehen auf der Titelseite."""
    return "🚀" if any(top for _, top in (x.get("momentum") or {}).values()) else "–"


def _absorption(tk, kreis):
    """True, wenn der gespeicherte Kreislauf des Titels 🧲 Absorption trägt (zeichen.absorption: die letzten 10 Tage,
    nach einem Fall an der Stütze; Ebene Tag)."""
    k = (kreis.get("titel") or {}).get(tk) or {}
    return any(str(z_.get("text", "")).startswith("🧲") for z_ in k.get("zeichen") or [] if isinstance(z_, dict))


def _volumen_zeichen(x, absorption=False):
    """Volumen als Zeichen (01.12.2026, nur Gemessenes): 🏜️ trocken (leisester Tag seit 50 in den letzten 10, nahe am
    Hoch; an Setups E70 1,50 gegen 1,23) und 🧲 Absorption (letzte 10 Tage an der Stütze; E20 1,38 gegen 1,19), sonst
    „–“. Die Zufluss-Ampel ist raus: gemessen verkehrt (Abfluss 1,31, Zufluss 1,22)."""
    return " ".join(z for z, ja in (("🏜️", x.get("trocken")), ("🧲", absorption)) if ja) or "–"


TABELLE_HOEHE = 560            # Layout: Höhe der Tabelle je Klasse höchstens
TABELLE_ZEILE = 35             # Layout: Höhe einer Zeile
TABELLE_RAND = 3               # Layout: Rand der Tabelle
ANGRIFF_OFFEN = tuple(f"{i} · {KLASSEN[i - 1]}" for i in (1, 2))   # Garde und Angriff aufgeklappt
BREITE = {"Titel": 120, "Einstieg": 270, "🌡️ Überdehnung": 180, "⚔️ Kraft": 60, "RS": 110, "Momentum": 70, "💰 Nachschub": 85,
          "Volumen": 65, "📅 Zahlen": 95}   # Layout: px
SPALTEN = ("Titel", "Einstieg", "🌡️ Überdehnung", "⚔️ Kraft", "RS", "Momentum", "💰 Nachschub", "Volumen", "📅 Zahlen")
# Micky 01.12.2026: in den Spalten nur Zeichen, die gemessen tragen und einen Unterschied machen (Long-Setups, Tag, 10
# Jahre, robust). Raus: Lage, Jahreszeit, Halt, Fundament-Ampel (je ohne Unterschied), Zufluss-Ampel (verkehrt), Hoch,
# Bahn ✈️, 🐺 (doppelt), Momentum-Pfeile, Tore R, O und A (A: ausloeser_r.py, ✓-Tag mit Stopp +0,24 R gegen
# beliebigen Tag +0,30 R; der Stand „läuft“ steht schon im Setup) – auf der Titelseite stehen sie weiter als Beschreibung.
SPALTEN_HILFE = {
    "Einstieg": "Einstieg am letzten Schluss mit Stufe (02.12.2026): 🟢 voll = 🎖️ Elite, Truppe Kraft, Gelände steigt · "
                "🟡 schwächer = E1/E2 bei Rang 70–89 · ⚪ ohne gemessenen Vorteil. Ø R nach 70 Tagen (Stopp 3 ATR): E1 Rücksetzer "
                "nach Kreuzung +0,86 · E2 Enge +0,83 · E3 EP-Gap +0,71 · E4 Neues Hoch nach langer Pause +0,66 · E5 leiser Rücksetzer +0,54 · "
                "beliebiger Tag +0,38. 🐻 gefallener Anführer: short, 5 Tage",
    "🌡️ Überdehnung": "Abstand des Schlusses zur 350-Tage-Linie in ATR 20 (Faith; 03.12.2026). ⚠️ überdehnt ab 10 ATR: "
                      "dort zu kaufen ist gemessen der schlechteste Einstieg (+0,23 statt +0,41 R nach 70 T), ein Short "
                      "verliert trotzdem · ⚠️ wirkt nach: war überdehnt, die 50er noch nicht berührt – auch der erste "
                      "Rücksetzer ist zu früh · ✓ normalisiert: 50er berührt (bis 20 Tage), Kauf wieder normal (+0,45 R) · "
                      "↗ nähert sich: 7–10 ATR, nur Hinweis (gemessen noch +0,52 R) · ↘ an der 50er: überdehnt gewesen, heute "
                      "höchstens 1 ATR über der 50er – Kauf wieder normal (+0,46 R) · ✓ heute normalisiert: 50er heute berührt · "
                      "🤝 Übernahme?: Kurs festgenagelt (Schwankung 5 Tage ≤ 1 % und ≤ ⅓ der üblichen) – Überdehnung und "
                      "Enge sagen dann nichts",
    "⚔️ Kraft": "Klasse: 🟢 Garde oder Angriff · 🟡 Einzelkämpfer oder Vorhut · 🔴 Rückzug – Setups E70 Garde 1,39 · "
                "Angriff 1,24 · Einzelkämpfer 1,22 · Vorhut 1,19 · Rückzug 1,15 · 🎖️ Elite = RS-Rang ab 90 (bei allen "
                "Einstiegen am stärksten)",
    "RS": "🦈 RS-Hoch vor Kurs (1,43 gegen 1,23) · ⚡ RS-Tempo: die RS-Linie steigt in 4 Wochen so schnell wie bei den "
          "besten 10 % des Reviers (beim Einstieg E1 und E3 hilfreich, bei der Enge nicht) · Pfeil = Richtung der RS-Linie (entscheidet die Klasse) · Steigung in 4 Wochen",
    "Momentum": "🚀 unter den besten 2 % des Reviers über 1, 3 oder 6 Monate (Kullamägi; 1,52 gegen 1,22)",
    "💰 Nachschub": "Fließt Geld hinein? Sektor, Branche, Thema: 🟢 zwei vorne, keine schwächelnd (1,30 gegen 1,20)",
    "Volumen": "🏜️ trocken: kaum noch Verkäufer vor dem Ausbruch (Minervini; an Setups 1,50 gegen 1,23) · 🧲 Absorption in "
               "den letzten 10 Tagen an der Stütze (Wyckoff; nur kurzfristig: E20 1,38 gegen 1,19)",
    "📅 Zahlen": "Zahlentermin in den nächsten 14 Tagen – kein Signal, sondern Risiko (🔴 bis 7 Tage · 🟡 bis 14 Tage)"}


def liste(erg, nur=None):
    """Alle Titel nach Schlachtordnung (Micky 23.11.2026: übersichtlich – je Klasse ein Abschnitt, nur die Spalten zum
    Entscheiden, alles als Zeichen; Sektor, Branche, Thema, Rang und die Zahlen im Einzelnen auf der Titelseite).
    Nichts gefiltert; ohne Daten grau mit Grund. nur="Watchlist" oder "Trade" zeigt nur die Titel dieser Liste.
    → {Abschnitt: DataFrame} in der Reihenfolge Garde … Rückzug, ohne Klasse, ohne Daten."""
    import einstieg
    import watchlists
    import zeichen
    wl = watchlists.laden()
    kreis = zeichen.laden()
    trades, drei_ = setups(), {t_ for t_, _ in dreifach_liste(erg)}
    abschnitte = {f"{i} · {n}": [] for i, n in enumerate(KLASSEN, 1)}
    abschnitte["ohne Klasse"], abschnitte["ohne Daten"] = [], []
    for tk, x in sorted(erg["titel"].items(), key=lambda p: _ordnung(p[1])):
        if nur and tk not in wl[nur]:
            continue
        termin, warn = _termin(x, erg["stand"])
        k = klasse(x)
        drei = " ▲▲▲" if tk in drei_ else ""
        abschnitte[f"{k} · {KLASSEN[k - 1]}" if k else "ohne Klasse"].append({
            "Titel": _link(tk, tk + _marke(tk, wl) + drei + (f' · jung {x["jung"]} M' if x.get("jung") else "")),
            "Einstieg": trades.get(tk, "").replace(" · ▲▲▲", ""),
            "🌡️ Überdehnung": ("🤝 Übernahme? · " if x.get("uebernahme") else "") + einstieg.ueberdehnung_wort(x.get("ueberdehnung")),
            "⚔️ Kraft": PUNKT[kraft_ampel(x)] + (" 🎖️" if einstieg.elite(x) else ""), "RS": _rs(x), "Momentum": _momentum_zeichen(x),
            "💰 Nachschub": PUNKT[x["geld_ampel"]],
            "Volumen": _volumen_zeichen(x, _absorption(tk, kreis)),
            "📅 Zahlen": (f'{"🔴" if warn == "rot" else "🟡"} {termin.split(" (")[0]}' if warn else "")})
    for o in erg.get("ohne_daten") or []:       # nicht rechenbar: grau mit Grund, damit nichts still fehlt
        if nur and o["tk"] not in wl[nur]:
            continue
        abschnitte["ohne Daten"].append({"Titel": _link(o["tk"], o["tk"] + _marke(o["tk"], wl)), "Einstieg": o["grund"],
                                         "⚔️ Kraft": PUNKT["grau"], "💰 Nachschub": PUNKT["grau"]})
    return {n: pd.DataFrame(r, columns=SPALTEN) for n, r in abschnitte.items() if r}

