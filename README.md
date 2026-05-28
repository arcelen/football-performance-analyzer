# Football Performance Analyzer

A Python project that runs analysis on a full La Liga season to figure out which stats actually win football matches.

It works in two modes: a synthetic mode that simulates a 20-team season offline, or a real-data mode that pulls live results from football-data.org.

## What it does

The data is a tidy DataFrame where each row is one team's stats from one match. With 20 teams and 38 matchdays that comes out to 760 rows.

From that the project computes:

- The league table, sorted by points, then goal difference, then goals scored (the real La Liga tie-break rules)
- Per-team averages across the season (possession, pass accuracy, shots, goals, ratings)
- Pearson correlations between every metric and points, to see which stats actually predict winning
- Cumulative points per matchday for the top 5, so you can see how the title race played out
- Form over the last 5 games for every team

Then it renders the analysis as 5 dark-themed matplotlib charts saved to `output/`.

## A few things the analysis turns up

Running the synthetic dataset produced these:

- Pass accuracy was the strongest predictor of points with r = 0.81. Stronger than possession, stronger than shots on target. Teams that string passes together accurately tend to win, full stop.
- Possession came in at r = 0.68. Strong, but well below passing. A handful of mid-table teams averaged over 50% possession and still finished in the bottom half because they couldn't turn it into chances.
- Shots on target matched possession at r = 0.68. Efficiency in front of goal mattered as much as control of the ball.
- Home advantage was real but not decisive. Home teams took about 55-58% of all points across the season.

The numbers shift slightly between synthetic and real-data runs but the pattern holds.

## Visualisations

All 5 charts go into `output/` as 150 DPI PNGs.

**1_league_table.png** - Final standings as a horizontal bar chart. Bars are colored by zone: green for Champions League, blue for Europa, red for relegation, grey for mid-table.

**2_possession_vs_wins.png** - Scatter plot of average possession against win rate, one dot per team, with a trend line and the Pearson r printed in the top corner. Quick visual answer to "does possession win games?"

**3_attack_vs_defense.png** - Bubble chart with goals conceded on the x-axis and goals scored on the y-axis. Bubble size is total points. Quadrant lines split the chart into Elite / Attacking / Defensive / Struggling zones.

**4_season_trajectory.png** - Line chart showing cumulative points per matchday for the top 5 teams across all 38 rounds. Useful for spotting when the title was actually decided.

**5_correlation_heatmap.png** - Pearson correlation matrix between all the metrics. Cells are color-coded red to green and annotated with the actual r values. Probably the most useful chart in the project.

Real-data mode adds two extra charts: top scorers and home vs away points.

## Install

Requires Python 3.10 or newer.

```bash
git clone https://github.com/arcelen/football-performance-analyzer.git
cd football-performance-analyzer
pip install -r requirements.txt
```

For real-data mode you'll also need a free API key from football-data.org:

```bash
cp .env.example .env
# paste your key after FOOTBALL_API_KEY=
```

## Run it

```bash
python main.py                     # synthetic mode
python main.py --real              # current La Liga season
python main.py --real --season 2024 # specific season
```

The console prints the league table, top performers, correlations, form, and insights. The charts get saved to `output/`.

## Project layout

```
football-performance-analyzer/
├── main.py             entry point, CLI flags, orchestrates everything
├── data_generator.py   synthetic mode: round-robin schedule + simulated match stats
├── real_data.py        real mode: football-data.org client with response caching
├── analyzer.py         pure analysis functions (standings, correlations, trends, form)
├── visualizer.py       all matplotlib charts
├── requirements.txt
├── .env.example
└── .gitignore
```

`output/` and `cache/` get created at runtime and are gitignored.

The analyzer is the only file that does anything interesting from a stats point of view. Everything else is plumbing: the generator and the API client both produce the same DataFrame shape, so the analyzer doesn't care where the data came from.

## Tech

| Package | Min version | Used for |
|---------|-------------|----------|
| pandas | 2.0 | DataFrames, groupby, pivots |
| numpy | 1.24 | Random distributions for the synthetic data |
| matplotlib | 3.7 | All charts |
| requests | 2.31 | HTTP client for the API |

## Notes

The synthetic data uses `np.random.seed(42)` so runs are reproducible. Goal counts are calibrated to roughly match the actual La Liga average of about 2.5 goals per match.

Real-data mode caches API responses to `cache/` for an hour because the free tier of football-data.org only allows 10 requests per minute. Delete the cache folder if you want a fresh pull.

The football-data.org free tier doesn't expose possession, shots on target, or pass accuracy - those are paid features. So in real mode the analysis focuses on goals, points, form, and top scorers instead.

## License

MIT.
