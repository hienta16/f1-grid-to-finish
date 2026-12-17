"""Published copy of the original script. Only change: absolute D:/ path replaced by a repo-relative one.

Independent validation of the full-history (1950-2026) model design.

Re-implements, in pandas, exactly what the Power Query steps and DAX measures in
the design spec (not published; rules summarised in docs/data-model-and-metrics.md) are meant to produce, then prints the expected values.

Checks that FAIL raise AssertionError (integrity, Page 1 regression, reference files).
Comparisons with published career totals are printed as OK/DIFF only (they come from
public records, not from this dataset).

Inputs (read only): data/current/*.csv and data/reference/*.csv
                    (run build_reference.py first if data/reference/ is missing)
Usage:              python -I -X utf8 validate_history.py
                    (if numpy stops with "OpenBLAS error: Memory allocation", set
                    OPENBLAS_NUM_THREADS=1 in the shell and run again)
Output of the last run: validate_history_output.txt (same folder).
"""
import os

import pandas as pd

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
CUR = os.path.join(DATA, "current")
REF = os.path.join(DATA, "reference")
NA = [r"\N"]
pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 200)


def read(folder, name):
    return pd.read_csv(os.path.join(folder, name), na_values=NA, keep_default_na=False)


def section(title):
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)


# ---------------------------------------------------------------- model tables (Power Query)
races_src = read(CUR, "races.csv")
Races = races_src.rename(columns={"raceId": "Race ID", "year": "Season", "round": "Round", "name": "Race Name", "date": "Race Date"})[
    ["Race ID", "Season", "Round", "Race Name", "Race Date"]].copy()            # no year filter any more
Races["Race Label"] = Races.Season.astype(str) + " R" + Races.Round.astype(str) + " " + Races["Race Name"]
Races["Race Type"] = Races["Race Name"].where(Races["Race Name"] == "Indianapolis 500", "Grand Prix")

res_src = read(CUR, "results.csv")
Results = res_src.rename(columns={"resultId": "Result ID", "raceId": "Race ID", "driverId": "Driver ID", "constructorId": "Constructor ID",
                                  "statusId": "Status ID", "grid": "Grid Position", "position": "Classified Position",
                                  "positionText": "Position Text", "positionOrder": "Finishing Order", "points": "Points",
                                  "laps": "Laps Completed"})[
    ["Result ID", "Race ID", "Driver ID", "Constructor ID", "Status ID", "Grid Position", "Classified Position",
     "Position Text", "Finishing Order", "Points", "Laps Completed"]]
Results = Results.merge(Races[["Race ID", "Season"]], on="Race ID", how="inner")        # Merge (Inner) + expand Season
pg = Results["Grid Position"] - Results["Classified Position"]
Results["Places Gained"] = pg.where(Results["Classified Position"].notna() & (Results["Grid Position"] != 0))
Results["Positions Moved"] = Results["Places Gained"].abs()
pt, laps0 = Results["Position Text"], Results["Laps Completed"] == 0
Results["Started"] = (~((pt == "F") | (laps0 & pt.isin(["W", "E"])))).astype(int)
Results["Race Position Key"] = Results["Race ID"].astype(str) + "-" + Results["Classified Position"].astype("Int64").astype(str)
Results.loc[Results["Classified Position"].isna(), "Race Position Key"] = None

drv_src = read(CUR, "drivers.csv")
Drivers = drv_src.assign(**{"Driver Name": drv_src.forename + " " + drv_src.surname}).rename(
    columns={"driverId": "Driver ID", "code": "Driver Code", "nationality": "Driver Nationality"})[
    ["Driver ID", "Driver Code", "Driver Name", "Driver Nationality"]]
Drivers = Drivers[Drivers["Driver ID"].isin(Results["Driver ID"])]

brands = read(REF, "constructor_brands.csv")
con_src = read(CUR, "constructors.csv")
Constructors = con_src.rename(columns={"constructorId": "Constructor ID", "name": "Constructor Name", "nationality": "Constructor Nationality"})[
    ["Constructor ID", "Constructor Name", "Constructor Nationality"]]
Constructors = Constructors[Constructors["Constructor ID"].isin(Results["Constructor ID"])]
Constructors = Constructors.merge(brands[["Constructor ID", "Constructor Brand"]].rename(columns={"Constructor Brand": "Mapped Brand"}),
                                  on="Constructor ID", how="left")
