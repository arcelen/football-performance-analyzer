"""
visualizer.py
─────────────
Generates 5 publication-quality dark-themed charts and saves them to output/.

Charts
──────
  1. league_table.png        — Final standings (horizontal bar, zone-colored)
  2. possession_vs_wins.png  — Scatter: avg possession vs win rate + trend line
  3. attack_vs_defense.png   — Bubble: goals scored vs conceded (size = points)
  4. season_trajectory.png   — Line: cumulative points race (top 5 teams)
  5. correlation_heatmap.png — Heatmap: Pearson r between all key metrics
"""

import os

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from data_generator import TEAM_COLORS

# ── Output directory ──────────────────────────────────────────────────────────
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Global dark theme ─────────────────────────────────────────────────────────
DARK_BG   = "#0D1117"
PANEL_BG  = "#161B22"
BORDER    = "#30363D"
TEXT_PRI  = "#E6EDF3"
TEXT_SEC  = "#8B949E"
GRID_COL  = "#21262D"

plt.rcParams.update({
    "figure.facecolor": DARK_BG,
    "axes.facecolor":   PANEL_BG,
    "axes.edgecolor":   BORDER,
    "text.color":       TEXT_PRI,
    "axes.labelcolor":  TEXT_PRI,
    "xtick.color":      TEXT_SEC,
    "ytick.color":      TEXT_SEC,
    "grid.color":       GRID_COL,
    "grid.linestyle":   "--",
    "grid.alpha":       0.6,
    "legend.facecolor": "#21262D",
    "legend.edgecolor": BORDER,
    "font.size":        10,
})

# ── Accent colors ─────────────────────────────────────────────────────────────
GREEN  = "#3FB950"   # Champions League
BLUE   = "#1F6FEB"   # Europa League
GREY   = "#6E7681"   # Mid-table
RED    = "#DA3633"   # Relegation
TEAL   = "#39D353"
ORANGE = "#FFA657"
PURPLE = "#BC8CFF"
PINK   = "#F78166"


# ── Helper: save figure ───────────────────────────────────────────────────────
def _save(fig: plt.Figure, filename: str) -> None:
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓  {filename}")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 1 — Final League Table
# ═══════════════════════════════════════════════════════════════════════════════

