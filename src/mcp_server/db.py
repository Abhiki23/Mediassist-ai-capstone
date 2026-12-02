"""Read-only pooled PostgreSQL connector used exclusively inside the MCP Server."""
from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Any, Dict, Generator, List, Optional, Tuple

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

from src.config import get_settings

logger = logging.getLogger("mediassist.mcp.db")


class PostgresReadOnlyClient:
    """Secure read-only connection pool enforcing parameterized SQL queries."""

    def __init__(self) -> None:
        settings = get_settings()
        self.pool = ThreadedConnectionPool(
            minconn=1,
            maxconn=10,
            host=settings.pg_host,
            port=settings.pg_port,
            dbname=settings.pg_database,
            user=settings.pg_user,
            password=settings.pg_password,
            sslmode=settings.pg_sslmode,
        )

    @contextmanager
    def _cursor(self) -> Generator[RealDictCursor, None, None]:
        conn = self.pool.getconn()
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                yield cur
        finally:
            self.pool.putconn(conn)

    def fetch_all(self, sql: str, params: Optional[Tuple[Any, ...]] = None) -> List[Dict[str, Any]]:
        """Execute a parameterized SELECT query and return rows as JSON-serializable dicts."""
        cleaned = sql.strip().upper()
        if not cleaned.startswith("SELECT") and not cleaned.startswith("WITH"):
            raise ValueError("Only read-only SELECT/WITH queries are permitted in MCP layer.")
        with self._cursor() as cur:
            cur.execute(sql, params or ())
            rows = cur.fetchall()
            return [dict(r) for r in rows]
