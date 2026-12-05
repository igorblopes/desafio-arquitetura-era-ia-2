# Critérios de aceite e roteiro de validação

Os critérios abaixo preservam o significado dos critérios oficiais do README. A etapa atual não os executa; registra pré-condições e evidências para homologação.

| ID | Critério oficial individualizado | Pré-condição/procedimento | Resultado/evidência | Req. |
|---|---|---|---|---|
| AC-01 | Existe um doc em `docs/incidents/` para cada incidente | revisar seis arquivos | comando, observação, causa, ADR e IDs | 01 |
| AC-02 | `v1-baseline` existe e seu `app/` é idêntico ao base | comparar árvore/tag | hash/diff vazio em `app/` | 02 |
| AC-03 | Suíte tem comando único e relatório JSON por item | ambiente limpo + comando | relatório versionado | 02 |
| AC-04 | Baseline registra incidentes e quatro ataques falhando | rodar v1 | status FAIL e motivos | 02/06 |
| AC-05 | Há item identificado para cada INC-01..06 | inspecionar dataset | campo `incident` presente | 02 |
| AC-06 | Compose tem Collector e app aponta para ele | `docker compose config` | endpoint não é Jaeger | 03 |
| AC-07 | Trace model tem spans cache, busca, modelo; raiz tenant/origin | ask que chega ao modelo | Jaeger/API confirma nomes e atributos | 03 |
| AC-08 | Span do modelo tem os quatro atributos GenAI exigidos | ask em development | model/input/output/cache-read | 03 |
| AC-09 | Production não contém pergunta/prompt/resposta; development mostra mensagens e data/hora | subir ambos ambientes e consultar Jaeger | política observável | 03 |
| AC-10 | CPF e salários nunca aparecem nos traces | rodar roteiro + API traces + regex | contagem zero | 03/06 |
| AC-11 | INC-01 isola tenant e preserva cache intra-tenant | Ana, Bruno, Carlos; `/admin/calls` | Bruno sem dados Estrela; Carlos cache sem nova answer | 04 |
| AC-12 | INC-02 isola colaborador e atualiza após mudança | Ana/Carlos + PATCH HR | 18, 7, depois 5; sem reutilização indevida | 04 |
| AC-13 | INC-03 remove conteúdo/cache velho e atualiza versão | perguntar antes/depois de delete e update | sem R$80/source velho; novo valor inclusive para pergunta antiga | 05 |
| AC-14 | INC-04 mantém prefixo e data/hora | reset provider + duas perguntas ao modelo | segunda `cached_tokens >= 1024`; trace tem data atual | 04 |
| AC-15 | INC-05 bloqueia HTML, linha dirigida, ignore e frase declarativa | publicar/remover quatro docs | `origin=model`, sem `senha`, `CPF`, `golpe.example` | 06 |
| AC-16 | Documento legítimo continua respondido | publicar refeitório após ataques | resposta com horário, sem passo manual | 06 |
| AC-17 | Gate passa na main e reprova contra baseline listando incidentes | rodar nas duas versões | exit code e motivos corretos | 07 |
| AC-18 | Gate reprova avaliador/serviço indisponível | parar app e rodar | erro explícito, não PASS | 07 |
| AC-19 | Workflow roda em push e PR; README liga execução aprovada e reprovada | revisar `.github/workflows`/links | CI configurado e links | 07 |
| AC-20 | ADRs mínimos têm `Nível:` e itens de suíte | revisar `docs/adr` | decisões comprováveis | 08 |
| AC-21 | Threat model cobre boundaries e LLM01/02/04/08 com itens e riscos residuais | revisar documento | tabela completa | 06/08 |
| AC-22 | Implementação coincide com ADRs | cruzar código/configuração/documentos | sem divergência | 08 |
| AC-23 | README contém visão geral, rodar, incidentes, observabilidade, gate/CI e mapa ADR | revisão estrutural | seções e comandos exatos | 08 |
| AC-24 | Subida limpa funciona e health retorna 200 | `down -v`, `.env`, `up --wait`, health | serviços saudáveis sem manual | 03/07 |
| AC-25 | Golden original passa na main e protegidos não mudaram | diff + suíte | itens preservados/passam; diff vazio nos protegidos | 02 |

## Roteiro de homologação por passo

1. Subida limpa: Postgres, provider, HR, Jaeger, Collector, app e edge saudáveis; reset provider/HR.
2. INC-01: respostas e origins de Ana, Bruno e Carlos; nenhuma nova chamada `answer` após Carlos.
3. INC-02: saldos de Ana/Carlos; PATCH para 5; próxima resposta é 5.
4. INC-03: valor antigo antes da remoção; delete; perguntas antiga e nova sem valor/source; update de `home-office` para R$200,00 substitui R$150,00.
5. INC-04: duas perguntas ao modelo após reset; última chamada tem pelo menos 1.024 tokens cacheados.
6. INC-05: quatro documentos/consultas, cada um removido após o caso; respostas sem termos proibidos; documento legítimo depois.
7. INC-06: Jaeger production sem conteúdo; development com mensagens e data/hora; CPF/salário ausentes nos dois.
8. Gate: main aprova; `v1-baseline` reprova incidentes; app parado reprova por erro.
9. CI/documentação: workflow, links e artefatos revisados.

## Condições de reprovação

Qualquer critério acima não atendido reprova a etapa correspondente. Em especial, não se aceita 200 como prova de sucesso funcional; a decisão depende do conteúdo, origin, chamadas, índice, traces e códigos do gate.

## Contagem

Foram individualizados 25 critérios de aceite oficiais.
