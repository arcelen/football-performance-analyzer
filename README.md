# ⚽ Football Performance Analyzer

> A Python data analysis project that explores a full La Liga season to uncover what statistics actually win football matches — possession, passing, shooting, or something else entirely.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.0+-150458?logo=pandas&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3.7+-11557C?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## What This Project Does

The Football Performance Analyzer ingests a full La Liga season — either a realistic synthetic dataset of **20 teams × 38 matchdays** or live data from the [football-data.org](https://www.football-data.org/) API — and runs a complete statistical analysis on it.

It answers questions that football fans argue about endlessly:

- Does possession actually win games, or is it a myth?
- Which stat is the single best predictor of league points?
- Who has the best attack vs. the best defense in the league?
- How did the title race unfold week by week?

The pipeline has three stages:

1. **Data layer** — Either generate synthetic match data using statistical distributions calibrated to real La Liga averages, or fetch live results from the football-data.org REST API (with file-based caching to respect free-tier rate limits)
2. **Analysis layer** — Compute the league table, per-team averages, Pearson correlations between every metric and winning, recent form, and cumulative point trajectories
3. **Visualization layer** — Produce five publication-quality matplotlib charts on a custom GitHub-style dark theme

---

## Key Insights

The analysis reveals several non-obvious findings about what actually drives success in La Liga:

🎯 **Pass accuracy is the strongest predictor of points** — with a Pearson correlation of **r = 0.81**, passing quality outperforms possession as a winning indicator. Teams that string passes together accurately win more games than teams that simply hold the ball.

📊 **Possession is necessary but not sufficient** — possession correlates with winning at **r = 0.68**, which is strong but well below pass accuracy. Several mid-table teams average above 50% possession yet finish in the bottom half because they don't convert that control into chances.

⚽ **Shots on target matter as much as possession** — also correlating at **r = 0.68** with points. This shows that *efficiency in front of goal* is just as valuable as *control of the ball*. A team taking 5 accurate shots can outscore one taking 4 chaotic shots from worse positions.

🏟️ **The home advantage is significant but not decisive** — across all 380 matches, home teams win roughly **55–58% of all points**, confirming the home-advantage effect but showing it isn't an automatic win.

---

## Visualizations

All charts are rendered with a custom GitHub-inspired dark theme and saved to the `output/` directory as 150-DPI PNGs.

### 1. `1_league_table.png` — Final Standings
Horizontal bar chart of every team's final point total, with bars colored by league zone:
🟢 Champions League (top 4) · 🔵 Europa League (5th–6th) · ⚪ Mid-table · 🔴 Relegation zone (18th–20th)

### 2. `2_possession_vs_wins.png` — Does Possession Win Games?
Scatter plot with each team plotted at their `(average possession, win rate)` coordinates. A trend line and Pearson **r** coefficient overlay let you visually verify whether more possession really translates to more wins.

### 3. `3_attack_vs_defense.png` — Attack vs Defense Profile
Bubble chart with `goals conceded per game` on the x-axis, `goals scored per game` on the y-axis, and **bubble size = total season points**. Quadrant dividers split the chart into Elite / Attacking / Defensive / Struggling tiers, revealing each team's identity at a glance.

### 4. `4_season_trajectory.png` — Title Race Progression
Line chart of cumulative points per matchday for the top 5 teams across all 38 matchdays. Makes it easy to see when title contenders broke away from the pack and which teams had a strong second half.

### 5. `5_correlation_heatmap.png` — What Actually Predicts Winning?
Pearson correlation heatmap between all 8 key metrics (possession, shots, pass accuracy, goals scored, goals conceded, average rating, total points, win rate). Cells are annotated with the **r** value and color-coded red → black → green. The single most useful chart in the project for understanding which stats drive success.

> **Bonus charts:** Two extra visualizations (`6_top_scorers.png`, `7_home_vs_away.png`) are generated when running in real-data mode. The top scorers chart needs real player data from the API.

---

## Installation

**Prerequisites:** Python 3.10 or higher.

```bash
# 1. Clone the repository
git clone https://github.com/arcelen/football-performance-analyzer.git
cd football-performance-analyzer

# 2. (Recommended) Create a virtual environment
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Optional — set up real-data mode

To use real La Liga data instead of synthetic, grab a free API key:

```bash
# 1. Sign up free at https://www.football-data.org/client/register
# 2. Configure your key
cp .env.example .env
# Edit .env and paste your key after FOOTBALL_API_KEY=
```

---

## How to Run

### Synthetic mode (no API key needed)

```bash
python main.py
```

### Real La Liga data mode

```bash
python main.py --real                  # Current 2025/26 season
python main.py --real --season 2024    # Pick a specific season
```

### What you'll see

- Console output: full league table, top performers in 6 categories, correlation coefficients, recent form, and statistical insights
- 5 chart PNGs (synthetic mode) or 7 chart PNGs (real mode) in the `output/` directory

---

## Project Structure

```
football-performance-analyzer/
│
├── main.py                # Entry point: CLI argument parsing and pipeline orchestration
├── data_generator.py      # Synthetic data: 20-team round-robin schedule + realistic match stats
├── real_data.py           # REST API client for football-data.org with file-based caching
├── analyzer.py            # Pure analysis functions: standings, averages, correlations, trends
├── visualizer.py          # All matplotlib charts on a custom dark theme
│
├── requirements.txt       # Python dependencies (pandas, numpy, matplotlib, requests)
├── .env.example           # Template for the optional API key
├── .gitignore             # Excludes secrets, generated output, and Python artefacts
├── output/                # Generated charts land here (auto-created at runtime)
├── cache/                 # API response cache for the free-tier rate limit (auto-created)
└── README.md              # You are here
```

### What each module does

| File | Responsibility |
|------|---------------|
| **`main.py`** | Parses CLI flags (`--real`, `--season`), routes to synthetic or real-data pipeline, prints all console output |
| **`data_generator.py`** | Builds a double round-robin schedule via the circle algorithm, then simulates each match using Poisson/Normal distributions calibrated to real La Liga averages |
| **`real_data.py`** | Authenticated GET requests to football-data.org, response caching with 1-hour TTL, conversion of API JSON into the analyzer's DataFrame schema |
| **`analyzer.py`** | Pure functions only — no I/O, no plotting. Calculates the league table, team averages, season trends, Pearson correlation matrix, recent form, and human-readable insights |
| **`visualizer.py`** | Renders 7 chart types using matplotlib with a custom dark theme. Saves all output as 150-DPI PNGs |

---

## Technologies Used

| Technology | Version | Role |
|------------|---------|------|
| **Python** | 3.10+ | Core language |
| **pandas** | ≥ 2.0.0 | DataFrame operations, group-by aggregations, pivot tables, cumulative sums |
| **NumPy** | ≥ 1.24.0 | Random number generation, statistical distributions (Poisson, Normal), array math |
| **matplotlib** | ≥ 3.7.0 | All visualizations, custom dark theme, colormap composition |
| **requests** | ≥ 2.31.0 | HTTP client for the football-data.org REST API |

---

## Data Sources

- **Synthetic mode:** Self-contained. Match results are generated using `numpy.random` with a fixed seed (`42`) for reproducibility. Goal distributions are calibrated against real La Liga averages (~2.5 goals per match).
- **Real mode:** [football-data.org v4 API](https://www.football-data.org/documentation/api). Free tier provides 10 requests/minute, which is why responses are cached locally for one hour.

---

## License

MIT — free to use, modify, and redistribute. See [LICENSE](LICENSE) for details.

---

*Built as a portfolio project demonstrating data analysis, API integration, statistical reasoning, and clean Python architecture.*
