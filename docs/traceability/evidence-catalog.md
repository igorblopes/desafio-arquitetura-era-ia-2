# Catálogo de evidências

| ID | Evidência | Proveniência/versão | Sustenta | Limitação |
|---|---|---|---|---|
| EV-001 | README original | `465b4ef` / `git show` | requisitos, restrições, roteiro | fonte histórica, não README atual |
| EV-002 | Baseline JSON | tag `v1-baseline`, SHA-256 canônico `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156` | comportamento histórico | depende do contrato da suíte |
| EV-003 | Diff histórico `app/` | `465b4ef..v1-baseline`, diff vazio | preservação da aplicação original | não prova produção real |
| EV-004 | `evals/reports/pass24-full.json` | working tree atual | validação integrada | execução local/simulada |
| EV-005 | relatórios `post-inc01`…`post-inc06` | `evals/reports/` | correções por incidente | cobertura da suíte, não universal |
| EV-006 | Passo 26 | `docs/validation/pass26-adversarial-gate.md` | fail-closed e ataques ao gate | ambiente local |
| EV-007 | CI positivo | [run 47538863166](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47538863166), SHA `8d5e0f4` | main aprovada | retenção externa do artefato |
| EV-008 | CI negativo | [run 47541713274](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47541713274), SHA `ef4a3b7` | rejeição causal INC-01 | branch experimental não é estado atual |
| EV-009 | ADR validation | `docs/validation/adr-validation.md` | ADRs e níveis | valida documentação/links |
| EV-010 | threat validation | `docs/validation/threat-model-validation.md` | OWASP, ameaças e riscos | quatro categorias, não certificação |
| EV-011 | suíte unitária | `python -m unittest discover -s evals/tests -q` → 39/39 na revalidação; 35/35 historicamente | contratos do executor/gate e readiness | não substitui homologação externa |
| EV-012 | ambiente | `docker compose ps`, `/health` | disponibilidade local | ambiente simulado |
| EV-013 | homologação independente histórica | `docs/validation/clean-clone-homologation.md`, clone `vereda-rh-homologacao` | Passo 34, cenário A e regressões históricas | limitações preservadas; complemento EV-014 |
| EV-014 | revalidação integral do gate | [campanha complementar](../validation/gate-revalidation.md), SHA `657831d`, JSONs seguros versionados | cenários A/B/C/D; readiness, integridade e causalidade | CI da publicação documental informado na entrega |

Nenhuma evidência contém credencial, trace bruto ou dado pessoal publicado.
