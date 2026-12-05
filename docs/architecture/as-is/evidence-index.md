# Índice de evidências AS-IS

| ID | Fonte/símbolo | Classificação | Fato ou observação |
|---|---|---|---|
| EV-ASIS-001 | `app/assistant/main.py:20-23` | STATIC | lifespan configura telemetry, DB e seed |
| EV-ASIS-002 | `main.py:49-95` | STATIC | ordem do `/ask`, retornos antecipados e gravações |
| EV-ASIS-003 | `cache.py:11-49` | STATIC | chaves/consultas sem identidade explícita |
| EV-ASIS-004 | `knowledge.py:16-119` | STATIC | parsing, chunking, seed, upsert, delete e reindex |
| EV-ASIS-005 | `retrieval.py:4-12` | STATIC | top-k vetorial com filtro tenant |
| EV-ASIS-006 | `hr.py:11-23` | STATIC | regex pessoal e GET HR |
| EV-ASIS-007 | `prompt.py:66-87` | STATIC | timestamp, bloco pessoal e contexto |
| EV-ASIS-008 | `telemetry.py:12-21` | STATIC | export direto OTLP para endpoint configurado |
| EV-ASIS-009 | `db.py:7-46` | STATIC | schema e ausência de FKs declaradas |
| EV-ASIS-010 | `compose.yaml` | DOCUMENTED/STATIC | serviços, portas, dependências e volume |
| EV-ASIS-011 | provider README/código | DOCUMENTED/STATIC | determinismo, tokens, custo e prompt cache |
| EV-ASIS-012 | HR README/código | DOCUMENTED/STATIC | fonte pessoal, PATCH/reset e memória |
| EV-ASIS-013 | `edge/nginx.conf` | STATIC | token → headers e papel |
| EV-ASIS-014 | smoke limpo do Passo 2 | RUNTIME | serviços saudáveis; `/ask` model; Jaeger lista serviço |
| EV-ASIS-015 | `evals/golden.jsonl` | DOCUMENTED | itens, tokens, perguntas e expectativas originais |

## Limitações

Não foram executadas reproduções formais de INC-01..06, não houve inspeção de conteúdo bruto de traces com dados pessoais e não foram feitas alterações de documentos/HR. Números de linhas referem-se à árvore original analisada; devem ser rechecados se a referência mudar.
