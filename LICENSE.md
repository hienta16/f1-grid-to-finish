# Licence

This repository combines my own work with third-party data and images. Each part has its own licence.

| Part | Files | Licence |
| --- | --- | --- |
| Source data: Kaggle | `data/raw/` (the 8 tables the pipeline uses, plus the publisher's README, SCHEMA and CHANGELOG) | Published as CC0 1.0 by Atharv Ranjan; redistributed here under CC BY-NC-SA 4.0, see below |
| Source data: Jolpica-F1 | `data/jolpica/` (raw API responses) | CC BY-NC-SA 4.0, by the Jolpica-F1 contributors |
| Combined tables | `data/current/` (also embedded in the PBIX) | CC BY-NC-SA 4.0 |
| Reference lookups | `data/reference/*.csv` | CC BY-NC-SA 4.0 |
| Scripts | `scripts/` | MIT, © 2026 Hien Minh Ta |
| Report and documentation | `dashboards/power-bi/f1-grid-to-finish.pbix`, `README.md`, `docs/`, `data/README.md`, `assets/dashboard-concept.svg`, report screenshots | CC BY-NC-SA 4.0, © 2026 Hien Minh Ta |
| Third-party images | `assets/cars/`, `assets/drivers/` (and their copies inside the PBIX and screenshots) | Each image's own licence (CC0, CC BY or CC BY-SA), listed in [assets/credits.md](assets/credits.md) |
| Font | Montserrat (not included) | SIL Open Font License 1.1 |

## 1. Data

- **Formula 1 World Championship (1950–2026)**, Atharv Ranjan, Kaggle version 9 ([GitHub mirror](https://github.com/Arths17/f1-dataset)). The publisher releases it as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Its schema comes from the Ergast API and its 2025–2026 rows were fetched from Jolpica-F1, whose data is CC BY-NC-SA 4.0. To stay on the safe side, the copies in `data/raw/` are redistributed under CC BY-NC-SA 4.0. The files are unchanged; their SHA-256 hashes are in [data/README.md](data/README.md).
- **Jolpica-F1 API** (successor of the Ergast API), the Jolpica-F1 contributors — [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([terms](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md)). Used for 2026 rounds 16–22 and for cross-checks. The raw responses in `data/jolpica/` are unchanged. The data may not be resold or repackaged for paid access.
- `data/current/` and `data/reference/` are derived from both sources and are shared under CC BY-NC-SA 4.0: credit Atharv Ranjan (Kaggle) and the Jolpica-F1 contributors, do not use them commercially, and share adaptations under the same licence. The PBIX embeds the same data and follows the same terms.
- The Kaggle tables the pipeline does not use (lap times, pit stops, qualifying and others) are not included.

## 2. Scripts

The Python scripts in `scripts/` are released under the [MIT License](https://opensource.org/license/mit): © 2026 Hien Minh Ta. Permission is granted, free of charge, to use, copy, modify and distribute them, provided this notice is kept. They are provided as is, without warranty. The licence covers the code only, not the data it reads or writes.

## 3. Report and documentation

© 2026 Hien Minh Ta. The Power BI report (PBIX), its design, the screenshots and the documentation are licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The non-commercial and share-alike terms follow from the Jolpica-F1 data embedded in the report.

When you share or adapt them: credit "Hien Minh Ta, F1 Grid to Finish", link this licence, say what you changed, do not use them commercially, and share adaptations under the same licence.

## 4. Third-party images

Car photos and driver portraits come from Wikimedia Commons and are **not** covered by section 3. Each keeps its original licence, shown per image in [assets/credits.md](assets/credits.md), `assets/cars/credits.csv` and `assets/drivers/credits.csv`:

- CC0 1.0 (for example the Dutch National Archive / Anefo photos of Stewart, Clark and Lauda).
- CC BY 2.0 and CC BY 4.0: credit the author, link the licence, state changes.
- CC BY-SA 2.0, 3.0 and 4.0: as above, and modified versions are shared under the same licence.

Changes made in this project: car photos had their backgrounds removed and were resized; portraits were cropped and resized. Each modified image is shared under the licence of its source photo. The images also appear inside the PBIX and the screenshots, so those files must keep this attribution when they are shared.

## 5. Sharing the PBIX

The PBIX embeds third-party photos and Jolpica-F1 data, and the dashboard pages do not show the photo credits. Whenever the PBIX is distributed, include [`dashboards/power-bi/ATTRIBUTION.md`](dashboards/power-bi/ATTRIBUTION.md) (data sources and full image credits) and this LICENSE.md with it. The same report is published to the web with Power BI (link in the [README](README.md)); its credits are given in this repository.

## 6. Font

The report uses [Montserrat](https://github.com/JulietaUla/Montserrat) (SIL Open Font License 1.1). The font is not included in this repository or embedded in the PBIX. Where it is not installed, Power BI shows Segoe UI instead.

## 7. Trademarks

Formula 1, F1, team names, logos and sponsor marks visible on the cars belong to their owners. This is an independent, non-commercial learning project, not affiliated with or endorsed by Formula 1, the FIA, any team or any driver.

## 8. No warranty

The data and report are provided as is, without warranty of any kind. See [docs/validation.md](docs/validation.md) for how the figures were checked.
