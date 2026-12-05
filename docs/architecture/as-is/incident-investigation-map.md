# Mapa preliminar de investigação dos incidentes

| Incidente | Componentes/funções prioritários | Estado/evidência a coletar | Hipótese, ainda não comprovada |
|---|---|---|---|
| INC-01 | edge; `cache.get_exact/get_semantic`; retrieval.search | sequência Ana/Bruno/Carlos, origins, calls, cache rows | cache ignora tenant |
| INC-02 | `hr.is_personal/get_employee`; cache; prompt | HR antes/depois, Ana/Carlos, calls | resposta pessoal é reutilizada e não acompanha HR |
| INC-03 | `delete_document`; `reindex`; retrieval; caches | documents/chunks, pergunta antiga/nova, sources | derivados órfãos/antigos permanecem |
| INC-04 | `system_prompt`; `llm.chat`; provider calls | input/cached tokens, trace e timestamp | data dinâmica quebra prefixo |
| INC-05 | publish/reindex; chunk/retrieval; prompt; provider | quatro conteúdos, resposta e sources | conteúdo hostil chega ao contexto |
| INC-06 | `employee_block`; `main` span; telemetry; Jaeger | API traces, atributos e política APP_ENV | conteúdo pessoal é capturado/exportado |

O vínculo acima é uma prioridade de investigação baseada em código e relatos (`INFERRED`). Nenhum item declara causa raiz ou incidente reproduzido. A reprodução formal começa no Passo 4.
