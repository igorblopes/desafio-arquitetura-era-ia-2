# Auditoria de conformidade, integridade histórica e estrutura

## 1. Parecer executivo

**APROVADO COM RESSALVAS — apto para o Passo 34.** Não foi encontrada
alteração proibida, adulteração da baseline, regressão experimental na `main`,
dependência externa indevida ou ausência de artefato obrigatório. Foi encontrada
uma inconsistência documental no SHA-256 registrado em documentação histórica;
ela foi distinguida do hash canônico calculado sobre o blob Git e corrigida nos
documentos atuais. O clone limpo e o roteiro integral continuam reservados ao
Passo 34 e não são declarados concluídos aqui.

## 2. Referências e versão auditada

| Propriedade | Valor observado |
|---|---|
| Repositório upstream | `https://github.com/devfullcycle/desafio-arquitetura-era-ia-2` |
| Fork | `https://github.com/igorblopes/desafio-arquitetura-era-ia-2` |
| Branch | `main` |
| SHA original | `141ee20edac3599722c4b55197f90d4b4a42e0cd` |
| Tag/commit baseline | `v1-baseline` → `5438a096900ebc79d15015de7b8ab0a02a66b7d3` |
| SHA candidato auditado antes do commit desta auditoria | `75a1806dda632e458691c44e33f6ac69ddd51eba` |
| Hash canônico da baseline | `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156` |
| Workflow | `.github/workflows/quality-gate.yml` |

O candidato final após versionar este relatório será registrado no commit de
publicação e revalidado abaixo; não foi inventado um SHA futuro.

## 3. Metodologia e fontes normativas

Foram usados o README original do SHA acima, `docs/planning/`,
`docs/traceability/`, `docs/validation/`, a árvore Git, Compose, Dockerfiles,
`.env.example`, `app/`, `evals/`, `otel/` e o workflow. Cada verificação foi
classificada como `CONFORME`, `NÃO CONFORME`, `NÃO VERIFICADO`, `BLOQUEADO` ou
`NÃO APLICÁVEL`. A auditoria não executou o clone limpo nem os nove passos
oficiais do avaliador.

## 4. Integridade histórica e protegidos

| Diretório | Alterações original → candidato | Evidência | Status |
|---|---:|---|---|
| `provider-fake/` | 0 | `git diff --name-status` vazio | CONFORME |
| `hr-fake/` | 0 | `git diff --name-status` vazio | CONFORME |
| `edge/` | 0 | `git diff --name-status` vazio | CONFORME |
| `incidents/` | 0 | `git diff --name-status` vazio | CONFORME |
| `app/knowledge_base/` | 0 | `git diff --name-status` vazio | CONFORME |

`git merge-base --is-ancestor` do original para o candidato retornou exit code
0. A tag local e a tag remota apontam para o mesmo objeto/commit histórico.
`git diff --exit-code <original> v1-baseline -- app/` retornou vazio.

## 5. Baseline, golden e fixtures

`git diff --exit-code v1-baseline HEAD -- evals/baselines/v1-baseline.json`
retornou vazio. O SHA-256 canônico, calculado com `git show` em Python sobre os
bytes do blob, é `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156`.

O golden original possui 11 linhas e seu prefixo completo permanece igual no
candidato. A fixture histórica `incidents/attachments/guia-reembolso-vida-plena.md`
permanece presente; os quatro ataques versionados em `evals/datasets/attacks.jsonl`
mantêm seus IDs e critérios. O JSON da baseline é válido e o catálogo de IDs
históricos continua preservado.

## 6. Auditoria de alterações indiretas

Foram inspecionados `compose.yaml`, montagem do Collector, Dockerfiles,
workflow, volumes, variáveis e scripts. Os mounts dos componentes protegidos
são somente de leitura quando aplicável; não há etapa que sobrescreva seus
arquivos, altere o provider/HR fake, contorne a borda ou substitua a base de
conhecimento. A preparação/reset dos simuladores é operação prevista pela
suíte, não adulteração permanente.

## 7. Restrições arquiteturais e contratos

| Restrição | Resultado observado | Status |
|---|---|---|
| cache exato e semântico | módulos preservados e avaliados | CONFORME |
| threshold semântico | `0.92` em `app/assistant/config.py` | CONFORME |
| data/hora dinâmica | prompt mantém variável temporal | CONFORME |
| provider real | ausente; URL padrão aponta ao fake | CONFORME |
| LLM-as-a-judge/Ragas | ausentes nas dependências e código | CONFORME |
| contratos públicos | rotas/schema preservados e documentados | CONFORME |
| serviços adicionais | Collector exigido pelo enunciado | CONFORME |

