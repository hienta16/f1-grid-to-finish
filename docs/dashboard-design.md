# Dashboard design — dark pit wall

The report has three pages at 1280 × 720, built with native Power BI visuals and one custom theme. Every page shares the same header: page title and page navigator. The data cutoff (2026 round 22, season incomplete) is documented in the [README](../README.md) rather than on the canvas; the model keeps a `Data Cutoff` measure for anyone who wants to show it.

| Page | Question | Scope |
| --- | --- | --- |
| 1. Grid to Finish | How often does pole become a win, and where does the order change most? | 2025–2026 (locked page filter) |
| 2. Constructors | Which teams have won the most, and when were they dominant? | 1950–2026, grouped by Constructor Brand |
| 3. Drivers | Who are the most successful drivers? | 1950–2026 |

Screenshots: [README](../README.md#screenshots). Live report: [interactive dashboard (Power BI, publish to web)](https://app.powerbi.com/view?r=eyJrIjoiMmZmNzk1NGYtMDNlMS00MjI1LTk0Y2YtOTUxNGZhMDdlNTYwIiwidCI6ImFmMWYzNzUzLTM5MjUtNGU2Zi05NDliLTk3YzAwNzMyMDgwMyIsImMiOjEwfQ%3D%3D&pageName=1b7ec2d2977c7b0c0fc2). Online, viewers without Montserrat see Segoe UI.

## Design system

### Colour

A dark canvas lets the team colours carry the page. The selected team's colour drives the accents; red is never a general highlight colour.

| Team | Hex |
| --- | --- |
| Ferrari | `#E80020` |
| McLaren | `#FF8000` |
| Mercedes | `#00D2BE` |
| Red Bull | `#1635C9` |
| Racing Bulls (`RB F1 Team` in the data) | `#6692FF` |
| Williams | `#00A3FF` |
| Team Lotus (historic, JPS gold) | `#D4AF37` |
| Other teams | `#9AA0A8` |

| Token | Hex | Use |
| --- | --- | --- |
| Header | `#08090C` | Header band |
| Canvas | `#101116` | Page background |
| Card | `#1B1C24` | Cards, tiles, dropdowns |
| Text | `#FFFFFF` | Values, titles, labels on bars, strong neutral bars |
| Text 2 | `#A3A9B4` | Supporting labels, axes, captions, credits |
| Line / grid | `#2D2F3A` / `#2A2C36` | Card borders, gridlines |
| Neutral accent | `#E6E8EB` | "All teams" accent and tab |

Colours are mapped to teams by name, never by palette order, and names are always shown as text. Hex codes live in one measure, `Team Color` ([data model](data-model-and-metrics.md#colour-measures-display-folder-design)), applied with conditional formatting (*fx → Field value*). Selected tiles and the current page tab are white with dark text.

### Typography

Montserrat, in five weights. Power BI does not embed fonts: Montserrat shows where it is installed (free, SIL OFL 1.1) and falls back to Segoe UI elsewhere, including the Power BI Service for viewers without it.

| Role | Weight | Size |
| --- | --- | --- |
| Page titles (upper case) | Montserrat ExtraBold | 15 pt |
| Team and driver names | Montserrat Bold | 12–22 pt |
| KPI values | Montserrat Bold | 15–24 pt |
| Chart titles | Montserrat SemiBold | 11 pt |
| Navigation, filters, data labels | Montserrat Medium | 8.5–9.5 pt |
| Axis labels, supporting text | Montserrat Regular | 6–8.5 pt |

### Layout and components

- **Grid:** 16 px outer margins and 8–12 px gutters. Header band (48 px), filters, a big-number KPI row and two rows of content.
- **Cards:** `#1B1C24`, 1 px border, 4 px radius, no shadow. KPI cards have a 3 px accent bar in the team colour.
- **Charts:** labels on the bars instead of a value axis, axes start at zero, sample sizes in tooltips.
- **Minimal text:** titles, labels, selectors and values. Photo credits, the data cutoff and all explanations live in this repository ([credits](../assets/credits.md), [ATTRIBUTION.md](../dashboards/power-bi/ATTRIBUTION.md)).

## Page 1 — Grid to Finish (2025–2026)

| Zone | Content |
| --- | --- |
| Filters | **Season** tiles (2025 or 2026, single select) and **Team** tiles (that season's Top 5 by Grand Prix points; none selected = All teams, the whole grid). Opens on 2026 · Mercedes. A 4 px stripe under the header takes the team colour. |
| Hero | A large transparent photo of the selected team's car over a soft team-colour light, with the team-name tab (team colour, readable text colour). With All teams it shows the season leader's car. |
| Points race | **Cumulative GP points by round**: area chart per Top 5 team, team colours, names at the line ends. |
| KPI row | Grands Prix · Grand Prix points · Pole-to-win rate ("x of y poles") · Average places gained · Average positions moved. |
| Four charts | **Pole-to-win rate** (team colours) · **Wins & podiums** · **Positions gained by driver** (Top 10, at least 10 eligible starts, colour of each driver's team) · **Most unpredictable races** (Top 10 by average positions moved) |

The team tiles change only the hero, stripe and KPI row; all five charts ignore them so the selected team is always compared with the others. Clicking a chart cross-filters the other charts only.

## Pages 2 and 3 — Constructors and Drivers (1950–2026)

| Zone | Visual |
| --- | --- |
| Filters | **Season range** (first and last season, on `Seasons[Season]` so titles follow it) · **Race Type** tiles (Grand Prix, Indianapolis 500) · **Constructor** dropdown · **Driver** dropdown (Page 3). None selected = all. |
| KPI row | Grand Prix starts · Wins · Podiums · Pole positions for the current filters, accent in the selected team's colour. |
| Podium | Three cards (2nd, 1st raised, 3rd) for the Top 3 by wins: name, team-colour bar, photo (Page 2: the team's 2026 car, or 2025; Page 3: portrait), wins and place. |
| Head-to-head | Two single-select dropdowns, each above its own tiles with a team-colour bar: Titles, Wins, Podiums, Pole positions, GP starts, Win rate, Seasons (first–last), plus Places gained (2000+) on Page 3. Default Ferrari vs McLaren, Hamilton vs M. Schumacher. |
| Ranking | Metric tiles (Titles, Wins, Podiums, Poles, Starts) switch a Top 10 bar chart through a field parameter; bars in team colours. |
| Trend | **Share of races won by season**: stacked columns for the Top 6 brands / Top 5 drivers by wins, in team colours. Each era shows as a block of one colour. |

Interactions:

- Season range and Race Type filter every visual.
- The Constructor and Driver filters change the KPIs, podium, ranking and trend, but not the head-to-head, whose sides have their own dropdowns.
- The metric tiles change only the ranking. Clicking a ranking bar filters only the trend. Podium, KPI, trend and head-to-head visuals filter nothing.

## Design decisions

| Decision | Reason |
| --- | --- |
| Dark canvas | Team colours and car photos read stronger, and the page feels like an F1 timing screen. |
| Team colours in one measure | One place to change a colour; bars, accent bars, tabs and dots follow it. |
| White, not a team colour, for selected tiles | Red would read as Ferrari. |
| Team name on a coloured tab | Light team colours are unreadable as text; the tab switches between dark and white text. |
| Rank by titles, wins, podiums, poles and starts, not points | Scoring rules changed many times, so points are not comparable across eras. |
| Share of races won, as stacked columns | It puts 7-race and 24-race seasons on one scale, and the columns show who won each season without lines crossing. |
| Podium from a 3-row Podium table | One set of measures serves all three cards; each card filters one place. |
| Places gained since 2000 only | Grid data before 2000 has 3–13% unknown grids per decade. |
| Photos embedded in the model | The report works offline. Images are compressed WebP files that fit Power BI's text-length limit. |
