"""Invest Cockpit – Startdatei.

Start im Ordner InvestCockpit:
    streamlit run app.py --server.port 8510

Streamlit liefert nur die Bedienelemente; alles Sichtbare kommt als HTML aus oberflaeche/
und sieht aus wie die Designvorlage.
"""
import os
import sys
import time

import streamlit as st

_T0 = time.time()                                # Stoppuhr (09.11.2026): wie lange die Seite gebraucht hat
_QUELLE = {"text": ""}

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "oberflaeche"))
sys.path.insert(0, os.path.join(HIER, "kern"))

from gestaltung import KARTE, RAND, SEITE, TEXT, TEXT_2  # noqa: E402
import titel  # noqa: E402
import zonenseite  # noqa: E402
import uebersicht  # noqa: E402
import gestaltung  # noqa: E402
import watchlists  # noqa: E402
import depot  # noqa: E402

BILD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oberflaeche", "bild")
st.set_page_config(page_title="MARAGA INVESTMENT APP", page_icon=os.path.join(BILD, "loewe.png"), layout="wide",
                   initial_sidebar_state="collapsed")

# Streamlit-Rahmen ausblenden, Hintergrund und Bedienelemente wie die Designvorlage
st.markdown(f"""<style>
{gestaltung.schriften(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oberflaeche", "schrift"))}
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {{display:none !important}}
.stApp {{background:linear-gradient(180deg, {gestaltung.SAND} 0, {SEITE} 220px) no-repeat, {SEITE}; color:{TEXT};
  font-family:'DM Sans',system-ui,sans-serif}}
.block-container {{max-width:1440px; padding:16px 0 0 0 !important}}
div[data-testid="stHorizontalBlock"] {{max-width:1440px; box-sizing:border-box; margin:0 auto; padding:0 24px; align-items:end}}
div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"] {{padding:0; max-width:none; align-items:center}}
[class*="st-key-rueckenwind"] [data-testid="stExpander"] {{max-width:1440px; width:100%; box-sizing:border-box; margin:0 auto;
  padding:0 24px}}
.st-key-kandidaten_wahl {{margin-top:8px}}
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {{background:{KARTE}; color:{TEXT};
  border:1px solid {RAND}; border-radius:10px; min-height:44px; font-size:16px}}
.stTextInput label, .stRadio label p {{color:{TEXT_2} !important; font-size:14px}}
div[role="radiogroup"] label {{min-height:44px; padding:0 14px; border:1px solid {RAND}; border-radius:10px;
  background:{KARTE}; margin-right:8px}}
div[role="radiogroup"] label:has(input:checked) {{border-color:{gestaltung.PETROL}; background:{gestaltung.PETROL}}}
div[role="radiogroup"] label:has(input:checked) p {{color:{SEITE} !important}}
.stButton button, .stLinkButton a {{border-radius:8px; font-weight:600}}
.stButton button[kind="secondary"], .stLinkButton a {{background:transparent; color:{gestaltung.PETROL};
  border:1px solid {RAND}}}
/* Seitenwahl: alle Seiten in einer Reihe (Micky 16.11.2026) – auf schmalem Schirm seitlich schieben statt umbrechen */
.st-key-ansicht {{max-width:1440px; width:100%; box-sizing:border-box; margin:0 auto; padding:0 24px}}
.st-key-ansicht div[role="radiogroup"] {{flex-wrap:nowrap !important; overflow-x:auto; scrollbar-width:thin}}
.st-key-ansicht div[role="radiogroup"] label {{white-space:nowrap; flex:0 0 auto}}
/* Bündig mit den Karten (21.12.2026): jedes Bedienelement der obersten Ebene (Schalter, Klappen, Hinweiszeilen,
   Umschalter der Seite Kandidaten) sitzt wie der Inhalt aus gestaltung.seite: 1392 px plus je 24 px Rand (1440 px mit Rand) */
.block-container > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:not(:has(.ic)),
.block-container > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> [data-testid="stExpander"]),
.block-container > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> .st-key-kandidaten_wahl)
{{max-width:1440px; width:100%; box-sizing:border-box; margin-left:auto !important; margin-right:auto !important;
  padding-left:24px; padding-right:24px}}
</style>""", unsafe_allow_html=True)

ansicht_liste = ["Lage", "Kandidaten", "Titelseite", "Depot", "Performance", "System", "Kontrolle"]
# Micky 21.12.2026: „die app entrümpeln … ganz klar und übersichtlich, so dass diese fast intuitiv verstanden und bedient
# werden kann“ – sechs Seiten statt zwölf, je eine Frage: Lage (darf ich angreifen? mit der Strömung), Kandidaten (wen
# greife ich an? Powerplay · Einstiege · Kreuzungen · Rangliste · Watchlist), Titelseite (wie greife ich an? mit der
# Tiefenanalyse zum Aufklappen), Depot, Performance (bleibt eigene Seite, Micky gewählt), System.
KANDIDATEN = ["Powerplay", "Einstiege", "Kreuzungen", "Rangliste", "Watchlist"]   # Ansichten der Seite Kandidaten
# Micky 03.12.2026: Rückenwind war „extrem unübersichtlich“ – je Frage eine Seite (Lage · Einstiege · Rangliste · Strömung),
# jede Information genau einmal. Vorher: Rückenwind = Lagezentrum; Depot und
# Performance seit 16.11.2026; die Übersicht ist seit 10.11.2026 Teil von Rückenwind; der Konferenzraum wurde am 13.11.2026
# abgebaut, die Seite Setups am 21.11.2026 (Micky: Auswahl und Chart statt Setup-Listen)
# System (Micky 27.11.2026): die ganze Karte unseres Systems (oberflaeche/systemkarte.html)
ALTE_SEITEN = {"Übersicht": "Lage", "Konferenzraum": "Lage", "Setups": "Kandidaten", "Rückenwind": "Kandidaten",
               "Strömung": "Lage", "Analyse": "Titelseite", "Truppen": "Kandidaten", **{k: "Kandidaten" for k in KANDIDATEN}}   # alte Lesezeichen
ALTE_ANSICHTEN = {"Truppen": "Rangliste"}   # Ansicht Truppen heißt seit 21.12.2026 Rangliste (Börse statt Militär)
START = "Lage"                                   # die erste Seite (Micky 09.12.2026: Lage zuerst, dann Powerplay)
# Startwerte einmal aus der Adresszeile übernehmen; danach führt Streamlit den Zustand selbst.
# (Ein index= aus der Adresszeile bei jedem Lauf legte das Bedienelement neu an – dann brauchte
# ein Wechsel zwei Klicks.)
if "ansicht" not in st.session_state:
    alt_ = st.query_params.get("seite", START)
    if ALTE_ANSICHTEN.get(alt_, alt_) in KANDIDATEN:   # altes Lesezeichen einer Liste: gleich die richtige Ansicht
        st.session_state.kandidaten = ALTE_ANSICHTEN.get(alt_, alt_)
    seite = ALTE_SEITEN.get(alt_, alt_)
    st.session_state.ansicht = seite if seite in ansicht_liste else START
    st.session_state.titel_tk = st.query_params.get("t", "HWM")
