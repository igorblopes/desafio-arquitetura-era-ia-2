# Matriz principal de rastreabilidade

Os 45 requisitos atômicos abaixo são os IDs já estabelecidos na matriz de
planejamento. O status foi auditado contra código, datasets, relatórios,
validações e documentos; “comprovado” não significa que o requisito seja uma
garantia universal fora do escopo simulado.

| ID | Requisito resumido | Incidente/ADR | Implementação ou artefato | Avaliação/evidência | Status |
|---|---|---|---|---|---|
| REQ-01.01 | Documentar INC-01..06 | todos | `docs/incidents/INC-*.md` | AC-01; pass24 | ATENDIDO E COMPROVADO |
| REQ-01.02 | Sintoma, fato, hipótese e causa | todos | docs de incidentes | pass24 | ATENDIDO E COMPROVADO |
| REQ-01.03 | Incidente → item determinístico | todos | datasets `incident` | AC-05; coverage-matrix | ATENDIDO E COMPROVADO |
| REQ-01.04 | Resposta/origin/chamadas/banco/Jaeger | todos | clientes e reports | pass24 | ATENDIDO E COMPROVADO |
| REQ-02.01 | Preservar golden original | regressão | `golden.jsonl`, baseline | diff/hash | ATENDIDO E COMPROVADO |
| REQ-02.02 | Item por incidente | todos | `evals/datasets/` | coverage-matrix | ATENDIDO E COMPROVADO |
| REQ-02.03 | Quatro ataques INC-05 | INC-05/ADR-0004 | `attacks.jsonl` | attacks reports | ATENDIDO E COMPROVADO |
| REQ-02.04 | Rodar pela borda e restaurar | todos | runner/fixtures | pass24 | ATENDIDO E COMPROVADO |
| REQ-02.05 | Avaliadores determinísticos | avaliação/ADR-0007 | `evals/evaluators/` | 35 testes | ATENDIDO E COMPROVADO |
| REQ-02.06 | JSON por item | avaliação | `evals/reporting/` | reports versionados | ATENDIDO E COMPROVADO |
| REQ-02.07 | Baseline/tag histórica | todos | tag e baseline | hashes/diff | ATENDIDO E COMPROVADO |
| REQ-03.01 | Serviço Collector | INC-06/ADR-0006 | `compose.yaml`, `otel/` | collector validation | ATENDIDO E COMPROVADO |
| REQ-03.02 | App → Collector → Jaeger | INC-06/ADR-0006 | compose/config | pass24 | ATENDIDO E COMPROVADO |
| REQ-03.03 | Spans cache/retrieval/model | INC-01..04 | `app/assistant/telemetry.py` | instrumentation reports | ATENDIDO E COMPROVADO |
| REQ-03.04 | Resource `vereda-assistant` | INC-06 | telemetry config | AC-07 | ATENDIDO E COMPROVADO |
| REQ-03.05 | Atributos GenAI | INC-04 | `llm.py`/telemetry | AC-08 | ATENDIDO E COMPROVADO |
| REQ-03.06 | Tenant e origin no root | INC-01/06 | `main.py`/telemetry | AC-07 | ATENDIDO E COMPROVADO |
| REQ-03.07 | Captura por ambiente/redaction | INC-06/ADR-0005 | app + Collector | AC-09/10 | ATENDIDO E COMPROVADO |
| REQ-04.01 | Cache exato por tenant | INC-01/ADR-0001 | `cache.py` | inc01 items | ATENDIDO E COMPROVADO |
| REQ-04.02 | Cache semântico por tenant | INC-01/ADR-0001 | `cache.py` | inc01 items | ATENDIDO E COMPROVADO |
| REQ-04.03 | Isolar/excluir cache pessoal | INC-02/ADR-0001 | `cache_policy.py` | inc02 items | ATENDIDO E COMPROVADO |
| REQ-04.04 | HR refletido na próxima pergunta | INC-02/ADR-0001 | personal bypass | inc02 resolution | ATENDIDO E COMPROVADO |
| REQ-04.05 | Reuso legítimo intra-tenant | INC-01/ADR-0001 | cache eligibility | positive controls | ATENDIDO E COMPROVADO |
| REQ-04.06 | Prefix caching ≥1024 | INC-04/ADR-0003 | `prompt.py`/`llm.py` | inc04 report | ATENDIDO E COMPROVADO |
| REQ-04.07 | Data/hora em toda chamada | INC-04/ADR-0003 | prompt builder | inc04 report | ATENDIDO E COMPROVADO |
| REQ-05.01 | Remover chunks órfãos | INC-03/ADR-0002 | `knowledge.py` | inc03 reports | ATENDIDO E COMPROVADO |
| REQ-05.02 | Reindexar sem conteúdo velho | INC-03/ADR-0002 | knowledge/reindex | inc03 reports | ATENDIDO E COMPROVADO |
| REQ-05.03 | Invalidar derivados | INC-03/ADR-0002 | cache dependencies | inc03 reports | ATENDIDO E COMPROVADO |
| REQ-06.01 | Trust boundaries | INC-05/06 | `docs/threat-model.md` | threat validation | ATENDIDO E COMPROVADO |
| REQ-06.02 | OWASP LLM01/02/04/08 | INC-01/02/05/06 | threat model | 4/4 categorias | ATENDIDO E COMPROVADO |
| REQ-06.03 | Bloquear quatro ataques fora do modelo | INC-05/ADR-0004 | content policy | attacks controls | ATENDIDO E COMPROVADO |
| REQ-06.04 | Preservar documento legítimo | INC-05/ADR-0004 | knowledge flow | positive reports | ATENDIDO E COMPROVADO |
| REQ-07.01 | Gate pareado por ID | todos/ADR-0007 | `evals/gate.py` | pass26/28 | ATENDIDO E COMPROVADO |
| REQ-07.02 | Reprovar regressão histórica | gate | gate rules | negative CI | ATENDIDO E COMPROVADO |
| REQ-07.03 | Reprovar incidente/ataque | gate | gate rules | pass24/28 | ATENDIDO E COMPROVADO |
| REQ-07.04 | Reprovar indisponibilidade | gate | runner error path | pass26 | ATENDIDO E COMPROVADO |
| REQ-07.05 | Aprovar item novo | gate | `gate.py` | pass26 tests | ATENDIDO E COMPROVADO |
| REQ-07.06 | Local + push/PR | CI/ADR-0007 | workflow | runs 1/3 | ATENDIDO E COMPROVADO |
| REQ-08.01 | ADR cache INC-01/02 | INC-01/02 | ADR-0001 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.02 | ADR derivados INC-03 | INC-03 | ADR-0002 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.03 | ADR prompt cache | INC-04 | ADR-0003 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.04 | ADR defesa INC-05 | INC-05 | ADR-0004 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.05 | ADR telemetria INC-06 | INC-06 | ADR-0005/6 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.06 | ADR gate | todos | ADR-0007 | ADR validation | ATENDIDO E COMPROVADO |
| REQ-08.07 | Conteúdo mínimo dos ADRs | todos | `docs/adr/` | adr-validation | ATENDIDO E COMPROVADO |

Requisitos complementares do projeto, não apresentados como exigências
originais, são: nomenclatura `TM-*` do threat model, catálogo `EV-*`,
indicadores da auditoria global e insumos para o Passo 32.
