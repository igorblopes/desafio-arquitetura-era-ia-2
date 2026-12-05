# Validação do threat model — Passo 30

## Resultado

**Status: APPROVED (documental).** O threat model cobre o escopo solicitado,
usa a nomenclatura OWASP Top 10 for LLM Applications 2025 exigida e mantém
separados risco inerente, controles, risco residual, evidência e lacunas.
Este resultado não é uma certificação de segurança nem uma declaração de
conformidade integral com o OWASP Top 10.

## Identidade e método

- Repositório: `igorblopes/desafio-arquitetura-era-ia-2`.
- Commit de referência: `6cd422f6b1d5619599f8b91ee599ce573f81e2fa`.
- Baseline protegida: tag `v1-baseline` em `5438a096900ebc79d15015de7b8ab0a02a66b7d3`.
- Documento validado: [threat-model.md](../threat-model.md).
- Método: leitura do código e dos contratos existentes, correlação com os seis incidentes, ADRs, avaliações e evidências de CI; inspeção estrutural de ativos, fronteiras, ameaças, controles, gaps e condições de revisão.

## Cobertura exigida

| Categoria | Cobertura | Controles/ameaças no documento |
|---|---|---|
| LLM01:2025 Prompt Injection | Sim | TM-03/TM-07; segregação, sanitização, filtro, validação e testes adversariais |
| LLM02:2025 Sensitive Information Disclosure | Sim | TM-01/TM-02/TM-05/TM-06/TM-08; tenant, cache, redaction, output e ACL |
| LLM04:2025 Data and Model Poisoning | Sim | TM-03/TM-04/TM-06; proveniência, reconciliação, versionamento e reindexação |
| LLM08:2025 Vector and Embedding Weaknesses | Sim | TM-01/TM-04/TM-06; isolamento, permission-aware store como gap e monitoramento |

Fontes oficiais usadas no mapeamento: [LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [LLM02](https://genai.owasp.org/llmrisk/llm022025-sensitive-information-disclosure/), [LLM04](https://genai.owasp.org/llmrisk/llm042025-data-and-model-poisoning/) e [LLM08](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

## Verificações realizadas

| Verificação | Resultado |
|---|---|
| Escopo, premissas e limitações explícitos | PASS |
| Componentes, dados, atores, fluxos e trust boundaries | PASS: TB-01 a TB-09 |
| Ativos classificados e consequências | PASS: ASSET-01 a ASSET-19 |
| Registro de ameaças com risco inerente/residual | PASS: TM-01 a TM-14 |
| Controles vinculados a evidências | PASS: ADRs, incidentes, testes, CI e observabilidade |
| Matriz incidente → ameaça → ADR → avaliação | PASS |
| STRIDE complementar | PASS |
| Condições de revisão e insumos do Passo 31 | PASS |
| Arquivos protegidos e golden dataset | PASS: sem alteração esperada |

## Evidências de apoio

- A suíte local anterior ao Passo 30 apresentou `35/35` testes aprovados.
- A homologação remota do gate documentou execução positiva em [run 47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166) e rejeição controlada da regressão em [run 47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274).
- A evidência negativa preserva as regras `INCIDENT_NOT_RESOLVED` e `NEW_EVALUATION_FAILED` para INC-01, com exit code 1.
- Os artefatos e a validação de observabilidade estão referenciados nos documentos dos Passos 18, 24, 28 e 29; o threat model não inventa uma evidência de ambiente externo, autenticação real ou retenção de produção.

## Auditoria adversarial e gaps

Foram procuradas explicitamente: injeção direta e indireta; vazamento por cache, retrieval, embedding, output e trace; poisoning de documentos e estado derivado; alteração de CI, artefatos e identidade simulada; replay/tampering; indisponibilidade e consumo sem limite. Cada caso aparece em pelo menos um Threat ID, com controle atual, evidência ou gap declarado.

Os principais riscos residuais são autenticação/autorização reais, permission-aware vector store, ACL e retenção de Jaeger, proveniência e aprovação documental, trilha imutável de mudanças, cobertura contra novas injeções, rate limits/budgets e branch protection. Eles são tratamentos futuros, não falhas ocultas do escopo entregue neste passo.

## Bloqueadores

Não há bloqueador formal para a entrega documental do Passo 30. A validação é limitada ao sistema simulado, às evidências disponíveis e às quatro categorias OWASP solicitadas; qualquer mudança nas condições descritas em `docs/threat-model.md` deve reabrir a revisão.