if "titel_tk" not in st.session_state:          # offene Sitzungen von vor dem 16.11.2026
    st.session_state.titel_tk = (st.session_state.get("ticker") or st.query_params.get("t", "HWM")).strip().upper()
st.markdown(gestaltung.seite(gestaltung.marke(os.path.join(BILD, "logo.png")), oben=20, unten=16),
            unsafe_allow_html=True)                                      # Logo und Name (Micky 27.11.2026)
ansicht = st.radio("Ansicht", ansicht_liste, horizontal=True, key="ansicht")      # alle Seiten nebeneinander
if ansicht == "Titelseite":                     # das Titelfeld gehört zur Titelseite (Micky 16.11.2026) – der gewählte
    if "ticker" not in st.session_state:        # Titel bleibt erhalten, während eine andere Seite offen ist
        st.session_state.ticker = st.session_state.titel_tk
    feld, _ = st.columns([2, 10])
    with feld:
        st.text_input("Titel", max_chars=12, key="ticker")
    st.session_state.titel_tk = st.session_state.ticker.strip().upper()
ticker = st.session_state.titel_tk
st.query_params["t"] = ticker
st.query_params["seite"] = ansicht


@st.cache_data(ttl=3600, show_spinner=False)
def _gebaut(name, codestand, *args):
    """Fertig gebaute Seite für eine Stunde im Speicher: ein Wechsel zwischen Seiten, Titeln oder Zeitebenen, die
    schon einmal offen waren, braucht dann keine Rechnung mehr. codestand ändert sich mit jeder Code-Änderung, damit
    nach einer Änderung nie eine alte Seite gezeigt wird."""
    import analyse_seite
    import zonenseite
    return {"uebersicht": uebersicht.seite_uebersicht, "analyse": analyse_seite.seite_analyse,
            "zonen": zonenseite.seite_zonen}[name](*args)


def _fehler(e):
    st.markdown(f'<div style="max-width:1392px;margin:24px auto;padding:20px;background:{KARTE};'
                f'border:1px solid {RAND};border-radius:12px;color:{TEXT}">Die Seite ließ sich nicht bauen: '
                f'{e}</div>', unsafe_allow_html=True)


def _aktualisieren(tk):
    """Knopf „Kurse aktualisieren“ (als Rückruf, damit die Seite im selben Lauf schon mit den neuen Kursen gebaut
    wird): lädt den Titel samt laufender Tageskerze neu; gilt für diesen Titel, bis ein anderer gewählt wird."""
    st.session_state.laufend = (tk, time.time())


def _anker_neu(tk, ebene, platz, schluessel, kerzen_):
    """Eigener Anker (Micky 05.12.2026): die eingegebene Balkennummer als Zeitpunkt der Kerze speichern, 0 löscht."""
    import kanalchart
    import zonenseite
    nr = int(st.session_state.get(schluessel) or 0)
    zonenseite.anker_setzen(tk, ebene, platz, kanalchart.zeitpunkt(kerzen_, nr) if nr else None)


def _fenster(titel_):
    return (st.popover(titel_, use_container_width=True) if hasattr(st, "popover")   # ab Streamlit 1.31
            else st.expander(titel_))


def position_knopf(tk, teil=1):
    """„＋ Position 1/2“ / „● Position 1/2“: anlegen, Stopp nachziehen, schließen (bis Scalable verbunden ist, von Hand).
    Zwei eigenständige Positionen je Titel (Micky 29.11.2026, nie gemischt); Vorgabe aus dem Einstieg des Nachtlaufs mit
    Stopp 3 ATR und der Stückzahl aus dem Risiko je Trade (02.12.2026)."""
    p = depot.position(tk, teil)
    with _fenster(f"● Position {teil}" if p else f"＋ Position {teil}"):
        su = {}
        if not p:                                  # neue Position: Vorgabe aus dem Einstieg (02.12.2026)
            su = depot.aus_setup(tk, teil)
        with st.form(f"pos_{tk}_{teil}"):
            seite_ = st.radio("Seite", ["long", "short"], horizontal=True,
                              index=0 if (p or su).get("seite", "long") == "long" else 1)
            stueck = st.number_input("Stück (Vorgabe: 1 % Risiko bis zum Stopp)", min_value=0, step=1,
                                     value=int(p["stueck"]) if p else int(su.get("stueck") or 0))
            einstieg = st.number_input("Einstieg (Kurs des Titels)", min_value=0.0, format="%.2f",
                                       value=float((p or su).get("einstieg") or 0))
            stopp = st.number_input("Stopp (Kurs des Titels; Vorgabe: der Stopp des Setups)", min_value=0.0,
                                    format="%.2f", value=float((p or su).get("stopp") or 0))
            ko = (p or {}).get("ko") or {}
            schwelle = st.number_input("Knock-out-Schwelle (leer lassen bei Aktie)", min_value=0.0, format="%.2f",
                                       value=float(ko.get("schwelle") or 0))
            bezug = st.number_input("Bezugsverhältnis (z. B. 0,1)", min_value=0.0, format="%.3f",
                                    value=float(ko.get("bezug") or 0))
            if st.form_submit_button("Speichern", use_container_width=True):
                depot.setzen(tk, teil, seite=seite_, stueck=int(stueck),
                             einstieg=einstieg or None, stopp=stopp or None,
                             ko={"schwelle": schwelle, "bezug": bezug} if schwelle and bezug else None)
                st.rerun()
        if p:
            with st.form(f"zu_{tk}_{teil}"):
                aus = st.number_input("Ausstiegskurs (für deine Bilanz)", min_value=0.0,
                                      format="%.2f", value=0.0)
                if st.form_submit_button("Position schließen", use_container_width=True):
                    depot.schliessen(tk, aus or None, teil)
                    st.rerun()


def _tabelle(df, spalten, schluessel, hoehe, weg_von=None):
    """Tabelle mit Häkchen je Zeile (Micky 05.12.2026: „titel aus truppen übertragen können, auch aus kreuzungen“). Die
    Knöpfe stehen ÜBER der Tabelle (Micky: „ich kann ein häkchen setzen und dann?“): angekreuzte Titel mit einem Klick auf
    Watchlist ◆ oder Trade 🎯 – oder, mit weg_von, von dieser Liste nehmen. Jedes Häkchen lädt die Seite kurz neu
    (Streamlit rechnet nach jeder Auswahl neu)."""
    import rueckenwind_seite as rw
    alt = st.session_state.get(schluessel)
    auswahl = (alt.get("selection") if hasattr(alt, "get") else getattr(alt, "selection", None)) if alt else None
    reihen = (auswahl.get("rows") if hasattr(auswahl, "get") else getattr(auswahl, "rows", None)) if auswahl else None
    zeilen = [i for i in (reihen or []) if i < len(df)]
    tks = [tk for tk in (rw.ticker_aus_link(df.iloc[i]["Titel"]) for i in zeilen) if tk]
    if not tks:
        st.caption("☐ Häkchen links vor die Titel setzen – dann erscheinen hier die Knöpfe "
                   + (f"„Von {weg_von} nehmen“." if weg_von else "„Auf Watchlist ◆“ und „Auf Trade 🎯“."))
    elif weg_von:
        if st.button(f"Von {weg_von} nehmen: {', '.join(tks)}", key=f"{schluessel}_weg", type="primary"):
            for tk in tks:
                watchlists.setzen(tk, False, weg_von)
            st.toast(f"{len(tks)} Titel von {weg_von} genommen")
            st.rerun()
    else:
        a_, b_ = st.columns(2)
        for spalte, name in ((a_, watchlists.STANDARD), (b_, watchlists.TRADE)):
            with spalte:
                if st.button(f"Auf {name} {watchlists.ZEICHEN[name]}: {', '.join(tks)}", key=f"{schluessel}_{name}",
                             use_container_width=True, type="primary"):
                    neu = [tk for tk in tks if not watchlists.drin(tk, name)]
                    for tk in neu:
                        watchlists.setzen(tk, True, name)
                    st.toast(f"{len(neu)} Titel neu auf {name}" + (f", {len(tks) - len(neu)} standen schon darauf"
                                                                    if len(neu) < len(tks) else ""))
                    st.rerun()
    st.dataframe(df, hide_index=True, use_container_width=True, height=hoehe, column_config=spalten,
                 on_select="rerun", selection_mode="multi-row", key=schluessel)


