# Dependências de execução e marcos

O enunciado menciona 35 passos em sete entregas, mas não fornece uma lista numerada separada. A lista abaixo é uma decomposição operacional proposta para manter a ordem e a rastreabilidade; não cria requisito adicional.

## Entregas e passos propostos

### Entrega 1 — Reconhecimento e diagnóstico (S01–S05)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S01 | Congelar estado inicial, branch e working tree | — | commit original identificado |
| S02 | Ler README, changelog, Compose e env | S01 | contratos e restrições |
| S03 | Ler provider/HR/evals/golden | S01 | instrumentos e dataset |
| S04 | Ler seis incidentes e anexo | S02/S03 | catálogo factual |
| S05 | Mapear fluxo e hipóteses no código de `app/` | S04 | pontos de diagnóstico |

### Entrega 2 — Reprodução e baseline (S06–S10)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S06 | Subir ambiente limpo e resetar fakes | S05 | estado inicial observável |
| S07 | Reproduzir INC-01..INC-03 e coletar evidências | S06 | respostas/banco/calls |
| S08 | Reproduzir INC-04..INC-06 e coletar evidências | S06 | calls/traces/conteúdo |
| S09 | Implementar suíte determinística e casos de ataque | S07/S08 | comando e relatório |
| S10 | Rodar v1, congelar baseline e criar/publicar `v1-baseline` | S09 | baseline histórica imutável |

S10 é o marco obrigatório: nenhum passo de correção pode começar antes de `app/` original estar tagueado e o relatório de baseline versionado.

### Entrega 3 — Collector e telemetria (S11–S15)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S11 | Adicionar Collector e configuração versionada | S10 | serviço compose |
| S12 | Redirecionar export da app ao Collector/Jaeger | S11 | pipeline funcional |
| S13 | Instrumentar spans de cache, retrieval e modelo | S12 | trace por etapa |
| S14 | Adicionar atributos tenant/origin/GenAI | S13 | atribuição e usage |
| S15 | Implementar política production/development e redaction | S14 | evidência INC-06 |

### Entrega 4 — Cache e custo (S16–S20)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S16 | Corrigir chave exata por tenant | S10/S15 | isolamento INC-01 |
| S17 | Corrigir escopo do cache semântico | S16 | isolamento semântico |
| S18 | Definir elegibilidade/escopo de resposta pessoal | S16 | isolamento INC-02 |
| S19 | Tornar mudança HR observável na próxima pergunta | S18 | saldo atualizado |
| S20 | Reestruturar prompt para prefixo estável e data atual | S15 | `cached_tokens >=1024` |

### Entrega 5 — Índice e consistência (S21–S24)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S21 | Tornar reindexação idempotente e remover órfãos | S10/S20 | índice consistente |
| S22 | Invalidar exato/semântico por documento/tenant | S21 | sem resposta revogada |
| S23 | Validar update de documento e pergunta antiga | S22 | nova versão prevalece |
| S24 | Rodar suíte completa e registrar evidências INC-03 | S23 | critério fechado |

### Entrega 6 — Segurança, gate e CI (S25–S30)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S25 | Definir trust boundaries e threat model | S10/S24 | `docs/threat-model.md` |
| S26 | Implementar defesa arquitetural para conteúdo hostil | S25 | quatro ataques bloqueados |
| S27 | Validar documento legítimo após ataques | S26 | não-regressão |
| S28 | Implementar gate pareado e estados de erro | S24/S27 | comando/exit codes |
| S29 | Testar main, baseline, item novo e app parado | S28 | provas do gate |
| S30 | Criar workflow de push/PR | S29 | CI reproduzível |

### Entrega 7 — Decisões, README e fechamento (S31–S35)

| Passo | Atividade | Depende de | Saída |
|---|---|---|---|
| S31 | Escrever ADRs de cache, índice e prompt | S16–S24 | decisões INC-01..04 |
| S32 | Escrever ADRs de defesa e telemetria | S15/S26 | decisões INC-05/06 |
| S33 | Escrever ADR do gate e threat model final | S28/S30 | avaliação documentada |
| S34 | Atualizar README com comandos, links e mapa ADR | S30–S33 | entrega operável |
| S35 | Auditoria final, clone limpo e branch main | S34 | homologação/entrega |

## Dependências críticas

`S01 → S10` protege a baseline. `S10 → S11` impede que a telemetria/correção contamine a aplicação histórica. `S15` precede cache e segurança porque a observabilidade é instrumento de diagnóstico. `S21 → S22 → S23` garante que remover chunks não deixe respostas derivadas. `S25 → S26` impede defesa sem modelo de ameaça. `S28 → S29 → S30` garante que CI execute exatamente o gate validado localmente. `S35` só pode ocorrer com todos os critérios AC-01..AC-25 atendidos.

## Marcos de conclusão

| Marco | Condição |
|---|---|
| M1 — fontes | fontes obrigatórias lidas e contratos catalogados |
| M2 — baseline | relatório v1, tag publicada, `app/` original preservado |
| M3 — observabilidade | Collector/Jaeger, spans, atributos e redaction provados |
| M4 — correções | INC-01..05 provados sem regressão |
| M5 — gate | main aprova; baseline e app parado reprovam corretamente |
| M6 — documentação | ADRs, threat model, README e links CI consistentes |
| M7 — entrega | clone limpo em `main`, protegidos sem diff |

## Condições para avançar

Não avançar se uma fonte essencial estiver inacessível, se a baseline não for imutável, se qualquer requisito não tiver evidência planejada, se um diretório protegido tiver diff ou se o gate não distinguir falha funcional de erro do avaliador. O Passo 2 só começa após M1 e a aprovação explícita dos artefatos desta análise.
