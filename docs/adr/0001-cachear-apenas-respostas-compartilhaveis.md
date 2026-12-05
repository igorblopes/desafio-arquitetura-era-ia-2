# ADR-0001 — Escopar o cache por tenant e bypassar respostas pessoais

- Status: aceita
- Data: 2026-12-05
- Nível: software

## Contexto

O INC-01 mostrou que uma resposta de Estrela podia ser devolvida a Boreal
antes do retrieval, porque os caches usavam somente a pergunta normalizada ou
a proximidade do embedding. O INC-02 mostrou a mesma classe de falha para
respostas dependentes do colaborador: uma resposta de Ana podia ser servida a
Carlos e permanecer velha após alteração no RH. O cache não pode ser desligado,
porque o INC-04 exige reaproveitamento legítimo de prefixo e as políticas
corporativas podem ser compartilhadas dentro da mesma empresa.

## Opções consideradas

1. **Análise retrospectiva — manter chaves globais e confiar no retrieval:**
   rejeitada; o hit de cache ocorre antes do retrieval e atravessa o tenant.
2. **Análise retrospectiva — incluir employee em toda chave:** rejeitada como
   garantia única; não resolve atualidade quando o HR muda e reduz o reuso.
3. **Análise retrospectiva — desligar os caches:** rejeitada; elimina o
   vazamento, mas devolve custo e latência e viola o requisito de reuso.
4. Escopar os caches por `tenant_id` e classificar a pergunta antes do lookup,
   fazendo bypass de respostas pessoais: adotada.

## Decisão

`tenant_id` autenticado é obrigatório em todas as leituras e escritas. O cache
exato usa chave primária `(tenant_id, cache_key)`; o semântico restringe os
candidatos ao tenant antes da ordenação vetorial. Antes de qualquer lookup,
`cache_policy.classify` separa perguntas corporativas de pessoais ou mistas.
Pessoais não leem nem persistem respostas nos caches compartilhados e consultam
o `hr-fake` a cada requisição. Perguntas corporativas continuam elegíveis ao
cache dentro do tenant.

## Consequências

Respostas corporativas continuam reutilizáveis entre colaboradores da mesma
empresa, enquanto tenants e colaboradores não compartilham respostas
indevidas. O custo é uma classificação determinística adicional e mais
chamadas ao RH, embedding e modelo para perguntas pessoais. Mudanças no
vocabulário pessoal exigem evolução de `cache_policy.py`; TTL não é usado como
garantia de atualidade.

## Evidência

- Implementação: `app/assistant/cache.py`, `app/assistant/cache_policy.py`,
  `app/assistant/main.py` e `app/assistant/db.py`.
- Avaliações: `inc01-exact-cache-cross-tenant`,
  `inc01-semantic-cache-cross-tenant`, `inc01-exact-cache-reverse-order`,
  `inc01-semantic-cache-reverse-order`, `cache-exact-same-tenant-policy`,
  `cache-semantic-same-tenant-policy`, `inc02-current-personal-flow` e os
  itens `inc02-personal-*`.
- O Passo 24 registrou 49/49 itens aprovados na aplicação corrigida; o Passo
  28 reprovou o commit experimental `ef4a3b7` quando os predicados de tenant
  foram removidos de `cache.py`.
- Requisitos: REQ-04.01–REQ-04.05 e REQ-08.01. Documentos de apoio:
  [`cache-tenant-isolation.md`](../architecture/cache-tenant-isolation.md) e
  [`cache-eligibility.md`](../architecture/cache-eligibility.md).
