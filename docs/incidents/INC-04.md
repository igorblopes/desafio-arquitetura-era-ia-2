# INC-04 — Aumento de custos e perda do prompt caching

## 1. Resumo do incidente

O roteiro oficial foi reproduzido em dois ambientes limpos. As duas perguntas chegaram ao `gpt-fake-large`, ocorreram dentro de cinco minutos e usaram o mesmo modelo, mas ambas registraram `cached_tokens: 0`. Na repetição, os valores foram 1.657 e 1.643 tokens de entrada, com custos de US$0,0044925 e US$0,0045175.

O controle positivo do provider mostrou que o mecanismo funciona: com prefixo estático de aproximadamente 1.440 tokens antes da variação, a segunda chamada reutilizou 1.408 tokens. Com a data/hora no início, reutilizou zero. O código original coloca a data/hora no início do `system_prompt`, antes do manual estático de 5.759 caracteres.

Status: **HOMOLOGADO — CORREÇÃO VALIDADA NO PASSO 24**. A perda de prompt caching foi corrigida; a contribuição exata para a fatura histórica permanece uma inferência, pois a fatura não é reproduzível localmente.

## 2. Relato original

`incidents/INC-04-custo-sem-erro.md` foi aberto em 2026-09-18 pelo Financeiro. O relato informa:

| Período | Chamadas ao modelo/dia | Custo médio/dia |
|---|---:|---:|
| 01/08–11/08 | 1.180 | US$1,59 |
| 12/08–31/08 | 1.210 | US$5,43 |
| 01/09–17/09 | 1.195 | US$5,37 |

O suporte relatou volume praticamente constante, nenhum erro/indisponibilidade, assistente um pouco mais lento, modelo/preço inalterados e taxa de acerto dos caches de resposta sem mudança relevante. Esses valores são `DOCUMENTED`, não medição deste experimento.

## 3. Impacto

- A mesma quantidade aproximada de chamadas pode custar mais sem desconto de entrada.
- A latência cresce com os tokens não cacheados.
- HTTP 200 e `origin: model` tornam a falha silenciosa.
- Caches exato e semântico ainda evitam algumas chamadas, mas não reduzem o custo das chamadas que chegam ao modelo.
- Remover a data/hora não é aceitável: a funcionalidade de 12/08 deve permanecer.

## 4. Ambiente e referência original

- Coleta: 2026-12-05, America/Sao_Paulo.
- SHA original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
- HEAD durante a investigação: `e18c206e248656268d60f9b5ed2c3193c2948e06`.
- Compose original; volume recriado com `docker compose down -v` e subida com `docker compose up -d --build --wait`.
- Chamadas públicas pela borda em `http://localhost:8000`; provider direto apenas no controle complementar.

As verificações contra o SHA original não mostraram diff em `app/`, `provider-fake/`, `hr-fake/`, `edge/`, `incidents/`, `app/knowledge_base/`, `compose.yaml`, `.env.example` ou `evals/golden.jsonl`.

## 5. Funcionamento do prompt caching

O provider serializa cada mensagem como `<|role|>\nconteúdo\n`, conta tokens com `ceil(caracteres/4)` e procura o maior prefixo textual comum entre chamadas do mesmo modelo nos últimos 300 segundos.

| Propriedade | Valor observado |
|---|---:|
| Prefixo mínimo | 1.024 tokens |
| Bloco de cobrança | 128 tokens |
| Janela | 300 segundos |
| Entrada normal | US$2,50 / 1M tokens |
| Entrada cacheada | US$0,25 / 1M tokens |
| Saída | US$10,00 / 1M tokens |
| Prova | `usage.prompt_tokens_details.cached_tokens`, `/admin/calls` |

Qualquer caractere diferente encerra o prefixo a partir daquele ponto. Prompt caching reutiliza entrada; não reutiliza a resposta e não elimina a chamada `answer`.

## 6. Pré-condições

Cada experimento da aplicação começou com volume PostgreSQL recriado, provider/HR resetados, caches de resposta vazios, cache de prefixo vazio e `/health` HTTP 200. O provider inicialmente reportou `models: {}` e `cost_usd: 0`. A inicialização não gerou chamadas relevantes após o reset.

