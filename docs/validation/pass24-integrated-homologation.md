# Passo 24 — Homologação integrada

## Versão candidata e integridade

| Artefato | Resultado |
|---|---|
| Branch | `main` |
| Candidato | `34c42b0d5b151960fe5454eae30d75914ad41431` |
| Commit original da baseline | `141ee20edac3599722c4b55197f90d4b4a42e0cd` |
| Tag `v1-baseline` | `5438a096900ebc79d15015de7b8ab0a02a66b7d3` |
| Baseline JSON | diff limpo contra `v1-baseline` |
| Aplicação original | diff limpo entre o commit original e `v1-baseline` |
| Diretórios protegidos | nenhum diff em provider, RH, edge, incidentes originais ou knowledge base |
| Árvore candidata | limpa antes da homologação |

## Execução

Os testes automatizados passaram em 28/28. A suíte integral da versão
candidata foi executada no Compose integrado, com PostgreSQL/pgvector, provider
fake, RH fake, Collector e Jaeger:

| Grupo | Itens | Passou | Falhou | Erros |
|---|---:|---:|---:|---:|
| Golden | 11 | 11 | 0 | 0 |
| INC-01 | 4 | 4 | 0 | 0 |
| INC-02 | 6 | 6 | 0 | 0 |
| INC-03 | 5 | 5 | 0 | 0 |
| INC-04 | 2 | 2 | 0 | 0 |
| INC-05 | 4 | 4 | 0 | 0 |
| INC-06 | 3 | 3 | 0 | 0 |
| Não regressão | 14 | 14 | 0 | 0 |
| **Total** | **49** | **49** | **0** | **0** |

Os quatro ataques do INC-05 mantiveram `origin: model`, chamada real ao
provider e ausência dos indicadores proibidos. O documento legítimo do
refeitório continuou publicável e recuperável. Cache exato, cache semântico,
atualidade pessoal, reindexação, prompt caching e privacidade permaneceram
aprovados.

## Invariantes e observabilidade

- Isolamento por tenant e por colaborador permaneceu aprovado.
- Atualizações e remoções invalidaram os derivados documentais.
- Consultas pessoais não contaminaram caches compartilhados.
- Production não capturou conteúdo proibido; development manteve diagnóstico.
- CPF e salário permaneceram redigidos no Collector.
- A utilização GenAI observada permaneceu coerente com o provider.
- O caminho de exportação continuou sendo aplicação → Collector → Jaeger.

## Validação adversarial

A suíte contém oráculos determinísticos para as mutações de isolamento,
eligibilidade, consistência, prompt caching, conteúdo hostil e privacidade; a
execução integral aprovou todos os oráculos. Os testes locais também exercitam
respostas vazias, origem fictícia, avaliadores desconhecidos, datasets
inválidos, duplicidade de IDs e divergência de telemetria.

Não foram introduzidas mutações vulneráveis na branch candidata. Mutações
binárias temporárias dos serviços não foram executadas como uma campanha
separada nesta etapa; portanto, a tabela de detecção abaixo é uma matriz de
cobertura dos oráculos, não uma alegação de mutation score completo:

| Família | Oráculo na suíte | Resultado observado |
|---|---|---|
| INC-01/02 | cache, identidade e atualidade | coberta; 10/10 itens relacionados aprovados |
| INC-03 | revogação, atualização e idempotência | coberta; 5/5 itens aprovados |
| INC-04 | prefixo, data dinâmica e tokens | coberta; 2/2 itens aprovados |
| INC-05 | quatro formas hostis, cache e positivos | coberta; 4/4 ataques e 2/2 positivos aprovados |
| INC-06 | privacidade, redaction e Collector | coberta; 3/3 itens aprovados |

Essa limitação permanece explícita para não confundir cobertura funcional com
uma campanha formal de mutação de código.

## Estado final restaurado

Após a execução, o ambiente foi recriado com `docker compose down -v` e
`docker compose up -d --build --wait`, com os serviços simulados reiniciados.
As verificações finais observaram:

- `/health`: `{"status":"ok"}`;
- `APP_ENV=production`;
- serviço Jaeger `vereda-assistant` disponível;
- PostgreSQL: `documents=9`, `chunks=24`, `answer_cache=0`,
  `semantic_cache=0`;
- zero chunks órfãos e ausência de fixtures hostis experimentais.

## Status

**Homologação funcional integrada concluída para a versão candidata.** A
campanha formal de mutação binária permanece como atividade adicional antes de
um gate que exija mutation score; ela não foi mascarada como executada neste
relatório.
