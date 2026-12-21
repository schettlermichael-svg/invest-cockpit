"""Der Kanalchart je Ebene (Entwurf 5, Micky 05.12.2026 freigegeben: „eigentlich kann man alles anhand eines Kanals und mit
gleitenden Durchschnitten darstellen“; „zeige bitte trotzdem immer einen Kanal an“; Option 1: alle Ebenen gleich).

  Linien    kurze und lange Linie der Ebene (Tag 50er/200er, Woche 10er/40er, 4 Stunden und Stunde 50/200 Kerzen),
            10er und 20er nach Wahl.
  Kanal     die Rücksetzer-Zone 1,5–3 ATR unter dem 10-Kerzen-Hoch – immer gezeigt. Am Tag grün, wo der Schluss über
            der 200er steht (dort kann E5 kommen, wenn das Volumen leise ist), grau, wo nicht; auf den anderen Ebenen grau.
  Warnung   (Tag, Woche) am Hoch: höchstens 3 % unter dem 52-Wochen-Schlusshoch (einstieg33: +0,28 gegen +0,47 R) als
            rote Fläche; die Linie −25 % unter dem Hoch (darunter trägt ein Kauf: +0,63 gegen +0,36 R).
  Kreuzung  (Tag) ✚ 50/200 und ✚ 100/350 am Tag der Kreuzung, ↗ am ersten Tag des Anflugs (Kreuzung in ≤ 10 Tagen bei
            gleichem Tempo); 100er dünn violett. (Woche) ✚ 10/40 und ↗ 10/40 (≤ 4 Wochen). Die Kreuzung nach unten ist
            gemessen ohne Vorteil und fehlt darum (einstieg42; Micky: „was nicht trägt kommt nicht rein“).
  350er     (Tag) die 350er dünn und die Linie „überdehnt ab“ = 350er + 10 ATR 20 (einstieg.ueber_linie) rot gestrichelt –
            Micky 05.12.2026 nach einstieg41: die 350er trennt als einzige Linie (Kauf ab 10 ATR +0,16 statt +0,42 R).
  Marken    nur was heute gilt (18.12.2026): (Tag) ▲ E1–E7 am letzten Schluss, ✚ Kreuzung 50/200, solange ihr E1-Fenster offen ist; der Trade (Kauf, Stopp 3 ATR) bzw. die gehaltene Position.
  Anker     Mickys eigene Anker (05.12.2026: „ich möchte das volumenprofil selbst verankern können. ebenso den avwap.
            hier möchte ich auch eine zange bilden können“), je Titel und Ebene per Balkennummer (Maus über der Kerze,
            1 = letzte Kerze): AVWAP 1 und AVWAP 2 (avwap.linie), beide zusammen die Zange (Fläche dazwischen); Profil
            ab dem Anker bis heute, Wertzone 70 % (VAH, VAL) und POC (tiefe.profil). Ohne Anker kein Profil (das
            Profil über das Fenster war ungemessen). Sein Werkzeug, Lesekarte: AVWAP gemessen ohne Edge (einstieg23),
            Profil-Regeln höchstens Karte (einstieg32) – die App leitet daraus kein Zeichen ab.
  Unten     Volumen mit Schnitt; RS-Linie zum S&P 500, am Tag mit ● RS-Hoch vor dem Kurs (⭐, rs.marken) und ■ RS steigt,
            während der Kurs nachgibt (🥷, zeichen.rs_steigt_reihe).
  Skizze    unter dem Chart über die ganze Breite (seit 05.12.2026; Kurs, Volumen und RS stehen genau untereinander): Linien und Kanal mit den Zahlen von heute; am Tag Lage und Warnungen der Liste in Worten, auf den
            anderen Ebenen, was dort gemessen ist (MESSUNG). Seit 06.12.2026 sagt jede Zeile etwas über diesen Titel
            (Micky: „dann gehe alles durch“): statt einer Legende die Zeichen, die im Chart stehen, mit Datum und Anzahl.
Gemessen ist der Tag (einstieg1–39) und die Woche (einstieg40: ✚ Kreuzung 10/40 in 4 Wochen und ◆ Enge der Woche tragen,
Stufe 2 und über der 40er wirken verkehrt, Einstiege auf Wochenkerzen ohne Vorteil); 4 Stunden und Stunde sind
ungemessen (nur 2 Jahre Kurse).
"""
import numpy as np
import pandas as pd

from gestaltung import BLAU, GRUEN, LILA, RAND, ROT, TEXT_2, TEXT_3, t as t_esc, zahl
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)
from einstieg import schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)

B = 1200                                   # Layout: Breite
LINKS, PROFIL_B, ZEILE_H = 56, 150, 14     # Layout: Preisachse, Profil rechts vom Kursfeld, Zeile der Skizze
OBEN, KURSFELD_H, VOLFELD_H, RSFELD_H, LUECKE = 34, 400, 70, 140, 16   # Layout
EBENE = {   # Kerzen im Bild, kurze/lange Linie, Volumen-Schnitt, Kerzen je Jahr (RS-Hoch), Datum
    "Tag": dict(zeigen=252, kurz=50, lang=200, vol=50, jahr=252, datum="%m.%y"),
    "Woche": dict(zeigen=104, kurz=10, lang=40, vol=10, jahr=52, datum="%m.%y"),
    "4 Stunden": dict(zeigen=120, kurz=50, lang=200, vol=50, jahr=504, datum="%d.%m."),
    "Stunde": dict(zeigen=140, kurz=50, lang=200, vol=50, jahr=1764, datum="%d.%m.")}
