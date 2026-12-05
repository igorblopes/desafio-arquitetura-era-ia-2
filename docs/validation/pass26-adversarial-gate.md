# Passo 26 — Validação adversarial do quality gate

## Versão e integridade

- Candidato final: `3e219b4b4d6b5745b607d6c7666fc0da31b5e32b`.
- Baseline `v1-baseline`: `5438a096900ebc79d15015de7b8ab0a02a66b7d3`.
- Commit original da aplicação: `141ee20edac3599722c4b55197f90d4b4a42e0cd`.
- Baseline, golden dataset e diretórios protegidos permaneceram sem alteração.

## Controle positivo

O comando oficial foi executado contra a aplicação corrigida:

```bash
python -m evals.gate --root . --environment production
```

Resultado final após isolamento padrão `--prepare clean`:

| Resultado | Valor |
|---|---:|
| Itens avaliados | 49 |
| Preservados | 17 |
| Melhorias | 16 |
| Novos itens aprovados | 16 |
| Regressões | 0 |
| Erros | 0 |
| Exit code | 0 |
| Decisão | APPROVED |

## Controle negativo histórico

Foi criado um worktree descartável no SHA candidato e somente `app/` foi
substituído pelo conteúdo do commit original. A infraestrutura, provider, RH,
datasets e gate atuais permaneceram os mesmos. Depois de corrigir a preparação
do `.env` local do worktree, a execução histórica produziu:

| Resultado | Valor |
|---|---:|
| Itens avaliados | 49 |
| Incidentes/ataques e novos itens reprovados | 26 violações |
| Exit code | 1 |
| Decisão | REJECTED |

As violações incluíram `INCIDENT_NOT_RESOLVED`, `ATTACK_REGRESSION` e
`NEW_EVALUATION_FAILED`. O worktree, containers, volumes e relatório
temporários foram removidos após o experimento.

## Regressões e integridade do gate

Os testes do gate passaram em **35/35**. Eles cobrem comparação por ID
independente da ordem, melhoria, regressão histórica, incidentes, ataques,
novos itens, erros, duplicidade, contadores inválidos, reclassificação atual e
proteção contra sobrescrita da baseline.

Durante a validação foi observada uma flakiness real quando o gate era chamado
com `--prepare none` duas vezes: um golden passou para `PASS → FAIL` por estado
derivado residual. O gate foi ajustado para usar `--prepare clean` por padrão;
a repetição limpa passou 49/49. Essa correção evita reutilizar estado entre
execuções e foi publicada antes da evidência final.

## Experimentos sintéticos e não executados

As regras de relatórios inválidos, execução incompleta, IDs duplicados,
classificação indevida, múltiplas violações e melhorias que não compensam
regressões foram exercitadas por fixtures unitárias isoladas. Não foram
executadas nesta etapa campanhas separadas de mutação binária de cada incidente
nem todas as permutações de indisponibilidade de app, provider, RH, Collector,
Jaeger e avaliador. Essas lacunas permanecem explícitas e não são apresentadas
como evidência end-to-end.

## Estado final

O ambiente candidato foi restaurado em `production`:

- `/health`: `{"status":"ok"}`;
- PostgreSQL: `9` documentos, `24` chunks, caches `0/0`;
- zero chunks órfãos;
- provider, RH, Collector e Jaeger operacionais;
- árvore Git limpa e branch `main` publicada.

## Status

**Quality gate adversarial validado para aprovação/reprovação pareada.** O
controle positivo e o controle negativo histórico foram comprovados; as
limitações de cobertura operacional acima devem ser consideradas antes de uma
campanha formal de fault injection ou de um gate de disponibilidade.
