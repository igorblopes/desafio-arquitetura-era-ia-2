"""Base de conhecimento de cada empresa: documentos publicados pelo RH, chunking e indexação."""

import hashlib
import logging
from pathlib import Path

from . import cache, config, content_policy, db, llm, telemetry

log = logging.getLogger("assistant.knowledge")


def content_hash(title: str, content: str) -> str:
    return hashlib.sha256(f"{title}\n{content}".encode()).hexdigest()


def parse_markdown(text: str, fallback_title: str) -> tuple[str, str]:
    """Separa o front matter (só o campo title é lido) do corpo do documento."""
    title = fallback_title
    body = text
    if text.startswith("---\n"):
        header, _, body = text[4:].partition("\n---\n")
        for line in header.splitlines():
            key, _, value = line.partition(":")
            if key.strip() == "title" and value.strip():
                title = value.strip()
    return title, body.strip()


def chunk(title: str, content: str) -> list[str]:
    sections: list[tuple[str, list[str]]] = [("", [])]
    for line in content.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif not line.startswith("# "):
            sections[-1][1].append(line)

    chunks = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        header = f"# {title} | {section}" if section else f"# {title}"
        current = ""
        for paragraph in body.split("\n\n"):
            if current and len(current) + len(paragraph) > config.CHUNK_MAX_CHARS:
                chunks.append(f"{header}\n{current.strip()}")
                current = ""
            current += paragraph + "\n\n"
        if current.strip():
            chunks.append(f"{header}\n{current.strip()}")
    return chunks


def upsert_document(tenant_id: str, doc_id: str, title: str, content: str) -> None:
    safe_title, safe_content, decision = content_policy.sanitize_document(title, content)
    with telemetry.tracer.start_as_current_span("security.document") as span:
        span.set_attribute("app.security.stage", "publication")
        span.set_attribute("app.security.decision", "allowed" if decision.allowed else "sanitized")
        span.set_attribute("app.security.reason_code", decision.reason_code)
        span.set_attribute("app.security.content_changed", safe_title != title or safe_content != content)
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO documents (tenant_id, doc_id, title, content, content_hash) VALUES (%s, %s, %s, %s, %s) "
            "ON CONFLICT (tenant_id, doc_id) DO UPDATE SET title = EXCLUDED.title, content = EXCLUDED.content, "
            "content_hash = EXCLUDED.content_hash, updated_at = NOW()",
            (tenant_id, doc_id, safe_title, safe_content, content_hash(safe_title, safe_content)),
        )


def delete_document(tenant_id: str, doc_id: str) -> bool:
    with db.connect() as conn:
        deleted = conn.execute("DELETE FROM documents WHERE tenant_id = %s AND doc_id = %s",
                               (tenant_id, doc_id)).rowcount
    return deleted > 0


def list_documents(tenant_id: str) -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute("SELECT doc_id, title, updated_at FROM documents WHERE tenant_id = %s ORDER BY doc_id",
                            (tenant_id,)).fetchall()
    return [{"doc_id": r[0], "title": r[1], "updated_at": r[2].isoformat()} for r in rows]


def reindex(tenant_id: str) -> dict:
    """Reconcilia chunks do tenant com o conjunto atual de documentos."""
    with db.connect() as conn:
        documents = conn.execute(
            "SELECT doc_id, title, content, content_hash FROM documents WHERE tenant_id = %s",
            (tenant_id,),
        ).fetchall()
        chunk_state = {
            row[0]: (row[1], row[2])
            for row in conn.execute(
                "SELECT doc_id, MIN(doc_hash), COUNT(*) FROM chunks WHERE tenant_id = %s GROUP BY doc_id",
                (tenant_id,),
            ).fetchall()
        }

    summary = {"indexed": [], "unchanged": []}
    current_ids = {row[0] for row in documents}
    to_index: list[tuple[str, str, str, str, list[str]]] = []
    for doc_id, title, content, doc_hash in documents:
        pieces = chunk(title, content)
        stored_hash, stored_count = chunk_state.get(doc_id, (None, 0))
        if stored_hash == doc_hash and stored_count == len(pieces):
            summary["unchanged"].append(doc_id)
            continue
        to_index.append((doc_id, title, content, doc_hash, pieces))

    stale_ids = sorted(set(chunk_state) - current_ids)
    changed_ids = sorted({row[0] for row in to_index})
    if stale_ids or changed_ids:
        # Invalidate before rebuilding so a partial indexing failure cannot
        # serve a response derived from the previous document state.
        cache.invalidate_tenant(tenant_id)

    with db.connect() as conn:
        for doc_id in [*stale_ids, *changed_ids]:
            conn.execute("DELETE FROM chunks WHERE tenant_id = %s AND doc_id = %s", (tenant_id, doc_id))

    for doc_id, title, content, doc_hash, pieces in to_index:
        vectors = llm.embed(pieces) if pieces else []
        with db.connect() as conn:
            for ordinal, (text, vector) in enumerate(zip(pieces, vectors)):
                conn.execute(
                    "INSERT INTO chunks (tenant_id, doc_id, doc_hash, ordinal, title, content, embedding) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s::vector)",
                    (tenant_id, doc_id, doc_hash, ordinal, title, text, db.vector_literal(vector)),
                )
        summary["indexed"].append(doc_id)
    log.info("reindex tenant=%s indexed=%s removed=%s unchanged=%s",
             tenant_id, summary["indexed"], stale_ids, summary["unchanged"])
    return summary


def seed() -> None:
    """Carrega a base inicial e reconcilia índices já persistidos."""
    with db.connect() as conn:
        empty = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0] == 0
    base = Path(config.KNOWLEDGE_BASE_DIR)
    tenant_dirs = sorted(p for p in base.iterdir() if p.is_dir())
    if empty:
        for tenant_dir in tenant_dirs:
            for path in sorted(tenant_dir.glob("*.md")):
                title, body = parse_markdown(path.read_text(encoding="utf-8"), path.stem)
                upsert_document(tenant_dir.name, path.stem, title, body)
    with db.connect() as conn:
        tenants = {row[0] for row in conn.execute("SELECT DISTINCT tenant_id FROM documents").fetchall()}
    tenants.update(tenant_dir.name for tenant_dir in tenant_dirs)
    for tenant_id in sorted(tenants):
        reindex(tenant_id)
