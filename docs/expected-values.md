# Expected values v5 – history pages

Computed with the Python standard library from `D:\f1-grid-to-finish\data\current\*.csv` (script `validate_v5.py`). Not derived from Power BI. All race types unless stated; "GP" = Race Type = Grand Prix only.

## 0. Regression against docs/validation.md (Historical model)

| Check | docs/validation.md | Computed | Result |
| --- | --- | --- | --- |
| Results rows | 27,722 | 27,722 | Pass |
| Races rows | 1,171 | 1,171 | Pass |
| Race Type GP / Indy 500 | 1,160 / 11 | 1,160 / 11 | Pass |
| Started = 1 / 0 | 26,003 / 1,719 | 26,003 / 1,719 | Pass |
| Constructor Brand distinct values (constructors with results) | 176 | 176 | Pass |
| Totals: Wins / Race Starts / Podiums / Poles | 1,171 / 1,171 / 3,512 / 1,171 | 1,171 / 1,171 / 3,512 / 1,171 | Pass |
| Drivers' / Constructors' titles | 76 / 68 | 76 / 68 | Pass |
| GP only: Wins / Podiums | 1,160 / 3,479 | 1,160 / 3,479 | Pass |
| Names with ≥1 start: drivers / brands | 792 / 165 | 792 / 165 | Pass |
| GP only names with ≥1 start: drivers / brands | 689 / 134 | 689 / 134 | Pass |
| Hamilton titles/wins/podiums/poles/starts/win rate/span | 7 / 106 / 209 / 105 / 402 / 26.4% / 2007–2026 | 7 / 106 / 209 / 105 / 402 / 26.4% / 2007–2026 | Pass |
| M. Schumacher same | 7 / 91 / 155 / 68 / 307 / 29.6% / 1991–2012 | 7 / 91 / 155 / 68 / 307 / 29.6% / 1991–2012 | Pass |
| Ferrari same | 16 / 250 / 849 / 255 / 1,145 / 21.8% / 1950–2026 | 16 / 250 / 849 / 255 / 1,145 / 21.8% / 1950–2026 | Pass |
| McLaren same | 10 / 206 / 569 / 181 / 1,015 / 20.3% / 1966–2026 | 10 / 206 / 569 / 181 / 1,015 / 20.3% / 1966–2026 | Pass |
| Podium Rate Hamilton / M. Schumacher | 52.0% / 50.5% | 52.0% / 50.5% | Pass |
| Brands top 5 by wins | Ferrari 250, McLaren 206, Mercedes 144, Red Bull 134, Williams 114 | Ferrari 250, McLaren 206, Mercedes 144, Red Bull 134, Williams 114 | Pass |
| Drivers top 5 by wins | Lewis Hamilton 106, Michael Schumacher 91, Max Verstappen 75, Sebastian Vettel 53, Alain Prost 51 | Lewis Hamilton 106, Michael Schumacher 91, Max Verstappen 75, Sebastian Vettel 53, Alain Prost 51 | Pass |
| Constructors' titles Ferrari/McLaren/Williams/Mercedes/Team Lotus/Red Bull | 16/10/9/8/7/6 | 16/10/9/8/7/6 | Pass |
| Team Lotus wins / titles (brand) | 79 / 7 | 79 / 7 | Pass |


## 1. Page KPIs (no name filter)

| KPI | All (1950–2026) | All (1950–2026) GP | 2000–2026 | 2000–2026 GP | 1950–1979 | 1950–1979 GP |
| --- | --- | --- | --- | --- | --- | --- |
| Races (races table) | 1,171 | 1,160 | 525 | 525 | 328 | 317 |
| Races with results | 1,171 | 1,160 | 525 | 525 | 328 | 317 |
| Constructors (brands) with ≥1 start | 165 | 134 | 40 | 40 | 113 | 82 |
| Brands with ≥1 win | 38 | 34 | 15 | 15 | 27 | 23 |
| Champion brands (distinct) | 15 | 15 | 6 | 6 | 9 | 9 |
| Constructors' titles (rows) | 68 | 68 | 26 | 26 | 22 | 22 |
| Drivers with ≥1 start | 792 | 689 | 132 | 132 | 552 | 449 |
| Race winners (drivers with ≥1 win) | 116 | 106 | 31 | 31 | 64 | 54 |
| Champion drivers (distinct) | 35 | 35 | 9 | 9 | 17 | 17 |
| Drivers' titles (rows) | 76 | 76 | 26 | 26 | 30 | 30 |
| Wins / Podiums / Poles / Race Starts | 1,171 / 3,512 / 1,171 / 1,171 | 1,160 / 3,479 / 1,160 / 1,160 | 525 / 1,575 / 525 / 525 | 525 / 1,575 / 525 / 525 | 328 / 984 / 328 / 328 | 317 / 951 / 317 / 317 |

