# Estratégia de baseline histórica

## Finalidade

Registrar o comportamento da aplicação original antes das correções, com os mesmos IDs, datasets, avaliadores e contratos usados depois. A baseline deve mostrar os seis incidentes falhando, os quatro ataques bem-sucedidos e os positivos realmente observados.

## Processo futuro

```text
implementar suíte → regressões/ataques → validar app original
→ subir clean → rodar integral → revisar relatório
→ salvar evals/baselines/v1-baseline.json
→ criar/publicar tag v1-baseline
```

Esse processo pertence ao Passo 14; o arquivo e a tag não são criados agora. A integridade de `app/` deve continuar igual a `465b4ef...`.

## Imutabilidade

Baseline é artefato histórico, revisado por diff e protegido contra sobrescrita por execução comum. Mudança de ID, critério ou baseline exige novo processo explícito. Evidências sensíveis permanecem redigidas.

## Compatibilidade

O relatório registra `git_commit`, versão dos datasets e schema. Uma execução atual compara por ID; item histórico ausente é erro de gate, item novo exige PASS, e `ERROR` nunca é aprovado.
