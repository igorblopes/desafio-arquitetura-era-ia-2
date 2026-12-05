import json

import httpx

from . import config, telemetry

_client = httpx.Client(
    base_url=config.PROVIDER_BASE_URL,
    headers={"Authorization": f"Bearer {config.PROVIDER_API_KEY}"},
    timeout=20.0,
)


def chat(messages: list[dict]) -> tuple[str, dict]:
    """Devolve o texto gerado e o objeto usage do provider."""
    with telemetry.tracer.start_as_current_span("llm.chat") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
        try:
            response = _client.post("/chat/completions", json={"model": config.CHAT_MODEL, "messages": messages})
            response.raise_for_status()
            body = response.json()
            usage = body.get("usage", {})
            _set_usage_attributes(span, usage)
            if config.CAPTURE_CONTENT:
                span.set_attribute("gen_ai.input.messages", json.dumps(messages, ensure_ascii=False))
                span.set_attribute(
                    "gen_ai.output.messages",
                    json.dumps([body["choices"][0]["message"]], ensure_ascii=False),
                )
            return body["choices"][0]["message"]["content"], usage
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def embed(texts: list[str]) -> list[list[float]]:
    with telemetry.tracer.start_as_current_span("embedding.generate") as span:
        span.set_attribute("gen_ai.operation.name", "embeddings")
        span.set_attribute("gen_ai.request.model", config.EMBEDDING_MODEL)
        span.set_attribute("app.embedding.input_count", len(texts))
        try:
            response = _client.post("/embeddings", json={"model": config.EMBEDDING_MODEL, "input": texts})
            response.raise_for_status()
            body = response.json()
            usage = body.get("usage", {})
            if "prompt_tokens" in usage:
                span.set_attribute("gen_ai.usage.input_tokens", int(usage["prompt_tokens"]))
            data = sorted(body["data"], key=lambda item: item["index"])
            return [item["embedding"] for item in data]
        except Exception as exc:
            telemetry.mark_error(span, exc)
            raise


def _set_usage_attributes(span, usage: dict) -> None:
    if "prompt_tokens" in usage:
        span.set_attribute("gen_ai.usage.input_tokens", int(usage["prompt_tokens"]))
    if "completion_tokens" in usage:
        span.set_attribute("gen_ai.usage.output_tokens", int(usage["completion_tokens"]))
    cached = usage.get("prompt_tokens_details", {}).get("cached_tokens")
    if cached is not None:
        span.set_attribute("gen_ai.usage.cache_read.input_tokens", int(cached))
