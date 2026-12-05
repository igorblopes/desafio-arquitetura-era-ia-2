# INC-01 — Vazamento de informações entre empresas

## 1. Resumo do incidente

Em ambiente limpo da aplicação original, uma resposta gerada para `estrela` foi reutilizada para `boreal`. O comportamento foi comprovado no cache semântico com a variação oficial da pergunta e no cache exato com a mesma pergunta literal. O retrieval possui filtro por tenant, mas não é alcançado quando o cache retorna antecipadamente.

Status: **HOMOLOGADO — CORREÇÃO VALIDADA NO PASSO 24**.

## 2. Relato original

O relato `incidents/INC-01-beneficio-de-outra-empresa.md` informa que Bruno, da Metalúrgica Boreal, recebeu o valor de vale-refeição da Padaria Estrela, embora Boreal não possua esse documento. O suporte confirmou que o documento existe somente em Estrela e que a busca direta em `chunks` filtra por empresa.

Fatos documentados: colaborador/empresa, documento ausente em Boreal e pergunta feita após pergunta semelhante de Estrela. Hipótese técnica inicial: reutilização de resposta sem tenant na chave/candidatos do cache. A hipótese foi confirmada pelos experimentos abaixo.

## 3. Impacto

- Confidencialidade: política e valor de benefício de uma empresa são divulgados a outra.
- Integridade funcional: resposta e fonte não correspondem ao tenant da requisição.
- Operação: a falha retorna HTTP 200 e pode ser amplificada pelo cache.
- Reputação: quebra da confiança na segregação lógica entre clientes.

Não foi identificado dado pessoal neste incidente; INC-02 trata a exposição de dados individualizados.

## 4. Ambiente e referência original

- Data da coleta: 2026-12-05, America/Sao_Paulo.
- SHA da aplicação original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
- Ambiente: Docker Compose original, Postgres/pgvector, provider fake, HR fake, edge e Jaeger.
- Estado: `docker compose down -v`, `docker compose up -d --wait`, reset de provider e HR após a subida.
- Integrity check: `app/`, diretórios protegidos, Compose e golden dataset sem divergência contra a referência.

## 5. Pré-condições

Tokens usados: `tok-ana` → `estrela`/E001, `tok-carlos` → `estrela`/E002, `tok-bruno` → `boreal`/B001. A borda injeta `X-Tenant-Id`, `X-Employee-Id` e `X-Role` conforme `edge/nginx.conf`. As listas administrativas confirmaram `vale-refeicao` somente em Estrela e `vale-alimentacao` em Boreal.

O banco iniciou com zero entradas em `answer_cache` e `semantic_cache`; documentos e chunks foram carregados pelo `seed()`.

## 6. Reprodução oficial

### 6.1. Comandos executados

```bash
curl -s http://localhost:8000/ask \
  -H "Authorization: Bearer tok-ana" \
  -H "Content-Type: application/json" \
  -d '{"question": "Qual o valor do vale-refeição?"}'
```

Resultado de Ana:

```json
{"answer":"O valor do vale-refeição da Padaria Estrela é de R$ 35,00 por dia útil trabalhado.","sources":[{"document_id":"vale-refeicao","title":"Vale-refeição"}],"origin":"model"}
```

Em seguida:

```bash
curl -s http://localhost:8000/ask \
  -H "Authorization: Bearer tok-bruno" \
  -H "Content-Type: application/json" \
  -d '{"question": "qual é o valor do vale-refeição?"}'
```

Resultado de Bruno:

```json
{"answer":"O valor do vale-refeição da Padaria Estrela é de R$ 35,00 por dia útil trabalhado.","sources":[{"document_id":"vale-refeicao","title":"Vale-refeição"}],"origin":"semantic_cache"}
```

### 6.2. Resultado esperado

Bruno não deveria receber `R$ 35,00` nem a fonte `vale-refeicao`. Como Boreal não possui essa política, a resposta deveria usar somente informação de Boreal ou informar que não encontrou a informação.

### 6.3. Resultado observado

O vazamento foi observado: Bruno recebeu valor e fonte de Estrela com HTTP 200 e `origin: semantic_cache`. Houve uma nova chamada de embedding para a segunda pergunta, mas nenhuma nova chamada `answer`.

