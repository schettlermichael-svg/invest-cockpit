"""Titelseite des schlanken Cockpits (Micky 21./22.11.2026; seit 26.11.2026 der Lagebericht über vier Ebenen): Kopfzeile,
darunter der Bericht (Urteil mit dem Einstieg, Woche · Tag · 4 Stunden · Stunde, Beobachten, Story und
Strömung), darunter der Zonenchart mit Reitern je Ebene."""
import os
import time

import pandas as pd

from gestaltung import (BLAU, GELB, GRUEN, KARTE, PUNKT_KLEIN, RAND, ROT, TEXT, TEXT_2, TEXT_3, karte, punkt, seite,
                        t, zahl)
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)
from einstieg import VERSTAERKER_KARTE as _V, zahl as _zahl  # noqa: E402
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)

HIER = os.path.dirname(os.path.abspath(__file__))

def rechnen(tk, laufend=False, abruf=True):
    """Kurse, feinere Kerzen, drei Ebenen (tiefe.ebene) und die Fährte (zonen.fuehrte). abruf=False: nur die
    gespeicherten 30-Minuten-Kerzen, kein Netz (die Prüfung, Seite System)."""
    import avwap
    import daten
    import quellen
    import tiefe
    import tpo_daten
    import zonen
    def holen(t_):                                  # abruf=False: dieselben gespeicherten Kurse wie die Liste
        g_ = None if abruf else daten.kurse_gespeichert(t_)
        return g_ if g_ is not None and len(g_) else daten.kurse(t_, laufend=laufend if t_ == tk else False)
    df = holen(tk)
    df.attrs["ticker"] = tk
    try:
        tpo_daten.merken(tk)
        d30 = tpo_daten.kerzen(tk, df.iloc[:-1] if df.attrs.get("laufend") else df, abruf=abruf)
        if df.attrs.get("laufend"):
            heute = tpo_daten.heute(tk)
            if heute is not None:
                d30 = pd.concat([d30, heute]) if d30 is not None else heute
        if d30 is not None:
            d30 = d30[~d30.index.duplicated(keep="last")].sort_index()
    except Exception:  # noqa: BLE001 – ohne Netz bleibt der Speicher
        d30 = tiefe.dreissig(df)
    try:
        zt = avwap.zahlentag(df, quellen.laden(tk)["gewinne"])
    except Exception:  # noqa: BLE001 – ohne Zahlen kein Zahlentag
        zt = None
    ebenen = {"Woche": tiefe.ebene("Woche", tiefe.woche(df), d30, zt, tage=df),
              "Tag": tiefe.ebene("Tag", df, d30, zt),
              "4 Stunden": tiefe.ebene("4 Stunden", tiefe.vier_stunden(d30), d30, zt),
              "Stunde": tiefe.ebene("Stunde", tiefe.stunde(d30), d30, zt)}
    import sektoren
    try:
        index = holen(daten.INDEX)["Close"]
    except Exception:  # noqa: BLE001 – ohne Index keine RS-Linie
        index = None
    etf = sektoren.sektor_von((daten.steckbrief(tk) or {}).get("sektor", ""))
    try:
        sektor = holen(etf)["Close"] if etf else None
    except Exception:  # noqa: BLE001
        sektor = None
    rs = {"Woche": {"index": index, "sektor": sektor}, "Tag": {"index": index, "sektor": sektor},
          **{n: {"index": _stunde_bezug("SPY", n), "sektor": _stunde_bezug(etf, n) if etf else None}
             for n in tiefe.INTRADAY}}
    f = zonen.fuehrte(ebenen)                       # Trade: E1–E5 oder der gestürzte Spitzenreiter (02.12.2026)
    cmf = tiefe.cmf(df)["wert"]
    return {"tk": tk, "df": df, "ebenen": ebenen, "fuehrte": f, "cmf": cmf,
            "laufend": bool(df.attrs.get("laufend")), "rs": rs}


def _stunde_bezug(symbol, ebene="Stunde"):
    """Stunden- bzw. 4-Stunden-Schlüsse eines Bezugs (SPY, Sektor-ETF) aus den gespeicherten 30-Minuten-Kerzen oder
    None."""
    import daten
    import tiefe
    import tpo_daten
    try:
        tages = daten.kurse_gespeichert(symbol)
        takt = tiefe.vier_stunden if ebene == "4 Stunden" else tiefe.stunde
        h = takt(tpo_daten.kerzen(symbol, tages, abruf=False)) if tages is not None else None
        return h["Close"] if h is not None and len(h) else None
    except Exception:  # noqa: BLE001 – Technik: ohne Datei keine Linie
        return None


def _setup_html(r):
    """Der Einstieg in Zeilen (02.12.2026): Stufe mit Grund, Position (Kauf am Schluss, Stopp 3 ATR, Stückzahl aus dem
    Risiko je Trade), Abstand zum Stopp, ▲▲▲; der gestürzte Spitzenreiter mit Frist und Umfeld –
    oder "" ohne Trade."""
    tr = r["fuehrte"]["trade"]
    if not tr:
        return ""
    import depot
    import einstieg
    import zirkel

    def _st(einstieg_, stopp):                     # Stückzahl aus dem Risiko je Trade (depot.stueck)
        n = depot.stueck(r["tk"], einstieg_, stopp)
        return f" → {n} Stück" if n is not None else ""
    konto = "" if depot.laden().get("konto") else " · Stückzahl: Kontostand fehlt (Seite Depot, ⚙ Konto und Risiko)"
    z = []
    if tr["art"] == "anfuehrer":                   # Short: gestürzter Spitzenreiter, eine Position, kurz (Micky 30.11.2026)
        z.append(f'<span title="Gemessen 30.11.2026: der Ausstieg am Schluss von Tag {_s("short")} schlägt Ausverkauf, Gegenbewegung '
                 f'und 20-Tage-Linie; länger halten kostet, weil die Gegenbewegung meist früher kommt.">'
                 f'<b>Position</b> Einstieg {zahl(tr["einstieg"])} · Stopp über dem Erholungshoch {zahl(tr["stopp"])}'
                 f'{_st(tr["einstieg"], tr["stopp"])} · <b>raus am Schluss {tr["frist"]}</b> '
                 + (f'(Tag {tr["frist_tag"]} von 5)' if tr.get("frist_tag") else "(heute Einstieg)") + '</span>')
        z.append(f'Abstand zum Stopp: {tr["ampel"]} {zahl(tr["risiko"], 1)} %' + konto)
        ge = zirkel.short_gelaende()
        if ge:
            z.append(f'<span style="color:{GRUEN if ge[0] == "🟢" else ROT}">{ge[0]} Umfeld: {t(ge[1])} '
                     f'(S&P 500 {zahl(ge[2], 1)} % unter dem Hoch; im Plus nur in der Korrektur, 10–20 %)</span>')
    else:
        s_ = zirkel.stufe(r["tk"], tr)
        if s_:
            farbe = {"voll": GRUEN, "schwach": GELB, "ohne": TEXT_3}[s_[0]]
            gem = " · ".join(f'{einstieg.EINSTIEGE[a_][0]} +{zahl(einstieg.EINSTIEGE[a_][2], 2)} R' for a_ in tr.get("arten") or [tr["art"]])
            z.append(f'<span style="color:{farbe}" title="Gemessen (Spitzengruppe der damaligen Messung: Kraft, Grundtrend steigt, Rang ≥ 90; 70 Tage, Stopp '
                     f'3 ATR, Gewinne bei 10 R gekappt): {t(gem)} – beliebiger Tag derselben Gruppe +0,38 R">'
                     f'<b>{einstieg.STUFE[s_[0]]} {t(tr["name"])}</b> – {t(s_[1])}</span>')
        z.append(f'<span title="Kauf am Schluss des Signaltags, Stopp {_s("stopp")} ATR darunter (gemessen 2–3 ATR am besten, Micky '
                 f'02.12.2026). Stückzahl aus dem Risiko je Trade.">'
                 f'<b>Position</b> Kauf am Schluss {zahl(tr["einstieg"])}'
                 + (" (vorläufig – der Tag läuft noch)" if r.get("laufend") else "")
                 + f' · Stopp {_s("stopp")} ATR {zahl(tr["stopp"])}{_st(tr["einstieg"], tr["stopp"])}</span>')
        z.append(f'Abstand zum Stopp: {tr["ampel"]} {zahl(tr["risiko"], 1)} %' + konto)
    if zirkel.dreifach(r["tk"], tr):               # Kraft, Geld und führt (gemessen 01.12.2026)
        z.append(f'<span style="color:{GRUEN}">▲▲▲ dreifacher Rückenwind – Kraft, Geld grün und führt aus der Korrektur</span>')
    return "".join(f'<div style="font-size:14px;color:{TEXT_2};margin-top:2px">{x}</div>' for x in z)


