# Infraestrutura AS-IS

## Serviços

| Serviço | Tecnologia/processo | Exposição | Estado |
|---|---|---|---|
| `edge` | nginx 1.27, configuração montada | host 8000 → 80 | volátil |
| `app` | Python 3.12, Uvicorn/FastAPI | interno 8080 | volátil |
| `provider-fake` | Python/FastAPI | host 8090 | memória |
| `hr-fake` | Python/FastAPI | host 8091 | memória |
| `postgres` | pgvector/pgvector:pg17 | host 5432 | volume `pgdata` |
| `jaeger` | jaegertracing/jaeger:2.16.0 | host 16686 | backend de traces |

`compose.yaml` declara health checks para Postgres e para os três serviços FastAPI; `app` depende de Postgres, provider, HR e Jaeger; edge depende de app saudável. A configuração original fixa `APP_ENV=production` e exporta OTLP diretamente para `http://jaeger:4318`.

## Inicialização observada

`app/assistant/main.py:20-23` chama, no lifespan, `telemetry.setup()`, `db.init()` e `knowledge.seed()`. `db.init()` cria extensão/tabelas e espera Postgres com tentativas; `knowledge.seed()` carrega arquivos apenas quando `documents` está vazio e indexa cada tenant. A aplicação só fica saudável depois desse fluxo.

## Estado e rede

Postgres é o único estado persistente explicitamente montado. Provider e HR guardam estado em memória. A rede interna usa nomes de serviço Compose; edge é a fronteira de entrada. Não existe Collector, gateway ou serviço de avaliação na arquitetura original.

## Evidência

`docker compose config --quiet` passou; a inicialização limpa deixou os seis serviços saudáveis. `pg_isready` aceitou conexões, pgvector e quatro tabelas estavam presentes, e `/api/services` do Jaeger listou `vereda-assistant` (`RUNTIME`, Passo 2).
