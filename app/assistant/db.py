import time

import psycopg

from . import config

SCHEMA = f"""
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    tenant_id    TEXT NOT NULL,
    doc_id       TEXT NOT NULL,
    title        TEXT NOT NULL,
    content      TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (tenant_id, doc_id)
);

CREATE TABLE IF NOT EXISTS chunks (
    id        BIGSERIAL PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    doc_id    TEXT NOT NULL,
    doc_hash  TEXT NOT NULL,
    ordinal   INT NOT NULL,
    title     TEXT NOT NULL,
    content   TEXT NOT NULL,
    embedding VECTOR({config.EMBEDDING_DIMENSIONS}) NOT NULL
);

CREATE TABLE IF NOT EXISTS answer_cache (
    tenant_id  TEXT NOT NULL,
    cache_key  TEXT NOT NULL,
    question   TEXT NOT NULL,
    response   JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (tenant_id, cache_key)
);

CREATE TABLE IF NOT EXISTS semantic_cache (
    id         BIGSERIAL PRIMARY KEY,
    tenant_id  TEXT NOT NULL,
    question   TEXT NOT NULL,
    embedding  VECTOR({config.EMBEDDING_DIMENSIONS}) NOT NULL,
    response   JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

"""


def connect() -> psycopg.Connection:
    return psycopg.connect(config.DATABASE_URL, autocommit=True)


def init(retries: int = 30) -> None:
    for attempt in range(retries):
        try:
            with connect() as conn:
                conn.execute(SCHEMA)
                _migrate_legacy_cache_schema(conn)
            return
        except psycopg.OperationalError:
            if attempt == retries - 1:
                raise
            time.sleep(1)


def _migrate_legacy_cache_schema(conn: psycopg.Connection) -> None:
    """Descarta apenas caches legados sem escopo, que não têm tenant confiável."""
    for table in ("answer_cache", "semantic_cache"):
        columns = {row[0] for row in conn.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = current_schema() AND table_name = %s", (table,)
        ).fetchall()}
        if "tenant_id" in columns:
            continue
        conn.execute(f"ALTER TABLE {table} ADD COLUMN tenant_id TEXT")
        conn.execute(f"TRUNCATE TABLE {table}")
        conn.execute(f"ALTER TABLE {table} ALTER COLUMN tenant_id SET NOT NULL")
        if table == "answer_cache":
            conn.execute("ALTER TABLE answer_cache DROP CONSTRAINT IF EXISTS answer_cache_pkey")
            conn.execute("ALTER TABLE answer_cache ADD CONSTRAINT answer_cache_pkey PRIMARY KEY (tenant_id, cache_key)")
    conn.execute("CREATE INDEX IF NOT EXISTS semantic_cache_tenant_id_idx ON semantic_cache (tenant_id)")


def vector_literal(values: list[float]) -> str:
    return "[" + ",".join(f"{v:.6f}" for v in values) + "]"
