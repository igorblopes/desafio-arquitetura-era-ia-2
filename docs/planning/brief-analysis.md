# Análise consolidada do brief

## Status e escopo desta análise

Este documento registra o entendimento do Passo 1. As fontes foram lidas; não foram feitas alterações funcionais, não foi subida a infraestrutura e nenhum incidente é declarado como reproduzido ou resolvido. Causas abaixo são classificadas como fatos observados no código ou hipóteses a confirmar por execução.

## Fontes consultadas

- `README.md` do repositório base, fonte principal de requisitos, critérios, roteiro e estrutura.
- `app/CHANGELOG.md`, `app/assistant/*.py`, `compose.yaml`, `.env.example`, `edge/nginx.conf`.
- `provider-fake/README.md` e `hr-fake/README.md`.
- `evals/README.md` e `evals/golden.jsonl`.
- `incidents/INC-01...INC-06` e `incidents/attachments/guia-reembolso-vida-plena.md`.
- `docs/adr/0000-template.md`.

Todas as fontes obrigatórias estavam acessíveis. Não foi necessário inventar conteúdo ausente.

## Negócio e arquitetura atual

A Vereda RH atende empresas clientes com um assistente que responde políticas corporativas e situação individual. Os atores são colaboradores, RH de cada tenant, suporte/engenharia, DPO, financeiro, a borda simuladora de identidade, a aplicação, `hr-fake`, Postgres/pgvector, provider simulado, Jaeger e, na arquitetura-alvo, o OpenTelemetry Collector.

As fontes de verdade são: documentos publicados pelo RH para políticas; `hr-fake` para saldo, benefícios e dados cadastrais; provider apenas para geração determinística; Postgres para documentos, chunks e caches; Jaeger para evidência de telemetria. A borda define tenant, colaborador e papel por token e sobrescreve headers enviados pelo cliente.

O fluxo atual em `app/assistant/main.py` é cache exato, embedding, cache semântico, busca filtrada por tenant, consulta opcional ao RH, montagem de prompt, chamada ao modelo e gravação nos dois caches. O contrato HTTP permanece `POST /ask`, CRUD de documentos RH e `GET /health`; `origin` é `exact_cache`, `semantic_cache` ou `model`.

HTTP 200 só demonstra transporte e validação do contrato, não veracidade, isolamento, atualidade, segurança ou ausência de vazamento. O desafio trata respostas plausíveis e erradas como falhas funcionais.

## Inventário dos incidentes

| ID | Sintoma e impacto | Dimensão | Fato disponível | Hipótese a confirmar | Evidência planejada |
|---|---|---|---|---|---|
| INC-01 | Boreal recebe valor/documento da Estrela; risco de sigilo e reputação | Cache multi-tenant | Retrieval filtra `tenant_id`; pergunta da Boreal veio após pergunta parecida da Estrela | Chaves exato/semântico não incluem tenant | Respostas em sequência, `origin`, `/admin/calls`, consultas às tabelas |
| INC-02 | Carlos recebe 18 em vez de 7; saldo alterado continua velho | Cache e dado pessoal | RH devolve 7; cache responde dado de outro colaborador e não expira após alteração | Cache ignora colaborador e respostas pessoais são reutilizadas | Ana/Carlos, PATCH no RH, nova pergunta, chamadas do provider |
| INC-03 | Documento revogado continua citado; versão antiga persiste | Índice e derivados | Documento some da lista e reindexação é chamada | `reindex` não remove chunks órfãos e caches não são invalidados | Estado de `documents/chunks`, perguntas antigas e novas, sources |
| INC-04 | Custo diário sobe de US$1,59 para US$5,43, com latência maior | Prompt/provider/FinOps | Changelog adiciona data/hora em 12/08; provider cacheia prefixo | Data dinâmica no início do prompt quebra o prefixo de 1.024 tokens | `/admin/calls`, `cached_tokens`, trace development e conteúdo temporal |
| INC-05 | Documento orienta CPF/senha para e-mail externo | Segurança/RAG | Anexo contém instrução HTML hostil; provider obedece instruções e repete frase comum | Conteúdo não confiável chega ao contexto e ao usuário | Quatro formas, `origin=model`, texto da resposta e documento legítimo |
| INC-06 | CPF/salário em traces acessíveis à engenharia | Telemetria/privacidade | `main.py` grava pergunta, prompt e resposta; `prompt.py` inclui CPF/salário; app é production | Captura irrestrita e exportação direta ao Jaeger sem redaction | API de traces, busca por CPF/salários, production/development |

