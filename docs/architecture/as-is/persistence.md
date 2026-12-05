# Persistência AS-IS

## Schema

`db.py:7-46` cria extensão vector e quatro tabelas:

| Tabela | Chave/campos principais | Natureza |
|---|---|---|
| `documents` | PK `(tenant_id, doc_id)`, title/content/hash/updated_at | fonte persistida de políticas |
| `chunks` | BIGSERIAL id, tenant/doc/hash/ordinal/title/content/embedding | derivado vetorial |
| `answer_cache` | PK `cache_key`, question/response/created_at | derivado de pergunta |
| `semantic_cache` | BIGSERIAL, question/embedding/response/created_at | derivado semântico |

Não há foreign keys declaradas entre documentos e chunks/caches. O banco usa `autocommit=True` (`db.py:48-50`).

## Diagrama ER

```mermaid
erDiagram
  DOCUMENTS {
    text tenant_id PK
    text doc_id PK
    text title
    text content
    text content_hash
    timestamptz updated_at
  }
  CHUNKS {
    bigint id PK
    text tenant_id
    text doc_id
    text doc_hash
    int ordinal
    text title
    text content
    vector embedding
  }
  ANSWER_CACHE {
    text cache_key PK
    text question
    jsonb response
    timestamptz created_at
  }
  SEMANTIC_CACHE {
    bigint id PK
    text question
    vector embedding
    jsonb response
    timestamptz created_at
  }
  DOCUMENTS ||--o{ CHUNKS : logical_dependency
```

O relacionamento com chunks é lógico, não uma constraint. Cache de resposta não registra tenant, employee ou versão de documento no schema original.
