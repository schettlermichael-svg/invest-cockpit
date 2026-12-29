"""Bausteine der Seite Kandidaten (Powerplay, Einstiege, Kreuzungen, Rangliste, Watchlist) und des Abschnitts Strömung der Seite Lage (bis 03.12.2026 eine Seite „Rückenwind“; Modul rueckenwind_seite, Rechnung in kern/rueckenwind.py) (Konzept: KONZEPT_RUECKENWIND.md, 09.11.2026) – nur dieses Setup, getrennt von den Systemen.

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




def kopf(erg):
    """Kacheln der Ansicht Rangliste: Zähler je Klasse der Rangordnung und dreifacher Rückenwind, darunter die Branchen
    nach Feld (Titel und Stand stehen seit 21.12.2026 einmal im Kopf der Seite Kandidaten)."""
    from collections import Counter
    n = Counter(klasse(x) for x in erg["titel"].values())
    drei = len(dreifach_liste(erg))
    felder = Counter(g["feld"] for g in erg["gruppen"] if g["art"] == "Branche")
    return seite(
        '<div style="display:flex;flex-wrap:wrap;gap:12px">'
        + "".join(f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;'
                  f'min-width:150px"><div style="color:{TEXT_2};font-size:13px">{k}</div>'
                  f'<div style="color:{f};font-size:26px;font-weight:600">{v}</div></div>'
                  for k, v, f in (("Dreifacher Rückenwind", drei, GRUEN),
                                  *((f"{i} · {name}", n.get(i, 0), KLASSEN_FARBE[i - 1])
                                    for i, name in enumerate(KLASSEN, 1))))
        + f'</div><p style="color:{TEXT_3};font-size:13px;margin:10px 0 0">{len(erg["titel"])} Titel gerechnet'
        + (f' · {len(erg.get("ohne_daten") or [])} ohne Daten' if erg.get("ohne_daten") else "")
        + ' · Branchen: ' + " · ".join(f"{FELD_TEXT[k].split(' · ')[0]} {felder.get(k, 0)}" for k in FELD_TEXT) + '</p>',
        oben=KOPF_ABSTAND, unten=KOPF_ABSTAND)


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
    alle Einstiege des Tages (E1 E5), 🚩 Rückgewinn, 🪶 flacher Rücksetzer; Short „🐻“. Den Wortlaut mit Name, Überdehnung und Zahlen hat setups()."""
    import einstieg
    import zirkel
    rw = (laden() or {}).get("titel") or {}
    steigt = einstieg.frei()
    aus = {}
    for tk, f in zirkel.feld().items():
        t_ = f.get("trade")
        if not t_ or uebernahme_text(rw.get(tk)):     # 🤝 bestätigt: kein Einstieg (20.12.2026)
            continue
        if t_.get("art") == "anfuehrer":              # Short: gestürzter Spitzenreiter (alte Läufe mit alten Setups: nichts)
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
                      f'<span>{kurs_text(kursbild(tk, x))}</span><span style="font-size:15px">{tendenz_pfeil(kursbild(tk, x))}</span>'
                      f'<span>{mini_kurve(kursbild(tk, x).get("verlauf"))}</span>'
                      f'<span class="k{k or ""}">{f"{k} · {KLASSEN[k - 1]}" if k else "–"}</span><span>{x["rang"]}</span>'
                      f'<span>{"+" if x["tempo"] >= 0 else ""}{x["tempo"]}</span>'
                      f'<span{"" if s_ else " class=o"}>{t(s_.replace(" · ▲▲▲", "")) if s_ else "kein Einstieg"}</span>'
                      f'<a href="?seite=Titelseite&t={tk}" target="_blank">Titelseite →</a></div>')
    return ('<div class="mg"><div class="k"><span>Titel</span><span>Kurs</span><span>5 T</span><span>20 Tage</span><span>Klasse</span><span>RS-Rang</span><span>Tempo</span>'
            '<span>Einstieg</span><span></span></div>' + "".join(zeilen)
            + '<p>nach RS-Rang · Tempo = RS-Rang heute gegen vor 4 Wochen'   # 06.12.2026: Schlüssel nur für Zeichen, die da sind
            + "".join(f' · {z_} {w_}' for z_, w_ in (("◆", "Watchlist bzw. 🎯 Trade"), ("▲▲▲", "dreifacher Rückenwind"),
                                                      ("⚡", "RS-Linie in 4 Wochen unter den besten 10 %")) if z_ in da)
            + '</p></div>')


