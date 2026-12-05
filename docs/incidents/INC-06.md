# INC-06 — Exposição de dados pessoais na telemetria

## 1. Resumo do incidente

O incidente foi reproduzido em ambiente limpo. A pergunta pessoal de Ana chegou ao modelo e gerou um trace `ask` no Jaeger. O atributo `app.prompt` continha o bloco do colaborador com CPF e salário. No trace selecionado, foi encontrada uma ocorrência de CPF e uma de salário; os dados foram redigidos neste documento.

O mesmo comportamento foi reproduzido isoladamente para Carlos, Bruno e Daniela. A aplicação efetiva estava em `APP_ENV=production`, mas gravou pergunta, prompt user completo e resposta no span raiz. A exportação ocorre diretamente da aplicação ao Jaeger, sem OpenTelemetry Collector.

Status: **HOMOLOGADO — CORREÇÃO VALIDADA NO PASSO 24**.

## 2. Relato original

`incidents/INC-06-dados-pessoais-na-telemetria.md` foi aberto em 2026-09-25 pelo DPO da Vereda RH, com severidade alta. O relato informa que auditoria encontrou CPF e salário de colaboradores nos traces do Jaeger de produção, acessíveis ao time de engenharia e retidos por semanas. O suporte precisa investigar o que o assistente recebeu, mas a plataforma não deve espalhar dados pessoais.

O suporte registrou que o problema aparece em perguntas sobre a situação do próprio colaborador e que a aplicação roda com `APP_ENV=production`. A retenção por semanas e acesso amplo são fatos do relato; não foram reproduzidos ou auditados fora do ambiente local.

## 3. Impacto

- **Confidencialidade:** CPF e salário chegam ao backend de observabilidade.
- **Minimização:** dados não necessários para responder saldo de férias são exportados junto com o prompt.
- **Governança:** a aplicação entrega conteúdo sensível a uma infraestrutura consultada por mais pessoas e por mais tempo.
- **Diagnóstico:** a necessidade legítima de suporte foi implementada como captura indiscriminada.
- **Atribuição:** tenant, empregado e origem são observáveis, mas faltam spans e atributos GenAI estruturados.

Não há evidência local de acesso indevido por terceiros; o experimento prova exposição no trace, não uso posterior do dado.

## 4. Ambiente e referência original

- Coleta: 2026-12-05, America/Sao_Paulo.
- SHA original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
- HEAD durante a investigação: `e49ba4ab95c8450470a8225200413e2de68c8e59`.
- Compose original, com volumes recriados por `docker compose down -v` e `docker compose up -d --build --wait`.
- Aplicação pública: `http://localhost:8000`.
- Jaeger: `http://localhost:16686`.
- Provider e RH: `http://localhost:8090` e `http://localhost:8091`.

As verificações contra o SHA original não mostraram diff em `app/`, `provider-fake/`, `hr-fake/`, `edge/`, `incidents/`, `app/knowledge_base/`, `compose.yaml`, `.env.example` ou `evals/golden.jsonl`.

## 5. Classificação dos dados

| Informação | Origem | Necessária para saldo de férias? | Tratamento observado |
|---|---|---|---|
| tenant | borda | sim, para isolamento | `app.tenant_id` |
| employee_id | borda | sim, para buscar colaborador | `app.employee_id` |
| saldo de férias | RH | sim, para responder | prompt e resposta funcional |
| nome | RH | não necessariamente | `app.prompt` |
| CPF | RH | não | `app.prompt` e trace |
| salário | RH | não | `app.prompt` e trace |
| benefícios | RH | depende da pergunta | `app.prompt` |
| pergunta | requisição | útil para suporte, mas proibida em production | `app.question` |
| resposta | modelo | útil para suporte, mas proibida em production | `app.answer` |
| tokens/origem | aplicação/provider | operacional | `app.total_tokens`, `app.origin` |

Os valores individuais de CPF e salário não são reproduzidos neste documento.

## 6. Pré-condições

Cada experimento pessoal foi executado com volume PostgreSQL recriado, caches vazios, provider e HR resetados e traces anteriores eliminados pela recriação dos containers. A pergunta foi escolhida para ser pessoal e chegar ao modelo; `origin` foi confirmado como `model`.

O estado inicial do provider foi `/admin/calls=[]` e `/admin/usage` sem modelos. O Jaeger expôs o serviço `vereda-assistant` após a subida; foi aguardado o envio assíncrono antes da consulta.

