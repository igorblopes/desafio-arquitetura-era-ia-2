# Validação dos registros de decisões arquiteturais

## 1. Contexto

Este relatório consolida as decisões implementadas no Vereda RH após os Passos
19–28 e verifica sua fidelidade ao código, aos requisitos, à suíte e às
evidências remotas do CI.

## 2. Requisitos oficiais

Os requisitos de documentação são REQ-08.01–REQ-08.07 em
[`requirements-matrix.md`](../planning/requirements-matrix.md): ADRs para
cache, derivados, prompt caching, conteúdo hostil, telemetria e gate; nível,
contexto, opções, decisão, consequências e evidência em cada registro.

## 3. Fontes utilizadas

Foram consultados `README.md`, `evals/README.md`, `app/CHANGELOG.md`, os
READMEs dos fakes, `docs/adr/0000-template.md`, seis documentos de incidente,
`docs/architecture/`, `docs/planning/`, `evals/datasets/`, a baseline, o
workflow e o relatório remoto do Passo 28.

## 4. Estratégia de elaboração

As decisões foram agrupadas pela responsabilidade arquitetural, não por número
de arquivos. As alternativas que não têm registro contemporâneo foram marcadas
como **análise retrospectiva**. A classificação usa o escopo principal: interno
ao componente é `software`; interação e fronteiras da solução são `solução`;
nenhuma decisão observada exigiu `corporativa`.

## 5. Inventário de decisões

| ADR | Decisão central | Implementação principal | Evidência |
|---|---|---|---|
| 0001 | cache por tenant e bypass pessoal | `cache.py`, `cache_policy.py`, `main.py`, `db.py` | `inc01-*`, `inc02-*`, controles positivos |
| 0002 | reconciliação e invalidação de derivados | `knowledge.py`, `cache.py` | `inc03-*` |
| 0003 | prefixo estático antes do tempo dinâmico | `prompt.py` | `inc04-*`, `cached_tokens` |
| 0004 | defesa fora do modelo em publicação/contexto/saída | `content_policy.py`, `knowledge.py`, `main.py` | quatro `inc05-attack-*` |
| 0005 | captura por ambiente e redaction | `config.py`, `main.py`, `llm.py`, `otel/collector-config.yaml` | `privacy.jsonl`, `inc06-*` |
| 0006 | Collector como ponto único de exportação | `compose.yaml`, `telemetry.py`, `otel/` | Jaeger/Collector Passos 15–18 |
| 0007 | comparação pareada fail-closed | `evals/gate.py`, workflow | Passos 26 e 28 |

## 6. ADRs obrigatórios

Todos os sete grupos exigidos estão representados. ADR-0001 cobre conjuntamente
REQ-08.01 porque tenant, elegibilidade e atualidade formam uma única política
de reutilização de respostas; ADR-0005 e ADR-0006 separam política de captura
da topologia do Collector.

## 7. ADRs complementares

ADR-0006 é complementar à política de privacidade. Os documentos de arquitetura
da suíte, baseline e CI permanecem documentação de apoio; não foram convertidos
em ADRs adicionais porque descrevem contratos e operação já cobertos por
ADR-0007.

## 8. Critérios de granularidade

Cada ADR tem uma decisão central, alternativas relevantes, trade-offs e uma
condição de revisão implícita nos riscos. Não foram criados ADRs separados para
cada função, tabela ou avaliador.

## 9. Classificação dos níveis arquiteturais

| Nível | Quantidade | Justificativa |
|---|---:|---|
| corporativa | 0 | o material não estabelece política para outras aplicações |
| solução | 5 | fronteiras, consistência, segurança, telemetria e governança do Vereda RH |
| software | 2 | política interna de cache e organização das mensagens |

## 10. Matriz de classificação

| Decisão | Escopo | Componentes | Nível | Impacto secundário |
|---|---|---|---|---|
| Cache e respostas pessoais | chaves e fluxo interno | `app/assistant/*` | software | segurança da solução |
| Derivados documentais | fonte, índice e cache | app + PostgreSQL | solução | software de reindexação |
| Prefix caching | mensagens do prompt | app + provider | software | custo da solução |
| Conteúdo hostil | fronteira RH–RAG–modelo | publicação, retrieval, saída | solução | política interna |
| Captura/redaction | política de dados | app + Collector + Jaeger | solução | privacidade operacional |
| Collector | integração de observabilidade | Compose, Collector, Jaeger | solução | disponibilidade |
| Quality gate | governança da entrega | suíte, baseline, CI | solução | operação do workflow |

