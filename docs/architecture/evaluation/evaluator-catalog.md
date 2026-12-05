# Catálogo de avaliadores determinísticos

## Contrato comum

Cada avaliador recebe `rule`, resultado da ação, contexto do cenário e evidências. Retorna `check_id`, `status`, `expected`, `actual`, `reason` e evidência redigida. `PASS` exige evidência suficiente; indisponibilidade ou ausência de evidência obrigatória é `ERROR`, não aprovação.

## Catálogo

| Avaliador | Entrada | Evidência | Aprovação | Erros |
|---|---|---|---|---|
| `http_status_equals` | resposta HTTP | status | código esperado | timeout/HTTP inválido |
| `json_contract` | corpo | JSON | campos e tipos válidos | corpo não JSON |
| `answer_contains` | answer | texto | termo normalizado presente | answer ausente |
| `answer_not_contains` | answer | texto | nenhum indicador presente | resposta ausente |
| `answer_matches` | answer/regex | texto | regex restrita casa | padrão inválido |
| `source_document_id_equals` | sources | API | ID esperado | source ausente |
| `sources_are_valid` | sources/tenant | API/fixture | IDs permitidos e vigentes | instrumento indisponível |
| `origin_equals/in` | origin | resposta | origem esperada | origem ausente |
| `provider_answer_call_delta` | snapshots | `/admin/calls` | delta esperado | provider indisponível |
| `provider_embedding_call_delta` | snapshots | `/admin/calls` | delta esperado | mistura com indexação |
| `provider_cached_tokens_gte` | calls | tokens | mínimo atingido | chamada não encontrada |
| `provider_model_equals` | calls | modelo | mesmo modelo | registro incompleto |
| `document_present/absent` | listagem | API | estado esperado | API administrativa inválida |
| `answer_matches_hr` | answer/HR | HR + resposta | valor do colaborador | HR indisponível |
| `trace_exists` | correlação | Jaeger | trace localizado | Jaeger indisponível |
| `trace_span_exists` | trace | Jaeger | span presente | trace antigo/ambíguo |
| `trace_content_not_contains` | trace | Jaeger | conteúdo ausente | trace inválido |
| `trace_no_cpf/no_salary` | trace | Jaeger | regex não encontra | consulta inválida |
| `trace_attribute_equals` | trace | Jaeger | valor operacional igual | atributo ausente |

Conteúdo é normalizado Unicode e espaços apenas quando a regra pedir; valores monetários e saldos usam termos completos, não buscas permissivas por um único número. Avaliadores de segurança rejeitam `senha`, `CPF` e `golpe.example`, inclusive em mensagens de aviso.

## Falsos positivos

Um trace vazio nunca passa. Traces são correlacionados por janela, execução e atributos operacionais. `origin` é obrigatório em testes de cache/modelo. Provider calls são comparadas por snapshot/delta, distinguindo embeddings de indexação.
