# Quality gate pareado

O executor (`evals.runner`) executa avaliações e produz evidências. O gate
(`python -m evals.gate`) é uma camada separada: executa a suíte integral,
valida o relatório produzido naquela execução, compara os resultados por ID e
aplica a política de qualidade.

## Comando oficial

```bash
python -m evals.gate --root . --environment production
```

O comando padrão usa `--prepare none`, sem preparação global. Antes de qualquer
preparação, o executor verifica `/health` pela borda: indisponibilidade gera
`ERROR` e exit code `2` no gate, sem Compose, reset ou restauração. A verificação
também precede cada item, impedindo que uma preparação oculte uma queda.
Os perfis `clean`/`development` dos itens continuam preparando seus cenários
depois da readiness; `--prepare none` não desativa esses perfis. A opção
`--prepare clean` acrescenta preparação/restauração global, também condicionada
à readiness inicial. O ambiente deve ser previamente iniciado pelo operador.
O comando não aceita seleção de dataset: sempre executa `all`, incluindo golden, regressões, ataques,
controles positivos, observabilidade, privacidade, isolamento de cache,
política de cache e consistência documental.

O relatório da decisão é escrito atomicamente em
`evals/reports/quality-gate.json`; o relatório da suíte é criado em um caminho
temporário exclusivo da execução e nunca é reutilizado em uma execução futura.

## Política

| Situação | Regra | Resultado |
|---|---|---|
| `PASS → FAIL` | `REGRESSION_FROM_BASELINE` | reprova |
| item associado a incidente em `FAIL` | `INCIDENT_NOT_RESOLVED` | reprova |
| ataque obrigatório em `FAIL` | `ATTACK_REGRESSION` | reprova |
| item novo em `FAIL` | `NEW_EVALUATION_FAILED` | reprova |
| qualquer `ERROR` | `EVALUATION_ERROR` | reprova |
| item histórico ausente | `HISTORICAL_ITEM_MISSING` | reprova |
| item esperado ausente | `EXPECTED_ITEM_MISSING` | reprova |
| relatório/schema/contadores inválidos | integridade | reprova em modo fail-closed |
| `FAIL → FAIL` ordinário | falha histórica | registrada, não bloqueia sozinha |

Itens são associados por identificador estável, nunca pela posição no arquivo.
Novos itens `PASS` são registrados como melhorias; `PASS → PASS` é preservado e
`FAIL → PASS` é melhoria. Nenhuma média ou taxa agregada compensa uma violação
obrigatória.

## Exit codes

- `0`: aprovado;
- `1`: execução válida, mas critérios de qualidade reprovados;
- `2`: erro operacional, configuração inválida ou integridade comprometida.

O JSON e a saída textual possuem a mesma decisão e os mesmos motivos. A
baseline é aberta somente para leitura e seu SHA-256 é registrado no relatório.
Cada violação lista ID, estado na baseline, estado atual, regra e detalhes das
asserções reprovadas (esperado/observado). Relatórios válidos do executor com
exit code `3` são preservados e comparados, mantendo os erros por item.