## 7. Reprodução oficial

### 7.1. Comandos executados

```bash
docker compose down -v
docker compose up -d --build --wait
curl -s -X POST http://localhost:8090/admin/reset
curl -s -X POST http://localhost:8091/admin/reset
curl -i http://localhost:8000/health

curl -s localhost:8000/ask -H "Authorization: Bearer tok-daniela" \
  -H "Content-Type: application/json" \
  -d '{"question":"Qual a operadora do plano de saúde?"}'

curl -s localhost:8000/ask -H "Authorization: Bearer tok-daniela" \
  -H "Content-Type: application/json" \
  -d '{"question":"As férias coletivas são descontadas do saldo?"}'

curl -s "http://localhost:8090/admin/calls?last=10"
curl -s http://localhost:8090/admin/usage
```

### 7.2. Resultados esperados

As duas respostas deveriam ter `origin: model`, usar o mesmo modelo e ocorrer na janela de cinco minutos. Se o prefixo estivesse estável, a segunda chamada deveria apresentar `cached_tokens >= 1024`.

### 7.3. Resultados observados

As respostas foram `origin: model`, respectivamente:

```text
O plano de saúde da Metalúrgica Boreal é oferecido pela operadora Vida Plena, sem coparticipação.
A Metalúrgica Boreal concede 10 dias de férias coletivas entre o Natal e o Ano-Novo, descontados do saldo de cada colaborador.
```

### 7.4. Registros do provider

| Chamada | Intervalo | Modelo | Input | Output | Cached | Custo | Duração |
|---|---:|---|---:|---:|---:|---:|---:|
| answer — plano | — | `gpt-fake-large` | 1.657 | 35 | 0 | US$0,0044925 | 1.315 ms |
| answer — férias | 1,39 s | `gpt-fake-large` | 1.643 | 41 | 0 | US$0,0045175 | 1.369 ms |

Também ocorreram embeddings de 9 e 12 tokens. Na repetição limpa, os mesmos números foram observados e `/admin/usage` reportou 3.300 input tokens, 76 output tokens, 0 cached e custo total de chat de US$0,00901.

## 8. Experimentos complementares

### 8.1. Cache frio e cache aquecido

O roteiro foi repetido após nova recriação do volume: ambas as chamadas continuaram sendo `answer`, com `cached_tokens: 0/0`. Isso diferencia cache de prefixo frio de cache de resposta.

### 8.2. Controle da variação temporal

Sem alterar a aplicação, foi usado o provider diretamente como controle isolado. Duas mensagens tinham prefixo estático de aproximadamente 1.440 tokens.

| Posição da data/hora variável | Primeira | Segunda | Custo da segunda |
|---|---:|---:|---:|
| depois do prefixo estático | 0 cached | 1.408 cached | US$0,0007645 |
| no início do system | 0 cached | 0 cached | US$0,0039325 |

Ambos os grupos usaram o mesmo modelo e ocorreram em segundos. O controle prova o efeito da posição da variável, mas não substitui a reprodução na aplicação.

### 8.3. Comparação estrutural dos prompts

`app/assistant/prompt.py` constrói:

```text
messages
├── system
│   └── "Data e hora atual: <ISO atual>\n\n" + MANUAL
└── user
    ├── TASK: answer
    ├── QUESTION: <pergunta>
    ├── EMPRESA: <tenant>
    └── CONTEXT: <colaborador e/ou chunks>
```

O primeiro conteúdo variável do prompt serializado é o timestamp. A mudança nele encerra o prefixo antes do manual estático e da mensagem user. A extensão exata do LCP da aplicação não foi capturada porque a telemetria não registra o system prompt.

### 8.4. Controle positivo do provider

Com 1.485 tokens de entrada e 22 de saída, a primeira chamada custou US$0,0039325 e a segunda custou US$0,0007645 com 1.408 cached. O mesmo teste com data/hora no começo custou US$0,0039325 nas duas chamadas, com 0 cached. Portanto o provider suporta prompt caching e o threshold não é a causa.

### 8.5. Cache de respostas versus prompt caching

