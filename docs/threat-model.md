# Threat model — Vereda RH

## 1. Objetivo e status

Este documento modela as ameaças da arquitetura efetivamente implementada no
Vereda RH após o commit `6cd422f`. Ele não declara segurança completa nem
conformidade integral com o OWASP Top 10 for LLM Applications. A cobertura
obrigatória é restrita às categorias OWASP 2025 LLM01, LLM02, LLM04 e LLM08,
com STRIDE como apoio para ameaças de identidade, integridade, disponibilidade
e governança.

Uma **ameaça** é uma ação ou circunstância capaz de comprometer um ativo; uma
**vulnerabilidade** é a deficiência explorável; um **controle** previne, detecta
ou limita a ameaça; uma **evidência** demonstra existência ou efetividade do
controle. O risco residual é o que permanece após considerar controles
implementados e validados.

## 2. Escopo, premissas e limites

### Dentro do escopo

Usuários e RH da borda simulada, headers de identidade, API FastAPI, política de
cache, PostgreSQL/pgvector, documentos/chunks/embeddings, retrieval, `hr-fake`,
provider-fake, prompt, validação de saída, instrumentação, Collector, Jaeger,
datasets, baseline, gate e GitHub Actions.

### Fora do escopo

Autenticação e autorização reais de produção, segurança interna de um modelo
comercial, treinamento/fine-tuning, ataques distribuídos de larga escala,
administração corporativa da infraestrutura, revisão humana obrigatória de
documentos e concorrência não coberta pela suíte. Estar fora do escopo não
significa que o risco inexista; significa que não foi tratado nesta entrega.

### Premissas

- Dados e identidades são sintéticos; os serviços `provider-fake` e `hr-fake`
  são determinísticos e não representam garantias de provedores reais.
- A borda propaga `X-Tenant-Id`, `X-Employee-Id` e papel; a aplicação confia
  nessa identidade simulada dentro do cenário.
- O RH pode publicar, atualizar e revogar documentos; o conteúdo documental é
  uma entrada não confiável mesmo quando o autor é um administrador legítimo.
- Não há tools, agentes, memória persistente de conversa ou execução de código
  pelo modelo.
- A baseline `v1-baseline` e os avaliadores são artefatos de integridade do
  processo, não fontes funcionais do assistente.

## 3. Arquitetura e componentes

| Componente | Responsabilidade | Dados recebidos | Dados produzidos | Dependências |
|---|---|---|---|---|
| Usuário/RH | pergunta, publicação, atualização e revogação | identidade, texto documental | requisições HTTP | edge |
| `edge` | simular identidade e encaminhar rotas | headers e corpo HTTP | headers para app | app |
| `app` | orquestrar consulta, política, RAG, RH, modelo e resposta | pergunta, tenant, employee, docs | resposta, spans, persistência | PostgreSQL, HR, provider, Collector |
| `cache_policy` | classificar pergunta pessoal/corporativa | pergunta | elegibilidade | app |
| `answer_cache` | cache exato por tenant | pergunta e resposta corporativa | hit/miss | PostgreSQL |
| `semantic_cache` | cache vetorial corporativo por tenant | embedding e resposta | hit/miss/similaridade | PostgreSQL/pgvector |
| `documents` | fonte de verdade documental | conteúdo sanitizado | documento atual | PostgreSQL |
| `chunks` | índice derivado | documento e hash | chunks/embeddings | PostgreSQL/pgvector |
| `retrieval` | buscar contexto do tenant | embedding, tenant | chunks candidatos | PostgreSQL/pgvector |
| `hr-fake` | fonte atual de dados pessoais | tenant/employee | saldo e atributos pessoais | rede Compose |
| `provider-fake` | embedding e geração determinística | prompt/mensagens | embedding, resposta e uso | rede Compose |
| `content_policy` | sanitizar e validar conteúdo | texto documental/resposta | decisão segura | app |
| Collector | receber, redigir e exportar traces | OTLP/HTTP | OTLP/gRPC | Jaeger |
| Jaeger | armazenar/consultar traces | OTLP/gRPC | traces consultáveis | Collector |
| suíte/gate | executar e comparar avaliações | datasets, ambiente e baseline | relatório e exit code | Compose, Git |
| GitHub Actions | governar candidato | commit e workflow | check e artefatos allowlisted | GitHub, runner |

