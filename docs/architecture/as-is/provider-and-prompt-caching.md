# Provider e prompt caching AS-IS

## Integração

`llm.py:12-25` usa HTTP direto para `chat/completions` e `embeddings`, com modelos configuráveis `gpt-fake-large` e `text-embedding-fake`. Provider fake é determinístico, conta tokens por caracteres, registra chamadas/custos e implementa prompt caching por prefixo.

## Prompt original

```text
messages
├── system
│   └── system_prompt(): "Data e hora atual" + MANUAL estático
└── user
    ├── TASK: answer
    ├── QUESTION: pergunta
    ├── EMPRESA: nome do tenant
    └── CONTEXT:
        ├── [source: colaborador] + nome/CPF/salário/saldo/benefícios (se pessoal)
        └── [source: doc_id] + chunks recuperados
```

`prompt.py:66-87` coloca data/hora atual no início do system prompt; o bloco pessoal inclui campos do HR; chunks entram no user message. `main.py:86-90` também grava prompt e answer no span quando chega ao modelo.

## Custos e cache do provider

O provider registra `input_tokens`, `cached_tokens`, `output_tokens`, custo e duração em `/admin/calls`; embeddings e chat são tarefas distintas. O cache é por prefixo comum das entradas recentes do mesmo modelo, exigindo pelo menos 1.024 tokens e cobrando o prefixo a preço reduzido. Qualquer diferença no início quebra o aproveitamento. O changelog registra a inclusão da data/hora em 2026-08-12; o impacto no prefixo é hipótese de INC-04.

## Limitações intencionais

O provider não distingue instrução de dado, devolve frase do contexto e obedece instruções hostis; o system prompt não altera isso. Essa característica é documentada no provider README e é relevante para INC-05.
