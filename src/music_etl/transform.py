"""Pure transformation helpers (no database access, easy to unit test)."""

from __future__ import annotations

import pandas as pd

TIME_COLUMNS = ["start_time", "hour", "day", "week", "month", "year", "weekday"]


def parse_song_record(raw: dict) -> tuple[tuple, tuple]:
    """Split one song JSON document into (artist_row, song_row)."""
    artist = (
        raw["artist_id"],
        raw["artist_name"],
        raw["artist_location"],
        raw["artist_latitude"],
        raw["artist_longitude"],
    )
    song = (raw["song_id"], raw["title"], raw["artist_id"], raw["year"], raw["duration"])
    return artist, song


def build_time_frame(ts_ms: pd.Series) -> pd.DataFrame:
    """Derive calendar attributes from epoch-millisecond timestamps."""
    start = pd.to_datetime(ts_ms, unit="ms").drop_duplicates()
    return pd.DataFrame(
        {
            "start_time": start,
            "hour": start.dt.hour,
            "day": start.dt.day,
            "week": start.dt.isocalendar().week.astype(int),
            "month": start.dt.month,
            "year": start.dt.year,
            "weekday": start.dt.day_name(),
        }
    )[TIME_COLUMNS]


def filter_song_plays(events: pd.DataFrame) -> pd.DataFrame:
    """Keep only NextSong events and attach a datetime start_time column."""
    plays = events[events["page"] == "NextSong"].copy()
    plays["start_time"] = pd.to_datetime(plays["ts"], unit="ms")
    return plays


def build_user_frame(plays: pd.DataFrame) -> pd.DataFrame:
    """Latest known level per user, ordered by event time."""
    cols = ["userId", "firstName", "lastName", "gender", "level"]
    ordered = plays.sort_values("start_time")
    return ordered[cols].drop_duplicates(subset="userId", keep="last").astype({"userId": int})
