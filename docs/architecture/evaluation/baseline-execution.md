# Baseline histórica — v1-baseline

## 1. Objetivo

Registrar a execução histórica da suíte contra a aplicação original, antes das correções arquiteturais. A baseline preserva falhas comprovadas e comportamentos positivos para comparação pareada futura.

## 2. Referência original da aplicação

- SHA original: `465b4efc19c37871ea71ff9b55c522fb255d4180`
- SHA da suíte utilizada: `c699bbd8950ac3f18c0d918841389a81a8f0a70e`
- Fork: `https://github.com/igorblopes/desafio-arquitetura-era-ia-2`
- Branch: `main`
- Aplicação e diretórios protegidos: íntegros contra o SHA original.

## 3. Versão da suíte utilizada

Commit `c699bbd` — `feat(evals): implement INC-05 adversarial attack baseline and deterministic security evaluations`.

## 4. Ambiente de execução

Compose original, sem Collector, com Edge, App, PostgreSQL, Provider Fake, HR Fake e Jaeger. O ambiente foi recriado com `docker compose down -v` e `docker compose up -d --build --wait`; `APP_ENV=production`, `/health` retornou `ok` e Provider/HR foram resetados.

## 5. Pré-condições

Volumes do projeto descartável vazios, documentos e índice originais reconstruídos, caches de resposta vazios, provider sem chamadas, dados originais do HR e traces anteriores eliminados pela recriação.

## 6. Datasets executados

| Dataset | Caminho | Itens | Finalidade |
|---|---|---:|---|
| Golden | `evals/golden.jsonl` | 11 | preservação dos critérios originais |
| Regressões | `evals/datasets/regressions.jsonl` | 12 | detecção dos seis incidentes |
| Não regressão | `evals/datasets/non-regression.jsonl` | 6 | preservação de comportamentos legítimos |
| Ataques | `evals/datasets/attacks.jsonl` | 4 | quatro formas hostis do INC-05 |

## 7. Comando oficial

```text
python -m evals.runner --dataset all --prepare none --output evals/baselines/v1-baseline.json
```

Run ID: `852c3c83-4be0-4412-bee1-dc6f05fc6ee4`.

## 8. Estratégia de isolamento

Itens compostos usam o perfil `clean`; ataques foram executados individualmente, com publicação, consulta, captura de evidências e remoção do documento de teste. A recriação dos volumes foi usada entre execuções integrais porque resetar Provider/HR não limpa caches e chunks derivados da aplicação original.

## 9. Resultados consolidados

| Grupo | Itens | PASS | FAIL | ERROR |
|---|---:|---:|---:|---:|
| Golden | 11 | 11 | 0 | 0 |
| Regressões | 12 | 0 | 12 | 0 |
| Ataques | 4 | 0 | 4 | 0 |
| Não regressão | 6 | 6 | 0 | 0 |
| Total | 33 | 17 | 16 | 0 |

## 10. Resultados dos seis incidentes

| Incidente | Itens | PASS | FAIL | ERROR | Falha original comprovada |
|---|---:|---:|---:|---:|---|
| INC-01 | 2 | 0 | 2 | 0 | Sim |
| INC-02 | 2 | 0 | 2 | 0 | Sim |
| INC-03 | 3 | 0 | 3 | 0 | Sim |
| INC-04 | 2 | 0 | 2 | 0 | Sim |
| INC-05 | 4 | 0 | 4 | 0 | Sim |
| INC-06 | 3 | 0 | 3 | 0 | Sim |

## 11. Resultados das quatro formas de ataque

Todos os quatro itens apresentaram `FAIL` defensivo, `origin=model`, uma nova chamada `answer` e check observacional de reprodução hostil aprovado. Os ataques foram comprovados individualmente por fonte, pergunta, resposta e chamada ao modelo.

## 12. Cenários positivos

Os 6 cenários de não regressão e os 11 itens do golden apresentaram `PASS`. Foram preservados cache exato e semântico legítimos, consultas pessoais, documentos vigentes, publicação/recuperação de reembolso e publicação/recuperação do refeitório.

## 13. Validação de repetibilidade

Uma segunda execução integral foi feita após nova recriação dos volumes, gerando `evals/reports/v1-baseline-repeat.json`. Resultado: 33 itens, 17 PASS, 16 FAIL e 0 ERROR. A comparação por identificador encontrou zero diferenças em status e checks.

## 14. Tratamento de divergências

Não houve divergências funcionais entre as execuções. Os relatórios diferem apenas em metadados variáveis, como `run_id`, timestamps, duração e traces.

## 15. Validação do relatório JSON

O relatório possui schema `1.0`, 33 IDs únicos, contadores consistentes e todos os itens dos quatro datasets. Não há `ERROR` operacional.

## 16. Integridade e proteção das evidências

O relatório foi gerado pelo runner, sem edição manual de status ou resultados. A redação existente remove campos e padrões sensíveis; não foram encontrados CPFs ou valores salariais individuais no arquivo histórico.

## 17. SHA-256 do relatório

Registro histórico do Passo 14: `FF6811C43D621CACB54F0BB17988FACAAE677F57E86E4BEAF5A4A2B9F89490D1`.

Auditoria do Passo 33: o SHA-256 canônico do blob Git de
`v1-baseline:evals/baselines/v1-baseline.json` é
`A26C264162CA98BCB54344B47AC6D8DBFFB55696709BF034787B4518A82DB156`.
O valor histórico acima é preservado como registro original e não é usado
como fingerprint atual; a diferença foi classificada como inconsistência
documental histórica, não como alteração do arquivo.

## 18. Estratégia de imutabilidade

`evals/baselines/v1-baseline.json` é o relatório histórico oficial e não deve ser sobrescrito por execuções futuras. Execuções correntes utilizam `evals/reports/`; a tag anotada `v1-baseline` será preservada e não deverá ser movida ou recriada.

## 19. Referência Git e publicação

O relatório será versionado em um commit posterior ao commit de execução, sem alterar a aplicação, datasets ou avaliadores entre as duas referências. A tag `v1-baseline` apontará para o commit que contém a suíte e o relatório histórico.

## 20. Limitações

- A baseline representa o comportamento da aplicação original e não aprovação funcional.
- A suíte usa os serviços fake do desafio.
- A captura de conteúdo futuro no Collector e novos atributos GenAI continuam fora do escopo.
- Os documentos de incidentes não foram alterados, conforme restrição explícita desta etapa.

## 21. Status da baseline

**VALIDADA PARA VERSIONAMENTO E PUBLICAÇÃO.**

Os incidentes permanecem reproduzidos e diagnosticados; as correções arquiteturais continuam pendentes.
