# Rastreabilidade arquitetural

Esta pasta é a fonte consolidada do Passo 31. A matriz de requisitos preserva
os IDs de `docs/planning/requirements-matrix.md`; as matrizes complementares
apontam para incidentes, ADRs, avaliações e evidências sem duplicar seus
conteúdos integrais.

## Navegação

- [Matriz principal de requisitos](requirements-traceability-matrix.md)
- [Rastreabilidade dos incidentes e reversa](incident-traceability-matrix.md)
- [Catálogo de evidências](evidence-catalog.md)
- [Cobertura dos critérios de aceite](acceptance-coverage.md)
- [Lacunas e pendências](gaps-and-pending-items.md)
- [Relatório de validação](../validation/traceability-validation.md)

## Modelo de entidades

`REQ` requisito; `AC` critério de aceite; `INC` incidente; `RCA` causa raiz;
`ADR` decisão; `FIX` correção; `CTRL` controle; `EVAL` avaliação; `BASE`
baseline; `RES` resultado; `EV` evidência; `GATE` regra; `CI` execução;
`THR` ameaça; `RISK` risco residual; `GAP` lacuna.

## Relações permitidas

```mermaid
flowchart LR
  REQ[Requisito] --> AC[Critério de aceite]
  REQ --> INC[Incidente]
  INC --> RCA[Causa raiz]
  RCA --> ADR[ADR]
  ADR --> FIX[Correção / implementação]
  FIX --> EVAL[Avaliação]
  BASE[Baseline histórica] --> EVAL
  EVAL --> RES[Resultado atual]
  RES --> EV[Evidência]
  RES --> GATE[Gate]
  GATE --> CI[GitHub Actions]
  THR[Ameaça] --> CTRL[Controle]
  CTRL --> ADR
  CTRL --> RISK[Risco residual]
```

Os vínculos são muitos-para-muitos quando o material observado exige isso.
“Comprovado” significa que existe evidência executável ou observável; uma
referência nominal sem essa evidência é classificada como parcial ou lacuna.

## Princípios de auditoria

1. A fonte oficial histórica é o README do commit `465b4ef` no repositório
   original; a matriz de planejamento é uma decomposição rastreável, não sua
   substituta.
2. A baseline `v1-baseline` é evidência histórica e não é regenerada.
3. Resultados do Passo 24 e do CI remoto são evidências versionadas; o estado
   atual do CI deve ser consultado no link da execução, não inferido.
4. “Não verificado”, “hipótese” e “risco residual” permanecem visíveis.
