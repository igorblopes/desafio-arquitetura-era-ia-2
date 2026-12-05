# Arquitetura da suíte de avaliação

## Objetivo e decisões

A suíte avaliará a aplicação original e a corrigida com os mesmos cenários, clientes HTTP e avaliadores determinísticos. Ela não usa LLM-as-a-judge, Ragas, provider real ou alterações na aplicação.

Decisões principais:

- preservar `evals/golden.jsonl` sem alterações;
- separar `golden`, regressões, ataques e não-regressões;
- usar cenários declarativos simples, com ações e asserções nomeadas;
- isolar cenários por perfis de estado, preservando estado somente dentro do cenário;
- produzir `PASS`, `FAIL` ou `ERROR` por item;
- armazenar evidências redigidas e mínimas;
- separar suíte de execução do futuro gate pareado;
- utilizar biblioteca padrão/HTTP já disponível e Python 3.12.

## Requisitos atendidos

A arquitetura cobre HTTP, conteúdo, fontes, origem, chamadas do provider, tokens, documentos, dados pessoais, segurança, traces, cache e consistência. O golden original continua executável na ordem documentada. Itens de incidentes carregam `incident`; positivos não recebem esse campo.

## Componentes

```mermaid
flowchart TD
    CLI[CLI] --> Loader[Dataset Loader]
    Loader --> Validator[Dataset Validator]
    Validator --> Runner[Evaluation Runner]
    Runner --> State[State Manager]
    Runner --> Actions[Action Executor]
    Actions --> Assistant[Assistant Client]
    Actions --> Provider[Provider Client]
    Actions --> HR[HR Client]
    Actions --> Jaeger[Jaeger Client]
    Assistant --> Edge[Edge :8000]
    Provider --> PF[Provider :8090]
    HR --> HF[HR :8091]
    Jaeger --> JAPI[Jaeger :16686]
    Runner --> Registry[Evaluator Registry]
    Registry --> Evidence[Evidence Collector]
    Evidence --> Aggregate[Result Aggregator]
    Aggregate --> Report[JSON Report Writer]
```

Para manter a solução proporcional, `Action Executor`, clientes e `Evidence Collector` podem ser módulos simples; não é necessário criar uma classe por responsabilidade.

## Estrutura proposta

```text
evals/
├── README.md                 # execução e pré-condições
├── golden.jsonl              # existente, imutável
├── datasets/
│   ├── regressions.jsonl
│   ├── attacks.jsonl
│   └── non-regression.jsonl
├── runner.py                 # Passo 11
├── clients/                  # Passo 11
├── evaluators/               # Passo 11/12
├── state/                    # Passo 11
├── reports/                  # temporário, ignorado
└── baselines/                # baseline somente no Passo 14
```

Nenhum componente é implementado no Passo 10.

## Estratégia tecnológica

Python 3.12, `argparse`, `json`, `urllib`/cliente HTTP já disponível, `uuid`, `datetime` e tipos simples. `pytest` pode testar validadores e avaliadores. A suíte deve rodar no host contra as portas do Compose e em CI com o mesmo comando. Não haverá dependência de framework de avaliação probabilístico.

## Fluxo

```text
pré-requisitos → carregar/validar → planejar → preparar estado
→ executar ações → coletar evidências → avaliar
→ restaurar (sempre) → agregar → escrever JSON
```

Erro de infraestrutura, dataset inválido ou limpeza incompleta produz `ERROR`; nunca `PASS`.
