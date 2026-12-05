# Vereda RH — do incidente à arquitetura confiável

Assistente de RH multi-tenant em Python/FastAPI, com RAG, cache, telemetria e avaliações determinísticas. Este fork documenta seis correções arquiteturais: isolamento de cache, respostas pessoais atuais, consistência do índice, prompt caching, defesa contra conteúdo hostil e privacidade da telemetria.

O ambiente usa `provider-fake` e `hr-fake`, sem chave comercial ou dados reais. O objetivo é demonstrar propriedades observáveis e um gate que reprova regressões; não é certificação de segurança ou de produção.

## Início rápido

```bash
git clone https://github.com/igorblopes/desafio-arquitetura-era-ia-2.git
cd desafio-arquitetura-era-ia-2
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://localhost:8000/health
```

Saída esperada: `{"status":"ok"}`. Para encerrar ou restaurar o estado limpo:

```bash
docker compose down
docker compose down -v --remove-orphans
docker compose up -d --build --wait
curl -fsS -X POST http://localhost:8090/admin/reset
curl -fsS -X POST http://localhost:8091/admin/reset
```

O `-v` remove somente volumes descartáveis deste projeto.

## Pré-requisitos e configuração

| Dependência | Condição | Uso |
|---|---|---|
| Git | instalado | clone, tags e integridade |
| Docker + Compose | `docker compose` v2 | infraestrutura |
| Python | 3.12 | suíte e gate no host |
| Portas | 8000, 8090, 8091, 5432, 16686 livres | serviços publicados |

Verificação: `git --version`, `docker --version`, `docker compose version` e `python --version`.

`.env.example` contém a chave fictícia e estes valores:

| Variável | Padrão | Finalidade |
|---|---|---|
| `FAKE_OPENAI_KEY` | `sk-fake-openai-0001` | provider fake |
| `APP_ENV` | `production` | política de captura |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://otel-collector:4318` | OTLP |

O Compose injeta internamente `DATABASE_URL`; não são necessárias APIs externas.

## Ambientes e privacidade

`APP_ENV=production` impede conteúdo de pergunta, mensagens e resposta no trace. `APP_ENV=development` permite conteúdo para diagnóstico. Em ambos os ambientes o Collector redige CPF e salário antes do Jaeger. Para alternar, edite `.env` e recrie os serviços com `docker compose down` e `docker compose up -d --build --wait`. Restaure `APP_ENV=production` antes de avaliações.

Detalhes: [política de privacidade](docs/architecture/observability/privacy-policy.md).

## Arquitetura corrigida

```mermaid
flowchart LR
  U[Colaborador] --> E[Borda nginx]
  A[RH] --> E
  E --> APP[Assistente FastAPI]
  APP --> C[Cache exato/semântico]
  APP --> R[Retrieval + política de conteúdo]
  APP --> DB[(PostgreSQL + pgvector)]
  APP --> HR[hr-fake]
  APP --> P[provider-fake]
  APP --> O[OpenTelemetry Collector]
  O --> J[Jaeger]
  S[Suíte] --> E
  S --> G[Quality gate]
  B[(v1-baseline)] --> G
  CI[GitHub Actions] --> G
```

Cache, retrieval, prompt e política são módulos do processo `app`, não serviços separados. O fluxo de execução usa a borda; o fluxo de governança usa suíte, baseline, gate e CI. Veja [componentes](docs/architecture/as-is/components.md), [fluxos](docs/architecture/as-is/execution-flows.md) e [Collector](docs/architecture/observability/collector-integration.md).

## Serviços e contratos

| Serviço | Endereço | Finalidade |
|---|---|---|
| Borda | `localhost:8000` | entrada e identidade simulada |
| Provider fake | `localhost:8090` | chat, embeddings e uso |
| RH fake | `localhost:8091` | estado pessoal simulado |
| PostgreSQL/pgvector | `localhost:5432` | documentos, chunks e caches |
| Jaeger | `localhost:16686` | consulta de traces |
| Collector | interno `otel-collector:4318` | processamento OTLP |