def watchlists_verwalten():
    """Seite Kandidaten · Watchlist: Ticker einfügen (auch ganze Listen) je Liste (Watchlist ◆ und Trade 🎯, wie in TradingView).
    Herausnehmen über die Häkchen der Tabelle. Ein Titel auf keiner Liste mehr gilt als gelöscht (ohne Revier fällt er aus
    dem Abendlauf). Änderungen gehen täglich um 5:37 Uhr nach TradingView und zurück (geplante Aufgabe)."""
    w = watchlists.laden()
    for name in watchlists.LISTEN:
        drin, z = w[name], watchlists.ZEICHEN[name]
        with _fenster(f"{z} {name} ({len(drin)})"):
            st.caption(f"{len(drin)} Titel: " + ", ".join(drin[:60]) + (" …" if len(drin) > 60 else ""))
            with st.form(f"wl_verw_neu_{name}", clear_on_submit=True):
                text = st.text_area("Ticker hinzufügen", height=70, placeholder="z. B. NVDA, ANET, XETR:RHM – auch ganze "
                                    "Listen aus Finviz oder TradingView einfügen")
                if st.form_submit_button("Hinzufügen", use_container_width=True):
                    st.toast(f"{watchlists.einfuegen(text, name)} Titel neu auf {name}")
                    st.rerun()


sys.path.insert(0, os.path.join(HIER, "werkzeuge"))
import nachtlauf  # noqa: E402
import kontrolle  # noqa: E402
WACHE_SEKUNDEN = 600                       # Technik: der Datenstand wird höchstens alle 10 Minuten neu gelesen


@st.cache_resource(show_spinner=False)
def _schrank_fuellen(grenze):
    """Einmal je Programm- bzw. Depotstand: veraltete Titelseiten im Hintergrund neu ablegen (06.11.2026)."""
    try:
        return nachtlauf.seiten_lauf_starten()
    except Exception:  # noqa: BLE001
        return False


_schrank_fuellen(zonenseite.ablage_grenze())


def konto_knopf():
    """Übersicht: Konto und Risiko je Trade (Voreinstellung 1 %, auf Wunsch einstellbar)."""
    d = depot.laden()
    with _fenster("⚙ Konto und Risiko"):
        with st.form("konto"):
            konto = st.number_input("Tradingkonto (€)", min_value=0.0, step=1000.0, format="%.0f",
                                    value=float(d.get("konto") or 0))
            risiko = st.number_input("Risiko je Trade (% des Kontos)", min_value=0.1, max_value=5.0, step=0.25,
                                     format="%.2f", value=float(d.get("risiko_pct") or 1.0))
            if st.form_submit_button("Speichern", use_container_width=True):
                depot.einstellen(konto=konto, risiko_pct=risiko)
                st.rerun()


def depot_zeigen():
    """Seite Depot: Konto und Risiko und Positionen; für die gewählte Position der Chart der Position
    (Einstieg, Anfangsstopp, Stopp jetzt nach Livermore, Gefahrensignal), „Nach dem Kauf“, TradingView und Deep Dive."""
    import depotleiste
    _, k_ = st.columns([10, 2])
    with k_:
        konto_knopf()
    st.markdown(gestaltung.seite(depotleiste.leiste() + gestaltung.karte(depotleiste.kronleuchter_erklaerung()),
                                 oben=0, unten=12), unsafe_allow_html=True)   # Erklärung (Micky 04.12.2026)
    pos = {f'{p["ticker"]} · {p.get("teil") or 1}': (p["ticker"], p.get("teil") or 1) for p in depot.laden()["positionen"]}
    if not pos:
        return
    with st.container(key="depot_wahl"):
        tk, teil = pos[st.radio("Position", list(pos), horizontal=True, key="depot_tk")]
    p = depot.position(tk, teil)
    _, df = depotleiste._kurs(tk)                 # dieselben Kurse wie die Liste darüber
    if df is None or not len(df):
        st.warning(f"Keine Kurse für {tk}")
        return
    df.attrs["ticker"] = tk
    a_, b_, c_, _ = st.columns([2, 2, 2, 6])
    with a_:
        st.link_button("TradingView →", titel.tv_link(tk), use_container_width=True)
    with b_:
        st.link_button("Deep Dive →", f"?seite=Titelseite&t={tk}", use_container_width=True)
    with c_:
        position_knopf(tk, teil)
    if teil == 1 and not depot.position(tk, 2):  # Position 2 eigenständig, nie gemischt (Micky 29.11.2026)
        with _:
            position_knopf(tk, 2)
    try:                                          # derselbe Zonenchart wie die Titelseite, mit der Kantenkarte und
                                                  # den Linien der Position (Micky 26.11.2026)
        teile = zonenseite.abgelegt(tk) or _gebaut("zonen", _codestand(), tk)
        marken = depotleiste.positionsmarken(p, teile["r"]["df"])
        svg = zonenseite.chart(teile["r"], "Tag", (10, 20), position=marken.get("position"))
        kopf_ = zonenseite.lagebericht(teile["r"])
    except Exception as e:  # noqa: BLE001 – ohne Chart bleibt die Karte der Position
        svg, kopf_ = f'<p style="color:{TEXT_2}">Chart nicht gerechnet: {e}</p>', ""
    st.markdown(gestaltung.seite(gestaltung.karte(
        f'<div style="color:{TEXT_2};font-size:14px;margin-bottom:6px">Chart der Position · Livermores Kantenkarte · '
        f'GD10 orange, GD20 rosa · Einstieg blau, Anfangsstopp grau, Stopp jetzt rot (Kronleuchter-Exit 8 ATR)</div>' + kopf_ + svg,
        f"{tk} · Chart der Position") + depotleiste.titelkarte(tk, df), oben=0, unten=12), unsafe_allow_html=True)