def plot_league_table(standings: pd.DataFrame) -> None:
    """
    Horizontal bar chart of final points per team.
    Bars are colored by league zone:
        Green  → Champions League (top 4)
        Blue   → Europa League (5th–6th)
        Grey   → mid-table
        Red    → relegation (18th–20th)
    """
    fig, ax = plt.subplots(figsize=(13, 9))
    fig.patch.set_facecolor(DARK_BG)

    teams  = standings["team"].tolist()
    points = standings["points"].tolist()
    n      = len(teams)

    def _zone_color(pos: int) -> str:
        if pos <= 4:   return GREEN
        if pos <= 6:   return BLUE
        if pos >= 18:  return RED
        return GREY

    bar_colors = [_zone_color(i + 1) for i in range(n)]

    bars = ax.barh(
        range(n), points,
        color=bar_colors, height=0.68,
        edgecolor="none", alpha=0.88,
    )
    ax.invert_yaxis()

    # Y-axis: position + name
    ax.set_yticks(range(n))
    ax.set_yticklabels(
        [f"{i+1:>2}.  {t}" for i, t in enumerate(teams)],
        fontsize=9.5, fontfamily="monospace",
    )

    # Points labels at end of each bar
    for i, (bar, pts) in enumerate(zip(bars, points)):
        ax.text(
            pts + 0.6, i, str(pts),
            va="center", fontsize=9, color=TEXT_PRI, fontweight="bold",
        )

    # Zone legend
    legend_patches = [
        mpatches.Patch(color=GREEN, label="Champions League (Top 4)"),
        mpatches.Patch(color=BLUE,  label="Europa League (5th – 6th)"),
        mpatches.Patch(color=GREY,  label="Mid-table (7th – 17th)"),
        mpatches.Patch(color=RED,   label="Relegation Zone (18th – 20th)"),
    ]
    ax.legend(
        handles=legend_patches, loc="lower right",
        fontsize=8.5, framealpha=0.3,
    )

    ax.set_xlabel("Points", fontsize=11, labelpad=8)
    ax.set_title(
        "La Liga 2023/24  ·  Final Standings",
        fontsize=15, fontweight="bold", pad=14, color=TEXT_PRI,
    )
    ax.set_xlim(0, max(points) + 10)
    ax.grid(axis="x", alpha=0.4)
    ax.tick_params(left=False)

    plt.tight_layout()
    _save(fig, "1_league_table.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 2 — Possession vs Win Rate
# ═══════════════════════════════════════════════════════════════════════════════

def plot_possession_vs_wins(team_avgs: pd.DataFrame) -> None:
    """
    Scatter plot: average possession (x) vs win rate % (y).
    Color = win rate.  Trend line + correlation coefficient included.
    Answers the question: Does possession win games?
    """
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor(DARK_BG)

    x = team_avgs["avg_possession"].values
    y = team_avgs["win_rate"].values

    sc = ax.scatter(
        x, y,
        c=y, cmap="RdYlGn", vmin=y.min() - 5, vmax=y.max() + 5,
        s=130, edgecolors=BORDER, linewidths=0.6, zorder=5, alpha=0.92,
    )

    # Team name annotations (first word only to save space)
    for _, row in team_avgs.iterrows():
        ax.annotate(
            row["team"].split()[0],
            (row["avg_possession"], row["win_rate"]),
            textcoords="offset points", xytext=(7, 3),
            fontsize=7.5, color=TEXT_SEC,
        )

    # Trend line (linear regression)
    z  = np.polyfit(x, y, 1)
    p  = np.poly1d(z)
    xs = np.linspace(x.min() - 1, x.max() + 1, 300)
    ax.plot(xs, p(xs), "--", color=PINK, lw=1.8, alpha=0.85, label="Trend line")

    # Correlation coefficient badge
    r = np.corrcoef(x, y)[0, 1]
    ax.text(
        0.04, 0.94, f"r = {r:.2f}",
        transform=ax.transAxes, fontsize=13, fontweight="bold",
        color=PINK,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#21262D", alpha=0.7),
    )

    cbar = plt.colorbar(sc, ax=ax, pad=0.02, fraction=0.035)
    cbar.set_label("Win Rate (%)", color=TEXT_SEC, fontsize=9)
    cbar.ax.yaxis.set_tick_params(color=TEXT_SEC)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_SEC)

    ax.set_xlabel("Average Possession (%)", fontsize=11, labelpad=8)
    ax.set_ylabel("Win Rate (%)", fontsize=11, labelpad=8)
    ax.set_title(
        "Does Possession Win Games?\n"
        "Average Possession vs Win Rate  (each dot = 1 team)",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.4)

    plt.tight_layout()
    _save(fig, "2_possession_vs_wins.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 3 — Attack vs Defense Bubble Chart
# ═══════════════════════════════════════════════════════════════════════════════

def plot_attack_vs_defense(
    team_avgs: pd.DataFrame, standings: pd.DataFrame
) -> None:
    """
    Bubble chart:
        x-axis  = avg goals conceded per game (defence — lower is better)
        y-axis  = avg goals scored per game   (attack  — higher is better)
        bubble  = total season points
        color   = total season points (plasma colormap)

    Quadrant lines divide the chart into 4 zones.
    """
    fig, ax = plt.subplots(figsize=(13, 8))
    fig.patch.set_facecolor(DARK_BG)

    merged = team_avgs.merge(standings[["team", "points"]], on="team")

    sc = ax.scatter(
        merged["avg_goals_conceded"],
        merged["avg_goals_scored"],
        s=merged["points"] * 4.5,
        c=merged["points"],
        cmap="plasma",
        alpha=0.85,
        edgecolors="white",
        linewidths=0.4,
        zorder=5,
    )

    for _, row in merged.iterrows():
        ax.annotate(
            row["team"].split()[0],
            (row["avg_goals_conceded"], row["avg_goals_scored"]),
            textcoords="offset points", xytext=(6, 4),
            fontsize=8, color=TEXT_PRI,
        )

    # Quadrant dividers at dataset means
    mx = merged["avg_goals_conceded"].mean()
    my = merged["avg_goals_scored"].mean()
    ax.axvline(mx, color=BORDER, lw=1.2, linestyle="--", alpha=0.8)
    ax.axhline(my, color=BORDER, lw=1.2, linestyle="--", alpha=0.8)

    # Quadrant labels
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    ax.text(xlim[0] + 0.02, ylim[1] - 0.05,
            "★ Elite\n(Score more, concede less)",
            fontsize=8.5, color=GREEN, style="italic", va="top")
    ax.text(xlim[1] - 0.02, ylim[0] + 0.02,
            "Struggling\n(Score less, concede more)",
            fontsize=8.5, color=RED, style="italic", ha="right")

    cbar = plt.colorbar(sc, ax=ax, pad=0.02, fraction=0.035)
    cbar.set_label("Total Points", color=TEXT_SEC, fontsize=9)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_SEC)

    ax.set_xlabel("Avg Goals Conceded per Game  (lower = better defence)", fontsize=11, labelpad=8)
    ax.set_ylabel("Avg Goals Scored per Game  (higher = better attack)", fontsize=11, labelpad=8)
    ax.set_title(
        "Attack vs Defense Profile\n"
        "Bubble size and color = Total Points",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.grid(True, alpha=0.35)

    plt.tight_layout()
    _save(fig, "3_attack_vs_defense.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 4 — Season Trajectory (Title Race)
# ═══════════════════════════════════════════════════════════════════════════════

def plot_season_trajectory(trends: pd.DataFrame) -> None:
    """
    Line chart: cumulative points over 38 matchdays for the top 5 teams.
    Shows how the title race unfolded week by week.
    """
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.patch.set_facecolor(DARK_BG)

    palette = [PINK, "#79C0FF", GREEN, ORANGE, PURPLE]

    for i, team in enumerate(trends.columns):
        color = palette[i % len(palette)]
        series = trends[team]

        ax.plot(
            trends.index, series,
            lw=2.5, color=color, label=team,
            marker="o", markersize=3, markevery=5,
        )
        # End-of-season label
        ax.annotate(
            f"{team}  ({int(series.iloc[-1])} pts)",
            (trends.index[-1], series.iloc[-1]),
            textcoords="offset points", xytext=(6, 0),
            fontsize=8.5, color=color, va="center", fontweight="bold",
        )

    ax.set_xlabel("Matchday", fontsize=11, labelpad=8)
    ax.set_ylabel("Cumulative Points", fontsize=11, labelpad=8)
    ax.set_title(
        "Title Race  ·  Points Progression Over the Season\n"
        "(Top 5 teams after 38 matchdays)",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.set_xlim(1, 44)          # extra right margin for end labels
    ax.set_xticks(range(1, 39, 4))
    ax.legend(loc="upper left", fontsize=9, framealpha=0.3)
    ax.grid(True, alpha=0.4)

    plt.tight_layout()
    _save(fig, "4_season_trajectory.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 5 — Correlation Heatmap
# ═══════════════════════════════════════════════════════════════════════════════

def plot_correlation_heatmap(corr: pd.DataFrame) -> None:
    """
    Annotated heatmap of Pearson correlations between all key metrics.

    Red   → strong negative correlation
    Black → no correlation
    Green → strong positive correlation

    Answers: which stats ACTUALLY predict points / win rate?
    """
    fig, ax = plt.subplots(figsize=(11, 9))
    fig.patch.set_facecolor(DARK_BG)

    cmap = LinearSegmentedColormap.from_list(
        "rg_dark", [RED, PANEL_BG, GREEN], N=256
    )
    im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1, aspect="auto")

    # Pretty labels — derived from the actual column names in `corr`
    PRETTY = {
        "avg_possession":     "Possession",
        "avg_shots":          "Shots",
        "avg_pass_accuracy":  "Pass Acc.",
        "avg_goals_scored":   "Goals Scored",
        "avg_goals_conceded": "Goals Conceded",
        "avg_rating":         "Avg Rating",
        "total_points":       "Total Points",
        "win_rate":           "Win Rate",
    }
    labels = [PRETTY.get(c, c) for c in corr.columns]

    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=9.5)
    ax.set_yticklabels(labels, fontsize=9.5)

    # Cell value annotations
    for i in range(len(labels)):
        for j in range(len(labels)):
            val   = corr.values[i, j]
            color = TEXT_PRI if abs(val) > 0.35 else TEXT_SEC
            bold  = "bold" if abs(val) > 0.6 else "normal"
            ax.text(
                j, i, f"{val:.2f}",
                ha="center", va="center",
                fontsize=8.5, color=color, fontweight=bold,
            )

    cbar = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.04)
    cbar.set_label("Pearson r", color=TEXT_SEC, fontsize=9)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_SEC)

    ax.set_title(
        "Performance Metrics  ·  Correlation Matrix\n"
        "What statistics actually predict winning?",
        fontsize=13, fontweight="bold", pad=16,
    )

    plt.tight_layout()
    _save(fig, "5_correlation_heatmap.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 6 — Top Scorers (REAL DATA ONLY)
# ═══════════════════════════════════════════════════════════════════════════════

def plot_top_scorers(scorers: pd.DataFrame) -> None:
    """Horizontal bar chart of the league's top scorers (real data only)."""
    if scorers.empty:
        print("  ⚠  No scorer data — skipping chart 6")
        return

    fig, ax = plt.subplots(figsize=(13, 8))
    fig.patch.set_facecolor(DARK_BG)

    scorers = scorers.sort_values("goals", ascending=True).tail(15)

    bars = ax.barh(
        range(len(scorers)),
        scorers["goals"],
        color=PINK, alpha=0.85, edgecolor="none", height=0.7,
    )
    # Stacked: assists on top of goals in a different shade
    if "assists" in scorers.columns:
        ax.barh(
            range(len(scorers)),
            scorers["assists"],
            left=scorers["goals"],
            color="#79C0FF", alpha=0.7, edgecolor="none", height=0.7,
            label="Assists",
        )

    # Y-axis: "Player (Team)"
    labels = [f"{p}  ({t})" for p, t in zip(scorers["player"], scorers["team"])]
    ax.set_yticks(range(len(scorers)))
    ax.set_yticklabels(labels, fontsize=9.5)

    # Goal count at end of each bar
    for i, (g, a) in enumerate(zip(scorers["goals"], scorers["assists"])):
        ax.text(g + a + 0.3, i, f"{int(g)}G + {int(a)}A",
                va="center", fontsize=8.5, color=TEXT_PRI, fontweight="bold")

    legend_patches = [
        mpatches.Patch(color=PINK,      label="Goals"),
        mpatches.Patch(color="#79C0FF", label="Assists"),
    ]
    ax.legend(handles=legend_patches, loc="lower right", fontsize=9, framealpha=0.3)

    ax.set_xlabel("Goals + Assists", fontsize=11, labelpad=8)
    ax.set_title(
        "La Liga Top Scorers\n(Goals contribution by player)",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.grid(axis="x", alpha=0.4)
    ax.tick_params(left=False)

    plt.tight_layout()
    _save(fig, "6_top_scorers.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Chart 7 — Home vs Away Performance (works with any data)
# ═══════════════════════════════════════════════════════════════════════════════

def plot_home_vs_away(df: pd.DataFrame) -> None:
    """
    Per-team comparison of points won at home vs away.
    A grouped bar chart — reveals which teams are 'home fortresses'.
    """
    grouped = df.groupby(["team", "is_home"])["points"].sum().unstack(fill_value=0)
    grouped.columns = ["Away", "Home"] if False in grouped.columns else grouped.columns
    grouped = grouped.rename(columns={True: "Home", False: "Away"})
    grouped["total"] = grouped["Home"] + grouped["Away"]
    grouped = grouped.sort_values("total", ascending=True)

    fig, ax = plt.subplots(figsize=(13, 9))
    fig.patch.set_facecolor(DARK_BG)

    y = range(len(grouped))
    ax.barh(y, grouped["Home"], color=GREEN, alpha=0.85, height=0.7, label="Home points")
    ax.barh(y, grouped["Away"], left=grouped["Home"],
            color=BLUE,  alpha=0.85, height=0.7, label="Away points")

    ax.set_yticks(y)
    ax.set_yticklabels(grouped.index, fontsize=9.5)

    # Totals at end of bar
    for i, total in enumerate(grouped["total"]):
        ax.text(total + 0.5, i, str(int(total)),
                va="center", fontsize=9, color=TEXT_PRI, fontweight="bold")

    ax.set_xlabel("Points", fontsize=11, labelpad=8)
    ax.set_title(
        "Home vs Away Points\n(Who builds fortresses, who travels well?)",
        fontsize=13, fontweight="bold", pad=14,
    )
    ax.legend(loc="lower right", fontsize=9, framealpha=0.3)
    ax.grid(axis="x", alpha=0.4)
    ax.tick_params(left=False)

    plt.tight_layout()
    _save(fig, "7_home_vs_away.png")
