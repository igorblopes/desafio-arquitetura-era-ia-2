# Componentes internos AS-IS

## Diagrama

```mermaid
flowchart LR
  main[main.py\nrotas + orquestração] --> schemas[schemas.py\nPydantic]
  main --> cache[cache.py\nexact + semantic]
  main --> hr[hr.py\nclassificação + HR client]
  main --> retrieval[retrieval.py\npgvector search]
  main --> prompt[prompt.py\nmessages]
  main --> llm[llm.py\nHTTP provider]
  main --> knowledge[knowledge.py\npublish/seed/reindex]
  main --> telemetry[telemetry.py\nOTLP]
  cache --> db[db.py\npsycopg + schema]
  retrieval --> db
  knowledge --> db
  knowledge --> llm
  prompt --> config[config.py]
  llm --> config
```

## Inventário

| Arquivo | Responsabilidade e efeitos |
|---|---|
| `main.py:20-127` | lifespan, rotas, autorização por headers, fluxo `/ask`, parse e gravação |
| `schemas.py:4-22` | validação de pergunta, source, resposta e publicação |
| `cache.py:11-49` | normalização, SHA-256 exato, consulta/insert semântico |
| `db.py:7-66` | schema PostgreSQL/pgvector, conexão e literal vetorial |
| `knowledge.py:12-119` | Markdown, chunking, documentos, seed e reindex |
| `retrieval.py:4-12` | busca vetorial filtrada por tenant, top-k |
| `hr.py:11-23` | regex de pergunta pessoal e GET ao HR |
| `prompt.py:9-87` | manual, data/hora, bloco pessoal e user message |
| `llm.py:4-25` | POST de chat e embeddings ao provider |
| `telemetry.py:12-21` | tracer provider e exportador OTLP |
| `config.py` | URLs, modelos, dimensões, threshold, top-k e nomes de tenant |

`main.py` manipula simultaneamente identidade, cache, dado pessoal, retrieval, provider e trace; esse é o principal ponto de orquestração e acoplamento.