def performance_zeigen():
    """Seite Performance: Eingaben (Start und Ziel, Woche eintragen) und die Seite aus
    performance_seite (Kurve gegen Zielpfad, Hochrechnung auf ein Jahr, Unterwasser, Bilanz)."""
    import datetime as dt
    import performance
    import performance_seite
    d = performance.laden()
    a_, b_, _ = st.columns([2, 2, 8])
    with a_:
        with _fenster("⚙ Start und Ziel"):
            with st.form("perf_start"):
                start = st.number_input("Startkapital (€)", min_value=0.0, step=100.0, format="%.2f",
                                        value=float(d.get("start") or 0))
                ziel = st.number_input("Ziel-Rendite je Woche (%)", min_value=-100.0, step=1.0, format="%.2f",
                                       value=float((d.get("ziel_woche") or 0) * 100))
                if st.form_submit_button("Speichern", use_container_width=True):
                    d["start"], d["ziel_woche"] = start or None, ziel / 100
                    performance.speichern(d)
                    st.rerun()
    with b_:
        with _fenster("＋ Woche eintragen"):
            with st.form("perf_woche"):
                heute = dt.date.today()
                letzter_fr = heute - dt.timedelta(days=(heute.weekday() - 4) % 7)
                tag = st.date_input("Freitag", value=letzter_fr, format="DD.MM.YYYY")
                wert = st.number_input("Depotwert (€)", min_value=0.0, step=10.0, format="%.2f")
                ein = st.number_input("Einzahlung (+) bzw. Auszahlung (−) in dieser Woche (€)", step=10.0, format="%.2f")
                if st.form_submit_button("Speichern", use_container_width=True) and wert:
                    performance.woche_setzen(tag.isoformat(), wert, ein)
                    st.rerun()
            if d["wochen"]:
                with st.form("perf_weg"):
                    weg = st.selectbox("Woche löschen", [w["datum"] for w in reversed(d["wochen"])])
                    if st.form_submit_button("Löschen", use_container_width=True):
                        performance.woche_loeschen(weg)
                        st.rerun()
    st.markdown(performance_seite.seite_performance(), unsafe_allow_html=True)


def _watch_umschalten(tk, name):
    auf = not watchlists.drin(tk, name)
    watchlists.setzen(tk, auf, name)
    st.toast(f"{tk} {'auf ' + name + ' gesetzt' if auf else 'von ' + name + ' genommen'}")


def watchlist_knopf(tk, name=watchlists.STANDARD, schluessel=""):
    """Ein Knopf je Liste: „☆ Watchlist“ / „★ Watchlist“, „☆ Trade“ / „🎯 Trade“. Klick setzt den Titel auf die Liste
    oder nimmt ihn herunter – steht er dann auf keiner Liste mehr und nicht im Revier, fällt er aus dem Abendlauf."""
    drin = watchlists.drin(tk, name)
    an = "🎯" if name == watchlists.TRADE else "★"
    st.button(f"{an if drin else '☆'} {name}", key=f"{schluessel}wl_{name}_{tk}",
              use_container_width=True, type="primary" if drin else "secondary", on_click=_watch_umschalten,
              args=(tk, name), help=f"Klick nimmt den Titel von {name}" if drin else f"Klick setzt den Titel auf {name}")


def _codestand(mit_watchlists=False):
    """Jüngste Änderungszeit der Programmdateien und der Datendateien, von denen die Seiten abhängen."""
    hier = os.path.dirname(os.path.abspath(__file__))
    code = max(os.path.getmtime(os.path.join(hier, d, f)) for d in ("kern", "oberflaeche")
               for f in os.listdir(os.path.join(hier, d)) if f.endswith(".py"))
    daten = [os.path.join(hier, "daten", "tv", "revier.csv")]
    daten += [depot.DATEI] + ([watchlists.DATEI] if mit_watchlists else [])   # Depot geändert: Seiten neu bauen;
    kreis = os.path.join(hier, "daten", "kreislauf")
    if os.path.isdir(kreis):                     # neuer Zirkel-Lauf (Hochs/Tiefs der Markt-Ampel): Seiten neu bauen
        daten += [os.path.join(kreis, f) for f in os.listdir(kreis) if f.endswith(".json")]
    return max([code] + [os.path.getmtime(x) for x in daten if os.path.exists(x)])


















def _schrank_text(alt):
    """Hinweis am Seitenende (10.11.2026: vorher zusätzlich ein langer Hinweis ganz oben nach jedem Update)."""
    if not alt:
        return "aus dem Schrank"
    return ("aus dem Schrank – vor der letzten Programmänderung gebaut; die Daten sind aktuell, die neue Ansicht "
            "kommt im Hintergrund")


def zeigen(name, *args):
    """Seite als HTML ausgeben. st.markdown statt st.html: st.html entfernt die Inhalte
    eingebetteter SVG-Grafiken (den Chart)."""
    try:
        ab = uebersicht.abgelegt() if name == "uebersicht" else None   # vom Abendlauf gebaut: sofort da
        if ab is not None and ("lage" not in ab[0] or "Grundtrend · die" not in ab[0]["lage"]):   # vor dem 03.12.2026: neu
            ab = None
        if ab is not None:
            html, alt = ab
            _QUELLE["text"] = _schrank_text(alt)
        else:
            t0 = time.time()
            with st.spinner("Lade und rechne …"):
                html = _gebaut(name, _codestand(), *args)
            _QUELLE["text"] = "frisch gerechnet" if time.time() - t0 > 0.5 else "aus dem Zwischenspeicher"
        if isinstance(html, dict):                   # Seite Lage
            st.markdown(html["lage"], unsafe_allow_html=True)
        else:
            st.markdown(html, unsafe_allow_html=True)
    except Exception as e:  # noqa: BLE001
        _fehler(e)


def _rueckenwind_stand():
    """Der Stand des Rückenwinds (Nachtlauf) oder None mit Hinweis."""
    import rueckenwind as rw_kern
    erg = rw_kern.laden()
    if not erg:
        st.markdown(gestaltung.seite("<p>Noch kein Stand – der Rückenwind wird im Nachtlauf gerechnet.</p>"), unsafe_allow_html=True)
    return erg


def _seitenkopf(titel, frage, erg):
    st.markdown(gestaltung.seite(
        f'<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;'
        f'border-bottom:1px solid {gestaltung.RAND};padding-bottom:12px">'
        f'<h1 style="margin:0;font-size:32px;font-weight:600">{titel} · {frage}</h1>'
        f'<span style="color:{gestaltung.TEXT_2};font-size:14px">Stand {erg["stand"][8:10]}.{erg["stand"][5:7]}.{erg["stand"][:4]}</span>'
        f'</div>', oben=8, unten=0), unsafe_allow_html=True)   # Layout


def _spalten(df):
    """Spalten der Tabellen auf der Seite Kandidaten: in allen Ansichten dieselben, mit denselben Breiten (21.12.2026)."""
    import rueckenwind_seite as rw
    sp = {n: st.column_config.TextColumn(n, width=rw.BREITE[n], help=rw.SPALTEN_HILFE.get(n)) for n in df.columns}
    sp["Titel"] = st.column_config.LinkColumn("Titel", display_text=rw.TITEL_TEXT, width=rw.BREITE["Titel"])
    sp["Rang"] = st.column_config.NumberColumn("Rang", width=rw.BREITE["Rang"], help=rw.SPALTEN_HILFE["Rang"], format="%d")
    if "20 Tage" in df.columns:                  # Mini-Kurve der letzten 20 Schlüsse (Micky 29.12.2026)
        sp["20 Tage"] = st.column_config.LineChartColumn("20 Tage", width=rw.BREITE["20 Tage"], help=rw.SPALTEN_HILFE["20 Tage"])
    return sp


