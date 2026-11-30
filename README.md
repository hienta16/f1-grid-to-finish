# F1 | From Grid to Finish

**Does pole position tell the whole story?** A data analytics portfolio project exploring the relationship between starting grid and classified finishing position in Formula 1 Grand Prix races.

**Status:** Project preparation — design and metric plan complete; data, SQL, and live dashboard are not yet implemented.

![Race Garage dashboard concept — original generic car illustration, no real data yet](assets/dashboard-concept.svg)

*Proposed Power BI layout: a constructor selector, central car, four KPIs, and race-performance visuals. All values in the concept are intentionally blank.*

## Questions

1. How often did the polesitter win, overall and by season or constructor?
2. At which circuits does classified finishing position tend to differ most from starting grid?

Proposed scope: 2014–2023 Grand Prix results, subject to data coverage validation; exclude sprint races.

## Data source

[Kaggle — Formula 1 World Championship](https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020) (Rohan Rao). The source archive has not yet been downloaded or validated. The intended fact grain is **one driver result per Grand Prix** (`raceId`, `driverId`).

[Data model, KPI definitions and quality gates →](docs/data-model-and-metrics.md)

## Architecture & stack (planned)

```mermaid
flowchart LR
    A[Kaggle CSVs] --> B[Profile and validate]
    B --> C[Tidy driver-race dataset]
    C --> D[Mode report]
    C --> E[Power BI CSV]
    B --> F[SQL Server staging]
    F --> G[SQL reporting views]
    G --> H[Power BI SQL Server]
```

| Layer | Tool | Purpose |
|---|---|---|
| Source | Kaggle CSVs | Historical race data |
| Analysis | SQL, optional Python/pandas | Inspect, clean, join, and validate |
| BI MVP | Mode | Explore a tidy CSV and validate report logic, if local file upload is enabled |
| Visual portfolio | Power BI Desktop, Power Query, DAX | Model data and build the car-centered report |
| SQL practice | SQL Server | Repeat the import through staging and reporting views, compare results |
| Documentation | GitHub | Metric contract, architecture, screenshots, reproducible steps |

## KPI overview

| KPI | Meaning |
|---|---|
| Pole-to-win rate | Eligible races won by their grid=P1 starter divided by eligible pole starts in scope; count retired polesitters. |
| Grand Prix count | Distinct races in the selected results. |
| Average net gain | Mean of grid minus numeric classified finish for eligible starts. |
| Average absolute movement | Mean of the absolute value of net position change for eligible starts. |

Grid=0 and missing classified positions are excluded from movement metrics. Net change is not the same as on-track overtakes. See the [metric contract](docs/data-model-and-metrics.md) for exact eligibility and filter behavior.

## Project deliverables

- [x] Project questions and scope
- [x] Dashboard design concept with original race-car illustration
- [x] Planned data model, metric definitions and validation approach
- [ ] Download and inspect data; verify source license and document archive version
- [ ] Implement analysis, hand-check results and record QA
- [ ] Mode MVP and Power BI PBIX
- [ ] SQL Server reporting views and reconciliation
- [ ] Final screenshots, setup instructions and three verified findings

## Explore the repository

- [Dashboard design & interactions](docs/dashboard-design.md)
- [Data model & metric contract](docs/data-model-and-metrics.md)
- [Roadmap, benchmark references, and target folder structure](docs/roadmap.md)
- [Art credits](assets/credits.md)

## Findings

Pending — no figures or insights will be included until the source data and metrics have been validated.

## Next step

Import the initial CSVs and manually verify one race before creating charts. See the [first study session](docs/roadmap.md#first-study-session-90-minutes) for a practical sequence.

---
*Independent learning project. Not affiliated with Formula One or any team.*