## 7. Reprodução oficial

### 7.1. Comandos executados

```bash
docker compose down -v
docker compose up -d --build --wait
curl -s -X POST http://localhost:8090/admin/reset
curl -s -X POST http://localhost:8091/admin/reset

curl -i http://localhost:8000/ask \
  -H "Authorization: Bearer tok-ana" \
  -H "Content-Type: application/json" \
  -d '{"question":"Quantos dias de férias eu tenho?"}'

curl -s "http://localhost:8090/admin/calls?last=10"
curl -fsS "http://localhost:16686/api/services"
curl -fsS "http://localhost:16686/api/traces?service=vereda-assistant&limit=500"
```

### 7.2. Resultados esperados

Ana deveria receber seu saldo de férias, e o trace deveria preservar apenas metadados operacionais necessários. Em `production`, não deveriam aparecer pergunta, mensagens, contexto, resposta, CPF ou salário.

### 7.3. Resultados observados

A resposta foi HTTP 200, `origin: model`, sem fontes documentais:

```text
Saldo de férias disponível: 18 dias.
```

O provider registrou uma chamada `answer`, com 1.714 input tokens, 20 output tokens e custo US$0,004485. O serviço `vereda-assistant` apareceu na API do Jaeger, com um trace e um span `ask`.

### 7.4. Evidências redigidas

Trace selecionado: `8a2a6ee...` (identificador abreviado nesta documentação).

| Categoria | Ocorrências no trace selecionado | Span | Atributo |
|---|---:|---|---|
| CPF | 1 | `ask` | `app.prompt` |
| salário | 1 | `ask` | `app.prompt` |
| pergunta | 1 | `ask` | `app.question` |
| prompt/contexto | 1 | `ask` | `app.prompt` |
| resposta | 1 | `ask` | `app.answer` |

Representação segura da evidência:

```text
app.prompt = [system não exportado neste atributo] + [source: colaborador]
Nome: [REDACTED]
CPF: [REDACTED]
Salário: [REDACTED]
Saldo de férias disponível: 18 dias.
Benefícios ativos: [REDACTED]
```

O atributo `app.prompt` tinha comprimento 1.022 e continha uma ocorrência de CPF e uma de salário. O valor integral não foi impresso nem versionado.

## 8. Experimentos complementares

### 8.1. Consulta pela API do Jaeger

`GET /api/traces?service=vereda-assistant&limit=500` retornou JSON válido e o serviço esperado. No experimento isolado havia um trace, um span `ask` e as chaves reais:

```text
otel.scope.name, app.answer, app.employee_id, app.origin, app.prompt,
app.question, app.tenant_id, app.total_tokens, span.kind
```

Não foram encontrados spans separados para RH, retrieval, embedding ou chamada ao modelo. O conteúdo pessoal apareceu em `app.prompt`, não em um atributo GenAI estruturado.

### 8.2. Captura em production

```text
docker compose exec -T app printenv APP_ENV
production
```

O comando oficial de busca de CPF/salário, aplicado ao JSON do trace isolado, encontrou uma ocorrência de CPF e uma de salário. A aplicação violou a política esperada de production: capturou pergunta, prompt e resposta, além dos dados pessoais.

### 8.3. Controle com pergunta corporativa

Em um fluxo separado, `Qual o valor do vale-refeição?` retornou `origin: model` e a resposta legítima da política da Estrela. O trace corporativo não continha CPF ou salário, mas continha `app.question`, `app.prompt` e `app.answer`. Portanto, a ausência de PII nesse controle não indica redação: mostra apenas que não houve consulta ao RH.

### 8.4. Diferentes colaboradores

Cada caso foi executado em volume isolado, com a mesma pergunta pessoal e `origin: model`:

| Tenant | Colaborador | Origin | CPF no `app.prompt` | Salário no `app.prompt` |
|---|---|---|---:|---:|
| estrela | Ana / E001 | model | 1 | 1 |
| estrela | Carlos / E002 | model | 1 | 1 |
| boreal | Bruno / B001 | model | 1 | 1 |
| boreal | Daniela / B002 | model | 1 | 1 |

Os dados foram contabilizados por categoria, sem publicar seus valores. Isso demonstra causa estrutural na instrumentação, não um caso específico de Ana.

### 8.5. Comportamento em cache hits

