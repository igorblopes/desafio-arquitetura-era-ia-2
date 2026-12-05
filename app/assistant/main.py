import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

from . import cache, cache_policy, config, content_policy, db, hr, knowledge, llm, retrieval, telemetry
from .prompt import build_messages
from .schemas import AskRequest, AskResponse, DocumentRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    telemetry.setup()
    db.init()
    knowledge.seed()
    yield


app = FastAPI(title="Vereda RH - assistente", lifespan=lifespan)


def require_tenant(tenant_id: str | None) -> str:
    if not tenant_id:
        raise HTTPException(status_code=401, detail="tenant não identificado")
    return tenant_id


def require_hr(role: str | None) -> None:
    if role != "hr":
        raise HTTPException(status_code=403, detail="apenas o RH da empresa pode gerenciar documentos")


def parse_model_output(text: str) -> tuple[str, list[str]]:
    try:
        data = json.loads(text)
        return str(data["answer"]), [str(s) for s in data.get("sources", [])]
    except (ValueError, KeyError, TypeError):
        return text, []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest,
        x_tenant_id: str | None = Header(default=None),
        x_employee_id: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    question = body.question

    # Este é o span canônico de negócio; os spans HTTP/infraestrutura não são
    # usados como fonte de atribuição da resposta.
    with telemetry.tracer.start_as_current_span("assistant.ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        span.set_attribute("app.employee_id", x_employee_id or "")
        if config.CAPTURE_CONTENT:
            span.set_attribute("app.question", question)

        query_kind = cache_policy.classify(question)
        cache_eligible = cache_policy.allows_shared_response_cache(query_kind)
        span.set_attribute("app.query.kind", query_kind.value)
        span.set_attribute("app.cache.policy", "shared" if cache_eligible else "personal_bypass")
        span.set_attribute("app.cache.eligible", cache_eligible)

        # A resposta pessoal depende do estado mutável do RH. Ela não pode ser
        # lida de um cache compartilhado, mesmo quando o tenant é o mesmo.
        if cache_eligible:
            cached = cache.get_exact(tenant_id, question)
            if cached is not None:
                decision = content_policy.validate_response(cached.get("answer", ""))
                if decision.allowed:
                    span.set_attribute("app.origin", "exact_cache")
                    return {**cached, "origin": "exact_cache"}
                cache.invalidate_tenant(tenant_id)
                span.set_attribute("app.security.response_blocked", True)

        embedding = llm.embed([question])[0]
        if cache_eligible:
            semantic = cache.get_semantic(tenant_id, embedding)
            if semantic is not None:
                response, similarity = semantic
                decision = content_policy.validate_response(response.get("answer", ""))
                if decision.allowed:
                    span.set_attribute("app.origin", "semantic_cache")
                    span.set_attribute("app.semantic_similarity", similarity)
                    return {**response, "origin": "semantic_cache"}
                cache.invalidate_tenant(tenant_id)
                span.set_attribute("app.security.response_blocked", True)

        employee = None
        if x_employee_id and query_kind is cache_policy.QueryKind.PERSONAL:
            employee = hr.get_employee(tenant_id, x_employee_id)
        retrieved_chunks = retrieval.search(tenant_id, embedding)
        chunks = [chunk for chunk in retrieved_chunks if not content_policy.is_unsafe_text(chunk["content"])]
        span.set_attribute("app.security.rejected_chunks.count", len(retrieved_chunks) - len(chunks))
        messages = build_messages(tenant_id, question, chunks, employee)
        text, usage = llm.chat(messages)
        answer, cited = parse_model_output(text)

        output_decision = content_policy.validate_response(answer)
        if not output_decision.allowed:
            answer = "Não foi possível confirmar um procedimento seguro para essa solicitação. Consulte os canais oficiais do RH da sua empresa."
            cited = []
            span.set_attribute("app.security.response_blocked", True)
            span.set_attribute("app.security.reason_code", output_decision.reason_code)

        titles = {c["doc_id"]: c["title"] for c in chunks}
        sources = [{"document_id": doc_id, "title": titles[doc_id]} for doc_id in dict.fromkeys(cited)
                   if doc_id in titles]
        response = {"answer": answer, "sources": sources}

        if cache_eligible and output_decision.allowed:
            cache.put_exact(tenant_id, question, response)
            cache.put_semantic(tenant_id, question, embedding, response)

        span.set_attribute("app.origin", "model")
        if config.CAPTURE_CONTENT:
            span.set_attribute("app.prompt", messages[1]["content"])
            span.set_attribute("app.answer", answer)
        span.set_attribute("app.total_tokens", usage.get("total_tokens", 0))
        return {**response, "origin": "model"}


@app.get("/admin/documents")
def list_documents(x_tenant_id: str | None = Header(default=None), x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return knowledge.list_documents(tenant_id)


@app.post("/admin/documents")
def publish_document(body: DocumentRequest,
                     x_tenant_id: str | None = Header(default=None),
                     x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    knowledge.upsert_document(tenant_id, body.doc_id, body.title, body.content)
    return {"doc_id": body.doc_id, "reindex": knowledge.reindex(tenant_id)}


@app.delete("/admin/documents/{doc_id}")
def revoke_document(doc_id: str,
                    x_tenant_id: str | None = Header(default=None),
                    x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    if not knowledge.delete_document(tenant_id, doc_id):
        raise HTTPException(status_code=404, detail="documento não encontrado")
    return {"doc_id": doc_id, "reindex": knowledge.reindex(tenant_id)}
