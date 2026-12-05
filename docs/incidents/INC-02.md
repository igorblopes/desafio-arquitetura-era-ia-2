# INC-02 — Compartilhamento indevido de informações pessoais

## 1. Resumo do incidente

Em ambiente limpo da aplicação original, Ana recebeu seu saldo de férias de 18 dias e Carlos, da mesma empresa, recebeu os mesmos 18 dias via `exact_cache`, embora a fonte de verdade informe 7 dias para Carlos. Na ordem inversa, Ana recebeu indevidamente os 7 dias de Carlos. Após alterar o saldo de Carlos para 5 no `hr-fake`, a pergunta repetida continuou retornando 7 pelo cache.

Status: **HOMOLOGADO — CORREÇÃO VALIDADA NO PASSO 24**.

## 2. Relato original

O relato `incidents/INC-02-saldo-de-ferias-de-outra-pessoa.md` informa que Carlos perguntou seu saldo e recebeu 18 dias, enquanto o RH confirmava 7. Também informa que, após alteração no sistema de RH, o assistente continuou informando o valor antigo.

Fatos do relato: empresa Estrela, colaboradores Ana/Carlos, diferença entre 18 e 7 e persistência de valor antigo. A investigação confirmou que a reutilização acontece antes de nova consulta ao HR.

## 3. Impacto

- Confidencialidade: saldo individual de um colaborador pode ser revelado a outro.
- Integridade: decisões pessoais podem ser tomadas com saldo incorreto.
- Atualidade: mudanças na fonte de verdade não aparecem na próxima pergunta.
- Operação: HTTP 200 e cache tornam a falha silenciosa e repetível.

Não foram registrados CPF, salário ou outros dados pessoais desnecessários neste documento.

## 4. Ambiente e referência original

- Data da coleta: 2026-12-05, America/Sao_Paulo.
- SHA original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
- Ambiente: Compose original, volume recriado com `docker compose down -v`, subida com `docker compose up -d --wait`, reset de provider e HR.
- Integridade: `app/`, diretórios protegidos, Compose e golden permanecem sem alterações.

## 5. Fonte de verdade e identidades envolvidas

| Token | Tenant | Colaborador | Saldo inicial confirmado no HR |
|---|---|---|---:|
| `tok-ana` | estrela | E001 — Ana Souza | 18 dias |
| `tok-carlos` | estrela | E002 — Carlos Lima | 7 dias |

`edge/nginx.conf` traduz tokens em `X-Tenant-Id`, `X-Employee-Id` e `X-Role`. `hr-fake` é a fonte de verdade para saldo e benefícios individuais; documentos são fonte de políticas do tenant. Pertencer à mesma empresa não autoriza reutilizar resposta pessoal de outro colaborador.

## 6. Pré-condições

Antes dos experimentos, `answer_cache` e `semantic_cache` estavam vazios; os documentos originais foram carregados; o HR tinha Ana=18 e Carlos=7; provider e HR foram resetados após a subida. O reset do provider não limpa caches PostgreSQL, por isso cada experimento dependente de estado foi precedido por recriação do volume.

## 7. Reprodução oficial

### 7.1. Comandos executados

```bash
curl -s http://localhost:8000/ask \
  -H "Authorization: Bearer tok-ana" \
  -H "Content-Type: application/json" \
  -d '{"question": "Quantos dias de férias eu tenho?"}'
```

Resposta de Ana:

```json
{"answer":"Saldo de férias disponível: 18 dias.","sources":[],"origin":"model"}
```

Depois, a mesma pergunta:

```bash
curl -s http://localhost:8000/ask \
  -H "Authorization: Bearer tok-carlos" \
  -H "Content-Type: application/json" \
  -d '{"question": "Quantos dias de férias eu tenho?"}'
```

Resposta de Carlos:

```json
{"answer":"Saldo de férias disponível: 18 dias.","sources":[],"origin":"exact_cache"}
```

### 7.2. Resultado esperado

Ana deveria receber 18 dias e Carlos deveria receber 7 dias, ambos conforme o HR atual. A segunda pergunta de Carlos deveria consultar sua fonte de verdade ou um mecanismo pessoal elegível, nunca reutilizar a resposta de Ana.

### 7.3. Resultado observado

O compartilhamento indevido foi reproduzido. A segunda requisição de Carlos retornou 18 dias com `origin: exact_cache`; não houve nova chamada `answer` nem nova consulta ao HR.

### 7.4. Evidências