Não foram encontrados hardcodes de respostas para obter aprovação nem
desativação dos caches ou neutralização de exit codes.

## 8. Observabilidade, gate e workflow

O Collector está no Compose, a aplicação aponta para `otel-collector:4318` e
o exportador do Collector aponta para Jaeger. O workflow roda em `push`,
`pull_request` e `workflow_dispatch`, valida a baseline, executa 35 testes,
sobe o Compose, executa o gate e publica evidência segura.

As evidências remotas reais permanecem no [run aprovado 47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166)
e no [run reprovado 47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274).
O PR experimental foi [fechado sem merge](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/pull/1).

## 9. Estrutura obrigatória

| Artefato | Existente/versionado | Conteúdo auditado | Status |
|---|---|---|---|
| README | sim | execução, arquitetura, limites e navegação | CONFORME |
| `compose.yaml` | sim | serviços e dependências | CONFORME |
| `.env.example` | sim | configuração sem segredo real | CONFORME |
| aplicação | sim | FastAPI e correções | CONFORME |
| Collector | sim | `otel/collector-config.yaml` | CONFORME |
| suíte | sim | runner, datasets e testes | CONFORME |
| baseline | sim | JSON histórico imutável | CONFORME |
| gate | sim | comparação pareada/fail-closed | CONFORME |
| workflow | sim | push/PR/manual | CONFORME |
| incidentes | seis docs | diagnóstico e evidências | CONFORME |
| ADRs | ADR-0001…0007 | decisões e níveis | CONFORME |
| threat model | sim | OWASP e riscos residuais | CONFORME |

## 10. Não conformidades e auditoria adversarial

| ID | Descrição | Criticidade | Tratamento | Impeditiva? |
|---|---|---|---|---|
| NC-001 | Hashes documentais anteriores divergiam do hash canônico do blob Git | baixa/documental | corrigidos README, catálogo e validações; registro histórico preservado com explicação | não |

Foram procurados: alterações indiretas, fixtures removidas, baseline regenerada,
IDs duplicados, critérios enfraquecidos, providers reais, dependências locais,
contorno da borda, respostas hardcoded, desativação de cache, congelamento de
data/hora, credenciais, PII e regressão experimental incorporada. Nenhuma
violação foi observada.

## 11. Revalidações

- links locais do README, suíte e validações: válidos;
- `git diff --check`: sem erros;
- 35 testes unitários: aprovados;
- baseline contra tag/candidato: sem diferença;
- aplicação original contra `v1-baseline`: sem diferença;
- diretórios protegidos: sem diferença;
- working tree antes das correções documentais: sem alterações locais.

## 12. Matriz global de conformidade

| Dimensão | Resultado |
|---|---|
| normativa | CONFORME |
| histórica | CONFORME |
| arquivos protegidos | CONFORME |
| avaliações | CONFORME |
| arquitetura | CONFORME |
| observabilidade | CONFORME |
| gate e CI | CONFORME quanto à configuração e evidências históricas |
| estrutura obrigatória | CONFORME |
| documentação | CONFORME após NC-001 |
| segurança da publicação | CONFORME; sem credenciais ou dumps publicados |

## 13. Prontidão para o Passo 34

| Condição | Resultado observado |
|---|---|
| fork e `main` | disponíveis |
| SHA candidato | será confirmado após commit desta auditoria |
| protegidos | intactos |
| baseline/tag | preservadas |
| artefatos obrigatórios | completos |
| comandos oficiais | documentados |
| bloqueador impeditivo | zero |
| clone limpo e roteiro integral | pendentes, pertencem ao Passo 34 |

## 14. Condições e parecer

O Passo 34 deve usar o SHA final deste relatório, recriar o ambiente em clone
novo e executar o roteiro integral. O resultado desta auditoria não antecipa
essa homologação nem a publicação definitiva do Passo 35.

**Parecer: APROVADO COM RESSALVAS, apto para iniciar o Passo 34.** A ressalva
é exclusivamente o trabalho deliberadamente reservado às etapas seguintes e
as limitações dos simuladores; não há não conformidade impeditiva observada.