TAG_GD = (10, 20)                         # nach Wahl (Micky 05.12.2026), in Kerzen der Ebene
HOCH_EBENEN = ("Tag", "Woche")            # 52-Wochen-Hoch: Warnzone und −25 % (dieselbe Größe auf Tag und Woche)
GD_FARBE = {10: "#F0883E", 20: "#DB2777"}
LINIE_50, LINIE_200, LINIE_350, LINIE_100 = "#185FA5", "#8A8780", "#5F5E5A", "#534AB7"
GOLD, TEXT = "#B08D57", "#1F2A30"
KANAL_AUS = "#9CA3AF"                      # Kanal, wo E5 nicht gilt bzw. auf ungemessenen Ebenen
PROFIL_STUFEN = 48                         # Layout: Balken des Profils
ANKER_NAMEN = ("AVWAP 1", "AVWAP 2", "Profil")
KREUZ_FARBE, KREUZ_KERN = "#111827", "#EAB308"   # ✚ Kreuzung: dunkler Ring, goldener Kern – hebt sich von allen Linien ab
KREUZ_TEXT_Y, KREUZ_RAND = 14, 70          # Layout: Beschriftung oben im Kursfeld; am rechten Rand nach links ausgerichtet
KREUZ_MESSUNG = {"50/200": f"einstieg31/42: {_m('k50200_tag')}, Spitzengruppe +1,25 gegen +0,49, 3 von 4",
                 "100/350": f"einstieg42: {_m('k100350_tag')}, Spitzengruppe +1,14 gegen +0,49, 4 von 4",
                 "↗ 50/200": f"einstieg42: {_m('k50200_nah')}, Spitzengruppe {_m('k50200_nah_truppe')}, 3 von 4",
                 "↗ 100/350": f"einstieg42: {_m('k100350_nah')}, Spitzengruppe {_m('k100350_nah_truppe')}, 4 von 4",
                 "50/200 4h": f"einstieg50, nur 2 Jahre: Spitzengruppe {_m('k4h')}, alle Titel {_m('k4h_alle')}, je 3 von 4"}
AVWAP_FARBE = ("#0E7490", "#9A3412")


def _de(x, n=2):
    return zahl(x, n)


def kerzen(e):
    """Die Kerzen der Ebene, wie der Chart sie zählt."""
    return e["df"].dropna(subset=["High", "Low", "Close"])


def _pos(df, tag):
    """Index der Kerze zum Zeitpunkt tag (gespeichert ohne Zeitzone) oder None."""
    if tag is None:
        return None
    ts = pd.Timestamp(tag)
    if df.index.tz is not None and ts.tzinfo is None:
        ts = ts.tz_localize(df.index.tz)
    i = int(df.index.searchsorted(ts))
    return i if i < len(df) else None


def nummer(df, tag):
    """Balkennummer von rechts (1 = letzte Kerze) zu einem Zeitpunkt, 0 ohne Anker."""
    i = _pos(df, tag)
    return 0 if i is None else len(df) - i


def zeitpunkt(df, nr):
    """Zeitpunkt der Kerze mit Balkennummer nr (von rechts) ohne Zeitzone, oder None außerhalb."""
    if not 1 <= int(nr) <= len(df):
        return None
    ts = df.index[len(df) - int(nr)]
    return ts.tz_localize(None) if ts.tzinfo is not None else ts