def _filter_leeren(ansicht_):
    """Rückruf für „zurücksetzen“: alle Knöpfe des Zeichen-Filters dieser Ansicht leeren."""
    import rueckenwind_seite as rw
    for zeile_, *_ in rw.ZEICHEN_FILTER + (("Ohne", None, None),):
        st.session_state[f"zf_{ansicht_}_{zeile_}"] = []


def _zeichen_filter(ansicht_, dfs):
    """Filter nach Zeichen (Micky 28.12.2026: „können wir nicht generell nach symbolen filtern?“): ein zugeklappter Kasten
    je Ansicht, je Spaltengruppe eine Zeile mit den Zeichen, die in der Liste vorkommen (mit Zahl), mehrere mit „und“;
    „Ohne“ blendet Warnzeichen aus. Ändert keine Regel – nur, was angezeigt wird. → Filterfunktion für jede Tabelle."""
    import rueckenwind_seite as rw
    zahl_ = rw.zeichen_zaehlen(dfs)
    zeilen_ = [(z_, [(k, sp, m) for k, m in kn]) for z_, sp, kn in rw.ZEICHEN_FILTER]
    zeilen_.append(("Ohne", [(k, sp, m) for k, sp, m in rw.ZEICHEN_OHNE]))
    gewaehlt = {z_: st.session_state.get(f"zf_{ansicht_}_{z_}") or [] for z_, _ in zeilen_}
    status = " + ".join(k for z_, _ in zeilen_ if z_ != "Ohne" for k in gewaehlt[z_])
    status += (" · " if status and gewaehlt["Ohne"] else "") + ("ohne " + " ".join(gewaehlt["Ohne"]) if gewaehlt["Ohne"] else "")
    with st.expander("🔎 Filter nach Zeichen" + (f" · aktiv: {status}" if status else ""), expanded=False):
        for z_, knoepfe in zeilen_:
            da = [k for k, sp, _ in knoepfe if zahl_[(sp, k)] or k in gewaehlt[z_]]
            if not da:
                continue
            nach = {k: sp for k, sp, _ in knoepfe}
            st.pills("Ohne (ausblenden)" if z_ == "Ohne" else z_, da, selection_mode="multi", key=f"zf_{ansicht_}_{z_}",
                     format_func=lambda k, n=nach: f"{k} {zahl_[(n[k], k)]}")
        st.button("zurücksetzen", key=f"zf_{ansicht_}_weg", on_click=_filter_leeren, args=(ansicht_,))
    muss = [(sp, m) for z_, kn in zeilen_ if z_ != "Ohne" for k, sp, m in kn if k in gewaehlt[z_]]
    ohne = [(sp, m) for k, sp, m in zeilen_[-1][1] if k in gewaehlt["Ohne"]]
    return lambda df: rw.zeichen_filtern(df, muss, ohne), bool(muss or ohne)


def _von(df_f, df, aktiv):
    """Zahl im Kopf eines Abschnitts: „3 von 12“, wenn der Zeichen-Filter greift, sonst „12“."""
    return f"{len(df_f)} von {len(df)}" if aktiv else str(len(df))


def _abschnitt(name, df, schluessel, offen=True, weg_von=None, leer="heute keiner"):
    """Ein Abschnitt einer Ansicht: Klappe mit Zahl, darin die Tabelle mit Häkchen."""
    import rueckenwind_seite as rw
    with st.expander(name, expanded=offen):
        if len(df):
            _tabelle(df, _spalten(df), schluessel, min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND),
                     weg_von=weg_von)
        else:
            st.caption(leer)


def einstiege_zeigen(erg):
    """Ansicht Einstiege (Micky 03.12.2026: wo greife ich heute an?): alle E1–E9 nach Stufe, Short, an der 50er – seit
    21.12.2026 dieselbe Tabelle wie alle Ansichten (Spalte Grund = Plan), dazu das Vorwärts-Protokoll."""
    import rueckenwind_seite as rw
    teile = rw.einstiege_liste(erg)
    f_, an = _zeichen_filter("Einstiege", [df for *_, df in teile])
    for name, erkl, offen, df in teile:
        _abschnitt(f"{name} ({_von(f_(df), df, an)}) · {erkl}", f_(df), f"ein_{name}", offen=offen, leer="keiner")
    with st.expander("📓 Vorwärts-Protokoll der Einstiege – bestätigen neue Daten die Messung?"):
        st.markdown(rw.protokoll_block(), unsafe_allow_html=True)   # 02.12.2026


def powerplay_zeigen(erg):
    """Ansicht Powerplay (Micky 08.12.2026, einstieg51; seit 13.12.2026 vier Verstärker, einstieg66): die Titel der Spitzengruppe
    mit mindestens 3 von 4 Verstärkern (✚4h, ▲▲▲, 🚩, 🪶) und darunter, immer offen, die, die sich nähern (2 von 4,
    Micky 21.12.2026)."""
    import rueckenwind_seite as rw
    teile = rw.powerplay_liste(erg)
    st.markdown(rw.powerplay_kopf(teile), unsafe_allow_html=True)
    f_, an = _zeichen_filter("Powerplay", [df for _, df in teile])
    for name, df in teile:
        _abschnitt(f"{name} ({_von(f_(df), df, an)})", f_(df), f"pp_{name}")


def truppen_zeigen(erg):
    """Ansicht Rangliste (Micky 03.12.2026, neu geordnet 05.12.2026): wer hat Kraft und Geldfluss? Kacheln, dann die
    Rangordnung (Marktführer bis Nachzügler) mit Zeichen in jeder Spalte, ▲▲▲ als Auswahl."""
    import rueckenwind as rw_kern
    import rueckenwind_seite as rw
    with st.container(key="rueckenwind"):
        st.markdown(rw.kopf(erg), unsafe_allow_html=True)
        w1_, w2_ = st.columns([8, 2])               # Layout
        with w1_:
            wl_ = st.radio("Titel", ["Alle", "Watchlist ◆", "Trade 🎯", "▲▲▲"], horizontal=True, key="rw_auswahl")
        with w2_:                                   # Titel neu rechnen (Micky 22.11.2026): ohne neuen Download
            if st.button("↻ Titel neu rechnen", use_container_width=True,
                         help="Rechnet den Rückenwind aller Titel neu – mit den Kursen und Zahlen des letzten Nachtlaufs, "
                              "ohne neuen Download (einige Minuten)."):
                with st.spinner("Rechne den Rückenwind aller Titel neu …"):
                    rw_kern.rechnen(netz=False)
                st.rerun()
        teile = rw.liste(erg, nur=None if wl_ == "Alle" else wl_.split()[0])
        f_, an = _zeichen_filter("Rangliste", list(teile.values()))
        for name, df in teile.items():   # je Klasse ein Abschnitt
            _abschnitt(f"{name} ({_von(f_(df), df, an)})", f_(df), f"trp_{name}_{wl_}", offen=name in rw.ANGRIFF_OFFEN)


