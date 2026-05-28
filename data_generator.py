"""
data_generator.py
─────────────────
Generates realistic synthetic La Liga match data for 20 teams across 38 matchdays.

Each row in the returned DataFrame represents ONE team's stats for ONE match.
Total rows: 20 teams × 38 matchdays = 760 records.

Stats generated per match:
  - goals_scored / goals_conceded
  - possession (%)
  - shots_on_target
  - pass_accuracy (%)
  - avg_player_rating (mean of 11 simulated player ratings)
  - result (W / D / L) and points (3 / 1 / 0)
"""

import numpy as np
import pandas as pd

# Fixed seed → same data every run (reproducible for README screenshots)
np.random.seed(42)

# ── Team Registry ─────────────────────────────────────────────────────────────
# strength: 0–1 float representing overall squad quality.
# Higher strength → better possession, pass accuracy, shot conversion, ratings.
TEAMS: dict = {
    "Real Madrid":     {"strength": 0.92, "color": "#FEBE10"},
    "Barcelona":       {"strength": 0.88, "color": "#A50044"},
    "Atletico Madrid": {"strength": 0.84, "color": "#CB3524"},
    "Girona":          {"strength": 0.76, "color": "#CC3333"},
    "Real Sociedad":   {"strength": 0.75, "color": "#0063A6"},
    "Athletic Club":   {"strength": 0.72, "color": "#EE2523"},
    "Real Betis":      {"strength": 0.70, "color": "#00954C"},
    "Villarreal":      {"strength": 0.68, "color": "#D4AF37"},
    "Valencia":        {"strength": 0.64, "color": "#FF7900"},
    "Osasuna":         {"strength": 0.62, "color": "#C8102E"},
    "Sevilla":         {"strength": 0.61, "color": "#D71920"},
    "Rayo Vallecano":  {"strength": 0.59, "color": "#CC0000"},
    "Getafe":          {"strength": 0.57, "color": "#005CA9"},
    "Celta Vigo":      {"strength": 0.56, "color": "#6CADDF"},
    "Mallorca":        {"strength": 0.55, "color": "#CE1126"},
    "Las Palmas":      {"strength": 0.53, "color": "#DDDD00"},
    "Alaves":          {"strength": 0.51, "color": "#1B3B96"},
    "Cadiz":           {"strength": 0.49, "color": "#D4AF37"},
    "Almeria":         {"strength": 0.47, "color": "#CE1126"},
    "Granada":         {"strength": 0.44, "color": "#A50021"},
}

TEAM_COLORS    = {name: info["color"]    for name, info in TEAMS.items()}
TEAM_STRENGTHS = {name: info["strength"] for name, info in TEAMS.items()}


# ── Schedule Generator ────────────────────────────────────────────────────────

def _generate_schedule(team_names: list) -> list[list[tuple]]:
    """
    Create a full double round-robin schedule using the circle algorithm.

    Returns a list of 38 rounds.  Each round is a list of 10 (home, away) tuples.
    Every pair of teams meets exactly once at home and once away.
    """
    n = len(team_names)          # 20
    teams = list(team_names)
    mid   = n // 2               # 10 matches per round

    # ── First half (19 rounds) ────────────────────────────────────────────────
    first_half: list[list[tuple]] = []
    for _ in range(n - 1):
        round_matches = []
        for i in range(mid):
            j = n - 1 - i
            round_matches.append((teams[i], teams[j]))
        first_half.append(round_matches)
        # Rotate: keep teams[0] fixed, move teams[-1] to position 1
        teams = [teams[0]] + [teams[-1]] + teams[1:-1]

    # ── Second half (19 rounds) — reverse home/away ───────────────────────────
    second_half = [[(away, home) for home, away in rnd] for rnd in first_half]

    return first_half + second_half   # 38 rounds total


# ── Match Simulator ───────────────────────────────────────────────────────────

