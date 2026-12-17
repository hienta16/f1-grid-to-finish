"""Check the Page 1 (2025-2026) headline figures against data/current.

Written in December 2026 for this repository; not part of the original pipeline.
Rules follow docs/data-model-and-metrics.md:
    Places Gained   = grid - position, only when position is numeric and grid != 0
    Positions Moved = |Places Gained|
    Pole-to-Win     = wins from grid 1 / starts from grid 1

Usage: python -I -X utf8 scripts/check_page1.py   (exits with an error if a figure differs)
"""
import csv
import os
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

CUR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "current")


def read(name):
    with open(os.path.join(CUR, name + ".csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


races = {r["raceId"]: r for r in read("races") if int(r["year"]) >= 2025}
rows = [r for r in read("results") if r["raceId"] in races]

poles, pole_wins, front_row_wins, wins = defaultdict(int), defaultdict(int), 0, 0
moved = defaultdict(list)
gained_all, points = [], 0.0
for r in rows:
    season = races[r["raceId"]]["year"]
    points += float(r["points"])
    if r["grid"] == "1":
        poles[season] += 1
        pole_wins[season] += r["position"] == "1"
    if r["position"] == "1":
        wins += 1
        front_row_wins += r["grid"] in ("1", "2")
    if r["position"].isdigit() and r["grid"] != "0":
        g = int(r["grid"]) - int(r["position"])
        gained_all.append(g)
        moved[r["raceId"]].append(abs(g))

avg = lambda xs: sum(xs) / len(xs)


def rnd(x, n):  # half away from zero, as Power BI displays it (4.05 -> 4.1)
    return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))


by_race = {(races[k]["year"], races[k]["name"]): avg(v) for k, v in moved.items()}

got = {
    "results": len(rows),
    "grands_prix": len(races),
    "points": round(points),
    "pole_wins_2025": f"{pole_wins['2025']}/{poles['2025']}",
    "pole_wins_2026": f"{pole_wins['2026']}/{poles['2026']}",
    "front_row_winners": f"{front_row_wins}/{wins}",
    "eligible_starts": len(gained_all),
    "avg_places_gained": rnd(avg(gained_all), 2),
    "avg_positions_moved": rnd(avg([abs(g) for g in gained_all]), 2),
    "las_vegas_2025_2026": (rnd(by_race[("2025", "Las Vegas Grand Prix")], 1), rnd(by_race[("2026", "Las Vegas Grand Prix")], 1)),
    "silverstone_2025_2026": (rnd(by_race[("2025", "British Grand Prix")], 1), rnd(by_race[("2026", "British Grand Prix")], 1)),
    "japan_2025": rnd(by_race[("2025", "Japanese Grand Prix")], 1),
}
expected = {  # README key findings and docs/data-model-and-metrics.md
    "results": 963, "grands_prix": 46, "points": 4646,
    "pole_wins_2025": "16/24", "pole_wins_2026": "15/22", "front_row_winners": "40/46",
    "eligible_starts": 821, "avg_places_gained": 1.03, "avg_positions_moved": 2.94,
    "las_vegas_2025_2026": (4.8, 4.3), "silverstone_2025_2026": (4.7, 4.1), "japan_2025": 0.9,
}
bad = 0
for k, e in expected.items():
    ok = got[k] == e
    bad += not ok
    print(f"{'OK  ' if ok else 'FAIL'} {k}: {got[k]}" + ("" if ok else f" (expected {e})"))
lowest = min(by_race, key=by_race.get)
print(f"Lowest positions moved: {lowest[0]} {lowest[1]} {by_race[lowest]:.1f}")
sys.exit(1 if bad else 0)