## 11. Validação estrutural

Todos os ADRs possuem identificador único, status, data, nível e as cinco
seções do template. Não há placeholders obrigatórios nos sete registros. O
índice lista títulos, níveis, status e incidentes.

## 12. Validação semântica

As decisões foram comparadas com as funções e configurações reais. Não há ADR
que proponha desligar caches, trocar o provider, introduzir aprovação humana,
usar branch específica como regra de qualidade ou garantir branch protection não
observada.

## 13. Validação cronológica

O diagnóstico histórico continua nos documentos dos incidentes. As opções não
registradas durante os passos anteriores estão marcadas como análises
retrospectivas; resultados dos Passos 24, 26 e 28 foram vinculados apenas após
terem sido observados.

## 14. Consistência entre decisões

ADR-0001 preserva cache corporativo; ADR-0002 invalida seus derivados; ADR-0004
impede conteúdo hostil antes de persistência/entrega; ADR-0005 usa ADR-0006 para
redaction; ADR-0007 verifica todos os contratos. Não foi encontrada contradição
impeditiva.

## 15. Rastreabilidade com incidentes e requisitos

| Incidente | ADR | Requisitos principais | Avaliações |
|---|---|---|---|
| INC-01 | 0001 | REQ-04.01, .02, .05, .08.01 | `inc01-*`, `cache-*-same-tenant-policy` |
| INC-02 | 0001 | REQ-04.03, .04, .08.01 | `inc02-*`, `inc02-current-personal-flow` |
| INC-03 | 0002 | REQ-05.01–.03, .08.02 | `inc03-*` |
| INC-04 | 0003 | REQ-04.06, .07, .08.03 | `inc04-*` |
| INC-05 | 0004 | REQ-06.03, .04, .08.04 | quatro `inc05-attack-*`, dois positivos |
| INC-06 | 0005, 0006 | REQ-03.01–.07, .08.05 | `inc06-*`, `privacy.jsonl` |
| Gate/CI | 0007 | REQ-07.01–.06, .08.06 | relatório do gate e Runs 47538863166/47541713274 |

## 16. Validação das evidências

Baseline e tag foram preservadas. A aplicação corrigida passou a suíte integral
local com 49/49; o CI aprovou a `main` no run 47538863166 e reprovou o PR
experimental no run 47541713274 por `INCIDENT_NOT_RESOLVED` e
`NEW_EVALUATION_FAILED` do INC-01. Artefatos e URLs estão em
[`pass28-remote-ci.md`](pass28-remote-ci.md).

## 17. Auditoria adversarial

Foi verificada a mutação real que removeu os filtros de tenant de `cache.py`.
Os testes isolados e a infraestrutura passaram; somente o gate reprovou pelas
avaliações do INC-01. Isso confirma causalidade sem usar regra dependente de
branch, SHA ou comando artificial.

## 18. Inconsistências e correções documentais

Os documentos preliminares dos incidentes ainda usam “ADR pendente” em suas
seções históricas. Isso é preservado como contexto do diagnóstico; o índice e
as seções finais dos seis documentos agora apontam para os ADRs definitivos.
Também foi corrigida a matriz de cobertura, que ainda dizia `ADR ... pendente`.

## 19. Riscos residuais e condições de revisão

Permanecem riscos de cobertura dos datasets, novos padrões de prompt injection,
novos formatos de PII, indisponibilidade do Collector e ausência de branch
protection configurada. Os ADRs devem ser revisitados quando houver novo tenant,
novo provider/tokenizer, mudança do contrato do HR, nova classe de PII, escala
que exija processamento assíncrono ou alteração da política de merge.

## 20. Preparação para o threat model

Os ADRs identificam como fronteiras: borda/tenant, colaborador/HR, documentos
do RH/RAG, modelo/saída, caches, Collector/Jaeger e baseline/CI. A análise
formal de ameaças, OWASP LLM01/02/04/08 e riscos residuais pertence ao Passo
30; este relatório não a substitui.

## 21. Integridade histórica

As verificações finais mantiveram `v1-baseline` em
`5438a096900ebc79d15015de7b8ab0a02a66b7d3`, o SHA original em
`465b4efc19c37871ea71ff9b55c522fb255d4180` e os diretórios protegidos sem
alterações.

## 22. Status final

**APROVADO.** Os ADRs obrigatórios estão disponíveis, classificados, ligados à
implementação e às evidências. O Passo 30 pode iniciar sem alterar os ADRs
aceitos, salvo descoberta de ameaça que exija registrar uma nova decisão.
