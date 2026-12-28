"""Nachmessung einstieg63/64/65 bei steigendem Grundtrend (einstieg77.py, 28.12.2026, Micky: „wenn du long setups in
crash/krisen/bärenjahren misst, dann kann das ja nur zu einem schlechten ergebnis führen … wie ein flugzeug mit vereisten
tragflächen“ – „a“: die drei Messungen ohne Grundtrend-Filter nachmessen).

Die drei Skripte laufen unverändert (10 Jahre neu von Yahoo, Revier der App, RS-Rang nach IBD wie bausteine.rang_matrix;
einstieg38 nur noch als Stub mit abschnitt()). Danach werden ihre Fälle gefiltert und mit ihrer eigenen Auswertung gezählt:
  steigt  – nur Kauftage bei steigendem Grundtrend (S&P über seiner 200er, die höher steht als vor 20 Tagen)
  spitze  – dazu nur Titel der Spitzengruppe am Kauftag (wie einstieg75: Kraft, Grundtrend steigt, Rang ≥ 70)
Short-Fälle von einstieg63 bleiben in „steigt“ stehen (gespiegelt), sind aber nicht die Frage.
Aufruf (im Ordner mit kurse/, rang.pkl, spitze70.pkl, den Rohfällen ein63.pkl, ein64_teil*.pkl, ein65_teil*.pkl und
einem Stub einstieg38.py): python3 einstieg77.py"""
import os, subprocess, sys, glob
import pandas as pd

HIER = os.getcwd()
SKRIPT = os.path.dirname(os.path.abspath(__file__))


def zustand():
    spy = pd.read_csv("kurse/SPY.csv" if os.path.exists("kurse/SPY.csv") else os.environ["SPY"], index_col=0,
                      parse_dates=True).Close
    m = spy.rolling(200).mean()
    return (spy > m) & (m > m.shift(20)), pd.read_pickle(os.environ.get("SPITZE", "spitze70.pkl"))


def markieren(D, gel, sp):
    D = D.copy()
    D["gel"] = gel.reindex(pd.to_datetime(D.tag)).fillna(False).to_numpy()
    st = sp.stack()
    st = st[st]
    schl = set(zip(st.index.get_level_values(1), st.index.get_level_values(0)))
    D["spitze"] = [(tk, pd.Timestamp(t)) in schl for tk, t in zip(D.tk, D.tag)]
    return D


def main():
    gel, sp = zustand()
    dateien = ["ein63.pkl"] + sorted(glob.glob("ein64_teil*.pkl")) + sorted(glob.glob("ein65_teil*.pkl"))
    for name, wahl in (("steigt", lambda D: D[D.gel]), ("spitze", lambda D: D[D.gel & D.spitze])):
        os.makedirs(name, exist_ok=True)
        for f in dateien:
            wahl(markieren(pd.read_pickle(f), gel, sp)).drop(columns=["gel", "spitze"]).to_pickle(os.path.join(name, f))
        for nr in (63, 64, 65):
            aus = subprocess.run([sys.executable, os.path.join(HIER, f"einstieg{nr}.py"), "auswerten"], cwd=name,
                                 capture_output=True, text=True)
            with open(os.path.join(SKRIPT, f"einstieg77_{nr}_{name}.txt"), "w") as fh:
                fh.write(aus.stdout + aus.stderr)
            print(f"== einstieg{nr} · {name}\n{aus.stdout[-3000:]}{aus.stderr[-500:]}")


if __name__ == "__main__":
    main()
