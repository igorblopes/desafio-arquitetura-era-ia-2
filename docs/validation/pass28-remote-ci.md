# Passo 28 — Homologação remota do CI

## Resultado executivo

O workflow foi homologado com duas execuções públicas reais no fork
`igorblopes/desafio-arquitetura-era-ia-2`: uma aprovação da aplicação corrigida
na `main` e uma reprovação causada pela reversão intencional do isolamento de
tenant do INC-01. A `main` permaneceu corrigida e o PR experimental foi fechado
sem merge.

## Referências

| Propriedade | Execução positiva | Execução negativa |
|---|---|---|
| Evento | `push` | `pull_request` |
| Branch | `main` | `experiment/ci-regression-inc01` |
| Commit | [`8d5e0f4`](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/commit/8d5e0f478c3c84a261a61eb0532ac279b27fd1d0) | [`ef4a3b7`](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/commit/ef4a3b7e5e720d34f7703336e30f8d68dfa13a44) |
| Run | [47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166) | [47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274) |
| Resultado | `success` | `failure` |
| Job | `Integrated quality gate: success` | `Integrated quality gate: failure` |
| Artefato | [quality-gate-reports-47538863166-1](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166/artifacts/15941465986) | [quality-gate-reports-47541713274-1](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274/artifacts/15941918253) |

O PR experimental foi [encerrado sem merge](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/pull/1).

## Estratégia e causalidade

A regressão foi derivada da correção histórica `6a67c85`, que introduziu o
isolamento dos caches exato e semântico por tenant. O commit experimental
`ef4a3b7` alterou somente `app/assistant/cache.py`, removendo os predicados de
tenant das duas leituras; o schema, workflow, gate, datasets, baseline e
fixtures protegidas permaneceram intactos.

Localmente, com ambiente limpo, os 35 testes isolados passaram, a aplicação
iniciou e o gate executou as 49 avaliações. O resultado foi `REJECTED`, exit
code `1`, com cinco avaliações distintas do INC-01 reprovadas:

- `inc01-cache-coexistence`;
- `inc01-exact-cache-cross-tenant`;
- `inc01-exact-cache-reverse-order`;
- `inc01-semantic-cache-cross-tenant`;
- `inc01-semantic-cache-reverse-order`.

No run remoto, as etapas de integridade, testes isolados, Compose, readiness e
reset dos simuladores passaram. A etapa oficial do gate falhou; o resumo e a
coleta de evidências passaram, os artefatos foram publicados e o cleanup foi
concluído. Os logs registram `DECISÃO FINAL: REJECTED`, `EXIT CODE: 1`, as
regras `INCIDENT_NOT_RESOLVED` e `NEW_EVALUATION_FAILED`, e as mesmas avaliações
do INC-01.

## Paridade e preservação

As duas execuções usaram o mesmo workflow, comando oficial, baseline e job.
O run positivo teve todas as etapas concluídas com sucesso; o negativo divergiu
somente na etapa do gate por causa da regressão. Ambos publicaram o mesmo tipo
de allowlist de evidências e executaram cleanup com `docker compose down -v
--remove-orphans`.

Após o experimento, a cópia local retornou à `main`, os containers e volumes
experimentais foram removidos, `origin/main` permaneceu em `8d5e0f4`, e a tag
`v1-baseline` permaneceu em `5438a096900ebc79d15015de7b8ab0a02a66b7d3`.
Os diretórios protegidos e a baseline não foram alterados.

## Limitações e riscos residuais

As URLs e artefatos são verificáveis, mas os artefatos do GitHub Actions têm
retenção de 14 dias. A existência do check não foi tratada como prova de
proteção automática contra merge: a configuração de branch protection não foi
alterada nesta etapa. A suíte comprova as regressões cobertas pelos seus itens,
não a ausência universal de regressões não modeladas.

## Status da Entrega 5

| Passo | Status |
|---|---|
| 25 — gate pareado | Implementado e aprovado localmente |
| 26 — validação adversarial | Executada e documentada |
| 27 — workflow CI | Implementado e executado em `push` e `pull_request` |
| 28 — homologação remota | Aprovada com evidências positiva e negativa reais |

Esta documentação não avança para os ADRs do Passo 29.