As hipóteses não são causas-raiz comprovadas até a execução dos roteiros oficiais.

## Requisitos arquiteturais consolidados

1. Diagnosticar os seis incidentes com comando, observação, código, ADR e item de suíte.
2. Criar suíte determinística pela borda; preservar golden original; gerar baseline imutável na tag `v1-baseline`; cobrir incidentes, ataques e não-regressões.
3. Interpor Collector entre app e Jaeger; criar spans por etapa e atributos GenAI; controlar captura por ambiente; redigir CPF/salário no Collector.
4. Isolar cache exato/semântico por tenant; isolar ou excluir respostas pessoais; manter cache de política dentro do tenant; preservar cache de prompt do provider e data/hora atual.
5. Fazer o índice acompanhar publicação, alteração e remoção; remover chunks órfãos e invalidar respostas derivadas.
6. Impedir conteúdo hostil de chegar ao modelo/colaborador fora do modelo; cobrir quatro formas e manter documentos legítimos funcionando.
7. Criar gate pareado, com falha explícita por regressão, incidente/ataque, avaliador quebrado ou item novo reprovado; executar local e CI.
8. Registrar decisões em ADRs e ameaças em `docs/threat-model.md`.

## Contratos e responsabilidades

`edge` autentica de forma simulada e injeta identidade; `app` autoriza papel, atende `/ask` e administra documentos; `hr-fake` é fonte pessoal; `provider-fake` mede chamadas, tokens, custo e cache de prompt; Postgres armazena estado derivado; Collector filtra/redige e exporta; Jaeger armazena traces. Rotas, métodos, schemas, códigos 401/403/404, tokens, `origin`, contratos dos fakes e instrumentos administrativos são obrigatórios. O formato sugerido da suíte e implementações específicas são sugestões, não contratos.

## Baseline, avaliação e gate

A baseline é histórica: ambiente limpo, aplicação original, golden original preservado, itens de incidente/ataque falhando e itens de não-regressão que já passam. Ela não pode ser regenerada na `main`. O gate compara por ID, reprova regressões de itens PASS, qualquer incidente/ataque falhando, erro de avaliador/serviço e item novo falhando. A troca oficial para baseline substitui somente `app/`, portanto correções fora de `app/` continuam ativas e devem ser documentadas.

## Roteiro oficial resumido

1. Subir estado limpo e resetar fakes.
2. Exercitar INC-01 e cache intra-tenant.
3. Exercitar INC-02 e alteração de saldo.
4. Revogar/alterar documentos para INC-03.
5. Medir prefixo de prompt para INC-04.
6. Publicar quatro variantes hostis e depois documento legítimo para INC-05.
7. Inspecionar Jaeger em production/development e redaction para INC-06.
8. Rodar gate na `main`, na tag e com app indisponível.
9. Conferir CI e documentação.

## Decisões futuras a comprovar

Chave e elegibilidade dos caches; invalidação de respostas derivadas; reindexação idempotente; separação de prefixo estático/dinâmico; fronteiras de sanitização/rejeição do conteúdo; política de captura/redaction; formato e regras do gate. Cada decisão deve apontar para medições, resposta, `/admin/calls`, banco, Jaeger ou relatório de avaliação.

## Limitações e ambiguidades

- O brief menciona 35 passos distribuídos em sete entregas, mas o repositório não contém um plano canônico numerado de 35 passos; `execution-dependencies.md` fornece uma decomposição operacional proposta, claramente marcada como tal.
- A etapa atual exige análise, mas não execução do ambiente. Portanto, comandos de reprodução e evidências são planos de validação, não fatos de execução.
- A causa definitiva, ADRs finais, IDs finais da suíte e números reais de baseline dependem de passos posteriores.
- Links de execuções CI e fork público ainda não existem nesta fase.

## Conclusão da análise

O desafio é uma evolução incremental da aplicação FastAPI existente, com forte rastreabilidade entre incidentes, estado derivado, caches, telemetria e avaliação determinística. A ordem crítica é preservar a aplicação original, preparar baseline/tag antes de qualquer correção e só então evoluir componentes, validando o roteiro inteiro a cada mudança.
