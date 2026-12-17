"""Exercises the ETL file processors against a recording cursor (no database)."""
from pathlib import Path

from music_etl import etl

DATA = Path(__file__).resolve().parents[1] / "data"


class RecordingCursor:
    def __init__(self):
        self.calls = []

    def execute(self, sql, params=None):
        self.calls.append(("execute", sql, params))

    def executemany(self, sql, rows):
        self.calls.append(("executemany", sql, list(rows)))

    def fetchone(self):
        return None


def test_song_file_inserts_artist_then_song():
    cur = RecordingCursor()
    etl.process_song_file(cur, next((DATA / "song_data").rglob("*.json")))
    assert [c[1] for c in cur.calls][:2] == [
        etl.q.artist_table_insert,
        etl.q.song_table_insert,
    ]


def test_log_file_loads_time_users_and_plays():
    cur = RecordingCursor()
    etl.process_log_file(cur, next((DATA / "log_data").rglob("*.json")))
    statements = [c[1] for c in cur.calls]
    assert statements[0] == etl.q.time_table_insert
    assert statements[1] == etl.q.user_table_insert
    assert etl.q.songplay_table_insert in statements
