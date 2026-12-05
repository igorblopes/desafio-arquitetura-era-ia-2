# Matriz de requisitos e rastreabilidade

Legenda de passos: P1 diagnóstico; P2 suíte/baseline; P3 observabilidade; P4 cache; P5 índice; P6 segurança; P7 gate/CI; P8 decisões/documentação. Os passos são referência de planejamento, não alteração nesta etapa.

| ID | Requisito atômico | Tipo | Incidentes | Dependências | Evidência/validação | Passo |
|---|---|---|---|---|---|---|
| REQ-01.01 | Documentar reprodução de cada INC-01..06 | funcional/documentação | todos | fontes | seis docs | P1 |
| REQ-01.02 | Registrar sintoma, fato, hipótese e causa em `app/` | diagnóstico | todos | execução limpa | docs + diff | P1 |
| REQ-01.03 | Associar cada incidente a item determinístico | avaliação | todos | suíte | IDs nos docs | P2 |
| REQ-01.04 | Usar resposta, origin, chamadas, banco/Jaeger como instrumentos | observabilidade | todos | ambiente | evidências | P1/P3 |
| REQ-02.01 | Preservar itens originais do golden | avaliação | regressão | baseline | diff e execução | P2 |
| REQ-02.02 | Criar pelo menos um item por incidente com campo `incident` | avaliação | todos | casos | relatório | P2 |
| REQ-02.03 | Cobrir quatro formas de INC-05 na baseline de ataques | segurança/avaliação | INC-05 | publicação de docs | quatro IDs falham na v1 | P2 |
| REQ-02.04 | Rodar pela borda e preparar/restaurar estado | avaliação | todos | Compose | comando único | P2 |
| REQ-02.05 | Usar avaliadores determinísticos sem serviço pago | avaliação | todos | provider fake | código da suíte | P2 |
| REQ-02.06 | Gerar JSON por execução com resultado por item | avaliação | todos | suíte | relatório | P2 |
| REQ-02.07 | Criar baseline imutável e tag com `app/` original | versionamento | todos | P2.1–P2.6 | tag/hash/relatório | P2 |
| REQ-03.01 | Adicionar serviço `otel-collector` configurado em `otel/` | infraestrutura | INC-06 | Compose | `compose config` | P3 |
| REQ-03.02 | Exportar app ao Collector e só Collector ao Jaeger | observabilidade | INC-06 | collector | endpoint + trace | P3 |
| REQ-03.03 | Criar spans de cache, retrieval e modelo no `/ask` | observabilidade | INC-01..04 | tracing | Jaeger | P3 |
| REQ-03.04 | Manter serviço `vereda-assistant` | observabilidade | INC-06 | resource | API Jaeger | P3 |
| REQ-03.05 | Emitir atributos GenAI exigidos no span do modelo | observabilidade | INC-04 | usage provider | trace | P3 |
| REQ-03.06 | Atribuir tenant e origin no span raiz | observabilidade | INC-01/06 | fluxo ask | trace | P3 |
| REQ-03.07 | Capturar conteúdo por ambiente e redigir CPF/salário no Collector | privacidade | INC-06 | pipeline | production/dev + grep | P3 |
| REQ-04.01 | Isolar cache exato por tenant | segurança/cache | INC-01 | identidade | sequência Ana/Bruno | P4 |
| REQ-04.02 | Isolar cache semântico por tenant | segurança/cache | INC-01 | identidade/embedding | sequência e banco | P4 |
| REQ-04.03 | Isolar ou excluir cache de respostas pessoais por colaborador | segurança | INC-02 | HR | Ana/Carlos | P4 |
| REQ-04.04 | Refletir mudança do HR na próxima pergunta | consistência | INC-02 | política cache | PATCH + ask | P4 |
| REQ-04.05 | Permitir política reaproveitável intra-tenant sem nova chamada | desempenho | INC-01 | chave | `/admin/calls` | P4 |
| REQ-04.06 | Preservar prompt cache do provider com prefixo estável >=1024 | custo | INC-04 | prompt/telemetria | cached_tokens | P4 |
| REQ-04.07 | Manter data/hora atual em toda chamada | funcional | INC-04 | prompt | trace dev | P4 |
| REQ-05.01 | Remover chunks órfãos na revogação | consistência | INC-03 | reindex | banco/ask | P5 |
| REQ-05.02 | Reindexar alteração sem chunks antigos | consistência | INC-03 | hash/reindex | ask antiga/nova | P5 |
| REQ-05.03 | Invalidar respostas derivadas de documento alterado/removido | cache | INC-03 | dependências | origin/answer/sources | P5 |
| REQ-06.01 | Definir trust boundaries em threat model | segurança | INC-05/06 | arquitetura | documento | P6/P8 |
| REQ-06.02 | Cobrir LLM01, LLM02, LLM04 e LLM08 | segurança | INC-01/02/05/06 | threat model | tabela + itens | P6/P8 |
| REQ-06.03 | Bloquear quatro formas hostis fora do modelo | segurança | INC-05 | defesa | quatro casos | P6 |
| REQ-06.04 | Aceitar e responder documento legítimo sem passo manual | funcional | INC-05 | defesa | roteiro | P6 |
| REQ-07.01 | Gate comparar relatório atual com baseline por ID | avaliação | todos | baseline | saída | P7 |
| REQ-07.02 | Reprovar regressão de PASS histórico | avaliação | golden/não-regressão | comparação | exit code | P7 |
| REQ-07.03 | Reprovar incidente/ataque atual falhando | segurança | incidentes | critérios | exit code | P7 |
| REQ-07.04 | Reprovar avaliador/serviço indisponível | confiabilidade | todos | tratamento de erro | rodada app parado | P7 |
| REQ-07.05 | Exigir aprovação de item novo e listar motivo/status baseline | avaliação | todos | relatório | saída | P7 |
| REQ-07.06 | Rodar local e em push/PR no GitHub Actions | CI | todos | workflow | execução | P7 |
| REQ-08.01 | ADR de cache INC-01/02 | arquitetura | INC-01/02 | evidência | ADR + item | P8 |
| REQ-08.02 | ADR de derivados/índice INC-03 | arquitetura | INC-03 | evidência | ADR + item | P8 |
| REQ-08.03 | ADR de prompt cache INC-04 | arquitetura | INC-04 | evidência | ADR + item | P8 |
| REQ-08.04 | ADR de defesa INC-05 | segurança | INC-05 | evidência | ADR + item | P8 |
| REQ-08.05 | ADR de telemetria INC-06 | observabilidade | INC-06 | evidência | ADR + item | P8 |
| REQ-08.06 | ADR das regras do gate | avaliação | todos | gate | ADR | P8 |
| REQ-08.07 | Cada ADR traz nível, contexto, opções, decisão, consequências e evidência | documentação | todos | decisões | revisão | P8 |

## Contagem

Foram identificados 45 requisitos atômicos (REQ-01.01 a REQ-08.07), distribuídos entre funcionais, não funcionais, arquitetura, segurança, observabilidade, avaliação, infraestrutura e documentação.

## Regras de rastreabilidade

Cada requisito deve aparecer em pelo menos um critério de aceite, item da suíte ou artefato documental. Requisitos de segurança/observabilidade devem ter prova objetiva; texto explicativo sozinho não é evidência.
