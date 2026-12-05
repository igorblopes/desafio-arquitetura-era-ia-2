# Registro de riscos

| ID | Risco | Prob. | Impacto | Prioridade | Prevenção | Detecção |
|---|---|---:|---:|---:|---|---|
| R-01 | Alterar `app/` antes da baseline | alta | crítico | P0 | congelar commit/tag original | diff contra base |
| R-02 | Tag v1 contém correções | média | crítico | P0 | criar tag antes de mudanças | comparar `app/` |
| R-03 | Estado de banco/fakes contamina avaliações | alta | alto | P0 | `down -v`, resets e fixtures | logs/relatório |
| R-04 | Testes dependem da ordem | média | alto | P1 | setup explícito por item | execução isolada |
| R-05 | Falso positivo no avaliador | média | alto | P1 | asserts de answer/source/origin/calls | revisão + casos negativos |
| R-06 | Gate engole erro do avaliador | média | crítico | P0 | erro é status distinto e exit != 0 | app parado |
| R-07 | Golden é alterado/regredido | baixa | alto | P1 | preservar linhas originais | diff + golden gate |
| R-08 | Desligar caches resolve segurança e quebra custo | média | alto | corrigir chave/elegibilidade | calls/origins + INC-04 |
| R-09 | Invalidação incompleta após documento | alta | alto | tratar chunks, caches e versões | pergunta antiga/nova |
| R-10 | Correção reabre outro incidente | alta | crítico | suíte completa a cada mudança | gate pareado |
| R-11 | Defesa só reconhece ataques conhecidos | média | crítico | fronteira arquitetural, não prompt | quarta forma e variantes |
| R-12 | CPF/salário vazam por nova captura | alta | crítico | redaction no Collector + app mínima | regex na API traces |
| R-13 | Prefixo do prompt quebra com data dinâmica | alta | alto | separar prefixo estável de conteúdo variável | cached_tokens |
| R-14 | Divergência local/CI | média | alto | mesmo comando/Compose | workflow em push/PR |
| R-15 | Código e ADR divergem | média | médio | ADR só após evidência | revisão cruzada |
| R-16 | Diretório protegido é modificado | baixa | crítico | lista de paths proibidos | `git diff --` |
| R-17 | Dados sensíveis entram em artefatos versionados | média | crítico | sanitizar relatórios/docs | busca por CPF/salário |
| R-18 | Correção fora de `app/` fica ativa na rodada baseline | média | alto | documentar escopo e itens | execução oficial de troca só `app/` |
| R-19 | Dependência de imagem/serviço externo indisponível | média | alto | provider/HR fake e imagens declaradas | `up --wait`, logs |
| R-20 | Reindexação não idempotente duplica ou mantém velho | média | alto | comparar hashes e deletar escopo | banco/chunks/sources |

## Gatilhos de avanço

Não avançar da baseline enquanto R-01/R-02 não estiverem encerrados. Não publicar decisão de segurança antes de R-09/R-11/R-12 terem evidência. Não fechar gate antes de testar erro do avaliador e itens novos.
