# Roadmap & portfolio checklist

## Documentation references

The following public project READMEs provide documentation patterns, not code to copy:

| Reference | What to adopt |
|---|---|
| [Skytrax Reviews](https://github.com/MarkPhamm/skytrax_reviews) | Clear one-line outcome, architecture, KPIs with denominator/context, separate data/insight sections, live demo, limitations, next steps. |
| [Skytrax Transformations](https://github.com/MarkPhamm/skytrax_reviews_transformation) | Explicit fact grain, schema diagram, directory map, setup guide and tests. |
| [Local Warehouse Pipeline](https://github.com/MarkPhamm/local_warehouse_pipeline) | Reproducible quick start and screenshots, clear prerequisites, documented outputs. |

Scale these patterns to a solo first analyst project: one repo, two questions, documented SQL, one report initially. Do not include advanced infrastructure just to fill a tech-stack list.

## Milestones (proposed)

| Stage | Tasks | Definition of done |
|---|---|---|
| 0 — Project preparation | Repo narrative, source, metric contract, design concept and roadmap | Prepared here; no analysis claims |
| 1 — Data inspection | Download Kaggle CSVs, record source and license, profile keys/nulls, check a race by hand | Source manifest and validated tidy dataset |
| 2 — Mode MVP | Upload tidy CSV if workspace supports it; build KPI, season trend, circuit ranking and details | Valid figures and working filters, exported screenshot/working link if authorized and shareable |
| 3 — Power BI CSV | Build data model, DAX, Race Garage page and filters | PBIX, screenshot, verified metrics, car image in layout |
| 4 — SQL Server practice | Load CSV to staging, SQL reporting views and QC scripts; connect Power BI | SQL source reproducible; results reconcile across engines |
| 5 — Publish portfolio | Short case study, 3 evidenced findings, limitations, screenshots, setup steps, demo link or local run instructions | Recruiter can understand and reproduce the first release |
| 6 — Extensions | Optional drillthrough, constructor-specific car art, additional seasons | Keep scope manageable |

## Target repository structure

```text
f1-grid-to-finish/
├── README.md                 # Project narrative, links, progress
├── assets/
│   ├── dashboard-concept.svg # Visual study (available)
│   ├── credits.md            # Attribution for future assets
│   └── screenshots/         # Verified final dashboard screenshots (planned)
├── docs/
│   ├── data-model-and-metrics.md
│   ├── dashboard-design.md
│   ├── roadmap.md
│   └── validation.md         # Evidence and exceptions (planned)
├── data/
│   ├── README.md             # Download/source steps (planned)
│   ├── raw/                  # Local only; not committed
│   └── processed/            # Generated, local until redistribution verified
├── sql/
│   ├── 01_profile.sql        # SQL Server profiling checks
│   ├── 02_staging.sql        # Staging tables
│   ├── 03_reporting.sql      # Reusable reporting queries/views
│   └── 04_validate.sql       # Assertions and reconciliation
├── notebooks/                # Optional EDA, if useful
├── dashboards/
│   ├── power-bi/             # PBIX and measure notes after implementation
│   └── mode/                 # Query notes and report link after implementation
└── .gitignore
```

Only the documentation/design files and ignore rules are present today; other paths are the intended structure and should be created with meaningful content as work progresses.

## First study session (~90 minutes)

- 0–15 min: download dataset and inspect CSV files/headers; log source and license.
- 15–35 min: inspect results, races, circuits and constructor IDs; identify correct join keys.
- 35–60 min: select one Grand Prix, calculate signed change for eligible drivers and verify the pole-to-win numerator/denominator by hand.
- 60–90 min: build a tidy extract, check counts and attempt Mode upload if enabled. Save notes and next question.

## Interview narrative

1. Goal: evaluate how starting position relates to classified finish.
2. Data: historical race results, explicit grain and join keys.
3. Approach: validate, aggregate using SQL, visualize using Mode and Power BI.
4. Evidence: three verified findings with period, denominator, and caveat.
5. Learning: what changed between CSV and SQL Server and how parity was checked.
