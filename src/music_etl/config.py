"""Database settings read from environment variables (no credentials in code)."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class DbSettings:
    host: str
    port: int
    user: str
    password: str
    admin_db: str
    target_db: str

    @classmethod
    def from_env(cls) -> DbSettings:
        return cls(
            host=os.getenv("PGHOST", "127.0.0.1"),
            port=int(os.getenv("PGPORT", "5432")),
            user=os.getenv("PGUSER", "postgres"),
            password=os.environ.get("PGPASSWORD", ""),
            admin_db=os.getenv("PGADMIN_DB", "postgres"),
            target_db=os.getenv("PGDATABASE", "musicdb"),
        )

    def dsn(self, dbname: str) -> str:
        return (
            f"host={self.host} port={self.port} dbname={dbname} "
            f"user={self.user} password={self.password}"
        )