def bild(e, t=None, rs=None, gd=(), anker=(), position=None, tk=None, laufend=False, ebene="Tag", stand=None):
    """SVG des Kanalcharts einer Ebene. e = tiefe.ebene(...), t = zonen.trade (nur Tag), rs = {"index": Kurse}, gd =
    Auswahl aus TAG_GD, anker = Zeitpunkte (AVWAP 1, AVWAP 2, Profil) oder None, position = gehaltene Position
    (depotleiste.positionsmarken, nur Tag)."""
    import avwap
    import einstieg
    import rs as rs_mod
    import rueckenwind
    import tiefe
    import zeichen
    from masse import JAHR_TAGE
    from rueckenwind_seite import AM_HOCH, WEIT_UNTER_HOCH
    am_hoch, weit_unter = 1 - AM_HOCH / 100, 1 - WEIT_UNTER_HOCH / 100
    mindest = (einstieg.ENGE_LANG if ebene == "Tag" else EBENE[ebene]["lang"]) + 2   # Woche: 42 – die 10/40 der Liste
    if not e or e.get("df") is None or len(e["df"]) < mindest:                        # braucht nur 40 Wochen (07.12.2026)
        return f'<p style="color:{TEXT_2}">ungemessen – zu wenige Kerzen</p>'
    ist_tag, eb = ebene == "Tag", EBENE[ebene]
    df = kerzen(e)
    w, vl = einstieg._werte(df), einstieg.verlauf(df)
    n_all = len(df)
    s0 = max(0, n_all - eb["zeigen"])
    d = df.iloc[s0:]
    N = len(d)
    o, h, l, c, v = (w[k][s0:] for k in ("o", "h", "l", "c", "v"))
    cs = df["Close"]
    m50, m200 = (cs.rolling(eb[k]).mean().to_numpy()[s0:] for k in ("kurz", "lang"))
    a = w["a"][s0:]
    zo, zu = w["h10"][s0:] - einstieg.RUECK_VON * a, w["h10"][s0:] - einstieg.RUECK_BIS * a
    jahr = eb["jahr"]
    hoch = cs.rolling(jahr, min_periods=jahr // 2).max().to_numpy()[s0:] if ebene in HOCH_EBENEN else None
    leer = np.zeros(N, bool)
    kr_ = {k: v[s0:] for k, v in rueckenwind.kreuzung_reihen(cs).items()} if ist_tag else {}
    kreuz_w = enge_w = naht_w = kreuz_4 = leer
    if ebene == "4 Stunden":                                                         # einstieg50: trägt in der Spitzengruppe
        kreuz_4 = rueckenwind.kreuzungen(cs.rolling(eb["kurz"]).mean(), cs.rolling(eb["lang"]).mean())[0][s0:]
    if ebene == "Woche":                                                             # einstieg40/42: tragen auf der Woche
        k_, en_, na_, _ = rueckenwind.woche_reihen(df)
        kreuz_w, enge_w, naht_w = k_[s0:].copy(), en_[s0:].copy(), na_[s0:].copy()
        if stand is not None and N and pd.Timestamp(stand).normalize() < d.index[-1]:   # laufende Woche: gemessen ist nur
            kreuz_w[-1] = enge_w[-1] = naht_w[-1] = False                               # die abgeschlossene (wie die Liste)
    m100 = cs.rolling(einstieg.KREUZ_SCHNELL).mean().to_numpy()[s0:] if ist_tag else None
    gd_r = {g: cs.rolling(g).mean().to_numpy()[s0:] for g in gd if g in TAG_GD}
    hai = ninja = rs_l = None
    if rs and rs.get("index") is not None:
        rl = rs_mod.linie(cs, rs["index"])
        rs_l = rl.reindex(d.index).to_numpy(float)
        if ist_tag:                                                                  # ⭐ und 🥷 sind am Tag gemessen
            hai_s, _ = rs_mod.marken(rl, cs.reindex(rl.index), JAHR_TAGE)
            hai = hai_s.reindex(d.index).fillna(False).to_numpy(bool)
            ninja = zeichen.rs_steigt_reihe(cs, rl).reindex(d.index).fillna(False).to_numpy(bool)
        else:
            hai = ninja = np.zeros(N, bool)
    if not ist_tag:
        t = position = None
    kn, ln = f'{eb["kurz"]}er', f'{eb["lang"]}er'
    a_i = [_pos(df, x) for x in (list(anker or ()) + [None] * len(ANKER_NAMEN))[:len(ANKER_NAMEN)]]
    vw = [avwap.linie(df, i).to_numpy(float)[s0:] if i is not None else None for i in a_i[:2]]
    profil_an = a_i[2] is not None

    werte = [np.nanmax(h), np.nanmin(l)]
    for x in ((t or {}).get("einstieg"), (t or {}).get("stopp"), *((position or {}).get(k) for k in ("einstieg", "anfang", "stopp"))):
        if x:
            werte.append(float(x))
    pmin, pmax = min(werte), max(werte)
    rand = (pmax - pmin) * 0.05 or 1  # Layout
    pmin, pmax = pmin - rand, pmax + rand
    ende = B - (PROFIL_B if profil_an else 0) - 120                                # Layout: Platz für Etiketten
    X = lambda i: LINKS + (ende - LINKS) * (i + 0.5) / N                           # noqa: E731  Layout
    Y = lambda y: OBEN + KURSFELD_H * (1 - (y - pmin) / (pmax - pmin))                 # noqa: E731
    halb = (ende - LINKS) / N / 2

    def kreuz_marke(i, wert, tiefer, text, titel):
        """✚ Kreuzung gut sichtbar (Micky 08.12.2026: „die kreuzungen der gleitenden durchschnitte im chart markieren“):
        senkrechte Linie durch das Kursfeld, Ring genau am Schnittpunkt der Linien, Beschriftung oben am Kursfeld (am
        rechten Rand nach links, damit sie nicht in die Etiketten der Linien läuft)."""
        x_ = X(i)
        rechts = x_ > ende - KREUZ_RAND
        text_y = OBEN + KREUZ_TEXT_Y + tiefer
        A(f'<g><title>{titel}</title>'
          f'<line x1="{x_:.1f}" x2="{x_:.1f}" y1="{OBEN}" y2="{OBEN + KURSFELD_H}" stroke="{KREUZ_FARBE}" stroke-width="1.2" '
          f'stroke-dasharray="4 4" opacity="0.55"/>'
          f'<circle cx="{x_:.1f}" cy="{Y(wert):.1f}" r="7" fill="{KREUZ_KERN}" fill-opacity="0.25" stroke="{KREUZ_FARBE}" stroke-width="2.5"/>'
          f'<circle cx="{x_:.1f}" cy="{Y(wert):.1f}" r="3.5" fill="{KREUZ_KERN}"/>'
          f'<text x="{x_ - 4 if rechts else x_:.1f}" y="{text_y:.1f}" fill="{KREUZ_FARBE}" font-size="12" font-weight="700" '  # Layout
          f'text-anchor="{"end" if rechts else "middle"}">{text}</text></g>')   # Layout
    y_vol = OBEN + KURSFELD_H + LUECKE
    y_rs = y_vol + VOLFELD_H + LUECKE
    y_datum = y_rs + RSFELD_H + 16                                                 # Layout: Monate unter dem RS-Feld
    H = y_datum + 10  # Layout: wächst um die Skizze darunter (Micky 05.12.2026: Kurs, Volumen und RS genau untereinander)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" width="100%" role="img" aria-label="Kanalchart {ebene}" '
         f'style="display:block;font-family:DM Sans,sans-serif">'
         '<style>text{paint-order:stroke;stroke:#FFFFFF;stroke-width:3px;stroke-linejoin:round}</style>']
    A = s.append
    for k in range(6):                                                              # Layout: Preislinien
        y_ = pmin + (pmax - pmin) * k / 5  # Layout
        A(f'<line x1="{LINKS}" x2="{ende}" y1="{Y(y_):.1f}" y2="{Y(y_):.1f}" stroke="{RAND}"/>'
          f'<text x="{LINKS - 6}" y="{Y(y_) + 4:.1f}" fill="{TEXT_3}" font-size="11" text-anchor="end">{y_:.0f}</text>')  # Layout

    def flaeche(oben, unten, maske, farbe, deck, titel):
        """Fläche zwischen zwei Reihen, in Stücken, wo maske gilt."""
        i = 0
        while i < N:
            if not (maske[i] and oben[i] == oben[i] and unten[i] == unten[i]):
                i += 1
                continue
            j = i
            while j + 1 < N and maske[j + 1] and oben[j + 1] == oben[j + 1] and unten[j + 1] == unten[j + 1]:
                j += 1
            pk = [(X(k), Y(min(max(oben[k], pmin), pmax))) for k in range(i, j + 1)]
            pu = [(X(k), Y(min(max(unten[k], pmin), pmax))) for k in range(j, i - 1, -1)]
            if len(pk) == 1:
                pk = [(pk[0][0] - halb, pk[0][1]), (pk[0][0] + halb, pk[0][1])]
                pu = [(pu[0][0] + halb, pu[0][1]), (pu[0][0] - halb, pu[0][1])]
            A('<polygon points="' + " ".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in pk + pu)
              + f'" fill="{farbe}" fill-opacity="{deck}"><title>{t_esc(titel)}</title></polygon>')
            i = j + 1

    def kurve(r_, farbe, dicke, strich="", titel=""):
        """Linie in Stücken: eine Lücke (NaN oder außerhalb des Bildes) unterbricht sie, statt sie quer zu verbinden."""
        stuecke, jetzt = [], []
        for i, x in enumerate(r_):
            if x == x and pmin <= x <= pmax:
                jetzt.append(f"{X(i):.1f},{Y(x):.1f}")
            elif jetzt:
                stuecke.append(jetzt)
                jetzt = []
        for pkt in stuecke + ([jetzt] if jetzt else []):
            A(f'<polyline points="{" ".join(pkt)}" fill="none" stroke="{farbe}" stroke-width="{dicke}"'
              + (f' stroke-dasharray="{strich}"' if strich else "") + f'><title>{t_esc(titel)}</title></polyline>')

    gilt = (c > m200) if ist_tag else np.zeros(N, bool)
    flaeche(zo, zu, gilt, GRUEN, 0.13, f"Kanal: Rücksetzer-Zone {_s('rueck')} ATR unter dem {_s('rueck_hoch')}-Tage-Hoch, Schluss über der 200er – "  # Layout
            f"hier kann E5 kommen, wenn das Volumen {_s('leise_tage')} Tage unter {_s('leise')} % des Schnitts liegt; E1, wenn der Kurs über der 50er "
            f"steht und eine Kreuzung höchstens {_s('kreuz_fenster')} Tage zurückliegt")  # Layout
    flaeche(zo, zu, ~gilt, KANAL_AUS, 0.12, f"Kanal: Rücksetzer-Zone {_s('rueck')} ATR unter dem 10-Kerzen-Hoch – "  # Layout
            + ("Schluss unter der 200er: hier kommt kein E5 – ein leiser Rücksetzer unter der 200er trägt gemessen nicht "
               "(Spitzengruppe +0,11 R, 0 von 4, einstieg30)" if ist_tag else "auf dieser Ebene ungemessen"))
    kurve(np.where(gilt, zo, np.nan), GRUEN, 0.8)  # Layout
    kurve(np.where(gilt, zu, np.nan), GRUEN, 0.8)  # Layout
    kurve(np.where(gilt, np.nan, zo), KANAL_AUS, 0.8)  # Layout
    kurve(np.where(gilt, np.nan, zu), KANAL_AUS, 0.8)  # Layout
    if hoch is not None:
        flaeche(hoch, hoch * am_hoch, np.ones(N, bool), ROT, 0.07,  # Layout
                f"Warnung am Hoch: höchstens 3 % unter dem 52-Wochen-Schlusshoch – nicht hinterherlaufen ({_m('am_hoch')})")
        kurve(hoch * weit_unter, GOLD, 1.1, "2 3", f"−25 % unter dem 52-Wochen-Schlusshoch: darunter trägt ein Kauf ({_m('tief25')})")  # Layout
    if vw[0] is not None and vw[1] is not None:                                      # Zange: Raum zwischen AVWAP 1 und 2
        flaeche(np.fmax(vw[0], vw[1]), np.fmin(vw[0], vw[1]), np.ones(N, bool), AVWAP_FARBE[0], 0.07,  # Layout
                "Zange: der Raum zwischen AVWAP 1 und AVWAP 2 (deine Anker)")
    det = None
    if profil_an:                                                                    # Profil ab dem eigenen Anker
        pr = tiefe.profil(w["h"][a_i[2]:], w["l"][a_i[2]:], w["v"][a_i[2]:], tiefe.stufe(float(c[-1])))
        det = {"vah": pr["vah"], "val": pr["val"], "poc": pr["poc"]}
        for wert, farbe in ((det["vah"], LINIE_50), (det["val"], LINIE_50), (det["poc"], GOLD)):
            if pmin <= wert <= pmax:
                A(f'<line x1="{LINKS}" x2="{ende}" y1="{Y(wert):.1f}" y2="{Y(wert):.1f}" stroke="{farbe}" '
                  f'stroke-opacity="0.45" stroke-dasharray="6 4"/>')
    bw = max(1.0, (ende - LINKS) / N * 0.62)                                        # Layout: Kerzenbreite
    for i in range(N):
        f = "#3C7A5E" if c[i] >= o[i] else "#B5524A"
        y1, y2 = sorted([Y(o[i]), Y(c[i])])
        hohl = laufend and i == N - 1
        A(f'<g><title>Balken {N - i} · {d.index[i]:%d.%m.%Y{" %H:%M" if eb["datum"] == "%d.%m." else ""}} · E {zahl(o[i])} · H {zahl(h[i])} · T {zahl(l[i])} · S {zahl(c[i])}</title>'
          f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{Y(h[i]):.1f}" y2="{Y(l[i]):.1f}" stroke="{f}"/>'
          f'<rect x="{X(i) - bw / 2:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{max(1, y2 - y1):.1f}" '
          + (f'fill="none" stroke="{f}"/></g>' if hohl else f'fill="{f}"/></g>'))
    for g, r_ in gd_r.items():
        kurve(r_, GD_FARBE[g], 1.3, titel=f"{g}er")  # Layout
    if ist_tag:                                                                      # 350er und „überdehnt ab“ (einstieg41)
        m350, ue_l = w["m2"][s0:], w["ueber_linie"][s0:]
        kurve(m350, LINIE_350, 1.2, "1 3", "350er – Maß der Überdehnung")  # Layout
        kurve(ue_l, ROT, 1.3, "6 3", f"überdehnt ab: 350er + {_s('ueber')} ATR 20 – darüber trägt ein Kauf kaum (einstieg41: "  # Layout
              f"{_m('ueberdehnt')}); erst an der 50er wieder normal")
    if m100 is not None:                                                             # 100er: Kreuzung 100/350 (E1, einstieg42)
        kurve(m100, LINIE_100, 1.3, titel="100er – kreuzt sie die 350er nach oben: ✚ 100/350 mit E7, danach E1")  # Layout
    kurve(m200, LINIE_200, 2.2, titel="200er – E5 nur über ihr; kreuzt die 50er sie nach oben: ✚ 50/200 mit E7, danach E1" if ist_tag else ln)  # Layout
    kurve(m50, LINIE_50, 3.4, titel="50er – E1, E2 und E6 nur über ihr; kreuzt sie die 200er nach oben: ✚ 50/200" if ist_tag else kn)  # Layout
    etiketten, ereig = [], []                                                       # ereig: (Zeichen, Kerze, Text) für die Skizze
    if ist_tag:
        for y_, text, farbe in ((m100[-1], f"100er {_de(m100[-1])}", LINIE_100),
                                (w["m2"][-1], f"350er {_de(w['m2'][-1])}", LINIE_350),
                                (w["ueber_linie"][-1], f"überdehnt ab {_de(w['ueber_linie'][-1])}", ROT)):
            if y_ == y_ and pmin <= y_ <= pmax:
                etiketten.append((Y(y_), text, farbe))
    for k, r_ in enumerate(vw):                                                      # AVWAP ab deinen Ankern
        if r_ is None:
            continue
        kurve(r_, AVWAP_FARBE[k], 2.0, titel=f"{ANKER_NAMEN[k]} ab {df.index[a_i[k]]:%d.%m.%Y} (dein Anker)")  # Layout
        if r_[-1] == r_[-1] and pmin <= r_[-1] <= pmax:
            etiketten.append((Y(r_[-1]), f"{ANKER_NAMEN[k]} {_de(r_[-1])}", AVWAP_FARBE[k]))
    for k, i0 in enumerate(a_i):                                                     # Marke an der Ankerkerze
        i_ = None if i0 is None else i0 - s0
        if i_ is not None and 0 <= i_ < N:
            farbe = AVWAP_FARBE[k] if k < 2 else GOLD
            A(f'<text x="{X(i_):.1f}" y="{Y(h[i_]) - 8 - 11 * k:.1f}" fill="{farbe}" font-size="10" font-weight="700" '  # Layout
              f'text-anchor="middle">⚓{k + 1 if k < 2 else "P"}<title>{ANKER_NAMEN[k]}: Anker auf Balken {N - i_} '
              f'({d.index[i_]:%d.%m.%Y})</title></text>')
    for y_, text, farbe in ((m50[-1], f"{kn} {_de(m50[-1])}", LINIE_50), (m200[-1], f"{ln} {_de(m200[-1])}", LINIE_200),
                            *((r_[-1], f"{g}er {_de(r_[-1])}", GD_FARBE[g]) for g, r_ in gd_r.items())):
        if y_ == y_ and pmin <= y_ <= pmax:
            etiketten.append((Y(y_), text, farbe))
    g_e = pd.Index(w["d"].index).get_indexer(d.index)
    # Nur was heute gilt (Micky 18.12.2026: „die App auf das Wesentliche reduzieren“): ▲ nur der Einstieg am letzten
    # Schluss, ✚ nur solange ihr Fenster offen ist (E1: KREUZ_FENSTER Tage, ✚4h: KREUZ_ANZEIGE_TAGE), ◆ nur die letzte
    # Woche, ↗ nur ein Anflug, der heute noch läuft.
    tag_nr = pd.factorize(d.index.normalize())[0]                                    # Handelstag je Kerze (4h: mehrere)
    tage = (tag_nr[-1] - tag_nr) * (avwap.WOCHE_TAGE if ebene == "Woche" else 1) if N else tag_nr     # Woche: WOCHE_TAGE je Kerze
    for i in range(N):                                                               # ▲ Einstiege (nur Tag gemessen)
        heute = i == N - 1
        e1_offen, k4_offen = tage[i] <= einstieg.KREUZ_FENSTER, tage[i] <= einstieg.KREUZ_ANZEIGE_TAGE
        arten = [k for k in einstieg.EINSTIEGE if vl[k][g_e[i]]] if g_e[i] >= 0 and ist_tag and heute else []
        if arten:
            ereig.append(("▲", i, " + ".join(einstieg.EINSTIEGE[k][0] for k in arten) if len(arten) > 1
                          else f"{einstieg.EINSTIEGE[arten[0]][0]} {einstieg.EINSTIEGE[arten[0]][1]}"))
            text = "·".join(einstieg.EINSTIEGE[k][0] for k in arten)
            y_ = Y(l[i]) + 4  # Layout
            A(f'<g><title>{d.index[i]:%d.%m.%Y}: ' + t_esc(" + ".join(f"{einstieg.EINSTIEGE[k][0]} {einstieg.EINSTIEGE[k][1]}"
                                                                    for k in arten))
              + f'</title><path d="M{X(i):.1f},{y_:.1f} l4,7 l-8,0 z" fill="{GRUEN}"/>'
              f'<text x="{X(i):.1f}" y="{y_ + 18:.1f}" fill="{GRUEN}" font-size="10" font-weight="700" text-anchor="middle">{text}</text></g>')  # Layout
        if kreuz_w[i] and e1_offen:
            ereig.append(("✚", i, "Kreuzung 10/40"))
            kreuz_marke(i, m200[i], 0, "✚ 10/40",
                        f'Woche {d.index[i]:%d.%m.%Y}: die 10er kreuzt die 40er – 4 Wochen lang trägt ein Einstieg am Tag '
                        f'(einstieg40: Spitzengruppe {_m("k1040_tag")}, 3 von 4)')
        if kreuz_4[i] and k4_offen:
            ereig.append(("✚", i, "Kreuzung 50/200 (4 Std.)"))
            kreuz_marke(i, m200[i], 0, "✚ 50/200",
                        f'{d.index[i]:%d.%m.%Y %H:%M}: die 50er kreuzt die 200er auf 4 Stunden nach oben '
                        f'({KREUZ_MESSUNG["50/200 4h"]})')
        if enge_w[i] and heute:
            ereig.append(("◆", i, "Enge der Woche"))
            A(f'<text x="{X(i):.1f}" y="{Y(h[i]) - 5:.1f}" fill="{GRUEN}" font-size="10" text-anchor="middle">◆'  # Layout
              f'<title>Woche {d.index[i]:%d.%m.%Y}: Enge der Woche – Schwankung 5 Wochen unter {_s("enge")} % der 50 Wochen '
              f'(einstieg40: alle Titel {_m("enge_w")}, 3 von 4)</title></text>')
        if naht_w[i] and not (i and naht_w[i - 1]) and naht_w[i:].all() and m200[i] == m200[i]:          # ↗ erste Woche des Anflugs
            ereig.append(("↗", i, "10/40 nähert sich"))
            A(f'<text x="{X(i):.1f}" y="{Y(m200[i]) + 16:.1f}" fill="{TEXT}" font-size="11" '  # Layout
              f'text-anchor="middle">↗ 10/40<title>Woche {d.index[i]:%d.%m.%Y}: die 10er läuft auf die 40er zu – Kreuzung in '
              f'höchstens 4 Wochen bei gleichem Tempo (einstieg42: Spitzengruppe {_m("k1040_nah_truppe")}, 3 von 4)</title></text>')
        for name_, kurz_, lang_, wert, tiefer in (("50/200", "50er", "200er", m200[i], 0),                # Layout
                                                 ("100/350", "100er", "350er", w["m2"][s0 + i], 14)):   # Layout
            k_ = name_.replace("/", "_")
            if not kr_ or wert != wert:
                continue
            if kr_[f"kreuz_{k_}"][i] and e1_offen:
                ereig.append(("✚", i, f"Kreuzung {name_}"))
                kreuz_marke(i, wert, tiefer, f"✚ {name_}",
                            f'{d.index[i]:%d.%m.%Y}: die {kurz_} kreuzt die {lang_} nach oben ({KREUZ_MESSUNG[name_]})')
            elif kr_[f"naht_{k_}"][i] and not (i and kr_[f"naht_{k_}"][i - 1]) and kr_[f"naht_{k_}"][i:].all():     # ↗ erster Tag des Anflugs
                ereig.append(("↗", i, f"{name_} nähert sich"))
                A(f'<text x="{X(i):.1f}" y="{Y(wert) - 8 - tiefer:.1f}" fill="{TEXT_2}" font-size="10" '  # Layout
                  f'text-anchor="middle">↗ {name_}<title>{d.index[i]:%d.%m.%Y}: die {kurz_} läuft auf die {lang_} zu – '
                  f'Kreuzung bei gleichem Tempo in ≈ {kr_[f"bis_{k_}"][i]:.0f} Tagen ({KREUZ_MESSUNG["↗ " + name_]})</title></text>')
    for wert, farbe, strich, name in (((t or {}).get("einstieg"), TEXT, "6 4", "Kauf"),          # der Trade
                                      ((t or {}).get("stopp"), ROT, "", f"Stopp {_s('stopp')} ATR"),
                                      ((position or {}).get("einstieg"), BLAU, "6 4", "Einstieg"),
                                      ((position or {}).get("anfang"), TEXT_3, "4 4", "Anfangsstopp"),
                                      ((position or {}).get("stopp"), ROT, "", "Stopp jetzt (Kronleuchter)")):
        if wert and pmin <= wert <= pmax:
            A(f'<line x1="{X(max(0, N - 30)):.1f}" x2="{ende}" y1="{Y(wert):.1f}" y2="{Y(wert):.1f}" stroke="{farbe}" '  # Layout
              f'stroke-width="1.8"' + (f' stroke-dasharray="{strich}"' if strich else "") + "/>")
            etiketten.append((Y(wert), f"{name} {_de(wert)}", farbe))
    etiketten.sort()                                                                  # Etiketten rechts, ohne Überlappung
    y_letzt = -99  # Layout
    for y_, text, farbe in etiketten:
        y_ = max(y_, y_letzt + 13)  # Layout
        A(f'<text x="{ende + 6}" y="{y_ + 4:.1f}" fill="{farbe}" font-size="11" font-weight="600">{t_esc(text)}</text>')  # Layout
        y_letzt = y_
    if profil_an:                                                                    # Profil rechts
        p_ = np.asarray(pr["volumen"], float)
        kanten = np.asarray(pr["grenzen"], float)
        stufen = np.linspace(pmin, pmax, PROFIL_STUFEN + 1)
        mitte = (kanten[:-1] + kanten[1:]) / 2
        bal = np.array([p_[(mitte >= stufen[k]) & (mitte < stufen[k + 1])].sum() for k in range(PROFIL_STUFEN)])
        top = bal.max() or 1
        x0 = B - PROFIL_B + 4  # Layout
        for k in range(PROFIL_STUFEN):
            if bal[k] <= 0:
                continue
            m_ = (stufen[k] + stufen[k + 1]) / 2
            innen = det["val"] <= m_ <= det["vah"]
            poc_ = stufen[k] <= det["poc"] < stufen[k + 1]
            A(f'<rect x="{x0}" y="{Y(stufen[k + 1]) + 0.5:.1f}" width="{(PROFIL_B - 10) * bal[k] / top:.1f}" '  # Layout
              f'height="{max(1, Y(stufen[k]) - Y(stufen[k + 1]) - 1):.1f}" fill="{GOLD if poc_ else LINIE_50 if innen else "#C9D3DC"}" '
              f'fill-opacity="0.8"/>')
        for wert, name, farbe in ((det["vah"], "VAH", LINIE_50), (det["val"], "VAL", LINIE_50), (det["poc"], "POC", GOLD)):
            if pmin <= wert <= pmax:
                A(f'<text x="{B - 6}" y="{Y(wert) - 3:.1f}" fill="{farbe}" font-size="11" font-weight="700" '  # Layout
                  f'text-anchor="end">{name} {_de(wert)}</text>')
        A(f'<text x="{B - 4}" y="{OBEN - 8}" fill="{TEXT_3}" font-size="11" text-anchor="end">Profil ab {df.index[a_i[2]]:%d.%m.%Y} · Wertzone 70 %</text>')  # Layout
    # Volumen
    vmax = np.nanmax(v) or 1
    v50 = pd.Series(w["v"]).rolling(eb["vol"]).mean().to_numpy()[s0:]
    for i in range(N):
        hh_ = VOLFELD_H * v[i] / vmax if v[i] == v[i] else 0
        A(f'<rect x="{X(i) - bw / 2:.1f}" y="{y_vol + VOLFELD_H - hh_:.1f}" width="{bw:.1f}" height="{hh_:.1f}" '
          f'fill="{"#3C7A5E" if c[i] >= o[i] else "#B5524A"}" fill-opacity="0.5"/>')
    A('<polyline points="' + " ".join(f"{X(i):.1f},{y_vol + VOLFELD_H - VOLFELD_H * x / vmax:.1f}" for i, x in enumerate(v50) if x == x)
      + f'" fill="none" stroke="{TEXT_2}" stroke-width="1"/>'
      f'<text x="{LINKS - 6}" y="{y_vol + 12}" fill="{TEXT_3}" font-size="11" text-anchor="end">Vol.</text>')  # Layout
    # RS
    if rs_l is not None and np.isfinite(rs_l).any():
        r0, r1 = np.nanmin(rs_l), np.nanmax(rs_l)
        Yr = lambda x: y_rs + RSFELD_H * (1 - (x - r0) / ((r1 - r0) or 1))             # noqa: E731
        A('<polyline points="' + " ".join(f"{X(i):.1f},{Yr(x):.1f}" for i, x in enumerate(rs_l) if x == x)
          + f'" fill="none" stroke="{LILA}" stroke-width="1.6"/>')
        ereig += [("●", i, "RS-Hoch vor dem Kurs ⭐") for i in np.nonzero(hai)[0]]
        ereig += [("■", i, "RS steigt, Kurs nicht 🥷") for i in np.nonzero(ninja)[0]]
        for i in np.nonzero(hai)[0]:
            A(f'<circle cx="{X(i):.1f}" cy="{Yr(rs_l[i]):.1f}" r="3" fill="{LILA}"><title>{d.index[i]:%d.%m.%Y}: RS-Hoch vor '
              f'dem Kurs ⭐</title></circle>')
        for i in np.nonzero(ninja)[0]:
            A(f'<rect x="{X(i) - 2.5:.1f}" y="{Yr(rs_l[i]) - 2.5:.1f}" width="5" height="5" fill="{TEXT}"><title>'  # Layout
              f'{d.index[i]:%d.%m.%Y}: RS steigt, während der Kurs nachgibt 🥷 – RS-Linie in 20 Tagen ≥ 2 % höher, Kurs nicht '
              f'gestiegen</title></rect>')
        A(f'<text x="{LINKS - 6}" y="{y_rs + 12}" fill="{TEXT_3}" font-size="11" text-anchor="end">RS</text>')  # Layout
    schritt = "month" if eb["datum"] == "%m.%y" else "day"
    letzt_x = -99  # Layout
    for i in range(1, N):                                                             # Monate bzw. Tage
        if getattr(d.index[i], schritt) != getattr(d.index[i - 1], schritt) and X(i) - letzt_x > 40:  # Layout
            A(f'<text x="{X(i):.1f}" y="{y_datum}" fill="{TEXT_3}" font-size="10" text-anchor="middle">{d.index[i]:{eb["datum"]}}</text>')  # Layout
            letzt_x = X(i)
    sk, h_sk = _skizze(tk, c, m50, m200, zo, zu, hoch, gilt, ebene, H + 6,   # Layout: Skizze unter dem Chart
                    {"m350": w["m2"][-1], "ab": w["ueber_linie"][-1], "atr": w["ueber_abst"][-1], "m100": m100[-1]} if ist_tag else None,
                    _im_chart(ereig, d.index))
    A(sk)
    A("</svg>")
    s[0] = s[0].replace(f'viewBox="0 0 {B} {H}"', f'viewBox="0 0 {B} {H + 6 + h_sk + 4}"')   # Layout
    return "".join(s)


