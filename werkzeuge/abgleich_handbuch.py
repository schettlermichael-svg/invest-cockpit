"""Abgleich eines Handbuchs (Text-Export des Manuals für Mickys Freund oder des internen Handbuchs) mit der einen Quelle
der App (Micky 14.12.2026: „unsere app muss immer uptodate sein“ → „Manual automatisch mitprüfen“).

Prüft:
  1. abgelöste Begriffe (einstieg.ABGELOEST) – erlaubt nur im selben Absatz wie der neue Begriff oder in einem datierten
     Eintrag des Änderungsverlaufs (Geschichte)
  2. Tabellenzeilen der Einstiege „| … | E7 Kreuzung | +1,16 R | +1,44 R | 39 % |“ gegen einstieg.EINSTIEG_KARTE
     (Name, Ø R, 2024–26, Käufe mit Gewinn)
  3. Überschriften „E3 · Name“ gegen den Namen der Quelle

Aufruf: python3 werkzeuge/abgleich_handbuch.py <textdatei>  → Liste der Abweichungen, Ende „0 Abweichungen“ = aktuell.
"""
import os
import re
import sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(H, "kern"), os.path.join(H, "oberflaeche"), H]
import einstieg  # noqa: E402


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
        m = re.match(r"\s*\|[^|]*\|\s*(E[1-7])\s+([^|]+?)\s*\|\s*([+−-]\d+,\d+) R\s*\|\s*([+−-]\d+,\d+) R\s*\|\s*(\d+) %", zeile)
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
    for m in re.finditer(r"^(E[1-7]) · ([^:\n]+)", text, re.M):
        x = next((v for v in einstieg.EINSTIEG_KARTE.values() if v["kurz"] == m.group(1)), None)
        if x and not m.group(2).lower().startswith(x["name"].lower()):
            aus.append(f"Überschrift {m.group(1)} · {m.group(2)} – App: {x['name']}")
    return aus


if __name__ == "__main__":
    funde = pruefen(open(sys.argv[1], encoding="utf-8").read())
    for f in funde:
        print("✗", f)
    print(f"{len(funde)} Abweichungen")
