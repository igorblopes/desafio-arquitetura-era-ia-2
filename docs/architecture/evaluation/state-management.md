# Gerenciamento de estado

## Inventário

| Estado | Local | Natureza | Restauração |
|---|---|---|---|
| documentos/chunks/embeddings | PostgreSQL | persistente | `down -v/up --wait` |
| exact/semantic cache | PostgreSQL | persistente | recriação do volume |
| HR | hr-fake | volátil | `POST /admin/reset` |
| calls/usage/prefixes | provider-fake | volátil | `POST /admin/reset` |
| traces | Jaeger | backend/volátil no Compose | recriação do serviço + correlação |
| APP_ENV/endpoints | Compose | configuração | configuração versionada |

## Perfis

- `clean`: volume novo, documentos originais, caches vazios, provider/HR resetados e Jaeger correlacionável;
- `provider_reset`: somente provider; válido para INC-04 quando DB já foi controlado;
- `hr_reset`: somente HR; nunca implica limpeza de cache;
- `scenario_managed`: estado preservado entre etapas de um cenário;
- `trace_scoped`: evidências selecionadas por execução/janela/atributos.

## Isolamento

O padrão para ataques, INC-03, INC-06 e cenários que alteram documentos é `clean`. INC-01/02 exigem estado compartilhado dentro do cenário, mas isolamento entre cenários. Golden mantém ordem original. Remover documento por API não basta devido à falha do INC-03.

Restauração usa `try/finally`; escrita desconhecida não é repetida automaticamente. `docker compose down -v` só é permitido após validar projeto, volume e diretório do desafio; nunca usar `docker system prune` ou SQL destrutivo como default.

## Estratégias especiais

- INC-04: reset provider imediatamente antes, duas perguntas diferentes, mesmo modelo, intervalo menor que 5 minutos, delta de `answer` e `cached_tokens`.
- INC-05: quatro volumes/cenários independentes e roteiro sequencial adicional, nunca usar resposta hostil anterior como prova.
- INC-06: trace selecionado por execução; evidência redigida; ausência de Jaeger é `ERROR`.
