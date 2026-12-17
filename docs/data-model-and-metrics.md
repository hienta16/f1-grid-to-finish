# Data model & KPI definitions

## Scope

| Page | Scope | How it is set |
| --- | --- | --- |
| 1. Grid to Finish | 2025 season and 2026 rounds 1–22: 46 Grand Prix, 963 results | Locked page filter `Races[Season] >= 2025` |
| 2–3. Constructors, Drivers | 1950 – 2026 R22: 1,171 races, 27,722 results | No page filter; season range and Race Type selectors |

- Data cutoff: 2026 R22, Qatar GP (29 Nov 2026).
- No round or season is hard-coded, so new races are included when the data is refreshed.
- The model covers Grand Prix results (plus the Indianapolis 500, 1950–1960). Sprint, qualifying and lap data are out of scope.
- Source: [data/README.md](../data/README.md).

## KPI definitions

| KPI | Page | Definition |
| --- | --- | --- |
| Grand Prix Count | 1 | Distinct races in the selection |
| Grand Prix Points | 1 | Points scored in Grand Prix races (sprints excluded) |
| Pole-to-Win Rate | 1 | Wins from pole ÷ starts from pole, shown with "x of y poles" |
| Average Places Gained | 1 | Mean of grid minus classified finish (positive = places gained) |
| Average Positions Moved | 1 | Mean absolute change between grid and finish |
| Titles | 2–3 | Championships from the official final standings, completed seasons only (through 2025) |
| Wins | 2–3 | Distinct races with classified position 1 |
| Podiums | 2–3 | Distinct cars classified 1st–3rd |
| Pole Positions | 2–3 | Distinct races started from grid 1 |
| Race Starts | 2–3 | Distinct races actually started (excludes non-qualifiers, withdrawals and pre-race exclusions); shown as "Grand Prix starts" / "GP starts" |
| Win Rate | 2–3 | Wins ÷ starts; only meaningful with a minimum number of starts |
| Race Win Share | 2–3 | Wins ÷ races in the season; the "Share of races won by season" chart |
| Places Gained Since 2000 | 3 | Average Places Gained using seasons from 2000 on, where grid data is complete |

