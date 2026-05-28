"""
main.py
-------
Entry point for the La Liga Football Performance Analyzer.

Usage
-----
    python main.py                # Synthetic mode (no API key needed)
    python main.py --real         # Real data from football-data.org (needs API key)
    python main.py --real --season 2024   # Pick a different season year

Output
------
  Console  -> league standings, top performers, statistical insights
  output/  -> 5 charts (synthetic) or 6 charts (real, includes top scorers)
"""

import argparse
import io
import sys

# Force UTF-8 console output so emojis/box-drawing don't crash on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from analyzer import (
    calculate_standings,
    calculate_team_averages,
    correlation_matrix,
    get_form,
    get_season_trends,
    get_top_teams,
    pass_accuracy_insight,
    possession_insight,
    shots_insight,
)
from visualizer import (
    plot_attack_vs_defense,
    plot_correlation_heatmap,
    plot_home_vs_away,
    plot_league_table,
    plot_possession_vs_wins,
    plot_season_trajectory,
    plot_top_scorers,
)

# ── Formatting helpers ────────────────────────────────────────────────────────
LINE  = "─" * 64
THICK = "═" * 64

def _header(title: str) -> None:
    print(f"\n{THICK}\n  {title}\n{THICK}")

def _section(title: str) -> None:
    print(f"\n{LINE}\n  {title}\n{LINE}")


# ── Print helpers (shared between modes) ──────────────────────────────────────

def print_standings(standings) -> None:
    _section("LEAGUE STANDINGS")
    print(
        f"\n  {'Pos':<4} {'Team':<24} {'P':>3} {'W':>3} {'D':>3} {'L':>3}"
        f" {'GF':>4} {'GA':>4} {'GD':>5} {'Pts':>4}"
    )
    print("  " + "-" * 64)
    for pos, row in standings.iterrows():
        zone = ("🟢" if pos <= 4  else
                "🔵" if pos <= 6  else
                "🔴" if pos >= 18 else "  ")
        gd_str = f"{row['gd']:+d}"
        print(
            f"  {zone}{pos:<3} {row['team']:<24} {row['played']:>3}"
            f" {row['wins']:>3} {row['draws']:>3} {row['losses']:>3}"
            f" {row['gf']:>4} {row['ga']:>4} {gd_str:>5} {row['points']:>4}"
        )
    print("\n  🟢 Champions League  🔵 Europa League  🔴 Relegation")


def print_recent_form(standings, form, top_n: int = 10) -> None:
    _section(f"RECENT FORM  (last 5 matches)")
    form_col = "last_5_form"
    top = standings.head(top_n).merge(form, on="team")
    print(f"\n  {'Team':<24}  {'Pts':>4}  Last 5")
    print("  " + "-" * 48)
    for _, row in top.iterrows():
        print(f"  {row['team']:<24}  {row['points']:>4}  {row[form_col]}")


# ═══════════════════════════════════════════════════════════════════════════════
# SYNTHETIC MODE
# ═══════════════════════════════════════════════════════════════════════════════

def run_synthetic() -> None:
    from data_generator import generate_season_data

    _header("🏟️   LA LIGA ANALYZER  ·  SYNTHETIC MODE")
    print("\n  Generating synthetic season data ...", end="", flush=True)
    df = generate_season_data()
    print(f" done.\n  {len(df):,} match records  ·  {df['team'].nunique()} teams"
          f"  ·  {df['matchday'].nunique()} matchdays")

    standings  = calculate_standings(df)
    team_avgs  = calculate_team_averages(df)
    corr       = correlation_matrix(team_avgs)
    top        = get_top_teams(standings, team_avgs, n=5)
    form       = get_form(df, last_n=5)
    top5_teams = standings.head(5)["team"].tolist()
    trends     = get_season_trends(df, top5_teams)

    print_standings(standings)

    # ── Top performers ────────────────────────────────────────────────────────
    _section("TOP PERFORMERS")
    categories = {
        "most_points":        ("🏆 Most Points",                       "pts"),
        "best_attack":        ("⚽ Best Attack  (avg goals scored)",   "gpg"),
        "best_defense":       ("🧤 Best Defense (avg goals conceded)", "gpg"),
        "highest_possession": ("🎯 Highest Possession",                "%"),
        "best_pass_accuracy": ("📊 Best Pass Accuracy",                "%"),
        "highest_rated":      ("⭐ Highest Avg Player Rating",         "/10"),
    }
    for key, (label, unit) in categories.items():
        print(f"\n  {label}")
        for rank, (team, val) in enumerate(top[key][:3], 1):
            print(f"    {rank}. {team:<24}  {float(val):.2f} {unit}")

    # ── Statistical insights ──────────────────────────────────────────────────
    _section("STATISTICAL INSIGHTS")
    print(f"\n  {possession_insight(team_avgs)}")
    print(f"  {pass_accuracy_insight(team_avgs)}")
    print(f"  {shots_insight(team_avgs)}")

    print_recent_form(standings, form)

    # ── Charts ────────────────────────────────────────────────────────────────
    _section("GENERATING CHARTS")
    print()
    plot_league_table(standings)
    plot_possession_vs_wins(team_avgs)
    plot_attack_vs_defense(team_avgs, standings)
    plot_season_trajectory(trends)
    plot_correlation_heatmap(corr)
    plot_home_vs_away(df)


