# Arquitetura AS-IS — visão geral

## Escopo e referência

Esta documentação representa a aplicação recebida, sem correções arquiteturais. A referência original é `465b4efc19c37871ea71ff9b55c522fb255d4180`; o fork contém apenas documentação auxiliar adicional. Evidências são classificadas como `STATIC`, `RUNTIME`, `DOCUMENTED`, `INFERRED` ou `NOT_VERIFIED`.

## Visão

A borda nginx simula autenticação e injeta tenant, colaborador e papel. O FastAPI orquestra caches, embeddings, HR, retrieval, prompt, provider e telemetria. PostgreSQL/pgvector armazena documentos, chunks e caches; `hr-fake` é a fonte de verdade pessoal; `provider-fake` fornece chat/embeddings determinísticos e mede custo; Jaeger recebe traces diretamente da aplicação.

```mermaid
flowchart LR
  C[Colaborador] -->|Bearer token| E[Edge nginx]
  R[RH] -->|Bearer token| E
  E -->|X-Tenant-Id / X-Employee-Id / X-Role| A[Assistant FastAPI]
  A --> H[HR Fake]
  A --> P[(PostgreSQL + pgvector)]
  A --> F[Provider Fake]
  A --> J[Jaeger]
  S[Suporte/Engenharia] --> J
```

## Diagrama de containers

```mermaid
flowchart TB
  subgraph compose[Docker Compose original]
    edge[edge\nnginx:1.27-alpine\n:8000]
    app[app\nPython 3.12 + FastAPI\ninternal :8080]
    hr[hr-fake\nFastAPI\n:8091]
    provider[provider-fake\nFastAPI\n:8090]
    pg[postgres\nPostgres 17 + pgvector\n:5432]
    jaeger[jaeger\nJaeger 2.16\n:16686]
  end
  edge --> app
  app --> hr
  app --> provider
  app --> pg
  app --> jaeger
```

## Referências

- [infrastructure.md](infrastructure.md)
- [components.md](components.md)
- [api-contracts.md](api-contracts.md)
- [identity-and-tenancy.md](identity-and-tenancy.md)
- [execution-flows.md](execution-flows.md)
- [cache-architecture.md](cache-architecture.md)
- [rag-and-knowledge-base.md](rag-and-knowledge-base.md)
- [provider-and-prompt-caching.md](provider-and-prompt-caching.md)
- [persistence.md](persistence.md)
- [observability.md](observability.md)
- [data-and-trust-boundaries.md](data-and-trust-boundaries.md)
- [dependencies.md](dependencies.md)
- [incident-investigation-map.md](incident-investigation-map.md)
- [evidence-index.md](evidence-index.md)
