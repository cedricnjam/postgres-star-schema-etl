# Postgres Star-Schema ETL

[![CI](https://github.com/cedricnjam/postgres-star-schema-etl/actions/workflows/ci.yml/badge.svg)](https://github.com/cedricnjam/postgres-star-schema-etl/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
![License](https://img.shields.io/badge/license-MIT-green)

An idempotent Python ETL pipeline that loads music-streaming song metadata and user activity logs into a PostgreSQL star schema built for song-play analytics.

## Business Context

A music-streaming startup keeps its song catalogue and user activity as JSON files. The analytics team wants to answer questions such as which songs users play, when, and on which subscription level. This project models that data as a star schema and loads it with a repeatable pipeline.

## Key Features

- Star schema: one fact table (`songplays`) and four dimensions (`users`, `songs`, `artists`, `time`).
- Idempotent loads: every insert uses `ON CONFLICT`, so re-running the ETL does not duplicate rows. `songplays` has a natural key on `(start_time, user_id, session_id)`.
- Type-safe transformations separated from I/O (`transform.py`) so they are unit tested without a database.
- All SQL is parameterised; database identifiers are quoted with `psycopg2.sql`.
- Configuration through environment variables only; no credentials in the repository.
- CI runs lint, unit tests and an end-to-end load against a PostgreSQL service container.

## System Architecture

```mermaid
flowchart LR
    S[song_data/*.json] --> E[etl.py]
    L[log_data/*.json] --> E
    E --> T[transform.py]
    T --> E
    E --> D[(PostgreSQL)]
    subgraph Star schema
      D --- F[songplays]
      F --- U[users]
      F --- SO[songs]
      F --- A[artists]
      F --- TI[time]
    end
```

Songs are loaded first because play events are matched to a song and an artist by title, artist name and duration. Events without a match keep `NULL` song and artist ids, which is the expected outcome for this sample dataset.

## Data Modeling

| Table | Role | Key |
|---|---|---|
| `songplays` | Fact: one row per `NextSong` event | `songplay_id` (serial), unique `(start_time, user_id, session_id)` |
| `users` | Dimension | `user_id`; `level` is updated to the latest value |
| `songs` | Dimension | `song_id` |
| `artists` | Dimension | `artist_id`; location and coordinates are refreshed |
| `time` | Dimension: hour, day, ISO week, month, year, weekday | `start_time` |

## Data Sources

- `data/song_data`: a subset of the [Million Song Dataset](http://millionsongdataset.com/).
- `data/log_data`: activity logs generated with [Eventsim](https://github.com/Interana/eventsim).

Check the upstream terms of both datasets before reusing them outside of learning and demonstration purposes.

## Project Structure

```
.
├── src/music_etl/
│   ├── config.py          # environment-based settings
│   ├── sql_queries.py     # DDL and parameterised DML
│   ├── transform.py       # pure pandas transformations
│   ├── create_tables.py   # recreate database and schema
│   └── etl.py             # load songs, then play events
├── tests/
├── data/                  # sample JSON inputs
├── docker-compose.yml
├── Makefile
└── .github/workflows/ci.yml
```

## Prerequisites

Python 3.10 or later, and Docker (or any reachable PostgreSQL 13+ server).

## Installation and Configuration

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env      # then set PGPASSWORD
set -a && source .env && set +a
```

## How to Run

```bash
make up        # start PostgreSQL with Docker
make schema    # drop and recreate the database and tables
make etl       # load songs, then play events
```

Example check:

```sql
SELECT u.level, count(*) FROM songplays s JOIN users u USING (user_id) GROUP BY u.level;
```

## Testing

```bash
make test      # unit tests
make lint      # ruff
```

Unit tests cover the transformations and the order and shape of the statements the ETL issues, using a recording cursor. The end-to-end load against a real PostgreSQL server runs in CI (`.github/workflows/ci.yml`). It was not executed on the author's workstation, where no PostgreSQL server or running Docker daemon was available while preparing this version.

## Changes from the Original Project

Compared with the upstream Udacity-course implementation:

- Hard-coded database credentials replaced by environment variables.
- Restructured into an installable package with separated transformation logic.
- Fixed a column-name typo (`weelofyear`) and pandas API calls that no longer exist in pandas 2/3 (`weekofyear`).
- Added idempotency to the fact table, batched dimension inserts, and tests, linting and CI.

## Limitations and Future Improvements

- Song matching uses title, artist name and duration, so it is exact-match only.
- Rows are inserted per event; `COPY` would be faster on large volumes.
- The sample dataset is small and intended for demonstration.

## Credits and License

Derived from [san089/Udacity-Data-Engineering-Projects](https://github.com/san089/Udacity-Data-Engineering-Projects) by Sanchit Kumar (MIT License, 2020), itself based on a Udacity Data Engineering Nanodegree exercise. The original copyright and license notice is preserved in [LICENSE](LICENSE). Modifications are by Cedric Njamen.

## Maintainer

Cedric Njamen - [github.com/cedricnjam](https://github.com/cedricnjam) - cedric.njamen.pro@gmail.com
