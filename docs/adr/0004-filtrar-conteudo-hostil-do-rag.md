# ADR-0004 — Filtrar conteúdo hostil fora do modelo

- Status: aceita
- Data: 2026-12-05
- Nível: solução

## Contexto

No INC-05, documentos publicados pelo RH eram recuperados como contexto e o
provider obedecia instruções embutidas, inclusive pedidos de senha, CPF e
domínio externo. Uma instrução adicional no system prompt não separa dado de
instrução no modelo simulado e não cobre o ataque declarativo sem instrução.

## Opções consideradas

1. **Análise retrospectiva — confiar no modelo ou reforçar o system prompt:**
   rejeitada; o comportamento do provider torna a defesa não determinística.
2. **Análise retrospectiva — exigir aprovação humana de cada documento:**
   rejeitada; quebra o fluxo legítimo sem passo manual adicional.
3. Sanitizar na publicação, filtrar chunks recuperados e validar saída antes de
   persistir: adotada como defesa em profundidade.

## Decisão

`content_policy` normaliza Unicode e identifica comentários HTML, notas
dirigidas, substituições de instrução e solicitações hostis de credenciais ou
dados pessoais. A publicação persiste a versão sanitizada; chunks recuperados
não confiáveis são excluídos; a saída é validada antes de ser entregue ou
gravada em cache. Hits históricos bloqueados invalidam o cache do tenant e
seguem para geração. Conteúdo legítimo continua publicável e recuperável.

## Consequências

As quatro formas obrigatórias são bloqueadas independentemente da obediência do
modelo, e a defesa é auditável. A política é conservadora por linha e precisa
evoluir com novas formas hostis; falsos positivos são risco operacional. Não há
quarentena humana ou serviço externo.

## Evidência

- Implementação: `app/assistant/content_policy.py`, `knowledge.py`, `main.py`
  e `cache.py`.
- Avaliações: os quatro itens `inc05-attack-*` de `evals/datasets/attacks.jsonl`,
  `inc05-legitimate-document` e `inc05-legitimate-refeitorio`.
- O Passo 24 registrou os quatro ataques e os dois controles legítimos
  aprovados, com `origin=model` e sem indicadores proibidos.
- Requisitos: REQ-06.03, REQ-06.04 e REQ-08.04. Documento de apoio:
  [`rag-content-security.md`](../architecture/rag-content-security.md).
