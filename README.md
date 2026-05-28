# ⚽ Football Performance Analyzer

A Python data analysis project that explores a full La Liga season to answer one question:
**What actually wins football matches — possession, passing, shooting, or something else?**

Supports two data modes:
- 🎲 **Synthetic mode** — generates a realistic 20-team × 38-matchday dataset offline (no API key needed)
- 🌐 **Real data mode** — pulls live La Liga results from the [football-data.org](https://www.football-data.org/) API

---

## Quick Start

### Synthetic (no setup)

```bash
git clone https://github.com/YOUR_USERNAME/football-performance-analyzer.git
cd football-performance-analyzer
pip install -r requirements.txt
python main.py
```

### Real La Liga data

```bash
# 1. Get a FREE API key (60 seconds)
#    → https://www.football-data.org/client/register

# 2. Configure
cp .env.example .env
# Edit .env and paste your key

# 3. Run
python main.py --real
python main.py --real --season 2024     # Different season
```

---

## What It Produces

### Console output
- Full 20-team league table with zone coloring (Champions League / Europa / Relegation)
- Top performers across 6 categories
- Pearson correlation coefficients between every key stat and winning
- Last-5-match form for the top 10 teams
- Season averages and home-advantage breakdown

### Charts (saved to `output/`)

| # | File | Mode | What it shows |
|---|------|------|---------------|
| 1 | `1_league_table.png` | both | Final standings — bars colored by league zone |
| 2 | `2_possession_vs_wins.png` | synthetic | Possession vs win rate scatter + trend line |
| 3 | `3_attack_vs_defense.png` | both | Goals scored vs conceded bubble chart |
| 4 | `4_season_trajectory.png` | both | Cumulative points race for the top 5 teams |
| 5 | `5_correlation_heatmap.png` | both | Pearson r heatmap — which stats predict points |
| 6 | `6_top_scorers.png` | real only | Top 15 scorers with goal + assist breakdown |
| 7 | `7_home_vs_away.png` | both | Stacked bars: home vs away points per team |

---

## Project Structure

```
football-performance-analyzer/
│
├── main.py              # Entry point — CLI flags + orchestration
│
├── data_generator.py    # Synthetic data: 20 teams × 38 matchdays, realistic stats
├── real_data.py         # Real API client: football-data.org + caching
│
├── analyzer.py          # Pure analysis functions (work with either data source)
├── visualizer.py        # All matplotlib charts (dark theme)
│
├── requirements.txt
├── .env.example         # API key template (copy to .env)
├── .gitignore
├── cache/               # API responses cached here (auto-created)
├── output/              # Charts saved here (auto-created)
└── README.md
```

---

## Data Modes Compared

| Capability | Synthetic | Real (football-data.org free tier) |
|-----------|-----------|------------------------------------|
| Match results, scores | ✓ | ✓ |
| Standings | ✓ | ✓ |
| Goals scored / conceded | ✓ | ✓ |
| Win / draw / loss | ✓ | ✓ |
| Possession % | ✓ | ✗ (paid tier only) |
| Shots on target | ✓ | ✗ (paid tier only) |
| Pass accuracy | ✓ | ✗ (paid tier only) |
| Player ratings | ✓ | ✗ (paid tier only) |
| **Top scorers list** | ✗ | ✓ |
| **Real player names** | ✗ | ✓ |
| **Live current season** | ✗ | ✓ |

This is why both modes exist — they answer different questions.

---

## Key Insights (Synthetic Mode)

From the seeded synthetic dataset:
- **Pass accuracy (r = 0.81)** is the strongest predictor of points
- **Possession (r = 0.68)** and **shots on target (r = 0.68)** are equally strong predictors
- Teams can win with low possession if they convert chances efficiently
- The correlation heatmap shows that possession, pass accuracy and shots are highly intercorrelated

## Key Insights (Real Mode)

When run with real data the analyzer will report on:
- Actual current league standings
- Top scorers and their goal/assist totals
- Home advantage as a percentage of total points
- Goal-scoring trends across the played matchdays

---

## Data Caching

Real-data API responses are cached to `cache/*.json` for 1 hour, so repeated runs don't burn through the free-tier rate limit (10 requests/minute). Delete the `cache/` folder to force a fresh fetch.

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pandas` | ≥ 2.0 | Data manipulation and aggregation |
| `numpy` | ≥ 1.24 | Statistical distributions for synthetic data |
| `matplotlib` | ≥ 3.7 | All visualizations |
| `requests` | ≥ 2.31 | API client for real-data mode |

---

## Skills Demonstrated

- **API integration** — authenticated REST calls, JSON parsing, caching, rate-limit handling
- **Data engineering** — converting two different data sources into one unified schema
- **Statistical analysis** — Pearson correlations, group-by aggregations, ranking, cumulative sums
- **Data visualization** — scatter, bubble, line, stacked-bar, and heatmap charts on a custom dark theme
- **Software architecture** — clean separation of concerns across 5 focused modules
- **CLI design** — argparse for switching between data sources and seasons
- **Configuration management** — `.env` file pattern for secrets

---

## Future Improvements

- [ ] Add xG (expected goals) using a paid stats API
- [ ] Streamlit web dashboard for interactive exploration
- [ ] Export analysis to PDF reports
- [ ] Compare seasons side-by-side
- [ ] Predict next matchday results from form

---

## License

MIT — free to use, modify, and distribute.