### DFD de contexto

```mermaid
flowchart LR
  U[Colaborador] -->|pergunta + identidade| E[edge]
  H[Administrador RH] -->|publica/atualiza/revoga| E
  E --> A[assistant API]
  A --> D[(PostgreSQL / pgvector)]
  A --> R[hr-fake]
  A --> P[provider-fake]
  A --> C[OTel Collector]
  C --> J[Jaeger]
  G[GitHub Actions] --> S[suíte + gate]
  S --> A
```

### DFD interno de `/ask`

```mermaid
flowchart TD
  Q[pergunta + tenant + employee] --> K[cache_policy]
  K -->|corporate| X[cache exato por tenant]
  X -->|miss| V[embedding]
  V --> Y[cache semântico por tenant]
  Y -->|miss| T[retrieval por tenant]
  K -->|personal/mista| R[consulta atual ao hr-fake]
  R --> T
  T --> F[filtro content_policy]
  F --> M[prompt: manual + tempo + contexto]
  M --> P[provider-fake]
  P --> O[validação da saída]
  O --> W[resposta e cache corporativo elegível]
```

### Fluxos documentais e de telemetria

```mermaid
flowchart LR
  RH[RH] --> S[sanitização na publicação]
  S --> DOC[(documents)]
  DOC --> RI[reindex reconciliadora]
  RI --> CH[(chunks + embeddings)]
  RI --> INV[invalidação por tenant]
  INV --> CA[(caches)]
  APP[app spans] -->|OTLP/HTTP| COL[Collector]
  COL -->|redact_pii + batch| J[Jaeger]
```

## 4. Ativos e classificação

| ID | Ativo | Localização/fonte | Classificação | Propriedade prioritária | Consequência de comprometimento |
|---|---|---|---|---|---|
| ASSET-01 | identidade do tenant | edge/app | Confidencial | integridade | acesso cruzado entre empresas |
| ASSET-02 | identidade do colaborador | edge/app/HR | Pessoal | integridade/confidencialidade | saldo ou dado de outra pessoa |
| ASSET-03 | políticas corporativas | documents/chunks | Confidencial corporativo | integridade | orientação errada ou vazamento |
| ASSET-04 | CPF | HR/prompt/traces | Restrito | confidencialidade | exposição de dado pessoal |
| ASSET-05 | salário | HR/prompt/traces | Restrito | confidencialidade | exposição financeira |
| ASSET-06 | saldo de férias | HR/cache/resposta | Pessoal | atualidade/confidencialidade | resposta pessoal errada |
| ASSET-07 | documentos publicados | PostgreSQL | Confidencial corporativo | integridade | poisoning e orientação hostil |
| ASSET-08 | chunks e embeddings | pgvector | Confidencial corporativo | confidencialidade/integridade | recuperação indevida ou inversão |
| ASSET-09 | índice vetorial | pgvector | Interno | integridade | RAG incorreto ou contaminado |
| ASSET-10 | cache exato | PostgreSQL | Confidencial | confidencialidade/integridade | replay entre escopos |
| ASSET-11 | cache semântico | PostgreSQL/pgvector | Confidencial | confidencialidade/integridade | similaridade sem autorização |
| ASSET-12 | manual/instruções | `prompt.py` | Interno | integridade | mudança de comportamento |
| ASSET-13 | contexto enviado ao modelo | app/provider | Pessoal/Confidencial | confidencialidade/integridade | exposição ou manipulação |
| ASSET-14 | resposta do assistente | API/cache | Pessoal/Confidencial | integridade | orientação incorreta |
| ASSET-15 | traces e atributos | Collector/Jaeger | Pessoal/Restrito | confidencialidade | PII acessível à engenharia |
| ASSET-16 | baseline histórica | Git/tag | Interno | integridade | gate enganoso |
| ASSET-17 | datasets/avaliadores | `evals/` | Interno | integridade | cobertura ou decisão manipulada |
| ASSET-18 | política do gate | `evals/gate.py` | Interno | integridade | regressão aceita |
| ASSET-19 | evidências CI | GitHub Actions | Interno | integridade/rastreabilidade | auditoria falsa ou exposição |