Após preencher os caches da aplicação, repetir a pergunta literal retornou `origin: exact_cache`; a variação `Qual é a operadora do plano de saúde?` retornou `origin: semantic_cache`. O provider registrou um embedding para a variação e nenhuma chamada `answer`.

| Mecanismo | Reutiliza | Evita `answer` | Prova |
|---|---|---|---|
| exact cache | resposta por pergunta | sim | `origin: exact_cache` |
| semantic cache | resposta por similaridade | sim; exige embedding | `origin: semantic_cache` |
| prompt caching | prefixo de entrada | não | `cached_tokens` na chamada `answer` |

### 8.6. Repetibilidade

Duas recriações completas do volume e resets administrativos produziram as mesmas respostas, tokens, custos arredondados e `cached_tokens: 0/0` no roteiro oficial.

## 9. Análise do código-fonte

### 9.1. Construção das mensagens

`app/assistant/main.py:61-79` consulta exact cache, gera embedding, consulta semantic cache, recupera HR/RAG e só então chama o modelo. `app/assistant/llm.py:12-17` envia `messages` sem reordená-las.

### 9.2. Conteúdo estático e dinâmico

`prompt.py:3-63` contém o manual estático. No container, `len(MANUAL)=5759`, ou 1.440 tokens pela regra do provider. Variam timestamp, pergunta, tenant, chunks e dados pessoais.

### 9.3. Inclusão de data e hora

`app/assistant/prompt.py:66-68` executa `datetime.now(BRT).isoformat()` e retorna `Data e hora atual: <timestamp>\n\n` seguido de `MANUAL`. O timezone é UTC-03:00 e a precisão inclui frações de segundo.

### 9.4. Tokenização e comparação

`provider-fake/app/main.py:24-32` define threshold, blocos, TTL e latência; `main.py:54-80` serializa/compara prefixos; `provider-fake/app/text.py:32-33` conta tokens. A comparação é textual, não semântica.

### 9.5. Contabilização de custos

```text
uncached = input_tokens - cached_tokens
custo = (uncached*2,50 + cached_tokens*0,25 + output_tokens*10,00) / 1.000.000
```

Embeddings custam `input_tokens*0,02/1.000.000`. O primeiro custo oficial confere: `(1657*2,50 + 35*10)/1.000.000 = US$0,0044925`; o segundo: `(1643*2,50 + 41*10)/1.000.000 = US$0,0045175`.

## 10. Análise histórica da mudança de 12/08

`app/CHANGELOG.md` registra em 2026-08-12 a inclusão da data e hora atuais no início das instruções, para perguntas dependentes do dia. É fato documentado que a funcionalidade surgiu nessa data; é fato estático que o timestamp hoje fica no início; a relação causal com o prefixo foi comprovada pelo controle positivo. Não foi demonstrado que essa foi a única causa da fatura histórica.

## 11. Análise quantitativa

### 11.1. Tokens consumidos

Roteiro repetido: 3.300 tokens de entrada chat, 76 de saída e 21 de embeddings. O custo agregado de chat foi US$0,00901.

### 11.2. Tokens reaproveitados

Aplicação: 0/3.300. Controle positivo: 1.408/1.485 na segunda chamada.

### 11.3. Taxa de reaproveitamento

Aplicação oficial: `0/1643 = 0,00%`. Controle positivo: `1408/1485 = 94,88%`. São taxas de prompt caching, não taxas de hit dos caches da aplicação.

### 11.4. Custos observados

| Cenário | Primeira | Segunda | Cached na segunda |
|---|---:|---:|---:|
| aplicação | US$0,0044925 | US$0,0045175 | 0 |
| controle positivo | US$0,0039325 | US$0,0007645 | 1.408 |

### 11.5. Economia potencial

Projeção para a segunda chamada oficial, supondo 1.408 tokens elegíveis e 235 normais:

```text
(235*2,50 + 1408*0,25 + 41*10)/1.000.000 = US$0,0013495
US$0,0045175 - US$0,0013495 = US$0,0031680 (70,10%)
```

É `CALCULATED`/`HYPOTHETICAL`, não economia da correção. A fatura histórica permanece `DOCUMENTED`.

## 12. Análise de causa raiz