# ═══════════════════════════════════════════════════════════════════════════════
# REAL DATA MODE
# ═══════════════════════════════════════════════════════════════════════════════

def run_real(season: int) -> None:
    from real_data import load_real_season

    _header(f"🏟️   LA LIGA ANALYZER  ·  REAL DATA MODE  ·  {season}/{(season+1)%100:02d}")

    try:
        df, scorers = load_real_season(season)
    except RuntimeError as e:
        print(str(e))
        sys.exit(1)

    if df.empty:
        print("\n  ⚠  No finished matches in the API response yet.")
        sys.exit(0)

    standings = calculate_standings(df)
    team_avgs = calculate_team_averages(df)
    corr      = correlation_matrix(team_avgs)
    form      = get_form(df, last_n=5)
    top5      = standings.head(5)["team"].tolist()
    trends    = get_season_trends(df, top5)

    print_standings(standings)

    # ── Top scorers (REAL-DATA EXCLUSIVE) ─────────────────────────────────────
    _section("TOP SCORERS")
    print()
    for i, row in scorers.head(10).iterrows():
        print(f"  {i+1:>2}. {row['player']:<24}  ({row['team']:<18}) "
              f"  {int(row['goals']):>2} goals  +  {int(row['assists'])} assists")

    # ── Insights derived from real data ───────────────────────────────────────
    _section("KEY INSIGHTS")
    home_pts = df[df["is_home"]]["points"].sum()
    away_pts = df[~df["is_home"]]["points"].sum()
    total = home_pts + away_pts
    print(f"\n  Home advantage: {home_pts}/{total} points ({home_pts/total*100:.1f}%) "
          f"won by home teams")

    avg_goals_per_match = df["goals_scored"].mean() * 2  # both teams summed = match total / matches
    # Actually: each row is one team's goals, so mean already = avg goals scored per team per match
    print(f"  Average goals per match: {df['goals_scored'].mean() + df['goals_conceded'].mean():.2f}")
    print(f"  Total goals so far:      {df['goals_scored'].sum()}")
    print(f"  Total matches played:    {len(df) // 2}")

    print_recent_form(standings, form)

    # ── Charts ────────────────────────────────────────────────────────────────
    _section("GENERATING CHARTS")
    print()
    plot_league_table(standings)
    plot_attack_vs_defense(team_avgs, standings)
    plot_season_trajectory(trends)
    plot_correlation_heatmap(corr)
    plot_top_scorers(scorers)
    plot_home_vs_away(df)


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        description="La Liga Football Performance Analyzer",
    )
    parser.add_argument(
        "--real", action="store_true",
        help="Use real data from football-data.org API (requires FOOTBALL_API_KEY)",
    )
    parser.add_argument(
        "--season", type=int, default=2025,
        help="Season start year for real data mode (default: 2025 → 2025/26 season)",
    )
    args = parser.parse_args()

    if args.real:
        run_real(season=args.season)
    else:
        run_synthetic()

    print(f"\n{THICK}\n  ✅  Analysis complete.  Charts saved to → output/\n{THICK}")


if __name__ == "__main__":
    main()