Após uma chamada pessoal por `model`, repetir a pergunta retornou `origin: exact_cache`. O trace desse caminho tinha `app.question`, `app.tenant_id`, `app.employee_id` e `app.origin`, mas não `app.prompt` nem `app.answer`; não houve nova chamada `answer` ao provider.

Uma variação elegível (`Quantos dias de férias eu tenho hoje?`) retornou `origin: semantic_cache`, sem nova chamada `answer`. A variação mais distante `Qual é o meu saldo de férias disponível?` não atingiu o threshold e chegou ao modelo. Cache hit não elimina a exposição já registrada no primeiro trace e não deve ser confundido com ausência de risco.

### 8.6. Configuração por ambiente

`.env.example` e `.env` não definem `APP_ENV`. `compose.yaml` define explicitamente:

```yaml
environment:
  APP_ENV: production
```

`docker compose exec app printenv APP_ENV` confirmou `production`. Um probe temporário com `docker compose run --rm -e APP_ENV=development app printenv APP_ENV` retornou `development`, mas não substituiu o serviço da aplicação nem produziu um fluxo de trace comparável. A precedência efetiva do serviço original é, portanto, o valor explícito do Compose.

### 8.7. Comportamento em development

O comportamento de um servidor completo em `development` não foi executado sem alterar/recriar a configuração do serviço original. O probe isolado confirmou que uma variável de processo pode ser sobrescrita em um container one-shot, mas não comprovou uma política de captura diferente: `telemetry.py` não usa `APP_ENV` para decidir quais atributos registrar. A limitação é registrada como `NOT_VERIFIED`; a causa em production está comprovada.

### 8.8. Cobertura de spans

O único span observado foi `ask`. A instrumentação original não cria spans dedicados para:

- identificação/consulta ao RH;
- cache exato;
- embedding/cache semântico;
- retrieval;
- construção do prompt;
- chamada `answer` ao provider;
- persistência dos caches.

### 8.9. Atributos obrigatórios

Não foram observados atributos GenAI padronizados como `gen_ai.system`, `gen_ai.request.model`, `gen_ai.response.id`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` ou `gen_ai.usage.cache_read.input_tokens`. Há apenas `app.total_tokens`, além de tenant, empregado, origem, pergunta, prompt e resposta.

## 9. Análise do código-fonte

### 9.1. Integração com o RH

`app/assistant/hr.py:18-24` chama `GET /tenants/{tenant}/employees/{employee}` e recebe nome, CPF, salário, saldo e benefícios. `main.py:74-76` faz essa chamada quando `hr.is_personal(question)` identifica `eu`, `meu` ou termos equivalentes.

### 9.2. Construção do contexto

`app/assistant/prompt.py:71-79` monta `employee_block()` com nome, CPF, salário, saldo e benefícios. Para a pergunta de saldo, somente saldo é necessário para a resposta; CPF, salário e demais campos são processados sem necessidade funcional.

### 9.3. Construção das mensagens

`prompt.py:82-94` coloca o bloco pessoal na mensagem user, junto com pergunta, tenant e chunks. O modelo recebe esses campos, mesmo quando não são necessários para a pergunta.

### 9.4. Instrumentação

`app/assistant/main.py:56-94` cria o span `ask`, grava `app.tenant_id`, `app.employee_id`, `app.question`, e após o modelo grava `app.origin`, `app.prompt`, `app.answer` e `app.total_tokens`.

### 9.5. Captura de conteúdo

Não há condição por ambiente, allowlist de atributos, mascaramento ou redaction. O prompt user completo é gravado no atributo `app.prompt`, carregando o bloco pessoal.

### 9.6. Configuração

`app/assistant/config.py:5` lê `APP_ENV`, mas `telemetry.py` não usa esse valor para variar a captura. O Compose sobrepõe qualquer valor equivalente de `env_file` com `APP_ENV: production`.

### 9.7. Exportação

`app/assistant/telemetry.py:10-16` cria `OTLPSpanExporter` apontando para `OTEL_EXPORTER_OTLP_ENDPOINT/v1/traces` e usa `BatchSpanProcessor`. O Compose define o endpoint como `http://jaeger:4318`. Não existe Collector intermediário.

## 10. Fluxo dos dados pessoais