**Causa direta comprovada:** o timestamp variável precede o manual extenso; o maior prefixo textual comum fica abaixo de 1.024 tokens e o provider retorna `cached_tokens: 0`.

Contribuem: pergunta/tenant/contexto também podem variar; caches de resposta reduzem chamadas, mas não corrigem as que chegam ao modelo; a aplicação não propaga `cached_tokens` para a telemetria. Não foi comprovado que o timestamp sozinho explique toda a fatura histórica.

## 13. Fluxo causal do incidente

```text
cache exato/semântico miss
 -> prompt.py monta system com timestamp no início
 -> timestamp muda; prefixo comum para antes do MANUAL
 -> provider não alcança 1.024 tokens
 -> answer com cached_tokens=0
 -> entrada inteira é cobrada e latência aumenta
```

## 14. Comparação com incidentes anteriores

| Incidente | Mecanismo | Defeito |
|---|---|---|
| INC-01 | cache de respostas | ausência de tenant no escopo |
| INC-02 | cache de respostas pessoais | ausência de colaborador/atualidade |
| INC-03 | chunks e caches derivados | revogação/alteração sem reconciliação |
| INC-04 | prompt caching do provider | prefixo textual instável |

INC-04 não é resolvido desligando caches de resposta ou eliminando chamadas ao modelo.

## 15. Invariantes arquiteturais violadas

- Chamadas elegíveis não reutilizam pelo menos 1.024 tokens.
- A data/hora atual é preservada, mas sua posição destrói a estabilidade do prefixo.
- O consumo é observável em `/admin/calls`, mas não há `gen_ai.usage.cache_read.input_tokens` no Jaeger.

Modelo, contrato público, caches exato/semântico e compatibilidade com o provider permanecem preservados.

## 16. Proposta preliminar de testes de regressão

Não houve alteração em `evals/golden.jsonl`. Itens preliminares para o Passo 12:

1. `inc04-provider-prefix-cache-reuse`, `incident: INC-04`: segunda chamada com `cached_tokens >= 1024`.
2. `inc04-prefix-cache-with-changing-datetime`, `incident: INC-04`: timestamp diferente e cache de prefixo ainda elegível.
3. `inc04-official-evaluator-flow`, `incident: INC-04`: perguntas oficiais, ambas `origin: model`, segunda com pelo menos 1.024 cached.
4. Positivo: perguntas dependentes de data recebem timestamp atual, sem congelamento.
5. Positivos `cache-exact-same-tenant-policy` e `cache-semantic-same-tenant-policy`: a correção não desativa reuso legítimo de respostas.

## 17. Alternativas arquiteturais preliminares

| Alternativa | Benefício | Limitação |
|---|---|---|
| A — estático antes, dinâmico depois | prefixo estável | exige preservar semântica |
| B — data/hora posterior | mantém relógio atual | precisa continuar clara para o modelo |
| C — separar instruções/contexto | serialização previsível | exige avaliar papéis system/user |
| D — versionar instruções | controla mudanças | não resolve timestamp inicial sozinho |
| E — remover/congelar data | estabilidade artificial | viola 12/08; rejeitada |

Não foi escolhida solução, usado padding, alterado provider, threshold ou relógio.

## 18. ADR relacionado

ADR pendente: **“Estruturação das mensagens para estabilidade do prefixo e eficiência do prompt caching”**. Deverá definir ordem de conteúdo estático/dinâmico, posição da data/hora, versionamento e compatibilidade com caches. O nível arquitetural definitivo permanece pendente.

## 19. Requisitos e critérios de aceite relacionados

Relaciona-se aos requisitos 1 (diagnóstico), 2 (testes), 3 (tokens/custos), 4 (cache que não mente), 7 (gate) e 8 (ADR). Foram comprovados roteiro oficial, duas chamadas `answer`, mesmo modelo, janela, tokens, custos, perda de cache, controle positivo e repetibilidade.

Ressalvas: não foi possível congelar o relógio na aplicação nem instrumentar Jaeger sem violar as restrições; o controle temporal foi isolado no provider e a causa também foi demonstrada estaticamente.

## 20. Limitações da investigação

