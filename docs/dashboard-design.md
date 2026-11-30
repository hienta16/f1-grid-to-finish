# Dashboard design — Race Garage

> Proposed design, not a working report. The illustration is original, with a generic open-wheel race car rather than a faithful reproduction of any real team or season. No historical numbers are displayed before validation.

![Race Garage layout concept](../assets/dashboard-concept.svg)

## Purpose & audience

An English-language portfolio dashboard for a data analyst portfolio. The audience should understand within 30 seconds whether starting position translates into results, and where grid-to-finish positions tend to change.

## Screen 01 — Overview (MVP)

| Region | Visual | Interaction |
|---|---|---|
| Header | Grid to Finish, subtitle, Overview / Race Explorer navigation | Navigation to detail page when available |
| Filters | Season range, constructor (single select or All), circuit | All data-backed visuals follow the selected scope |
| Hero | Large side-view car, 4 KPI callouts | Generic car for All; constructor-themed art + accessible text label when a team is selected |
| KPI 1 | Pole-to-win rate | Selected team's eligible pole starts as denominator; fallback blank if none |
| KPI 2 | Grand Prix count | Distinct races represented in selected results |
| KPI 3 | Average places gained | Signed mean, classified eligible driver-race rows |
| KPI 4 | Average absolute places gained/lost | Mean absolute net movement, same eligible rows |
| Lower left | Pole conversion by season (line) | Domain 0–100%, show eligible pole-start count in tooltip |
| Lower middle | Circuit movement (horizontal bars) | Rank by mean absolute movement; show race and eligible driver-start counts; mark small samples |
| Lower right | Driver net places gained (diverging bars) | Gains right, losses left; show sample count |

Use `results.csv` race results only; exclude sprint-result rows. Show blank/“No eligible results” instead of 0 for an undefined rate. Include all constructors represented in the data through a complete selector or a dropdown; the tabs in the concept are illustrative.

## Screen 02 — Race Explorer (after MVP)

- Race / driver drill-down with grid, classified finish, net places gained, status, constructor and season.
- Grid versus finish scatter with y=x reference, clearly labelled eligibility.
- Optional driver or constructor comparison and season/team context.
- Explain that this is **net position change**, not live overtakes, causal effect, or car engineering performance.

## Art direction

- Canvas: 1440 × 900 design concept, with a 16:10 medium-density layout; use an appropriately sized custom canvas in Power BI.
- Base: warm light gray `#F0F1EF`, white `#FFFFFF`, graphite `#16191D`, muted lines `#D4D8DB`.
- Accent: race red `#DC272C`. Constructor accents conceptually change (red, papaya, teal, navy); show text labels, not color alone.
- Car is the focal point, illustrated separately from the validated metrics. Keep leader lines away from labels and provide alt text.
- Current concept is a flat vector placeholder; later replace with a high-quality transparent side/three-quarter-view render. Use original illustrations or properly licensed images; record source, creator, and permission in `assets/credits.md`. Do not imply official F1 affiliation.
- Avoid copying the reference report's interface, airline data, or branding. Borrow only its idea of an object surrounded by relevant callouts.

## Platform implementation options

1. **Mode first — proposed MVP:** prepare one tidy fact CSV; if the workspace exposes Local file upload, load it and build the core KPI/trend/ranking views. Check whether the workspace can support the custom image layout and sharing before promising a live URL. A clean native layout is acceptable for v1.
2. **Power BI Desktop:** import CSVs, create the relationships and DAX measures, then build the Race Garage canvas. For dynamic cars, create a unique constructor-to-image table with a public image URL (or use a supported secured OneLake source where appropriate). Use a supported image visual with a single-team filter, plus an All-teams default/fallback. Test it in both Desktop and the intended sharing environment; image links requiring login may not work. Static car art is the fallback for the first PBIX.
3. **SQL Server → Power BI:** once the first report works, load staged CSVs, create a reporting view with the same logic, connect Power BI, and reconcile against the CSV version. No Spark/Airflow/dbt needed for MVP.

Resources:
- [Power BI dynamic images](https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-images-tables)
- [Mode local file uploads](https://mode.com/help/articles/local-file-uploads/)
- [Mode datasets](https://mode.com/help/articles/datasets/)

## Acceptance checklist

- A single constructor selection updates the data and car (or clearly states the static fallback); All restores the overview.
- Every chart has units and filter context; no invented KPI values.
- Show eligibility and denominator; rate calculations and chart totals reconcile to a hand-check and independent SQL.
- Screenshot has no editor chrome, clipped text, misleading annotations, or empty unrelated cards.
- Public demo link is added only after verifying anonymous access; otherwise provide screenshots, PBIX, and a runbook.
