# Data

| Folder | What it holds | Changed by the pipeline? |
| --- | --- | --- |
| `raw/` | The Kaggle v9 tables the pipeline uses (races, results, drivers, constructors, circuits, status, driver and constructor standings) plus the publisher's README, SCHEMA and CHANGELOG | Never |
| `jolpica/` | Raw JSON responses from the Jolpica-F1 API: 2025 and 2026 schedules and results, 12 requests | Never (cache) |
| `current/` | Kaggle tables with the missing 2026 races appended in the same format, plus a copy of `reference/`. Power BI reads only this folder. `manifest.json` records the run, the checks and output hashes. | Rebuilt |
| `reference/` | Champion lists and the constructor brand lookup | Rebuilt once per season |

Unused Kaggle tables (lap times, pit stops, qualifying, sprint results, practice, tyre stints, weather, seasons, constructor results) are left out.

| Source | Provides | Licence |
| --- | --- | --- |
| [Formula 1 World Championship (1950–2026)](https://www.kaggle.com/datasets/atharvranjan/formula-1-world-championship-1950-present), Atharv Ranjan, Kaggle v9 (2026-10-04) | All races up to 2026 round 15; official final standings used for titles | CC0 as published; redistributed here under CC BY-NC-SA 4.0 because its newest rows come from Jolpica-F1 ([details](../LICENSE.md#1-data)) |
| [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1) (successor of the Ergast API) | 2026 rounds 16–22; cross-check of 2025 and 2026 rounds 1–15 | CC BY-NC-SA 4.0 |

Everything in this folder is shared for non-commercial use only. Jolpica-F1 is volunteer-run, so the update script waits 1.5 s between requests and reuses cached responses.

## Cutoff

- **Data cutoff:** 2026 round 22, Qatar Grand Prix (29 Nov 2026). Jolpica API data retrieved 2026-12-01 22:07 UTC.
- **History pages (Constructors, Drivers):** 1950 to 2026 round 22. That is 1,171 races (1,160 Grand Prix and 11 Indianapolis 500), 27,722 driver results, 867 drivers and 213 constructor names.
- **Page 1 (Grid to Finish):** the complete 2025 season (24 races) and 2026 rounds 1–22. That is 46 races, 963 driver results, 26 drivers and 12 teams.
- **Titles:** completed seasons only, drivers 1950–2025 and constructors 1958–2025. 2026 counts in wins, podiums, poles and starts, but not in titles.

## Reference files

`data/reference/` holds three small UTF-8 CSV files with a header row. They are derived from the CC0 Kaggle snapshot and checked season by season against the published lists of champions ([validation](../docs/validation.md#reference-files)).

| File | Rows | Columns | How it was built |
| --- | --- | --- | --- |
| `driver_champions.csv` | 76 | Season, Driver ID, Driver Name | Position 1 in `driver_standings.csv` after the last round of each season, 1950–2025 |
| `constructor_champions.csv` | 68 | Season, Constructor ID, Constructor Name, Constructor Brand | Position 1 in `constructor_standings.csv` after the last round, 1958–2025 |
| `constructor_brands.csv` | 38 | Constructor ID, Constructor Name, Constructor Brand | Explicit list of `<chassis>-<engine>` names |

Why the official standings are used: summing race points would pick the wrong champion in 1964 and 1988, when only each driver's best results counted.

**Brand rule.** A name is mapped only when it has the form `<chassis>-<engine>`. The engine suffix is dropped, so `Lotus-Climax` becomes Team Lotus and `Brabham-Repco` becomes Brabham.

| Brand | IDs mapped |
| --- | --- |
| Cooper | 10 |
| Team Lotus | 6 |
| Brabham | 5 |
| McLaren | 4 |
| De Tomaso | 3 |
| LDS, Eagle, March, Shadow | 2 each |
| Matra, BRM | 1 each |

Not mapped:

- Talbot-Lago, Tec-Mec, Arzani-Volpini and Behra-Porsche: the hyphen is part of the name.
- `Lotus` (2010–11) and `Lotus F1` (2012–15): different teams from Team Lotus.
- Renamed teams (for example Stewart → Jaguar → Red Bull): kept separate, as in official records.

Any constructor that is not in the file keeps its recorded name as its brand.

## How the update was built

[`scripts/update_from_jolpica.py`](../scripts/update_from_jolpica.py) does the following:

1. Reads the Kaggle tables and the Jolpica responses (downloading them only if they are not cached).
2. Keeps every Kaggle row unchanged and appends only the races Kaggle does not have: 2026 rounds 16–22, 154 results and 1 new driver.
3. Maps IDs the way the Kaggle publisher does: drivers, teams and circuits by their reference name (Jolpica `driverId` = Kaggle `driverRef`), statuses by text. New entities get the next free number.
4. Cross-checks the 39 races present in both sources. Grid, finishing order, laps and points matched in all of them.
5. Checks keys and race-level rules (one pole, one winner, finishing order 1..n) and writes `manifest.json`.

Before this, I checked for a newer snapshot: Kaggle v9 and the publisher's GitHub mirror both stop at round 15–16, and the mirror's round 16 was marked provisional.

[`scripts/build_reference.py`](../scripts/build_reference.py) builds the three reference files from the final standings.

## Updating after a new race

Run the update with `--refresh`, then click **Refresh** in Power BI. New rounds appear on every page; the model has no fixed race count.

| When | Action |
| --- | --- |
| After the final round of a season | Add that season's champions to `driver_champions.csv` and `constructor_champions.csv` by hand. The Kaggle standings stop at 2026 round 15, so `build_reference.py` cannot produce 2026. |
| A new `<chassis>-<engine>` name appears | Add one row to `constructor_brands.csv`. |

## Known source issues

- The publisher's bundled README/CHANGELOG say the data ends at round 11. The files actually contain rounds 12–15.
- 2025 round 9 (Spanish GP) has 19 results instead of 20 in both Kaggle and Jolpica.
- 2026 round 16 is named "Bahrain Grand Prix in Malaysia" and held at Sepang (4 Oct 2026). This is not an error: the Bahrain GP was cancelled in April and moved to Malaysia, with the official name "Gulf Air Bahrain Grand Prix in Malaysia" ([Formula 1](https://www.formula1.com/en/latest/article/formula-1-and-fia-confirm-malaysia-will-join-2026-calendar-as-host-venue-for-bahrain-grand-prix.6lL7vjFEM2VVynRHvg1TCf)). The name is kept as published by Jolpica-F1.
- History quirks:
  - Shared drives in 1950–1978 (two rows for one driver in a race, or one car shared by several drivers).
  - Grid 0 means a pit-lane start or an unknown grid.
  - Nine races in 1951–1964 have more than one grid-1 row.
  - The constructor name `Lotus-Pratt &amp; Whitney` contains an HTML entity.

  How each one is handled: [validation](../docs/validation.md#data-observations).

<details>
<summary>SHA-256 of the original Kaggle download (all 20 files; only the used ones are in this repo)</summary>

```text
fa0ecd91119dd8d11b9d53aae1623fd512f4fef255b2907595bec02d0bb9e10b  CHANGELOG.md
78a32eb2dbecc3ff9edb97a3f68da5ca1cab5e886dc5f4aab3ce4207275591f7  README.md
3369ed61d55fd5b0ee29417c35f55b80b03cc09846e9178044ee7a6251d63302  SCHEMA.md
42cb2e6c5e7456d9e54be6c2f3d04c3e3bd5115d1c38ab31d9ce9ca5ab2de587  circuits.csv
bfbf1d9d6eb509146f257d44b8283a3a2bc108350aefb5c33116639b5be9bd51  constructor_results.csv
6049bc3e3742870ed3e6705af1f10d0a45b03b39ea0d55530fdfbaa94c33fe9a  constructor_standings.csv
14f50388037c219e974cec83a07d03433a0c5630f0ca6e965942ba8b51fea52e  constructors.csv
c683a5179b329b9ae025bd069310ddc9ab300f7ad4202f98c081987f14775fda  driver_standings.csv
8508feea0ec337e45539767185bd25712c828b2115e76d5d2cb925063673bd8e  drivers.csv
b557ab28182b34647d204bb9227ecc5d3ccccd91900f89bc4e7ca34ec39de9c1  lap_times.csv
9dad4766151631ec69afd8be58a437594042bf3d869c48468882c0056b8d6347  pit_stops.csv
a159864bb3eaa40d47c67329f424418906d4e8e679953dd0e8b4b3351b8a209c  practice_results.csv
9642bd3aeaaa7b8beba36cf06d5d4fb2c050e5307d996074389fe805fc1d8a14  qualifying.csv
438132ff6dbfcbb103c881f37e8a8901b50d11315a4d07d47251d253094bad87  races.csv
0e6856d30fbcf840eff7bae0ee1602c90b8abed18b2135a9159b46c259015895  results.csv
6a364d923a69d6d25a124b35caddbfc0bef5314a748496464659aa88c83796cc  seasons.csv
bbe6269b197fbb99e76572e26c2c62821f28e039c23234fe5418c071ef1d50b8  sprint_results.csv
185fb25ded7303eab88df0d98f19611b708261f4b242a94ecf7040f34d35ceca  status.csv
11483676081b28884c4b3b78830af7b089d537cf734cb111ebe31b746babe4b3  tire_stints.csv
72eeecd0b1ffaca2c078b74a89a4a088a0404989f77002f829c062e14a458c31  weather.csv
```

</details>
