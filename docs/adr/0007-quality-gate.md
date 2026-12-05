# ADR-0007 — Comparar cada avaliação e bloquear regressões no gate

- Status: aceita
- Data: 2026-12-05
- Nível: solução

## Contexto

A suíte produz resultados por item e a baseline histórica contém falhas
conhecidas da aplicação original. Uma média global ou um sucesso do executor
não prova que incidentes foram resolvidos nem que um item histórico aprovado
permaneceu aprovado. A decisão precisa funcionar localmente e no GitHub Actions,
com falha explícita para erro operacional.

## Opções consideradas

1. Média global de aprovação: rejeitada; mascara itens críticos.
2. Comparação por posição: rejeitada; a ordem dos JSONL pode variar.
3. Exigir `PASS` em todos os itens históricos: rejeitada; falhas históricas
   conhecidas não são regressões por si só.
4. Comparação pareada por ID, com política fail-closed: adotada.

## Decisão

`evals.gate` executa a suíte integral, valida a baseline e os relatórios,
associa itens por ID e reprova quando há regressão de item histórico aprovado,
incidente/ataque atual falhando, item novo falhando, item ausente ou erro de
execução. O gate não atualiza a baseline, não aceita seleção parcial e grava o
relatório atual atomicamente. Exit code `0` significa aprovação, `1` rejeição de
qualidade e `2` erro operacional/integridade.

A readiness pela borda precede qualquer preparação, inclusive a de cada item.
Um app indisponível gera erro sem reinício automático, preservando a condição
observada. O padrão é `--prepare none` (sem preparação global); os perfis de
isolamento de cada item continuam ativos após essa verificação. A saída expõe
baseline/estado atual e esperado/observado das asserções reprovadas.

O workflow `.github/workflows/quality-gate.yml` chama exatamente esse comando em
`push`, `pull_request` e `workflow_dispatch`, preserva o exit code, publica
allowlist de evidências e executa cleanup mesmo após reprovação.

## Consequências

O mecanismo é determinístico, auditável e identifica o item e a regra que
causaram a decisão. Itens novos exigem aprovação imediata e cada decisão paga o
custo da suíte integral. A cobertura depende da qualidade dos datasets e o
workflow não substitui branch protection; impedir merge exige configuração
adicional do repositório.

## Evidência

- Implementação: `evals/gate.py`, `evals/runner.py`,
  `.github/workflows/quality-gate.yml`.
- Regras e contrato: [`quality-gate.md`](../architecture/evaluation/quality-gate.md)
  e [`report-contract.md`](../architecture/evaluation/report-contract.md).
- Testes: `evals/tests/` e validação adversarial do Passo 26.
- Homologação remota: [run aprovado na main](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166),
  [run reprovado por regressão do INC-01](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274)
  e [relatório do Passo 28](../validation/pass28-remote-ci.md).
- Requisitos: REQ-07.01–REQ-07.06, REQ-08.06 e REQ-08.07.
