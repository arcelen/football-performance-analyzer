"""
real_data.py
------------
Fetches real La Liga data from football-data.org and converts it into the
same DataFrame format used by the synthetic generator (minus the stats the
free API doesn't expose: possession, shots on target, pass accuracy).

Setup
-----
1. Sign up for a FREE API key at:  https://www.football-data.org/client/register
2. Copy .env.example to .env and paste your key there:
       FOOTBALL_API_KEY=your_key_here

Cache
-----
API responses are cached to cache/ for 1 hour to stay within the free
rate limit (10 requests / minute).
"""

import json
import os
import time
from pathlib import Path

import pandas as pd
import requests

API_BASE      = "https://api.football-data.org/v4"
LA_LIGA_CODE  = "PD"                # Primera División
CACHE_DIR     = Path("cache")
CACHE_TTL_SEC = 3600                # 1 hour


# ── API key handling ──────────────────────────────────────────────────────────

def _get_api_key() -> str:
    """Read API key from environment variable or local .env file."""
    key = os.environ.get("FOOTBALL_API_KEY", "").strip()
    if key:
        return key

    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith("FOOTBALL_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")

    raise RuntimeError(
        "\n  ❌  Missing FOOTBALL_API_KEY.\n"
        "      1. Sign up free at https://www.football-data.org/client/register\n"
        "      2. Copy .env.example to .env\n"
        "      3. Paste your key into .env\n"
    )


# ── Generic cached request ────────────────────────────────────────────────────

def _cached_get(endpoint: str, params: dict | None = None,
                cache_key: str | None = None) -> dict:
    """
    Make a GET request to the API with simple file-based caching.
    Cache hits skip the network call entirely.
    """
    CACHE_DIR.mkdir(exist_ok=True)
    cache_key = cache_key or endpoint.replace("/", "_")
    cache_file = CACHE_DIR / f"{cache_key}.json"

    # Cache hit?
    if cache_file.exists():
        age = time.time() - cache_file.stat().st_mtime
        if age < CACHE_TTL_SEC:
            print(f"  💾 Using cached data ({int(age/60)} min old)")
            return json.loads(cache_file.read_text(encoding="utf-8"))

    # Cache miss → fetch
    print(f"  🌐 Fetching {endpoint} from football-data.org ...")
    headers = {"X-Auth-Token": _get_api_key()}
    resp = requests.get(
        f"{API_BASE}/{endpoint}",
        headers=headers,
        params=params or {},
        timeout=30,
    )

    if resp.status_code == 429:
        raise RuntimeError(
            "  ⏳ Rate limit hit (10 req/min on free tier). Try again in 1 minute."
        )
    if resp.status_code == 403:
        raise RuntimeError(
            "  🔒 API key invalid or this resource needs a paid plan."
        )
    resp.raise_for_status()

    data = resp.json()
    cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"  ✓ Cached to {cache_file}")
    return data


# ── Public fetchers ───────────────────────────────────────────────────────────

def fetch_matches(season: int = 2025) -> dict:
    """All La Liga matches for the given season (year that the season started)."""
    return _cached_get(
        f"competitions/{LA_LIGA_CODE}/matches",
        params={"season": season},
        cache_key=f"matches_{season}",
    )


def fetch_standings(season: int = 2025) -> dict:
    """Current La Liga standings (live)."""
    return _cached_get(
        f"competitions/{LA_LIGA_CODE}/standings",
        params={"season": season},
        cache_key=f"standings_{season}",
    )


def fetch_scorers(season: int = 2025, limit: int = 10) -> dict:
    """Top scorers for the season (free API gives top 10)."""
    return _cached_get(
        f"competitions/{LA_LIGA_CODE}/scorers",
        params={"season": season, "limit": limit},
        cache_key=f"scorers_{season}",
    )


# ── Convert API JSON → DataFrame matching our schema ──────────────────────────

def matches_to_dataframe(api_data: dict) -> pd.DataFrame:
    """
    Convert raw API match JSON into a tidy DataFrame.

    Each row = one team's record for one match.
    Only FINISHED matches are included (so the data reflects real played games).
    """
    records = []
    for m in api_data.get("matches", []):
        if m.get("status") != "FINISHED":
            continue

        home_team = m["homeTeam"].get("shortName") or m["homeTeam"]["name"]
        away_team = m["awayTeam"].get("shortName") or m["awayTeam"]["name"]
        home_goals = m["score"]["fullTime"]["home"]
        away_goals = m["score"]["fullTime"]["away"]
        matchday   = m.get("matchday", 0)

        # Result + points
        if home_goals > away_goals:
            h_res, a_res = "W", "L"
            h_pts, a_pts = 3, 0
        elif home_goals < away_goals:
            h_res, a_res = "L", "W"
            h_pts, a_pts = 0, 3
        else:
            h_res = a_res = "D"
            h_pts = a_pts = 1

        # Home team row
        records.append({
            "team":            home_team,
            "opponent":        away_team,
            "matchday":        matchday,
            "is_home":         True,
            "goals_scored":    home_goals,
            "goals_conceded":  away_goals,
            "goal_difference": home_goals - away_goals,
            "result":          h_res,
            "points":          h_pts,
        })
        # Away team row
        records.append({
            "team":            away_team,
            "opponent":        home_team,
            "matchday":        matchday,
            "is_home":         False,
            "goals_scored":    away_goals,
            "goals_conceded":  home_goals,
            "goal_difference": away_goals - home_goals,
            "result":          a_res,
            "points":          a_pts,
        })

    df = (
        pd.DataFrame(records)
        .sort_values(["matchday", "team"])
        .reset_index(drop=True)
    )
    return df


def scorers_to_dataframe(api_data: dict) -> pd.DataFrame:
    """Top scorers DataFrame: player | team | goals | assists | penalties."""
    rows = []
    for s in api_data.get("scorers", []):
        rows.append({
            "player":    s["player"]["name"],
            "team":      s["team"]["shortName"] or s["team"]["name"],
            "goals":     s.get("goals")     or 0,
            "assists":   s.get("assists")   or 0,
            "penalties": s.get("penalties") or 0,
        })
    return pd.DataFrame(rows)


# ── One-shot loader ───────────────────────────────────────────────────────────

def load_real_season(season: int = 2025) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Convenience function: fetch matches + scorers, return as (matches_df, scorers_df).
    """
    print(f"\n  Loading real La Liga {season}/{(season + 1) % 100:02d} data...\n")
    matches_json = fetch_matches(season)
    scorers_json = fetch_scorers(season)

    matches_df = matches_to_dataframe(matches_json)
    scorers_df = scorers_to_dataframe(scorers_json)

    n_matches = len(matches_df) // 2
    n_teams   = matches_df["team"].nunique()
    print(f"\n  ✓ Loaded {n_matches} played matches across {n_teams} teams")
    print(f"  ✓ Loaded top {len(scorers_df)} scorers\n")

    return matches_df, scorers_df