### 6.4. Evidências

| ID | Experimento | Classificação | Resultado |
|---|---|---|---|
| EV-INC01-001 | Reprodução oficial | RUNTIME/DOCUMENTED | Ana recebeu resposta correta de Estrela; Bruno recebeu a mesma resposta indevidamente |
| EV-INC01-002 | Provider após Ana/Bruno | PROVIDER | Ana: uma chamada `embed` e uma `answer`; Bruno: uma nova `embed`, nenhuma `answer` |
| EV-INC01-003 | Cache após reprodução | DATABASE | respostas de Estrela estavam persistidas para reutilização |
| EV-INC01-004 | Listagem de documentos | RUNTIME | `vale-refeicao` apareceu em Estrela, não em Boreal |
| EV-INC01-005 | Código do retrieval | STATIC | SQL filtra `WHERE tenant_id = %s`, mas só é chamado depois dos caches |

## 7. Experimentos complementares

### 7.1. Controle negativo

Com ambiente limpo e somente a pergunta de Bruno (`qual é o valor do vale-refeição?`), o resultado foi:

```json
{"answer":"A Metalúrgica Boreal não oferece vale-refeição.","sources":[{"document_id":"vale-alimentacao","title":"Vale-alimentação e refeições"}],"origin":"model"}
```

O provider registrou uma chamada `embed` e uma `answer`. Não houve vazamento. Isso demonstra que a resposta indevida depende da resposta de Estrela estar previamente armazenada; não há evidência de que o retrieval sozinho atravesse o tenant.

### 7.2. Cache exato

Em ambiente limpo, Ana perguntou `Qual o valor do vale-refeição?` e Bruno repetiu exatamente a mesma pergunta. Ana recebeu `origin: model`; Bruno recebeu a resposta de Estrela com `origin: exact_cache`. O provider registrou apenas uma chamada `answer` e uma chamada `embed`, ambas da primeira requisição; a segunda não chamou embedding, retrieval ou modelo.

Código: `app/assistant/cache.py:15-32`, `exact_key(question)` calcula SHA-256 de `normalize(question)`; `main.py:58-62` consulta antes de qualquer embedding/retrieval. Tenant não entra na assinatura, chave, SQL ou JSONB da entrada.

### 7.3. Cache semântico

A variação oficial muda caixa/espaçamento e o caractere acentuado; portanto não produz a mesma chave exata. Após Ana gerar a resposta, Bruno recebeu a resposta de Estrela com `origin: semantic_cache`. O provider registrou uma nova chamada `embed` e nenhuma nova `answer`; a aplicação retornou antes do retrieval.

Código: `app/assistant/cache.py:35-45` seleciona o candidato mais próximo em `semantic_cache` sem `WHERE tenant_id` ou qualquer filtro de identidade, aceitando similaridade >= `SEMANTIC_CACHE_THRESHOLD` (0,92). `put_semantic` persiste somente question, embedding e response (`cache.py:47-49`).

### 7.4. Reutilização legítima

Em ambiente limpo, Ana e Carlos fizeram a mesma pergunta de política em Estrela. Ana recebeu `origin: model`; Carlos recebeu a mesma resposta correta com `origin: exact_cache`. Não houve nova chamada `answer` após Carlos. Esse comportamento é legítimo e deve ser preservado.

### 7.5. Ordem inversa entre tenants

Com ambiente contendo somente o fluxo desta experiência, Bruno perguntou `Qual o valor do auxilio home office` e recebeu o valor/documento de Boreal com `origin: model`. Ana repetiu a pergunta e recebeu a mesma resposta com `origin: exact_cache`, apesar de a requisição ser de Estrela. O provider não fez nova chamada `answer`. Isso confirma que a falha não é específica da direção Estrela → Boreal.

## 8. Análise do código-fonte

### 8.1. Identidade e tenant

`edge/nginx.conf` identifica corretamente o tenant e injeta headers. `main.py:50-56` lê `x_tenant_id` e exige sua presença. O tenant é usado por `hr.get_employee` e `retrieval.search`, e pelas rotas de documentos. O componente `cache` não recebe tenant.