KLASSEN_FARBE = (GRUEN, GRUEN, TEXT_2, GELB, TEXT_2)   # Marktführer, Herausforderer grün (Spitzengruppe Kraft) · Frühstarter gelb (Warnung, einstieg33) · Einzelgänger, Nachzügler ohne Unterschied (05.12.2026)
MITGLIEDER_STIL = (
    f"<style>.mg{{margin:4px 0 12px 12px;padding:8px 12px;border-left:2px solid {RAND};font-size:13px}}"
    f".mg>div{{display:grid;grid-template-columns:110px 120px 30px 76px 140px 70px 70px 1fr 90px;gap:8px;align-items:center;"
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


def mitglieder_von(erg, art, name):
    """Die Titel einer Gruppe als Liste (wie in der Wetterkarte) – für den Klick auf die Zahl der Titel in der Tabelle
    „nach Geldfluss“ (Micky 29.12.2026)."""
    g = next((g for g in erg["gruppen"] if g["art"] == art and g["name"] == name), None)
    if not g:
        return ""
    setup, drei = setups(), {tk for tk, _ in dreifach_liste(erg)}
    return MITGLIEDER_STIL + _mitglieder(erg, art, g, setup, drei)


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


def einstiege_text():
    """Was die Ansicht Einstiege zeigt und wie es gemessen ist (seit 21.12.2026 in der Klappe der Seite Kandidaten)."""
    return (f"Alle Einstiege E1–E9 am letzten Schluss über alle Titel, nach Stufe 🟢 🟡 ⚪, darin ▲▲▲, 🚩 und 🪶 zuerst, dann "
            f"Enge 0,5–0,8, dann der Rest, je nach Klasse – dieselbe Folge wie die Morgenmeldung. Ebene Tag. Gemessen mit dem "
            f"Kronleuchter-Exit (Ausstieg der App, Stopp {_s('stopp')} ATR): E1–E7 der Spitzengruppe (Kraft, Rang ≥ {_s('rang')}) bei "
            f"steigendem Grundtrend {einstieg.markt_zahl('surfen')}, in der Korrektur ohne Haie 🌊 {einstieg.markt_zahl('see')}, "
            f"bei 🦈 Haien {einstieg.markt_zahl('haie')} ({einstieg.MARKT_KARTE['quelle']}). ▲▲▲ {_m('dreifach')}; 🚩 Rückgewinn "
            f"{_m('rueck')}; 🪶 flacher Rücksetzer {_m('flach')} (einstieg66). 🤝 Übernahme? wird gezeigt, nicht gesperrt "
            f"(2024–26 {_m('uebernahme')}); 🤝 bestätigt (SEC-Beleg) fällt aus den Listen – nicht handelbar. Zusatz ⚠️ "
            f"überdehnt: E5 danach schwächer; ↘ an der 50er: Kauf wieder normal. {STOPP_ERKLAERUNG}. "
            f"↘ An der 50er: {AN50_ERKLAERUNG}.")


AN50_ERKLAERUNG = (f"überdehnt gewesen, heute höchstens {_s('an50')} ATR über der 50er oder sie berührt – Kauf dort wieder normal "
                   f"(altes Maß, einstieg18: {_m('an50')})")


def einstiege_liste(erg):
    """Ansicht Einstiege der Seite Kandidaten (Micky 03.12.2026: „wo greife ich heute an?“; seit 21.12.2026 dieselbe
    Tabelle wie alle Ansichten, Spalte Grund = der Plan): ALLE Einstiege E1–E9 am letzten Schluss, nach Stufe 🟢 🟡 ⚪,
    darin ▲▲▲ zuerst, dann Enge 0,5–0,8, dann der Rest, je nach Klasse (einstieg24.py, dieselbe Folge wie die
    Morgenmeldung); dann Short (gestürzte Spitzenreiter) und ↘ an der 50er. Nichts gefiltert außer 🤝 bestätigt (nicht
    handelbar). Ebene Tag. → [(Name, Erklärung, offen, DataFrame)]."""
    import zirkel
    import zonen
    kx = _kontext(erg)
    feld, rw, steigt = kx["feld"], erg.get("titel") or {}, einstieg.frei()

    def folge(tk):
        t_ = feld[tk]["trade"]
        s_ = zirkel.stufe(tk, t_, rw, steigt)
        return (einstieg.STUFE_FOLGE[s_[0]] if s_ else len(einstieg.STUFE_FOLGE), einstieg.folge_gruppe(t_, rw.get(tk)),
                klasse(rw.get(tk) or {}) or len(KLASSEN) + 1)

    def zeile(tk):
        t_ = feld[tk]["trade"]
        plan = zonen.plan_kurz(t_, zahl)
        if tk not in rw:                                     # ohne Rückenwind-Rechnung: nur Einstieg und Plan
            return {"Titel": _link(tk, tk + _marke(tk, kx["wl"])), "Einstieg": kx["ein"].get(tk, ""), "Grund": plan}
        return {**_zeile(tk, rw[tk], kx), "Grund": plan}
    handelbar = [tk for tk, f in feld.items() if tk not in kx["uebern"]]
    lang = sorted((tk for tk in handelbar if (feld[tk].get("trade") or {}).get("art") in einstieg.EINSTIEGE), key=folge)
    kurz = sorted((tk for tk in handelbar if (feld[tk].get("trade") or {}).get("art") == "anfuehrer"),
                  key=lambda tk: (-(klasse(rw.get(tk) or {}) or 0), (rw.get(tk) or {}).get("rang") or 0))
    gruppen_ = {k_: [] for k_ in einstieg.STUFE}
    for tk in lang:
        s_ = zirkel.stufe(tk, feld[tk]["trade"], rw, steigt)
        gruppen_[s_[0] if s_ else "ohne"].append(tk)
    wort = {"voll": f"Spitzengruppe Kraft, keine Haie, Rang ≥ {_s('rang')} · ▲▲▲, 🚩 und 🪶 zuerst, dann Enge 0,5–0,8, dann der Rest",
            "schwach": f"Spitzengruppe Kraft, keine Haie, Rang unter {_s('rang')}",
            "ohne": "ohne gemessenen Vorteil – Grund am Einstieg"}
    alle_ohne = not any(tks for k_, tks in gruppen_.items() if k_ != "ohne")   # z. B. bei 🦈: dann ⚪ offen, sonst sieht man nichts
    aus = [(f"{einstieg.STUFE[k_]} {STUFE_NAME[k_]}", wort[k_], k_ != "ohne" or alle_ohne, _tabelle_df([zeile(tk) for tk in tks]))
           for k_, tks in gruppen_.items()]
    aus.append(("🐻 Short · gestürzter Spitzenreiter", f"kurz und gezielt: höchstens {zonen.SHORT_FRIST} Tage", True,
                _tabelle_df([zeile(tk) for tk in kurz])))
    an50 = sorted(((tk, x) for tk, x in rw.items() if (x.get("ueberdehnung") or {}).get("an50") and tk not in kx["uebern"]),
                  key=lambda p: (klasse(p[1]) or len(KLASSEN) + 1, -p[1]["ueberdehnung"]["abstand"]))
    zeilen = []
    for tk, x in an50:
        u = x["ueberdehnung"]
        datum = "50er heute berührt" if u.get("heute") else f'überdehnt seit {pd.Timestamp(u["seit"]):%d.%m.}'
        zeilen.append({**_zeile(tk, x, kx), "Grund": f'{datum} · {einstieg.abstand_text(u["abstand"])} über der 350er · '
                                                      f'überdehnt ab {zahl(u["linie"])} · 50er {zahl(u["m50"])}'})
    aus.append(("↘ An der 50er – heute", AN50_ERKLAERUNG, True, _tabelle_df(zeilen)))
    return aus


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
        f'<tr><td>{einstieg.EINSTIEGE[z_["art"]][0] + " " + einstieg.EINSTIEGE[z_["art"]][1] if z_["art"] in einstieg.EINSTIEGE else "🐻 Gestürzter Spitzenreiter"}</td>'
        f'<td>{einstieg.STUFE.get(z_["stufe"], "–")}</td><td>{z_["n"]}</td>'
        + "".join(f'<td>{_r(z_["r"][n])}</td>' for n in einstieg.PROTOKOLL_TAGE)
        + f'<td>{"–" if z_["treffer"][lang_] is None else zahl(z_["treffer"][lang_], 0) + " %"}</td>'
        f'<td>{"+" + zahl(einstieg.EINSTIEGE[z_["art"]][2], 2) + " R" if z_["art"] in einstieg.EINSTIEGE and z_["stufe"] == "voll" else "–"}</td></tr>'
        for z_ in zeilen_)
    return seite(f'<table style="width:100%;border-collapse:collapse;font-size:13px;color:{TEXT_2}">{kopf_}{zeilen}</table>'
                 f'<p style="color:{TEXT_3};font-size:12px">Kauf am Schluss des Signaltags, Ausstieg am Stopp oder am Schluss '
                 f'nach 20 bzw. 70 Handelstagen, Gewinne bei 10 R gekappt – wie in der Messung. „gemessen“ = Spitzengruppe, '
                 f'Spitzengruppe Kraft, Grundtrend steigt (10 Jahre).</p>', oben=0, unten=0)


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
    """💪 Kraft: 🟢 Spitzengruppe Kraft (Marktführer oder Herausforderer), sonst ⚪ – eine Regel für Liste und Titelseite. Seit 05.12.2026
    (einstieg33, heutiges Maß): Einzelgänger und Nachzügler ohne Unterschied, Frühstarter schlechter (steht als Warnung);
    vorher 🟡 Einzelgänger und Frühstarter, 🔴 Abwärts."""
    import rueckenwind
    return "grün" if klasse(x) in rueckenwind.ANGRIFF_KLASSEN else "grau"


