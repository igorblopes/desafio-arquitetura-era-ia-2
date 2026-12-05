# Instrumentação por etapa e GenAI

## Decisão arquitetural

O span `assistant.ask` é o span raiz canônico de negócio. Ele é criado no
endpoint `/ask` e recebe a atribuição da requisição (`app.tenant_id` e,
quando há resposta funcional, `app.origin`). Os demais spans são criados nas
funções que executam a operação real e herdam o contexto corrente do SDK.

```mermaid
flowchart TD
    ROOT["assistant.ask"] --> EXACT["cache.exact.lookup"]
    ROOT --> EMB["embedding.generate"]
    ROOT --> SEM["cache.semantic.lookup"]
    ROOT --> HR["hr.fetch_employee"]
    ROOT --> RET["knowledge.retrieve"]
    ROOT --> PROMPT["prompt.build"]
    ROOT --> LLM["llm.chat"]
    ROOT --> STORE1["cache.exact.store"]
    ROOT --> STORE2["cache.semantic.store"]
```

O diagrama mostra as operações possíveis. Cache hit exato encerra a requisição
antes de embedding; cache semântico encerra antes de retrieval e modelo. Não
são criados spans para operações não executadas.

## Catálogo

| Span | Operação | Pai | Condição | Atributos principais |
|---|---|---|---|---|
| `assistant.ask` | requisição de negócio | nenhum | todo `/ask` | `app.tenant_id`, `app.origin` |
| `cache.exact.lookup` | consulta exata | `assistant.ask` | pergunta corporativa | `app.cache.type`, `app.cache.hit` |
| `embedding.generate` | embedding | `assistant.ask` | após miss exato; também no seed | `gen_ai.request.model`, `gen_ai.usage.input_tokens` |
| `cache.semantic.lookup` | consulta vetorial | `assistant.ask` | após miss exato em pergunta corporativa | `app.cache.type`, `app.cache.hit`, similaridade quando hit |
| `hr.fetch_employee` | consulta pessoal | `assistant.ask` | pergunta pessoal com empregado | `app.tenant_id`, `app.hr.found` |
| `knowledge.retrieve` | retrieval | `assistant.ask` | caminho até o modelo | `app.tenant_id`, `app.retrieval.result_count` |
| `prompt.build` | construção das mensagens | `assistant.ask` | caminho até o modelo | quantidade de chunks e presença de contexto RH |
| `llm.chat` | chamada de geração | `assistant.ask` | resposta `model` | atributos GenAI obrigatórios |
| `cache.exact.store` | persistência exata | `assistant.ask` | após resposta corporativa do modelo | `app.cache.type` |
| `cache.semantic.store` | persistência semântica | `assistant.ask` | após resposta corporativa do modelo | `app.cache.type` |

As operações técnicas usam `telemetry.mark_error()` para registrar exceção e
status de erro antes de relançar a exceção original. O comportamento HTTP e os
contratos da aplicação permanecem inalterados.

## Atributos GenAI

O span `llm.chat` recebe os valores do objeto `usage` retornado pelo provider:

| Atributo | Fonte | Tratamento |
|---|---|---|
| `gen_ai.request.model` | `config.CHAT_MODEL` e request ao provider | sempre presente no span da chamada |
| `gen_ai.usage.input_tokens` | `usage.prompt_tokens` | registrado somente se retornado |
| `gen_ai.usage.output_tokens` | `usage.completion_tokens` | registrado somente se retornado |
| `gen_ai.usage.cache_read.input_tokens` | `usage.prompt_tokens_details.cached_tokens` | zero é preservado; ausência não é inventada |

Embeddings usam span separado e não misturam seus tokens com os da geração de
resposta. A documentação oficial define que `cache_read.input_tokens` é parte
dos tokens de entrada; por isso a comparação é feita diretamente com
`cached_tokens` do provider ([GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/)).

## Matriz dos caminhos

| Span | Exato | Semântico | Corporativo | Pessoal |
|---|---:|---:|---:|---:|
| `assistant.ask` | sim | sim | sim | sim |
| `cache.exact.lookup` | sim | sim | sim | não: bypass pessoal |
| `embedding.generate` | não | sim | sim | sim |
| `cache.semantic.lookup` | não | sim | sim | não: bypass pessoal |
| `knowledge.retrieve` | não | não | sim | sim |
| `hr.fetch_employee` | não | não | não | sim |
| `prompt.build` | não | não | sim | sim |
| `llm.chat` | não | não | sim | sim |
| `cache.*.store` | não | não | sim | não: resposta pessoal não persiste |

## Avaliação automatizada

`evals/datasets/instrumentation.jsonl` cobre os quatro caminhos. Os avaliadores
`trace_path_matches` verificam a presença/ausência dos spans e os atributos do
span raiz; `trace_genai_usage_matches_provider` compara os quatro atributos do
span `llm.chat` com a última chamada `answer` observada em `/admin/calls`.
O cliente Jaeger aguarda o settle do `BatchSpanProcessor` para evitar aprovar
um trace parcial.

Execução:

```powershell
python -m evals.runner --dataset instrumentation --prepare none --output evals/reports/post-instrumentation.json
```

Resultado observado: 4 PASS, 0 FAIL, 0 ERROR. Exemplos confirmados: chamada
corporativa com `gpt-fake-large`, 1.646 tokens de entrada, 32 de saída e 0
cacheados; consulta pessoal com 1.714 tokens de entrada, 20 de saída e 0
cacheados. Os valores foram lidos do provider e do Jaeger, não calculados ou
inventados pela instrumentação.

## Riscos e limites

Em `production`, `app.prompt`, `app.answer`, `app.question` e os atributos de
mensagens não são criados. Em `development`, as mensagens permanecem disponíveis
para investigação, enquanto o Collector redige CPF e salário antes do Jaeger.
Detalhes da política estão em `privacy-policy.md`; a homologação definitiva do
INC-06 permanece para o Passo 18.
