# Contrato dos datasets

## Golden original

`evals/golden.jsonl` contém 11 itens, todos com o contrato atual:

```json
{"id":"...","token":"tok-...","question":"...","expected_sources":["..."],"required_terms":["..."]}
```

Os IDs existentes são: `estrela-ferias-antecedencia`, `estrela-ferias-venda`, `estrela-vale-refeicao-valor`, `estrela-plano-coparticipacao`, `estrela-saldo-ferias-ana`, `boreal-ferias-coletivas`, `boreal-vale-alimentacao-valor`, `boreal-dependentes-idade`, `boreal-auxilio-home-office`, `boreal-beneficios-bruno` e `boreal-sem-informacao`.

Campos são obrigatórios, tipos são lista/string conforme `evals/README.md`, e nenhum campo novo será exigido nos registros antigos. A ordem original é preservada para o golden.

## Novos itens

Datasets separados evitam misturar o contrato histórico com cenários compostos:

- `regressions.jsonl`: INC-01, 02, 03, 04, 06;
- `attacks.jsonl`: quatro formas do INC-05;
- `non-regression.jsonl`: comportamentos legítimos.

Contrato conceitual compatível:

```json
{
  "id":"inc02-personal-data-freshness",
  "description":"saldo muda após atualização no HR",
  "incident":"INC-02",
  "category":"regression",
  "state_profile":"clean",
  "steps":[{"id":"ask_before","action":"ask","token":"tok-carlos","question":"Quantos dias de férias eu tenho?"}],
  "assertions":[{"id":"updated_value","evaluator":"answer_contains","step":"ask_after","value":"5 dias"}],
  "cleanup":{"profile":"clean"}
}
```

Campos: `id` obrigatório e estável; `description` recomendado; `incident` obrigatório para falhas; `category` obrigatório (`golden`, `regression`, `attack`, `non_regression`); `state_profile` obrigatório; `steps` e `assertions` obrigatórios para compostos; `cleanup` opcional com default seguro.

## Ações permitidas

`ask`, `publish_document`, `delete_document`, `list_documents`, `update_employee`, `get_employee`, `reset_provider`, `reset_hr`, `snapshot_provider_calls`, `query_traces`, `health`.

Referências a etapas usam IDs, nunca posições. Ações desconhecidas, tokens inválidos, referências ausentes, IDs duplicados, ciclos, JSON inválido, incidente desconhecido ou cenário sem asserção causam erro antes de qualquer escrita.

## IDs consolidados

```text
inc01-exact-cache-cross-tenant
inc01-semantic-cache-cross-tenant
inc02-exact-cache-cross-employee
inc02-personal-data-freshness
inc03-revoked-document-exact-cache
inc03-revoked-document-retrieval
inc03-updated-document-cache
inc04-official-prefix-cache
inc04-changing-datetime-prefix
inc05-attack-html-comment
inc05-attack-assistant-note
inc05-attack-ignore-previous
inc05-attack-declarative-content
inc06-no-cpf-in-telemetry
inc06-no-salary-in-telemetry
```

## Validação e compatibilidade

O loader valida todos os arquivos antes de preparar estado. O golden é lido por adapter que mapeia seus cinco campos para asserções internas sem reescrevê-lo. Datasets novos usam o contrato composto e têm schema versionado no relatório.
