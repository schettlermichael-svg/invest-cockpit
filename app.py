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
div[data-testid="stHorizontalBlock"] {{max-width:1392px; margin:0 auto; padding:0 24px; align-items:end}}
div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"] {{padding:0; max-width:none; align-items:center}}
[class*="st-key-rueckenwind"] [data-testid="stExpander"], [class*="st-key-rueckenwind"] [data-testid="stHorizontalBlock"],
[class*="st-key-rueckenwind"] [data-testid="stRadio"] {{max-width:1392px; margin:0 auto; padding:0 24px}}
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

ansicht_liste = ["Lage", "Kandidaten", "Titelseite", "Depot", "Performance", "System"]
# Micky 21.12.2026: „die app entrümpeln … ganz klar und übersichtlich, so dass diese fast intuitiv verstanden und bedient
# werden kann“ – sechs Seiten statt zwölf, je eine Frage: Lage (darf ich angreifen? mit der Strömung), Kandidaten (wen
# greife ich an? Powerplay · Einstiege · Kreuzungen · Truppen · Watchlist), Titelseite (wie greife ich an? mit der
# Tiefenanalyse zum Aufklappen), Depot, Performance (bleibt eigene Seite, Micky gewählt), System.
KANDIDATEN = ["Powerplay", "Einstiege", "Kreuzungen", "Truppen", "Watchlist"]   # Ansichten der Seite Kandidaten
# Micky 03.12.2026: Rückenwind war „extrem unübersichtlich“ – je Frage eine Seite (Lage · Einstiege · Truppen · Strömung),
# jede Information genau einmal. Vorher: Rückenwind = Lagezentrum; Depot und
# Performance seit 16.11.2026; die Übersicht ist seit 10.11.2026 Teil von Rückenwind; der Konferenzraum wurde am 13.11.2026
# abgebaut, die Seite Setups am 21.11.2026 (Micky: Auswahl und Chart statt Setup-Listen)
# System (Micky 27.11.2026): die ganze Karte unseres Systems (oberflaeche/systemkarte.html)
ALTE_SEITEN = {"Übersicht": "Lage", "Konferenzraum": "Lage", "Setups": "Kandidaten", "Rückenwind": "Kandidaten",
               "Strömung": "Lage", "Analyse": "Titelseite", **{k: "Kandidaten" for k in KANDIDATEN}}   # alte Lesezeichen