Titles are not filtered by Race Type (champion files have no race link), so GP columns repeat the title counts. Champion brands are mapped through Constructor ID → Constructor Brand (identical to the file's Constructor Brand column).

## 2. Entity cards (all seasons)


### Constructor brands

| Brand | Wins Rank | Starts | Wins | Podiums | Poles | Titles | First | Last | Win rate | Podium rate | GP: Starts / Wins / Podiums |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ferrari | 1 | 1,145 | 250 | 849 | 255 | 16 | 1950 | 2026 | 21.8% | 74.1% | 1,144 / 250 / 849 |
| McLaren | 2 | 1,015 | 206 | 569 | 181 | 10 | 1966 | 2026 | 20.3% | 56.1% | 1,015 / 206 / 569 |
| Mercedes | 3 | 363 | 144 | 336 | 157 | 8 | 1954 | 2026 | 39.7% | 92.6% | 363 / 144 / 336 |
| Red Bull | 4 | 439 | 134 | 313 | 114 | 6 | 2005 | 2026 | 30.5% | 71.3% | 439 / 134 / 313 |
| Williams | 5 | 885 | 114 | 315 | 128 | 9 | 1975 | 2026 | 12.9% | 35.6% | 885 / 114 / 315 |
| Team Lotus | 6 | 491 | 79 | 172 | 107 | 7 | 1958 | 1994 | 16.1% | 35.0% | 491 / 79 / 172 |


### Drivers

| Driver | Wins Rank | Starts | Wins | Podiums | Poles | Titles | First | Last | Win rate | Podium rate | GP: Starts / Wins / Podiums |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lewis Hamilton | 1 | 402 | 106 | 209 | 105 | 7 | 2007 | 2026 | 26.4% | 52.0% | 402 / 106 / 209 |
| Michael Schumacher | 2 | 307 | 91 | 155 | 68 | 7 | 1991 | 2012 | 29.6% | 50.5% | 307 / 91 / 155 |
| Max Verstappen | 3 | 255 | 75 | 140 | 51 | 4 | 2015 | 2026 | 29.4% | 54.9% | 255 / 75 / 140 |
| Sebastian Vettel | 4 | 299 | 53 | 122 | 57 | 4 | 2007 | 2022 | 17.7% | 40.8% | 299 / 53 / 122 |
| Alain Prost | 5 | 199 | 51 | 106 | 33 | 4 | 1980 | 1993 | 25.6% | 53.3% | 199 / 51 / 106 |
| Ayrton Senna | 6 | 161 | 41 | 80 | 65 | 3 | 1984 | 1994 | 25.5% | 49.7% | 161 / 41 / 80 |
| Fernando Alonso | 7 | 448 | 32 | 106 | 22 | 2 | 2001 | 2026 | 7.1% | 23.7% | 448 / 32 / 106 |
| Juan Fangio | 12 | 51 | 24 | 35 | 29 | 5 | 1950 | 1958 | 47.1% | 68.6% | 51 / 24 / 35 |

First/Last = min/max season of any result row (entries). Same span when counting starts only for all names above.

## 3. Top 3 by wins (podium cards; screen order 2nd · 1st · 3rd)

| Seasons | Kind | Rank 1 | Rank 2 | Rank 3 | Screen order (2nd · 1st · 3rd) | Next (rank 4) |
| --- | --- | --- | --- | --- | --- | --- |
| All seasons | Constructors | Ferrari 250 | McLaren 206 | Mercedes 144 | McLaren 206 · Ferrari 250 · Mercedes 144 | Red Bull 134 |
| All seasons | Drivers | Lewis Hamilton 106 | Michael Schumacher 91 | Max Verstappen 75 | Michael Schumacher 91 · Lewis Hamilton 106 · Max Verstappen 75 | Sebastian Vettel 53 |
| All seasons GP | Constructors | Ferrari 250 | McLaren 206 | Mercedes 144 | McLaren 206 · Ferrari 250 · Mercedes 144 | Red Bull 134 |
| All seasons GP | Drivers | Lewis Hamilton 106 | Michael Schumacher 91 | Max Verstappen 75 | Michael Schumacher 91 · Lewis Hamilton 106 · Max Verstappen 75 | Sebastian Vettel 53 |
| 2000–2026 | Constructors | Mercedes 135 | Red Bull 134 | Ferrari 125 | Red Bull 134 · Mercedes 135 · Ferrari 125 | McLaren 83 |
| 2000–2026 | Drivers | Lewis Hamilton 106 | Max Verstappen 75 | Michael Schumacher 56 | Max Verstappen 75 · Lewis Hamilton 106 · Michael Schumacher 56 | Sebastian Vettel 53 |
| 2000–2026 GP | Constructors | Mercedes 135 | Red Bull 134 | Ferrari 125 | Red Bull 134 · Mercedes 135 · Ferrari 125 | McLaren 83 |
| 2000–2026 GP | Drivers | Lewis Hamilton 106 | Max Verstappen 75 | Michael Schumacher 56 | Max Verstappen 75 · Lewis Hamilton 106 · Michael Schumacher 56 | Sebastian Vettel 53 |
| 1950–1979 | Constructors | Ferrari 79 | Team Lotus 71 | McLaren 24 | Team Lotus 71 · Ferrari 79 · McLaren 24 | Tyrrell 21 |
| 1950–1979 | Drivers | Jackie Stewart 27 | Jim Clark 25 | Juan Fangio 24 | Jim Clark 25 · Jackie Stewart 27 · Juan Fangio 24 | Niki Lauda 17 |
| 1950–1979 GP | Constructors | Ferrari 79 | Team Lotus 71 | McLaren 24 | Team Lotus 71 · Ferrari 79 · McLaren 24 | Tyrrell 21 |
| 1950–1979 GP | Drivers | Jackie Stewart 27 | Jim Clark 25 | Juan Fangio 24 | Jim Clark 25 · Jackie Stewart 27 · Juan Fangio 24 | Niki Lauda 17 |
| 2010–2019 | Constructors | Mercedes 93 | Red Bull 56 | Ferrari 28 | Red Bull 56 · Mercedes 93 · Ferrari 28 | McLaren 18 |
| 2010–2019 | Drivers | Lewis Hamilton 73 | Sebastian Vettel 48 | Nico Rosberg 23 | Sebastian Vettel 48 · Lewis Hamilton 73 · Nico Rosberg 23 | Fernando Alonso 11 |
| 2010–2019 GP | Constructors | Mercedes 93 | Red Bull 56 | Ferrari 28 | Red Bull 56 · Mercedes 93 · Ferrari 28 | McLaren 18 |
| 2010–2019 GP | Drivers | Lewis Hamilton 73 | Sebastian Vettel 48 | Nico Rosberg 23 | Sebastian Vettel 48 · Lewis Hamilton 73 · Nico Rosberg 23 | Fernando Alonso 11 |


## 4. Drivers page with a constructor filter (wins counted only in races driven for that brand)


### Constructor Brand = Ferrari

| Wins Rank | Driver | Wins | Starts | Podiums | Poles | Win rate | Seasons |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Michael Schumacher | 72 | 180 | 116 | 58 | 40.0% | 1996–2006 |
| 2 | Niki Lauda | 15 | 58 | 32 | 23 | 25.9% | 1974–1977 |
| 3 | Sebastian Vettel | 14 | 118 | 55 | 12 | 11.9% | 2015–2020 |
| 4 | Alberto Ascari | 13 | 27 | 17 | 13 | 48.1% | 1950–1954 |
| 5 | Felipe Massa | 11 | 139 | 36 | 15 | 7.9% | 2006–2013 |
| 5 | Fernando Alonso | 11 | 96 | 44 | 4 | 11.5% | 2010–2014 |

Drivers with ≥1 start for Ferrari: 98; race winners for Ferrari: 41; brand wins 250 (sum of driver wins 251; difference = shared wins counted for each driver).

### Constructor Brand = McLaren

| Wins Rank | Driver | Wins | Starts | Podiums | Poles | Win rate | Seasons |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Ayrton Senna | 35 | 96 | 55 | 46 | 36.5% | 1988–1993 |
| 2 | Alain Prost | 30 | 107 | 63 | 10 | 28.0% | 1980–1989 |
| 3 | Lewis Hamilton | 21 | 110 | 49 | 26 | 19.1% | 2007–2012 |
| 4 | Mika Häkkinen | 20 | 131 | 51 | 26 | 15.3% | 1993–2001 |
| 5 | Lando Norris | 14 | 173 | 51 | 20 | 8.1% | 2019–2026 |

Drivers with ≥1 start for McLaren: 60; race winners for McLaren: 22; brand wins 206 (sum of driver wins 206; difference = shared wins counted for each driver).

## 5. Grid-to-finish, seasons 2000–2026

All drivers 2000–2026: Average Places Gained +1.53 over 8,699 eligible starts (GP only: +1.53; Indianapolis 500 is not in this range).

### Selected drivers

| Driver | Avg Places Gained | Eligible starts | Sum Places Gained |
| --- | --- | --- | --- |
| Lewis Hamilton | +0.80 | 367 | +292 |
| Michael Schumacher | +1.31 | 150 | +197 |
| Max Verstappen | +1.32 | 221 | +292 |
| Sebastian Vettel | +0.91 | 260 | +237 |
| Alain Prost | – (no 2000+ results) | 0 | – |
| Ayrton Senna | – (no 2000+ results) | 0 | – |
| Fernando Alonso | +1.64 | 367 | +601 |
| Juan Fangio | – (no 2000+ results) | 0 | – |


### Top 10 by Average Places Gained (≥ 50 eligible starts in 2000–2026)

| # | Driver | Avg Places Gained | Eligible starts | Sum |
| --- | --- | --- | --- | --- |
| 1 | Pedro de la Rosa | +3.667 | 51 | +187 |
| 2 | Kamui Kobayashi | +3.189 | 53 | +169 |
| 3 | Vitantonio Liuzzi | +3.182 | 55 | +175 |
| 4 | Marcus Ericsson | +3.027 | 74 | +224 |
| 5 | Timo Glock | +3.027 | 74 | +224 |
| 6 | Giancarlo Fisichella | +2.896 | 125 | +362 |
| 7 | Jacques Villeneuve | +2.761 | 67 | +185 |
| 8 | Takuma Sato | +2.729 | 59 | +161 |
| 9 | Nick Heidfeld | +2.428 | 138 | +335 |
| 10 | Lance Stroll | +2.402 | 169 | +406 |
| 11 | David Coulthard | +2.122 | 115 | +244 |
| 12 | Jenson Button | +1.938 | 242 | +469 |

Rows 11–12 shown to expose the boundary. Drivers qualifying (≥ 50 eligible): 50. Bottom: Lando Norris +0.013 (160).
Exact ties (same sum and count, RANKX gives both the same rank): Marcus Ericsson = Timo Glock (+3.0270).

### Grid = 0 rows by decade (justifies the 2000+ cut-off)

| Decade | Results | Grid = 0 | % of results | Grid 0 and classified | Eligible starts |
| --- | --- | --- | --- | --- | --- |
| 1950s | 2,007 | 68 | 3.4% | 0 | 1,000 |
| 1960s | 2,113 | 198 | 9.4% | 0 | 1,055 |
| 1970s | 3,807 | 351 | 9.2% | 0 | 1,873 |
| 1980s | 4,503 | 571 | 12.7% | 0 | 1,868 |
| 1990s | 4,250 | 357 | 8.4% | 0 | 2,072 |
| 2000s | 3,643 | 8 | 0.2% | 0 | 2,541 |
| 2010s | 4,297 | 28 | 0.7% | 13 | 3,516 |
| 2020s | 3,102 | 57 | 1.8% | 47 | 2,642 |

Total grid = 0 rows: 1,638.

## 6. 2026 status

- 2026 races in races.csv: 22; with results: 22; rounds 1–22.
- Last round with results: R22 Qatar Grand Prix.
- Driver champion row for 2026: none; constructor champion row for 2026: none (latest: drivers 2025, constructors 2025).
- 2026 wins leaders: drivers Andrea Kimi Antonelli 10, Max Verstappen 4, George Russell 3; brands Mercedes 13, Red Bull 4, McLaren 3.

### Race Win Share samples (wins ÷ races in the season)

| Name | Season | Race types | Wins | Races | Race Win Share |
| --- | --- | --- | --- | --- | --- |
| Red Bull | 2023 | All | 21 | 22 | 95.5% |
| McLaren | 1988 | All | 15 | 16 | 93.8% |
| Mercedes | 2016 | All | 19 | 21 | 90.5% |
| Max Verstappen | 2023 | All | 19 | 22 | 86.4% |
| Alberto Ascari | 1952 | All | 6 | 8 | 75.0% |
| Alberto Ascari | 1952 | GP | 6 | 7 | 85.7% |
| Mercedes | 1955 | All | 5 | 7 | 71.4% |
| Mercedes | 2026 | All | 13 | 22 | 59.1% |
| Ferrari | 2026 | All | 2 | 22 | 9.1% |


## 7. Shared-drive sanity checks

| Check | Value |
| --- | --- |
| (race, driver) pairs with > 1 row | 85 (seasons 1950–1978) |
| Podium rows vs distinct podium cars (race, position) | 3,534 vs 3,512 |
| Position-1 rows vs races won | 1,174 vs 1,171 |
| Races with > 1 grid-1 row | 9 |
| Sum of brand wins vs races (equal: every shared win was within one brand) | 1,171 vs 1,171 |
| Sum of driver wins vs races | 1,174 vs 1,171 |

