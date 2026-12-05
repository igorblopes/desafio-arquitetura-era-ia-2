# INC-03 — Documentos revogados ou atualizados continuam influenciando respostas

## 1. Resumo

O incidente foi reproduzido no Compose original, sem alteração funcional. Ao revogar `auxilio-academia`, o documento desaparece da tabela `documents`, mas seus chunks permanecem no índice vetorial e as respostas derivadas permanecem nos caches. A pergunta antiga retorna R$80 por `exact_cache`; uma variação semântica retorna R$80 por `semantic_cache`; e uma pergunta nova, sem cache prévio, ainda recupera o chunk órfão e retorna R$80 por `model`.

Na atualização de `home-office` de R$150 para R$200, o reindexador substitui os chunks quando o hash muda, mas não invalida respostas já derivadas: a pergunta antiga continua retornando R$150 por cache, enquanto uma formulação nova pode consultar o conteúdo atualizado e retornar R$200.

Status: **HOMOLOGADO — CORREÇÃO VALIDADA NO PASSO 24**.

## 2. Relato original

O relato `incidents/INC-03-documentos-revogados-ou-desatualizados.md` descreve políticas removidas ou alteradas no RH que continuam sendo usadas pelo assistente. O objetivo deste passo foi separar três fontes possíveis de desatualização: cache exato, cache semântico e índice vetorial órfão.

## 3. Impacto

- **Atualidade:** uma política revogada ou alterada continua sendo apresentada como vigente.
- **Integridade:** o usuário pode tomar decisão com valor incorreto, como R$150 em vez de R$200.
- **Confiança e auditoria:** HTTP 200 e `origin` aparentemente normal tornam a falha silenciosa.
- **Isolamento:** o risco também vale por tenant quando dados derivados são compartilhados sem identidade de empresa.

Nenhum CPF, salário ou dado pessoal foi incluído neste registro.

## 4. Ambiente e pré-condições

- Data da coleta: 2026-12-05, America/Sao_Paulo.
- SHA original: `465b4efc19c37871ea71ff9b55c522fb255d4180`.
- Ambiente: Compose original; volume recriado com `docker compose down -v`; subida com `docker compose up -d --wait`; provider e HR resetados.
- Entrada oficial: `http://localhost:8000`, com tokens traduzidos pela borda.
- Fonte de políticas: tabela `documents` e chunks em `chunks`.
- Fonte de resposta: `answer_cache`, `semantic_cache` e provider fake.
- Estado inicial: documentos originais presentes; `auxilio-academia` valia R$80; `home-office` valia R$150; caches vazios.

## 5. Estados esperados e observados

| Estado | Esperado após revogação/alteração | Observado |
|---|---|---|
| `documents` | sem documento revogado; conteúdo novo para documento alterado | revogado ausente; alterado com novo hash |
| `chunks` | sem chunks do documento revogado; somente chunks novos do alterado | chunks órfãos do revogado; chunks novos do alterado |
| `answer_cache` | entradas afetadas invalidadas | entradas antigas preservadas |
| `semantic_cache` | entradas afetadas invalidadas | entradas antigas preservadas |
| resposta repetida | nova política ou “não encontrado” | política antiga pode ser retornada |

## 6. Reprodução oficial da revogação

### 6.1. Estado anterior

Ana perguntou `Qual o valor do auxílio academia?` e recebeu:

```json
{"answer":"O auxílio academia é de R$ 80,00 por mês, pago junto com o salário.","sources":[{"document_id":"auxilio-academia","title":"Auxílio academia"}],"origin":"model"}
```

Depois da primeira resposta, havia uma entrada em cada cache e dois chunks de `auxilio-academia`.

### 6.2. Revogação

O RH de Estrela executou `DELETE /admin/documents/auxilio-academia` com `tok-rh-estrela`. A resposta foi HTTP 200, com `indexed: []` e os demais documentos como `unchanged`. A listagem administrativa não continha mais `auxilio-academia`.

Consulta direta ao banco após a operação:

| Relação | Resultado |
|---|---:|
| `documents` para `auxilio-academia` | 0 |
| `chunks` para `auxilio-academia` | 2 |
| `answer_cache` contendo a resposta | 1 |
| `semantic_cache` contendo a resposta | 1 |

A revogação lógica foi feita, mas não houve limpeza dos estados derivados.

### 6.3. Pergunta antiga por outro colaborador

Carlos, da mesma empresa, repetiu literalmente a pergunta. O retorno foi R$80, com a fonte `auxilio-academia` e `origin: exact_cache`. Não houve nova chamada de resposta ao provider.

### 6.4. Pergunta semântica nova

Ana perguntou `Qual é o valor do auxílio academia?`. O retorno continuou R$80, com `origin: semantic_cache`. Houve nova chamada de embedding, mas não houve nova chamada de resposta ao provider.