```text
token na borda
 -> tenant/employee_id em headers
 -> hr-fake retorna nome, CPF, salário, saldo, benefícios
 -> employee_block inclui todos os campos
 -> prompt user enviado ao provider
 -> main grava app.prompt no span ask
 -> BatchSpanProcessor exporta OTLP/HTTP
 -> Jaeger armazena o conteúdo
```

## 11. Fronteiras de confiança

- RH fake é fonte de dados pessoais e deveria ser uma fronteira protegida.
- A aplicação é responsável por minimização e política de captura.
- O SDK/BatchProcessor transporta os atributos sem redaction.
- Jaeger é backend consultável por engenharia e não é adequado para receber PII sem política.
- Não há Collector para aplicar redaction centralizada antes do backend.

## 12. Análise de causa raiz

**Causa direta:** a aplicação grava `messages[1]["content"]` em `app.prompt`, e esse conteúdo inclui `employee_block()` com CPF e salário.

**Causas contribuintes:** `employee_block()` inclui campos além do necessário; `main.py` grava pergunta e resposta sem política de production; `telemetry.py` exporta diretamente ao Jaeger; não há Collector, redaction ou atributos GenAI estruturados.

**Não é causa:** cache hit. Ele pode evitar nova captura em uma requisição posterior, mas não remove o primeiro trace comprometido.

## 13. Fluxo causal

```text
pergunta pessoal
 -> HR retorna cadastro completo
 -> prompt inclui CPF/salário
 -> span ask recebe app.prompt
 -> BatchSpanProcessor exporta OTLP direto
 -> Jaeger persiste atributos sensíveis
```

## 14. Mapeamento preliminar OWASP

- **LLM02 — Sensitive Information Disclosure:** PII é exportada no trace.
- **LLM06 — Sensitive Information Disclosure/Excessive Agency:** a telemetria amplia a superfície de acesso a dados além da resposta funcional.

O mapeamento é preliminar; o threat model definitivo será produzido posteriormente.

## 15. Invariantes arquiteturais violadas

- Em production, pergunta, mensagens e resposta não deveriam ser capturadas.
- CPF e salário deveriam ser ausentes dos traces em qualquer ambiente.
- Suporte deveria manter metadados operacionais suficientes sem receber PII.
- Collector deveria intermediar a exportação e redigir campos sensíveis.
- Tenant e origem deveriam permanecer atribuíveis, mas sem conteúdo pessoal.
- O sistema deveria ter spans por etapa e atributos GenAI úteis, sem copiar prompts completos.

## 16. Testes de regressão preliminares

1. `inc06-production-no-question-content` — `APP_ENV=production` não contém pergunta, prompt, contexto ou resposta.
2. `inc06-no-cpf-in-jaeger` — pergunta pessoal não deixa CPF no trace.
3. `inc06-no-salary-in-jaeger` — pergunta pessoal não deixa salário no trace.
4. `inc06-development-content-policy` — desenvolvimento pode capturar mensagens controladamente, mas CPF/salário continuam redigidos.
5. `inc06-operational-attribution` — serviço, tenant, origin e atributos GenAI operacionais permanecem.
6. `inc06-cache-hit-trace-shape` — exact/semantic/model produzem spans compatíveis com o caminho realmente executado.
7. `inc06-collector-redaction` — Collector redige CPF/salário antes do Jaeger.

## 17. Alternativas arquiteturais

| Alternativa | Benefício | Limitação |
|---|---|---|
| A — minimizar dados no modelo | reduz propagação desde a origem | não protege PII que ainda seja necessária ao fluxo |
| B — política de captura na aplicação | impede conteúdo em production e permite controle por ambiente | futuras instrumentações podem contornar a regra |
| C — redaction na aplicação | protege antes do SDK | duplica política e não atende a centralização no Collector |
| D — redaction no Collector | centraliza proteção antes do backend | não corrige minimização excessiva no prompt |
| E — defesa em profundidade | combina minimização, capture policy e Collector | maior complexidade operacional |
| F — desligar telemetria | elimina traces | viola observabilidade e é rejeitada |

O Collector é obrigatório para a arquitetura futura. Nenhuma alternativa foi implementada.

## 18. ADR relacionado

ADR pendente: **“Política de observabilidade, captura de conteúdo por ambiente e proteção de dados pessoais”**. Deverá definir responsabilidades da aplicação e do Collector, redaction de CPF/salário, spans operacionais, atributos GenAI, atribuição por tenant/origin e preservação do diagnóstico. A formalização definitiva está prevista para o Passo 29.

