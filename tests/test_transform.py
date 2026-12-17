import json
from pathlib import Path

import pandas as pd

from music_etl import sql_queries as q
from music_etl.transform import (
    build_time_frame,
    build_user_frame,
    filter_song_plays,
    parse_song_record,
)

DATA = Path(__file__).resolve().parents[1] / "data"


def test_parse_song_record_from_real_file():
    path = next((DATA / "song_data").rglob("*.json"))
    raw = json.loads(path.read_text(encoding="utf-8"))
    artist, song = parse_song_record(raw)
    assert artist[0] == song[2] == raw["artist_id"]
    assert song[0] == raw["song_id"]


def test_time_frame_features():
    # 2018-11-15 00:30:24 UTC is a Thursday in ISO week 46
    ts = pd.Series([1542241824796, 1542241824796])
    frame = build_time_frame(ts)
    assert len(frame) == 1
    row = frame.iloc[0]
    assert (row.hour, row.day, row.week, row.month, row.year) == (0, 15, 46, 11, 2018)
    assert row.weekday == "Thursday"


def test_only_next_song_events_are_kept():
    events = pd.DataFrame(
        {"page": ["Home", "NextSong", "NextSong"], "ts": [1, 1542241824796, 1542241824797]}
    )
    plays = filter_song_plays(events)
    assert len(plays) == 2
    assert str(plays["start_time"].dtype).startswith("datetime64")


def test_user_frame_keeps_latest_level():
    plays = pd.DataFrame(
        {
            "userId": ["7", "7"],
            "firstName": ["A", "A"],
            "lastName": ["B", "B"],
            "gender": ["F", "F"],
            "level": ["free", "paid"],
            "start_time": pd.to_datetime([1000, 2000], unit="ms"),
        }
    )
    users = build_user_frame(plays)
    assert len(users) == 1 and users.iloc[0].level == "paid"


def test_every_insert_binds_parameters_only():
    for stmt in (
        q.songplay_table_insert,
        q.user_table_insert,
        q.song_table_insert,
        q.artist_table_insert,
        q.time_table_insert,
        q.song_select,
    ):
        assert "%s" in stmt and "{" not in stmt


def test_drop_order_respects_foreign_keys():
    assert q.drop_table_queries[0] == q.songplay_table_drop
    assert q.create_table_queries[-1] == q.songplay_table_create
