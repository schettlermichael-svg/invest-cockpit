"""Regelkarte (Stufenfolge, Schritt 1 – Micky 14./15.11.2026): die eine Dienstvorschrift für Code und Prüfer.

Bisher standen die Regeln dreimal da: im Code, in der Anleitung des Chart-Prüfers und in der des Setup-Prüfers. So
fehlten am 14.11. Kästen der drei Bilder in den Prüfern, ohne dass es auffiel. Jetzt gilt:

  Kasten     jeder Kasten der drei Bilder (Titel: Kreislauf und Code Balance/Ungleichgewicht, Gruppe: Geldfluss,
             Markt) – mit Regel nach der Stufenfolge, führendem Meister, Zeichen-Meistern, der Messung im Code
             (Modul.Funktion), dem Stand der Messung (gemessen, teilweise, fehlt – mit der Lücke) und dem Element, unter
             dem der Prüfer ihn prüft
  Zeichen    jedes Zeichen der Stärke und Schwäche aus zeichen.py mit Regel, Meister, Messung und Prüf-Element (der
             Wachposten liest zeichen.py und meldet jede Funktion, die ein Zeichen setzt und nicht auf der Karte steht)
  Werkzeug   was die Kästen misst (Spanne, Wendehoch, Anker, Profil, Phase …) – mit der Regel der App, die der Prüfer
             kennen muss
  Setup      jedes Setup als Weg durch den Kreislauf (Stufenfolge): Weg, Lehrer, Regel, Einstieg, Stopp, widerlegt,
             eigene Abweichung mit Grund, Messung, Stand
  Meister    die recherchierten Regeln der Meister (14.11.2026, Quellen im Konzeptdokument), getrennt nach dem, was der
             Chart-Prüfer und was der Setup-Prüfer braucht

Die Anleitungen beider Prüfer entstehen aus dieser Karte (block_titel, block_gruppe, block_markt, block_setups), die
Formularfelder der Prüfer ebenso (elemente). Der Wachposten (wachposten) meldet rot, wenn ein Kasten keine Messung im
Code hat, eine Messfunktion fehlt, ein Kasten keinem Prüf-Element zugeordnet ist, ein Zustand der App keinen Kasten
hat oder ein Setup des Kartentischs nicht auf der Karte steht; gelb, wenn eine Messung erst teilweise steht. Neue
Regel = erst hier eintragen, dann bauen.
"""
import importlib
from einstieg import vs as _m  # noqa: E402  – die eine Quelle der gemessenen Zahlen (Micky 18.12.2026)
from einstieg import EINSTIEG_KARTE as _EK, MARKT_KARTE as _MK, POWERPLAY_KARTE as _PK, VERSTAERKER_KARTE as _V, baender as _baender, zahl as _zahl  # noqa: E402
import kontrolle as _ko  # noqa: E402
import rueckenwind as _rwk  # noqa: E402  – Kurs und Tendenz der Listen (29.12.2026)  – Kontrollzentrum der Daten (29.12.2026)
from einstieg import _g, schwelle as _s  # noqa: E402  – die eine Quelle der Schwellen (Micky 18.12.2026)
_e3 = f'{_zahl(_EK["e3"]["r"])} gegen {_zahl(_EK["e3"]["massstab"], True)}'   # E3 gegen den Maßstab im Mittelfeld
_pp = {"voll": _zahl(_PK["r"][_PK["voll"]], True), "nah": _zahl(_PK["r"][_PK["nah"]], True),
       "t_voll": _PK["treffer"][_PK["voll"]], "t_ohne": _PK["treffer"][0], "median": _zahl(_PK["median"], True)}

# ── Kästen ──────────────────────────────────────────────────────────────────────────────────────────────────────
# zustand: früher der Zustand der Auktions-Maschine (entfernt 23.11.2026); heute None
# stand: "gemessen" | "teilweise" | "fehlt" = wie weit der Code die Regel rechnet (nicht, ob sie einen Edge bringt);
# luecke: was fehlt (und wann es kommt)

KAESTEN = {
    "titel": [                                   # die Zustandsmaschine nach Auktionsart ist seit 23.11.2026 entfernt – der
                                                 # Titel urteilt mit dem Zirkel (Setup und Führung stehen unter BEREICHE)
    ],
    "gruppe": [                                  # seit 23.11.2026 auf dem Zirkel (vorher Auktions-Zustand der Gruppe)
        dict(name="Zirkel der Gruppe", zustand=None,
             regel="Jede Gruppe (Sektor, Branche, Thema, ab 5 Titeln) bekommt Jahreszeit 1–4 und Keim aus ihrem "
                   "gleichgewichteten Index: Kerzen aus den Massive-Tagen der Mitglieder (zwei Jahre, Hoch, Tief, "
                   "Eröffnung je gegen den Vortagesschluss, Volumen als Summe), Kreislauf wie beim Titel mit den "
                   "Zeichen relativ zum S&P 500. Die Spalte „Lage“ der Wetterkarte zeigt ihn.",
             fuehrt="Weinstein (erst Markt, dann Gruppe, dann Titel)", zeichen="🌱/🍂",
             messung=["rueckenwind._gruppen_zirkel", "rueckenwind._gruppen_index"], stand="gemessen",
             pruefer=["Zustand der Gruppe"]),
        dict(name="Rotation und Breite", zustand=None,
             regel="Feld aus RS-Stärke und Schwung gegen den S&P 500 (fünf Wochen als Kästchen), Breite = Anteil der "
                   "Mitglieder über dem GD50 heute und vor 4 Wochen – als Zeichen neben dem Zirkel.",
             fuehrt="Rotation der Sektoren, Weinstein (Breite)", zeichen="",
             messung=["sektoren.feld", "rueckenwind._gruppe"], stand="gemessen", pruefer=["Feld (Rotation)"]),
    ],
    "markt": [                                   # seit 23.11.2026 aus dem Zirkel des Index (vorher O'Neil)
        dict(name="Zirkel des Index", zustand=None,
             regel="Jahreszeit 1–4 und Keim von S&P 500 (SPY) und Nasdaq (QQQ) aus ihrem eigenen Kreislauf – ohne die "
                   "Zeichen relativ zum Markt, denn der Index misst sich nicht an sich selbst.",
             fuehrt="Micky (Zirkel), Weinstein (Phasen)", zeichen="🌱/🍂",
             messung=["zirkel.indizes", "zeichen.zirkel_index"], stand="gemessen", pruefer=["Markt-Ampel"]),
        dict(name="Markt-Ampel", zustand=None,
             regel="Seit 21.12.2026 nicht mehr auf der Seite Lage (Micky: „die App entrümpeln“ – Beschreibung ohne gemessenen Vorteil); wird im Nachtlauf weiter gerechnet. Marktbild in drei Schichten (Micky 26.11.2026; Livermore las den Markt an den Führern, nie am "
                   "Index – How to Trade in Stocks, Kap. I und III; Weinstein: vom Wald zu den Bäumen). Spitze = Marktführer "
                   "und Herausforderer, Breite = alle Titel des Laufs, je im Notizbuch nach der Spalte von heute (dieselbe Sprache "
                   "wie der Lagebericht: Aufwärtstrend = Aufwärts, Rally und Reaktion = Pause, Abwärtstrend = "
                   "Abwärts): 🟢 Aufwärts, wenn in beiden mehr Titel aufwärts stehen als abwärts · 🔴 Abwärts, "
                   "wenn in beiden mehr abwärts · sonst 🟡 Pause. Grenze = Mehrheit, ungemessen. Der Durchschnitt (Notizbuch des S&P 500 und des "
                   "Nasdaq) bestätigt mit ✓ (dieselbe Farbe) oder ✗; der Zirkel des Index steht als Zeichen daneben.",
             fuehrt="Micky 26.11.2026 (25.11. Notizbuch des Index, 23.11. Zirkel, davor O'Neil)", zeichen="🟢/🟡/🔴",
             messung=["zirkel.indizes", "zirkel.livermore_ampel", "zirkel.lage_ampel", "zirkel.markt", "zirkel.fuehrer",
                      "zirkel.heer", "zirkel.spalte"],
             stand="gemessen", pruefer=["Markt-Ampel"]),
        dict(name="Hochs gegen Tiefs", zustand=None,
             regel="Seit 21.12.2026 nicht mehr auf der Seite Lage (Micky: „die App entrümpeln“ – Beschreibung ohne gemessenen Vorteil); wird im Nachtlauf weiter gerechnet. Neue 52-Wochen-Hochs gegen Tiefs im Revier – Zeichen unter der Ampel, ohne Urteil.",
             fuehrt="O'Neil (Zeichen)", zeichen="", messung=["zirkel.rechnen"], stand="gemessen", pruefer=["Markt-Ampel"]),
    ],
}

# Regeln, die für ein ganzes Bild gelten (stehen in der Anleitung, sind kein Kasten)

# ── Werkzeuge ───────────────────────────────────────────────────────────────────────────────────────────────────
WERKZEUGE = {
    "titel": [
        dict(name="Spanne", regel="Livermores Spanne, streng nach seinem Notizbuch (Micky 25.11.2026: Livermore ist die "
                                "Grundlage für Base und Wendehoch). Ein Schwung zählt ab 2 ATR (unsere Übersetzung von "
                                "Livermores 6 Punkten in die Schwankung des Titels, ungemessen). Oberkante = der letzte "
                                "Pivotal Point oben = das Wendehoch (Regel 5a, 6d); Unterkante = der letzte Pivotal Point unten "
                                "(ohne ihn das tiefste Tief seit dem Wendehoch). Ein Schluss über dem Wendehoch: keine Spanne "
                                "(Kurs läuft am Hoch). Schreibt Livermore heute in die Spalte Abwärtstrend, ist die Spanne offen "
                                "(noch keine Spanne). Keine Formregeln, keine Wellen, keine Reife-Leiste und keine Namen nach "
                                "der Vorgeschichte (Base, Flagge, Konsolidierung – am 25.11.2026 entfernt): die Spanne heißt "
                                "immer „Spanne“; Länge und Tiefe sind Zeichen. Ausbruch = Schluss über dem Wendehoch; "
                                "Fehlausbruch = danach Schluss 1 ATR unter dem Wendehoch (Livermores Bestätigung gespiegelt, "
                                "25.11.2026), knapp darunter = Rücktest. Wendehoch und Unterkante stehen, bis ein Schluss 1 ATR jenseits "
                                "liegt (Regel 1, 27.11.2026).",
             messung=["vcp_zone.zone", "livermore.spanne"], stand="gemessen",
             pruefer=["Spanne: Beginn", "Spanne: Unterkante/Tiefe", "Spanne: Name", "Spanne: gefallen", "Wendehoch"]),
        dict(name="Livermores Notizbuch", regel="Market Key (Livermore 1940, Regeln 1–10): jeder Tag in eine von sechs "
                                                 "Spalten (Aufwärts-/Abwärtstrend, natürliche und sekundäre Erholung/Reaktion); "
                                                 "Schwung = 2 ATR wie die Wendepunkte (seine ~6 Punkte), Bestätigung = 1 ATR "
                                                 "(seine ~3 Punkte, Micky 25.11.2026); Pivotal Points beim Spaltenwechsel; "
                                                 "Trend vorbei, bestätigt und Gefahrensignal nach Regel 10. Key Price: mit dem stärksten "
                                                 "anderen Titel der Branche (RS-Rang), beide über 2 Jahre auf 100 gesetzt.",
             messung=["livermore.notizbuch", "livermore.key_price", "livermore.schwester"], stand="gemessen",
             pruefer=["Livermore-Spalte"]),
        dict(name="ATR (eine Rechnung)", regel="Die ATR ist das Mittel der True Range der letzten 14 Tage (Lücken zum Vortag "
                                                "eingeschlossen) – eine Rechnung für Stopp, Spannen, Anker, Zeichen und Zustand.",
             messung=["atr.reihe", "atr.wert"], stand="gemessen", pruefer=["Sonstiges"]),
        dict(name="Ausbruchsvolumen", regel="Ausbruchsvolumen ist bei der App ein Zeichen, keine Pflicht – über dem "
                                            "50-Tage-Schnitt reicht (Entscheidung des Nutzers, O'Neils 1,4-fach ist ihm zu "
                                            "streng); ein Ausbruch mit wenig Volumen ist kein Widerspruch, höchstens ein "
                                            "schwaches Zeichen. Ebenso ein Zeichen: Livermores Bestätigung – ein Hoch 1 ATR "
                                            "über dem Wendehoch (seine ~3 Punkte, Micky 25.11.2026), im Chart als 📒. "
                                            "💥 Wucht (26.11.2026): Masse = Volumen am Ausbruchstag gegen den Schnitt, "
                                            "Geschwindigkeit = Tage bis 📒 – Ablesung ohne Schwelle. Im Chart die "
                                            "Kipp-Zone: je 1 ATR über (📒) und unter (🦊) dem Wendehoch.",
             messung=["vcp_zone.ausbruch", "vcp_zone.wucht"], stand="gemessen", pruefer=["abgelehnt/angenommen"]),
        dict(name="Gegenseite", regel="Mauer (Knoten über dem Kurs) und Stütze (Knoten darunter) aus dem Volumenprofil: "
                                      "jeder Gipfel ab 30 % des größten und 10 % über dem höheren Tal daneben.",
             messung=["volumenprofil.knoten"], stand="gemessen", pruefer=["Gegenseite (Mauer/Stütze)"]),
        dict(name="Phase", regel="Weinsteins Stufen an der 40-Wochen-Linie (Schritt 8, Micky 16.11.2026): Jahreszeit 2 beginnt mit "
                                 "dem Wochenschluss über dem Hoch der Basis und über der Linie, die nicht mehr fällt "
                                 "(„1 → 2 · Ausbruch“), bestätigt, sobald die Linie steigt; fehlt das Phase-2-Bild, solange "
                                 "die Linie steigt: „2 · Rücksetzer“ (ab 15 % unter dem Hoch und unter dem GD10W "
                                 "„2 · Rückschlag“, Ende-Zeichen); Jahreszeit 3 erst, wenn die Linie flach wird; Jahreszeit 4 "
                                 "unter der fallenden Linie; aus Jahreszeit 4 immer erst in die Basis (frühestens nach 8 Wochen).",
             messung=["phase.rechnen", "phase.aktuell", "zeichen.kreislauf"], stand="gemessen",
             pruefer=["Kreislauf/Phase"]),
        dict(name="Anker letztes Hoch", regel="Letztes Hoch = jüngstes Hoch, das der Kurs nicht überschritten hat und "
                                              "das bestätigt ist (Rückgang ab 8 % danach oder Wochen-Schwunghoch). Anker "
                                              "der Mauer im Volumenprofil, wenn kein Hoch des Rückgangs da ist. Die AVWAP-"
                                              "Linien sind seit 03.12.2026 entfernt (einstieg23.py: kein Edge als "
                                              "Stütze/Widerstand, Filter oder Rückgewinn; Micky: ganz entfernen).",
             messung=["avwap.anker"], stand="gemessen", pruefer=["AVWAP letztes Hoch"]),
        dict(name="Anker Hoch des Rückgangs", regel="Hoch des Rückgangs = der Gipfel der ganzen Korrektur: das höchste "
                                                    "bestätigte Hoch der letzten 2 Jahre, das der Kurs nicht überschritten "
                                                    "hat. Anker der Mauer im Volumenprofil.",
             messung=["avwap.anker"], stand="gemessen", pruefer=["AVWAP Hoch des Rückgangs"]),
        dict(name="Anker Tief der Bewegung", regel="Tief der Bewegung = das Tief, an dem der Trend zum letzten Hoch begann "
                                                   "(tiefstes Tief zwischen dem früheren, höheren Hoch und dem letzten Hoch; "
                                                   "ist es gebrochen, das tiefste Tief seit dem letzten Hoch, sobald der "
                                                   "Kurs 1 ATR darüber steht). Anker der Stütze im Volumenprofil.",
             messung=["avwap.anker"], stand="gemessen", pruefer=["AVWAP Tief der Bewegung"]),
        dict(name="Volumenprofil", regel="Volumenprofil der Balance ab dem ersten Tag, ab dem sich die Tagesspannen "
                                         "überlappen (Dalton).",
             messung=["avwap.profil_anker", "volumenprofil.verankert"], stand="gemessen",
             pruefer=["Volumenprofil (Balance)"]),
    ],
    "gruppe": [
        dict(name="Geldfluss", regel="Zufluss = Volumen steigender ÷ fallender Tage (50 Tage); unter 1 heißt Abfluss.",
             messung=["rueckenwind._ud"], stand="gemessen", pruefer=["Geldfluss"]),
    ],
    "markt": [],
}

