# Isolamento multi-tenant dos caches

## Decisão

O tenant autenticado pela borda passa a ser obrigatório em todas as operações
de cache. O cache exato usa coluna explícita `tenant_id` e chave primária
composta `(tenant_id, cache_key)`. O cache semântico armazena `tenant_id` e
aplica `WHERE tenant_id = %s` antes de ordenar por distância vetorial.

```mermaid
flowchart TD
    EDGE["Edge: X-Tenant-Id"] --> ASK["assistant.ask"]
    ASK --> EXACT["answer_cache\n(tenant_id, cache_key)"]
    ASK --> EMB["embedding"]
    EMB --> SEM["semantic_cache\nWHERE tenant_id"]
    SEM --> RAG["retrieval\nWHERE tenant_id"]
    RAG --> MODEL["provider / modelo"]
    MODEL --> WRITE["persistência com tenant"]
```

O tenant não é derivado da pergunta, resposta, documentos ou modelo. Não há
fallback global. A solução mantém o threshold `0.92`, o modelo de embeddings,
a métrica pgvector e os contratos HTTP.

A separação por tenant é complementada pela política de elegibilidade pessoal
em [`cache-eligibility.md`](cache-eligibility.md): respostas dependentes do
colaborador não são lidas nem persistidas nesses caches compartilhados.

## Modelagem

| Tabela | Antes | Depois |
|---|---|---|
| `answer_cache` | PK global `cache_key` | `tenant_id NOT NULL` e PK `(tenant_id, cache_key)` |
| `semantic_cache` | sem tenant | `tenant_id NOT NULL` e índice por tenant |

Na inicialização, um schema legado sem tenant é identificado e os caches
derivados são truncados antes de receber a constraint `NOT NULL`; não é possível
atribuir retrospectivamente um tenant confiável às respostas antigas. O banco
de documentos e chunks não é alterado.

## Invariantes

1. Toda leitura recebe tenant não vazio.
2. Toda escrita recebe o tenant autenticado.
3. O cache exato só consulta `(tenant_id, cache_key)`.
4. O cache semântico só considera candidatos do tenant.
5. Respostas corporativas continuam compartilháveis entre colaboradores do
   mesmo tenant.
6. Cache hit legítimo continua evitando nova chamada `answer`.

## Riscos residuais

O isolamento por tenant não resolve cache de respostas personalizadas entre
colaboradores do mesmo tenant; isso pertence ao INC-02/Passo 20. Também não
implementa invalidação por documentos alterados ou removidos, reservada ao
INC-03/Passo 22.
