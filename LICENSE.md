# Licence

This repository combines my own work with third-party data and images. Each part has its own licence.

| Part | Files | Licence |
| --- | --- | --- |
| Source data: Kaggle | not redistributed (`data/raw/` is not committed) | CC0 1.0, by Atharv Ranjan |
| Source data: Jolpica-F1 | not redistributed (`data/jolpica/`, `data/current/` are not committed); embedded in the PBIX | CC BY-NC-SA 4.0, by the Jolpica-F1 contributors |
| Reference lookups | `data/reference/*.csv` | CC0 1.0 (derived only from the CC0 Kaggle data) |
| Report and documentation | `dashboards/power-bi/f1-grid-to-finish.pbix`, `README.md`, `docs/`, `data/README.md`, `assets/dashboard-concept.svg`, report screenshots | CC BY-NC-SA 4.0, © 2026 Hien Minh Ta |
| Third-party images | `assets/cars/`, `assets/drivers/` (and their copies inside the PBIX and screenshots) | Each image's own licence (CC0, CC BY or CC BY-SA), listed in [assets/credits.md](assets/credits.md) |
| Font | Montserrat (not included) | SIL Open Font License 1.1 |

## 1. Data

- **Formula 1 World Championship (1950–2026)**, Atharv Ranjan, Kaggle version 9 — [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Original files are kept locally and not redistributed.
- **Jolpica-F1 API** (successor of the Ergast API), the Jolpica-F1 contributors — [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Used for 2026 rounds 16–22 and for cross-checks. The raw responses are not redistributed. The PBIX contains data derived from them, so the PBIX is shared under the same licence and may not be used commercially.
- `data/reference/` (champion lists, constructor brand lookup) was derived only from the CC0 Kaggle data and is released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## 2. Report and documentation

© 2026 Hien Minh Ta. The Power BI report (PBIX), its design, the screenshots and the documentation are licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The non-commercial and share-alike terms follow from the Jolpica-F1 data embedded in the report.

When you share or adapt them: credit "Hien Minh Ta, F1 Grid to Finish", link this licence, say what you changed, do not use them commercially, and share adaptations under the same licence.

## 3. Third-party images

Car photos and driver portraits come from Wikimedia Commons and are **not** covered by section 2. Each keeps its original licence, shown per image in [assets/credits.md](assets/credits.md), `assets/cars/credits.csv` and `assets/drivers/credits.csv`:

- CC0 1.0 (for example the Dutch National Archive / Anefo photos of Stewart, Clark and Lauda).
- CC BY 2.0 and CC BY 4.0: credit the author, link the licence, state changes.
- CC BY-SA 2.0, 3.0 and 4.0: as above, and modified versions are shared under the same licence.

Changes made in this project: car photos had their backgrounds removed and were resized; portraits were cropped and resized. Each modified image is shared under the licence of its source photo. The images also appear inside the PBIX and the screenshots, so those files must keep this attribution when they are shared.

## 4. Sharing the PBIX

The PBIX embeds third-party photos and Jolpica-F1 data, and the dashboard pages do not show the photo credits. Whenever the PBIX is distributed, include [`dashboards/power-bi/ATTRIBUTION.md`](dashboards/power-bi/ATTRIBUTION.md) (data sources and full image credits) and this LICENSE.md with it. The same report is published to the web with Power BI (link in the [README](README.md)); its credits are given in this repository.

## 5. Font

The report uses [Montserrat](https://github.com/JulietaUla/Montserrat) (SIL Open Font License 1.1). The font is not included in this repository or embedded in the PBIX. Where it is not installed, Power BI shows Segoe UI instead.

## 6. Trademarks

Formula 1, F1, team names, logos and sponsor marks visible on the cars belong to their owners. This is an independent, non-commercial learning project, not affiliated with or endorsed by Formula 1, the FIA, any team or any driver.

## 7. No warranty

The data and report are provided as is, without warranty of any kind. See [docs/validation.md](docs/validation.md) for how the figures were checked.
