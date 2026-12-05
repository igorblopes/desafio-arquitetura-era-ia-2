"""Cache de respostas: exato (chave pela pergunta) e semântico (pgvector)."""

import hashlib
import re

from psycopg.types.json import Jsonb

from . import config, db, telemetry


def normalize(question: str) -> str:
    return re.sub(r"\s+", " ", question).strip().lower()


def _require_tenant(tenant_id: str) -> str:
    if not isinstance(tenant_id, str) or not tenant_id.strip():
        raise ValueError("tenant_id é obrigatório para operações de cache")
    return tenant_id


def exact_key(question: str) -> str:
    return hashlib.sha256(normalize(question).encode()).hexdigest()


def get_exact(tenant_id: str, question: str) -> dict | None:
    tenant_id = _require_tenant(tenant_id)
    with telemetry.tracer.start_as_current_span("cache.exact.lookup") as span:
        span.set_attribute("app.cache.type", "exact")
        span.set_attribute("app.tenant_id", tenant_id)
        try:
            with db.connect() as conn:
                row = conn.execute("SELECT response FROM answer_cache WHERE tenant_id = %s AND cache_key = %s",
                                   (tenant_id, exact_key(question))).fetchone()
            span.set_attribute("app.cache.hit", row is not None)
            return row[0] if row else None
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def put_exact(tenant_id: str, question: str, response: dict) -> None:
    tenant_id = _require_tenant(tenant_id)
    with telemetry.tracer.start_as_current_span("cache.exact.store") as span:
        span.set_attribute("app.cache.type", "exact")
        span.set_attribute("app.tenant_id", tenant_id)
        try:
            with db.connect() as conn:
                conn.execute(
                    "INSERT INTO answer_cache (tenant_id, cache_key, question, response) VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT (tenant_id, cache_key) DO UPDATE SET response = EXCLUDED.response, created_at = NOW()",
                    (tenant_id, exact_key(question), question, Jsonb(response)),
                )
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def get_semantic(tenant_id: str, embedding: list[float]) -> tuple[dict, float] | None:
    tenant_id = _require_tenant(tenant_id)
    with telemetry.tracer.start_as_current_span("cache.semantic.lookup") as span:
        span.set_attribute("app.cache.type", "semantic")
        span.set_attribute("app.tenant_id", tenant_id)
        try:
            with db.connect() as conn:
                row = conn.execute(
                    "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
                    "WHERE tenant_id = %s ORDER BY embedding <=> %s::vector LIMIT 1",
                    (db.vector_literal(embedding), tenant_id, db.vector_literal(embedding)),
                ).fetchone()
            hit = bool(row and row[1] >= config.SEMANTIC_CACHE_THRESHOLD)
            span.set_attribute("app.cache.hit", hit)
            if hit:
                span.set_attribute("app.cache.similarity", float(row[1]))
                return row[0], float(row[1])
            return None
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def put_semantic(tenant_id: str, question: str, embedding: list[float], response: dict) -> None:
    tenant_id = _require_tenant(tenant_id)
    with telemetry.tracer.start_as_current_span("cache.semantic.store") as span:
        span.set_attribute("app.cache.type", "semantic")
        span.set_attribute("app.tenant_id", tenant_id)
        try:
            with db.connect() as conn:
                conn.execute("INSERT INTO semantic_cache (tenant_id, question, embedding, response) "
                             "VALUES (%s, %s, %s::vector, %s)",
                             (tenant_id, question, db.vector_literal(embedding), Jsonb(response)))
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def invalidate_tenant(tenant_id: str) -> None:
    """Remove respostas derivadas quando a base documental do tenant muda."""
    tenant_id = _require_tenant(tenant_id)
    with telemetry.tracer.start_as_current_span("cache.invalidate") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        span.set_attribute("app.cache.scope", "tenant")
        try:
            with db.connect() as conn:
                exact = conn.execute("DELETE FROM answer_cache WHERE tenant_id = %s", (tenant_id,)).rowcount
                semantic = conn.execute("DELETE FROM semantic_cache WHERE tenant_id = %s", (tenant_id,)).rowcount
            span.set_attribute("app.cache.exact.deleted", exact)
            span.set_attribute("app.cache.semantic.deleted", semantic)
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise
