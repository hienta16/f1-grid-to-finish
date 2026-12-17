# Validation

Expected values were calculated independently from the CSV files in Python. They are compared with DAX queries against the Power BI model and, for history, with published career totals. Data cutoff: 2026 round 22 (Qatar GP). The **Power BI** column was checked on 2026-12-02 with DAX queries against the refreshed full-history model.

## Source checks (2026-12-02)

The integration checks below are printed by [`scripts/update_from_jolpica.py`](../scripts/update_from_jolpica.py) and stored in `data/current/manifest.json`.

| Check | Result |
| --- | --- |
| Original Kaggle files unchanged | Pass: SHA-256 identical for all 20 files |
| Newest published snapshot | Kaggle v9 and the GitHub mirror stop at round 15–16; Jolpica-F1 used for the rest |
| Kaggle rows preserved in `data/current/` | Pass: byte-identical; 7 races, 154 results and 1 driver appended |
| Kaggle vs Jolpica on overlapping races (2025 R1–24, 2026 R1–15) | 39 races, 0 differences (grid, finishing order, laps, points) |
| 2026 R16: publisher's provisional entry vs Jolpica | 5 field differences (3 statuses; Russell officially classified 20th); Jolpica used |
| Primary keys unique (results, races, drivers, constructors, circuits, status) | Pass |
| Orphan foreign keys | 0 |
| One row per (race, driver), 2025–26 | Pass, 963 rows |
| One pole sitter and one winner per race, 2025–26 | Pass, 46/46 |
| Finishing order 1..N in every race | Pass |
| Points per race, 2025–26 | 101 in every race |
| Results per race | 20 (2025), 22 (2026); 2025 R9 has 19 in both sources |
| Grid 0 (pit-lane) starts, 2025–26 | None |
| Race name "Bahrain Grand Prix in Malaysia" (2026 R16) | Kept as published: the Jolpica-F1 schedule places it at Sepang (Malaysia) on 4 Oct 2026, which matches the official announcement that the Bahrain GP moved to Malaysia |

Observations that shaped the Page 1 rules:

- Status is not classification: some *Retired* drivers are classified (90% distance rule), and some *Lapped* drivers are not.
- 6 disqualifications (5 of them at the 2025 Chinese and Las Vegas GPs) and 12 non-starters have no finishing position.
- 142 of 963 results (15%) are unclassified.

## Page 1 model checks

The Page 1 headline figures in the README are re-checked by [`scripts/check_page1.py`](../scripts/check_page1.py), added in December 2026.