def kreuzungen_zeigen(erg):
    """Ansicht Kreuzungen (Micky 05.12.2026): wo kreuzen die Linien nach oben, und wo nähern sie sich? Je Kreuzung eine
    Klappe – seit 21.12.2026 zugeklappt, die Kopfzeile nennt die Zahl und davon die Spitzengruppe (nichts gefiltert). Nur
    Long, nur Gemessenes (einstieg31/40/42); die Kreuzungen nach unten tragen weder als Warnung noch als Short."""
    import rueckenwind as rw_kern
    import rueckenwind_seite as rw
    truppe = [f"{i} · {rw.KLASSEN[i - 1]}" for i in rw_kern.ANGRIFF_KLASSEN]
    teile = rw.kreuzungen_liste(erg)
    f_, an = _zeichen_filter("Kreuzungen", [df for *_, df in teile])
    for name, ebene, erkl, df_alle in teile:
        df = f_(df_alle)
        n_t = int(df["Klasse"].isin(truppe).sum()) if len(df) else 0
        with st.expander(f"{name} ({_von(df, df_alle, an)} · davon Spitzengruppe {n_t}) · {ebene}", expanded=False):
            st.caption(erkl)
            if len(df):
                _tabelle(df, _spalten(df), f"krz_{name}", min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND))
            else:
                st.caption("heute keiner")


def watchlist_zeigen(erg):
    """Ansicht Watchlist (Micky 05.12.2026): die beiden Listen Watchlist ◆ und Trade 🎯 mit denselben Spalten wie alle
    Ansichten; einfügen, mit Häkchen herausnehmen; Abgleich mit TradingView täglich 5:37 Uhr."""
    import rueckenwind_seite as rw
    st.markdown(rw.abgleich_zeile(), unsafe_allow_html=True)
    teile = {name: rw.watchlist_liste(erg, name) for name in watchlists.LISTEN}
    f_, an = _zeichen_filter("Watchlist", list(teile.values()))
    for name, df in teile.items():
        _abschnitt(f"{watchlists.ZEICHEN[name]} {name} ({_von(f_(df), df, an)})", f_(df), f"wlz_{name}", weg_von=name,
                   leer="noch leer – Titel in den anderen Ansichten ankreuzen oder unten einfügen")
    watchlists_verwalten()


def stroemung_zeigen():
    """Abschnitt „Wohin fließt das Geld?“ auf der Seite Lage (Micky 03.12.2026 eigene Seite Strömung, seit 21.12.2026 unter
    Hai-Radar und Spitzenreiter): Wetterkarte und Gruppen nach Geldfluss. Ebene Woche und Tag (RS und Geld der Gruppe)."""
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    st.markdown(gestaltung.seite(
        f'<h2 style="margin:0;font-size:24px;font-weight:600;border-bottom:1px solid {gestaltung.RAND};padding-bottom:8px">'
        f'Wohin fließt das Geld?</h2>', oben=8, unten=0), unsafe_allow_html=True)   # Layout
    art = st.radio("Gruppe", ["Sektor", "Branche", "Thema"], horizontal=True, key="rw_ebene", index=1)
    st.markdown(rw.wetterkarte(erg, art), unsafe_allow_html=True)
    with st.expander(f"Alle {'Sektoren' if art == 'Sektor' else 'Branchen' if art == 'Branche' else 'Themen'} "
                     f"nach Geldfluss"):
        df_g = rw.gruppen(erg, art)                # Micky 29.12.2026: Klick auf die Zahl der Titel zeigt die Titel
        st.caption("Klick auf die Zahl unter „Titel“ (oder eine andere Zelle der Zeile) zeigt die Titel der Gruppe darunter.")
        hilfe_ = {"Titel": st.column_config.NumberColumn("Titel", help="Klick zeigt die Titel der Gruppe")}
        try:                                       # Zellenwahl braucht ein neueres Streamlit – sonst die Zeile wählen
            ev_ = st.dataframe(df_g, hide_index=True, use_container_width=True, column_config=hilfe_,
                               on_select="rerun", selection_mode="single-cell", key=f"gruppen_{art}")
            zeilen_ = [c[0] for c in ev_.selection.get("cells", [])]
        except Exception:  # noqa: BLE001
            ev_ = st.dataframe(df_g, hide_index=True, use_container_width=True, column_config=hilfe_,
                               on_select="rerun", selection_mode="single-row", key=f"gruppen_z_{art}")
            zeilen_ = list(ev_.selection.get("rows", []))
        if zeilen_ and zeilen_[0] < len(df_g):
            name_ = df_g.iloc[zeilen_[0]][art]
            st.markdown(f"**{name_}** · {df_g.iloc[zeilen_[0]]['Titel']} Titel · Ebene Tag (RS-Rang, Tempo 4 Wochen)")
            st.markdown(rw.mitglieder_von(erg, art, name_), unsafe_allow_html=True)


def verbindungen_zeigen():
    """⚙ Verbindungen: Kanal fürs Handy (ntfy). Der API-Schlüssel und der Strategen-Call sind seit 03.12.2026 entfernt
    (Micky: „Strategen-Call entfernen“) – die App ruft kein Modell mehr auf."""
    import meldung
    with st.expander("⚙ Verbindungen · Handy"):
        st.markdown("**Handy:** Jeden Morgen kommen über die kostenlose App **ntfy** alle Einstiege (🟢 und 🟡 einzeln, ⚪ gezählt, Short alle; lange Meldungen in Teilen), "
                    "dazu Warnungen, wenn der Nachtlauf scheitert. "
                    "In ntfy auf **+** tippen und diesen Kanal eintragen (Server bleibt ntfy.sh):")
        st.code(meldung.kanal(), language=None)
        if st.button("Testmeldung senden", key="ntfy_test"):
            if meldung.senden("Test – die Leitung steht.", "MARAGA INVESTMENT APP", False, "Setups"):
                st.success("Gesendet.")
            else:
                st.error("Senden ging nicht – der Server erreicht ntfy.sh nicht.")


























@st.cache_data(ttl=WACHE_SEKUNDEN, show_spinner=False)
def _wache_jetzt():
    """Datenstand jedes Teils, live aus den Dateien (kontrolle.wache), höchstens WACHE_SEKUNDEN alt."""
    return kontrolle.wache()


