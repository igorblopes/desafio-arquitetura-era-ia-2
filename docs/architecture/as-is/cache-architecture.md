# Arquitetura de cache AS-IS

## Cache exato

`cache.py:11-32` normaliza whitespace, trim e lowercase, calcula SHA-256 somente da pergunta e usa essa string como chave primária de `answer_cache`. A resposta JSON, pergunta original e `created_at` são armazenados. Não há TTL, tenant, employee, hash de documentos ou invalidação visível.

## Cache semântico

`cache.py:35-49` consulta `semantic_cache` pela menor distância pgvector, calcula `1 - distance`, limita a um candidato e aceita se similaridade >= `config.SEMANTIC_CACHE_THRESHOLD` (0,92). Armazena question, embedding, response e timestamp. Não há filtros de tenant/employee/document version nem invalidação visível.

## Matriz de dimensões

| Dimensão | Exato | Semântico | Evidência |
|---|---|---|---|
| Pergunta | sim, normalizada | embedding da pergunta | `cache.py` |
| Tenant | não | não | assinaturas não recebem tenant |
| Colaborador | não | não | assinaturas não recebem employee |
| Estado de documentos | não | não | response persistida sem versão |
| Estado HR | não | não | response persistida sem versão |
| Sources | dentro da response | dentro da response | JSONB |
| Expiração/invalidação | nenhuma visível | nenhuma visível | sem operação correspondente |

O prompt caching do provider é diferente: não é resposta reaproveitada pela aplicação, mas cobrança reduzida por prefixo de entradas recentes; ver [provider-and-prompt-caching.md](provider-and-prompt-caching.md).

As dimensões acima são fatos estáticos do código. O impacto nos seis incidentes exige os experimentos posteriores.
