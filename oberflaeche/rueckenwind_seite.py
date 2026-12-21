"""Bausteine der Seite Kandidaten (Powerplay, Einstiege, Kreuzungen, Truppen, Watchlist) und des Abschnitts Strömung der Seite Lage (bis 03.12.2026 eine Seite „Rückenwind“; Modul rueckenwind_seite, Rechnung in kern/rueckenwind.py) (Konzept: KONZEPT_RUECKENWIND.md, 09.11.2026) – nur dieses Setup, getrennt von den Systemen.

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
import einstieg  # noqa: E402  – die eine Quelle der Einstiege (ERKLAERUNG)

from rueckenwind import KLASSEN, flach, klasse, laden, richtung  # noqa: E402  eine Quelle (rueckenwind)
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)
FELD_FARBE = {"Führend": GRUEN, "Erstarkend": BLAU, "Ermüdend": GELB, "Abgehängt": ROT}
# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────
KOPF_SCHRIFT = 12        # Schriftgröße der Kopfzeile
KOPF_ABSTAND = 8         # Abstand der Kopfzeile
KARTE_RAND = 8           # Rand der Wetterkarte
TERMIN_TAGE_ZEIGEN = 60  # „in n T.“ zeigen bis 60 Tage
TERMIN_LISTE_TAGE = 14   # Spalte 📅 Zahlen: Termin in höchstens 14 Tagen
THEMA_ZEICHEN = 40       # Layout: Thema höchstens 40 Zeichen


def _fn(f):
    return FELD_TEXT[f].split(" · ")[0] if f in FELD_TEXT else f


FELD_TEXT = {"Führend": "Führend · Geld ist drin", "Erstarkend": "Erstarkend · Geld fließt zu",
             "Ermüdend": "Schwächelnd · Geld fließt ab", "Abgehängt": "Zurückfallend · Geld ist weg"}
PUNKT = {"grün": "🟢", "gelb": "🟡", "rot": "🔴", "grau": "⚪"}




def kopf(erg, titel=True):
    """Kopf der Seite Kandidaten · Truppen: Stand, Zähler je Klasse der Schlachtordnung und dreifacher Rückenwind (die Kacheln
    Überdehnt und An der 50er seit 05.12.2026 raus – die Überdehnung steht als Zeichen in der Liste).
    titel=False: ohne eigene Überschrift (die Seite setzt sie selbst)."""
    from collections import Counter
    n = Counter(klasse(x) for x in erg["titel"].values())
    drei = len(dreifach_liste(erg))
    felder = Counter(g["feld"] for g in erg["gruppen"] if g["art"] == "Branche")
    return seite(
        '<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px">'
        + (f'<h1 style="margin:0;font-size:30px;color:{TEXT}">Rückenwind</h1>' if titel else '<span></span>')
        + f'<div style="color:{TEXT_2};font-size:14px">Stand {pd.Timestamp(erg["stand"]):%d.%m.%Y} · '
        f'{len(erg["titel"])} Titel gerechnet'
        + (f' · {len(erg.get("ohne_daten") or [])} ohne Daten' if erg.get("ohne_daten") else "")
        + '</div></div>'
        f'<p style="color:{TEXT_2};font-size:15px;margin:8px 0 14px">Wer hat Kraft und Nachschub? Schlachtordnung aus '
        f'Front (RS) und Nachschub (Geld der Branche), dazu ▲▲▲. Alle Titel, nichts gefiltert.</p>'
        f'<div style="display:flex;flex-wrap:wrap;gap:12px">'
        + "".join(f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;'
                  f'min-width:150px"><div style="color:{TEXT_2};font-size:13px">{k}</div>'
                  f'<div style="color:{f};font-size:26px;font-weight:600">{v}</div></div>'
                  for k, v, f in (("Dreifacher Rückenwind", drei, GRUEN),
                                  *((f"{i} · {name}", n.get(i, 0), KLASSEN_FARBE[i - 1])
                                    for i, name in enumerate(KLASSEN, 1))))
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


def uebernahme_text(x):
    """„🤝 Übernahme bestätigt (SC 14D9, 12.11.2026) – nicht handelbar“ oder "" (Micky 20.12.2026)."""
    u = (x or {}).get("uebernahme_sec")
    if not u:
        return ""
    d = pd.Timestamp(u["datum"]).strftime("%d.%m.%Y")
    return f'🤝 Übernahme bestätigt ({u["form"]} vom {d}, SEC) – nicht handelbar'


def einstiege_kurz():
    """Einstieg jedes Titels als Zeichen für die Liste (Micky 05.12.2026: nur Zeichen) → {Ticker: „🟢 E2 🚩“}: Stufe,
    alle Einstiege des Tages (E1 E5), 🚩 Rückeroberung, 🪶 flacher Rücksetzer; Short „🐻“. Den Wortlaut mit Name, Überdehnung und Zahlen hat setups()."""
    import einstieg
    import zirkel
    rw = (laden() or {}).get("titel") or {}
    steigt = einstieg.frei()
    aus = {}
    for tk, f in zirkel.feld().items():
        t_ = f.get("trade")
        if not t_ or uebernahme_text(rw.get(tk)):     # 🤝 bestätigt: kein Einstieg (20.12.2026)
            continue
        if t_.get("art") == "anfuehrer":              # Short: gefallener Anführer (alte Läufe mit alten Setups: nichts)
            aus[tk] = t_.get("zeichen") or "🐻"
            continue
        s_ = zirkel.stufe(tk, t_, rw, steigt)
        if s_:
            arten = [a_ for a_ in (t_.get("arten") or [t_["art"]]) if a_ in einstieg.EINSTIEGE]   # alle, die feuern
            aus[tk] = (f'{einstieg.STUFE[s_[0]]} ' + " ".join(einstieg.EINSTIEGE[a_][0] for a_ in arten)   # (MAZE 08.12.: E1 + E5)
                       + (" 🚩" if t_.get("rueck") else "")
                       + (" 🪶" if flach(rw.get(tk)) else ""))   # flacher Rücksetzer (einstieg66)
    return aus


def setups():
    """Einstieg jedes Titels aus dem letzten Zirkel-Lauf als Klartext ({Ticker: „🟢 E2 Enge · ▲▲▲“}): Stufe und Einstieg
    (zirkel.einstieg_wort, eine Regel für Liste, Titelseite und Morgenmeldung; 02.12.2026), ▲▲▲. Der Gegenwind der
    Branche (Zirkel, ungemessen) steht seit 03.12.2026 nicht mehr am Einstieg."""
    import einstieg
    import zirkel
    rw = (laden() or {}).get("titel") or {}
    steigt = einstieg.frei()
    return {tk: " · ".join(x for x in (zirkel.einstieg_wort(tk, f["trade"], rw, steigt), zirkel.dreifach(tk, f["trade"], rw))
                           if x)
            for tk, f in zirkel.feld().items() if f.get("trade") and not uebernahme_text(rw.get(tk))}


def _mitglieder(erg, art, g, setup, drei):
    """Die Titel einer Gruppe als aufklappbare Liste (10.11.2026): nach RS-Rang, mit Klasse, Tempo, Setup und Link.
    Knapp gehalten (Stil einmal in MITGLIEDER_STIL), damit die Wetterkarte mit allen Titeln schnell lädt."""
    import watchlists
    feld = {"Sektor": "sektor", "Branche": "branche", "Thema": "thema"}[art]
    wl = watchlists.laden()
    liste = sorted(((tk, x) for tk, x in erg["titel"].items() if x.get(feld) == g["name"]), key=lambda p: -p[1]["rang"])
    if not liste:
        return '<div class="mg"><i>keine Titel mit Daten</i></div>'
    zeilen, da = [], set()                           # da: Zeichen, die in dieser Liste vorkommen (Schlüssel nur dafür)
    for tk, x in liste:
        k = klasse(x)
        s_ = setup.get(tk)
        da |= {z_ for z_, ja in (("◆", _marke(tk, wl, " ").strip()), ("▲▲▲", tk in drei), ("⚡", x.get("rs_tempo_spitze"))) if ja}
        zeilen.append(f'<div><b>{_marke(tk, wl, " ")}{tk}{" ▲▲▲" if tk in drei else ""}{" ⚡" if x.get("rs_tempo_spitze") else ""}</b>'
                      f'<span class="k{k or ""}">{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</span><span>{x["rang"]}</span>'
                      f'<span>{"+" if x["tempo"] >= 0 else ""}{x["tempo"]}</span>'
                      f'<span{"" if s_ else " class=o"}>{t(s_.replace(" · ▲▲▲", "")) if s_ else "kein Einstieg"}</span>'
                      f'<a href="?seite=Titelseite&t={tk}" target="_blank">Titelseite →</a></div>')
    return ('<div class="mg"><div class="k"><span>Titel</span><span>Klasse</span><span>RS-Rang</span><span>Tempo</span>'
            '<span>Einstieg</span><span></span></div>' + "".join(zeilen)
            + '<p>nach RS-Rang · Tempo = RS-Rang heute gegen vor 4 Wochen'   # 06.12.2026: Schlüssel nur für Zeichen, die da sind
            + "".join(f' · {z_} {w_}' for z_, w_ in (("◆", "Watchlist bzw. 🎯 Trade"), ("▲▲▲", "dreifacher Rückenwind"),
                                                      ("⚡", "RS-Linie in 4 Wochen unter den besten 10 %")) if z_ in da)
            + '</p></div>')


KLASSEN_FARBE = (GRUEN, GRUEN, TEXT_2, GELB, TEXT_2)   # Garde, Angriff grün (Truppe Kraft) · Vorhut gelb (Warnung, einstieg33) · Einzelkämpfer, Rückzug ohne Unterschied (05.12.2026)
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
            f'<span title="Zirkel der Branche – Beschreibung, ungemessen">Jahreszeit (ungemessen)</span></div>')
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


STUFE_NAME = {"voll": "Volle Stufe", "schwach": "Schwächer", "ohne": "Ohne gemessenen Vorteil"}
STOPP_ERKLAERUNG = (f"Abstand zum Stopp ({_s('stopp')} ATR unter dem Kauf): 🟢 bis {_s('max_stopp')} % · 🔴 darüber (Minervini) – kein Urteil über den "
                    "Einstieg, sondern über die Positionsgröße: je weiter der Stopp, desto weniger Stück bei gleichem Risiko")


def markt_banner():
    """Die Marktphase des Hai-Radars als Banner über Einstiege und Powerplay (Micky 08.12.2026: „ja, baue es so ein“)."""
    import einstieg
    mk = einstieg.markt()
    if not mk:
        return ""
    farbe = {"surfen": GRUEN, "see": GELB, "haie": ROT}[mk["phase"]]
    return seite(f'<p style="color:{TEXT};font-size:14px;margin:0;border-left:3px solid {farbe};padding:6px 10px;'
                 f'background:{KARTE}">{t(einstieg.markt_satz(mk))}</p>', oben=8, unten=0)   # Layout


def schub_banner():
    """⚡ Schubphase als Banner über Einstiege und Powerplay (Micky 08.12.2026: getrennt zeigen, kein vierter
    Verstärker – die Schubphase gilt für den ganzen Markt) oder ""."""
    import einstieg
    sb = (einstieg.gelaende_werte() or {}).get("schub")
    if not sb:
        return ""
    return seite(f'<p style="color:{TEXT};font-size:14px;margin:0;border-left:3px solid {GRUEN};padding:6px 10px;'
                 f'background:{KARTE}">{t(einstieg.schub_text(sb))}</p>', oben=8, unten=0)   # Layout


def einstiege_block(erg):
    """Seite Kandidaten · Einstiege (Micky 03.12.2026: „wo greife ich heute an?“): ALLE Einstiege E1–E7 am letzten Schluss über alle
    Titel, nach Stufe 🟢 🟡 ⚪, darin ▲▲▲ zuerst, dann Enge 0,5–0,8, dann der Rest, je nach Klasse (einstieg24.py,
    04.12.2026; dieselbe Folge wie die Morgenmeldung); je Titel Klasse, Einstieg mit Überdehnung, Plan mit erklärter Stopp-Ampel. Dann Short: gefallene
    Anführer. Nichts gefiltert. Ebene Tag."""
    import einstieg
    import watchlists
    import zirkel
    import zonen
    feld, wl = zirkel.feld(), watchlists.laden()
    rw, steigt = (erg or {}).get("titel") or {}, einstieg.frei()

    def folge(tk):
        t_ = feld[tk]["trade"]
        s_ = zirkel.stufe(tk, t_, rw, steigt)
        return (einstieg.STUFE_FOLGE[s_[0]] if s_ else len(einstieg.STUFE_FOLGE), einstieg.folge_gruppe(t_, rw.get(tk)),
                klasse(rw.get(tk) or {}) or len(KLASSEN) + 1)
    lang = sorted((tk for tk, f in feld.items() if (f.get("trade") or {}).get("art") in einstieg.EINSTIEGE), key=folge)
    kurz = sorted((tk for tk, f in feld.items() if (f.get("trade") or {}).get("art") == "anfuehrer"),
                  key=lambda tk: (-(klasse(rw.get(tk) or {}) or 0), (rw.get(tk) or {}).get("rang") or 0))
    gruppen_ = {k_: [] for k_ in einstieg.STUFE}
    for tk in lang:
        s_ = zirkel.stufe(tk, feld[tk]["trade"], rw, steigt)
        gruppen_[s_[0] if s_ else "ohne"].append(tk)
    wort = {"voll": f"volle Stufe – Truppe Kraft, keine Haie, Rang ≥ {_s('rang')} · Reihenfolge: ▲▲▲, 🚩 und 🪶, dann Enge 0,5–0,8, dann der Rest",
            "schwach": f"schwächer – Truppe Kraft, keine Haie, Rang unter {_s('rang')}",
            "ohne": "ohne gemessenen Vorteil – Grund am Einstieg"}

    def tabelle(tks, short=False):
        z_ = []
        for tk in tks:
            t_, x = feld[tk]["trade"], rw.get(tk) or {}
            k = klasse(x)
            ein = zirkel.einstieg_wort(tk, t_, rw, steigt) + (" · ▲▲▲" if zirkel.dreifach(tk, t_, rw) else "")
            z_.append(f'<tr><td><a href="?seite=Titelseite&t={tk}" target="_blank">{tk}</a>{t(_marke(tk, wl))}</td>'
                      f'<td>{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</td><td>{t(ein)}</td>'
                      f'<td>{t(zonen.plan_kurz(t_, zahl))}</td></tr>')
        kopf_plan = f"Kauf am Schluss, Stopp {_s('stopp')} ATR, Abstand"
        return (f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">'
                f'<tr style="color:{TEXT_3};text-align:left"><th>Titel</th><th>Klasse</th><th>Einstieg</th>'
                f'<th>Plan · {"Einstieg, Stopp, Frist" if short else kopf_plan}</th></tr>'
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
    gel = (f'<b style="color:{GRUEN}">Keine Haie – Einstiege tragen</b>' if steigt else
           f'<b style="color:{ROT}">🦈 Haie im Wasser – Einstiege ohne gemessenen Vorteil</b>')
    return seite(f'<h3 style="margin:0">🎯 Einstiege heute · {len(lang)} long · {len(kurz)} short</h3>'
                 f'<p style="color:{TEXT_2};font-size:14px;margin:6px 0 4px">{gel} · alle Titel, Ebene Tag, am letzten '
                 f'Schluss. Gemessen mit dem Kronleuchter-Exit (Ausstieg der App, Stopp {_s("stopp")} ATR): E1–E7 der Truppe (Kraft, '
                 f'Rang ≥ {_s("rang")}) bei steigendem Gelände {einstieg.markt_zahl("surfen")}, in der Korrektur ohne Haie 🌊 '
                 f'{einstieg.markt_zahl("see")}, bei 🦈 Haien {einstieg.markt_zahl("haie")} ({einstieg.MARKT_KARTE["quelle"]}). ▲▲▲ {_m("dreifach")}; 🚩 Rückeroberung {_m("rueck")}; 🪶 flacher Rücksetzer '
                 f'{_m("flach")} (einstieg66). 🤝 Übernahme? wird gezeigt, nicht gesperrt (2024–26 {_m("uebernahme")}); 🤝 bestätigt (SEC-Beleg) fällt aus den Listen – nicht handelbar. Zusatz ⚠️ überdehnt: E5 danach schwächer; ↘ an der 50er: Kauf wieder normal.</p><p style="color:{TEXT_3};font-size:13px;margin:0 0 8px">{t(STOPP_ERKLAERUNG)}</p>'
                 + "".join(teile), oben=8, unten=0)   # Layout


AN50_ERKLAERUNG = (f"überdehnt gewesen, heute höchstens {_s('an50')} ATR über der 50er oder sie berührt – Kauf dort wieder normal "
                   f"(altes Maß, einstieg18: {_m('an50')})")


def an50_block(erg):
    """„↘ An der 50er – heute“ auf der Seite Kandidaten · Einstiege (Micky 03.12.2026; bis 05.12.2026 Teil des Überdehnungs-Blocks
    der Seite Kandidaten · Truppen, der dort durch das Zeichen in der Liste ersetzt ist): Titel, die überdehnt waren und heute an der
    50er stehen – Kauf dort wieder normal. Ebene Tag."""
    import einstieg
    import watchlists
    wl, titel_ = watchlists.laden(), (erg or {}).get("titel") or {}
    liste_ = sorted(((tk, x) for tk, x in titel_.items() if (x.get("ueberdehnung") or {}).get("an50")),
                    key=lambda p: (klasse(p[1]) or len(KLASSEN) + 1, -p[1]["ueberdehnung"]["abstand"]))
    zeilen = []
    for tk, x in liste_:
        u, k = x["ueberdehnung"], klasse(x)
        datum = "50er heute berührt" if u.get("heute") else f'überdehnt seit {pd.Timestamp(u["seit"]):%d.%m.}'
        zeilen.append(f'<tr><td><a href="?seite=Titelseite&t={tk}" target="_blank">{tk}</a>{t(_marke(tk, wl))}'
                      f'{" 🤝" if x.get("uebernahme") else ""}</td>'
                      f'<td>{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</td><td>{einstieg.abstand_text(u["abstand"])}</td>'
                      f'<td>{datum}</td><td>überdehnt ab {zahl(u["linie"])} · 50er {zahl(u["m50"])}</td></tr>')
    return seite(f'<details open><summary style="cursor:pointer;font-size:16px;font-weight:600;padding:6px 0">↘ An der '
                 f'50er – heute ({len(liste_)}) <span style="font-weight:400;font-size:13px;color:{TEXT_3}">'
                 f'{AN50_ERKLAERUNG}</span></summary>'
                 + (f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">'
                    f'<tr style="color:{TEXT_3};text-align:left"><th>Titel</th><th>Klasse</th><th>Abstand zur 350er</th>'
                    f'<th></th><th>Linien</th></tr>{"".join(zeilen)}</table>' if zeilen else
                    f'<p style="color:{TEXT_3};font-size:13px;margin:0">keiner</p>') + '</details>', oben=8, unten=0)   # Layout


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
    import einstieg
    zeigen = tage <= TERMIN_LISTE_TAGE              # in der Liste: Zahlen in höchstens 14 Tagen
    luecke = tage <= einstieg.ZAHLEN_LUECKE_TAGE    # 📅 Lückenrisiko (einstieg29.py, 04.12.2026)
    return (f'{d:%d.%m.}' + (f" (in {tage} T.)" if 0 <= tage <= TERMIN_TAGE_ZEIGEN else "")
            + (" · Lückenrisiko" if luecke else "")), zeigen


PFEIL = {"steigt schneller": "⏫", "dreht nach oben": "↗️", "steigt": "⬆️", "dreht nach unten": "↘️", "fällt": "⬇️"}


def _richtung(x):
    """Gespeichert seit 21.11.2026; ältere Stände rechnen sie aus der Steigung nach."""
    return x.get("richtung") or richtung(x.get("rs_tempo"), x.get("rs_vortempo"))


def kraft_ampel(x):
    """⚔️ Kraft: 🟢 Truppe Kraft (Garde oder Angriff), sonst ⚪ – eine Regel für Liste und Titelseite. Seit 05.12.2026
    (einstieg33, heutiges Maß): Einzelkämpfer und Rückzug ohne Unterschied, Vorhut schlechter (steht als Warnung);
    vorher 🟡 Einzelkämpfer und Vorhut, 🔴 Rückzug."""
    import rueckenwind
    return "grün" if klasse(x) in rueckenwind.ANGRIFF_KLASSEN else "grau"


def titel_karten(tk):
    """Rückenwind eines Titels für den Kopf der Titelseite (Micky 23.11.2026: Karten, je eine Frage mit eigener Ampel
    und einer Angabe pro Zeile. ▲▲▲ seit 01.12.2026: Kraft und Nachschub grün und „führt“ – das steht in der
    Kraft-Karte): ⚔️ Kraft (Kurs), 💰 Nachschub (Geld). Die Karte 📊 Fundament ist seit 03.12.2026 entfernt (Ampel
    gemessen ohne Wirkung, Micky: „Karte ganz entfernen“); der Zahlentermin steht in der Liste (📅 Zahlen) und im Chart.
    → [(Titel, Ampel, [Zeilen])]; leer ohne Stand."""
    erg = laden() or {}
    x = (erg.get("titel") or {}).get(tk)
    if not x:
        return []
    k, r, ab = klasse(x), _richtung(x), x.get("abstand_hoch")
    import rueckenwind
    front = [(f"{k} · {KLASSEN[k - 1]}" if k else "ohne Klasse")
             + {"Garde": f" (Karte: {_m('garde')}, 3 von 4)", "Vorhut": f" – Warnung: {_m('vorhut')}"}.get(
                 KLASSEN[k - 1] if k else "", "")
             + (" · ⭐ RS-Hoch vor Kurs" if x.get("rs_hoch_vor_kurs") else ""),
             f'{PFEIL.get(r, "")} RS-Linie {r or "–"} {_rs_linie(x)}'.strip()
             + (f" · ⚡ RS-Tempo: unter den besten 10 % des Reviers (Karte, kein Befehl: {_m('rs_tempo')}, 3 von 4)"
                if x.get("rs_tempo_spitze") else ""),
             f'Rang {x["rang_vor4"]} → {x["rang"]}',
             *(["führt aus der Korrektur: seit dem Markttief klar vor dem Index, nahe am Hoch"
                + (" · ▲▲▲" if rueckenwind.dreifach(x) else "")] if x.get("fuehrt") else []),
             *(["Momentum " + _momentum(x)] if x.get("momentum") else []),
             (f"Hoch −{zahl(ab, 0)} %" if ab is not None else "Hoch –")]   # ✈️ seit 04.12.2026 raus (einstieg27)
    zb = _branche_zirkel(tk)
    nachschub = ["Volumen " + (_zufluss(x.get("zufluss"), x.get("trocken")) or "–") + " (Lesekarte: gemessen ohne Vorteil)",
                 f'Sektor {x["sektor"]} ({_fn(x["sektor_feld"]) or "–"}{", stabil" if x.get("sektor_stabil") else ""})',
                 f'Branche {x["branche"]} ({_fn(x["branche_feld"]) or "–"}{", stabil" if x.get("branche_stabil") else ""})'
                 + (f" · Zirkel {zirkel_wort(zb)} (beschreibt, sagt nicht voraus)" if zb else ""),
                 *([f'Thema {(x["thema"] or "").split(" · ")[0][:THEMA_ZEICHEN]}'] if x.get("thema") else []),
                 *(["🐺 Einzelkämpfer – stark, aber die Branche liegt hinten"] if x.get("einzelkaempfer") else [])]
    return [("⚔️ Kraft · Wie stark ist der Kurs?", kraft_ampel(x), front),
            ("💰 Nachschub · Fließt Geld hinein?", x["geld_ampel"], nachschub)]


def _branche_zirkel(tk):
    import zirkel
    return zirkel.branche(tk)


def zirkel_wort(z, vor=""):
    """Zirkel einer Gruppe in Worten (Micky 23.11.2026, Branchen auf den Zirkel): „Branche 2 (Aufwärts) 🌊“ – dahinter
    der Halt der Phase (🏰 hält · 🌊 Welle · ⛈️ Sturm, zeichen.halt)."""
    import zeichen
    return f'{vor}{z["wort"]} ({z["name"]}) {zeichen.halt(z)[0]}'.strip()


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


def _kreis(tk, kreis):
    """Der gespeicherte Kreislauf eines Titels (zeichen.laden) oder {}."""
    return (kreis.get("titel") or {}).get(tk) or {}


def _rs(x, k=None, wort=False):
    """RS als Zeichen (Micky 05.12.2026: nur Zeichen): ⭐ RS-Hoch vor Kurs, 🥷 verdeckte Stärke (RS-Linie steigt in 20
    Tagen, während der Kurs nachgibt – zeichen.rs_linie im Kreislauf), Pfeil der Richtung – „⭐ 🥷 ⏫“. Die Steigung in %
    steht auf der Titelseite; ⚡ RS-Tempo nur dort (einstieg36: Karte)."""
    return " ".join(s_ for s_ in ("⭐" if x.get("rs_hoch_vor_kurs") else "", "🥷" if _verdeckt(k) else "",
                                  PFEIL.get(_richtung(x), "")) if s_)


def _verdeckt(k):
    """🥷 verdeckte Stärke: RS-Linie steigt in 20 Tagen um ≥ 2 %, während der Kurs nachgibt (einstieg35: +0,74 gegen
    +0,44 R, 4 von 4)."""
    return any(str(z_.get("text", "")).startswith("RS-Linie steigt") for z_ in (k or {}).get("zeichen") or []
               if isinstance(z_, dict))


def _relativ(k, wort):
    """True, wenn ein Text der Schwäche im Kreislauf (zeichen.relativ) das Wort enthält."""
    return any(wort in t_ for t_ in ((k or {}).get("relativ") or {}).get("schwaeche") or [])


def _alter(v):
    """Alter einer Kreuzung für die Anzeige: 0 → „heute“, n → „n T“, alte Läufe (True) → ""; None → None."""
    if v is None or v is False:
        return None
    if v is True:
        return ""
    return "heute" if int(v) == 0 else f"{int(v)} T"


def _lage_zeichen(x, f, wort=False):
    """Lage als Zeichen (Micky 05.12.2026, nur Gemessenes; Bedeutung und Messung in ERKLAERUNG): 📈 ✚ 50/200 ↗ 50/200
    ✚ 100/350 ↗ 100/350 ⤵ (Tag), ✚ 10/40 W ↗ 10/40 W ◆ Enge W (letzte abgeschlossene Woche). ✚ steht 20 Handelstage
    nach der Kreuzung mit ihrem Alter, z. B. „✚ 50/200 · 7 T“ (einstieg46, Micky 06.12.2026). wort=True hängt den Namen
    an (Skizze im Chart)."""
    ab = x.get("abstand_hoch")
    teile = []
    for z_, w_, ja in (("📈", "Aufwärtstrend", f.get("lv_spalte") == "AT"),
                       ("✚ 50/200", "", None), ("↗ 50/200", "naht", x.get("naht_50_200")),
                       ("✚ 100/350", "", None), ("↗ 100/350", "naht", x.get("naht_100_350")),
                       ("⤵", f">{zahl(WEIT_UNTER_HOCH, 0)} % unter dem Hoch", ab is not None and ab > WEIT_UNTER_HOCH),
                       ("✚ 10/40 W", "", None), ("↗ 10/40 W", "naht", x.get("naht_10_40")), ("✚ 50/200 4h", "", None),
                       ("◆ Enge W", "", x.get("enge_woche"))):
        if z_.startswith("✚"):
            alt = _alter(x.get("kreuz_" + z_[2:].replace(" W", "").replace(" 4h", "_4h").replace("/", "_")))
            if alt is not None:
                teile.append(z_ + (f" · {alt}" if alt else ""))
        elif ja:
            teile.append(z_ + (f" {w_}" if wort and w_ else ""))
    return " ".join(teile)


def _warnung(x, k=None, wort=False, vorhut=True):
    """Warnungen als Zeichen (Micky 05.12.2026, gemessen hinten; Bedeutung und Messung in ERKLAERUNG): 🔝 📉 🕳️ Vorhut
    ⛈️. wort=True hängt den Namen an (Skizze im Chart); vorhut=False ohne „Vorhut“ (in der Liste ist sie der Abschnitt).
    """
    import rueckenwind
    import zeichen
    ab = x.get("abstand_hoch")
    sturm = zeichen.halt(zeichen.zirkel(k))[0] == zeichen.HALT["sturm"] if k else False
    return " ".join(z_ + (f" {w_}" if wort and w_ else "")
                    for z_, w_, ja in (("🔝", "am Hoch", ab is not None and ab <= AM_HOCH),
                                       ("📉", "Schwäche i. d. Stärke", _relativ(k, "Schwäche in der Stärke")),
                                       ("🕳️", "RS-Tief", _relativ(k, "52-Wochen-Tief")),
                                       ("Vorhut", "", vorhut and klasse(x) == rueckenwind.KLASSEN.index("Vorhut") + 1),
                                       ("⛈️", "Sturm", sturm))
                    if ja)


AM_HOCH = 3.0              # 🔝 am Hoch: höchstens 3 % unter dem 52-Wochen-Schlusshoch (einstieg33)
WEIT_UNTER_HOCH = 25.0     # ⤵ mehr als 25 % unter dem 52-Wochen-Schlusshoch (einstieg33)


def _momentum_zeichen(x):
    """🚀, wenn der Titel über 1, 3 oder 6 Monate unter den besten 2 % des Reviers ist (Kullamägi), sonst leer; die
    Prozente stehen auf der Titelseite."""
    return "🚀" if any(top for _, top in (x.get("momentum") or {}).values()) else ""


def _ueber_zeichen(x):
    """🌡️ Überdehnung als Zeichen (Micky 05.12.2026): ⚠️ überdehnt · ⏳ wirkt nach · ↗ nähert sich · ✓ normalisiert
    (auch heute) · ↘ an der 50er · 🤝 Übernahme? – eine Regel mit einstieg.UEBER_STAND; ATR und Linien auf der
    Titelseite."""
    import einstieg
    u = x.get("ueberdehnung") or {}
    z_ = ("✓" if u.get("heute") else "↘") if u.get("an50") else einstieg.UEBER_STAND.get(u.get("stand"), ("", ""))[0]
    return " ".join(s_ for s_ in (z_, "🤝" if x.get("uebernahme") else "") if s_)


TABELLE_HOEHE = 560            # Layout: Höhe der Tabelle je Klasse höchstens
TABELLE_ZEILE = 35             # Layout: Höhe einer Zeile
TABELLE_RAND = 3               # Layout: Rand der Tabelle
ANGRIFF_OFFEN = tuple(f"{i} · {KLASSEN[i - 1]}" for i in (1, 2))   # Garde und Angriff aufgeklappt
BREITE = {"Titel": 130, "Rang": 55, "Einstieg": 90, "🌡️ Überdehnung": 110, "RS": 90, "🚀 Momentum": 95,
          "💰 Nachschub": 100, "Lage": 260, "⚠️ Warnung": 140, "📅 Zahlen": 105}   # Layout: px
SPALTEN = tuple(BREITE)
# Micky 05.12.2026: Seite Kandidaten · Truppen nur noch Kacheln und Schlachtordnung; jede Spalte ein fester Satz Zeichen, leer =
# nichts (kein „–“), Zahlen nur im Rang (und das Datum bei 📅); ⚔️ Kraft raus (folgt aus der Klasse), ▲▲▲-Tabelle und
# Überdehnungs-Block raus (▲▲▲ als Auswahl, Überdehnung als Zeichen). Reihenfolge in der Klasse: Einstieg heute (nach
# Stufe), dann ▲▲▲, dann Rang. Zeichenerklärung aus ERKLAERUNG – eine Quelle für Erklärung, Spaltenhilfe und Systemkarte.
def _karte(k, zusatz="", mit_zahl=True):
    """Zeile der Zeichenerklärung aus der einen Quelle (einstieg.KARTEN): (Zeichen, „Name: Regel“, „Zahl, Abschnitte (Quelle)“)."""
    x = next(kt[k] for kt in einstieg.KARTEN.values() if k in kt)
    z = ", ".join(w for w in ((_m(k) if mit_zahl and "ohne" in x else ""), x.get("abschnitte", "")) if w)
    if x.get("mit_jung") is not None:
        z += f"; 2024–26 {_m(k, jung=True)}"
    if x.get("basis") and z:
        z = f'{x["basis"]} {z}'
    return x["zeichen"], f'{x["name"]}: {x["regel"]}{zusatz}', (f'{z} ({x["quelle"]})' if z else "")


ERKLAERUNG = (   # Spalte → [(Zeichen, Bedeutung, gemessen)]; die Zahlen aus den Messungen in werkzeuge/messung
    ("Titel", [_karte("dreifach"),
               ("◆ · 🎯", "auf deiner Watchlist bzw. deiner Trade-Liste", ""),
               ("jung n M", "junger Titel, erst n Monate an der Börse – RS und Hochs aus kürzerer Zeit", "")]),
    ("Rang", [("1–99", "RS-Rang im Revier nach IBD (letztes Quartal 40 %, die drei davor je 20 %): 99 = stärker als "
                       "99 % aller Titel", f"ab {_s('rang')} volle Stufe: {einstieg.baender()} ({einstieg.STUFEN_KARTE['voll']['baender_quelle']})")]),
    ("Einstieg", [_karte("voll", f" – E3 allein nur bei Rang {_s('e3_rang')}"), _karte("schwach", mit_zahl=False),
                  (*_karte("ohne")[:2], f"🦈 {einstieg.markt_zahl('haie')} ({einstieg.MARKT_KARTE['quelle']})"),
                  *[(x["kurz"], f'{x["name"]}: {x["regel"]}', einstieg.einstieg_zahl(k) + f' ({x["quelle"]})')
                    for k, x in sorted(einstieg.EINSTIEG_KARTE.items())],
                  _karte("rueck"), _karte("flach"),
                  (einstieg.ZEICHEN_KARTE["short"]["zeichen"], einstieg.ZEICHEN_KARTE["short"]["regel"],
                   f'{einstieg.zahl(einstieg.ZEICHEN_KARTE["short"]["mit"], True)} in der Korrektur, über alle Tage ±0')]),
    ("🌡️ Überdehnung", [_karte("ueberdehnt"),
                        ("⏳", "wirkt nach: war überdehnt, die 50er noch nicht berührt – auch der erste Rücksetzer ist "
                              "zu früh", ""),
                        ("↗", f"nähert sich: {_s('ueber_nah')}–{_s('ueber')} ATR über der 350er – nur Hinweis", "altes Maß (einstieg15–19): +0,52 statt +0,41 R"),
                        ("✓", "normalisiert: nach der Überdehnung die 50er berührt (bis 20 Tage) – Kauf wieder normal",
                         "altes Maß (einstieg15–19): +0,45 statt +0,23 R"),
                        (*_karte("an50")[:2], f"altes Maß ({einstieg.ZEICHEN_KARTE['an50']['quelle']}): {_m('an50')}"),
                        (*_karte("uebernahme")[:2], f"2024–26 mit 🤝 {_m('uebernahme')} (n {einstieg.ZEICHEN_KARTE['uebernahme']['n']}, {einstieg.ZEICHEN_KARTE['uebernahme']['quelle']})")]),
    ("RS", [("⭐", "RS-Hoch vor dem Kurs: die RS-Linie macht ein neues Hoch, bevor der Kurs es tut",
             "+0,50 gegen +0,43 R, 4 von 4"),
            ("🥷", "verdeckte Stärke: die RS-Linie steigt in 20 Tagen um ≥ 2 %, während der Kurs nicht gestiegen ist",
             "+0,74 gegen +0,44 R, 4 von 4"),
            ("⏫ ⬆️ ↗️ ↘️ ⬇️", "Richtung der RS-Linie gegen den S&P 500: steigt schneller · steigt · dreht nach oben · "
                             "dreht nach unten · fällt – sie entscheidet mit über die Klasse", "")]),
    ("🚀 Momentum", [("🚀", "unter den besten 2 % des Reviers über 1, 3 oder 6 Monate (Kullamägi)",
                     "+0,62 gegen +0,43 R, 3 von 4")]),
    ("💰 Nachschub", [("🟢", "Geld fließt hinein: mindestens zwei von Sektor, Branche, Thema vorne (führend oder "
                             "erstarkend), keiner schwächelnd", "+0,50 gegen +0,39 R, 3 von 4"),
                     ("🟡", "eine Stimme vorne", ""), ("🔴", "keine vorne", "")]),
    ("Lage", [("📈", "Livermores Notizbuch steht heute in der Spalte Aufwärtstrend", f"{_m('lage_auf')}, 4 von 4"),
              ("✚ 50/200 · n T", f"die 50er kreuzte vor n Handelstagen die 200er nach oben (steht {_s('kreuz_tage')} Tage, „heute“ am Tag "
                                 "selbst)", f"am Tag {_m('k50200_tag')}; Truppe am Tag +1,25, Tage 1–20 +1,07 bis {_m('k50200_tage')}"),
              ("↗ 50/200", "die Kreuzung 50/200 naht: die 50er läuft auf die 200er zu, bei gleichem Tempo der letzten 5 Tage "
                           "kreuzt sie in höchstens 10 Tagen", f"{_m('k50200_nah')}, Truppe {_m('k50200_nah_truppe')}, 3 von 4"),
              ("✚ 100/350 · n T", f"die 100er kreuzte vor n Handelstagen die 350er nach oben (steht {_s('kreuz_tage')} Tage)",
               f"am Tag {_m('k100350_tag')}, Truppe +1,14 (4 von 4); Tage 1–20 Truppe +0,75 bis +1,05"),
              ("↗ 100/350", "die Kreuzung 100/350 naht (in höchstens 10 Tagen bei gleichem Tempo)",
               f"{_m('k100350_nah')}, Truppe {_m('k100350_nah_truppe')}, 4 von 4"),
              ("⤵", "mehr als 25 % unter dem 52-Wochen-Schlusshoch – Luft nach oben, kein Zeichen der Schwäche",
               f"{_m('tief25')}, 4 von 4"),
              ("✚ 10/40 W · n T", "Woche: die 10er kreuzte die 40er nach oben, vor n Handelstagen (Ende der "
                                   f"Kreuzungswoche; steht {_s('kreuz_tage')} Tage)", "+0,59 gegen +0,42 R; Truppe +1,05 bis +1,19 bis Tag 20"),
              ("✚ 50/200 4h · n T", f"4 Stunden: die 50er kreuzte die 200er nach oben, vor n Handelstagen (steht {_s('kreuz_tage')} Tage)",
               f"nur 2 Jahre (einstieg50): Truppe {_m('k4h')}, alle Titel {_m('k4h_alle')}, je 3 von 4"),
              ("↗ 10/40 W", "Woche: die 10er läuft auf die 40er zu, Kreuzung in höchstens 4 Wochen bei gleichem Tempo",
               f"{_m('k1040_nah')}, Truppe {_m('k1040_nah_truppe')}, 3 von 4"),
              ("◆ Enge W", f"Woche: die letzte Woche ruhig – Schwankung 5 Wochen unter {_s('enge')} % der 50 Wochen",
               f"alle Titel {_m('enge_w')}, 3 von 4")]),
    ("⚠️ Warnung", [("🔝", "am Hoch: höchstens 3 % unter dem 52-Wochen-Schlusshoch – nicht hinterherlaufen",
                     f"{_m('am_hoch')}"),
                    ("📉", "Schwäche in der Stärke", f"{_m('schwaeche')}, 4 von 4 hinten"),
                    ("🕳️", "RS-Linie am 52-Wochen-Tief", "+0,31 gegen +0,47 R, 4 von 4 hinten"),
                    ("Vorhut", "Klasse Vorhut: RS-Linie steigt, aber das Geld der Branche fehlt – in der Liste ist das der "
                               "Abschnitt 4 · Vorhut, im Chart steht es als Warnung",
                     f"{_m('vorhut')}, 4 von 4 hinten"),
                    ("⛈️", "Sturm im Zirkel", "Einstiege der Truppe +0,58 gegen +0,75 R, 4 von 4 hinten")]),
    ("📅 Zahlen", [("📅 TT.MM.", "Zahlentermin in den nächsten 14 Tagen", ""),
                  ("⚠️", "in höchstens 7 Tagen: Lückenrisiko – am Reaktionstag Lücke durch den Stopp in etwa 1 von 40 "
                        "Fällen (Truppe); Knock-out: Abstand ≥ 5 ATR oder Aktie", "im Schnitt kein Schaden (einstieg29)")]))
SPALTEN_HILFE = {sp: " · ".join(f"{z} {b}" + (f" ({m})" if m else "") for z, b, m in zeilen) for sp, zeilen in ERKLAERUNG}


def erklaerung_html():
    """Die Zeichenerklärung (Micky 05.12.2026): je Spalte das Zeichen, was es heißt und wie es gemessen abschneidet."""
    teile = []
    for sp, zeilen in ERKLAERUNG:
        teile.append(f'<div style="margin:0 0 12px"><div style="font-weight:600;color:{TEXT};font-size:14px;'
                     f'margin:0 0 4px">{t(sp)}</div>'
                     + "".join(f'<div style="display:grid;grid-template-columns:110px 1fr 260px;gap:10px;padding:4px 0;'
                               f'border-top:1px solid {RAND};font-size:13px;color:{TEXT_2}"><span style="color:{TEXT}">'
                               f'{t(z)}</span><span>{t(b)}</span><span style="color:{TEXT_3}">{t(m)}</span></div>'
                               for z, b, m in zeilen) + '</div>')
    return "".join(teile)


def erklaerung_karten():
    """Die Zeichen der Liste als Karten für die Systemkarte (Abschnitt 5) – aus derselben ERKLAERUNG."""
    return "".join(f'<div class="k"><div class="h3">{t(sp)}</div><ul>'
                   + "".join(f'<li><b>{t(z)}</b> {t(b)}' + (f' – {t(m)}' if m else "") + '</li>' for z, b, m in zeilen)
                   + '</ul></div>' for sp, zeilen in ERKLAERUNG)


def _kontext(erg):
    """Was jede Zeile der Listen braucht, einmal gelesen: Watchlists, Kreislauf, Zirkel-Feld, Einstiege, ▲▲▲, Ordnung."""
    import einstieg
    import watchlists
    import zeichen
    import zirkel
    ein, drei_ = einstiege_kurz(), {t_ for t_, _ in dreifach_liste(erg)}
    folge = {**{z_: i for i, z_ in enumerate(einstieg.STUFE.values())}, "🐻": len(einstieg.STUFE)}

    def ordnung(p):
        tk, x = p
        return (klasse(x) or len(KLASSEN) + 1, folge.get(ein.get(tk, "").split(" ")[0], len(folge)),
                tk not in drei_, -(x.get("rang") or 0))
    return {"wl": watchlists.laden(), "kreis": zeichen.laden(), "feld": zirkel.feld(), "ein": ein, "drei": drei_,
            "ordnung": ordnung, "stand": erg["stand"],
            "uebern": {tk: uebernahme_text(x) for tk, x in erg["titel"].items() if uebernahme_text(x)}}


def _zeile(tk, x, kx):
    """Eine Zeile der Schlachtordnung: jede Spalte ein fester Satz Zeichen (ERKLAERUNG), leer = nichts."""
    termin, warn = _termin(x, kx["stand"])
    drei = " ▲▲▲" if tk in kx["drei"] else ""
    k_ = _kreis(tk, kx["kreis"])
    return {"Titel": _link(tk, tk + _marke(tk, kx["wl"]) + drei + (f' · jung {x["jung"]} M' if x.get("jung") else "")),
            "Rang": x.get("rang"), "Einstieg": kx["ein"].get(tk, ""), "🌡️ Überdehnung": _ueber_zeichen(x),
            "RS": _rs(x, k_), "🚀 Momentum": _momentum_zeichen(x), "💰 Nachschub": PUNKT[x["geld_ampel"]],
            "Lage": _lage_zeichen(x, kx["feld"].get(tk) or {}), "⚠️ Warnung": _warnung(x, k_, vorhut=False),
            "📅 Zahlen": (f'📅 {termin.split(" ")[0]}' + (" ⚠️" if "Lückenrisiko" in termin else "") if warn else "")}


def liste(erg, nur=None):
    """Alle Titel nach Schlachtordnung (Micky 23.11.2026, neu geordnet 05.12.2026): je Klasse ein Abschnitt, jede
    Spalte ein fester Satz Zeichen (ERKLAERUNG), leer = nichts. In der Klasse: Einstieg heute (nach Stufe), dann ▲▲▲,
    dann Rang. Nichts gefiltert; ohne Daten grau mit Grund. nur = "Watchlist", "Trade" oder "▲▲▲".
    → {Abschnitt: DataFrame} in der Reihenfolge Garde … Rückzug, ohne Klasse, ohne Daten."""
    kx = _kontext(erg)
    wl, drei_ = kx["wl"], kx["drei"]
    abschnitte = {f"{i} · {n}": [] for i, n in enumerate(KLASSEN, 1)}
    abschnitte["ohne Klasse"], abschnitte["🤝 Übernahme bestätigt"], abschnitte["ohne Daten"] = [], [], []
    for tk, x in sorted(erg["titel"].items(), key=kx["ordnung"]):
        if (nur == "▲▲▲" and tk not in drei_) or (nur and nur != "▲▲▲" and tk not in wl[nur]):
            continue
        if tk in kx["uebern"]:                  # 🤝 bestätigt: eigener Abschnitt, grau mit Grund (20.12.2026)
            abschnitte["🤝 Übernahme bestätigt"].append({"Titel": _link(tk, tk + _marke(tk, wl)), "Einstieg": kx["uebern"][tk]})
            continue
        k = klasse(x)
        abschnitte[f"{k} · {KLASSEN[k - 1]}" if k else "ohne Klasse"].append(_zeile(tk, x, kx))
    for o in erg.get("ohne_daten") or []:       # nicht rechenbar: grau mit Grund, damit nichts still fehlt
        if nur and (nur == "▲▲▲" or o["tk"] not in wl[nur]):
            continue
        abschnitte["ohne Daten"].append({"Titel": _link(o["tk"], o["tk"] + _marke(o["tk"], wl)), "Einstieg": o["grund"]})
    return {n: pd.DataFrame(r, columns=SPALTEN).fillna({c: "" for c in SPALTEN if c != "Rang"})
            for n, r in abschnitte.items() if r}


KREUZ_ABSCHNITTE = (   # Seite Kandidaten · Kreuzungen (Micky 05.12.2026): Feld in rueckenwind, Name, Ebene, Erklärung mit Messung
    ("kreuz_50_200", "✚ 50/200 – gekreuzt in den letzten 20 Tagen", "Tag", "die 50er kreuzte die 200er nach oben und "
     f"steht noch darüber; Kauf am Tag der Kreuzung Truppe +1,25 R, an den Tagen 1–20 danach +1,07 bis {_m('k50200_tage')} "
     "(einstieg46, je 3 von 4)"),
    ("kreuz_100_350", "✚ 100/350 – gekreuzt in den letzten 20 Tagen", "Tag", "die 100er kreuzte die 350er nach oben – "
     "am Tag selbst Truppe +1,14 R (4 von 4), Tage 1–20 +0,75 bis +1,05; danach übernimmt E1 (einstieg46)"),
    ("kreuz_10_40", "✚ 10/40 W – gekreuzt in den letzten 20 Tagen", "Woche", "die 10-Wochen-Linie kreuzte die 40-Wochen-"
     "Linie (Ende der Kreuzungswoche); Truppe +1,05 bis +1,19 R bis Tag 20 (einstieg46, 3 von 4)"),
    ("kreuz_50_200_4h", "✚ 50/200 4h – gekreuzt in den letzten 20 Tagen", "4 Stunden", "die 50er kreuzte die 200er auf "
     f"4-Stunden-Kerzen nach oben und steht noch darüber; Kauf an der Kreuzung Truppe {_m('k4h')}, alle "
     f"Titel {_m('k4h_alle')} (je 3 von 4) – nur 2 Jahre gemessen (einstieg50), kein Einstieg E1–E7"),
    ("e1_heute", "↩ E1 · Rücksetzer nach Kreuzung – heute", "Tag", f"der erste Rücksetzer ({_s('rueck')} ATR unter dem {_s('rueck_hoch')}-Tage-Hoch, "
     f"über der 50er) in den {_s('kreuz_fenster')} Tagen nach einer Kreuzung 50/200, 100/350 oder 10/40 W – E1 feuert heute (einstieg45: "
     "Truppe +1,07 gegen +0,49 R; 91–93 % aller Kreuzungen setzen so zurück, einstieg44)"),
    ("e1_fenster", "⏳ E1 · Fenster offen – wartet auf den Rücksetzer", "Tag", f"Kreuzung in den letzten {_s('kreuz_fenster')} Tagen, die kurze "
     "Linie steht noch oben, der erste Rücksetzer ist noch nicht gekommen – hier entsteht E1"),
    ("naht_50_200", "↗ 50/200 – die Kreuzung naht", "Tag", "die 50er läuft auf die 200er zu, Kreuzung bei gleichem Tempo "
     f"in höchstens 10 Tagen ({_m('k50200_nah')}, Truppe {_m('k50200_nah_truppe')}, 3 von 4)"),
    ("naht_100_350", "↗ 100/350 – die Kreuzung naht", "Tag", "die 100er läuft auf die 350er zu, Kreuzung in höchstens "
     f"10 Tagen ({_m('k100350_nah')}, Truppe {_m('k100350_nah_truppe')}, 4 von 4)"),
    ("naht_10_40", "↗ 10/40 W – die Kreuzung naht", "Woche", "die 10er läuft auf die 40er zu, Kreuzung in höchstens 4 Wochen "
     f"({_m('k1040_nah')}, Truppe {_m('k1040_nah_truppe')}, 3 von 4)"))
KREUZ_SPALTEN = ("Titel", "Klasse", "Kreuzung") + SPALTEN[1:]
KREUZ_BREITE = {**BREITE, "Klasse": 120, "Kreuzung": 130}   # Layout: px


def kreuz_kacheln(teile):
    """Kacheln der Seite Kandidaten · Kreuzungen: je Kreuzung die Zahl der Titel heute, davon in der Truppe (Garde, Angriff)."""
    import rueckenwind
    kacheln = []
    for name, ebene, _, df in teile:
        truppe = int(df["Klasse"].isin([f"{i} · {KLASSEN[i - 1]}" for i in rueckenwind.ANGRIFF_KLASSEN]).sum()) if len(df) else 0
        kacheln.append(f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;'
                       f'min-width:170px"><div style="color:{TEXT_2};font-size:13px">{t(name.split(" – ")[0])} · {ebene}</div>'
                       f'<div style="color:{GRUEN if len(df) else TEXT_3};font-size:26px;font-weight:600">{len(df)}</div>'
                       f'<div style="color:{TEXT_3};font-size:12px">davon Truppe {truppe}</div></div>')   # Layout
    return seite('<div style="display:flex;flex-wrap:wrap;gap:12px">' + "".join(kacheln) + '</div>'
                 f'<p style="color:{TEXT_3};font-size:13px;margin:10px 0 0">Nur Kreuzungen nach oben und ihr Anflug – '
                 f'gemessen und tragend. Die Kreuzungen nach unten tragen weder als Warnung für Long (einstieg42) noch als '
                 f'Short (einstieg43: alle −0,13 bis −0,21 R nach 20 Tagen).</p>', oben=8, unten=0)   # Layout


def kreuzungen_liste(erg):
    """Seite Kandidaten · Kreuzungen (Micky 05.12.2026: „eine eigene seite nur mit den kreuzungen … auch die titel, wo sich die
    linien zum kreuzen nähern“): je Kreuzung ein Abschnitt, alle Titel, die Truppe (Garde, Angriff) zuerst, dann wie
    auf der Seite Kandidaten · Truppen. Nur Long – die Kreuzungen nach unten tragen weder als Warnung (einstieg42) noch als Short
    (einstieg43). → [(Name, Ebene, Erklärung, DataFrame)]."""
    kx = _kontext(erg)
    e1_heute = {tk for tk, f in kx["feld"].items() if "e1" in ((f.get("trade") or {}).get("arten") or [])}

    def wert(tk, x, feld_):
        if feld_ == "e1_heute":
            return tk in e1_heute
        if feld_ == "e1_fenster":                                  # wartet noch: offen, E1 feuert heute nicht
            return x.get("e1_fenster") if tk not in e1_heute else None
        if feld_.startswith("kreuz"):                              # Alter 0 heißt heute – nicht „leer“
            return _alter(x.get(feld_)) is not None
        return x.get(feld_)

    def kreuzung(tk, x, feld_, ebene):
        v = x.get(feld_)
        if feld_.startswith("naht"):
            return f'in ≈ {v} {"W" if ebene == "Woche" else "T"}'
        if feld_ == "e1_fenster":
            return f'{v["name"]} vor {v["seit"]} T'
        if feld_.startswith("kreuz"):
            alt = _alter(v)
            return "heute" if alt == "heute" else (f"vor {alt}" if alt else "")
        return ""
    aus = []
    for feld_, name, ebene, erkl in KREUZ_ABSCHNITTE:
        zeilen = []
        def folge(p):                                              # ✚: Truppe zuerst, darin die frischeste Kreuzung oben
            v = p[1].get(feld_)
            frisch = int(v) if feld_.startswith("kreuz") and isinstance(v, int) and not isinstance(v, bool) else 0
            o_ = kx["ordnung"](p)
            return (o_[0], frisch) + tuple(o_[1:])
        for tk, x in sorted(erg["titel"].items(), key=folge):
            if not wert(tk, x, feld_) or tk in kx["uebern"]:   # 🤝 bestätigt: nicht handelbar
                continue
            k = klasse(x)
            z_ = _zeile(tk, x, kx)
            z_["Klasse"] = f"{k} · {KLASSEN[k - 1]}" if k else ""
            z_["Kreuzung"] = kreuzung(tk, x, feld_, ebene)
            zeilen.append(z_)
        mit = feld_.startswith(("naht", "kreuz")) or feld_ == "e1_fenster"
        spalten = [c for c in KREUZ_SPALTEN if c != "Kreuzung" or mit]
        aus.append((name, ebene, erkl, pd.DataFrame(zeilen, columns=spalten)))
    return aus


POWER_SPALTEN = ("Titel", "Klasse", "Powerplay", "Fehlt") + SPALTEN[1:]
POWER_BREITE = {**BREITE, "Klasse": 120, "Powerplay": 150, "Fehlt": 70}   # Layout: px
POWER_TEXT = ("Powerplay (Micky 08.12.2026, seit 13.12.2026 mit vier Verstärkern): Titel der Truppe – Garde oder Angriff, "
              f"Rang ≥ {_s('rang')} –, bei denen mindestens {_s('pp_voll_wort')} der vier Verstärker zusammenkommen: ✚4h die 50er hat die 200er auf "
              f"4 Stunden nach oben gekreuzt (≤ {_s('kreuz_tage')} Handelstage) · ▲▲▲ dreifacher Rückenwind · 🚩 Rückeroberung · 🪶 flacher "
              f"Rücksetzer, weniger als {_s('flach')} % des Laufs abgegeben (Tag). Gemessen an E1–E7 der Truppe bei steigendem Gelände "
              f"(Kauf am Schluss, Stopp {_s('stopp')} ATR, Kronleuchter-Exit): Die Verstärker addieren sich – 2 Jahre (einstieg66): "
              f"{einstieg.powerplay_reihe()} (einstieg71); 🪶 allein über 10 Jahre {_m('flach')} "
              f"(4 von 4), ▲▲▲ und 🚩 zusammen {_m('dreifach_rueck')} (einstieg51). Nähert sich = {_s('pp_nah')} von 4. Gekauft wird mit "
              "einem Einstieg E1–E7 – Titel mit Einstieg heute stehen oben.")
POWER_GELAENDE = ("🦈 Haie im Wasser: das Gelände steigt nicht und ein Bärenmarkt-Wächter ist laut – dann trägt auch "
                  f"Powerplay nicht (einstieg51: ohne steigendes Gelände ▲▲▲ +0,07 R, 🚩 −0,19 R; einstieg57: 🦈 {einstieg.markt_zahl('haie')}). "
                  "Die Titel stehen zur Beobachtung da.")


def powerplay_liste(erg):
    """Seite Kandidaten · Powerplay (Micky 08.12.2026: „eine eigene seite nur für dieses setup … da kommen nur die titel drauf, die
    diese kriterien erfüllen oder sich diesen kriterien annähern“): seit 13.12.2026 mindestens 3 von 4 Verstärkern ·
    nähert sich = 2 von 4.
    Je Abschnitt Einstieg heute zuerst (nach Stufe), dann Rang. → [(Name, DataFrame)]."""
    import rueckenwind
    kx = _kontext(erg)
    voll, nah = f"⚡ Powerplay – {einstieg.POWERPLAY_VOLL} oder 4 Verstärker", f"Nähert sich – {einstieg.POWERPLAY_NAH} von 4"
    abschnitte = {voll: [], nah: []}
    def long_heute(tk):
        e_ = kx["ein"].get(tk, "")
        return bool(e_) and not e_.startswith("🐻")
    for tk, x in sorted(erg["titel"].items(), key=lambda p: (not long_heute(p[0]), kx["ordnung"](p))):
        p_ = rueckenwind.powerplay({**x, "rueck": x.get("rueck") or ((kx["feld"].get(tk) or {}).get("trade") or {}).get("rueck")})
        if not p_ or len(p_["da"]) < einstieg.POWERPLAY_NAH or tk in kx["uebern"]:   # 🤝 bestätigt: nicht handelbar
            continue
        k = klasse(x)
        z_ = _zeile(tk, x, kx)
        z_.update({"Klasse": f"{k} · {KLASSEN[k - 1]}", "Powerplay": " · ".join(p_["da"]), "Fehlt": " ".join(p_["fehlt"])})
        abschnitte[voll if len(p_["da"]) >= einstieg.POWERPLAY_VOLL else nah].append(z_)
    return [(name, pd.DataFrame(z, columns=[c for c in POWER_SPALTEN if c != "Fehlt" or name.startswith("Nähert")]))
            for name, z in abschnitte.items()]


def einstieg_heute(df):
    """Wer heute einen Einstieg hat, mit Ampel und 🤝 (Micky 20.12.2026: die bloße Zahl führte in die Irre – „das eine
    ist eine übernahme, dann bleibt ja nur noch dieser titel“) → „INSM ⚪ 🤝 · …“ oder „keiner“."""
    if not len(df):
        return "keiner"
    heute = df[df["Einstieg"].astype(str).str.match(r"^[🟢🟡⚪]")]
    return " · ".join(f'{ticker_aus_link(z["Titel"])} {str(z["Einstieg"])[0]}'
                      + (" 🤝" if any("🤝" in str(v) for v in z.values) else "")
                      for _, z in heute.iterrows()) or "keiner"


def powerplay_kopf(teile):
    """Kacheln (Zahl je Abschnitt, davon mit Einstieg heute), die Erklärung und – wenn das Gelände nicht steigt – der
    Hinweis."""
    import einstieg
    kacheln = "".join(
        f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;min-width:200px">'
        f'<div style="color:{TEXT_2};font-size:13px">{t(name)}</div>'
        f'<div style="color:{GRUEN if len(df) else TEXT_3};font-size:26px;font-weight:600">{len(df)}</div>'
        f'<div style="color:{TEXT_3};font-size:12px">Einstieg heute: {einstieg_heute(df)}</div></div>'   # Layout
        for name, df in teile)
    hinweis = "" if einstieg.frei() is not False else \
        f'<p style="color:{TEXT};font-size:14px;margin:10px 0 0;border-left:3px solid {ROT};padding-left:10px">{t(POWER_GELAENDE)}</p>'
    return markt_banner() + schub_banner() + seite(f'<div style="display:flex;flex-wrap:wrap;gap:12px">{kacheln}</div>{hinweis}'
                 f'<p style="color:{TEXT_3};font-size:13px;margin:10px 0 0">{t(POWER_TEXT)}</p>', oben=12, unten=4)   # Layout


WATCH_SPALTEN = ("Titel", "Klasse") + SPALTEN[1:]
ABGLEICH_STAND = os.path.join(HIER, "..", "daten", "nachtlauf", "von_tv_stand.txt")


def ticker_aus_link(link):
    """Ticker aus dem Verweis der Titel-Spalte („?seite=Titelseite&t=HWM&z=…“) oder None."""
    import re
    m = re.search(r"[?&]t=([^&]+)", str(link or ""))
    return m.group(1) if m else None


def watchlist_liste(erg, name):
    """Seite Kandidaten · Watchlist (Micky 05.12.2026): die Titel einer Liste mit denselben Zeichen wie die Seite Kandidaten · Truppen und der
    Klasse, in derselben Reihenfolge; Titel ohne Rechnung (zu jung, ohne Kurse) grau mit Grund."""
    import watchlists
    kx = _kontext(erg)
    drin = set(watchlists.liste(name))
    zeilen = []
    for tk, x in sorted(((t_, x) for t_, x in erg["titel"].items() if t_ in drin), key=kx["ordnung"]):
        if tk in kx["uebern"]:                      # 🤝 bestätigt: bleibt in deiner Liste, grau mit Grund
            zeilen.append({"Titel": _link(tk, tk + _marke(tk, kx["wl"])), "Einstieg": kx["uebern"][tk]})
            continue
        k = klasse(x)
        z_ = _zeile(tk, x, kx)
        z_["Klasse"] = f"{k} · {KLASSEN[k - 1]}" if k else ""
        zeilen.append(z_)
    gruende = {o["tk"]: o["grund"] for o in erg.get("ohne_daten") or []}
    for tk in sorted(drin - set(erg["titel"])):
        zeilen.append({"Titel": _link(tk, tk + _marke(tk, kx["wl"])),
                       "Einstieg": gruende.get(tk, "noch nicht gerechnet – kommt mit dem nächsten Nachtlauf")})
    return pd.DataFrame(zeilen, columns=WATCH_SPALTEN).fillna({c: "" for c in WATCH_SPALTEN if c != "Rang"})


def abgleich_zeile():
    """Stand des Abgleichs mit TradingView: täglich 5:37 Uhr (geplante Aufgabe), zuletzt übernommene Änderungen."""
    zuletzt = open(ABGLEICH_STAND, encoding="utf-8").read().strip() if os.path.exists(ABGLEICH_STAND) else ""
    return seite(f'<p style="color:{TEXT_2};font-size:14px;margin:8px 0 4px">⇄ Abgleich mit TradingView in beide '
                 f'Richtungen, täglich um 5:37 Uhr (Listen „Watchlist“ und „Trade“). Hinzufügen gewinnt, wenn eine Seite '
                 f'hinzufügt und die andere entfernt.' + (f' Zuletzt Änderungen aus TradingView übernommen: {t(zuletzt)}.'
                                                          if zuletzt else '') + '</p>', oben=0, unten=0)   # Layout