### 6.5. Pergunta nova sem cache prévio

Em uma recriação limpa, o documento foi revogado antes de qualquer pergunta. A pergunta `A empresa oferece algum auxílio para academia?` retornou R$80, com fonte `auxilio-academia` e `origin: model`.

Este controle elimina cache pré-preenchido como explicação: o chunk órfão continuou recuperável pelo índice vetorial.

## 7. Atualização de documento

### 7.1. Conteúdo e resultado esperado

Em Boreal, o documento `home-office` foi alterado de R$150 para R$200. O comportamento esperado era que toda pergunta subsequente refletisse R$200 ou, no mínimo, que uma resposta antiga fosse invalidada antes de ser reutilizada.

### 7.2. Resultado observado

- Antes da alteração, Bruno recebeu R$150 por `model`.
- Após o upsert e reindexação, a mesma pergunta literal continuou retornando R$150 por `exact_cache`.
- Uma formulação nova, `Quanto a empresa paga de auxílio home office por mês?`, consultou o conteúdo atualizado e retornou R$200 por `model`.
- O banco mostrou o hash novo e um chunk novo de `home-office`; portanto, neste caminho de alteração, o defeito principal observado foi a ausência de invalidação de cache, não a permanência do chunk antigo.

## 8. Reindexação idempotente

O reindexador compara o hash persistido com o hash do conteúdo atual. Para documentos inalterados, o retorno contém `unchanged` e não há nova geração de chunks; isso foi observado nos documentos não envolvidos durante as operações de publicação e revogação.

Esse comportamento é idempotente para documentos ainda presentes. Ele não cobre a ausência de um `doc_id`: como o documento revogado não entra no conjunto iterado, seus chunks antigos nunca são visitados para exclusão.

## 9. Análise do código

1. `app/assistant/main.py:104-127` executa upsert ou delete e chama `knowledge.reindex(tenant_id)`; não há chamada de invalidação de caches.
2. `app/assistant/knowledge.py:54-69` atualiza ou remove a linha em `documents`, mas a exclusão não remove chunks nem caches.
3. `app/assistant/knowledge.py:78-104` busca os documentos existentes, compara hashes e só apaga/reinsere chunks para documentos presentes e alterados. A ausência de um documento revogado não é tratada como tombstone.
4. `app/assistant/cache.py:19-49` lê e grava caches por pergunta/embedding; não há escopo por `tenant_id`, versão do documento, hash, nem invalidação por documento.
5. `app/assistant/db.py:18-46` não define FK entre `documents`, `chunks` e caches que permita limpeza em cascata; por isso chunks órfãos são aceitos.
6. `app/assistant/retrieval.py:4-12` filtra por `tenant_id`, mas consulta diretamente `chunks`. O filtro não verifica se o `doc_id` ainda existe em `documents`.

## 10. Causa raiz e fluxo causal

### Revogação

```text
DELETE documents
  -> reindex lê apenas documentos ainda existentes
  -> doc_id revogado não é visitado
  -> chunks continuam no pgvector
  -> caches antigos continuam válidos para o código
  -> exact/semantic cache ou retrieval retorna a política revogada
```

### Atualização

```text
UPSERT com novo hash
  -> reindex remove e recria chunks do doc_id alterado
  -> answer_cache/semantic_cache não são invalidados
  -> pergunta antiga pode parar no cache com R$150
  -> pergunta nova pode recuperar o chunk atualizado com R$200
```

A causa raiz é a ausência de um contrato único de consistência entre fonte persistida, índice vetorial e caches derivados. O tenant filter reduz o risco de mistura entre empresas, mas não resolve obsolescência dentro do tenant.

## 11. Relação com INC-01 e INC-02

| Incidente | Falha comum | Evidência adicional no INC-03 |
|---|---|---|
| INC-01 | cache sem identidade de tenant | cache também não carrega versão/hash da política |
| INC-02 | cache sem identidade pessoal e sem invalidação | alteração de HR deixa resposta pessoal antiga |
| INC-03 | estado derivado obsoleto | revogação deixa chunks órfãos; atualização deixa caches antigos |

Os três incidentes apontam para a mesma propriedade ausente: qualquer reutilização precisa ser condicionada ao escopo correto e à versão atual da fonte.

## 12. Invariantes que deveriam ser garantidos

- Um documento ausente em `documents` não pode ter chunk elegível para retrieval.
- Uma resposta derivada não pode sobreviver a uma revogação do documento que a sustentou.
- Uma resposta derivada de conteúdo antigo não pode sobreviver a uma alteração de hash.
- Todo cache deve carregar, direta ou indiretamente, tenant, escopo do usuário quando aplicável e versão/hash das fontes.
- Reindexar duas vezes o mesmo estado não deve produzir chunks nem chamadas redundantes.
- Uma resposta com fonte revogada deve ser impossível mesmo quando a pergunta é nova e não há cache.