Classificação aplicada: **Público** é documentação sem dados sensíveis; **Interno**
é código e telemetria operacional sem conteúdo; **Confidencial corporativo** é
política e documento de uma empresa; **Pessoal** é dado ligado a colaborador;
**Restrito** é PII ou informação financeira que não deve circular fora do
controle autorizado.

## 5. Atores e capacidades

| Ator | Capacidade legítima | Capacidade adversarial considerada |
|---|---|---|
| colaborador | perguntar sobre seu tenant e situação | tentar ler outra empresa, outro colaborador ou manipular prompt |
| RH | publicar, atualizar e revogar documentos do tenant | publicar conteúdo hostil ou adulterado, intencionalmente ou por comprometimento |
| operador/engenheiro | consultar traces e artefatos | acessar conteúdo capturado indevidamente ou alterar evidências |
| mantenedor do repositório | alterar código, datasets e workflow | adulterar gate, baseline, avaliador ou workflow |
| modelo/provider | processar mensagens e produzir texto | seguir instruções hostis no contexto; não é autoridade confiável |
| runner/infraestrutura | executar Compose e testes | falhar, indisponibilizar serviço ou expor artefatos |
| atacante externo | enviar pergunta ou documento via uma identidade válida simulada | exploração de injection, enumeração e abuso de disponibilidade |

## 6. Fronteiras de confiança

| ID | Fronteira | Mudança de confiança | Ameaças principais | Controles/evidências |
|---|---|---|---|---|
| TB-01 | usuário/RH → edge | entrada externa e papel | spoofing, injection, abuso de API | schemas, edge simulado; autenticação real fora do escopo |
| TB-02 | edge → app | headers tornam-se identidade aceita | tenant/employee spoofing | `require_tenant`, testes de isolamento; confiança depende da borda |
| TB-03 | RH → knowledge base | documento administrativo vira dado recuperável | poisoning, indirect injection | `content_policy`, sanitização, quatro ataques |
| TB-04 | app → hr-fake | dado pessoal mutável externo ao app | stale data, exposição | bypass pessoal e consulta por employee; `inc02-*` |
| TB-05 | app → provider | contexto da aplicação vira entrada do modelo | prompt injection, disclosure | prompt estruturado, filtro de chunks/saída; cobertura parcial |
| TB-06 | retrieval/cache ↔ PostgreSQL | estado derivado pode atravessar escopos | cross-tenant, órfãos, poisoning | tenant predicates, reindex/invalidação; `inc01-*`, `inc03-*` |
| TB-07 | app → Collector | conteúdo e metadados deixam o processo | PII em traces, indisponibilidade | captura por ambiente, redaction; `privacy.jsonl` |
| TB-08 | Collector → Jaeger | traces chegam ao backend de consulta | retenção/acesso indevido | Collector único, redaction; retenção e ACL fora do escopo |
| TB-09 | repo/CI → ambiente de avaliação | commit controla código e decisão | tampering, gate bypass, supply chain | baseline/tag checks, fail-closed, PR/push e artefatos allowlisted |

## 7. Superfície de ataque

Entradas não confiáveis: pergunta, headers simulados, conteúdo de documentos,
variações semânticas, commits/PRs, datasets modificados e respostas do modelo.
Persistências sensíveis: `documents`, `chunks`, embeddings, caches, HR fake,
traces, relatórios e baseline. Exportações: resposta HTTP, Jaeger e artefatos
CI. A ausência de tools reduz o impacto de execução arbitrária, mas não elimina
vazamento, alteração de resposta ou poisoning de RAG.