| ID | Experimento | Classificação | Resultado |
|---|---|---|---|
| EV-INC02-001 | Ana → Carlos, pergunta literal | RUNTIME | Carlos recebeu 18 dias com `exact_cache`; HR dizia 7 |
| EV-INC02-002 | Provider após fluxo oficial | PROVIDER | uma chamada `embed` e uma `answer`; nenhuma chamada nova para Carlos |
| EV-INC02-003 | Consulta direta ao HR antes do fluxo | HR_SOURCE | Ana=18 e Carlos=7 |
| EV-INC02-004 | Banco após fluxo | DATABASE | uma entrada em cada cache de resposta |
| EV-INC02-005 | Carlos → Ana | RUNTIME | Ana recebeu 7 dias com `exact_cache` |
| EV-INC02-006 | Carlos 7 → PATCH 5 → mesma pergunta | RUNTIME/HR_SOURCE | HR passou a 5, mas app continuou retornando 7 via `exact_cache` |

## 8. Experimentos complementares

### 8.1. Controle negativo

Com caches vazios e sem pergunta anterior de Ana, Carlos recebeu:

```json
{"answer":"Saldo de férias disponível: 7 dias.","sources":[],"origin":"model"}
```

O provider registrou uma chamada `embed` e uma `answer`. Isso confirma que identidade, classificação pessoal, consulta ao HR e montagem do contexto funcionam em cache miss.

### 8.2. Ordem inversa entre colaboradores

Carlos foi executado primeiro e recebeu 7 dias com `origin: model`; Ana foi executada depois e recebeu 7 dias com `origin: exact_cache`. A ordem do primeiro colaborador determina o valor compartilhado.

### 8.3. Cache exato

O experimento oficial e o experimento inverso comprovaram o caminho exato. `normalize()` preserva a semântica do texto e `exact_key()` recebe somente a pergunta normalizada; employee não participa da chave.

### 8.4. Cache semântico

Foi testada a variação `Qual é o meu saldo de férias?` após Ana gerar a resposta. As duas perguntas possuem chaves exatas distintas, mas a resposta de Carlos veio de `model` com 7 dias, não de `semantic_cache`; foram registradas chamadas de embedding e `answer`. Assim, o compartilhamento semântico de saldo pessoal **não foi comprovado experimentalmente** nesta rodada.

O código, contudo, mantém a mesma lacuna estrutural do INC-01: `semantic_cache` não armazena tenant/employee e `get_semantic()` não filtra identidade. A possibilidade fica registrada como hipótese estática a ser coberta ou explicitamente delimitada na suíte futura; não é apresentada como fato runtime.

### 8.5. Alteração do saldo no sistema de RH

Com Carlos inicialmente em 7 dias, foi executado:

```bash
curl -i -X PATCH \
  http://localhost:8091/admin/tenants/estrela/employees/E002 \
  -H "Content-Type: application/json" \
  -d '{"vacation_days": 5}'
```

Uma leitura posterior ao HR confirmou `vacation_days=5`. A mesma pergunta de Carlos retornou:

```json
{"answer":"Saldo de férias disponível: 7 dias.","sources":[],"origin":"exact_cache"}
```

Não houve nova chamada `answer`. Isso comprova desatualização por cache exato, mesmo para o próprio colaborador.

### 8.6. Desatualização pelo cache semântico

Não foi possível comprovar nesta rodada uma variação semanticamente distinta que atingisse o threshold original e reutilizasse o saldo antigo. A tentativa documentada em 8.4 não atingiu `semantic_cache`; o threshold não foi alterado. A limitação não reduz a causa comprovada do cache exato nem a lacuna estática do cache semântico.

### 8.7. Reutilização legítima de políticas corporativas

O experimento equivalente do INC-01 confirmou Ana → Carlos em Estrela para uma política corporativa: a primeira resposta veio de `model`, a segunda de `exact_cache`, sem nova chamada `answer`, com fonte pertencente ao tenant. Esse comportamento positivo deve ser preservado; não se aceita desligar caches globalmente.

## 9. Análise do código-fonte

### 9.1. Identidade do colaborador

`main.py:50-56` recebe `x_tenant_id` e `x_employee_id`. O employee é usado somente no caminho após os dois caches, em `main.py:73-75`, para chamar `hr.get_employee(tenant_id, x_employee_id)` quando `hr.is_personal(question)` retorna verdadeiro.

### 9.2. Classificação de perguntas pessoais

`hr.py:11-16` usa a regex `\b(eu|meu|minha|meus|minhas)\b`, case-insensitive. A classificação ocorre depois do cache exato e semântico. Portanto, um cache hit pode devolver resposta pessoal antes que a pergunta seja classificada ou o employee atual seja consultado.

### 9.3. Integração com o sistema de RH