def datenstand_zeigen(nur_warnung=False):
    """Datenstand-Wache (12.11.2026): eine Zeile oben – mit welchem Handelstag die App rechnet; rot, wenn Teile der
    App verschiedene Tage haben. Seit 29.12.2026 (Datenwache, Micky: „unsere app ist auf den korrekten datenstand
    angewiesen“) auf jeder Seite ein deutlicher Kasten ⏳, solange der Stand nicht grün ist: welcher Teil wie alt ist
    und was er betrifft. nur_warnung=True: die grüne Zeile weglassen (Seiten außer der Titelseite)."""
    try:
        ds_ = _wache_jetzt()                      # live statt aus dem Protokoll (29.12.2026): eine behobene Quelle
        ampel, text = nachtlauf.datenstand_zeile(ds_)     # wird sofort grün, nicht erst nach dem nächsten Nachtlauf
    except Exception as e:  # noqa: BLE001
        ds_, ampel, text = None, "grau", f"Datenstand nicht lesbar: {e}"
    farbe = {"grün": gestaltung.GRUEN, "rot": gestaltung.ROT, "gelb": gestaltung.GELB}.get(ampel, gestaltung.GRAU)
    if ampel != "grün":
        import pandas as pd
        try:
            alt_ = nachtlauf.datenstand_alt(ds_)
        except Exception:  # noqa: BLE001
            alt_ = []
        zeilen_ = "".join(f'<div>⏳ <b>{gestaltung.t(k)}</b> – {"fehlt" if not v else "Stand " + pd.Timestamp(v).strftime("%d.%m.")}'
                          f' · betrifft {gestaltung.t(kontrolle.WOFUER.get(k, ""))}</div>' for k, v in alt_)
        st.markdown(f'<div style="border:1px solid {farbe};border-left:5px solid {farbe};border-radius:8px;padding:8px 12px;'
                    f'margin:2px 0 8px;font-size:14px;color:{TEXT_2}"><b style="color:{farbe}">⏳ Daten nicht aktuell</b> · '
                    f'{text}{zeilen_}<div style="font-size:12.5px;margin-top:2px">Zeichen aus diesen Teilen gelten für den '
                    f'genannten Tag, nicht für heute. Gründe und alle Quellen: Seite <a href="?seite=Kontrolle" '
                    f'target="_self">Kontrolle</a>.</div></div>', unsafe_allow_html=True)
        return
    if nur_warnung:
        return
    hilfe = "Geprüft wird, mit welchem Handelstag jeder Teil rechnet: " + " · ".join(
        f"{q['teil']} ({q['wofuer']})" for q in kontrolle.QUELLEN if q["wache"])
    st.markdown(f'<div title="{gestaltung.t(hilfe)}" style="font-size:13px;color:{TEXT_2};margin:2px 0 6px">'
                f'<span style="color:{farbe}">●</span> {text} <span style="color:{gestaltung.TEXT_3}">ⓘ</span></div>',
                unsafe_allow_html=True)


if ansicht != "Titelseite":                    # Datenwache (29.12.2026): ⏳ auf jeder Seite, solange nicht grün
    datenstand_zeigen(nur_warnung=True)
if ansicht == "Lage":                          # Hai-Radar und Spitzenreiter, darunter die Strömung (21.12.2026)
    zeigen("uebersicht")
    try:
        stroemung_zeigen()
    except Exception as e:  # noqa: BLE001
        _fehler(e)
elif ansicht == "Kandidaten":                  # eine Seite, fünf Ansichten (Micky 21.12.2026)
    import rueckenwind_seite as rw_s
    erg_k = _rueckenwind_stand()
    if erg_k:
        try:                                   # Runde 2 (21.12.2026): ein Kopf, eine Marktphase, Zahlen im Umschalter
            _seitenkopf("Kandidaten", "Wen greife ich an?", erg_k)
            st.markdown(rw_s.markt_banner() + rw_s.schub_banner(), unsafe_allow_html=True)
            zahl_k = rw_s.zaehler(erg_k)
            if "kandidaten" in st.session_state and st.session_state.kandidaten not in KANDIDATEN:   # alter Name im Speicher
                st.session_state.kandidaten = ALTE_ANSICHTEN.get(st.session_state.kandidaten, "Powerplay")
            with st.container(key="kandidaten_wahl"):
                wahl = st.segmented_control("Ansicht", KANDIDATEN, key="kandidaten",
                                            default=None if "kandidaten" in st.session_state else "Powerplay",
                                            format_func=lambda v: f"{v} {zahl_k.get(v, '')}".strip(),
                                            label_visibility="collapsed") or "Powerplay"
            st.markdown(rw_s.ansicht_zeile(wahl), unsafe_allow_html=True)
            {"Powerplay": powerplay_zeigen, "Einstiege": einstiege_zeigen, "Rangliste": truppen_zeigen,
             "Kreuzungen": kreuzungen_zeigen, "Watchlist": watchlist_zeigen}[wahl](erg_k)
            with st.expander("📖 Zeichenerklärung – was jedes Zeichen heißt, wie es gemessen abschneidet und wie die "
                             "Ansichten zu lesen sind"):
                st.markdown(rw_s.erklaerung_html() + rw_s.ansichten_html(), unsafe_allow_html=True)
        except Exception as e:  # noqa: BLE001
            _fehler(e)
elif ansicht == "Depot":                       # Depot (16.11.2026): Konto, Positionen, Chart der Position
    try:
        depot_zeigen()
    except Exception as e:  # noqa: BLE001
        _fehler(e)
elif ansicht == "Performance":                 # Performance (16.11.2026): Kurve, Hochrechnung, Unterwasser, Bilanz
    try:
        performance_zeigen()
    except Exception as e:  # noqa: BLE001
        _fehler(e)
elif ansicht == "Kontrolle":                   # Kontrollzentrum der Daten (Micky 29.12.2026)
    import kontrolle_seite
    kontrolle_seite.zeigen()
elif ansicht == "System":                      # die ganze Karte unseres Systems (Micky 27.11.2026)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oberflaeche", "systemkarte.html"),
              encoding="utf-8") as f_:
        import einstieg
        import rueckenwind_seite
        st.markdown(einstieg.platzhalter(f_.read().split("\n", 1)[1]).replace("{{ZEICHEN_DER_LISTE}}", rueckenwind_seite.erklaerung_karten()),
                    unsafe_allow_html=True)   # erste Zeile = Hinweis für die Pflege; Abschnitt 5 aus der ERKLAERUNG
    import depotleiste
    st.markdown(gestaltung.seite(gestaltung.karte(depotleiste.kronleuchter_erklaerung()), oben=0, unten=12),
                unsafe_allow_html=True)                # Kronleuchter-Exit erklärt (Micky 04.12.2026)
    verbindungen_zeigen()                      # Handy (vorher unten auf Rückenwind)
    with st.expander("🔎 Prüfung: Seite Kandidaten · Kreuzungen gegen den Chart"):   # Micky 07.12.2026
        st.caption("Zeichnet für jeden Titel der Seite Kandidaten · Kreuzungen den Chart wie auf der Titelseite und vergleicht dessen "
                   "Marken (✚ mit Datum, ↗, ▲ E1) mit der Angabe der Liste. Dauert einige Minuten.")
        if st.button("Prüfung starten", key="pruefung_kreuzungen"):
            import pruefung
            erg_ = _rueckenwind_stand()
            balken = st.progress(0.0, text="…")
            import pandas as pd
            ergebnis = pd.DataFrame(pruefung.pruefen(erg_, lambda a_, t_: balken.progress(min(a_, 1.0), text=t_)))
            st.session_state["pruefung_kreuzungen_erg"] = ergebnis
        ergebnis = st.session_state.get("pruefung_kreuzungen_erg")
        if ergebnis is not None and len(ergebnis):
            zus = ergebnis.groupby("Abschnitt", sort=False)["passt"].agg(geprüft="size", passt=lambda x: int((x == "✓").sum()))
            st.dataframe(zus, use_container_width=True)
            falsch = ergebnis[ergebnis["passt"] == "✗"]
            st.markdown(f"**Abweichungen: {len(falsch)} von {len(ergebnis)}**")
            if len(falsch):
                st.dataframe(falsch, use_container_width=True, hide_index=True)
    with st.expander("🔎 Prüfung: alle Titel – Liste gegen Chart"):        # Micky 08.12.2026
        st.caption("Für jeden Titel die Zeile, wie sie in den Listen steht (Einstieg, Lage, Warnung, Überdehnung, RS), "
                   "gegen die Marken seines Charts und die Skizze darunter; dazu die Skizze in sich. Dauert etwa eine Stunde.")
        if st.button("Prüfung starten", key="pruefung_alle"):
            import pandas as pd
            import pruefung
            balken = st.progress(0.0, text="…")
            abw, n_ = pruefung.pruefen_alle(_rueckenwind_stand(), lambda a_, t_: balken.progress(min(a_, 1.0), text=t_))
            st.session_state["pruefung_alle_erg"] = (pd.DataFrame(abw, columns=["Titel", "Spalte", "Liste", "Chart"]), n_)
        if st.session_state.get("pruefung_alle_erg"):
            abw, n_ = st.session_state["pruefung_alle_erg"]
            st.markdown(f"**{n_} Titel geprüft · Abweichungen: {len(abw)}**")
            if len(abw):
                st.dataframe(abw.groupby("Spalte").size().rename("Anzahl"), use_container_width=True)
                st.dataframe(abw, use_container_width=True, hide_index=True)