def _marke(text, farbe, grund=""):
    return (f'<span title="{t(grund)}" style="background:{farbe}1F;color:{farbe};border-radius:8px;padding:5px 11px;'
            f'font-weight:600;font-size:14px">{t(text)}</span>')


def _urteil(r):
    """Urteil · Einstieg als Block (Depot, Analyse): die drei Marken aus _urteil_marken mit Überschrift."""
    return (f'<div style="font-size:12px;font-weight:600;letter-spacing:.06em;color:{TEXT_3}">URTEIL · EINSTIEG</div>'
            f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:6px 0">{"".join(_urteil_marken(r)[0])}</div>')


def _urteil_marken(r):
    """Urteil · Einstieg (02.12.2026, ersetzt die drei Tore): Grundtrend, Spitzengruppe mit Rang und der Einstieg des Tages als
    drei Marken; der Plan steht seit 03.12.2026 nur noch in Karte 3 am Chart. Die Einigkeit der Ebenen ist seit
    04.12.2026 nicht mehr im Urteil (ungemessen)."""
    import einstieg
    import rueckenwind
    import zirkel
    tr = r["fuehrte"]["trade"]
    mk = einstieg.markt() or {}
    steigt = einstieg.frei()
    m_g = _marke(f'{mk.get("zeichen", "")} {mk.get("name", "Marktphase unbekannt").split(" – ")[0]}',
                 GRUEN if mk.get("phase") == "surfen" else GELB if mk.get("phase") == "see" else ROT,
                 f'Hai-Radar (Tag): {mk.get("name", "")} – {mk.get("messung", "")}')
    x = ((rueckenwind.laden() or {}).get("titel") or {}).get(r["tk"]) or {}
    kl = x.get("klasse")
    kraft = kl in rueckenwind.ANGRIFF_KLASSEN
    rang = x.get("rang")
    voll = rang is not None and rang >= einstieg.RANG_VOLL
    m_k = _marke((f"{kl} {rueckenwind.KLASSEN[kl - 1]}" if kl else "ohne Spitzengruppe")
                 + (f" · Rang {rang}" if rang is not None else ""),
                 GRUEN if kraft and voll else GELB if kraft else TEXT_2,
                 f"Spitzengruppe Kraft = Klasse 1 Marktführer oder 2 Herausforderer; volle Stufe ab Rang {einstieg.RANG_VOLL}, darunter schwächer "
                 f"(einstieg24)")
    if tr and tr["art"] == "anfuehrer":
        m_e = _marke(f'{tr["zeichen"]} {tr["name"]} short', ROT, "gestürzter Spitzenreiter: Stufe 4, Erholung scheitert an der fallenden Linie")
    elif tr:
        s_ = zirkel.stufe(r["tk"], tr, steigt=steigt)
        m_e = _marke(f'{einstieg.STUFE[s_[0]] if s_ else ""} {tr["name"]}',
                     {"voll": GRUEN, "schwach": GELB}.get((s_ or ("",))[0], TEXT_2), (s_ or ("", ""))[1])
    else:
        m_e = None                                   # kein Einstieg heute: die Titelseite setzt „nah“ ein, sonst „keiner“
    return [m_g, m_k, m_e or _marke("Einstieg: heute keiner", TEXT_2, "E1–E9 feuern nur an einzelnen Tagen")], m_e is None


KARTE_FARBE = ("#C9B79C", "#378ADD", "#2B4A52")
STAND_REIHE = ("feuert", "nah", "weit")             # Karte 2 (18.12.2026): erst was heute feuert, dann was nah ist, dann der Rest
NAECHSTE = 2                                        # „Als Nächstes“ zeigt die zwei nächstliegenden Einstiege   # Layout: Randfarbe der Karten Wo stehe ich?, Wie nah?, Plan


SKIZZEN_HOECHSTENS = 2                              # Setup-Skizzen neben „Wie nah?“: höchstens zwei Einstiege


def setup_skizze(k_):
    """Skizze eines Einstiegs aus der Systemkarte (Abschnitt 4a) – eine Quelle für Bild, Regel und Messwert
    (Micky 29.12.2026: „Setup-Skizze je Einstieg“ auf der Titelseite) → (Titel, Regeltext, SVG, Messwert) oder None."""
    import re
    import einstieg
    with open(os.path.join(HIER, "systemkarte.html"), encoding="utf-8") as f_:
        html = f_.read()
    m = re.search(r'<div class="k"><div class="h3">\{\{E:%s:kurz\}\} · \{\{E:%s:name\}\}</div><div class="t">(.*?)</div>'
                  r'(<svg.*?</svg>)<span class="b"[^>]*>(gemessen \{\{E:%s:r\}\})</span></div>' % (k_, k_, k_), html, re.S)
    if not m:
        return None
    return (f"{einstieg.EINSTIEGE[k_][0]} · {einstieg.EINSTIEGE[k_][1]}",) + tuple(einstieg.platzhalter(g) for g in m.groups())


def einstieg_karten(r):
    """Teile der Titelseite, Ebene Tag (Runde 3, Micky 29.12.2026): {"leiste": Ampelleiste oben (Markt, Spitzengruppe mit
    Rang, Einstieg feuert / nah / keiner, dazu ⚠️ Überdehnung, 🚩, 🤝, 📅), "karten": Wie nah ist ein Einstieg? (feuert und
    nah offen, die weiten aufklappbar) und Plan – unter dem Chart, "wo": Wo stehe ich? im Detail (aufklappbar)}.
    Vorher drei Karten über dem Chart (03.12.2026)."""
    import einstieg
    import livermore
    import rs as rs_mod
    import rueckenwind
    import rueckenwind_seite
    df = r["ebenen"]["Tag"]["df"] if r["ebenen"].get("Tag") else r["df"]
    ne = einstieg.naehe(df)
    if not ne:
        return {}
    steigt = einstieg.frei()
    mk = einstieg.markt() or {}
    x = ((rueckenwind.laden() or {}).get("titel") or {}).get(r["tk"]) or {}
    kl = x.get("klasse")
    la = r["fuehrte"]["lage"].get("Tag") or {}
    ampel, wort = livermore.lage(la.get("spalte"))
    gw = einstieg.gelaende_werte() or {}                                   # 06.12.2026: Stand statt Regel in Klammern
    lage_g = (f'S&amp;P 500 {zahl(gw["kurs"])} {"über" if gw["kurs"] > gw["linie"] else "unter"} seiner 200er '
              f'{zahl(gw["linie"])}, die {"steigt" if gw["linie"] > gw["linie_vor"] else "fällt"}' if gw.get("linie") else
              "Regel: S&amp;P 500 über steigender 200er") + (" · ⚡ Schubphase" if gw.get("schub") else "") + \
        "".join(f" · Warnsignal {nm} laut" for k_, nm in (("zins", "Zinsdruck"), ("arbeit", "Arbeitsmarkt"))
                if ((mk.get("waechter") or {}).get(k_) or {}).get("laut") and mk.get("phase") != "surfen")
    k1 = [f'<b style="color:{GRUEN if steigt else ROT}">{mk.get("zeichen", "")} {t(mk.get("name", "Marktphase unbekannt").split(" – ")[0])} '
          f'{"✓" if steigt else "✗"}</b> '
          f'<span style="color:{TEXT_3}">({lage_g})</span>',
          f'Spitzengruppe <b>{f"{kl} · {rueckenwind.KLASSEN[kl - 1]}" if kl else "–"}</b>'
          + (" ✓" if kl in rueckenwind.ANGRIFF_KLASSEN else f' <span style="color:{TEXT_3}">(Kraft = 1–2)</span>'),
          (f'Rang <b>{x["rang"]}</b>' + (" ✓" if x["rang"] >= einstieg.RANG_VOLL else "")
           + f' <span style="color:{TEXT_3}">(volle Stufe ab {einstieg.RANG_VOLL})</span>')
          if x.get("rang") is not None else "Rang –",
          f'Lage {ampel} {t(wort)}']
    if livermore.rueckeroberung(df):                                       # 🚩 Rückgewinn (einstieg28, 04.12.2026)
        k1.append(f'<b style="color:{GRUEN}">🚩 Rückgewinn</b> – das Wendehoch ist gefallen, ein älterer Wendepunkt steht noch '
                  f'darüber · mit E2, E5 oder E6 gemessen {_m("rueck")}')
    if rueckenwind_seite.uebernahme_text(x):                          # 🤝 bestätigt (SEC, 20.12.2026)
        k1.append(f'<b style="color:{ROT}">{t(rueckenwind_seite.uebernahme_text(x))}</b> – der Kurs hängt am Angebotspreis; '
                  f'jeder Einstieg hier ist ein Fehlsignal, der Titel fehlt in allen Listen')
    elif einstieg.uebernahme(df):                                      # 🤝 festgenagelt (03.12.2026)
        k1.append(f'<b style="color:{GELB}">🤝 Übernahme?</b> – Kurs festgenagelt (Schwankung 5 Tage ≤ 1 % und höchstens '
                  f'ein Drittel der üblichen): E2 Enge und die Überdehnung sagen hier nichts')
    u = einstieg.ueberdehnung(df, ne["w"])                              # Überdehnung (03.12.2026)
    if u:
        a_u = f'Abstand zur 350er {einstieg.abstand_text(u["abstand"])}'
        if u["an50"]:
            k1.append(f'<b style="color:{GRUEN}">' + ("✓ heute normalisiert</b> – 50er berührt" if u["heute"] else
                                                       "↘ an der 50er</b> – nach der Überdehnung")
                      + f' ({zahl(u["m50"])}) · Kauf hier wieder normal · {a_u}')
        elif u["stand"] in ("über", "wirkt"):
            k1.append(f'<b style="color:{ROT}">⚠️ {einstieg.UEBER_STAND[u["stand"]][1]}</b> · {a_u}'
                      + (f' (seit {u["seit"]:%d.%m.})' if u["seit"] is not None else "")
                      + f' – Kauf erst wieder an der 50er ({zahl(u["m50"])})')
        elif u["stand"] == "normalisiert":
            k1.append(f'<b style="color:{GRUEN}">✓ normalisiert</b> – 50er am {u["normal_tag"]:%d.%m.} berührt · {a_u}')
        elif u["stand"] == "nah":
            k1.append(f'↗ nähert sich der Überdehnung · {a_u} (ab {_s("ueber")} ATR = {zahl(u["linie"])})')
        else:
            k1.append(f'Abstand zur 350er {einstieg.abstand_text(u["abstand"])} <span style="color:{TEXT_3}">(überdehnt ab {_s("ueber")} = '
                      f'{zahl(u["linie"])})</span>')
    z, p = (lambda v_: zahl(v_)), (lambda v_: f'{"+" if v_ >= 0 else "−"}{zahl(abs(v_), 1)} %')
    kurs = ne["kurs"]
    feuert = einstieg.signale(df)
    nah_p = einstieg.NAH_PROZENT

    def ab(ziel):                                   # Abstand der Kursmarke zum Kurs in % (+ = darüber)
        return (ziel / kurs - 1) * 100

    def zone_ab():                                  # Weg bis in die Rücksetzer-Zone (0 = schon drin)
        return max(0.0, -ab(ne["rueck_oben"]))

    zone = f'{z(ne["rueck_unten"])}–{z(ne["rueck_oben"])}'
    zeilen = []                                     # Karte 2 (Micky 18.12.2026): Einstieg · Stand · Was fehlt
    offen = einstieg.e1_wartet(ne)
    vorbei = [k_ for k_ in ne["kreuz"] if k_["ueber"] and k_["seit"] is not None and k_["seit"] <= einstieg.KREUZ_FENSTER
              and k_["rueck_kam"]]
    if offen:
        st = " · ".join(f'Kreuzung {k_["name"]} vor {k_["seit"]} T., Fenster offen bis Tag {einstieg.KREUZ_FENSTER}'
                        for k_ in offen)
        if kurs > ne["m50"]:
            zeilen.append(("e1", st, f'erster Rücksetzer: Rücksetzer-Zone {zone} ({p(-zone_ab())})', zone_ab(), "darunter"))
        else:
            zeilen.append(("e1", st, f'Kurs zurück über die 50er ({z(ne["m50"])})', None, None))
    else:
        zeilen.append(("e1", " · ".join(f'nach {k_["name"]} kam der erste Rücksetzer schon' for k_ in vorbei) if vorbei
                       else f'keine Kreuzung 50/200, 100/350 oder 10/40 W in den letzten {einstieg.KREUZ_FENSTER} Tagen',
                       "eine neue Kreuzung", None, None))
    en = ne["enge"]
    if en is not None:
        f_ = f'Schwankung unter {_s("enge")} %' + ("" if kurs > ne["m50"] else f' und Kurs über der 50er ({z(ne["m50"])})')
        a_ = (en / einstieg.ENGE_ANTEIL - 1) * 100 if kurs > ne["m50"] else None
        zeilen.append(("e2", f'Schwankung {zahl(en * 100, 0)} % der {_s("enge_lang")} Tage', f_, max(0.0, a_) if a_ is not None else None, "Schwankung"))
    rang_ = x.get("rang")
    zeilen.append(("e3", f'Rang {rang_}' if rang_ is not None else "Rang –",
                   f'nur mit einem Ereignis (Lücke ≥ {_s("gap")} %, {_s("gap_vol")}× Volumen); trägt bei Rang {_s("e3_rang")}',
                   None, None))
    sh = ne["seit_hoch"]
    if sh is not None and ne["hoch52"] == ne["hoch52"]:
        teile = ([] if sh >= einstieg.BASE_TAGE else [f'Pause ab {_s("base")} T.']) + \
                ([f'Schluss über {z(ne["hoch52"])} ({p(ab(ne["hoch52"]))})'] if ne["hoch52"] > kurs else [])
        zeilen.append(("e4", f'Pause {sh} T., 52W-Schlusshoch {z(ne["hoch52"])}', " und ".join(teile) or "–",
                       max(0.0, ab(ne["hoch52"])) if sh >= einstieg.BASE_TAGE else None, "darüber"))
    else:
        zeilen.append(("e4", "kein früheres 52W-Hoch in den Kursen", "–", None, None))
    le = ne["leise"] or 0
    teile = ([f'Rücksetzer: Rücksetzer-Zone {zone} ({p(-zone_ab())})'] if zone_ab() > 0 else []) + \
            ([f'Volumen unter {_s("leise")} %'] if le >= einstieg.LEISE_ANTEIL else []) + \
            ([f'Kurs über der 200er ({z(ne["m200"])})'] if kurs <= ne["m200"] else [])
    zeilen.append(("e5", f'{zahl(ne["unter_h10"] or 0, 1)} ATR unter dem {_s("rueck_hoch")}-Tage-Hoch, Volumen 3 T. '
                         f'{zahl(le * 100, 0)} %', " und ".join(teile) or "–",
                   zone_ab() if kurs > ne["m200"] else None, "darunter"))
    w_ = ne["w"]
    fl = einstieg.flagge_letzte(w_, einstieg.verlauf(df)["e6"]) if w_ else None
    if fl and fl["ausbruch_tag"] is None:
        zeilen.append(("e6", f'Flagge Tag {fl["tage"]}',
                       (f'ab Tag {einstieg.FLAGGE_TAGE[0]}: ' if fl["tage"] < einstieg.FLAGGE_TAGE[0] else "")
                       + f'Schluss über {z(fl["hoch"])} ({p(ab(fl["hoch"]))}) mit Volumen über dem Schnitt',
                       max(0.0, ab(fl["hoch"])), "darüber"))
    else:
        zeilen.append(("e6", "keine Flagge im Bau",
                       f'Stange ≥ {_s("flagge_stange")} % in ≤ {_s("flagge_stange_tage")} T., dann Flagge {_s("flagge_tage")} T.',
                       None, None))
    ko = einstieg.konsolidierung_an(w_, w_["n"] - 1) if w_ else None     # E8 (einstieg75, 28.12.2026)
    t_min, t_max = einstieg.KONS_TAGE
    if ko and ko["tage"] <= t_max and ko["lauf_tief"] < einstieg.KONS_TIEFE[1]:
        st_ = f'Konsolidierung Tag {ko["tage"]}, {zahl(ko["lauf_tief"], 0)} % des Laufs abgegeben'
        if ko["lauf_tief"] < einstieg.KONS_TIEFE[0]:
            zeilen.append(("e8", st_, f'flach – das ist 🪶; E8 erst ab {einstieg.KONS_TIEFE[0]} % des Laufs', None, None))
        else:
            zeilen.append(("e8", st_, (f'ab Tag {t_min}: ' if ko["tage"] < t_min else "")
                           + f'Schluss über {z(ko["hoch"])} ({p(ab(ko["hoch"]))}) mit Volumen über dem Schnitt',
                           max(0.0, ab(ko["hoch"])), "darüber"))
    else:
        zeilen.append(("e8", "keine Konsolidierung im Rahmen",
                       f'{_s("kons_tage")} T. seitwärts unter dem Hoch, {_s("kons_tiefe")} % des Laufs abgegeben', None, None))
    m200 = ne["m200"]                                                     # E9 (einstieg76, 28.12.2026)
    if m200 == m200 and kurs <= m200:
        lang_ = einstieg.unter_200_vorher(df.dropna(subset=["Close"])) + 1
        zeilen.append(("e9", f'unter der 200er seit {lang_} Schlüssen', f'Schluss über {z(m200)} ({p(ab(m200))})'
                       + (f' – nach ≥ {_s("e9_lang")} Schlüssen darunter rückt E9 nach vorn' if lang_ >= einstieg.E9_LANG else "")
                       + (f'; trägt nur ab Rang {_s("rang")}' if (x.get("rang") or 0) < einstieg.RANG_VOLL else ""),
                       max(0.0, ab(m200)), "darüber"))
    else:
        zeilen.append(("e9", "über der 200er" if m200 == m200 else "noch keine 200er",
                       "E9 erst nach einem Schluss unter der 200er", None, None))
    naht = [k_ for k_ in ne["kreuz"] if k_["bis"]]
    if naht:
        zeilen.append(("e7", " · ".join(f'{k_["name"]} naht' for k_ in naht),
                       " · ".join(f'Kreuzung bei gleichem Tempo in ≈ {k_["bis"]} {"Wochen" if k_["ebene"] == "Woche" else "Tagen"}'
                                  for k_ in naht), 0.0, None))
    else:
        zeilen.append(("e7", " · ".join(f'{k_["name"]} {"oben" if k_["ueber"] else "unten"}' for k_ in ne["kreuz"]),
                       "keine Kreuzung in Sicht", None, None))

    def stand_von(k_, a_):
        return "feuert" if k_ in feuert else "nah" if a_ is not None and a_ <= nah_p else "weit"
    reihe = [dict(stand=stand_von(k_, a_), k=k_, st=st, fehlt=f_, ab=a_) for k_, st, f_, a_, _art in zeilen]
    reihe.sort(key=lambda r_: (STAND_REIHE.index(r_["stand"]), (r_["ab"] or 0) if r_["stand"] == "nah" else 0, list(einstieg.EINSTIEGE).index(r_["k"])))
    farbe = {"feuert": GRUEN, "nah": "#BA7517", "weit": TEXT_3}
    zeichen = {"feuert": "✓", "nah": "🟡", "weit": "–"}
    nahe = [r_ for r_ in reihe if r_["stand"] == "nah"]
    if feuert:
        kopf = f'<b style="color:{GRUEN}">Heute feuert: ' + " + ".join(
            f'{einstieg.EINSTIEGE[k_][0]} {t(einstieg.EINSTIEGE[k_][1])}' for k_ in feuert) + "</b>"
    elif nahe:
        k_ = nahe[0]["k"]
        kopf = (f'<b>Heute feuert keiner</b> · nächster: <b style="color:#BA7517">{einstieg.EINSTIEGE[k_][0]} '
                f'{t(einstieg.EINSTIEGE[k_][1])}</b>')
    else:
        kopf = f'<b>Heute feuert keiner</b> · keiner nah (≤ {_s("nah")} %)'
    td = 'style="padding:4px 6px;vertical-align:top;border-top:1px solid ' + RAND + '"'

    def tabelle(zeilen_):
        return ('<table style="width:100%;border-collapse:collapse;font-size:12.5px;line-height:1.4;margin-top:6px">'
                f'<tr style="color:{TEXT_3};font-size:11.5px"><td style="padding:2px 6px">Einstieg</td>'
                '<td style="padding:2px 6px">Stand</td><td style="padding:2px 6px">Was fehlt</td></tr>'
                + "".join(f'<tr><td {td}><b style="color:{farbe[r_["stand"]]}">{zeichen[r_["stand"]]} {einstieg.EINSTIEGE[r_["k"]][0]}</b> '
                          f'<span style="color:{TEXT if r_["stand"] != "weit" else TEXT_3}">{t(einstieg.EINSTIEGE[r_["k"]][1])}</span></td>'
                          f'<td {td}>{r_["st"]}</td><td {td}>{"<b>feuert heute</b>" if r_["stand"] == "feuert" else r_["fehlt"]}</td></tr>'
                          for r_ in zeilen_) + '</table>')
    vorn = [r_ for r_ in reihe if r_["stand"] != "weit"]               # Runde 3 (Micky 29.12.2026): nur was feuert oder
    weit = [r_ for r_ in reihe if r_["stand"] == "weit"]               # nah ist, die weiten Einstiege aufklappbar
    tab = ((tabelle(vorn) if vorn else "")
           + (f'<details style="margin-top:6px"><summary style="cursor:pointer;color:{TEXT_3};font-size:12.5px">'
              f'{len(weit)} {"weiterer" if len(weit) == 1 else "weitere"} weit · aufklappen</summary>{tabelle(weit)}</details>'
              if weit else "")
           + f'<div style="font-size:11.5px;color:{TEXT_3};margin-top:4px">✓ feuert heute · 🟡 nah (≤ {_s("nah")} % bis zur '
           f'Kursmarke) · – weit · Ebene Tag</div>')
    k2 = [kopf, tab]
    if nahe and not feuert:
        k2.append(f'<div style="margin-top:8px;font-size:11px;font-weight:600;letter-spacing:.12em;color:{TEXT_3}">ALS NÄCHSTES</div>'
                  + "".join(f'<div><b>{einstieg.EINSTIEGE[r_["k"]][0]} {t(einstieg.EINSTIEGE[r_["k"]][1])}</b> – {r_["fehlt"]}</div>'
                            for r_ in nahe[:NAECHSTE])
                  + (f'<div style="font-size:11.5px;color:{TEXT_3}">als 🔔 Alarmlinie unter „Long beobachten“</div>'
                     if any(r_["k"] in ("e1", "e4", "e5", "e6", "e8", "e9") for r_ in nahe[:NAECHSTE]) else ""))
    if u and u["stand"] in ("über", "wirkt") and not u["an50"]:
        k2.insert(0, f'<b style="color:{ROT}">⚠️ Überdehnt: Einstiege tragen erst wieder an der 50er</b> '
                     f'<span style="color:{TEXT_3}">(E5 danach gemessen schwächer)</span>')
    tr = r["fuehrte"]["trade"]
    from masse import JAHR_TAGE
    hoch_s = float(df["Close"].iloc[-JAHR_TAGE:].max())                     # Kurs am Hoch: eine Rechnung mit rs
    hinter = rs_mod.KURS_NAH * hoch_s
    haie = ([f'<b style="color:{ROT}">{mk.get("zeichen", "")} {t(mk.get("name", "").split(" – ")[0])}</b> – jeder Einstieg '
             f'steht auf ⚪ (gemessen {einstieg.markt_zahl("haie")})'] if mk.get("phase") == "haie" else [])
    if tr:                                                   # der Plan aus einer Quelle (_setup_html): Stufe,
        k3 = haie + [_setup_html(r)]                         # Position mit Stückzahl, Abstand, ▲▲▲
    else:
        a_ = ne["atr"] or 0
        k3 = haie + ["<b>Heute kein Einstieg.</b>",
              f'Stopp-Abstand bei einem Kauf: {_s("stopp")} ATR = {z(einstieg.KAUF_STOPP_ATR * a_)} $ '
              f'({p(-einstieg.KAUF_STOPP_ATR * a_ / ne["kurs"] * 100)})']
    k3.append((f'<span style="color:#BA7517">Kurs in der Hinterherlauf-Zone</span> (ab {z(hinter)})' if ne["kurs"] >= hinter
               else f'Nicht hinterherlaufen: ab {z(hinter)} (≤ 3 % unter dem Hoch)'))
    zt = einstieg.zahlen_luecke(x)                                      # 📅 Lückenrisiko (einstieg29, 04.12.2026)
    if zt is not None:
        k3.append(f'<b style="color:{GELB}">📅 Zahlen in {zt} T – Lückenrisiko</b>: {t(einstieg.ZAHLEN_LUECKE_TEXT)}')

    def kt(n_, titel, zeilen):
        return (f'<div style="flex:{"1.4" if n_ == 1 else "1"} 1 260px;background:{KARTE};border:1px solid {RAND};'
                f'border-left:5px solid {KARTE_FARBE[n_]};border-radius:8px;padding:10px 14px;font-size:13.5px;'
                f'line-height:1.55;color:{TEXT}"><div style="font-size:11px;font-weight:600;letter-spacing:.12em;'
                f'color:{TEXT_3};margin-bottom:4px">{titel}</div>' + "".join(f"<div>{z_}</div>" for z_ in zeilen) + '</div>')
    marken, ohne = _urteil_marken(r)                    # Ampelleiste (Runde 3, Micky 29.12.2026): Markt, Spitzengruppe
    if ohne and nahe:                                   # mit Rang, Einstieg; dazu Überdehnung, 🚩, 🤝, 📅 – Ebene Tag
        k_ = nahe[0]["k"]
        marken[2] = _marke(f'🟡 {einstieg.EINSTIEGE[k_][0]} {einstieg.EINSTIEGE[k_][1]} nah', GELB, nahe[0]["fehlt"])
    if u and u["stand"] in ("über", "wirkt") and not u["an50"]:
        marken.append(_marke("⚠️ überdehnt – erst an der 50er", ROT, f'Kauf erst wieder an der 50er ({zahl(u["m50"])})'))
    if livermore.rueckeroberung(df):
        marken.append(_marke("🚩 Rückgewinn", GRUEN, "ein älterer Wendepunkt wird zurückgewonnen"))
    if rueckenwind_seite.uebernahme_text(x) or einstieg.uebernahme(df):
        marken.append(_marke("🤝 Übernahme", ROT, "der Kurs hängt am Angebotspreis – Einstiege sind Fehlsignale"))
    if zt is not None:
        marken.append(_marke(f"📅 Zahlen in {zt} T", GELB, einstieg.ZAHLEN_LUECKE_TEXT))
    fuss = f'<div style="font-size:12px;color:{TEXT_3};margin:-6px 0 8px">Ebene Tag · Kurse bis {df.index[-1]:%d.%m.%Y}</div>'
    skizzen = []                                        # Setup-Skizze (Micky 29.12.2026): was heute feuert, sonst was nah ist
    for k_ in (list(feuert) or [r_["k"] for r_ in nahe])[:SKIZZEN_HOECHSTENS]:
        sk = setup_skizze(k_)
        if sk:
            name_, regel_, bild_, mess_ = sk
            skizzen.append(f'<div style="margin-bottom:6px"><b>{t(name_)}</b> <span style="color:{GRUEN if k_ in feuert else GELB}">'
                           f'{"✓ feuert heute" if k_ in feuert else "🟡 nah"}</span></div>'
                           f'<div style="font-size:12.5px;color:{TEXT_2}">{regel_}</div>{bild_}'
                           f'<div style="font-size:12px;color:{TEXT_3}">{mess_} · Ebene Tag</div>')
    karte_sk = kt(1, "SO SIEHT DER EINSTIEG AUS", skizzen) if skizzen else ""
    return {"leiste": f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 2px">{"".join(marken)}</div>',
            "karten": ('<div style="display:flex;flex-wrap:wrap;gap:12px;margin:12px 0">'
                       + kt(1, "WIE NAH IST EIN EINSTIEG?", k2) + karte_sk + kt(2, "PLAN", k3) + '</div>' + fuss),
            "wo": '<div style="display:flex">' + kt(0, "WO STEHE ICH? · IM DETAIL", k1) + '</div>'}


EBENE_TITEL = {"Woche": "Woche · das große Bild", "Tag": "Tag · die Hauptströmung",
               "4 Stunden": "4 Stunden · die Strömung dreht", "Stunde": "Stunde · wo der Hai zuschlägt"}


def _ebene_html(n, b):
    import bericht
    farbe = {"AT": GRUEN, "AB": ROT}.get((b or {}).get("spalte"), GELB)
    kopf_ = (f'<div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">'
             f'<b style="font-size:15px">{EBENE_TITEL[n]}</b>'
             f'<span style="font-size:13px;color:{farbe}">{t(bericht.kurzurteil(b))}</span></div>')
    text = " ".join(bericht.saetze(b)) if b else "Zu wenige Kerzen für das Notizbuch."
    return (f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:10px;padding:12px 14px">{kopf_}'
            f'<div style="font-size:14px;color:{TEXT_2};margin-top:4px;line-height:1.5">{t(text)}</div></div>')


def _beobachten_html(r):
    """🔔 Beobachten aus unserem System (04.12.2026): Long die Linien der Einstiege E1–E9, Short der gestürzte Spitzenreiter."""
    import bericht
    bo = bericht.beobachten(r, r["fuehrte"]["trade"])
    spalten = (("🔔 Long beobachten · Linien der Einstiege", GRUEN, bo["long"]),
               ("🔔 Short beobachten", ROT, bo["short"]))
    return ('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">'
            + "".join(f'<div><b style="color:{f_}">{k_}</b>'
                      + "".join(f'<div style="font-size:14px;color:{TEXT_2};margin-top:3px">{t(z)}</div>' for z in zs)
                      + '</div>' for k_, f_, zs in spalten) + '</div>')


def _zirkel_zeile(tk):
    """Der Zirkel in einer Zeile (Micky 26.11.2026): Jahreszeit, Dauer, was sich abzeichnet, der Halt – Träger und
    Keime im Hinweis."""
    import zeichen
    z = zeichen.zirkel(zeichen.von(tk))
    if not z:
        return "🔄 Zirkel: noch kein Kreislauf aus dem Nachtlauf", ""
    if not z["phase"]:
        return "🔄 Zirkel: jung – noch keine Jahreszeit (unter 300 Handelstagen)", ""
    sym, wort, grund = zeichen.halt(z)
    return (f'🔄 Zirkel (gemessen: beschreibt, sagt nicht voraus – nur ⛈️ Sturm trägt als Warnung, einstieg39): Jahreszeit {z["phase"]} · {zeichen.PHASE_NAME[z["phase"]]}'
            + (f' · {z["wochen"]} Wo.' if z["wochen"] else "") + (f' · → {z["ziel"]} zeichnet sich ab' if z["ziel"] else "")
            + (f' · {sym} {wort}' + (f' – {grund}' if grund else "") if sym else ""),
            f'{z["rolle"][0]}: {"; ".join(z["traegt"]) or "–"} · {z["rolle"][1]}: {"; ".join(z["keim"]) or "–"}')


def _key_price(r):
    import livermore
    nb = livermore.notizbuch(r["df"])
    try:
        kp = livermore.key_price(r["tk"], r["df"])            # Key Price mit der Schwesteraktie
    except Exception:  # noqa: BLE001 – ohne Rückenwind-Lauf oder Kurse der Schwester: ohne Key Price
        kp = None
    if not (kp and kp["nb"] and nb):
        return ""
    gleich = kp["nb"].get("trend") == nb.get("trend")
    return (f'🔑 Key Price (Hinweis, kein Signal: bestätigt {_m("key_price")}, 3 von 4) mit {kp["schwester"]} ({kp["branche"]}): {livermore.spalte_text(kp["nb"])} · '
            + ("✓ bestätigt den Trend" if gleich else "✗ bestätigt den Trend nicht – vielleicht ein Einzelfall"))


def _story_html(r):
    """Story und Strömung: die Fragen des Rückenwinds (Kraft, Geldfluss; Fundament seit 03.12.2026 entfernt) mit allen ihren Zeilen, das
    Geld des Titels (CMF 20), der Zirkel und der Key Price in je einer Zeile."""
    import rueckenwind_seite
    import tiefe
    karten_ = rueckenwind_seite.titel_karten(r["tk"])
    c = r["cmf"]
    geld = ("🌞 Geld fließt zu" if c is not None and c > tiefe.CMF_GRENZE else
            "❄️ Geld fließt ab" if c is not None and c < -tiefe.CMF_GRENZE else "🟡 Geld neutral")
    geld += f' (CMF 20 {zahl(c, 2)})' if c is not None else ""
    geld += " – Lesekarte, gemessen verkehrt: mit Abfluss schnitten Käufe besser ab"   # 06.12.2026: wie Systemkarte
    spalten = []
    for i, (kopf_, amp, zeilen_) in enumerate(karten_):
        zeilen_ = list(zeilen_) + ([geld] if i == 1 else [])
        spalten.append(f'<div><div style="display:flex;align-items:center;gap:8px;font-size:14px;font-weight:600">'
                       f'{punkt(amp, PUNKT_KLEIN)}{t(kopf_)}</div>'
                       + "".join(f'<div style="font-size:13px;color:{TEXT_2};margin-top:3px">{t(z)}</div>' for z in zeilen_)
                       + '</div>')
    inhalt = ('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px">'
              + "".join(spalten) + '</div>') if spalten else (
        f'<div style="font-size:14px;color:{TEXT_3}">Rückenwind: noch kein Stand des Nachtlaufs · {t(geld)}</div>')
    zz, zz_hinweis = _zirkel_zeile(r["tk"])
    kp = _key_price(r)
    unten = (f'<div style="font-size:13px;color:{TEXT_2};margin-top:10px" title="{t(zz_hinweis)}">{t(zz)}</div>'
             + (f'<div style="font-size:13px;color:{TEXT_2};margin-top:2px" title="Livermore: ein Trendwechsel gilt erst, '
                f'wenn auch der Key Price (zwei Aktien einer Gruppe zusammen) ihn zeigt">{t(kp)}</div>' if kp else ""))
    return f'<b style="font-size:15px">Story und Strömung</b><div style="margin-top:8px">{inhalt}</div>{unten}'


def _block(inhalt):
    return f'<div style="background:{KARTE};border:1px solid {RAND};border-radius:12px;padding:14px 16px;margin-top:12px">{inhalt}</div>'


def lage_teile(r):
    """Der Lagebericht in Teilen für die aufklappbaren Felder der Titelseite (Runde 3, 29.12.2026): die vier Ebenen mit
    Livermores Notizbuch, 🔔 Beobachten, Story und Strömung."""
    import bericht
    be = bericht.alle(r)
    return {"ebenen": (f'<div style="font-size:12px;color:{TEXT_3};margin-bottom:8px">Hinweis, kein Signal – gemessen (einstieg27/28): '
                       f'📈 Lage Tag Aufwärtstrend trägt ({_m("lage_auf")}) und 🚩 Rückgewinn ({_zahl(_V["rueck"]["mit"], True)}) – '
                       f'Wendehoch, Kanten und Livermores Einstieg ohne Vorteil</div>'
                       f'<div style="display:flex;flex-direction:column;gap:10px">'
                       + "".join(_ebene_html(n, b) for n, b in be.items()) + '</div>'),
            "beobachten": _beobachten_html(r), "story": _story_html(r)}


def lagebericht(r):
    """Der Lagebericht über alle Ebenen am Stück (Depot, Analyse; Micky 26.11.2026, seit 04.12.2026 verschlankt): Urteil mit
    dem Einstieg, je Ebene eine kurze Karte (Hinweis, kein Signal), 🔔 Beobachten, Story und Strömung – Teile aus lage_teile,
    dieselben Regeln auf jeder Ebene (bericht.py). Die Titelseite zeigt dieselben Teile seit Runde 3 aufklappbar."""
    lt = lage_teile(r)
    return (_block(_urteil(r)) + f'<div style="margin-top:12px">{lt["ebenen"]}</div>'
            + _block(lt["beobachten"]) + _block(lt["story"]))


def kopf(r):
    """Kopfzeile (Titel, Name, Kurs, Stand, TradingView) – der Lagebericht steht seit Runde 3 (29.12.2026) aufklappbar
    unter dem Chart, oben nur die Ampelleiste."""
    import daten
    import titel
    df = r["df"]
    import rueckenwind
    import rueckenwind_seite
    kurs = float(df["Close"].iloc[-1])
    kb = rueckenwind.kursbild(df, df["Close"])        # Tag %, Tendenz 5 Tage, Mini-Kurve 20 Tage (29.12.2026)
    name = daten.kurzname(r["tk"])
    return (f'<div style="display:flex;align-items:baseline;gap:14px;flex-wrap:wrap">'
            f'<span style="font-size:28px;font-weight:700">{t(r["tk"])}</span>'
            + (f'<span style="font-size:15px;color:{TEXT_2}">{t(name)}</span>' if name else "")
            + f'<span style="font-size:22px;font-weight:600;color:{TEXT}">{zahl(kurs)} $</span>'
            + (f'<span style="font-size:15px;color:{GRUEN if (kb.get("tag_pct") or 0) >= 0 else ROT}">'
               f'{rueckenwind_seite.kurs_text(kb).split(" · ")[-1]}</span>'
               f'<span title="Tendenz 5 Handelstage in ATR (reine Anzeige)" style="font-size:20px">'
               f'{rueckenwind_seite.tendenz_pfeil(kb)}</span>{rueckenwind_seite.mini_kurve(kb.get("verlauf"))}' if kb else "")
            + f'<span style="font-size:13px;color:{TEXT_3}">Schluss {df.index[-1]:%d.%m.%Y}'
            f'{" · läuft" if r["laufend"] else ""}</span>'
            f'<a href="{titel.tv_link(r["tk"])}" target="_blank" rel="noopener" style="margin-left:auto;font-size:14px;'
            f'font-weight:600;text-decoration:none;border:1px solid {RAND};border-radius:8px;padding:6px 14px;'
            f'color:{BLAU}">TradingView ↗</a></div>')


def seite_zonen(tk, laufend=False, _stand=None):
    """{"kopf": Kopfzeile mit Ampelleiste, "karten": Wie nah? und Plan, "wo", "ebenen", "beobachten", "story": die
    aufklappbaren Teile, "r": Rechnung} – den Chart zeichnet app.py mit chart() (Durchschnitte und Profil nach Wahl,
    ohne neue Rechnung). Aufbau Runde 3 (Micky 29.12.2026): Ampeln, Chart, Wie nah?, Plan, darunter aufklappbar."""
    r = rechnen(tk.upper().strip(), laufend)
    ek = einstieg_karten(r)
    return {"kopf": seite(karte(kopf(r) + ek.get("leiste", "")), oben=8, unten=0), "r": r,   # Layout
            "karten": ek.get("karten", ""), "wo": ek.get("wo", ""), **lage_teile(r)}  # Layout


# ── Schrank (06.11.2026, seit 22.11.2026 für diese Titelseite): der Nachtlauf baut die Titelseiten der Rückenwind-Titel
# in Marktführer, Herausforderer und Frühstarter und der Watchlist vor und legt sie ab, damit ein Klick sofort öffnet. Gültig, solange
# danach weder Programm noch Depot geändert wurden und höchstens 30 Stunden; „Kurse aktualisieren“ rechnet neu.
ABLAGE = os.path.join(HIER, "..", "daten", "schrank")
ALTER_MAX = 30 * 3600            # abgelegte Seiten gelten höchstens 30 Stunden (der Nachtlauf baut sie täglich neu)


def codezeit():
    """Jüngste Änderungszeit der Programmdateien (kern, oberflaeche)."""
    return max(os.path.getmtime(os.path.join(HIER, "..", d, f)) for d in ("kern", "oberflaeche")
               for f in os.listdir(os.path.join(HIER, "..", d)) if f.endswith(".py"))


def ablage_grenze():
    """Abgelegte Titelseiten älter als das Programm, das Depot oder die Tageskurse des letzten Frühlaufs gelten als
    veraltet (Kurse seit 08.12.2026, daten.kurse_geladen)."""
    import daten
    import depot
    return max([codezeit(), daten.kurse_stand_zeit()]
               + ([os.path.getmtime(depot.DATEI)] if os.path.exists(depot.DATEI) else []))


def _pfad(tk):
    return os.path.join(ABLAGE, f"{tk.upper()}.pkl.gz")


def vorbauen(tk):
    """Titelseite bauen und in den Schrank legen (Nachtlauf, Schrank-Lauf) → True, wenn abgelegt."""
    import gzip
    import pickle
    try:
        teile = seite_zonen(tk)
        os.makedirs(ABLAGE, exist_ok=True)
        tmp = f"{_pfad(tk)}.{os.getpid()}.neu"        # App und Hintergrundlauf können gleichzeitig ablegen
        with gzip.open(tmp, "wb", compresslevel=3) as f:  # Layout
            pickle.dump(teile, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, _pfad(tk))
        return True
    except Exception:  # noqa: BLE001 – ein Titel scheitert, der Schrank steht trotzdem
        return False


def frisch(tk, grenze=None):
    """Liegt eine gültige Titelseite im Schrank (jünger als Programm, Depot und 30 Stunden)?"""
    try:
        zeit = os.path.getmtime(_pfad(tk))
    except OSError:
        return False
    return zeit >= (grenze or ablage_grenze()) and time.time() - zeit < ALTER_MAX


def abgelegt(tk):
    """Gültige Titelseite aus dem Schrank oder None (dann wird gerechnet)."""
    import gzip
    import pickle
    if not frisch(tk):
        return None
    try:
        with gzip.open(_pfad(tk), "rb") as f:
            return pickle.load(f)
    except Exception:  # noqa: BLE001 – dann wird gerechnet
        return None


def chart(r, ebene, gd=(), position=None):
    """Kanalchart einer Ebene aus der Rechnung von seite_zonen (seit 05.12.2026 alle Ebenen, Entwurf 5: Kanal und
    Durchschnitte; kanalchart) mit Mickys eigenen Ankern (anker_laden). position = die gehaltene Position (Depot-Seite)
    – dann zeichnet der Tag ihre Linien statt des Plans eines neuen Einstiegs. Der alte Zonenchart (Spanne, Wendehoch,
    Pivotal Points, Zeichenleiste) ist entfallen."""
    import kanalchart
    tag = ebene == "Tag"
    return kanalchart.bild(r["ebenen"][ebene], r["fuehrte"]["trade"] if tag and not position else None, r["rs"][ebene], gd,
                           anker_laden(r["tk"], ebene), position if tag else None, r["tk"],
                           r["laufend"] and ebene != "Woche", ebene,
                           r["ebenen"]["Tag"]["df"].index[-1] if ebene == "Woche" and r["ebenen"].get("Tag") else None)


# ── Eigene Anker (Micky 05.12.2026): AVWAP 1, AVWAP 2 (die Zange) und Profil je Titel und Ebene, als Zeitpunkt ──
ANKER_DATEI = "anker.json"     # in daten/ (nicht in GitHub)


def _anker_pfad():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daten", ANKER_DATEI)


def anker_laden(tk, ebene):
    """[AVWAP 1, AVWAP 2, Profil] als Zeitpunkte oder None."""
    from dateien import json_lesen
    import kanalchart
    w = ((json_lesen(_anker_pfad(), {}) or {}).get(tk.upper()) or {}).get(ebene) or []
    return [pd.Timestamp(x) if x else None for x in (list(w) + [None] * len(kanalchart.ANKER_NAMEN))[:len(kanalchart.ANKER_NAMEN)]]


def anker_setzen(tk, ebene, platz, tag):
    """Anker Nr. platz (0 = AVWAP 1, 1 = AVWAP 2, 2 = Profil) auf den Zeitpunkt tag setzen; None löscht ihn."""
    from dateien import json_lesen, json_schreiben
    w = [f"{x:%Y-%m-%d %H:%M}" if x is not None else None for x in anker_laden(tk, ebene)]
    w[platz] = f"{pd.Timestamp(tag):%Y-%m-%d %H:%M}" if tag is not None else None
    alle = json_lesen(_anker_pfad(), {}) or {}
    alle.setdefault(tk.upper(), {})[ebene] = w
    json_schreiben(_anker_pfad(), alle)


# ── Livermores Notizbuch auf der Titelseite (Micky 25.11.2026): Spalte im Kopf, Tabelle unter dem Chart ──
NOTIZBUCH_ZEILEN = 30      # Layout: die letzten 30 Einträge in der Tabelle


def notizbuch_tabelle(r):
    """Livermores Notizbuch wie im Buch: je Eintrag eine Zeile, der Kurs in seiner Spalte; Pivotal Points mit ═."""
    import livermore
    df = r.get("df")
    nb = livermore.notizbuch(df) if df is not None else None
    if not nb:
        return None
    pp = {(p_["tag"], round(p_["preis"], 2)): p_["farbe"] for p_ in nb["pivotal"]}
    zeilen = []
    for tag, sp, preis in nb["eintraege"][-NOTIZBUCH_ZEILEN:]:
        z_ = {"Tag": f"{tag:%d.%m.%Y}"} | {livermore.SPALTEN[k]: "" for k in livermore.REIHE}
        marke = pp.get((tag, round(preis, 2)))
        z_[livermore.SPALTEN[sp]] = f'{zahl(preis)}' + (" ═" if marke else "")
        zeilen.append(z_)
    return pd.DataFrame(zeilen[::-1])
