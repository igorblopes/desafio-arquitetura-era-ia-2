# Validação da rastreabilidade arquitetural

## 1. Contexto e objetivo

O Passo 31 consolidou a cadeia requisito → incidente → causa → ADR →
implementação → avaliação → evidência → gate → CI → risco residual. A fonte
canônica desta consolidação é `docs/traceability/`; os documentos originais
continuam sendo as fontes primárias de seus próprios fatos.

## 2. Fontes oficiais e versão analisada

- README original: commit `141ee20edac3599722c4b55197f90d4b4a42e0cd`.
- Candidato analisado: `1778718b650c98f3f6102033a47b88049576a039`.
- Tag histórica: `v1-baseline` → `5438a096900ebc79d15015de7b8ab0a02a66b7d3`.
- Baseline SHA-256 canônico, calculado sobre o blob Git: `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156`.
- Fontes locais: `docs/planning`, `docs/architecture`, `docs/incidents`,
  `docs/adr`, `docs/validation`, `app`, `evals`, `otel` e workflow CI.

## 3. Metodologia

Foram cruzados identificadores existentes, conteúdo dos documentos, caminhos
de implementação, datasets, reports e URLs reais do CI. A análise distingue
documentado, observado no código, comprovado por execução, inferido e não
verificado. Não foram renomeados IDs, alterados datasets ou criadas evidências.

## 4. Inventário e cobertura

- 45 requisitos atômicos: inventariados em
  [requirements-traceability-matrix.md](../traceability/requirements-traceability-matrix.md).
- 25 critérios de aceite: 25 comprovados nos artefatos existentes.
- 6 incidentes: 6 com cadeia completa documentada.
- 7 ADRs: 7 aceitos, ligados a implementação e avaliação.
- 4 ataques obrigatórios do INC-05: 4 cobertos.
- 4 categorias OWASP exigidas: 4 relacionadas ao threat model.
- 12 itens de catálogo de evidências: proveniência, versão e limitações
  registradas.

Esses indicadores são de cobertura documental e de evidência encontrada; não
são métricas de segurança universal.

## 5. Rastreabilidade dos incidentes, decisões e implementação

A matriz de incidentes relaciona cada RCA aos ADRs 0001–0006, seus arquivos e
itens de avaliação. O ADR-0007 relaciona o gate a todos os incidentes. A
rastreabilidade reversa parte de `cache.py`, `knowledge.py`, `prompt.py`,
`content_policy.py`, Collector e `evals/gate.py` e retorna a requisito e
problema correspondente.

## 6. Baseline, resultados e gate

Foi observado `git diff --exit-code v1-baseline --
evals/baselines/v1-baseline.json` sem diferenças. Também foi observado diff
vazio entre o SHA original e `v1-baseline` para `app/`. A suíte local reportou
35/35 testes unitários aprovados. A homologação remota tem uma execução
positiva real e uma negativa real, ambas catalogadas com SHA, run e resultado.

O gate pareado e fail-closed está rastreado por ADR-0007, código, validação
adversarial e workflow. A execução negativa comprovou as regras
`INCIDENT_NOT_RESOLVED` e `NEW_EVALUATION_FAILED`; não foi tratada como falha
de infraestrutura.

## 7. Threat model e riscos

`docs/threat-model.md` liga ativos, boundaries, TM-01..TM-14, controles,
ADRs, avaliações e riscos residuais. LLM01, LLM02, LLM04 e LLM08 estão
relacionados; isso não é certificação OWASP integral. Gaps como autenticação
real, ACL/retenção de Jaeger, permission-aware vector store, novas injeções e
branch protection permanecem explícitos.

## 8. Integridade referencial, semântica e temporal

### Integridade referencial

PASS para os artefatos obrigatórios auditados: seis incidentes, sete ADRs,
datasets, baseline, relatórios e links reais do CI. Não foram encontrados IDs
duplicados indevidos na documentação consolidada nem referência inválida
impeditiva.

### Validação semântica

PASS com limitações registradas: os vínculos representam propriedades que os
avaliadores realmente verificam; a matriz não transforma um HTTP 200 em prova
funcional e não transforma documentação em prova de implementação.

### Validação temporal

PASS: a sequência original → reprodução → baseline → correção → Passo 24 →
CI remoto → ADR/threat model → matriz está documentada. Runs experimentais
fechados não são apresentados como estado atual.

## 9. Auditoria adversarial e artefatos órfãos

Foram procurados elos ausentes entre requisitos, incidentes, causas, decisões,
implementações, avaliações, evidências e gate; também foram procurados ataques
sem controle, referências inventadas e evidências sem versão. As lacunas
restantes estão classificadas em `gaps-and-pending-items.md`. Relatórios de
repetição são históricos, não órfãos funcionais.

## 10. Critérios de aceite do Passo 31

| Grupo | Resultado |
|---|---|
| Requisitos, restrições e critérios inventariados | PASS |
| Seis incidentes e causas vinculados | PASS |
| ADRs, implementações e avaliações vinculados | PASS |
| Baseline, resultados e evidências com proveniência | PASS |
| Gate e CI positivo/negativo reais | PASS |
| Threat model, OWASP e riscos residuais | PASS |
| Rastreabilidade reversa e grafo temporal | PASS |
| Lacunas e pendências explícitas | PASS |
| Integridade histórica e arquivos protegidos | PASS |

## 11. Preparação para as etapas finais

| Etapa | Insumo | Status |
|---|---|---|
| Passo 32 | README final e documentação consolidada | pronto para iniciar |
| Passo 33 | auditoria de restrições/integridade | matriz e gaps disponíveis |
| Passo 34 | clone limpo/homologação | roteiro e evidências disponíveis |
| Passo 35 | auditoria final/publicação | depende das etapas anteriores |

## 12. Status

**APROVADO.** O Passo 31 está consolidado e versionado. O status não elimina
os riscos residuais nem antecipa a homologação final; as limitações e
pendências estão explicitamente atribuídas às próximas etapas.
