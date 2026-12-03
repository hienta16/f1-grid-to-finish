# F1 | From Grid to Finish

**Does pole position tell the whole story, and who has dominated Formula 1 since 1950?** This is a beginner data analyst portfolio project: a three-page Power BI report built on Formula 1 race results from 1950 to the 2026 Qatar GP. It covers how often pole converts into a win in the current era, which Grand Prix reshuffled the order most, and how constructors and drivers compare across 76 years of changing rules, without comparing points across eras.

<p>
  <a href="https://app.powerbi.com/view?r=eyJrIjoiMmZmNzk1NGYtMDNlMS00MjI1LTk0Y2YtOTUxNGZhMDdlNTYwIiwidCI6ImFmMWYzNzUzLTM5MjUtNGU2Zi05NDliLTk3YzAwNzMyMDgwMyIsImMiOjEwfQ%3D%3D&pageName=1b7ec2d2977c7b0c0fc2"><img alt="View Interactive Dashboard" src="https://img.shields.io/badge/View%20Interactive%20Dashboard-Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black"></a>
  <a href="https://github.com/hienta16/f1-grid-to-finish/raw/main/dashboards/power-bi/f1-grid-to-finish.pbix"><img alt="Download PBIX" src="https://img.shields.io/badge/Download-PBIX-16191D?style=for-the-badge&logo=powerbi&logoColor=white"></a>
</p>

