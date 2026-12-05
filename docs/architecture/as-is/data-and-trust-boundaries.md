# Dados e fronteiras de confiança AS-IS

## Classificação

| Dado | Origem | Componentes que manipulam |
|---|---|---|
| Pergunta | colaborador | edge, app, prompt, trace, provider |
| Identidade tenant/employee/role | edge | app, retrieval, HR |
| Política corporativa | RH/Markdown | documents, chunks, prompt, provider, cache |
| Dados pessoais | HR fake | app, prompt, provider, cache/trace por derivação |
| Resposta/fontes | provider/app | HTTP, caches, trace |
| Uso/custo | provider fake | `/admin/calls`, `/admin/usage` |

## Fronteiras

```mermaid
flowchart LR
  U[Usuário] -->|pergunta/token| E[Edge: trust boundary]
  E -->|headers identidade| A[App]
  RH[RH publica conteúdo] --> A
  A -->|consulta| H[HR fake: fonte pessoal]
  A -->|contexto| P[Provider: dado + instrução no mesmo canal]
  A -->|SQL| DB[(Postgres/pgvector)]
  A -->|OTLP direto| J[Jaeger: acesso engenharia]
```

Documentos publicados pelo RH são tratados como contexto confiável pela implementação, embora o requisito de segurança os trate como conteúdo potencialmente hostil. Caches persistem respostas sem identidade explícita. Telemetria atravessa a fronteira da aplicação para um backend acessível à engenharia. Esses são pontos de investigação para INC-01, INC-02, INC-05 e INC-06.