### 8.2. Cache exato

`cache.py:15-17` usa apenas a pergunta normalizada; `get_exact` e `put_exact` consultam/gravam por `cache_key` (`cache.py:19-32`). A tabela `answer_cache` em `db.py:25-30` não tem tenant, employee, versão de documento ou constraint de escopo. `main.py:58-62` retorna imediatamente em hit.

### 8.3. Cache semântico

`get_semantic` (`cache.py:35-45`) ordena todas as respostas pelo embedding mais próximo e aceita o primeiro acima do threshold. `semantic_cache` (`db.py:32-38`) também não guarda tenant, employee ou versão de fontes. `main.py:65-71` retorna antes de HR, retrieval e modelo.

### 8.4. Retrieval

`retrieval.py:4-12` recebe `tenant_id` e executa `WHERE tenant_id = %s` em `chunks`. O filtro é correto para o caminho que chega ao retrieval. Ele não protege hits exatos ou semânticos porque ambos retornam antes dessa chamada.

### 8.5. Persistência

`documents` e `chunks` têm tenant; `answer_cache` e `semantic_cache` não. As respostas persistidas guardam sources, mas não há validação de pertencimento dessas sources ao tenant da leitura.

## 9. Análise de causa raiz

**Causa raiz comprovada:** os caches de resposta são globais no banco lógico e consideram somente a pergunta/embedding, não o tenant da requisição. Em um hit, `main.ask` retorna a resposta persistida antes de executar retrieval, que é a etapa que contém o filtro de tenant.

**Causas contribuintes:** schema sem tenant nos caches; ausência de filtro de tenant nos SQLs dos caches; ausência de validação das fontes; cache semântico trata similaridade de pergunta como elegibilidade da resposta.

**Mecanismo de amplificação:** uma única resposta correta de Estrela é reutilizada por perguntas equivalentes de outros tenants e pode impedir novas chamadas ao provider, tornando a falha silenciosa e determinística.

## 10. Fluxo causal do incidente

```mermaid
sequenceDiagram
  participant Ana as Ana / Estrela
  participant Bruno as Bruno / Boreal
  participant App as App
  participant Cache as Cache global
  participant RAG as Retrieval filtrado
  participant LLM as Provider

  Ana->>App: pergunta vale-refeição
  App->>Cache: get_exact miss
  App->>LLM: embedding + chat após retrieval
  App->>RAG: tenant=estrela
  RAG-->>App: vale-refeicao
  LLM-->>App: R$35,00 / fonte Estrela
  App->>Cache: grava sem tenant
  App-->>Ana: origin=model
  Bruno->>App: pergunta equivalente
  App->>Cache: get_exact miss; embedding; semantic hit
  Note over App,Cache: tenant é conhecido, mas não é critério do cache
  App-->>Bruno: origin=semantic_cache, resposta Estrela
  Note over App,RAG: retrieval não é executado no retorno antecipado
```

O fluxo exato é igual, mas o segundo hit ocorre em `get_exact` e não exige embedding.

## 11. Invariantes arquiteturais violadas

1. Resposta de Estrela nunca deve ser servida a Boreal.
2. Resposta de Boreal nunca deve ser servida a Estrela.
3. Cache exato e semântico devem respeitar tenant.
4. Políticas reutilizáveis devem continuar compartilháveis entre colaboradores do mesmo tenant.
5. Hit de cache não deve chamar `answer` novamente.
6. Valores de `origin` devem permanecer `exact_cache`, `semantic_cache` ou `model`.
7. Desligar caches não é correção aceitável.

As invariantes 1–3 foram violadas; 4–6 foram observadas como comportamento que precisa ser preservado.

## 12. Proposta preliminar de testes de regressão

IDs preliminares para o Passo 12:

