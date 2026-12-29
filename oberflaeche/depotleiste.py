"""Depotleiste (Übersicht) und Karte „Position und Risiko“ (Titelseite) – Schritt 9, 04.11.2026."""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "kern"))
import daten  # noqa: E402
import depot  # noqa: E402
from gestaltung import GRUEN, KARTE, RAND, ROT, TEXT, TEXT_2, TEXT_3, ampelzeile, karte, punkt, t, zahl  # noqa: E402
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)


# ── Feste Regeln (Generalinventur Stufe 2, 15.11.2026) ────────────────────────────────────────────────────────────
BEZUG_STELLEN = 3  # Bezugsverhältnis mit 3 Stellen zeigen
KO_PUFFER = 3      # Abstand Stopp → Knock-out mindestens 3 % (grün)


def _datum(x):
    import pandas as pd
    try:
        return f"{pd.Timestamp(x):%d.%m.%Y}"
    except Exception:  # noqa: BLE001
        return x or ""


def _kurs(tk):
    df = daten.kurse_gespeichert(tk)
    return (float(df["Close"].iloc[-1]), df) if df is not None and len(df) else (None, None)


def leiste():
    """Übersicht: Konto und je Position eine Karte mit Stand in R, Stopp-Balken und dem wichtigsten Zeichen (Runde 3,
    29.12.2026; vorher je Position eine Zeile)."""
    d = depot.laden()
    if not d.get("konto"):
        return karte(f'<div style="font-size:15px;color:{TEXT_2}">Noch kein Konto eingetragen – Seite Depot oben, „⚙ Konto und Risiko“. '
                     f'Danach rechnet die App Stückzahl und Risiko auf jeder Karte.</div>', "Depot")
    kopf = (f'<div style="display:flex;flex-wrap:wrap;gap:24px;align-items:baseline">'
            f'<span style="color:{TEXT_3};font-size:14px">Konto {zahl(d["konto"], 0)} € · Risiko je Trade '
            f'{zahl(d["risiko_pct"], 2)} % = {zahl(depot.risiko_euro(d), 0)} € · Quelle {t(d["quelle"])}'
            + (f' · Stand {t(d["stand"])}' if d.get("stand") else "") + '</span></div>')
    vb = depot.verlustbremse(d)
    if vb:
        kopf += ampelzeile(vb[1], vb[0])
    ohne = [p["ticker"] for p in d["positionen"] if not p.get("stopp")]
    if ohne:
        kopf += ampelzeile("Ohne Stopp: " + ", ".join(ohne), "rot", "jede Position braucht einen Stopp")
    karten = "".join(_positionskarte(p) for p in d["positionen"]) or f'<div style="color:{TEXT_2}">keine offenen Positionen</div>'
    return karte(kopf + f'<div style="display:flex;flex-wrap:wrap;gap:12px">{karten}</div>', "Depot · Positionen")


BALKEN_B, BALKEN_H = 360, 46                           # Layout: Stopp-Balken der Positionskarte