def _im_chart(ereig, tage):
    """Die Zeichen, die im Chart stehen, für die Skizze: je Zeichen das letzte mit Datum und die Anzahl im Bild – keine
    Legende (Micky 06.12.2026). Neueste zuerst."""
    letzt = {}
    for z_, i, text in sorted(ereig, key=lambda e_: e_[1]):        # ✚ und ↗ je Kreuzung eine Zeile (07.12.2026)
        sch = (z_, text) if z_ in ("✚", "↗") else (z_, "")
        letzt[sch] = (letzt.get(sch, (0,))[0] + 1, i, text)
    zeilen = [(i, f"{z_} {tage[i]:%d.%m.%Y} {text}" + (f" · {n_}× im Bild" if n_ > 1 else ""))
              for (z_, _), (n_, i, text) in letzt.items()]
    return [t_ for _, t_ in sorted(zeilen, reverse=True)] or ["keine im sichtbaren Zeitraum"]


def _kanal_bedeutung(gruen, ueber50, ist_tag, ebene="Tag"):
    """Was der Kanal für diesen Titel heißt – unter der Kanal-Zeile der Skizze (Micky 06.12.2026: „unter dem chart in
    der box bei linien und kanal hätte ich gerne: was der kanal bedeutet“). Zahlen aus einstieg.EINSTIEG_KARTE (seit 18.12.2026; vorher fest +0,54 / +0,92 R, alte 70-Tage-Messung);
    leiser Rücksetzer unter der 200er in der Spitzengruppe +0,11 R, 0 von 4 (einstieg30)."""
    if not ist_tag:                                  # 4 Stunden, Stunde: einstieg50 (2 Jahre) – Kauf im Kanal ohne Vorteil
        return ["dort landet ein normaler Rücksetzer", "Kauf hier gemessen ohne Vorteil (2 Jahre)"
                if ebene in ("4 Stunden", "Stunde") else "auf dieser Ebene ungemessen"]
    if gruen:
        import einstieg
        k = einstieg.EINSTIEG_KARTE
        return ["normaler Rücksetzer im Aufwärtstrend", f"Kauf erst mit leisem Volumen (E5, {einstieg.zahl(k['e5']['r'], True)})",
                f"oder als 1. Rücksetzer nach Kreuzung (E1, {einstieg.zahl(k['e1']['r'], True)})", "schon drin: kein Grund zu verkaufen"]
    return ["Rücksetzer unter der 200er: kein E5", "Kauf trägt hier gemessen nicht (+0,11 R, 0 von 4)",
            *(["E1 nur als 1. Rücksetzer nach Kreuzung"] if ueber50 else []), "schon drin: der Stopp entscheidet"]


