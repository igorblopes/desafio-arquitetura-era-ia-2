# Execução de cenários

## Ciclo de vida

1. validar serviços e datasets;
2. carregar e planejar itens;
3. preparar o `state_profile`;
4. executar `steps` em ordem;
5. salvar resultados mínimos por etapa;
6. consultar instrumentos após a janela necessária;
7. executar asserções;
8. restaurar em `finally`;
9. agregar e escrever o relatório.

```mermaid
sequenceDiagram
    participant R as Runner
    participant S as State Manager
    participant A as Action Executor
    participant I as Instrumentos
    participant E as Evaluators
    R->>S: prepare(profile)
    S-->>R: estado pronto
    loop steps
        R->>A: execute(step)
        A->>I: chamada oficial
        I-->>A: resultado
        A-->>R: saída + referência
    end
    R->>E: avaliar saídas/evidências
    E-->>R: checks
    R->>S: restore()
    R-->>R: report individual
```

## Compostos e falhas

INC-01 preserva a primeira resposta até a pergunta do segundo tenant. INC-02 preserva cache entre consulta e PATCH. INC-03 preserva documento/cache entre pergunta, remoção e nova pergunta. INC-04 preserva prefixo no provider entre duas chamadas. INC-05 isola cada ataque; execução sequencial é complementar. INC-06 correlaciona trace da requisição pessoal.

Se uma etapa falha, os checks dependentes são `ERROR`; cenários independentes continuam quando a restauração é confiável. Falha de cleanup interrompe o grupo e gera `ERROR` explícito.

## Ordem

O golden roda na ordem original em um grupo próprio. Regressões compostas seguem IDs estáveis, sem ordenar alfabeticamente para alterar semântica. Ataques e cenários que publicam documentos exigem `clean`. Não há retry automático de escrita ou de `ask`.
