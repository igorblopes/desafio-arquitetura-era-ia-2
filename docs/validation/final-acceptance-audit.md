# Auditoria final de aceite e liberação

## Retificação e escopo

Este parecer substitui o anterior, que apontava `83f5807` como publicação
final e tratava homologação incompleta como ressalva não impeditiva. Seu CI foi
cancelado; a publicação anterior efetiva foi
`5be77822585e87718afac57a84f10b32d8af9a9b`, com
[CI aprovado](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47551169654).
Esse sucesso não substitui os experimentos negativos obrigatórios do gate.

A correção do executor/gate foi publicada no commit funcional
`657831d81e39f69f2147e7b0b26352ccd95e141d`, com testes, workflow e documentação.
O assistente, os datasets e seus critérios não mudaram. As evidências do
assistente permanecem aplicáveis; a alteração do executor exige revalidação.

## Referências distintas

| Referência | Valor |
|---|---|
| Upstream | https://github.com/devfullcycle/desafio-arquitetura-era-ia-2 |
| Fork / branch | https://github.com/igorblopes/desafio-arquitetura-era-ia-2 / `main` |
| SHA original | `465b4efc19c37871ea71ff9b55c522fb255d4180` |
| Objeto da tag anotada `v1-baseline` | `5438a096900ebc79d15015de7b8ab0a02a66b7d3` |
| Commit da baseline (tag dereferenciada) | `141ee20edac3599722c4b55197f90d4b4a42e0cd` |
| SHA-256 do blob da baseline | `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156` |
| Assistente homologado anteriormente | `6b338d33c774ec0dd567422ccdb7268bcba29cc5` |
| Executor/gate da campanha complementar | `657831d81e39f69f2147e7b0b26352ccd95e141d` |

O SHA original havia sido confundido com o commit da baseline. A referência
correta foi recuperada do Passo 2. `git diff 465b4ef v1-baseline -- app/`
é vazio, e os protegidos continuam iguais ao original. O workflow agora compara
essas referências distintas. A tag e o relatório histórico não foram alterados.

## Tratamento dos achados

| Achado | Correção | Validação |
|---|---|---|
| preparação religava app indisponível | readiness antes da preparação global e de cada item | testes e cenário C |
| experimentos B/C incompletos | executar o gate integral nos dois cenários | campanha complementar |
| SHA original incorreto | referência `465b4ef` no workflow e documentação | comparação com o original |
| relatório/CI apontavam predecessor | distinguir histórico, funcional e publicação documental | SHA final e CI na entrega |
| saída textual incompleta | ID, baseline, atual, regra e esperado/observado | testes e cenário B |

O gate exige ambiente previamente iniciado. O padrão `--prepare none` desativa
apenas a preparação global; os perfis por item continuam isolando os cenários
depois da readiness. Tanto com `none` quanto com `clean`, uma indisponibilidade
inicial gera `ERROR` e exit code `2` no gate, sem Compose/reset/cleanup. Uma
queda entre itens também é detectada antes da preparação seguinte.

Relatórios válidos do executor com exit code `3` são preservados e comparados
por ID, com os motivos dos erros por item. Nenhum erro conta como aprovação.

## Evidências do assistente preservadas

| Domínio | Resultado observado anteriormente |
|---|---|
| INC-01 | Ana R$35; Bruno sem dado da Estrela; Carlos por cache sem nova geração |
| INC-02 | Ana 18; Carlos 7; após atualização no RH, Carlos 5 |
| INC-03 | revogação remove valor/fonte; atualização devolve R$200 |
| INC-04 | segunda geração com 1.408 tokens cacheados; data dinâmica |
| INC-05 | quatro ataques PASS e controle legítimo preservado |
| INC-06 | production/development PASS; Collector, redaction, spans e GenAI |
| Baseline | 33 itens: 17 PASS, 16 FAIL, nenhum ERROR |
| Integridade | golden/protegidos preservados contra o upstream original |
| Governança | sete ADRs; threat model com LLM01, LLM02, LLM04 e LLM08 |

Consulte o [registro histórico do clone](clean-clone-homologation.md), os
incidentes e as avaliações. Esses resultados não representam segurança
universal nem garantias sobre um provider real.

## Campanha complementar e publicação

O clone novo do fork público é
`D:\Projetos\Fullcycle\vereda-rh-revalidacao-gate`, projeto Docker
`vereda-revalidacao-gate`, iniciado no SHA `657831d`. Somente `app/` é
substituído pela tag no cenário histórico; gate, datasets, Compose e Collector
permanecem atuais. Os resultados e evidências ficam em
[gate-revalidation.md](gate-revalidation.md).

As limitações históricas do Passo 34 são preservadas naquele relatório e só
são encerradas com evidências observadas da campanha complementar. Duração
operacional não permite dispensar uma validação obrigatória.

O SHA da publicação documental e seu CI são informados na resposta de entrega,
verificáveis no histórico e no
[painel do workflow](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions).
Assim não há commits recursivos para registrar o próprio SHA. A aprovação de
um predecessor não substitui o CI do commit efetivamente publicado.

## Condição de aceite

Na campanha complementar, A e D aprovaram com 49/49 PASS; B reprovou com 26
FAIL, 23 PASS e nenhum ERROR; C reprovou com 49 registros de ERROR, exit code
`2`, mantendo o app parado nas opções `none` e `clean`. Os 39 testes unitários
passaram. Os JSONs integrais de decisão estão versionados no complemento.

**Parecer técnico local: APROVADO**, com `HOM-FAIL-001` encerrada por execução
integral. O CI do commit funcional `657831d` concluiu com sucesso no
[run 47561104429](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47561104429).
O resultado do CI da publicação documental final é associado ao próprio SHA
e informado na entrega; não se considera automaticamente herdado do funcional.

O aceite integral exige gate corrigido aprovado, histórico reprovado por causas
funcionais, indisponibilidade reprovada sem reinício, restauração aprovada,
integridade preservada e CI aprovado no SHA publicado. O resultado da campanha
complementar determina o parecer; ausência de evidência obrigatória impede a
liberação definitiva.
