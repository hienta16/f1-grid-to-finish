# Data model & metric contract

## Source and scope

- Dataset: [Formula 1 World Championship (1950–2024), Kaggle / rohanrao](https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020). The current listing title indicates 2024; actual downloaded archive/version and contents remain unverified.
- Start with complete Grand Prix seasons **2014–2023**, subject to coverage checks. Use `results.csv`; no sprint results. Expand scope only after MVP.
- Record source URL, license/redistribution conditions, download date, archive version or checksum, file counts, min/max season and missing-data profile. Keep raw data untouched and local; do not commit raw CSV until redistribution rights are verified.
- No claim of official affiliation or real-time telemetry.

## Proposed schema

| CSV / table | Grain / key | Purpose |
|---|---|---|
| results.csv | one driver result per Grand Prix; check resultId and (raceId, driverId) uniqueness | fact: grid, position (classified numeric), positionOrder, points, statusId, constructors |
| races.csv | raceId | season, round, date, circuitId, race name |
| drivers.csv | driverId | driver reference and display name |
| constructors.csv | constructorId | team reference and display name |
| circuits.csv | circuitId | circuit and location |
| status.csv | statusId | raw result-status label |

```mermaid
erDiagram
    RACE ||--o{ FACT_RESULT : raceId
    DRIVER ||--o{ FACT_RESULT : driverId
    CONSTRUCTOR ||--o{ FACT_RESULT : constructorId
    STATUS ||--o{ FACT_RESULT : statusId
    CIRCUIT ||--o{ RACE : circuitId
    RACE {
        int raceId PK
        int year
        int circuitId FK
    }
    FACT_RESULT {
        int raceId FK
        int driverId FK
        int constructorId FK
        int statusId FK
        int grid
        int classified_finish
    }
```

For the beginner version, denormalize this to a tidy driver-race fact (one row per raceId + driverId) for CSV/Mode. For Power BI, use dimensions with one-to-many, single-direction relationships. Circuit may be denormalized into the race dimension. A constructor is the constructor at the time of each race, not a driver's current team.

## KPI contract

| Metric | Numerator / definition | Denominator / eligibility |
|---|---|---|
| Pole-to-win rate | Count eligible Grand Prix where the grid=1 starter also has classified finish=1 | GP with exactly one grid=1 starter and exactly one recorded classified winner, validated across the **full** field; count only poles belonging to selected constructor/driver if those filters apply. Retired polesitters still count. |
| Grand Prix count | Distinct raceId in selected fact rows | Display selected result scope (not pole denominator) |
| Places gained | grid − numeric classified finish position | Driver-race with grid > 0 and valid numeric position, excluding missing classification, pit-lane grid 0, disqualified rows without classification. Do not substitute positionOrder for classified finish. |
| Average net gain | Sum signed places gained | Number of eligible driver-race results |
| Circuit movement | Sum of ABS(places gained) | Number of eligible driver-race results; compare circuits using average absolute movement, never raw sums |
| Eligible sample | Count eligible driver-race records and distinct races | Display alongside circuit and driver comparisons |

Important: the pole conversion KPI must not be calculated by first filtering away another team's winner. Determine race validity and the pole/winner match using the full field, then apply season/circuit/polesitter attribution. Never aggregate per-race rates with an unweighted mean when denominators differ. Label missing/zero denominator as undefined. These are planned definitions; inspect actual fields and status labels before implementing.

## Data quality gate (before plotting)

- Verify row count, unique keys, CSV headers/types, missing-value sentinel (often `\\N`) and empty dates in each source.
- Normalize null markers before numeric casting; distinguish `position` from `positionOrder`.
- Check referential integrity and that joins do not multiply or silently remove fact rows. Report orphan keys and investigate.
- Check year scope and that `raceId` joins are correct; do not use race name alone.
- Confirm all eligible races have at most one polesitter and one winner; quarantine exceptions rather than quietly using arbitrary rows.
- Check grid=0, missing classified positions, status distributions and impossible negative positions. Reconcile eligible/ineligible counts.
- Hand-check one race and two contrasting examples (pole win, pole loss). Include a polesitter retirement edge case and a grid=0 row where available. Save expected vs observed calculations.
- Baseline full dataset, single season and constructor slice; compare CSV calculations, Mode, DAX and SQL Server outputs using identical filters.
- Log all checks, row counts, unmatched keys and exceptions in a dated validation report.

## Interpretation limits

Starting grid changes are descriptive. Penalties, dropouts, safety cars, weather, driver skill, and regulations can affect results; this project alone will not establish causal relationships. Net change from grid to classified finish is not count of overtaking maneuvers. Excluding unclassified finishes may bias movement comparisons; report the excluded share. Tiny circuit or driver samples can distort rankings.