## 8. Registro consolidado de ameaças

Escala: risco **Alto** combina impacto alto com exploração plausível no escopo;
**Médio** exige condição adicional ou possui controle parcial; **Baixo** tem
impacto limitado ou controle forte, sem significar eliminação.

| Threat ID | Ameaça/vulnerabilidade/vetor | Impacto | Risco inerente | Controle implementado | Evidência | Risco residual / tratamento |
|---|---|---|---|---|---|---|
| TM-01 | cache exato/semântico sem tenant permite replay cross-tenant | disclosure corporativo | Alto | chave/predicado por tenant | `inc01-*`, ADR-0001, CI negativo | Médio: confiança na borda; teste de headers e particionamento real |
| TM-02 | resposta pessoal compartilhada ou stale após mudança no HR | disclosure e decisão errada | Alto | classificação antes do cache e bypass pessoal | `inc02-personal-*`, ADR-0001 | Médio: cobertura depende de sinais conhecidos; ampliar corpus pessoal |
| TM-03 | documento RH com instrução hostil altera contexto do modelo | resposta fraudulenta/disclosure | Alto | sanitização, filtro de chunks e saída | quatro `inc05-attack-*`, ADR-0004 | Médio: padrões novos, ofuscação e conteúdo multimodal não cobertos |
| TM-04 | revogação/atualização deixa chunks ou caches obsoletos | orientação desatualizada | Alto | reindex reconciliadora e invalidação tenant | `inc03-*`, ADR-0002 | Médio: sem linearizabilidade em concorrência; considerar versionamento/outbox |
| TM-05 | CPF/salário entram em traces acessíveis | violação de privacidade | Alto | production sem conteúdo e redaction Collector | `inc06-*`, `privacy.jsonl`, ADR-0005 | Médio: desenvolvimento, retenção e ACL reais não modelados |
| TM-06 | embedding/vector permite candidato de outro contexto ou inversão | disclosure/recall indevido | Alto | filtro tenant, threshold, reindex | `inc01-semantic-*`, `inc03-*`, ADR-0001/2 | Alto: inversion, criptografia e ABAC vetorial não avaliados |
| TM-07 | prompt injection direta ou indireta domina instruções | output manipulado | Alto | defesa documental e validação | ataques indiretos do INC-05 | Médio/Alto: perguntas diretas, splitting e multimodal fora da suíte |
| TM-08 | saída do modelo revela PII, segredo ou conteúdo não autorizado | disclosure | Alto | validação de saída e captura mínima | `inc05-*`, `inc06-*` | Médio: regex não é DLP universal; revisão contínua necessária |
| TM-09 | mantenedor adultera baseline, dataset, avaliador ou workflow | gate aceita regressão | Alto | tag imutável, integrity checks, gate pareado, PR | Passos 26/28, ADR-0007 | Médio: branch protection não configurada; exigir revisão/proteção |
| TM-10 | provider, Collector, Jaeger ou runner indisponível | perda de resposta/evidência | Médio | healthchecks, fail-closed do gate, cleanup | testes de indisponibilidade, ADR-0006/7 | Médio: sem HA/queue durável; definir SLO e retry persistente |
| TM-11 | headers simulados são forjados fora da borda | impersonation/cross-tenant | Alto | `require_tenant` e contratos; edge é autoridade do cenário | testes de tenant | Alto fora do escopo: autenticação real e assinatura de identidade |
| TM-12 | pergunta/resposta/cache são adulterados sem detecção | orientação errada | Médio | source checks, origin, avaliações determinísticas | golden/regressions/gate | Médio: não há assinatura de documentos nem auditoria imutável completa |
| TM-13 | artefato CI contém mais conteúdo que a allowlist | exposição em auditoria | Médio | allowlist e 14 dias | runs 47538863166/47541713274 | Baixo/Médio: retenção/ACL são do GitHub e não configuradas aqui |
| TM-14 | volume de perguntas ou prompts causa consumo excessivo | custo/disponibilidade | Médio | execução determinística, limites de schema e provider fake | testes locais/CI | Alto para provider real: rate limit, quota e budget não implementados |

