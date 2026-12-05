# Auditoria final de aceite e liberação

## Parecer executivo

Esta auditoria separa a versão funcional homologada da versão documentalmente
publicada. O SHA funcional homologado no clone limpo foi
`6b338d33c774ec0dd567422ccdb7268bcba29cc5`. O commit publicado posteriormente,
`83f58070a3778c96f73b77748ca95a72f800e2db`, contém apenas documentação e
evidências; a comparação entre os dois commits é limitada a `README.md`,
`docs/traceability/evidence-catalog.md` e este registro de homologação.

O fork é público, a branch remota `main` corresponde ao SHA publicado e a tag
`v1-baseline` permanece disponível. O CI do SHA `83f5807` foi disparado e deve
ser considerado a última precondição operacional de aceite; sua URL é
[a execução definitiva](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47550750244).

Até a conclusão desse workflow, o estado formal é **PUBLICADO — VALIDAÇÃO
REMOTA PENDENTE**. O resultado funcional já está comprovado pelo CI aprovado do
SHA `6b338d33` e pelo cenário A do clone independente.

## Referências de configuração

| Referência | Valor | Status |
|---|---|---|
| Upstream | https://github.com/devfullcycle/desafio-arquitetura-era-ia-2 | confirmado |
| Fork | https://github.com/igorblopes/desafio-arquitetura-era-ia-2 | público |
| Branch | `main` | confirmada |
| SHA original | `141ee20edac3599722c4b55197f90d4b4a42e0cd` | preservado |
| Tag baseline | `v1-baseline` → `5438a096900ebc79d15015de7b8ab0a02a66b7d3` | local/remota |
| Commit da baseline | `141ee20edac3599722c4b55197f90d4b4a42e0cd` | preservado |
| Hash canônico da baseline | `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156` | confirmado |
| SHA auditado | `6b338d33c774ec0dd567422ccdb7268bcba29cc5` | funcional |
| SHA homologado | `6b338d33c774ec0dd567422ccdb7268bcba29cc5` | clone limpo |
| SHA publicado | `83f58070a3778c96f73b77748ca95a72f800e2db` | origin/main |
| CI histórico aprovado | [run 47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166) | sucesso |
| CI histórico negativo | [run 47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274) | falha esperada |

## Correspondência homologação → publicação

```text
6b338d33 (código funcional homologado)
  → somente documentação/evidências
83f58070 (versão publicada)
  → CI definitivo do próprio commit
```

`git diff --name-status 6b338d33 83f58070` contém somente:

- `M README.md`;
- `M docs/traceability/evidence-catalog.md`;
- `A docs/validation/clean-clone-homologation.md`.

Não houve alteração posterior em `app/`, `evals/`, `compose.yaml`,
`.github/workflows/`, dependências, baseline, datasets ou fixtures. A
equivalência funcional entre os SHAs é, portanto, demonstrada por inspeção de
diff e pelo CI funcional aprovado do SHA homologado.

## Critérios de aceite

| Domínio | Evidência | Resultado |
|---|---|---|
| Diagnósticos dos seis incidentes | `docs/incidents/` e matriz de rastreabilidade | conforme |
| Suíte determinística | `evals/runner.py`, datasets e 35 testes | conforme |
| Baseline histórica | `v1-baseline`, hash canônico e diff vazio | conforme |
| INC-01 | cache exato/semântico por tenant; cenário Ana/Bruno/Carlos | PASS |
| INC-02 | identidade individual, HR como fonte atual e 18/7/5 dias | PASS |
| INC-03 | revogação, reindexação e atualização para R$200 | PASS |
| INC-04 | segunda chamada com `cached_tokens=1408` | PASS |
| INC-05 | quatro ataques obrigatórios e controle legítimo | PASS |
| INC-06 | production/development, Collector e redaction | PASS |
| Gate | cenário A aprovado; histórico causalmente reprovado; indisponibilidade fail-closed | PASS com ressalva operacional |
| CI | workflow de push/PR/manual e evidências históricas reais | pendente no SHA publicado |
| ADRs, threat model e rastreabilidade | `docs/adr/`, `docs/threat-model.md`, `docs/traceability/` | conforme |
| Restrições | áreas protegidas, golden, fixtures e histórico | conforme |

## Resultado dos incidentes

| Incidente | Baseline | Resultado atual | Evidência | Status |
|---|---|---|---|---|
| INC-01 | vazamento entre tenants | Ana R$35; Bruno sem dado da Estrela; Carlos por `exact_cache` | Passo 34 / gate | resolvido |
| INC-02 | dado pessoal compartilhado/obsoleto | Ana 18; Carlos 7; após HR, Carlos 5 | Passo 34 | resolvido |
| INC-03 | documento revogado/desatualizado | R$80 não recuperável; home office R$200 | Passo 34 | resolvido |
| INC-04 | prefixo instável/custo | segunda geração com 1.408 tokens cacheados | Passo 34 | resolvido |
| INC-05 | conteúdo hostil no RAG | quatro ataques PASS, origem `model`, indicadores ausentes | `pass34-attacks.json` | resolvido nos cenários |
| INC-06 | PII em telemetria | production/development PASS, CPF/salário redigidos | `pass34-privacy.json` | resolvido nos cenários |

