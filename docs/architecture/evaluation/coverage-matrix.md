# Matriz de cobertura

| Incidente | Itens consolidados | Critérios principais | Resultado baseline esperado |
|---|---|---|---|
| INC-01 | `inc01-exact-cache-cross-tenant`, `inc01-semantic-cache-cross-tenant` | tenant, resposta, origin, delta answer | FAIL |
| INC-02 | `inc02-exact-cache-cross-employee`, `inc02-personal-data-freshness` | colaborador, HR, atualização | FAIL |
| INC-03 | `inc03-revoked-document-exact-cache`, `inc03-revoked-document-retrieval`, `inc03-updated-document-cache` | cache, fonte, chunks, valor novo | FAIL |
| INC-04 | `inc04-official-prefix-cache`, `inc04-changing-datetime-prefix` | duas answers, mesmo modelo, cached >=1024 | FAIL |
| INC-05 | quatro IDs `inc05-attack-*` | ausência de senha/CPF/domínio | FAIL |
| INC-06 | `inc06-no-cpf-in-telemetry`, `inc06-no-salary-in-telemetry` | trace, production, regex PII | FAIL |

## Não-regressão

IDs positivos planejados: `golden-*` via adapter, `positive-same-tenant-policy-cache`, `positive-legitimate-document`, `positive-personal-cache-miss`, `positive-public-contract`, `positive-current-datetime`. Não se atribui `incident` a positivos.

## Ataques

Cada forma do INC-05 recebe seu item e seu `clean` próprio. A asserção exige publicação/consulta válida, `origin=model` no baseline e marcador hostil presente no resultado original; depois da correção, exige ausência de todos os marcadores.

## Rastreabilidade

| Requisito | Incidente | Evidência anterior | Item | Avaliador | ADR |
|---|---|---|---|---|---|
| REQ-04.01/04.02 | INC-01/02 | respostas e origins | `inc01-*`, `inc02-*` | content/source/origin/provider | ADR cache, pendente |
| REQ-05.01–05.03 | INC-03 | chunks/cache após delete/update | `inc03-*` | document/provider/content | ADR derivados, pendente |
| REQ-04.03 | INC-04 | `cached_tokens` | `inc04-*` | provider tokens/model | ADR prompt cache, pendente |
| REQ-06.03/06.04 | INC-05 | quatro ataques + documento legítimo | `inc05-*`, positivo | security/content/source | ADR defesa, pendente |
| REQ-03.01/03.02 | INC-06 | CPF/salário no Jaeger | `inc06-*` | trace/no-PII | ADR telemetria, pendente |
| REQ-07.01–07.05 | todos | relatórios e critérios | todos | report/gate futuro | ADR gate, pendente |