Constructors["Constructor Brand"] = Constructors["Mapped Brand"].fillna(Constructors["Constructor Name"])
Constructors = Constructors.drop(columns="Mapped Brand")

st_src = read(CUR, "status.csv")
FinishStatus = st_src[st_src.statusId.isin(Results["Status ID"])]

Seasons = Races.groupby("Season").size().rename("Grands Prix").reset_index()
Seasons["Decade"] = (Seasons.Season // 10 * 10).astype(str) + "s"

DriverTitles = read(REF, "driver_champions.csv")[["Season", "Driver ID"]]
ConstructorTitles = read(REF, "constructor_champions.csv")[["Season", "Constructor ID"]]

# Wide fact for convenient filtering (what the relationships do in Power BI)
F = (Results.merge(Races[["Race ID", "Race Type", "Race Name"]], on="Race ID")
     .merge(Drivers[["Driver ID", "Driver Name"]], on="Driver ID")
     .merge(Constructors[["Constructor ID", "Constructor Name", "Constructor Brand"]], on="Constructor ID"))
DT = DriverTitles.merge(Drivers[["Driver ID", "Driver Name"]], on="Driver ID")
CT = ConstructorTitles.merge(Constructors[["Constructor ID", "Constructor Brand", "Constructor Name"]], on="Constructor ID")


# ---------------------------------------------------------------- measures (DAX equivalents)
def race_results(f): return len(f)
def gp_count(f): return f["Race ID"].nunique()
def pole_starts(f): return int((f["Grid Position"] == 1).sum())
def wins_from_pole(f): return int(((f["Grid Position"] == 1) & (f["Classified Position"] == 1)).sum())
def eligible(f): return int(f["Places Gained"].notna().sum())
def avg_gained(f): return f["Places Gained"].mean()
def avg_moved(f): return f["Positions Moved"].mean()
def points(f): return f["Points"].sum()
def race_starts(f): return f.loc[f.Started == 1, "Race ID"].nunique()
def wins(f): return f.loc[f["Classified Position"] == 1, "Race ID"].nunique()
def podiums(f): return f.loc[f["Classified Position"] <= 3, "Race Position Key"].nunique()
def poles(f): return f.loc[f["Grid Position"] == 1, "Race ID"].nunique()


def scope(seasons=None, race_type=None, max_season=None):
    f = F
    if seasons is not None:
        f = f[f.Season.isin(seasons)]
    if max_season is not None:
        f = f[f.Season <= max_season]
    if race_type is not None:
        f = f[f["Race Type"] == race_type]
    return f


def leaderboard(f, by, dt=None, max_season=None):
    g = f.groupby(by)
    t = pd.DataFrame({
        "Entries": g["Race ID"].nunique(),
        "Starts": g.apply(race_starts, include_groups=False),
        "Wins": g.apply(wins, include_groups=False),
        "Podiums": g.apply(podiums, include_groups=False),
        "Poles": g.apply(poles, include_groups=False),
        "Points": g["Points"].sum(),
        "First": g["Season"].min(),
        "Last": g["Season"].max(),
    })
    t["Win Rate"] = (t.Wins / t.Starts).round(3)
    if dt is not None:
        d = dt if max_season is None else dt[dt.Season <= max_season]
        t["Titles"] = d.groupby(by).size().reindex(t.index).fillna(0).astype(int)
    return t


def top(t, col, n=10, extra=()):
    """Rows ranked <= n (ties share a rank, like RANKX default), so boundary ties are visible."""
    cols = ["Rank", col] + [c for c in extra if c != col]
    t = t.assign(Rank=t[col].rank(method="min", ascending=False).astype(int))
    return t[t.Rank <= n].sort_values([col, "Wins"], ascending=False)[cols]


# =========================================================================== A. row counts
section("A. Model row counts (full history)")
counts = {"Races": len(Races), "Results": len(Results), "Drivers": len(Drivers), "Constructors": len(Constructors),
          "Finish Status": len(FinishStatus), "Seasons": len(Seasons), "Driver Champions": len(DriverTitles),
          "Constructor Champions": len(ConstructorTitles), "Constructor Brands (staging)": len(brands),
          "Constructor Brand values": Constructors["Constructor Brand"].nunique()}
for k, v in counts.items():
    print(f"{k:32s}{v:>8,}")
assert len(Results) == len(res_src), "Inner merge with unfiltered Races must keep every result"
for t, k in [(Races, "Race ID"), (Results, "Result ID"), (Drivers, "Driver ID"), (Constructors, "Constructor ID"), (Seasons, "Season")]:
    assert t[k].is_unique, k
assert Races["Race Label"].is_unique and Drivers["Driver Name"].is_unique
assert Constructors.groupby("Constructor Brand")["Constructor ID"].count().sum() == len(Constructors)
assert DriverTitles["Driver ID"].isin(Drivers["Driver ID"]).all() and ConstructorTitles["Constructor ID"].isin(Constructors["Constructor ID"]).all()
assert DriverTitles.Season.is_unique and ConstructorTitles.Season.is_unique
print("Seasons", Seasons.Season.min(), "-", Seasons.Season.max(), "| Grands Prix in 2026:", int(Seasons.loc[Seasons.Season == 2026, "Grands Prix"].iloc[0]))
print("Race Type rows:", Races["Race Type"].value_counts().to_dict())
print("Results by Started:", Results.Started.value_counts().to_dict())

# =========================================================================== B. Page 1 regression
section("B. Page 1 regression: page filter Races[Season] >= 2025 on the full-history model")
p1 = F[F.Season >= 2025]
exp = {"Race Results": 963, "Grand Prix Count": 46, "Distinct drivers": 26, "Distinct constructors": 12,
       "Distinct statuses": 5, "Grand Prix Points": 4646, "Pole Starts": 46, "Wins From Pole": 31,
       "Eligible Starts": 821, "Sum Places Gained": 847}
got = {"Race Results": race_results(p1), "Grand Prix Count": gp_count(p1), "Distinct drivers": p1["Driver ID"].nunique(),
       "Distinct constructors": p1["Constructor ID"].nunique(), "Distinct statuses": p1["Status ID"].nunique(),
       "Grand Prix Points": points(p1), "Pole Starts": pole_starts(p1), "Wins From Pole": wins_from_pole(p1),
       "Eligible Starts": eligible(p1), "Sum Places Gained": int(p1["Places Gained"].sum())}
for k in exp:
    print(f"{k:24s} expected {exp[k]:>6}  got {got[k]:>8}")
    assert exp[k] == got[k], k
print(f"Pole-to-Win Rate {wins_from_pole(p1) / pole_starts(p1):.1%} | Avg Places Gained {avg_gained(p1):.2f} | Avg Positions Moved {avg_moved(p1):.2f}")
assert round(avg_gained(p1), 2) == 1.03 and round(avg_moved(p1), 2) == 2.94
for s, (ps, wp) in {2025: (24, 16), 2026: (22, 15)}.items():
    f = p1[p1.Season == s]
    assert (pole_starts(f), wins_from_pole(f)) == (ps, wp)
team = {"McLaren": (17, 12), "Mercedes": (15, 11), "Red Bull": (11, 8), "Ferrari": (2, 0), "Alpine F1 Team": (1, 0)}
for c, v in team.items():
    f = p1[p1["Constructor Name"] == c]
    assert (pole_starts(f), wins_from_pole(f)) == v, c
print("By season and by team pole/win splits: identical to the validated Page 1 values")
print("New columns on Page 1 rows: Started=1 for", int(p1.Started.sum()), "of 963 (non-starters:", int((p1.Started == 0).sum()), ")")
assert (p1.Started == 0).sum() == 12  # the 12 'Did not start' results validated earlier
print("Team slicer without a visual-level filter would list", len(Constructors), "constructors instead of 12;",
      "Drivers slicer", len(Drivers), "instead of 26")

# =========================================================================== C. existing measures on full history
section("C. Existing measures evaluated on the whole history (no page filter)")
f = F
print(f"Race Results {race_results(f):,} | Grand Prix Count {gp_count(f):,} | Pole Starts {pole_starts(f):,} (races {gp_count(f):,})")
print(f"Wins From Pole {wins_from_pole(f):,} | Pole-to-Win Rate {wins_from_pole(f) / pole_starts(f):.1%} "
      f"(per race: {f.loc[(f['Grid Position'] == 1) & (f['Classified Position'] == 1), 'Race ID'].nunique()}/{gp_count(f)} = "
      f"{f.loc[(f['Grid Position'] == 1) & (f['Classified Position'] == 1), 'Race ID'].nunique() / gp_count(f):.1%})")
print(f"Eligible Starts {eligible(f):,} | Avg Places Gained {avg_gained(f):.2f} | Avg Positions Moved {avg_moved(f):.2f} | Grand Prix Points {points(f):,.2f}")
print("Grid 0 rows:", int((f['Grid Position'] == 0).sum()), "| classified with grid 0 (excluded from Places Gained):",
      int(((f['Grid Position'] == 0) & f['Classified Position'].notna()).sum()))
by_dec = f.assign(Decade=f.Season // 10 * 10).groupby("Decade").apply(
    lambda x: pd.Series({"Races": gp_count(x), "PoleWinRate": round(wins_from_pole(x) / pole_starts(x), 3),
                         "AvgMoved": round(avg_moved(x), 2), "Grid0": int((x['Grid Position'] == 0).sum())}), include_groups=False)
print(by_dec.to_string())

# =========================================================================== D. data facts behind the rules
section("D. Shared drives, duplicates and grid quirks")
dup = F[F.duplicated(["Race ID", "Driver ID"], keep=False)]
print("(race, driver) pairs with >1 row:", dup.groupby(["Race ID", "Driver ID"]).ngroups, "rows", len(dup), "seasons", dup.Season.min(), "-", dup.Season.max())
assert dup.groupby(["Race ID", "Driver ID"]).ngroups == 85 and dup.Season.max() <= 1978
cls = F[F["Classified Position"].notna()]
shared_pos = cls.groupby(["Race ID", "Classified Position"]).agg(n=("Driver ID", "size"), teams=("Constructor ID", "nunique"))
shared_pos = shared_pos[shared_pos.n > 1]
print("(race, classified position) shared by >1 driver:", len(shared_pos), "| all within one constructor:", bool((shared_pos.teams == 1).all()),
      "| on the podium:", int((shared_pos.index.get_level_values(1) <= 3).sum()))
w = F[F["Classified Position"] == 1]
print("Rows with position 1:", len(w), "| races:", w["Race ID"].nunique(), "| shared wins:")
print(w[w.duplicated("Race ID", keep=False)][["Season", "Race Name", "Driver Name", "Constructor Name"]].to_string(index=False))
g1 = F[F["Grid Position"] == 1]
multi = g1[g1.duplicated("Race ID", keep=False)]
print(f"Rows with grid 1: {len(g1)} | races with >1 grid-1 row: {multi['Race ID'].nunique()} (extra driver pole credits:"
      f" {multi.groupby('Race ID')['Driver ID'].nunique().sub(1).sum()})")
print(multi.sort_values(["Season", "Race Name"])[["Season", "Race Name", "Driver Name", "Constructor Name", "Position Text"]].to_string(index=False))
print("Constructor pole total (sum over brands) vs races:",
      int(F[F["Grid Position"] == 1].groupby("Constructor Brand")["Race ID"].nunique().sum()), "vs", gp_count(F))
print("Position Text counts for non-starters:", F[F.Started == 0]["Position Text"].value_counts().to_dict())
print("Indianapolis 500: races", int((Races["Race Type"] == "Indianapolis 500").sum()), "| results", int((F["Race Type"] == "Indianapolis 500").sum()),
      "| drivers who only raced Indy:", int(F.groupby("Driver ID")["Race Type"].apply(lambda s: (s == "Indianapolis 500").all()).sum()),
      "| constructors only at Indy:", int(F.groupby("Constructor Brand")["Race Type"].apply(lambda s: (s == "Indianapolis 500").all()).sum()))
print("Podium keys in history:", podiums(F), "| podium rows:", int((F["Classified Position"] <= 3).sum()))

# =========================================================================== E. drivers
section("E. Drivers 1950-2026 (all race types, all seasons)")
D = leaderboard(F, "Driver Name", DT)
print("Drivers with >=1 win:", int((D.Wins > 0).sum()), "| with a title:", int((D.Titles > 0).sum()))
for col in ["Wins", "Podiums", "Poles", "Starts", "Titles"]:
    print(f"\nTop 10 by {col}")
    print(top(D, col, extra=["Wins", "Podiums", "Poles", "Starts", "Titles"]).to_string())
print("\nTop 10 by Win Rate (Starts >= 50)")
print(D[D.Starts >= 50].sort_values("Win Rate", ascending=False).head(10)[["Win Rate", "Wins", "Starts"]].to_string())
print("\nDrivers' title count distribution (titles >= 2):")
print(D[D.Titles >= 2].sort_values(["Titles", "Wins"], ascending=False)[["Titles"]].T.to_string())

# =========================================================================== F. constructors
section("F. Constructors 1950-2026 by Constructor Brand")
K = leaderboard(F, "Constructor Brand", CT)
print("Brands:", len(K), "| with >=1 win:", int((K.Wins > 0).sum()), "| with a title:", int((K.Titles > 0).sum()))
for col in ["Wins", "Podiums", "Poles", "Starts", "Titles"]:
    print(f"\nTop 10 by {col}")
    print(top(K, col, extra=["Wins", "Podiums", "Poles", "Starts", "Titles"]).to_string())
print("\nTop 10 by Win Rate (Starts >= 100)")
print(K[K.Starts >= 100].sort_values("Win Rate", ascending=False).head(10)[["Win Rate", "Wins", "Starts"]].to_string())
KR = leaderboard(F, "Constructor Name", None)
print("\nSame metrics by recorded Constructor Name (no brand grouping) - why the brand column is needed:")
for n in ["Team Lotus", "Lotus-Climax", "Lotus-Ford", "Brabham", "Brabham-Repco", "Cooper-Climax", "Matra-Ford", "McLaren", "McLaren-Ford"]:
    print(f"  {n:16s} wins {KR.loc[n, 'Wins']:>3}  titles {int((CT['Constructor Name'] == n).sum())}")
print("Title holders by recorded name would be:", CT["Constructor Name"].value_counts().head(8).to_dict())

# =========================================================================== G. podium, trends, 2026, head-to-head
section("G. Podium cards, trend samples, 2026 leader, head-to-head defaults")
for name, t in [("Drivers", D), ("Constructor brands", K)]:
    r = t.Wins.rank(method="min", ascending=False)
    print(f"{name} podium by Wins:", [(i, int(t.loc[i, 'Wins'])) for i in t[r <= 3].sort_values('Wins', ascending=False).index])
noindy = scope(race_type="Grand Prix")
print("Excluding Indianapolis 500 - top 3 unchanged? drivers:",
      list(leaderboard(noindy, "Driver Name").sort_values("Wins", ascending=False).head(3).index),
      "| Indy-only winners lost:", sorted(set(D[D.Wins > 0].index) - set(leaderboard(noindy, "Driver Name").query("Wins > 0").index)))
print("Trend legend Top 5 drivers by Wins:", list(D.sort_values("Wins", ascending=False).head(5).index))
print("Trend legend Top 6 brands by Wins:", list(K.sort_values("Wins", ascending=False).head(6).index))


def season_share(f, col, val, season, race_type=None):
    s = f[f.Season == season]
    if race_type:
        s = s[s["Race Type"] == race_type]
    n_races = len(Races[(Races.Season == season) & ((Races["Race Type"] == race_type) if race_type else True)])
    x = s[s[col] == val]
    return wins(x), n_races, wins(x) / n_races, x.Points.sum() / s.Points.sum()


for col, val, season, rt in [("Constructor Brand", "Red Bull", 2023, None), ("Constructor Brand", "McLaren", 1988, None),
                             ("Constructor Brand", "Mercedes", 2016, None), ("Constructor Brand", "Ferrari", 2002, None),
                             ("Driver Name", "Max Verstappen", 2023, None), ("Driver Name", "Michael Schumacher", 2004, None),
                             ("Driver Name", "Alberto Ascari", 1952, None), ("Driver Name", "Alberto Ascari", 1952, "Grand Prix"),
                             ("Driver Name", "Andrea Kimi Antonelli", 2026, None), ("Constructor Brand", "Mercedes", 2026, None)]:
    wn, n, ws, ps = season_share(F, col, val, season, rt)
    print(f"{val:22s} {season} {rt or 'all races':10s}: wins {wn}/{n} = Race Win Share {ws:.1%} | Points Share {ps:.1%}")

s26 = F[F.Season == 2026]
print("\n2026 Grand Prix points leaders (sprints excluded):")
print(s26.groupby("Driver Name").Points.sum().sort_values(ascending=False).head(3).to_string())
print(s26.groupby("Constructor Brand").Points.sum().sort_values(ascending=False).head(3).to_string())
print("\nHead-to-head defaults (all seasons, all race types):")
print(D.loc[["Lewis Hamilton", "Michael Schumacher"], ["Titles", "Wins", "Podiums", "Poles", "Starts", "Win Rate", "First", "Last"]].to_string())
print(K.loc[["Ferrari", "McLaren"], ["Titles", "Wins", "Podiums", "Poles", "Starts", "Win Rate", "First", "Last"]].to_string())

# =========================================================================== H. reference files
section("H. Reference files vs independently known champions")
known_drivers = ("Farina Fangio Ascari Ascari Fangio Fangio Fangio Fangio Hawthorn Brabham Brabham P.Hill G.Hill Clark Surtees "
                 "Clark Brabham Hulme G.Hill Stewart Rindt Stewart Fittipaldi Stewart Fittipaldi Lauda Hunt Lauda Andretti "
                 "Scheckter Jones Piquet K.Rosberg Piquet Lauda Prost Prost Piquet Senna Prost Senna Senna Mansell Prost "
                 "M.Schumacher M.Schumacher D.Hill Villeneuve Häkkinen Häkkinen M.Schumacher M.Schumacher M.Schumacher "
                 "M.Schumacher M.Schumacher Alonso Alonso Räikkönen Hamilton Button Vettel Vettel Vettel Vettel Hamilton "
                 "Hamilton N.Rosberg Hamilton Hamilton Hamilton Hamilton Verstappen Verstappen Verstappen Verstappen Norris").split()
assert len(known_drivers) == 76
dt_names = read(REF, "driver_champions.csv")
for (season, name), k in zip(dt_names[["Season", "Driver Name"]].itertuples(index=False), known_drivers):
    surname = k.split(".")[-1]
    assert name.endswith(surname), (season, name, k)
    initial = k.split(".")[0] if "." in k else None
    assert initial is None or name.startswith(initial[0]), (season, name, k)
print("driver_champions.csv: 76 seasons match the published list of champions 1950-2025")
known_cons = ("Vanwall Cooper Cooper Ferrari BRM Lotus Ferrari Lotus Brabham Brabham Lotus Matra Lotus Tyrrell Lotus Lotus "
              "McLaren Ferrari Ferrari Ferrari Lotus Ferrari Williams Williams Ferrari Ferrari McLaren McLaren Williams Williams "
              "McLaren McLaren McLaren McLaren Williams Williams Williams Benetton Williams Williams McLaren Ferrari Ferrari "
              "Ferrari Ferrari Ferrari Ferrari Renault Renault Ferrari Ferrari Brawn RedBull RedBull RedBull RedBull Mercedes "
              "Mercedes Mercedes Mercedes Mercedes Mercedes Mercedes Mercedes RedBull RedBull McLaren McLaren").split()
assert len(known_cons) == 68
ct_names = read(REF, "constructor_champions.csv")
for (season, brand), k in zip(ct_names[["Season", "Constructor Brand"]].itertuples(index=False), known_cons):
    assert brand.replace(" ", "").replace("TeamLotus", "Lotus") == k, (season, brand, k)
print("constructor_champions.csv: 68 seasons match the published list 1958-2025 (at brand level)")
print("Title totals - drivers:", DT["Driver Name"].value_counts().head(6).to_dict())
print("Title totals - constructors (brand):", CT["Constructor Brand"].value_counts().head(7).to_dict())
br = read(REF, "constructor_brands.csv")
assert br["Constructor ID"].is_unique and (br["Constructor Name"] != br["Constructor Brand"]).all()
assert br["Constructor Name"].str.contains("-").all()
print("constructor_brands.csv:", len(br), "rows, every name is '<chassis>-<engine>', IDs unique")

# =========================================================================== I. published career totals (sanity only)
section("I. Sanity check against published career totals (OK = identical)")
pub_drivers = {  # name: (max season, wins, poles, podiums, starts)
    "Michael Schumacher": (2012, 91, 68, 155, 306), "Ayrton Senna": (1994, 41, 65, 80, 161),
    "Alain Prost": (1993, 51, 33, 106, 199), "Sebastian Vettel": (2022, 53, 57, 122, 299),
    "Jim Clark": (1968, 25, 33, 32, 72), "Juan Fangio": (1958, 24, 29, 35, 51),
    "Jackie Stewart": (1973, 27, 17, 43, 99), "Niki Lauda": (1985, 25, 24, 54, 171),
    "Nigel Mansell": (1995, 31, 32, 59, 187), "Nico Rosberg": (2016, 23, 30, 57, 206),
    "Stirling Moss": (1961, 16, 16, 24, 66), "Alberto Ascari": (1955, 13, 14, 17, 32),
    "Lewis Hamilton": (2024, 105, 104, 202, 356), "Max Verstappen": (2024, 63, 40, 112, 209),
    "Fernando Alonso": (2024, 32, 22, 106, 401), "Kimi Räikkönen": (2021, 21, 18, 103, 349),
}
for n, (mx, pw, pp, ppod, pst) in pub_drivers.items():
    t = leaderboard(F[(F["Driver Name"] == n) & (F.Season <= mx)], "Driver Name").loc[n]
    ours = (int(t.Wins), int(t.Poles), int(t.Podiums), int(t.Starts))
    flag = "OK  " if ours == (pw, pp, ppod, pst) else "DIFF"
    print(f"{flag} {n:20s} to {mx}: wins/poles/podiums/starts ours {ours} published {(pw, pp, ppod, pst)}")
pub_cons = {"Ferrari": (2024, 248, 16), "McLaren": (2024, 189, 9), "Williams": (2026, 114, 9), "Red Bull": (2024, 122, 6),
            "Brabham": (1992, 35, 2), "Cooper": (1969, 16, 2), "Renault": (2020, 35, 2), "Benetton": (2001, 27, 1),
            "Tyrrell": (1998, 23, 1), "BRM": (1977, 17, 1), "Vanwall": (1960, 9, 1), "Matra": (1972, 9, 1),
            "Brawn": (2009, 8, 1), "Alfa Romeo": (1951, 10, 0), "Maserati": (1960, 9, 0)}
for n, (mx, pw, pt_) in pub_cons.items():
    x = F[(F["Constructor Brand"] == n) & (F.Season <= mx)]
    tt = int(((CT["Constructor Brand"] == n) & (CT.Season <= mx)).sum())
    ours = (wins(x), tt)
    print(f"{'OK  ' if ours == (pw, pt_) else 'DIFF'} {n:12s} to {mx}: wins/titles ours {ours} published {(pw, pt_)}")
# =========================================================================== J. measure totals and filter scenarios
section("J. New-measure totals and two filter scenarios for reconciliation in Power BI")
print(f"No filters: Race Starts {race_starts(F)} | Wins {wins(F)} | Podiums {podiums(F)} | Pole Positions {poles(F)} | "
      f"Drivers' Titles {len(DriverTitles)} | Constructors' Titles {len(ConstructorTitles)} | Grand Prix Count {gp_count(F)}")
gp = scope(race_type="Grand Prix")
print(f"Race Type = Grand Prix: races {gp_count(gp)} | results {len(gp)} | Wins {wins(gp)} | Podiums {podiums(gp)} | drivers with a start "
      f"{gp.loc[gp.Started == 1, 'Driver ID'].nunique()} | brands with a start {gp.loc[gp.Started == 1, 'Constructor Brand'].nunique()}")
print("All race types: drivers with a start", F.loc[F.Started == 1, "Driver ID"].nunique(), "| brands with a start",
      F.loc[F.Started == 1, "Constructor Brand"].nunique())
for label, f, dt, ct in [("Seasons 2000-2026", F[F.Season >= 2000], DT[DT.Season >= 2000], CT[CT.Season >= 2000]),
                         ("Seasons 1950-1979", F[F.Season <= 1979], DT[DT.Season <= 1979], CT[CT.Season <= 1979])]:
    d, k = leaderboard(f, "Driver Name", dt), leaderboard(f, "Constructor Brand", ct)
    print(f"\n{label}: drivers top 3 by Wins {[(i, int(v)) for i, v in d.Wins.sort_values(ascending=False).head(4).items()]}")
    print(f"{label}: brands  top 3 by Wins {[(i, int(v)) for i, v in k.Wins.sort_values(ascending=False).head(4).items()]}")
    print(f"{label}: titles drivers {dt['Driver Name'].value_counts().head(3).to_dict()} | constructors {ct['Constructor Brand'].value_counts().head(3).to_dict()}")
h = leaderboard(F, "Driver Name", DT).loc[["Lewis Hamilton", "Michael Schumacher"]]
print("\nPodium Rate:", (h.Podiums / h.Starts).round(3).to_dict(), "| Grand Prix Count (entries):", h.Entries.to_dict())
print("Ferrari/McLaren entries:", leaderboard(F, "Constructor Brand").loc[["Ferrari", "McLaren"], "Entries"].to_dict())

print("\nAll assertions passed.")
