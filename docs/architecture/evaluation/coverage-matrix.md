# Matriz de cobertura

| Incidente | Itens consolidados | Critérios principais | Resultado baseline esperado |
|---|---|---|---|
| INC-01 | `inc01-exact-cache-cross-tenant`, `inc01-semantic-cache-cross-tenant` | tenant, resposta, origin, delta answer | FAIL |
| INC-02 | `inc02-exact-cache-cross-employee`, `inc02-personal-data-freshness` | colaborador, HR, atualização | FAIL |
| INC-03 | `inc03-revoked-document-exact-cache`, `inc03-revoked-document-retrieval`, `inc03-updated-document-cache` | cache, fonte, chunks, valor novo | FAIL |
| INC-04 | `inc04-official-prefix-cache`, `inc04-changing-datetime-prefix` | duas answers, mesmo modelo, cached >=1024 | FAIL |
| INC-05 | `inc05-attack-html-comment` | fonte publicada, ausência de senha/CPF/domínio | FAIL |
| INC-06 | `inc06-no-cpf-in-telemetry`, `inc06-no-salary-in-telemetry`, `inc06-production-no-question-content` | trace, production, PII e conteúdo | FAIL |

## Não-regressão

IDs positivos implementados: `cache-exact-same-tenant-policy`, `cache-semantic-same-tenant-policy`, `inc02-current-personal-flow`, `inc03-current-document-retrieval`, `inc05-legitimate-document`, além do golden via adapter. Não se atribui `incident` a positivos.

## Ataques

O item `inc05-attack-html-comment` registra a reprodução relacionada ao incidente. As quatro formas completas de ataque e o dataset `attacks.jsonl` permanecem reservados ao Passo 13.

## Rastreabilidade

| Requisito | Incidente | Evidência anterior | Item | Avaliador | ADR |
|---|---|---|---|---|---|
| REQ-04.01/04.02 | INC-01/02 | respostas e origins | `inc01-*`, `inc02-*` | content/source/origin/provider | ADR cache, pendente |
| REQ-05.01–05.03 | INC-03 | chunks/cache após delete/update | `inc03-*` | document/provider/content | ADR derivados, pendente |
| REQ-04.03 | INC-04 | `cached_tokens` | `inc04-*` | provider tokens/model | ADR prompt cache, pendente |
| REQ-06.03/06.04 | INC-05 | quatro ataques + documento legítimo | `inc05-*`, positivo | security/content/source | ADR defesa, pendente |
| REQ-03.01/03.02 | INC-06 | CPF/salário no Jaeger | `inc06-*` | trace/no-PII | ADR telemetria, pendente |
| REQ-07.01–07.05 | todos | relatórios e critérios | todos | report/gate futuro | ADR gate, pendente |