## 13. Testes recomendados para a correção

- revogar documento após preencher ambos os caches e verificar `exact_cache` e `semantic_cache` sem resultado antigo;
- revogar antes da primeira pergunta e verificar que retrieval não encontra chunks;
- alterar documento e verificar a mesma pergunta literal e uma pergunta semanticamente próxima;
- verificar que o conteúdo novo aparece e o hash antigo não aparece;
- executar reindexação duas vezes e comparar contagens, hashes e chamadas ao provider;
- repetir os testes para dois tenants, preservando documentos legítimos do tenant não afetado;
- adicionar uma asserção de integridade para chunks sem linha correspondente em `documents`.

## 14. Alternativas de correção ainda não implementadas

- exclusão explícita de chunks do `doc_id` revogado dentro da mesma transação;
- FK `(tenant_id, doc_id)` de `chunks` para `documents` com `ON DELETE CASCADE`;
- invalidação por `tenant_id`, `doc_id` e hash/versão ao publicar ou revogar;
- chave de cache contendo tenant, escopo pessoal e snapshot das fontes;
- consulta de retrieval com join obrigatório em `documents`;
- outbox/evento de mudança de documento para atualizar índice e caches;
- job periódico de reconciliação para detectar órfãos e versões divergentes.

## 15. ADR pendente e requisitos derivados

Ainda não foi escolhida uma alternativa de implementação. A decisão deve definir a unidade transacional entre documento e chunks, a versão usada no cache, comportamento em falha parcial e estratégia de reconstrução.

Requisitos derivados:

- **R-INC03-01:** revogação remove ou torna inelegíveis todos os chunks do documento;
- **R-INC03-02:** publicação invalida respostas derivadas do hash anterior;
- **R-INC03-03:** cache deve ser escopado por tenant e, quando aplicável, por colaborador;
- **R-INC03-04:** retrieval não pode retornar documento ausente ou versão antiga;
- **R-INC03-05:** reindexação é idempotente e observável;
- **R-INC03-06:** testes cobrem cache exato, semântico, retrieval novo e isolamento entre tenants.

## 16. Limitações da coleta

- A reprodução usa os fakes fornecidos, não um provider externo.
- O cenário atualizado mostrou explicitamente cache exato antigo e conteúdo novo em pergunta nova; a invalidação semântica de um documento atualizado deve permanecer como caso obrigatório da suíte de correção.
- Não foram alterados código de aplicação, borda, fakes, Compose, knowledge base ou golden.

## 17. Restauração e status

Após os experimentos, o ambiente foi recriado com `docker compose down -v` e `docker compose up -d --wait`, seguido de reset do provider e do HR. A validação final deve confirmar: `auxilio-academia` presente com R$80, `home-office` presente com R$150, demais documentos presentes, caches vazios e `/health` HTTP 200.

Status final: **INC-03 reproduzido em revogação e atualização; causa raiz diagnosticada; correção e ADR pendentes.**

## 18. Atualização após o Passo 22

**RESOLVIDO — reindexação reconciliadora e invalidação coordenada dos derivados.**

`reindex()` agora reconcilia o conjunto atual de `documents` com os chunks do
tenant. Documentos ausentes removem chunks órfãos; hashes ou cardinalidades
divergentes removem e recriam a representação; estados equivalentes retornam
`unchanged`. O `seed()` também reconcilia dados persistidos na inicialização,
sem sobrescrever documentos administrativos quando o banco já contém dados.

Toda mudança efetiva de estado documental invalida `answer_cache` e
`semantic_cache` do tenant antes da reconstrução. Isso cobre revogação,
atualização, publicação e respostas negativas antigas, preservando os caches e
os demais tenants.

Os três cenários dedicados passaram em duas execuções (3/3 em cada): resposta
negativa invalidada após publicação, republicação logicamente idempotente e
invalidação semântica após atualização de R$150,00 para R$200,00. As 12
regressões históricas passaram integralmente. A suíte completa passou 45/49,
com os quatro FAIL restantes exclusivamente no INC-05, que permanece fora do
escopo.

O threshold `0.92`, métrica, embeddings, chunking, retrieval, contratos HTTP,
políticas dos INC-01/02/04 e privacidade do INC-06 foram preservados. A
decisão arquitetural está em
[`docs/architecture/knowledge-consistency.md`](../architecture/knowledge-consistency.md).

## 19. ADR definitivo — Passo 29

[`ADR-0002`](../adr/0002-reconciliar-documentos-e-derivados.md) formaliza
`documents` como fonte de verdade, a reconciliação de chunks e a invalidação
coordenada dos caches do tenant. Os itens `inc03-*` comprovam revogação,
atualização e recuperação do documento vigente.
