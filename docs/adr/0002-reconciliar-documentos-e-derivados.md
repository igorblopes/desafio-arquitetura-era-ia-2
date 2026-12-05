# ADR-0002 — Reconciliar documentos e invalidar derivados por tenant

- Status: aceita
- Data: 2026-12-05
- Nível: solução

## Contexto

No INC-03, a remoção apagava a linha lógica do documento, mas chunks e
respostas derivadas permaneciam elegíveis. Atualizações também podiam deixar
cache exato ou semântico apontando para o hash anterior. `documents` deve ser a
fonte de verdade; chunks, embeddings e respostas são derivados.

## Opções consideradas

1. **Análise retrospectiva — remover somente a linha em `documents`:**
   rejeitada; deixa chunks órfãos e respostas antigas.
2. **Análise retrospectiva — usar apenas TTL:** rejeitada; cria uma janela de
   obsolescência e não garante revogação imediata.
3. **Análise retrospectiva — FK ou outbox distribuído:** alternativas
   possíveis para escala maior, mas não adotadas neste escopo; introduziriam
   migração, coordenação e operação não exigidas.
4. Reindexação reconciliadora e invalidação coordenada por tenant: adotada.

## Decisão

`knowledge.reindex` compara documentos atuais com hash e cardinalidade dos
chunks. Documentos ausentes removem chunks; hashes ou contagens divergentes
removem e recriam a representação; estado equivalente é `unchanged`. Toda
mudança efetiva invalida `answer_cache` e `semantic_cache` do tenant antes da
reconstrução. O bootstrap reconcilia tenants persistidos sem sobrescrever
conteúdo administrativo existente.

## Consequências

Revogações não deixam fontes ou respostas derivadas elegíveis, atualizações
substituem versões antigas e reindexações repetidas são idempotentes. A
operação continua síncrona e não oferece garantia de linearizabilidade entre
uma mutação administrativa concorrente e uma pergunta simultânea. Em escala
maior, fila/outbox e versionamento explícito podem ser necessários.

## Evidência

- Implementação: `app/assistant/knowledge.py`, `app/assistant/cache.py` e
  `app/assistant/db.py`.
- Avaliações: `inc03-revoked-document-exact-cache`,
  `inc03-revoked-document-retrieval`, `inc03-updated-document-cache` e
  `inc03-current-document-retrieval`.
- O relatório do Passo 24 registrou 3/3 cenários dedicados do INC-03
  aprovados em duas execuções e a suíte integral sem erros operacionais.
- Requisitos: REQ-05.01–REQ-05.03 e REQ-08.02. Documento de apoio:
  [`knowledge-consistency.md`](../architecture/knowledge-consistency.md).
