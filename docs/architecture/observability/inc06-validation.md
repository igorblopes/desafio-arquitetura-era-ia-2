# Homologação do INC-06 — Passo 18

## Escopo e referência

Homologação executada sobre o commit `e5de5ebe6e7fe046f3c3394f8dcf6b573674b9c7`,
com a tag histórica `v1-baseline` preservada. A configuração efetiva do
Compose usa `otel/opentelemetry-collector-contrib:0.166.0`, receiver OTLP/HTTP,
`transform/redact_pii`, `batch` e exporter OTLP/gRPC para Jaeger.

## Matriz consolidada

| Propriedade | Production esperado | Development esperado | Production observado | Development observado |
|---|---|---|---|---|
| Traces disponíveis | sim | sim | PASS | PASS |
| Span raiz e etapas | presentes | presentes | PASS | PASS |
| Tenant e origem | corretos | corretos | PASS | PASS |
| Atributos GenAI | preservados | preservados | PASS e provider correlacionado | PASS e provider correlacionado |
| Pergunta/prompt/resposta | não capturados | capturados | ausência comprovada | mensagens presentes |
| Mensagem system/user | ausente | presente | ausência comprovada | presente no `gen_ai.input.messages` |
| Data/hora nas mensagens | não exportada | preservada | não capturada | presente e dinâmica |
| CPF no Jaeger | zero | zero | zero | zero |
| Salário no Jaeger | zero | zero | zero | zero |
| Redação no Collector | ativa | ativa | PASS | PASS |
| Bypass ao Jaeger | ausente | ausente | ausente | ausente |

## Evidências executadas

- `docker compose config`: aplicação aponta para `otel-collector:4318` e não há
  endpoint direto para Jaeger.
- Validação do binário real do Collector: configuração aceita, incluindo
  `transform/redact_pii`.
- `evals/reports/inc06-resolution.json`: 2/2 itens de privacidade PASS.
- `evals/reports/post-inc06-validation.json`: 4/4 itens de instrumentação PASS.
- `evals/reports/post-inc06-validation-repeat.json`: suíte integral com 39 itens,
  26 PASS, 13 FAIL e 0 ERROR.
- Um span sintético enviado diretamente ao receiver continha CPF e salário
  fictícios antes do Collector; no Jaeger, os valores originais estavam ausentes,
  os marcadores `[REDACTED_CPF]` e `[REDACTED_SALARY]` estavam presentes e os
  atributos operacionais foram preservados.
- `APP_ENV=production` foi confirmado no container após a restauração final.

## Comparação com a baseline

Os 33 itens históricos foram comparados por item e por status de check. Os 30
itens fora do INC-06 permaneceram idênticos. Os três checks históricos de
privacidade do INC-06 passaram após a correção:

- ausência de CPF;
- ausência de salário;
- ausência de conteúdo em production.

Os seis itens novos de instrumentação/privacidade passaram. A baseline não foi
alterada nem regenerada.

## Causa raiz e controle

| Causa raiz do INC-06 | Controle homologado |
|---|---|
| Conteúdo capturado indiscriminadamente | `CAPTURE_CONTENT` condicionado a `APP_ENV` |
| Production fixo no Compose | `${APP_ENV:-production}` com fonte única |
| CPF e salário presentes no contexto pessoal | Transform Processor com OTTL antes do exporter |
| Collector sem responsabilidade comprovada | Span sintético direto ao receiver e consulta no Jaeger |
| Perda de investigação em development | Mensagens system/user, data e metadados preservados |

## Resultado

O INC-06 está resolvido no escopo da Entrega 3. Permanecem fora do escopo os
incidentes INC-01 a INC-05 e os riscos gerais de dados sensíveis que não foram
modelados como CPF ou salário nesta etapa. A próxima etapa do repositório é o
Passo 19, sem alterações adicionais de negócio antecipadas.
