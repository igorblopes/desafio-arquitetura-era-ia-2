# ADR-0007 — Quality gate com comparação pareada

## Contexto

A suíte produz resultados individuais, mas sucesso do executor não significa
que a versão corrigida atende aos requisitos. A baseline histórica também
contém falhas conhecidas que não podem ser confundidas com regressões novas.

## Decisão

Implementar um gate independente do domínio da aplicação. Ele reutiliza o
loader e o executor existentes, exige a execução integral, valida a integridade
dos relatórios, associa resultados por ID e aplica regras fail-closed para
regressões, incidentes, ataques, itens novos, erros e itens ausentes.

O gate não atualiza a baseline, não aceita seleção parcial de datasets e grava
seu relatório de forma atômica. A execução atual recebe um caminho temporário
exclusivo, impedindo que um relatório aprovado anterior seja reutilizado.

## Alternativas

- Média global de aprovação: rejeitada; mascara itens críticos.
- Comparação por posição: rejeitada; a ordem dos JSONL pode variar.
- Exigir `PASS` em todos os itens históricos: rejeitada; falhas ordinárias
  conhecidas devem ser distinguidas de regressões.
- Comparação pareada por ID: adotada.

## Consequências

O gate é determinístico, auditável e adequado para execução local e CI. Itens
novos exigem aprovação imediata. A decisão não depende de modelo, banco ou
telemetria além das evidências já produzidas pela suíte. O custo é a execução
integral da avaliação antes de cada decisão.

## Riscos residuais

A política depende da qualidade do inventário produzido pelos datasets. Um
dataset mal especificado continua sendo um risco de cobertura; por isso o gate
valida IDs, categorias, incidentes e estado operacional antes de aprovar.