Position change is measured only for classified finishers who did not start from the pit lane. The DAX for every measure is under [Measures](#measures).

## Tables

| Table | Role | Key | Rows | Main columns |
| --- | --- | --- | --- | --- |
| Results | Fact: one driver entry in one race | Result ID | 27,722 | Grid Position, Classified Position, Position Text, Finishing Order, Points, Laps Completed, Places Gained, Positions Moved, Started, Race Position Key, Season (hidden) |
| Driver Champions | Fact: drivers' champion of a completed season | Season | 76 (1950–2025) | Season, Driver ID |
| Constructor Champions | Fact: constructors' champion of a completed season | Season | 68 (1958–2025) | Season, Constructor ID |
| Races | Dimension | Race ID | 1,171 | Season, Round, Race Name, Race Label (e.g. "2026 R22 Qatar Grand Prix"), Race Date, Race Type |
| Seasons | Dimension (grouped from Races) | Season | 77 | Season, Grands Prix |
| Drivers | Dimension | Driver ID | 867 | Driver Name, Driver Code, Driver Nationality |
| Constructors | Dimension | Constructor ID | 213 | Constructor Name, Constructor Nationality, Constructor Brand (176 values) |
| Finish Status | Dimension | Status ID | 139 | Status |
| Car Images, Car Credits | Helper tables, no relationships; read with `LOOKUPVALUE` | — | one per image | Season, Constructor Name, Image URL (WebP data URI), car name, Photo Credit |
| Driver / Constructor Ranking Metric | Field parameters | — | 5 each | Titles, Wins, Podiums, Pole Positions, Race Starts |

On Page 1 the distinct members in scope are 46 races, 26 drivers, 12 constructors and 5 statuses.

## Relationships

All relationships are many-to-one, single direction and active. Helper tables for photos and the podium have none.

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

| From (many) | To (one) |
| --- | --- |
| Results[Race ID] | Races[Race ID] |
| Results[Driver ID] | Drivers[Driver ID] |
| Results[Constructor ID] | Constructors[Constructor ID] |
| Results[Status ID] | Finish Status[Status ID] |
| Races[Season] | Seasons[Season] |
| Driver Champions[Season] | Seasons[Season] |
| Driver Champions[Driver ID] | Drivers[Driver ID] |
| Constructor Champions[Season] | Seasons[Season] |
| Constructor Champions[Constructor ID] | Constructors[Constructor ID] |

There is deliberately no `Results[Season] → Seasons` relationship. Each filter path stays unique: Seasons → Races → Results, and Seasons → champion tables.

## Design choices

| Choice | Reason |
| --- | --- |
| **One model for all pages** | One set of measures and one source of truth. Page 1 is limited with a locked page filter, and every validated Page 1 value is unchanged. |
| **Team at the time of the race** | Results carry their own Constructor ID, so a driver who changed team is credited correctly in each race. |
| **Dimensions contain only members with results** | An inner merge with Results keeps one row per key. The Page 1 team slicer also has a *Race Results is not blank* filter, so it lists only 2025–26 teams. |
| **Titles from official final standings** | Summing race points picks the wrong champion in 1964 and 1988 (dropped-score rules). |
| **Constructor Brand** | Engine-suffix names (`Lotus-Climax`, `Brabham-Repco`) are merged into their chassis brand. Other names keep their recorded value. Teams are not merged across renames (Tyrrell → … → Mercedes), which matches the official records. |
| **Race Type** | The Indianapolis 500 (1950–1960) counted for the drivers' championship. It is included by default, and a selector can exclude it. |
| **Distinct races and cars, never rows** | In 1950–1978, a driver can have two rows in one race (85 cases) and a car can be shared by 2–3 drivers (70 cases). |
| **Car images embedded as data URIs** | WebP files under 23 KB stay within Power BI's 32,766-character text limit, so the report needs no internet connection. |

## Preparation rules (Power Query)

| Column / rule | Logic | Reason |
| --- | --- | --- |
| Replace `\N` with null before setting types | — | `\N` is the source's missing-value marker. |
| Classified Position | `position`; blank when unclassified | `positionOrder` also numbers retirements. |
| Places Gained | Grid Position − Classified Position. Blank if unclassified **or** grid = 0. | Positive = places gained. Only real grid slots and official finishes are compared. |
| Positions Moved | Absolute value of Places Gained | Size of the change, regardless of direction |
| Started | 0 if Position Text = `F`, or if 0 laps were completed and Position Text = `W` or `E`; otherwise 1 | Excludes non-qualifiers (1,368), withdrawals and non-starters (343), and pre-race exclusions (8) |
| Race Position Key | `Race ID & "-" & Classified Position` | One key per car's finish, so a shared car counts once |
| Race Type | "Indianapolis 500" if Race Name = "Indianapolis 500", else "Grand Prix" | 1,160 Grand Prix and 11 Indianapolis 500 races |
| Constructor Brand | Left merge with `constructor_brands.csv`; recorded name if not mapped | New constructors need no maintenance |
| Results[Season] | Expanded from Races; hidden | Used only by First / Last Season |
| Seasons | Races grouped by Season; Grands Prix = row count | Shared season axis and slicer for the history pages |

## Measures

### Page 1

| Measure | DAX | Notes |
| --- | --- | --- |
| Race Results | `COUNTROWS ( Results )` | Driver-race rows in the selection |
| Grand Prix Count | `DISTINCTCOUNT ( Results[Race ID] )` | Races in the selection. Shown as "Entries" in a driver or team context. |
| Pole Starts | `CALCULATE ( [Race Results], Results[Grid Position] = 1 )` | Denominator of the pole-to-win rate |
| Wins From Pole | `CALCULATE ( [Race Results], Results[Grid Position] = 1, Results[Classified Position] = 1 )` | Numerator |
| Pole-to-Win Rate | `DIVIDE ( COALESCE ( [Wins From Pole], 0 ), [Pole Starts] )` | 0% for a team with poles but no wins; blank without pole starts |
| Pole Record | `COALESCE ( [Wins From Pole], 0 ) & " of " & COALESCE ( [Pole Starts], 0 ) & " poles"` | Context line, e.g. "15 of 22 poles" |
| Eligible Starts | `COUNT ( Results[Places Gained] )` | Sample size behind the averages |
| Average Places Gained | `AVERAGE ( Results[Places Gained] )` | Signed mean; blanks are ignored |
| Average Positions Moved | `AVERAGE ( Results[Positions Moved] )` | Mean absolute movement |
| Grand Prix Points | `SUM ( Results[Points] )` | Excludes sprint points |
| Cumulative GP Points | `CALCULATE ( [Grand Prix Points], Races[Round] <= MAX ( Races[Round] ) )` | Points race by round |
| Hero Title | `COALESCE ( SELECTEDVALUE ( Constructors[Constructor Name] ), "All teams" )` | Large team name |
| Display Team | `VAR PickedTeam = SELECTEDVALUE ( Constructors[Constructor Name] ) VAR SeasonLeader = MAXX ( TOPN ( 1, ALL ( Constructors[Constructor Name] ), [Grand Prix Points] ), Constructors[Constructor Name] ) RETURN COALESCE ( PickedTeam, SeasonLeader )` | Selected team, otherwise the season leader |
| Selected Car Image | `LOOKUPVALUE ( 'Car Images'[Image URL], 'Car Images'[Season], SELECTEDVALUE ( Races[Season] ), 'Car Images'[Constructor Name], [Display Team] )` | Data category: Image URL. Caption and credit measures use the same lookup. |
| Data Cutoff | `VAR LastRaceDate = CALCULATE ( MAX ( Races[Race Date] ), REMOVEFILTERS ( Races ) ) RETURN "Data through " & LOOKUPVALUE ( Races[Race Label], Races[Race Date], LastRaceDate )` | Ignores all filters, so it updates itself after a refresh |
| Driver Places Gained | `IF ( [Eligible Starts] >= 10, [Average Places Gained] )` | Driver chart only: drivers with fewer than 10 eligible starts are left out, so a single start cannot top the list |

The pole-to-win rate is a simple ratio because every race from 2025 onwards has exactly one pole sitter and one winner (validated). With a team selected, both parts count only that team's rows. A retired pole sitter counts as a pole start without a win.

### Pages 2–3 (display folder History)

| Measure | DAX | Notes |
| --- | --- | --- |
| Race Starts | `CALCULATE ( [Grand Prix Count], Results[Started] = 1 )` | Distinct races started. A driver with two cars counts once. |
| Wins | `CALCULATE ( [Grand Prix Count], Results[Classified Position] = 1 )` | The three shared wins (1951, 1956, 1957) are credited to each co-driver and once to the team. |
| Podiums | `CALCULATE ( DISTINCTCOUNT ( Results[Race Position Key] ), Results[Classified Position] IN { 1, 2, 3 } )` | One per car. `IN` is used instead of `<= 3`, because DAX treats a blank as 0. |
| Pole Positions | `CALCULATE ( [Grand Prix Count], Results[Grid Position] = 1 )` | Distinct races started from grid 1 |
| Win Rate | `DIVIDE ( COALESCE ( [Wins], 0 ), [Race Starts] )` | Read with at least 50 starts (drivers) or 100 starts (constructors) |
| Podium Rate | `DIVIDE ( COALESCE ( [Podiums], 0 ), [Race Starts] )` | Drivers only. It can exceed 100% for teams. |
| Race Win Share | `IF ( [Race Starts] > 0, DIVIDE ( COALESCE ( [Wins], 0 ), COUNTROWS ( Races ) ) )` | Trend Y-axis. Races is not filtered by Drivers or Constructors, so the denominator is the season's race count. |
| Points Share | `DIVIDE ( [Grand Prix Points], CALCULATE ( [Grand Prix Points], REMOVEFILTERS ( Drivers ), REMOVEFILTERS ( Constructors ) ) )` | Tooltip, within one season only |
| Drivers' Titles | `COUNTROWS ( 'Driver Champions' )` | Completed seasons only. Not affected by Race Type. |
| Constructors' Titles | `COUNTROWS ( 'Constructor Champions' )` | 1958–2025, grouped by brand |
| Driver Wins Rank | `IF ( NOT ISBLANK ( [Wins] ), RANKX ( ALL ( Drivers[Driver Name] ), [Wins] ) )` | Filters the 1st / 2nd / 3rd podium cards |
| Constructor Wins Rank | `IF ( NOT ISBLANK ( [Wins] ), RANKX ( ALL ( Constructors[Constructor Brand] ), [Wins] ) )` | Ranks brands, not recorded names |
| First Season / Last Season | `MIN ( Results[Season] )` / `MAX ( Results[Season] )` | Career span in the head-to-head cards |
| Constructor Podium Order / Driver Podium Order | `SWITCH ( [Constructor Wins Rank], 1, 2, 2, 1, 3, 3 )` | Sorts the podium chart 2nd – 1st – 3rd so the winner is in the centre |
| Constructor Ranking Value / Driver Ranking Value | `SWITCH ( SELECTEDVALUE ( 'Constructor Ranking Metric'[Constructor Ranking Metric Order], 1 ), 0, [Constructors' Titles], 1, [Wins], 2, [Podiums], 3, [Pole Positions], 4, [Race Starts] )` | The value of the metric picked in the tiles. Used only by the ranking chart's Top 10 filter, because a Top N filter cannot sort by a field parameter. |
| Trend Win Share | `VAR ThisSeason = MAX ( Seasons[Season] ) VAR FirstSeason = CALCULATE ( [First Season], REMOVEFILTERS ( Seasons ) ) VAR LastSeason = CALCULATE ( [Last Season], REMOVEFILTERS ( Seasons ) ) RETURN IF ( ThisSeason >= FirstSeason && ThisSeason <= LastSeason, DIVIDE ( COALESCE ( [Wins], 0 ), COUNTROWS ( Races ) ) )` | Trend chart: 0 in a season without a win inside a career, blank outside it |

The season range uses `Seasons[Season]`. A filter on `Races[Season]` would not reach the two titles tables, so Hamilton would show 7 titles from 2014 onwards instead of 6.

Field parameter (the constructor version uses `'Constructor Champions'[Constructors' Titles]`; the tile text is just "Titles" so it fits):

```dax
Driver Ranking Metric = {
    ("Titles", NAMEOF('Driver Champions'[Drivers' Titles]), 0),
    ("Wins", NAMEOF('Results'[Wins]), 1),
    ("Podiums", NAMEOF('Results'[Podiums]), 2),
    ("Poles", NAMEOF('Results'[Pole Positions]), 3),
    ("Starts", NAMEOF('Results'[Race Starts]), 4)
}
```

### Podium, KPIs and labels (Pages 2–3)

`Podium` is a three-row helper table (`{ 1, 2, 3 }`, column Place) without relationships. Each podium card has a visual filter Place = 1, 2 or 3, and the measures read it.

| Measure | DAX | Notes |
| --- | --- | --- |
| Constructor Podium Name | `VAR Place = SELECTEDVALUE ( Podium[Place], 1 ) VAR TopTeams = TOPN ( Place, VALUES ( Constructors[Constructor Brand] ), [Wins] ) RETURN MAXX ( TOPN ( 1, TopTeams, [Wins], ASC ), Constructors[Constructor Brand] )` | "The lowest of the top N": place 2 is the weakest of the top 2. Driver Podium Name is the same on Drivers[Driver Name]. |
| Constructor Podium Wins / Color / Credit | `CALCULATE ( [Wins], Constructors[Constructor Brand] = Team )` with `Team = [Constructor Podium Name]` | Same pattern for Team Color and the photo credit; driver versions use Drivers[Driver Name] and Driver Team Color. No credit is shown on the final pages; the credit measures (`Constructor Podium Credit`, `Selected Car Credit`, driver credits) stay in the model, and the credits are listed in assets/credits.md. |
| Constructor Podium Image 1–3 | `COALESCE ( LOOKUPVALUE ( 'Car Images'[Image URL], …, Team, 'Car Images'[Season], 2026 ), …2025…, <transparent pixel> )` | Image visuals cannot take a visual filter, so each place has its own image measure. The transparent pixel avoids a broken-image icon for teams without a photo. Driver Podium Image 1–3 read Driver Images. |
| Constructors Raced / Winning Constructors / Champion Constructors | `COUNTROWS ( FILTER ( VALUES ( Constructors[Constructor Brand] ), [Race Starts] > 0 ) )` (and `[Wins] > 0`, `[Constructors' Titles] > 0`) | Driver versions: Drivers Raced, Race Winners, Champion Drivers |
| Places Gained Since 2000 | `CALCULATE ( [Average Places Gained], KEEPFILTERS ( Races[Season] >= 2000 ) )` | Head-to-head on Page 3. Before 2000, 3–13% of results per decade have grid 0. |
| Career Span | `[First Season] & "–" & [Last Season]` | Head-to-head "Seasons" tile |
| Data Cutoff | `… & IF ( ISBLANK ( HasChampion ), " · " & LastSeason & " season in progress" )` | `HasChampion` counts Driver Champions rows for the last season, so the label updates itself once a 2026 champion is added. Kept in the model; not placed on the final pages (the cutoff is documented in the README). |

Helper tables without relationships: Car Images and Car Credits (cars, Pages 1–2), Driver Images and Driver Credits (portraits, `assets/drivers/`), Podium.

### Colour measures (display folder Design)

Team colours are stored once, in a measure, and used for conditional formatting (*fx → Format style: Field value*) of bars, card accent bars, the team tab and the callout dots.

| Measure | DAX | Notes |
| --- | --- | --- |
| Team Color | `VAR Team = SELECTEDVALUE ( Constructors[Constructor Brand], "All teams" ) RETURN SWITCH ( Team, "Ferrari", "#E80020", "McLaren", "#FF8000", "Mercedes", "#00D2BE", "Red Bull", "#1635C9", "RB F1 Team", "#6692FF", "Williams", "#00A3FF", "Team Lotus", "#D4AF37", "All teams", "#E6E8EB", "#9AA0A8" )` | Light grey when no single team is selected; grey for teams without a colour |
| Team Text Color | `IF ( [Team Color] IN { "#00D2BE", "#FF8000", "#00A3FF", "#6692FF", "#9AA0A8", "#E6E8EB", "#D4AF37" }, "#101116", "#FFFFFF" )` | Readable text on the team tab: dark on light colours, white on dark ones |
| Driver Team Color | `VAR MainTeam = MAXX ( TOPN ( 1, VALUES ( Constructors[Constructor Brand] ), [Race Results] ), Constructors[Constructor Brand] ) RETURN CALCULATE ( [Team Color], Constructors[Constructor Brand] = MainTeam )` | Colour of the team the driver raced for most often in the selection, e.g. Hamilton: Ferrari in 2026, Mercedes over his career |

Line charts cannot take field-value colours, so their series colours are set by team name in the format pane with the same hex codes.

### Page 1 measures not used on the history pages

| Measure | Full-history value | Why not |
| --- | --- | --- |
| Race Results | 27,722 | Counts entries, including 1,368 non-qualifiers and 176 shared-drive rows |
| Pole Starts / Pole-to-Win Rate | 1,182 / 43.3% | Nine races in 1951–1964 have more than one grid-1 row |
| Average Places Gained / Positions Moved | +2.92 / 4.30 | Grid 0 also means unknown grid (1,638 rows), and fields had up to 33 cars |
| Grand Prix Points | 57,833.05 | Scoring rules changed many times, so totals are not comparable across seasons |

## Limitations

- **Small sample on Page 1.** Two seasons is a small sample: a few races can change a team's rate noticeably.
- **Net change, not overtakes.** Position change compares grid with finish. Penalties, strategy, safety cars and retirements all play a part.
- **Unclassified results.** 142 of 963 Page 1 results (15%) are unclassified and excluded from the position-change averages.
- **Position change stays on Page 1** (plus places gained since 2000 on Page 3). Before 2000, 3–13% of results per decade have grid 0 (unknown grid or pit-lane start), against 0.2–1.8% since, and fields had up to 33 cars.
- **Points are Grand Prix only.** Sprint points are excluded, so totals differ from the official standings.
- **Points are never compared across eras.** Scoring rules changed many times (dropped scores until 1990, shared-car splits, fastest-lap points, half and double points). The history pages rank by titles, wins, podiums, poles and starts instead.
- **Titles count completed seasons only:** drivers 1950–2025 and constructors 1958–2025 (there was no constructors' championship before 1958). 2026 races count in wins, podiums, poles and starts.
- **2026 is season-to-date.** Data ends at round 22 (Qatar GP). Page 1's 2026 figures and the 2026 column of the history trends cover rounds 1–22 only.
- **Indianapolis 500 (1950–1960) is included** because it counted for the drivers' championship. The Race Type selector can exclude it. It never counted for constructors.
- **Shared drives (1950–1978).** Wins, poles and starts count races, and podiums count cars. The three shared wins are credited to each co-driver.
- **Poles use grid 1 from the source.** This gives 10 extra driver pole credits in 1951–1964 (co-drivers and one source error); Moss shows 17 poles instead of the published 16.
- **Starts can differ by 1–2 from published totals.** Formation-lap failures are recorded as retirements, so they count as starts.
- **Constructors appear as recorded.** Engine-suffix names are merged into their brand (Lotus-Climax → Team Lotus). Renamed teams stay separate, as in official records (Stewart → Jaguar → Red Bull). Some names cover unrelated eras, such as Mercedes in 1954–55 and from 2010.
- **Rates need context.** Win Rate needs a minimum number of starts. Podium Rate is for drivers only, because a team can fill the podium with several cars.
- **Two sources.** 2026 rounds 16–22 come from Jolpica-F1. The overlapping races matched exactly.
- **Photos are representative.** The constructor podium shows the team's 2026 (or 2025) car, not the car that won the historical races, and portraits exist only for leading drivers; other podium places show no photo.
- **No photo credits on the pages.** Credits are in [assets/credits.md](../assets/credits.md) and [ATTRIBUTION.md](../dashboards/power-bi/ATTRIBUTION.md).

## Expected values

- **Page 1, both seasons:** Pole-to-Win Rate 67.4% (31/46), Grand Prix Count 46, Eligible Starts 821, Average Places Gained 1.03, Average Positions Moved 2.94, Grand Prix Points 4,646.
- **Page 1, 2026 only, all teams:** 22 Grand Prix, 68.2% (15 of 22 poles), +1.19, 3.02, 2,222 points.
- **History pages:** expected values are in [validation.md](validation.md#historical-model).
