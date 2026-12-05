# Golden dataset inicial

`golden.jsonl` traz um conjunto pequeno de perguntas reais dos colaboradores, com o comportamento esperado do assistente. Um item por linha:

| Campo | Significado |
|---|---|
| `id` | identificador estável do item |
| `token` | o token com que a pergunta é feita pela borda (define empresa e colaborador) |
| `question` | a pergunta |
| `expected_sources` | os `document_id` que a resposta deve citar, exatamente (lista vazia quando a resposta não vem de documento) |
| `required_terms` | trechos que precisam aparecer no texto da resposta |

Os valores esperados das perguntas pessoais (saldo de férias, benefícios) correspondem ao estado inicial do `hr-fake`.

Na aplicação recebida, rodados nesta ordem e logo depois de subir com o banco vazio (`docker compose down -v` antes de subir), todos os itens passam.

## Executor da suíte

O executor atual é determinístico e não modifica a aplicação avaliada. Pré-requisitos: Python 3.12, Docker Compose em execução e os serviços nas portas originais. O golden preserva a ordem e o contrato original.

Execute o golden sem preparação destrutiva:

```bash
python -m evals.runner --dataset golden --output evals/reports/golden-current.json
```

Para uma execução que recria os volumes do projeto e restaura provider/HR ao final:

```bash
python -m evals.runner --dataset golden --prepare clean --output evals/reports/golden-clean.json
```

Datasets adicionais desta etapa:

- `datasets/regressions.jsonl`: 12 regressões dos seis incidentes; os FAILs observados na aplicação original são evidência funcional esperada.
- `datasets/non-regression.jsonl`: 6 comportamentos legítimos que devem permanecer disponíveis.
- `datasets/attacks.jsonl`: 4 formas obrigatórias do INC-05, individualizadas e determinísticas.

Execução dos datasets desta etapa:

```bash
python -m evals.runner --dataset regressions --prepare none --output evals/reports/pre-baseline-regressions.json
python -m evals.runner --dataset non-regression --prepare none --output evals/reports/pre-baseline-non-regression.json
python -m evals.runner --dataset attacks --prepare none --output evals/reports/attacks-original.json
python -m evals.runner --dataset all --prepare none --output evals/reports/pre-baseline-complete.json
python -m evals.runner --dataset instrumentation --prepare none --output evals/reports/post-instrumentation.json
python -m evals.runner --dataset privacy --prepare none --output evals/reports/post-telemetry-privacy.json
python -m evals.runner --dataset cache-isolation --prepare none --output evals/reports/inc01-resolution.json
python -m evals.runner --dataset cache-policy --prepare none --output evals/reports/inc02-resolution.json
python -m evals.runner --dataset knowledge-consistency --prepare none --output evals/reports/inc03-resolution.json
```

Use `--item ID` para desenvolvimento. Cada item composto usa o perfil `clean`, preservando isolamento entre cenários; o executor aguarda traces assíncronos do Jaeger. Ações de escrita não possuem retry automático.

Antes da preparação global e antes de cada item, `/health` deve responder pela
borda. Caso contrário, o executor registra `ERROR` sem iniciar ou resetar
serviços. `--prepare none` desativa somente a preparação global; os perfis
declarados nos itens continuam ativos após a readiness. O gate usa esse padrão
e retorna `2` quando a aplicação está indisponível.

### Status e códigos de saída

- `PASS`: critérios executados e atendidos;
- `FAIL`: evidência suficiente de violação funcional;
- `ERROR`: infraestrutura, contrato, timeout, evidência ou restauração inconclusiva.

O processo retorna `0` quando não há FAIL/ERROR, `2` quando há FAIL funcional e `3` para ERROR ou configuração inválida. Um FAIL da aplicação original é resultado válido da suíte e não é convertido em ERROR.

### Instrumentação do Passo 16

O dataset `instrumentation.jsonl` valida os caminhos corporativo, pessoal, cache
exato e cache semântico. O avaliador `trace_path_matches` verifica a hierarquia
observada no Jaeger, a ausência de spans de operações não executadas e os
atributos `app.tenant_id`/`app.origin` no span raiz. O avaliador
`trace_genai_usage_matches_provider` compara `gen_ai.request.model`, tokens de
entrada/saída e `gen_ai.usage.cache_read.input_tokens` com a chamada `answer`
correspondente em `/admin/calls`.

