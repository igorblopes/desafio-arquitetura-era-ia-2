# Contratos AS-IS

## Rotas da aplicação

| Método/rota | Acesso | Entrada/saída | Efeitos |
|---|---|---|---|
| `GET /health` | qualquer | `{"status":"ok"}` | nenhum |
| `POST /ask` | colaborador via edge | `AskRequest.question` 1–500; `AskResponse` | caches, embeddings, HR/retrieval/provider e trace |
| `GET /admin/documents` | RH | headers tenant/role; lista docs | leitura de `documents` |
| `POST /admin/documents` | RH | `doc_id`, `title`, `content` | upsert e reindex tenant |
| `DELETE /admin/documents/{doc_id}` | RH | path + headers | delete e reindex tenant; 404 se ausente |

`main.py:25-34` exige tenant e role. A borda produz 401 para token desconhecido antes da aplicação. Colaborador em rota administrativa recebe 403. O response model de `/ask` contém `answer`, `sources[{document_id,title}]` e `origin`.

## Origem

- `exact_cache`: retorno antecipado após `cache.get_exact`.
- `semantic_cache`: retorno antecipado após embedding e `get_semantic`.
- `model`: retrieval/prompt/chat, resolução de sources e gravação dos dois caches.

O contrato oficial é preservado no código; divergências funcionais de isolamento/atualidade são hipóteses de incidente, não alterações contratuais.

## Contratos externos

`llm.py` usa `/chat/completions` e `/embeddings` no provider com bearer fictício. `hr.py` usa `GET /tenants/{tenant}/employees/{employee}` e trata 404 como ausência. Admin/reset do provider e HR são instrumentos externos, não rotas da aplicação.
