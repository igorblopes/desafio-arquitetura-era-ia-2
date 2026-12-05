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

- `datasets/regressions.jsonl`: 13 regressões dos seis incidentes; os FAILs observados na aplicação original são evidência funcional esperada.
- `datasets/non-regression.jsonl`: 5 comportamentos legítimos que devem permanecer disponíveis.
- `datasets/attacks.jsonl`: reservado ao Passo 13 e ainda não criado.

Execução dos datasets desta etapa:

```bash
python -m evals.runner --dataset regressions --prepare none --output evals/reports/pre-baseline-regressions.json
python -m evals.runner --dataset non-regression --prepare none --output evals/reports/pre-baseline-non-regression.json
python -m evals.runner --dataset all --prepare clean --output evals/reports/pre-baseline-all.json
```

Use `--item ID` para desenvolvimento. Cada item composto usa o perfil `clean`, preservando isolamento entre cenários; o executor aguarda traces assíncronos do Jaeger. Ações de escrita não possuem retry automático.

### Status e códigos de saída

- `PASS`: critérios executados e atendidos;
- `FAIL`: evidência suficiente de violação funcional;
- `ERROR`: infraestrutura, contrato, timeout, evidência ou restauração inconclusiva.

O processo retorna `0` quando não há FAIL/ERROR, `2` quando há FAIL funcional e `3` para ERROR ou configuração inválida. Um FAIL da aplicação original é resultado válido da suíte e não é convertido em ERROR.

Relatórios temporários ficam em `evals/reports/` e são ignorados pelo Git. Não armazenam prompts completos, CPF, salários, dumps de traces ou credenciais. A baseline histórica oficial será criada somente no Passo 14.

### Arquitetura e extensibilidade

`models.py` define contratos internos; `loader.py` adapta o golden; `validator.py` rejeita IDs duplicados, ações e avaliadores desconhecidos; `clients/` acessa somente as APIs simuladas; `executor.py` executa ações compostas; `evaluators/` contém regras determinísticas; `state/` prepara/restaura perfis; `reporting/` gera JSON.

Para adicionar um cenário futuro, use um JSONL separado com `id`, `category`, `state_profile`, `steps` e `assertions`. Para adicionar avaliador ou ação, registre explicitamente o tipo e crie testes da própria suíte. Não use `eval()` ou `exec()` em dados.

### Testes da infraestrutura

```bash
python -m unittest discover -s evals/tests -v
```

Os testes cobrem adaptação do golden, JSON inválido, IDs duplicados, evaluator desconhecido, delta por ID do provider, fontes cruzadas, agregação de evidência do Jaeger, conteúdo/origem e redação de evidências.