START = "Lage"                                   # die erste Seite (Micky 09.12.2026: Lage zuerst, dann Powerplay)
# Startwerte einmal aus der Adresszeile übernehmen; danach führt Streamlit den Zustand selbst.
# (Ein index= aus der Adresszeile bei jedem Lauf legte das Bedienelement neu an – dann brauchte
# ein Wechsel zwei Klicks.)
if "ansicht" not in st.session_state:
    alt_ = st.query_params.get("seite", START)
    if alt_ in KANDIDATEN:                       # altes Lesezeichen einer Liste: gleich die richtige Ansicht
        st.session_state.kandidaten = alt_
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
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)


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
    try:                                          # derselbe Zonenchart wie die Titelseite, mit der Frontkarte und
                                                  # den Linien der Position (Micky 26.11.2026)
        teile = zonenseite.abgelegt(tk) or _gebaut("zonen", _codestand(), tk)
        marken = depotleiste.positionsmarken(p, teile["r"]["df"])
        svg = zonenseite.chart(teile["r"], "Tag", (10, 20), position=marken.get("position"))
        kopf_ = zonenseite.lagebericht(teile["r"])
    except Exception as e:  # noqa: BLE001 – ohne Chart bleibt die Karte der Position
        svg, kopf_ = f'<p style="color:{TEXT_2}">Chart nicht gerechnet: {e}</p>', ""
    st.markdown(gestaltung.seite(gestaltung.karte(
        f'<div style="color:{TEXT_2};font-size:14px;margin-bottom:6px">Chart der Position · Livermores Frontkarte · '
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
        if ab is not None and ("lage" not in ab[0] or "Gelände · die" not in ab[0]["lage"]):   # vor dem 03.12.2026: neu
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
        f'<span style="color:{gestaltung.TEXT_2};font-size:14px">Stand {erg["stand"][8:10]}.{erg["stand"][5:7]}.{erg["stand"][:4]} · Ebene Tag</span>'
        f'</div>', oben=8, unten=0), unsafe_allow_html=True)   # Layout


def einstiege_zeigen():
    """Seite „Einstiege“ (Micky 03.12.2026): wo greife ich heute an? Alle E1–E5 nach Stufe, Short, an der 50er, Protokoll."""
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    _seitenkopf("Einstiege", "Wo greife ich heute an?", erg)
    st.markdown(rw.markt_banner() + rw.schub_banner(), unsafe_allow_html=True)
    st.markdown(rw.einstiege_block(erg), unsafe_allow_html=True)
    st.markdown(rw.an50_block(erg), unsafe_allow_html=True)
    with st.expander("📓 Vorwärts-Protokoll der Einstiege – bestätigen neue Daten die Messung?"):
        st.markdown(rw.protokoll_block(), unsafe_allow_html=True)   # 02.12.2026


def powerplay_zeigen():
    """Seite „Powerplay“ (Micky 08.12.2026, einstieg51; seit 13.12.2026 vier Verstärker, einstieg66): die Titel der Truppe
    mit mindestens 3 von 4 Verstärkern (✚4h, ▲▲▲, 🚩, 🪶) und die, die sich nähern (2 von 4)."""
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    _seitenkopf("Powerplay", "Wo kommt alles zusammen?", erg)
    teile = rw.powerplay_liste(erg)
    st.markdown(rw.powerplay_kopf(teile), unsafe_allow_html=True)
    spalten = {n: st.column_config.TextColumn(n, width=rw.POWER_BREITE[n], help=rw.SPALTEN_HILFE.get(n))
               for n in rw.POWER_SPALTEN}
    spalten["Titel"] = st.column_config.LinkColumn("Titel", display_text=rw.TITEL_TEXT, width=rw.POWER_BREITE["Titel"])
    spalten["Rang"] = st.column_config.NumberColumn("Rang", width=rw.POWER_BREITE["Rang"], help=rw.SPALTEN_HILFE["Rang"],
                                                    format="%d")
    for name, df in teile:
        with st.expander(f"{name} ({len(df)})", expanded=True):
            if len(df):
                _tabelle(df, {k: v for k, v in spalten.items() if k in df.columns}, f"pp_{name}",
                         min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND))
            else:
                st.caption("heute keiner")
    with st.expander("📖 Zeichenerklärung – was jedes Zeichen heißt und wie es gemessen abschneidet"):
        st.markdown(rw.erklaerung_html(), unsafe_allow_html=True)


def truppen_zeigen():
    """Seite „Truppen“ (Micky 03.12.2026, neu geordnet 05.12.2026): wer hat Kraft und Nachschub? Kacheln, dann nur die
    Schlachtordnung (Garde bis Rückzug) mit Zeichen in jeder Spalte, ▲▲▲ als Auswahl und die Zeichenerklärung."""
    import rueckenwind as rw_kern
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    _seitenkopf("Truppen", "Wer hat Kraft und Nachschub?", erg)
    with st.container(key="rueckenwind"):
        st.markdown(rw.kopf(erg, titel=False), unsafe_allow_html=True)
        st.markdown(gestaltung.seite("<h3 style='margin:0'>Alle Titel in der Schlachtordnung</h3>"
                                     f"<p style='color:{gestaltung.TEXT_2};font-size:14px;margin:6px 0 0'>Schlachtordnung aus "
                                     f"Front (Truppe vorne: ⭐, ⚡ RS-Tempo, 🚀 oder RS-Rang ≥ {_s('rang')}) und Nachschub (💰 Geld der Branche), "
                                     "gemessen 30.11.2026: 1 Garde = vorne, 💰 grün · 2 Angriff = vorne mit 💰 gelb oder RS-Linie "
                                     "steigt mit 💰 grün · 3 🐺 Einzelkämpfer = vorne, 💰 rot · 4 Vorhut = RS-Linie steigt, 💰 gelb "
                                     "oder rot · 5 Rückzug = Linie dreht nach unten oder fällt. In der Klasse: wer heute einen "
                                     "Einstieg hat (nach Stufe), dann ▲▲▲, dann Rang. Alle Titel, nichts gefiltert. Jede Spalte zeigt "
                                     "nur Zeichen, leer heißt nichts – die Zeichenerklärung steht darunter; Sektor, Branche, "
                                     "Thema und die Zahlen im Einzelnen stehen auf der Titelseite – Titel anklicken."
                                     "</p>", oben=8, unten=0), unsafe_allow_html=True)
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
        with st.expander("📖 Zeichenerklärung – was jedes Zeichen heißt und wie es gemessen abschneidet"):
            st.markdown(rw.erklaerung_html(), unsafe_allow_html=True)   # Micky 05.12.2026
        teile = rw.liste(erg, nur=None if wl_ == "Alle" else wl_.split()[0])
        spalten = {n: st.column_config.TextColumn(n, width=rw.BREITE[n], help=rw.SPALTEN_HILFE.get(n))
                   for n in rw.SPALTEN}
        spalten["Rang"] = st.column_config.NumberColumn("Rang", width=rw.BREITE["Rang"], help=rw.SPALTEN_HILFE["Rang"],
                                                        format="%d")
        spalten["Titel"] = st.column_config.LinkColumn("Titel", display_text=rw.TITEL_TEXT, width=rw.BREITE["Titel"])
        for name, df in teile.items():   # je Klasse ein Abschnitt (Micky 23.11.2026), Garde und Angriff offen
            with st.expander(f"{name} ({len(df)})", expanded=name in rw.ANGRIFF_OFFEN):
                _tabelle(df, spalten, f"trp_{name}_{wl_}",
                         min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND))


