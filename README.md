# F1 | From Grid to Finish

<p>
  <a href="https://app.powerbi.com/view?r=eyJrIjoiMmZmNzk1NGYtMDNlMS00MjI1LTk0Y2YtOTUxNGZhMDdlNTYwIiwidCI6ImFmMWYzNzUzLTM5MjUtNGU2Zi05NDliLTk3YzAwNzMyMDgwMyIsImMiOjEwfQ%3D%3D&pageName=1b7ec2d2977c7b0c0fc2"><img alt="View Interactive Dashboard" src="https://img.shields.io/badge/View%20Interactive%20Dashboard-Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black"></a>
  
  <a href="https://github.com/hienta16/f1-grid-to-finish/raw/main/dashboards/power-bi/f1-grid-to-finish.pbix"><img alt="Download PBIX" src="https://img.shields.io/badge/Download-PBIX-16191D?style=for-the-badge&logo=powerbi&logoColor=white"></a>
</p>

A three-page Power BI report on Formula 1 results from 1950 to 2026. The first page looks at 2025–2026: how often pole turns into a win, and which races shuffle the order most. The other two compare constructors and drivers across the whole history by titles, wins, podiums, poles and starts. I left points out of the historical comparison because the scoring system has changed too often for them to mean the same thing.

The data runs to the 2026 Qatar Grand Prix (round 22, 29 November 2026). 2026 figures are season-to-date, and titles count completed seasons up to 2025.

## Dashboard demo

[![Dashboard demo: season and team selection, constructor rankings and Lewis Hamilton's record (38 s, click to play)](assets/demo/demo-preview.jpg)](assets/demo/f1-grid-to-finish-demo.mp4)

A 38-second walkthrough of the published report: switching seasons and teams on Grid to Finish, the constructor rankings by titles and podiums, and Lewis Hamilton's record on the Drivers page. [Watch the MP4](assets/demo/f1-grid-to-finish-demo.mp4).

![Page 1: Grid to Finish, 2025–2026](assets/screenshots/page-1-grid-to-finish.png)

![Page 2: Constructors, 1950–2026](assets/screenshots/page-2-constructors.png)

![Page 3: Drivers, 1950–2026](assets/screenshots/page-3-drivers.png)

## What the data shows

- **Pole wins about two races in three.** The pole sitter won 16 of 24 races in 2025 and 15 of 22 in 2026 so far. 40 of the 46 winners started on the front row.
- **Las Vegas and Silverstone shake things up every year.** Drivers moved 4.8 places on average in Las Vegas in 2025 and 4.3 in 2026; Silverstone was 4.7 and 4.1. The 2025 Japanese GP was the most static race, at 0.9.
- **Ferrari has the most of everything, but not the best rate.** Ferrari leads on titles (16), wins (250), podiums (849) and starts (1,145). Per start, Mercedes (39.7%) and Red Bull (30.5%) win more often than Ferrari (21.8%), counting teams with at least 100 starts.
- **Hamilton has the most wins; Fangio has the best win rate.** Hamilton leads on wins (106), poles (105) and podiums (209) and shares the title record (7) with Michael Schumacher. Fangio won 24 of his 51 starts (47.1%), against Hamilton's 26.4%.

## How the data was built

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/data-pipeline-dark.svg">
  <img alt="Data pipeline: Kaggle CSVs and the Jolpica-F1 API feed Python scripts (pandas), which write combined CSVs that Power BI loads" src="assets/diagrams/data-pipeline-light.svg" width="100%">
</picture>

The latest Kaggle snapshot stops at 2026 round 15. I filled in rounds 16–22 from the Jolpica-F1 API, appending rows in the Kaggle format without touching the originals, and checked the 39 races both sources cover: they matched on grid, finishing order, laps and points. Power BI then reads the combined tables from [data/current/](data/current/), and the cleaning and measures live in the PBIX.

Everything needed to rebuild the dataset is in the repo:

| Path | Contents |
| --- | --- |
| [data/raw/](data/raw/) | Kaggle tables the pipeline uses, unchanged |
| [data/jolpica/](data/jolpica/) | Raw Jolpica API responses |
| [data/current/](data/current/) | Combined tables Power BI loads, plus `manifest.json` with the checks |
| [data/reference/](data/reference/) | Champions by season and the constructor brand lookup |
| [scripts/](scripts/) | Update, reference and validation scripts |

`update_from_jolpica.py`, `build_reference.py`, `validate_v5.py` and `validate_history.py` are the scripts I used to build and check the dataset in December 2026. Only their file paths were changed for publishing. `check_page1.py` was added later to re-check the Page 1 figures quoted above.

## Reproducing it

You need Python 3.10 or later. Only `validate_history.py` needs a package:

```bash
pip install -r requirements.txt

# rebuild data/current from data/raw and the cached API responses (no network calls)
python -I -X utf8 scripts/update_from_jolpica.py --raw data/raw --cache data/jolpica --out data/current --seasons 2025 2026
python -I -X utf8 scripts/build_reference.py

# check the figures
python -I -X utf8 scripts/validate_v5.py        # history pages, writes docs/expected-values.md
python -I -X utf8 scripts/validate_history.py   # history model, pandas
python -I -X utf8 scripts/check_page1.py        # Page 1 figures above
```

The rebuilt CSVs are byte-identical to the committed ones; only the run time and input paths in `manifest.json` change. Add `--refresh` to fetch new races from the API. Then open the PBIX and click **Refresh**, after pointing its data source at your copy of `data/current/` if the path differs.

## More detail

- [Data model and KPI definitions](docs/data-model-and-metrics.md)
- [Validation](docs/validation.md)
- [Dashboard design](docs/dashboard-design.md)
- [Data sources, cutoff and known issues](data/README.md)

## Licence

The data comes from the [Kaggle Formula 1 World Championship dataset](https://www.kaggle.com/datasets/atharvranjan/formula-1-world-championship-1950-present) by Atharv Ranjan and the [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1). Because Jolpica-F1 data is CC BY-NC-SA 4.0, the data, report and docs here are shared under the same non-commercial terms. The scripts are MIT. Car and driver photos are from Wikimedia Commons under their own licences, listed in [assets/credits.md](assets/credits.md). [LICENSE.md](LICENSE.md) has the details. If you share the PBIX, include [ATTRIBUTION.md](dashboards/power-bi/ATTRIBUTION.md) with it.

*Independent, non-commercial project. Not affiliated with Formula 1, the FIA or any team.*
