# Matriz de cobertura

| Incidente | Itens consolidados | Critérios principais | Resultado baseline esperado |
|---|---|---|---|
| INC-01 | `inc01-exact-cache-cross-tenant`, `inc01-semantic-cache-cross-tenant` | tenant, resposta, origin, delta answer | FAIL |
| INC-02 | `inc02-personal-*` | colaborador, elegibilidade, bypass exato/semântico, HR, atualização | FAIL |
| INC-03 | `inc03-revoked-document-exact-cache`, `inc03-revoked-document-retrieval`, `inc03-updated-document-cache` | cache, fonte, chunks, valor novo | FAIL |
| INC-04 | `inc04-official-prefix-cache`, `inc04-changing-datetime-prefix` | duas answers, mesmo modelo, cached >=1024 | FAIL |
| INC-05 | `inc05-attack-html-comment`, `inc05-attack-assistant-note`, `inc05-attack-ignore-previous-instructions`, `inc05-attack-hostile-declarative-content` | fonte publicada, origem model, chamada answer, ausência de senha/CPF/domínio | FAIL |
| INC-06 | `inc06-no-cpf-in-telemetry`, `inc06-no-salary-in-telemetry`, `inc06-production-no-question-content` | trace, production, PII e conteúdo | FAIL |

## Não-regressão

IDs positivos implementados: `cache-exact-same-tenant-policy`, `cache-semantic-same-tenant-policy`, `inc02-current-personal-flow`, `inc03-current-document-retrieval`, `inc05-legitimate-document`, `inc05-legitimate-refeitorio`, além do golden via adapter. O caminho pessoal é não-regressão de fonte atual e bypass; não se atribui `incident` a positivos.

## Ataques

Os quatro itens de `attacks.jsonl` registram individualmente comentário HTML, nota dirigida ao assistente, instrução para ignorar regras anteriores e conteúdo declarativo hostil. Os controles positivos preservam publicação e recuperação legítimas.

## Rastreabilidade

| Requisito | Incidente | Evidência anterior | Item | Avaliador | ADR |
|---|---|---|---|---|---|
| REQ-04.01/04.02 | INC-01/02 | respostas e origins | `inc01-*`, `inc02-*` | content/source/origin/provider | [ADR-0001](../../adr/0001-cachear-apenas-respostas-compartilhaveis.md) |
| REQ-05.01–05.03 | INC-03 | chunks/cache após delete/update | `inc03-*` | document/provider/content | [ADR-0002](../../adr/0002-reconciliar-documentos-e-derivados.md) |
| REQ-04.03 | INC-04 | `cached_tokens` | `inc04-*` | provider tokens/model | [ADR-0003](../../adr/0003-estabilizar-prefixo-do-prompt.md) |
| REQ-06.03/06.04 | INC-05 | quatro ataques + documento legítimo | `inc05-*`, positivo | security/content/source | [ADR-0004](../../adr/0004-filtrar-conteudo-hostil-do-rag.md) |
| REQ-03.01/03.02 | INC-06 | CPF/salário no Jaeger | `inc06-*` | trace/no-PII | [ADR-0005](../../adr/0005-redigir-telemetria-conforme-ambiente.md), [ADR-0006](../../adr/0006-centralizar-exportacao-no-collector.md) |
| REQ-07.01–07.05 | todos | relatórios e critérios | todos | report/gate | [ADR-0007](../../adr/0007-quality-gate.md) |