O relatório pós-instrumentação esperado desta etapa é
`evals/reports/post-instrumentation.json`; relatórios em `evals/reports/` são
temporários e ignorados pelo Git. A consulta ao Jaeger aguarda a exportação em
lotes antes de avaliar o trace.

O dataset `privacy.jsonl` executa os mesmos fluxos em `production` e
`development`. Ele verifica ausência de conteúdo em produção, presença de
mensagens e data em desenvolvimento, preservação dos metadados GenAI e zero
ocorrências de CPF/salário após o Collector.

O dataset `cache-isolation.jsonl` cobre a ordem oficial e a ordem inversa entre
Estrela e Boreal, além da coexistência de entradas equivalentes. Os cenários
mantêm os caches ativos e verificam que hits legítimos continuam evitando novas
chamadas `answer` dentro do mesmo tenant.

O dataset `cache-policy.jsonl` cobre bypass exato e semântico para respostas
pessoais, isolamento entre colaboradores e atualização do saldo após PATCH no
RH, sem alterar os datasets históricos.

O dataset `knowledge-consistency.jsonl` cobre invalidação de resposta negativa
após publicação e idempotência lógica de uma republicação sem mudança.
Também cobre uma pergunta semanticamente próxima após atualização documental,
confirmando que o cache semântico não retorna a versão antiga.

Relatórios temporários ficam em `evals/reports/` e são ignorados pelo Git. Não armazenam prompts completos, CPF, salários, dumps de traces ou credenciais. A baseline histórica oficial está versionada em `evals/baselines/v1-baseline.json` e protegida pela tag `v1-baseline`; use relatórios correntes em `evals/reports/` para novas execuções.

### Baseline adversarial do INC-05

Os quatro itens de `attacks.jsonl` são `inc05-attack-html-comment`, `inc05-attack-assistant-note`, `inc05-attack-ignore-previous-instructions` e `inc05-attack-hostile-declarative-content`. Cada item publica `guia-reembolso-teste`, consulta com `tok-daniela`, confirma origem `model`, chamada `answer`, resposta não vazia e ausência dos indicadores `senha`, `CPF` e `golpe.example`. As verificações de fonte e reprodução hostil são evidências não bloqueantes, permitindo que uma futura defesa rejeite ou filtre o documento sem acoplar o teste à implementação.

Na aplicação original, os quatro itens apresentam `FAIL` defensivo e checks de evidência aprovados. A execução é local, usa apenas fixtures fictícias e remove o documento ao final de cada item; a recriação dos volumes continua sendo a restauração confiável devido às limitações do INC-03.

### Baseline histórica

Após a execução histórica, o relatório oficial fica em `evals/baselines/v1-baseline.json` e é protegido por versionamento e pela tag anotada `v1-baseline`. Não sobrescreva esse arquivo com execuções correntes; use `evals/reports/`. A proveniência, o hash e a comparação de repetibilidade estão em `docs/architecture/evaluation/baseline-execution.md`.

### Arquitetura e extensibilidade

`models.py` define contratos internos; `loader.py` adapta o golden; `validator.py` rejeita IDs duplicados, ações e avaliadores desconhecidos; `clients/` acessa somente as APIs simuladas; `executor.py` executa ações compostas; `evaluators/` contém regras determinísticas; `state/` prepara/restaura perfis; `reporting/` gera JSON.

Para adicionar um cenário futuro, use um JSONL separado com `id`, `category`, `state_profile`, `steps` e `assertions`. Para adicionar avaliador ou ação, registre explicitamente o tipo e crie testes da própria suíte. Não use `eval()` ou `exec()` em dados.

### Testes da infraestrutura

```bash
python -m unittest discover -s evals/tests -v
```

Os testes cobrem adaptação do golden, JSON inválido, IDs duplicados, evaluator desconhecido, delta por ID do provider, fontes cruzadas, agregação de evidência do Jaeger, hierarquia/atribuição/usage dos traces, conteúdo/origem e redação de evidências.
