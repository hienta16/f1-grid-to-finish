# F1 | From Grid to Finish

<p>
  <a href="https://app.powerbi.com/view?r=eyJrIjoiMmZmNzk1NGYtMDNlMS00MjI1LTk0Y2YtOTUxNGZhMDdlNTYwIiwidCI6ImFmMWYzNzUzLTM5MjUtNGU2Zi05NDliLTk3YzAwNzMyMDgwMyIsImMiOjEwfQ%3D%3D&pageName=1b7ec2d2977c7b0c0fc2"><img alt="View Interactive Dashboard" src="https://img.shields.io/badge/View%20Interactive%20Dashboard-Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black"></a>
  
  <a href="https://github.com/hienta16/f1-grid-to-finish/raw/main/dashboards/power-bi/f1-grid-to-finish.pbix"><img alt="Download PBIX" src="https://img.shields.io/badge/Download-PBIX-16191D?style=for-the-badge&logo=powerbi&logoColor=white"></a>
</p>

A three-page Power BI report on Formula 1 race results from 1950 to 2026. Page 1 measures how often pole turns into a win in 2025–2026 and which races change the order most. Pages 2 and 3 compare constructors and drivers by titles, wins, podiums, poles and starts. Points are not compared across eras because the scoring rules changed many times.

Data runs to the 2026 Qatar Grand Prix (round 22, 29 November 2026), so 2026 figures are season-to-date and championship metrics cover completed seasons through 2025.

## Report pages

| Page | Contents |
| --- | --- |
| **1. Grid to Finish** (2025–2026) | Season and team selectors drive five KPIs and five charts on pole conversion, points and position changes between grid and finish. |
| **2. Constructors** (1950–2026) | Filterable KPIs, a top 3 with car photos, a head-to-head, a switchable top 10 ranking and each team's share of races won by season. |
| **3. Drivers** (1950–2026) | The same layout by driver, with portraits and places gained since 2000 in the head-to-head. |

## Screenshots

![Page 1 — Grid to Finish, 2025–2026](assets/screenshots/page-1-grid-to-finish.png)

![Page 2 — Constructors, 1950–2026](assets/screenshots/page-2-constructors.png)

![Page 3 — Drivers, 1950–2026](assets/screenshots/page-3-drivers.png)

## Key findings

1. **Pole won about two races in three in 2025–2026.** The pole sitter won 16 of 24 races in 2025 (67%) and 15 of 22 in 2026 so far (68%). 40 of the 46 winners started from the front row.
2. **Las Vegas and Silverstone mixed up the order in both seasons.** Las Vegas averaged 4.8 positions moved per driver in 2025 and 4.3 in 2026, and Silverstone 4.7 and 4.1. The 2025 Japanese GP changed least (0.9).
3. **Ferrari leads on volume, not on rate.** Ferrari has the most titles (16), wins (250), podiums (849) and starts (1,145). Among teams with at least 100 starts, Mercedes (39.7%) and Red Bull (30.5%) win more often per start than Ferrari (21.8%).
4. **Hamilton has the most wins, Fangio the best win rate.** Lewis Hamilton leads in wins (106), poles (105) and podiums (209) and shares the title record (7) with Michael Schumacher. Per start, Juan Manuel Fangio is ahead: 24 wins from 51 starts (47.1%) against Hamilton's 26.4%, among drivers with at least 50 starts.

## Data sources

| Source | Used for | Licence |
| --- | --- | --- |
| [Formula 1 World Championship (1950–2026)](https://www.kaggle.com/datasets/atharvranjan/formula-1-world-championship-1950-present), Atharv Ranjan, Kaggle v9 | All races to 2026 round 15; official final standings for titles | CC0 1.0 |
| [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1), Jolpica-F1 contributors | 2026 rounds 16–22; cross-check of 2025 and 2026 rounds 1–15 | CC BY-NC-SA 4.0 |
| Wikimedia Commons | Car photos (Pages 1–2) and driver portraits (Page 3) | Per image, see [image credits](assets/credits.md) |
| [Montserrat](https://github.com/JulietaUla/Montserrat) | Report font (Segoe UI where it is not installed) | SIL Open Font License 1.1 |

The model holds 1,171 races (1,160 Grand Prix and 11 Indianapolis 500), 27,722 driver results and 867 drivers. Sprint races are excluded. Raw files are not committed. Sources, the cutoff and how to refresh the data are described in [data/README.md](data/README.md).

## Approach

1. **Combine sources.** Appended 2026 rounds 16–22 from Jolpica-F1 to the latest Kaggle snapshot without changing any original row.
2. **Profile.** Checked keys, missing values, duplicates, shared drives, grid 0 and non-starters.
3. **Prepare.** Cleaned the data in Power Query and added Places Gained, Started, Race Type and Constructor Brand.
4. **Model.** One star schema for all pages. DAX measures count distinct races or cars, not rows; titles come from official final standings.
5. **Validate.** Compared the model with values computed independently from the CSV files and with published career totals.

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

Results has one row per driver entry in a race. All relationships are many-to-one and single-direction; helper tables for photos and the podium have none.

## Documentation

- [Data model and KPI definitions](docs/data-model-and-metrics.md): tables, KPI definitions, DAX and limitations
- [Validation](docs/validation.md): source checks, expected values and the published-report check
- [Dashboard design](docs/dashboard-design.md): layout, colours, typography and interactions
- [Data](data/README.md): sources, cutoff, reference files and refresh steps

## Licence and attribution

- Report and documentation: © 2026 Hien Minh Ta, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), non-commercial because the report embeds Jolpica-F1 data. [LICENSE.md](LICENSE.md) gives the data, report and image licences separately.
- Car photos and driver portraits are from Wikimedia Commons under their own licences (CC0, CC BY or CC BY-SA). The dashboard does not show photo credits; each image's author, licence, source and changes (backgrounds removed, cropped, resized) are in [assets/credits.md](assets/credits.md).
- If you share the PBIX, include [`dashboards/power-bi/ATTRIBUTION.md`](dashboards/power-bi/ATTRIBUTION.md) and LICENSE.md with it.

---
*Independent, non-commercial project. Not affiliated with Formula 1, the FIA or any team.*