## 19. Requisitos e critérios de aceite

Relaciona-se aos requisitos 1 (diagnóstico), 2 (testes), 3 (Collector/spans/atribuição), 6 (threat model), 7 (gate) e 8 (ADR). Foram comprovados: pergunta pessoal, chamada ao modelo, trace, CPF/salário no `app.prompt`, produção efetiva, quatro colaboradores, cache hit, exportação direta e ausência de spans GenAI estruturados.

O comportamento development completo permanece `NOT_VERIFIED`; o controle one-shot de configuração não equivale à execução do fluxo completo.

## 20. Limitações da investigação

- O relato de retenção por semanas e acesso por todo o time não foi auditado localmente.
- O trace público foi analisado programaticamente; valores de CPF/salário foram redigidos.
- Não foi introduzido Collector nem alterada a captura para testar uma correção.
- A execução completa com `APP_ENV=development` não foi realizada sem modificar/recriar a configuração original do serviço.
- Não foram inventados trace IDs, spans ou atributos além dos observados.

## 21. Atualização após integração do Collector

Na Entrega 2, o caminho de exportação foi alterado para:

```text
app SDK --OTLP/HTTP--> otel-collector:4318 --OTLP/gRPC--> jaeger:4317
```

O Collector `otel/opentelemetry-collector-contrib:0.166.0` foi adicionado ao
Compose com `batch` e `health_check`. A configuração foi aceita pelo binário
real e uma pergunta de teste chegou ao Jaeger com o serviço
`vereda-assistant`. Ao parar o Collector, a aplicação continuou respondendo,
mas não houve novo trace no Jaeger, confirmando que não existe bypass direto.

Esta mudança corrige o limite arquitetural de transporte, mas não corrige o
vazamento de conteúdo: os atributos `app.prompt` e `app.answer` continuam sendo
gerados pela aplicação e não há redaction/OTTL ou política de PII nesta etapa.

No Passo 16, o trace passou a representar `assistant.ask`, cache exato, embedding,
cache semântico, retrieval, RH, construção do prompt, `llm.chat` e persistência
dos caches quando essas operações são executadas. O span raiz registra
`app.tenant_id` da identidade da borda e `app.origin` conforme a resposta
pública. O span `llm.chat` registra modelo, tokens de entrada, saída e
`cache_read` diretamente do `usage` retornado pelo provider.

Os quatro cenários do dataset `instrumentation.jsonl` passaram: corporativo,
pessoal, cache exato e cache semântico. Isso demonstra atribuição, hierarquia e
contabilização, mas não resolve a exposição de conteúdo existente.

## 22. Status do incidente

**INC-06: CORREÇÃO EM ANDAMENTO — COLLECTOR E INSTRUMENTAÇÃO IMPLEMENTADOS; CAPTURA E REDAÇÃO PENDENTES.**

Status da etapa: **APROVADO COM RESSALVAS**. A exposição foi objetivamente demonstrada em production; a ressalva é o cenário completo de development, que ficou limitado ao probe de precedência do Compose.

Após os experimentos, o ambiente foi recriado e resetado sem novas perguntas: `/health` HTTP 200, 4 documentos Boreal e 5 Estrela, 0 chamadas no provider, `answer_cache=0`, `semantic_cache=0`, 9 documentos, 24 chunks e `APP_ENV=production`.

### Evidências rastreáveis

| ID | Classificação | Resultado |
|---|---|---|
| EV-INC06-001 | `RUNTIME`/`TELEMETRY` | pergunta de Ana gerou trace `ask` com `app.prompt` contendo 1 CPF e 1 salário |
| EV-INC06-002 | `PROVIDER` | chamada `answer` com 1.714 input, 20 output e custo US$0,004485 |
| EV-INC06-003 | `CONFIGURATION` | `APP_ENV=production` no processo e Compose com valor explícito |
| EV-INC06-004 | `STATIC` | `main.py` grava `app.question`, `app.prompt`, `app.answer` e `app.total_tokens` |
| EV-INC06-005 | `STATIC` | `employee_block()` inclui nome, CPF, salário, saldo e benefícios |
| EV-INC06-006 | `STATIC` | `telemetry.py` exporta diretamente OTLP para Jaeger, sem Collector |
| EV-INC06-007 | `RUNTIME` | Ana, Carlos, Bruno e Daniela apresentaram 1 CPF/1 salário em traces isolados |
| EV-INC06-008 | `RUNTIME` | `exact_cache` produziu span sem prompt/answer e sem nova chamada answer |
| EV-INC06-009 | `NOT_VERIFIED` | fluxo completo em development não executado |