elif ticker:                                  # Titelseite des schlanken Cockpits (Micky 21.11.2026): Zonen, Phasen
    datenstand_zeigen()                       # und Strömung auf drei Ebenen, darunter der Zonenchart
    lauf = st.session_state.get("laufend")
    args = (ticker, True, lauf[1]) if lauf and lauf[0] == ticker else (ticker,)
    try:
        t0 = time.time()
        teile = zonenseite.abgelegt(ticker) if not lauf else None   # vom Nachtlauf vorgebaut: sofort da
        if teile is not None:
            _QUELLE["text"] = "aus dem Schrank"
        else:
            with st.spinner("Lade und rechne …"):
                teile = _gebaut("zonen", _codestand(), *args)
            _QUELLE["text"] = "frisch gerechnet" if time.time() - t0 > 0.5 else "aus dem Zwischenspeicher"
        st.markdown(teile["kopf"], unsafe_allow_html=True)
        import zonen
        import zonenseite
        k0, k1, k2, k3, k4 = st.columns([4, 2, 2, 2, 2])
        with k0:
            ebene = st.radio("Ebene", list(zonen.EBENEN), index=1, horizontal=True, key="zonen_ebene")
        with k1:
            st.button("↻ Kurse aktualisieren", use_container_width=True, on_click=_aktualisieren, args=(ticker,))
        with k2:
            st.link_button("TradingView ↗", titel.tv_link(ticker), use_container_width=True)
        with k3:
            watchlist_knopf(ticker)
        with k4:
            watchlist_knopf(ticker, watchlists.TRADE)
        import kanalchart
        g0, *g_anker = st.columns([2, 1, 1, 1])
        with g0:                                 # 10er und 20er nach Wahl (Micky 05.12.2026), in Kerzen der Ebene
            gd = st.pills("Durchschnitte", list(kanalchart.TAG_GD), selection_mode="multi", default=[],
                          format_func=lambda g: f"{g}er", key="zonen_gd_tag") or []
        kerzen_ = kanalchart.kerzen(teile["r"]["ebenen"][ebene])   # eigene Anker (Micky 05.12.2026), je Titel und Ebene
        for platz, (spalte, ab) in enumerate(zip(g_anker, zonenseite.anker_laden(ticker, ebene))):
            nr_jetzt = kanalchart.nummer(kerzen_, ab)
            schluessel = f"anker_{ticker}_{ebene}_{platz}_{nr_jetzt}"  # Technik: neue Kerze → neues Feld, Anker bleibt
            with spalte:
                st.number_input(f"{kanalchart.ANKER_NAMEN[platz]} · Balken", min_value=0, max_value=len(kerzen_),
                                step=1, value=nr_jetzt, key=schluessel, on_change=_anker_neu,
                                args=(ticker, ebene, platz, schluessel, kerzen_),
                                help="Fahre mit der Maus über die Kerze: der Hinweis zeigt die Balkennummer (1 = letzte "
                                     "Kerze). 0 = kein Anker. AVWAP 1 und 2 zusammen bilden die Zange; das Profil gilt "
                                     "ab dem Anker bis heute. Dein Werkzeug, Lesekarte: die App leitet daraus kein "
                                     "Zeichen ab (AVWAP gemessen ohne Edge, einstieg23).")
        bild_ = zonenseite.chart(teile["r"], ebene, sorted(gd))   # Runde 3 (Micky 29.12.2026): Chart, darunter
        st.markdown(gestaltung.seite(gestaltung.karte(bild_ + teile.get("karten", "")),   # Wie nah? und Plan
                                     oben=0, unten=12), unsafe_allow_html=True)
        st.caption("Kurse dividendenbereinigt (wie alle Messungen): Linien liegen bei Titeln mit Dividende etwas "
                   "tiefer als in TradingView, das nur Splits bereinigt – beim SPY rund 0,3 % an der 200er.")
        for kopf_, teil_ in (("🧭 Wo stehe ich? · im Detail (Tag)", "wo"),       # alles Bisherige aufklappbar
                             ("📈 Vier Ebenen · Woche, Tag, 4 Stunden, Stunde (Livermores Notizbuch)", "ebenen"),
                             ("🔔 Beobachten · Alarmlinien der Einstiege (Tag)", "beobachten"),
                             ("💪 Story und Strömung · Kraft, Geldfluss, Zirkel (Tag, Woche)", "story")):
            if teile.get(teil_):
                with st.expander(kopf_):
                    st.markdown(gestaltung.seite(teile[teil_], oben=0, unten=0), unsafe_allow_html=True)
        nb_tab = zonenseite.notizbuch_tabelle(teile["r"])  # Livermores Notizbuch (Micky 25.11.2026)
        if nb_tab is not None:
            with st.expander("📒 Livermores Notizbuch (Market Key) – die letzten Einträge"):
                st.caption("Wie im Buch (1940): Trendspalten in Tinte, die übrigen in Bleistift; ═ = Pivotal Point. "
                           "Schwung 2 ATR, Bestätigung 1 ATR.")
                st.dataframe(nb_tab, hide_index=True, use_container_width=True)
    except Exception as e:  # noqa: BLE001
        _fehler(e)
    if st.toggle("🔬 Tiefenanalyse zeigen (Geschäft, Zahlen, Bewertung – eigene Rechnung, dauert etwas)",
                 key=f"tiefe_{ticker}"):          # vorher eigene Seite Analyse (Micky 21.11.2026), seit 21.12.2026 hier
        try:
            with st.spinner("Lade und rechne die Tiefenanalyse …"):
                st.markdown(_gebaut("analyse", _codestand(), ticker), unsafe_allow_html=True)
        except Exception as e:  # noqa: BLE001
            _fehler(e)


st.caption(f"⏱ Seite in {time.time() - _T0:.1f} s" + (f" · {_QUELLE['text']}" if _QUELLE["text"] else ""))