def _balken(stopp, kauf, kurs, lang):
    """Stopp-Balken (Runde 3, Micky 29.12.2026): Stopp jetzt, Kauf und Kurs auf einer Linie; grün der Puffer zwischen
    Stopp und Kurs, solange der Kurs auf der richtigen Seite des Stopps steht."""
    werte = [v for v in (stopp, kauf, kurs) if v]
    lo, hi = min(werte), max(werte)
    rand = (hi - lo) * 0.08 or hi * 0.02   # Layout
    lo, hi = lo - rand, hi + rand
    x = lambda v: 8 + (BALKEN_B - 16) * (v - lo) / (hi - lo)               # noqa: E731   # Layout
    gut = stopp and ((kurs > stopp) if lang else (kurs < stopp))
    teil = (f'<rect x="{min(x(stopp), x(kurs)):.0f}" y="18" width="{abs(x(kurs) - x(stopp)):.0f}" height="8" '
            f'fill="{GRUEN if gut else ROT}" fill-opacity=".35"/>' if stopp else "")
    strich = lambda v, f, w: f'<line x1="{x(v):.0f}" y1="10" x2="{x(v):.0f}" y2="34" stroke="{f}" stroke-width="{w}"/>'  # noqa: E731
    schrift = lambda v, f, s_: (f'<text x="{x(v):.0f}" y="{BALKEN_H - 1}" font-size="11" fill="{f}" '      # noqa: E731
                                f'text-anchor="middle">{s_}</text>')
    return (f'<svg width="100%" viewBox="0 0 {BALKEN_B} {BALKEN_H}" style="max-width:{BALKEN_B}px">'
            f'<rect x="8" y="18" width="{BALKEN_B - 16}" height="8" rx="4" fill="{RAND}"/>{teil}'   # Layout
            + (strich(stopp, ROT, 2.5) + schrift(stopp, ROT, "Stopp") if stopp else "")   # Layout
            + strich(kauf, TEXT_3, 2) + schrift(kauf, TEXT_3, "Kauf")
            + strich(kurs, GRUEN if gut else ROT, 2.5)   # Layout
            + f'<text x="{x(kurs):.0f}" y="8" font-size="11" fill="{TEXT}" text-anchor="middle">Kurs</text></svg>')


def _positionskarte(p):
    """Je Position eine Karte (Runde 3, Micky 29.12.2026): Titel, Position, Seite, Stand in R, Stopp-Balken
    (Stopp jetzt nach dem Kronleuchter-Exit, Kauf, Kurs), das wichtigste Zeichen „nach dem Kauf“ als Ampel, Deep Dive.
    Ebene Tag."""
    tk = p["ticker"]
    k, df = _kurs(tk)
    lang = p.get("seite", "long") == "long"
    rahmen = (f'flex:1 1 320px;background:{KARTE};border:1px solid {RAND};border-left:4px solid {GRUEN if lang else ROT};'
              f'border-radius:8px;padding:10px 14px;font-size:14px;line-height:1.5')
    if k is None:
        return f'<div style="{rahmen}"><b>{t(tk)}</b> · <span style="color:{TEXT_2}">keine Kurse</span></div>'
    w = depot.zeichen_w(depot.waehrung(tk))
    pm = positionsmarken(p, df).get("position") or {}
    stopp = pm.get("stopp") or p.get("stopp")
    kauf, anfang = p.get("einstieg"), p.get("stopp")
    g = ((k / kauf - 1) if lang else (1 - k / kauf)) * 100 if kauf else 0
    r_ = ((k - kauf) / (kauf - anfang) if lang else (kauf - k) / (anfang - kauf)) if kauf and anfang and kauf != anfang else None
    ab = ((k / stopp - 1) if lang else (1 - k / stopp)) * 100 if stopp else None
    z = depot.nach_dem_kauf(p, df)
    wichtig = next((x for x in z if x[0] == "rot"), None) or next((x for x in z if x[0] == "gelb"), None) or z[0]
    ko = p.get("ko") or {}
    kopf = (f'<div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:baseline">'
            f'<span><b style="font-size:16px">{t(tk)}</b> <span style="color:{TEXT_2}">· Position {p.get("teil") or 1} · '
            f'{"long" if lang else "short"} · {p["stueck"]} Stück{" Knock-out" if ko else ""}</span></span>'
            + (f'<b style="color:{GRUEN if r_ >= 0 else ROT}">{"+" if r_ >= 0 else "−"}{zahl(abs(r_), 1)} R</b>' if r_ is not None else "")
            + '</div>')
    zahlen = (f'<div style="color:{TEXT_2};font-size:13px">Kurs {zahl(k)} {w} ({"+" if g >= 0 else "−"}{zahl(abs(g), 1)} %) · '
              f'Kauf {zahl(kauf)} {w} · Stopp jetzt '
              + (f'{zahl(stopp)} {w}, {zahl(ab, 1)} % entfernt' if ab is not None else "fehlt") + '</div>')
    return (f'<div style="{rahmen}">{kopf}'
            + (_balken(stopp, kauf, k, lang) if kauf else "") + zahlen
            + f'<div style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-top:6px">'
              f'<span>{punkt(wichtig[0], 12)} {t(wichtig[1])}</span>{_deepdive(tk, lang)}</div></div>')   # Layout


