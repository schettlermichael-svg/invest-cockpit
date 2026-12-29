"""Seite Kontrolle – das Kontrollzentrum der Daten (Micky 29.12.2026): sind alle Daten auf dem neuesten Stand, und wenn
nicht, warum? Je Datenteil: woher, wann, wofür, Stand und Ampel (aus kontrolle.QUELLEN, einer Quelle für die Wache des
Nachtlaufs, den ⏳-Kasten und diese Seite). Darunter der letzte Nachtlauf Schritt für Schritt und das Protokoll der
Ausweich-Quellen. Ebene: Handelstag (Tag)."""
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kern"))
import kontrolle  # noqa: E402
from gestaltung import GRUEN, KARTE, RAND, ROT, TEXT, TEXT_2, TEXT_3, karte, punkt, seite, t  # noqa: E402

FARBE = {"grün": GRUEN, "rot": ROT}
GRUPPEN = (("Kurse", "Kurse – die Grundlage jeder Rechnung"), ("Zusatzdaten", "Zusatzdaten"),
           ("Gerechnet", "Vom Nachtlauf gerechnet"))


def _zeile(z):
    """Karte eines Datenteils: Ampel, Teil, Stand, dann woher, wann, wofür und – wenn nicht aktuell – der Grund."""
    f = FARBE.get(z["ampel"], TEXT_3)
    feld = lambda k, v: (f'<div style="display:grid;grid-template-columns:72px 1fr;gap:8px"><span style="color:{TEXT_3}">'  # noqa: E731
                         f'{k}</span><span>{t(v)}</span></div>')
    return (f'<div style="flex:1 1 340px;background:{KARTE};border:1px solid {RAND};border-left:4px solid {f};'
            f'border-radius:8px;padding:10px 14px;font-size:13.5px;line-height:1.5;color:{TEXT}">'
            f'<div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">'
            f'<b style="font-size:15px">{punkt(z["ampel"], 11)} {t(z["teil"])}</b>'   # Layout
            f'<span style="color:{f};font-weight:600">{"aktuell" if z["ampel"] == "grün" else "nicht aktuell"} · {t(z["stand"])}</span></div>'
            + (f'<div style="color:{TEXT_3};font-size:12.5px;margin-bottom:4px">{t(z["text"])}</div>' if z["text"] else "")
            + feld("Woher", z["woher"]) + feld("Wann", z["wann"]) + feld("Wofür", z["wofuer"])
            + (f'<div style="margin-top:6px;padding:6px 8px;border-radius:6px;background:{ROT}14;color:{ROT}">'
               f'<b>Grund:</b> {t(z["grund"])}</div>' if z["grund"] else "")
            + '</div>')


def _behoben(s_, erg):
    """Ist ein gescheiterter Schritt inzwischen behoben? (Micky 29.12.2026: die Meldung der Wache vom Morgen verwirrte, obwohl
    die Live-Prüfung grün war) – ja, wenn die Live-Prüfung für alle Teile dieses Schritts grün ist; für die
    Datenstand-Wache zählen alle Teile."""
    teile = [z for z in erg["zeilen"] if s_["name"].startswith("Datenstand-Wache")
             or (z["schritt"] and z["schritt"]["name"] == s_["name"])]
    return bool(teile) and all(z["ampel"] == "grün" for z in teile)


