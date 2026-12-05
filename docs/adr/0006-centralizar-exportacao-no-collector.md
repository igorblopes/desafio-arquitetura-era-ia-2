# ADR-0006 — Centralizar a exportação de traces no Collector

- Status: aceita
- Data: 2026-12-05
- Nível: solução

## Contexto

A observabilidade do assistente precisava de spans de cache, retrieval, modelo
e atributos GenAI, mas a aplicação não deveria conhecer múltiplos destinos nem
exportar diretamente ao Jaeger. O Collector também fornece o ponto único onde
redação e batching podem ser aplicados.

## Opções consideradas

1. Exportar diretamente da aplicação ao Jaeger: rejeitada; mistura emissão e
   processamento e cria bypass da redação.
2. Adicionar um backend de observabilidade externo: rejeitada neste escopo;
   introduziria dependência e custo não exigidos.
3. OTLP/HTTP da aplicação para Collector e OTLP/gRPC do Collector para Jaeger:
   adotada.

## Decisão

O `app` exporta somente para `otel-collector:4318`; o Collector aplica
`transform/redact_pii`, `batch` e exporta para `jaeger:4317`. A configuração é
versionada em `otel/collector-config.yaml`, com health check interno e sem
publicação de OTLP do Collector para o host.

## Consequências

Há uma fronteira clara para processamento futuro, redaction e troca de backend,
com Jaeger preservado para consulta local. O Collector é uma dependência
operacional: sua indisponibilidade pode impedir novos traces, embora a
aplicação continue respondendo; filas duráveis e alta disponibilidade ficam
fora deste escopo.

## Evidência

- Implementação: `compose.yaml`, `otel/collector-config.yaml` e
  `app/assistant/telemetry.py`.
- Validação: `docker compose config`, validação do binário do Collector,
  trace `vereda-assistant` no Jaeger e teste de ausência de bypass no Passo 18.
- Requisitos: REQ-03.01, REQ-03.02, REQ-03.04 e REQ-08.05. Documento de apoio:
  [`collector-integration.md`](../architecture/observability/collector-integration.md).
