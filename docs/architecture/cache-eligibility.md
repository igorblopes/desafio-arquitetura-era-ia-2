# Política de elegibilidade do cache de respostas

## Decisão

A aplicação classifica a pergunta antes de consultar qualquer cache de resposta.
Perguntas corporativas, que dependem apenas das políticas publicadas pelo tenant,
podem usar o cache exato e o semântico já isolados por tenant no Passo 19.

Perguntas pessoais, mistas ou que contenham sinais de identidade ou de dados
mutáveis são tratadas como `personal`. Elas não fazem lookup no cache exato ou
semântico e não persistem a resposta nesses caches. A aplicação consulta o
colaborador autenticado no `hr-fake` em cada requisição e usa o resultado atual
como fonte de verdade.

```mermaid
flowchart TD
    A[tenant + employee autenticados] --> B[classificar pergunta]
    B -->|corporate| C[lookup exact por tenant]
    C -->|miss| D[embedding + lookup semantic por tenant]
    D -->|miss| E[retrieval + modelo]
    B -->|personal ou mista| F[consultar RH atual]
    F --> G[embedding + retrieval + modelo]
    E --> H[persistir caches corporativos]
    G --> I[não persistir resposta]
```

## Sinais e limites

A classificação é determinística e explícita no código. Inclui pronomes de
primeira pessoa e expressões suportadas para saldo de férias, benefícios ativos
e dados cadastrais. Ela não pretende reconhecer universalmente toda pergunta
pessoal; por isso, os sinais conhecidos são tratados de forma conservadora.
Perguntas mistas contendo um sinal pessoal seguem o caminho pessoal para evitar
que uma resposta parcialmente personalizada seja compartilhada.

Essa política não usa o modelo para decidir elegibilidade, não usa TTL como
garantia de atualidade e não adiciona uma segunda fonte de verdade. Identificar
o colaborador na chave também não é considerado suficiente: a atualização do
RH deve aparecer na próxima consulta, sem depender de expiração ou invalidação.

## Contratos preservados

- O contrato `POST /ask` e os valores de `origin` permanecem inalterados.
- O cache exato e o semântico continuam ativos para políticas corporativas.
- O isolamento por `tenant_id`, o threshold semântico `0.92`, embeddings e
  métrica pgvector permanecem os mesmos.
- Consultas pessoais continuam produzindo `origin=model` e incluem o contexto
  do colaborador autenticado quando disponível.
- A telemetria registra `app.query.kind`, `app.cache.policy` e
  `app.cache.eligible` sem incluir dados pessoais.

## Trade-off

O bypass pessoal aumenta chamadas ao embedding e ao modelo para garantir
atualidade e eliminar o compartilhamento de respostas mutáveis. O ganho de
cache permanece nas consultas corporativas, onde a resposta é compartilhável
dentro do tenant e não depende do estado de um colaborador.

## Escopo futuro

Este documento não implementa invalidação de documentos do INC-03,
reestruturação do prompt do INC-04 ou defesas contra conteúdo hostil do INC-05.