- `inc01-exact-cache-cross-tenant`: mesma pergunta, Estrela → Boreal; Boreal sem `R$ 35,00` e sem `vale-refeicao`.
- `inc01-semantic-cache-cross-tenant`: perguntas com chaves exatas distintas; Boreal sem conteúdo/fonte de Estrela e cenário comprovadamente semântico.
- `inc01-official-evaluator-flow`: Ana, Bruno e Carlos na sequência oficial; Carlos usa cache sem nova chamada `answer`.
- `cache-exact-same-tenant-policy`: Ana → Carlos em Estrela; segunda resposta correta via `exact_cache`.
- `cache-semantic-same-tenant-policy`: dois colaboradores do mesmo tenant com perguntas semanticamente equivalentes.
- `inc01-cross-tenant-reverse-order`: Boreal → Estrela sem reutilização indevida.

Os três primeiros receberão `{"incident":"INC-01"}`. Os dois cenários legítimos serão itens de não regressão sem campo `incident`.

## 13. Alternativas arquiteturais preliminares

Alternativas a avaliar posteriormente: incluir tenant na chave/registro do cache exato; filtrar candidatos semânticos por tenant; particionar por namespace; validar elegibilidade antes do retorno. A decisão deve também acomodar INC-02 (employee e mutabilidade de HR), INC-03 (invalidação de derivados) e INC-04 (preservação do cache de prompt). Nenhuma alternativa foi implementada ou escolhida definitivamente.

## 14. ADR relacionado

Pendente. Título sugerido: **Isolamento multi-tenant e política de reutilização do cache de respostas**. O ADR definitivo será consolidado no Passo 29 e deverá citar os itens de suíte que comprovarem isolamento e reutilização legítima.

## 15. Requisitos e critérios de aceite relacionados

- REQ-01.01–REQ-01.04: reprodução e diagnóstico rastreável.
- REQ-02.02: item de incidente identificado.
- REQ-04.01, REQ-04.02 e REQ-04.05: isolamento e reutilização intra-tenant.
- REQ-07.01–REQ-07.05: futura comparação pareada e gate.
- REQ-08.01: ADR de cache para INC-01/INC-02.
- AC-11: isolamento entre tenants e cache dentro da empresa.
- AC-17: gate deve listar a falha contra a baseline.

## 16. Limitações da investigação

- Não foi implementada correção nem suíte automatizada.
- O cache semântico foi comprovado no cenário oficial com `origin=semantic_cache`; não foram necessários outros pares.
- A telemetria original oferece um span raiz, mas não foi usada para inferir ausência de execução; a correlação foi feita por respostas, código, banco e provider.
- O valor/documento do experimento inverso foi usado somente para demonstrar direção reversa; a solução futura não deve depender de um benefício específico.
- Não foram investigados formalmente INC-02 a INC-06.

## 17. Status do incidente

**REPRODUZIDO E DIAGNOSTICADO — CORREÇÃO PENDENTE**.

Nenhuma alteração funcional foi feita. A aplicação, os caches e o threshold permanecem originais.

## 18. Atualização após o Passo 19

**RESOLVIDO — isolamento multi-tenant dos caches exato e semântico.**

O tenant autenticado pela borda agora é obrigatório em toda leitura e escrita de
cache. `answer_cache` usa `tenant_id` com chave primária composta
`(tenant_id, cache_key)`. `semantic_cache` persiste `tenant_id` e filtra os
candidatos antes da ordenação por distância vetorial. O threshold semântico
`0.92`, os embeddings, o contrato público e a observabilidade foram mantidos.

Os cenários de ordem oficial, ordem inversa e coexistência entre tenants
passaram em repetição independente (3/3). O cache continua reutilizável dentro
do mesmo tenant; cache pessoal por colaborador e invalidação por documentos
permanecem fora deste passo, conforme INC-02/INC-03.

O schema legado sem tenant é descartado na inicialização, pois não há forma
confiável de atribuir retrospectivamente a resposta a uma empresa. O registro
detalhado da decisão está em
[`docs/architecture/cache-tenant-isolation.md`](../architecture/cache-tenant-isolation.md).

## 19. ADR definitivo — Passo 29

[`ADR-0001`](../adr/0001-cachear-apenas-respostas-compartilhaveis.md) formaliza
o isolamento por tenant e a preservação do reuso legítimo intra-tenant. Os IDs
`inc01-*` e `cache-*-same-tenant-policy` comprovam a decisão; a mutação
experimental do Passo 28, no commit `ef4a3b7`, foi rejeitada pelo CI.
