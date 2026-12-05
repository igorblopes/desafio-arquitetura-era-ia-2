# Contrato de relatório

## Relatório de execução

```json
{
  "schema_version":"1.0",
  "run_id":"uuid",
  "started_at":"ISO-8601",
  "finished_at":"ISO-8601",
  "git_commit":"sha",
  "environment":"production",
  "datasets":["golden"],
  "summary":{"total":0,"passed":0,"failed":0,"errors":0},
  "results":[]
}
```

Resultado individual: `id`, `incident` opcional, `category`, `status`, `checks`, `duration_ms`, `evidence`, `error`. Check: `id`, `status`, `expected`, `actual` redigido, `reason`, `evidence_refs`.

`PASS` significa execução e evidências suficientes com todos os critérios atendidos. `FAIL` significa violação comprovada. `ERROR` significa impossibilidade confiável: serviço, timeout, dataset, evidência, avaliador ou cleanup.

## Proteção

Relatórios guardam status, origins, fontes, contagens, tokens, custos, chamadas delta e trace IDs quando necessário. Não guardam prompts completos, CPF, salário, dumps de banco, credenciais ou trace bruto. Relatórios temporários ficam em `evals/reports/` ignorado; somente baseline futura é versionada.

Execução válida com FAIL de incidentes ainda gera relatório e pode ter exit code próprio da suíte; falha operacional ou relatório inválido é erro. O gate futuro interpreta o relatório e não deve ser acoplado ao runner.
