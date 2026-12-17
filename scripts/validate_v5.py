"""Published copy of the original script. Only change: absolute D:/ paths replaced by repo-relative ones.

Expected values for the history pages (v5), computed from the raw CSV files only.

Standard library only (csv module); no pandas, no Power BI.
Inputs (read only): data/current/*.csv
Output:             docs/expected-values.md (or the path given as argument).
Usage:              python -I -X utf8 scripts/validate_v5.py [out_file]

Model rules replicated:
- Driver Name = forename + " " + surname; Constructor Brand = constructor_brands.csv mapping, else constructor name.
- Race Type = "Indianapolis 500" if race name is exactly that, else "Grand Prix".
- Started = 0 if positionText == "F" or (laps == 0 and positionText in W/E), else 1.
- Race Starts = distinct races with Started = 1; Wins = distinct races with position = 1;
  Pole Positions = distinct races with grid = 1; Podiums = distinct (race, position) with position in 1..3.
- Titles = rows of the champion files (constructors grouped by brand through Constructor ID).
- Places Gained = grid - position when position is not null and grid != 0.
- Wins Rank = RANKX (ties share a rank, next rank skipped).
"""
import csv
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUR = os.path.join(ROOT, "data", "current")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "expected-values.md")
NA = r"\N"


def read(name):
    with open(os.path.join(CUR, name), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def num(v, cast=int):
    return None if v in (NA, "") else cast(v)


# ------------------------------------------------------------------ load
races = {}
for r in read("races.csv"):
    races[int(r["raceId"])] = {"season": int(r["year"]), "round": int(r["round"]), "name": r["name"],
                               "type": "Indianapolis 500" if r["name"] == "Indianapolis 500" else "Grand Prix"}
drivers = {int(r["driverId"]): r["forename"] + " " + r["surname"] for r in read("drivers.csv")}
brand_map = {int(r["Constructor ID"]): r["Constructor Brand"] for r in read("constructor_brands.csv")}
cons_name = {int(r["constructorId"]): r["name"] for r in read("constructors.csv")}
cons_brand = {cid: brand_map.get(cid, n) for cid, n in cons_name.items()}
dchamp = [(int(r["Season"]), int(r["Driver ID"])) for r in read("driver_champions.csv")]
cchamp = [(int(r["Season"]), int(r["Constructor ID"]), r["Constructor Brand"]) for r in read("constructor_champions.csv")]

R = []  # wide result rows (inner join with races)
for r in read("results.csv"):
    rid = int(r["raceId"])
    if rid not in races:
        continue
    ra = races[rid]
    pos, grid, laps, pt = num(r["position"]), num(r["grid"]), num(r["laps"]), r["positionText"]
    started = 0 if (pt == "F" or (laps == 0 and pt in ("W", "E"))) else 1
    pg = (grid - pos) if (pos is not None and grid is not None and grid != 0) else None
    cid = int(r["constructorId"])
    R.append({"race": rid, "season": ra["season"], "type": ra["type"], "drv": int(r["driverId"]),
              "driver": drivers[int(r["driverId"])], "cid": cid, "cname": cons_name[cid], "brand": cons_brand[cid],
              "pos": pos, "grid": grid, "pt": pt, "laps": laps, "started": started, "pg": pg,
              "points": num(r["points"], float) or 0.0})

# Driver names must be unique among drivers with results (the model's name axis)
_names = defaultdict(set)
for x in R:
    _names[x["driver"]].add(x["drv"])
assert all(len(v) == 1 for v in _names.values()), "duplicate driver names"

DT = [(s, drivers[d]) for s, d in dchamp]                          # (season, driver name)
CT = [(s, cons_brand[c]) for s, c, _ in cchamp]                     # brand via Constructor ID (model relationship)
assert all(cons_brand[c] == b for _, c, b in cchamp), "brand column in constructor_champions disagrees with mapping"


# ------------------------------------------------------------------ measures
def race_starts(rows): return len({x["race"] for x in rows if x["started"] == 1})
def wins(rows): return len({x["race"] for x in rows if x["pos"] == 1})
def poles(rows): return len({x["race"] for x in rows if x["grid"] == 1})
def podiums(rows): return len({(x["race"], x["pos"]) for x in rows if x["pos"] is not None and x["pos"] <= 3})
def n_races(rows): return len({x["race"] for x in rows})


def scope(lo=None, hi=None, gp_only=False, rows=None):
    rows = R if rows is None else rows
    return [x for x in rows if (lo is None or x["season"] >= lo) and (hi is None or x["season"] <= hi)
            and (not gp_only or x["type"] == "Grand Prix")]


def titles_in(lo=None, hi=None, which="d"):
    src = DT if which == "d" else CT
    return [(s, n) for s, n in src if (lo is None or s >= lo) and (hi is None or s <= hi)]


def group(rows, key):
    g = defaultdict(list)
    for x in rows:
        g[x[key]].append(x)
    return g


def stats(rows, key, lo=None, hi=None):
    which = "d" if key == "driver" else "c"
    tcount = Counter(n for _, n in titles_in(lo, hi, which))
    out = {}
    for name, rs in group(rows, key).items():
        st = race_starts(rs)
        w, p = wins(rs), podiums(rs)
        out[name] = {"Starts": st, "Wins": w, "Podiums": p, "Poles": poles(rs), "Titles": tcount.get(name, 0),
                     "First": min(x["season"] for x in rs), "Last": max(x["season"] for x in rs),
                     "FirstStart": min((x["season"] for x in rs if x["started"]), default=None),
                     "LastStart": max((x["season"] for x in rs if x["started"]), default=None),
                     "WinRate": w / st if st else None, "PodiumRate": p / st if st else None}
    return out


def rankx(table, col):
    """RANKX default (SKIP ties): rank = 1 + number of names with a strictly higher value."""
    vals = sorted((v[col] for v in table.values()), reverse=True)
    return {n: 1 + sum(1 for v in vals if v > t[col]) for n, t in table.items()}


def top_by(table, col, n):
    rk = rankx(table, col)
    rows = [(rk[k], k, v[col]) for k, v in table.items() if rk[k] <= n]
    return sorted(rows, key=lambda t: (t[0], t[1]))


# ------------------------------------------------------------------ formatting
def f_int(v): return "–" if v is None else f"{v:,}"
def f_pct(v): return "–" if v is None else f"{v * 100:.1f}%"
def f_pg(v): return "–" if v is None else f"{v:+.2f}"


md = []


def h(t, lvl=2): md.append(f"\n{'#' * lvl} {t}\n")
def p(t): md.append(t)


def table(header, rows):
    md.append("| " + " | ".join(header) + " |")
    md.append("| " + " | ".join("---" for _ in header) + " |")
    for r in rows:
        md.append("| " + " | ".join(str(c) for c in r) + " |")
    md.append("")


checks = []  # (label, expected-from-docs, computed)


def check(label, expected, got):
    checks.append((label, expected, got, "Pass" if str(expected) == str(got) else "DIFF"))


# ------------------------------------------------------------------ 0. regression vs docs/validation.md
race_ids = set(races)
check("Results rows", "27,722", f"{len(R):,}")
check("Races rows", "1,171", f"{len(races):,}")
check("Race Type GP / Indy 500", "1,160 / 11",
      f"{sum(1 for r in races.values() if r['type'] == 'Grand Prix'):,} / {sum(1 for r in races.values() if r['type'] != 'Grand Prix')}")
st1 = sum(x["started"] for x in R)
check("Started = 1 / 0", "26,003 / 1,719", f"{st1:,} / {len(R) - st1:,}")
check("Constructor Brand distinct values (constructors with results)", "176", f"{len({x['brand'] for x in R})}")
check("Totals: Wins / Race Starts / Podiums / Poles", "1,171 / 1,171 / 3,512 / 1,171",
      f"{wins(R):,} / {race_starts(R):,} / {podiums(R):,} / {poles(R):,}")
check("Drivers' / Constructors' titles", "76 / 68", f"{len(DT)} / {len(CT)}")
gpR = scope(gp_only=True)
check("GP only: Wins / Podiums", "1,160 / 3,479", f"{wins(gpR):,} / {podiums(gpR):,}")
check("Names with ≥1 start: drivers / brands", "792 / 165",
      f"{len({x['driver'] for x in R if x['started']})} / {len({x['brand'] for x in R if x['started']})}")
check("GP only names with ≥1 start: drivers / brands", "689 / 134",
      f"{len({x['driver'] for x in gpR if x['started']})} / {len({x['brand'] for x in gpR if x['started']})}")

D_all, K_all = stats(R, "driver"), stats(R, "brand")
hd = D_all["Lewis Hamilton"]
check("Hamilton titles/wins/podiums/poles/starts/win rate/span", "7 / 106 / 209 / 105 / 402 / 26.4% / 2007–2026",
      f"{hd['Titles']} / {hd['Wins']} / {hd['Podiums']} / {hd['Poles']} / {hd['Starts']} / {f_pct(hd['WinRate'])} / {hd['First']}–{hd['Last']}")
ms = D_all["Michael Schumacher"]
check("M. Schumacher same", "7 / 91 / 155 / 68 / 307 / 29.6% / 1991–2012",
      f"{ms['Titles']} / {ms['Wins']} / {ms['Podiums']} / {ms['Poles']} / {ms['Starts']} / {f_pct(ms['WinRate'])} / {ms['First']}–{ms['Last']}")
for b, exp in [("Ferrari", "16 / 250 / 849 / 255 / 1,145 / 21.8% / 1950–2026"), ("McLaren", "10 / 206 / 569 / 181 / 1,015 / 20.3% / 1966–2026")]:
    k = K_all[b]
    check(f"{b} same", exp, f"{k['Titles']} / {k['Wins']} / {k['Podiums']} / {k['Poles']} / {k['Starts']:,} / {f_pct(k['WinRate'])} / {k['First']}–{k['Last']}")
check("Podium Rate Hamilton / M. Schumacher", "52.0% / 50.5%", f"{f_pct(hd['PodiumRate'])} / {f_pct(ms['PodiumRate'])}")
check("Brands top 5 by wins", "Ferrari 250, McLaren 206, Mercedes 144, Red Bull 134, Williams 114",
      ", ".join(f"{n} {v}" for _, n, v in sorted(top_by(K_all, "Wins", 5), key=lambda t: -t[2])))
check("Drivers top 5 by wins", "Lewis Hamilton 106, Michael Schumacher 91, Max Verstappen 75, Sebastian Vettel 53, Alain Prost 51",
      ", ".join(f"{n} {v}" for _, n, v in sorted(top_by(D_all, "Wins", 5), key=lambda t: -t[2])))
check("Constructors' titles Ferrari/McLaren/Williams/Mercedes/Team Lotus/Red Bull", "16/10/9/8/7/6",
      "/".join(str(K_all[b]["Titles"]) for b in ["Ferrari", "McLaren", "Williams", "Mercedes", "Team Lotus", "Red Bull"]))
check("Team Lotus wins / titles (brand)", "79 / 7", f"{K_all['Team Lotus']['Wins']} / {K_all['Team Lotus']['Titles']}")

# ------------------------------------------------------------------ 1. KPIs
h("Expected values v5 – history pages", 1)
p("Computed with the Python standard library from `D:\\f1-grid-to-finish\\data\\current\\*.csv` (script `validate_v5.py`). "
  "Not derived from Power BI. All race types unless stated; \"GP\" = Race Type = Grand Prix only.")

h("0. Regression against docs/validation.md (Historical model)")
table(["Check", "docs/validation.md", "Computed", "Result"], checks)

h("1. Page KPIs (no name filter)")


def kpis(lo, hi, gp_only):
    rows = scope(lo, hi, gp_only)
    race_tbl = [rid for rid, r in races.items() if (lo is None or r["season"] >= lo) and (hi is None or r["season"] <= hi)
                and (not gp_only or r["type"] == "Grand Prix")]
    dt, ct = titles_in(lo, hi, "d"), titles_in(lo, hi, "c")
    return {
        "Races (races table)": len(race_tbl),
        "Races with results": n_races(rows),
        "Constructors (brands) with ≥1 start": len({x["brand"] for x in rows if x["started"]}),
        "Brands with ≥1 win": len({x["brand"] for x in rows if x["pos"] == 1}),
        "Champion brands (distinct)": len({n for _, n in ct}),
        "Constructors' titles (rows)": len(ct),
        "Drivers with ≥1 start": len({x["driver"] for x in rows if x["started"]}),
        "Race winners (drivers with ≥1 win)": len({x["driver"] for x in rows if x["pos"] == 1}),
        "Champion drivers (distinct)": len({n for _, n in dt}),
        "Drivers' titles (rows)": len(dt),
        "Wins / Podiums / Poles / Race Starts": f"{wins(rows):,} / {podiums(rows):,} / {poles(rows):,} / {race_starts(rows):,}",
    }


ranges = [("All (1950–2026)", None, None), ("2000–2026", 2000, 2026), ("1950–1979", 1950, 1979)]
cols, data = [], []
for label, lo, hi in ranges:
    for gp in (False, True):
        cols.append(label + (" GP" if gp else ""))
        data.append(kpis(lo, hi, gp))
keys = list(data[0])
table(["KPI"] + cols, [[k] + [f_int(d[k]) if isinstance(d[k], int) else d[k] for d in data] for k in keys])
p("Titles are not filtered by Race Type (champion files have no race link), so GP columns repeat the title counts. "
  "Champion brands are mapped through Constructor ID → Constructor Brand (identical to the file's Constructor Brand column).")

# ------------------------------------------------------------------ 2. entity cards
h("2. Entity cards (all seasons)")
BRANDS = ["Ferrari", "McLaren", "Mercedes", "Red Bull", "Williams", "Team Lotus"]
DRIVERS = ["Lewis Hamilton", "Michael Schumacher", "Max Verstappen", "Sebastian Vettel", "Alain Prost", "Ayrton Senna",
           "Fernando Alonso", "Juan Fangio"]
K_gp, D_gp = stats(gpR, "brand"), stats(gpR, "driver")
rkK, rkD = rankx(K_all, "Wins"), rankx(D_all, "Wins")
h("Constructor brands", 3)
table(["Brand", "Wins Rank", "Starts", "Wins", "Podiums", "Poles", "Titles", "First", "Last", "Win rate", "Podium rate",
       "GP: Starts / Wins / Podiums"],
      [[b, rkK[b], f_int(k["Starts"]), k["Wins"], k["Podiums"], k["Poles"], k["Titles"], k["First"], k["Last"],
        f_pct(k["WinRate"]), f_pct(k["PodiumRate"]),
        f"{K_gp[b]['Starts']:,} / {K_gp[b]['Wins']} / {K_gp[b]['Podiums']}"] for b in BRANDS for k in [K_all[b]]])
h("Drivers", 3)
table(["Driver", "Wins Rank", "Starts", "Wins", "Podiums", "Poles", "Titles", "First", "Last", "Win rate", "Podium rate",
       "GP: Starts / Wins / Podiums"],
      [[d, rkD[d], k["Starts"], k["Wins"], k["Podiums"], k["Poles"], k["Titles"], k["First"], k["Last"],
        f_pct(k["WinRate"]), f_pct(k["PodiumRate"]),
        f"{D_gp[d]['Starts']} / {D_gp[d]['Wins']} / {D_gp[d]['Podiums']}"] for d in DRIVERS for k in [D_all[d]]])
span_diff = [n for n in BRANDS + DRIVERS for t in [(K_all if n in K_all else D_all)[n]] if (t["First"], t["Last"]) != (t["FirstStart"], t["LastStart"])]
p("First/Last = min/max season of any result row (entries). "
  + ("Same span when counting starts only for all names above." if not span_diff
     else "Differs from the starts-only span for: " + ", ".join(
         f"{n} ({(K_all if n in K_all else D_all)[n]['FirstStart']}–{(K_all if n in K_all else D_all)[n]['LastStart']})" for n in span_diff) + "."))

# ------------------------------------------------------------------ 3. podiums
h("3. Top 3 by wins (podium cards; screen order 2nd · 1st · 3rd)")
prow = []
for label, lo, hi in [("All seasons", None, None), ("2000–2026", 2000, 2026), ("1950–1979", 1950, 1979), ("2010–2019", 2010, 2019)]:
    for gp in (False, True):
        rows = scope(lo, hi, gp)
        for kind, key in (("Constructors", "brand"), ("Drivers", "driver")):
            t = stats(rows, key, lo, hi)
            top3 = top_by(t, "Wins", 3)
            by_rank = {}
            for rk, n, v in top3:
                by_rank.setdefault(rk, []).append(f"{n} {v}")
            fmt = lambda rk: " & ".join(by_rank.get(rk, ["–"]))
            prow.append([label + (" GP" if gp else ""), kind, fmt(1), fmt(2), fmt(3),
                         f"{fmt(2)} · {fmt(1)} · {fmt(3)}", top_by(t, "Wins", 4)[-1][1] + f" {top_by(t, 'Wins', 4)[-1][2]}"])
table(["Seasons", "Kind", "Rank 1", "Rank 2", "Rank 3", "Screen order (2nd · 1st · 3rd)", "Next (rank 4)"], prow)

# ------------------------------------------------------------------ 4. constructor filter scenarios
h("4. Drivers page with a constructor filter (wins counted only in races driven for that brand)")
for b in ["Ferrari", "McLaren"]:
    rows = [x for x in R if x["brand"] == b]
    t = stats(rows, "driver")
    rk = rankx(t, "Wins")
    top5 = sorted([n for n in t if rk[n] <= 5], key=lambda n: (rk[n], n))
    h(f"Constructor Brand = {b}", 3)
    table(["Wins Rank", "Driver", "Wins", "Starts", "Podiums", "Poles", "Win rate", "Seasons"],
          [[rk[n], n, t[n]["Wins"], t[n]["Starts"], t[n]["Podiums"], t[n]["Poles"], f_pct(t[n]["WinRate"]),
            f"{t[n]['First']}–{t[n]['Last']}"] for n in top5])
    p(f"Drivers with ≥1 start for {b}: {len({x['driver'] for x in rows if x['started']})}; race winners for {b}: "
      f"{len({x['driver'] for x in rows if x['pos'] == 1})}; brand wins {wins(rows)} (sum of driver wins "
      f"{sum(v['Wins'] for v in t.values())}; difference = shared wins counted for each driver).")

# ------------------------------------------------------------------ 5. grid to finish
h("5. Grid-to-finish, seasons 2000–2026")
mod = scope(2000, 2026)


def pg_stats(rows):
    v = [x["pg"] for x in rows if x["pg"] is not None]
    return (sum(v) / len(v) if v else None), len(v)


gd = {n: pg_stats(rs) for n, rs in group(mod, "driver").items()}
tot_avg, tot_n = pg_stats(mod)
p(f"All drivers 2000–2026: Average Places Gained {f_pg(tot_avg)} over {tot_n:,} eligible starts "
  f"(GP only: {f_pg(pg_stats(scope(2000, 2026, True))[0])}; Indianapolis 500 is not in this range).")
h("Selected drivers", 3)
table(["Driver", "Avg Places Gained", "Eligible starts", "Sum Places Gained"],
      [[d, f_pg(gd[d][0]), gd[d][1], f"{sum(x['pg'] for x in mod if x['driver'] == d and x['pg'] is not None):+d}"]
       if d in gd else [d, "– (no 2000+ results)", 0, "–"] for d in DRIVERS])
h("Top 10 by Average Places Gained (≥ 50 eligible starts in 2000–2026)", 3)
elig = sorted([(v[0], n, v[1]) for n, v in gd.items() if v[1] >= 50], key=lambda t: (-t[0], t[1]))
table(["#", "Driver", "Avg Places Gained", "Eligible starts", "Sum"],
      [[i + 1, n, f"{a:+.3f}", c, f"{a * c:+.0f}"] for i, (a, n, c) in enumerate(elig[:12])])
p(f"Rows 11–12 shown to expose the boundary. Drivers qualifying (≥ 50 eligible): {len(elig)}. "
  f"Bottom: {elig[-1][1]} {elig[-1][0]:+.3f} ({elig[-1][2]}).")
_ties = [(a, [n for b, n, _ in elig if b == a]) for a in sorted({a for a, _, _ in elig[:11]}, reverse=True)]
_ties = [(a, ns) for a, ns in _ties if len(ns) > 1]
if _ties:
    p("Exact ties (same sum and count, RANKX gives both the same rank): "
      + "; ".join(" = ".join(ns) + f" ({a:+.4f})" for a, ns in _ties) + ".")
h("Grid = 0 rows by decade (justifies the 2000+ cut-off)", 3)
dec = defaultdict(lambda: [0, 0, 0, 0])
for x in R:
    d = dec[x["season"] // 10 * 10]
    d[0] += 1
    if x["grid"] == 0:
        d[1] += 1
        if x["pos"] is not None:
            d[2] += 1
    if x["pg"] is not None:
        d[3] += 1
table(["Decade", "Results", "Grid = 0", "% of results", "Grid 0 and classified", "Eligible starts"],
      [[f"{k}s", f_int(v[0]), f_int(v[1]), f_pct(v[1] / v[0]), f_int(v[2]), f_int(v[3])] for k, v in sorted(dec.items())])
p(f"Total grid = 0 rows: {sum(v[1] for v in dec.values()):,}.")

# ------------------------------------------------------------------ 6. 2026 status
h("6. 2026 status")
r26 = {x["race"] for x in R if x["season"] == 2026}
last = max(r26, key=lambda rid: races[rid]["round"])
p(f"- 2026 races in races.csv: {sum(1 for r in races.values() if r['season'] == 2026)}; with results: {len(r26)}; "
  f"rounds {min(races[r]['round'] for r in r26)}–{races[last]['round']}.")
p(f"- Last round with results: R{races[last]['round']} {races[last]['name']}.")
p(f"- Driver champion row for 2026: {'yes' if any(s == 2026 for s, _ in DT) else 'none'}; constructor champion row for 2026: "
  f"{'yes' if any(s == 2026 for s, _ in CT) else 'none'} (latest: drivers {max(s for s, _ in DT)}, constructors {max(s for s, _ in CT)}).")
s26 = scope(2026, 2026)
lead_d = sorted(group(s26, "driver").items(), key=lambda kv: -wins(kv[1]))[:3]
lead_k = sorted(group(s26, "brand").items(), key=lambda kv: -wins(kv[1]))[:3]
p("- 2026 wins leaders: drivers " + ", ".join(f"{n} {wins(rs)}" for n, rs in lead_d)
  + "; brands " + ", ".join(f"{n} {wins(rs)}" for n, rs in lead_k) + ".")

h("Race Win Share samples (wins ÷ races in the season)", 3)
srows = []
for key, val, season, gp in [("brand", "Red Bull", 2023, False), ("brand", "McLaren", 1988, False), ("brand", "Mercedes", 2016, False),
                             ("driver", "Max Verstappen", 2023, False), ("driver", "Alberto Ascari", 1952, False),
                             ("driver", "Alberto Ascari", 1952, True), ("brand", "Mercedes", 1955, False),
                             ("brand", "Mercedes", 2026, False), ("brand", "Ferrari", 2026, False)]:
    nr = sum(1 for r in races.values() if r["season"] == season and (not gp or r["type"] == "Grand Prix"))
    w = wins([x for x in scope(season, season, gp) if x[key] == val])
    srows.append([val, season, "GP" if gp else "All", w, nr, f_pct(w / nr)])
table(["Name", "Season", "Race types", "Wins", "Races", "Race Win Share"], srows)

# ------------------------------------------------------------------ 7. shared drives
h("7. Shared-drive sanity checks")
pair = Counter((x["race"], x["drv"]) for x in R)
multi = [k for k, v in pair.items() if v > 1]
pod_rows = sum(1 for x in R if x["pos"] is not None and x["pos"] <= 3)
p1 = [x for x in R if x["pos"] == 1]
grid1 = Counter(x["race"] for x in R if x["grid"] == 1)
table(["Check", "Value"], [
    ["(race, driver) pairs with > 1 row", f"{len(multi)} (seasons {min(races[r]['season'] for r, _ in multi)}–{max(races[r]['season'] for r, _ in multi)})"],
    ["Podium rows vs distinct podium cars (race, position)", f"{pod_rows:,} vs {podiums(R):,}"],
    ["Position-1 rows vs races won", f"{len(p1):,} vs {wins(R):,}"],
    ["Races with > 1 grid-1 row", f"{sum(1 for v in grid1.values() if v > 1)}"],
    ["Sum of brand wins vs races (equal: every shared win was within one brand)", f"{sum(v['Wins'] for v in K_all.values()):,} vs {wins(R):,}"],
    ["Sum of driver wins vs races", f"{sum(v['Wins'] for v in D_all.values()):,} vs {wins(R):,}"],
])

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(md).lstrip() + "\n")

sys.stdout.reconfigure(encoding="utf-8")
diffs = [c for c in checks if c[3] != "Pass"]
print(f"Wrote {OUT}; regression checks {len(checks) - len(diffs)}/{len(checks)} pass")
for c in diffs:
    print("DIFF:", c)