def positionsmarken(p, df):
    """Marken für den Chart der Position (Depot-Seite): Einstieg, Anfangsstopp und Stopp jetzt (reiten.nachgezogen,
    Kronleuchter-Exit 8 ATR) – dieselbe Rechnung wie „Nach dem Kauf“."""
    import reiten
    if df is None or not p.get("einstieg"):
        return {}
    nz = reiten.nachgezogen(df, p.get("datum"), float(p["einstieg"]), float(p["stopp"]) if p.get("stopp") else None,
                            p.get("seite", "long")) if p.get("stopp") else None
    return {"position": {"einstieg": float(p["einstieg"]), "anfang": p.get("stopp"), "seite": p.get("seite", "long"),
                         "tag": p.get("datum"), "stopp": (nz or {}).get("stopp"), "linie": (nz or {}).get("linie")}}


def _deepdive(tk, lang):
    """Knopf „Deep Dive →“ zur Titelseite, neuer Tab, Rahmen long grün / short rot."""
    return (f'<a href="?seite=Titelseite&t={tk}" target="_blank" rel="noopener" style="border:1px solid '
            f'{GRUEN if lang else ROT};border-radius:8px;padding:2px 8px;font-size:13px;font-weight:600;color:{TEXT};'
            f'text-decoration:none;background:{KARTE};white-space:nowrap;text-align:center">Deep Dive →</a>')


def titelkarte(tk, df):
    """Seite Depot: die gehaltenen Positionen 1 und 2 mit Risiko und Nach-dem-Kauf-Zeichen ("" ohne Position)."""
    return "".join(_karte_position(tk, p, df) for p in depot.positionen(tk))


def _karte_position(tk, p, df):
    w = depot.zeichen_w(depot.waehrung(tk))
    if p:
        lang = p.get("seite", "long") == "long"
        ko = p.get("ko") or {}
        r = depot.offenes_risiko(p)
        kopf = (f'<p style="margin:0;font-size:16px">{"Long" if lang else "Short"} {p["stueck"]} Stück'
                + (f' Knock-out (Schwelle {zahl(ko.get("schwelle"))} {w}, Bezug {zahl(ko.get("bezug"), BEZUG_STELLEN)})' if ko else "")
                + f' · Einstieg {zahl(p["einstieg"])} {w} am {t(_datum(p.get("datum")))} · Stopp '
                + (f'{zahl(p["stopp"])} {w}' if p.get("stopp") else "fehlt")
                + (f' · offenes Risiko {zahl(r, 0)} €' if r is not None else "") + '</p>')
        if ko and p.get("stopp") and ko.get("schwelle"):
            puffer = abs(p["stopp"] / ko["schwelle"] - 1) * 100
            kopf += ampelzeile(f'Abstand Stopp → Knock-out {zahl(puffer, 1)} %', "grün" if puffer >= KO_PUFFER else "rot",
                               "der eigene Stopp muss vor der Knock-out-Schwelle liegen, mit Puffer für Lücken (ab 3 %)")
        import atr
        a_ = atr.wert(df)
        st_ = atr.stopp(float(df["Close"].iloc[-1]), p.get("stopp"), a_) if p.get("stopp") else None
        if st_:                                  # Abstand vom heutigen Kurs zum Stopp, gemessen an der ATR
            kopf += ampelzeile(st_[1].replace("vom Einstieg", "vom Kurs"), st_[0],
                               f"ATR (14 Tage) {zahl(a_)} {w}: übliche Tagesbewegung – unter 1 × ATR liegt der Stopp im "
                               f"Rauschen")
        return karte(kopf + "".join(ampelzeile(x, a) for a, x in depot.nach_dem_kauf(p, df)),
                     "Position und Risiko · nach dem Kauf")





