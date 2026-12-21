"""Prüfung der Seite Kandidaten · Kreuzungen gegen den Chart (Micky 07.12.2026: „kontrolliere jeden titel der dort aufgelistet ist und
gleiche ihn mit dem chart ab. Stimmen die Angaben mit dem chart überein“).

Für jeden Titel jedes Abschnitts der Seite Kandidaten · Kreuzungen wird der Chart gezeichnet wie auf der Titelseite (zonenseite.chart,
Tag – und Woche bzw. 4 Stunden, wo der Abschnitt dort liegt). Aus den Marken des Charts (die Hinweistexte der ✚, ↗ und ▲)
wird gelesen, was der Chart sagt, und mit der Angabe der Liste verglichen:
  ✚ (Tag, Woche, 4 Stunden)  die jüngste ✚ derselben Kreuzung im Chart liegt genau so viele Handelstage zurück, wie die
                             Liste sagt („heute“ = 0)
  ↗ (Tag, Woche)             nach der jüngsten ✚ derselben Kreuzung steht im Chart ein ↗ (der Anflug läuft)
  ⏳ E1 Fenster offen         die Kreuzung, die die Liste nennt, steht im Chart mit diesem Alter, und danach kein ▲ E1
  ↩ E1 heute                 im Chart steht am letzten Tag ein ▲ mit E1
→ [{Abschnitt, Titel, Liste, Chart, passt}]."""
import re

import pandas as pd

FORTSCHRITT_JE = 5                       # Layout: Fortschrittsbalken alle 5 Titel
RUNDUNG_ATR = 0.05                       # ATR steht auf eine Stelle gerundet in der Skizze
RUNDUNG_KURS, RUNDUNG_ANTEIL = 0.011, 0.0005   # Kurse stehen auf zwei Stellen gerundet
_KREUZ = {"50/200": r"die 50er kreuzt die 200er nach oben", "100/350": r"die 100er kreuzt die 350er nach oben"}
_NAHT = {"50/200": r"die 50er läuft auf die 200er zu", "100/350": r"die 100er läuft auf die 350er zu"}


def _daten(svg, muster, woche=False, zeit=False):
    """Die Daten (Timestamp) aller Marken, deren Hinweistext dem Muster folgt."""
    vor = r"Woche " if woche else r""
    uhr = r" \d\d:\d\d" if zeit else r""
    return [pd.Timestamp(pd.to_datetime(m, format="%d.%m.%Y"))
            for m in re.findall(r"<title>" + vor + r"(\d\d\.\d\d\.\d{4})" + uhr + r": [^<]*?" + muster, svg)]


def _alter(tage, d):
    """Handelstage seit d (0 = am letzten Tag)."""
    return int((tage > d).sum()) if d is not None else None


def _liste_alter(text):
    if text == "heute":
        return 0
    m = re.search(r"vor (\d+) T", text or "")
    return int(m.group(1)) if m else None


