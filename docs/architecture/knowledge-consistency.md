# Consistência documental e invalidação de derivados

## Fonte e estados derivados

`documents` é a fonte de verdade por `(tenant_id, doc_id)`. `chunks` é um
índice derivado identificado logicamente por tenant, documento, hash e ordinal.
`answer_cache` e `semantic_cache` são respostas derivadas do estado documental
e permanecem escopados por tenant conforme os Passos 19 e 20.

```mermaid
flowchart LR
    D[(documents: fonte)] --> R[reindexação de reconciliação]
    R --> C[(chunks atuais + embeddings)]
    C --> Q[retrieval]
    Q --> A[resposta]
    A --> X[(caches do tenant)]
    M[publicação / atualização / revogação] --> R
    M --> I[invalidação exata + semântica]
    I --> X
```

## Política de reindexação

Para cada tenant, a reindexação compara o conjunto atual de documentos com o
estado dos chunks. Um documento ausente remove todos os seus chunks; um hash ou
contagem de chunks divergente remove e recria a representação; um documento
com hash e cardinalidade equivalentes permanece `unchanged`. Assim, uma base
sem alterações é logicamente idempotente, sem exigir igualdade de IDs físicos
ou timestamps.

O `seed()` não sobrescreve documentos publicados quando o banco já contém
dados, mas sempre reconcilia os tenants persistidos e os tenants do bootstrap.
Isso permite reparar órfãos após reinicialização sem reintroduzir arquivos de
bootstrap sobre conteúdo administrativo.

## Política de invalidação

Quando a reconciliação identifica publicação, atualização, revogação ou
divergência de chunks, `cache.invalidate_tenant` remove as entradas de
`answer_cache` e `semantic_cache` daquele tenant antes da reconstrução. A
política também elimina respostas negativas antigas, que podem tornar-se
incorretas após uma publicação. Falhas posteriores na geração de embeddings
não deixam uma resposta antiga elegível.

A invalidação é por tenant, preservando os derivados dos demais tenants. Os
caches continuam ativos e são repopulados por respostas corporativas elegíveis
após o novo estado documental ser indexado.

## Garantias e limites

- Revogação elimina o documento lógico, seus chunks órfãos e os caches do
  tenant.
- Atualização substitui a versão anterior e invalida respostas exatas e
  semânticas.
- Publicação invalida respostas negativas que possam ter sido derivadas da
  ausência anterior do documento.
- Retrieval continua filtrado por tenant e o threshold semântico `0.92` não
  muda.
- A operação não introduz FK, mensageria, TTL, novo banco ou mudança no
  algoritmo de chunking; a reconciliação explícita é proporcional ao ambiente.
- Concorrência entre uma mutação administrativa e uma pergunta simultânea não
  recebe garantia de linearizabilidade nesta etapa; a consistência observada é
  após a operação administrativa concluída.