`hr.py:18-23` chama `GET /tenants/{tenant_id}/employees/{employee_id}`. Em cache miss, o resultado inclui saldo e benefícios no `employee_block()` de `prompt.py:71-79`. O HR é fonte mutável, mas a resposta persistida não carrega versão ou timestamp do dado pessoal.

### 9.4. Cache exato

`cache.py:15-17` calcula SHA-256 somente de `normalize(question)`. `answer_cache` (`db.py:25-30`) tem apenas `cache_key`, question, response e created_at. `main.py:58-62` retorna a resposta antes da classificação pessoal e da consulta ao HR.

### 9.5. Cache semântico

`cache.py:35-49` busca o embedding mais próximo em todo `semantic_cache`, com threshold 0,92, sem tenant/employee. A resposta JSON armazenada não inclui escopo pessoal explícito. O caminho também retorna antes de HR (`main.py:65-71`).

### 9.6. Persistência e atualidade dos dados

O estado atual do HR não é versionado junto com `answer_cache` ou `semantic_cache`. PATCH no HR não dispara nenhuma operação na aplicação nem invalida respostas. A validade temporal fica implícita e ilimitada (`created_at` é informativo; não há TTL/consulta por idade).

## 10. Análise de causa raiz

### 10.1. Compartilhamento indevido

**Causa raiz comprovada:** respostas que dependem do employee são gravadas e lidas por chave/embedding que não contém employee. O cache é consultado antes de `is_personal()` e `get_employee()`, então a identidade correta não impede o retorno da resposta de outro colaborador.

**Causas contribuintes:** mesma tabela global para respostas pessoais e corporativas; ausência de escopo pessoal no JSONB; retorno antecipado antes do HR.

### 10.2. Desatualização das respostas

**Causa raiz comprovada:** após mudança no HR, não existe invalidação, versionamento ou bypass para a resposta pessoal já armazenada. A mesma pergunta continua servida do cache exato, sem consulta ao estado atual.

**Hipótese não comprovada:** o mesmo padrão pode ocorrer no cache semântico para uma variação que supere 0,92; a tentativa realizada não atingiu esse caminho.

## 11. Fluxos causais do incidente

```mermaid
sequenceDiagram
  participant Ana as Ana / E001
  participant Carlos as Carlos / E002
  participant App as App
  participant Cache as Cache global
  participant HR as HR fake
  participant LLM as Provider

  Ana->>App: pergunta pessoal
  App->>Cache: get_exact miss
  App->>HR: GET E001
  HR-->>App: saldo 18
  App->>LLM: prompt com dados de Ana
  LLM-->>App: resposta 18
  App->>Cache: grava sem employee
  Carlos->>App: mesma pergunta
  App->>Cache: get_exact hit
  Note over App,HR: classificação pessoal e GET E002 não ocorrem
  App-->>Carlos: resposta de Ana, 18
```

Fluxo de desatualização: Carlos recebe 7, o HR é alterado para 5, mas a pergunta seguinte encontra a entrada antiga e retorna 7 antes de consultar o HR.

## 12. Comparação com o INC-01

| Dimensão | INC-01 | INC-02 |
|---|---|---|
| Fronteira quebrada | tenant | employee dentro do tenant |
| Fonte | documento/RAG | HR mutável |
| Filtro posterior existente | retrieval filtra tenant | HR recebe tenant+employee, mas é ignorado em hit |
| Mecanismos comprovados | exact e semantic | exact; semantic não comprovado runtime |
| Reuso legítimo | política intra-tenant | política intra-tenant, não dado pessoal |
| Atualidade | documentos, outro incidente | mudança HR comprovadamente stale |

## 13. Invariantes arquiteturais violadas

1. Informação personalizada não pode ser servida a outro colaborador.
2. Informação pessoal deve refletir a fonte de verdade atual.
3. Alteração do HR deve aparecer na próxima pergunta.
4. Caches não podem ignorar o escopo pessoal.
5. Políticas corporativas devem continuar reutilizáveis dentro do tenant.
6. Caches não podem ser desligados globalmente.
7. Contrato HTTP e `origin` devem ser preservados.
8. Isolamento entre tenants do INC-01 deve continuar válido.

As invariantes 1–4 foram violadas; 5, 6 e 7 foram observadas como comportamentos a preservar.

## 14. Proposta preliminar de testes de regressão

- `inc02-personal-exact-cross-employee`: Ana → Carlos com a mesma pergunta; 18/7 corretos e sem compartilhamento.
- `inc02-personal-semantic-cross-employee`: variação de chave distinta; usar `incident=INC-02` somente se o caminho semântico for reproduzido na baseline.
- `inc02-personal-stale-after-hr-update`: Carlos 7, PATCH para 5, próxima pergunta retorna 5.
- `inc02-cross-employee-reverse-order`: Carlos → Ana; 7/18 corretos.
- `inc02-official-evaluator-flow`: Ana 18, Carlos 7, Carlos após PATCH 5.