def pruefen(erg, fortschritt=None):
    import rueckenwind_seite as rw
    import zonenseite
    teile = rw.kreuzungen_liste(erg)
    auftraege = [(rw.ticker_aus_link(z["Titel"]), name, feld_, ebene, z.get("Kreuzung", ""))
                 for (feld_, _, _, _), (name, ebene, _, df) in zip(rw.KREUZ_ABSCHNITTE, teile)
                 for z in df.to_dict("records")]
    auftraege.sort()                                            # nach Titel: je Titel einmal rechnen (steht oft mehrfach)
    cache, aus = {}, []
    for k, (tk, name, feld_, ebene, text) in enumerate(auftraege):
        if fortschritt:
            fortschritt(k / max(len(auftraege), 1), f"{k + 1} von {len(auftraege)}: {tk}")
        try:
            if tk not in cache:
                t_ = zonenseite.abgelegt(tk)                    # die Titelseite aus dem Schrank, sonst nur die Rechnung
                cache.clear()                                   # nur ein Titel im Speicher
                cache[tk] = {"r": t_["r"] if t_ else zonenseite.rechnen(tk, abruf=False), "svg": {}}
            c_ = cache[tk]

            def svg(eb):
                if eb not in c_["svg"]:
                    c_["svg"][eb] = zonenseite.chart(c_["r"], eb)
                return c_["svg"][eb]
            tage = pd.DatetimeIndex(c_["r"]["ebenen"]["Tag"]["df"].dropna(subset=["Close"]).index).normalize()
            if erg.get("stand") and tage[-1] != pd.Timestamp(erg["stand"]).normalize():   # anderer Kursstand: nicht vergleichbar
                aus.append({"Abschnitt": name.split(" – ")[0], "Titel": tk, "Liste": text or "ja",
                            "Chart": f"Kursstand {tage[-1]:%d.%m.} statt {pd.Timestamp(erg['stand']):%d.%m.}", "passt": "✗"})
                continue
            paar = next((p for p in ("50/200", "100/350", "10/40") if p.replace("/", "_") in feld_), None)
            if feld_ == "kreuz_50_200_4h":
                d = _daten(svg("4 Stunden"), r"die 50er kreuzt die 200er auf 4 Stunden", zeit=True)
                chart_a = _alter(tage, max(d)) if d else None
                liste_a = _liste_alter(text)
                passt, chart_t = chart_a == liste_a, (f"✚ vor {chart_a} T" if d else "keine ✚ im 4-Std.-Chart")
            elif feld_ == "kreuz_10_40":
                d = _daten(svg("Woche"), r"die 10er kreuzt die 40er", woche=True)
                chart_a = _alter(tage, max(d)) if d else None
                liste_a = _liste_alter(text)
                passt, chart_t = chart_a == liste_a, (f"✚ Woche {max(d):%d.%m.%y} = vor {chart_a} T" if d else "keine ✚ im Wochenchart")
            elif feld_.startswith("kreuz"):
                d = _daten(svg("Tag"), _KREUZ[paar])
                chart_a = _alter(tage, max(d)) if d else None
                passt, chart_t = chart_a == _liste_alter(text), (f"✚ {max(d):%d.%m.%y} = vor {chart_a} T" if d else "keine ✚ im Chart")
            elif feld_ == "naht_10_40":
                s_ = svg("Woche")
                k_, n_ = _daten(s_, r"die 10er kreuzt die 40er", woche=True), _daten(s_, r"die 10er läuft auf die 40er", woche=True)
                passt = bool(n_) and (not k_ or max(n_) > max(k_))
                chart_t = (f"↗ seit {max(n_):%d.%m.%y}" if n_ else "kein ↗") + (f", letzte ✚ {max(k_):%d.%m.%y}" if k_ else "")
            elif feld_.startswith("naht"):
                s_ = svg("Tag")
                k_, n_ = _daten(s_, _KREUZ[paar]), _daten(s_, _NAHT[paar])
                passt = bool(n_) and (not k_ or max(n_) > max(k_))
                chart_t = (f"↗ seit {max(n_):%d.%m.%y}" if n_ else "kein ↗") + (f", letzte ✚ {max(k_):%d.%m.%y}" if k_ else "")
            elif feld_ == "e1_fenster":
                m = re.match(r"(\S+) vor (\d+) T", text or "")
                p_, a_ = (m.group(1), int(m.group(2))) if m else (None, None)
                if p_ == "10/40 W":
                    d = _daten(svg("Woche"), r"die 10er kreuzt die 40er", woche=True)
                else:
                    d = _daten(svg("Tag"), _KREUZ.get(p_, "§"))
                e1 = _daten(svg("Tag"), r"E1 ")
                chart_a = _alter(tage, max(d)) if d else None
                nach = [x for x in e1 if d and x > max(d)]
                passt = chart_a == a_ and not nach
                chart_t = (f"✚ {p_} vor {chart_a} T" if d else f"keine ✚ {p_}") + (f", ▲ E1 schon am {max(nach):%d.%m.%y}" if nach else "")
            else:                                               # e1_heute
                e1 = _daten(svg("Tag"), r"E1 ")
                passt = bool(e1) and _alter(tage, max(e1)) == 0
                chart_t = f"▲ E1 am {max(e1):%d.%m.%y}" if e1 else "kein ▲ E1"
            aus.append({"Abschnitt": name.split(" – ")[0], "Titel": tk, "Liste": text or "ja", "Chart": chart_t,
                        "passt": "✓" if passt else "✗"})
        except Exception as ex:  # noqa: BLE001 – ein Titel ohne Chart wird gemeldet, nicht verschluckt
            aus.append({"Abschnitt": name.split(" – ")[0], "Titel": tk, "Liste": text or "ja", "Chart": f"Fehler: {ex}"[:120],   # Layout
                        "passt": "✗"})
    if fortschritt:
        fortschritt(1.0, f"{len(auftraege)} geprüft")
    reihe = [n for n, *_ in teile]
    return sorted(aus, key=lambda z: (reihe.index(next(n for n in reihe if n.split(" – ")[0] == z["Abschnitt"])), z["Titel"]))


