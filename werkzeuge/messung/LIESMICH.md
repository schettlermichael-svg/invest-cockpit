# E-Quotienten-Messung (Faith, Way of the Turtle, Kap. 5) – 29.11.2026

Wiederholbare Messung der Setups und Bausteine. Die Kursdaten liegen NICHT im Repo (rund 400 MB); `lade10.py` holt sie neu (Yahoo, 10 Jahre, Titelliste `titel.txt`).

Ablauf in einem Ordner mit `kurse/`, `code/` und `code2/` (Kopien von `kern`, `oberflaeche`, `werkzeuge`):
1. `python3 lade10.py` – 10 Jahre Tageskurse je Titel nach `kurse/`
2. `KERNE=6 python3 messe.py` – Stufe 1: je Titel und Tag Setup, Tor Richtung, Woche, Pendeln (Tag für Tag, 756 Kerzen, ohne Blick in die Zukunft) → `signale/`
3. `KERNE=6 python3 bausteine.py` – Stufe 2: Bausteine an jedem Signaltag (Zirkel, RS, RS-Rang, Momentum, Stärke in der Schwäche, Einquetschung, Knoten und altes Hoch voraus) → `bausteine/`
4. `python3 auswerten.py` – E1–E120 je Gruppe, Zufallslinie, Treppe → `e_kurven.json`
5. `python3 stopp.py` – wie viele später gute Trades ein Stopp von 1–3 ATR (Schluss) kostet

`ergebnis_29112026.json` ist das Ergebnis vom 29.11.2026 (1.911 Titel, 10 Jahre). Die Folgerungen stehen im Konzept-Doc und in LIESMICH.md des Repos.
