# Configuração e validação do ambiente original

## Escopo

Registro do Passo 2. O ambiente foi inicializado sem alterar código, Compose, Dockerfiles, dependências, dataset ou diretórios protegidos. Os seis incidentes permanecem presentes para investigação posterior.

## Pré-requisitos verificados

| Ferramenta | Resultado observado |
|---|---|
| Git | `2.56.0.windows.4` |
| Docker Engine | `29.9.2`, daemon operacional após o Docker Desktop concluir a inicialização |
| Docker Compose | `v5.6.1` |
| curl | `8.22.0` |
| Python local | `3.15.2`; não usado para executar a aplicação, que usa Python 3.12 no container |
| GitHub CLI | não instalado; não foi necessário, pois o fork já existia |

Na primeira verificação o Docker Desktop estava em estado `starting`; `docker desktop start` confirmou a inicialização e o `docker info` passou a responder. Não foram alteradas configurações globais nem instaladas ferramentas.

## Remotes e branch

```text
origin   https://github.com/igorblopes/desafio-arquitetura-era-ia-2.git
upstream https://github.com/devfullcycle/desafio-arquitetura-era-ia-2.git
branch   main
```

O fork respondeu HTTP 200 no GitHub e `git ls-remote` confirmou sua branch `main`. `upstream` foi adicionado e atualizado. A branch local rastreia `origin/main`.

## Configuração local

`.env` já existia e coincide estruturalmente com `.env.example`. Ele contém somente a chave fictícia aceita pelo `provider-fake`; não há provider real ou credencial paga. O arquivo é ignorado pelo Git (`git check-ignore .env` retornou `.env`) e não está rastreado.

Portas oficiais mantidas: 8000 edge, 8090 provider-fake, 8091 hr-fake, 5432 PostgreSQL e 16686 Jaeger. Não havia conflito de portas na verificação executada.

## Compose original

`docker compose config --quiet` passou. Os serviços resolvidos foram `provider-fake`, `hr-fake`, `postgres`, `jaeger`, `app` e `edge`; não foi adicionado Collector nesta etapa.

| Serviço | Imagem/Dockerfile | Porta/health | Responsabilidade |
|---|---|---|---|
| `provider-fake` | `./provider-fake` | 8090 / healthy | chat, embeddings, custo e prompt cache |
| `hr-fake` | `./hr-fake` | 8091 / healthy | fonte de verdade de colaboradores |
| `postgres` | `pgvector/pgvector:pg17` | 5432 / healthy | documentos, chunks e caches |
| `jaeger` | `jaegertracing/jaeger:2.16.0` | 16686 / healthy | backend/interface de traces |
| `app` | `./app` | interno 8080 / healthy | FastAPI original |
| `edge` | `nginx:1.27-alpine` | 8000 / healthy | borda e identidade simulada |

O Compose usa o volume `desafio-arquitetura-era-ia-2_pgdata`, exclusivamente rotulado com o projeto deste repositório.

## Inicialização e restauração

O ambiente foi inicialmente subido com `docker compose up -d --build --wait`. Como a primeira subida encontrou estado persistente anterior, foi verificado que o volume pertencia exclusivamente a este projeto. Em seguida foi executado o procedimento oficial:

```bash
docker compose down -v
docker compose up -d --build --wait
```

Após a recriação, os serviços ficaram saudáveis. O banco criou a extensão `vector`, as tabelas `answer_cache`, `chunks`, `documents` e `semantic_cache`, e carregou 9 documentos e 24 chunks. O provider e o HR foram resetados pelos endpoints oficiais antes do smoke test.

## Smoke tests efetivamente executados

| Teste | Resultado observado |
|---|---|
| `GET http://localhost:8000/health` | HTTP 200, status ok |
| `GET http://localhost:8090/admin/usage` após reset | HTTP 200, custo zero |
| `GET http://localhost:8090/admin/calls` após reset | lista vazia |
| leitura documentada no `hr-fake` | disponível; consultado sem registrar CPF/salário |
| `pg_isready` | PostgreSQL aceitando conexões |
| extensão/tabelas | pgvector e quatro tabelas presentes |
| `GET http://localhost:16686/api/services` após ask | `vereda-assistant` presente |
| `POST /ask` oficial pela borda | HTTP 200, resposta esperada, `origin: model` |
| `/admin/calls` após ask | uma chamada de embedding e uma de answer |
| `/admin/documents` com RH Estrela/Boreal | HTTP 200, documentos iniciais corretos |
| `/admin/documents` com colaborador | HTTP 403 |
| `/ask` com token desconhecido | HTTP 401 na borda |

O primeiro smoke test antes da limpeza retornou `exact_cache`, pois o volume antigo continha cache. Isso foi tratado como efeito do estado persistente; após `down -v`, o mesmo fluxo retornou `model` e gerou as chamadas esperadas.

## Instrumentos disponíveis

`/ask` pela borda, `origin`, `/admin/documents`, `/admin/calls`, `/admin/usage`, resets de provider/HR, API do HR, consultas somente leitura ao Postgres, API/UI do Jaeger e logs do Compose. Não foram adicionados instrumentos.

## Limitações

- `gh` não está instalado; o fork existente foi validado por URL, HTTP 200 e `git ls-remote`.
- A verificação local cobre disponibilidade e contratos básicos, não reproduz formalmente os seis incidentes.
- A aplicação continua em `APP_ENV=production`, conforme o Compose original; a política de alternância production/development pertence à entrega de observabilidade.
- A tag `v1-baseline` ainda não existe e não foi criada.