**Status:** three-page report, published to the web with Power BI ([open the interactive dashboard](https://app.powerbi.com/view?r=eyJrIjoiMmZmNzk1NGYtMDNlMS00MjI1LTk0Y2YtOTUxNGZhMDdlNTYwIiwidCI6ImFmMWYzNzUzLTM5MjUtNGU2Zi05NDliLTk3YzAwNzMyMDgwMyIsImMiOjEwfQ%3D%3D&pageName=1b7ec2d2977c7b0c0fc2) — no sign-in or download needed). Report file: [`dashboards/power-bi/f1-grid-to-finish.pbix`](dashboards/power-bi/f1-grid-to-finish.pbix).

> **Data cutoff: 2026 round 22, Qatar Grand Prix (29 Nov 2026).** The 2026 season is **incomplete**: round 23 (Abu Dhabi, 6 Dec 2026) had not taken place. 2026 races count in wins, podiums, poles, starts and points, but 2026 has no champion yet, so titles cover 1950–2025 only. The dashboard itself does not show this label; it is documented here and in [data/README.md](data/README.md#cutoff).

## Report pages

| Page | What it shows | Key question |
| --- | --- | --- |
| 1. **Grid to Finish — 2025–2026** | Season and team selectors, car photo with KPI callouts in the team's colour, and five charts: cumulative points, pole-to-win rate, wins & podiums, positions gained by driver, most unpredictable races | How often does pole become a win, and where does the finishing order differ most from the grid? |
| 2. **Constructors — 1950–2026** | Season, race-type and constructor filters; KPIs (starts, wins, podiums, poles); top-3 podium with car photos; head-to-head; ranking; share of races won by season | Which teams have won the most, and when were they dominant? |
| 3. **Drivers — 1950–2026** | Same layout by driver, plus a driver filter, portraits on the podium and places gained since 2000 in the head-to-head | Who are the most successful drivers on titles, wins, podiums, poles and starts? |

## Screenshots

Static views of the three pages. For the live version use **View Interactive Dashboard** above.


![Page 1 — Grid to Finish, 2025–2026](assets/screenshots/page-1-grid-to-finish.png)

![Page 2 — Constructors, 1950–2026](assets/screenshots/page-2-constructors.png)

![Page 3 — Drivers, 1950–2026](assets/screenshots/page-3-drivers.png)

Design and interactions: [docs/dashboard-design.md](docs/dashboard-design.md).

## Data sources and licences

| Source | Used for | Licence |
| --- | --- | --- |
| [Formula 1 World Championship (1950–2026)](https://www.kaggle.com/datasets/atharvranjan/formula-1-world-championship-1950-present), Atharv Ranjan, Kaggle v9 | All races to 2026 round 15; official final standings for titles | CC0 |
| [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1) | 2026 rounds 16–22; cross-check of 2025 and 2026 rounds 1–15 | CC BY-NC-SA 4.0 |
| Wikimedia Commons | Car photos (Pages 1–2, backgrounds removed) and driver portraits (Page 3) | Per image, see [image credits](assets/credits.md) |
| [Montserrat](https://github.com/JulietaUla/Montserrat) | Report font (falls back to Segoe UI where it is not installed) | SIL Open Font License 1.1 |

- **Coverage:** 1,171 races (1,160 Grand Prix and 11 Indianapolis 500), 27,722 driver results, 867 drivers, 213 constructor names. Page 1 uses 2025 and 2026 only: 46 Grand Prix and 963 results.
- Sprint races are excluded. Because part of the data comes from Jolpica-F1, the project is **non-commercial**.
- Raw files are not committed. [Sources, cutoff, reference files and update method →](data/README.md)

## Methodology

1. **Source check.** Used the newest Kaggle snapshot, then appended the missing 2026 rounds from Jolpica-F1 without changing any original row.
2. **Profile.** Checked keys, missing values, duplicates and orphan records, and looked for history quirks: shared drives, grid 0 and non-starters.
3. **Prepare (Power Query).** Replaced `\N` with blanks, removed unused columns, and added Places Gained, Started, Race Type and Constructor Brand.
4. **Reference data.** Built champion lists from the official final standings and a 38-row brand lookup ([details](data/README.md#reference-files)).
5. **Model.** One star schema for the whole history. Page 1 is limited to 2025 onwards by a locked page filter, so all pages share one set of measures.
6. **Measure (DAX).** Used short measures. History metrics count distinct races or cars rather than rows.
7. **Validate.** Computed expected values independently from the CSV files, compared them with the model and with published career totals ([validation](docs/validation.md)).

## Data model

```mermaid
erDiagram
    SEASONS ||--o{ RACES : "Season"
    SEASONS ||--o{ DRIVER_CHAMPIONS : "Season"
    SEASONS ||--o{ CONSTRUCTOR_CHAMPIONS : "Season"
    RACES ||--o{ RESULTS : "Race ID"
    DRIVERS ||--o{ RESULTS : "Driver ID"
    CONSTRUCTORS ||--o{ RESULTS : "Constructor ID"
    FINISH_STATUS ||--o{ RESULTS : "Status ID"
    DRIVERS ||--o{ DRIVER_CHAMPIONS : "Driver ID"
    CONSTRUCTORS ||--o{ CONSTRUCTOR_CHAMPIONS : "Constructor ID"
```

| Table | Type | One row per | Rows |
| --- | --- | --- | --- |
| Results | Fact | driver entry in a race | 27,722 |
| Driver Champions / Constructor Champions | Fact | completed season | 76 / 68 |
| Races | Dimension | race (with Race Type) | 1,171 |
| Seasons | Dimension | season, 1950–2026 | 77 |
| Drivers | Dimension | driver | 867 |
| Constructors | Dimension | constructor as recorded (with Constructor Brand) | 213 |
| Finish Status | Dimension | finishing status | 139 |

All relationships are many-to-one, single direction and active. Small helper tables without relationships hold the car photos, driver portraits and their credits, plus a three-row Podium table (places 1–3) used by the podium cards. Full details: [docs/data-model-and-metrics.md](docs/data-model-and-metrics.md).

## KPI definitions

| KPI | Page | Definition |
| --- | --- | --- |
| Grand Prix Points | 1 | Points scored in Grand Prix races (sprints excluded) |
| Pole-to-Win Rate | 1 | Wins from pole ÷ starts from pole, shown with "x of y poles" |
| Grand Prix Count | 1 | Distinct races in the selection |
| Average Places Gained | 1 | Mean of grid minus classified finish (positive = places gained) |
| Average Positions Moved | 1 | Mean absolute change between grid and finish |
| Titles | 2–3 | Championships from the official final standings, completed seasons only |
| Wins | 2–3 | Distinct races with classified position 1 |
| Podiums | 2–3 | Distinct cars classified 1st–3rd |
| Pole Positions | 2–3 | Distinct races started from grid 1 |
| Race Starts | 2–3 | Distinct races actually started (excludes non-qualifiers, withdrawals and pre-race exclusions) |
| Race Win Share | 2–3 | Wins ÷ races in the season. This is the trend line. |
| Win Rate | 2–3 | Wins ÷ starts; only meaningful with a minimum number of starts |
| Places Gained Since 2000 | 3 | Average Places Gained using seasons from 2000 on, where grid data is complete |

Position change is measured only for classified finishers who did not start from the pit lane. DAX for every measure: [docs/data-model-and-metrics.md](docs/data-model-and-metrics.md#measures).

## Findings

Page 1 covers 2025 and 2026 to round 22. Pages 2–3 cover 1950 to 2026 round 22, with all race types included.

1. **Pole wins about two races in three, in both seasons.** The pole sitter won 16 of 24 races in 2025 (67%) and 15 of 22 in 2026 (68%). 40 of the 46 winners started from the front row. The biggest exception was Andrea Kimi Antonelli, who won the 2026 Italian GP from 19th on the grid.
2. **Pole conversion is similar across the top teams.** McLaren converted 12 of 17 poles, Mercedes 11 of 15 and Red Bull 8 of 11. The pole advantage moved from McLaren in 2025 (13 poles) to Mercedes in 2026 (13 poles).
3. **Some venues reshuffle the order every year.** Las Vegas (4.8 places moved on average in 2025, 4.3 in 2026) and Silverstone (4.7, 4.1) were among the most mixed races in both seasons. The single most mixed race was the 2026 Brazilian GP (5.5), and the least mixed was the 2025 Japanese GP (0.9).
4. **Hamilton leads the driver records; Schumacher matches his titles.** Lewis Hamilton has 106 wins, 105 poles and 209 podiums, and shares the title record (7) with Michael Schumacher. Fernando Alonso has the most starts (448). Per start, Fangio is ahead: 24 wins from 51 starts (47.1%; minimum 50 starts).
5. **Ferrari leads every constructor count, but not the win rate.** Ferrari has 16 titles, 250 wins, 849 podiums, 255 poles and 1,145 starts, ahead of McLaren (10 titles, 206 wins). With at least 100 starts, Mercedes (39.7%) and Red Bull (30.5%) win more often per start than Ferrari (21.8%). Constructors are grouped by chassis brand: without that grouping, Team Lotus would show 45 wins and 4 titles instead of 79 and 7.
6. **Win share puts seasons of different lengths on one scale.** Red Bull won 21 of 22 races in 2023 (95.5%), McLaren 15 of 16 in 1988 (93.8%) and Mercedes 19 of 21 in 2016 (90.5%). Points would mislead here: McLaren took 49.8% of all points in 1988 but Red Bull only 35.2% in 2023, because points now go to ten finishers instead of six.

## Limitations

- **Small sample on Page 1.** Two seasons is a small sample: a few races can change a team's rate noticeably.
- **Net change, not overtakes.** Position change compares grid with finish. Penalties, strategy, safety cars and retirements all play a part.
- **Unclassified results.** 142 of 963 Page 1 results (15%) are unclassified and excluded from the position-change averages.
- **Position change stays on Page 1.** Older data uses grid 0 for unknown grids, and fields were up to 33 cars, so these metrics are not compared across eras.
- **Points are Grand Prix only.** Sprint points are excluded, so totals differ from the official standings.
- **Points are never compared across eras.** Scoring rules changed many times (dropped scores until 1990, shared-car splits, fastest-lap points, half and double points). History pages rank by titles, wins, podiums, poles and starts instead.
- **Titles count completed seasons only.** Drivers 1950–2025 and constructors 1958–2025; there was no constructors' championship before 1958. 2026 counts in wins, podiums, poles and starts, but not in titles.
- **Indianapolis 500 (1950–1960) is included** because it counted for the drivers' championship. A Race Type selector can exclude it. It never counted for constructors.
- **Shared drives (1950–1978).** Wins, poles and starts count races, and podiums count cars. The three shared wins are credited to each co-driver.
- **Poles use grid 1 from the source.** This gives 10 extra driver pole credits in 1951–1964 (co-drivers and one source error); Moss shows 17 poles instead of the published 16.
- **Starts can differ by 1–2 from published totals.** Formation-lap failures are recorded as retirements, so they count as starts.
- **Constructors appear as recorded.** Engine-suffix names are merged into their brand (Lotus-Climax → Team Lotus). Renamed teams stay separate, as in official records (Stewart → Jaguar → Red Bull). Some names cover unrelated eras, such as Mercedes in 1954–55 and from 2010.
- **Rates need context.** Win Rate needs a minimum number of starts. Podium Rate is shown for drivers only, because a team can fill the podium with several cars.
- **Two sources.** 2026 rounds 16–22 come from Jolpica-F1. The overlapping races matched exactly.
- **2026 is incomplete.** Data ends at round 22 (Qatar GP). Page 1's 2026 figures and the 2026 column of the history trends are season-to-date, and 2026 counts in wins, podiums, poles and starts but not in titles. The model keeps a `Data Cutoff` measure ("… · 2026 season in progress") for anyone who wants to show it on a page.
- **Places gained since 2000 only on Page 3.** Before 2000 between 3% and 13% of results per decade have grid 0 (unknown grid or pit-lane start), against 0.2–1.8% since, so the head-to-head shows grid-to-finish change for 2000 onwards only.
- **Photos are representative.** The podium shows the team's 2026 (or 2025) car, not the car that won the historical races, and portraits exist only for leading drivers; other podium places show no photo.
- **Photo credits are not on the dashboard.** Car photo and portrait credits are kept in [assets/credits.md](assets/credits.md) and in the attribution file next to the PBIX; this README, which links the online dashboard, points to them.
- **Font.** Montserrat renders only where it is installed; elsewhere Power BI falls back to Segoe UI.

## Repository structure

```text
f1-grid-to-finish/
├── README.md
├── LICENSE.md                       # licences: data, report, third-party images
├── dashboards/
│   └── power-bi/
│       ├── f1-grid-to-finish.pbix   # final 3-page report
│       └── ATTRIBUTION.md           # data and image credits that travel with the PBIX
├── data/
│   ├── README.md                    # sources, cutoff, update method
│   ├── reference/                   # champions and brand lookups (committed)
│   │   ├── driver_champions.csv
│   │   ├── constructor_champions.csv
│   │   └── constructor_brands.csv
│   ├── raw/                         # Kaggle v9 original (not committed)
│   ├── jolpica/                     # Jolpica-F1 API cache (not committed)
│   └── current/                     # Kaggle + 2026 R16–R22, read by Power BI (not committed)
├── assets/
│   ├── cars/                        # car photos (PNG masters) and credits.csv
│   │   └── powerbi/                 # compressed WebP versions embedded in the model
│   ├── drivers/                     # driver portraits (PNG masters) and credits.csv
│   │   └── powerbi/                 # 240 px WebP portraits embedded in the model
│   ├── screenshots/                 # report screenshots
│   ├── credits.md                   # image credits
│   └── dashboard-concept.svg        # early layout concept
└── docs/
    ├── data-model-and-metrics.md
    ├── validation.md
    └── dashboard-design.md
```

The PBIX already contains the loaded data. To refresh it, rebuild `data/current/` locally as described in [data/README.md](data/README.md).

## Licence and attribution

- [LICENSE.md](LICENSE.md) separates the licences of the data, the report and documentation, and the third-party images.
- Car photos and driver portraits: full author, licence, source and changes in [assets/credits.md](assets/credits.md) (also `assets/cars/credits.csv` and `assets/drivers/credits.csv`). Car backgrounds were removed; portraits were cropped and resized.
- Anyone sharing the PBIX must keep [`dashboards/power-bi/ATTRIBUTION.md`](dashboards/power-bi/ATTRIBUTION.md) with it, because the file embeds third-party photos and Jolpica-F1 data.

---
*Independent, non-commercial learning project. Not affiliated with Formula 1, the FIA or any team.*
