"""
analyzer.py
───────────
Pure analysis functions — no side effects, no printing, no plotting.
Each function takes a DataFrame and returns a new DataFrame or scalar.

Functions
─────────
  calculate_standings()      → final league table
  calculate_team_averages()  → per-team mean stats for the season
  get_season_trends()        → cumulative points per matchday (for selected teams)
  correlation_matrix()       → Pearson r between all key metrics
  get_top_teams()            → best teams by category
  get_form()                 → each team's results in last N matchdays
  possession_insight()       → plain-English interpretation of possession correlation
"""

import pandas as pd
import numpy as np


# ── League Standings ──────────────────────────────────────────────────────────

def calculate_standings(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build the final league table.

    Sort order: Points → Goal Difference → Goals For (standard football rules).
    Index is 1-based league position.
    """
    standings = (
        df.groupby("team")
        .agg(
            played = ("matchday",        "count"),
            wins   = ("result",          lambda x: (x == "W").sum()),
            draws  = ("result",          lambda x: (x == "D").sum()),
            losses = ("result",          lambda x: (x == "L").sum()),
            points = ("points",          "sum"),
            gf     = ("goals_scored",    "sum"),
            ga     = ("goals_conceded",  "sum"),
            gd     = ("goal_difference", "sum"),
        )
        .reset_index()
        .sort_values(["points", "gd", "gf"], ascending=False)
        .reset_index(drop=True)
    )
    standings.index     = standings.index + 1   # 1 = champion
    standings.index.name = "pos"
    return standings


# ── Team Averages ─────────────────────────────────────────────────────────────

def calculate_team_averages(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate per-match averages for every team.

    Works with both synthetic data (full stats) and real-API data
    (only goals + results available). Columns that don't exist
    in the input simply won't appear in the output.
    """
    base_aggs = {
        "avg_goals_scored":   ("goals_scored",   "mean"),
        "avg_goals_conceded": ("goals_conceded", "mean"),
        "total_points":       ("points",         "sum"),
        "win_rate":           ("result",         lambda x: round((x == "W").mean() * 100, 1)),
    }
    # Optional stat columns — only included if present in the dataframe
    optional = {
        "avg_possession":    ("possession",      "mean"),
        "avg_shots":         ("shots_on_target", "mean"),
        "avg_pass_accuracy": ("pass_accuracy",   "mean"),
        "avg_rating":        ("avg_rating",      "mean"),
    }
    aggs = {**base_aggs}
    for out_col, (src_col, op) in optional.items():
        if src_col in df.columns:
            aggs[out_col] = (src_col, op)

    avgs = df.groupby("team").agg(**aggs).reset_index().round(2)
    return avgs


# ── Season Trends ─────────────────────────────────────────────────────────────

def get_season_trends(df: pd.DataFrame, teams: list[str]) -> pd.DataFrame:
    """
    Cumulative points over 38 matchdays for a given list of teams.

    Returns a wide DataFrame:
        index   = matchday (1–38)
        columns = team names
        values  = cumulative points at that matchday
    """
    subset = (
        df[df["team"].isin(teams)]
        .sort_values(["team", "matchday"])
        .copy()
    )
    subset["cumulative_points"] = subset.groupby("team")["points"].cumsum()

    pivot = subset.pivot(
        index="matchday", columns="team", values="cumulative_points"
    )
    return pivot


# ── Correlation Matrix ────────────────────────────────────────────────────────

def correlation_matrix(team_avgs: pd.DataFrame) -> pd.DataFrame:
    """
    Pearson correlation matrix for all available numeric metrics.
    Only includes columns that are actually present (so it works with
    both synthetic and real-API data).
    """
    preferred = [
        "avg_possession",
        "avg_shots",
        "avg_pass_accuracy",
        "avg_goals_scored",
        "avg_goals_conceded",
        "avg_rating",
        "total_points",
        "win_rate",
    ]
    cols = [c for c in preferred if c in team_avgs.columns]
    return team_avgs[cols].corr().round(2)


# ── Top Teams ─────────────────────────────────────────────────────────────────

def get_top_teams(standings: pd.DataFrame, team_avgs: pd.DataFrame, n: int = 5) -> dict:
    """
    Rank teams across six different performance categories.

    Returns
    -------
    dict  — category_key → list of [team, value] pairs (top n)
    """
    return {
        "most_points": (
            standings.head(n)[["team", "points"]].values.tolist()
        ),
        "best_attack": (
            team_avgs.nlargest(n, "avg_goals_scored")[["team", "avg_goals_scored"]].values.tolist()
        ),
        "best_defense": (
            team_avgs.nsmallest(n, "avg_goals_conceded")[["team", "avg_goals_conceded"]].values.tolist()
        ),
        "highest_possession": (
            team_avgs.nlargest(n, "avg_possession")[["team", "avg_possession"]].values.tolist()
        ),
        "best_pass_accuracy": (
            team_avgs.nlargest(n, "avg_pass_accuracy")[["team", "avg_pass_accuracy"]].values.tolist()
        ),
        "highest_rated": (
            team_avgs.nlargest(n, "avg_rating")[["team", "avg_rating"]].values.tolist()
        ),
    }


# ── Recent Form ───────────────────────────────────────────────────────────────

def get_form(df: pd.DataFrame, last_n: int = 5) -> pd.DataFrame:
    """
    Each team's results for their last N matches (most recent first).

    Returns a DataFrame with columns: team | last_N_form
    Example form string: 'W W D L W'
    """
    def _team_form(group: pd.DataFrame) -> str:
        recent = group.nlargest(last_n, "matchday")["result"].tolist()
        return " ".join(recent)

    form_df = (
        df.groupby("team")
        .apply(_team_form, include_groups=False)
        .reset_index()
    )
    form_df.columns = ["team", f"last_{last_n}_form"]
    return form_df


# ── Key Insight: Possession ───────────────────────────────────────────────────

def possession_insight(team_avgs: pd.DataFrame) -> str:
    """
    Calculate the correlation between possession and win rate, then
    return a plain-English interpretation suitable for printing or a README.
    """
    r = team_avgs["avg_possession"].corr(team_avgs["win_rate"])

    if r > 0.65:
        verdict = "Possession is a STRONG predictor of success this season."
    elif r > 0.35:
        verdict = "Possession has a MODERATE link to winning — useful but not decisive."
    elif r > 0.0:
        verdict = "Possession has only a WEAK link to winning."
    else:
        verdict = "Possession does NOT predict winning — other factors dominate."

    return (
        f"Possession vs Win Rate  →  r = {r:.2f}\n"
        f"  Verdict: {verdict}"
    )


# ── Extra: pass accuracy insight ──────────────────────────────────────────────

def pass_accuracy_insight(team_avgs: pd.DataFrame) -> str:
    """Correlation between pass accuracy and total points."""
    r = team_avgs["avg_pass_accuracy"].corr(team_avgs["total_points"])
    return f"Pass Accuracy vs Points  →  r = {r:.2f}"


def shots_insight(team_avgs: pd.DataFrame) -> str:
    """Correlation between shots on target and total points."""
    r = team_avgs["avg_shots"].corr(team_avgs["total_points"])
    return f"Shots on Target vs Points →  r = {r:.2f}"
