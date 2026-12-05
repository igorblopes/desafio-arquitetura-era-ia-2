# Fluxos de execução AS-IS

## Fluxo geral

```mermaid
sequenceDiagram
  participant E as Edge
  participant A as App.ask
  participant C as Cache
  participant F as Provider
  participant H as HR
  participant R as Retrieval/DB
  participant J as Jaeger
  E->>A: POST /ask + identidade
  A->>C: get_exact(question)
  alt exact hit
    A->>J: span origin exact_cache
    A-->>E: resposta cacheada
  else miss
    A->>F: embed(question)
    A->>C: get_semantic(embedding)
    alt semantic hit
      A-->>E: resposta cacheada
    else miss
      opt pergunta contém eu/meu/minha/meus/minhas
        A->>H: GET empregado
      end
      A->>R: busca top-k filtrada por tenant
      A->>F: chat(system + user/context)
      A->>C: put_exact + put_semantic
      A->>J: atributos prompt/answer/usage
      A-->>E: model response
    end
  end
```

## Variações

- Cache exato: não faz embedding, HR, retrieval ou chat.
- Cache semântico: faz embedding; não faz HR, retrieval ou chat.
- Modelo/política: faz embedding, retrieval, prompt, chat e grava caches.
- Modelo/pessoal: faz embedding; se regex pessoal casar, consulta HR; inclui bloco do empregado e chunks no prompt; depois chat e caches.
- Sem informação: segue modelo; provider pode retornar aviso e a aplicação ainda grava a resposta nos caches (`STATIC`).

Publicação/remoção seguem `upsert/delete → reindex(tenant)`. O `reindex` só processa documentos presentes e alterados; efeitos sobre órfãos e respostas derivadas são pontos de investigação.