def _kanal_lage(k, zu, zo):
    """Lage des Kurses zum Kanal – auf die gezeigten zwei Stellen gerundet, damit Zahl und Wort zusammenpassen."""
    k, zu, zo = round(float(k), 2), round(float(zu), 2), round(float(zo), 2)
    return "Kurs darüber" if k > zo else "Kurs darunter" if k < zu else "Kurs im Kanal"


def _skizze(tk, c, m50, m200, zo, zu, hoch, gilt, ebene, y0, ue=None, im_chart=()):
    """Die Skizze unter dem Chart (seit 05.12.2026, vorher rechts unten neben Volumen und RS) → (SVG, Höhe): Linien und Kanal mit den Zahlen von heute, Lage und Warnungen (dieselben Zeichen wie die
    Liste, rueckenwind_seite) in Worten."""
    import rueckenwind
    import rueckenwind_seite as rw
    import zeichen
    import zirkel
    x0 = LINKS
    eb = EBENE[ebene]
    k = float(c[-1])
    if ebene != "Tag":
        return _skizze_ebene(x0, y0, k, m50, m200, zo, zu, hoch, eb, ebene, im_chart)
    hh = float(np.nanmax(hoch[-1:]))
    x = ((rueckenwind.laden() or {}).get("titel") or {}).get(tk) or {}
    kreis = zeichen.laden()
    kr = rw._kreis(tk, kreis)
    lage = (rw._lage_zeichen(x, zirkel.feld(tk), wort=True) if x else "") or "–"
    warn = (rw._warnung(x, kr, wort=True) if x else "") or "–"
    zeilen = [("LINIEN UND KANAL", None, None),
              (f"50er {_de(m50[-1])} · Kurs {'über' if k > m50[-1] else 'unter'} ihr", "linie", LINIE_50),
              (f"200er {_de(m200[-1])} · Kurs {'über' if k > m200[-1] else 'unter'} ihr", "linie", LINIE_200),
              *(((f"100er {_de(ue['m100'])} · {'über' if ue['m100'] > ue['m350'] else 'unter'} der 350er", "linie", LINIE_100),)
                if ue and ue["m100"] == ue["m100"] and ue["m350"] == ue["m350"] else ()),
              (f"Kanal {_de(zu[-1])}–{_de(zo[-1])} · {_kanal_lage(k, zu[-1], zo[-1])}", "flaeche", GRUEN if gilt[-1] else KANAL_AUS),
              *((z_, "einzug", TEXT_2) for z_ in _kanal_bedeutung(bool(gilt[-1]), k > m50[-1], True)),
              *(((f"350er {_de(ue['m350'])} · Kurs {_de(abs(ue['atr']), 1)} ATR {'darüber' if ue['atr'] >= 0 else 'darunter'}", "strich", LINIE_350),
                 (f"überdehnt ab {_de(ue['ab'])} (350er + {_s('ueber')} ATR)", "strich", ROT))
                if ue and all(ue[k_] == ue[k_] for k_ in ("m350", "ab", "atr")) else ()),
              (f"Warnzone am Hoch: {_de(hh * (1 - rw.AM_HOCH / 100))}–{_de(hh)} (bis 3 % unter dem Hoch)", "flaeche", ROT),
              (f"25 % unter dem Hoch: {_de(hh * (1 - rw.WEIT_UNTER_HOCH / 100))}", "strich", GOLD),
              ("HEUTE", None, None),
              (f"{_de((1 - k / hh) * 100, 1)} % unter dem Hoch", None, TEXT),
              (f"Lage: {lage}", None, TEXT), (f"Warnung: {warn}", None, ROT if warn != "–" else TEXT),
              ("ZEICHEN IM CHART (zuletzt)", None, None),
              *((z_, None, GRUEN if z_.startswith("▲") else LILA if z_.startswith("●") else TEXT) for z_ in im_chart)]
    return _zeilen_svg(x0, y0, zeilen)


