# Restrições, contratos e controle de escopo

## Restrições não negociáveis

| ID | Restrição | Violação | Verificação |
|---|---|---|---|
| CON-01 | Manter Python 3.12 e FastAPI | descaracteriza a evolução | Dockerfile, build e código |
| CON-02 | Evoluir a aplicação existente; não reescrever | perde rastreabilidade e contrato | diff de `app/`, revisão |
| CON-03 | Preservar rotas, métodos, schemas, códigos e `origin` | quebra avaliador | suíte e roteiro |
| CON-04 | Preservar cache exato e semântico | resolve incidentes desligando feature e falha custo | `/admin/calls`, origins |
| CON-05 | Preservar golden original | invalida avaliação histórica | diff de `evals/golden.jsonl` |
| CON-06 | Data/hora atual em toda chamada ao modelo | perde requisito de produto | trace development |
| CON-07 | Provider simulado no fluxo de avaliação | custo, não determinismo ou dependência externa | compose e suíte |
| CON-08 | Avaliadores determinísticos, sem LLM-as-a-judge | resultado subjetivo | revisão da suíte |
| CON-09 | Baseline imutável após criação | acomoda regressões | tag, hash e gate |
| CON-10 | `app/` da tag idêntico ao original | baseline inválida | comparação de árvore |
| CON-11 | Publicar `v1-baseline` no fork | inviabiliza troca oficial | `git show`, tags remotas |
| CON-12 | Collector obrigatório; app exporta só para ele | perde ponto de controle | `docker compose config`, traces |
| CON-13 | Jaeger do compose como backend cobrado | evidência incompatível | API/UI Jaeger |
| CON-14 | Aplicar mudanças na `main` do fork | entrega não consolidada | branch e CI |
| CON-15 | Diretórios protegidos sem alteração | viola enunciado | `git diff` contra base |
| CON-16 | Serviços adicionais exigem ADR | complexidade não justificada | `compose.yaml` e ADR |
| CON-17 | Avaliação pela borda; sem autenticação real | altera escopo | comandos com tokens |
| CON-18 | Ambientes production/development documentados | não permite verificar captura | README e Compose |
| CON-19 | Não criar ADR definitivo antes da evidência | decisão sem causa validada | revisão documental |

## Diretórios protegidos

`provider-fake/`, `hr-fake/`, `edge/`, `incidents/` e `app/knowledge_base/` não podem ser modificados. A etapa atual também não modifica `app/`, `compose.yaml`, golden, avaliações, CI, tag ou arquitetura.

## Contratos a preservar

| Contrato | Obrigação |
|---|---|
| `POST /ask` | request `question` 1–500; response `answer`, `sources`, `origin` |
| Documentos RH | `GET/POST/DELETE /admin/documents`; RH recebe 200; não-RH 403; remoção inexistente 404 |
| Health | `GET /health` 200 para qualquer chamador |
| Edge | tokens e identidade tenant/employee/role; token desconhecido 401 |
| Origin | somente `exact_cache`, `semantic_cache`, `model` |
| Provider | chat, embeddings, usage, prompt cache, calls/usage/reset |
| HR | leitura de empregado, PATCH administrativo, reset |
| Provas | `/admin/calls`, `/admin/usage`, API Jaeger e estado do banco |
| Documentos | `doc_id` minúsculo/dígitos/hífens; Markdown; publicação/alteração/revogação |

## Fora de escopo

Autenticação real, AI Gateway, LLM-as-a-judge, Ragas, retrieval híbrido, reranking, query planning, calibração do threshold 0,92, métricas/dashboards/alertas/tail sampling, qualidade textual, concorrência, aprovação humana, migração de caches antigos e defeitos não relacionados aos incidentes. Controle: não introduzir componentes para esses itens; se um requisito fizer parecer necessário, registrar a tensão e manter a solução mínima avaliada.

## Regras para não ampliar escopo

Cada arquivo novo deve apontar para um requisito/incidente. Cada serviço novo além do Collector precisa de ADR. Correções devem manter os contratos e ser comprovadas por um item determinístico. Melhorias de qualidade textual ou segurança genérica sem evidência no brief não entram no plano.
