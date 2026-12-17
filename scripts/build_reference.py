"""Published copy of the original script. Only change: absolute D:/ paths replaced by repo-relative ones.

Build the reference CSVs used by the full-history Power BI model.

Writes three small, readable lookup tables to data/reference/ (or to the folder given as argument)
(UTF-8 without BOM, comma-separated, header row):

    driver_champions.csv       one row per completed season 1950-2025: the drivers' champion
    constructor_champions.csv  one row per completed season 1958-2025: the constructors' champion
    constructor_brands.csv  only the constructor IDs whose recorded name carries an engine
                            suffix (e.g. "Lotus-Climax"); maps them to the chassis brand

Sources (read only, never modified):
    data/raw/driver_standings.csv, data/raw/constructor_standings.csv, data/raw/races.csv
        Kaggle v9 snapshot. Standings are complete for every season up to 2025; 2026 stops
        at round 15, so 2026 is deliberately NOT written (season still in progress).
    data/current/drivers.csv, data/current/constructors.csv  (names and IDs)

Champion rule: position 1 in the standings after the last round of the season
(standings already apply each era's dropped-score rules, which summing race points does not).

Usage:  python -I -X utf8 scripts/build_reference.py [out_dir]
"""
import csv
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
RAW = os.path.join(ROOT, "raw")
CUR = os.path.join(ROOT, "current")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "reference")
LAST_COMPLETE_SEASON = 2025

# Constructor IDs whose recorded name is "<chassis>-<engine>". The brand is the chassis maker,
# which is how the FIA credits constructors' titles and how standard records count wins.
# Names that merely contain a hyphen (Talbot-Lago, Tec-Mec, Arzani-Volpini, Behra-Porsche)
# are genuine constructor names and are NOT mapped. "Lotus" (2010-11) and "Lotus F1"
# (2012-15) are different teams and are NOT mapped to Team Lotus.
BRANDS = {
    # Team Lotus (classic Lotus, 1958-1994)
    172: "Team Lotus", 173: "Team Lotus", 176: "Team Lotus", 177: "Team Lotus",
    180: "Team Lotus", 201: "Team Lotus",
    # Cooper
    167: "Cooper", 168: "Cooper", 169: "Cooper", 170: "Cooper", 171: "Cooper",
    178: "Cooper", 186: "Cooper", 192: "Cooper", 193: "Cooper", 195: "Cooper",
    # Brabham
    181: "Brabham", 182: "Brabham", 183: "Brabham", 191: "Brabham", 204: "Brabham",
    # McLaren
    187: "McLaren", 188: "McLaren", 194: "McLaren", 198: "McLaren",
    # Others
    174: "De Tomaso", 175: "De Tomaso", 179: "De Tomaso",
    184: "LDS", 185: "LDS",
    189: "Eagle", 190: "Eagle",
    196: "Matra",
    197: "BRM",
    199: "March", 200: "March",
    202: "Shadow", 203: "Shadow",
}


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path}: {len(rows)} rows")


def final_round_leaders(standings, races, key):
    """Return {season: id} for position 1 after the last round that has standings."""
    race_season = {r["raceId"]: (int(r["year"]), int(r["round"])) for r in races}
    last_round = {}
    for s in standings:
        y, rnd = race_season[s["raceId"]]
        last_round[y] = max(last_round.get(y, 0), rnd)
    leaders = {}
    for s in standings:
        y, rnd = race_season[s["raceId"]]
        if rnd == last_round[y] and s["position"] == "1":
            if y in leaders:
                sys.exit(f"two leaders in {y}")
            leaders[y] = int(s[key])
    return leaders, last_round


def main():
    os.makedirs(OUT, exist_ok=True)
    races = read(os.path.join(RAW, "races.csv"))
    drivers = {int(d["driverId"]): f'{d["forename"]} {d["surname"]}' for d in read(os.path.join(CUR, "drivers.csv"))}
    constructors = {int(c["constructorId"]): c["name"] for c in read(os.path.join(CUR, "constructors.csv"))}

    d_lead, d_last = final_round_leaders(read(os.path.join(RAW, "driver_standings.csv")), races, "driverId")
    c_lead, c_last = final_round_leaders(read(os.path.join(RAW, "constructor_standings.csv")), races, "constructorId")

    # Completed seasons only: the last standings round must equal the season's last race in races.csv
    season_rounds = {}
    for r in races:
        season_rounds[int(r["year"])] = max(season_rounds.get(int(r["year"]), 0), int(r["round"]))
    for y in range(1950, LAST_COMPLETE_SEASON + 1):
        assert d_last[y] == season_rounds[y], f"driver standings incomplete in {y}"
    for y in range(1958, LAST_COMPLETE_SEASON + 1):
        assert c_last[y] == season_rounds[y], f"constructor standings incomplete in {y}"

    write(os.path.join(OUT, "driver_champions.csv"), ["Season", "Driver ID", "Driver Name"],
          [[y, d_lead[y], drivers[d_lead[y]]] for y in range(1950, LAST_COMPLETE_SEASON + 1)])

    write(os.path.join(OUT, "constructor_champions.csv"), ["Season", "Constructor ID", "Constructor Name", "Constructor Brand"],
          [[y, c_lead[y], constructors[c_lead[y]], BRANDS.get(c_lead[y], constructors[c_lead[y]])]
           for y in range(1958, LAST_COMPLETE_SEASON + 1)])

    for cid in BRANDS:
        assert cid in constructors, f"unknown constructor {cid}"
    write(os.path.join(OUT, "constructor_brands.csv"), ["Constructor ID", "Constructor Name", "Constructor Brand"],
          [[cid, constructors[cid], BRANDS[cid]] for cid in sorted(BRANDS)])


if __name__ == "__main__":
    main()