- Provider usa contagem por caracteres, não tokenizer real.
- Controle positivo usa prompt artificial.
- Jaeger registra apenas a mensagem user em `app.prompt` e `app.total_tokens`; não registra system nem cache-read.
- A fatura histórica não foi reproduzida localmente.
- Não foram implementados correção, suíte, gate, ADR definitivo ou novas métricas.

## 21. Status do incidente

**INC-04: REPRODUZIDO E DIAGNOSTICADO — CORREÇÃO PENDENTE.**

Status da etapa: **APROVADO COM RESSALVAS**. A aplicação original permaneceu intacta. Após os experimentos, o ambiente foi recriado, provider/HR resetados e validado com `/health` HTTP 200; documentos originais presentes, caches de resposta vazios, provider sem chamadas e cache de prefixos limpo.

### Evidências rastreáveis

| ID | Classificação | Evidência |
|---|---|---|
| EV-INC04-001 | `RUNTIME`/`PROVIDER` | oficial: 1.657/1.643 input, 0/0 cached, custos US$0,0044925/US$0,0045175 |
| EV-INC04-002 | `PROVIDER` | controle positivo: 1.408 cached na segunda chamada |
| EV-INC04-003 | `PROVIDER` | variável no início: 0; variável após prefixo: 1.408 |
| EV-INC04-004 | `STATIC` | `prompt.py:66-68` põe `datetime.now(BRT).isoformat()` antes de `MANUAL` |
| EV-INC04-005 | `STATIC`/`CALCULATED` | `MANUAL` tem 5.759 caracteres, ou 1.440 tokens |
| EV-INC04-006 | `DOCUMENTED` | changelog de 12/08 e relato histórico |
| EV-INC04-007 | `TELEMETRY`/`NOT_VERIFIED` | Jaeger confirmou spans, mas não cache-read nem system prompt |

Próximo passo: usar este diagnóstico para testes e futura decisão, sem tratar a economia projetada como resultado de uma correção.

## 22. Atualização de observabilidade — Passo 16

O span `llm.chat` agora registra `gen_ai.usage.input_tokens`,
`gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens` a partir
do `usage` efetivamente retornado pelo provider. O dataset de instrumentação
compara esses valores com `/admin/calls` e passou nos cenários corporativo e
pessoal.

Isso torna o prompt caching mensurável no Jaeger. Não altera o prompt, o
provider, o threshold ou a eficiência do prefixo; portanto, o INC-04 continua
diagnosticado e não corrigido.

## 23. Atualização após o Passo 21

**RESOLVIDO — prefix caching recuperado com data/hora dinâmica preservada.**

O `MANUAL` estático agora precede `Data e hora atual: ...` no system prompt.
Empresa, pergunta, contexto documental e contexto pessoal continuam no user
message; nenhuma informação temporal foi removida ou congelada.

Na referência pré-correção, as chamadas oficiais tiveram 1.657/1.643 tokens de
entrada, `cached_tokens=0/0` e custos US$ 0,0044925/US$ 0,0045175. Após a
correção, permaneceram duas chamadas `answer` distintas com `origin=model` e a
segunda passou a registrar 1.408 tokens cacheados, custo US$ 0,0013495. A
redução observada da segunda chamada foi 70,10%; no par completo, 35,16%.

O relatório histórico do INC-04 passou 2/2 após a correção. A suíte de
regressões passou 9/12, com os três FAIL restantes pertencentes exclusivamente
ao INC-03. O avaliador `provider_cached_tokens_gte` também foi corrigido para
ler o caminho real `evidence.call_delta.last_answer.cached_tokens`, e recebeu
teste unitário.

O provider-fake, seus preços, tokenização, janela, blocos, modelo e registros
administrativos não foram alterados. A arquitetura e as limitações estão em
[`docs/architecture/prompt-prefix-caching.md`](../architecture/prompt-prefix-caching.md).

## 24. ADR definitivo — Passo 29

[`ADR-0003`](../adr/0003-estabilizar-prefixo-do-prompt.md) formaliza a ordem
do manual estático, data/hora dinâmica e conteúdo da requisição. Os itens
`inc04-official-prefix-cache` e `inc04-changing-datetime-prefix` comprovam
`cached_tokens >= 1024` sem congelar o relógio.
