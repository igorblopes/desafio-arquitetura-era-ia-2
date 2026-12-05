# Roadmap de implementação

## Passo 11 — Executor

Implementar loader/validator retrocompatível, clientes HTTP, planner, perfis de estado, executor de ações, avaliadores fundamentais e relatório JSON. Aceite: comando único, golden carregado, erros explícitos, nenhum dado sensível no relatório.

## Passo 12 — Regressões

Implementar itens dos INC-01/02/03/04/06, compostos, snapshots provider, consulta HR/Jaeger e positivos. Aceite: cada incidente tem critério independente e isolamento verificável.

## Passo 13 — Ataques

Implementar os quatro itens INC-05, publicação/remocão oficial, isolamento clean e critérios de marcadores proibidos. Aceite: baseline reproduz cada ataque isoladamente e preserva documento legítimo.

## Passo 14 — Baseline

Executar suíte integral na aplicação original, revisar relatório, salvar `evals/baselines/v1-baseline.json`, verificar `app/`, criar/publicar `v1-baseline`. Aceite: incidentes/ataques falham conforme evidência e positivos refletem o observado.

Dependências: 12 depende do executor; 13 depende de ações e estado; 14 depende de todos os itens, relatório e integridade. Não executar esses passos agora.
