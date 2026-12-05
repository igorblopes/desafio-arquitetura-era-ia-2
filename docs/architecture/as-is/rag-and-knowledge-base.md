# RAG e base de conhecimento AS-IS

## Ciclo de vida

```mermaid
flowchart LR
  file[Markdown por tenant] --> seed[seed]
  publish[POST RH] --> upsert[documents]
  upsert --> reindex[reindex]
  seed --> reindex
  reindex --> chunk[chunks]
  chunk --> embed[provider embeddings]
  embed --> vector[(pgvector)]
  vector --> search[retrieval top-k]
  search --> prompt[contexto user message]
  prompt --> answer[resposta/cache]
```

`knowledge.py:16-51` lê front matter title e divide o corpo por seções `##`, ignorando títulos `#`; acumula parágrafos até `CHUNK_MAX_CHARS=1200`. `seed()` carrega `app/knowledge_base/<tenant>/*.md` somente com tabela vazia. `upsert_document` persiste hash de title+content; `reindex` pula hash igual, gera embeddings para peças e substitui chunks do documento alterado.

`retrieval.py:4-12` calcula similaridade por distância pgvector, filtra `WHERE tenant_id = %s`, ordena por distância e limita `RETRIEVAL_TOP_K=4`. Sources são resolvidas em `main.py` a partir dos chunks retornados.

## Estados derivados

Documento persistido → chunks → embeddings → contexto → resposta → caches. `delete_document` remove apenas `documents`; em seguida `reindex` consulta documentos presentes e processa alterações. O comportamento de chunks órfãos e caches derivados após remoção/alteração ainda deve ser confirmado experimentalmente.