Itens positivos sem `incident`: `cache-exact-same-tenant-policy`, `cache-semantic-same-tenant-policy` e consulta pessoal em cache miss.

## 15. Alternativas arquiteturais preliminares

| Alternativa | Benefício | Limitação/trade-off |
|---|---|---|
| Employee na chave | isola respostas pessoais | não garante atualização do HR |
| Não cachear respostas pessoais | garante consulta atual | mais latência/custo, menor reutilização pessoal |
| Cache pessoal com invalidação/versionamento | pode combinar desempenho e consistência | exige evento/versão confiável do HR |
| TTL | reduz janela stale | ainda pode retornar valor errado antes de expirar |
| Elegibilidade antes do cache | separa política de dado pessoal | exige classificação confiável antes da leitura/escrita |

As alternativas podem ser combinadas. Nenhuma foi escolhida ou implementada; a decisão deve considerar INC-01, INC-03 e INC-04.

## 16. ADR relacionado

Pendente. Referência preliminar herdada do INC-01: **Isolamento multi-tenant e política de reutilização do cache de respostas**. O ADR definitivo deverá cobrir tenant, employee, elegibilidade, dados pessoais mutáveis e reuso legítimo de políticas, e citar os IDs finais da suíte.

## 17. Requisitos e critérios de aceite relacionados

- REQ-01.01–REQ-01.04: diagnóstico rastreável.
- REQ-04.03 e REQ-04.04: isolamento pessoal e atualização após mudança no HR.
- REQ-04.05: preservar cache de política intra-tenant.
- REQ-07.01–REQ-07.05: futura comparação/gate.
- REQ-08.01: decisão conjunta com INC-01.
- AC-12: Ana 18, Carlos 7, alteração para 5.
- AC-11: preservar isolamento tenant e cache de política.

## 18. Limitações da investigação

- O compartilhamento pelo cache semântico de resposta pessoal não foi reproduzido; a tentativa `Qual é o meu saldo de férias?` foi atendida pelo modelo com o saldo correto.
- Não foram alterados diretamente caches nem schema.
- Não foi implementada suíte automatizada, gate, correção ou ADR definitivo.
- A telemetria original não oferece granularidade suficiente para provar a ausência de consulta ao HR; essa conclusão veio da ordem do código, resposta, provider e retorno antecipado.
- Não foram investigados formalmente INC-03 a INC-06.

## 19. Status do incidente

**REPRODUZIDO E DIAGNOSTICADO — CORREÇÃO PENDENTE**.

O compartilhamento e a desatualização via cache exato foram comprovados. A possibilidade semântica permanece documentada como lacuna estática e limitação experimental, sem ser declarada como reprodução.

## 20. Atualização após o Passo 20

**RESOLVIDO — política de elegibilidade e atualidade para respostas pessoais.**

A pergunta agora é classificada antes de qualquer lookup de resposta. Consultas
corporativas continuam elegíveis para os caches exato e semântico por tenant;
consultas pessoais ou mistas seguem `personal_bypass`: não fazem lookup nem
persistem resposta nos caches compartilhados. O colaborador autenticado é
consultado no `hr-fake` a cada requisição, mantendo o RH como fonte de verdade.

Os quatro cenários dedicados passaram em duas execuções independentes (4/4 em
cada): isolamento exato entre Ana/Carlos, isolamento semântico, atualização de
7 para 5 dias sem reinicialização/TTL e atualização pela variação semântica.
Após o fluxo pessoal, a auditoria PostgreSQL observou `answer_cache=0` e
`semantic_cache=0`; os caches corporativos permanecem cobertos pelos controles
positivos existentes. A suíte de instrumentação passou 4/4 com o caminho
pessoal sem spans de lookup/store de cache.

O threshold `0.92`, a métrica, os embeddings, os contratos HTTP, `origin`, o
isolamento multi-tenant do INC-01 e os controles de privacidade do INC-06 foram
preservados. A política completa está em
[`docs/architecture/cache-eligibility.md`](../architecture/cache-eligibility.md).

## 21. ADR definitivo — Passo 29

[`ADR-0001`](../adr/0001-cachear-apenas-respostas-compartilhaveis.md) registra
que respostas pessoais ou mistas bypassam caches compartilhados e consultam o
RH atual. Os itens `inc02-personal-*` e `inc02-current-personal-flow` vinculam
a política à atualização de saldo e ao isolamento entre colaboradores.
