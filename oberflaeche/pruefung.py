"""Prüfung der Seite Kreuzungen gegen den Chart (Micky 07.12.2026: „kontrolliere jeden titel der dort aufgelistet ist und
gleiche ihn mit dem chart ab. Stimmen die Angaben mit dem chart überein“).

Für jeden Titel jedes Abschnitts der Seite Kreuzungen wird der Chart gezeichnet wie auf der Titelseite (zonenseite.chart,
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
                cache[tk] = {"r": t_["r"] if t_ else zonenseite.rechnen(tk), "svg": {}}
            c_ = cache[tk]

            def svg(eb):
                if eb not in c_["svg"]:
                    c_["svg"][eb] = zonenseite.chart(c_["r"], eb)
                return c_["svg"][eb]
            tage = pd.DatetimeIndex(c_["r"]["ebenen"]["Tag"]["df"].dropna(subset=["Close"]).index).normalize()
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