| Rota | Autorização | Resultado |
|---|---|---|
| `POST /ask` | colaborador | `answer`, `sources`, `origin` |
| `GET/POST/DELETE /admin/documents` | RH | documentos do tenant |
| `GET /health` | qualquer | HTTP 200 |

Exemplo: `curl -fsS http://localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Com quantos dias de antecedência preciso pedir férias?"}'`.

`origin` é `exact_cache`, `semantic_cache` ou `model`. Tokens simulados incluem `tok-ana`, `tok-carlos`, `tok-bruno`, `tok-daniela`, `tok-rh-estrela` e `tok-rh-boreal`. O contrato detalhado está em [api-contracts.md](docs/architecture/as-is/api-contracts.md).

## Suíte, baseline e gate

Com Python 3.12, dependências instaladas e Compose saudável:

```bash
python -m pip install --requirement app/requirements.txt
python -m evals.runner --dataset all --prepare none --output evals/reports/all-current.json
python -m unittest discover -s evals/tests -q
python -m evals.gate --root . --environment production
```

O executor retorna `0` sem falhas, `2` para `FAIL` funcional e `3` para `ERROR`/configuração inválida. O gate compara IDs com `evals/baselines/v1-baseline.json`, reprova regressões históricas, incidentes, ataques, itens novos que não passam, erros de avaliador e baseline inválida. O relatório é `evals/reports/quality-gate.json`.

O gate retorna `0` para aprovação, `1` para reprovação funcional e `2` para erro
operacional. Ele verifica `/health` pela borda antes de qualquer preparação:
com `app` parado, registra `ERROR` e mantém o serviço parado. O padrão
`--prepare none` omite a preparação global; os perfis de isolamento por item
continuam ativos após essa verificação. `--prepare clean` também exige readiness
antes de recriar o ambiente. Cada falha mostra ID, estado na baseline, estado
atual e asserções com valores esperados/observados.

Datasets: `golden`, `regressions`, `non-regression`, `attacks`, `instrumentation`, `privacy`, `cache-isolation`, `cache-policy` e `knowledge-consistency`. Consulte [evals/README.md](evals/README.md), [quality gate](docs/architecture/evaluation/quality-gate.md) e [ADR-0007](docs/adr/0007-quality-gate.md).

## Incidentes e correções

| Incidente | Tratamento | Diagnóstico e decisão |
|---|---|---|
| INC-01 — cache entre tenants | cache exato/semântico por tenant | [INC-01](docs/incidents/INC-01.md), [ADR-0001](docs/adr/0001-cachear-apenas-respostas-compartilhaveis.md) |
| INC-02 — resposta pessoal indevida | bypass pessoal e HR atual | [INC-02](docs/incidents/INC-02.md), [ADR-0001](docs/adr/0001-cachear-apenas-respostas-compartilhaveis.md) |
| INC-03 — derivados obsoletos | reconciliação e invalidação | [INC-03](docs/incidents/INC-03.md), [ADR-0002](docs/adr/0002-reconciliar-documentos-e-derivados.md) |
| INC-04 — prompt caching | prefixo estático antes da data/hora | [INC-04](docs/incidents/INC-04.md), [ADR-0003](docs/adr/0003-estabilizar-prefixo-do-prompt.md) |
| INC-05 — conteúdo hostil | filtro, sanitização e output fora do modelo | [INC-05](docs/incidents/INC-05.md), [ADR-0004](docs/adr/0004-filtrar-conteudo-hostil-do-rag.md) |
| INC-06 — PII na telemetria | captura por ambiente, redaction e Collector | [INC-06](docs/incidents/INC-06.md), [ADR-0005](docs/adr/0005-redigir-telemetria-conforme-ambiente.md), [ADR-0006](docs/adr/0006-centralizar-exportacao-no-collector.md) |

Homologação integrada: [Passo 24](docs/validation/pass24-integrated-homologation.md).

## Observabilidade