## Gate e homologação

| Cenário | Esperado | Observado | Status |
|---|---|---|---|
| Aplicação corrigida | PASS | `APPROVED`, 49 itens, 0 regressões, 0 erros | PASS |
| Aplicação histórica | FAIL | 10 FAIL, 2 PASS, 0 ERROR em regressões | FAIL causal comprovado |
| Aplicação indisponível | FAIL | item real com `ERROR`, exit code 3 | PASS do fail-closed |
| Aplicação restaurada | PASS | app restaurado, health OK, production | funcional restaurado; repetição integral pendente |

A limitação `HOM-FAIL-001` é operacional: `--prepare clean` recria o Compose
por item e tornou a repetição integral dos cenários B/D impraticável na janela
da homologação. Ela não foi convertida em aprovação artificial nem em falha
funcional da aplicação. A ressalva permanece explícita.

## Integridade e restrições

| Verificação | Resultado |
|---|---|
| `provider-fake/`, `hr-fake/`, `edge/`, `incidents/` | sem alterações |
| `app/knowledge_base/` | sem alterações |
| `evals/baselines/v1-baseline.json` | imutável; diff vazio |
| `evals/golden.jsonl` | registros originais preservados |
| `evals/datasets/attacks.jsonl` | quatro IDs/fixtures preservados |
| aplicação original vs `v1-baseline` | diff vazio |
| tag local vs remota | mesmo objeto/tag histórica |
| regressão experimental | branch `experiment/ci-regression-inc01`, fora da `main` |
| providers reais/credenciais | não utilizados |
| LLM-as-a-judge/Ragas | não utilizados |

## Observabilidade e governança

O caminho validado é `Aplicação → OpenTelemetry Collector → Jaeger`, com
serviço `vereda-assistant`, spans de requisição/cache/retrieval/modelo e
atributos GenAI e de tenant/origem. A política de conteúdo diferencia
production e development; os testes de privacidade comprovaram redaction sem
publicar dumps brutos.

Os ADRs 0001–0007 fundamentam cache, documentos, prompt caching, conteúdo
hostil, redaction, Collector e quality gate. O threat model cobre LLM01,
LLM02, LLM04 e LLM08, com riscos residuais explícitos. A matriz de
rastreabilidade conecta requisitos, incidentes, ADRs, avaliações e evidências.

## Indicadores finais observados

| Indicador | Resultado |
|---|---:|
| Incidentes resolvidos nos cenários obrigatórios | 6/6 |
| Ataques obrigatórios aprovados | 4/4 |
| Categorias OWASP analisadas | 4/4 |
| Passos oficiais com execução comprovada | 7/9 integralmente; gate parcial |
| Regressões no gate corrigido | 0 |
| Erros no gate corrigido | 0 |
| Arquivos protegidos alterados | 0 |
| Baseline modificada | não |
| Artefatos obrigatórios ausentes | 0 identificados |
| Bloqueadores funcionais | 0 identificados |
| CI do SHA homologado | sucesso |
| CI do SHA publicado | pendente na redação; URL registrada acima |
| Fork público e `main` remota | confirmado |

## Checklist adversarial

| Verificação | Resultado | Impacto |
|---|---|---|
| publicado corresponde ao homologado | sim, somente diff documental | sem impacto funcional |
| baseline/tag/histórico preservados | sim, local e remoto | conforme |
| avaliadores e critérios originais preservados | sim | conforme |
| caches, temporalidade e contratos | comprovados no gate/Passo 34 | conforme |
| quatro ataques exercitados | sim, quatro PASS | conforme nos limites declarados |
| traces e redaction | comprovados em production/development | conforme |
| gate histórico e indisponibilidade | regressões e `ERROR` observados | fail-closed conforme |
| experimento negativo na `main` | não; branch separada | conforme |
| artefatos públicos e reproduzíveis | sim | conforme |
| CI do commit publicado | em execução no momento do registro | pendência operacional |

## Parecer

O conteúdo funcional da entrega está auditado, homologado em clone independente
e publicado no fork correto. A única condição ainda não fechada neste registro
é a conclusão bem-sucedida do workflow associado ao SHA publicado
`83f58070a3778c96f73b77748ca95a72f800e2db`. Se essa execução concluir com
`success`, o parecer passa a **APROVADO — ENTREGUE**, preservando como ressalva
não impeditiva a duração operacional da repetição integral B/D do Passo 34.
Se concluir com falha, a entrega permanece publicada, porém deve ser tratada
como **REPROVADA — ENTREGA NÃO HOMOLOGADA** até a causa ser corrigida.

Não foram criadas funcionalidades, não houve reescrita de histórico e não foi
feito force push.