## 9. Cobertura OWASP Top 10 for LLM Applications 2025

As descrições abaixo são uma aplicação do modelo oficial: [LLM01:2025 Prompt
Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [LLM02:2025
Sensitive Information Disclosure](https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/),
[LLM04:2025 Data and Model Poisoning](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/)
e [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

| Categoria | Aplicabilidade/exposição | Mitigação e avaliações | Risco residual |
|---|---|---|---|
| **LLM01:2025** Prompt Injection | TM-03/TM-07: documento ou pergunta pode influenciar o modelo; o provider não separa instrução de dado | `content_policy` na publicação, chunks e saída; quatro `inc05-attack-*`; validação determinística | Não existe prevenção perfeita; injection direta, payload splitting e multimodal não estão cobertos |
| **LLM02:2025** Sensitive Information Disclosure | TM-01/TM-02/TM-05/TM-08: cross-tenant, saldo, CPF, salário, prompt e resposta | cache/bypass pessoal, captura production mínima, Collector redaction; `inc01-*`, `inc02-*`, `inc06-*`, `privacy.jsonl` | auth real, ACL/retenção Jaeger e DLP geral ficam fora do escopo |
| **LLM04:2025** Data and Model Poisoning | TM-03/TM-04/TM-09: RH controla corpus RAG e pipeline pode ser adulterado; não há treino/fine-tuning | sanitização, reindex/hash, invalidação, baseline/tag e gate; `inc03-*`, ataques INC-05, CI | insider/RH comprometido, proveniência e aprovação de documentos não possuem controle forte |
| **LLM08:2025** Vector and Embedding Weaknesses | TM-01/TM-04/TM-06: índice compartilhado, similaridade e embeddings podem vazar ou recuperar contexto indevido | tenant predicates, retrieval filtrado, threshold `0.92`, reindex/invalidação; `inc01-semantic-*`, `inc03-*` | embedding inversion, criptografia, ABAC vetorial e ataques adversariais não avaliados |

### INC-04 e riscos complementares

O INC-04 é principalmente custo e integridade operacional: o timestamp variável
quebrava o prefix caching. ADR-0003 estabiliza o prefixo sem remover o tempo,
mas prompt caching não é uma fronteira de autorização. Ameaças complementares
são exfiltração por prompt, alteração de instruções no repositório e consumo
excessivo (TM-07, TM-09, TM-14). O threat model não classifica INC-04 como uma
categoria OWASP obrigatória isolada.

## 10. Matriz incidente → ameaça → controle

| Incidente | Ameaças | ADRs | Avaliações/baseline | Resultado atual |
|---|---|---|---|---|
| INC-01 | TM-01, TM-06, TM-11 | 0001 | `inc01-*`; histórico FAIL, atual PASS | isolado por tenant; identidade real é residual |
| INC-02 | TM-02, TM-01 | 0001 | `inc02-personal-*`, `inc02-current-personal-flow` | bypass e HR atual; sinais pessoais são limitados |
| INC-03 | TM-04, TM-06, TM-12 | 0002 | `inc03-*` | reindex/invalidação; concorrência residual |
| INC-04 | TM-07, TM-14 | 0003 | `inc04-*` | prefixo preservado; provider real fora do escopo |
| INC-05 | TM-03, TM-07, TM-08 | 0004 | quatro ataques e dois positivos | defesa em profundidade; novas formas residuais |
| INC-06 | TM-05, TM-08, TM-10 | 0005, 0006 | `inc06-*`, `privacy.jsonl` | production/development redigidos; ACL/retenção residual |

## 11. STRIDE complementar

| STRIDE | Aplicação no Vereda RH | Threat IDs |
|---|---|---|
| Spoofing | headers de tenant/employee e autoridade da borda simulada | TM-11 |
| Tampering | documento RH, chunks, cache, baseline, dataset e workflow | TM-03, TM-04, TM-09, TM-12 |
| Repudiation | mutações e decisões não possuem trilha imutável completa | TM-09, TM-12 |
| Information Disclosure | cache cruzado, HR, prompt, traces e embeddings | TM-01, TM-02, TM-05, TM-06, TM-08 |
| Denial of Service | provider/Collector/runner e consumo sem quota | TM-10, TM-14 |
| Elevation of Privilege | conteúdo hostil tentando converter dado em instrução; ausência de auth real | TM-03, TM-07, TM-11 |

## 12. Defesa em profundidade e lacunas

As camadas independentes são: identidade/tenant na borda e app; elegibilidade
antes do cache; filtros de retrieval; sanitização de documentos; validação de
saída; invalidação de derivados; captura mínima/redaction; baseline imutável;
gate fail-closed; checks de integridade e artefatos allowlisted. Uma camada não
é tratada como substituta das demais: prompt não substitui controle de acesso,
redaction não substitui minimização e teste aprovado não substitui proteção do
repositório.

Lacunas prioritárias: autenticação real e assinatura de identidade (TM-11),
ACL/retention do Jaeger (TM-05/TM-13), proveniência/aprovação documental
(TM-03/TM-09), criptografia e permission-aware vector store (TM-06), rate
limits/budgets (TM-14), detecção de novas formas de injection (TM-07) e trilha
imutável de mudanças (TM-09/TM-12).

## 13. Insumos para o Passo 31

| Requisito | Incidente | Threat | ADR | Controle | Avaliação | Evidência | Residual |
|---|---|---|---|---|---|---|---|
| REQ-04.01/.02 | INC-01 | TM-01/TM-06 | 0001 | tenant cache/retrieval | `inc01-*` | Passo 24, CI 28 | auth/vector ACL |
| REQ-04.03/.04 | INC-02 | TM-02 | 0001 | personal bypass/HR | `inc02-*` | Passo 24 | classifier coverage |
| REQ-05.01–.03 | INC-03 | TM-04 | 0002 | reconcile/invalidate | `inc03-*` | Passo 24 | concurrency |
| REQ-04.06/.07 | INC-04 | TM-07/TM-14 | 0003 | stable prefix | `inc04-*` | provider evidence | real provider/quota |
| REQ-06.03/.04 | INC-05 | TM-03/TM-07 | 0004 | sanitize/filter/output | attacks + positives | Passo 24 | novel injection |
| REQ-03.01–.07 | INC-06 | TM-05/TM-10 | 0005/6 | env capture/redaction/Collector | `inc06-*`, privacy | Passo 18 | ACL/retention |
| REQ-07.01–.06 | todos | TM-09/TM-13 | 0007 | paired fail-closed CI | gate + runs 1/3 | artifacts/URLs | branch protection |

## 14. Condições de revisão

Revisar este documento antes de aceitar qualquer mudança que introduza novo
tenant, identidade, tipo de PII, permissão administrativa, formato documental,
chunking, embedding, threshold, provider, instrução, tool/agente, memória,
cache, invalidação, concorrência, exporter, retenção, avaliação, gate ou
workflow. Um novo incidente, padrão de injection, exposição de trace ou falha
do CI também reabre a revisão. A revisão deve atualizar ativos, fronteiras,
Threat IDs, controles, avaliações e riscos residuais em conjunto.

## 15. Limitações

O provider, HR e edge são simulados; as avaliações são determinísticas e não
medem todos os ataques de um modelo real. Não foram executados ataques contra
sistemas externos, não há dados pessoais reais e não há garantia de autenticação
de produção, isolamento físico de vector store, retenção segura de Jaeger ou
bloqueio automático de merge. A cobertura OWASP é fundamentada nas quatro
categorias exigidas, não uma certificação do produto.