def _zeilen_svg(x0, y0, zeilen):
    """Die Zeilen der Skizze als SVG über die ganze Breite, je Überschrift (Farbe None) eine Spalte; Muster linie,
    flaeche, strich oder keins → (SVG, Höhe)."""
    bloecke = []
    for z_ in zeilen:
        if z_[2] is None or not bloecke:
            bloecke.append([])
        bloecke[-1].append(z_)
    breite = (B - 8 - x0) / len(bloecke)   # Layout
    hoehe = max(len(b_) for b_ in bloecke) * ZEILE_H + 14   # Layout
    s = [f'<rect x="{x0 - 6}" y="{y0}" width="{B - x0}" height="{hoehe}" fill="#FFFFFF" stroke="{RAND}" rx="8"/>']   # Layout
    for n_, block in enumerate(bloecke):
        xs, y = x0 + n_ * breite, y0 + 18   # Layout
        for text, art, farbe in block:
            if farbe is None:
                s.append(f'<text x="{xs + 6}" y="{y}" fill="{TEXT_3}" font-size="10" font-weight="700" letter-spacing="0.06em">{text}</text>')   # Layout
                y += ZEILE_H
                continue
            xt = xs + 6   # Layout
            if art == "linie":
                s.append(f'<line x1="{xs + 6}" x2="{xs + 24}" y1="{y - 4}" y2="{y - 4}" stroke="{farbe}" stroke-width="3"/>'); xt = xs + 30   # Layout
            elif art == "flaeche":
                s.append(f'<rect x="{xs + 6}" y="{y - 10}" width="18" height="9" fill="{farbe}" fill-opacity="0.3"/>'); xt = xs + 30   # Layout
            elif art == "einzug":                                                  # Bedeutung unter einer Zeile
                xt = xs + 30   # Layout
            elif art == "strich":
                s.append(f'<line x1="{xs + 6}" x2="{xs + 24}" y1="{y - 4}" y2="{y - 4}" stroke="{farbe}" stroke-dasharray="2 3"/>'); xt = xs + 30   # Layout
            s.append(f'<text x="{xt}" y="{y}" fill="{farbe}" font-size="11">{t_esc(text)}</text>')
            y += ZEILE_H
    return "".join(s), hoehe