def kronleuchter_erklaerung():
    """Aufklappfeld „So funktioniert der Kronleuchter-Exit“ (Micky 04.12.2026: auf Depot- und System-Seite) – Name,
    Regel Schritt für Schritt, Skizze, Zahlenbeispiel, warum 8 ATR, Messung. Zahlen aus reiten / einstieg."""
    import einstieg
    import reiten
    k_, a_ = reiten.KRONLEUCHTER_ATR, einstieg.KAUF_STOPP_ATR
    kauf, atr = 100.0, 3.0                                       # Layout: Beispiel: Kauf 100 €, ATR 3 €
    anfang = kauf - a_ * atr
    zeilen, stopp, hoch = [], anfang, kauf
    for kurs, wort in ((110, "steigt auf"), (125, "steigt auf"), (150, "steigt auf"), (135, "Rücksetzer auf"),   # Layout
                       (124, "fällt auf")):                       # Layout: Beispielverlauf
        hoch = max(hoch, kurs)
        kand = hoch - k_ * atr
        stopp = max(stopp, kand)
        zeilen.append((kurs, wort, hoch, kand, stopp, kurs < stopp))
    tab = "".join(
        f'<tr><td>{w} {zahl(ku, 0)} €</td><td style="text-align:right">{zahl(h, 0)} €</td>'
        f'<td style="text-align:right">{zahl(kd, 0)} €</td><td style="text-align:right"><b>{zahl(s_, 0)} €</b></td>'
        f'<td>{"raus am Stopp: " + ("+" if s_ >= kauf else "") + zahl((s_ / kauf - 1) * 100, 0) + " %" if r_ else ("Anfangsstopp liegt höher" if kd < anfang else "drin")}</td></tr>'
        for ku, w, h, kd, s_, r_ in zeilen)
    # Skizze: Kurs, höchster Schluss als Decke, Stopp darunter hängend (Layout)
    kurs_ = [100, 104, 110, 108, 116, 125, 121, 132, 141, 150, 146, 140, 135, 139, 131, 124]   # Layout
    W_, H_, L_ = 560, 200, 40   # Layout
    lo_, hi_ = 80, 155   # Layout
    X = lambda i: L_ + i * (W_ - L_ - 20) / (len(kurs_) - 1)                      # noqa: E731  # Layout
    Y = lambda v: 10 + (H_ - 30) * (1 - (v - lo_) / (hi_ - lo_))                  # noqa: E731  # Layout
    hc, st_, s_ = [], [], anfang
    for v in kurs_:
        hc.append(max(hc[-1] if hc else v, v)); s_ = max(s_, hc[-1] - k_ * atr); st_.append(s_)
    pk = lambda r: " ".join(f"{X(i):.0f},{Y(v):.0f}" for i, v in enumerate(r))   # noqa: E731
    svg = (f'<svg width="100%" viewBox="0 0 {W_} {H_}" style="max-width:{W_}px;margin:6px 0">'
           f'<polyline points="{pk(hc)}" fill="none" stroke="{TEXT_3}" stroke-dasharray="4 3"/>'
           f'<polyline points="{pk(kurs_)}" fill="none" stroke="{TEXT}" stroke-width="2"/>'
           f'<polyline points="{pk(st_)}" fill="none" stroke="{ROT}" stroke-width="2.5"/>'
           + "".join(f'<line x1="{X(i):.0f}" y1="{Y(hc[i]):.0f}" x2="{X(i):.0f}" y2="{Y(st_[i]):.0f}" stroke="{ROT}" '
                     f'stroke-opacity=".25"/>' for i in range(0, len(kurs_), 3))   # Layout
           + f'<text x="{X(9) + 6:.0f}" y="{Y(150) - 4:.0f}" font-size="11" fill="{TEXT_3}">höchster Schluss (Decke)</text>'   # Layout
           f'<text x="{X(5):.0f}" y="{Y(st_[5]) + 14:.0f}" font-size="11" fill="{ROT}">Stopp hängt {zahl(k_, 0)} ATR darunter, steigt nur</text>'   # Layout
           f'<text x="{X(0):.0f}" y="{Y(anfang) + 14:.0f}" font-size="11" fill="{TEXT_2}">Anfangsstopp {zahl(a_, 0)} ATR</text>'   # Layout
           f'<circle cx="{X(len(kurs_) - 1):.0f}" cy="{Y(kurs_[-1]):.0f}" r="4" fill="{ROT}"/>'
           f'<text x="{X(len(kurs_) - 1) - 4:.0f}" y="{Y(kurs_[-1]) + 16:.0f}" font-size="11" fill="{ROT}" text-anchor="end">raus</text></svg>')   # Layout
    th = f'style="text-align:right;color:{TEXT_2}"'
    inhalt = (
        f'<p>Der Name kommt vom Bild: Ein <b>Kronleuchter</b> hängt von der Decke herab. Genauso hängt der Stopp in festem '
        f'Abstand unter dem höchsten Punkt, den der Kurs seit dem Kauf erreicht hat – steigt die Decke, steigt der Leuchter '
        f'mit (englisch Chandelier Exit, Chuck LeBeau). Ebene: Tag.</p>'
        f'<ol style="margin:6px 0 6px 18px;padding:0"><li><b>Beim Kauf</b> liegt der Stopp {zahl(a_, 0)} ATR unter dem Kauf '
        f'(ATR = durchschnittliche Tagesschwankung der letzten 14 Tage).</li>'
        f'<li><b>Danach</b> gilt: Stopp = höchster Schluss seit dem Kauf − {zahl(k_, 0)} ATR – sobald das höher liegt als der '
        f'Anfangsstopp.</li><li><b>Er steigt nur</b>, nie zurück: neues Hoch → Stopp rückt nach; Rücksetzer → Stopp bleibt '
        f'stehen.</li><li><b>Raus</b>, wenn der Kurs den Stopp unterschreitet – der Stopp liegt im Markt.</li>'
        f'<li><b>Short</b> (gestürzter Spitzenreiter): kein Kronleuchter-Exit – raus am Schluss von Tag {_s("short")}.</li></ol>'
        + svg +
        f'<div style="font-weight:600;margin-top:6px">Beispiel: Kauf {zahl(kauf, 0)} €, ATR {zahl(atr, 0)} €, Anfangsstopp '
        f'{zahl(anfang, 0)} €</div>'
        f'<table style="border-collapse:collapse;font-size:13px;margin-top:4px;color:{TEXT}"><tr style="color:{TEXT_2}">'
        f'<th style="text-align:left">Kurs</th><th {th}>höchster Schluss</th><th {th}>Hoch − {zahl(k_, 0)} ATR</th>'
        f'<th {th}>gültiger Stopp</th><th style="text-align:left;padding-left:12px">Folge</th></tr>{tab}</table>'
        f'<p style="margin-top:8px"><b>Warum {zahl(k_, 0)} ATR:</b> Der Abstand richtet sich nach der Schwankung des Titels – '
        f'ein normaler Rücksetzer wirft dich nicht raus, große Läufe bleiben erhalten, keine starre Gewinnmitnahme. '
        f'Gemessen (einstieg21.py, 10 Jahre, Ø R je Trade): 3 ATR +0,30 · 5 ATR +0,61 · 6 ATR +0,68 · <b>8 ATR +0,81</b> · '
        f'10 ATR +0,92 (aber 2017–19 nur +0,05). Die vorherige Regel (Livermore-Wendehoch + Schluss unter der 20er) brachte +0,11 R '
        f'und stieg im Median nach 4 Tagen aus.</p>'
        f'<p>Im Bild: der Kronleuchter-Exit ist die Nachhut, die dem vorrückenden Breite in festem Abstand folgt – sie gibt '
        f'zurückgewonnenes Niveau nicht auf, rennt aber nicht so dicht hinterher, dass jeder kleine Gegenstoß sie zurückwirft.</p>')
    return (f'<details><summary style="cursor:pointer;color:{TEXT_2};font-size:14px">So funktioniert der '
            f'Kronleuchter-Exit</summary><div style="font-size:13px;color:{TEXT_2};line-height:1.55;margin-top:6px">'
            f'{inhalt}</div></details>')
