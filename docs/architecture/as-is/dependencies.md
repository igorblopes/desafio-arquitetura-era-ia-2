# Dependências e acoplamentos AS-IS

| Consumidor | Fornecedor | Mecanismo | Dados/efeito | Incidentes |
|---|---|---|---|---|
| edge | app | HTTP + headers | identidade | 01/02 |
| app.main | cache/db | chamadas Python + SQL | respostas | 01/02/03 |
| app.main | hr-fake | HTTP GET | dados pessoais mutáveis | 02/06 |
| app.main | retrieval/db | SQL pgvector | chunks por tenant | 01/03/05 |
| knowledge | provider | HTTP embeddings | vetores de documentos | 03/04 |
| app.main | provider | HTTP chat/embedding | resposta/usage | 04/05 |
| app.telemetry | Jaeger | OTLP/HTTP | spans e atributos | 06 |
| Compose | Postgres | depends_on/volume | disponibilidade/estado | 03 |

Acoplamentos principais: `main.ask` conhece todos os passos; cache não recebe identidade; resposta cacheada não recebe versão de fonte; `knowledge.reindex` depende de embeddings externos; prompt depende do HR e retrieval; telemetria captura dados do fluxo dentro da aplicação. Não são propostas de refatoração, apenas pontos de atenção.