def _lauf(p, erg):
    """Der letzte Nachtlauf: Beginn, Ende, Schritte mit Ampel, Dauer und Ergebnis; ist ein gescheiterter Schritt
    inzwischen behoben, steht es dahinter."""
    if not p:
        return karte(f'<div style="color:{ROT}">Kein Protokoll des Nachtlaufs gefunden.</div>', "Nachtlauf")
    zeilen = "".join(
        f'<tr><td style="padding:3px 6px;white-space:nowrap">{punkt("grün" if s_["ok"] else "rot", 10)} {t(s_["name"])}</td>'   # Layout
        f'<td style="padding:3px 6px;color:{TEXT_3};white-space:nowrap">{s_.get("sekunden", 0) // 60} Min</td>'   # Layout
        f'<td style="padding:3px 6px;color:{TEXT_2 if s_["ok"] else ROT}">{t(s_.get("text", ""))}'
        + (f' <b style="color:{GRUEN}">· inzwischen behoben – live geprüft: alle Teile aktuell</b>'
           if not s_["ok"] and _behoben(s_, erg) else "") + '</td></tr>'
        for s_ in p.get("schritte", []))
    gescheitert = sum(1 for s_ in p.get("schritte", []) if not s_["ok"])
    kopf = (f'<div style="font-size:14px">Zeitplan: <b>{kontrolle.ZEITPLAN}</b> (Berlin) · Sicherung {kontrolle.SICHERUNG} · '
            f'letzter Lauf <b>{t(p.get("start", "–"))}</b> bis {t(p.get("ende") or "läuft noch")} · '
            + (f'<b style="color:{GRUEN}">{gescheitert} Schritt{"e" if gescheitert > 1 else ""} gescheitert, inzwischen behoben</b>'
               if gescheitert and all(_behoben(s_, erg) for s_ in p.get("schritte", []) if not s_["ok"])
               else f'<b style="color:{ROT}">{gescheitert} Schritt{"e" if gescheitert > 1 else ""} gescheitert</b>' if gescheitert
               else f'<b style="color:{GRUEN}">alle Schritte ok</b>') + '</div>')
    return karte(kopf + f'<div style="overflow-x:auto"><table style="border-collapse:collapse;font-size:13px;width:100%">'
                 f'{zeilen}</table></div>', "Nachtlauf – Schritt für Schritt")


def zeigen():
    erg = kontrolle.pruefen()
    alt = [z for z in erg["zeilen"] if z["ampel"] != "grün"]
    f = GRUEN if not alt else ROT
    kopf = (f'<div style="border:1px solid {f};border-left:6px solid {f};border-radius:10px;padding:12px 16px;'
            f'background:{KARTE}"><div style="font-size:20px;font-weight:600;color:{f}">'
            + (f"🟢 Alle {len(erg['zeilen'])} Datenteile aktuell" if not alt else
               f"🔴 {len(alt)} von {len(erg['zeilen'])} Datenteilen nicht aktuell")
            + f'</div><div style="font-size:14px;color:{TEXT_2};margin-top:4px">Soll: Handelstag '
              f'{erg["soll"]:%d.%m.%Y} (letzter abgeschlossener US-Handelstag; US-Feiertage kennt die Prüfung nicht)'
            + "".join(f'<div style="margin-top:4px">{punkt("rot", 10)} <b>{t(z["teil"])}</b> – {t(z["grund"])}</div>'   # Layout
                      for z in alt) + '</div></div>')
    st.markdown(seite(f'<h1 style="margin:0 0 10px;font-size:28px">Kontrolle · Sind die Daten aktuell?</h1>{kopf}',
                      unten=8), unsafe_allow_html=True)   # Layout
    for g, titel in GRUPPEN:
        karten = "".join(_zeile(z) for z in erg["zeilen"] if z["gruppe"] == g)
        st.markdown(seite(karte(f'<div style="display:flex;flex-wrap:wrap;gap:12px">{karten}</div>', titel),
                          oben=0, unten=12), unsafe_allow_html=True)   # Layout
    st.markdown(seite(_lauf(erg["lauf"], erg), oben=0, unten=12), unsafe_allow_html=True)   # Layout
    aw = erg["ausweichen"]
    with st.expander(f"🔁 Ausweich-Protokoll der letzten 14 Tage ({len(aw)} Einträge) – wann eine Quelle nicht lieferte"):
        if aw:
            st.dataframe([{"Zeit": e["zeit"].replace("T", " "), "Quelle": e["quelle"], "Titel": e["ticker"],
                           "bis": e.get("bis") or "–", "Ersatz": e["ersatz"]} for e in reversed(aw)],
                         hide_index=True, use_container_width=True)
        else:
            st.caption("Keine Einträge – alle Quellen haben geliefert.")