def titel_karten(tk):
    """Rückenwind eines Titels für den Kopf der Titelseite (Micky 23.11.2026: Karten, je eine Frage mit eigener Ampel
    und einer Angabe pro Zeile. ▲▲▲ seit 01.12.2026: Kraft und Geldfluss grün und „führt“ – das steht in der
    Kraft-Karte): 💪 Kraft (Kurs), 💰 Geldfluss (Geld). Die Karte 📊 Fundament ist seit 03.12.2026 entfernt (Ampel
    gemessen ohne Wirkung, Micky: „Karte ganz entfernen“); der Zahlentermin steht in der Liste (📅 Zahlen) und im Chart.
    → [(Titel, Ampel, [Zeilen])]; leer ohne Stand."""
    erg = laden() or {}
    x = (erg.get("titel") or {}).get(tk)
    if not x:
        return []
    k, r, ab = klasse(x), _richtung(x), x.get("abstand_hoch")
    import rueckenwind
    front = [(f"{k} · {KLASSEN[k - 1]}" if k else "ohne Klasse")
             + {"Marktführer": f" (Karte: {_m('garde')}, 3 von 4)", "Frühstarter": f" – Warnung: {_m('vorhut')}"}.get(
                 KLASSEN[k - 1] if k else "", "")
             + (" · ⭐ RS-Hoch vor Kurs" if x.get("rs_hoch_vor_kurs") else ""),
             f'{PFEIL.get(r, "")} RS-Linie {r or "–"} {_rs_linie(x)}'.strip()
             + (f" · ⚡ RS-Tempo: unter den besten 10 % des Reviers (Hinweis, kein Signal: {_m('rs_tempo')}, 3 von 4)"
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
                 *(["🐺 Einzelgänger – stark, aber die Branche liegt hinten"] if x.get("einzelkaempfer") else [])]
    return [("💪 Kraft · Wie stark ist der Kurs?", kraft_ampel(x), front),
            ("💰 Geldfluss · Fließt Geld hinein?", x["geld_ampel"], nachschub)]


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
    """Warnungen als Zeichen (Micky 05.12.2026, gemessen hinten; Bedeutung und Messung in ERKLAERUNG): 🔝 📉 🕳️ Frühstarter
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
                                       ("Frühstarter", "", vorhut and klasse(x) == rueckenwind.KLASSEN.index("Frühstarter") + 1),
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
ANGRIFF_OFFEN = tuple(f"{i} · {KLASSEN[i - 1]}" for i in (1, 2))   # Marktführer und Herausforderer aufgeklappt
BREITE = {"Titel": 130, "Kurs": 115, "Tendenz": 70, "20 Tage": 95, "Klasse": 120, "Grund": 230, "Rang": 55, "Einstieg": 90, "🌡️ Überdehnung": 110, "RS": 90,
          "🚀 Momentum": 95, "💰 Geldfluss": 100, "Lage": 260, "⚠️ Warnung": 140, "📅 Zahlen": 105}   # Layout: px
SPALTEN = tuple(BREITE)   # Seite Kandidaten (Micky 21.12.2026, Runde 2): in allen Ansichten dieselben Spalten, gleiche Folge
SPALTEN_OHNE_GRUND = tuple(c for c in SPALTEN if c != "Grund")   # Rangliste und Watchlist: Klasse und ◆/🎯 reichen
# Micky 05.12.2026: Seite Kandidaten · Rangliste nur noch Kacheln und Rangordnung; jede Spalte ein fester Satz Zeichen, leer =
# nichts (kein „–“), Zahlen nur im Rang (und das Datum bei 📅); 💪 Kraft raus (folgt aus der Klasse), ▲▲▲-Tabelle und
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
    ("Kurs", [("40,38 · +0,9 %", "Schlusskurs des letzten Handelstags in der Währung des Titels und die Veränderung zum Vortag", "")]),
    ("Tendenz", [("⬆ ↗ → ↘ ⬇", "Bewegung der letzten 5 Handelstage, gemessen an der üblichen Schwankung des Titels (ATR): "
                  "⬆ ab +1,5 ATR · ↗ ab +0,5 · → innerhalb ±0,5 · ↘ · ⬇ ab −1,5 – reine Anzeige, ändert kein Signal",
                  "ungemessen")]),
    ("20 Tage", [("Mini-Kurve", "die Schlusskurse der letzten 20 Handelstage", "")]),
    ("Klasse", [("1 · Marktführer … 5 · Nachzügler", "Klasse der Rangordnung aus Stärke (RS) und Geldfluss (💰): 1 Marktführer · "
                 "2 Herausforderer (beide die Spitzengruppe) · 3 Einzelgänger · 4 Frühstarter · 5 Nachzügler", "")]),
    ("Grund", [("✚4h · ▲▲▲ · 🚩 · 🪶", "Powerplay: die Verstärker, die da sind – „fehlt“ nennt die, die noch kommen müssen", ""),
               ("Einstieg … · Stopp … · 🟢 %", f"Einstiege: der Plan – Kauf am Schluss, Stopp {_s('stopp')} ATR darunter, "
                                              "Abstand zum Stopp in Prozent", ""),
               ("vor n T · in ≈ n T", "Kreuzungen: wann die Linien gekreuzt haben oder wann sie bei gleichem Tempo "
                                      "kreuzen (T Handelstage, W Wochen)", "")]),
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
    ("💰 Geldfluss", [("🟢", "Geld fließt hinein: mindestens zwei von Sektor, Branche, Thema vorne (führend oder "
                             "erstarkend), keiner schwächelnd", "+0,50 gegen +0,39 R, 3 von 4"),
                     ("🟡", "eine Stimme vorne", ""), ("🔴", "keine vorne", "")]),
    ("Lage", [("📈", "Livermores Notizbuch steht heute in der Spalte Aufwärtstrend", f"{_m('lage_auf')}, 4 von 4"),
              ("✚ 50/200 · n T", f"die 50er kreuzte vor n Handelstagen die 200er nach oben (steht {_s('kreuz_tage')} Tage, „heute“ am Tag "
                                 "selbst)", f"am Tag {_m('k50200_tag')}; Spitzengruppe am Tag +1,25, Tage 1–20 +1,07 bis {_m('k50200_tage')}"),
              ("↗ 50/200", "die Kreuzung 50/200 naht: die 50er läuft auf die 200er zu, bei gleichem Tempo der letzten 5 Tage "
                           "kreuzt sie in höchstens 10 Tagen", f"{_m('k50200_nah')}, Spitzengruppe {_m('k50200_nah_truppe')}, 3 von 4"),
              ("✚ 100/350 · n T", f"die 100er kreuzte vor n Handelstagen die 350er nach oben (steht {_s('kreuz_tage')} Tage)",
               f"am Tag {_m('k100350_tag')}, Spitzengruppe +1,14 (4 von 4); Tage 1–20 Spitzengruppe +0,75 bis +1,05"),
              ("↗ 100/350", "die Kreuzung 100/350 naht (in höchstens 10 Tagen bei gleichem Tempo)",
               f"{_m('k100350_nah')}, Spitzengruppe {_m('k100350_nah_truppe')}, 4 von 4"),
              ("⤵", "mehr als 25 % unter dem 52-Wochen-Schlusshoch – Luft nach oben, kein Zeichen der Schwäche",
               f"{_m('tief25')}, 4 von 4"),
              ("✚ 10/40 W · n T", "Woche: die 10er kreuzte die 40er nach oben, vor n Handelstagen (Ende der "
                                   f"Kreuzungswoche; steht {_s('kreuz_tage')} Tage)", "+0,59 gegen +0,42 R; Spitzengruppe +1,05 bis +1,19 bis Tag 20"),
              ("✚ 50/200 4h · n T", f"4 Stunden: die 50er kreuzte die 200er nach oben, vor n Handelstagen (steht {_s('kreuz_tage')} Tage)",
               f"nur 2 Jahre (einstieg50): Spitzengruppe {_m('k4h')}, alle Titel {_m('k4h_alle')}, je 3 von 4"),
              ("↗ 10/40 W", "Woche: die 10er läuft auf die 40er zu, Kreuzung in höchstens 4 Wochen bei gleichem Tempo",
               f"{_m('k1040_nah')}, Spitzengruppe {_m('k1040_nah_truppe')}, 3 von 4"),
              ("◆ Enge W", f"Woche: die letzte Woche ruhig – Schwankung 5 Wochen unter {_s('enge')} % der 50 Wochen",
               f"alle Titel {_m('enge_w')}, 3 von 4")]),
    ("⚠️ Warnung", [("🔝", "am Hoch: höchstens 3 % unter dem 52-Wochen-Schlusshoch – nicht hinterherlaufen",
                     f"{_m('am_hoch')}"),
                    ("📉", "Schwäche in der Stärke", f"{_m('schwaeche')}, 4 von 4 hinten"),
                    ("🕳️", "RS-Linie am 52-Wochen-Tief", "+0,31 gegen +0,47 R, 4 von 4 hinten"),
                    ("Frühstarter", "Klasse Frühstarter: RS-Linie steigt, aber das Geld der Branche fehlt – in der Liste ist das der "
                               "Abschnitt 4 · Frühstarter, im Chart steht es als Warnung",
                     f"{_m('vorhut')}, 4 von 4 hinten"),
                    ("⛈️", "Sturm im Zirkel", "Einstiege der Spitzengruppe +0,58 gegen +0,75 R, 4 von 4 hinten")]),
    ("📅 Zahlen", [("📅 TT.MM.", "Zahlentermin in den nächsten 14 Tagen", ""),
                  ("⚠️", "in höchstens 7 Tagen: Lückenrisiko – am Reaktionstag Lücke durch den Stopp in etwa 1 von 40 "
                        "Fällen (Spitzengruppe); Knock-out: Abstand ≥ 5 ATR oder Aktie", "im Schnitt kein Schaden (einstieg29)")]))
SPALTEN_HILFE = {sp: " · ".join(f"{z} {b}" + (f" ({m})" if m else "") for z, b, m in zeilen) for sp, zeilen in ERKLAERUNG}

ZEICHEN_FILTER = (   # Seite Kandidaten (Micky 28.12.2026): Filter nach Zeichen – (Zeile, Spalte, [(Knopf, Muster)]),
    # Folge wie die Zeichenerklärung; Muster als regulärer Ausdruck auf die Spalte (nur dort, damit 🟢 im Geldfluss nicht
    # die Stufe 🟢 im Einstieg trifft). Mehrere Knöpfe verbinden sich mit „und“.
    ("Einstieg", "Einstieg", (("E1", r"\bE1\b"), ("E2", r"\bE2\b"), ("E3", r"\bE3\b"), ("E4", r"\bE4\b"), ("E5", r"\bE5\b"),
                              ("E6", r"\bE6\b"), ("E7", r"\bE7\b"), ("E8", r"\bE8\b"), ("E9", r"\bE9\b"), ("🚩", "🚩"), ("🪶", "🪶"), ("🐻", "🐻"))),
    ("Titel", "Titel", (("▲▲▲", "▲▲▲"), ("◆", "◆"), ("🎯", "🎯"), ("jung", "jung"))),
    ("RS", "RS", (("⭐", "⭐"), ("🥷", "🥷"), ("⏫", "⏫"), ("⬆️", "⬆️"), ("↗️", "↗️"), ("↘️", "↘️"), ("⬇️", "⬇️"))),
    ("Momentum", "🚀 Momentum", (("🚀", "🚀"),)),
    ("Geldfluss", "💰 Geldfluss", (("🟢", "🟢"), ("🟡", "🟡"), ("🔴", "🔴"))),
    ("Überdehnung", "🌡️ Überdehnung", (("⏳", "⏳"), ("↗ nähert sich", "↗(?!️)"), ("✓", "✓"), ("↘ an der 50er", "↘(?!️)"))),
    ("Lage", "Lage", (("📈", "📈"), ("✚ 50/200", "✚ 50/200(?! 4h)"), ("↗ 50/200", "↗ 50/200"), ("✚ 100/350", "✚ 100/350"),
                      ("↗ 100/350", "↗ 100/350"), ("✚ 10/40 W", "✚ 10/40 W"), ("↗ 10/40 W", "↗ 10/40 W"),
                      ("✚ 4h", "✚ 50/200 4h"), ("◆ Enge W", "◆ Enge W"), ("⤵", "⤵"))))
ZEICHEN_OHNE = (   # „Ohne“: die Warnzeichen ausblenden (Micky 28.12.2026) – (Knopf, Spalte, Muster)
    ("⚠️ überdehnt", "🌡️ Überdehnung", "⚠️"), ("🤝", "🌡️ Überdehnung", "🤝"), ("📅", "📅 Zahlen", "📅"),
    ("🔝", "⚠️ Warnung", "🔝"), ("📉", "⚠️ Warnung", "📉"), ("🕳️", "⚠️ Warnung", "🕳️"), ("⛈️", "⚠️ Warnung", "⛈️"))


def zeichen_treffer(df, spalte, muster):
    """Welche Zeilen das Zeichen in dieser Spalte tragen (bool je Zeile); ohne die Spalte keine."""
    if spalte not in df.columns or not len(df):
        return pd.Series(False, index=df.index)
    return df[spalte].fillna("").astype(str).str.contains(muster, regex=True)


def zeichen_zaehlen(dfs):
    """Je Knopf die Zahl der Titel in den Tabellen einer Ansicht (jeder Titel einmal, auch wenn er in mehreren Abschnitten
    steht) → {Knopf-Schlüssel: Zahl}; Schlüssel (Spalte, Knopf)."""
    zahl_ = {}
    knoepfe = [(sp, k, m) for _, sp, kn in ZEICHEN_FILTER for k, m in kn] + [(sp, k, m) for k, sp, m in ZEICHEN_OHNE]
    for sp, k, m in knoepfe:
        titel_ = set()
        for df in dfs:
            if len(df) and "Titel" in df.columns:
                titel_ |= set(df.loc[zeichen_treffer(df, sp, m), "Titel"])
        zahl_[(sp, k)] = len(titel_)
    return zahl_


def zeichen_filtern(df, muss, ohne):
    """Nur die Zeilen, die alle Zeichen aus muss tragen und keines aus ohne; muss/ohne: [(Spalte, Muster)]."""
    if not len(df) or not (muss or ohne):
        return df
    ja = pd.Series(True, index=df.index)
    for sp, m in muss:
        ja &= zeichen_treffer(df, sp, m)
    for sp, m in ohne:
        ja &= ~zeichen_treffer(df, sp, m)
    return df[ja].reset_index(drop=True)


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


def _klasse_text(x):
    k = klasse(x)
    return f"{k} · {KLASSEN[k - 1]}" if k else ""


def _tabelle_df(zeilen, spalten=SPALTEN):
    df = pd.DataFrame(zeilen, columns=spalten).fillna({c: "" for c in spalten if c not in ("Rang", "20 Tage")})
    if "20 Tage" in df.columns:                    # Mini-Kurve: ohne Kurse leer statt Text
        df["20 Tage"] = [v if isinstance(v, list) else None for v in df["20 Tage"]]
    return df


TENDENZ_PFEILE = (("⬆", "stark steigend"), ("↗", "steigend"), ("→", "seitwärts"), ("↘", "fallend"), ("⬇", "stark fallend"))


KURVE_B, KURVE_H = 72, 18     # Layout: Mini-Kurve in HTML-Listen (Wetterkarte, Titelseite)


def mini_kurve(verlauf):
    """Mini-Kurve der letzten 20 Schlüsse als kleines Bild (Micky 29.12.2026): grün, wenn der letzte Schluss über dem
    ersten liegt, sonst rot; der Punkt markiert den letzten Schluss."""
    if not verlauf or len(verlauf) < 2:
        return ""
    lo, hi = min(verlauf), max(verlauf)
    sp = (hi - lo) or 1
    pkt = [(i * (KURVE_B - 4) / (len(verlauf) - 1) + 2, KURVE_H - 2 - (v - lo) / sp * (KURVE_H - 4)) for i, v in enumerate(verlauf)]   # Layout
    f = GRUEN if verlauf[-1] >= verlauf[0] else ROT
    return (f'<svg width="{KURVE_B}" height="{KURVE_H}" viewBox="0 0 {KURVE_B} {KURVE_H}" style="vertical-align:middle">'
            f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pkt)}" fill="none" stroke="{f}" stroke-width="1.5"/>'
            f'<circle cx="{pkt[-1][0]:.1f}" cy="{pkt[-1][1]:.1f}" r="2" fill="{f}"/></svg>')


def tendenz_pfeil(x):
    """Pfeil der Wochenbewegung (5 Handelstage) in ATR (Micky 29.12.2026): ⬆ ab +1,5 · ↗ ab +0,5 · → ±0,5 · ↘ · ⬇ ab −1,5.
    Reine Anzeige, ungemessen – ändert kein Signal. Ebene Tag."""
    import rueckenwind
    a = (x or {}).get("tendenz_atr")
    if a is None:
        return ""
    grenzen = (rueckenwind.TENDENZ_STARK, rueckenwind.TENDENZ_GRENZE, -rueckenwind.TENDENZ_GRENZE, -rueckenwind.TENDENZ_STARK)
    stufe = next((i for i, g in enumerate(grenzen) if a >= g and (g > 0 or a > g)), len(grenzen))
    return TENDENZ_PFEILE[stufe][0]


_KURSBILD = {}


def kursbild(tk, x):
    """Kurs, Tag %, Tendenz und Verlauf eines Titels: aus dem Rückenwind-Stand (ab dem Nachtlauf vom 30.12.2026), sonst
    einmal aus den gespeicherten Tageskursen gerechnet und im Speicher gehalten."""
    if (x or {}).get("schluss") is not None:
        return x
    if tk not in _KURSBILD:
        import daten
        import rueckenwind
        df = daten.kurse_gespeichert(tk)
        _KURSBILD[tk] = rueckenwind.kursbild(df, df["Close"]) if df is not None and len(df) else {}
    return _KURSBILD[tk]


def kurs_text(x):
    """„40,38 · +0,9 %“ – Schluss des letzten Handelstags und Veränderung zum Vortag (Micky 29.12.2026)."""
    x = x or {}
    if x.get("schluss") is None:
        return ""
    tp = x.get("tag_pct") or 0
    return f'{zahl(x["schluss"])} · {"+" if tp >= 0 else "−"}{zahl(abs(tp), 1)} %'



def _zeile(tk, x, kx):
    """Eine Zeile der Rangordnung: jede Spalte ein fester Satz Zeichen (ERKLAERUNG), leer = nichts."""
    termin, warn = _termin(x, kx["stand"])
    drei = " ▲▲▲" if tk in kx["drei"] else ""
    k_ = _kreis(tk, kx["kreis"])
    return {"Titel": _link(tk, tk + _marke(tk, kx["wl"]) + drei + (f' · jung {x["jung"]} M' if x.get("jung") else "")),
            "Kurs": kurs_text(kursbild(tk, x)), "Tendenz": tendenz_pfeil(kursbild(tk, x)), "20 Tage": kursbild(tk, x).get("verlauf"),
            "Klasse": _klasse_text(x), "Rang": x.get("rang"), "Einstieg": kx["ein"].get(tk, ""), "🌡️ Überdehnung": _ueber_zeichen(x),
            "RS": _rs(x, k_), "🚀 Momentum": _momentum_zeichen(x), "💰 Geldfluss": PUNKT[x["geld_ampel"]],
            "Lage": _lage_zeichen(x, kx["feld"].get(tk) or {}), "⚠️ Warnung": _warnung(x, k_, vorhut=False),
            "📅 Zahlen": (f'📅 {termin.split(" ")[0]}' + (" ⚠️" if "Lückenrisiko" in termin else "") if warn else "")}


def liste(erg, nur=None):
    """Alle Titel nach Rangordnung (Micky 23.11.2026, neu geordnet 05.12.2026): je Klasse ein Abschnitt, jede
    Spalte ein fester Satz Zeichen (ERKLAERUNG), leer = nichts. In der Klasse: Einstieg heute (nach Stufe), dann ▲▲▲,
    dann Rang. Nichts gefiltert; ohne Daten grau mit Grund. nur = "Watchlist", "Trade" oder "▲▲▲".
    → {Abschnitt: DataFrame} in der Reihenfolge Marktführer … Nachzügler, ohne Klasse, ohne Daten."""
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
    return {n: _tabelle_df(r, SPALTEN_OHNE_GRUND) for n, r in abschnitte.items() if r}


KREUZ_ABSCHNITTE = (   # Seite Kandidaten · Kreuzungen (Micky 05.12.2026): Feld in rueckenwind, Name, Ebene, Erklärung mit Messung
    ("kreuz_50_200", "✚ 50/200 – gekreuzt in den letzten 20 Tagen", "Tag", "die 50er kreuzte die 200er nach oben und "
     f"steht noch darüber; Kauf am Tag der Kreuzung Spitzengruppe +1,25 R, an den Tagen 1–20 danach +1,07 bis {_m('k50200_tage')} "
     "(einstieg46, je 3 von 4)"),
    ("kreuz_100_350", "✚ 100/350 – gekreuzt in den letzten 20 Tagen", "Tag", "die 100er kreuzte die 350er nach oben – "
     "am Tag selbst Spitzengruppe +1,14 R (4 von 4), Tage 1–20 +0,75 bis +1,05; danach übernimmt E1 (einstieg46)"),
    ("kreuz_10_40", "✚ 10/40 W – gekreuzt in den letzten 20 Tagen", "Woche", "die 10-Wochen-Linie kreuzte die 40-Wochen-"
     "Linie (Ende der Kreuzungswoche); Spitzengruppe +1,05 bis +1,19 R bis Tag 20 (einstieg46, 3 von 4)"),
    ("kreuz_50_200_4h", "✚ 50/200 4h – gekreuzt in den letzten 20 Tagen", "4 Stunden", "die 50er kreuzte die 200er auf "
     f"4-Stunden-Kerzen nach oben und steht noch darüber; Kauf an der Kreuzung Spitzengruppe {_m('k4h')}, alle "
     f"Titel {_m('k4h_alle')} (je 3 von 4) – nur 2 Jahre gemessen (einstieg50), kein Einstieg E1–E9"),
    ("e1_heute", "↩ E1 · Rücksetzer nach Kreuzung – heute", "Tag", f"der erste Rücksetzer ({_s('rueck')} ATR unter dem {_s('rueck_hoch')}-Tage-Hoch, "
     f"über der 50er) in den {_s('kreuz_fenster')} Tagen nach einer Kreuzung 50/200, 100/350 oder 10/40 W – E1 feuert heute (einstieg45: "
     "Spitzengruppe +1,07 gegen +0,49 R; 91–93 % aller Kreuzungen setzen so zurück, einstieg44)"),
    ("e1_fenster", "⏳ E1 · Fenster offen – wartet auf den Rücksetzer", "Tag", f"Kreuzung in den letzten {_s('kreuz_fenster')} Tagen, die kurze "
     "Linie steht noch oben, der erste Rücksetzer ist noch nicht gekommen – hier entsteht E1"),
    ("naht_50_200", "↗ 50/200 – die Kreuzung naht", "Tag", "die 50er läuft auf die 200er zu, Kreuzung bei gleichem Tempo "
     f"in höchstens 10 Tagen ({_m('k50200_nah')}, Spitzengruppe {_m('k50200_nah_truppe')}, 3 von 4)"),
    ("naht_100_350", "↗ 100/350 – die Kreuzung naht", "Tag", "die 100er läuft auf die 350er zu, Kreuzung in höchstens "
     f"10 Tagen ({_m('k100350_nah')}, Spitzengruppe {_m('k100350_nah_truppe')}, 4 von 4)"),
    ("naht_10_40", "↗ 10/40 W – die Kreuzung naht", "Woche", "die 10er läuft auf die 40er zu, Kreuzung in höchstens 4 Wochen "
     f"({_m('k1040_nah')}, Spitzengruppe {_m('k1040_nah_truppe')}, 3 von 4)"))
KREUZ_TEXT = ("Nur Kreuzungen nach oben und ihr Anflug – gemessen und tragend. Die Kreuzungen nach unten tragen weder als "
              "Warnung für Long (einstieg42) noch als Short (einstieg43: alle −0,13 bis −0,21 R nach 20 Tagen).")


def _e1_heute(feld):
    return {tk for tk, f in feld.items() if "e1" in ((f.get("trade") or {}).get("arten") or [])}


def _in_kreuzung(tk, x, feld_, e1_heute):
    """Steht der Titel im Abschnitt feld_ der Ansicht Kreuzungen?"""
    if feld_ == "e1_heute":
        return tk in e1_heute
    if feld_ == "e1_fenster":                                  # wartet noch: offen, E1 feuert heute nicht
        return x.get("e1_fenster") if tk not in e1_heute else None
    if feld_.startswith("kreuz"):                              # Alter 0 heißt heute – nicht „leer“
        return _alter(x.get(feld_)) is not None
    return x.get(feld_)


def kreuzungen_liste(erg):
    """Seite Kandidaten · Kreuzungen (Micky 05.12.2026: „eine eigene seite nur mit den kreuzungen … auch die titel, wo sich die
    linien zum kreuzen nähern“): je Kreuzung ein Abschnitt, alle Titel, die Spitzengruppe (Marktführer, Herausforderer) zuerst, dann wie
    auf der Seite Kandidaten · Rangliste. Nur Long – die Kreuzungen nach unten tragen weder als Warnung (einstieg42) noch als Short
    (einstieg43). → [(Name, Ebene, Erklärung, DataFrame)]."""
    kx = _kontext(erg)
    e1_heute = _e1_heute(kx["feld"])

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
        def folge(p):                                              # ✚: Spitzengruppe zuerst, darin die frischeste Kreuzung oben
            v = p[1].get(feld_)
            frisch = int(v) if feld_.startswith("kreuz") and isinstance(v, int) and not isinstance(v, bool) else 0
            o_ = kx["ordnung"](p)
            return (o_[0], frisch) + tuple(o_[1:])
        for tk, x in sorted(erg["titel"].items(), key=folge):
            if not _in_kreuzung(tk, x, feld_, e1_heute) or tk in kx["uebern"]:   # 🤝 bestätigt: nicht handelbar
                continue
            zeilen.append({**_zeile(tk, x, kx), "Grund": kreuzung(tk, x, feld_, ebene)})
        aus.append((name, ebene, erkl, _tabelle_df(zeilen)))
    return aus


POWER_TEXT = ("Powerplay (Micky 08.12.2026, seit 13.12.2026 mit vier Verstärkern): Titel der Spitzengruppe – Marktführer oder Herausforderer, "
              f"Rang ≥ {_s('rang')} –, bei denen mindestens {_s('pp_voll_wort')} der vier Verstärker zusammenkommen: ✚4h die 50er hat die 200er auf "
              f"4 Stunden nach oben gekreuzt (≤ {_s('kreuz_tage')} Handelstage) · ▲▲▲ dreifacher Rückenwind · 🚩 Rückgewinn · 🪶 flacher "
              f"Rücksetzer, weniger als {_s('flach')} % des Laufs abgegeben (Tag). Gemessen an E1–E7 der Spitzengruppe bei steigendem Grundtrend "
              f"(Kauf am Schluss, Stopp {_s('stopp')} ATR, Kronleuchter-Exit): Die Verstärker addieren sich – 2 Jahre (einstieg66): "
              f"{einstieg.powerplay_reihe()} (einstieg71); 🪶 allein über 10 Jahre {_m('flach')} "
              f"(4 von 4), ▲▲▲ und 🚩 zusammen {_m('dreifach_rueck')} (einstieg51). Nähert sich = {_s('pp_nah')} von 4. Gekauft wird mit "
              "einem Einstieg E1–E9 – Titel mit Einstieg heute stehen oben.")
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
        grund = " · ".join(p_["da"]) + (f' · fehlt {" ".join(p_["fehlt"])}' if p_["fehlt"] else "")
        abschnitte[voll if len(p_["da"]) >= einstieg.POWERPLAY_VOLL else nah].append({**_zeile(tk, x, kx), "Grund": grund})
    return [(name, _tabelle_df(z)) for name, z in abschnitte.items()]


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
    """Kacheln: Zahl je Abschnitt und wer davon heute einen Einstieg hat (Marktphase und Erklärung seit 21.12.2026 einmal
    für die ganze Seite Kandidaten: oben das Banner, unten die Klappe)."""
    kacheln = "".join(
        f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:12px 16px;min-width:200px">'
        f'<div style="color:{TEXT_2};font-size:13px">{t(name)}</div>'
        f'<div style="color:{GRUEN if len(df) else TEXT_3};font-size:26px;font-weight:600">{len(df)}</div>'
        f'<div style="color:{TEXT_3};font-size:12px">Einstieg heute: {einstieg_heute(df)}</div></div>'   # Layout
        for name, df in teile)
    return seite(f'<div style="display:flex;flex-wrap:wrap;gap:12px">{kacheln}</div>', oben=8, unten=4)   # Layout


ABGLEICH_STAND = os.path.join(HIER, "..", "daten", "nachtlauf", "von_tv_stand.txt")


def ticker_aus_link(link):
    """Ticker aus dem Verweis der Titel-Spalte („?seite=Titelseite&t=HWM&z=…“) oder None."""
    import re
    m = re.search(r"[?&]t=([^&]+)", str(link or ""))
    return m.group(1) if m else None


def watchlist_liste(erg, name):
    """Seite Kandidaten · Watchlist (Micky 05.12.2026): die Titel einer Liste mit denselben Zeichen wie die Seite Kandidaten · Rangliste und der
    Klasse, in derselben Reihenfolge; Titel ohne Rechnung (zu jung, ohne Kurse) grau mit Grund."""
    import watchlists
    kx = _kontext(erg)
    drin = set(watchlists.liste(name))
    zeilen = []
    for tk, x in sorted(((t_, x) for t_, x in erg["titel"].items() if t_ in drin), key=kx["ordnung"]):
        if tk in kx["uebern"]:                      # 🤝 bestätigt: bleibt in deiner Liste, grau mit Grund
            zeilen.append({"Titel": _link(tk, tk + _marke(tk, kx["wl"])), "Einstieg": kx["uebern"][tk]})
            continue
        zeilen.append(_zeile(tk, x, kx))
    gruende = {o["tk"]: o["grund"] for o in erg.get("ohne_daten") or []}
    for tk in sorted(drin - set(erg["titel"])):
        zeilen.append({"Titel": _link(tk, tk + _marke(tk, kx["wl"])),
                       "Einstieg": gruende.get(tk, "noch nicht gerechnet – kommt mit dem nächsten Nachtlauf")})
    return _tabelle_df(zeilen, SPALTEN_OHNE_GRUND)


def abgleich_zeile():
    """Stand des Abgleichs mit TradingView: täglich 5:37 Uhr (geplante Aufgabe), zuletzt übernommene Änderungen."""
    zuletzt = open(ABGLEICH_STAND, encoding="utf-8").read().strip() if os.path.exists(ABGLEICH_STAND) else ""
    return seite(f'<p style="color:{TEXT_2};font-size:14px;margin:8px 0 4px">⇄ Abgleich mit TradingView in beide '
                 f'Richtungen, täglich um 5:37 Uhr (Listen „Watchlist“ und „Trade“). Hinzufügen gewinnt, wenn eine Seite '
                 f'hinzufügt und die andere entfernt.' + (f' Zuletzt Änderungen aus TradingView übernommen: {t(zuletzt)}.'
                                                          if zuletzt else '') + '</p>', oben=0, unten=0)   # Layout


TRUPPEN_TEXT = (f"Rangordnung aus Stärke (vorne: ⭐, ⚡ RS-Tempo, 🚀 oder RS-Rang ≥ {_s('rang')}) und Geldfluss (💰 Geld der "
                "Branche), gemessen 30.11.2026: 1 Marktführer = vorne, 💰 grün · 2 Herausforderer = vorne mit 💰 gelb oder RS-Linie steigt mit "
                "💰 grün · 3 🐺 Einzelgänger = vorne, 💰 rot · 4 Frühstarter = RS-Linie steigt, 💰 gelb oder rot · 5 Nachzügler = Linie "
                "dreht nach unten oder fällt. In der Klasse: wer heute einen Einstieg hat (nach Stufe), dann ▲▲▲, dann Rang. Alle "
                "Titel, nichts gefiltert. Sektor, Branche, Thema und die Zahlen im Einzelnen stehen auf der Titelseite – Titel "
                "anklicken.")
ANSICHTEN = (   # Seite Kandidaten (Micky 21.12.2026): Ansicht → (Frage, Zeitebenen)
    ("Powerplay", "Wo kommt alles zusammen?", "Tag, 4 Stunden"),
    ("Einstiege", "Wo greife ich heute an?", "Tag"),
    ("Kreuzungen", "Wo kreuzen die Linien?", "Woche, Tag, 4 Stunden"),
    ("Rangliste", "Wer ist stark und hat Geld im Rücken?", "Woche, Tag"),
    ("Watchlist", "Was beobachte ich?", "Tag"))


def ansicht_zeile(name):
    """Die eine Zeile unter dem Umschalter: Frage der Ansicht und ihre Zeitebenen."""
    frage, ebenen = next((f, e) for n, f, e in ANSICHTEN if n == name)
    return seite(f'<p style="margin:0;font-size:18px;color:{TEXT}">{t(frage)} '
                 f'<span style="color:{TEXT_3};font-size:14px">· Ebene {t(ebenen)}</span></p>', oben=4, unten=0)   # Layout


def ansichten_html():
    """Wie die Ansichten zu lesen und gemessen sind – vorher je Ansicht als langer Text über der Tabelle, seit 21.12.2026
    einmal in der Klappe unter der Zeichenerklärung (Micky: „die langen Erklärtexte wandern mit in diese Klappe“)."""
    texte = {"Powerplay": POWER_TEXT, "Einstiege": einstiege_text(), "Kreuzungen": KREUZ_TEXT, "Rangliste": TRUPPEN_TEXT,
             "Watchlist": "Deine Listen „Watchlist“ ◆ und „Trade“ 🎯 mit denselben Zeichen wie alle Ansichten; Titel mit "
                          "Häkchen herausnehmen; Abgleich mit TradingView täglich um 5:37 Uhr."}
    return (f'<div style="font-weight:600;color:{TEXT};font-size:14px;margin:16px 0 4px">So lesen sich die Ansichten</div>'
            + "".join(f'<div style="display:grid;grid-template-columns:110px 1fr;gap:10px;padding:6px 0;border-top:1px solid '
                      f'{RAND};font-size:13px;color:{TEXT_2}"><span style="color:{TEXT}">{t(n)}<br><span style="color:'
                      f'{TEXT_3}">Ebene {t(e)}</span></span><span>{t(texte[n])}</span></div>' for n, _, e in ANSICHTEN))


def zaehler(erg):
    """Zahlen für den Umschalter der Seite Kandidaten (Micky 21.12.2026: schon vor dem Klick sehen, wo heute etwas los
    ist) → {Ansicht: „2 · 24“ …}; dieselben Regeln wie die Listen, ohne Tabellen zu bauen."""
    import rueckenwind
    import watchlists
    import zirkel
    feld, titel_ = zirkel.feld(), erg.get("titel") or {}
    uebern = {tk for tk, x in titel_.items() if uebernahme_text(x)}
    voll = nah = 0
    for tk, x in titel_.items():
        if tk in uebern:
            continue
        p_ = rueckenwind.powerplay({**x, "rueck": x.get("rueck") or ((feld.get(tk) or {}).get("trade") or {}).get("rueck")})
        if p_ and len(p_["da"]) >= einstieg.POWERPLAY_VOLL:
            voll += 1
        elif p_ and len(p_["da"]) >= einstieg.POWERPLAY_NAH:
            nah += 1
    arten = [(f.get("trade") or {}).get("art") for tk, f in feld.items() if tk not in uebern]
    lang, kurz = sum(a_ in einstieg.EINSTIEGE for a_ in arten), sum(a_ == "anfuehrer" for a_ in arten)
    e1 = _e1_heute(feld)
    kreuz = {tk for tk, x in titel_.items() if tk not in uebern
             and any(_in_kreuzung(tk, x, f_, e1) for f_, *_ in KREUZ_ABSCHNITTE)}
    wl = watchlists.laden()
    return {"Powerplay": f"{voll} · {nah}", "Einstiege": f"{lang} · 🐻 {kurz}", "Kreuzungen": str(len(kreuz)),
            "Rangliste": "", "Watchlist": " · ".join(f"{watchlists.ZEICHEN[n]} {len(wl[n])}" for n in watchlists.LISTEN)}
