"""Abgleich eines Handbuchs (Text-Export des Manuals für Mickys Freund oder des internen Handbuchs) mit der einen Quelle
der App (Micky 14.12.2026: „unsere app muss immer uptodate sein“ → „Manual automatisch mitprüfen“).

Prüft:
  1. abgelöste Begriffe (einstieg.ABGELOEST) – erlaubt nur im selben Absatz wie der neue Begriff oder in einem datierten
     Eintrag des Änderungsverlaufs (Geschichte)
  2. Tabellenzeilen der Einstiege „| … | E7 Kreuzung | +1,16 R | +1,44 R | 39 % |“ gegen einstieg.EINSTIEG_KARTE
     (Name, Ø R, 2024–26, Käufe mit Gewinn)
  3. Überschriften „E3 · Name“ gegen den Namen der Quelle
  4. (18.12.2026) die Zahlen der Verstärker, Stufen und Zeichen: das erste Paar „+x gegen +y“ (bzw. „statt“) bis
     160 Zeichen nach dem Zeichen (▲▲▲, 🚩, 🪶, ✚4h, 🤝, ⚠️, ↘) muss ein Paar dieses Zeichens in der Quelle sein; dazu
     die Powerplay-Zahl „3 oder 4 / drei oder vier … +x R“ und die Hai-Zahl „🦈 … −x R“

Aufruf: python3 werkzeuge/abgleich_handbuch.py <textdatei>  → Liste der Abweichungen, Ende „0 Abweichungen“ = aktuell.
"""
import os
import re
import sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(H, "kern"), os.path.join(H, "oberflaeche"), H]
import einstieg  # noqa: E402


# Andere Messungen, die im Handbuch nach einem Zeichen stehen dürfen (geprüft 18.12.2026 an den Ergebnisdateien):
BEKANNT = {("▲▲▲", "+0,91", "+1,18"): "einstieg51: nur ▲▲▲, 2 Jahre, gegen ohne Verstärker",
           ("🚩", "+1,14", "+0,63"): "einstieg28: E5 mit gegen ohne 🚩",
           ("🚩", "+1,34", "+0,74"): "einstieg28: E6 mit gegen ohne 🚩",
           ("🪶", "+3,73", "+1,18"): "einstieg66: 🪶 mit ✚4h gegen ohne Verstärker",
           ("✚4h", "+3,73", "+1,18"): "einstieg66: 🪶 mit ✚4h gegen ohne Verstärker",
           ("🪶", "+0,70", "+1,62"): "einstieg75: Wiederanlauf nach 🪶 gegen E1–E7 mit 🪶 (Kauf im Rücksetzer)"}


def z(v):
    return f"{v:+.2f}".replace(".", ",")


def pruefen(text):
    aus = []
    absaetze = re.split(r"\n\s*\n", text)
    for a in absaetze:
        for alt, neu, seit in einstieg.ABGELOEST:
            if alt in a and neu not in a and not re.match(r"\s*\*\*\d", a):   # Änderungsverlauf = Geschichte
                aus.append(f"abgelöster Begriff „{alt}“ (seit {seit} „{neu}“): {a[:120]}…")
    for zeile in text.splitlines():
        m = re.match(r"\s*\|[^|]*\|\s*(E[1-9])\s+([^|]+?)\s*\|\s*([+−-]\d+,\d+) R\s*\|\s*([+−-]\d+,\d+) R\s*\|\s*(\d+) %", zeile)
        if not m:
            continue
        x = next((v for v in einstieg.EINSTIEG_KARTE.values() if v["kurz"] == m.group(1)), None)
        if not x:
            aus.append(f"{m.group(1)} steht im Handbuch, nicht in der App")
            continue
        soll = (x["name"], z(x["r"]), z(x["r_jung"]), str(x["treffer"]))
        ist = (m.group(2), m.group(3).replace("−", "-"), m.group(4).replace("−", "-"), m.group(5))
        for feld, s_, i_ in zip(("Name", "Ø R", "2024–26", "Gewinn %"), soll, ist):
            if s_.lower() != i_.lower():
                aus.append(f"{m.group(1)} {feld}: Handbuch „{i_}“, App „{s_}“")
    for m in re.finditer(r"^(E[1-9]) · ([^:\n]+)", text, re.M):
        x = next((v for v in einstieg.EINSTIEG_KARTE.values() if v["kurz"] == m.group(1)), None)
        if x and not m.group(2).lower().startswith(x["name"].lower()):
            aus.append(f"Überschrift {m.group(1)} · {m.group(2)} – App: {x['name']}")
    zahlen = {}
    for kt in (einstieg.VERSTAERKER_KARTE, einstieg.ZEICHEN_KARTE):
        for x in kt.values():
            if x.get("ohne") is None:
                continue
            paare = {(z(x["mit"]), z(x["ohne"]))}
            if x.get("mit_jung") is not None:
                paare.add((z(x["mit_jung"]), z(x["ohne_jung"])))
            zahlen[x["zeichen"]] = paare
    for zeichen, paare in zahlen.items():
        for m in re.finditer(re.escape(zeichen), text):
            nach = text[m.end():m.end() + 160]
            p = re.search(r"([+−-]\d,\d\d)(?: R)? (?:gegen|statt) ([+−-]\d,\d\d)", nach)
            if p and "\n" not in nach[:p.start()]:
                ist = (p.group(1).replace("−", "-"), p.group(2).replace("−", "-"))
                if ist not in paare and (zeichen, p.group(1), p.group(2)) not in BEKANNT:
                    aus.append(f"{zeichen}: Handbuch „{p.group(0)}“, App {' oder '.join(f'{a} gegen {b}' for a, b in sorted(paare))} "
                               f"– …{text[m.start():m.end() + 60]}…")
    pv = z(einstieg.POWERPLAY_KARTE["r"][einstieg.POWERPLAY_KARTE["voll"]])
    for m in re.finditer(r"(?:3 oder 4|drei oder vier|3 von 4)[^\n]{0,40}?([+−-]\d,\d\d) R", text):
        if m.group(1).replace("−", "-") != pv and "Powerplay" in text[max(0, m.start() - 300):m.end() + 100]:
            aus.append(f"Powerplay: Handbuch „{m.group(0)}“, App {pv} R")
    hai = z(einstieg.MARKT_KARTE["haie"])
    for m in re.finditer(r"🦈[^\n]{0,40}?([+−-]\d,\d\d) R", text):
        if m.group(1).replace("−", "-") != hai:
            aus.append(f"🦈: Handbuch „{m.group(0)}“, App {hai} R")
    return aus


if __name__ == "__main__":
    funde = pruefen(open(sys.argv[1], encoding="utf-8").read())
    for f in funde:
        print("✗", f)
    print(f"{len(funde)} Abweichungen")