def _simulate_match(home_str: float, away_str: float) -> tuple[dict, dict]:
    """
    Simulate one match and return (home_stats, away_stats).

    All stats are correlated with team strength + random variance to
    produce realistic but not perfectly predictable outcomes.
    """
    HOME_ADV = 0.04   # home advantage modifier

    # ── Possession ───────────────────────────────────────────────────────────
    poss_diff = (home_str + HOME_ADV - away_str) * 22
    home_poss = float(np.clip(np.random.normal(50 + poss_diff, 5), 33, 72))
    away_poss = round(100.0 - home_poss, 1)
    home_poss = round(home_poss, 1)

    # ── Shots on target ───────────────────────────────────────────────────────
    home_shots = int(np.clip(np.random.poisson((home_str + HOME_ADV) * 7), 0, 14))
    away_shots = int(np.clip(np.random.poisson(away_str * 6),              0, 12))

    # ── Pass accuracy (%) ─────────────────────────────────────────────────────
    home_pass = float(np.clip(np.random.normal(62 + home_str * 30, 3), 58, 95))
    away_pass = float(np.clip(np.random.normal(62 + away_str * 30, 3), 58, 95))

    # ── Goals (Poisson — calibrated to ~2.5 goals/game average) ──────────────
    h_lambda = max(0.2, home_str * 1.3  + home_shots * 0.08)
    a_lambda = max(0.2, away_str * 1.05 + away_shots * 0.07)
    home_goals = int(np.random.poisson(h_lambda))
    away_goals = int(np.random.poisson(a_lambda))

    # ── Result & points ───────────────────────────────────────────────────────
    if home_goals > away_goals:
        h_res, a_res = "W", "L"
        h_pts, a_pts = 3,   0
        h_perf, a_perf = 0.6, -0.4
    elif home_goals < away_goals:
        h_res, a_res = "L", "W"
        h_pts, a_pts = 0,   3
        h_perf, a_perf = -0.4, 0.6
    else:
        h_res = a_res = "D"
        h_pts = a_pts = 1
        h_perf = a_perf = 0.0

    # ── Avg player rating ─────────────────────────────────────────────────────
    def _rating(strength: float, perf: float) -> float:
        base = 5.8 + strength * 2.2 + perf * 0.8
        return round(float(np.clip(np.random.normal(base, 0.65), 4.0, 10.0)), 2)

    home_stats = {
        "goals_scored":    home_goals,
        "goals_conceded":  away_goals,
        "possession":      home_poss,
        "shots_on_target": home_shots,
        "pass_accuracy":   round(home_pass, 1),
        "avg_rating":      _rating(home_str, h_perf),
        "result":          h_res,
        "points":          h_pts,
        "is_home":         True,
    }
    away_stats = {
        "goals_scored":    away_goals,
        "goals_conceded":  home_goals,
        "possession":      away_poss,
        "shots_on_target": away_shots,
        "pass_accuracy":   round(away_pass, 1),
        "avg_rating":      _rating(away_str, a_perf),
        "result":          a_res,
        "points":          a_pts,
        "is_home":         False,
    }
    return home_stats, away_stats


# ── Public API ────────────────────────────────────────────────────────────────

def generate_season_data() -> pd.DataFrame:
    """
    Generate a complete La Liga season as a tidy DataFrame.

    Returns
    -------
    pd.DataFrame  — 760 rows × 13 columns
        team, opponent, matchday, is_home,
        goals_scored, goals_conceded, goal_difference,
        possession, shots_on_target, pass_accuracy,
        avg_rating, result, points
    """
    team_names = list(TEAMS.keys())
    schedule   = _generate_schedule(team_names)
    records    = []

    for matchday_num, round_matches in enumerate(schedule, start=1):
        for home_team, away_team in round_matches:
            h_str = TEAM_STRENGTHS[home_team]
            a_str = TEAM_STRENGTHS[away_team]
            h_stats, a_stats = _simulate_match(h_str, a_str)

            for team, opponent, stats in [
                (home_team, away_team, h_stats),
                (away_team, home_team, a_stats),
            ]:
                records.append({
                    "team":            team,
                    "opponent":        opponent,
                    "matchday":        matchday_num,
                    "is_home":         stats["is_home"],
                    "goals_scored":    stats["goals_scored"],
                    "goals_conceded":  stats["goals_conceded"],
                    "goal_difference": stats["goals_scored"] - stats["goals_conceded"],
                    "possession":      stats["possession"],
                    "shots_on_target": stats["shots_on_target"],
                    "pass_accuracy":   stats["pass_accuracy"],
                    "avg_rating":      stats["avg_rating"],
                    "result":          stats["result"],
                    "points":          stats["points"],
                })

    df = (
        pd.DataFrame(records)
        .sort_values(["matchday", "team"])
        .reset_index(drop=True)
    )
    return df
