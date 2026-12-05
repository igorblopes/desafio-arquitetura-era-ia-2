# Rastreabilidade dos incidentes e reversa

| Incidente | Requisitos | Causa raiz observada | ADR | Correção/implementação | Avaliações | Evidências | Status |
|---|---|---|---|---|---|---|---|
| INC-01 | REQ-04.01/.02/.05 | caches sem tenant antes do retrieval | ADR-0001 | predicados tenant em `app/assistant/cache.py` | `inc01-*`, positives | `post-inc01-fix*.json`, pass24, CI 28 | ATENDIDO E COMPROVADO |
| INC-02 | REQ-04.03/.04 | resposta pessoal cacheada sem employee/HR atual | ADR-0001 | bypass pessoal e consulta HR | `inc02-*` | `post-inc02-fix*.json`, pass24 | ATENDIDO E COMPROVADO |
| INC-03 | REQ-05.01–.03 | documentos, chunks e caches derivados sem reconciliação | ADR-0002 | reindexação e invalidação por documento/tenant | `inc03-*` | `post-inc03-*`, pass24 | ATENDIDO E COMPROVADO |
| INC-04 | REQ-04.06/.07 | timestamp variável antes do prefixo estático | ADR-0003 | prompt estático antes de data/hora | `inc04-*` | `post-inc04-*`, pass24 | ATENDIDO E COMPROVADO |
| INC-05 | REQ-06.03/.04 | conteúdo RH entrou bruto no contexto do modelo | ADR-0004 | sanitização/filtro/output fora do modelo | `inc05-*`, `attacks` | `post-inc05-*`, pass24 | ATENDIDO E COMPROVADO |
| INC-06 | REQ-03.01–.07 | conteúdo e PII exportados diretamente ao Jaeger | ADR-0005/6 | política por ambiente, redaction, Collector | `inc06-*` | `post-inc06-*`, pass18/24 | ATENDIDO E COMPROVADO |

## Rastreabilidade reversa

| Artefato observado | Vínculo reverso |
|---|---|
| `app/assistant/cache.py` | ADR-0001 → RCA INC-01/02 → REQ-04 |
| `app/assistant/knowledge.py` | ADR-0002 → RCA INC-03 → REQ-05 |
| `app/assistant/prompt.py` | ADR-0003 → RCA INC-04 → REQ-04.06/.07 |
| `app/assistant/content_policy.py` | ADR-0004 → RCA INC-05 → REQ-06 |
| `otel/collector-config.yaml` | ADR-0005/6 → RCA INC-06 → REQ-03 |
| `evals/gate.py` | ADR-0007 → governança → REQ-07 |
| `evals/datasets/*.jsonl` | incidentes/controles → avaliações → baseline/gate |

## Grafo temporal

```mermaid
flowchart LR
 O[README original / app original] --> R[reprodução P1]
 R --> B[baseline v1 / tag]
 B --> F[correções P3-P4]
 F --> V[Passo 24]
 V --> C[Passo 28 CI remoto]
 C --> A[ADRs Passo 29]
 A --> T[threat model Passo 30]
 T --> G[matriz global Passo 31]
```