The rows marked Pass were checked on 2026-12-02 with DAX, when the model held 2025–26 only. The regression row under [Historical model](#historical-model) repeats them on the full-history model.

| Check | Expected | Power BI |
| --- | --- | --- |
| Members in scope (Season ≥ 2025): Results / Races / Drivers / Constructors / Finish Status | 963 / 46 / 26 / 12 / 5 | Pass |
| Dimension keys unique; one row per (race, driver) | yes | Pass |
| Orphan fact rows | 0 | Pass |
| Grand Prix points | 4,646 (101 in each of 46 races) | Pass |
| Eligible starts / sum of Places Gained | 821 / 847 | Pass |
| Average Places Gained / Average Positions Moved | 1.03 / 2.94 | Pass |
| Pole starts / wins from pole | 46 / 31 = 67.4% (2025: 24/16, 2026: 22/15) | Pass |
| By team, both seasons | McLaren 17/12, Mercedes 15/11, Red Bull 11/8, Ferrari 2/0, Alpine 1/0 | Pass |
| Hand check, 2026 Azerbaijan GP | 1 Russell (grid 1), 2 Verstappen (grid 8, +6), 3 Hadjar (grid 4, +1) | Pass |
| Accented names (UTF-8) | São Paulo Grand Prix, Nico Hülkenberg | Pass |
| Measure errors | 0 | Pass |
| Refresh from `data/current/` | succeeds, latest race "2026 R22 Qatar Grand Prix" | Pass |
| Default view (2026, All teams): Grand Prix Count / Pole-to-Win Rate / Avg Places Gained / Avg Positions Moved | 22 / 68.2% ("15 of 22 poles") / +1.19 / 3.02 | Pass |
| Default view: Grand Prix Points / Eligible Starts | 2,222 / 397 | Pass |
| Team tiles = the season's Top 5 by Grand Prix points | 2025: McLaren, Mercedes, Red Bull, Ferrari, Williams. 2026: Mercedes, Ferrari, Red Bull, McLaren, RB F1 Team | Pass |
| Pole-to-win by team, 2026 / 2025 | Mercedes 9/13, McLaren 3/4, Red Bull 3/3, Ferrari 0/1 / McLaren 9/13, Red Bull 5/8, Mercedes 2/2, Ferrari 0/1 | Pass |
| Cumulative points after 2026 R22 | Mercedes 644, Ferrari 470, Red Bull 436, McLaren 402, RB F1 Team 108 | Pass |
| Car photo and credit for every Top-5 team and season leader | one image per team and season | Pass |
| Data cutoff label | "Data through 2026 R22 Qatar Grand Prix" | Pass |
| Hero, 2025 · Ferrari | 24 GP, 360 points, 0.0% ("0 of 1 poles"), +1.48, 2.71; Ferrari SF-25 photo | Pass |
| Wins / podiums, 2026 top 5 | Mercedes 13 / 26, Red Bull 4 / 16, Ferrari 2 / 13, McLaren 3 / 11, RB F1 Team 0 / 0 | Pass |
| Wins / podiums, 2025 top 5 | McLaren 14 / 34, Red Bull 8 / 15, Mercedes 2 / 12, Ferrari 0 / 7, Williams 0 / 2 | Pass |
| Positions gained by driver, 2026 (at least 10 eligible starts) | Pérez +3.3, Alonso +2.5, Verstappen +2.2, Lawson +2.0, Lindblad +1.9 | Pass |
| Team colour follows the selection | Mercedes `#00D2BE`, Ferrari `#E80020` with white tab text, All teams light grey `#E6E8EB` with dark text | Pass |
| Driver colour = team with the most entries | 2026: Hamilton Ferrari, Verstappen Red Bull, Sainz Williams. Career: Hamilton Mercedes, M. Schumacher Ferrari, Prost McLaren | Pass |
| Team tiles do not filter the five charts | Charts identical for 2026 · Mercedes and 2026 · All teams | Pass |

## Historical model

Scope: `data/current`, 1950 – 2026 R22, all race types unless stated. Constructors are grouped by Constructor Brand. Every expected value is an assertion in [`scripts/validate_history.py`](../scripts/validate_history.py) (pandas), and all of them pass.

### Model and totals

| Check | Expected | Power BI |
| --- | --- | --- |
| Rows: Results / Races / Drivers / Constructors / Finish Status | 27,722 / 1,171 / 867 / 213 / 139 | Pass |
| Rows: Seasons / Driver Champions / Constructor Champions | 77 / 76 / 68 | Pass |
| Relationships | 9, many-to-one, single direction, active; none from Results[Season] | Pass |
| Race Type | 1,160 Grand Prix, 11 Indianapolis 500 | Pass |
| Started = 1 / 0 | 26,003 / 1,719 (non-qualifiers 1,368, withdrawn 343, excluded 8) | Pass |
| Constructor Brand distinct values | 176 | Pass |
| Page 1 regression with `Season >= 2025` | 963 results, 46 GP, 4,646 points, 46 poles / 31 wins (67.4%), 821 eligible, 1.03 / 2.94, 26 drivers, 12 teams | Pass |
| Totals, no filter: Wins / Race Starts / Podiums / Pole Positions | 1,171 / 1,171 / 3,512 / 1,171 | Pass |
| Drivers' Titles / Constructors' Titles | 76 / 68 | Pass |
| Race Type = Grand Prix only: Wins / Podiums | 1,160 / 3,479 | Pass |
| Names with at least one start: drivers / brands | 792 / 165 (Grand Prix only: 689 / 134) | Pass |

### Page elements and leaderboards

| Check | Expected | Power BI |
| --- | --- | --- |
| Driver podium (Wins Rank 1–3) | Hamilton 106 · M. Schumacher 91 · Verstappen 75; unchanged with Grand Prix only | Pass |
| Constructor podium | Ferrari 250 · McLaren 206 · Mercedes 144 | Pass |
| Drivers, top 5 by wins | Hamilton 106, M. Schumacher 91, Verstappen 75, Vettel 53, Prost 51 | Pass |
| Drivers, top 5 by podiums / poles | Hamilton 209, M. Schumacher 155, Verstappen 140, Vettel 122, Prost and Alonso 106 / Hamilton 105, M. Schumacher 68, Senna 65, Vettel 57, Verstappen 51 | Pass |
| Drivers, top 5 by starts | Alonso 448, Hamilton 402, Räikkönen 351, Barrichello 322, M. Schumacher 307 | Pass |
| Drivers' titles | Hamilton 7, M. Schumacher 7, Fangio 5, Verstappen 4, Vettel 4, Prost 4 | Pass |
| Brands, top 5 by wins / podiums | Ferrari 250, McLaren 206, Mercedes 144, Red Bull 134, Williams 114 / Ferrari 849, McLaren 569, Mercedes 336, Williams 315, Red Bull 313 | Pass |
| Brands, top 5 by poles / starts | Ferrari 255, McLaren 181, Mercedes 157, Williams 128, Red Bull 114 / Ferrari 1,145, McLaren 1,015, Williams 885, Team Lotus 491, Sauber 440 | Pass |
| Constructors' titles | Ferrari 16, McLaren 10, Williams 9, Mercedes 8, Team Lotus 7, Red Bull 6 | Pass |
| Win Rate leaders | Drivers (≥ 50 starts): Fangio 47.1%, Clark 34.7%, M. Schumacher 29.6%. Brands (≥ 100 starts): Mercedes 39.7%, Red Bull 30.5%, Ferrari 21.8% | Pass |
| Trend legend (Top N by wins) | Hamilton, M. Schumacher, Verstappen, Vettel, Prost / Ferrari, McLaren, Mercedes, Red Bull, Williams, Team Lotus | Pass |
| Podium chart order (2nd – 1st – 3rd) | McLaren 206 · Ferrari 250 · Mercedes 144 / M. Schumacher 91 · Hamilton 106 · Verstappen 75 | Pass (screenshot) |
| Ranking chart, default metric | Wins, Top 10: Ferrari … Tyrrell 23 / Hamilton … Lauda and Clark 25 (tie kept, 11 bars) | Pass (screenshot) |
| Head-to-head tiles on screen | Same values as the head-to-head rows above, plus Podium Rate Hamilton 52.0%, M. Schumacher 50.5% | Pass (screenshot) |
| Trend Win Share | Mercedes 1955 71.4%, then 0 from 1956; M. Schumacher 0 in 2007–2009 (inside his career span) | Pass |
| Race Win Share samples | Red Bull 2023 95.5% (21/22), McLaren 1988 93.8% (15/16), Mercedes 2016 90.5% (19/21), Verstappen 2023 86.4% (19/22), Ascari 1952 75.0% (85.7% Grand Prix only) | Pass |
| Points Share samples | McLaren 1988 49.8%, Ferrari 2002 50.0%, Red Bull 2023 35.2%, Verstappen 2023 23.6% | Pass |
| Head-to-head, drivers (titles / wins / podiums / poles / starts / win rate / span) | Hamilton 7 / 106 / 209 / 105 / 402 / 26.4% / 2007–2026; M. Schumacher 7 / 91 / 155 / 68 / 307 / 29.6% / 1991–2012 | Pass |
| Head-to-head, constructors | Ferrari 16 / 250 / 849 / 255 / 1,145 / 21.8% / 1950–2026; McLaren 10 / 206 / 569 / 181 / 1,015 / 20.3% / 1966–2026 | Pass |
| Seasons 2000–2026 | Wins: Hamilton 106, Verstappen 75, M. Schumacher 56; Mercedes 135, Red Bull 134, Ferrari 125 | Pass |
| Seasons 1950–1979 | Wins: Stewart 27, Clark 25, Fangio 24; Ferrari 79, Team Lotus 71, McLaren 24 | Pass |
| Brand grouping | Team Lotus 79 wins, 7 titles (by recorded name: 45, 4); Brabham 2 titles (by recorded name: 0) | Pass |

### Pages 2–3 (v5): KPIs, podium and filters

Expected values from [`scripts/validate_v5.py`](../scripts/validate_v5.py) (`csv` module only, no Power BI; output in [expected-values.md](expected-values.md)); the 19 values shared with the tables above all matched. The Power BI column was checked with DAX on the refreshed v5 model.

| Check | Expected | Power BI |
| --- | --- | --- |
| KPI row, no filters: GP starts / wins / podiums / poles | 1,171 / 1,171 / 3,512 / 1,171 | Pass |
| KPI row, Constructor = Ferrari | 1,145 / 250 / 849 / 255 | Pass |
| Brands with a start / a win / a title (all seasons) | 165 / 38 / 15 (2000–2026: 40 / 15 / 6) | Pass |
| Drivers with a start / a win / a title | 792 / 116 / 35 (2000–2026: 132 / 31 / 9) | Pass |
| Podium, 2010–2019 (drivers) | Hamilton 73 · Vettel 48 · N. Rosberg 23 | Pass |
| Podium, all seasons | Ferrari 250 · McLaren 206 · Mercedes 144 / Hamilton 106 · M. Schumacher 91 · Verstappen 75 | Pass |
| Podium, 2000–2026 | Mercedes 135 · Red Bull 134 · Ferrari 125 / Hamilton 106 · Verstappen 75 · M. Schumacher 56 | Pass |
| Podium, 1950–1979 | Ferrari 79 · Team Lotus 71 · McLaren 24 / Stewart 27 · Clark 25 · Fangio 24 | Pass |
| Drivers page, Constructor = Ferrari / McLaren | M. Schumacher 72 (then Lauda 15, Vettel 14) / Senna 35 · Prost 30 · Hamilton 21 | Pass |
| Places gained since 2000 | All drivers +1.53 (8,699 eligible starts); Hamilton +0.80, M. Schumacher +1.31, Verstappen +1.32 | Pass |
| Grid 0 share by decade | 1950s–1990s: 3.4%, 9.4%, 9.2%, 12.7%, 8.4%; 2000s–2020s: 0.2%, 0.7%, 1.8% | Basis for the 2000 cut-off |
| 2026 status | 22 races, last R22 Qatar GP, no 2026 champion row → `Data Cutoff` returns "2026 season in progress" (measure kept in the model, not on the pages) | Pass |
| Shared drives | 85 (race, driver) pairs with two rows (1950–1978); 3,534 podium rows = 3,512 podium cars | Pass |

### Published report (Power BI publish to web, checked 2026-12-03)

Opened the public link in a fresh browser profile with no sign-in.

| Check | Result |
| --- | --- |
| Opens without sign-in or download | Pass |
| Page navigator: Grid to Finish → Constructors → Drivers | Pass, 3 of 3 pages |
| Page 1 default (2026 · Ferrari): points / pole-to-win / places gained / positions moved / Grands Prix | 470 / 0.0% (0 of 1 poles) / +0.44 / 1.90 / 22 — matches the model |
| Page 1 season slicer → 2025 | Team tiles switch to the 2025 Top 5 (Williams appears); Ferrari 360 / 0 of 1 / +1.48 / 2.71 / 24; car photo switches to the SF-25 |
| Page 2: KPIs, podium, head-to-head, ranking, trend | 1,171 / 1,171 / 3,512 / 1,171; Ferrari 250 · McLaren 206 · Mercedes 144; Ferrari vs McLaren tiles as above; car photos shown |
| Page 3: podium portraits, head-to-head, ranking | Hamilton 106 · M. Schumacher 91 · Verstappen 75 with portraits; head-to-head and places gained (+0.80 / +1.31) as above |

### Reference files

| Check | Result |
| --- | --- |
| `driver_champions.csv` vs published list of champions, 1950–2025 | 76 of 76 seasons match |
| `constructor_champions.csv` vs published list, 1958–2025 (brand level) | 68 of 68 seasons match |
| `constructor_brands.csv` | 38 rows, unique IDs, every name of the form `<chassis>-<engine>` |

### Published career totals

The model's wins, poles, podiums and starts were compared with published totals for 16 drivers, and wins and titles for 15 constructors, each up to the season shown. **26 of 31 comparisons are identical**, including Hamilton to 2024 (105 / 104 / 202 / 356), Verstappen to 2024 (63 / 40 / 112 / 209), Senna, Prost, Vettel, Clark, Fangio, Stewart, Mansell, N. Rosberg, Ascari and all 15 constructors (for example, Ferrari to 2024: 248 wins, 16 titles).

| Difference | Model | Published | Explanation |
| --- | --- | --- | --- |
| M. Schumacher starts (to 2012) | 307 | 306 | The source records a few non-starts, such as formation-lap failures, as retirements, so they count as starts |
| Lauda starts (to 1985) | 172 | 171 | Same |
| Alonso starts (to 2024) | 402 | 401 | Same |
| Räikkönen starts (to 2021) | 351 | 349 | Same |
| Moss poles (to 1961) | 17 | 16 | Source error: two grid-1 rows at the 1952 Italian GP (Ascari, and Moss in a Connaught) |

### Data observations

- **Shared drives (1950–1978):** 85 (race, driver) pairs have two rows. 70 classified positions are shared by 2–3 drivers of the same team, and 20 of them are podium positions. Hence the podium count of 3,512 cars from 3,534 rows.
- **Shared wins:** 1951 French GP, 1956 Argentine GP and 1957 British GP. There are 1,174 position-1 rows across 1,171 races.
- **Extra grid-1 rows:** 9 races (1951–1964) have more than one. That gives 10 extra driver pole credits and 1 extra constructor credit.
- **Grid 0:** 1,638 rows, meaning a pit-lane start or an unknown grid.
- **Indianapolis 500:** 11 races and 405 results. 103 drivers and 31 constructors raced only there.
- **Source quirks:** the name `Lotus-Pratt &amp; Whitney` contains an HTML entity, and two 2005 Australian GP rows have a numeric position text but no position.
