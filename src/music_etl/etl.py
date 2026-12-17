"""Load song metadata and play events into the PostgreSQL star schema."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import pandas as pd
import psycopg2

from . import sql_queries as q
from .config import DbSettings
from .transform import (
    build_time_frame,
    build_user_frame,
    filter_song_plays,
    parse_song_record,
)

log = logging.getLogger(__name__)


def process_song_file(cur, filepath: Path) -> None:
    with open(filepath, encoding="utf-8") as fh:
        raw = json.load(fh)
    artist, song = parse_song_record(raw)
    cur.execute(q.artist_table_insert, artist)
    cur.execute(q.song_table_insert, song)


def _none_if_nan(value):
    return None if pd.isna(value) else value


def process_log_file(cur, filepath: Path) -> None:
    events = pd.read_json(filepath, lines=True)
    plays = filter_song_plays(events)
    if plays.empty:
        return

    cur.executemany(
        q.time_table_insert,
        [tuple(r) for r in build_time_frame(plays["ts"]).itertuples(index=False, name=None)],
    )
    cur.executemany(
        q.user_table_insert,
        [tuple(r) for r in build_user_frame(plays).itertuples(index=False, name=None)],
    )

    for row in plays.itertuples(index=False):
        cur.execute(q.song_select, (row.song, row.artist, row.length))
        match = cur.fetchone()
        song_id, artist_id = match if match else (None, None)
        cur.execute(
            q.songplay_table_insert,
            (
                row.start_time.to_pydatetime(),
                int(row.userId),
                row.level,
                song_id,
                artist_id,
                int(row.sessionId),
                _none_if_nan(row.location),
                _none_if_nan(row.userAgent),
            ),
        )


def process_data(conn, directory: Path, func) -> int:
    files = sorted(Path(directory).rglob("*.json"))
    log.info("%d files found in %s", len(files), directory)
    for i, datafile in enumerate(files, 1):
        with conn.cursor() as cur:
            func(cur, datafile)
        conn.commit()
        log.debug("%d/%d processed", i, len(files))
    return len(files)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data", type=Path)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    settings = DbSettings.from_env()
    conn = psycopg2.connect(settings.dsn(settings.target_db))
    try:
        # Songs first: the play events look up song and artist ids.
        process_data(conn, args.data_dir / "song_data", process_song_file)
        process_data(conn, args.data_dir / "log_data", process_log_file)
    finally:
        conn.close()
    log.info("ETL finished")


if __name__ == "__main__":
    main()