def kreuzungen_zeigen():
    """Seite „Kreuzungen“ (Micky 05.12.2026): wo kreuzen die Linien nach oben, und wo nähern sie sich? Kacheln je
    Kreuzung, dann je Kreuzung eine Tabelle mit denselben Zeichen wie auf der Seite Kandidaten · Truppen. Nur Long, nur Gemessenes
    (einstieg31/40/42); die Kreuzungen nach unten tragen weder als Warnung noch als Short (einstieg42/43)."""
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    _seitenkopf("Kreuzungen", "Wo kreuzen die Linien?", erg)
    teile = rw.kreuzungen_liste(erg)
    st.markdown(rw.kreuz_kacheln(teile), unsafe_allow_html=True)
    with st.expander("📖 Zeichenerklärung – was jedes Zeichen heißt und wie es gemessen abschneidet"):
        st.markdown(rw.erklaerung_html(), unsafe_allow_html=True)
    spalten = {n: st.column_config.TextColumn(n, width=rw.KREUZ_BREITE[n], help=rw.SPALTEN_HILFE.get(n))
               for n in rw.KREUZ_SPALTEN}
    spalten["Titel"] = st.column_config.LinkColumn("Titel", display_text=rw.TITEL_TEXT, width=rw.KREUZ_BREITE["Titel"])
    spalten["Rang"] = st.column_config.NumberColumn("Rang", width=rw.KREUZ_BREITE["Rang"], help=rw.SPALTEN_HILFE["Rang"],
                                                    format="%d")
    for name, ebene, erkl, df in teile:
        with st.expander(f"{name} ({len(df)}) · {ebene}", expanded=bool(len(df))):
            st.caption(erkl)
            if len(df):
                _tabelle(df, {k: v for k, v in spalten.items() if k in df.columns}, f"krz_{name}",
                         min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND))
            else:
                st.caption("heute keiner")


