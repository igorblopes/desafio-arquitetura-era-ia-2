# Política de captura e redação

## Decisão

A proteção usa duas camadas complementares:

```mermaid
flowchart TD
    R["/ask"] --> A["Aplicação"]
    A --> P{"APP_ENV"}
    P -->|production| M1["Somente metadados"]
    P -->|development| M2["Metadados + mensagens"]
    M1 --> C["Collector OTLP/HTTP"]
    M2 --> C
    C --> T["transform/redact_pii"]
    T --> B["batch"]
    B --> J["Jaeger"]
```

Em `production`, a aplicação não cria `app.question`, `app.prompt`,
`app.answer`, `gen_ai.input.messages` nem `gen_ai.output.messages`. Em
`development`, as mensagens system/user e a resposta são capturadas no span
`llm.chat` para investigação. A data dinâmica continua sendo produzida pelo
prompt existente e aparece apenas nesse conteúdo de desenvolvimento.

Em ambos os ambientes, o Collector aplica `transform/redact_pii` antes do
`batch` e do exporter. A aplicação não tem rota alternativa para o Jaeger.

## Classificação

| Informação | Production | Development | Proteção |
|---|---|---|---|
| tenant, origem, modelo | preservada | preservada | metadado operacional |
| tokens input/output/cache | preservados | preservados | valor do provider |
| pergunta, prompt, resposta | não capturados | capturados | redaction no Collector |
| mensagens system/user | não capturadas | capturadas | redaction no Collector |
| data/hora do prompt | não exportada como conteúdo | preservada na mensagem | redaction sem remover contexto |
| CPF | não capturado pela aplicação | pode estar no contexto da aplicação | redigido no Collector |
| salário monetário | não capturado pela aplicação | pode estar no contexto da aplicação | redigido no Collector |

## Transform Processor

O processor `transform/redact_pii` usa `error_mode: ignore`, para que um
atributo ausente não descarte o trace. As regras são aplicadas nos atributos
que podem transportar conteúdo (`app.question`, `app.prompt`, `app.answer`,
`gen_ai.input.messages` e `gen_ai.output.messages`):

- CPF formatado `000.000.000-00`;
- CPF com onze dígitos;
- valores monetários no formato brasileiro `R$ 0.000,00`.

As substituições são `[REDACTED_CPF]` e `[REDACTED_SALARY]`. A regra é
independente de `APP_ENV` e ocorre antes do exporter OTLP/gRPC para o Jaeger.

## Configuração única

`APP_ENV` é a única chave de ambiente da política. O Compose usa
`${APP_ENV:-production}`; `.env.example` declara `APP_ENV=production`. Valores
aceitos são exatamente `production` e `development` após normalização de caixa e
espaços. Valores vazios ou inválidos fazem a aplicação falhar cedo com mensagem
explícita, evitando um modo de captura indefinido.

Exemplos:

```powershell
$env:APP_ENV = "production"
docker compose up -d --build --wait

$env:APP_ENV = "development"
docker compose up -d --build --wait
```

## Evidências

O dataset `evals/datasets/privacy.jsonl` validou os dois ambientes: 2 itens,
2 PASS, 0 FAIL e 0 ERROR. Em production não apareceram chaves de conteúdo;
em development apareceram mensagens system/user, a data/hora e os mesmos
metadados operacionais. Em ambos, as contagens de CPF e salário no Jaeger foram
zero. Um span sintético enviado diretamente ao endpoint do Collector também
retornou sem os valores originais e com os marcadores de redação, comprovando a
responsabilidade centralizada.

A suíte integral final executou 39 itens: 26 PASS, 13 FAIL e 0 ERROR. Os 30
itens históricos fora do INC-06 mantiveram status e checks; os três checks
históricos de privacidade do INC-06 passaram após a implementação. A baseline
continua sendo usada apenas como referência histórica e não foi sobrescrita.

O Passo 17 não altera o prompt, os dados funcionais do RH, caches, retrieval,
provider ou contratos HTTP. A homologação integrada definitiva do INC-06 fica
para o Passo 18.