def _skizze_ebene(x0, y0, k, m50, m200, zo, zu, hoch, eb, ebene, im_chart=()):
    """Skizze der Woche, 4 Stunden und Stunde: Linien und Kanal mit den Zahlen von heute, darunter, was auf dieser Ebene
    gemessen ist – sonst klar „ungemessen“."""
    kn, ln = f'{eb["kurz"]}er', f'{eb["lang"]}er'
    zeilen = [("LINIEN UND KANAL", None, None),
              (f"{kn} {_de(m50[-1])} · Kurs {'über' if k > m50[-1] else 'unter'} ihr", "linie", LINIE_50),
              (f"{ln} {_de(m200[-1])} · Kurs {'über' if k > m200[-1] else 'unter'} ihr", "linie", LINIE_200),
              (f"Kanal {_de(zu[-1])}–{_de(zo[-1])} · {_kanal_lage(k, zu[-1], zo[-1])}", "flaeche", KANAL_AUS),
              *((z_, "einzug", TEXT_2) for z_ in _kanal_bedeutung(False, False, False, ebene))]
    if hoch is not None:
        hh = float(np.nanmax(hoch[-1:]))
        from rueckenwind_seite import AM_HOCH
        zeilen += [(f"Warnzone am Hoch: {_de(hh * (1 - AM_HOCH / 100))}–{_de(hh)}", "flaeche", ROT),
                   (f"{_de((1 - k / hh) * 100, 1)} % unter dem 52-Wochen-Hoch", None, TEXT)]
    if ebene in ("Woche", "4 Stunden"):
        zeilen += [("ZEICHEN IM CHART (zuletzt)", None, None)] + [(z_, None, TEXT) for z_ in im_chart]
    zeilen += [("GEMESSEN AUF DIESER EBENE", None, None)]
    zeilen += [(z_, None, TEXT) for z_ in (MESSUNG.get(ebene) or ("nichts – Karte zum Lesen, kein Signal",))]
    zeilen += [("Gemessen ist vor allem der Tag: Einstiege, Zeichen", None, TEXT_3),
               ("und Warnungen stehen im Tageschart und in der Liste.", None, TEXT_3)]
    return _zeilen_svg(x0, y0, zeilen)


MESSUNG = {   # was auf der Ebene gemessen ist (Skizze); 4 Stunden und Stunde: nur 2 Jahre Kurse – nicht messbar
    "Woche": ("✚ 10/40 (Kreuzung in 4 Wochen): trägt, +1,18 R", "◆ Enge der Woche: trägt, +0,71 R (alle Titel)",
              "−25 % unter dem Hoch: trägt (+1,29 R)", "Stufe 2 / über der 40er: verkehrt, kein Filter",
              "Einstiege auf Wochenkerzen: ohne Vorteil"),
    "4 Stunden": ("nur 2 Jahre (einstieg50):", f"✚ 50/200: Spitzengruppe {_m('k4h')}, 3 von 4",
                  "Kanal: ohne Vorteil · Timing: Kauf am Schluss", "des Tages besser"),
    "Stunde": ("nur 2 Jahre (einstieg50):", "✚ 50/200 und Kanal: ohne Vorteil",
               "Timing: Kauf am Schluss des Tages besser")}
