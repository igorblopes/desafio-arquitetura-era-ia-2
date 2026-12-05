# Contratos de integração

## Assistant Client

Base `http://localhost:8000`; todas as operações passam pela borda. Usa `Authorization: Bearer <token>`, JSON UTF-8 e timeout de leitura de 20s. `GET /health`, `POST /ask`, `GET/POST/DELETE /admin/documents` validam status, JSON e contrato público. Escritas não são repetidas quando o resultado é desconhecido.

## Provider Client

Base `http://localhost:8090`; `GET /admin/calls?last=N`, `GET /admin/usage` e `POST /admin/reset`. Snapshots guardam timestamp, task, model, input/output/cached tokens, custo e duração. Reset é repetível; chamadas são comparadas por delta para não confundir indexação com perguntas.

## HR Client

Base `http://localhost:8091`. Leitura `GET /tenants/{tenant}/employees/{employee_id}`; alteração `PATCH /admin/tenants/{tenant}/employees/{employee_id}`; restauração `POST /admin/reset`. Nenhuma API inventada.

## Jaeger Client

Base `http://localhost:16686`; `GET /api/services` e `GET /api/traces?service=vereda-assistant&limit=500`. Polling limitado, timeout explícito e seleção por execução/janela. O cliente nunca grava dumps brutos no relatório.

## Retries

Leituras idempotentes podem ter poucos retries com backoff. Escritas (`ask`, publish, delete, PATCH) não têm retry automático. Polling de traces é repetido até timeout, mas ausência de trace não vira PASS. Health pode aguardar a subida.
