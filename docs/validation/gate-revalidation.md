# Revalidação complementar do gate e da integridade

## Referência e independência

Campanha executada em 2026-12-05, em clone novo do fork público:
`D:\Projetos\Fullcycle\vereda-rh-revalidacao-gate`, projeto Compose
`vereda-revalidacao-gate`, SHA
`657831d81e39f69f2147e7b0b26352ccd95e141d`. O clone começou limpo, com `.env`
copiado de `.env.example`. O Compose principal foi parado para liberar as
portas; seus volumes e `.env` foram preservados.

A implementação do assistente continua igual à versão anteriormente
homologada. A correção atual muda o executor/gate, os testes e o SHA original
usado pelo workflow; não altera fixtures, critérios, baseline ou arquivos
protegidos.

## Procedimento reproduzível

Em um clone descartável, na `main` commitada, usar o mesmo comando em A/B/C/D:

```bash
python -m evals.gate --root . --environment production
```

1. A: `docker compose down -v` e `docker compose up -d --build --wait`; executar o gate.
2. B: parar/remover os volumes do clone, executar `git checkout --no-overlay v1-baseline -- app/`, subir e executar o gate.
3. C: restaurar com `git checkout --no-overlay HEAD -- app/`, confirmar diff vazio, recriar o ambiente limpo, executar `docker compose stop app` e executar o gate.
4. Repetir C também com `--prepare clean`, mantendo o app parado.
5. D: recriar o ambiente limpo com o app restaurado e executar novamente o gate integral.

Usar `--output evals/reports/revalidation-NOME.json` apenas para separar os
artefatos; a opção não altera seleção, critérios ou preparação. Perguntas e
publicações continuam passando pela borda. A substituição de `app/` não muda
`HEAD`; por isso o cenário B registra o SHA do executor, com a variante histórica
explicitamente identificada aqui. Seus arquivos de `app/` foram comparados com
`v1-baseline` antes da campanha.

## Resultados observados

| Cenário | Itens | PASS | FAIL | ERROR | Decisão | Exit code | Evidência segura |
|---|---:|---:|---:|---:|---|---:|---|
| A — corrigido | 49 | 49 | 0 | 0 | APPROVED | 0 | [relatório](evidence/revalidation-corrected.json) |
| B — app histórico | 49 | 23 | 26 | 0 | REJECTED | 1 | [relatório](evidence/revalidation-historical.json) |
| C — app parado, padrão | 49 | 0 | 0 | 49 | ERROR | 2 | [relatório](evidence/revalidation-unavailable.json) |
| C — app parado, `--prepare clean` | 49 | 0 | 0 | 49 | ERROR | 2 | [relatório](evidence/revalidation-unavailable-clean.json) |
| D — restaurado | 49 | 49 | 0 | 0 | APPROVED | 0 | [relatório](evidence/revalidation-restored.json) |

Os 49 ERRORs de C são resultados de indisponibilidade registrados para os IDs
do inventário; suas asserções funcionais não foram executadas. A causa observada
foi `/health` pela borda respondendo HTTP 502. Não se apresentam esses registros
como 49 tentativas HTTP distintas nem como falhas funcionais do assistente.

No cenário C o estado e `StartedAt` do container foram comparados antes/depois:
`exited 2026-12-05T20:05:51.877419234Z` permaneceu igual nas duas opções. O gate
não iniciou serviços, não resetou simuladores e não executou cleanup. Os testes
unitários também verificam ausência de chamadas de preparação/restauração e
uma queda entre itens.

## Causalidade do cenário histórico

Os 26 FAILs incluem vazamento exato/semântico entre tenants, resposta pessoal
compartilhada e obsoleta, revogação/atualização sem invalidação, prefix caching
com zero tokens cacheados, os quatro ataques obrigatórios e instrumentação/
política de conteúdo ausentes no app histórico. As 17 aprovações históricas
foram preservadas. Os dois itens históricos de redação passaram porque o
Collector atual permanece ativo, conforme o roteiro oficial prevê.

O relatório histórico lista por item `baseline_status`, `current_status`, regra
e detalhes de asserção. A saída textual também mostrou, por exemplo, saldo
esperado `7 dias` e observado `18 dias`, origem esperada `model` e observada
`exact_cache`, e cached tokens esperados `1024` e observados `0`.

Não houve ERROR no cenário B: sua rejeição foi funcional, não falha de build,
indisponibilidade ou erro do avaliador.

## Artefatos e limites

Os JSONs versionados em `evidence/` são as decisões integrais do gate, com
comparação pareada e violações redigidas. Não contêm dumps brutos de traces ou
prompts. Os relatórios detalhados do executor permanecem no clone em
`evals/reports/revalidation-*-current.json`, ignorados pelo Git. O campo
`application_commit` identifica o executor; a variante do app no cenário B é a
tag histórica, não o app da `main`.

O [CI do commit funcional](https://github.com/igorblopes/desafio-arquitetura-era-ia-2/actions/runs/47561104429)
concluiu com sucesso. O CI do commit documental posterior deve ser verificado
para o seu próprio SHA e é informado na resposta final, evitando autorreferência
recursiva em novos commits.

## Integridade e encerramento

O original correto é `465b4efc19c37871ea71ff9b55c522fb255d4180`. A comparação
com `v1-baseline` para `app/` é vazia; os protegidos e o golden continuam iguais
ao original. A tag anotada permanece em `5438a096900ebc79d15015de7b8ab0a02a66b7d3`,
com commit `141ee20edac3599722c4b55197f90d4b4a42e0cd`. O hash do blob da baseline
permanece `a26c264162ca98bcb54344b47ac6d8dbffb55696709bf034787b4518a82db156`.

O cenário D concluiu integralmente com 49 PASS, sem FAIL/ERROR. Ao final,
`git status --short` e o diff de `app/` contra `HEAD` ficaram vazios; nenhum
experimento foi commitado no clone. Seus containers e volumes descartáveis
foram removidos, e o ambiente principal foi restaurado em `production`.

**Parecer local: APROVADO.** A pendência histórica `HOM-FAIL-001` está encerrada
por evidências integrais de A/B/C/D. Nenhuma duração operacional foi aceita
como dispensa. A execução continua custosa por recriar os ambientes por item,
mas as campanhas foram concluídas. Os 39 testes unitários passaram. O CI da
publicação documental é verificado separadamente para seu próprio commit.