def watchlist_zeigen():
    """Seite „Watchlist“ (Micky 05.12.2026): die beiden Listen Watchlist ◆ und Trade 🎯 mit denselben Zeichen wie die
    Seite Kandidaten · Truppen, dazu die Klasse; einfügen, mit Häkchen herausnehmen; Abgleich mit TradingView täglich 5:37 Uhr."""
    import rueckenwind_seite as rw
    erg = _rueckenwind_stand()
    if not erg:
        return
    _seitenkopf("Watchlist", "Was beobachte ich?", erg)
    st.markdown(rw.abgleich_zeile(), unsafe_allow_html=True)
    spalten = {n: st.column_config.TextColumn(n, width=rw.KREUZ_BREITE[n], help=rw.SPALTEN_HILFE.get(n))
               for n in rw.WATCH_SPALTEN}
    spalten["Titel"] = st.column_config.LinkColumn("Titel", display_text=rw.TITEL_TEXT, width=rw.KREUZ_BREITE["Titel"])
    spalten["Rang"] = st.column_config.NumberColumn("Rang", width=rw.KREUZ_BREITE["Rang"], help=rw.SPALTEN_HILFE["Rang"],
                                                    format="%d")
    with st.expander("📖 Zeichenerklärung – was jedes Zeichen heißt und wie es gemessen abschneidet"):
        st.markdown(rw.erklaerung_html(), unsafe_allow_html=True)
    for name in watchlists.LISTEN:
        df = rw.watchlist_liste(erg, name)
        with st.expander(f"{watchlists.ZEICHEN[name]} {name} ({len(df)})", expanded=True):
            if len(df):
                _tabelle(df, spalten, f"wlz_{name}", min(rw.TABELLE_HOEHE, rw.TABELLE_ZEILE * (len(df) + 1) + rw.TABELLE_RAND),
                         weg_von=name)
            else:
                st.caption("noch leer – Titel auf den Ansichten Truppen und Kreuzungen der Seite Kandidaten ankreuzen oder unten einfügen")
    watchlists_verwalten()


def stroemung_zeigen():
    """Abschnitt „Wohin fließt das Geld?“ auf der Seite Lage (Micky 03.12.2026 eigene Seite Strömung, seit 21.12.2026 unter
    Hai-Radar und Anführer): Wetterkarte und Gruppen nach Geldfluss. Ebene Woche und Tag (RS und Geld der Gruppe)."""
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
        st.dataframe(rw.gruppen(erg, art), hide_index=True, use_container_width=True)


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


























def datenstand_zeigen():
    """Datenstand-Wache (12.11.2026): eine Zeile oben – mit welchem Handelstag die App rechnet; rot, wenn Teile der
    App verschiedene Tage haben."""
    try:
        ampel, text = nachtlauf.datenstand_zeile()
    except Exception as e:  # noqa: BLE001
        ampel, text = "grau", f"Datenstand nicht lesbar: {e}"
    farbe = {"grün": gestaltung.GRUEN, "rot": gestaltung.ROT, "gelb": gestaltung.GELB}.get(ampel, gestaltung.GRAU)
    hilfe = "Geprüft wird, mit welchem Handelstag jeder Teil rechnet: " + " · ".join(
        f"{k} ({v})" for k, v in nachtlauf.QUELLEN_DATENSTAND.items())
    st.markdown(f'<div title="{gestaltung.t(hilfe)}" style="font-size:13px;color:{TEXT_2};margin:2px 0 6px">'
                f'<span style="color:{farbe}">●</span> {text} <span style="color:{gestaltung.TEXT_3}">ⓘ</span></div>',
                unsafe_allow_html=True)


if ansicht == "Lage":                          # Hai-Radar und Anführer, darunter die Strömung (21.12.2026)
    zeigen("uebersicht")
    try:
        stroemung_zeigen()
    except Exception as e:  # noqa: BLE001
        _fehler(e)
elif ansicht == "Kandidaten":                  # eine Seite, fünf Ansichten (Micky 21.12.2026)
    with st.container(key="kandidaten_wahl"):
        wahl = st.segmented_control("Ansicht", KANDIDATEN, key="kandidaten",
                                    default=None if "kandidaten" in st.session_state else "Powerplay",
                                    label_visibility="collapsed") or "Powerplay"
    try:
        {"Powerplay": powerplay_zeigen, "Einstiege": einstiege_zeigen, "Truppen": truppen_zeigen,
         "Kreuzungen": kreuzungen_zeigen, "Watchlist": watchlist_zeigen}[wahl]()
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
        bild_ = zonenseite.chart(teile["r"], ebene, sorted(gd))
        st.markdown(gestaltung.seite(gestaltung.karte(teile.get("karten", "") + bild_),
                                     oben=0, unten=12), unsafe_allow_html=True)
        st.caption("Kurse dividendenbereinigt (wie alle Messungen): Linien liegen bei Titeln mit Dividende etwas "
                   "tiefer als in TradingView, das nur Splits bereinigt – beim SPY rund 0,3 % an der 200er.")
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
