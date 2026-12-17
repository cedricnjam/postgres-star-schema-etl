"""Create (or recreate) the target database and star-schema tables."""

from __future__ import annotations

import logging

import psycopg2
from psycopg2 import sql

from .config import DbSettings
from .sql_queries import create_table_queries, drop_table_queries

log = logging.getLogger(__name__)


def create_database(settings: DbSettings):
    """Recreate the target database and return an open connection to it."""
    admin = psycopg2.connect(settings.dsn(settings.admin_db))
    admin.set_session(autocommit=True)
    with admin.cursor() as cur:
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(settings.target_db)))
        cur.execute(
            sql.SQL("CREATE DATABASE {} WITH ENCODING 'utf8' TEMPLATE template0").format(
                sql.Identifier(settings.target_db)
            )
        )
    admin.close()
    return psycopg2.connect(settings.dsn(settings.target_db))


def run_queries(conn, queries: list[str]) -> None:
    with conn.cursor() as cur:
        for query in queries:
            cur.execute(query)
    conn.commit()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    conn = create_database(DbSettings.from_env())
    run_queries(conn, drop_table_queries)
    run_queries(conn, create_table_queries)
    log.info("Schema created")
    conn.close()


if __name__ == "__main__":
    main()