O fluxo é `app → otel-collector:4318 → jaeger:4317`. Valide a configuração com `docker compose run --rm --no-deps otel-collector validate --config=/etc/otelcol-contrib/config.yaml` e depois `docker compose up -d --build --wait`.

Uma requisição que chega ao modelo produz spans de cache, retrieval e modelo. O span raiz inclui `app.tenant_id` e `app.origin`; o span do modelo inclui `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens`. Consulte [Jaeger](http://localhost:16686), o [catálogo de spans](docs/architecture/observability/instrumentation.md) e a [validação de INC-06](docs/architecture/observability/inc06-validation.md).

## ADRs, threat model e rastreabilidade

| ADR | Nível | Decisão |
|---|---|---|
| ADR-0001 | software | cache por tenant e bypass de respostas pessoais |
| ADR-0002 | solução | reconciliar documentos e derivados |
| ADR-0003 | software | prefixo estável do prompt |
| ADR-0004 | solução | filtrar conteúdo hostil fora do modelo |
| ADR-0005 | solução | captura por ambiente e redaction |
| ADR-0006 | solução | exportação centralizada no Collector |
| ADR-0007 | solução | gate pareado e fail-closed |

Índice: [docs/adr](docs/adr/README.md). O [threat model](docs/threat-model.md) cobre LLM01, LLM02, LLM04 e LLM08 do OWASP Top 10 for LLM Applications 2025, com riscos residuais explícitos. A rastreabilidade está em [docs/traceability](docs/traceability/README.md) e sua [validação](docs/validation/traceability-validation.md).

## Integração contínua e evidências reais

O [workflow](.github/workflows/quality-gate.yml) executa em `push`, `pull_request` e acionamento manual; valida integridade, testa, sobe Compose, executa o gate, publica evidência segura e faz cleanup.

- Main aprovada: [run 47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166), commit `8d5e0f4`.
- Regressão deliberada do INC-01: [run 47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274), commit `ef4a3b7`, PR [#1](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/pull/1), fechado sem merge.

São evidências históricas homologadas no Passo 28; uma execução posterior só deve ser chamada aprovada depois de concluída no [painel do workflow](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions).

## Diagnóstico, limites e integridade

Para investigar uma resposta, compare `answer`, `origin`, `sources`, chamadas do provider (`/admin/calls`), uso (`/admin/usage`), banco e trace. Não use `/ask` como healthcheck antes de avaliação, pois aquece caches.

O projeto não comprova autenticação real, ACL/retenção do Jaeger, permission-aware vector store, resistência a toda prompt injection, branch protection ou segurança universal. Consulte [gaps e pendências](docs/traceability/gaps-and-pending-items.md) e o [threat model](docs/threat-model.md).

O candidato está na branch `main`. O commit original é `465b4efc19c37871ea71ff9b55c522fb255d4180`. A tag anotada `v1-baseline` permanece em `5438a096900ebc79d15015de7b8ab0a02a66b7d3` e referencia o commit `141ee20edac3599722c4b55197f90d4b4a42e0cd`; a baseline tem SHA-256 canônico `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156`. As correções do gate preservam os serviços protegidos, o golden, as fixtures e a baseline histórica. Consulte a [revalidação complementar](docs/validation/gate-revalidation.md).

## Governança e referências

- [Validação documental do Passo 32](docs/validation/final-documentation-validation.md)
- [Validação do threat model](docs/validation/threat-model-validation.md)
- [Validação dos ADRs](docs/validation/adr-validation.md)
- [Homologação independente em clone limpo](docs/validation/clean-clone-homologation.md)
- [Auditoria final de aceite e liberação](docs/validation/final-acceptance-audit.md)
- [Homologação remota do CI](docs/validation/pass28-remote-ci.md)
- [Matriz de requisitos](docs/planning/requirements-matrix.md)
- [Critérios de aceite](docs/planning/acceptance-criteria.md)
- [Enunciado original](https://github.com/devfullcycle/desafio-arquitetura-era-ia-2/blob/465b4efc19c37871ea71ff9b55c522fb255d4180/README.md)