# ── Zeichen (Stärke und Schwäche – gewogen, wer am Rand stärker ist; zeichen.py) ────────────────────────────────────
# Jede Funktion in zeichen.py, die ein Zeichen setzt, muss hier (oder bei einem Kasten/Werkzeug) als Messung stehen –
# der Wachposten liest zeichen.py und schlägt Alarm, wenn ein Zeichen fehlt (Micky 15.11.2026).
ZEICHEN = [
    dict(name="Secondary (Livermore)", art="Struktur", meister="Livermore (How to Trade in Stocks, 1940: Secondary Rally/Reaction)",
         regel="Wendepunkte ab 2 ATR (wie Spanne und Chart). Stärke: nach einem neuen Hoch hält die Reaktion über dem "
               "letzten Tief (Secondary Reaction), der Kurs steht darüber. Schwäche gespiegelt: nach einem neuen Tief "
               "scheitert die Erholung unter dem letzten Hoch (Secondary Rally). Der Wendepunkt höchstens 20 Handelstage "
               "alt. Im Chart sind Wendepunkte ohne neues Extrem kleiner gezeichnet.",
         messung=["zeichen.secondary", "vcp_zone.secondary"], pruefer=["Kreislauf/Phase"]),
    dict(name="Livermores Notizbuch (Regel 10)", art="Struktur", meister="Livermore (How to Trade in Stocks, 1940: Market Key)",
         regel="Aus dem Notizbuch (livermore.notizbuch) in den letzten 20 Handelstagen: Aufwärts- bzw. Abwärtstrend vorbei "
               "(10b/d, Gewicht 2), Pivotal Point bestätigt (10a), Gefahrensignal – die Erholung stockt kurz unter dem "
               "Pivotal Point und fällt um 1 ATR (10e/f, Gewicht 2).",
         messung=["zeichen.livermore", "livermore.notizbuch"], pruefer=["Kreislauf/Phase"]),
    dict(name="Tape Reading (Livermore)", art="Volumen", meister="Livermore (How to Trade in Stocks, 1940; Reminiscences)",
         regel="Aus Tageskerzen: Reaktion leise/laut – Umsatz in der laufenden Gegenspalte (mindestens 3 Tage) gegen den "
               "50-Tage-Schnitt; Ausbruch über bzw. unter einen der letzten 4 Pivotal Points mit Umsatz über dem Schnitt "
               "(letzte 5 Tage); Gefahrensignal an einem Tag – Schluss mindestens 2 ATR unter dem Tageshoch (gespiegelt "
               "über dem Tagestief, letzte 5 Tage, Gewicht 2).",
         messung=["zeichen.livermore"], pruefer=["Kreislauf/Phase"]),
    dict(name="Spring/Upthrust", art="Struktur", meister="Wyckoff; O'Neil („undercut and rally“)",
         regel="An der Spanne des Scanners, wie sie am Vortag stand (dieselbe Regel wie das Setup): Tief höchstens 1 ATR "
               "unter der Unterkante und ein Schluss zurück in der Spanne am selben Tag oder in den 2 Tagen danach = Spring; "
               "Hoch höchstens 1 ATR über dem Wendehoch und Schluss zurück = Upthrust; ein Fehlausbruch zählt auch. Zeichen "
               "in den letzten 10 Tagen; Volumen am Schluss zurück steht dabei (Zeichen, keine Bedingung).",
         messung=["zeichen.spring", "vcp_zone.spring_upthrust"], pruefer=["Test am Rand: Zeichen", "abgelehnt/angenommen"]),
    dict(name="Bruch der Phase", art="Struktur", meister="Weinstein",
         regel="Schluss unter dem Tief der Basis bzw. über dem Hoch der Verteilung.",
         messung=["zeichen.kreislauf"], pruefer=["Kreislauf/Phase", "abgelehnt/angenommen"]),
    dict(name="Akkumulation und Distribution", art="Volumen", meister="O'Neil",
         regel="20 Tage: Kauftag = Schluss über dem Vortag, Volumen über dem 50-Tage-Schnitt, Schluss im oberen Drittel; "
               "Abgabetag = Schluss unter dem Vortag, Volumen über dem Schnitt, Schluss im unteren Drittel; Saldo ≥ 3 und "
               "doppelt so viele = Akkumulation, gespiegelt Distribution. Verdeckte Abgabe (Churning): mindestens 3 Tage "
               "im Plus mit Volumen, die im unteren Drittel schließen.",
         messung=["zeichen.akkumulation"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="Pocket Pivot", art="Volumen", meister="Morales/Kacher",
         regel="In den letzten 5 Tagen: Tag im Plus über GD10 und GD50, höchstens 4 % über dem GD10, Volumen über dem "
               "größten Abgabetag der 10 Tage davor, die 5 Tage davor zusammen höchstens +3 %.",
         messung=["zeichen.akkumulation"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="Umkehrkerzen", art="Struktur", meister="Homma (Regeln nach Nison)",
         regel="Nur an einer Marke (höchstens 1 ATR von 52-Wochen-Hoch/-Tief oder Rand der Spanne; AVWAP seit 03.12.2026 nicht mehr) und nach "
               "einem Trend, den sie umkehren kann (Vortag gegen 5 Tage davor): Hammer (unterer Schatten mindestens "
               "2-mal der Körper, oberer höchstens 10 % der Spanne) und Shooting Star (gespiegelt), Engulfing (der Körper "
               "umschließt den des Vortags in Gegenfarbe), Morning/Evening Star (langer Körper, Stern höchstens 35 % "
               "davon mit Abstand, Schluss über bzw. unter der Mitte des ersten Körpers). Bestätigt: der nächste Tag "
               "schließt jenseits des Körpers (Micky 17.11.2026).",
         messung=["zeichen.umkehr", "zeichen.kreislauf"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="🧲 Absorption", art="Volumen", meister="Wyckoff (Aufwand ohne Ergebnis)",
         regel="Volumen ab 2-fach des 50-Tage-Schnitts bei einer Spanne von höchstens 70 % der Spanne der 20 Tage "
               "davor, nach einem Fall, in den letzten 10 Tagen an einer Marke (wie die Umkehrkerzen): die Käufer "
               "schlucken das Angebot – Stärke. Gemessen 30.11.2026: Umkehr nach oben E20 1,38 gegen 1,19 (robust: Ausreißer bei 15 ATR gekappt; ungekappt 1,88) ohne das "
               "Volumen; die Spiegelung nach einem Anstieg (Kraft ohne Weg oben) drehte nicht (E10 0,98) und ist raus. "
               "Im Chart 🧲, im Katalog Stärke, nach dem Kauf Warnzeichen für Shorts.",
         messung=["zeichen.absorption", "zeichen.kreislauf"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="Stärke in der Schwäche", art="RS", meister="Micky, Minervini, O'Neil",
         regel="Das Fenster der Korrektur öffnet sich, wenn das Marktbild von heute (Spitze und Breite; der Nachtlauf rechnet es vorab) nicht auf "
               "🟢 steht oder der Index ≥ 3 % unter dem Hoch der 60 Tage liegt; es wirkt bis 45 Handelstage nach dem Tief "
               "nach. Darin führt = seit dem Indextief mindestens 10 Punkte vor dem Index, Kurs höchstens 15 % unter dem "
               "52-Wochen-Hoch (robust 30.11.2026: E70 1,63 gegen 1,46 an denselben Tagen, an Setups 1,60 gegen 1,33 – "
               "heute Teil von ▲▲▲); hält = nur im Bärenmarkt: der Index fiel bis zu seinem Tief mindestens 20 %, der "
               "Titel steht dort mindestens so weit im Plus wie der Index im Minus und mindestens 15 Punkte vor ihm "
               "(gemessen nur in einem Bärenmarkt, 1,98 gegen 1,17 bei n = 660 Titeltagen; in flacheren Korrekturen "
               "ohne Vorteil). Gestrichen nach Messung: nah am Hoch am Indextief (1,16) und RS-Linie am Hoch, während "
               "der Index fällt (1,39). Gespiegelt Schwäche in der Stärke (Index ≥ 3 % "
               "über dem Tief der 60 Tage): Titel seit dem Indextief im Minus, RS-Linie am 52-Wochen-Tief.",
         messung=["zeichen.relativ", "zeichen.korrekturfenster"], pruefer=["Test am Rand: Zeichen", "Eigen oder geliehen"]),
    dict(name="Höheres Tief gegen den Index", art="RS", meister="O'Neil, Minervini (Divergenz)",
         regel="Der Titel fiel seit dem Indexhoch bis zu seinem Tief um mindestens max(5 %, 3 ATR, den Rückgang des "
               "Index); dieses Tief liegt mindestens 3 Handelstage vor dem Tief des Index, der Index fällt danach "
               "mindestens 0,5 % tiefer, der Titel bleibt 5 % über seinem Tief und liegt seit seinem Tief mindestens 10 "
               "Punkte vor dem Index. Gespiegelt (Verteilung eines Führers): tieferes Hoch gegen den Index nach einem "
               "Anstieg ab 10 % in 60 Tagen.",
         messung=["zeichen.divergenz", "zeichen.divergenz_short"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="RS-Linie in der Base", art="RS", meister="O'Neil, Minervini",
         regel="Die RS-Linie steigt in 20 Tagen um mindestens 2 %, während der Kurs nachgibt; höheres Tief der RS-Linie bei "
               "tieferem Kurstief (60 Tage). Gespiegelt für die Schwäche.",
         messung=["zeichen.rs_linie"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="Reaktion auf die Zahlen", art="Ereignis", meister="O'Neil, Micky",
         regel="Letzte Zahlenmeldung (höchstens 60 Handelstage): Überraschung gegen Reaktion (Schwäche ab −2 % trotz guter "
               "Zahlen, Stärke ab +1 % mit Schluss in der oberen Hälfte trotz schlechter), Lücke gegen Schluss im Tag "
               "(Lücke ≥ +3 % und Schluss im unteren Drittel = verkauft; gespiegelt gekauft), Kurs heute zurück unter bzw. "
               "über dem Schluss vor den Zahlen = Zahlen verworfen bzw. Abverkauf zurückgekauft.",
         messung=["zeichen.reaktion"], pruefer=["Anlass"]),
    dict(name="Market Profile an der Schwelle", art="Ereignis", meister="Dalton",
         regel="Tageswerte der letzten 5 Tage überwiegend höher bzw. tiefer, POC steigt bzw. fällt, Kurs im oberen bzw. "
               "unteren Drittel der Wertzone.",
         messung=["zeichen.wertzone"], pruefer=["Test am Rand: Zeichen"]),
    dict(name="Trendqualität", art="Struktur", meister="Minervini (Trendvorlage)",
         regel="Steigung des GD50 über 20 Tage und Abstand des Kurses zum GD50, in % – als Zahl neben der Phase.",
         messung=["zeichen.trendqualitaet"], pruefer=["Kreislauf/Phase"]),
]

# ── Setups als Wege durch den Kreislauf ─────────────────────────────────────────────────────────────────────────

# Kacheln der Titelseite je Setup (Micky 16.11.2026: „die Setups werden nach unseren Kriterien gemessen, nicht nach den
# Meistern“): jede Kachel urteilt mit der Regel, die der Katalog dem Setup gibt; None = das Setup hat dort keine Regel,
# die Kachel zeigt den Wert als Zeichen (grauer Punkt). Ohne Setup gilt der Maßstab des Base-Ausbruchs. Stärke: der
# RS-Rang gilt für alle Setups außer dem Momentum-Ausbruch (Führer) – Micky 16.11.2026, Plan 24.




# Für alle Setups (Stufenfolge, Micky 14.11.2026)

# ── Weitere Bereiche der App (Generalinventur 15.11.2026) ────────────────────────────────────────────────────────
# Regeln außerhalb der drei Bilder und der Setups: Rückenwind, Depot und Risiko, Termine, Stopps, Kartentisch,
# Erkennung, Rudel. pruefer leer = noch kein Prüfer sieht den Bereich (gelb, Micky entscheidet).
BEREICHE = [
    dict(name="Rotation der Sektoren", quelle="Rotation der Sektoren (RS-Stärke und Schwung gegen den S&P 500)",
         regel="Feld aus RS-Stärke und Schwung über 26 Wochen gegen den S&P 500 – für Sektoren, Branchen und Themen-Gruppen "
               "aus den Massive-Kursen (Rückenwind, Rudel). Das Rotationsbild der elf Sektor-ETFs von Yahoo ist seit "
               "21.12.2026 ohne Leser und am 29.12.2026 entfernt.",
         messung=["sektoren.reihen"], pruefer=["Feld (Rotation)"]),
    dict(name="Kontrollzentrum der Daten", quelle="Micky 29.12.2026 („sind die daten alle auf dem aktuellsten stand. und "
                                                  "wenn nicht, dann den Grund“)",
         regel="Je Datenteil woher, wann, wofür und Stand; Soll ist der letzte abgeschlossene US-Handelstag (Kurse, "
               "Gerechnetes), der letzte Nachtlauf (Kennzahlen, Zahlen), höchstens "
               f"{_ko.FRED_TAGE} Tage (FRED wöchentlich) oder {_ko.FREITAG_TAGE} Tage (Revier, freitags). Ein Teil über "
               f"viele Dateien gilt als alt, wenn mehr als {_ko.ANTEIL_ZURUECK} % hinter dem neuesten Tag liegen. Grund: "
               f"gescheiterter Schritt, Ausweich-Vermerke der letzten {_ko.AUSWEICHEN_TAGE} Tage, ausgefallener "
               "Nachtlauf oder eine Quelle, die nur bis zu einem älteren Tag liefert.",
         messung=["kontrolle.pruefen", "kontrolle.wache", "kontrolle._mehrheit"], pruefer=[]),
    dict(name="Nach dem Kauf und Depot", quelle="Micky 03.12.2026 (Kronleuchter-Exit 8 ATR führt, gemessen einstieg21.py; "
                                                "Livermore, 20er, Zirkel und Reibung sind Zeichen), Minervini (Klumpen, Verlustbremse)",
         regel=f"Stopp beim Kauf = {_s('stopp')} ATR unter dem Kauf (Einstieg E1–E5; beim gestürzten Spitzenreiter über dem Erholungshoch; Vorgabe im Formular mit Stückzahl). Danach "
               "der Kronleuchter-Exit: Stopp 8 ATR unter dem höchsten Schluss seit dem Kauf, er steigt nur und steht im Markt "
               f"(Tief berührt = raus). Gemessen {_m('kronleuchter')} für Livermore + 20er-Notbremse (Median 4 Tage), in 4 "
               "von 4 Abschnitten vorn; Klimax als Ausstieg kostet in allen Paarungen Ertrag. Zeichen ohne Signal: "
               "Livermores Regel 10b / 10e, Schluss unter dem 20er, Zirkel (✓ Jahreszeit 2 ohne 🍂 bzw. Wechsel 1 → 2, sonst ⚠) und "
               f"Reibung (Mauer, 🧲 Absorption bei Shorts, Klimax). Short (gestürzter Spitzenreiter): Stopp über dem Erholungshoch, raus am Schluss von Tag {_s('short')} (gemessen). Zwei eigenständige Positionen (Micky 29.11.2026), "
               f"nie gemischt; die Vorgabe je Position kommt aus dem Einstieg (Stopp {_s('stopp')} ATR, Stückzahl aus dem Risiko je "
               "Trade). Position 2 gemessen (einstieg22, 03.12.2026, Spitzengruppe, Kronleuchter-Exit): zweite im Gewinn +0,72 R, erste +0,75 – sie trägt wie eine erste; zweite bei Verlust der ersten +0,80. "
               "Kapital: Positionswert über 25 % des Kontos = Klumpen; Konto 10 % unter seinem Höchststand = "
               "Zeichen, das Risiko je Trade zu halbieren. Die Depot-Hitze (6 % nach Elder) ist seit 03.12.2026 entfernt (Micky: erst einmal raus).",
         messung=["depot._nach_dem_kauf", "depot.aus_setup", "atr.stopp", "reiten.nachgezogen", "reiten.zeichen_nach_dem_kauf", "reiten.ende_zeichen",
                  "depot.verlustbremse", "depotleiste.titelkarte", "depotleiste.positionsmarken"], pruefer=[],
         luecke="kein Prüfer – die Regeln sind fest, gemessen wird am eigenen Depot"),
    dict(name="Performance", quelle="Micky 16.11.2026 (Excel-Liste „Trading Performance Tracker“), Minervini (Verlustbremse)",
         regel="Wochenrendite = (Depotwert − Vorwoche − Einzahlung) / Vorwoche; Ø Wochenrendite geometrisch aus den echten "
               "Wochen; Hochrechnung auf ein Jahr (52 Wochen) mit der Ø (seit 04.12.2026 ohne die Hochrechnung mit nur der letzten Woche), Stand seit Start; Zielpfad Start × (1 + "
               "Wochenziel)^Woche; Unterwasser = Abstand zum bisherigen Hoch, ab 10 % rot wie die Verlustbremse.",
         messung=["performance.rechnen"], pruefer=[],
         luecke="kein Prüfer – gerechnet wird am eigenen Konto"),
    dict(name="Rückenwind: Rangordnung der Titel", quelle="O'Neil/IBD (RS-Rang), Micky 09.11.2026 (Stufen), Messung 30.11.2026 (Klassen)",
         regel="RS-Rang 1–99 wie IBD (letztes Quartal 40 %, die drei davor je 20 %). Läuft: Rang ab 85 und Tempo nicht "
               "schlechter als −5 in 4 Wochen; Entsteht: Rang 50 bis unter 85, mindestens +15 in 4 Wochen und "
               "positive Beschleunigung; Ermüdet: Rang ab 80 und Tempo −10 oder schlechter – oder Beschleunigung −15 "
               "und Tempo höchstens +5; Abfluss: vor 4 Wochen ab 70, seitdem 20 Punkte verloren. Zufluss ab 1,1, "
               "Abfluss unter 0,9 (Volumen steigender ÷ fallender Tage, 50 Tage); Gruppe stabil: führt seit 8 Wochen, "
               "Rückschlag höchstens 8 %; Kurs am Hoch: höchstens 3 % darunter. Klassen (30.11.2026, "
               f"gemessen, Stärke × Geldfluss): 1 Marktführer = vorne (⭐, ⚡ RS-Tempo, 🚀 oder Rang ≥ {_s('rang')}) mit 💰 grün · 2 Herausforderer = "
               "vorne mit 💰 gelb oder RS-Linie steigt mit 💰 grün · 3 🐺 Einzelgänger = vorne mit 💰 rot · 4 Frühstarter = "
               "steigt mit 💰 gelb oder rot · 5 Nachzügler = fällt; Setups E70 robust 1,39 · 1,24 · 1,22 · 1,19 · 1,15. Das Volumen "
               "des Titels ordnet nicht mehr (gemessen verkehrt). In der Klasse seit 05.12.2026 (Micky): Einstieg heute (nach "
               "Stufe), dann ▲▲▲, dann Rang (vorher 🚀 mit Rang ≥ 70, vorne, 💰, Rang).",
         messung=["rueckenwind.rechnen", "rueckenwind.kreuzungen", "rueckenwind.kreuzung_reihen",
                  "rueckenwind.anflug_heute", "rueckenwind.kreuz_lage", "rueckenwind_seite._alter", "rueckenwind.woche_reihen", "rs.hoch", "rueckenwind_seite.wetterkarte", "rueckenwind_seite.gruppen",
                  "rueckenwind_seite._zufluss", "rueckenwind_seite.liste", "rueckenwind_seite.titel_karten"], pruefer=[],
         luecke="kein Prüfer sieht die Rückenwind-Seite (der Gruppen-Prüfer sieht nur Geldfluss und Feld der Gruppen)"),
    dict(name="Termine der Zahlen 📅", quelle="Micky (Zahlen nicht im Trade überraschen lassen); gemessen einstieg22/29 (04.12.2026)",
         regel="Kein Ertrags-Signal: Einstiege bis 5 Handelstage vor den Zahlen bringen im Schnitt nicht weniger "
               "(Spitzengruppe +0,89 gegen +0,86 R). Aber Lückenrisiko: Zahlen in höchstens 7 Kalendertagen (≈ 5 Handelstage) = ⚠️ "
               "in der Liste, „📅 Zahlen in n T – Lückenrisiko“ am Einstieg (Liste, Morgenmeldung) und in Karte 3 · Plan. "
               "Gemessen am Reaktionstag Lücke ≤ −3 ATR (durch den Anfangsstopp) Spitzengruppe 2,4 %, alle Titel 4,8 % gegen "
               "0,02 % an anderen Tagen; Verlust ≤ −2 R 1,8 % gegen 0,7 %. Knock-out: Abstand ≥ 5 ATR oder Aktie.",
         messung=["einstieg.zahlen_tage", "einstieg.zahlen_luecke", "rueckenwind_seite._termin"], pruefer=[],
         luecke="kein Prüfer – Kalenderregel mit gemessener Quote"),
    dict(name="▲▲▲ Dreifacher Rückenwind", quelle="Micky 23.11.2026; neu gemessen 01.12.2026 (dreifach.py, dreifach2.py)",
         regel="Kraft (Klasse 1 Marktführer oder 2 Herausforderer) und 💰 Geld grün und „führt“ aus der Korrektur (seit dem Markttief "
               "klar vor dem Index, nahe am Hoch). Long-Setups, Tag, 10 Jahre, robust, E70: Kraft + Geld 1,32 gegen 1,19; "
               "darin führt 1,73 gegen 1,27, in 4 von 4 Abschnitten vorn (🚀 1,61, ⚡ 1,50, Rang ≥ 90 1,48, ⭐ 1,39, "
               "Zahlen grün 1,35, 🏜️ 1,27 – jeweils gegen die übrigen). Zahlen grün ist darum raus. ▲▲▲ gibt es nur, "
               "solange nach einer Korrektur des Markts das Fenster offen ist. Mit E1–E5 (einstieg22, 03.12.2026, Kronleuchter-Exit): "
               f"in der Spitzengruppe ▲▲▲ {_m('dreifach')} ohne, in 4 von 4 Abschnitten vorn; alle Titel +1,05 gegen +0,53, 4 von 4.",
         messung=["rueckenwind.dreifach", "zirkel.dreifach", "rueckenwind_seite.dreifach_liste",
                  "rueckenwind_seite.titel_karten"], pruefer=[], luecke="kein Prüfer"),
    dict(name="Spalten der Rückenwind-Liste", quelle="Micky 01.12.2026: nur Zeichen, die tragen und einen Unterschied "
         "machen, einheitlich; neu 05.12.2026 nach dem heutigen Maß (Entscheidung im Konzept-Doc)",
         regel="Seite Kandidaten · Rangliste neu geordnet (Micky 05.12.2026 abends: „man kann sich hier wirklich schlecht orientieren“): "
               "Kacheln (▲▲▲, Marktführer bis Nachzügler, Branchen), dann nur die Rangordnung; ▲▲▲ als Auswahl neben Alle, "
               "Watchlist, Trade; die ▲▲▲-Tabelle, der Überdehnungs-Block (5 Tabellen) und die Kacheln Überdehnt und An der "
               "50er raus (↘ an der 50er bleibt in der Ansicht Einstiege der Seite Kandidaten, rueckenwind_seite.einstiege_liste). Spalten: Titel (▲▲▲ ◆ 🎯) · Rang "
               "(einzige Zahl) · Einstieg (🟢/🟡/⚪ E1–E6, 🚩, 🐻) · 🌡️ (⚠️ überdehnt · ⏳ wirkt nach · ↗ · ✓ · ↘ · 🤝) · RS "
               "(⭐ 🥷 Pfeil, ohne %) · 🚀 · 💰 · Lage (📈 ✚ 50/200 ↗ 50/200 ✚ 100/350 ↗ 100/350 ⤵ ✚ 10/40 W ↗ 10/40 W ◆ Enge W; "
               "Kreuzungen und Anflug seit 05.12.2026 abends nach einstieg42 – die Kreuzungen nach unten tragen nicht und "
               "fehlen, Micky: „was nicht trägt kommt nicht rein“) · ⚠️ Warnung (🔝 📉 🕳️ ⛈️; Frühstarter ist "
               "der Abschnitt) · 📅 mit Datum, ⚠️ bis 7 Tage. Leer = nichts, kein „–“. 💪 Kraft raus (folgt aus der Klasse). "
               "Zeichenerklärung zum Aufklappen aus ERKLAERUNG – dieselbe Quelle für den Hinweis an der Spalte und Abschnitt 5 "
               "der Systemkarte. Vorher seit 05.12.2026 morgens: Titel · Einstieg mit Stufe · 💪 Kraft (🟢 Spitzengruppe Kraft, sonst ⚪) · RS (⭐ 🥷 Pfeil) · "
               "Momentum (🚀) · 💰 Geldfluss · Lage (📈 Livermores Spalte Aufwärtstrend · ✚ Kreuzung 50/200 heute · ⤵ mehr als 25 % "
               "unter dem 52-Wochen-Schlusshoch) · ⚠️ Warnung (🔝 am Hoch ≤ 3 % · 📉 Schwäche in der Stärke · 🕳️ RS-Linie am "
               "52-Wochen-Tief · Frühstarter · ⛈️ Sturm) · 📅 Zahlen. Maßstab: in Liste und Chart, wer in 4 von 4 Abschnitten vorn liegt "
               "oder in 3 von 4 mit mindestens +0,10 R – und im neuesten Abschnitt 2024–26 vorn, wo er prüfbar ist (Housel-Regel, "
               "10.12.2026); Karte bei 3 von 4 mit kleinerem Abstand; Warnungen spiegelbildlich "
               "(einstieg27–39). Raus 05.12.2026: Volumen-Spalte (🏜️ trocken ohne Vorteil, 🧲 Absorption nur Karte), ⚡ RS-Tempo "
               f"aus der RS-Spalte ({_m('rs_tempo')}, 3 von 4 – Karte auf der Titelseite), 🟡 Einzelgänger/Frühstarter und 🔴 Abwärts "
               f"in der Kraft-Spalte (einstieg33: Einzelgänger +0,39, Nachzügler +0,44 R ohne Unterschied, Frühstarter {_m('vorhut')} als "
               "Warnung). Bis 05.12.2026: Titel · Einstieg · 💪 Kraft · RS (⭐ ⚡ Pfeil) · Momentum (🚀) · 💰 Geldfluss · Volumen "
               "(🏜️ 🧲) · 📅 Zahlen. Gemessen ohne Unterschied und darum raus (Long-Setups, Tag, "
               "10 Jahre, robust, E70; alle 1,23): Lage 🟢 1,23 / 🟡 1,23 · Jahreszeit 1,17–1,27 ohne Ordnung · Halt 🏰 1,25 / "
               "⛈️ 1,20 (stabil, aber klein) · Fundament-Ampel 🟢 1,27 / 🔴 1,29 (nachgebildet ohne Schätzungen, "
               "Eigenkapitalrendite, Institutionen) · Zufluss-Ampel verkehrt, beim Titel und bei der Gruppe (Branche/Sektor: Zufluss 1,21/1,19, Abfluss 1,32/1,42 – darum auch aus Branchen-Tabelle und Zirkel-Übersicht raus, 01.12.2026) · Hoch und ✈️ ohne eigenen Beitrag · Tore R und "
               "O ohne Vorteil · Tor A (Auslöser) mit Stopp gemessen ohne Vorteil: ✓-Tag +0,24 R gegen beliebigen Tag derselben Klasse +0,30 R, in 4 von 4 Abschnitten dahinter (ausloeser_r.py, 01.12.2026); der Stand steht im Setup · 🐺 doppelt zur Klasse · Momentum-Pfeile ungemessen. Auf der Titelseite stehen sie weiter – außer der Fundament-Karte, seit 03.12.2026 entfernt (Micky).",
         messung=["rueckenwind_seite.liste", "rueckenwind_seite.einstiege_kurz", "rueckenwind_seite._ueber_zeichen",
                  "rueckenwind_seite.erklaerung_html", "rueckenwind_seite.erklaerung_karten"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="🩸 Blut auf den Straßen", quelle="Rothschild, Marks (gierig, wenn andere ängstlich sind); Micky 01.12.2026",
         regel="Zeichen statt Ampel: steht seit 21.12.2026 in der Karte Hai-Radar der Seite Lage (vorher Kachel Markt), wenn der VIX-Rang in 10 Jahren ab 80 von 100 liegt, sonst "
               "nichts. Gemessen (Long-Setups, Tag, 10 Jahre, robust, E70): VIX-Rang ab 80 1,62 · 50–80 1,25 · unter 50 1,10; "
               "in 3 von 4 Zeitabschnitten vorn, 2022 nicht (die Angst hielt monatelang an). E1–E5 mit Kronleuchter-Exit (einstieg22, "
               f"03.12.2026): alle Titel {_m('blut')}, 3 von 4; Spitzengruppe +1,48 gegen +0,62, nur 1 von 4. Wirkt auf den ganzen Markt "
               "(Zufall 1,71 gegen 1,10), nicht auf einzelne Titel; 🧲 Absorption trägt bei Angst nicht stärker als sonst.",
         messung=["uebersicht.blut", "lage.angst"], pruefer=[], luecke="kein Prüfer"),
    dict(name="Kanalchart aller Ebenen (Entwurf 5)", quelle="Micky 05.12.2026: „eigentlich kann man alles anhand eines Kanals und mit "
         "gleitenden Durchschnitten darstellen“ – Entwurf 5 freigegeben, „zeige bitte trotzdem immer einen Kanal an“; Option 1: "
         "Woche, 4 Stunden und Stunde genauso; „ich möchte das volumenprofil selbst verankern können. ebenso den avwap. "
         "hier möchte ich auch eine zange bilden können“ (Balkennummer per Maus über der Kerze)",
         regel=f"Tag: ein Jahr. 50er dick blau, 200er grau, 10er und 20er nach Wahl. Kanal = Rücksetzer-Zone {_s('rueck')} ATR "
               f"unter dem {_s('rueck_hoch')}-Tage-Hoch, immer gezeigt: grün, wo der Schluss über der 200er steht (dort kann E5 kommen, wenn das Volumen leise ist), grau, wo nicht. Warnzone "
               f"am Hoch (bis −3 % unter dem 52-Wochen-Schlusshoch), Linie −25 %. Nur was heute gilt (Micky 18.12.2026: „die App auf das Wesentliche reduzieren“): ▲ E1–E9 nur am letzten Schluss, ✚ Kreuzung 50/200 und 100/350 am Tag nur, solange ihr E1-Fenster offen ist ({_s('kreuz_fenster')} Tage; ✚ 4 Std. {_s('kreuz_tage')} Tage), ↗ am ersten Tag eines "
               "Anflugs, der heute noch läuft (≤ 10 Tage), 100er dünn violett (einstieg42), Kauf und Stopp "
               "bzw. die gehaltene Position. Eigene Anker (Micky 05.12.2026) je Titel und Ebene per Balkennummer (Hinweis über der "
               "Kerze, 1 = letzte): AVWAP 1 und AVWAP 2 (avwap.linie, Zange = Fläche dazwischen) und Profil ab dem Anker "
               "(Wertzone 70 %, POC, tiefe.profil); ohne Anker kein Profil (das Jahresprofil war ungemessen). Sein "
               "Werkzeug, Lesekarte – kein Zeichen (AVWAP ohne Edge einstieg23, Profil-Regeln höchstens Karte einstieg32). Unten Volumen "
               "und RS-Linie mit ● ⭐ und ■ 🥷. Kurs, Volumen und RS genau untereinander; Skizze unter dem Chart: Zahlen von heute (Kanal mit Lage des Kurses, 100er über/unter der 350er, Warnzone von–bis), Lage und Warnung der Liste und – seit 06.12.2026 statt einer Legende (Micky: „dann gehe alles durch“) – die Zeichen, die im Chart stehen, je Zeichen das letzte mit Datum und die Anzahl im Bild (kanalchart._im_chart; auf der Woche ✚ ↗ ◆ 10/40). Unter der Kanal-Zeile, was der Kanal für diesen Titel heißt (kanalchart._kanal_bedeutung, Micky 06.12.2026): grün E5/E1, schon drin kein Verkaufsgrund; grau Kauf trägt gemessen nicht (einstieg30: +0,11 R, 0 von 4); andere Ebenen ungemessen. Raus aus "
               "dem Tag: Spanne, Wendehoch, Pivotal Points, Schluchten, Wendepunkte, Zeichenleiste (🏜️), Halt, Grundtrend-Streifen, "
               f"E4-Linie, Flagge (die Überdehnungslinie seit 05.12.2026 abends wieder drin: 350er dünn und „überdehnt ab“ = 350er + {_s('ueber')} ATR 20 rot gestrichelt, nach einstieg41 – die 350er trennt als einzige Linie, Kauf ab {_s('ueber')} ATR {_m('ueberdehnt')}). Woche (2 Jahre, 10er/40er), 4 Stunden (60 Handelstage) und Stunde "
               "(20 Handelstage, je 50/200 Kerzen) dasselbe Bild mit grauem Kanal, ohne Einstiege und ohne ⭐/🥷; die Skizze "
               f"sagt, was auf der Ebene gemessen ist (Woche einstieg40; 4 Stunden und Stunde einstieg50 über nur 2 Jahre: ✚ 50/200 auf 4 Stunden trägt in der Spitzengruppe {_m('k4h')} und über alle Titel {_m('k4h_alle')}, je 3 von 4 (berichtigt 07.12.2026: ohne Scheinkreuzungen am Entstehungstag der 200er) – Marke im 4-Std.-Chart und Zeichen „✚ 50/200 4h · n T“ in Liste und Seite Kandidaten · Kreuzungen, rueckenwind._kreuz_4h; Kanal, ✚ auf der Stunde und Timing ohne Vorteil). "
               "Der alte Zonenchart (zonenchart.py) mit Spanne, Wendehoch, Pivotal Points, Schluchten und Zeichenleiste ist seit "
               "05.12.2026 entfernt.",
         messung=["kanalchart.bild", "kanalchart._skizze", "kanalchart._im_chart", "kanalchart._kanal_lage", "kanalchart._kanal_bedeutung", "kanalchart._skizze_ebene", "kanalchart.kerzen",
                  "kanalchart.nummer", "kanalchart.zeitpunkt", "kanalchart._pos", "avwap.linie", "zonenseite.anker_laden",
                  "zonenseite.anker_setzen"], pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Seite Kandidaten – eine Tabelle für alle Ansichten", quelle="Micky 21.12.2026 (Runde 2 des Entrümpelns, "
         "Skizze freigegeben: „Aa“, „Ba“, Annäherungen „a“)",
         regel="Ein Kopf „Kandidaten · Wen greife ich an?“ mit Stand, darunter einmal die Marktphase (und ⚡ Schub) für alle "
               "Ansichten; der Umschalter nennt die Zahlen (Powerplay voll · nähert sich, Einstiege long · 🐻 short, "
               "Kreuzungen = verschiedene Titel, Watchlist ◆ · 🎯); je Ansicht eine Zeile mit Frage und Zeitebenen. In allen "
               "fünf Ansichten dieselben Spalten in derselben Folge und Breite: Titel · Kurs · Tendenz · 20 Tage · Klasse · Grund · Rang · Einstieg · 🌡️ · "
               "RS · 🚀 · 💰 · Lage · ⚠️ · 📅; Kurs = Schluss des letzten Handelstags und Veränderung zum Vortag, Tendenz = Pfeil der "
               f"letzten {_rwk.TENDENZ_TAGE} Handelstage in ATR (⬆ ab +{_g(_rwk.TENDENZ_STARK)} · ↗ ab +{_g(_rwk.TENDENZ_GRENZE)} · → · ↘ · ⬇, "
               f"reine Anzeige, ungemessen), 20 Tage = Mini-Kurve der letzten {_rwk.VERLAUF_TAGE} Schlüsse (29.12.2026); Grund = warum der Titel hier steht (Powerplay: Verstärker · fehlt; Einstiege: der "
               "Plan; Kreuzungen: Alter oder Anflug), bei Rangliste und Watchlist ohne Grund. Einstiege ist dieselbe Tabelle mit "
               "Häkchen (vorher eigene Tabelle ohne Häkchen), 🤝 bestätigt fällt auch dort heraus. Powerplay: „Nähert sich“ "
               "immer offen. Kreuzungen: Abschnitte zugeklappt, nichts gefiltert. Eine Zeichenerklärung ganz unten, darin die "
               "langen Erklärtexte der Ansichten.",
         messung=["rueckenwind_seite.zaehler", "rueckenwind_seite.ansicht_zeile", "rueckenwind_seite.ansichten_html",
                  "rueckenwind_seite._tabelle_df", "rueckenwind_seite._klasse_text", "rueckenwind_seite.einstiege_liste",
                  "rueckenwind_seite._in_kreuzung", "rueckenwind_seite._e1_heute", "rueckenwind_seite.einstiege_text"],
         pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Seite Kandidaten · Kreuzungen", quelle="Micky 05.12.2026: „dann möchte ich in unserer app eine eigene seite nur mit den "
         "kreuzungen haben … es sollen auch die titel aufgelistet sein, wo sich die linien zum kreuzen nähern“; „was nicht "
         "trägt kommt nicht rein“",
         regel="Ebene Tag und Woche. Je Kreuzung ein Abschnitt: ✚ 50/200 · ✚ 100/350 · ✚ 10/40 W, je 20 Handelstage nach "
               "der Kreuzung mit Alter („heute“, „vor 7 T“), frischeste oben (einstieg46, Micky 06.12.2026: Kauf an den Tagen "
               "1–20 trägt in der Spitzengruppe +0,75 bis +1,21 R; vorher nur am Tag selbst bzw. 4 Wochen) · "
               "↗ 50/200 · ↗ 100/350 (Kreuzung bei gleichem Tempo der letzten 5 Tage in ≤ 10 Tagen) · ↗ 10/40 W (≤ 4 Wochen); "
               "in der Spalte Grund das Alter bzw. bei ↗ „in ≈ n Tagen bzw. Wochen“ (bis 21.12.2026 Spalte „Kreuzung“); die Abschnitte seit 21.12.2026 zugeklappt, die Kopfzeile nennt Zahl und davon die Spitzengruppe; dazu ↩ E1 heute (erster Rücksetzer nach einer der drei "
               "Kreuzungen) und ⏳ E1-Fenster offen (Kreuzung vor ≤ 60 Tagen, kurze Linie oben, der erste Rücksetzer kam noch nicht – seit 06.12.2026 geprüft, vorher zählte auch, wer schon zurückgesetzt hatte). Alle Titel, Spitzengruppe zuerst, sonst wie die Seite Kandidaten · Rangliste (dieselben Zeichen). "
               f"Gemessen einstieg42 (alle Titel +0,59 bis {_m('k100350_tag')}; Spitzengruppe +0,98 bis {_m('k1040_nah_truppe')}). Nur "
               "Long: die Kreuzungen nach unten tragen weder als Warnung (einstieg42: +0,37 gegen +0,42 R) noch als Short "
               "(einstieg43: −0,13 bis −0,21 R nach 20 Tagen, in keiner Sicht vorn).",
         messung=["rueckenwind_seite.kreuzungen_liste", "rueckenwind_seite._kontext",
                  "rueckenwind_seite._zeile"], pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Prüfung Liste gegen Chart", quelle="Micky 07.12.2026: „kontrolliere jeden titel der dort aufgelistet ist und "
         "gleiche ihn mit dem chart ab“; 08.12.2026: „bei jedem titel prüfen, ob die jeweiligen Angaben dahinter stimmen. "
         "Sei es in der liste oder im chart“",
         regel="Seite System, zwei Knöpfe. 1 · Seite Kandidaten · Kreuzungen: jeder Titel jedes Abschnitts gegen die Marken seines Charts "
               "(✚ mit Alter, ↗, ⏳/↩ E1). 2 · Alle Titel: die Listenzeile (Einstieg, Lage, Warnung, Überdehnung, RS) gegen "
               "Chart-Marken und Skizze (▲ am letzten Tag, ✚/↗, % unter dem Hoch für ⤵ und 🔝, ATR über der 350er für ⚠️, ● und ■ "
               "am letzten Tag), dazu die Skizze in sich (Kurs zu 50er/200er, Kanal-Lage, Warnzone). Gefunden und berichtigt "
               "07.12.2026: Scheinkreuzung am Entstehungstag der langen Linie bei jungen Titeln (rueckenwind.kreuzungen).",
         messung=["pruefung.pruefen", "pruefung.pruefen_alle", "pruefung.FORTSCHRITT_JE", "pruefung.RUNDUNG_ATR",
                  "pruefung.RUNDUNG_KURS", "pruefung.RUNDUNG_ANTEIL"], pruefer=[], luecke="ist selbst der Prüfer"),
    dict(name="Hai-Radar · Marktphase", quelle="Micky 08.12.2026: „heute sind keine haie im wasser. es ist ein guter tag "
         "zum surfen. oder, heute sind haie gesichtet worden, bleibt lieber draußen. gelände steigt nicht ist etwas für "
         "risikofreudige surfer“ – „wir finden unseren zuverlässigen hai radar“ – „ja, baue es so ein“",
         regel="🏄 Surfen = Grundtrend steigt · 🌊 Unruhige See = Grundtrend steigt nicht, beide Warnsignale ruhig · 🦈 Haie im Wasser = "
               "Grundtrend steigt nicht, ein Warnsignal laut. Warnsignal Zinsdruck: IEF unter seiner 200er, die tiefer steht als vor 20 "
               f"Tagen; Warnsignal Arbeitsmarkt: Erstanträge (FRED ICSA) im 4-Wochen-Schnitt ≥ {_s('arbeit')} % über dem Tief der 52 Wochen, "
               "eine Woche später bekannt. Stufe der Einstiege: 🏄 und 🌊 wie bisher „Grundtrend steigt“, 🦈 = ⚪. Gemessen "
               f"(einstieg57/58): Einstiege 🏄 {_zahl(_MK['surfen'], True)}, 🌊 {_zahl(_MK['see'], True)}, 🦈 {_zahl(_MK['haie'], True)} ({_MK['haie_verlust']} % voller Verlust); S&P-Absturz ≥ 10 % in 60 "
               "Tagen: 🦈 43 %, 🌊 13 %; Alarm 2008 am 07.01.08, 2022 am 11.02.22. 🌅 Frühzeichen (MACD dreht unter null "
               f"oder Lowry-90-%-Tag) in 🌊: {_m('fruehzeichen')} (einstieg56). Housel-Regel (einstieg62): 2024–26 kein 🦈 – "
               "jüngst ungeprüft; 🏄 gegen 🌊 2024–26 +0,90 gegen +0,99 R (der Grundtrend allein trennt jüngst nicht, die "
               "Trennung trägt der Hai-Radar); 🌅 in 🌊 2024–26 +1,13 gegen +0,63 R. Kein Haifischkäfig (einstieg60: 🌅, ▲▲▲ + 🚩, "
               "RS-Linie am Hoch, 200er steigt – keiner über 0); RS-Linie am Hoch bei 🦈 sagt die Leader nach dem Wechsel "
               "nicht voraus (einstieg61: 6 % unter den 10 % besten gegen 10 % Zufall).",
         messung=["einstieg.ZINS_ETF", "einstieg.ARBEIT_REIHE", "einstieg.ARBEIT_SCHNITT", "einstieg.ARBEIT_JAHR",
                  "einstieg.ARBEIT_SCHWELLE", "einstieg.ARBEIT_VERZUG", "einstieg.MACD_KURZ", "einstieg.MACD_LANG",
                  "einstieg.MACD_SIGNAL", "einstieg.MACD_DREHT", "einstieg.MARKT_MERKEN", "einstieg.PHASEN", "einstieg.PHASE_MESSUNG",
                  "einstieg.LOWRY_AUF", "einstieg.LOWRY_ZWEI", "einstieg.LOWRY_AB", "einstieg.LOWRY_NACH",
                  "einstieg.waechter", "einstieg.fruehzeichen", "einstieg.markt", "einstieg.frei", "einstieg.markt_satz",
                  "einstieg.lowry_stand", "rueckenwind_seite.markt_banner"], pruefer=[],
         luecke="kein Prüfer – nur 2 Bärenmärkte (2008, 2022) und der Crash 2020 in 20 Jahren"),
    dict(name="Zweig-Schub · Schubphase", quelle="Micky 08.12.2026: „welche indikatoren zeigen ein steigendes gelände "
         "an, bevor die masse es sieht“ – gewählt: „Verstärker + Frühstart“, auf Powerplay getrennt zeigen; abends: „frühstart "
         "zurückstufen“ (einstieg54)",
         regel=f"Zweig-Schub im Revier: 10-Tage-EMA von Steigende ÷ (Steigende + Fallende) springt in ≤ {_s('schub_fenster')} Tagen von < {_s('schub_tief_q')} "
               f"auf > {_s('schub_hoch_q')}; {_s('schub_gilt')} Handelstage Schubphase. Verstärker: E1–E7 Kraft · Rang ≥ {_s('rang')} {_m('schub')} (4 von 4); "
               f"Kein Frühstart: vor dem Grundtrend +1,81 R nur in der Fassung {_s('schub_tief')} → {_s('schub_hoch')} % an 2 Wenden, jede gelockerte Hürde fällt "
               "in den Bärenmarkt 2022 (einstieg54); als Verstärker tragen auch die Nachbarn. Kredit, VIX, Breite, A/D-Linie, Deemer, "
               "Lowry, Risikoappetit und MACD tragen nicht (einstieg52/53). 2024–26 +2,23 gegen +0,55 R (einstieg62).",
         messung=["einstieg.SCHUB_TIEF", "einstieg.SCHUB_HOCH", "einstieg.SCHUB_FENSTER", "einstieg.SCHUB_GILT",
                  "einstieg.schub_stand", "einstieg.schub", "einstieg.schub_text", "einstieg.gelaende",
                  "rueckenwind_seite.schub_banner"], pruefer=[], luecke="kein Prüfer – Anzeige und Stufe"),
    dict(name="Seite Kandidaten · Powerplay", quelle="Micky 08.12.2026: „ich möchte eine eigene seite nur für dieses setup haben. damit "
         "es ganz klar hervorsticht. die seite soll Powerplay heißen. da kommen nur die titel drauf, die diese kriterien "
         "erfüllen oder sich diesen kriterien annähern“ – nähert sich = 2 von 3, Einstieg heute oben, ⚪ mit Hinweis, ganz "
         "oben im Menü",
         regel=f"Spitzengruppe = Marktführer oder Herausforderer mit Rang ≥ {_s('rang')}. Verstärker: ✚4h (50er über der 200er auf 4 Stunden, Kreuzung "
               f"≤ {_s('kreuz_tage')} Handelstage), ▲▲▲, 🚩 Rückgewinn (Tag, für die Spitzengruppe im Nachtlauf gerechnet) und seit 13.12.2026 🪶 "
               f"flacher Rücksetzer (Tag: seit dem Hoch des Laufs – ab dem Tief der Bewegung, Schwung ≥ {_s('flach_schwung')} ATR, Lauf ≥ {_s('flach_lauf')} ATR – "
               f"weniger als {_s('flach')} % des Laufs abgegeben; einstieg66: E1–E7 der Spitzengruppe {_m('flach')}, 4 von 4, 2024–26 "
               f"{_m('flach', jung=True)}, unabhängig von ▲▲▲ und 🚩; Fibonacci-Stufen tragen nicht, einstieg65). Mindestens {_s('pp_voll')} von 4 = "
               f"Powerplay ({_pp['voll']}, {_pp['t_voll']} % mit Gewinn statt {_pp['t_ohne']} %, Median {_pp['median']} – einstieg71; rund 5 Fälle je Woche), "
               f"{_s('pp_nah')} von 4 = nähert sich ({_pp['nah']}); alle vier sind selten (0,7 je Woche). "
               "Vorher (08.–13.12.): alle drei = Powerplay, 2 von 3 = nähert sich. einstieg51: Spitzengruppe E1–E7, 2 Jahre: 0 +1,18 · 1 +1,29 · 2 +2,15 (3 von 4) · 3 +3,29 R "
               f"(4 von 4); 10 Jahre ▲▲▲ + 🚩 {_m('dreifach_rueck')} (4 von 4). Steigt der Grundtrend nicht, trägt es nicht (▲▲▲ "
               "+0,07, 🚩 −0,19 R); in 🌊 ohne Haie aber schon: 2024–26 ▲▲▲ +3,08 (n 39), 🚩 +1,63 (n 97) gegen +0,82 R "
               "(einstieg62); kein Frühindikator trägt (8 geprüft).",
         messung=["einstieg.POWERPLAY_RANG", "einstieg.POWERPLAY_NAH", "einstieg.POWERPLAY_VOLL",
                  "einstieg.FLACH_SCHWUNG", "einstieg.FLACH_LAUF", "einstieg.FLACH_RUECK", "einstieg.FLACH_GRENZE",
                  "rueckenwind.flach_tiefe", "rueckenwind._flach_truppe", "rueckenwind.flach", "rueckenwind.powerplay",
                  "rueckenwind.truppe_powerplay", "rueckenwind._rueck_truppe", "rueckenwind_seite.powerplay_liste",
                  "rueckenwind_seite.powerplay_kopf"], pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Housel-Regel · neuester Abschnitt", quelle="Micky 10.12.2026 nach Morgan Housel: „die auswertung der vergangenheit "
         "ist sehr mit vorsicht zu genießen … er empfiehlt daher, sich eher an der jüngsten vergangenheit zu orientieren“ – "
         "gewählt: „Pflicht, wo prüfbar, plus Inventur“",
         regel="Jede Messung zeigt die vier Abschnitte 17-19 / 20-21 / 22-23 / 24-26. Ein Zeichen zählt nur, wenn es auch "
               "im neuesten Abschnitt vorn liegt, sofern er prüfbar ist (≥ 30 Fälle auf beiden Seiten). Fall 1 prüfbar und vorn "
               "→ bleibt · Fall 2 prüfbar und nicht vorn → zurückstufen, auch wenn die älteren Abschnitte es tragen · Fall 3 "
               "unter 30 Fälle → bleibt, „jüngst ungeprüft“, nachprüfen, sobald neue Fälle da sind. Inventur 10.12.2026 "
               "(einstieg62): Fall 1 – ▲▲▲, 🚩, ▲▲▲ + 🚩 addieren sich, ✚4h, Zweig-Schub, 🌅 in 🌊, E1–E7 (E3 und E5 knapp), "
               f"Rang ≥ {_s('rang')} (knapp), Kronleuchter 8 ATR gegen den Maßstab, 🩸 auf Marktebene. Fall 2 – der Grundtrend allein "
               "(🏄 +0,90 gegen 🌊 +0,99 R; ist seit 08.12. keine Bedingung mehr, die Stufe liest den Hai-Radar) und die "
               f"🤝-Sperre für E2/E5 (2024–26 mit 🤝 {_m('uebernahme')}, n 327 – aufgehoben, 🤝 nur gezeigt). Fall 3 – 🦈 "
               "(2024–26 keine Haie).",
         messung=[], pruefer=[], luecke="kein Prüfer – Maßstab der Messungen"),
    dict(name="Seite Kandidaten · Watchlist", quelle="Micky 05.12.2026: „ich möchte noch eine eigene seite watchlist haben. hier "
         "möchte ich titel aus truppen übertragen können, auch aus kreuzungen. und diese soll sich mit trading view "
         "synchronisieren“ – Abgleich einmal täglich wie bisher, Häkchen und zwei Knöpfe, Spalten wie Rangliste plus Klasse",
         regel="Reiter Watchlist nach Kreuzungen: je Liste (Watchlist ◆, Trade 🎯) eine Tabelle mit denselben Zeichen wie die "
               "Seite Kandidaten · Rangliste und der Klasse, in derselben Reihenfolge; Titel ohne Rechnung grau mit Grund. Einfügen (auch "
               "ganze Listen) und mit Häkchen herausnehmen. Auf den Ansichten Rangliste und Kreuzungen der Seite Kandidaten Häkchen je Zeile, dann "
               "„Auf Watchlist ◆“ oder „Auf Trade 🎯“. Abgleich mit TradingView in beide Richtungen täglich um 5:37 Uhr "
               "(geplante Aufgabe, Hinzufügen gewinnt); der Server übernimmt die Änderungen alle 10 Minuten.",
         messung=["rueckenwind_seite.watchlist_liste", "rueckenwind_seite.ticker_aus_link", "rueckenwind_seite.abgleich_zeile",
                  "watchlists.setzen", "watchlists.einfuegen", "watchlists.anwenden"], pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Spitzenreiter · Markt-Ampel", quelle="Martin Luk (Video Tradermacher 03.12.2026); Micky 05.12.2026: ersetzt die "
         "alte Markt-Ampel (Spitze und Breite im Notizbuch, gemessen ohne Vorteil, einstieg27)",
         regel="Ebene Tag. Liste: die 100 Titel des Reviers mit der höchsten Rendite über 22 Tage, gebildet vor 10 Handelstagen "
               "(Luks Scanner ADR ≥ 5 %, Dollar-Umsatz ≥ 50 Mio $; unter 50 Titeln die weite Fassung ADR ≥ 4 %, ≥ 10 Mio $). "
               "Krank = Schluss unter dem EMA 20. 🟢 unter 30 % krank · 🟡 30–50 % · 🔴 darüber. Gemessen (einstieg38, 10 Jahre, "
               "Kronleuchter-Exit): Einstiege der Spitzengruppe bei 🟢 +1,00 gegen +0,75 R, 4 von 4 (Luks Fassung +1,09 R); bei 30–50 % "
               f"+0,45 R, 0 von 4. Neu gemessen 06.12.2026 (einstieg47, E1–E7 von heute, Kraft mit Rang ≥ {_s('rang')}): bei steigendem "
               "Grundtrend 🟢 +1,11 · 🟡 +1,02 · 🔴 +0,69 R (je 4 von 4); ohne steigenden Grundtrend tragen sie auch bei 🟢 nicht "
               "(fallende 200er +0,02 R) – der Grundtrend entscheidet, die Spitzenreiter stufen ab. Feedback: Anteil der Einstiege mit voller Stufe der letzten 20 Handelstage (Vorwärts-Protokoll), "
               "die am Anfangsstopp ausgestoppt sind – ab 40 % Warnung (−0,19 R, 0 von 4; selten), ab 10 Einstiegen. Short nach "
               "Luks Umschalten trägt mit Kauf am Schluss nicht (schwache Erholung −0,40 R). Die alte Ampel steht als Lesekarte "
               "und bestimmt nur noch das Fenster der Korrektur.",
         messung=["anfuehrer.zustand", "anfuehrer.feedback", "uebersicht._anfuehrer_karte"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Tiefenanalyse: Struktur nach Livermore, Profilbild nach Dalton",
         quelle="Livermore (Market Key), Dalton (Mind Over Markets), Titel-Analyse; auf Livermore umgestellt Micky 26.11.2026",
         regel="Struktur aus derselben Fährte wie Titelseite und Chart (zonenseite.rechnen): Lage nach Livermores Spalte, "
               "Kantenkarte (Wendehoch oben, Unterkante, nächster stehender Wendepunkt darüber und darunter, Zahl "
               "der stehenden Pivotal Points), Spanne und Phase der Tagesebene, Setup mit Position 1 an der Kante und Position 2 bei "
               "📒, Kipp-Zone je 1 ATR um die Kante, Einigkeit der Ebenen, Fallen (Spring, Upthrust, Fehlausbruch). "
               "Profilbild nach Dalton als Zeichen: das Profil der Spanne wie im Chart (ohne Spanne ab "
               "dem letzten Pivotal Point unten) mit Wertzone 70 %, Lage des Kurses, Knoten, dünnen Zonen, Einzeldrucken; "
               "alte Wertzone = letzte Balance ab 10 Kerzen vor dem Anker.",
         messung=["analyse_seite.livermore_zeilen", "analyse_seite.gelaende_zeilen", "analyse_seite.rechnen",
                  "zonen.profil_details", "tiefe.alte_balance"], pruefer=[],
         luecke="kein Prüfer – Anzeige"),
    dict(name="Tiefenanalyse: Wertwanderung", quelle="Dalton (überlappender Wert), Titel-Analyse",
         regel="POC und Wertzone je Kerze aus feineren Kerzen (Tag aus 30 Minuten, Woche aus Stunden), 6 Klassen zur "
               "vorigen; Treppe ab 3 POCs in Folge, Ballen = letzte 5 POCs innerhalb 1 ATR, Abtasten = Schluss außerhalb "
               "der vorigen Wertzone mit eigenem POC darin, nackte POCs der letzten 60 Kerzen.",
         messung=["tiefe.wanderung", "tiefe.klasse", "marketprofile.klasse", "analyse_seite.wander_zeilen"], pruefer=[],
         luecke="kein Prüfer – neu aus der Titel-Analyse"),
    dict(name="Tiefenanalyse: Stärke in der Schwäche, CMF, Sektor-Rang", quelle="O'Neil, Chaikin, Titel-Analyse",
         regel="Stärke in der Schwäche: besser als der S&P 500 an seinen Distributionstagen der "
               "letzten 25 Sitzungen, an der Mehrheit ⭐. CMF 20 Tage, über +0,05 Zufluss, unter −0,05 Abfluss. Sektor-Rang "
               "der 11 Sektor-ETFs über 1M/3M/6M, im Mittel bis 3,5 🌞, ab 8 ❄️. AVWAP und Zange als Zeichen seit 03.12.2026 "
               "entfernt (einstieg23.py, ohne Edge); im Chart seit 05.12.2026 nur ab Mickys eigenen Ankern.",
         messung=["tiefe.cmf", "tiefe.sektor_rang", "tiefe.leistung", "analyse_seite.rs_zeilen", "analyse_seite.geld_zeilen",
                  "analyse_seite.seite_analyse"], pruefer=[],
         luecke="kein Prüfer – neu aus der Titel-Analyse"),
    dict(name="Spannen, Phasen und das eine Profil (schlankes Cockpit)", quelle="Livermore, Minervini, O'Neil, Kullamägi, Dalton, Micky 22./25.11.2026",
         regel="Woche und Tag: Livermores Spanne (vcp_zone.zone, livermore.spanne – Oberkante = letzter Pivotal Point "
               "oben = Wendehoch, Unterkante = letzter Pivotal Point unten; Name „Spanne“), während eines "
               "Ausbruchs (4 Wochen, in Zeit auf jeder Ebene, solange Livermore keinen neuen Pivotal Point oben einträgt) die "
               "Spanne, aus der er kam – ist ihr Wendehoch gefallen, als alte Spanne mit altem Wendehoch. Wendehoch und Unterkante "
               "stehen, bis ein Schluss 1 ATR jenseits liegt (Regel 1, livermore.steht – dieselben wie im Lagebericht, "
               "27.11.2026); am Wendehoch = in der Kipp-Zone. Alle vier Ebenen: Livermores Notizbuch auf ihren eigenen "
               "Kerzen ab NOTIZBUCH_MIN Kerzen, darunter zu wenig Kerzen (kein zweites Messgerät). Die Einigkeit der "
               "Ebenen ist entfallen (04.12.2026, Funktion 05.12.2026 entfernt). Die Spanne beschreibt nur noch (02.12.2026): "
               "der Trade kommt aus den Einstiegen E1–E5 bzw. dem gestürzten Spitzenreiter (zonen.trade, eigene Einträge) – Ausbruch, "
               f"Rücktest und Bruch der Unterkante lösen nichts mehr aus (gemessen ohne Vorteil); Risiko-Ampel bis {_s('max_stopp')} %. Ein Profil je "
               "Ebene ab Beginn der Spanne; ohne Spanne ab dem letzten Pivotal Point unten (26.11.2026, vorher Dalton-Balance); "
               "die eigene Balken-Nr. geht vor. Im Chart nur das Volumen, die Zeit (Market Profile) per Schalter. "
               "PbD-Kette nach Vorwald am 22.11.2026 entfernt.",
         messung=["zonen.basis", "zonen.lage", "zonen.trade", "zonen.fuehrte", "zonen.profil_details"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Zirkel: Stärke, Schwäche, Momentum, Balance und Disbalance", quelle="Weinstein, Wyckoff, Dalton, Kullamägi, Micky 22.11.2026",
         regel="Vier Phasen je Woche (Basis, Aufwärts, Verteilung, Abwärts); jede trägt den Keim des Gegenteils: in Basis "
               "und Abwärts keimt die Stärke, in Aufwärts und Verteilung die Schwäche. Titelseite: eine Zeile im Bericht "
               "(Jahreszeit, Dauer, Halt; „trägt“ / „Keim“ im Hinweis); Liste: Phase, Keim (🌱/🍂). Momentum nach Kullamägi: Rendite über 22, 67, 126 Tage, die "
               "besten 2 % des Reviers je Fenster = 🚀.",
         messung=["zeichen.zirkel", "zeichen.kurz", "rueckenwind.rechnen"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Wendepunkte", quelle="Livermore (Pivotal Points), Micky 25./26.11.2026 (vorher Swing-Kanten nach O'Neil/Dalton)",
         regel="Eine Rechnung (Micky 26.11.2026): livermore.offene liefert jeden Pivotal Point der letzten 2 Jahre, der "
               "noch steht – durchbrochen erst bei einem Schluss 1 ATR jenseits (Livermores 3 Punkte); daraus Kantenkarte, "
               "Wendepunkte (✈️ seit 04.12.2026 raus). Wörterbuch: Wendehoch = letzter Pivotal Point oben, Unterkante = letzter unten, über dem "
               "Kurs eine Decke, darunter ein Boden, in Richtung des Setups das Ziel. Innerhalb ½ ATR ein Wendepunkt "
               "(Gewicht = so viele Pivotal Points). Je Richtung die 2 nächsten geben das Ziel des Plans (short: "
               "der nächste Boden). Im Chart steht jeder als Linie bis zum rechten Rand, kräftig Wendehoch, Unterkante und je "
               "die nächste Decke und der nächste Boden, die übrigen blass.",
         messung=["livermore.offene", "livermore.front", "livermore.stellungen"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Kerzenfarben", quelle="Micky 04.12.2026 („die letzte Kerze auf Wochenebene war grün“)",
         regel="Im Lagebericht je Ebene die letzte abgeschlossene Kerze mit Datum (grün, rot, Doji); in der Woche dazu "
               "die laufende Woche „bisher“, solange sie nicht zu Ende ist. Nur Anzeige. Die Zwei-Kerzen-Regel, "
               "Gegenzeichen und tore.py sind seit 04.12.2026 entfernt; die drei Tore (Richtung → Ort → Auslöser) "
               "entfielen 02.12.2026 (ausloeser_r.py: ✓-Tag +0,24 R gegen beliebigen Tag +0,30 R).",
         messung=["bericht.kerze"], pruefer=[], luecke="kein Prüfer – Anzeige"),
    dict(name="Lagebericht über vier Ebenen", quelle="Micky 26.11.2026 (Analyse HWM); verschlankt 04.12.2026 (Micky: „auf "
         "der Titelseite ist sehr viel Altes drin und gemischt“)",
         regel="Woche, Tag, 4 Stunden (wie TradingView: 9:30–13:30 und 13:30–16:00 New York, aus 30 Minuten) und Stunde "
               "je eine kurze Karte aus Livermores Notizbuch auf den Kerzen der Ebene: Kerze mit Datum, Lage (🟢 Aufwärts · "
               "🟡 Pause · 🔴 Abwärts), Wendehoch und Unterkante, nächste Decke und nächster Boden. Gekennzeichnet als "
               f"„Hinweis, kein Signal“ – gemessen (einstieg27/28): 📈 Lage Tag Aufwärtstrend trägt ({_m('lage_auf')}) und 🚩 Rückgewinn ({_zahl(_V['rueck']['mit'], True)}) – Wendehoch, Kanten und Livermores Einstieg ohne Vorteil (05.12.2026; vorher stand hier fälschlich „ungemessen“). Entfallen 04.12.2026: Leiter, Treppe, alte Plattform, Abpraller, Drittel und Chop, Abstand zum "
               "52-Wochen-Hoch in der Woche (eine Zahl: „Hoch“ in der Strömung, Schlusskurs), Gegenzeichen, Einigkeit im "
               "Urteil, Kante und Short-Kante unter „Beobachten“.",
         messung=["bericht.alle", "bericht.ebene", "bericht.saetze", "bericht.kurzurteil", "tiefe.vier_stunden",
                  "zonenseite.lagebericht"], pruefer=[], luecke="kein Prüfer – Karte (einstieg27/28 gemessen)"),
    dict(name="Alarm für TradingView 🔔", quelle="Micky 27.11.2026; neu 04.12.2026 aus unserem System",
         regel="Unter „🔔 Beobachten“ stehen die Linien, an denen Micky selbst bei TradingView Alarm setzt – dann "
               "hinschauen, gekauft wird am Schluss, wenn der Einstieg feuert. Long: ist heute ein Einstieg da, sein Plan; "
               "sonst E1/E5 Rücksetzer-Zone (oberer Rand, abwärts; E1 nur über der 50er, E5 über der 200er – seit 05.12.2026), E6 Flaggenhoch einer Flagge, die "
               "sich bildet (aufwärts), E4 52-Wochen-Schlusshoch mit der Pause in Tagen (aufwärts). E2 und E3 haben keine "
               "Preislinie. Short: nur der gestürzte Spitzenreiter. Vorher (bis 04.12.2026) stand hier die Kante (Wendehoch bzw. "
               "Unterkante) – Livermores Einstieg, gemessen ohne Vorteil (einstieg27: +0,34 R gegen +0,42 am beliebigen "
               "Tag). Einstieg am Schluss statt Sharps Stopp-Kauf: Messung 26.11.2026 (+0,16 R gegen +0,10 bis +0,11 R).",
         messung=["bericht.beobachten", "zonenseite._beobachten_html"], pruefer=[], luecke="kein Prüfer"),
    dict(name="Abpraller (Dochte stärken ein Wendepunkt)", quelle="Harry Sharp, Micky 26.11.2026",
         regel="Eine Kerze nach dem Pivotal Point, deren Hoch bis ¼ ATR an eine Decke kam und deren Schluss darunter "
               "blieb, ist ein Abpraller (am Boden gespiegelt); im Etikett neben dem Gewicht als 🛡 mit der Zahl.",
         messung=["livermore.abpraller", "livermore.gruppen"], pruefer=[], luecke="kein Prüfer"),
    dict(name="Morgenmeldung: Einstiege", quelle="Micky 17.11.2026, umgestellt 22.11.2026 (Rangordnung), 02.12.2026 (E1–E5), 04.12.2026 (alle, Folge nach einstieg24)",
         regel="Nach dem Nachtlauf eine Meldung aufs Handy (in Teilen, wenn sie zu lang ist): zuerst der Grundtrend (S&P 500 "
               "steigt oder nicht), dann alle 🟢 und 🟡 Long mit einem Einstieg E1–E6 am letzten Schluss einzeln, ⚪ nur "
               "gezählt; in der Stufe ▲▲▲ zuerst, dann Enge 0,5–0,8, dann der Rest, je nach Klasse – und alle Short "
               "(gestürzter Spitzenreiter, Nachzügler zuerst); je Titel "
               "Kürzel mit Firmenname (daten.kurzname), Stufe und Einstieg, Klasse, ▲▲▲, Plan (Kauf am "
               f"Schluss, Stopp {_s('stopp')} ATR, Risiko-Ampel); ohne Einstieg sagt die Meldung das.",
         messung=["zirkel.heisse", "zirkel.einstieg_wort", "daten.kurzname"], pruefer=[], luecke="kein Prüfer – nichts gefiltert"),
    dict(name="Einstiege E1–E9 mit Stufe", quelle="Messungen 01./02.12.2026, 04.12.2026 und 05.12.2026 (werkzeuge/messung/einstieg*.py, "
         "kreuz_*.py, ausloeser_r.py), Micky 02.12.2026 („so machen wir es“, 3 ATR), 05.12.2026 („Ja, als E7 Kreuzung“, „E1 auf alle drei erweitern“), 28.12.2026 („a“: E8 Ausbruch aus der Konsolidierung, einstieg75; „a also einstieg e9“: E9 Rückkehr über die 200er, einstieg76); Minervini, Crabel, Kullamägi, O'Neil",
         regel=f"Ebene Tag, Kauf am Schluss des Signaltags, Stopp {_s('stopp')} ATR (ATR 14 Tage) darunter. E1 erster Rücksetzer nach "
               "einer Kreuzung 50/200, 100/350 oder 10/40 W (seit 05.12.2026 alle drei, einstieg45: +0,92 R alt, Kronleuchter "
               "Spitzengruppe +1,07; vorher nur 100/350) "
               f"(innerhalb {_s('kreuz_fenster')} Tagen der erste Tag {_s('rueck')} ATR unter dem {_s('rueck_hoch')}-Tage-Hoch, über der 50er) · "
               f"E2 Enge (ATR {_s('enge_kurz')} Tage unter {_s('enge')} % der ATR {_s('enge_lang')} Tage, über der 50er) · E3 Erwachen aus dem Mittelfeld (seit 14.12.2026: Eröffnung ≥ {_s('gap')} % über dem "
               f"Vortag, Volumen ≥ {_s('gap_vol')}×, vorher nicht ruhig – {_s('ruhig')} –, nur Rang {_s('e3_rang')} voll, sonst ohne; "
               f"einstieg69/70: {_e3}, 3 von 4, 2024–26 +1,31 R, n 72; ruhige Titel +0,42 – der Dornröschen-EP trägt nicht, einstieg68; "
               f"vorher das alte E3 EP-Gap in der Stärke, Rang ≥ 70 2024–26 nur +0,49 gegen +0,41 R) · E4 erstes 52-Wochen-Schlusshoch nach Base ≥ {_s('base')} Tage · E5 leiser Rücksetzer "
               f"({_s('rueck')} ATR unter dem {_s('rueck_hoch')}-Tage-Hoch, über der 200er – seit 05.12.2026, vorher über der 50er; einstieg30: unter der "
               f"50er über der 200er in der Spitzengruppe {_m('e5_unter50')}, 4 von 4 –, Volumen {_s('leise_tage')} Tage unter {_s('leise')} % des 50-Tage-Schnitts) · E6 Flagge "
               f"(04.12.2026: erster Schluss über dem Flaggenhoch, Stange ≥ +{_s('flagge_stange')} % in ≤ {_s('flagge_stange_tage')} Tagen, Flagge {_s('flagge_tage')} Tage, Rückgang "
               f"≤ {_s('flagge_tiefe')} % und ≤ ½ Stange, über der 50er, Volumen über dem 50-Tage-Schnitt; Spitzengruppe +0,45 R nach 70 T, mit "
               "Kronleuchter-Exit +0,77) · E7 Kreuzung (05.12.2026: Kauf am Tag der Kreuzung 50/200 oder 100/350 bzw. am Ende "
               f"der Kreuzungswoche 10/40, Regel wie ✚; einstieg45: +0,86 R alt, Kronleuchter Spitzengruppe +1,16, alle {_m('e7_alle')}; "
               "91–93 % setzen danach zurück, der Rücksetzer – E1 – ist nicht stärker, einstieg44) · E8 Ausbruch aus der Konsolidierung "
               f"(28.12.2026, einstieg75: Hoch vor {_s('kons_tage')} Tagen, seitdem {_s('kons_tiefe')} % des letzten Laufs abgegeben – Lauf ab dem letzten Schwungtief, "
               f"Schwung ≥ {_s('flach_schwung')} ATR wie bei 🪶 –, heute erster Schluss darüber, Volumen über dem 50-Tage-Schnitt; Spitzengruppe +0,92 R, n 454, 3 von 4, "
               "gegen E1–E7 derselben Messung +0,65; Tiefe vom Hoch trennt nicht, ab 50 % des Laufs +0,46, Wiederanlauf nach 🪶 +0,70 – kein Einstieg) · "
               f"E9 Rückkehr über die 200er (28.12.2026, einstieg76: Schluss über der 200er, gestern darunter, nur ab Rang {_s('rang')} voll, sonst ohne; "
               f"Spitzengruppe +0,85 R, n 1.483, 3 von 4, 2024–26 +1,16; nach ≥ {_s('e9_lang')} Schlüssen darunter +1,18 R und vorn in der Folge; "
               "10er, 20er, 50er und Surfen an 10er/20er ohne Vorteil). 🤝 Übernahme sperrte E2 und E5 vom 04.12. bis 10.12.2026 (einstieg24: mit 🤝 −1,57 R, ohne +0,58); Housel-Regel "
               f"(einstieg62): 2024–26 mit 🤝 {_m('uebernahme')} (n 327) – nur noch gezeigt. Stufe "
               "(04.12.2026, einstieg24 mit Kronleuchter-Exit): 🟢 voll = Spitzengruppe Kraft (Klasse 1–2), Grundtrend steigt (S&P "
               f"500 über seiner 200-Tage-Linie, die höher steht als vor {_s('gelaende_vergleich')} Tagen; einstieg48: unter 12 Fassungen mit die beste – Trennung +0,73 R, Puffer 1 % +0,77 nur durch −1…0 % mit 1 von 4, Nasdaq gleich, 50er und Breite trennen nicht), Rang ≥ {_s('rang')} ("
               f"{_baender()}) · 🟡 schwächer = dasselbe mit Rang unter {_s('rang')} ({_m('schwach')}) · ⚪ ohne gemessenen Vorteil, mit Grund "
               f"(Rang ≥ 90 ohne Kraft nur +0,56). Folge in der Stufe: ▲▲▲ ({_m('dreifach')}, 4 von 4), 🪶 flacher Rücksetzer (einstieg66, {_m('flach')}) und 🚩 Rückgewinn (einstieg28: Wendehoch gefallen, "
               f"ältere Wendepunkt darüber, {_m('rueck')}, 4 von 4; trägt in E2, E5, E6), dann Enge 0,5–0,8 (+1,07 / +0,85, "
               "3 von 4), Rest; Rang und E-Nummer ordnen nicht. Vorher (02.12.): voll erst ab Rang 90, gemessen mit festem "
               "Ausstieg nach 70 Tagen. Damals (02.12.) gemessen in der Spitzengruppe, Spitzengruppe Kraft, Grundtrend steigt (Ø R, "
               "Gewinne bei 10 R gekappt; beliebiger Tag +0,16 / +0,38): E1 +0,43 / +0,86 · E2 +0,33 / +0,83 · altes E3 +0,32 / "
               "+0,71 · E4 +0,28 / +0,66 · E5 +0,25 / +0,54 (20 / 70 Tage). Heute gilt für Name, Regel und Zahl die eine Quelle einstieg.EINSTIEG_KARTE (Kronleuchter-Exit, 14.12.2026). Ohne Edge und darum keine Einstiege: Auslöser "
               "an der Kante, Ausbruch, Kauf am Hoch, Rücksetzer an die 20er, Wendetag, NR7, Innenstab, Pocket Pivot, "
               "eingequetscht, Kreuzung 20/70, Ausstieg und Short an der Gegenkreuzung. Stopp-Abstand gemessen 1,5–5 ATR: "
               "bestes Feld 2–3 ATR. Gezeigt, nicht gefiltert.",
         messung=["einstieg.signale", "einstieg.plan", "einstieg.gelaende", "einstieg.stufe",
                  "zonen.trade", "zonen.plan_kurz", "zirkel.stufe", "zirkel.einstieg_wort",
                  "einstieg.verlauf", "einstieg.kreuz_reihen", "einstieg.folge_gruppe", "einstieg.flagge_letzte", "livermore.rueckeroberung", "zirkel.trade_wort", "zonenseite._urteil", "zonenseite._setup_html", "zonenseite.einstieg_karten"], pruefer=[], luecke="kein Prüfer"),
    dict(name="🤝 Übernahme? (Kurs festgenagelt)", quelle="Micky 03.12.2026 (SLN und SGRY als E2 Enge und überdehnt: Fehlsignal)",
         regel="Schwankung der letzten 5 Tage höchstens 1 % des Kurses und höchstens ein Drittel der üblichen (Median des "
               "Jahres davor ohne die letzten 20 Tage), Spanne der Schlusskurse 5 Tage höchstens 3 % → 🤝 Übernahme? am "
               "Einstieg, in der Spalte Überdehnung, im Überdehnungsblock und in Karte 1. Gezeigt, nicht gefiltert (die Sperre für "
               f"E2/E5 vom 04.12. ist seit 10.12.2026 aufgehoben: 2024–26 mit 🤝 {_m('uebernahme')}, einstieg62); "
               "geprüft an SLN (Merck KGaA), SGRY (HealthSpan), PTC (Schneider), QGEN (EQT), PAG (Penske/Mitsui) und ITGR, TECH, UTZ, HZO. Nicht gemessen in R.",
         messung=["einstieg.uebernahme", "rueckenwind._uebernahme"], pruefer=[], luecke="kein Prüfer"),
    dict(name="🤝 Übernahme bestätigt (SEC)", quelle="Micky 20.12.2026 („übernahmen können ja nicht gehandelt werden. die "
         "enge entsteht hier ja, weil der kurs eingefroren ist“)",
         regel="Nur für festgenagelte Titel (🤝 Übernahme?) fragt der Nachtlauf einmal am Tag die SEC: hat das Zielunternehmen "
               "in den letzten 270 Tagen ein Übernahmeangebot (SC 14D9, SC 14D9C, SC TO-C, SC TO-T) oder eine Fusion zur "
               "Abstimmung (PREM14A, DEFM14A, PREM14C, DEFM14C) eingereicht → „🤝 Übernahme bestätigt – nicht handelbar“: kein "
               "Einstieg, der Titel fehlt in Powerplay, Einstiegen und Kreuzungen; in den Rangliste steht er in einem eigenen "
               "Abschnitt, in der Watchlist grau mit Grund, auf der Titelseite rot in Karte 1. Ohne SEC-Beleg bleibt 🤝 nur "
               "ein Zeichen (2024–26 festgenagelt ohne Beleg besser als ohne 🤝). Keine Messung: der Kurs hängt am Angebotspreis.",
         messung=["quellen.sec_uebernahme", "rueckenwind._uebernahme_sec", "rueckenwind_seite.uebernahme_text"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name=f"Überdehnung (350er + {_s('ueber')} ATR)", quelle="Curtis Faith, Way of the Turtle (2007): ATR Channel Breakout "
         "350er + 7 ATR 20; gemessen einstieg15–19 (Micky 03.12.2026: „ständig den Überblick … wer sich auf eine "
         "Überdehnung zubewegt … ob normalisiert“)",
         regel=f"Abstand des Tagesschlusses zur 350-Tage-Linie in ATR 20 (Wilder). ⚠️ überdehnt ab {_s('ueber')} ATR: dort zu kaufen "
               "ist der schlechteste Einstieg (+0,23 statt +0,41 R nach 70 T, 3 von 4 Abschnitten; heutiges Maß einstieg41: "
               f"{_m('ueberdehnt')}), ein Short verliert "
               "trotzdem (−0,24 R). ⏳ wirkt nach (bis 05.12.2026 ⚠️), bis der Kurs die 50er berührt (auch E5 danach schwächer); ✓ "
               f"normalisiert 20 Tage ab der Berührung (Kauf dort +0,45 R); ↗ nähert sich bei {_s('ueber_nah')}–10 ATR (nur Hinweis, "
               f"+0,52 R). ↘ an der 50er: wirkt nach und heute höchstens {_s('an50')} ATR über der 50er, oder heute normalisiert "
               "(+0,46 R) – eigene Gruppe auf der Seite Kandidaten · Einstiege, Zeichen in der Liste, im Einstieg „· ↘ an der 50er“ und in der Morgenmeldung (Marktführer, Herausforderer, "
               "Watchlist, Trade einzeln, die übrigen als Zahl); im Einstieg sonst „· ⚠️ überdehnt“. Die klassischen Zeichen (Climax-Tag, RSI 80, +25 % in 15 Tagen, 25 % über der 50er, "
               "Bollinger) tragen als Warnung nicht.",
         messung=["einstieg.ueberdehnung", "einstieg.ueberdehnung_wort", "rueckenwind._ueberdehnung",
                  "rueckenwind_seite.einstiege_liste", "zirkel.ueberdehnung_meldung"], pruefer=[], luecke="kein Prüfer"),
    dict(name="Chart · gemessene Orientierung der Einstiege", quelle="Micky 03.12.2026 (Entwurf 2 an HWM freigegeben: „nur "
         "gemessene Orientierung … aber Decke, Wendehoch, Boden, Unterkante behalten“)",
         regel="Ebene Tag (Runde 3, 29.12.2026): oben die Ampelleiste (Markt, Spitzengruppe mit Rang, Einstieg feuert / nah / keiner, "
               "dazu ⚠️ Überdehnung, 🚩, 🤝, 📅), unter dem Chart Wie nah ist ein Einstieg? (je E1–E9 die Zahl hinter der Regel; "
               f"feuert und nah offen, weit aufklappbar) und Plan (Kauf, Stopp {_s('stopp')} ATR oder Stopp-Abstand, Hinterherlauf), "
               "aufklappbar Wo stehe ich? (Grundtrend, Spitzengruppe, Rang, Lage), die vier Ebenen, 🔔 Beobachten, Story. Im Chart: Grundtrend-Streifen, E1–E5 als Plakette am Signaltag (dieselbe Rechnung wie das "
               f"Signal), {_s('rueck_hoch')}-Tage-Hoch mit Rücksetzer-Zone {_s('rueck')} ATR, 50er · 100er · 350er, E4-Linie (52W-Schlusshoch, "
               "Base in Tagen), Hinterherlauf-Zone (Kurs am Hoch wie rs), Enge-Band. Livermores Wendepunkte bleiben; liegt "
               "eine bis 1 ATR an einer dieser Linien, steht sie in deren Etikett. Kipp-Zone, Ziel des Plans, 📒 und "
               "🦊 in der Zeichenleiste entfallen (nicht gemessen).",
         messung=["einstieg.naehe", "einstieg.gelaende_reihe", "zonenseite.einstieg_karten"], pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Vorwärts-Protokoll der Einstiege", quelle="Micky 02.12.2026 (die echte Bestätigung kommt erst mit neuen Daten)",
         regel="Jeder Einstieg E1–E5 und jeder gestürzte Spitzenreiter des Nachtlaufs wird am Signaltag mit Kurs, Stopp, "
               "Stufe, Klasse, Rang und Grundtrend abgelegt (daten/einstiege, nur Mac und Server) und nach 20 und 70 "
               "Handelstagen gerechnet wie in der Messung (Ausstieg am Stopp oder am Schluss nach N Tagen, Gewinne bei "
               "10 R gekappt); die Seite Kandidaten · Einstiege zeigt je Einstieg und Stufe Ø R, Treffer und den gemessenen Wert.",
         messung=["einstieg.protokollieren", "einstieg.protokoll_auswerten", "einstieg._r", "rueckenwind_seite.protokoll_block"],
         pruefer=[], luecke="kein Prüfer"),
    dict(name="Short: gestürzter Spitzenreiter", quelle="O'Neil/Morales (How to Make Money Selling Stocks Short; Short-Selling with "
         "the O'Neil Disciples), Weinstein (Stufe 4); Micky 30.11.2026",
         regel="Ebene Tag, Stufe 4 an der 150-Tage-Linie (30 Wochen). Spitzenreiter: an einem Tag der letzten 9 Monate stand das Hoch "
               "mindestens doppelt so hoch wie das tiefste Tief der 252 Tage davor · Stufe 4: Schluss unter der 150-Tage-"
               "Linie, die tiefer liegt als vor 20 Tagen · Erholung: in den letzten 10 Tagen ein Hoch bis 1 % an die fallende "
               "20- oder 50-Tage-Linie · Auslöser: Schluss unter dem Vortagestief und unter dieser Linie (der erste binnen 10 "
               f"Tagen) · Stopp über dem höchsten Hoch der 10 Tage · eine Position, raus am Schluss von Tag {_s('short')}. Umfeld daneben: "
               "🟢 nur, wenn der S&P 500 10–20 % unter seinem 52-Wochen-Hoch steht (zirkel.short_gelaende). Robust gemessen "
               "(realisiert in R nach 5 Tagen, vor Kosten): Zufall short −0,038, Abbruch −0,066, Spitzenreiter −0,003; in der "
               "Korrektur +0,136 (vor allem 2022, in den kurzen Korrekturen 2018, 2020, 2025 besser als Zufall, aber im Minus). "
               "Durchgefallen: früher Einstieg an der rechten Schulter (−0,12), Ausstieg bei Ausverkauf, Gegenbewegung oder "
               f"20-Tage-Linie (alle schwächer als Tag {_s('short')}), verworfene Zahlen (−0,05), Short nach parabolischem Anstieg im "
               "steigenden Markt (≈ 0) und nahe am Hoch.",
         messung=["zonen.anfuehrer_short", "zonen.trade", "zirkel.short_gelaende"], pruefer=[], luecke="kein Prüfer"),

    dict(name="Zirkel-Lauf", quelle="Micky 22.11.2026 (löst den Kartentisch ab)",
         regel="Jede Nacht für Revier und Watchlist aus den Tageskursen: Kreislauf (Phase, Zeichen, Keime), der Einstieg E1–E5 "
               "bzw. der gestürzte Spitzenreiter (zonen.trade) mit Vorwärts-Protokoll, 52-Wochen-Hoch bzw. -Tief (Hochs gegen Tiefs) und der "
               "Zirkel der Indizes für die Markt-Ampel; dazu die Positionen des Depots. Gruppen-Listen und Spalte "
               "„Einstieg“ der Liste lesen daraus.",
         messung=["zirkel.rechnen", "zirkel.liste", "zirkel.feld", "zirkel.barometer", "rueckenwind_seite.setups"],
         pruefer=[],
         luecke="kein Prüfer"),
    dict(name="Rudel und Kursverwandte", quelle="eigene Messung (Gleichlauf nach Abzug des Marktes)",
         regel="Kursverwandte: die 5 Titel mit dem engsten Gleichlauf – eng ab 0,50, mittel ab 0,35; Themen-Gruppen ab "
               "0,40 und 5 Titeln.",
         messung=["rudel._rechnen", "rudel.rudel"], pruefer=[],
         luecke="kein Prüfer – Zeichen am Rand, kein Urteil"),
]

# ── Meister (recherchiert 14.11.2026) ───────────────────────────────────────────────────────────────────────────


# ── Anleitungen für die Prüfer ──────────────────────────────────────────────────────────────────────────────────










# ── Inventur: jede feste Regel im Code gehört einem Eintrag der Karte (Generalinventur, Micky 15.11.2026) ──────────
# Eine feste Regel = eine Konstante auf Modulebene mit einer Zahl (Schwelle, Fenster, Faktor). Sie gilt als auf der
# Karte, wenn eine Messfunktion der Karte sie benutzt – direkt oder über Funktionen, die sie aufruft. Was keiner gehört,
# ist ein blinder Fleck (🚨). Technik (Layout, Kosten, Datenpflege) steht mit Grund auf der Ausnahmeliste.
TECHNIK = {
    **{f"rueckenwind_seite.TABELLE_{n_}": "Layout" for n_ in ("HOEHE", "ZEILE", "RAND")},
    "kanalchart.TAG_GD": "Anzeige (Auswahl der Durchschnitte)", "zonenseite.NOTIZBUCH_ZEILEN": "Layout",
    "depotleiste.BALKEN_B": "Layout", "depotleiste.BALKEN_H": "Layout", "datenwache.MELDUNG_NAMEN": "Layout",
    "kontrolle.LESEN_BYTES": "Technik", "kontrolle.LEERER_TAG_BYTES": "Technik", "kontrolle.LAUF_AUSFALL_STUNDEN": "Technik",
    "kontrolle.GRUND_ZEICHEN": "Technik", "kontrolle.DATUM_ZEICHEN": "Technik", "kontrolle.LAUFTAGE": "Technik",
    "quellen.GUELTIG_STUNDEN": "Datenpflege",
    "revier_pflege.HOECHSTENS": "Datenpflege", "revier_pflege.REVIER_WERT": "Datenpflege (Grenze des Reviers)",
    "revier_pflege.SMALL_WERT": "Datenpflege (Grenze des Reviers, Small Caps)",
    "revier_pflege.SMALL_UMSATZ": "Datenpflege (Grenze des Reviers, Small Caps)",
    "meldung.NTFY_GRENZE": "Technik (Höchstlänge einer ntfy-Meldung)",
    "revier_pflege.REVIER_KURS": "Datenpflege (Grenze des Reviers)",
    "revier_pflege.REVIER_UMSATZ": "Datenpflege (Grenze des Reviers)", "tpo_daten.JAHRE": "Datenpflege", "tv_kennzahlen.MINDEST": "Datenpflege",
    "datenpruefung.TAGE": "Datenprüfung", "datenpruefung.FAKTOREN": "Datenprüfung (Split-Faktoren)",
    "datenpruefung.GENAU": "Datenprüfung",
    "zeichen.ABLAGE_BEHALTEN": "Datenpflege", "masse.MIO": "Anzeige (Millionen)",
    **{f"performance_seite.{n_}": "Layout" for n_ in ("B", "H", "UW", "KURVE_LINKS", "KURVE_RECHTS", "TSD_AB", "TAUSEND")},
}
VERSCHIEDEN = {"FENSTER", "JAHR", "MITTEL", "STICHPROBE", "STUFE", "TAGE",
               "LINKS", "RECHTS", "OBEN", "LUECKE"}   # Layout-Ränder je Bild bzw. verschiedene Begriffe (avwap.LUECKE = Kurslücke)   # gleicher Name, verschiedene Begriffe


def _quellen():
    import os
    hier = os.path.dirname(os.path.abspath(__file__))
    aus = {}
    for d in ("", os.path.join("..", "oberflaeche")):
        ordner = os.path.normpath(os.path.join(hier, d))
        for f in sorted(os.listdir(ordner)):
            if f.endswith(".py"):
                aus[f[:-3]] = os.path.join(ordner, f)
    return aus


# ── Aktualität (Micky 14.12.2026: „unsere app muss immer uptodate sein“ → Wächter + eine Quelle + Abschlussliste) ─────
def aktualitaet():
    """→ [(Datei, Zeile, Fund)]: (1) abgelöste Begriffe (einstieg.ABGELOEST) in sichtbaren Zeichenketten aller Module und
    in allen HTML-Dateien der Oberfläche – erlaubt nur, wenn dieselbe Zeichenkette den neuen Begriff nennt (Geschichte);
    (2) Platzhalter {{E:…}} der Systemkarte, die die eine Quelle (einstieg.EINSTIEG_KARTE) nicht auflöst;
    (3) Einstiege der Quelle ohne Regeltext oder Zahl. Leer = aktuell."""
    import ast
    import os
    import re
    import einstieg
    hier = os.path.dirname(os.path.abspath(__file__))
    aus = []
    kopien = kopie_muster()
    schwellen = schwellen_muster()
    e_zahlen = {x["kurz"]: {einstieg.zahl(x["r"]), einstieg.zahl(x["r_jung"])} for x in einstieg.EINSTIEG_KARTE.values()}
    dateien = dict(_quellen())
    dateien["app"] = os.path.normpath(os.path.join(hier, "..", "app.py"))
    for m, pfad in dateien.items():
        baum = ast.parse(open(pfad, encoding="utf-8").read())
        doku = {id(k.body[0].value) for k in ast.walk(baum)
                if isinstance(k, (ast.Module, ast.FunctionDef, ast.ClassDef)) and k.body
                and isinstance(k.body[0], ast.Expr) and isinstance(k.body[0].value, ast.Constant)}
        eigen = {id(c) for k in baum.body if isinstance(k, ast.Assign) and any(
            isinstance(tg, ast.Name) and tg.id in QUELL_NAMEN for tg in k.targets) for c in ast.walk(k)}
        for n in ast.walk(baum):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doku and id(n) not in eigen:
                for alt, neu, _ in einstieg.ABGELOEST:
                    if alt in n.value and neu not in n.value and "alt" not in n.value.lower():
                        aus.append((m, n.lineno, f"abgelöster Begriff „{alt}“ (seit {_} „{neu}“)"))
                for k, muster in kopien:
                    if muster.search(n.value):
                        aus.append((m, n.lineno, f"Kopie der Zahl von „{k}“ – aus der einen Quelle holen (einstieg.vs/zahl)"))
                for fund in EINSTIEG_ZAHL.finditer(n.value):
                    if fund.group(2) not in e_zahlen.get(fund.group(1), ()) and \
                            not GESCHICHTE.search(n.value[max(0, fund.start() - 120):fund.start()]):
                        aus.append((m, n.lineno, f"{fund.group(1)} mit {fund.group(2)} R – die Quelle sagt "
                                                 f"{' oder '.join(sorted(e_zahlen.get(fund.group(1), ())))} R (einstieg.EINSTIEG_KARTE)"))
                for k, muster in schwellen:
                    for fund in muster.finditer(n.value):
                        if not GESCHICHTE.search(n.value[max(0, fund.start() - 90):fund.start()]):
                            aus.append((m, n.lineno, f"Schwelle „{k}“ fest geschrieben – einstieg.schwelle(„{k}“) verwenden: "
                                                     f"…{n.value[max(0, fund.start() - 30):fund.end() + 10]}…"))
    ordner = os.path.normpath(os.path.join(hier, "..", "oberflaeche"))
    for f in sorted(os.listdir(ordner)):
        if not f.endswith(".html"):
            continue
        text = open(os.path.join(ordner, f), encoding="utf-8").read()
        for nr, zeile in enumerate(text.splitlines(), 1):
            for alt, neu, seit in einstieg.ABGELOEST:
                for fund in re.finditer(re.escape(alt), zeile):
                    umgebung = zeile[max(0, fund.start() - 200):fund.end() + 200]
                    if neu not in umgebung:
                        aus.append((f, nr, f"abgelöster Begriff „{alt}“ (seit {seit} „{neu}“): …{zeile[max(0, fund.start() - 40):fund.end() + 40]}…"))
        for fund in re.findall(r"\{\{[EVSZGPM]:[^}]*\}\}", einstieg.platzhalter(text)):
            aus.append((f, 0, f"Platzhalter {fund} löst die eine Quelle nicht auf"))
        for nr, zeile in enumerate(text.splitlines(), 1):
            for k, muster in kopien:
                for fund in muster.finditer(zeile):
                    aus.append((f, nr, f"Kopie der Zahl von „{k}“ – Platzhalter verwenden: …{zeile[max(0, fund.start() - 40):fund.end() + 10]}…"))
            klar = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", einstieg.platzhalter(zeile)))
            for fund in EINSTIEG_ZAHL.finditer(klar):
                if fund.group(2) not in e_zahlen.get(fund.group(1), ()) and \
                        not GESCHICHTE.search(klar[max(0, fund.start() - 120):fund.start()]):
                    aus.append((f, nr, f"{fund.group(1)} mit {fund.group(2)} R – die Quelle sagt anders: "
                                       f"…{klar[max(0, fund.start() - 40):fund.end() + 10]}…"))
            for k, muster in schwellen:
                for fund in muster.finditer(zeile):
                    davor = re.sub(r"<[^>]+>", "", zeile[max(0, fund.start() - 300):fund.start()])[-90:]
                    if not GESCHICHTE.search(davor):
                        aus.append((f, nr, f"Schwelle „{k}“ fest geschrieben – Platzhalter {{{{K:{k}}}}} verwenden: "
                                           f"…{zeile[max(0, fund.start() - 40):fund.end() + 10]}…"))
    for k, x in einstieg.EINSTIEG_KARTE.items():
        for feld in ("kurz", "name", "regel", "r", "r_jung", "treffer", "quelle"):
            if x.get(feld) in (None, ""):
                aus.append(("einstieg", 0, f"{k}: {feld} fehlt in EINSTIEG_KARTE"))
    for name, karte, felder in (("VERSTAERKER_KARTE", einstieg.VERSTAERKER_KARTE, ("zeichen", "name", "regel", "mit", "ohne", "quelle")),
                                ("STUFEN_KARTE", einstieg.STUFEN_KARTE, ("zeichen", "name", "regel", "quelle")),
                                ("ZEICHEN_KARTE", einstieg.ZEICHEN_KARTE, ("zeichen", "name", "regel", "mit", "quelle")),
                                ("MESSUNGEN", einstieg.MESSUNGEN, ("mit", "ohne", "wort"))):
        for k, x in karte.items():
            for feld in felder:
                if x.get(feld) in (None, ""):
                    aus.append(("einstieg", 0, f"{k}: {feld} fehlt in {name}"))
    return aus


QUELL_NAMEN = ("ABGELOEST", "SCHWELLEN_MUSTER", "EINSTIEG_KARTE", "VERSTAERKER_KARTE", "POWERPLAY_KARTE", "STUFEN_KARTE", "MARKT_KARTE",
               "ZEICHEN_KARTE", "MESSUNGEN")


GESCHICHTE = __import__("re").compile(r"\bvorher\b(?! nicht)|Vorher|damals|Damals|damalig|altes Maß|\balt\b|bis 10\.12|Rang ≥ 90|70 Tage|70 T\b|EP-Gap|02\.12\.\)")


# Eine Zahl direkt hinter einem Einstieg („E5, +0,54 R“) muss die Zahl der Quelle sein (Ø R oder 2024–26)
EINSTIEG_ZAHL = __import__("re").compile(r"\b(E[1-7])\b(?!–E)[^\n{}()–]{0,25}?([+−-]\d,\d\d) R")


def schwellen_muster():
    """Die Schwellen der Regeln an ihren Textstellen (einstieg.SCHWELLEN_MUSTER) mit dem heutigen Wert als Suchmuster
    (Micky 18.12.2026: „Ja, Schwellen anbinden“). Fest geschrieben statt über schwelle() bzw. {{K:…}} = rot; Geschichte
    („vorher“, „damals“, „altes Maß“ …) ist ausgenommen."""
    import re
    import einstieg as e
    return [(k, re.compile(t.replace("{w}", re.escape(e.schwelle(k))))) for k, t in e.SCHWELLEN_MUSTER]


def kopie_muster():
    """Die Zahlen der einen Quelle als Suchmuster (Micky 18.12.2026): jedes gemessene Paar „+1,28 gegen +0,69“ (mit
    oder ohne R), die Powerplay-Reihe, die Rangbänder und die Hai-Zahl. Steht eines davon außerhalb der Quelle als
    fester Text, ist es eine Kopie, die beim nächsten Messen veraltet → rot."""
    import re
    import einstieg as e
    z = lambda v: re.escape(e.zahl(v))
    aus = []
    for kt in e.KARTEN.values():
        for k, x in kt.items():
            if x.get("mit") is not None and x.get("ohne") is not None:
                aus.append((k, re.compile(rf"{z(x['mit'])}(?: R)? {x.get('wort', 'gegen')} {z(x['ohne'])}")))
            if x.get("mit_jung") is not None:
                aus.append((k, re.compile(rf"{z(x['mit_jung'])}(?: R)? gegen {z(x['ohne_jung'])}")))
    p = e.POWERPLAY_KARTE
    aus.append(("Powerplay", re.compile(rf"{z(p['r'][3])} R")))
    aus.append(("Powerplay", re.compile(" → ".join(str(t) for t in p["treffer"]))))
    b0 = e.STUFEN_KARTE["voll"]["baender"][0]
    aus.append(("Rangbänder", re.compile(rf"{re.escape(b0[0])} {z(b0[1])}")))
    aus.append(("Marktphase 🦈", re.compile(rf"{z(e.MARKT_KARTE['haie'])} R")))
    return aus


# ── Einheit (Micky 26.11.2026, Leitsatz 12: „Ein Heer, eine Sprache, eine Rechnung“) ─────────────────────────────────
# Das Wörterbuch: je Sache das eine Wort, die eine Funktion, die sie rechnet, und die Nebenwörter, die im sichtbaren Text
# (jede Zeichenkette außer Docstrings) nicht mehr vorkommen dürfen. Ausnahmen: Fachbegriffe anderer Meister, die etwas
# anderes meinen (Pocket Pivot, Episodic Pivot), und Module, in denen das Wort eine andere Sache benennt. Das bloße
# Wort „Truppen“ allein (ohne weiteren Text) ist erlaubt: es ist der Schlüssel alter Lesezeichen in app.py.
WOERTERBUCH = (
    dict(sache="Lage", wort="🟢 Aufwärts · 🟡 Pause · 🔴 Abwärts", quelle="livermore.lage",
         nebenwoerter=()),
    dict(sache="Kante oben", wort="Wendehoch", quelle="livermore.front",
         nebenwoerter=(r"(?<!Pocket )(?<!Episodic )(?<!Minervinis )(?<!Livermores )\bPivot\b(?![-a-zA-Z])", r"= Oberkante", r"(?:der|die) Oberkante(?! der Wertzone)",
                      r"\bFront\b"),
         module_aus=("tiefe",)),
    dict(sache="Kante unten", wort="Unterkante", quelle="livermore.front",
         nebenwoerter=(r"Spanne unten", r"Zone unten", r"— unten")),
    dict(sache="Stehender Pivotal Point", wort="Wendepunkt (über dem Kurs Decke, darunter Boden, in Richtung des Setups Ziel)",
         quelle="livermore.offene → livermore.stellungen", nebenwoerter=(r"Festung", r"— oben")),
    dict(sache="Einstieg", wort="E1 … E6 mit Stufe 🟢 voll · 🟡 schwächer · ⚪ ohne", quelle="einstieg.stufe", nebenwoerter=()),
    dict(sache="Spanne", wort="Spanne", quelle="livermore.spanne → zonen.lage",
         nebenwoerter=(r"(?<![-\w])(?<!dünne )(?<!Dünne )Zonen?\b", r"Wochenzone", r"Tageszone"),
         module_aus=("lage", "uebersicht", "tiefe", "volumenprofil", "marketprofile", "zahlen_reaktion", "regelkarte")),
    dict(sache="Zirkel (Weinsteins Stufen)", wort="Jahreszeit 1 Basis · 2 Aufwärts · 3 Verteilung · 4 Abwärts",
         quelle="zeichen.zirkel", nebenwoerter=(r"Zirkel:? Phase", r"Halt der Phase", r"Wechsel zu Phase",
                                                r"\bPhase [1-4]\b")),
    dict(sache="Halt der Jahreszeit", wort="🏰 hält · 🌊 Welle · ⛈️ Sturm · 🌱 Aufbruch naht (Basis, Abwärts)",
         quelle="zeichen.halt", nebenwoerter=()),
    dict(sache="Stärke des Kurses (Klasse)", wort="💪 Kraft", quelle="rueckenwind_seite.kraft_ampel",
         nebenwoerter=(r"💪 Wendehoch",)),
    dict(sache="Bestätigung und Falle", wort="📒 (1 ATR jenseits der Kante) · 🦊 (Schluss 1 ATR zurück)",
         quelle="livermore.BESTAETIGUNG", nebenwoerter=()),
    dict(sache="Sprache der Börse statt Militär", wort="Spitzengruppe · 1 Marktführer · 2 Herausforderer · 3 Einzelgänger · "
         "4 Frühstarter · 5 Nachzügler · Rangordnung · Rangliste · Geldfluss · Spitzenreiter · Grundtrend · Warnsignal · Rückgewinn · "
         "Wendehoch · Wendepunkt · Hinweis, kein Signal", quelle="Micky 21.12.2026 („das militärische aus der app bekommen und nach "
         "Finanzwelt und börse klingen“)",
         nebenwoerter=(r"(?<=\W)Truppen?\b|\bTruppen?(?=\W)", r"\bGarde\b", r"\bAngriff\b", r"Einzelkämpfer", r"\bVorhut\b", r"Rückzug", r"Schlacht",
                       r"Gefecht", r"Nachschub", r"Anführer", r"Vormarsch", r"Rückeroberung", r"Gelände", r"\bHeer\b", r"Befehl",
                       r"⚔", r"Kriegs", r"Soldat", r"Fronten")),
    dict(sache="Markt", wort="Marktbild (Spitze und Breite bestimmen, der Index bestätigt ✓/✗)", quelle="zirkel.markt",
         nebenwoerter=(r"Markt-Ampel nach O'Neil",)),
)
# Gefallene Doppelrechnungen: diese Namen dürfen nicht wiederkommen (eine Sache, eine Rechnung)
GEFALLEN = ("_swing_kanten", "festungen", "BAHN_JAHRE", "FESTUNG_ABSTAND", "FESTUNGEN_JE_SEITE", "tagesmarken",
            "leiter", "LEITER_ATR", "treppe", "TREPPE_WORT", "gegenzeichen", "zwei_kerzen",
            "freitag", "FREITAG_SCHLUSS_PCT", "bahn",
            "_volumen_zeichen", "_absorption", "elite", "RANG_ELITE", "einigkeit", "profil_anker_laden", "profil_anker_setzen",
            "kreuzung_reihe", "kreuzung_50_200",
            "dreifach_block", "ueberdehnung_block", "UEBER_GRUPPEN", "_ordnung", "AMPEL_ORDNUNG",
            "STELLUNGEN_JE_SEITE")   # 🎖️ Elite 05.12.2026 raus (einstieg24: Rang 90+ nicht stärker)   # Volumen-Spalte 05.12.2026 raus (🏜️ ohne Vorteil, 🧲 nur Karte)   # Freitag (einstieg26) und ✈️ (einstieg27) gemessen ohne Vorteil       # Leiter: Entscheidung 29.11.2026 „Skizze ersetzt die Leiter“, entfernt 04.12.2026
GEFALLEN_MODULE = ("chart", "leiter", "tore", "zonenchart", "tageschart")   # alte Charts – der eine Chart ist kanalchart (05.12.2026)


def einheit():
    """Einheits-Wächter (Micky 26.11.2026): → [(Modul, Zeile, Sache, Fund)] – Nebenwörter des Wörterbuchs in sichtbaren
    Zeichenketten aller Module (Kern, Oberfläche, Werkzeuge, app.py) und gefallene Doppelrechnungen, die wiederkommen."""
    import ast
    import os
    import re
    hier = os.path.dirname(os.path.abspath(__file__))
    dateien = dict(_quellen())
    werkzeuge = os.path.normpath(os.path.join(hier, "..", "werkzeuge"))
    for f in sorted(os.listdir(werkzeuge)):
        if f.endswith(".py"):
            dateien[f[:-3]] = os.path.join(werkzeuge, f)
    dateien["app"] = os.path.normpath(os.path.join(hier, "..", "app.py"))
    aus = []
    for m, pfad in dateien.items():
        baum = ast.parse(open(pfad, encoding="utf-8").read())
        eigen = {id(c) for k in baum.body if isinstance(k, ast.Assign) and any(          # das Wörterbuch selbst
            isinstance(tg, ast.Name) and tg.id in ("WOERTERBUCH", "GEFALLEN") for tg in k.targets) for c in ast.walk(k)}
        doku = {id(k.body[0].value) for k in ast.walk(baum)
                if isinstance(k, (ast.Module, ast.FunctionDef, ast.ClassDef)) and k.body
                and isinstance(k.body[0], ast.Expr) and isinstance(k.body[0].value, ast.Constant)}
        for n in ast.walk(baum):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in GEFALLEN:
                aus.append((m, n.lineno, "gefallene Rechnung", n.name))
            if isinstance(n, ast.Assign):
                for tg in n.targets:
                    if isinstance(tg, ast.Name) and tg.id in GEFALLEN:
                        aus.append((m, n.lineno, "gefallene Rechnung", tg.id))
            if isinstance(n, ast.Import):
                for a_ in n.names:
                    if a_.name in GEFALLEN_MODULE:
                        aus.append((m, n.lineno, "gefallene Rechnung", f"import {a_.name}"))
            if not (isinstance(n, ast.Constant) and isinstance(n.value, str)) or id(n) in doku or id(n) in eigen:
                continue
            for w in WOERTERBUCH:
                if m in w.get("module_aus", ()):
                    continue
                for neben in w["nebenwoerter"]:
                    for fund in re.finditer(neben, n.value):
                        aus.append((m, n.lineno, w["sache"], n.value[max(0, fund.start() - 30):fund.end() + 30]))
    return aus


def inventur():
    """→ {konstanten: {(modul, NAME): Wert}, abgedeckt: set, frei: [modul.NAME], kopien: [(NAME, [modul…])]}."""
    import ast
    konst, fdefs, alias = {}, {}, {}
    for m, pfad in _quellen().items():
        baum = ast.parse(open(pfad, encoding="utf-8").read())
        for n in baum.body:
            if isinstance(n, ast.ImportFrom) and n.module:     # from modul import NAME (as X): dieselbe Regel
                for a_ in n.names:
                    alias[(m, a_.asname or a_.name)] = (n.module, a_.name)
            if isinstance(n, ast.Assign):
                for tg in n.targets:
                    for nm in ([tg] if isinstance(tg, ast.Name) else getattr(tg, "elts", [])):
                        if isinstance(nm, ast.Name) and nm.id.isupper() and len(nm.id) > 2:
                            try:
                                v = ast.literal_eval(n.value)
                            except Exception:  # noqa: BLE001
                                continue
                            if isinstance(v, bool):
                                continue
                            if isinstance(v, (int, float)) or (isinstance(v, tuple) and v
                                                               and all(isinstance(e, (int, float)) for e in v)):
                                konst[(m, nm.id)] = v
            elif isinstance(n, ast.FunctionDef):
                fdefs[(m, n.name)] = n

    def nachbarn(f):
        aus_k, aus_f = set(), set()
        m = f[0]
        for n in ast.walk(fdefs[f]):
            if isinstance(n, ast.Name):
                if (m, n.id) in konst:
                    aus_k.add((m, n.id))
                if alias.get((m, n.id)) in konst:
                    aus_k.add(alias[(m, n.id)])
                if alias.get((m, n.id)) in fdefs:
                    aus_f.add(alias[(m, n.id)])
                if (m, n.id) in fdefs:
                    aus_f.add((m, n.id))
            elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
                if (n.value.id, n.attr) in konst:
                    aus_k.add((n.value.id, n.attr))
                if (n.value.id, n.attr) in fdefs:
                    aus_f.add((n.value.id, n.attr))
        return aus_k, aus_f

    start = {tuple(m.rsplit(".", 1)) for m in alle_messungen()}
    stapel, gesehen, abgedeckt = [f for f in start if f in fdefs], set(), set()
    while stapel:
        f = stapel.pop()
        if f in gesehen:
            continue
        gesehen.add(f)
        k_, f_ = nachbarn(f)
        abgedeckt |= k_
        stapel += list(f_)
    frei = sorted(f"{m}.{k}" for (m, k) in konst if (m, k) not in abgedeckt and f"{m}.{k}" not in TECHNIK)
    # Stufe 3 (Plan 22, 17.11.2026): Zahlen ohne Namen in allen Funktionen aller Module, nicht nur in denen der Karte –
    # Layout und Technik stehen mit der Marke „# Layout“ bzw. „# Technik“ in der Zeile
    ohne = [(m, f[1], z, wert, text) for f in sorted(fdefs) if (m := f[0]) not in TECHNIK_MODULE
            for z, wert, text in _zahlen_ohne_namen(fdefs[f], _quellen()[m])]
    namen = {}
    for (m, k), v in konst.items():
        namen.setdefault(k, []).append((m, v))
    kopien = [(k, sorted(m for m, _ in v)) for k, v in sorted(namen.items())
              if len({m for m, _ in v}) > 1 and k not in VERSCHIEDEN]
    return {"konstanten": konst, "abgedeckt": abgedeckt, "frei": frei, "kopien": kopien, "ohne_namen": ohne,
            "funktionen": len(gesehen)}


# Zahlen ohne Namen: jede feste Zahl in einer Regel-Funktion ist eine benannte Konstante. Frei bleiben Rechenzahlen
# (0, 1, 2, −1, 100), Mindestlängen der Daten (len(df) < 30), Rundung und Format, die Namen der GD (rolling(50)),
# Phasen 1–4 als Kennzahl, Stellen in einer benannten Konstante (ERMUEDET[3]) und kurze Ausschnitte für Texte (liste[:3]).
RECHENZAHLEN = {0, 1, 2, -1, 100}
GD_LAENGEN = {10, 20, 30, 40, 50, 150, 200}
PHASE_NAMEN = {"p", "ph", "phase", "ziel", "p_", "pa", "pn", "phl", "phasen", "alt", "neu"}
TECHNIK_MODULE = {"massive": "Datenquelle", "quellen": "Datenquelle", "daten": "Datenquelle", "marktdaten": "Datenquelle",
                  "tpo_daten": "Datenquelle", "tv_kennzahlen": "Datenquelle",
                  "meldung": "Versand (ntfy)",
                  "regelkarte": "Prüfwerkzeug"}      # Abrufe, Wartezeiten, Börsenzeiten, Schnittstellen – keine Regel
MARKE_FREI = ("Layout", "Technik")   # Zeile mit „# Layout“ bzw. „# Technik“: Pixel, Schrift, Fenster der Anzeige, Abruf


def _zahlen_ohne_namen(funktion, pfad):
    """Zahlen ohne Namen in einer Funktion → [(Zeile, Wert, Code)]."""
    import ast
    zeilen = _zeilen(pfad)
    for n in ast.walk(funktion):
        for c in ast.iter_child_nodes(n):
            c._eltern = n
    aus = []
    for n in ast.walk(funktion):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) \
                and n.value not in RECHENZAHLEN and not _frei(n, ast) and not _markiert(zeilen[n.lineno - 1]):
            aus.append((n.lineno, n.value, zeilen[n.lineno - 1].strip()[:100]))
    return aus


def _markiert(zeile):
    """Zeile mit der Marke „# Layout“ oder „# Technik“ (im Kommentar): keine Regel."""
    i = zeile.find("#")
    return i >= 0 and any(w in zeile[i:] for w in MARKE_FREI)


def _zeilen(pfad, _cache={}):  # noqa: B006
    if pfad not in _cache:
        _cache[pfad] = open(pfad, encoding="utf-8").read().split("\n")
    return _cache[pfad]


def _frei(n, ast):
    p, v = getattr(n, "_eltern", None), n.value

    def namen(x):
        return {y.id for y in ast.walk(x) if isinstance(y, ast.Name)} | {y.attr for y in ast.walk(x) if isinstance(y, ast.Attribute)}
    q = p
    for _ in range(4):                       # Mindestlänge der Daten: len(df) < 4 * n + 4
        if isinstance(q, ast.Compare) and any(isinstance(x, ast.Call) and getattr(x.func, "id", None) == "len"
                                              for x in [q.left] + q.comparators):
            return True
        if not isinstance(q, (ast.BinOp, ast.UnaryOp, ast.Compare)):
            break
        q = getattr(q, "_eltern", None)
    if isinstance(p, ast.Call) and getattr(p.func, "id", None) == "round" and n is not p.args[0]:
        return True
    if isinstance(p, ast.FormattedValue):
        return True
    if v in (7, 3) and isinstance(p, ast.BinOp) and isinstance(p.op, ast.Div):
        return True
    if isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute) and p.func.attr == "rolling" and v in GD_LAENGEN:
        return True
    if v in (1, 2, 3, 4):
        q = p
        if isinstance(q, ast.Tuple):
            q = getattr(q, "_eltern", None)
        if isinstance(q, ast.Compare) and (namen(q) & PHASE_NAMEN):
            return True
        if isinstance(q, ast.Assign) and any(isinstance(t, ast.Name) and t.id in PHASE_NAMEN for t in q.targets):
            return True
        if isinstance(q, ast.Dict):
            return True
    if isinstance(p, ast.Subscript) and p.slice is n and isinstance(p.value, ast.Name) and p.value.id.isupper():
        return True
    if isinstance(p, ast.Slice) and isinstance(getattr(p, "_eltern", None), ast.Subscript) and p.lower is None and v in (3, 5):
        return True
    return False


def alle_messungen():
    aus = set()
    for b in list(KAESTEN.values()) + list(WERKZEUGE.values()):
        for x in b:
            aus.update(x["messung"])
    for x in ZEICHEN + BEREICHE:
        aus.update(x["messung"])
    return aus


# ── Wachposten ──────────────────────────────────────────────────────────────────────────────────────────────────
def _gibt_es(ziel):
    mod, fn = ziel.rsplit(".", 1)
    try:
        return getattr(importlib.import_module(mod), fn, None) is not None   # Funktion oder benannte feste Regel (Konstante)
    except Exception:  # noqa: BLE001
        return False


def wachposten():
    """Prüft die Karte gegen den Code → Liste von {ampel, art, bild, name, text, alarm}. rot = nicht gemessen bzw.
    nicht gebaut, gelb = erst teilweise; alarm = Karte und Code passen nicht zusammen (Messfunktion fehlt, Prüfer weicht
    ab, Zustand ohne Kasten, Reihe des Kartentischs fehlt) – das ist der Fall „vergessen“ und muss sofort behoben werden.
    Grün steht nur in der Zusammenfassung (zaehlen)."""
    aus = []

    def melde(ampel, art, bild, name, text, alarm=True):
        """alarm = Karte und Code passen nicht zusammen (sofort beheben); sonst eine bekannte, geplante Lücke."""
        aus.append({"ampel": ampel, "art": art, "bild": bild, "name": name, "text": text, "alarm": alarm})

    for bild in ("titel", "gruppe", "markt"):
        for art, liste in (("Kasten", KAESTEN[bild]), ("Werkzeug", WERKZEUGE[bild])):
            for x in liste:
                for m in x["messung"]:
                    if not _gibt_es(m):
                        melde("rot", art, bild, x["name"], f"Messfunktion {m} fehlt im Code")
                if x["stand"] == "fehlt":
                    melde("rot", art, bild, x["name"], "nicht gemessen" + (f" – {x['luecke']}" if x.get("luecke") else ""),
                          alarm=False)
                elif x["stand"] == "teilweise":
                    melde("gelb", art, bild, x["name"], "erst teilweise" + (f" – {x['luecke']}" if x.get("luecke") else ""),
                          alarm=False)
                elif not x["messung"]:
                    melde("rot", art, bild, x["name"], "als gemessen eingetragen, aber ohne Messfunktion")
                if not x.get("pruefer"):
                    melde("rot", art, bild, x["name"], "kein Prüf-Element – der Prüfer sieht den Kasten nicht")
    for z in ZEICHEN:
        for m in z["messung"]:
            if not _gibt_es(m):
                melde("rot", "Zeichen", "titel", z["name"], f"Messfunktion {m} fehlt im Code")
        if not z.get("pruefer"):
            melde("rot", "Zeichen", "titel", z["name"], "kein Prüf-Element – der Prüfer sieht das Zeichen nicht")
    # Jede Funktion in zeichen.py, die ein Zeichen setzt, steht auf der Karte (sonst wurde ein Zeichen vergessen)
    try:
        import ast
        import inspect
        import zeichen as zmod
        baum = ast.parse(inspect.getsource(zmod))
        auf_karte = {m for x in ZEICHEN + [y for b in KAESTEN.values() for y in b] + [y for b in WERKZEUGE.values() for y in b]
                     for m in x["messung"]}
        for f in baum.body:
            if isinstance(f, ast.FunctionDef) and f.name != "_zeichen" and any(
                    isinstance(n, ast.Call) and getattr(n.func, "id", None) == "_zeichen" for n in ast.walk(f)):
                if f"zeichen.{f.name}" not in auf_karte:
                    melde("rot", "Zeichen", "titel", f.name, f"zeichen.{f.name} setzt Zeichen, steht aber nicht auf der Karte")
    except Exception as e:  # noqa: BLE001
        melde("rot", "Zeichen", "titel", "zeichen.py", f"nicht lesbar: {e}")
    for b in BEREICHE:
        for m in b["messung"]:
            if not _gibt_es(m):
                melde("rot", "Bereich", "bereich", b["name"], f"Messfunktion {m} fehlt im Code")
        if not b.get("pruefer"):
            melde("gelb", "Bereich", "bereich", b["name"], "kein Prüfer sieht diesen Bereich" +
                  (f" – {b['luecke']}" if b.get("luecke") else ""), alarm=False)
    for m_, z_, fund in aktualitaet():                     # Aktualität (Micky 14.12.2026): nichts Abgelöstes in der App
        melde("rot", "Aktualität", "inventur", f"{m_}:{z_}", fund)
    # Inventur: jede feste Regel des Codes gehört der Karte, keine Regel steht doppelt
    try:
        inv = inventur()
        for k in inv["frei"]:
            melde("rot", "Regel", "inventur", k, f"feste Regel {k} = {inv['konstanten'][tuple(k.split('.'))]} gehört "
                                                 "keinem Eintrag der Karte – blinder Fleck")
        for k, ms in inv["kopien"]:
            melde("rot", "Regel", "inventur", k, f"{k} steht doppelt im Code ({', '.join(ms)}) – eine Quelle, sonst "
                                                 "laufen die Kopien auseinander")
        for m, f, z, wert, text in inv["ohne_namen"]:
            melde("rot", "Regel", "inventur", f"{m}.{f}", f"Zahl {wert} ohne Namen (Zeile {z}: {text}) – jede feste Regel "
                                                         "braucht einen Namen und einen Eintrag der Karte")
    except Exception as e:  # noqa: BLE001
        melde("rot", "Regel", "inventur", "Code", f"Inventur nicht lesbar: {e}")
    try:                                          # Einheit: ein Wort, eine Rechnung (Leitsatz 12, 26.11.2026)
        for m, z, sache, fund in einheit():
            melde("rot", "Einheit", "inventur", f"{m}:{z}", f"{sache}: „{fund}“ – das Wort des Wörterbuchs nehmen "
                                                           "bzw. die eine Rechnung")
    except Exception as e:  # noqa: BLE001
        melde("rot", "Einheit", "inventur", "Code", f"Einheits-Wächter nicht lesbar: {e}")
    return aus


def zaehlen(meldungen=None):
    """{bild: (gesamt, rot, gelb)} für die Zusammenfassung des Wachpostens."""
    m = wachposten() if meldungen is None else meldungen
    aus = {}
    for bild in ("titel", "gruppe", "markt"):
        namen = [x["name"] for x in KAESTEN[bild] + WERKZEUGE[bild] + (ZEICHEN if bild == "titel" else [])]
        rot = {x["name"] for x in m if x["bild"] == bild and x["ampel"] == "rot"}
        gelb = {x["name"] for x in m if x["bild"] == bild and x["ampel"] == "gelb"} - rot
        aus[bild] = (len(namen), len(rot), len(gelb))
    return aus
