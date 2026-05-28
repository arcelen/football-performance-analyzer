# ⚽ Football Performance Analyzer

A Python data analysis project that digs into a full La Liga season to answer one question:
**What actually wins football matches — possession, passing, shooting, or something else?**

Generates a realistic synthetic 20-team × 38-matchday dataset, runs statistical analysis, and produces 5 publication-quality dark-themed visualizations.

---

## What It Produces

### Console Output
- Full 20-team league table with zone coloring (Champions League / Europa / Relegation)
- Top performers across 6 categories (attack, defense, possession, passing, ratings, points)
- Pearson correlation coefficients between every key stat and winning
- Last-5-match form for all teams
- Season-wide averages (goals/game, possession, pass accuracy, etc.)

### 5 Charts (saved to `output/`)

| # | File | What it shows |
|---|------|---------------|
| 1 | `1_league_table.png` | Final standings — horizontal bars colored by zone |
| 2 | `2_possession_vs_wins.png` | Possession vs win rate scatter with trend line |
| 3 | `3_attack_vs_defense.png` | Goals scored vs conceded bubble chart (bubble = points) |
| 4 | `4_season_trajectory.png` | Cumulative points race — top 5 teams across 38 matchdays |
| 5 | `5_correlation_heatmap.png` | Pearson r heatmap — which stats predict points? |

---

## Key Insights This Analysis Reveals

- **Pass accuracy (r = 0.81)** is the strongest predictor of points — more than possession
- **Possession (r = 0.68)** is a strong predictor but not the full story
- **Shots on target (r = 0.68)** correlates equally well with possession
- Teams can win with low possession if they are efficient in front of goal
- The correlation heatmap shows which stats are redundant and which are independent signals

---

## Project Structure

```
football-performance-analyzer/
│
├── main.py              # Entry point — orchestrates everything, prints to console
├── data_generator.py    # Synthetic data: 20 teams, 38 matchdays, realistic stats
├── analyzer.py          # Pure analysis functions (standings, correlations, trends)
├── visualizer.py        # 5 dark-themed matplotlib charts → saved to output/
│
├── requirements.txt     # Python dependencies
├── output/              # Auto-created — all charts land here
└── README.md
```

---

## Data Model

Each row represents **one team's stats for one match** (760 rows total = 20 × 38).

| Column | Type | Description |
|--------|------|-------------|
| `team` | str | Team name |
| `opponent` | str | Opponent team |
| `matchday` | int | 1 – 38 |
| `is_home` | bool | Home or away fixture |
| `goals_scored` | int | Goals scored in this match |
| `goals_conceded` | int | Goals conceded |
| `goal_difference` | int | goals_scored − goals_conceded |
| `possession` | float | Possession % (30–72) |
| `shots_on_target` | int | Shots on target (0–14) |
| `pass_accuracy` | float | Pass accuracy % (58–95) |
| `avg_rating` | float | Average player rating (4.0–10.0) |
| `result` | str | W / D / L |
| `points` | int | 3 / 1 / 0 |

### How the data is generated

- 20 La Liga teams each have a `strength` rating (0.44 – 0.92)
- A full double round-robin schedule is created (circle algorithm) — every pair plays home and away
- Per match: possession, shots, pass accuracy, and goals are simulated using Poisson / Normal distributions **correlated with team strength**, plus random variance
- Goals calibrated to a ~2.2 goals/game average (realistic for La Liga)
- `np.random.seed(42)` ensures reproducible results

---

## Installation

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/football-performance-analyzer.git
cd football-performance-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
python main.py
```

**Requirements:** Python 3.10+, pandas, numpy, matplotlib

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pandas` | ≥ 2.0 | Data manipulation and aggregation |
| `numpy` | ≥ 1.24 | Statistical distributions, random generation |
| `matplotlib` | ≥ 3.7 | All 5 visualizations |

---

## Skills Demonstrated

- **Data generation** — realistic synthetic datasets using statistical distributions
- **Data analysis** — groupby aggregations, Pearson correlation, ranking, cumulative sums
- **Data visualization** — scatter plots, bubble charts, heatmaps, line charts, bar charts
- **Modular Python** — clean separation of concerns across 4 focused modules
- **Football domain knowledge** — realistic simulation of match stats and league structure

---

## Future Improvements

- [ ] Scrape real La Liga data using the football-data.org API
- [ ] Add xG (expected goals) metric
- [ ] Interactive charts with Plotly
- [ ] Player-level breakdown (not just team averages)
- [ ] Streamlit dashboard for web-based exploration

---

## License

MIT — free to use, modify, and distribute.