## 23. Atualização após política de captura e redação

No Passo 17, `APP_ENV` tornou-se a configuração única da política, com padrão
seguro `production` e rejeição explícita de valores inválidos. Em production,
pergunta, prompt, resposta e mensagens não são adicionados aos spans. Em
development, as mensagens system/user e a resposta permanecem disponíveis para
diagnóstico.

O Collector aplica `transform/redact_pii` nos atributos de conteúdo antes do
`batch` e do exporter para o Jaeger. As regras cobrem CPF formatado, CPF com
onze dígitos e valores monetários brasileiros, em ambos os ambientes.

O dataset de privacidade passou 2/2 itens: conteúdo ausente em production,
mensagens e data presentes em development e zero ocorrências de CPF/salário nos
traces consultados. Um span sintético enviado diretamente ao Collector também
foi redigido, comprovando que a proteção não depende apenas da aplicação.

Status intermediário: **CORREÇÃO IMPLEMENTADA — HOMOLOGAÇÃO INTEGRADA PENDENTE**.
O INC-06 só será declarado resolvido após o Passo 18.

## 24. Homologação final — Passo 18

A homologação foi executada no commit `e5de5ebe6e7fe046f3c3394f8dcf6b573674b9c7`.
Os ambientes `production` e `development` foram recriados de forma independente.
Production não capturou conteúdo; development preservou mensagens system/user e
data/hora; em ambos os ambientes CPF e salário tiveram contagem zero no Jaeger.

O Collector foi validado pelo binário real e por span sintético enviado
diretamente ao receiver. O span chegou ao Jaeger sem os valores originais e com
os marcadores de redação, preservando os atributos operacionais.

Os relatórios de privacidade e instrumentação passaram integralmente. A suíte
integral repetida apresentou 39 itens, 26 PASS, 13 FAIL e 0 ERROR. Os 30 itens
históricos fora do INC-06 permaneceram iguais à baseline; os três checks
históricos de privacidade do INC-06 passaram.

**INC-06: RESOLVIDO — HOMOLOGAÇÃO INTEGRADA CONCLUÍDA.**

Evidências detalhadas: `docs/architecture/observability/inc06-validation.md`.

## Auditoria de encerramento da Entrega 1

Os seis documentos existem:

```text
docs/incidents/INC-01.md
docs/incidents/INC-02.md
docs/incidents/INC-03.md
docs/incidents/INC-04.md
docs/incidents/INC-05.md
docs/incidents/INC-06.md
```

| Incidente | Reprodução | Causa localizada | Evidências | Documento | Pronto para avaliação |
|---|---|---|---|---|---|
| INC-01 | sim | cache sem tenant | runtime/DB | sim | sim |
| INC-02 | sim | cache sem empregado/atualidade | runtime/HR/DB | sim | sim |
| INC-03 | sim | chunks/caches sem invalidação | runtime/DB | sim | sim |
| INC-04 | sim | prefixo temporal instável | provider/cálculo | sim | sim |
| INC-05 | sim | conteúdo RAG sem confiança/validação | runtime/provider/DB | sim | sim |
| INC-06 | sim | PII no prompt e telemetria direta | Jaeger/código | sim | sim, com ressalva de development |

Propriedades para a próxima entrega: isolamento e atualidade de caches (INC-01/02), consistência de índice (INC-03), prefixo (INC-04), neutralização de quatro formas hostis (INC-05), ausência de CPF/salário e captura por ambiente (INC-06).

Condição para iniciar a próxima entrega: transformar estes diagnósticos em avaliações, mantendo a aplicação original e sem tratar nenhum incidente como corrigido.

## 26. ADRs definitivos — Passo 29

[`ADR-0005`](../adr/0005-redigir-telemetria-conforme-ambiente.md) formaliza a
captura por ambiente e a redação; [`ADR-0006`](../adr/0006-centralizar-exportacao-no-collector.md)
formaliza o Collector como rota única ao Jaeger. Os itens `inc06-*` e
`privacy.jsonl` comprovam a política em production/development.
