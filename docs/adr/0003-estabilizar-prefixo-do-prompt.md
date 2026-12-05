# ADR-0003 — Colocar conteúdo estático antes do tempo dinâmico

- Status: aceita
- Data: 2026-12-05
- Nível: software

## Contexto

O INC-04 aumentou custo e latência sem erro funcional. O provider-fake faz
prompt caching por prefixo, exigindo pelo menos 1.024 tokens estáveis. O prompt
original começava com data/hora variável; por isso chamadas elegíveis tinham
`cached_tokens=0`.

## Opções consideradas

1. **Análise retrospectiva — remover ou congelar data/hora:** rejeitada; viola
   a feature de 12/08 e perde contexto temporal.
2. **Análise retrospectiva — adicionar padding artificial:** rejeitada; torna o
   tamanho dependente de um artifício e não estabiliza a ordem semântica.
3. **Análise retrospectiva — mudar ou desligar o cache do provider:** rejeitada;
   altera dependência externa e elimina a economia pretendida.
4. Manter manual estático primeiro, data/hora depois no mesmo system message e
   contexto dinâmico no user message: adotada.

## Decisão

`build_messages` monta o manual estático antes de `Data e hora atual`, seguido
do conteúdo dinâmico da requisição no user message. A data/hora continua sendo
gerada em toda chamada. O provider, tokenização, janela e threshold não são
alterados.

## Consequências

O prefixo comum supera 1.024 tokens sem sacrificar a data atual. A ordem de
serialização passa a ser contrato interno: mudanças no manual, modelo ou
conteúdo anterior ao manual podem reduzir o benefício. Prompt caching não é
tratado como cache de resposta nem como controle de autorização ou atualidade.

## Evidência

- Implementação: `app/assistant/prompt.py` e `app/assistant/llm.py`.
- Avaliações: `inc04-official-prefix-cache` e
  `inc04-changing-datetime-prefix`.
- Evidência do provider-fake: antes, `cached_tokens=0/0`; depois, a segunda
  chamada registrou 1.408 tokens cacheados, com redução observada de 70,10%
  nessa chamada.
- Requisitos: REQ-04.06, REQ-04.07 e REQ-08.03. Documento de apoio:
  [`prompt-prefix-caching.md`](../architecture/prompt-prefix-caching.md).
