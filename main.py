"""
main.py
-------
Entry point for the La Liga Football Performance Analyzer.

Usage
-----
    python main.py

Output
------
  Console  -> league standings, top teams, key statistical insights
  output/  -> 5 PNG charts (created automatically)
"""

import sys
import io

# Force UTF-8 output so the console doesn't choke on special characters
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from data_generator import generate_season_data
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
    plot_league_table,
    plot_possession_vs_wins,
    plot_season_trajectory,
)

# ── Formatting helpers ────────────────────────────────────────────────────────
LINE  = "─" * 64
THICK = "═" * 64

def _header(title: str) -> None:
    print(f"\n{THICK}")
    print(f"  {title}")
    print(THICK)

def _section(title: str) -> None:
    print(f"\n{LINE}")
    print(f"  {title}")
    print(LINE)


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:

    # ── 1. Generate data ─────────────────────────────────────────────────────
    _header("🏟️   LA LIGA FOOTBALL PERFORMANCE ANALYZER")
    print("\n  Generating synthetic season data …", end="", flush=True)

    df = generate_season_data()
    n_teams    = df["team"].nunique()
    n_matchdays = df["matchday"].nunique()
    print(f" done.\n")
    print(f"  Records : {len(df):,} match entries")
    print(f"  Teams   : {n_teams}")
    print(f"  Matchdays: {n_matchdays}")

    # ── 2. Analysis ───────────────────────────────────────────────────────────
    standings  = calculate_standings(df)
    team_avgs  = calculate_team_averages(df)
    corr       = correlation_matrix(team_avgs)
    top        = get_top_teams(standings, team_avgs, n=5)
    form       = get_form(df, last_n=5)
    top5_teams = standings.head(5)["team"].tolist()
    trends     = get_season_trends(df, top5_teams)

    # ── 3. League standings ───────────────────────────────────────────────────
    _section("FINAL LEAGUE STANDINGS")
    header_row = (
        f"\n  {'Pos':<4} {'Team':<22} {'P':>3} {'W':>3} {'D':>3} {'L':>3}"
        f" {'GF':>4} {'GA':>4} {'GD':>5} {'Pts':>4}"
    )
    print(header_row)
    print("  " + "-" * 62)

    for pos, row in standings.iterrows():
        zone = (
            "🟢" if pos <= 4  else
            "🔵" if pos <= 6  else
            "🔴" if pos >= 18 else
            "  "
        )
        gd_str = f"{row['gd']:+d}"
        print(
            f"  {zone}{pos:<3} {row['team']:<22} {row['played']:>3}"
            f" {row['wins']:>3} {row['draws']:>3} {row['losses']:>3}"
            f" {row['gf']:>4} {row['ga']:>4} {gd_str:>5} {row['points']:>4}"
        )

    print("\n  🟢 Champions League  🔵 Europa League  🔴 Relegation")

    # ── 4. Top performers ─────────────────────────────────────────────────────
    _section("TOP PERFORMERS")

    categories = {
        "most_points":        ("🏆 Most Points",                    "pts"),
        "best_attack":        ("⚽ Best Attack   (avg goals scored)", "gpg"),
        "best_defense":       ("🧤 Best Defense  (avg goals conceded)","gpg"),
        "highest_possession": ("🎯 Highest Possession",              "%"),
        "best_pass_accuracy": ("📊 Best Pass Accuracy",              "%"),
        "highest_rated":      ("⭐ Highest Avg Player Rating",       "/ 10"),
    }

    for key, (label, unit) in categories.items():
        print(f"\n  {label}")
        for rank, (team, val) in enumerate(top[key][:3], 1):
            print(f"    {rank}. {team:<24}  {float(val):.2f} {unit}")

    # ── 5. Statistical insights ───────────────────────────────────────────────
    _section("STATISTICAL INSIGHTS")
    print()
    print(f"  {possession_insight(team_avgs)}")
    print(f"  {pass_accuracy_insight(team_avgs)}")
    print(f"  {shots_insight(team_avgs)}")

    # Strongest predictor
    corr_with_pts = corr["total_points"].drop("total_points").abs()
    strongest = corr_with_pts.idxmax()
    print(
        f"\n  → Strongest predictor of points:  '{strongest}'"
        f"  (r = {corr['total_points'][strongest]:.2f})"
    )

    # ── 6. Recent form ────────────────────────────────────────────────────────
    _section("RECENT FORM  (last 5 matches)")
    form_col = f"last_5_form"
    top10 = standings.head(10).merge(form, on="team")

    print(f"\n  {'Team':<24}  {'Pts':>4}  Last 5")
    print("  " + "-" * 48)
    for _, row in top10.iterrows():
        print(f"  {row['team']:<24}  {row['points']:>4}  {row[form_col]}")

    # ── 7. Season averages summary ────────────────────────────────────────────
    _section("SEASON AVERAGES  (all 20 teams)")
    g_avg = df["goals_scored"].mean()
    p_avg = df["possession"].mean()
    s_avg = df["shots_on_target"].mean()
    a_avg = df["pass_accuracy"].mean()
    r_avg = df["avg_rating"].mean()

    print(f"\n  Goals per game (per team)  : {g_avg:.2f}")
    print(f"  Avg possession             : {p_avg:.1f}%")
    print(f"  Avg shots on target        : {s_avg:.1f}")
    print(f"  Avg pass accuracy          : {a_avg:.1f}%")
    print(f"  Avg player rating          : {r_avg:.2f} / 10")
    print(f"  Total goals in the season  : {df['goals_scored'].sum()}")

    # ── 8. Generate charts ────────────────────────────────────────────────────
    _section("GENERATING CHARTS")
    print()

    plot_league_table(standings)
    plot_possession_vs_wins(team_avgs)
    plot_attack_vs_defense(team_avgs, standings)
    plot_season_trajectory(trends)
    plot_correlation_heatmap(corr)

    print(f"\n{THICK}")
    print("  ✅  Analysis complete.")
    print(f"  Charts saved to  →  output/")
    print(THICK)


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