def _pz(svg, muster):
    m = re.search(muster, re.sub(r"<title>.*?</title>", "", svg))
    return float(m.group(1).replace(".", "").replace(",", ".").replace("−", "-")) if m else None


def pruefen_alle(erg, fortschritt=None):
    """Jeder Titel der App (Micky 08.12.2026: „bei jedem titel prüfen, ob die jeweiligen Angaben dahinter stimmen. Sei es
    in der liste oder im chart“): die Zeile, wie sie in den Listen steht (rueckenwind_seite._zeile – Truppen, Watchlist,
    Strömung, Einstiege), gegen den Chart des Titels, und die Skizze unter dem Chart in sich:
      Einstieg   die E-Zeichen der Liste ⇔ ▲ am letzten Tag im Chart (beide Richtungen)
      Lage       ✚ 50/200, 100/350 mit Alter ⇔ ✚ im Chart (beide Richtungen, 20 Tage, 50er noch oben); ✚ 10/40 W und
                 ✚ 50/200 4h mit Alter; ↗ ⇒ ↗ im Chart nach der letzten ✚; ⤵ ⇔ mehr als 25 % unter dem Hoch
      Warnung    🔝 ⇔ höchstens 3 % unter dem Hoch (Skizze)
      🌡️         ⚠️ ⇔ ab 10 ATR über der 350er (Skizze); ↗ ⇒ 7 bis unter 10 ATR
      RS         ⭐ ⇔ ● am letzten Tag; 🥷 ⇔ ■ am letzten Tag
      Skizze     Kurs über/unter 50er und 200er, 100er über/unter 350er, Kanal-Lage, Warnzone = 97 % des Hochs
    → [{Titel, Spalte, Liste, Chart}] – nur die Abweichungen; dazu als letzte Zeile die Zahl der geprüften Titel."""
    import einstieg
    import rueckenwind
    import rueckenwind_seite as rw
    import zonenseite
    kx = rw._kontext(erg)
    alle = sorted(erg["titel"])
    aus = []

    def F(tk, sp, li, ch):
        aus.append({"Titel": tk, "Spalte": sp, "Liste": li, "Chart": ch})
    for k, tk in enumerate(alle):
        if fortschritt and k % FORTSCHRITT_JE == 0:
            fortschritt(k / max(len(alle), 1), f"{k + 1} von {len(alle)}: {tk}")
        x = erg["titel"][tk]
        try:
            z = rw._zeile(tk, x, kx)
            t_ = zonenseite.abgelegt(tk)
            r = t_["r"] if t_ else zonenseite.rechnen(tk, abruf=False)
            tag = zonenseite.chart(r, "Tag")
            if "zu wenige Kerzen" in tag:
                continue
            tage = pd.DatetimeIndex(r["ebenen"]["Tag"]["df"].dropna(subset=["Close"]).index).normalize()
            letzt = tage[-1]
            if erg.get("stand") and letzt != pd.Timestamp(erg["stand"]).normalize():   # anderer Kursstand: nicht vergleichbar
                F(tk, "Kursstand", f"{pd.Timestamp(erg['stand']):%d.%m.}", f"{letzt:%d.%m.}")
                continue
            lage, warn, ueb, rs_, ein = (str(z.get(s_) or "") for s_ in ("Lage", "⚠️ Warnung", "🌡️ Überdehnung", "RS",
                                                                          "Einstieg"))
            # Einstieg ⇔ ▲ am letzten Tag
            e_l = set(re.findall(r"E[1-7]", ein))
            tit = re.findall(r"<title>(\d\d\.\d\d\.\d{4}): ([^<]*)</title>", tag)
            e_c = set()
            for d_, t__ in tit:
                if pd.Timestamp(pd.to_datetime(d_, format="%d.%m.%Y")) == letzt and re.match(r"E[1-7] ", t__):
                    e_c |= set(re.findall(r"\bE[1-7]\b", t__))
            if e_l != e_c:
                F(tk, "Einstieg", ein or "–", " ".join(sorted(e_c)) or "kein ▲ heute")
            # ✚ Tag beide Richtungen
            for paar, mu in _KREUZ.items():
                d = _daten(tag, mu)
                a_c = _alter(tage, max(d)) if d else None
                m = re.search(r"✚ " + paar + r" · (heute|(\d+) T)", lage)
                a_l = (0 if m.group(1) == "heute" else int(m.group(2))) if m else None
                kurz_oben = {"50/200": ("50er", "200er"), "100/350": ("100er", "350er")}[paar]
                v1, v2 = _pz(tag, kurz_oben[0] + r" (\d[\d.]*,\d+)"), _pz(tag, kurz_oben[1] + r" (\d[\d.]*,\d+)")
                oben = v1 is not None and v2 is not None and v1 >= v2 if paar == "50/200" else \
                    "100er" in tag and "über der 350er" in re.sub(r"<title>.*?</title>", "", tag)
                soll = a_c if a_c is not None and a_c <= rueckenwind.KREUZ_ANZEIGE_TAGE and oben else None
                if soll != a_l:
                    F(tk, f"Lage ✚ {paar}", f"vor {a_l} T" if a_l is not None else "–",
                      f"✚ vor {a_c} T" + ("" if oben else ", kurze Linie nicht mehr oben") if a_c is not None else "keine ✚")
                if f"↗ {paar}" in lage:
                    n_ = _daten(tag, _NAHT[paar])
                    if not n_ or (d and max(n_) <= max(d)):
                        F(tk, f"Lage ↗ {paar}", "↗", "kein laufender ↗ im Chart")
            # ✚ Woche und 4 Stunden (vorwärts)
            m = re.search(r"✚ 10/40 W · (heute|(\d+) T)", lage)
            if m:
                d = _daten(zonenseite.chart(r, "Woche"), r"die 10er kreuzt die 40er", woche=True)
                a_c = _alter(tage, max(d)) if d else None
                if a_c != (0 if m.group(1) == "heute" else int(m.group(2))):
                    F(tk, "Lage ✚ 10/40 W", m.group(0), f"✚ vor {a_c} T" if d else "keine ✚ im Wochenchart")
            m = re.search(r"✚ 50/200 4h · (heute|(\d+) T)", lage)
            if m:
                d = _daten(zonenseite.chart(r, "4 Stunden"), r"die 50er kreuzt die 200er auf 4 Stunden", zeit=True)
                a_c = _alter(tage, max(d)) if d else None
                if a_c != (0 if m.group(1) == "heute" else int(m.group(2))):
                    F(tk, "Lage ✚ 50/200 4h", m.group(0), f"✚ vor {a_c} T" if d else "keine ✚ im 4-Std.-Chart")
            # Hoch: ⤵ und 🔝 gegen die Skizze
            pz = _pz(tag, r"HEUTE\s*(?:</text>\s*<text[^>]*>)?\s*(−?\d+,\d) % unter dem Hoch") \
                or _pz(tag, r"(−?\d+,\d) % unter dem Hoch")
            if pz is not None:
                if ("⤵" in lage) != (pz > rw.WEIT_UNTER_HOCH):
                    F(tk, "Lage ⤵", "⤵" if "⤵" in lage else "–", f"{pz:.1f} % unter dem Hoch")
                if ("🔝" in warn) != (pz <= rw.AM_HOCH):
                    F(tk, "Warnung 🔝", "🔝" if "🔝" in warn else "–", f"{pz:.1f} % unter dem Hoch")
            # Überdehnung gegen die 350er-Zeile
            m = re.search(r"350er [\d.,]+ · Kurs (\d+,\d) ATR (darüber|darunter)", re.sub(r"<title>.*?</title>", "", tag))
            if m:
                atr = float(m.group(1).replace(",", ".")) * (1 if m.group(2) == "darüber" else -1)
                if ("⚠️" in ueb) != (atr >= einstieg.UEBER_ATR) and abs(atr - einstieg.UEBER_ATR) > RUNDUNG_ATR:
                    F(tk, "🌡️ ⚠️", "⚠️" if "⚠️" in ueb else "–", f"{atr:.1f} ATR über der 350er")
                if ueb.startswith("↗") and not (einstieg.UEBER_NAH - RUNDUNG_ATR <= atr < einstieg.UEBER_ATR + RUNDUNG_ATR):
                    F(tk, "🌡️ ↗", "↗", f"{atr:.1f} ATR über der 350er")
            # RS-Zeichen am letzten Tag
            hai = [pd.Timestamp(pd.to_datetime(d_, format="%d.%m.%Y")) == letzt
                   for d_ in re.findall(r"<title>(\d\d\.\d\d\.\d{4}): RS-Hoch vor dem Kurs", tag)]
            nin = [pd.Timestamp(pd.to_datetime(d_, format="%d.%m.%Y")) == letzt
                   for d_ in re.findall(r"<title>(\d\d\.\d\d\.\d{4}): RS steigt, während", tag)]
            if ("⭐" in rs_) != any(hai):
                F(tk, "RS ⭐", "⭐" if "⭐" in rs_ else "–", "● heute" if any(hai) else "kein ● heute")
            if ("🥷" in rs_) != any(nin):
                F(tk, "RS 🥷", "🥷" if "🥷" in rs_ else "–", "■ heute" if any(nin) else "kein ■ heute")
            # Skizze in sich
            sk = re.sub(r"<title>.*?</title>", "", tag)
            kurs = float(r["ebenen"]["Tag"]["df"]["Close"].dropna().iloc[-1])
            for nm in ("50er", "200er"):
                m = re.search(nm + r" (\d[\d.]*,\d+) · Kurs (über|unter) ihr", sk)
                if m:
                    v = float(m.group(1).replace(".", "").replace(",", "."))
                    if (round(kurs, 2) > v) != (m.group(2) == "über") and round(kurs, 2) != v:
                        F(tk, f"Skizze {nm}", m.group(0), f"Kurs {kurs:.2f}")
            m = re.search(r"Kanal (\d[\d.]*,\d+)–(\d[\d.]*,\d+) · Kurs (?P<lage>darüber|im Kanal|darunter)", sk)
            if m:
                u_, o_ = (float(g.replace(".", "").replace(",", ".")) for g in m.groups()[:2])
                k2 = round(kurs, 2)
                soll = "darüber" if k2 > o_ else "darunter" if k2 < u_ else "im Kanal"
                if soll != m.group("lage"):
                    F(tk, "Skizze Kanal", m.group(0), f"Kurs {kurs:.2f}")
            m = re.search(r"Warnzone am Hoch: (\d[\d.]*,\d+)–(\d[\d.]*,\d+)", sk)
            if m:
                a_, b_ = (float(g.replace(".", "").replace(",", ".")) for g in m.groups())
                if abs(a_ - b_ * (1 - rw.AM_HOCH / 100)) > RUNDUNG_KURS + RUNDUNG_ANTEIL * b_:
                    F(tk, "Skizze Warnzone", m.group(0), "untere Grenze ≠ 97 % des Hochs")
        except Exception as ex:  # noqa: BLE001 – ein Titel, der nicht rechnet, wird gemeldet
            F(tk, "Fehler", "", f"{type(ex).__name__}: {ex}"[:120])   # Layout
    if fortschritt:
        fortschritt(1.0, f"{len(alle)} Titel geprüft")
    return aus, len(alle)
